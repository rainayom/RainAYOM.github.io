# -*- coding: utf-8 -*-
"""运维知识库 · Windows 控制台

一个进程干三件事：
  1. 托盘图标（pystray）—— 菜单里点一下就开对应页面
  2. 本地静态站点（site/ 目录，默认 8000）
  3. 管理面板（API + HTML，默认 8090，Basic 认证）

只依赖标准库；托盘需要 pystray + Pillow，缺了也能用 --no-tray 跑。
"""
from __future__ import annotations

import base64
import ctypes
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tarfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
import zipfile
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_NAME = "运维知识库控制台"
APP_VER = "1.7.1"
ROOT = Path(os.environ.get("KB_ROOT") or Path(__file__).resolve().parent.parent)
DATA = ROOT / "data"
DOCS = ROOT / "docs"
SITE = ROOT / "site"
CONF = DATA / "config.json"
BUILD_HASH = DATA / "_build.hash"   # 上次成功构建时的 md5 清单，用来判断要不要重建
TOKEN = DATA / "admin.token"
HIST = DATA / "history.json"
LOG = DATA / "panel.log"
SMB_JSON = DATA / "smb.json"
SMB_HTA = ROOT / "连接知识库共享.hta"
SMB_RESULT = DATA / "_smb_result.txt"

# 子进程统一不弹控制台窗口；pythonw 下不加会每隔一会儿闪一个黑框
CREATIONFLAGS = 0x08000000 if os.name == "nt" else 0

DEFAULT_CFG = {
    "site_port": 8000,
    "admin_port": 8090,
    "range": 21600,
    "autopush": False,
    "autopush_interval": 300,
    "autopush_remote": "origin",
    "autopush_branch": "",
    "smb_name": "KB",
    "smb_enabled": True,
    "smb_user": "KBUser",
    "backup_repo": "rainayom/RainAYOM.github.io",
    "backup_branch": "main",
    "backup_path": "backups",
    "backup_token": "",
    "backup_with_site": False,
    "host": "0.0.0.0",
    "custom": [],
}

HIST_KEEP = 10080
SAMPLE_EVERY = 60


# ---------------------------------------------------------------- 基础设施
# 日志里绝不能出现明文口令：写和读两头都过一遍
SECRET_RES = (
    (re.compile(r"(admin\s*[:：])\s*[^\s,，;；]+"), r"\1••••••"),
    (re.compile(r"(密码\s*[:：=])\s*[^\s,，;；]+"), r"\1••••••"),
    (re.compile(r"((?:pass|password|pwd|token)\s*[=:]\s*)\S+", re.I), r"\1••••••"),
)


def mask_secret(text: str) -> str:
    if not text:
        return text
    out = str(text)
    for rx, rep in SECRET_RES:
        out = rx.sub(rep, out)
    return out


def log(msg: str) -> None:
    line = time.strftime("%Y-%m-%d %H:%M:%S") + "  " + mask_secret(msg)
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    if sys.stdout and sys.stdout.isatty():
        print(line, flush=True)


def scrub_log() -> int:
    """启动时把历史日志里的明文口令洗掉，返回改了多少行。"""
    if not LOG.exists():
        return 0
    try:
        lines = LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return 0
    n = 0
    out = []
    for ln in lines:
        m = mask_secret(ln)
        if m != ln:
            n += 1
        out.append(m)
    if n:
        try:
            LOG.write_text("\n".join(out) + "\n", encoding="utf-8")
        except OSError:
            pass
    return n


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def save_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".%d.tmp" % os.getpid())
    data = json.dumps(obj, ensure_ascii=False, indent=2)
    last = None
    # Windows 上 os.replace 会因目标被别的句柄占用而失败，重试几次
    for _ in range(4):
        try:
            tmp.write_text(data, encoding="utf-8")
            os.replace(tmp, path)
            return
        except OSError as e:
            last = e
            time.sleep(0.25)
    raise last if last else OSError("save_json failed")


def ensure_token() -> str:
    DATA.mkdir(parents=True, exist_ok=True)
    if TOKEN.exists():
        txt = TOKEN.read_text(encoding="utf-8-sig").strip()
        if ":" in txt:
            return txt
    pw = secrets.token_urlsafe(12)[:16]
    txt = "admin:" + pw
    TOKEN.write_text(txt, encoding="utf-8")
    try:
        os.chmod(TOKEN, 0o600)
    except Exception:
        pass
    return txt


def cfg_get() -> dict:
    cfg = dict(DEFAULT_CFG)
    cfg.update(load_json(CONF, {}) or {})
    return cfg


def cfg_save(cfg: dict) -> None:
    save_json(CONF, cfg)


# ---------------------------------------------------------------- Windows 指标
class _FILETIME(ctypes.Structure):
    _fields_ = [("lo", wintypes.DWORD), ("hi", wintypes.DWORD)]


class _MEMSTAT(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def _ft(v: _FILETIME) -> int:
    return (v.hi << 32) | v.lo


class Metrics:
    """CPU 用 GetSystemTimes 差值，内存用 GlobalMemoryStatusEx，全程不开子进程。"""

    def __init__(self, root: Path):
        self.root = root
        self._last = None
        self._last_cpu = 0.0
        self.k32 = ctypes.windll.kernel32

    def cpu(self) -> float:
        idle, kern, user = _FILETIME(), _FILETIME(), _FILETIME()
        if not self.k32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(user)):
            return self._last_cpu
        cur = (_ft(idle), _ft(kern), _ft(user))
        if self._last:
            di = cur[0] - self._last[0]
            dt = (cur[1] - self._last[1]) + (cur[2] - self._last[2])
            if dt > 0:
                self._last_cpu = max(0.0, min(100.0, (1 - di / dt) * 100))
        self._last = cur
        return round(self._last_cpu, 1)

    def mem(self) -> dict:
        m = _MEMSTAT()
        m.dwLength = ctypes.sizeof(m)
        if not self.k32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return {"pct": 0.0, "used": 0, "total": 0}
        return {
            "pct": round(float(m.dwMemoryLoad), 1),
            "used": m.ullTotalPhys - m.ullAvailPhys,
            "total": m.ullTotalPhys,
        }

    def disk(self) -> dict:
        try:
            u = shutil.disk_usage(str(self.root))
            return {"pct": round(u.used / u.total * 100, 1), "used": u.used, "total": u.total}
        except Exception:
            return {"pct": 0.0, "used": 0, "total": 0}

    def uptime(self) -> int:
        try:
            return int(self.k32.GetTickCount64() / 1000)
        except Exception:
            return 0

    def docs(self) -> dict:
        files = words = total = md_bytes = img_bytes = images = 0
        md_files = 0
        docs = self.root / "docs"
        if docs.exists():
            for p in docs.rglob("*"):
                if not p.is_file() or any(part.startswith(".") for part in p.parts):
                    continue
                try:
                    sz = p.stat().st_size
                except OSError:
                    continue
                files += 1
                total += sz
                ext = p.suffix.lower()
                if ext == ".md":
                    md_files += 1
                    md_bytes += sz
                    try:
                        words += len(p.read_text(encoding="utf-8", errors="ignore").split())
                    except OSError:
                        pass
                elif ext in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp", ".ico"):
                    img_bytes += sz
                    images += 1
        return {"files": files, "md": md_files, "words": words, "bytes": total,
                "md_bytes": md_bytes, "img_bytes": img_bytes, "images": images}


def local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"


def local_ips() -> list:
    """本机所有可用的 IPv4，排除回环与自动私有地址。"""
    ips = []
    try:
        for it in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = it[4][0]
            if ip not in ips and not ip.startswith("127.") and not ip.startswith("169.254."):
                ips.append(ip)
    except Exception:
        pass
    main = local_ip()
    if main:
        if main in ips:
            ips.remove(main)
        ips.insert(0, main)
    return ips or ["127.0.0.1"]


def smb_share_exists(name: str) -> bool:
    try:
        ps = ("$s=Get-SmbShare -Name '%s' -ErrorAction SilentlyContinue;"
              "if($s){'yes'}else{'no'}" % name.replace("'", "''"))
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                             capture_output=True, text=True, timeout=12, creationflags=CREATIONFLAGS)
        return out.stdout.strip().lower().endswith("yes")
    except Exception:
        return False


SMB_SETUP_PS = r"""
$ErrorActionPreference = "Stop"
$res = ''
try {
  $name = '__NAME__'
  $path = '__PATH__'
  $user = '__USER__'
  $pass = '__PASS__'
  Set-Service -Name LanmanServer -StartupType Automatic -ErrorAction SilentlyContinue
  Start-Service -Name LanmanServer -ErrorAction SilentlyContinue
  $sh = Get-SmbShare -Name $name -ErrorAction SilentlyContinue
  if ($sh -and $sh.Path -ne $path) {
    Remove-SmbShare -Name $name -Force
    $sh = $null
  }
  if (-not $sh) {
    New-SmbShare -Name $name -Path $path -FullAccess 'Everyone' | Out-Null
  }
  $sec = ConvertTo-SecureString $pass -AsPlainText -Force
  if (-not (Get-LocalUser -Name $user -ErrorAction SilentlyContinue)) {
    New-LocalUser -Name $user -Password $sec -FullName '知识库共享账号' -Description '运维知识库 SMB 共享专用账号' -PasswordNeverExpires -UserMayNotChangePassword | Out-Null
    Add-LocalGroupMember -Group 'Users' -Member $user -ErrorAction SilentlyContinue
  } else {
    Set-LocalUser -Name $user -Password $sec -PasswordNeverExpires $true -ErrorAction SilentlyContinue
    Enable-LocalUser -Name $user -ErrorAction SilentlyContinue
  }
  $acc = "$env:COMPUTERNAME\$user"
  Grant-SmbShareAccess -Name $name -AccountName $acc -AccessRight Full -Force -ErrorAction SilentlyContinue | Out-Null
  & "$env:SystemRoot\System32\icacls.exe" $path /grant "${acc}:(OI)(CI)M" /T /C /Q | Out-Null
  if (-not (Get-NetFirewallRule -DisplayName 'KB Console SMB' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'KB Console SMB' -Direction Inbound -Protocol TCP -LocalPort 445 -Action Allow -Profile Domain,Private | Out-Null
  }
  $res = 'KB_SMB_OK'
} catch {
  $res = 'ERR: ' + $_.Exception.Message
}
$res += ' | 管理员=' + ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
[IO.File]::WriteAllText('__RES__', $res, [Text.Encoding]::UTF8)
"""

SMB_LNK_PS = r"""
$ErrorActionPreference = "Continue"
$res = ''
try {
  $sh = New-Object -ComObject WScript.Shell
  $hta = '__HTA__'
  if ($hta -ne '' -and (Test-Path $hta)) {
    $desk = [Environment]::GetFolderPath('Desktop')
    if ($desk) {
      $sc = $sh.CreateShortcut((Join-Path $desk '运维知识库（共享编辑）.lnk'))
      $sc.TargetPath = "$env:SystemRoot\System32\mshta.exe"
      $sc.Arguments = '"' + $hta + '"'
      $sc.WorkingDirectory = '__ROOT__'
      $sc.Description = '连接知识库共享，用编辑器直接改文档'
      $sc.Save()
    }
  }
  $net = Join-Path $env:APPDATA 'Microsoft\Windows\Network Shortcuts'
  New-Item -ItemType Directory -Force -Path $net | Out-Null
  $sc2 = $sh.CreateShortcut((Join-Path $net ('运维知识库 (__HOST__).lnk')))
  $sc2.TargetPath = '\\__HOST__\__NAME__'
  $sc2.Description = '运维知识库文档共享'
  $sc2.Save()
  $res = 'KB_LNK_OK'
} catch {
  $res = 'ERR: ' + $_.Exception.Message
}
[IO.File]::WriteAllText('__RES__', $res, [Text.Encoding]::UTF8)
"""


# ---------------------------------------------------------------- 历史采样
class History:
    def __init__(self, path: Path):
        self.path = path
        self.points = load_json(path, []) or []
        self.lock = threading.Lock()

    def add(self, pt: dict) -> None:
        with self.lock:
            last = self.points[-1] if self.points else None
            if last and pt["t"] - last["t"] < 30:
                self.points[-1] = pt
            else:
                self.points.append(pt)
            if len(self.points) > HIST_KEEP:
                self.points = self.points[-HIST_KEEP:]
            snap = list(self.points)
        save_json(self.path, snap)

    def range(self, frm: int, to: int, maxpts: int = 600) -> list:
        with self.lock:
            pts = [p for p in self.points if frm <= p["t"] <= to]
        if len(pts) <= maxpts:
            return pts
        step = len(pts) / maxpts
        out = []
        for i in range(maxpts):
            bucket = pts[int(i * step): int((i + 1) * step)] or [pts[min(len(pts) - 1, int(i * step))]]
            row = {"t": bucket[-1]["t"]}
            for k in ("d", "b", "i", "x", "s", "n", "u", "c", "m"):
                vals = [p.get(k) for p in bucket if isinstance(p.get(k), (int, float))]
                row[k] = max(vals) if k in ("b", "i", "x") and vals else (
                    round(sum(vals) / len(vals), 2) if vals else 0)
            out.append(row)
        return out


# ---------------------------------------------------------------- 静态站点
def make_static_handler(directory: Path):
    class Handler(SimpleHTTPRequestHandler):
        server_version = "KBSite/" + APP_VER

        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(directory), **kw)

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            # 注意：self.path 还是 URL 编码的（中文目录是 %E8%AF%AD…），
            # 直接拿去拼文件系统路径永远不存在，之前会把所有中文目录下的图片/附件
            # 都吞成首页 HTML，表现就是正文里的图片全部裂开。
            parsed = urllib.parse.urlparse(self.path)
            rel = urllib.parse.unquote(parsed.path).lstrip("/")
            try:
                exists = (directory / rel).exists() if rel else True
            except OSError:
                exists = False
            if not exists:
                cand = directory / "404.html"
                self.path = "/404.html" if cand.exists() else "/index.html"
            return super().do_GET()

    return Handler


def start_static(port: int, directory: Path) -> ThreadingHTTPServer | None:
    handler = make_static_handler(directory)
    for p in range(port, port + 20):
        try:
            srv = ThreadingHTTPServer(("0.0.0.0", p), handler)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            log(f"站点已启动 http://0.0.0.0:{p}  <- {directory}")
            return srv
        except OSError as e:
            log(f"端口 {p} 被占用：{e}")
    return None


# ---------------------------------------------------------------- 管理面板
class Panel:
    def __init__(self):
        self.cfg = cfg_get()
        self.token_line = ensure_token()
        self.metrics = Metrics(ROOT)
        self.hist = History(HIST)
        self.started = time.time()
        self.smb_cache = (0.0, False)
        self.autopush_last = ""
        self.last_build = {"skipped": False, "changed": [], "fingerprint": ""}
        self.yuque = Yuque(self)
        self.wx = {"album": WxTask(self, "album"), "articles": WxTask(self, "articles")}

    # -- 服务状态
    def smb_state(self) -> bool:
        ts, val = self.smb_cache
        if time.time() - ts < 30:
            return val
        val = smb_share_exists(self.cfg.get("smb_name", "KB"))
        self.smb_cache = (time.time(), val)
        return val

    def mkdocs_ready(self) -> bool:
        if shutil.which("mkdocs"):
            return True
        try:
            import mkdocs  # noqa: F401
            return True
        except Exception:
            return False

    def status(self) -> dict:
        m = self.metrics
        cpu, mem, disk, docs = m.cpu(), m.mem(), m.disk(), m.docs()
        services = [
            {"name": "知识库站点", "unit": "kb-site (:%d)" % self.cfg["site_port"], "ok": self.site_ok},
            {"name": "管理面板", "unit": "kb-admin (:%d)" % self.cfg["admin_port"], "ok": True},
            {"name": "自动发布", "unit": "kb-autopush", "ok": bool(self.cfg.get("autopush"))},
            {"name": "SMB 共享", "unit": "\\\\%s\\%s" % (local_ip(), self.cfg.get("smb_name", "KB")),
             "ok": self.smb_state()},
            {"name": "MkDocs 构建", "unit": "mkdocs-material", "ok": self.mkdocs_ready()},
        ]
        ok = sum(1 for s in services if s["ok"])
        try:
            raw = TOKEN.read_text(encoding="utf-8-sig").strip()
        except Exception:
            raw = "admin:"
        user, _, pwd = raw.partition(":")
        ip = local_ip()
        return {
            "host": {
                "cpu": cpu, "mem_pct": mem["pct"], "mem_used": mem["used"], "mem_total": mem["total"],
                "disk_pct": disk["pct"], "disk_used": disk["used"], "disk_total": disk["total"],
                "uptime": m.uptime(), "ip": local_ip(), "host": socket.gethostname(),
                "os": "Windows " + platform_release(),
            },
            "docs": docs,
            "services": services,
            "svc_ok": ok, "svc_total": len(services),
            "history": {"points": len(self.hist.points),
                        "span": round((self.hist.points[-1]["t"] - self.hist.points[0]["t"]) / 3600, 2)
                        if self.hist.points else 0},
            "cfg": {k: self.cfg[k] for k in ("site_port", "admin_port", "range", "autopush", "custom")},
            "access": {
                "site": "http://%s:%d/" % (ip, self.cfg["site_port"]),
                "site_local": "http://127.0.0.1:%d/" % self.cfg["site_port"],
                "admin": "http://%s:%d/" % (ip, self.cfg["admin_port"]),
                "admin_local": "http://127.0.0.1:%d/" % self.cfg["admin_port"],
                "user": user or "admin",
                "password": pwd,
            },
            "ver": APP_VER, "root": str(ROOT),
            "autopush_last": self.autopush_last,
        }

    site_ok = False

    def _info_smb(self) -> list:
        s = self.smb_info()
        if not s["exists"]:
            return ["SMB 共享：（未启用；在面板「设置」点「创建 / 修复共享」）",
                    "SMB 账号：%s" % s["user"], "SMB 密码：%s" % (s["pass"] or "")]
        return [
            "SMB 共享：%s" % s["unc"],
            "SMB 账号：%s" % s["user"],
            "SMB 密码：%s" % s["pass"],
            "连接向导：双击本目录「连接知识库共享.hta」",
            "其他电脑：把「连接知识库共享.hta」拷过去双击，选「其他服务器」填上面的 IP 与账号密码",
        ]

    # -- 安装信息（地址、账号、常用操作），写到安装目录并供面板下载
    def info_text(self) -> str:
        ip = local_ip()
        sp, ap = int(self.cfg["site_port"]), int(self.cfg["admin_port"])
        user, _, pwd = self.token_line.partition(":")
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        return "\n".join([
            "运维知识库控制台 v%s — 安装信息" % APP_VER,
            "生成时间：%s" % now,
            "安装目录：%s" % ROOT,
            "",
            "【访问地址】",
            "知识库站点（本机）    http://127.0.0.1:%d/" % sp,
            "知识库站点（局域网）  http://%s:%d/" % (ip, sp),
            "管理面板（本机）      http://127.0.0.1:%d/" % ap,
            "管理面板（局域网）    http://%s:%d/" % (ip, ap),
            "账号：%s" % (user or "admin"),
            "密码：%s" % pwd,
            "密码文件：%s" % TOKEN,
            "",
            "【SMB 共享（局域网直接编辑文档）】",
        ] + self._info_smb() + [
            "",
            "【常用操作】",
            "启动 / 打开面板：桌面「运维知识库」快捷方式，或任务栏右下角托盘右键",
            "重建站点：托盘右键 → 重建站点",
            "卸载：解压目录 install.bat 选 5，或直接运行 uninstall.ps1",
            "日志：%s" % LOG,
            "手册：%s\\manual\\01-安装.md" % ROOT,
            "",
            "【目录】",
            "docs\\ 文档    site\\ 构建产物    data\\ 配置与历史    runtime\\ Python 运行时",
            "",
            "本文件由程序自动生成，端口或密码变化后会同步更新。",
        ]) + "\n"

    def write_info(self) -> None:
        try:
            (ROOT / "安装信息.txt").write_text(self.info_text(), encoding="utf-8-sig")
        except Exception as e:
            log("写安装信息失败 %r" % e)

    # -- 采样
    def sample_once(self) -> dict:
        st = self.status()
        h, d = st["host"], st["docs"]
        pt = {"t": int(time.time()), "d": d["files"], "b": d["bytes"], "i": d["img_bytes"],
              "x": d["md_bytes"], "s": st["svc_ok"], "n": st["svc_total"],
              "u": h["disk_pct"], "c": h["cpu"], "m": h["mem_pct"]}
        self.hist.add(pt)
        return pt

    def sampler(self):
        while True:
            try:
                self.sample_once()
            except Exception as e:
                log("采样失败：%r" % (e,))
            time.sleep(SAMPLE_EVERY)

    # -- 自动发布
    def autopush_loop(self):
        while True:
            try:
                if self.cfg.get("autopush") and (ROOT / ".git").exists():
                    self.git_publish(False)
            except Exception as e:
                log("自动发布异常：%r" % (e,))
            time.sleep(max(60, int(self.cfg.get("autopush_interval", 300))))

    def git_publish(self, force: bool) -> tuple[bool, str]:
        if not shutil.which("git"):
            self.autopush_last = "未安装 git"
            return False, "未检测到 git，请先安装 Git for Windows"
        cmds = [
            ["git", "add", "-A"],
            ["git", "commit", "-m", "auto: %s 自动同步" % time.strftime("%Y-%m-%d %H:%M:%S")],
        ]
        out = []
        for c in cmds:
            r = subprocess.run(c, cwd=str(ROOT), capture_output=True, text=True, timeout=120,
                               creationflags=CREATIONFLAGS)
            out.append((r.stdout + r.stderr).strip())
            if c[1] == "commit" and r.returncode != 0 and "nothing to commit" in (r.stdout + r.stderr):
                self.autopush_last = "无改动"
                return True, "无改动"
        branch = self.cfg.get("autopush_branch") or ""
        push = ["git", "push", self.cfg.get("autopush_remote", "origin")]
        if branch:
            push.append(branch)
        r = subprocess.run(push, cwd=str(ROOT), capture_output=True, text=True, timeout=300,
                           creationflags=CREATIONFLAGS)
        ok = r.returncode == 0
        self.autopush_last = time.strftime("%m-%d %H:%M") + (" 成功" if ok else " 失败")
        log("auto push %s: %s" % ("OK" if ok else "FAIL", (r.stdout + r.stderr).strip()[:300]))
        return ok, (r.stdout + r.stderr).strip()[:2000]

    def rebuild(self, force: bool = False) -> tuple[bool, str]:
        """构建站点。内容没变就直接跳过——靠 md5 清单判，不靠时间戳。"""
        self.last_build = {"skipped": False, "changed": [], "fingerprint": ""}
        try:
            fp, detail = site_fingerprint()
        except Exception as e:
            fp, detail = "", {"skip": "指纹算不出来（%r），这次照常全量构建" % (e,)}
        in_sync = fp and BUILD_HASH.is_file() and (SITE / "index.html").is_file()
        if in_sync:
            try:
                old = json.loads(BUILD_HASH.read_text(encoding="utf-8"))
            except Exception:
                old = {}
            if not force and fp == old.get("hash"):
                self.last_build = {"skipped": True, "changed": [], "fingerprint": fp}
                msg = ("内容没变化（上次构建 %s，docs %s 个文件），这次跳过，0 秒返回"
                       % (old.get("time", "?"), old.get("files", "?")))
                log("rebuild 跳过：%s" % msg)
                return True, msg
            if not force:
                self.last_build["changed"] = changed_since(old.get("paths") or {}, detail.get("paths") or {})
        py = sys.executable
        cmd = [py, "-m", "mkdocs", "build", "--clean"]
        blog = DATA / "_build.log"
        ok, txt = False, ""
        try:
            # 输出走文件而不是管道：无控制台的进程里管道缓冲容易卡死甚至带崩面板
            with open(blog, "w", encoding="utf-8", errors="ignore") as f:
                r = subprocess.run(cmd, cwd=str(ROOT), stdout=f,
                                   stderr=subprocess.STDOUT, timeout=600,
                                   creationflags=CREATIONFLAGS)
            ok = r.returncode == 0
            txt = blog.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            ok, txt = False, "构建异常：%r" % (e,)
        if ok and fp:
            try:
                BUILD_HASH.write_text(json.dumps({
                    "hash": fp, "paths": detail.get("paths") or {},
                    "files": detail.get("files", 0),
                    "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                }, ensure_ascii=False), encoding="utf-8")
            except Exception:
                pass
        log("rebuild %s" % ("OK" if ok else "FAIL"))
        return ok, txt.strip()[-4000:]

    def smb_conf(self) -> dict:
        d = {
            "name": self.cfg.get("smb_name", "KB"),
            "user": self.cfg.get("smb_user", "KBUser"),
            "pass": "",
            "ok": False,
        }
        try:
            if SMB_JSON.exists():
                d.update(json.loads(SMB_JSON.read_text(encoding="utf-8")))
        except Exception:
            pass
        return d

    def smb_info(self) -> dict:
        """给前端和连接向导用的共享信息。"""
        conf = self.smb_conf()
        ips = local_ips()
        hta = SMB_HTA
        return {
            "enabled": bool(self.cfg.get("smb_enabled")),
            "name": conf.get("name") or "KB",
            "user": conf.get("user") or "KBUser",
            "pass": conf.get("pass") or "",
            "path": conf.get("path") or str(ROOT / "docs"),
            "host": ips[0],
            "ips": ips,
            "exists": self.smb_state() if os.name == "nt" else False,
            "client": str(hta) if hta.exists() else "",
            "unc": "\\\\%s\\%s" % (ips[0], conf.get("name") or "KB"),
        }

    def smb_apply(self, enable: bool = True) -> tuple[bool, str]:
        conf = self.smb_conf()
        name = re.sub(r"[^0-9A-Za-z_\-]", "", str(conf.get("name") or "KB")) or "KB"
        user = re.sub(r"[^0-9A-Za-z_\-]", "", str(conf.get("user") or "KBUser")) or "KBUser"
        pwd = str(conf.get("pass") or "")
        path = str(ROOT / "docs")

        if not enable:
            ps = ("if(Get-SmbShare -Name '%s' -ErrorAction SilentlyContinue){"
                  "Remove-SmbShare -Name '%s' -Force};'ok'" % (name, name))
            r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                               capture_output=True, text=True, timeout=60, creationflags=CREATIONFLAGS)
            self.smb_cache = (0.0, False)
            ok = "ok" in (r.stdout or "")
            if ok:
                conf["ok"] = False
                self._smb_save(conf)
                return True, "已关闭共享（账号保留，下次开启沿用同一密码）"
            return False, ((r.stdout or "") + (r.stderr or "")).strip()[:600]

        if not pwd:
            pwd = "".join(secrets.choice("abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789")
                          for _ in range(14))

        ps = (SMB_SETUP_PS
              .replace("__NAME__", name)
              .replace("__USER__", user)
              .replace("__PASS__", pwd)
              .replace("__PATH__", path.replace("'", "''"))
              .replace("__RES__", str(SMB_RESULT).replace("'", "''")))
        try:
            SMB_RESULT.unlink()
        except Exception:
            pass
        try:
            subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                            "-Command", ps], capture_output=True, text=True, timeout=180,
                           creationflags=CREATIONFLAGS)
            out = SMB_RESULT.read_text(encoding="utf-8-sig").strip() if SMB_RESULT.exists() else ""
            if not out:
                out = "PowerShell 没有返回结果（可能被杀毒拦截）"
        except Exception as e:
            out = "ERR: %s" % e
        ok = "KB_SMB_OK" in out
        is_admin = "管理员=True" in out
        if "| 管理员=" in out:
            out = out.split("| 管理员=")[0].strip()

        ips = local_ips()
        conf.update({"name": name, "user": user, "pass": pwd, "path": path,
                     "host": ips[0] if ips else "", "ok": ok,
                     "at": time.strftime("%Y-%m-%d %H:%M:%S")})
        self._smb_save(conf)
        self.smb_cache = (time.time(), True) if ok else (0.0, False)

        if ok:
            self.smb_shortcuts(quiet=True)
            return True, "共享已就绪：\\\\%s\\%s（账号 %s）" % (ips[0] if ips else "", name, user)
        if not is_admin or "拒绝访问" in out or "Access is denied" in out:
            out = "需要以管理员身份运行控制台才能创建共享（关掉托盘图标，右键以管理员重启后，在设置里点「创建 / 修复共享」）"
        return False, out[:800] or "创建失败"

    def _smb_save(self, conf: dict) -> None:
        try:
            DATA.mkdir(parents=True, exist_ok=True)
            SMB_JSON.write_text(json.dumps(conf, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    def smb_ensure(self) -> None:
        """启动时补一次共享（升级后共享被删、换了路径都会走到这）。"""
        try:
            time.sleep(3)
            if self.smb_state():
                if not SMB_JSON.exists():
                    self.smb_apply(True)
                return
            ok, msg = self.smb_apply(True)
            log("自动修复 SMB：%s %s" % ("OK" if ok else "FAIL", msg[:120]))
        except Exception as e:
            log("自动修复 SMB 出错 %r" % (e,))

    def smb_shortcuts(self, quiet: bool = False) -> tuple[bool, str]:
        """桌面「共享编辑」快捷方式 + 此电脑→网络位置里的共享入口。"""
        info = self.smb_info()
        hta = info["client"]
        host = info["host"]
        name = info["name"]
        if os.name != "nt":
            return False, "仅 Windows 支持"
        ps = (SMB_LNK_PS
              .replace("__HTA__", hta.replace("'", "''"))
              .replace("__ROOT__", str(ROOT).replace("'", "''"))
              .replace("__HOST__", host or "127.0.0.1")
              .replace("__NAME__", name)
              .replace("__RES__", str(SMB_RESULT).replace("'", "''")))
        try:
            SMB_RESULT.unlink()
        except Exception:
            pass
        try:
            subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                           capture_output=True, text=True, timeout=60, creationflags=CREATIONFLAGS)
            out = SMB_RESULT.read_text(encoding="utf-8-sig").strip() if SMB_RESULT.exists() else ""
        except Exception as e:
            return False, str(e)
        ok = "KB_LNK_OK" in out
        if not quiet:
            log("smb shortcuts %s" % ("OK" if ok else "FAIL"))
        return ok, ("桌面与网络位置入口已更新" if ok else out[:400])

    def open_client(self) -> tuple[bool, str]:
        hta = SMB_HTA
        if not hta.exists():
            return False, "找不到连接向导文件：%s" % hta
        try:
            subprocess.Popen(["mshta.exe", str(hta)], creationflags=CREATIONFLAGS)
            return True, "已打开连接向导"
        except Exception as e:
            return False, str(e)


# ---------------------------------------------------------------- 语雀同步
YUQUE_STAGE = ROOT / "yuque"
YUQUE_HIST = DATA / "yuque.json"
YUQUE_LOG = DATA / "yuque.log"
YUQUE_REPO = "rainayom/yuque-md"
VENDOR = Path(__file__).resolve().parent / "vendor"
YUQUE_PY = VENDOR / "yuque_md.py"


class Yuque:
    """把 rainayom/yuque-md 的 yuque_md.py 跑成后台子进程，输出实时喂给网页。

    流程：下载到 yuque/<时间戳>/ 暂存 → 复制进 docs/<目标> → 可选重建站点。
    """

    MAX_LINES = 4000

    def __init__(self, panel: "Panel"):
        self.panel = panel
        self.proc = None
        self.lines = []
        self.phase = ""
        self.state = "idle"
        self.stat = {"done": 0, "total": 0, "ok": 0, "skip": 0, "fail": 0}
        self.task = {}
        self.result = {}
        self.t0 = 0.0
        self.t1 = 0.0
        self._stopping = False
        self._lock = threading.Lock()

    # ---- 状态与输出
    def running(self) -> bool:
        return self.state in ("running", "syncing", "building")

    def emit(self, line: str) -> None:
        line = (line or "").rstrip("\r\n")
        if not line.strip():
            return
        with self._lock:
            self.lines.append(line)
            if len(self.lines) > self.MAX_LINES:
                self.lines = self.lines[-self.MAX_LINES:]
        self._parse(line)
        try:
            with open(YUQUE_LOG, "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S") + "  " + line + "\n")
        except Exception:
            pass

    def _parse(self, line: str) -> None:
        m = re.search(r"\[(\d)/(\d)\]\s*(.*)$", line)
        if m and m.group(2) == "4":
            self.phase = {1: "读取页面", 2: "解析目录", 3: "下载文档", 4: "收尾"}.get(
                int(m.group(1)), self.phase)
        m = re.search(r"共\s*(\d+)\s*篇", line)
        if m:
            self.stat["total"] = int(m.group(1))
        m = re.match(r"\s{2,}\[(\d+)/(\d+)\]\s*(.+)$", line)
        if m:
            self.stat["done"] = int(m.group(1))
            self.stat["total"] = int(m.group(2))
            tail = m.group(3)
            if tail.startswith("OK"):
                self.stat["ok"] += 1
            elif tail.startswith("跳过"):
                self.stat["skip"] += 1
            elif tail.startswith("失败"):
                self.stat["fail"] += 1
        m = re.search(r"完成：成功 (\d+)，跳过 (\d+)，失败 (\d+)", line)
        if m:
            self.stat["ok"], self.stat["skip"], self.stat["fail"] = [int(x) for x in m.groups()]

    def vendor_info(self) -> dict:
        ver = ""
        try:
            head = YUQUE_PY.read_text(encoding="utf-8", errors="replace")[:4000]
            m = re.search(r'__version__\s*=\s*"([^"]+)"', head)
            ver = m.group(1) if m else ""
        except Exception:
            pass
        return {"path": str(YUQUE_PY), "exists": YUQUE_PY.exists(), "ver": ver,
                "repo": YUQUE_REPO,
                "size": YUQUE_PY.stat().st_size if YUQUE_PY.exists() else 0}

    def history(self) -> list:
        h = load_json(YUQUE_HIST, []) or []
        return list(reversed(h[-20:]))

    def _push_hist(self, rec: dict) -> None:
        h = load_json(YUQUE_HIST, []) or []
        h.append(rec)
        save_json(YUQUE_HIST, h[-80:])

    def snapshot(self, offset: int = 0) -> dict:
        with self._lock:
            total = len(self.lines)
            lines = self.lines[offset:] if 0 <= offset < total else ([] if offset else list(self.lines))
        end = self.t1 or (time.time() if self.t0 else 0)
        return {"lines": lines, "next": total, "running": self.running(), "state": self.state,
                "phase": self.phase, "stat": self.stat, "task": self.task, "result": self.result,
                "elapsed": int(end - self.t0) if self.t0 else 0,
                "history": self.history(), "vendor": self.vendor_info()}

    # ---- 启动 / 停止
    def start(self, b: dict) -> dict:
        if self.running():
            return {"error": "已有下载任务在跑，先点「停止」"}
        url = str(b.get("url") or "").strip().split("#")[0].split("?")[0].rstrip("/")
        if not re.match(r"^https?://([\w-]+\.)*yuque\.com/", url):
            return {"error": "请填语雀网址，例如 https://www.yuque.com/用户名/知识库"}
        if not YUQUE_PY.exists():
            return {"error": "缺少下载器 app\\vendor\\yuque_md.py，点「更新下载器」或重装"}
        target = str(b.get("target") or "").strip().strip("/\\")
        if ".." in target.replace("\\", "/").split("/"):
            return {"error": "目标目录非法"}
        try:
            workers = max(1, min(16, int(b.get("workers") or 4)))
        except Exception:
            workers = 4
        stage = YUQUE_STAGE / time.strftime("%Y%m%d-%H%M%S")
        try:
            stage.mkdir(parents=True, exist_ok=True)
            olds = sorted([p for p in YUQUE_STAGE.iterdir() if p.is_dir()], key=lambda p: p.name)
            for p in olds[:-4]:
                shutil.rmtree(p, ignore_errors=True)
        except Exception as e:
            return {"error": "无法创建暂存目录：%r" % (e,)}
        cmd = [sys.executable, "-u", str(YUQUE_PY), url, str(stage), "--workers", str(workers)]
        if not b.get("images", True):
            cmd.append("--remote")
        if b.get("force"):
            cmd.append("--force")
        if b.get("all"):
            cmd.append("--all")

        with self._lock:
            self.lines = []
        self.stat = {"done": 0, "total": 0, "ok": 0, "skip": 0, "fail": 0}
        self.phase = "启动"
        self.state = "running"
        self.result = {}
        self.t0, self.t1 = time.time(), 0.0
        self._stopping = False
        self.task = {"url": url, "target": target, "stage": str(stage),
                     "sync": bool(b.get("sync", True)), "rebuild": bool(b.get("rebuild", True)),
                     "images": bool(b.get("images", True)), "all": bool(b.get("all")),
                     "force": bool(b.get("force")), "workers": workers,
                     "started": time.strftime("%Y-%m-%d %H:%M:%S")}
        log("语雀同步开始：%s" % url)
        self.emit("== 语雀同步 ==")
        self.emit("网址: " + url)
        self.emit("暂存: " + str(stage))
        self.emit("命令: yuque_md.py " + " ".join(cmd[3:]))
        try:
            self.proc = subprocess.Popen(
                cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", bufsize=1,
                creationflags=CREATIONFLAGS)
        except Exception as e:
            self.state = "fail"
            self.emit("启动失败：%r" % (e,))
            return {"error": "启动失败：%r" % (e,)}
        threading.Thread(target=self._reader, args=(self.proc,), daemon=True).start()
        return {"ok": True, "stage": str(stage), "pid": self.proc.pid}

    def stop(self) -> dict:
        if not self.running():
            return {"error": "没有在跑的任务"}
        self._stopping = True
        pid = self.proc.pid
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                               capture_output=True, timeout=20, creationflags=CREATIONFLAGS)
            else:
                self.proc.terminate()
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass
        self.emit("!! 已请求停止（pid %d）" % pid)
        return {"ok": True}

    def _reader(self, proc) -> None:
        try:
            for line in proc.stdout:
                self.emit(line)
        except Exception as e:
            self.emit("读取输出失败：%r" % (e,))
        code = proc.wait()
        self.t1 = time.time()
        if self._stopping:
            self.state = "stopped"
        elif code == 0:
            self.state = "syncing"
        else:
            self.state = "fail"
        rec = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "url": self.task.get("url", ""),
               "target": "", "md": 0, "img": 0, "state": self.state,
               "ok": self.stat["ok"], "skip": self.stat["skip"], "fail": self.stat["fail"],
               "secs": int(self.t1 - self.t0), "rebuilt": False}
        if code == 0 and not self._stopping:
            if self.task.get("sync"):
                self.state = "syncing"
                ok, msg, info = self.sync(Path(self.task["stage"]), self.task.get("target", ""))
                self.result.update({"sync_ok": ok, "sync_msg": msg, **info})
                if ok:
                    rec.update({"md": info.get("md", 0), "img": info.get("img", 0),
                                "target": info.get("dest", "")})
            if self.task.get("rebuild") and self.result.get("sync_ok", True):
                self.state = "building"
                self.emit("[build] 重建站点…")
                ok2, out2 = self.panel.rebuild()
                self.emit("[build] " + ("完成" if ok2 else "失败"))
                if not ok2:
                    for ln in (out2 or "").splitlines()[-8:]:
                        self.emit("  " + ln)
                rec["rebuilt"] = bool(ok2)
                self.result["rebuilt"] = ok2
            self.state = "done"
        self.result["code"] = code
        self.t1 = time.time()
        rec["state"] = self.state
        rec["secs"] = int(self.t1 - self.t0)
        self.emit("== 结束：%s，用时 %d 秒 ==" % (
            {"done": "成功", "fail": "失败", "stopped": "已停止"}.get(self.state, self.state),
            int(self.t1 - self.t0)))
        try:
            self._push_hist(rec)
        except Exception:
            pass
        log("语雀同步结束：%s，成功 %d / 失败 %d" % (self.state, self.stat["ok"], self.stat["fail"]))

    # ---- 同步到知识库
    def sync(self, stage: Path, target: str) -> tuple:
        if not stage.exists():
            return False, "暂存目录不存在", {}
        items = [p for p in stage.iterdir() if p.name != "_未下载清单.md"]
        if not items:
            return False, "没有下载到任何文件", {}
        if len(items) == 1 and items[0].is_dir():
            src, name = items[0], items[0].name
        else:
            src, name = stage, (target or "语雀下载")
        # 默认落 待归档，先攒着，看过再一键挪进知识库（存储页「待归档」那块能改能发）
        sub = (target or ("待归档/语雀下载/" + name)).replace("\\", "/").strip("/")
        dest = (DOCS / sub).resolve()
        if DOCS.resolve() not in dest.parents and dest != DOCS.resolve():
            return False, "目标目录越界", {}
        md = img = 0
        for root, _dirs, files in os.walk(src):
            rel = Path(root).relative_to(src)
            (dest / rel).mkdir(parents=True, exist_ok=True)
            for f in files:
                try:
                    shutil.copy2(Path(root) / f, dest / rel / f)
                except Exception:
                    continue
                low = f.lower()
                if low.endswith(".md"):
                    md += 1
                elif low.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp")):
                    img += 1
        self.emit("[sync] 已同步 %d 篇 / %d 张图 → docs/%s" % (md, img, sub))
        # 语雀库根正文是 README.md，站点目录需要 index.md 才有入口页
        try:
            readme = dest / "README.md"
            if readme.is_file():
                shutil.copyfile(readme, dest / "index.md")
        except Exception:
            pass
        # 图片按「同级 .assets」写，站点按目录 URL 渲染，这里统一目录化避免多一层 404
        try:
            nz = normalize_docs(dest)
            if nz["moved"] or nz["fixed"]:
                self.emit("[sync] 目录化 %d 篇，图片路径修正 %d 篇" % (nz["moved"], nz["fixed"]))
        except Exception as e:
            self.emit("[sync] 目录化失败：%r" % (e,))
        return True, "已同步到 docs/%s" % sub, {"md": md, "img": img, "dest": sub}

    # ---- 更新下载器
    def update_vendor(self) -> dict:
        url = "https://codeload.github.com/%s/zip/refs/heads/main" % YUQUE_REPO
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kbpanel"})
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
        except Exception as e:
            return {"error": "下载失败（需要联网）：%r" % (e,)}
        tmp = DATA / "_vendor.zip"
        tmp.write_bytes(raw)
        try:
            with zipfile.ZipFile(tmp) as z:
                name = next((n for n in z.namelist() if n.endswith("/yuque_md.py")), "")
                if not name:
                    return {"error": "压缩包里没找到 yuque_md.py"}
                VENDOR.mkdir(parents=True, exist_ok=True)
                YUQUE_PY.write_bytes(z.read(name))
        except Exception as e:
            return {"error": "解包失败：%r" % (e,)}
        finally:
            try:
                tmp.unlink()
            except Exception:
                pass
        log("语雀下载器已更新")
        return {"ok": True, "vendor": self.vendor_info()}


# ---------------------------------------------------------------- 微信下载（专辑 / 单篇）
WX_ALBUM_DEFAULT = "待归档/微信专辑"
WX_ART_DEFAULT = "待归档/微信文章"


def count_articles(root: Path, nested_only: bool = False) -> int:
    """统计 root 下 .md 篇数；nested_only 只看下一级目录里的（专辑模式）。"""
    n = 0
    base = Path(root)
    try:
        for p in base.rglob("*.md"):
            if nested_only and p.parent == base:
                continue
            n += 1
    except Exception:
        return n
    return n


class WxTask:
    """把 vendor 里的两个微信下载器跑成后台子进程，输出实时喂给网页。

    album    : 公众号「专辑」整本 → docs/<目标>/<专辑名>/index.md + 001-xxx.md + 001-xxx/图片
    articles : 单篇 / 多篇链接 → docs/<目标>/<标题>/index.md
    """

    MAX_LINES = 4000

    def __init__(self, panel: "Panel", kind: str):
        self.panel = panel
        self.kind = kind            # album | articles
        self.proc = None
        self.lines = []
        self.phase = ""
        self.state = "idle"
        self.stat = {"done": 0, "total": 0, "ok": 0, "fail": 0}
        self.task = {}
        self.result = {}
        self.t0 = 0.0
        self.t1 = 0.0
        self._stopping = False
        self._lock = threading.Lock()
        self.script = VENDOR / ("wechat_album.py" if kind == "album" else "wechat_md.py")
        self.hist_file = DATA / ("wechat_%s.json" % kind)
        self.log_file = DATA / ("wechat_%s.log" % kind)

    # ---- 状态与输出
    def running(self) -> bool:
        return self.state in ("running", "building")

    def emit(self, line: str) -> None:
        line = (line or "").rstrip("\r\n")
        if not line.strip():
            return
        with self._lock:
            self.lines.append(line)
            if len(self.lines) > self.MAX_LINES:
                self.lines = self.lines[-self.MAX_LINES:]
        self._parse(line)
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S") + "  " + line + "\n")
        except Exception:
            pass

    def _parse(self, line: str) -> None:
        s = line.strip()
        m = re.search(r"专辑：(.+?) ｜ 公众号：(.+?) ｜ 共 (\d+) 篇", s)
        if m:
            self.task["album"] = m.group(1).strip()
            self.task["nickname"] = m.group(2).strip()
            self.stat["total"] = int(m.group(3))
            self.phase = "读取目录"
        m = re.match(r"\[3/4\]\s*\((\d+)/(\d+)\)", s)
        if m:
            self.stat["done"] = int(m.group(1))
            self.stat["total"] = int(m.group(2))
            self.phase = "下载文章"
        m = re.match(r"\[(\d)/(\d)\]", s)
        if m and self.kind == "album":
            self.phase = {1: "读取专辑目录", 2: "准备下载", 3: "下载文章", 4: "写目录主页"}.get(
                int(m.group(1)), self.phase)
        m = re.match(r"OK\s+(\{.*\})\s*$", s)
        if m:
            try:
                d = json.loads(m.group(1))
            except Exception:
                return
            if self.kind == "album":
                self.result.update({k: d.get(k) for k in ("album", "total", "have", "ok", "fail", "words", "images")})
                self.stat["total"] = int(d.get("total") or self.stat["total"] or 0)
                self.stat["ok"] = int(d.get("ok") or 0)
                self.stat["fail"] = int(d.get("fail") or 0)
            else:
                self.result.update({"title": d.get("title"), "words": d.get("words"),
                                    "images": d.get("images")})
                self.stat["ok"] += 1

    def vendor_info(self) -> dict:
        files = [self.script]
        if self.kind == "album":
            files.append(VENDOR / "wechat_md.py")
        files.append(VENDOR / "doc_clean.py")
        miss = [f.name for f in files if not f.exists()]
        return {"path": str(self.script), "exists": self.script.exists(), "miss": miss,
                "size": self.script.stat().st_size if self.script.exists() else 0}

    def history(self) -> list:
        h = load_json(self.hist_file, []) or []
        return list(reversed(h[-20:]))

    def _push_hist(self, rec: dict) -> None:
        h = load_json(self.hist_file, []) or []
        h.append(rec)
        save_json(self.hist_file, h[-80:])

    def snapshot(self, offset: int = 0) -> dict:
        with self._lock:
            total = len(self.lines)
            lines = self.lines[offset:] if 0 <= offset < total else ([] if offset else list(self.lines))
        end = self.t1 or (time.time() if self.t0 else 0)
        return {"kind": self.kind, "lines": lines, "next": total, "running": self.running(),
                "state": self.state, "phase": self.phase, "stat": self.stat, "task": self.task,
                "result": self.result, "elapsed": int(end - self.t0) if self.t0 else 0,
                "history": self.history(), "vendor": self.vendor_info()}

    def clear(self) -> dict:
        if self.running():
            return {"error": "任务还在跑，等它结束再清"}
        with self._lock:
            self.lines = []
        self.stat = {"done": 0, "total": 0, "ok": 0, "fail": 0}
        self.phase = ""
        self.result = {}
        self.task = {}
        self.state = "idle"
        self.t0 = self.t1 = 0.0
        return {"ok": True}

    # ---- 启动 / 停止
    def start(self, b: dict) -> dict:
        if self.running():
            return {"error": "上一个任务还没跑完，先点「停止」或等它结束"}
        if not self.script.exists():
            return {"error": "缺少下载器 app\\vendor\\%s，重装或从仓库补回" % self.script.name}

        if self.kind == "album":
            url = str(b.get("url") or "").strip()
            if not re.match(r"^https?://mp\.weixin\.qq\.com/\S+", url):
                return {"error": "请粘公众号专辑链接（mp.weixin.qq.com，地址里要带 album_id）"}
            if "album_id=" not in url:
                return {"error": "这是单篇文章链接；专辑链接里要有 album_id（公众号「专辑」页面复制）"}
            dest = str(b.get("dest") or "").strip() or WX_ALBUM_DEFAULT
            total = 0
            urls = []
        else:
            urls = [x for x in re.split(r"[\s,，]+", str(b.get("urls") or "")) if x]
            if not urls:
                return {"error": "先粘公众号文章链接，一行一个"}
            if len(urls) > 20:
                return {"error": "一次最多 20 篇"}
            bad = [u for u in urls if not re.match(r"^https?://mp\.weixin\.qq\.com/\S+", u)]
            if bad:
                return {"error": "不是公众号文章链接：%s" % bad[0][:90]}
            dest = str(b.get("dest") or "").strip() or WX_ART_DEFAULT
            url = urls[0]
            total = len(urls)

        rel = dest.replace("\\", "/").strip("/")
        if ".." in rel.split("/"):
            return {"error": "目标目录非法"}
        target = (DOCS / rel).resolve()
        if target != DOCS.resolve() and DOCS.resolve() not in target.parents:
            return {"error": "目标目录越界"}
        try:
            target.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            return {"error": "无法创建目录：%r" % (e,)}

        cmd = [sys.executable, "-u", str(self.script)]
        if self.kind == "album":
            cmd += [url, str(target), "--delay", "1.2"]

        with self._lock:
            self.lines = []
        self.stat = {"done": 0, "total": total, "ok": 0, "fail": 0}
        self.phase = "启动"
        self.state = "running"
        self.result = {}
        self.t0, self.t1 = time.time(), 0.0
        self._stopping = False
        self.task = {"url": url, "urls": urls, "dest": rel, "target": str(target),
                     "rebuild": bool(b.get("rebuild", True)),
                     "started": time.strftime("%Y-%m-%d %H:%M:%S")}
        log("微信下载开始（%s）：%s" % (self.kind, url))
        threading.Thread(target=self._run, args=(cmd,), daemon=True).start()
        return {"ok": True, "started": True, "dest": rel, "total": total}

    def stop(self) -> dict:
        if not self.running():
            return {"error": "没有在跑的任务"}
        self._stopping = True
        pid = getattr(self.proc, "pid", None)
        if pid:
            try:
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                               capture_output=True, timeout=20, creationflags=CREATIONFLAGS)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
        self.emit("!! 已请求停止（pid %s）" % pid)
        return {"ok": True}

    def _pump(self, cmd: list) -> int:
        p = subprocess.Popen(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, encoding="utf-8", errors="replace", bufsize=1,
                             creationflags=CREATIONFLAGS)
        self.proc = p
        try:
            for line in p.stdout:
                self.emit(line)
        except Exception as e:
            self.emit("读取输出失败：%r" % (e,))
        return p.wait()

    def _run(self, cmd: list) -> None:
        ok_all = True
        try:
            if self.kind == "album":
                self.emit("== 微信专辑下载 ==")
                self.emit("专辑: " + self.task["url"])
                self.emit("目标: docs\\" + self.task["dest"].replace("/", "\\"))
                if self._pump(cmd) != 0:
                    ok_all = False
            else:
                self.emit("== 微信文章导入 ==")
                urls = self.task.get("urls") or []
                for i, u in enumerate(urls, 1):
                    self.emit("")
                    self.emit("======== %d/%d  %s" % (i, len(urls), u))
                    try:
                        if self._pump([sys.executable, "-u", str(self.script), u,
                                       str(self.task["target"])]) != 0:
                            ok_all = False
                    except Exception as e:
                        ok_all = False
                        self.emit("异常：%r" % (e,))
                    with self._lock:
                        self.stat["done"] = i
        except Exception as e:
            ok_all = False
            self.emit("异常：%r" % (e,))

        self.t1 = time.time()
        if self._stopping:
            self.state = "stopped"
        elif ok_all:
            self.state = "done"
        else:
            self.state = "fail"
        with self._lock:
            if self.kind == "articles":
                self.stat["ok"] = len(self.task.get("urls") or []) if ok_all else self.stat["ok"]
            self.stat["fail"] = 0 if ok_all else max(1, self.stat["fail"])

        n = count_articles(Path(self.task.get("target") or DOCS), nested_only=(self.kind == "album"))
        self.result["count"] = n
        what = "专辑" if self.kind == "album" else "本次"
        self.emit("")
        self.emit("%s %s，%s 下现有 %d 篇" % (what, "全部成功" if ok_all else "有失败，看上面对应段落",
                                          self.task.get("dest", ""), n))

        if self.task.get("rebuild") and self.state != "stopped":
            self.state = "building"
            self.emit("[build] 重建站点…")
            ok2, out2 = self.panel.rebuild()
            self.emit("[build] " + ("完成" if ok2 else "失败"))
            if not ok2:
                for ln in (out2 or "").splitlines()[-8:]:
                    self.emit("  " + ln)
            self.result["rebuilt"] = bool(ok2)
            self.state = "done" if ok_all else "fail"

        self.t1 = time.time()
        rec = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "kind": self.kind,
               "url": self.task.get("url", "")[:160], "dest": self.task.get("dest", ""),
               "count": n, "album": self.task.get("album", ""),
               "words": self.result.get("words") or 0, "images": self.result.get("images") or 0,
               "state": self.state, "secs": int(self.t1 - self.t0),
               "rebuilt": bool(self.result.get("rebuilt"))}
        self.emit("== 结束：%s，用时 %d 秒 ==" % (
            {"done": "成功", "fail": "失败", "stopped": "已停止"}.get(self.state, self.state),
            int(self.t1 - self.t0)))
        try:
            self._push_hist(rec)
        except Exception:
            pass
        log("微信下载结束（%s）：%s，%d 篇" % (self.kind, self.state, n))


# ---------------------------------------------------------------- 账号（多用户）
USERS = DATA / "users.json"
USER_NAME_RE = re.compile(r"[A-Za-z0-9._\-]{2,24}")
USER_LOCK = threading.Lock()


def _pw_hash(pw: str, salt: str) -> str:
    return hashlib.sha256((salt + pw).encode("utf-8")).hexdigest()


def load_users() -> dict:
    """users.json 不在时，用 admin.token 里的账号初始化一次。"""
    with USER_LOCK:
        try:
            d = json.loads(USERS.read_text(encoding="utf-8"))
            if isinstance(d, dict) and d:
                return d
        except (OSError, ValueError):
            pass
        user, pwd = "admin", ""
        try:
            user, pwd = TOKEN.read_text(encoding="utf-8").strip().splitlines()[0].split(":", 1)
        except Exception:
            pass
        salt = secrets.token_hex(8)
        d = {user: {"salt": salt, "hash": _pw_hash(pwd, salt), "role": "admin",
                    "disabled": False, "created": time.strftime("%Y-%m-%d %H:%M")}}
        save_users(d)
        return d


def save_users(d: dict) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = USERS.with_name(USERS.name + ".%d.tmp" % os.getpid())
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(USERS)


def check_login(user: str, pwd: str):
    it = load_users().get(user or "")
    if not it or it.get("disabled"):
        return None
    if not hmac.compare_digest(_pw_hash(pwd, it.get("salt", "")), it.get("hash", "")):
        return None
    return {"user": user, "role": it.get("role", "viewer")}


def set_password(user: str, pwd: str) -> None:
    d = load_users()
    if user not in d:
        raise ValueError("用户不存在")
    if len(pwd or "") < 6:
        raise ValueError("密码至少 6 位")
    salt = secrets.token_hex(8)
    d[user]["salt"] = salt
    d[user]["hash"] = _pw_hash(pwd, salt)
    save_users(d)
    # admin 的口令同时同步到 admin.token，安装信息.txt 才不会过期
    if d[user].get("role") == "admin":
        try:
            TOKEN.write_text("%s:%s" % (user, pwd), encoding="utf-8")
        except OSError:
            pass


def add_user(user: str, pwd: str, role: str) -> dict:
    user = (user or "").strip()
    if not USER_NAME_RE.fullmatch(user):
        raise ValueError("用户名 2-24 位，字母数字或 . _ -")
    if len(pwd or "") < 6:
        raise ValueError("密码至少 6 位")
    if role not in ("admin", "viewer"):
        raise ValueError("角色只能是 admin 或 viewer")
    d = load_users()
    if user in d:
        raise ValueError("用户已存在")
    salt = secrets.token_hex(8)
    d[user] = {"salt": salt, "hash": _pw_hash(pwd, salt), "role": role,
               "disabled": False, "created": time.strftime("%Y-%m-%d %H:%M")}
    save_users(d)
    log("新增用户 %s（%s）" % (user, role))
    return {"ok": True}


def _admins_left(d: dict, skip: str = "") -> int:
    return len([u for u, v in d.items()
                if u != skip and v.get("role") == "admin" and not v.get("disabled")])


def del_user(user: str, me: str) -> dict:
    if user == me:
        raise ValueError("不能删除当前登录的自己")
    d = load_users()
    if user not in d:
        raise ValueError("用户不存在")
    if d[user].get("role") == "admin" and _admins_left(d, user) < 1:
        raise ValueError("至少保留一个可登录的管理员")
    d.pop(user)
    save_users(d)
    log("删除用户 %s" % user)
    return {"ok": True}


def toggle_user(user: str, me: str) -> dict:
    d = load_users()
    if user not in d:
        raise ValueError("用户不存在")
    if user == me:
        raise ValueError("不能禁用自己")
    if d[user].get("role") == "admin" and not d[user].get("disabled") and _admins_left(d, user) < 1:
        raise ValueError("至少保留一个可登录的管理员")
    d[user]["disabled"] = not d[user].get("disabled", False)
    save_users(d)
    log("用户 %s %s" % (user, "已禁用" if d[user]["disabled"] else "已启用"))
    return {"ok": True, "disabled": d[user]["disabled"]}


def users_list() -> list:
    d = load_users()
    return [{"user": u, "role": v.get("role", "viewer"), "disabled": bool(v.get("disabled")),
             "created": v.get("created", "")} for u, v in sorted(d.items())]


def api_users(b: dict, me: str) -> dict:
    act = b.get("act", "")
    if act == "add":
        return add_user(b.get("user", ""), b.get("pwd", ""), b.get("role", "viewer"))
    if act == "delete":
        return del_user(b.get("user", ""), me)
    if act == "toggle":
        return toggle_user(b.get("user", ""), me)
    if act == "reset":
        u = b.get("user", "")
        if u not in load_users():
            raise ValueError("用户不存在")
        set_password(u, b.get("pwd", ""))
        log("重置用户 %s 的密码" % u)
        return {"ok": True}
    raise ValueError("未知操作")


def platform_release() -> str:
    try:
        return f"{sys.getwindowsversion().major}.{sys.getwindowsversion().build}"
    except Exception:
        return "?"


def make_panel_handler(panel: Panel):
    expected = panel.token_line.encode()

    class Handler(BaseHTTPRequestHandler):
        server_version = "KBPanel/" + APP_VER
        protocol_version = "HTTP/1.1"

        # ---- 工具
        def _auth(self) -> bool:
            self.me, self.role = "", "viewer"
            if os.environ.get("KB_DEV_NOAUTH") == "1":
                self.me, self.role = "admin", "admin"
                return True
            hdr = self.headers.get("Authorization", "")
            if hdr.startswith("Basic "):
                try:
                    raw = base64.b64decode(hdr[6:]).decode("utf-8", "replace").strip()
                except Exception:
                    raw = ""
                if raw:
                    u, _, p = raw.partition(":")
                    try:
                        info = check_login(u, p)
                    except Exception:
                        info = None
                    if info:
                        self.me, self.role = info["user"], info["role"]
                        return True
                # 兜底：users.json 读坏了也别把人锁在外面（口令与 admin.token 一致时放行）
                try:
                    raw = base64.b64decode(hdr[6:]).strip()
                    if hmac.compare_digest(raw, expected):
                        self.me, self.role = "admin", "admin"
                        return True
                except Exception:
                    pass
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="kb"')
            self.send_header("Content-Length", "0")
            self.end_headers()
            return False

        def _json(self, obj, code=200):
            body = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if not n:
                return {}
            try:
                return json.loads(self.rfile.read(n).decode("utf-8"))
            except Exception:
                return {}

        def _html(self):
            page = Path(__file__).with_name("panel.html")
            body = page.read_bytes() if page.exists() else b"<h1>panel.html missing</h1>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            pass

        # ---- 路由
        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            q = urllib.parse.parse_qs(u.query)
            if u.path in ("/", "/index.html"):
                return self._html()
            if not self._auth():
                return
            try:
                if u.path == "/api/status":
                    return self._json(panel.status())
                if u.path == "/api/history":
                    now = int(time.time())
                    frm = int(q.get("from", [now - 21600])[0])
                    to = int(q.get("to", [now])[0])
                    mx = min(2000, int(q.get("max", [600])[0]))
                    return self._json({"points": panel.hist.range(frm, to, mx)})
                if u.path == "/api/settings":
                    return self._json(panel.cfg)
                if u.path == "/api/docs":
                    return self._json({"tree": doc_tree()})
                if u.path == "/api/doc":
                    p = q.get("path", [""])[0]
                    return self._json(read_doc(p))
                if u.path == "/api/logs":
                    n = min(2000, int(q.get("lines", [200])[0]))
                    return self._json({"lines": tail(LOG, n)})
                if u.path == "/api/info":
                    body = panel.info_text().encode("utf-8-sig")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/plain; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(body)
                    return None
                if u.path == "/api/yuque":
                    return self._json(panel.yuque.snapshot(int(q.get("offset", [0])[0])))
                if u.path == "/api/wechat":
                    t = panel.wx.get(q.get("kind", ["album"])[0]) or panel.wx["album"]
                    return self._json(t.snapshot(int(q.get("offset", [0])[0])))
                if u.path == "/api/share":
                    return self._json(panel.smb_info())
                if u.path == "/api/tags":
                    return self._json(scan_tags())
                if u.path == "/api/links":
                    return self._json(links_list())
                if u.path == "/api/backup":
                    return self._json({
                        "items": backup_local_list(),
                        "archive": archive_stat(),
                        "keep": {"kb": KEEP_BACKUPS, "pre": KEEP_PRE, "arc": ARC_KEEP},
                        "conf": {
                            "repo": panel.cfg.get("backup_repo", ""),
                            "branch": panel.cfg.get("backup_branch", "main"),
                            "path": panel.cfg.get("backup_path", "backups"),
                            "has_token": bool(panel.cfg.get("backup_token")),
                            "with_site": bool(panel.cfg.get("backup_with_site")),
                            "include_archive": bool(panel.cfg.get("backup_include_archive")),
                        },
                    })
                if u.path == "/api/storage":
                    return self._json(store_stats())
                if u.path == "/api/arc":
                    return self._json(arc_list(q.get("sub", [""])[0]))
                if u.path == "/api/kb":
                    return self._json({"rows": kb_rows()})
                if u.path == "/api/fs":
                    try:
                        return self._json(fs_list(q.get("sub", [""])[0]))
                    except Exception as e:
                        return self._json({"error": str(e)}, 400)
                if u.path == "/api/fs/download":
                    try:
                        name, blob = fs_pack(q.get("path", [""])[0])
                    except Exception as e:
                        return self._json({"error": str(e)}, 400)
                    self.send_response(200)
                    self.send_header("Content-Type", "application/octet-stream")
                    self.send_header("Content-Disposition",
                                     "attachment; filename*=UTF-8''%s" % urllib.parse.quote(name))
                    self.send_header("Content-Length", str(len(blob)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(blob)
                    return None
                if u.path == "/api/users":
                    return self._json({"users": users_list(), "me": getattr(self, "me", ""),
                                       "role": getattr(self, "role", "admin")})
                if u.path == "/api/me":
                    return self._json({"user": getattr(self, "me", "") or panel.token_line.split(":", 1)[0],
                                       "role": getattr(self, "role", "admin"), "ver": APP_VER,
                                       "root": str(ROOT)})
                return self._json({"error": "not found"}, 404)
            except Exception as e:
                log("GET %s 失败 %r" % (u.path, e))
                return self._json({"error": str(e)}, 500)

        def do_POST(self):
            u = urllib.parse.urlparse(self.path)
            if not self._auth():
                return
            # 只读账号：除改自己密码外一律拒绝
            if getattr(self, "role", "admin") != "admin" and u.path != "/api/me/password":
                return self._json({"error": "只读账号不能做这个操作，需要管理员"}, 403)
            if u.path == "/api/backup/upload":      # 原始二进制体，不走 JSON
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                    raw = self.rfile.read(n) if n else b""
                    return self._json(save_upload(raw))
                except Exception as e:
                    return self._json({"error": "上传失败：%r" % (e,)}, 500)
            if u.path == "/api/fs/upload":          # 原始二进制体 + 头里带名字
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                    raw = self.rfile.read(n) if n else b""
                    name = urllib.parse.unquote(self.headers.get("X-Filename") or "")
                    sub = urllib.parse.unquote(self.headers.get("X-Sub") or "")
                    return self._json(fs_upload(sub, name, raw))
                except Exception as e:
                    return self._json({"error": "上传失败：%s" % e}, 400)
            b = self._body()
            try:
                if u.path == "/api/update":
                    act = str(b.get("act") or "check")
                    if act == "check":
                        return self._json(update_check(panel))
                    if act == "apply":
                        return self._json(update_apply(panel, force=bool(b.get("force"))))
                    if act == "state":
                        return self._json({"ok": True, "state": update_state(), "cur": APP_VER})
                    if act == "log":
                        lines = tail(UPD_LOG, 400) if UPD_LOG.is_file() else ""
                        return self._json({"ok": True, "log": lines, "path": str(UPD_LOG)})
                    return self._json({"error": "未知动作"})
                if u.path == "/api/pages":
                    act = str(b.get("act") or "diff")
                    if act == "diff":
                        return self._json(pages_diff(panel))
                    if act == "push":
                        return self._json(pages_push(panel, str(b.get("message") or "")))
                    if act == "pull_diff":
                        return self._json(pages_pull_diff(panel))
                    if act == "pull":
                        return self._json(pages_pull(panel, rebuild=bool(b.get("rebuild", True)), clean=bool(b.get("clean", False))))
                    return self._json({"error": "未知动作"})
                if u.path == "/api/kb/new":
                    return self._json(kb_new(b.get("name", ""), b.get("title", "")))
                if u.path == "/api/kb/rename":
                    return self._json(kb_rename(b.get("old", ""), b.get("new", "")))
                if u.path == "/api/kb/delete":
                    return self._json(kb_delete(b.get("name", "")))
                if u.path == "/api/fs/mkdir":
                    return self._json(fs_mkdir(b.get("sub", ""), b.get("name", "")))
                if u.path == "/api/fs/rename":
                    return self._json(fs_rename(b.get("path", ""), b.get("name", "")))
                if u.path == "/api/fs/move":
                    return self._json(fs_move(b.get("srcs") or [], b.get("dst", ""),
                                              b.get("mode", "move")))
                if u.path == "/api/fs/delete":
                    return self._json(fs_delete(b.get("paths") or []))
                if u.path == "/api/arc":
                    return self._json(api_arc(b))
                if u.path == "/api/settings":
                    return self._json(api_save_settings(panel, b))
                if u.path == "/api/doc":
                    return self._json(save_doc(b))
                if u.path == "/api/me/password":
                    return self._json(api_password(panel, b, getattr(self, "me", "")))
                if u.path == "/api/users":
                    try:
                        return self._json(api_users(b, getattr(self, "me", "")))
                    except ValueError as e:
                        return self._json({"error": str(e)}, 400)
                if u.path == "/api/action":
                    return self._json(api_action(panel, b))
                if u.path == "/api/tags":
                    return self._json(set_doc_tags(b.get("rel", ""), b.get("tags") or []))
                if u.path == "/api/backup":
                    return self._json(api_backup(panel, b))
                if u.path == "/api/links":
                    return self._json(api_links(panel, b))
                if u.path == "/api/yuque/start":
                    return self._json(panel.yuque.start(b))
                if u.path == "/api/yuque/stop":
                    return self._json(panel.yuque.stop())
                if u.path == "/api/yuque/update":
                    return self._json(panel.yuque.update_vendor())
                if u.path == "/api/wechat/start":
                    t = panel.wx.get(str(b.get("kind") or "album")) or panel.wx["album"]
                    return self._json(t.start(b))
                if u.path == "/api/wechat/stop":
                    t = panel.wx.get(str(b.get("kind") or "album")) or panel.wx["album"]
                    return self._json(t.stop())
                if u.path == "/api/wechat/clear":
                    t = panel.wx.get(str(b.get("kind") or "album")) or panel.wx["album"]
                    return self._json(t.clear())
                return self._json({"error": "not found"}, 404)
            except Exception as e:
                log("POST %s 失败 %r" % (u.path, e))
                return self._json({"error": str(e)}, 500)

        def do_DELETE(self):
            u = urllib.parse.urlparse(self.path)
            if not self._auth():
                return
            q = urllib.parse.parse_qs(u.query)
            if u.path == "/api/doc":
                return self._json(delete_doc(q.get("path", [""])[0]))
            return self._json({"error": "not found"}, 404)

    return Handler


# ---------------------------------------------------------------- 文档 CRUD
def normalize_docs(root: Path) -> dict:
    """把「X.md + X.assets/」整理成「X/index.md + X/assets/」。

    mkdocs 默认把 X.md 渲染成 /X/ 目录页，而图片按文件系统同级写成相对路径，
    浏览器会多请求一层导致 404；目录化后相对路径刚好对得上。
    """
    moved = fixed = 0
    if not root.is_dir():
        return {"moved": 0, "fixed": 0}
    for md in sorted(root.rglob("*.md")):
        if md.name.lower() == "index.md":
            continue
        stem = md.stem
        parent = md.parent
        assets = None
        try:
            for p in parent.iterdir():
                if p.is_dir() and p.name.lower() == (stem + ".assets").lower():
                    assets = p
                    break
        except OSError:
            pass
        is_readme = md.name.lower() == "readme.md"
        if is_readme or parent.name.lower() == stem.lower():
            tgt_dir, tgt_md = parent, parent / "index.md"
        else:
            tgt_dir, tgt_md = parent / stem, parent / stem / "index.md"
        try:
            tgt_dir.mkdir(parents=True, exist_ok=True)
            if assets is not None:
                dst = tgt_dir / "assets"
                if dst.exists():
                    for f in list(assets.iterdir()):
                        if f.is_file():
                            shutil.move(str(f), str(dst / f.name))
                    try:
                        assets.rmdir()
                    except OSError:
                        pass
                else:
                    shutil.move(str(assets), str(dst))
            txt = md.read_text(encoding="utf-8", errors="ignore")
            new = txt
            for pre in (stem + ".assets/", "./" + stem + ".assets/"):
                new = new.replace("(" + pre, "(assets/")
            new = new.replace('src="' + stem + '.assets/', 'src="assets/')
            if new != txt:
                md.write_text(new, encoding="utf-8")
                fixed += 1
            if tgt_md.exists() and tgt_md != md:
                if is_readme:
                    tgt_md.unlink()
                else:
                    continue
            if md != tgt_md:
                shutil.move(str(md), str(tgt_md))
                moved += 1
        except Exception:
            continue
    return {"moved": moved, "fixed": fixed}


# ---------------------------------------------------------------- 标签
FRONT_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*\r?\n", re.S)


def _fm_split(text: str):
    m = FRONT_RE.match(text)
    if not m:
        return [], text
    return m.group(1).splitlines(), text[m.end():]


def _fm_tags(lines) -> list:
    tags, cap = [], False
    for ln in lines:
        s = ln.strip()
        if re.match(r"^tags\s*:", s):
            rest = s.split(":", 1)[1].strip()
            if rest.startswith("["):
                tags += [x.strip().strip("\"'") for x in rest.strip("[]").split(",") if x.strip()]
            elif rest:
                tags.append(rest.strip("\"'"))
            else:
                cap = True
            continue
        if cap:
            if s.startswith("- "):
                tags.append(s[2:].strip().strip("\"'"))
                continue
            if not s:
                continue
            cap = False
    return [t for t in tags if t]


def scan_tags() -> dict:
    docs = {}
    for p in DOCS.rglob("*.md"):
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lines, _ = _fm_split(text)
        docs[p.relative_to(DOCS).as_posix()] = _fm_tags(lines)
    counts = {}
    for ts in docs.values():
        for t in ts:
            counts[t] = counts.get(t, 0) + 1
    return {
        "docs": docs,
        "tags": sorted([{"name": k, "count": v} for k, v in counts.items()],
                       key=lambda x: (-x["count"], x["name"])),
        "total": len(docs),
        "tagged": sum(1 for v in docs.values() if v),
    }


def set_doc_tags(rel: str, tags) -> dict:
    p = safe_path(rel)
    if not p.is_file():
        return {"error": "文档不存在"}
    text = p.read_text(encoding="utf-8", errors="ignore")
    lines, body = _fm_split(text)
    keep, drop = [], False
    for ln in lines:
        s = ln.strip()
        if re.match(r"^tags\s*:", s):
            drop = True
            continue
        if drop:
            if s.startswith("- ") or not s:
                continue
            drop = False
        keep.append(ln)
    tags = [str(t).strip() for t in (tags or []) if str(t).strip()]
    if tags:
        keep.append("tags: [%s]" % ", ".join(tags))
    fm = "\n".join(keep).strip()
    new = (("---\n%s\n---\n\n" % fm) if fm else "") + body.lstrip("\n")
    p.write_text(new, encoding="utf-8")
    return {"ok": True, "rel": rel, "tags": tags}


# ---------------------------------------------------------------- 备份
BACKUP_DIR = ROOT / "backups"
SITE_DIR = ROOT / "site"
ARCHIVE_DIR = "待归档"            # 未归档内容：默认不进备份包，恢复时原样保留
KEEP_BACKUPS, KEEP_PRE, ARC_KEEP = 15, 5, 3
SAFE_TOP = {"docs", "mkdocs.yml", "hooks", "overrides", "site"}
# Linux 版打包时会带上的零碎顶层文件：认得、但不动、也不当可疑路径
SAFE_IGNORE = {"VERSION", "requirements.txt", "requirements.lock.txt", "README.md",
               ".gitignore", "mkdocs.yml.bak", "manual"}
NAME_RE = re.compile(r"^(kb-backup|kb|pre-restore|pre-sync|up|arc)-[\w.\-]+\.(zip|tar\.gz)$")


def backup_kind(name: str) -> str:
    if name.startswith("pre-restore") or name.startswith("pre-sync"):
        return "pre"
    if name.startswith("arc-"):
        return "arc"
    if name.startswith("up-"):
        return "up"
    return "kb"


def archive_stat() -> dict:
    d = DOCS / ARCHIVE_DIR
    if not d.is_dir():
        return {"exists": False, "files": 0, "size": 0}
    files = size = 0
    for p in d.rglob("*"):
        if p.is_file():
            files += 1
            try:
                size += p.stat().st_size
            except OSError:
                pass
    return {"exists": True, "files": files, "size": size}


def dir_stat(d, exts=None) -> dict:
    """目录累计：文件数、字节数；exts 给定时只统计这些后缀（算"篇数"用）。"""
    p = Path(d)
    if not p.is_dir():
        return {"exists": False, "files": 0, "size": 0}
    files = size = 0
    for f in p.rglob("*"):
        if not f.is_file():
            continue
        if exts and f.suffix.lower() not in exts:
            continue
        files += 1
        try:
            size += f.stat().st_size
        except OSError:
            pass
    return {"exists": True, "files": files, "size": size}


def store_stats() -> dict:
    """存储页：各目录占用，口径与 Linux 版 storage 页对齐（文档/站点/备份/待归档/流水线）。"""
    items = [
        {"key": "docs", "name": "文档源", "hint": "docs\\，参与构建与备份（不含待归档）",
         "stat": dir_stat(DOCS)},
        {"key": "site", "name": "站点产物", "hint": "site\\，mkdocs 构建输出，可随时重建",
         "stat": dir_stat(SITE)},
        {"key": "backups", "name": "本地备份", "hint": "backups\\，kb-/pre-/arc-/up- 四类包",
         "stat": dir_stat(BACKUP_DIR)},
        {"key": "archive", "name": "待归档", "hint": "docs\\待归档\\，默认不进备份包",
         "stat": archive_stat()},
    ]
    total = sum(i["stat"].get("size", 0) for i in items)
    exts = {".md", ".markdown"}
    md = dir_stat(DOCS, exts)
    arc_md = dir_stat(DOCS / ARCHIVE_DIR, exts)
    return {
        "items": items,
        "total": total,
        "docs_md": md["files"],
        "arc_md": arc_md["files"],
        "keep": {"kb": KEEP_BACKUPS, "pre": KEEP_PRE, "arc": ARC_KEEP},
    }


# ---------------------------------------------------------------- 待归档（单独浏览 / 编辑 / 归档出去）
ARC_EDIT_EXT = {".md", ".markdown", ".txt", ".yml", ".yaml", ".json", ".csv", ".html", ".css",
                ".js", ".py", ".ps1", ".bat", ".log", ".ini", ".conf", ".toml"}


def arc_root() -> Path:
    return (DOCS / ARCHIVE_DIR)


def arc_safe(rel: str) -> Path:
    rel = (rel or "").replace("\\", "/").strip("/")
    if ".." in rel.split("/"):
        raise ValueError("路径非法")
    base = arc_root().resolve()
    p = (base / rel).resolve()
    if p != base and base not in p.parents:
        raise ValueError("越界")
    return p


def arc_list(sub: str = "") -> dict:
    base = arc_root()
    p = arc_safe(sub)
    if not p.is_dir():
        return {"ok": True, "sub": sub, "exists": False, "items": [], "crumbs": [],
                "total": {"files": 0, "size": 0, "md": 0}}
    items = []
    for it in sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name.lower())):
        if it.name.startswith("."):
            continue
        rel = (sub.strip("/") + "/" + it.name).strip("/")
        if it.is_dir():
            n = size = nmd = 0
            for f in it.rglob("*"):
                if f.is_file():
                    n += 1
                    if f.suffix.lower() in (".md", ".markdown"):
                        nmd += 1
                    try:
                        size += f.stat().st_size
                    except OSError:
                        pass
            items.append({"type": "dir", "name": it.name, "path": rel, "count": n,
                          "md": nmd, "size": size})
        else:
            try:
                st = it.stat()
            except OSError:
                continue
            items.append({"type": "file", "name": it.name, "path": rel, "size": st.st_size,
                          "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
                          "md": it.suffix.lower() in (".md", ".markdown"),
                          "editable": it.suffix.lower() in ARC_EDIT_EXT})
    crumbs, acc = [], ""
    for part in [x for x in sub.replace("\\", "/").strip("/").split("/") if x]:
        acc = (acc + "/" + part).strip("/")
        crumbs.append({"name": part, "path": acc})
    tot = archive_stat()
    return {"ok": True, "sub": sub.replace("\\", "/").strip("/"), "exists": True,
            "items": items, "crumbs": crumbs,
            "total": {"files": tot["files"], "size": tot["size"],
                      "md": dir_stat(base, {".md", ".markdown"})["files"]}}


def arc_read(rel: str) -> dict:
    p = arc_safe(rel)
    if not p.is_file():
        return {"error": "文件不存在"}
    if p.suffix.lower() not in ARC_EDIT_EXT:
        return {"error": "这个类型不能在面板里改（%s），用「系统默认程序打开」" % p.suffix}
    st = p.stat()
    return {"ok": True, "path": rel, "size": st.st_size,
            "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
            "content": p.read_text(encoding="utf-8", errors="replace")}


def arc_save(rel: str, content: str) -> dict:
    p = arc_safe(rel)
    if p.suffix.lower() not in ARC_EDIT_EXT:
        return {"error": "这个类型不能存成文本"}
    p.parent.mkdir(parents=True, exist_ok=True)
    bak = None
    if p.is_file():                              # 改前留一份原样，手抖能捞回
        bak = DATA / "_deleted" / ("arcsave-" + time.strftime("%Y%m%d-%H%M%S"))
        bak.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, bak / p.name)
    p.write_text(content, encoding="utf-8")
    log("改待归档文件 %s（原文件备份到 %s）" % (rel, bak))
    return {"ok": True, "path": rel, "backup": str(bak) if bak else ""}


def arc_open(rel: str) -> dict:
    """用系统关联程序打开——等于在资源管理器里双击这个文件。"""
    p = arc_safe(rel)
    if not p.exists():
        return {"error": "文件不存在"}
    try:
        if os.name == "nt":
            os.startfile(str(p))
        else:
            subprocess.Popen(["xdg-open", str(p)])
    except Exception as e:
        return {"error": "打不开：%r" % (e,)}
    log("用系统默认程序打开 %s" % rel)
    return {"ok": True, "path": rel, "hint": "已交给系统默认程序（没反应就查一下 .md 的关联）"}


def arc_publish(rel: str, dst: str = "") -> dict:
    """把待归档里的东西挪进知识库正片：dst 为空就放 docs 根。"""
    src = arc_safe(rel)
    if not src.exists():
        return {"error": "文件不存在"}
    dst = (dst or "").replace("\\", "/").strip("/")
    if ".." in dst.split("/"):
        return {"error": "目标目录非法"}
    dest_dir = DOCS if not dst else (DOCS / dst)
    dest_dir = dest_dir.resolve()
    if DOCS.resolve() not in dest_dir.parents and dest_dir != DOCS.resolve():
        return {"error": "目标目录越界"}
    if dest_dir == arc_root().resolve():
        return {"error": "目标还在待归档里，换个目录"}
    try:
        dest_dir.relative_to(arc_root().resolve())
        return {"error": "目标还在待归档里，换个目录"}
    except ValueError:
        pass
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / src.name
    if target.exists():
        return {"error": "目标已存在同名文件：%s" % target.relative_to(DOCS).as_posix()}
    shutil.move(str(src), str(target))
    new_rel = target.relative_to(DOCS).as_posix()
    log("待归档外移：%s → docs/%s" % (rel, new_rel))
    return {"ok": True, "path": new_rel, "hint": "已进 docs/%s，点「重建站点」就能看到" % new_rel}


def arc_delete(rel: str) -> dict:
    p = arc_safe(rel)
    if not p.exists():
        return {"error": "文件不存在"}
    trash = DATA / "_deleted" / time.strftime("%Y%m%d-%H%M%S")
    trash.mkdir(parents=True, exist_ok=True)
    shutil.move(str(p), str(trash / p.name))
    log("删待归档 %s -> 回收站 %s" % (rel, trash))
    return {"ok": True, "trash": str(trash)}


def api_arc(b: dict) -> dict:
    act = str(b.get("act") or "list")
    rel = str(b.get("path") or "")
    try:
        if act == "list":
            return arc_list(str(b.get("sub") or ""))
        if act == "read":
            return arc_read(rel)
        if act == "save":
            return arc_save(rel, str(b.get("content") or ""))
        if act == "open":
            return arc_open(rel)
        if act == "publish":
            return arc_publish(rel, str(b.get("dst") or ""))
        if act == "delete":
            return arc_delete(rel)
    except ValueError as e:
        return {"error": str(e)}
    return {"error": "未知动作"}


def backup_local_list() -> list:
    if not BACKUP_DIR.is_dir():
        return []
    out = []
    for p in sorted(BACKUP_DIR.glob("*"), reverse=True):
        if p.suffix not in (".zip", ".gz"):
            continue
        try:
            st = p.stat()
        except OSError:
            continue
        out.append({"name": p.name, "size": st.st_size, "at": int(st.st_mtime),
                    "kind": backup_kind(p.name)})
    return out


def _prune(pattern: str, keep: int) -> None:
    for p in sorted(BACKUP_DIR.glob(pattern), reverse=True)[keep:]:
        try:
            p.unlink()
        except OSError:
            pass


def _merge_into(src: Path, dst: Path) -> int:
    """把 src 里 dst 没有的文件补进去，同名的以 dst 为准。"""
    n = 0
    for p in src.rglob("*"):
        if not p.is_file():
            continue
        t = dst / p.relative_to(src)
        if t.exists():
            continue
        t.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(p, t)
            n += 1
        except OSError:
            pass
    return n


def make_backup(with_site: bool = False, include_archive: bool = False,
                prefix: str = "kb-backup") -> dict:
    """打包 docs + 配置。默认不含 docs\\待归档（体积大、变动勤，单独用 arc- 包管）。"""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stem = "%s-%s" % (prefix, time.strftime("%Y%m%d-%H%M%S"))
    name, i = stem + ".zip", 1
    while (BACKUP_DIR / name).exists():        # 同一秒连打两个包，别互相盖掉
        i += 1
        name = "%s-%d.zip" % (stem, i)
    out = BACKUP_DIR / name
    arc_root = DOCS / ARCHIVE_DIR
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in DOCS.rglob("*"):
            if not p.is_file():
                continue
            if not include_archive:
                try:
                    p.relative_to(arc_root)
                    continue
                except ValueError:
                    pass
            z.write(p, "docs/" + p.relative_to(DOCS).as_posix())
            n += 1
        cfg_file = ROOT / "mkdocs.yml"
        if cfg_file.is_file():
            z.write(cfg_file, "mkdocs.yml")
            n += 1
        for d in ("overrides", "hooks"):
            base = ROOT / d
            if base.is_dir():
                for p in base.rglob("*"):
                    if p.is_file() and "__pycache__" not in p.parts:
                        z.write(p, d + "/" + p.relative_to(base).as_posix())
                        n += 1
        if with_site and SITE_DIR.is_dir():
            for p in SITE_DIR.rglob("*"):
                if p.is_file():
                    z.write(p, "site/" + p.relative_to(SITE_DIR).as_posix())
                    n += 1
    _prune("pre-restore-*.zip" if prefix == "pre-restore" else "kb-backup-*.zip",
           KEEP_PRE if prefix == "pre-restore" else KEEP_BACKUPS)
    return {"name": name, "path": str(out), "size": out.stat().st_size, "files": n,
            "include_archive": include_archive,
            "note": "含 待归档" if include_archive else "不含 待归档（未归档内容请用「打包 待归档」单独备份）"}


def make_backup_archive() -> dict:
    """只打包 docs\\待归档：体积大、更新频繁，跟主库分开管。"""
    d = DOCS / ARCHIVE_DIR
    if not d.is_dir():
        return {"error": "没有 docs\\%s 目录" % ARCHIVE_DIR}
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stem = "arc-%s" % time.strftime("%Y%m%d-%H%M%S")
    name, i = stem + ".zip", 1
    while (BACKUP_DIR / name).exists():
        i += 1
        name = "%s-%d.zip" % (stem, i)
    out = BACKUP_DIR / name
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in d.rglob("*"):
            if p.is_file():
                z.write(p, "docs/%s/%s" % (ARCHIVE_DIR, p.relative_to(d).as_posix()))
                n += 1
    _prune("arc-*.zip", ARC_KEEP)
    return {"ok": True, "name": name, "size": out.stat().st_size, "files": n,
            "note": "只含 docs\\%s，恢复时只覆盖该目录，不动正式文档" % ARCHIVE_DIR}


def _is_tar(p: Path) -> bool:
    return p.name.endswith(".tar.gz") or p.name.endswith(".tgz")


def _names(p: Path) -> list:
    if _is_tar(p):
        with tarfile.open(p, "r:gz") as tar:
            return [m.name for m in tar.getmembers()]
    with zipfile.ZipFile(p) as z:
        return [i.filename for i in z.infolist()]


def _extract(p: Path, tmp: Path) -> None:
    for n in _names(p):
        clean = n.replace("\\", "/")
        if clean.startswith("/") or ".." in Path(clean).parts:
            raise ValueError("非法成员：%s" % n)
    if _is_tar(p):
        with tarfile.open(p, "r:gz") as tar:
            try:
                tar.extractall(tmp, filter="data")
            except TypeError:
                tar.extractall(tmp)
    else:
        with zipfile.ZipFile(p) as z:
            bad = z.testzip()
            if bad:
                raise ValueError("zip 内文件损坏：%s" % bad)
            z.extractall(tmp)


def inspect_backup(name: str) -> dict:
    """不落盘地看包内容：顶层目录、md 篇数、可疑路径。zip 与 tar.gz 都认。"""
    p = BACKUP_DIR / os.path.basename(name or "")
    if not p.is_file():
        return {"error": "备份不存在：%s" % name}
    try:
        names = _names(p)
    except Exception as e:
        return {"error": "包打不开：%r" % (e,)}
    tops = sorted({n.split("/")[0] for n in names if n})
    bad = [t for t in tops if t not in SAFE_TOP and t not in SAFE_IGNORE]
    unsafe = [n for n in names if n.startswith("/") or ".." in Path(n).parts]
    return {"ok": True, "name": p.name, "kind": backup_kind(p.name),
            "size": p.stat().st_size, "at": int(p.stat().st_mtime),
            "entries": len(names),
            "md": sum(1 for n in names if n.endswith(".md")),
            "tops": tops, "bad": bad, "unsafe": unsafe[:5]}


def restore_backup(name: str, mode: str = "docs", snap: bool = True) -> dict:
    """mode=docs 只还原 docs；mode=all 连 mkdocs.yml / hooks / overrides 一起。"""
    name = os.path.basename(name or "")
    if not NAME_RE.match(name):
        return {"error": "非法备份名"}
    info = inspect_backup(name)
    if info.get("error"):
        return info
    if info["bad"] or info["unsafe"]:
        return {"error": "包内有非预期路径：%s" % (info["bad"] or info["unsafe"])}
    if info["kind"] == "arc":
        return restore_archive(name, skip_name_check=True)
    tops = [t for t in info["tops"] if t in ("docs", "hooks", "overrides", "mkdocs.yml")]
    if mode != "all":
        tops = [t for t in tops if t == "docs"]
    if not tops:
        return {"error": "包内没有可恢复的内容"}

    snap = make_backup(prefix="pre-restore") if snap else {"name": ""}  # 先拍快照，随时能回滚
    tmp = DATA / "_restore"
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    keep = None
    try:
        _extract(BACKUP_DIR / name, tmp)
        restored = []
        for top in tops:
            src = tmp / top
            if not src.exists():
                continue
            dst = ROOT / top
            if top == "docs":
                arc = dst / ARCHIVE_DIR
                if arc.is_dir():        # 待归档不在包里，先搬走，恢复完放回
                    keep = DATA / "_restore_keep"
                    shutil.rmtree(keep, ignore_errors=True)
                    keep.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(arc), str(keep))
            if dst.is_dir():
                shutil.rmtree(dst)
            elif dst.exists():
                dst.unlink()
            if src.is_dir():
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
            if keep is not None and keep.is_dir():
                tgt = dst / ARCHIVE_DIR
                if tgt.is_dir():       # 包里自带 待归档：以包为准，快照里的新增补进去，不覆盖
                    _merge_into(keep, tgt)
                else:
                    shutil.move(str(keep), str(tgt))
                keep = None
            restored.append(top)
        files = sum(1 for x in DOCS.rglob("*") if x.is_file())
        return {"ok": True, "from": name, "mode": mode, "restored": restored,
                "files": files, "md": info["md"], "snapshot": snap["name"]}
    except Exception as e:
        return {"error": "恢复失败：%r（当前状态快照：%s）" % (e, snap["name"])}
    finally:
        if keep is not None and keep.is_dir():   # 中途出错也要把待归档放回去，绝不丢
            try:
                tgt = DOCS / ARCHIVE_DIR
                tgt.parent.mkdir(parents=True, exist_ok=True)
                if tgt.is_dir():
                    _merge_into(keep, tgt)
                else:
                    shutil.move(str(keep), str(tgt))
            except Exception:
                pass
        shutil.rmtree(tmp, ignore_errors=True)


def restore_archive(name: str, skip_name_check: bool = False) -> dict:
    """恢复 arc- 包：只替换 docs\\待归档，正式文档不动。"""
    name = os.path.basename(name or "")
    if not skip_name_check and backup_kind(name) != "arc":
        return {"error": "不是待归档备份包（应以 arc- 开头）"}
    p = BACKUP_DIR / name
    if not p.is_file():
        return {"error": "备份不存在：%s" % name}
    tmp = DATA / "_restore"
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        _extract(p, tmp)
        src = tmp / "docs" / ARCHIVE_DIR
        if not src.is_dir():
            return {"error": "包里没有 docs\\%s" % ARCHIVE_DIR}
        snap = make_backup(prefix="pre-restore")
        dst = DOCS / ARCHIVE_DIR
        shutil.rmtree(dst, ignore_errors=True)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dst)
        files = sum(1 for x in dst.rglob("*") if x.is_file())
        return {"ok": True, "from": name, "mode": "archive", "restored": ["docs/" + ARCHIVE_DIR],
                "files": files, "snapshot": snap["name"]}
    except Exception as e:
        return {"error": "恢复失败：%r" % (e,)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def save_upload(raw: bytes) -> dict:
    """接一个外部备份包（zip / tar.gz，Linux 版打包的直接能收）。"""
    if len(raw) < 100:
        return {"error": "文件为空或不像备份包"}
    if len(raw) > 300 * 1048576:
        return {"error": "文件超过 300MB"}
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    tail = ".tar.gz" if raw[:2] == b"\x1f\x8b" else ".zip"
    name = "up-%s%s" % (time.strftime("%Y%m%d-%H%M%S"), tail)
    p = BACKUP_DIR / name
    p.write_bytes(raw)
    info = inspect_backup(name)
    if info.get("error") or info.get("bad") or info.get("unsafe"):
        try:
            p.unlink()
        except OSError:
            pass
        return {"error": info.get("error") or "包内有非预期路径：%s" % (info.get("bad") or info.get("unsafe"))}
    return {"ok": True, "info": info}


# ---------------------------------------------------------------- 友链
# 收藏夹式清单：待处理 → 下载落库 → 归档。「已下载」不靠手标，
# 直接扫 docs 里 md 的 front-matter/正文来源网址，命中即算已落库。
LINKS_FILE = DATA / "links.json"
LINKS_SKIP = DATA / "links_skip.json"
DEF_SKIP = ["localhost", "127.0.0.1", "192.168.127.14"]
LINKS_LOCK = threading.Lock()
_SRC_CACHE = {"t": 0.0, "m": {}}


def links_skip_get() -> dict:
    hosts = None
    try:
        raw = json.loads(LINKS_SKIP.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            hosts = [str(x).strip() for x in raw if str(x).strip()]
    except (OSError, ValueError):
        hosts = None
    if not hosts:
        hosts = list(DEF_SKIP)
    return {"ok": True, "hosts": hosts}


def links_skip_set(hosts) -> dict:
    if isinstance(hosts, str):
        hosts = re.split(r"[\s,，、]+", hosts)
    out = []
    for x in (hosts or []):
        x = str(x or "").strip().lower().rstrip("/")
        if not x or x in out:
            continue
        out.append(x)
    if not out:
        return {"error": "白名单不能为空：至少留一条（否则面板自己的地址也会被收进来）"}
    LINKS_SKIP.parent.mkdir(parents=True, exist_ok=True)
    LINKS_SKIP.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True, "hosts": out}


def skip_hit(url: str) -> bool:
    """命中白名单：按域名（含子域）或整段地址前缀比。"""
    u = str(url or "").strip().lower()
    if not u:
        return False
    try:
        host = (urllib.parse.urlparse(u).hostname or "").lower()
    except ValueError:
        host = ""
    for x in links_skip_get()["hosts"]:
        x = str(x).lower()
        if not x:
            continue
        if x.startswith("*."):
            if host.endswith(x[1:]):
                return True
            continue
        if "://" in x:
            if u.startswith(x):
                return True
            continue
        if host == x or host.endswith("." + x):
            return True
        if u.startswith(x):
            return True
    return False


def _links_load() -> dict:
    try:
        with open(LINKS_FILE, encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get("items"), list):
            return d
    except Exception:
        pass
    return {"items": []}


def _links_save(d: dict) -> None:
    LINKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = LINKS_FILE.with_name("links.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, LINKS_FILE)


def _link_kind(url: str) -> str:
    u = (url or "").lower()
    if "yuque.com" in u:
        return "语雀"
    if "mp.weixin.qq.com" in u:
        return "公众号"
    if re.search(r"\.md($|[?#])", u):
        return "md"
    if re.match(r"^https?://", u):
        return "网页"
    return ""


def _norm_url(u: str) -> str:
    return (u or "").strip().strip("\"'").rstrip("/")


def _source_index() -> dict:
    """扫 docs 下所有 md，建「来源网址 → {path,title}」索引，缓存 30 秒。"""
    now = time.time()
    if _SRC_CACHE["m"] and now - _SRC_CACHE["t"] < 30:
        return _SRC_CACHE["m"]
    idx = {}
    url_re = re.compile(r"https?://(?:www\.)?(?:yuque\.com|mp\.weixin\.qq\.com)/[^\s\)\"'<>]+")
    try:
        for md in DOCS.rglob("*.md"):
            try:
                head = md.read_text(encoding="utf-8", errors="replace")[:4000]
            except OSError:
                continue
            rel = md.relative_to(DOCS).as_posix()
            title = ""
            m = re.search(r"^title:\s*(.+)$", head, re.M)
            if m:
                title = m.group(1).strip().strip("\"'")
            if not title:
                for line in head.splitlines():
                    if line.startswith("# "):
                        title = line[2:].strip()
                        break
            ms = re.search(r"^source:\s*(\S+)", head, re.M)
            if ms:
                idx.setdefault(_norm_url(ms.group(1)), {"path": rel, "title": title})
            for u in url_re.findall(head):
                idx[_norm_url(u)] = {"path": rel, "title": title}
    except OSError:
        pass
    _SRC_CACHE["m"] = idx
    _SRC_CACHE["t"] = now
    return idx


def links_list() -> dict:
    with LINKS_LOCK:
        d = _links_load()
    idx = _source_index()
    out = []
    for it in d["items"]:
        u = _norm_url(it.get("url", ""))
        hit = idx.get(u)
        name = (hit or {}).get("title") or it.get("name") or (u.rsplit("/", 1)[-1] if u else "") or u
        out.append({"url": it.get("url", ""), "name": name,
                    "kind": it.get("kind") or _link_kind(u),
                    "downloaded": bool(hit),
                    "path": (hit or {}).get("path", it.get("path", "")),
                    "archived": bool(it.get("archived")),
                    "added": it.get("added", ""), "done_at": it.get("done_at", "")})
    return {"ok": True, "items": out, "skip": links_skip_get()["hosts"],
            "archived": sum(1 for x in out if x["archived"]),
            "pending": sum(1 for x in out if not x["archived"]),
            "downloaded": sum(1 for x in out if x["downloaded"])}


def links_add(urls: str) -> dict:
    raw = [x for x in re.split(r"[\s,，、]+", urls or "") if x]
    with LINKS_LOCK:
        d = _links_load()
        have = {_norm_url(i.get("url", "")) for i in d["items"]}
        added, skipped, blocked = [], [], []
        for u in raw:
            u = _norm_url(u)
            if not u:
                continue
            kind = _link_kind(u)
            if skip_hit(u):
                blocked.append(u)
                continue
            if not kind or u in have:
                skipped.append(u)
                continue
            d["items"].insert(0, {"url": u, "kind": kind, "name": "", "archived": False,
                                  "added": time.strftime("%Y-%m-%d %H:%M")})
            have.add(u)
            added.append(u)
        _links_save(d)
    return {"ok": True, "added": added, "skipped": skipped, "blocked": blocked}


def links_update(urls: list, archived=None, remove: bool = False) -> dict:
    want = {_norm_url(u) for u in (urls or [])}
    with LINKS_LOCK:
        d = _links_load()
        keep, hit = [], 0
        for it in d["items"]:
            u = _norm_url(it.get("url", ""))
            if u in want:
                hit += 1
                if remove:
                    continue
                if archived is not None:
                    it["archived"] = bool(archived)
                    it["done_at"] = time.strftime("%Y-%m-%d %H:%M") if archived else ""
            keep.append(it)
        d["items"] = keep
        _links_save(d)
    return {"ok": True, "changed": hit}


def api_links(panel: "Panel", b: dict) -> dict:
    act = b.get("act", "")
    if act == "add":
        r = links_add(b.get("urls", ""))
        if r.get("added"):
            log("友链新增 %d 条" % len(r["added"]))
        return r
    if act == "archive":
        return links_update(b.get("urls") or [], archived=bool(b.get("on", True)))
    if act == "delete":
        return links_update(b.get("urls") or [], remove=True)
    if act == "skip":
        return links_skip_set(b.get("hosts") or [])
    if act == "download":
        u = _norm_url(b.get("url", ""))
        if skip_hit(u):
            return {"error": "这条在白名单里，不下载：%s" % u}
        kind = _link_kind(u)
        try:
            if kind == "语雀":
                if panel.yuque.running():
                    return {"error": "语雀同步正在跑，等它结束再下载这条"}
                r = panel.yuque.start({"url": u, "target": "", "sync": True, "rebuild": True})
                return {"ok": bool(r.get("started")), **r, "job": "yuque",
                        "hint": "已开始语雀下载，切到「语雀同步」看进度"}
            if kind == "公众号":
                bucket = panel.wx["album"] if "album_id=" in u else panel.wx["articles"]
                if bucket.running():
                    return {"error": "微信任务正在跑，等它结束再下载这条"}
                r = bucket.start({"kind": bucket.kind, "url": u, "urls": [u],
                                  "dest": "待归档/微信专辑" if bucket.kind == "album" else "待归档/微信文章",
                                  "rebuild": True})
                if r.get("error"):
                    return r
                return {"ok": True, **r, "job": "wechat",
                        "hint": "已开始下载，切到「微信专辑」看进度"}
            return {"error": "Windows 版还没有网页抓取（%s）：语雀和公众号可直接下载，网页请手动存" % kind}
        except Exception as e:
            return {"error": "启动下载失败：%r" % (e,)}
    return {"error": "未知动作"}


def gh_headers(token: str) -> dict:
    return {
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "kbpanel",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def gh_put_file(repo: str, token: str, path: str, data: bytes, message: str, branch: str) -> dict:
    """把文件写到仓库指定路径（已存在则更新）。走 Contents API，不依赖 git。"""
    api = "https://api.github.com/repos/%s/contents/%s" % (repo, urllib.parse.quote(path))
    hdr = gh_headers(token)
    sha = None
    try:
        url = api + "?ref=" + urllib.parse.quote(branch or "main")
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=40) as r:
            sha = json.loads(r.read().decode("utf-8")).get("sha")
    except Exception:
        sha = None
    payload = {"message": message, "content": base64.b64encode(data).decode()}
    if branch:
        payload["branch"] = branch
    if sha:
        payload["sha"] = sha
    req = urllib.request.Request(api, data=json.dumps(payload).encode("utf-8"),
                                 headers=dict(hdr, **{"Content-Type": "application/json"}), method="PUT")
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode("utf-8"))


def gh_list_dir(repo: str, token: str, path: str, branch: str) -> list:
    api = "https://api.github.com/repos/%s/contents/%s?ref=%s" % (
        repo, urllib.parse.quote(path), urllib.parse.quote(branch or "main"))
    with urllib.request.urlopen(urllib.request.Request(api, headers=gh_headers(token)), timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    if not isinstance(data, list):
        return []
    return [{"name": it.get("name", ""), "size": it.get("size", 0), "sha": it.get("sha", "")}
            for it in data if it.get("type") == "file"]


def gh_get_file(repo: str, token: str, path: str, branch: str) -> bytes:
    api = "https://api.github.com/repos/%s/contents/%s?ref=%s" % (
        repo, urllib.parse.quote(path), urllib.parse.quote(branch or "main"))
    hdr = gh_headers(token) if token else {"User-Agent": "kbpanel"}
    with urllib.request.urlopen(urllib.request.Request(api, headers=hdr), timeout=60) as r:
        meta = json.loads(r.read().decode("utf-8"))
    url = meta.get("download_url")
    if not url:
        raise RuntimeError("仓库没有返回 download_url")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kbpanel"}), timeout=600) as r:
        return r.read()


def gh_get_file2(repo: str, token: str, path: str, branch: str) -> bytes:
    """取文件字节，带多条通路：api 直出 raw → api 元数据里的 download_url → ghproxy 镜像。

    国内访问 raw.githubusercontent.com 常 502，所以先走 api 的 Accept: raw。
    """
    br = branch or "main"
    hdr = gh_headers(token) if token else {"User-Agent": "kbpanel"}
    raw_hdr = dict(hdr, **{"Accept": "application/vnd.github.raw"})
    api = "https://api.github.com/repos/%s/contents/%s?ref=%s" % (
        repo, urllib.parse.quote(path), urllib.parse.quote(br))
    last = None
    for attempt in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(api, headers=raw_hdr), timeout=120) as r:
                data = r.read()
            if data:
                return data
        except Exception as e:
            last = e
        if attempt == 0:
            time.sleep(1)
    try:
        return gh_get_file(repo, token, path, br)
    except Exception as e:
        last = e
    try:                                    # 公网镜像，公开仓库可用，不作为唯一依赖
        url = "https://ghproxy.net/https://raw.githubusercontent.com/%s/%s/%s" % (
            repo, urllib.parse.quote(br), urllib.parse.quote(path))
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kbpanel"}),
                                    timeout=120) as r:
            return r.read()
    except Exception as e:
        last = e
    raise last if last else RuntimeError("取不到 %s" % path)


def backup_push(panel) -> dict:
    repo = (panel.cfg.get("backup_repo") or "").strip()
    token = (panel.cfg.get("backup_token") or "").strip()
    branch = (panel.cfg.get("backup_branch") or "main").strip()
    sub = (panel.cfg.get("backup_path") or "backups").strip().strip("/")
    if not repo or "/" not in repo:
        return {"error": "请先在备份页填写仓库，格式 owner/repo"}
    if not token:
        return {"error": "缺少 GitHub Token：在备份页填入有 repo 权限的 token（只需一次）"}
    info = make_backup(bool(panel.cfg.get("backup_with_site")),
                       bool(panel.cfg.get("backup_include_archive")))
    data = Path(info["path"]).read_bytes()
    remote = "%s/%s" % (sub, info["name"])
    try:
        res = gh_put_file(repo, token, remote, data, "backup: %s" % info["name"], branch)
    except Exception as e:
        return {"error": "上传失败：%r" % (e,), "local": info}
    log("备份已上传 %s -> %s/%s (%d KB)" % (info["name"], repo, remote, len(data) // 1024))
    return {"ok": True, "local": info, "remote": remote,
            "url": (res.get("content") or {}).get("html_url", "")}


def _zip_docs_set(path: Path) -> set:
    """备份包里 docs 下的文件相对路径（不含 待归档），用来跟本地比差异。
    zip 和 Linux 那边打的 tar.gz 都吃；目录条目不算文件。"""
    out = set()
    try:
        if _is_tar(path):
            with tarfile.open(path, "r:gz") as tar:
                names = [m.name for m in tar.getmembers() if m.isfile()]
        else:
            with zipfile.ZipFile(path) as z:
                names = [i.filename for i in z.infolist() if not i.is_dir()]
    except Exception:
        return out
    for n in names:
        n = n.replace("\\", "/")
        if not n.startswith("docs/"):
            continue
        rel = n[5:]
        if not rel or rel.startswith(ARCHIVE_DIR + "/"):
            continue
        out.add(rel)
    return out


def _local_docs_set() -> set:
    out = set()
    if DOCS.is_dir():
        for p in DOCS.rglob("*"):
            if p.is_file():
                rel = p.relative_to(DOCS).as_posix()
                if rel.startswith(ARCHIVE_DIR + "/"):
                    continue
                out.add(rel)
    return out


def remote_pick(panel, name: str = "") -> dict:
    """挑远端要同步的包：给了名字用它，否则取最新一个 kb-*.zip。"""
    lst = backup_remote_list(panel)
    if lst.get("error"):
        return {"error": lst["error"]}
    items = [i for i in lst.get("items", [])
             if str(i.get("name", "")).startswith("kb-")
             and str(i.get("name", "")).endswith((".zip", ".tar.gz", ".tgz"))]
    if not items:
        return {"error": "远端备份目录里没有 kb-*.zip / kb-*.tar.gz"}
    items.sort(key=lambda x: x["name"], reverse=True)
    if name:
        hit = [i for i in items if i["name"] == name]
        if not hit:
            return {"error": "远端没有这个包：%s" % name}
        return {"item": hit[0], "items": items}
    return {"item": items[0], "items": items}


def remote_fetch(panel, name: str, size: int = 0) -> dict:
    """把远端包拉到 backups\\；本地已有同名的就不再下一遍。"""
    p = BACKUP_DIR / os.path.basename(name)
    if p.is_file() and (not size or p.stat().st_size == size):
        return {"path": p, "cached": True}
    repo = (panel.cfg.get("backup_repo") or "").strip()
    token = (panel.cfg.get("backup_token") or "").strip()
    branch = (panel.cfg.get("backup_branch") or "main").strip()
    sub = (panel.cfg.get("backup_path") or "backups").strip().strip("/")
    if not repo or not token:
        return {"error": "需要先填仓库和 token"}
    try:
        data = gh_get_file(repo, token, "%s/%s" % (sub, name), branch)
    except Exception as e:
        return {"error": "下载失败：%r" % (e,)}
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    log("从远端下载备份 %s（%d KB）" % (name, len(data) // 1024))
    return {"path": p, "cached": False, "bytes": len(data)}


def remote_diff(panel, name: str = "") -> dict:
    """远端的包 vs 本机 docs：多出来会被删、缺的会补上。"""
    pick = remote_pick(panel, name)
    if pick.get("error"):
        return pick
    it = pick["item"]
    got = remote_fetch(panel, it["name"], int(it.get("size") or 0))
    if got.get("error"):
        return got
    info = inspect_backup(it["name"])
    if info.get("error"):
        return info
    if info["bad"] or info["unsafe"]:
        return {"error": "包里有非预期路径：%s" % (info["bad"] or info["unsafe"])}
    rs, ls = _zip_docs_set(BACKUP_DIR / it["name"]), _local_docs_set()
    extra = sorted(ls - rs)
    missing = sorted(rs - ls)
    same = len(ls & rs)
    return {"ok": True, "name": it["name"], "remote_md": info["md"], "remote_files": len(rs),
            "local_files": len(ls), "same": same, "extra_count": len(extra),
            "missing_count": len(missing), "extra": extra[:30], "missing": missing[:30],
            "tops": info["tops"], "cached": got.get("cached", False),
            "candidates": [i["name"] for i in pick["items"][:12]]}


def remote_sync(panel, name: str = "", rebuild: bool = True) -> dict:
    """以远端为准：下载 → 快照 → 用远端包整体覆盖 docs（+mkdocs.yml/hooks/overrides）→ 重建。

    本地多出来的文件随之消失；docs\\待归档 不在包里，原样保留。
    """
    d = remote_diff(panel, name)
    if d.get("error"):
        return d
    snap = make_backup(prefix="pre-sync")
    r = restore_backup(d["name"], mode="all", snap=False)
    if r.get("error"):
        return {"error": r["error"], "snapshot": snap.get("name", ""), "diff": d}
    out = {"ok": True, "from": d["name"], "snapshot": snap.get("name", ""),
           "deleted": [x for x in d["extra"]], "added": [x for x in d["missing"]],
           "deleted_count": d["extra_count"], "added_count": d["missing_count"],
           "md": r.get("md"), "files": r.get("files"), "restored": r.get("restored")}
    if rebuild:
        ok, msg = panel.rebuild()
        out["rebuilt"] = ok
        out["build"] = "" if ok else msg[-500:]
    log("按远端同步完成：%s（删 %d 补 %d，快照 %s，重建%s）" % (
        d["name"], d["extra_count"], d["missing_count"], snap.get("name", ""),
        "成功" if out.get("rebuilt") else "未做/失败"))
    return out


# ---------------------------------------------------------------- 一键升级
UPD_DIR = DATA / "_upd"
UPD_LOG = DATA / "update.log"
APPBAK_DIR = DATA / "_appbak"


def _ver_tuple(v) -> tuple:
    nums = [int(x) for x in re.findall(r"\d+", str(v or ""))[:3]]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:3])


def upd_conf(panel) -> dict:
    cfg = panel.cfg
    return {"repo": (cfg.get("update_repo") or cfg.get("backup_repo") or "").strip(),
            "token": (cfg.get("update_token") or cfg.get("backup_token") or "").strip(),
            "branch": (cfg.get("update_branch") or cfg.get("backup_branch") or "main").strip(),
            "path": (cfg.get("update_path") or "updates").strip().strip("/")}


def update_manifest(panel) -> dict:
    """读仓库里的 updates/latest.json（清单本身很小，直接走 Contents API）。"""
    c = upd_conf(panel)
    if not c["repo"] or "/" not in c["repo"]:
        return {"error": "没配仓库：设置页填「更新仓库」(owner/repo)，或沿用备份仓库"}
    try:
        raw = gh_get_file2(c["repo"], c["token"], "%s/latest.json" % c["path"], c["branch"])
    except Exception as e:
        return {"error": "读不到 %s/latest.json：%r" % (c["path"], e)}
    try:
        m = json.loads(raw.decode("utf-8-sig"))
    except Exception:
        return {"error": "latest.json 不是合法 JSON"}
    if not m.get("ver"):
        return {"error": "latest.json 缺 ver 字段"}
    m["_repo"], m["_path"] = c["repo"], c["path"]
    return m


def update_check(panel) -> dict:
    m = update_manifest(panel)
    if m.get("error"):
        return m
    cur, new = APP_VER, str(m["ver"]).strip()
    return {"ok": True, "cur": cur, "ver": new, "newer": _ver_tuple(new) > _ver_tuple(cur),
            "date": str(m.get("date") or ""), "notes": m.get("notes") or [],
            "size": int(m.get("size") or 0), "sha256": str(m.get("sha256") or ""),
            "file": str(m.get("file") or ""), "hint": str(m.get("hint") or ""),
            "repo": m["_repo"]}


def update_apply(panel, force: bool = False) -> dict:
    """下载 → 校验 → 铺到 stage → 拉起 _updater.py（它负责停旧进程、覆盖、启新、探活回滚）。"""
    m = update_manifest(panel)
    if m.get("error"):
        return m
    cur, new = APP_VER, str(m["ver"]).strip()
    if not force and _ver_tuple(new) <= _ver_tuple(cur):
        return {"ok": True, "noop": True, "cur": cur, "ver": new,
                "msg": "已经是最新版本 %s" % cur}
    fn = str(m.get("file") or ("kbconsole-%s.zip" % new)).strip().lstrip("/")
    if "/" in fn or "\\" in fn:
        return {"error": "latest.json 的 file 不能带路径"}
    c = upd_conf(panel)
    try:
        blob = gh_get_file2(c["repo"], c["token"], "%s/%s" % (c["path"], fn), c["branch"])
    except Exception as e:
        return {"error": "下载新版本失败：%r" % (e,)}
    size = int(m.get("size") or 0)
    if size and len(blob) != size:
        return {"error": "包大小对不上：期望 %d，收到 %d" % (size, len(blob))}
    sha = str(m.get("sha256") or "").lower().strip()
    if not sha:
        return {"error": "清单里没有 sha256，拒绝升级（防止下到半个包）"}
    if hashlib.sha256(blob).hexdigest() != sha:
        return {"error": "sha256 对不上，包可能没下全，已放弃升级"}

    stage_root = UPD_DIR / ("stage-" + re.sub(r"[^\w.\-]", "_", new))
    if stage_root.exists():
        shutil.rmtree(stage_root, ignore_errors=True)
    stage = stage_root / "pkg"
    stage.mkdir(parents=True, exist_ok=True)
    (stage_root / fn).write_bytes(blob)
    try:
        _extract(stage_root / fn, stage)
    except Exception as e:
        return {"error": "包解不开：%r" % (e,)}
    tops = [p.name for p in stage.iterdir()]
    if not (stage / "app" / "kbpanel.py").is_file():
        return {"error": "包结构不对：没有 app/kbpanel.py（顶层：%s）" % ", ".join(tops)}

    bak = APPBAK_DIR / ("upd-%s-%s" % (new, time.strftime("%Y%m%d-%H%M%S")))
    bak.mkdir(parents=True, exist_ok=True)
    for name in ("app", "manual"):
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, bak / name, dirs_exist_ok=True)
    for name in ("README.md", "RELEASE.md"):
        if (ROOT / name).is_file():
            shutil.copy2(ROOT / name, bak / name)

    pyw = ROOT / "runtime" / "pythonw.exe"
    exe = str(pyw) if pyw.is_file() else sys.executable
    try:
        subprocess.Popen([exe, str(ROOT / "app" / "_updater.py"), str(stage), str(bak),
                          str(os.getpid()), str(int(panel.cfg.get("admin_port") or 8090)), new],
                         cwd=str(ROOT), creationflags=0x00000008 | 0x00000200)
    except Exception as e:
        return {"error": "拉起升级进程失败：%r" % (e,)}
    log("开始一键升级 %s -> %s（阶段目录 %s，备份 %s）" % (cur, new, stage, bak))
    return {"ok": True, "restarting": True, "cur": cur, "ver": new, "bak": str(bak),
            "notes": m.get("notes") or [], "log": str(UPD_LOG)}


def update_state() -> dict:
    """上次升级的结果（_updater.py 写的 data/update.json）。"""
    try:
        return json.loads((DATA / "update.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


# ---------------------------------------------------------------- 推送到 GitHub Pages（本地为主）
PAGES_TOPS = ("docs", "mkdocs.yml", "hooks", "overrides")


def pages_conf(panel) -> dict:
    """Pages 实际发布的是 gh-pages 分支的根目录（legacy 构建），所以推的是 site\\ 里的构建产物。"""
    cfg = panel.cfg
    return {"repo": (cfg.get("pages_repo") or cfg.get("backup_repo") or "").strip(),
            "token": (cfg.get("pages_token") or cfg.get("backup_token") or "").strip(),
            "branch": (cfg.get("pages_branch") or "gh-pages").strip() or "gh-pages",
            "branch_src": (cfg.get("pages_src_branch") or cfg.get("backup_branch") or "main").strip()}


def _git_blob_sha(data: bytes) -> str:
    """git 的 blob 标识：sha1("blob <长度>\\0" + 内容)，用来跟远端比是不是同一个文件。"""
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def gh_req(repo: str, token: str, path: str, method: str = "GET", payload=None,
           timeout: int = 90) -> dict:
    url = "https://api.github.com/repos/%s/%s" % (repo, path.lstrip("/"))
    hdr = gh_headers(token)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        hdr["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdr, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read()
    return json.loads(body.decode("utf-8")) if body else {}


def _pages_local() -> dict:
    """要推给 Pages 的构建产物：site\\** → 分支根（相对路径），外加 .nojekyll。

    site 没建过或文件太少就不让推，免得把 gh-pages 洗成空白。
    """
    site = ROOT / "site"
    out = {}
    if not site.is_dir():
        return out
    for f in site.rglob("*"):
        if f.is_file():
            out[f.relative_to(site).as_posix()] = f.read_bytes()
    out.setdefault(".nojekyll", b"")
    return out


def gh_tree_map(repo: str, token: str, branch: str) -> dict:
    """远端整棵树：{路径: (sha, 类型)}，只保留文件。"""
    data = gh_req(repo, token, "git/trees/%s?recursive=1" % urllib.parse.quote(branch), timeout=120)
    out = {}
    for it in data.get("tree", []):
        if it.get("type") == "blob":
            out[it["path"]] = it.get("sha", "")
    return out


def pages_diff(panel) -> dict:
    c = pages_conf(panel)
    if not c["repo"] or "/" not in c["repo"]:
        return {"error": "没配仓库：设置页填「Pages 仓库」，或沿用备份仓库"}
    if not c["token"]:
        return {"error": "缺少 GitHub Token（写仓库要用）"}
    local = _pages_local()
    if len(local) < 20:
        return {"error": "本机 site\\ 还没构建好（只有 %d 个文件）：先去「运行监控」点一次重建，或面板里跑 mkdocs build" % len(local)}
    try:
        remote = gh_tree_map(c["repo"], c["token"], c["branch"])
    except Exception as e:
        return {"error": "读不到 %s 分支：%r（分支不存在就先用命令行建一次 gh-deploy）" % (c["branch"], e)}
    add, change, same = [], [], 0
    for path, data in local.items():
        if path not in remote:
            add.append(path)
        elif remote[path] != _git_blob_sha(data):
            change.append(path)
        else:
            same += 1
    delete = sorted(set(remote) - set(local))
    return {"ok": True, "repo": c["repo"], "branch": c["branch"],
            "local_files": len(local), "remote_files": len(remote),
            "same": same, "add_count": len(add), "change_count": len(change),
            "delete_count": len(delete), "add": add[:40], "change": change[:40],
            "delete": delete[:40], "add_all": add, "change_all": change, "delete_all": delete}


def pages_pull_diff(panel) -> dict:
    """把 GitHub Pages 的知识库内容（仓库 main 上的 docs\\）跟本地 docs\\ 比一比。

    待归档 两边都不碰；mkdocs.yml / hooks / overrides 也不动，只同步文章内容。
    """
    c = pages_conf(panel)
    if not c["repo"] or "/" not in c["repo"]:
        return {"error": "没配仓库：设置页填「Pages 仓库」，或沿用备份仓库"}
    if not c["token"]:
        return {"error": "缺少 GitHub Token（读私有仓库要用）"}
    try:
        tree = gh_tree_map(c["repo"], c["token"], c["branch_src"])
    except Exception as e:
        return {"error": "读不到 %s 分支：%r" % (c["branch_src"], e)}
    pre = "docs/"
    arc = pre + ARCHIVE_DIR + "/"
    remote = {k: v for k, v in tree.items()
              if k.startswith(pre) and not k.startswith(arc)}
    local = {}
    if DOCS.is_dir():
        for f in DOCS.rglob("*"):
            rel = f.relative_to(ROOT).as_posix()
            if f.is_file() and not rel.startswith(arc):
                local[rel] = f
    add, change, same = [], [], 0
    for path, sha in remote.items():
        p = local.get(path)
        if p is None:
            add.append(path)
        else:
            try:
                if _git_blob_sha(p.read_bytes()) != sha:
                    change.append(path)
                else:
                    same += 1
            except OSError:
                change.append(path)
    delete = sorted(set(local) - set(remote))
    return {"ok": True, "repo": c["repo"], "branch": c["branch_src"],
            "remote_files": len(remote), "remote_md": sum(1 for k in remote if k.endswith(".md")),
            "local_files": len(local), "local_md": sum(1 for k in local if k.endswith(".md")),
            "same": same, "add_count": len(add), "change_count": len(change),
            "delete_count": len(delete), "add": add[:40], "change": change[:40],
            "delete": delete[:40], "add_all": add, "change_all": change, "delete_all": delete}


def pages_pull(panel, rebuild: bool = True, clean: bool = False) -> dict:
    """把 GitHub Pages 上的知识库内容拉到本地 docs\\（同名以远端为准）。

    默认「合并」：远端有就覆盖/补齐，本地独有的文件（图片、本地专有页面）一律保留
    —— 远端仓库 dotfile 排除了 *.assets，图片只在本地有，整目录覆盖会把图删光。
    勾了 clean 才把本地独有的挪进 data\\_deleted\\pull-<ts>（不直接删，可捞回来）。
    """
    d = pages_pull_diff(panel)
    if d.get("error"):
        return d
    c = pages_conf(panel)
    if not d["add_all"] and not d["change_all"] and not d["delete_all"]:
        return {"ok": True, "noop": True, "msg": "本地 docs 和 Pages 上的内容一致，不用同步"}
    snap = make_backup(prefix="pre-pull")
    trashed = 0
    try:
        (DOCS / ARCHIVE_DIR).mkdir(parents=True, exist_ok=True)

        def get_one(path):
            data = gh_get_file2(c["repo"], c["token"], path, c["branch_src"])
            dst = ROOT / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_name(dst.name + ".kbpart")
            tmp.write_bytes(data)
            os.replace(tmp, dst)
            return path

        err = None
        got = 0
        try:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=6) as pool:
                for _ in pool.map(get_one, sorted(d["add_all"] + d["change_all"])):
                    got += 1
        except Exception as e:
            err = e
        if err is not None:                    # 没拉全就退回快照，别留个半残的 docs
            log("从 Pages 拉取失败（%r），回滚到快照 %s" % (err, snap.get("name")))
            restore_backup(snap["name"], mode="docs", snap=False)
            raise err
        if clean and d["delete_all"]:
            box = DATA / "_deleted" / ("pull-" + time.strftime("%Y%m%d-%H%M%S"))
            for rel in d["delete_all"]:
                src = ROOT / rel
                if not src.is_file():
                    continue
                dst = box / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                trashed += 1
            for d0 in sorted((x for x in DOCS.rglob("*") if x.is_dir()),
                             key=lambda p: len(p.parts), reverse=True):
                if d0.name == ARCHIVE_DIR or d0 == DOCS:
                    continue
                try:
                    if not any(d0.iterdir()):
                        d0.rmdir()             # 搬空了的老目录顺手收掉，免得站点里留空壳
                except OSError:
                    pass
    except Exception as e:
        return {"error": "同步失败：%r（快照 %s 可回滚）" % (e, snap.get("name", ""))}

    out = {"ok": True, "from": "%s@%s" % (c["repo"], c["branch_src"]),
           "fetched": got, "added": len(d["add_all"]), "changed": len(d["change_all"]),
           "kept": len(d["delete_all"]) - trashed, "trashed": trashed,
           "snapshot": snap.get("name", ""),
           "files": sum(1 for x in DOCS.rglob("*") if x.is_file()),
           "md": sum(1 for x in DOCS.rglob("*.md") if x.is_file())}
    if rebuild:
        ok, msg = panel.rebuild()
        out["rebuilt"] = ok
        out["build"] = "" if ok else msg[-500:]
    log("已从 GitHub Pages 拉取内容：覆盖/新增 %d（远端共 %d 个文件），本地独留 %d（移入回收站 %d），快照 %s，重建%s"
        % (got, d["remote_files"], out["kept"], trashed, out["snapshot"],
           "成功" if out.get("rebuilt") else "未做/失败"))
    return out


def pages_push(panel, message: str = "", diff: dict = None) -> dict:
    """以本地为准：把 site\\ 整棵树做成一个 commit 推给 gh-pages，Pages 随后重建。

    用的是"整棵树替换"（不带 base_tree）：远端多出来的文件自然消失；CNAME 有就带上。
    """
    c = pages_conf(panel)
    d = diff or pages_diff(panel)
    if d.get("error"):
        return d
    add_all, change_all, delete_all = d["add_all"], d["change_all"], d["delete_all"]
    todo = add_all + change_all
    if not todo and not delete_all:
        return {"ok": True, "noop": True, "msg": "Pages 上的内容和本地 site\\ 一致，不用推"}
    local = _pages_local()
    try:
        head_sha = gh_req(c["repo"], c["token"],
                          "git/ref/heads/%s" % urllib.parse.quote(c["branch"]))["object"]["sha"]
    except Exception as e:
        return {"error": "读不到 %s 分支：%r" % (c["branch"], e)}
    try:
        remote = gh_tree_map(c["repo"], c["token"], c["branch"])
    except Exception:
        remote = {}
    if "CNAME" in remote and "CNAME" not in local:      # 自定义域名别被洗掉
        try:
            local["CNAME"] = gh_get_file2(c["repo"], c["token"], "CNAME", c["branch"])
            todo.append("CNAME")
        except Exception:
            pass

    blobs = {}

    def put_one(path):
        data = local[path]
        res = gh_req(c["repo"], c["token"], "git/blobs", method="POST",
                     payload={"content": base64.b64encode(data).decode(), "encoding": "base64"})
        return path, res["sha"]

    try:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=8) as pool:
            for path, sha in pool.map(put_one, todo):
                blobs[path] = sha
    except Exception as e:
        return {"error": "上传文件失败（已传 %d 个，这次没提交）：%r" % (len(blobs), e)}
    # 之前就一样的文件不用重传，直接沿用远端 sha（整树替换时这些也得在树里）
    for path in list(local):
        if path not in blobs:
            sha = remote.get(path)
            if sha:
                blobs[path] = sha
    entries = [{"path": p, "mode": "100644", "type": "blob", "sha": s} for p, s in blobs.items()]
    msg = message.strip() or ("site: 从 Windows 同步知识库站点（%d 改 %d 增 %d 删）"
                              % (len(change_all), len(add_all), len(delete_all)))
    try:
        tree = gh_req(c["repo"], c["token"], "git/trees", method="POST",
                      payload={"tree": entries}, timeout=300)
        commit = gh_req(c["repo"], c["token"], "git/commits", method="POST",
                        payload={"message": msg, "tree": tree["sha"], "parents": [head_sha]})
        gh_req(c["repo"], c["token"], "git/refs/heads/%s" % urllib.parse.quote(c["branch"]),
               method="PATCH", payload={"sha": commit["sha"], "force": False})
    except Exception as e:
        return {"error": "提交失败（文件已上传，分支没动）：%r" % (e,)}
    log("已推送 GitHub Pages：%s %s（增 %d 改 %d 删 %d，commit %s）" % (
        c["repo"], c["branch"], len(add_all), len(change_all), len(delete_all),
        commit["sha"][:7]))
    return {"ok": True, "commit": commit["sha"], "url": commit.get("html_url", ""),
            "add": len(add_all), "change": len(change_all), "delete": len(delete_all),
            "files": len(entries),
            "ver_hint": "Pages 会在 30–90 秒内重建，之后 https://%s 就是 Win 版内容"
                        % (c["repo"].split("/")[0].lower() + ".github.io")}


def backup_remote_list(panel) -> dict:
    repo = (panel.cfg.get("backup_repo") or "").strip()
    token = (panel.cfg.get("backup_token") or "").strip()
    branch = (panel.cfg.get("backup_branch") or "main").strip()
    sub = (panel.cfg.get("backup_path") or "backups").strip().strip("/")
    if not repo or not token:
        return {"error": "需要先填仓库和 token", "items": []}
    try:
        items = gh_list_dir(repo, token, sub, branch)
    except Exception as e:
        return {"error": "读取失败：%r" % (e,), "items": []}
    items.sort(key=lambda x: x["name"], reverse=True)
    return {"items": items}


# ---------------------------------------------------------------- 知识库（docs 一级目录）
KB_SKIP = ("images", "javascripts", "stylesheets", ARCHIVE_DIR)
KB_NAME_RE = re.compile(r"^[^\s./\\][^/\\]{0,39}$")
FM_RE = re.compile(r"^---\r?\n.*?\r?\n---\r?\n", re.S)


def words_of(text: str) -> int:
    """字数口径同 Linux：去掉 front-matter 后按非空白字符数。"""
    body = FM_RE.sub("", text or "", count=1)
    return len(re.sub(r"\s+", "", body))


def _kb_title(d: Path) -> str:
    pf = d / ".pages"
    if pf.exists():
        try:
            m = re.search(r"(?m)^title:\s*(.+?)\s*$", pf.read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            m = None
        if m:
            return m.group(1).strip().strip("'\"")
    return d.name


def kb_rows() -> list:
    rows = []
    if not DOCS.is_dir():
        return rows
    for d in sorted([x for x in DOCS.iterdir() if x.is_dir()
                     and not x.name.startswith(".") and x.name not in KB_SKIP],
                    key=lambda x: x.name.lower()):
        files = [p for p in d.rglob("*.md")]
        w = 0
        newest = 0.0
        for p in files:
            try:
                w += words_of(p.read_text(encoding="utf-8", errors="ignore"))
                newest = max(newest, p.stat().st_mtime)
            except OSError:
                pass
        rows.append({"name": d.name, "title": _kb_title(d), "files": len(files), "words": w,
                     "index": (d / "index.md").exists(), "pages": (d / ".pages").exists(),
                     "mtime": time.strftime("%Y-%m-%d", time.localtime(newest)) if newest else "-"})
    return rows


def _kb_dir(name: str) -> Path:
    name = (name or "").strip()
    if not KB_NAME_RE.match(name) or name in KB_SKIP:
        raise ValueError("名称不合法：不含斜杠，1–40 字，不能以点开头")
    p = (DOCS / name).resolve()
    if DOCS.resolve() not in p.parents:
        raise ValueError("越界")
    return p


def _pages_update(old: str, new) -> int:
    """各 .pages 里对 old 目录的引用改成 new（new 为空则删掉该行）。"""
    touched = 0
    if not DOCS.is_dir():
        return 0
    for pf in DOCS.rglob(".pages"):
        try:
            lines = pf.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        out, hit = [], False
        for ln in lines:
            if re.fullmatch(r"\s*-\s*%s\s*" % re.escape(old), ln):
                hit = True
                if new:
                    out.append("  - %s" % new)
                continue
            out.append(ln)
        if hit:
            try:
                pf.write_text("\n".join(out) + "\n", encoding="utf-8")
                touched += 1
            except OSError:
                pass
    return touched


def kb_new(name: str, title: str = "") -> dict:
    d = _kb_dir(name)
    if d.exists():
        raise ValueError("同名知识库已存在")
    d.mkdir(parents=True)
    t = (title or name).strip() or name
    (d / "index.md").write_text(
        "---\ntags:\n  - %s\n---\n\n# %s\n\n> 本知识库索引页，在此补充概述与阅读路线。\n" % (t, t),
        encoding="utf-8")
    # 只写 title，不写 nav：让目录内新加的 md 自动进导航，build --strict 不会报错
    (d / ".pages").write_text("title: %s\n" % t, encoding="utf-8")
    log("新建知识库 %s（%s）" % (name, t))
    return {"ok": True, "name": name, "title": t}


def kb_rename(old: str, new: str) -> dict:
    src, dst = _kb_dir(old), _kb_dir(new)
    if not src.is_dir():
        raise ValueError("知识库不存在：%s" % old)
    if dst.exists():
        raise ValueError("目标名称已存在")
    shutil.move(str(src), str(dst))
    refs = _pages_update(old, new)
    pf = dst / ".pages"
    if pf.exists():
        try:
            s = pf.read_text(encoding="utf-8", errors="ignore")
            s2 = re.sub(r"(?m)^title:\s*%s\s*$" % re.escape(old), "title: %s" % new, s)
            if s2 != s:
                pf.write_text(s2, encoding="utf-8")
        except OSError:
            pass
    log("知识库改名 %s -> %s（导航 %d 处）" % (old, new, refs))
    return {"ok": True, "from": old, "to": new, "pages_refs": refs}


def kb_delete(name: str) -> dict:
    d = _kb_dir(name)
    if not d.is_dir():
        raise ValueError("知识库不存在：%s" % name)
    trash = DATA / "_deleted"
    trash.mkdir(parents=True, exist_ok=True)
    dest = trash / ("kb-%s-%s" % (time.strftime("%Y%m%d-%H%M%S"), name))
    shutil.move(str(d), str(dest))
    refs = _pages_update(name, None)
    log("删除知识库 %s -> 回收站（导航摘 %d 处）" % (name, refs))
    return {"ok": True, "name": name, "moved_to": str(dest), "pages_refs": refs}


def fs_list(sub: str = "") -> dict:
    """列目录：目录在前，带 size/mtime；md 目录顺带数一下里面几篇。"""
    base = safe_path(sub)
    if not base.is_dir():
        raise ValueError("目录不存在")
    items = []

    def human(n: int) -> str:
        if n >= 1048576:
            return "%.1f MB" % (n / 1048576.0)
        if n >= 1024:
            return "%.0f KB" % (n / 1024.0)
        return "%d B" % n

    try:
        entries = sorted(base.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
    except OSError as e:
        raise ValueError("读目录失败：%s" % e)
    for it in entries:
        if it.name.startswith("."):
            continue
        try:
            st = it.stat()
        except OSError:
            continue
        if it.name == ARCHIVE_DIR and not sub:
            continue
        rel = (sub.strip("/") + "/" + it.name).strip("/")
        row = {"name": it.name, "path": rel, "dir": it.is_dir(),
               "mtime": time.strftime("%m-%d %H:%M", time.localtime(st.st_mtime))}
        if it.is_dir():
            n = 0
            try:
                n = sum(1 for f in it.rglob("*.md"))
            except OSError:
                pass
            row["md"] = n
            row["size"] = ""
        else:
            row["bytes"] = st.st_size
            row["size"] = human(st.st_size)
        items.append(row)
    parts = [p for p in (sub or "").strip("/").split("/") if p]
    return {"sub": (sub or "").strip("/"), "items": items,
            "crumbs": parts, "parent": "/".join(parts[:-1])}


def fs_mkdir(sub: str, name: str) -> dict:
    name = (name or "").strip().strip(".")
    if not name or "/" in name or "\\" in name:
        raise ValueError("文件夹名不合法")
    p = safe_path((sub or "").strip("/") + "/" + name)
    if p.exists():
        raise ValueError("已存在同名项")
    p.mkdir(parents=True)
    log("新建文件夹 %s" % p.relative_to(DOCS).as_posix())
    return {"ok": True, "path": p.relative_to(DOCS).as_posix()}


def _nav_fix(old_rel: str, new_rel: str) -> int:
    """重命名/移动后顺手改 mkdocs.yml 里 nav 的引用，别让导航点成 404。"""
    cfg = ROOT / "mkdocs.yml"
    if not cfg.exists():
        return 0
    try:
        txt = cfg.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0
    old, new = old_rel.replace("\\", "/"), new_rel.replace("\\", "/")
    pats = [(old, new)]
    if old.endswith("/index.md"):
        pats.append((old[:-9], new[:-9] if new.endswith("/index.md") else new))
    hits = 0
    for a, b in pats:
        c = txt.count(a)
        if c:
            hits += c
            txt = txt.replace(a, b)
    if hits:
        try:
            cfg.write_text(txt, encoding="utf-8")
        except OSError:
            return 0
    return hits


def fs_rename(rel: str, name: str) -> dict:
    name = (name or "").strip()
    if not name or "/" in name or "\\" in name:
        raise ValueError("名称不合法")
    src = safe_path(rel)
    if not src.exists():
        raise ValueError("源不存在")
    dst = src.parent / name
    if dst.exists():
        raise ValueError("目标已存在")
    shutil.move(str(src), str(dst))
    old_rel = src.relative_to(DOCS).as_posix()
    new_rel = dst.relative_to(DOCS).as_posix()
    fixed = _nav_fix(old_rel, new_rel)
    log("重命名 %s -> %s%s" % (old_rel, new_rel, ("（导航改 %d 处）" % fixed) if fixed else ""))
    return {"ok": True, "path": new_rel, "nav": fixed}


def fs_move(srcs, dst: str, mode: str = "move") -> dict:
    dst_dir = safe_path(dst)
    if not dst_dir.is_dir():
        raise ValueError("目标目录不存在")
    done, skipped = [], []
    for s in srcs or []:
        try:
            sp = safe_path(s)
            if not sp.exists():
                skipped.append({"path": s, "why": "源不存在"})
                continue
            if sp.is_dir() and (dst_dir == sp or sp in dst_dir.parents):
                skipped.append({"path": s, "why": "不能移进自己里面"})
                continue
            tgt = dst_dir / sp.name
            if tgt.exists():
                skipped.append({"path": s, "why": "目标已有同名项"})
                continue
            old_rel = sp.relative_to(DOCS).as_posix()
            if mode == "copy":
                if sp.is_dir():
                    shutil.copytree(str(sp), str(tgt))
                else:
                    shutil.copy2(str(sp), str(tgt))
            else:
                shutil.move(str(sp), str(tgt))
            done.append(old_rel)
            _nav_fix(old_rel, tgt.relative_to(DOCS).as_posix())
        except Exception as e:
            skipped.append({"path": s, "why": str(e)})
    log("文件%s %d 项 -> %s%s" % ("复制" if mode == "copy" else "移动",
                                 len(done), (dst or "/") if dst else "/",
                                 ("，跳过 %d" % len(skipped)) if skipped else ""))
    return {"ok": True, "done": done, "skipped": skipped}


def fs_delete(paths) -> dict:
    if not paths:
        raise ValueError("没选东西")
    trash = DATA / "_deleted" / time.strftime("%Y%m%d-%H%M%S")
    deleted = []
    for s in paths:
        try:
            p = safe_path(s)
            if not p.exists():
                continue
            rel = p.relative_to(DOCS)
            tgt = trash / rel
            tgt.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(tgt))
            deleted.append(p.relative_to(DOCS).as_posix() if p.exists() else rel.as_posix())
        except Exception:
            continue
    log("删除 %d 项 -> 回收站" % len(deleted))
    return {"ok": True, "deleted": deleted, "trash": str(trash)}


def fs_upload(sub: str, name: str, raw: bytes) -> dict:
    name = (name or "").strip()
    if not name or "/" in name or "\\" in name:
        raise ValueError("文件名不合法")
    p = safe_path((sub or "").strip("/") + "/" + name)
    if p.is_dir():
        raise ValueError("同名目录已存在")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(raw)
    log("上传 %s（%d 字节）" % (p.relative_to(DOCS).as_posix(), len(raw)))
    return {"ok": True, "path": p.relative_to(DOCS).as_posix(), "bytes": len(raw)}


def fs_pack(rel: str) -> tuple[str, bytes]:
    """下载：单文件原样返回；目录打成 zip。"""
    p = safe_path(rel)
    if not p.exists():
        raise ValueError("不存在")
    if p.is_file():
        return p.name, p.read_bytes()
    buf = io.BytesIO()
    base = p.relative_to(DOCS).as_posix()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in p.rglob("*"):
            if f.is_file():
                z.write(str(f), f.relative_to(p.parent).as_posix())
    log("打包下载 %s -> zip（%d 字节）" % (base, len(buf.getvalue())))
    return "%s.zip" % p.name, buf.getvalue()


def safe_path(rel: str) -> Path:
    rel = (rel or "").replace("\\", "/").lstrip("/")
    if ".." in rel.split("/"):
        raise ValueError("路径非法")
    p = (DOCS / rel).resolve()
    if DOCS.resolve() not in p.parents and p != DOCS.resolve():
        raise ValueError("越界")
    return p


def doc_tree() -> list:
    out = []

    def walk(d: Path, prefix: str):
        try:
            items = sorted(d.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
        except OSError:
            return
        for it in items:
            if it.name.startswith("."):
                continue
            rel = (prefix + "/" + it.name).lstrip("/")
            if it.is_dir():
                out.append({"type": "dir", "path": rel, "name": it.name})
                walk(it, rel)
            elif it.suffix.lower() == ".md":
                out.append({"type": "file", "path": rel, "name": it.name,
                            "size": it.stat().st_size})

    if DOCS.exists():
        walk(DOCS, "")
    return out


def read_doc(rel: str) -> dict:
    p = safe_path(rel)
    if not p.is_file():
        return {"error": "文件不存在"}
    return {"path": rel, "content": p.read_text(encoding="utf-8", errors="replace")}


def save_doc(b: dict) -> dict:
    rel = b.get("path", "")
    p = safe_path(rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(b.get("content", ""), encoding="utf-8")
    log("保存文档 %s" % rel)
    return {"ok": True, "path": rel}


def delete_doc(rel: str) -> dict:
    p = safe_path(rel)
    if not p.exists():
        return {"error": "文件不存在"}
    trash = DATA / "_deleted" / time.strftime("%Y%m%d-%H%M%S")
    trash.mkdir(parents=True, exist_ok=True)
    shutil.move(str(p), str(trash / p.name))
    log("删除文档 %s -> 回收站" % rel)
    return {"ok": True, "trash": str(trash)}


def tail(path: Path, n: int) -> list:
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return [mask_secret(x) for x in f.readlines()[-n:]]
    except OSError:
        return []


# ---------------------------------------------------------------- 设置/动作
def clean_custom(items) -> list:
    keys = {"b", "i", "x", "d", "s", "u", "c", "m"}
    out = []
    for it in (items or [])[:4]:
        if not isinstance(it, dict):
            continue
        key = str(it.get("key", ""))
        if key not in keys:
            continue
        try:
            div = int(it.get("div", 1))
        except Exception:
            div = 1
        if div not in (1, 1048576, 1073741824):
            div = 1
        try:
            dec = max(0, min(3, int(it.get("dec", 2))))
        except Exception:
            dec = 2
        out.append({"label": str(it.get("label", key))[:16] or key, "key": key,
                    "unit": str(it.get("unit", ""))[:8], "div": div, "dec": dec})
    return out


def api_save_settings(panel: Panel, b: dict) -> dict:
    cfg = dict(panel.cfg)
    for k in ("range", "autopush_interval", "site_port", "admin_port"):
        if k in b:
            try:
                cfg[k] = int(b[k])
            except Exception:
                pass
    for k in ("autopush", "smb_enabled"):
        if k in b:
            cfg[k] = bool(b[k])
    if "smb_name" in b and re.fullmatch(r"[A-Za-z0-9_\-]{1,32}", str(b["smb_name"])):
        cfg["smb_name"] = b["smb_name"]
    if "custom" in b:
        cfg["custom"] = clean_custom(b["custom"])
    cfg_save(cfg)
    panel.cfg = cfg
    panel.write_info()
    if b.get("apply_smb"):
        ok, msg = panel.smb_apply(bool(cfg.get("smb_enabled")))
        return {"ok": True, "cfg": cfg, "smb": {"ok": ok, "msg": msg}}
    return {"ok": True, "cfg": cfg}


def api_password(panel: Panel, b: dict, me: str = "") -> dict:
    old = str(b.get("old", ""))
    new = str(b.get("new", "")).strip()
    me = me or panel.token_line.split(":", 1)[0]
    if not check_login(me, old):
        return {"error": "原密码不对"}
    if len(new) < 6:
        return {"error": "新密码至少 6 位"}
    try:
        set_password(me, new)
    except ValueError as e:
        return {"error": str(e)}
    if me == panel.token_line.split(":", 1)[0]:
        panel.token_line = me + ":" + new
        try:
            TOKEN.write_text(panel.token_line, encoding="utf-8")
        except OSError:
            pass
        panel.write_info()
    log("%s 修改了自己的密码" % me)
    return {"ok": True}


def api_backup(panel: Panel, b: dict) -> dict:
    act = b.get("act", "")
    if act == "conf":
        for src, dst in (("repo", "backup_repo"), ("branch", "backup_branch"), ("path", "backup_path")):
            if src in b:
                panel.cfg[dst] = str(b.get(src) or "").strip()
        if b.get("token"):
            panel.cfg["backup_token"] = str(b["token"]).strip()
        if b.get("clear_token"):
            panel.cfg["backup_token"] = ""
        if "with_site" in b:
            panel.cfg["backup_with_site"] = bool(b["with_site"])
        if "include_archive" in b:
            panel.cfg["backup_include_archive"] = bool(b["include_archive"])
        cfg_save(panel.cfg)
        return {"ok": True}
    if act == "local":
        info = make_backup(bool(b.get("with_site", panel.cfg.get("backup_with_site"))),
                           bool(b.get("include_archive", panel.cfg.get("backup_include_archive"))))
        log("本地备份 %s（%.1f MB，%d 个文件，%s）" % (
            info["name"], info["size"] / 1048576.0, info["files"], info["note"]))
        return {"ok": True, "info": info}
    if act == "archive":
        r = make_backup_archive()
        if r.get("ok"):
            log("待归档备份 %s（%.1f MB，%d 个文件）" % (r["name"], r["size"] / 1048576.0, r["files"]))
        return r
    if act == "inspect":
        return inspect_backup(b.get("name", ""))
    if act == "restore_archive":
        r = restore_archive(b.get("name", ""))
        if r.get("ok"):
            ok, out = panel.rebuild()
            r["rebuilt"] = ok
            r["build"] = "" if ok else out[-500:]
            log("已恢复待归档 %s（%d 个文件），重建%s" % (r["from"], r["files"], "成功" if ok else "失败"))
        return r
    if act == "push":
        return backup_push(panel)
    if act == "list":
        return backup_remote_list(panel)
    if act == "restore":
        r = restore_backup(b.get("name", ""), str(b.get("mode") or "docs"))
        if r.get("ok"):
            ok, out = panel.rebuild()
            r["rebuilt"] = ok
            r["build"] = "" if ok else out[-500:]
            log("已从 %s 恢复（%s，快照 %s），重建%s" % (
                b.get("name", ""), r.get("mode"), r.get("snapshot"), "成功" if ok else "失败"))
        return r
    if act == "sync_preview":
        return remote_diff(panel, os.path.basename(str(b.get("name") or "")))
    if act == "sync":
        return remote_sync(panel, os.path.basename(str(b.get("name") or "")),
                           rebuild=bool(b.get("rebuild", True)))
    if act == "pull":
        name = os.path.basename(str(b.get("name") or ""))
        repo = (panel.cfg.get("backup_repo") or "").strip()
        token = (panel.cfg.get("backup_token") or "").strip()
        branch = (panel.cfg.get("backup_branch") or "main").strip()
        sub = (panel.cfg.get("backup_path") or "backups").strip().strip("/")
        if not name or not repo:
            return {"error": "缺少仓库或文件名"}
        try:
            data = gh_get_file(repo, token, "%s/%s" % (sub, name), branch)
        except Exception as e:
            return {"error": "下载失败：%r" % (e,)}
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        (BACKUP_DIR / name).write_bytes(data)
        r = restore_backup(name)
        if r.get("ok"):
            ok, out = panel.rebuild()
            r["rebuilt"] = ok
            r["build"] = "" if ok else out[-500:]
            log("已从远程 %s 拉取恢复，重建%s" % (name, "成功" if ok else "失败"))
        return r
    if act == "delete":
        p = BACKUP_DIR / os.path.basename(b.get("name", ""))
        if p.is_file():
            p.unlink()
        return {"ok": True}
    return {"error": "未知动作"}


def _md5_file(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


FP_TEXT_EXT = {".md", ".markdown", ".yml", ".yaml", ".css", ".js", ".html", ".json", ".txt"}


def _fp_one(p: Path) -> str:
    """文本类算 md5（改一个字就变），图片/二进制只认大小+时间——省掉几百次全盘读。"""
    if p.suffix.lower() in FP_TEXT_EXT:
        try:
            return _md5_file(p)
        except OSError:
            return "?"
    try:
        st = p.stat()
        return "b:%d:%d" % (st.st_size, int(st.st_mtime))
    except OSError:
        return "?"


def site_fingerprint() -> tuple:
    """参与构建的输入清单：docs（不含待归档）+ mkdocs.yml + hooks + overrides。

    文本靠 md5、二进制靠大小+时间，跟"拷贝导致 mtime 全变"这种误判基本无关，
    又能把算指纹的时间从秒级压到几十毫秒。
    """
    paths = {}
    for f in DOCS.rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith("docs/" + ARCHIVE_DIR + "/"):
            continue
        paths[rel] = _fp_one(f)
    one = ROOT / "mkdocs.yml"
    if one.is_file():
        paths["mkdocs.yml"] = _fp_one(one)
    for sub in ("hooks", "overrides"):
        d = ROOT / sub
        if not d.is_dir():
            continue
        for f in d.rglob("*"):
            if not f.is_file():
                continue
            rel = f.relative_to(ROOT).as_posix()
            if "__pycache__" in rel or f.suffix == ".pyc":   # 构建自己生成的缓存，不算输入
                continue
            paths[rel] = _fp_one(f)
    digest = hashlib.md5("\n".join("%s:%s" % (k, paths[k])
                                   for k in sorted(paths)).encode()).hexdigest()
    return digest, {"paths": paths, "files": len(paths)}


def changed_since(old: dict, new: dict) -> list:
    out = []
    for k in sorted(set(old) | set(new)):
        if old.get(k) != new.get(k):
            out.append(k)
    return out


def api_action(panel: Panel, b: dict) -> dict:
    act = b.get("act", "")
    if act == "rebuild":
        ok, out = panel.rebuild(force=bool(b.get("force")))
        lb = getattr(panel, "last_build", {}) or {}
        return {"ok": ok, "out": out, "skipped": bool(lb.get("skipped")),
                "changed": lb.get("changed") or []}
    if act == "autopush":
        ok, out = panel.git_publish(True)
        return {"ok": ok, "out": out}
    if act == "smb_on":
        panel.cfg["smb_enabled"] = True
        cfg_save(panel.cfg)
        ok, msg = panel.smb_apply(True)
        return {"ok": ok, "out": msg}
    if act == "smb_off":
        panel.cfg["smb_enabled"] = False
        cfg_save(panel.cfg)
        ok, msg = panel.smb_apply(False)
        return {"ok": ok, "out": msg}
    if act == "smb_repair":
        panel.cfg["smb_enabled"] = True
        cfg_save(panel.cfg)
        ok, msg = panel.smb_apply(True)
        return {"ok": ok, "out": msg, "share": panel.smb_info()}
    if act == "smb_shortcut":
        ok, msg = panel.smb_shortcuts()
        return {"ok": ok, "out": msg}
    if act == "share_client":
        ok, msg = panel.open_client()
        return {"ok": ok, "out": msg}
    if act == "fix_assets":
        # 只处理外部导入的目录：库里其它文档可能被 .pages / mkdocs.yml 的 nav 按文件名引用，
        # 整体目录化会让 nav 找不到文件，构建直接失败。
        sub = (b.get("sub") or "语雀下载").replace("\\", "/").strip("/")
        try:
            target = safe_path(sub)
        except Exception as e:
            return {"error": "目录非法：%r" % (e,)}
        if not target.is_dir():
            return {"error": "目录不存在：docs/%s" % sub}
        nz = normalize_docs(target)
        log("图片路径修复（docs/%s）：目录化 %d 篇，改写 %d 篇" % (sub, nz["moved"], nz["fixed"]))
        msg = "docs/%s 目录化 %d 篇，图片路径修正 %d 篇" % (sub, nz["moved"], nz["fixed"])
        if b.get("rebuild", True):
            ok, out = panel.rebuild()
            msg += "；" + ("已重建站点" if ok else "重建失败：" + out[-400:])
        return {"ok": True, "out": msg, "stat": nz}
    if act in ("site", "admin", "docs", "data", "local", "stage"):
        url = {"site": "http://127.0.0.1:%d/" % panel.cfg["site_port"],
               "admin": "http://127.0.0.1:%d/" % panel.cfg["admin_port"],
               "docs": str(DOCS), "data": str(DATA),
               "stage": str(YUQUE_STAGE),
               "local": "\\\\%s\\%s" % (local_ip(), panel.cfg.get("smb_name", "KB"))}[act]
        if act in ("site", "admin"):
            webbrowser.open(url)
        else:
            if act == "stage":
                YUQUE_STAGE.mkdir(parents=True, exist_ok=True)
            if hasattr(os, "startfile"):
                os.startfile(url)
        return {"ok": True, "out": url}
    return {"error": "未知动作"}


# ---------------------------------------------------------------- 托盘
def make_icon():
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((4, 6, 60, 58), radius=12, fill=(35, 42, 54, 255))
    d.rounded_rectangle((12, 14, 52, 50), radius=4, fill=(92, 158, 255, 40), outline=(92, 158, 255, 255), width=2)
    d.line((20, 24, 44, 24), fill=(230, 236, 245, 255), width=3)
    d.line((20, 33, 44, 33), fill=(230, 236, 245, 200), width=3)
    d.line((20, 42, 34, 42), fill=(230, 236, 245, 160), width=3)
    return img


def run_tray(panel: Panel, stop: threading.Event):
    import pystray
    from pystray import Menu, MenuItem as Item

    def open_site(icon=None, item=None):
        webbrowser.open("http://127.0.0.1:%d/" % panel.cfg["site_port"])

    def open_admin(icon=None, item=None):
        webbrowser.open("http://127.0.0.1:%d/" % panel.cfg["admin_port"])

    def open_docs(icon=None, item=None):
        os.startfile(str(DOCS))

    def open_data(icon=None, item=None):
        os.startfile(str(DATA))

    def do_rebuild(icon=None, item=None):
        ok, out = panel.rebuild()
        log("手动重建 %s" % ("OK" if ok else "FAIL"))
        notify("重建完成" if ok else "重建失败", out[-200:] or "无输出")

    def do_push(icon=None, item=None):
        ok, out = panel.git_publish(True)
        notify("已发布" if ok else "发布失败", out[-200:])

    def toggle_autopush(icon, item):
        panel.cfg["autopush"] = not panel.cfg["autopush"]
        cfg_save(panel.cfg)
        log("自动发布=%s" % panel.cfg["autopush"])

    def toggle_smb(icon, item):
        if panel.cfg.get("smb_enabled"):
            ok, msg = panel.smb_apply(False)
            if ok:
                panel.cfg["smb_enabled"] = False
        else:
            ok, msg = panel.smb_apply(True)
            if ok:
                panel.cfg["smb_enabled"] = True
        cfg_save(panel.cfg)
        notify("SMB 共享" + ("已开启" if panel.cfg["smb_enabled"] else "已关闭"), msg)

    def toggle_startup(icon, item):
        ok, msg = set_autostart(not is_autostart())
        notify("开机自启" + ("已开启" if is_autostart() else "已关闭"), msg)

    def open_log(icon=None, item=None):
        os.startfile(str(LOG)) if LOG.exists() else notify("暂无日志", "")

    def about(icon=None, item=None):
        notify(APP_NAME, "版本 %s\n站点 :%d\n面板 :%d\n数据 %s" %
               (APP_VER, panel.cfg["site_port"], panel.cfg["admin_port"], DATA))

    def notify(title, msg):
        try:
            icon.notify(msg, title)
        except Exception:
            pass

    def quit_app(icon, item):
        # pystray 在 Windows 上 icon.stop() 偶尔收不到消息循环的退出信号，托盘菜单会卡住；
        # 先挂一个 0.4 秒后无条件强退的兜底线程，再调 stop()。
        stop.set()

        def _force_exit():
            time.sleep(0.4)
            try:
                log("托盘退出")
            except Exception:
                pass
            os._exit(0)

        threading.Thread(target=_force_exit, daemon=True).start()
        try:
            icon.stop()
        except Exception:
            pass

    menu = Menu(
        Item("打开知识库站点", open_site, default=True),
        Item("打开管理面板", open_admin),
        Menu.SEPARATOR,
        Item("文档目录", open_docs),
        Item("数据目录", open_data),
        Menu.SEPARATOR,
        Item("重建站点", do_rebuild),
        Item("立即发布到 GitHub", do_push),
        Item("自动发布（5 分钟）", toggle_autopush, checked=lambda i: bool(panel.cfg.get("autopush"))),
        Item("SMB 共享", toggle_smb, checked=lambda i: bool(panel.cfg.get("smb_enabled"))),
        Item("共享连接向导", lambda i, it: panel.open_client()),
        Menu.SEPARATOR,
        Item("开机自启", toggle_startup, checked=lambda i: is_autostart()),
        Item("查看日志", open_log),
        Item("关于", about),
        Menu.SEPARATOR,
        Item("退出", quit_app),
    )
    icon = pystray.Icon("kbpanel", make_icon(), APP_NAME, menu)
    icon.run()


# ---------------------------------------------------------------- 自启
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def is_autostart() -> bool:
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            v, _ = winreg.QueryValueEx(k, "KBPanel")
            return bool(v)
    except Exception:
        return False


def set_autostart(on: bool) -> tuple[bool, str]:
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                exe = Path(sys.executable)
                pyw = exe.with_name("pythonw.exe")
                target = str(pyw if pyw.exists() else exe)
                cmd = '"%s" "%s"' % (target, Path(__file__).resolve())
                winreg.SetValueEx(k, "KBPanel", 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(k, "KBPanel")
                except FileNotFoundError:
                    pass
        return True, "已更新注册表启动项"
    except Exception as e:
        return False, repr(e)


# ---------------------------------------------------------------- 单实例 / 端口自愈
_KB_MUTEX = None


def _admin_alive(port: int, timeout: float = 1.5) -> bool:
    """端口上是否真有活着的面板（连得上但不响应 = 僵尸）。"""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            pass
    except Exception:
        return False
    try:
        urllib.request.urlopen("http://127.0.0.1:%d/api/me" % port, timeout=timeout)
        return True
    except urllib.error.HTTPError as e:
        return e.code in (401, 403)
    except Exception:
        return False


def _port_pids(port: int) -> list:
    """用 netstat 找监听该端口的 PID。"""
    pids = []
    if os.name != "nt":
        return pids
    try:
        out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=20,
                             creationflags=CREATIONFLAGS).stdout
        for line in out.splitlines():
            parts = line.split()
            if len(parts) < 5 or parts[0].upper() != "TCP" or parts[3].upper() != "LISTENING":
                continue
            if parts[1].endswith(":%d" % port):
                pid = parts[-1]
                if pid.isdigit() and int(pid) not in pids:
                    pids.append(int(pid))
    except Exception as e:
        log("netstat 解析失败：%r" % (e,))
    return pids


def _clear_stale(port: int) -> str:
    """端口被占：活着的返回 alive，连不上的当僵尸清掉。"""
    pids = [p for p in _port_pids(port) if p != os.getpid()]
    if not pids:
        return "free"
    if _admin_alive(port):
        return "alive"
    for pid in pids:
        try:
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True,
                           timeout=20, creationflags=CREATIONFLAGS)
            log("已清理僵尸进程 pid=%d（占用 %d）" % (pid, port))
        except Exception as e:
            log("结束 pid=%d 失败：%r" % (pid, e))
    time.sleep(1.0)
    return "cleared"


def _acquire_single() -> bool:
    """命名互斥量：第一个进程拿到，后来者直接让路。"""
    global _KB_MUTEX
    if os.name != "nt":
        return True
    try:
        _KB_MUTEX = ctypes.windll.kernel32.CreateMutexW(None, wintypes.BOOL(False), "Local\\KBConsole_kbpanel")
        return ctypes.windll.kernel32.GetLastError() != 183  # ERROR_ALREADY_EXISTS
    except Exception as e:
        log("创建互斥量失败（忽略）：%r" % (e,))
        return True


# ---------------------------------------------------------------- 启动
def main() -> int:
    DATA.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    # 已有实例：打开它，别起第二份
    if not _acquire_single():
        port0 = int(cfg_get().get("admin_port", 8090))
        log("检测到已运行实例，直接打开 :%d" % port0)
        webbrowser.open("http://127.0.0.1:%d/" % port0)
        return 0

    panel = Panel()
    no_tray = "--no-tray" in sys.argv or os.environ.get("KB_NO_TRAY") == "1"

    # 老配置 host 固定 127.0.0.1，局域网打不开面板；自动升到 0.0.0.0
    if str(panel.cfg.get("host") or "") == "127.0.0.1" and os.environ.get("KB_KEEP_LOCALHOST") != "1":
        panel.cfg["host"] = "0.0.0.0"
        cfg_save(panel.cfg)
        log("配置升级：host 127.0.0.1 -> 0.0.0.0（局域网可访问面板）")

    # 站点
    srv = start_static(int(panel.cfg["site_port"]), SITE if SITE.exists() else DOCS)
    panel.site_ok = srv is not None
    if srv:
        panel.cfg["site_port"] = srv.server_address[1]

    # 面板：先清僵尸再绑定
    admin = None
    base = int(panel.cfg["admin_port"])
    state = _clear_stale(base)
    if state == "alive":
        log("面板 :%d 已有存活实例，本次不重复启动" % base)
        webbrowser.open("http://127.0.0.1:%d/" % base)
        return 0
    for p in range(base, base + 10):
        try:
            admin = ThreadingHTTPServer((panel.cfg.get("host", "0.0.0.0"), p), make_panel_handler(panel))
            panel.cfg["admin_port"] = p
            break
        except OSError as e:
            log("面板端口 %d 绑定失败：%r" % (p, e))
    if admin is None:
        log("面板无法启动：%d 起连续 10 个端口都被占用" % base)
        if not no_tray:
            ctypes.windll.user32.MessageBoxW(None, "管理面板端口全被占用，启动失败。\n先重启电脑或结束残留的 pythonw.exe。", APP_NAME, 0x10)
        return 2
    threading.Thread(target=admin.serve_forever, daemon=True).start()
    log("面板已启动 http://%s:%d" % (panel.cfg.get("host", "0.0.0.0"), panel.cfg["admin_port"]))
    panel.write_info()

    threading.Thread(target=panel.sampler, daemon=True).start()
    threading.Thread(target=panel.autopush_loop, daemon=True).start()
    # SMB 默认开启：共享丢了就自动补一次（非管理员会失败，面板里再点修复）
    if panel.cfg.get("smb_enabled") and os.name == "nt":
        threading.Thread(target=panel.smb_ensure, daemon=True).start()
    panel.sample_once()

    token = panel.token_line
    log("账号：%s" % mask_secret(token))
    try:
        nscrub = scrub_log()
        if nscrub:
            log("已清理历史日志中的 %d 行口令" % nscrub)
    except Exception:
        pass

    stop = threading.Event()
    if no_tray:
        print(f"站点 http://127.0.0.1:{panel.cfg['site_port']}/")
        print(f"面板 http://127.0.0.1:{panel.cfg['admin_port']}/  账号 {mask_secret(token)}")
        try:
            while not stop.is_set():
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    else:
        try:
            run_tray(panel, stop)
        except Exception as e:
            log("托盘启动失败：%r，改用无界面模式" % (e,))
            ctypes.windll.user32.MessageBoxW(
                None, "托盘启动失败：%s\n\n可以用浏览器打开 http://127.0.0.1:%d/ 继续使用。"
                % (e, panel.cfg["admin_port"]), APP_NAME, 0x40)
            while not stop.is_set():
                time.sleep(1)
    log("正在退出，释放端口")
    try:
        admin.shutdown()
        admin.server_close()
    except Exception:
        pass
    try:
        if srv:
            srv.shutdown()
            srv.server_close()
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    try:
        _code = main()
    except BaseException:
        import traceback
        _tb = traceback.format_exc()
        try:
            (DATA / "boot.log").write_text(_tb, encoding="utf-8")
        except Exception:
            pass
        log("启动失败：\n" + _tb)
        try:
            if os.name == "nt" and "--no-tray" not in sys.argv:
                ctypes.windll.user32.MessageBoxW(None, "控制台启动失败：\n\n" + _tb[-1500:], APP_NAME, 0x10)
        except Exception:
            pass
        raise
    # 托盘退出后可能还有线程赖着不退，强制结束保证端口立刻释放
    os._exit(int(_code or 0))
