#!/usr/bin/env python3
"""运维知识库 · 管理面板（零依赖，只用标准库）

功能：
  - 服务状态：mkdocs-serve / versions / editor / autopush.timer，失败单元提示
  - 推送状态：工作区改动、ahead/behind、最近提交、autopush 最近日志、mike 版本、一键手动推送
  - 文档管理：树形列表、查看/编辑/新建/删除（删除进回收站）、字数
  - 标签管理：front-matter 标签统计、全局重命名
  - 知识库管理：按一级目录统计篇数/字数/更新时间
  - 备份：整库 tar.gz（docs + mkdocs.yml + hooks + requirements）、列表、下载、删除、保留最近 15 份
  - 恢复：从任意备份包还原（先自动快照当前状态，可回滚）、支持上传外部备份包
  - 外观：明/暗 + 5 套强调色，存在浏览器本地

鉴权：HTTP Basic，凭据在 /srv/mkdocs/admin.token（首行 user:pass）。
启动：ADMIN_PORT=8090 python3 server/admin_server.py
"""
from __future__ import annotations

import base64
import datetime
import gzip
import hashlib
import hmac
import html as html_lib
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import tarfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = os.environ.get("MK_HOME", "/srv/mkdocs")
REPO = Path(os.environ.get("REPO_DIR", f"{HOME}/repo")).resolve()
DOCS = REPO / "docs"
VENV = Path(os.environ.get("VENV_DIR", f"{HOME}/.venv"))
BACKUP = Path(os.environ.get("BACKUP_DIR", f"{HOME}/backup/admin")).resolve()
TRASH = BACKUP / "_deleted"
TOKEN_FILE = Path(os.environ.get("TOKEN_FILE", f"{HOME}/admin.token"))
PORT = int(os.environ.get("ADMIN_PORT", "8090"))
KEEP_BACKUPS = int(os.environ.get("KEEP_BACKUPS", "6"))
ARCHIVE_DIR = "待归档"          # 未归档内容：不进备份包，恢复时原样保留
GIT_ENV = {**os.environ,
           "GIT_SSH_COMMAND": "ssh -i /var/lib/mkdocs/.ssh/github_deploy2 -o IdentitiesOnly=yes -o StrictHostKeyChecking=no"}
LOCK = threading.Lock()
FM = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
USERS_FILE = BACKUP / "users.json"
EXT_TOKEN_FILE = BACKUP / "ext_token"   # 浏览器扩展用的访问令牌（明文，面板可查看/重置）
PAUSE_FILE = BACKUP / "collect_pause.json"   # 「暂停采集」开关：暂停后拒绝新的采集入库
_STATIC_GZ: dict = {}   # 静态资源 gzip 结果缓存：(路径, mtime) -> bytes
APP_VER = "1.7.51"          # 面板版本号（前端 header 显示）
EXT_VER = "1.7.1"          # 期望的扩展版本号（扩展 v 比它小就提示更新）
UPD_STATUS = BACKUP / "upgrade.json"   # 一键升级的进度/结果
VER_CACHE = BACKUP / "versions.json"  # 版本检查缓存（10 分钟）
UPD_SVC = "kb-self-upgrade.service"   # 升级用 oneshot 单元
GH_SLUG = "rainayom/RainAYOM.github.io"
_PVER_RE = re.compile(r'APP_VER\s*=\s*"([0-9][0-9.]*)"')
_token_lock = threading.Lock()


def collect_paused() -> bool:
    """采集是否被手动暂停。"""
    try:
        d = json.loads(PAUSE_FILE.read_text(encoding="utf-8"))
        return bool(isinstance(d, dict) and d.get("on"))
    except (OSError, ValueError):
        return False


def set_collect_paused(on: bool) -> dict:
    PAUSE_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        old = json.loads(PAUSE_FILE.read_text(encoding="utf-8"))
        if not isinstance(old, dict):
            old = {}
    except (OSError, ValueError):
        old = {}
    old["on"] = bool(on)
    old["at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    PAUSE_FILE.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        os.chmod(PAUSE_FILE, 0o644)
    except OSError:
        pass
    return {"ok": True, "paused": bool(on), "at": old["at"], "ver": APP_VER, "ext_ver": EXT_VER}


def ext_token(create: bool = False) -> str:
    """扩展令牌：首次调用时生成，存在 backup/admin/ext_token。"""
    try:
        t = EXT_TOKEN_FILE.read_text(encoding="utf-8").strip()
        if t:
            return t
    except OSError:
        pass
    if not create:
        return ""
    t = secrets.token_hex(16)
    try:
        EXT_TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        EXT_TOKEN_FILE.write_text(t, encoding="utf-8")
        os.chmod(EXT_TOKEN_FILE, 0o644)
    except OSError:
        return ""
    return t


# ---------------------------------------------------------------- 账号
def _pw_hash(pw: str, salt: str) -> str:
    return hashlib.sha256((salt + pw).encode("utf-8")).hexdigest()


def load_users() -> dict:
    """users.json 不存在时用 admin.token 里的账号初始化一次。"""
    with _token_lock:
        try:
            d = json.loads(USERS_FILE.read_text(encoding="utf-8"))
            if isinstance(d, dict) and d:
                return d
        except (OSError, ValueError):
            pass
        user, pwd = "admin", ""
        try:
            user, pwd = TOKEN_FILE.read_text().strip().splitlines()[0].split(":", 1)
        except Exception:
            pass
        d = {user: {"salt": secrets.token_hex(8), "hash": _pw_hash(pwd, ""), "role": "admin",
                    "disabled": False, "created": time.strftime("%Y-%m-%d %H:%M")}}
        d[user]["hash"] = _pw_hash(pwd, d[user]["salt"])
        save_users(d)
        return d


def save_users(d: dict):
    BACKUP.mkdir(parents=True, exist_ok=True)
    tmp = USERS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(USERS_FILE)


def check_login(user: str, pwd: str):
    it = load_users().get(user or "")
    if not it or it.get("disabled"):
        return None
    if not hmac.compare_digest(_pw_hash(pwd, it["salt"]), it["hash"]):
        return None
    return {"user": user, "role": it.get("role", "viewer")}


def set_password(user: str, pwd: str):
    d = load_users()
    if user not in d:
        raise ValueError("用户不存在")
    if len(pwd) < 6:
        raise ValueError("密码至少 6 位")
    d[user]["salt"] = secrets.token_hex(8)
    d[user]["hash"] = _pw_hash(pwd, d[user]["salt"])
    save_users(d)


def add_user(user: str, pwd: str, role: str):
    user = (user or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]{2,24}", user):
        raise ValueError("用户名 2-24 位字母、数字、下划线、点或横线")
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
    return {"ok": True}


def del_user(user: str, me: str):
    if user == me:
        raise ValueError("不能删除当前登录的自己")
    d = load_users()
    if user not in d:
        raise ValueError("用户不存在")
    admins = [u for u, v in d.items() if v.get("role") == "admin" and not v.get("disabled")]
    if d[user].get("role") == "admin" and len(admins) <= 1:
        raise ValueError("至少保留一个可登录的管理员")
    d.pop(user)
    save_users(d)
    return {"ok": True}


def toggle_user(user: str, me: str):
    d = load_users()
    if user not in d:
        raise ValueError("用户不存在")
    if user == me:
        raise ValueError("不能禁用自己")
    admins = [u for u, v in d.items() if v.get("role") == "admin" and not v.get("disabled")]
    if d[user].get("role") == "admin" and not d[user].get("disabled") and len(admins) <= 1:
        raise ValueError("至少保留一个可登录的管理员")
    d[user]["disabled"] = not d[user].get("disabled", False)
    save_users(d)
    return {"ok": True, "disabled": d[user]["disabled"]}


def api_users():
    d = load_users()
    return [{"user": u, "role": v.get("role", "viewer"), "disabled": bool(v.get("disabled")),
             "created": v.get("created", "")} for u, v in sorted(d.items())]


# ---------------------------------------------------------------- 工具
def run(cmd, timeout=25, env=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           cwd=str(REPO), env=env or GIT_ENV)
        return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except FileNotFoundError as e:
        return 127, "", str(e)


def safe_path(rel: str) -> Path:
    rel = (rel or "").strip().lstrip("/")
    p = (DOCS / rel).resolve()
    if DOCS not in p.parents and p != DOCS:
        raise ValueError("路径越界")
    if p.suffix.lower() != ".md":
        raise ValueError("只允许 .md")
    return p


def safe_file(rel: str) -> Path:
    """docs 下任意文件（图片、附件），只防越界。"""
    rel = (rel or "").strip().lstrip("/")
    p = (DOCS / rel).resolve()
    if DOCS not in p.parents and p != DOCS:
        raise ValueError("路径越界")
    if any(seg.startswith(".") for seg in Path(rel).parts):
        raise ValueError("不允许访问隐藏文件")
    return p


def parse_tags(text: str) -> list[str]:
    m = FM.match(text)
    if not m:
        return []
    tags: list[str] = []
    mode = False
    for line in m.group(1).splitlines():
        s = line.strip()
        if re.match(r"^tags\s*:", s):
            mode = True
            inline = s.split(":", 1)[1].strip().strip("[]")
            if inline:
                tags += [t.strip().strip("'\"") for t in inline.split(",") if t.strip()]
            continue
        if mode:
            if s.startswith("- "):
                tags.append(s[2:].strip().strip("'\""))
            elif s and not s.startswith("#"):
                mode = False
    return [t for t in dict.fromkeys(tags) if t]


def words_of(text: str) -> int:
    body = FM.sub("", text)
    return len(re.sub(r"\s+", "", body))


def iter_md():
    for p in sorted(DOCS.rglob("*.md")):
        if any(part.startswith(".") for part in p.relative_to(DOCS).parts):
            continue
        yield p


IMG_RE = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)|<img[^>]+src=[\"']([^\"']+)", re.I)


def _img_refs(text: str) -> list[str]:
    out = []
    for a, b in IMG_RE.findall(text):
        ref = a or b
        if ref:
            out.append(ref)
    return out


def svc(name: str):
    """一次 systemctl show 拿全状态；oneshot 跑完是 inactive，算「待触发」不算故障。"""
    rc, out, _ = run(["systemctl", "show", name, "-p", "ActiveState",
                      "-p", "UnitFileState", "-p", "Type"], 6, dict(os.environ))
    kv = dict(l.split("=", 1) for l in out.splitlines() if "=" in l)
    active = kv.get("ActiveState") or "unknown"
    enabled = kv.get("UnitFileState") or "-"
    typ = kv.get("Type") or ""
    ok = active in ("active", "activating")
    label = active
    if not ok and typ == "oneshot" and active == "inactive":
        ok, label = True, "待触发"
    item = {"name": name, "active": label, "enabled": enabled, "ok": ok}
    if name.endswith(".timer"):
        driven = name[:-6] + ".service"
        _rc, out2, _ = run(["systemctl", "show", driven, "-p", "ActiveState"],
                           6, dict(os.environ))
        dst = dict(l.split("=", 1) for l in out2.splitlines() if "=" in l).get("ActiveState", "")
        item["drives"] = driven
        if dst in ("active", "activating"):
            item.update(active="运行中", ok=True, running=True)
        elif active == "active":
            item.update(active="定时运行", ok=True)
    return item


# 固定列出的周边服务；mkdocs 开头的单元由 systemd 自动发现
def _unit_exists(name: str) -> bool:
    """unit 文件是否存在；不存在就不进「服务可用趋势」（换机器后没装的别再报红）。"""
    for base in ("/etc/systemd/system", "/usr/lib/systemd/system", "/run/systemd/system"):
        if os.path.exists(os.path.join(base, name)):
            return True
    return False

FIXED_SERVICES = ("smb.service", "nmb.service", "sshd.service", "nginx.service")
_svc_cache = {"t": 0.0, "v": []}


def discover_services() -> list[str]:
    """systemd 里所有 mkdocs*/kb-* 的 service/timer，加上固定的 smb/nmb/sshd/nginx。

    新装一个 mkdocs-xxx.service 不用改代码，刷新面板就出现在「服务可用趋势」里。
    """
    now = time.time()
    if _svc_cache["v"] and now - _svc_cache["t"] < 5:
        return list(_svc_cache["v"])

    names: list[str] = []
    rc, out, _ = run(["systemctl", "list-units", "--type=service", "--type=timer",
                      "--all", "--full", "--no-legend", "--no-pager", "--plain"],
                     8, dict(os.environ))
    for line in out.splitlines():
        parts = line.split()
        if not parts:
            continue
        unit = parts[0].lstrip("●*× ")
        if (unit.startswith("mkdocs") or unit.startswith("kb-")) \
                and unit.endswith((".service", ".timer")):
            names.append(unit)

    # 有 unit 文件但当前没被加载（disabled / 刚写完还没 daemon-reload）的也列上
    rc, out2, _ = run(["systemctl", "list-unit-files", "mkdocs*",
                       "--no-legend", "--no-pager"], 8, dict(os.environ))
    for line in out2.splitlines():
        parts = line.split()
        if parts and (parts[0].startswith("mkdocs") or parts[0].startswith("kb-")) \
                and parts[0] not in names:
            names.append(parts[0])

    # 由 timer 驱动的 oneshot 服务不再单列（否则同一件事出现两行：timer + 待触发的 service）
    allnames = set(names)
    names = [n for n in names
             if not (n.endswith(".service") and (n[:-8] + ".timer") in allnames)]

    ordered = sorted(set(names))
    ordered += [s for s in FIXED_SERVICES if s not in ordered and _unit_exists(s)]
    _svc_cache.update(t=now, v=ordered)
    return list(ordered)


# ---------------------------------------------------------------- 主机资源
_cpu_prev = {"total": 0, "idle": 0}


# ---------------------------------------------------------------- 主机/单元明细
_CPU_PREV_CORE = {}


def _cpu_snapshot():
    out = {}
    try:
        for line in Path("/proc/stat").read_text().splitlines():
            if not line.startswith("cpu"):
                continue
            parts = line.split()
            try:
                vals = [int(x) for x in parts[1:]]
            except ValueError:
                continue
            if len(vals) < 4:
                continue
            idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
            out[parts[0]] = (sum(vals), idle)
    except OSError:
        pass
    return out


def _cpu_delta(now, prev):
    res = {}
    for k, (tot, idl) in now.items():
        p = prev.get(k)
        if not p:
            continue
        dt, di = tot - p[0], idl - p[1]
        if dt > 0:
            res[k] = round(max(0.0, min(100.0, (1 - di / dt) * 100)), 1)
    return res


def _meminfo():
    d = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            try:
                d[k] = int(v.strip().split()[0]) * 1024
            except (ValueError, IndexError):
                continue
    except OSError:
        pass
    return d


def _disks():
    out = []
    seen = set()
    skip = {"tmpfs", "devtmpfs", "overlay", "squashfs", "proc", "sysfs", "cgroup",
            "cgroup2", "autofs", "ramfs", "nsfs", "fusectl", "debugfs", "tracefs",
            "securityfs", "pstore", "bpf", "mqueue", "hugetlbfs", "configfs", "efivarfs"}
    try:
        lines = Path("/proc/mounts").read_text().splitlines()
    except OSError:
        return out
    for line in lines:
        parts = line.split()
        if len(parts) < 3:
            continue
        dev, mnt, fst = parts[0], parts[1].replace("\\040", " "), parts[2]
        if fst in skip or mnt in seen:
            continue
        seen.add(mnt)
        try:
            st = os.statvfs(mnt)
        except OSError:
            continue
        total = st.f_blocks * st.f_frsize
        if total <= 0:
            continue
        free = st.f_bavail * st.f_frsize
        used = total - st.f_bfree * st.f_frsize
        inode_pct = 0.0
        if st.f_files:
            inode_pct = round((st.f_files - st.f_ffree) / st.f_files * 100, 1)
        out.append({"mount": mnt, "dev": dev, "fstype": fst,
                    "total": total, "used": used, "avail": free,
                    "pct": round(used / total * 100, 1), "inode_pct": inode_pct})
    out.sort(key=lambda x: -x["used"])
    uniq, seen_dev = [], set()
    for d in out:
        key = (d["dev"], d["pct"], d["total"])
        if d["dev"] in seen_dev and d["pct"] == 100.0:
            continue
        if key in seen_dev:
            continue
        seen_dev.add(key)
        uniq.append(d)
    return uniq[:10]


def _top_procs(limit=8):
    out = []
    _rc, txt, _e = run(["ps", "-eo", "pid,user:14,pcpu,pmem,rss,etime,args",
                        "--sort=-pcpu", "--no-headers"], 6, dict(os.environ))
    for line in (txt or "").splitlines():
        p = line.split(None, 6)
        if len(p) < 7 or p[6].startswith(("ps -eo", "ps -", "[kworker")):
            continue
        if len(out) >= limit:
            break
        try:
            out.append({"pid": int(p[0]), "user": p[1], "cpu": float(p[2]),
                        "mem": float(p[3]), "rss": int(p[4]) * 1024,
                        "etime": p[5], "cmd": p[6][:90]})
        except ValueError:
            continue
    return out


def host_detail():
    """CPU 型号/核数/频率/每核占用、内存明细、各挂载点、Top 进程。"""
    d = {}
    model, mhz = "", []
    try:
        txt = Path("/proc/cpuinfo").read_text()
        for line in txt.splitlines():
            if line.startswith("model name") and not model:
                model = line.split(":", 1)[1].strip()
            elif line.startswith("cpu MHz"):
                try:
                    mhz.append(float(line.split(":", 1)[1]))
                except ValueError:
                    pass
        d["cpu_threads"] = txt.count("processor\t") or (len(mhz) or os.cpu_count() or 0)
    except OSError:
        d["cpu_threads"] = os.cpu_count() or 0
    d["cpu_model"] = model
    try:
        cur = int(Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq").read_text().strip()) / 1000.0
        d["cpu_mhz"] = round(cur)
    except (OSError, ValueError):
        d["cpu_mhz"] = round(sum(mhz) / len(mhz)) if mhz else None
    try:
        d["cpu_max_mhz"] = round(float(Path("/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq").read_text().strip()) / 1000.0)
    except (OSError, ValueError):
        d["cpu_max_mhz"] = None
    # 物理核数：/sys 里 core_id 去重
    cores = set()
    try:
        for i in range(d.get("cpu_threads") or 0):
            base = "/sys/devices/system/cpu/cpu%d/topology/" % i
            cores.add((Path(base + "physical_package_id").read_text().strip(),
                       Path(base + "core_id").read_text().strip()))
        d["cpu_cores"] = len(cores) or None
    except (OSError, ValueError):
        d["cpu_cores"] = None
    snap = _cpu_snapshot()
    per = _cpu_delta(snap, _CPU_PREV_CORE)
    if snap:
        _CPU_PREV_CORE.clear()
        _CPU_PREV_CORE.update(snap)
    d["cpu_per_core"] = [per.get("cpu%d" % i) for i in range(d.get("cpu_threads") or 0)
                         if per.get("cpu%d" % i) is not None]
    mi = _meminfo()
    d["mem_free"] = mi.get("MemFree", 0)
    d["mem_avail"] = mi.get("MemAvailable", 0)
    d["mem_cached"] = mi.get("Cached", 0)
    d["mem_buffers"] = mi.get("Buffers", 0)
    sw_t, sw_f = mi.get("SwapTotal", 0), mi.get("SwapFree", 0)
    d["swap_total"], d["swap_used"] = sw_t, max(0, sw_t - sw_f)
    d["swap_pct"] = round(d["swap_used"] / sw_t * 100, 1) if sw_t else 0
    d["disks"] = _disks()
    d["top"] = _top_procs()
    return d


def unit_res(name):
    """单个 unit 的资源明细：主进程 CPU/线程/RSS、重启次数、退出码。"""
    info = {"unit": name}
    props = ["MainPID", "NRestarts", "ExecMainStatus", "ActiveState", "SubState",
             "MemoryCurrent", "CPUUsageNSec", "TasksCurrent", "Result"]
    _rc, txt, _e = run(["systemctl", "show", name] + ["-p" + p for p in props], 8, dict(os.environ))
    for line in (txt or "").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            info[k] = v.strip()
    pid = 0
    try:
        pid = int(info.get("MainPID") or 0)
    except ValueError:
        pid = 0
    info["pid"] = pid
    if pid > 0:
        try:
            st = Path("/proc/%d/status" % pid).read_text().splitlines()
            for line in st:
                if line.startswith(("Threads:", "VmRSS:", "VmSize:", "State:")):
                    k, v = line.split(":", 1)
                    info["proc_" + k.strip().lower()] = v.strip()
        except OSError:
            pass
        try:
            info["proc_cmd"] = Path("/proc/%d/cmdline" % pid).read_bytes().replace(b"\x00", b" ").decode("utf-8", "ignore")[:120]
        except OSError:
            pass
    for k in ("MemoryCurrent", "CPUUsageNSec", "TasksCurrent", "NRestarts", "ExecMainStatus"):
        v = info.get(k)
        if v is None or v == "" or v == "[not set]":
            info[k] = None
        else:
            try:
                info[k] = int(v)
            except ValueError:
                info[k] = None
    return info


def host_metrics():
    """CPU%（两次采样间隔内的平均）、内存、负载、运行时长。"""
    cpu = None
    try:
        first = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
        vals = [int(x) for x in first]
        total = sum(vals)
        idle = vals[3] + (vals[4] if len(vals) > 4 else 0)   # idle + iowait
        if _cpu_prev["total"] and total > _cpu_prev["total"]:
            dt = total - _cpu_prev["total"]
            di = idle - _cpu_prev["idle"]
            cpu = round(max(0.0, min(100.0, (1 - di / dt) * 100)), 1)
        _cpu_prev["total"], _cpu_prev["idle"] = total, idle
    except (OSError, ValueError, IndexError):
        pass

    mem = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines()[:5]:
            k, v = line.split(":", 1)
            mem[k] = int(v.strip().split()[0]) * 1024
    except (OSError, ValueError):
        pass

    total_mem = mem.get("MemTotal", 0)
    avail = mem.get("MemAvailable", mem.get("MemFree", 0))
    used = max(0, total_mem - avail)
    try:
        load1, load5, load15 = os.getloadavg()
    except OSError:
        load1 = load5 = load15 = 0.0
    try:
        up = float(Path("/proc/uptime").read_text().split()[0])
    except (OSError, ValueError):
        up = 0
    ip = ""
    try:
        _rc, out, _ = run(["hostname", "-I"], 5, dict(os.environ))
        ip = (out.split() or [""])[0]
    except Exception:  # noqa: BLE001
        pass
    return {"cpu": cpu, "mem_total": total_mem, "mem_used": used,
            "mem_pct": round(used / total_mem * 100, 1) if total_mem else 0,
            "load1": round(load1, 2), "load5": round(load5, 2), "load15": round(load15, 2),
            "uptime": uptime_str(up), "uptime_sec": int(up),
            "ip": ip, "host": os.uname().nodename if hasattr(os, "uname") else ""}


def uptime_str(sec: float) -> str:
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    d, h = divmod(h, 24)
    if d:
        return f"{d}天{h}小时"
    if h:
        return f"{h}小时{m}分"
    return f"{m}分"


# ---------------------------------------------------------------- 数据接口
def api_status(force: bool = False):
    """带缓存的状态汇总：docs 字数统计 + 若干 git/systemctl 调用本来要 2~3 秒，
    缓存 20 秒并让后台线程预热，页面打开时基本是秒出。"""
    now = time.time()
    _STATUS_LAST_HIT[0] = now
    with _STATUS_LOCK:
        cached = _STATUS_CACHE["data"]
        if not force and cached is not None and now - _STATUS_CACHE["ts"] < 60:
            return cached
        # 持锁计算：预热线程和用户请求同时到达时只算一遍，别叠加成 6 秒
        data = _status_compute()
        _STATUS_CACHE["ts"] = time.time()
        _STATUS_CACHE["data"] = data
        return data


_STATUS_CACHE = {"ts": 0.0, "data": None}
_STATUS_LOCK = threading.Lock()
_STATUS_LAST_HIT = [0.0]


def _status_warmer():
    """有人用过面板就每 40 秒后台刷一次缓存，下次进页面直接命中。"""
    while True:
        time.sleep(60)
        try:
            if time.time() - _STATUS_LAST_HIT[0] < 900:
                api_status(force=True)
        except Exception:  # noqa: BLE001
            pass


def _status_compute():
    services = [svc(s) for s in discover_services()]
    rc, failed, _ = run(["systemctl", "list-units", "--state=failed", "--no-legend",
                         "--no-pager", "--plain"], 8, dict(os.environ))
    failed_units = [l.split()[0] for l in failed.splitlines() if l.strip()]
    # list-units 偶尔把刚跑完的 oneshot（autopush）也算成 failed，这里用 is-failed 复核
    if failed_units:
        _keep = []
        for _u in failed_units:
            _rc2, _o2, _ = run(["systemctl", "is-failed", _u], 5, dict(os.environ))
            if (_o2 or "").strip() == "failed":
                _keep.append(_u)
        failed_units = _keep

    rc, log, _ = run(["journalctl", "-u", "mkdocs-autopush.service",
                      "-u", "mkdocs-autopush-hourly.service",
                      "-n", "12", "--no-pager", "-o", "cat"], 12, dict(os.environ))
    last_lines = [l for l in log.splitlines() if l.strip()][-6:]
    last_run = ""
    for l in reversed(last_lines):
        m = re.search(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]", l)
        if m:
            last_run = m.group(1)
            break

    rc, dirty, _ = run(["git", "status", "--porcelain"])
    changed = [l for l in dirty.splitlines() if l.strip()]
    rc, ahead, _ = run(["git", "rev-list", "--count", "origin/main..main"])
    rc2, behind, _ = run(["git", "rev-list", "--count", "main..origin/main"])
    rc, head, _ = run(["git", "log", "-1", "--format=%h|%ad|%s", "--date=format:%m-%d %H:%M"])
    rc, tag, _ = run(["git", "describe", "--tags", "--abbrev=0"])
    rc, mike, _ = run([str(VENV / "bin/mike"), "list"], 20)
    rc, df, _ = run(["df", "-h", str(HOME)], 8, dict(os.environ))
    df_line = df.splitlines()[-1].split() if df else []

    md_files = list(iter_md())
    # 分成两组统计：docs 只算正常文档，待归档单独一组（在「存储」页管理）
    groups = {
        "docs": {"files": 0, "words": 0, "md": 0, "img": 0, "imgs": set(), "newest": 0.0},
        "arc": {"files": 0, "words": 0, "md": 0, "img": 0, "imgs": set(), "newest": 0.0},
    }
    for p in md_files:
        try:
            rel = p.relative_to(DOCS).as_posix()
        except ValueError:
            rel = p.name
        is_arc = rel == "待归档" or rel.startswith("待归档/")
        g = groups["arc"] if is_arc else groups["docs"]
        g["files"] += 1
        if is_arc:
            # 待归档只统计篇数/体积，不读正文、不扫图片：900 多篇读一遍要 1 秒多，
            # 待归档的明细在「存储」页单独算，这里不需要
            try:
                st = p.stat()
                g["md"] += st.st_size
                g["newest"] = max(g["newest"], st.st_mtime)
            except OSError:
                pass
            continue
        try:
            st = p.stat()
            g["md"] += st.st_size
            g["newest"] = max(g["newest"], st.st_mtime)
            text = p.read_text(encoding="utf-8", errors="ignore")
            g["words"] += words_of(text)
        except OSError:
            continue
        # 统计本文引用的图片（同一张图多处引用只算一次）
        for ref in _img_refs(text):
            ref = ref.strip().strip("<>")
            if not ref or ref.startswith(("http://", "https://", "//", "data:", "mailto:", "#")):
                continue
            ref = urllib.parse.unquote(ref.split("#")[0].split("?")[0])
            try:
                ip = (p.parent / ref).resolve()
                if DOCS not in ip.parents or ip in g["imgs"] or not ip.is_file():
                    continue
                g["imgs"].add(ip)
                g["img"] += ip.stat().st_size
            except OSError:
                continue
    dg, ag = groups["docs"], groups["arc"]
    total_bytes = dg["md"] + dg["img"]
    arc_bytes = ag["md"] + ag["img"]

    host = host_metrics()
    try:
        host.update(host_detail())
    except Exception:  # noqa: BLE001
        pass
    ok_cnt = sum(1 for s in services if s["ok"])
    failed_res = []
    for _u in failed_units:
        try:
            failed_res.append(unit_res(_u))
        except Exception:  # noqa: BLE001
            pass
    global _last_sample
    svc_ok = sum(1 for x in services if x["ok"] and not x["name"].endswith(".timer"))
    svc_tot = sum(1 for x in services if not x["name"].endswith(".timer"))
    tmr_ok = sum(1 for x in services if x["ok"] and x["name"].endswith(".timer"))
    tmr_tot = sum(1 for x in services if x["name"].endswith(".timer"))
    _last_sample = (dg["files"], total_bytes, ok_cnt, len(services),
                    df_line[4] if len(df_line) > 4 else "0%",
                    host.get("cpu"), host.get("mem_pct"), dg["img"], dg["md"],
                    svc_ok, svc_tot, tmr_ok, tmr_tot)
    hist_add(*_last_sample)

    return {
        "services": services,
        "host": host,
        "failed_units": failed_units,
        "failed_res": failed_res,
        "autopush": {"last_run": last_run, "log": last_lines,
                     "timer_next": _timer_next()},
        "git": {"changed": len(changed), "changed_files": changed[:20],
                "ahead": ahead or "0", "behind": behind or "0",
                "head": head, "tag": tag},
        "mike": [l for l in mike.splitlines() if l.strip()],
        "disk": {"mount": df_line[5] if len(df_line) > 5 else "",
                 "size": df_line[1] if len(df_line) > 1 else "",
                 "used": df_line[2] if len(df_line) > 2 else "",
                 "avail": df_line[3] if len(df_line) > 3 else "",
                 "pct": df_line[4] if len(df_line) > 4 else ""},
        "docs": {"files": dg["files"], "words": dg["words"], "bytes": total_bytes,
                 "md_bytes": dg["md"], "img_bytes": dg["img"], "images": len(dg["imgs"]),
                 "newest": time.strftime("%Y-%m-%d %H:%M", time.localtime(dg["newest"])) if dg["newest"] else "-"},
        # 待归档只给篇数与正文体积；图片/总占用在「存储」页的 /api/docs/size 里精确统计
        "archive": {"files": ag["files"], "md_bytes": ag["md"], "approx": True,
                    "newest": time.strftime("%Y-%m-%d %H:%M", time.localtime(ag["newest"])) if ag["newest"] else "-"},
    }


def _timer_next():
    rc, out, _ = run(["systemctl", "list-timers", "mkdocs-autopush.timer",
                      "--no-pager", "--no-legend"], 8, dict(os.environ))
    for l in out.splitlines():
        m = re.search(r"(\w{3} \d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \S+)", l)
        if m:
            return m.group(1)
    return "-"


# ---------------------------------------------------------------- 历史采样（折线图）
HIST_FILE = BACKUP / "history.json"
HIST_KEEP = 10080        # 最多 10080 点 ≈ 7 天（1 分钟一点）
HIST_GAP = 55            # 相邻采样最小间隔（秒）
SAMPLE_EVERY = 60        # 后台采样周期（秒）
_hist_lock = threading.Lock()
_push_lock = threading.Lock()


def _hist_load() -> list[dict]:
    try:
        data = json.loads(HIST_FILE.read_text(encoding="utf-8"))
        return [p for p in data if isinstance(p, dict) and "t" in p]
    except (OSError, ValueError):
        return []


def hist_add(docs_files: int, docs_bytes: int, svc_ok: int, svc_total: int,
             disk_pct, cpu=None, mem_pct=None, img_bytes=None, md_bytes=None,
             svc_only_ok=None, svc_only_total=None, tmr_ok=None, tmr_total=None):
    """按最小间隔追加一个采样点，返回全部点。

    字段：t 时间 / d 篇数 / b 总体积 / i 引用图片体积 / x 正文体积
          s 在线服务数 / n 服务总数 / u 磁盘% / c CPU% / m 内存%
    """
    with _hist_lock:
        pts = _hist_load()
        now = int(time.time())
        if pts and now - int(pts[-1].get("t", 0)) < HIST_GAP:
            return pts
        try:
            pct = float(str(disk_pct).rstrip("%") or 0)
        except ValueError:
            pct = 0.0
        pts.append({"t": now, "d": docs_files, "b": docs_bytes,
                    "i": img_bytes, "x": md_bytes,
                    "s": svc_ok, "n": svc_total, "u": round(pct, 1),
                    "c": cpu, "m": mem_pct,
                    "so": svc_only_ok, "sn": svc_only_total,
                    "to": tmr_ok, "tn": tmr_total})
        pts = pts[-HIST_KEEP:]
        try:
            tmp = HIST_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(pts, separators=(",", ":")), encoding="utf-8")
            tmp.replace(HIST_FILE)
        except OSError:
            pass
        return pts


def _downsample(pts: list[dict], limit: int) -> list[dict]:
    """点太多时按桶取平均，避免前端画上万个点。"""
    if limit <= 0 or len(pts) <= limit:
        return pts
    step = len(pts) / limit
    out = []
    for i in range(limit):
        chunk = pts[int(i * step):max(int((i + 1) * step), int(i * step) + 1)]
        if not chunk:
            continue
        row = {"t": chunk[len(chunk) // 2]["t"]}
        for k in ("d", "b", "s", "n", "u", "c", "m", "i", "x", "so", "sn", "to", "tn"):
            vals = [p[k] for p in chunk if isinstance(p.get(k), (int, float))]
            row[k] = (sum(vals) / len(vals)) if vals else None
        for k in ("b", "i", "x"):   # 体积取桶内最大值，涨了看得见
            vals = [p[k] for p in chunk if isinstance(p.get(k), (int, float))]
            row[k] = max(vals) if vals else None
        out.append(row)
    return out


def api_history(qs=None):
    qs = qs or {}
    def num(key, default):
        try:
            return int(float(qs.get(key, [default])[0]))
        except (TypeError, ValueError, IndexError):
            return default
    frm, to = num("from", 0), num("to", 0)
    limit = max(50, min(2000, num("max", 600)))
    pts = hist_add(*_last_sample) if _last_sample else _hist_load()
    if frm:
        pts = [p for p in pts if p["t"] >= frm]
    if to:
        pts = [p for p in pts if p["t"] <= to]
    return {"points": _downsample(pts, limit), "gap": HIST_GAP,
            "keep": HIST_KEEP, "total": len(pts),
            "range": {"from": pts[0]["t"] if pts else 0,
                      "to": pts[-1]["t"] if pts else 0}}


_last_sample = ()


# ---------------------------------------------------------------- 站点设置
SETTINGS_FILE = BACKUP / "settings.json"
GH_TOKEN_FILE = BACKUP / "gh_token"
DEFAULT_GITHUB = {
    "owner_repo": "rainayom/RainAYOM.github.io",
    "branch": "gh-pages",
    "remote": "git@github.com:rainayom/RainAYOM.github.io.git",
    "auth": "ssh",
    "pages_url": "https://rainayom.github.io/",
    "ssh_key": "/var/lib/mkdocs/.ssh/github_deploy2",
}
DEFAULT_SETTINGS = {
    "title": "知识库管理面板",
    "site_base": "https://rainayom.github.io/",
    "links": [
        {"label": "服务器站点 :8000", "url": "http://192.168.7.40:8000/"},
        {"label": "GitHub 仓库", "url": "https://github.com/rainayom/RainAYOM.github.io"},
        {"label": "线上 Pages", "url": "https://rainayom.github.io/"},
    ],
    "range": 21600,
    "refresh": 0,
    "github": json.loads(json.dumps(DEFAULT_GITHUB)),
    "custom": [],
}
# 自定义指标允许的数据源：历史点字段 → 含义
CUSTOM_KEYS = {
    "b": "文档整体占用（字节）",
    "i": "引用图片占用（字节）",
    "x": "正文占用（字节）",
    "d": "文档篇数",
    "s": "在线服务数",
    "u": "磁盘使用率（%）",
    "c": "CPU 使用率（%）",
    "m": "内存使用率（%）",
}


def load_settings() -> dict:
    d = json.loads(json.dumps(DEFAULT_SETTINGS))
    try:
        raw = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raw = {}
    if not isinstance(raw, dict):
        return d
    for k in ("title", "site_base"):
        if isinstance(raw.get(k), str) and raw[k].strip():
            d[k] = raw[k].strip()
    if isinstance(raw.get("links"), list) and raw["links"]:
        links = []
        for it in raw["links"][:6]:
            if isinstance(it, dict) and str(it.get("url", "")).startswith(("http://", "https://")):
                links.append({"label": str(it.get("label") or it["url"])[:24], "url": str(it["url"])})
        if links:
            d["links"] = links
    for k, allowed in (("range", (3600, 21600, 86400, 604800)), ("refresh", (0, 5, 30, 60))):
        try:
            v = int(raw.get(k, d[k]))
        except (TypeError, ValueError):
            v = d[k]
        if v in allowed:
            d[k] = v
    if isinstance(raw.get("github"), dict):
        g = json.loads(json.dumps(DEFAULT_GITHUB))
        for k in ("owner_repo", "branch", "remote"):
            if isinstance(raw["github"].get(k), str) and raw["github"][k].strip():
                g[k] = raw["github"][k].strip()[:200]
        for k in ("auth", "pages_url", "ssh_key"):
            if isinstance(raw["github"].get(k), str) and raw["github"][k].strip():
                g[k] = raw["github"][k].strip()[:200]
        d["github"] = g
    if isinstance(raw.get("custom"), list):
        d["custom"] = _clean_custom(raw["custom"])
    return d


def _clean_custom(items) -> list:
    out = []
    for it in (items or [])[:4]:
        if not isinstance(it, dict):
            continue
        key = str(it.get("key", "")).strip()
        if key not in CUSTOM_KEYS:
            continue
        try:
            div = int(it.get("div", 1))
            dec = int(it.get("dec", 1))
        except (TypeError, ValueError):
            div, dec = 1, 1
        if div not in (1, 1048576, 1073741824):
            div = 1
        out.append({"label": str(it.get("label") or CUSTOM_KEYS[key])[:16],
                    "key": key,
                    "unit": str(it.get("unit") or "")[:8],
                    "div": div,
                    "dec": max(0, min(3, dec))})
    return out


def save_settings(data: dict) -> dict:
    cur = load_settings()
    title = str(data.get("title") or cur["title"]).strip()[:40] or cur["title"]
    base = str(data.get("site_base") or cur["site_base"]).strip()
    if not re.match(r"^https?://", base):
        raise ValueError("站点根地址要以 http:// 或 https:// 开头")
    if not base.endswith("/"):
        base += "/"
    links = []
    for it in (data.get("links") or [])[:6]:
        url = str((it or {}).get("url", "")).strip()
        if not url:
            continue
        if not re.match(r"^https?://", url):
            raise ValueError("入口地址要以 http:// 或 https:// 开头")
        links.append({"label": (str(it.get("label") or url).strip())[:24], "url": url})
    if not links:
        raise ValueError("至少保留一个入口")
    rng = int(data.get("range") or cur["range"])
    if rng not in (3600, 21600, 86400, 604800):
        rng = cur["range"]
    ref = int(data.get("refresh") or 0)
    if ref not in (0, 5, 30, 60):
        ref = 0
    custom = _clean_custom(data.get("custom", cur.get("custom", [])))
    cur.update({"title": title, "site_base": base, "links": links, "range": rng,
                "refresh": ref, "custom": custom})
    try:
        tmp = SETTINGS_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(SETTINGS_FILE)
    except OSError as e:
        raise ValueError(f"写入设置失败：{e}")
    return {"ok": True, "settings": cur}


# ---------------------------------------------------------------- GitHub 发布
def gh_token() -> str:
    try:
        return GH_TOKEN_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _gh_cfg() -> dict:
    return load_settings()["github"]


def _remote_url(g=None) -> str:
    g = g or _gh_cfg()
    if g.get("auth") == "token" and gh_token():
        return f"https://x-access-token:{gh_token()}@github.com/{g['owner_repo']}.git"
    # ssh 私钥丢了（换机/重装后常见）就退回 https，别让整页报“GitHub 连不上”
    if g.get("auth") == "ssh":
        key = str(g.get("ssh_key") or "")
        if not key or not os.path.exists(key):
            return f"https://github.com/{g['owner_repo']}.git"
    return g["remote"]


def _git_env_for(g=None) -> dict:
    g = g or _gh_cfg()
    env = dict(os.environ)
    if g.get("auth") == "ssh" and g.get("ssh_key"):
        env["GIT_SSH_COMMAND"] = (f"ssh -i {g['ssh_key']} -o IdentitiesOnly=yes "
                                  f"-o StrictHostKeyChecking=no -o BatchMode=yes")
    env["GIT_TERMINAL_PROMPT"] = "0"
    return env


def _mask(s: str) -> str:
    t = gh_token()
    if t and t in s:
        s = s.replace(t, "***")
    return s


def gh_status() -> dict:
    g = _gh_cfg()
    rc, out, err = run(["git", "remote", "-v"], 10)
    remote_line = next((l for l in out.splitlines() if l.startswith("origin")), "")
    rc2, head, _ = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], 10)
    rc3, tag, _ = run(["git", "describe", "--tags", "--abbrev=0"], 10)
    return {
        "config": {**g, "ssh_key": g.get("ssh_key", "")},
        "token_set": bool(gh_token()),
        "remote": _mask(remote_line),
        "branch": head if rc2 == 0 else "",
        "last_tag": tag if rc3 == 0 else "",
        "site_url": g.get("pages_url", ""),
        "assets": gh_assets(),
    }


def save_gh_config(b: dict) -> dict:
    cur = load_settings()
    g = cur["github"]
    repo = str(b.get("owner_repo") or g["owner_repo"]).strip()
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,60}/[A-Za-z0-9_.-]{1,100}", repo):
        raise ValueError("仓库要写成 owner/repo，例如 rainayom/RainAYOM.github.io")
    branch = str(b.get("branch") or g["branch"]).strip() or "gh-pages"
    remote = str(b.get("remote") or g["remote"]).strip()
    if remote and not re.match(r"^(https?://|git@|ssh://)", remote):
        raise ValueError("远端地址要以 https:// 、git@ 或 ssh:// 开头")
    auth = str(b.get("auth") or g["auth"]).strip()
    if auth not in ("ssh", "token"):
        raise ValueError("认证方式只能是 ssh 或 token")
    pages_url = str(b.get("pages_url") or g["pages_url"]).strip()
    if pages_url and not re.match(r"^https?://", pages_url):
        raise ValueError("Pages 地址要以 http:// 或 https:// 开头")
    ssh_key = str(b.get("ssh_key") or g.get("ssh_key", "")).strip()
    if auth == "ssh" and not (ssh_key and os.path.exists(ssh_key)):
        raise ValueError(f"ssh 认证需要可用的私钥文件：{ssh_key or '(未填写)'}")
    token = str(b.get("token") or "").strip()
    if token:
        if not re.fullmatch(r"[A-Za-z0-9_\-]{20,200}", token):
            raise ValueError("Token 格式不对（应为一串字母数字）")
        GH_TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        GH_TOKEN_FILE.write_text(token, encoding="utf-8")
        os.chmod(GH_TOKEN_FILE, 0o600)
    g.update({"owner_repo": repo, "branch": branch, "remote": remote,
              "auth": auth, "pages_url": pages_url, "ssh_key": ssh_key})
    cur["github"] = g
    tmp = SETTINGS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(SETTINGS_FILE)
    return {"ok": True, "config": g, "token_set": bool(gh_token())}


def gh_test() -> dict:
    """真连一次远端，验证私钥 / token 是否可用。"""
    g = _gh_cfg()
    url = _remote_url(g)
    rc, out, err = run(["git", "ls-remote", "--heads", url], 35, _git_env_for(g))
    if rc != 0:
        msg = _mask((err or out).strip())[:400] or f"git ls-remote 返回 {rc}"
        return {"ok": False, "msg": msg}
    heads = [l.split("refs/heads/")[-1] for l in out.splitlines() if "refs/heads/" in l]
    has_branch = g["branch"] in heads
    return {"ok": True, "msg": f"连接成功，远端 {len(heads)} 个分支"
            + (f"，{g['branch']} 已存在" if has_branch else f"，还没有 {g['branch']}（首次发布会创建）"),
            "branches": heads[:12], "has_branch": has_branch}


def _gh_api(method: str, path: str, payload=None, timeout=40):
    token = gh_token()
    if not token:
        raise ValueError("还没配置 GitHub Token，请先在发布向导第 2 步填入")
    url = path if path.startswith("http") else "https://api.github.com" + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "kb-admin-panel")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
            return r.status, (json.loads(body) if body.strip() else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(raw)
        except ValueError:
            j = {"message": raw}
        return e.code, j
    except urllib.error.URLError as e:
        raise ValueError(f"连不上 GitHub API：{e.reason}")


def gh_pages() -> dict:
    g = _gh_cfg()
    code, j = _gh_api("POST", f"/repos/{g['owner_repo']}/pages",
                      {"source": {"branch": g["branch"], "path": "/"}})
    if code in (201, 204):
        return {"ok": True, "msg": f"已为 {g['branch']} 分支启用 GitHub Pages：{g['pages_url']}"}
    if code == 409:
        return {"ok": True, "msg": "GitHub Pages 已经启用过，无需重复开启"}
    if code == 404:
        return {"ok": False, "msg": "仓库或分支不存在，或 Token 没有 repo 权限"}
    return {"ok": False, "msg": f"GitHub 返回 {code}：{j.get('message', '')}"[:300]}


def _pgp_out() -> Path:
    return Path(f"{HOME}/packaging/out")


def gh_assets() -> list:
    d = _pgp_out()
    try:
        return sorted([p.name for p in d.glob("*.tar.gz")], reverse=True)[:20]
    except OSError:
        return []


def gh_release(b: dict) -> dict:
    g = _gh_cfg()
    tag = str(b.get("tag") or "").strip()
    if not re.fullmatch(r"v?\d+\.\d+(\.\d+)?([-.][A-Za-z0-9.]+)?", tag):
        raise ValueError("版本号形如 v1.4.0")
    name = str(b.get("name") or tag).strip()[:120]
    body = str(b.get("body") or "")[:60000]
    pre = bool(b.get("prerelease"))
    code, j = _gh_api("POST", f"/repos/{g['owner_repo']}/releases", {
        "tag_name": tag, "name": name, "body": body,
        "draft": False, "prerelease": pre,
    })
    if code not in (200, 201):
        return {"ok": False, "msg": f"GitHub 返回 {code}：{j.get('message', '')}"[:300]}
    rel = {"ok": True, "msg": f"Release {tag} 已创建", "html_url": j.get("html_url", ""), "assets": []}
    want = [a for a in (b.get("assets") or []) if re.fullmatch(r"[A-Za-z0-9._-]+\.tar\.gz", a)]
    if want and j.get("upload_url"):
        up = j["upload_url"].split("{")[0]
        for fname in want[:4]:
            f = _pgp_out() / fname
            if not f.exists():
                rel["assets"].append(f"{fname}：文件不存在")
                continue
            rc, out, err = run(["curl", "-sS", "-X", "POST", f"{up}?name={fname}",
                                "-H", f"Authorization: Bearer {gh_token()}",
                                "-H", "Content-Type: application/gzip",
                                "-H", "User-Agent: kb-admin-panel",
                                "--data-binary", f"@{f}"], 180, dict(os.environ))
            ok = rc == 0 and '"state"' in out
            rel["assets"].append(f"{fname}：{'已上传' if ok else '上传失败'}")
    return rel


def _hist_sampler():
    while True:
        time.sleep(SAMPLE_EVERY)
        try:
            api_status()
        except Exception:  # noqa: BLE001
            pass


def api_pushlog(days=7, limit=120):
    """把 autopush 的 journal 按「一次发布」聚合成可读列表。"""
    rc, out, err = run(["journalctl", "-u", "mkdocs-autopush.service",
                        "-u", "mkdocs-autopush-hourly.service",
                        "--since", f"{int(days)} days ago",
                        "-o", "cat", "--no-pager", "-n", "4000"], 30, dict(os.environ))
    if rc != 0 and not out:
        raise ValueError(f"读日志失败：{err[:200]}")
    runs = []
    for line in out.splitlines():
        m = re.match(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]\s?(.*)", line)
        if not m:
            if runs and line.strip().startswith(("PermissionError", "error", "Traceback")):
                runs[-1]["lines"].append(line.strip()[:200])
            continue
        ts, txt = m.group(1), m.group(2).strip()
        if not txt:
            continue
        try:
            epoch = time.mktime(time.strptime(ts, "%Y-%m-%d %H:%M:%S"))
        except ValueError:
            epoch = 0
        new_run = False
        if not runs:
            new_run = True
        elif "全量模式" in txt:
            new_run = True
        elif "标签无需补全" in txt and epoch - runs[-1]["t"] >= 60:
            new_run = True     # 上一条已经过去一分钟，说明是新一轮定时
        if new_run:
            runs.append({"t": epoch, "time": ts, "lines": []})
        runs[-1]["lines"].append(txt)
    rows = []
    for r in runs[-int(limit):]:
        txt = "\n".join(r["lines"])
        low = txt.lower()
        bad = ("失败" in txt) or ("error" in low) or ("permission denied" in low)
        done = ("完成，pages" in low) or ("推送 gh-pages" in low)
        rows.append({"time": r["time"], "text": txt[:800],
                     "ok": bool(done and not bad), "bad": bool(bad)})
    rows.reverse()
    return {"entries": rows, "total": len(rows), "days": int(days)}


def _md_lib():
    try:
        import markdown  # type: ignore
        return markdown
    except Exception:
        pass
    try:  # 面板可能跑在系统 python，markdown 装在 mkdocs 的 venv 里
        import sys
        sp = VENV / "lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages"
        if sp.is_dir() and str(sp) not in sys.path:
            sys.path.append(str(sp))
        import markdown  # type: ignore
        return markdown
    except Exception:
        return None


def _asset_url(base: str, src: str) -> str:
    """把文档里的相对图片/链接改写成面板可读的 /api/asset。"""
    s = (src or "").strip()
    if not s or re.match(r"^(https?:|data:|//|mailto:|#)", s):
        return s
    s = s.split("#", 1)[0]
    if s.startswith("/"):
        s = s.lstrip("/")
        rel = s
    else:
        rel = (base + "/" + s) if base else s
    parts = []
    for seg in rel.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            if parts:
                parts.pop()
            continue
        parts.append(seg)
    return "/api/asset?path=" + urllib.parse.quote("/".join(parts))


def doc_html(path: str) -> dict:
    """面板内直接渲染 markdown（归档文档不发布到站点，也能在这里读）。"""
    p = safe_path(path)
    if not p.exists():
        raise FileNotFoundError(path)
    text = p.read_text(encoding="utf-8", errors="ignore")
    # 去掉 front-matter，别把 title/author/date 当正文渲染出来
    if text.startswith("---"):
        m_fm = re.match(r"^---\s*\n.*?\n---\s*\n", text, re.S)
        if m_fm:
            text = text[m_fm.end():]
    rel = p.relative_to(DOCS).as_posix()
    base = rel.rsplit("/", 1)[0] if "/" in rel else ""
    md = _md_lib()
    if md:
        html = md.markdown(text, extensions=["fenced_code", "tables", "toc", "sane_lists"])
    else:
        html = "<pre>" + html_lib.escape(text) + "</pre>"
    html = re.sub(r'(<img\b)([^>]*?)(\bsrc=")([^"]+)(")',
                  lambda m: (m.group(1) + ' loading="lazy" decoding="async"' + m.group(2)
                             + m.group(3) + _asset_url(base, m.group(4)) + m.group(5)), html)
    return {"ok": True, "path": rel, "html": html, "words": words_of(text),
            "archived": rel.startswith("待归档/"), "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(p.stat().st_mtime))}


def api_docs(q=""):
    q = (q or "").lower()
    out = []
    for p in iter_md():
        rel = p.relative_to(DOCS).as_posix()
        if q and q not in rel.lower():
            continue
        st = p.stat()
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            text = ""
        out.append({"path": rel, "size": st.st_size,
                    "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
                    "words": words_of(text), "tags": parse_tags(text)})
    return out


def api_doc(path):
    p = safe_path(path)
    if not p.exists():
        raise FileNotFoundError(path)
    text = p.read_text(encoding="utf-8")
    return {"path": p.relative_to(DOCS).as_posix(), "content": text,
            "words": words_of(text), "tags": parse_tags(text)}


def save_doc(path, content):
    p = safe_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with LOCK:
        p.write_text(content, encoding="utf-8")
    # 服务以 mkdocs 身份运行，目录是 setgid docs，新建文件天然 mkdocs:docs
    try:
        os.chmod(p, 0o664)
    except OSError:
        pass
    return {"ok": True, "path": p.relative_to(DOCS).as_posix(), "words": words_of(content)}


def new_doc(path, title=""):
    p = safe_path(path)
    if p.exists():
        raise ValueError("文件已存在")
    name = title or p.stem
    body = f"---\ntags:\n  - 未分类\n---\n\n# {name}\n\n"
    return save_doc(path, body)


def del_doc(path):
    p = safe_path(path)
    if not p.exists():
        raise FileNotFoundError(path)
    TRASH.mkdir(parents=True, exist_ok=True)
    dest = TRASH / f"{time.strftime('%Y%m%d-%H%M%S')}_{p.name}"
    shutil.move(str(p), str(dest))
    return {"ok": True, "moved_to": str(dest)}


def api_tags():
    counter: dict[str, list[str]] = {}
    for p in iter_md():
        rel = p.relative_to(DOCS).as_posix()
        try:
            for t in parse_tags(p.read_text(encoding="utf-8", errors="ignore")):
                counter.setdefault(t, []).append(rel)
        except OSError:
            pass
    return sorted(({"tag": k, "count": len(v), "files": v[:50]} for k, v in counter.items()),
                  key=lambda x: (-x["count"], x["tag"]))


def rename_tag(old, new):
    new = (new or "").strip()
    if not new or re.search(r"[\s,#\[\]]", new):
        raise ValueError("标签名不能为空且不含空格/#/[]")
    touched = []
    for p in iter_md():
        text = p.read_text(encoding="utf-8", errors="ignore")
        m = FM.match(text)
        if not m or old not in parse_tags(text):
            continue
        block = m.group(1)
        nb = re.sub(r"(?m)^(\s*-\s*)%s\s*$" % re.escape(old), r"\g<1>" + new, block)
        nb = re.sub(r"(tags\s*:\s*\[[^\]]*?)%s([,\]])" % re.escape(old), r"\1" + new + r"\2", nb)
        if nb == block:
            continue
        with LOCK:
            p.write_text(text[:m.start(1)] + nb + text[m.end(1):], encoding="utf-8")
        touched.append(p.relative_to(DOCS).as_posix())
    return {"ok": True, "changed": len(touched), "files": touched}


def api_kb():
    rows = []
    skip = ("images", "javascripts", "stylesheets")
    for d in sorted([x for x in DOCS.iterdir() if x.is_dir()
                     and not x.name.startswith(".") and x.name not in skip]):
        files = list(d.rglob("*.md"))
        w = 0
        newest = 0.0
        for p in files:
            try:
                w += words_of(p.read_text(encoding="utf-8", errors="ignore"))
                newest = max(newest, p.stat().st_mtime)
            except OSError:
                pass
        rows.append({"name": d.name, "title": _kb_title(d), "files": len(files), "words": w,
                     "index": (d / "index.md").exists(),
                     "pages": (d / ".pages").exists(),
                     "mtime": time.strftime("%Y-%m-%d", time.localtime(newest)) if newest else "-"})
    return rows


KB_NAME_RE = re.compile(r"^[^\s./\\][^/\\]{0,39}$")


def _kb_dir(name: str) -> Path:
    name = (name or "").strip()
    if not KB_NAME_RE.match(name) or name in ("images", "javascripts", "stylesheets"):
        raise ValueError("名称不合法：不含斜杠，1–40 字，不能以点开头")
    return DOCS / name


def _pages_update(old: str, new: str | None):
    """把各 .pages 导航里对 old 目录的引用改成 new（None 表示删除该条）。"""
    touched = 0
    for pf in DOCS.rglob(".pages"):
        lines = pf.read_text(encoding="utf-8", errors="ignore").splitlines()
        out, hit = [], False
        for ln in lines:
            if re.fullmatch(r"\s*-\s*%s\s*" % re.escape(old), ln):
                hit = True
                if new:
                    out.append(f"  - {new}")
                continue
            out.append(ln)
        if hit:
            with LOCK:
                pf.write_text("\n".join(out) + "\n", encoding="utf-8")
            touched += 1
    return touched


def kb_new(name, title=""):
    d = _kb_dir(name)
    if d.exists():
        raise ValueError("同名知识库已存在")
    d.mkdir(parents=True)
    t = (title or name).strip()
    (d / "index.md").write_text(
        f"---\ntags:\n  - {t}\n---\n\n# {t}\n\n> 本知识库索引页，在此补充概述与阅读路线。\n", encoding="utf-8")
    # 只写 title，不写 nav：让 awesome-pages 自动收录目录内全部文档，
    # 否则后续新增的 md 不在 nav 里，build --strict 会报 "not included in the nav"
    (d / ".pages").write_text(f"title: {t}\n", encoding="utf-8")
    for p in d.iterdir():
        try:
            os.chmod(p, 0o664)
        except OSError:
            pass
    return {"ok": True, "name": name, "title": t}


def kb_rename(old, new):
    src = _kb_dir(old)
    dst = _kb_dir(new)
    if not src.is_dir():
        raise FileNotFoundError(old)
    if dst.exists():
        raise ValueError("目标名称已存在")
    shutil.move(str(src), str(dst))
    refs = _pages_update(old, new)
    # 目录内 .pages 的 title 若是旧名，顺带更新
    pf = dst / ".pages"
    if pf.exists():
        s = pf.read_text(encoding="utf-8", errors="ignore")
        s2 = re.sub(r"(?m)^title:\s*%s\s*$" % re.escape(old), f"title: {new}", s)
        if s2 != s:
            pf.write_text(s2, encoding="utf-8")
    return {"ok": True, "from": old, "to": new, "pages_refs": refs}


def kb_delete(name):
    d = _kb_dir(name)
    if not d.is_dir():
        raise FileNotFoundError(name)
    TRASH.mkdir(parents=True, exist_ok=True)
    dest = TRASH / f"kb-{time.strftime('%Y%m%d-%H%M%S')}-{name}"
    shutil.move(str(d), str(dest))
    refs = _pages_update(name, None)   # 移除导航引用，避免 build --strict 报缺失
    return {"ok": True, "name": name, "moved_to": str(dest), "pages_refs": refs}


# ---------------------------------------------------------------- 文件管理器
# 面板里的「文件」页签靠这几个接口：列目录、移动/复制、删除、重命名、建目录。
# 所有路径都用 docs 相对路径（和 /api/docs 的 rel 同一套），不碰 docs 之外的任何文件。
FS_SKIP = {"images", "javascripts", "stylesheets", "backup", "site", "node_modules"}


def _hsize(n: int) -> str:
    """字节数转人看的单位。"""
    if n < 1024:
        return f"{n} B"
    for unit in ("KB", "MB", "GB"):
        n /= 1024.0
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}"
    return f"{n:.1f} GB"


def _kb_title(d: Path) -> str:
    """.pages 里的 title 就是导航显示名，没有就用目录名。"""
    pf = d / ".pages"
    if pf.exists():
        m = re.search(r"(?m)^title:\s*(.+?)\s*$", pf.read_text(encoding="utf-8", errors="ignore"))
        if m:
            return m.group(1).strip()
    return d.name


def kb_options() -> list[dict]:
    """下拉框用：知识库（docs 一级目录）+ 显示名 + 篇数。"""
    rows = []
    for d in sorted(DOCS.iterdir(), key=lambda x: x.name):
        if not d.is_dir() or d.name.startswith(".") or d.name in FS_SKIP:
            continue
        rows.append({"name": d.name, "title": _kb_title(d),
                     "files": sum(1 for _ in d.rglob("*.md"))})
    return rows


def _fs_abs(rel: str) -> Path:
    """docs 相对路径 → 绝对路径，挡住 ../ 越界。"""
    rel = (rel or "").strip().lstrip("/")
    if not rel:
        raise ValueError("缺少路径")
    p = (DOCS / rel).resolve()
    if DOCS not in p.parents:
        raise ValueError("路径越界")
    return p


def _dedupe(p: Path) -> Path:
    """目标重名时自动编号：笔记.md → 笔记-2.md，目录同理。"""
    suffix = p.suffix if p.is_file() else ""
    stem = p.name[:-len(suffix)] if suffix else p.name
    i = 2
    while True:
        cand = p.with_name(f"{stem}-{i}{suffix}")
        if not cand.exists():
            return cand
        i += 1


def fs_list(kb: str, sub: str = "") -> dict:
    """列一个知识库（或其中一层子目录）下的内容。"""
    base = (DOCS / (kb or "")).resolve()
    if DOCS not in base.parents or not base.is_dir():
        raise FileNotFoundError(kb or "（空）")
    d = (base / sub).resolve() if sub else base
    if d != base and base not in d.parents:
        raise ValueError("路径越界")
    if not d.is_dir():
        raise ValueError("不是目录")
    items = []
    for c in d.iterdir():
        if c.name.startswith("."):
            continue  # .pages / .gitkeep 这类不展示
        st = c.stat()
        items.append({
            "name": c.name,
            "path": c.relative_to(DOCS).as_posix(),
            "dir": c.is_dir(),
            "md": sum(1 for _ in c.rglob("*.md")) if c.is_dir() else 0,
            "size": "" if c.is_dir() else _hsize(st.st_size),
            "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
        })
    # 目录在前、名字升序，和资源管理器一致
    items.sort(key=lambda x: (not x["dir"], x["name"].lower()))
    return {"kb": kb, "sub": sub, "items": items, "kbs": kb_options()}


def fs_transfer(srcs, dst: str, mode: str = "move") -> dict:
    """把若干文件/目录移动或复制到目标目录（dst 是 docs 相对路径）。"""
    if mode not in ("move", "copy"):
        raise ValueError("mode 只能是 move 或 copy")
    dst_dir = _fs_abs(dst)
    if not dst_dir.is_dir():
        raise ValueError("目标不是目录：" + dst)
    done, skipped = [], []
    for rel in srcs or []:
        src = _fs_abs(rel)
        if not src.exists():
            skipped.append({"path": rel, "why": "不存在"})
            continue
        # 目录不能移进自己的子孙里
        if src.is_dir() and (dst_dir == src or src in dst_dir.parents):
            skipped.append({"path": rel, "why": "不能移进自己"})
            continue
        if mode == "move" and src.parent == dst_dir:
            skipped.append({"path": rel, "why": "已经在目标目录"})
            continue
        target = dst_dir / src.name
        if target.exists():
            target = _dedupe(target)
        try:
            with LOCK:
                if mode == "move":
                    shutil.move(str(src), str(target))
                elif src.is_dir():
                    shutil.copytree(src, target)
                else:
                    shutil.copy2(src, target)
        except OSError as e:
            # 单个文件权限不足/磁盘满不该让整批失败，记下来返回给前端
            skipped.append({"path": rel, "why": f"{type(e).__name__}: {e.strerror or e}"})
            continue
        done.append(target.relative_to(DOCS).as_posix())
    return {"ok": True, "mode": mode, "dst": dst, "done": done, "skipped": skipped}


def fs_delete(paths) -> dict:
    """删除（先移进回收站 backup/admin/_deleted/fs-时间戳-名字，可人工找回）。"""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    TRASH.mkdir(parents=True, exist_ok=True)
    done, skipped = [], []
    for rel in paths or []:
        p = _fs_abs(rel)
        if not p.exists():
            skipped.append({"path": rel, "why": "不存在"})
            continue
        dest = TRASH / f"fs-{stamp}-{p.name}"
        i = 2
        while dest.exists():
            dest = TRASH / f"fs-{stamp}-{i}-{p.name}"
            i += 1
        try:
            with LOCK:
                shutil.move(str(p), str(dest))
        except OSError as e:
            skipped.append({"path": rel, "why": f"{type(e).__name__}: {e.strerror or e}"})
            continue
        done.append(rel)
    return {"ok": True, "deleted": done, "skipped": skipped}


def fs_rename(rel: str, name: str) -> dict:
    """原地改名；目录改名时同步改各 .pages 里的导航引用。"""
    p = _fs_abs(rel)
    if not p.exists():
        raise FileNotFoundError(rel)
    name = (name or "").strip()
    if not name or "/" in name or "\\" in name or name.startswith("."):
        raise ValueError("名称不合法")
    dst = p.with_name(name)
    if dst.exists():
        raise ValueError("同名项已存在")
    with LOCK:
        p.rename(dst)
    refs = _pages_update(p.name, name) if p.is_dir() else 0
    return {"ok": True, "path": dst.relative_to(DOCS).as_posix(), "pages_refs": refs}


def fs_mkdir(kb: str, sub: str, name: str) -> dict:
    """在指定知识库/子目录下新建一个文件夹。"""
    parent = _fs_abs(kb + ("/" + sub if sub else ""))
    if not parent.is_dir():
        raise ValueError("父目录不存在")
    name = (name or "").strip()
    if not name or "/" in name or "\\" in name or name.startswith("."):
        raise ValueError("名称不合法")
    d = parent / name
    if d.exists():
        raise ValueError("同名目录已存在")
    d.mkdir()
    return {"ok": True, "path": d.relative_to(DOCS).as_posix()}



# ---------------- 知识库文件备份（压缩包 + SMB 目标） ----------------
KB_ROOT = Path(os.environ.get("KB_BACKUP_ROOT", f"{HOME}/backup/kb")).resolve()
SMB_TARGETS = BACKUP / "smb_targets.json"
KB_SYNC_STATUS = BACKUP / "kb_sync.json"
KB_LOG = Path("/var/log/kb-kb-backup.log")
KB_SYNC_LOG = Path("/var/log/kb-kb-sync.log")


def _mb(n):
    try:
        return round(float(n or 0) / 1048576, 1)
    except (TypeError, ValueError):
        return 0.0


def _kb_snapshots(limit=10):
    out = []
    try:
        dirs = sorted([d for d in KB_ROOT.glob("2*") if d.is_dir()], reverse=True)[:limit]
    except OSError:
        return out
    for d in dirs:
        man = {}
        try:
            man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        except Exception:
            pass
        packs = []
        for k, v in (man.get("archives") or {}).items():
            comp = v.get("component") or k
            packs.append({"name": k, "mb": _mb(v.get("bytes")), "comp": comp,
                          "label": v.get("label") or comp, "desc": v.get("desc") or ""})
        packs.sort(key=lambda x: x["name"])
        out.append({"ts": d.name, "at": man.get("at", ""), "host": man.get("host", ""),
                    "ip": man.get("ip", ""), "role": man.get("role", ""),
                    "version": man.get("version", ""), "mb": _mb(man.get("total_bytes")),
                    "md": man.get("md_docs"), "md_arc": man.get("md_archive"), "packs": packs})
    return out


def _kb_targets():
    try:
        return json.loads(SMB_TARGETS.read_text(encoding="utf-8")).get("targets", [])
    except Exception:
        return []


def _kb_save_targets(items):
    SMB_TARGETS.parent.mkdir(parents=True, exist_ok=True)
    SMB_TARGETS.write_text(json.dumps({"targets": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        os.chmod(SMB_TARGETS, 0o600)
    except OSError:
        pass


def kbfiles_status():
    st = {}
    try:
        st = json.loads(KB_SYNC_STATUS.read_text(encoding="utf-8"))
    except Exception:
        pass
    last = {}
    for t in st.get("targets") or []:
        last[t.get("id")] = t
    tg = []
    for t in _kb_targets():
        d = {"id": t.get("id"), "name": t.get("name") or t.get("addr"), "addr": t.get("addr"),
             "share": t.get("share") or "backup", "user": t.get("user"), "dir": t.get("dir") or "kb",
             "enabled": bool(t.get("enabled", True)), "pass_set": bool(t.get("pass"))}
        r = last.get(t.get("id")) or {}
        d.update({"ok": r.get("ok"), "msg": r.get("msg", ""), "last": r.get("at", ""), "secs": r.get("secs")})
        tg.append(d)
    try:
        free = shutil.disk_usage(str(KB_ROOT)).free // 1073741824
    except Exception:
        free = None
    return {"ok": True, "root": str(KB_ROOT), "free_gb": free,
            "snapshots": _kb_snapshots(), "targets": tg,
            "sync": {"at": st.get("at"), "snapshot": st.get("snapshot")},
            "log": _tail_file(KB_LOG, 30), "sync_log": _tail_file(KB_SYNC_LOG, 30)}


# ---------------------------------------------------------------- 文档顺序
DOCORDER = "/usr/local/bin/kb-docorder"
SELF_LOG = Path("/srv/mkdocs/backup/admin/selfcheck.json")
WM_LOG = Path("/var/log/kb-watermark.log")
WM_STATE = Path("/srv/mkdocs/backup/admin/watermark.json")


def _od_dir(rel: str):
    rel = (rel or "").strip("/")
    d = str(Path(rel).parent)
    d = "" if d == "." else d.replace("\\", "/")
    return d, Path(rel).name


def doc_order_info(rel: str):
    """某文档所在目录的当前顺序。"""
    d, name = _od_dir(rel)
    rc, out, err = run([DOCORDER, "list", d], 20)
    try:
        items = json.loads(out or "[]")
    except ValueError:
        items = []
    return {"ok": bool(items) or rc == 0, "dir": d, "name": name, "items": items,
            "error": "" if rc == 0 else (err or out)[-200:]}


def doc_order_move(rel: str, action: str, target: str = ""):
    """调整顺序：up/down/top/bottom/before/after，然后后台重建站点。"""
    if action not in ("up", "down", "top", "bottom", "before", "after"):
        raise ValueError("不支持的动作")
    d, name = _od_dir(rel)
    args = [DOCORDER, "move", d, name, action]
    if target:
        args.append(Path(target).name)
    rc, out, err = run(args, 30)
    if rc != 0:
        raise ValueError((out + err).strip()[-300:] or "调整失败")
    try:
        info = json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        info = {"ok": True}
    threading.Thread(target=lambda: run(["/usr/local/bin/kb-site-build", "--force"], 600), daemon=True).start()
    info["rebuild"] = "已触发"
    return info


# ---------------------------------------------------------------- 单个单元检查
def _unit_props(name: str):
    rc, out, _ = run(["systemctl", "show", name, "--no-pager",
                      "-p", "LoadState", "-p", "ActiveState", "-p", "SubState",
                      "-p", "UnitFileState", "-p", "Result", "-p", "NRestarts",
                      "-p", "ExecMainStatus", "-p", "ActiveEnterTimestamp",
                      "-p", "ExecMainExitTimestamp", "-p", "Type",
                      "-p", "LastTriggerUSec", "-p", "NextElapseUSecRealtime"], 10)
    props = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            props[k.strip()] = v.strip()
    return props


def _fmt_exit_ts(ts: str) -> str:
    """systemd 的 ExecMainExitTimestamp 形如 'Wed 2026-12-16 16:41:47 CST'，压成 '2026-12-16 16:41:47'。"""
    m = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", ts or "")
    return m.group(1) if m else "-"


NAV_ROOT = Path("/srv/mkdocs/repo/docs")
KB_NAV = "/usr/local/bin/kb-nav"


def _nav_scope(rel: str) -> str:
    """把面板传来的路径收敛成 docs 下的相对目录，挡掉 .. 和绝对路径。"""
    rel = (rel or "").strip().replace("\\", "/")
    if rel == "docs" or rel.startswith("docs/"):
        rel = rel[4:]
    parts = [p for p in rel.strip("/").split("/") if p]
    if any(p in (".", "..") for p in parts):
        raise ValueError("路径不合法")
    base = (NAV_ROOT / "/".join(parts)).resolve() if parts else NAV_ROOT.resolve()
    if not str(base).startswith(str(NAV_ROOT.resolve())):
        raise ValueError("路径不合法")
    return "/".join(parts)


def _nav_cli(args) -> dict:
    r = subprocess.run([KB_NAV, "json"] + [str(a) for a in args],
                       capture_output=True, text=True, timeout=180)
    out = (r.stdout or "").strip()
    if not out:
        raise ValueError((r.stderr or "kb-nav 无输出").strip()[-200:] or "kb-nav 执行失败")
    return json.loads(out.splitlines()[-1])


def nav_dirs_api(rel: str) -> dict:
    return _nav_cli(["dirs", _nav_scope(rel)])


def nav_status_api() -> dict:
    return _nav_cli(["status"])


def nav_refresh_api(rel: str, do_build: bool = False) -> dict:
    scope = _nav_scope(rel)
    return _nav_cli(["build" if do_build else "refresh", scope])


def unit_check(name: str):
    """查一个 service / timer：是否在跑、是否启用、失败原因、最近日志。"""
    if not re.match(r"^[A-Za-z0-9@._\-]+\.(service|timer)$", name or ""):
        raise ValueError("单元名不合法")
    p = _unit_props(name)
    rc, jou, _ = run(["journalctl", "-u", name, "-n", "15", "--no-pager",
                      "-o", "short-iso"], 12)
    is_timer = name.endswith(".timer")
    active = p.get("ActiveState", "")
    sub = p.get("SubState", "")
    is_oneshot = (p.get("Type") or "") == "oneshot"
    res = p.get("Result") or ""
    code = p.get("ExecMainStatus") or ""
    exit_ts = _fmt_exit_ts(p.get("ExecMainExitTimestamp"))
    ok = active == "active" and res in ("success", "")
    if is_timer:
        ok = active == "active"
        state_text = "定时运行" if ok else ("已停止" if active != "active" else sub)
        nxt = p.get("NextElapseUSecRealtime", "")
        if nxt and nxt.isdigit():
            nxt = time.strftime("%Y-%m-%d %H:%M", time.localtime(int(nxt) / 1e6))
        else:
            nxt = nxt or "-"
        detail = f"{state_text} · 下次 {nxt} · 开机自启 {p.get('UnitFileState', '-')}"
    elif is_oneshot:
        # oneshot（含 static 一次任务）跑完就是 inactive/dead，不能按 ActiveState 判死，
        # 要看上一次执行结果：Result=success 且退出码 0 才算正常。
        running = active in ("active", "activating", "reloading")
        if running:
            ok, state_text = True, "正在运行"
        elif res == "success" and code in ("0", ""):
            # daemon-reload / 单元文件被替换后 systemd 会清掉时间戳，Result 仍留 success，
            # 这种情况不能报「尚未运行过」，只说明本次开机没跑。
            ok, state_text = True, ("上次运行成功" if exit_ts != "-"
                                    else "就绪（运行记录已重置，最近一次成功）")
        elif not res and exit_ts == "-":
            ok, state_text = False, "尚未运行过"
        else:
            ok, state_text = False, "上次运行失败"
        shown_ts = exit_ts if exit_ts != "-" else "（记录已重置）"
        detail = (f"{state_text} · 一次性任务（oneshot）· 上次结束 {shown_ts}"
                  f" · 退出码 {code or '-'}"
                  + (f" · Result={res}" if res and res != "success" else "")
                  + f" · 单元 {p.get('UnitFileState', '-')}")
    else:
        state_text = "运行正常" if ok else ("未运行" if active != "active" else f"异常 {sub}")
        detail = (f"{state_text} · 单元状态 {p.get('UnitFileState', '-')} · 重启 {p.get('NRestarts', '0')} 次"
                  f" · 退出码 {p.get('ExecMainStatus', '-')}")
    log = [f"{name} · {p.get('LoadState','')}/{active}/{sub}",
           f"启动于 {p.get('ActiveEnterTimestamp','-') or '-'}"
           + (f" · 上次结束 {exit_ts}" if is_oneshot else ""),
           f"结果 Result={p.get('Result','') or '-'}",
           "--- journal ---"]
    log += (jou or "").splitlines()[-15:]
    return {"ok": ok, "name": name, "type": "timer" if is_timer else "service",
            "active": active, "sub": sub, "enabled": p.get("UnitFileState", ""),
            "text": state_text, "detail": detail, "log": log,
            "at": time.strftime("%Y-%m-%d %H:%M:%S")}


# ---------------------------------------------------------------- 全站自检
def _http_code(url: str, timeout=6):
    import urllib.request as _u
    try:
        with _u.urlopen(url, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def selfcheck():
    """整站一次性体检：服务/定时器/hooks/顺序/站点/302/SMB/镜像/备份/磁盘。"""
    items = []

    def add(key, label, ok, detail="", log=(), kind="check"):
        items.append({"key": key, "label": label, "ok": bool(ok), "detail": detail,
                      "kind": kind, "log": [str(x) for x in list(log)[-40:]]})

    # 1) 服务与定时器逐个体检
    for u in discover_services():
        try:
            r = unit_check(u)
            add(u, r["text"] + " · " + u, r["ok"], r["detail"], r["log"],
                "timer" if u.endswith(".timer") else "service")
        except Exception as e:
            add(u, "检查失败 · " + u, False, str(e)[:200], [str(e)])

    # 2) hooks 语法 + 注册
    hooks = sorted((REPO / "hooks").glob("*.py"))
    import py_compile
    bad, log = [], []
    for h in hooks:
        try:
            py_compile.compile(str(h), doraise=True, cfile="/tmp/.kbh.pyc")
            log.append(f"✔ {h.name}")
        except Exception as e:
            bad.append(h.name)
            log.append(f"✘ {h.name}: {str(e)[:150]}")
    try:
        yml = (REPO / "mkdocs.yml").read_text(encoding="utf-8")
        registered = re.findall(r"hooks/\w+\.py", yml)
        log.append("mkdocs.yml 已挂载：" + "、".join(sorted(set(registered))))
    except OSError:
        registered = []
        log.append("读不到 mkdocs.yml")
    add("hooks", "文档 hooks（列表/首页/语法）", not bad and bool(hooks),
        f"{len(hooks)} 个 hook，语法失败 {len(bad)}，挂载 {len(set(registered))}", log)

    # 3) 导航与文档表格顺序
    rc, out, err = run([DOCORDER, "check"], 60)
    txt = (out + err).strip()
    add("order", "左导航与文档表格顺序一致", rc == 0 and "✘" not in txt,
        "全部一致" if "✘" not in txt else "存在不一致，点开日志看项", txt.splitlines())

    # 4) 站点 / 面板
    for key, label, url in (("site", "文档站点（8000）", "http://127.0.0.1:8000/"),
                            ("panel", "管理面板（8090）", "http://127.0.0.1:8090/")):
        code = _http_code(url)
        # 面板要 Basic 认证，401/403 说明端口活着、服务在跑
        good = code == 200 or (key == "panel" and code in (401, 403))
        add(key, label, good, f"HTTP {code or '无响应'}" + ("（需登录，属正常）" if code in (401, 403) else ""),
            [f"GET {url} → {code}"])

    # 5) GitHub 302 通道
    code = _http_code("https://github.com/", 8)
    rc2, st, _ = run(["systemctl", "is-active", "s302-1000.service"], 6)
    add("s302", "GitHub 302 通道", code in (200, 301, 302) and "active" in st,
        f"github.com HTTP {code} · s302 {st.strip() or '未运行'}",
        [f"systemctl is-active s302-1000.service → {st.strip()}",
         f"https://github.com/ → HTTP {code}"])

    # 6) SMB 备份同步
    try:
        ks = json.loads(KB_SYNC_STATUS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        ks = {}
    tg = ks.get("targets") or []
    bad_t = [t.get("name") for t in tg if not t.get("ok")]
    add("smb", "SMB 备份同步", bool(tg) and not bad_t,
        f"{len(tg)} 个目标，失败 {len(bad_t)}" + ("（" + "、".join(bad_t) + "）" if bad_t else ""),
        [f"{t.get('name')} {t.get('at','')} {'成功' if t.get('ok') else '失败'} {t.get('msg','')[:80]}" for t in tg])

    # 7) 镜像同步（主备在线副本）
    mir = {}
    try:
        mir = json.loads((BACKUP / "mirror.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    mlog = [f"角色 {mir.get('role','?')} → {mir.get('peer','?')}",
            f"最近运行 {mir.get('at','-')} · 耗时 {mir.get('ms','-')} ms",
            f"同步文件 {mir.get('files','-')} 个 / {mir.get('bytes','-')}",
            f"正式文档 {mir.get('docs','-')} 篇 · 待归档 {mir.get('archive', mir.get('arc','-'))} 篇",
            f"对端重建 {mir.get('peer_build','-')}",
            f"错误 {mir.get('err','') or '无'}",
            f"日志 {mir.get('log','')}"]
    add("mirror", "主备镜像同步", bool(mir.get("ok")),
        (f"最近 {mir.get('at','-')} · 文档 {mir.get('docs','-')} 篇 · 待归档 "
         f"{mir.get('archive', mir.get('arc','-'))} 篇") if mir else "还没跑过",
        mlog)

    # 8) 备份新鲜度（最近一份 docs/full 包 48 小时内）
    newest, newest_t = None, 0
    for p in BACKUP.glob("kb-*.tar.gz"):
        if _bk_kind_from_name(p.name) in ("docs", "full"):
            t = p.stat().st_mtime
            if t > newest_t:
                newest, newest_t = p.name, t
    age_h = (time.time() - newest_t) / 3600 if newest_t else 999
    _role = ((mir.get("local") or {}).get("role") or mir.get("role") or "").lower()
    if _role in ("slave", "mirror", "backup", "peer", "secondary"):
        # 备站不承担备份：文档包由主站打、再由镜像同步过来，本地没有属正常
        add("backup", "备份新鲜度", True,
            "备站不承担备份（文档包由主站打后同步过来），跳过本项",
            [f"角色 {_role}（备站）",
             f"本地备份包 {len(list(BACKUP.glob('kb-*.tar.gz')))} 个"])
    else:
        add("backup", "备份新鲜度", newest_t > 0 and age_h <= 48,
            (f"最近 {newest} · {age_h:.1f} 小时前" if newest else "没有文档备份"),
            [f"最新包：{newest}", f"距今 {age_h:.1f} 小时"])

    # 9) 磁盘
    try:
        du = shutil.disk_usage(str(REPO))
        pct = du.used / du.total * 100
        add("disk", "磁盘余量", pct < 92, f"已用 {pct:.0f}%，剩余 {du.free // 1073741824} GB",
            [f"{du.used // 1073741824} GB / {du.total // 1073741824} GB"])
    except OSError as e:
        add("disk", "磁盘余量", False, str(e)[:120], [str(e)])

    ok = sum(1 for i in items if i["ok"])
    res = {"ok": ok == len(items), "at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "passed": ok, "total": len(items), "items": items}
    try:
        SELF_LOG.parent.mkdir(parents=True, exist_ok=True)
        SELF_LOG.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass
    return res


def selfcheck_last():
    try:
        return json.loads(SELF_LOG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"ok": None, "at": "", "items": []}


# ---------------------------------------------------------------- 图片去水印
WATERMARK = "/usr/local/bin/kb-watermark"


def watermark_state():
    try:
        st = json.loads(WM_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    st["log"] = _tail_file(WM_LOG, 40)
    return st


def watermark_run(mode="scan", limit=0):
    """后台跑扫描/清理，结果写 WM_STATE。"""
    if mode not in ("scan", "clean"):
        raise ValueError("mode 只能是 scan / clean")
    args = [WATERMARK, mode]
    if limit:
        args += ["--limit", str(int(limit))]
    env = dict(os.environ)
    log = open("/tmp/kb-watermark-run.log", "ab", buffering=0)
    subprocess.Popen(args, stdout=log, stderr=log, env=env)
    return {"ok": True, "mode": mode, "msg": "已开始，进度看日志"}


def kbfiles_backup():
    rc, out, err = run(["sudo", "-n", "systemctl", "start", "kb-kb-backup.service"], 300)
    time.sleep(1.5)
    if rc != 0:
        return {"ok": False, "error": (err or out or "启动备份失败")[-300:]}
    snaps = _kb_snapshots(1)
    return {"ok": True, "snapshot": snaps[0] if snaps else None}


def kbfiles_sync():
    rc, out, err = run(["sudo", "-n", "systemctl", "start", "kb-kb-sync.service"], 300)
    time.sleep(1)
    if rc != 0:
        return {"ok": False, "error": (err or out or "启动同步失败")[-300:]}
    return {"ok": True, "msg": "同步已在后台进行"}


def kbfiles_target(b):
    act = (b.get("action") or "add").lower()
    items = _kb_targets()
    if act == "del":
        tid = b.get("id")
        _kb_save_targets([t for t in items if t.get("id") != tid])
        return {"ok": True, "msg": "已删除目标"}
    addr = (b.get("addr") or "").strip()
    if not addr:
        raise ValueError("地址不能为空")
    tid = b.get("id") or ("t" + re.sub(r"[^0-9a-z]", "", addr.lower().replace(".", "d")))
    item = next((t for t in items if t.get("id") == tid), None)
    if item is None:
        item = {"id": tid}
        items.append(item)
    item.update({"name": (b.get("name") or "").strip() or addr, "addr": addr,
                 "share": (b.get("share") or "backup").strip(), "user": (b.get("user") or "").strip(),
                 "dir": (b.get("dir") or "kb").strip(), "enabled": True})
    if b.get("pass"):
        item["pass"] = b.get("pass")
    _kb_save_targets(items)
    return {"ok": True, "id": tid, "msg": "已保存，正在同步到该 SMB"}


# ---------------- 版本检查与一键升级 ----------------
def _gh_token() -> str:
    try:
        return (BACKUP / "gh_token").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _gh_file(path: str, timeout: int = 12) -> str:
    """读仓库 main 上的文本文件。走 contents API，避开 raw 域名偶发 502。"""
    url = ("https://api.github.com/repos/%s/contents/%s?ref=main"
           % (GH_SLUG, urllib.parse.quote(path)))
    hdr = {"Accept": "application/vnd.github.raw+json", "User-Agent": "kb-panel"}
    tok = _gh_token()
    if tok:
        hdr["Authorization"] = "Bearer " + tok
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def _cmp_ver(a, b) -> int:
    def t(v):
        return [int(x) if str(x).isdigit() else 0 for x in str(v or "").split(".")]
    pa, pb = t(a), t(b)
    n = max(len(pa), len(pb))
    pa += [0] * (n - len(pa))
    pb += [0] * (n - len(pb))
    return (pa > pb) - (pa < pb)


def _rg(*args, timeout=30):
    return subprocess.run(["git", "-C", str(REPO)] + list(args),
                          capture_output=True, text=True, timeout=timeout)


def versions_status(force=False, ext_actual="") -> dict:
    """Linux（面板/站点）与 Windows（客户端/扩展）分开给版本、说明与是否可升。"""
    try:
        cache = json.loads(VER_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    fresh = bool(cache.get("ts")) and (time.time() - float(cache.get("ts") or 0) < 600)
    if fresh and not force:
        d = cache
    else:
        d = {"ts": time.time(),
             "checkedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        try:
            m = _PVER_RE.search(_gh_file("server/admin_server.py"))
            d["linuxLatest"] = m.group(1) if m else ""
        except Exception as e:
            d["linuxLatest"] = ""
            d["fetchError"] = "取远端面板版本失败：%s" % e
        try:
            try:
                w = json.loads(_gh_file("windows/updates/latest.json"))
            except Exception:
                w = json.loads(_gh_file("updates/latest.json"))  # 旧路径兜底
            d["winRemote"] = {"ver": w.get("ver", ""), "notes": w.get("notes") or [],
                              "file": w.get("file", ""), "hint": w.get("hint", ""),
                              "date": w.get("date", "")}
        except Exception:
            d["winRemote"] = {}
        try:
            BACKUP.mkdir(parents=True, exist_ok=True)
            VER_CACHE.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass

    behind, commits, git_err = 0, [], ""
    try:
        _rg("fetch", "--quiet", "origin", "main", timeout=25)
        behind = int((_rg("rev-list", "--count", "HEAD..origin/main").stdout or "0").strip() or 0)
        if behind:
            commits = [ln.strip() for ln in
                       _rg("log", "--oneline", "--no-decorate", "HEAD..origin/main").stdout.splitlines()][:15]
    except Exception as e:
        git_err = str(e)

    try:
        win_cur = (REPO / "windows" / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        win_cur = ""
    win_remote = d.get("winRemote") or {}
    linux_latest = d.get("linuxLatest") or ""
    linux_has = behind > 0 or (_cmp_ver(linux_latest, APP_VER) > 0 if linux_latest else False)
    win_has = bool(win_remote.get("ver")) and _cmp_ver(win_remote.get("ver"), win_cur) > 0
    ext_has = bool(ext_actual) and _cmp_ver(ext_actual, EXT_VER) < 0
    win_file = win_remote.get("file") or ""
    return {
        "ok": True,
        "checkedAt": d.get("checkedAt"),
        "error": d.get("fetchError", "") or git_err,
        "any": bool(linux_has or win_has or ext_has),
        "linux": {
            "cur": APP_VER,
            "latest": linux_latest or APP_VER,
            "has": bool(linux_has),
            "behind": behind,
            "notes": commits,
            "canUpgrade": True,
            "hint": "面板/站点：git 拉 origin/main（含程序与前端），自动备份后重启服务并重建站点",
        },
        "windows": {
            "cur": win_cur,
            "latest": win_remote.get("ver", ""),
            "has": bool(win_has),
            "notes": win_remote.get("notes") or [],
            "file": win_file,
            "date": win_remote.get("date", ""),
            "hint": win_remote.get("hint", ""),
            "url": ("https://github.com/%s/releases/download/win-%s/%s"
                    % (GH_SLUG, win_remote.get("ver", ""), win_file)) if win_file else "",
        },
        "ext": {"expect": EXT_VER, "actual": ext_actual, "has": bool(ext_has)},
    }


def upgrade_status() -> dict:
    try:
        st = json.loads(UPD_STATUS.read_text(encoding="utf-8"))
        if not isinstance(st, dict):
            st = {}
    except (OSError, ValueError):
        st = {}
    try:
        act = subprocess.run(["systemctl", "is-active", UPD_SVC],
                             capture_output=True, text=True, timeout=6).stdout.strip()
    except Exception:
        act = "unknown"
    if act in ("active", "activating", "deactivating"):
        st["state"] = "running"
    st["service"] = act
    st["panelVer"] = APP_VER
    try:
        log = Path("/var/log/kb-self-upgrade.log").read_text(encoding="utf-8", errors="replace").splitlines()[-25:]
    except OSError:
        log = []
    st["log"] = log
    return {"ok": True, **st}


def upgrade_start(target: str = "linux") -> dict:
    if target != "linux":
        return {"ok": False, "error": "Windows 端请在 Windows 上运行「一键更新.ps1」，或从 Release 下载新包；本机是 Linux 面板，不能代升 Windows 客户端"}
    # --no-block：oneshot 单元会跑几十秒（要重建站点），不能让 HTTP 请求等着
    r = subprocess.run(["sudo", "-n", "systemctl", "start", "--no-block", UPD_SVC],
                       capture_output=True, text=True, timeout=20)
    if r.returncode != 0:
        return {"ok": False, "error": (r.stderr or r.stdout or "启动升级单元失败").strip()}
    return {"ok": True, "state": "running", "from": APP_VER}


BK_KINDS = {
    "docs": ("知识库文档", "docs/ 下全部 md 与图片，不含 docs/待归档"),
    "conf": ("站点配置", "mkdocs.yml / hooks / overrides / requirements*.txt / VERSION"),
    "full": ("文档+配置", "docs/ 加站点配置，常规整库备份"),
    "arc": ("待归档", "只含 docs/待归档，恢复只覆盖该目录"),
    "pre-restore": ("恢复前快照", "执行恢复前自动打一份，用于回滚"),
    "pre-upgrade": ("升级前快照", "一键升级前自动打一份，升级失败用它回滚"),
    "up": ("上传的包", "从外部上传的备份包"),
}


def _bk_host_ip():
    try:
        host = socket.gethostname()
    except OSError:
        host = "unknown"
    ip = "127.0.0.1"
    try:
        sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sk.connect(("223.5.5.5", 53))
        ip = sk.getsockname()[0]
        sk.close()
    except OSError:
        pass
    return host, ip


def _bk_sidecar(name: str) -> Path:
    base = name[:-7] if name.endswith(".tar.gz") else name
    return BACKUP / (base + ".json")


def _bk_write_manifest(dest: Path, meta: dict):
    side = _bk_sidecar(dest.name)
    try:
        side.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        os.chmod(side, 0o644)
        st = dest.stat()
        os.chown(side, st.st_uid, st.st_gid)
    except OSError:
        pass


def _bk_read_manifest(name: str):
    try:
        return json.loads(_bk_sidecar(name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _bk_kind_from_name(name: str) -> str:
    if name.startswith("kb-docs-"):
        return "docs"
    if name.startswith("kb-conf-"):
        return "conf"
    if name.startswith("kb-full-"):
        return "full"
    if name.startswith("kb-pre-restore-") or name.startswith("pre-restore-"):
        return "pre-restore"
    if name.startswith("pre-upgrade-") or name.startswith("kb-pre-upgrade-"):
        return "pre-upgrade"
    if name.startswith("kb-arc-") or name.startswith("arc-"):
        return "arc"
    if name.startswith("up-") or name.startswith("kb-up-"):
        return "up"
    return "full"


def api_backups():
    if not BACKUP.exists():
        return []
    rows = []
    for p in sorted(BACKUP.glob("*.tar.gz"), reverse=True):
        st = p.stat()
        m = _bk_read_manifest(p.name) or {}
        kind = m.get("kind") or _bk_kind_from_name(p.name)
        label, desc = BK_KINDS.get(kind, (kind, ""))
        rows.append({
            "name": p.name, "kind": kind, "kind_label": label, "desc": desc,
            "host": m.get("host", ""), "ip": m.get("ip", ""),
            "md": m.get("md"), "files": m.get("files"),
            "includes": m.get("includes", []),
            "size": round(st.st_size / 1048576, 2),
            "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
            "note": m.get("note", ""),
            "manifest": bool(m),
            "verify": m.get("verify"),
        })
    return rows


def make_backup(kind="full"):
    """按类型打包知识库，文件名自带来源：kb-<类型>-<主机>-<时间>.tar.gz。

    kind: docs（仅文档）/ conf（仅配置）/ full（文档+配置）/ pre-restore（恢复前快照）
    每个包同时写 sidecar 清单 <名字>.json，并在包内放 BACKUP-MANIFEST.json，
    复制到别处也能看出这是哪台机器、什么内容。
    """
    if kind not in ("docs", "conf", "full", "pre-restore", "up"):
        kind = "full"
    BACKUP.mkdir(parents=True, exist_ok=True)
    host, ip = _bk_host_ip()
    ts = time.strftime("%Y%m%d-%H%M%S")
    name = f"kb-{kind}-{host}-{ts}.tar.gz"
    dest = BACKUP / name

    doc_rels = ["docs"]
    conf_rels = ["mkdocs.yml", "hooks", "overrides", "requirements.txt",
                 "requirements.lock.txt", "VERSION"]
    if kind == "docs":
        rels = doc_rels
        includes = ["docs/"]
    elif kind == "conf":
        rels = conf_rels
        includes = ["mkdocs.yml", "hooks/", "overrides/", "requirements*.txt", "VERSION"]
    else:
        rels = doc_rels + conf_rels
        includes = ["docs/", "mkdocs.yml", "hooks/", "overrides/",
                    "requirements*.txt", "VERSION"]

    def _filt(ti):
        n = "/" + ti.name.strip("/") + "/"
        if "/site/" in n or "/.git/" in n:
            return None
        if ("/" + ARCHIVE_DIR + "/") in n:
            return None
        return ti

    md = files = 0
    for rel in rels:
        root = REPO / rel
        if root.is_dir():
            for cur, dnames, fnames in os.walk(root):
                if ARCHIVE_DIR in dnames:
                    dnames.remove(ARCHIVE_DIR)
                files += len(fnames)
                md += sum(1 for f in fnames if f.endswith(".md"))
        elif root.exists():
            files += 1
    size_hint = 0
    meta = {
        "name": name, "kind": kind,
        "kind_label": BK_KINDS.get(kind, (kind, ""))[0],
        "desc": BK_KINDS.get(kind, ("", ""))[1],
        "host": host, "ip": ip,
        "includes": includes, "excludes": [f"docs/{ARCHIVE_DIR}", "site/", ".git/"],
        "md": md, "files": files,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "created_by": "面板立即备份",
        "note": {"pre-restore": "恢复前自动快照，用于回滚这次恢复",
                 "docs": "只含知识库文档，不含待归档；待归档另用「待归档单独备份」",
                 "conf": "只含站点配置（mkdocs.yml / hooks / overrides / requirements / VERSION），不含文档",
                 "full": "文档 + 配置；待归档不含，另用「待归档单独备份」",
                 "arc": "只含 docs/待归档，恢复只覆盖该目录"}.get(kind, ""),
        "size_mb": 0, "retain": KEEP_BACKUPS,
    }
    from io import BytesIO
    blob = json.dumps(meta, ensure_ascii=False, indent=1).encode("utf-8")
    with tarfile.open(dest, "w:gz") as tar:
        ti = tarfile.TarInfo("BACKUP-MANIFEST.json")
        ti.size = len(blob)
        ti.mtime = int(time.time())
        tar.addfile(ti, BytesIO(blob))
        for rel in rels:
            if (REPO / rel).exists():
                tar.add(str(REPO / rel), arcname=rel, filter=_filt)
    size = round(dest.stat().st_size / 1048576, 2)
    meta["size_mb"] = size
    _bk_write_manifest(dest, meta)
    # 打完立刻自检一遍：能不能解开、篇数对不对、文档能不能读
    vr = _auto_verify(name)

    # 按类型分别保留：常规 15 份，恢复前快照 5 份
    for k, keep in (("docs", KEEP_BACKUPS), ("conf", KEEP_BACKUPS),
                    ("full", KEEP_BACKUPS), ("pre-restore", 3), ("pre-upgrade", 3)):
        for p in sorted(BACKUP.glob(f"kb-{k}-*.tar.gz"), reverse=True)[keep:]:
            try:
                p.unlink()
            except OSError:
                pass
            try:
                _bk_sidecar(p.name).unlink()
            except OSError:
                pass
    return {"ok": True, "name": name, "size": size, "kind": kind,
            "kind_label": meta["kind_label"], "md": md, "files": files,
            "include_archive": False,
            "verify": {"ok": bool(vr.get("ok")), "summary": vr.get("summary", "")},
            "note": meta["note"]}


ARC_KEEP = int(os.environ.get("ARC_KEEP", "2"))


def make_backup_archive():
    """只打包 docs/待归档 —— 体积大、更新频繁，跟主库分开管。"""
    src = REPO / "docs" / ARCHIVE_DIR
    if not src.is_dir():
        raise FileNotFoundError("没有 docs/待归档 目录")
    BACKUP.mkdir(parents=True, exist_ok=True)
    host, ip = _bk_host_ip()
    name = f"kb-arc-{host.replace('.', '_')}-{time.strftime('%Y%m%d-%H%M%S')}.tar.gz"
    dest = BACKUP / name
    md = files = 0
    for _cur, _dn, fn in os.walk(src):
        files += len(fn)
        md += sum(1 for f in fn if f.endswith(".md"))
    label, desc = BK_KINDS["arc"]
    meta = {
        "name": name, "kind": "arc", "kind_label": label, "desc": desc,
        "host": host, "ip": ip,
        "includes": [f"docs/{ARCHIVE_DIR}"], "excludes": [],
        "md": md, "files": files,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "created_by": "面板待归档备份",
        "note": "只含 docs/待归档，恢复只覆盖该目录，不动正式文档",
        "size_mb": 0, "retain": ARC_KEEP,
    }
    from io import BytesIO
    blob = json.dumps(meta, ensure_ascii=False, indent=1).encode("utf-8")
    with tarfile.open(dest, "w:gz") as tar:
        ti = tarfile.TarInfo("BACKUP-MANIFEST.json")
        ti.size = len(blob)
        ti.mtime = int(time.time())
        tar.addfile(ti, BytesIO(blob))
        tar.add(str(src), arcname=f"docs/{ARCHIVE_DIR}")
    meta["size_mb"] = round(dest.stat().st_size / 1048576, 2)
    _bk_write_manifest(dest, meta)
    vr = _auto_verify(name, deep=False)
    packs = sorted(list(BACKUP.glob("kb-arc-*.tar.gz")) + list(BACKUP.glob("arc-*.tar.gz")),
                   key=lambda p: p.name, reverse=True)
    for p in packs[ARC_KEEP:]:
        try:
            p.unlink()
            _bk_sidecar(p.name).unlink(missing_ok=True)
        except OSError:
            pass
    return {"ok": True, "name": name, "size": meta["size_mb"], "md": md, "files": files,
            "host": host, "ip": ip,
            "verify": {"ok": bool(vr.get("ok")), "summary": vr.get("summary", "")},
            "note": "只含 docs/待归档，恢复时只覆盖该目录，不动正式文档"}


def restore_archive(name):
    """恢复 arc- 包：只替换 docs/待归档，正式文档不动。"""
    if not (name.startswith("arc-") or name.startswith("kb-arc-")):
        raise ValueError("不是待归档备份包")
    p = BACKUP / name
    if not p.exists():
        raise FileNotFoundError(name)
    snap = make_backup("pre-restore")
    tmp = Path(f"/tmp/kbadmin-arc-{int(time.time())}")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        with tarfile.open(p, "r:gz") as tar:
            for m in tar.getmembers():
                if m.name.startswith("/") or ".." in Path(m.name).parts:
                    raise ValueError(f"非法成员：{m.name}")
            tar.extractall(tmp)
        src = tmp / "docs" / ARCHIVE_DIR
        if not src.is_dir():
            raise ValueError("包里没有 docs/待归档")
        dst = REPO / "docs" / ARCHIVE_DIR
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst)
        return {"ok": True, "from": name, "mode": "archive", "restored": ["docs/待归档"],
                "snapshot": snap["name"], "hint": "待归档已恢复，点「立即推送发布」重建站点"}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


SAFE_TOP = {"docs", "mkdocs.yml", "hooks", "overrides", "requirements.txt",
            "requirements.lock.txt", "VERSION", "mkdocs.yml.bak", "BACKUP-MANIFEST.json"}
NAME_RE = re.compile(r"^(kb|pre-restore|up)-[\w.\-]+\.tar\.gz$")


def _norm_member(n: str) -> str:
    """tar 成员名规范化：去掉 ./ 前缀、统一斜杠。

    早期用 `tar czf ... .` 打的包，成员全是 ./docs/...，顶层会被算成 "."，
    于是「顶层路径安全」和恢复时的路径白名单都会误判。
    """
    n = (n or "").replace("\\", "/")
    while n.startswith("./"):
        n = n[2:]
    return n.lstrip("/")


def _inspect(name):
    p = BACKUP / name
    if not p.exists():
        raise FileNotFoundError(name)
    with tarfile.open(p, "r:gz") as tar:
        ms = [m for m in tar.getmembers() if _norm_member(m.name)]
    names = [(m, _norm_member(m.name)) for m in ms]
    tops = sorted({n.split("/")[0] for _m, n in names})
    md = [m for m, n in names if n.endswith(".md") and m.isfile()]
    docs_md = [m for m, n in names if n.startswith("docs/") and n.endswith(".md") and m.isfile()]
    repo = any(x in tops for x in ("server", "deploy", "docker", "windows"))
    return {"name": name, "size": round(p.stat().st_size / 1048576, 2),
            "entries": len(ms), "md": len(md), "docs_md": len(docs_md),
            "repo": repo, "tops": tops,
            "bad": [t for t in tops if t not in SAFE_TOP]}


def verify_backup(name, deep=True):
    """恢复前体检：核对清单、文档可读性与关键文件，不动仓库。

    deep=True  解包到临时目录逐篇读一遍（手工「校验」用）；
    deep=False 只读 tar 目录、不解包（备份后自动校验用：待归档包常有 1GB，解包没意义）。
    """
    p = BACKUP / name
    if not p.exists():
        raise FileNotFoundError(name)
    info = _inspect(name)
    m = _bk_read_manifest(name) or {}
    checks = []
    ok = True

    def add(item, good, detail=""):
        nonlocal ok
        checks.append({"item": item, "ok": bool(good), "detail": detail})
        ok = ok and bool(good)

    add("压缩包可打开", True, f"{info['entries']} 个条目")
    if info.get("repo"):
        # 升级前整仓/代码快照（含 server/ deploy/ docker/ 等）：不走 docs 顶层白名单
        if info["docs_md"]:
            add("含 docs 目录", True, f"docs 下 {info['docs_md']} 篇 md")
            add("整仓快照（可整体回滚）", True,
                "含 docs/ 与源码，恢复时只取 docs/ 与站点配置；整体回滚请手工解包")
        else:
            add("代码仓快照（不含 docs）", True,
                "含 server/ windows/ hooks/ 等源码，用于升级回滚；不能用于文档恢复")
            add("关键文件在包内",
                "server" in info["tops"] or "mkdocs.yml" in info["tops"],
                "、".join([x for x in ("server", "mkdocs.yml", "hooks", "overrides")
                           if x in info["tops"]]) or "未找到")
    else:
        add("顶层路径安全", not info["bad"],
            "、".join(info["tops"][:6]) + ("…" if len(info["tops"]) > 6 else ""))
        has_manifest = "BACKUP-MANIFEST.json" in info["tops"]
        add("含清单文件", has_manifest or bool(m),
            "" if has_manifest else
            ("旧包无内嵌清单，已按同名 .json 清单认定" if m else "无清单，按文件名判断类型"))
        if m.get("md") is not None:
            add("篇数与清单一致", int(m["md"]) == info["md"],
                f"清单 {m['md']} 篇 / 包内 {info['md']} 篇")

    md_n = info["md"]
    if deep:
        tmp = Path(f"/tmp/kbverify-{int(time.time())}")
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True, exist_ok=True)
        md_bad = 0
        md_read = 0
        try:
            with tarfile.open(p, "r:gz") as tar:
                for mm in tar.getmembers():
                    if mm.name.startswith("/") or ".." in Path(mm.name).parts:
                        raise ValueError(f"非法成员：{mm.name}")
                tar.extractall(tmp)
            for cur, _d, fnames in os.walk(tmp):
                for f in fnames:
                    if not f.endswith(".md"):
                        continue
                    md_read += 1
                    try:
                        (Path(cur) / f).read_text(encoding="utf-8")[:4096]
                    except (OSError, UnicodeDecodeError):
                        md_bad += 1
            md_n = md_read
            add("文档可读（UTF-8）", md_bad == 0, f"{md_read} 篇 md，坏 {md_bad} 篇")
            yml = tmp / "mkdocs.yml"
            if yml.exists():
                txt = yml.read_text(encoding="utf-8", errors="replace")
                add("mkdocs.yml 像配置", "site_name:" in txt, f"{len(txt)} 字节")
            kind = m.get("kind") or _bk_kind_from_name(name)
            if kind == "arc":
                add("含 docs/待归档", (tmp / "docs" / ARCHIVE_DIR).is_dir(),
                    "待归档包只应含这一目录")
                add("没混进正式文档",
                    not [x for x in (tmp / "docs").glob("*.md")] if (tmp / "docs").is_dir() else True)
            else:
                if kind in ("docs", "full") or (tmp / "docs").is_dir():
                    add("含 docs 目录", (tmp / "docs").is_dir())
                if (tmp / f"docs/{ARCHIVE_DIR}").is_dir():
                    add("包内误带待归档", False, "待归档不应在主备包里")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    good = sum(1 for c in checks if c["ok"])
    summary = f"{good}/{len(checks)} 项通过" + ("" if ok else "，存在失败项，恢复前请先看失败原因")
    return {"ok": ok, "summary": summary, "name": name,
            "kind": m.get("kind") or _bk_kind_from_name(name),
            "kind_label": m.get("kind_label") or BK_KINDS.get(_bk_kind_from_name(name), ("", ""))[0],
            "host": m.get("host", ""), "ip": m.get("ip", ""),
            "md": md_n, "entries": info["entries"], "size": info["size"],
            "deep": deep, "checks": checks}


VERIFY_LOG = BACKUP / "backup_verify.json"


def _auto_verify(name: str, deep=None):
    """备份生成后立刻体检一遍，把结论写进同名 .json 清单与汇总日志 backup_verify.json。

    待归档包动辄 1GB，不做解包逐篇读，只核对结构与篇数。
    校验失败不影响备份本身（包已经在），只是把它标红，让人在恢复前看到。
    """
    if deep is None:
        deep = "arc" not in name
    try:
        r = verify_backup(name, deep=deep)
    except Exception as exc:                     # noqa: BLE001
        r = {"ok": False, "summary": f"自动校验异常：{exc}", "checks": [], "md": None}
    at = time.strftime("%Y-%m-%d %H:%M:%S")
    meta = _bk_read_manifest(name) or {}
    if meta:
        notes = [c.get("detail", "") for c in r.get("checks", [])
                 if str(c.get("item", "")).startswith(("代码仓快照", "整仓快照"))]
        meta["verify"] = {
            "ok": bool(r.get("ok")), "summary": r.get("summary", ""), "at": at,
            "md": r.get("md"), "deep": bool(deep),
            "failed": [c["item"] for c in r.get("checks", []) if not c.get("ok")],
            "note": (notes[0] if notes else "")[:200],
        }
        _bk_write_manifest(BACKUP / name, meta)
    try:
        rows = json.loads(VERIFY_LOG.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            rows = []
    except (OSError, ValueError):
        rows = []
    rows = [x for x in rows if x.get("name") != name]
    rows.insert(0, {"name": name, "ok": bool(r.get("ok")), "summary": r.get("summary", ""),
                    "md": r.get("md"), "deep": bool(deep), "at": at})
    try:
        VERIFY_LOG.write_text(json.dumps(rows[:100], ensure_ascii=False, indent=1), encoding="utf-8")
        os.chmod(VERIFY_LOG, 0o644)
    except OSError:
        pass
    return r


def restore_backup(name, mode="docs"):
    if not NAME_RE.match(name or ""):
        raise ValueError("非法备份名")
    info = _inspect(name)
    if info["bad"] and not info.get("repo"):
        raise ValueError(f"包内含非预期顶层路径：{info['bad']}")
    tops = [t for t in info["tops"] if t in ("docs", "hooks", "overrides", "mkdocs.yml")
            or t.startswith("requirements")]
    if mode != "all":
        tops = [t for t in tops if t == "docs"]
    if not tops:
        if info.get("repo") and not info.get("docs_md"):
            raise ValueError("该包是升级前代码快照（不含 docs），只能手工解包回滚代码，不能做文档恢复")
        raise ValueError("包内没有可恢复的内容")
    snap = make_backup("pre-restore")          # 先快照当前状态，可回滚
    tmp = Path(f"/tmp/kbadmin-restore-{int(time.time())}")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        with tarfile.open(BACKUP / name, "r:gz") as tar:
            for m in tar.getmembers():
                if m.name.startswith("/") or ".." in Path(m.name).parts:
                    raise ValueError(f"非法成员：{m.name}")
            tar.extractall(tmp)                 # 已逐个校验成员路径
        restored = []
        for top in tops:
            src = tmp / top
            if not src.exists():
                continue
            dst = REPO / top
            keep = None
            if top == "docs":
                arc = dst / ARCHIVE_DIR
                if arc.is_dir():                # 待归档不在备份里，恢复前后原样搬回
                    keep = REPO / ".restore-keep"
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
                shutil.move(str(keep), str(dst / ARCHIVE_DIR))
            restored.append(top)
        return {"ok": True, "from": name, "mode": mode, "restored": restored,
                "md": info["md"], "snapshot": snap["name"],
                "hint": "恢复完成，建议点「立即推送发布」重建站点"}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def save_upload(raw):
    if len(raw) < 100 or len(raw) > 300 * 1048576:
        raise ValueError("文件为空或超过 300MB")
    name = f"up-{time.strftime('%Y%m%d-%H%M%S')}.tar.gz"
    p = BACKUP / name
    BACKUP.mkdir(parents=True, exist_ok=True)
    p.write_bytes(raw)
    try:
        _inspect(name)
    except Exception:
        p.unlink(missing_ok=True)
        raise ValueError("不是有效的 tar.gz 备份包")
    return name


# ---------------------------------------------------------------- 标签（逐篇写入）
def set_doc_tags(rel: str, tags) -> dict:
    p = safe_path(rel)
    if not p.is_file():
        raise FileNotFoundError(rel)
    clean: list[str] = []
    for t in (tags or []):
        t = str(t).strip().strip("'\"")
        if not t or re.search(r"[,\[\]\n\r]", t):
            continue
        if t not in clean:
            clean.append(t)
    text = p.read_text(encoding="utf-8", errors="ignore")
    m = FM.match(text)
    block = m.group(1) if m else ""
    out, skip = [], False
    for line in (block.splitlines() if block else []):
        s = line.strip()
        if re.match(r"^tags\s*:", s):
            skip = True
            continue
        if skip:
            if s.startswith("- ") or not s:
                continue
            skip = False
        out.append(line)
    if clean:
        out.append("tags: [" + ", ".join(clean) + "]")
    nb = "\n".join(out).strip("\n")
    body = text[m.end():] if m else text
    with LOCK:
        if nb:
            p.write_text("---\n" + nb + "\n---\n" + body, encoding="utf-8")
        elif m:
            p.write_text(body.lstrip("\n"), encoding="utf-8")
    return {"ok": True, "path": rel, "tags": clean}


def api_tag_docs() -> list:
    rows = []
    for p in iter_md():
        rel = p.relative_to(DOCS).as_posix()
        try:
            rows.append({"rel": rel, "tags": parse_tags(p.read_text(encoding="utf-8", errors="ignore"))})
        except OSError:
            rows.append({"rel": rel, "tags": []})
    return rows


# ---------------------------------------------------------------- 语雀下载
YUQUE_DIR = DOCS / "语雀下载"
YQ_LOG = BACKUP / "yuque.log"
YQ = {"running": False, "url": "", "dest": "", "lines": [], "ok": None,
      "t0": 0.0, "count": 0, "done": 0, "total": 0}
YQ_LOCK = threading.Lock()

# 语雀脚本的进度线索：
#   整库： "[2/4] 知识库《X》共 12 篇"  -> 总数；逐篇 "  [3/12] OK   xxx.md" -> 已完成
#   单篇： "[2/4] 单篇模式…" 这类无缩进的阶段行，不算逐篇进度
YQ_STEP = re.compile(r"^\s+\[(\d+)/(\d+)\]")
YQ_TOTAL = re.compile(r"共\s*(\d+)\s*篇")


def _yq_progress(line: str):
    """从输出行里抽取 done/total，供前端画进度条。"""
    m = YQ_STEP.match(line or "")
    if m:
        with YQ_LOCK:
            YQ["done"] = int(m.group(1))
            YQ["total"] = int(m.group(2))
        return
    m2 = YQ_TOTAL.search(line or "")
    if m2:
        with YQ_LOCK:
            if not YQ["total"]:
                YQ["total"] = int(m2.group(1))
        return
    if "单篇模式" in (line or ""):
        with YQ_LOCK:
            YQ["total"] = 1
            YQ["done"] = 0


def _yq_push(s: str):
    with YQ_LOCK:
        YQ["lines"].append((s or "").rstrip())
        if len(YQ["lines"]) > 600:
            del YQ["lines"][:-600]
    _log_write("yuque", s)
    try:
        _yq_progress(s)
    except Exception:  # noqa: BLE001
        pass


def count_articles(root, nested_only=False) -> int:
    """数文章页：新布局「文章名.md + 文章名/」，旧布局「文章名/index.md」。

    index.md 如果和别的 md 同级，只算目录主页，不计入文章数。
    """
    root = Path(root)
    n = 0
    try:
        items = list(root.rglob("*.md"))
    except OSError:
        return 0
    for p in items:
        if nested_only and p.parent == root:
            continue
        if p.name == "index.md":
            try:
                if any(x.suffix == ".md" and x != p for x in p.parent.iterdir()):
                    continue
            except OSError:
                pass
        n += 1
    return n


def normalize_docs(root: Path) -> dict:
    """把文章统一成「文章名.md + 同名文件夹放图片」。

    X/index.md + X/assets/**  →  X.md + X/**
    X.md + X.assets/**        →  X.md + X/**
    """
    moved = fixed = 0
    root = Path(root)
    if not root.is_dir():
        return {"moved": 0, "fixed": 0}

    def merge_into(src: Path, dst: Path):
        for f in sorted(src.rglob("*")):
            if f.is_dir():
                continue
            rel = f.relative_to(src)
            tgt = dst / rel
            tgt.parent.mkdir(parents=True, exist_ok=True)
            if tgt.exists():
                continue
            shutil.move(str(f), str(tgt))
        for d in sorted(src.rglob("*"), reverse=True):
            if d.is_dir():
                try:
                    d.rmdir()
                except OSError:
                    pass
        try:
            src.rmdir()
        except OSError:
            pass

    for md in sorted(root.rglob("*.md")):
        stem = md.stem
        parent = md.parent
        try:
            # 情形一：旧微信/网页布局，文章目录里 index.md + assets/
            if md.name == "index.md":
                assets = parent / "assets"
                if not assets.is_dir():
                    continue
                tgt_md = parent.parent / (parent.name + ".md")
                if tgt_md.exists():
                    continue
                txt = md.read_text(encoding="utf-8", errors="ignore")
                new = re.sub(r"\((\./)?assets/", "(" + parent.name + "/", txt)
                new = re.sub(r'src="(\./)?assets/', 'src="' + parent.name + "/", new)
                merge_into(assets, parent)
                tgt_md.write_text(new, encoding="utf-8")
                if new != txt:
                    fixed += 1
                md.unlink()
                moved += 1
                continue

            # 情形二：语雀布局，X.md + X.assets/
            assets = None
            for cand in (parent / (stem + ".assets"),):
                if cand.is_dir():
                    assets = cand
                    break
            if assets is None:
                continue
            tgt_dir = parent / stem
            tgt_dir.mkdir(parents=True, exist_ok=True)
            txt = md.read_text(encoding="utf-8", errors="ignore")
            new = txt
            for pre in (stem + ".assets/", "./" + stem + ".assets/"):
                new = new.replace("(" + pre, "(" + stem + "/")
            new = new.replace('src="' + stem + '.assets/', 'src="' + stem + "/")
            new = new.replace('src="./' + stem + '.assets/', 'src="' + stem + "/")
            merge_into(assets, tgt_dir)
            if new != txt:
                md.write_text(new, encoding="utf-8")
                fixed += 1
            moved += 1
        except OSError as e:
            _yq_push("整理失败 %s：%s" % (md.name, e))
    return {"moved": moved, "fixed": fixed}


def yuque_run(url: str, dest: str = "") -> dict:
    url = (url or "").strip()
    if not re.match(r"^https?://(www\.)?yuque\.com/\S+", url):
        raise ValueError("只支持 yuque.com 的公开链接")
    d = (dest or "语雀下载").strip().strip("/") or "语雀下载"
    target = (DOCS / d).resolve()
    if DOCS not in target.parents and target != DOCS:
        raise ValueError("目标目录越界")
    script = Path(__file__).resolve().parent / "vendor" / "yuque_md.py"
    if not script.is_file():
        raise FileNotFoundError("缺少 server/vendor/yuque_md.py")
    with YQ_LOCK:
        if YQ["running"]:
            raise ValueError("上一次下载还没结束")
        YQ.update({"running": True, "url": url, "dest": d, "lines": [], "ok": None,
                   "t0": time.time(), "count": 0, "done": 0, "total": 0})
    target.mkdir(parents=True, exist_ok=True)
    py = str(VENV / "bin" / "python") if (VENV / "bin" / "python").exists() else "python3"

    def worker():
        rc = -1
        try:
            cmd = [py, "-u", str(script), url, str(target), "--force"]
            _yq_push("$ " + " ".join(cmd))
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, encoding="utf-8", errors="replace", cwd=str(REPO))
            for line in p.stdout:
                _yq_push(line)
            rc = p.wait()
            fix = normalize_docs(target) if rc == 0 else {"moved": 0, "fixed": 0}
            n = sum(1 for x in target.rglob("*.md"))
            _yq_push("目录化：移动 %d 篇，改写引用 %d 篇；当前共 %d 篇" %
                     (fix.get("moved", 0), fix.get("fixed", 0), n))
            with YQ_LOCK:
                YQ["count"] = n
            _yq_push("完成，退出码 %d" % rc)
        except Exception as e:  # noqa: BLE001
            _yq_push("异常：%r" % (e,))
        finally:
            with YQ_LOCK:
                YQ["running"] = False
                YQ["ok"] = (rc == 0)
                if YQ["total"] and rc == 0:
                    YQ["done"] = YQ["total"]
                lines = list(YQ["lines"])[-200:]
            try:
                with open(YQ_LOG, "a", encoding="utf-8") as f:
                    f.write("\n[%s] %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), url))
                    f.write("\n".join(lines) + "\n")
            except OSError:
                pass

    threading.Thread(target=worker, daemon=True).start()
    return {"ok": True, "started": True, "dest": d}


def yuque_status() -> dict:
    with YQ_LOCK:
        d = {"running": YQ["running"], "url": YQ["url"], "dest": YQ["dest"],
             "ok": YQ["ok"], "count": YQ["count"],
             "done": YQ["done"], "total": YQ["total"],
             "elapsed": round((time.time() - YQ["t0"]) if YQ["t0"] else 0, 1),
             "lines": list(YQ["lines"][-300:])}
    if d["running"] and d["dest"]:
        sp = _speed_sample("yq", DOCS / d["dest"])
        d["bytes"] = sp["bytes"]
        d["bps"] = int(max(0, sp["bps"]))
    else:
        d["bytes"] = 0
        d["bps"] = 0
    d["phase"] = ("同步中" if d["running"] and not d["total"] else
                  "下载中" if d["running"] else "")
    return d


# ---------------------------------------------------------------- 微信文章下载
WX_LOG = BACKUP / "wechat.log"
WX = {"running": False, "url": "", "dest": "", "lines": [], "ok": None,
      "t0": 0.0, "count": 0, "done": 0, "total": 0}
WX_LOCK = threading.Lock()

# 任务状态落盘：面板进程重启 / 页面刷新后还能看到上次的任务、日志与进度
# ---------------------------------------------------------------- 任务进度中心
# 面板里所有「要跑一会儿」的动作都登记成一条任务，前端顶栏常驻条和「进度」页只读
# /api/jobs，不各自猜状态。两类写入方：
#   1) 外部脚本（kb-site-build / autopush.sh）用 /usr/local/bin/kb-job 往
#      /run/kbjob/<id>.json 写真实百分比和阶段，日志写 /run/kbjob/<id>.log；
#   2) 面板自己发起的同步 / 删除 / 恢复，用下面的 run_job 包一层，格式完全一致。
KBJOB_DIR = Path("/run/kbjob")
KBJOB_BIN = "/usr/local/bin/kb-job"
JOB_KIND_CN = {"build": "站点重建", "publish": "发布 Pages", "sync": "文档同步",
               "delete": "删除 / 清理", "restore": "恢复备份", "backup": "备份打包",
               "mirror": "镜像同步", "arc": "待归档同步", "kb": "知识库同步",
               "prune": "备份清理", "rotate": "日志清理", "node": "节点备份",
               "kbbackup": "文件备份", "timer": "定时任务"}


def _kbjob(*args, jid: str = "") -> str:
    """调 kb-job。任务上报失败绝不能连带业务动作失败，所以异常一律吞掉。"""
    env = dict(os.environ)
    if jid:
        env["KB_JOB_ID"] = jid
    try:
        r = subprocess.run([KBJOB_BIN, *args], env=env, capture_output=True,
                           text=True, timeout=20)
        return (r.stdout or "").strip()
    except Exception:  # noqa: BLE001
        return ""


def job_start(kind: str, title: str, site: str = "", panel: str = "progress") -> str:
    out = _kbjob("start", kind, title, "--site=%s" % site, "--panel=%s" % panel)
    return out.splitlines()[-1].strip() if out else ""


def job_set(jid: str, percent: int, stage: str) -> None:
    if jid:
        _kbjob("set", str(int(percent)), stage, jid=jid)


def job_note(jid: str, text: str) -> None:
    if jid:
        _kbjob("log", text, jid=jid)


def job_end(jid: str, state: str, msg: str = "") -> None:
    if not jid:
        return
    _kbjob("done" if state == "ok" else "fail", msg, jid=jid)


def run_job(kind: str, title: str, fn, site: str = ""):
    """把一次同步 / 删除 / 恢复包成任务：出错照旧抛给调用方，但状态会记进任务列表。"""
    jid = job_start(kind, title, site=site)
    job_set(jid, 10, "已开始")
    try:
        out = fn()
    except Exception as e:  # noqa: BLE001
        job_end(jid, "fail", "%s: %s" % (type(e).__name__, e))
        raise
    if isinstance(out, dict) and out.get("error"):
        job_end(jid, "fail", str(out.get("error")))
        return out
    extra = "完成"
    if isinstance(out, dict):
        if out.get("restored") is not None:
            extra = "恢复 %s 项" % out.get("restored")
        elif out.get("moved_to"):
            extra = "已移入回收站"
    job_end(jid, "ok", extra)
    return out


def jobs_list(limit: int = 12) -> dict:
    """最近的任务列表 + 正在跑的任务。

    同时可能有好几条在跑（发布 Pages 与站点重建撞车、构建在排队等锁），所以除了
    active 还返回全部 running：前端顶栏只显示最早开始的那条，另标「+N」。
    排队任务是 1%、正在跑的是 80%，拿最晚开始的当 active 会让数字来回跳。
    """
    items = []
    try:
        for p in KBJOB_DIR.glob("*.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(d, dict) and d.get("id"):
                items.append(d)
    except OSError:
        pass
    items.sort(key=lambda d: d.get("started_at") or 0, reverse=True)
    now = time.time()
    full = []
    for d in items:
        st = d.get("state") or "running"
        age = now - float(d.get("updated_at") or 0)
        # 上报进程是短命的（kb-job 调一次起一个），不能靠 pid 判活：构建脚本每 3 秒打一次点，
        # 超过 3 分钟没动静才当「疑似中断」—— 既不误判长任务，也不会永远挂成进行中。
        if st == "running" and age > 180:
            st = "stale"
        full.append({
            "id": d.get("id"),
            "kind": d.get("kind") or "",
            "kind_cn": JOB_KIND_CN.get(d.get("kind"), d.get("kind") or "任务"),
            "title": d.get("title") or "",
            "stage": d.get("stage") or "",
            "percent": max(0, min(100, int(float(d.get("percent") or 0)))),
            "state": st,
            "msg": d.get("msg") or "",
            "started_at": d.get("started_at") or 0,
            "updated_at": d.get("updated_at") or 0,
            "ended_at": d.get("ended_at") or 0,
            "site": d.get("site") or "",
            "panel": d.get("panel") or "",
        })
    running = [x for x in full if x["state"] == "running"]
    running.sort(key=lambda x: x["started_at"])
    return {"ok": True, "jobs": full[:limit], "active": running[0] if running else None,
            "running": running[:6], "running_count": len(running)}


def job_log(jid: str) -> dict:
    """任务日志全文（上限 64KB，尾部截取，够看一次构建的过程）。"""
    if not re.fullmatch(r"[\w.\-]{1,80}", jid or ""):
        raise ValueError("任务 ID 不合法")
    p = KBJOB_DIR / (jid + ".log")
    text = ""
    try:
        if p.is_file():
            text = p.read_bytes()[-65536:].decode("utf-8", "replace")
    except OSError:
        pass
    return {"ok": True, "id": jid, "log": text}


JOB_STATE = BACKUP / "job_state.json"
_JOB_SAVE_TS = {}
_JOB_SAVE_LOCK = threading.Lock()


def _job_snapshot(kind: str) -> dict:
    box, lock = (WX, WX_LOCK) if kind == "wx" else (WXA, WXA_LOCK)
    with lock:
        d = {k: box.get(k) for k in ("running", "url", "dest", "album", "ok",
                                     "count", "done", "total")}
        d["lines"] = list(box.get("lines") or [])[-200:]
    d["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    return d


def _job_save(kind: str, force: bool = False):
    now = time.time()
    with _JOB_SAVE_LOCK:
        if not force and now - _JOB_SAVE_TS.get(kind, 0) < 1.5:
            return
        _JOB_SAVE_TS[kind] = now
    try:
        data = {}
        if JOB_STATE.is_file():
            try:
                data = json.loads(JOB_STATE.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                data = {}
        if not isinstance(data, dict):
            data = {}
        data[kind] = _job_snapshot(kind)
        tmp = JOB_STATE.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(JOB_STATE)
    except OSError:
        pass


def job_state_load():
    """启动时把上次的任务快照读回内存（running 一律置 False）。"""
    try:
        data = json.loads(JOB_STATE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return
    if not isinstance(data, dict):
        return
    for kind, box, lock in (("wx", WX, WX_LOCK), ("wxa", WXA, WXA_LOCK)):
        d = data.get(kind)
        if not isinstance(d, dict):
            continue
        with lock:
            box["lines"] = list(d.get("lines") or [])
            for k in ("url", "dest", "album", "ok", "count", "done", "total"):
                if k in d and k in box:
                    box[k] = d[k]
            box["running"] = False
            box["t0"] = 0.0
            box["resumed"] = bool(d.get("finished_at"))


# ---------------------------------------------------------------- 下载日志（按天存 + 定时压缩）
LOG_DIR = BACKUP / "logs"
_LOG_FH = {}
_LOG_LOCK = threading.Lock()


def _log_write(kind: str, line: str):
    """写当日日志：backup/admin/logs/<kind>-YYYYMMDD.log，跨天自动换文件。"""
    day = time.strftime("%Y%m%d")
    key = (kind, day)
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with _LOG_LOCK:
            fh = _LOG_FH.get(key)
            if fh is None:
                # 关掉昨天以前的句柄，避免句柄堆积
                for k in [k for k in _LOG_FH if k[1] != day]:
                    try:
                        _LOG_FH.pop(k).close()
                    except OSError:
                        pass
                fh = open(LOG_DIR / ("%s-%s.log" % (kind, day)), "a", encoding="utf-8")
                _LOG_FH[key] = fh
            fh.write(line.rstrip() + "\n")
            fh.flush()
    except OSError:
        pass


def _dir_bytes(path) -> int:
    total = 0
    try:
        for root, _dirs, files in os.walk(str(path)):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                except OSError:
                    pass
    except OSError:
        pass
    return total


# 下载速度采样：每 6 秒统计一次目标目录体积，差值即速度
_SPEED = {}
_SPEED_LOCK = threading.Lock()


def _speed_sample(kind: str, path) -> dict:
    now = time.time()
    with _SPEED_LOCK:
        s = _SPEED.setdefault(kind, {"ts": 0.0, "bytes": 0, "bps": 0.0})
        if now - s["ts"] < 10 and s["ts"]:
            return dict(s)
    b = _dir_bytes(path) if path else 0
    with _SPEED_LOCK:
        s = _SPEED.setdefault(kind, {"ts": 0.0, "bytes": 0, "bps": 0.0})
        if s["ts"]:
            dt = now - s["ts"]
            if dt > 0.5:
                inst = (b - s["bytes"]) / dt
                s["bps"] = inst if s["bps"] <= 0 else s["bps"] * 0.6 + inst * 0.4
        s["ts"], s["bytes"] = now, b
        return dict(s)


def _speed_reset(kind: str):
    with _SPEED_LOCK:
        _SPEED.pop(kind, None)


def job_clear(kind: str) -> dict:
    """清空某个下载任务的界面记录（日志/进度/结果），任务在跑时不允许清。"""
    pair = {"wx": (WX, WX_LOCK), "wxa": (WXA, WXA_LOCK), "yq": (YQ, YQ_LOCK)}.get(kind)
    if not pair:
        raise ValueError("未知任务类型")
    box, lock = pair
    with lock:
        if box.get("running"):
            raise ValueError("任务还在跑，等它结束再清")
        box.update({"lines": [], "ok": None, "count": 0, "done": 0, "total": 0,
                    "url": "", "dest": "", "album": ""})
        box["t0"] = 0.0
        box.pop("resumed", None)
    if kind in ("wx", "wxa"):
        _job_save(kind, force=True)
    _speed_reset(kind)
    _log_write({"wx": "wechat", "wxa": "album", "yq": "yuque"}.get(kind, kind),
               "[%s] 清除记录" % time.strftime("%Y-%m-%d %H:%M:%S"))
    return {"ok": True}


def _wx_push(s: str):
    with WX_LOCK:
        WX["lines"].append((s or "").rstrip())
        if len(WX["lines"]) > 600:
            del WX["lines"][:-600]
    _log_write("wechat", s)
    _job_save("wx")


def wechat_run(urls: str, dest: str = "") -> dict:
    raw = [x for x in re.split(r"[\s,，]+", urls or "") if x]
    if not raw:
        raise ValueError("请先粘贴公众号文章链接")
    if len(raw) > 20:
        raise ValueError("一次最多 20 篇")
    bad = [u for u in raw if not re.match(r"^https?://mp\.weixin\.qq\.com/\S+", u)]
    if bad:
        raise ValueError("不是公众号文章链接：%s" % bad[0][:90])
    d = (dest or "待归档/微信文章").strip().strip("/") or "待归档/微信文章"
    target = (DOCS / d).resolve()
    if DOCS not in target.parents and target != DOCS:
        raise ValueError("目标目录越界")
    script = Path(__file__).resolve().parent / "vendor" / "wechat_md.py"
    if not script.is_file():
        raise FileNotFoundError("缺少 server/vendor/wechat_md.py")
    with WX_LOCK:
        if WX["running"]:
            raise ValueError("上一次导入还没结束")
        WX.update({"running": True, "url": raw[0], "dest": d, "lines": [],
                   "ok": None, "t0": time.time(), "count": 0,
                   "done": 0, "total": len(raw), "resumed": False})
    _job_save("wx", force=True)
    target.mkdir(parents=True, exist_ok=True)
    py = str(VENV / "bin" / "python") if (VENV / "bin" / "python").exists() else "python3"

    def worker():
        ok_all = True
        try:
            for i, u in enumerate(raw, 1):
                _wx_push("")
                _wx_push("======== %d/%d  %s" % (i, len(raw), u))
                try:
                    cmd = [py, "-u", str(script), u, str(target)]
                    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         text=True, encoding="utf-8", errors="replace",
                                         cwd=str(REPO))
                    for line in p.stdout:
                        _wx_push(line)
                    if p.wait() != 0:
                        ok_all = False
                except Exception as e:  # noqa: BLE001
                    ok_all = False
                    _wx_push("异常：%r" % (e,))
                with WX_LOCK:
                    WX["done"] = i
            n = count_articles(target)
            _wx_push("")
            _wx_push("共 %d 篇，%s；%s 下现有 %d 篇" %
                     (len(raw), "全部成功" if ok_all else "有失败，看上面对应段落",
                      d, n))
        except Exception as e:  # noqa: BLE001
            ok_all = False
            _wx_push("异常：%r" % (e,))
        finally:
            with WX_LOCK:
                WX["running"] = False
                WX["ok"] = ok_all
                WX["count"] = count_articles(target)
                lines = list(WX["lines"])[-200:]
            _sp = _speed_sample("wx", target)
            _wx_push("[%s] 结束：%s，共 %d 篇，本轮 %s，用时 %ds" %
                     (time.strftime("%Y-%m-%d %H:%M:%S"),
                      "成功" if ok_all else "有失败", WX["count"],
                      "%.1f MB" % (_sp["bytes"] / 1048576.0),
                      int(time.time() - (WX["t0"] or time.time()))))
            _speed_reset("wx")
            try:
                with open(WX_LOG, "a", encoding="utf-8") as f:
                    f.write("\n[%s] %d 篇\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), len(raw)))
                    f.write("\n".join(lines) + "\n")
            except OSError:
                pass
            _job_save("wx", force=True)

    threading.Thread(target=worker, daemon=True).start()
    return {"ok": True, "started": True, "dest": d, "total": len(raw)}


def wechat_status() -> dict:
    with WX_LOCK:
        d = {"running": WX["running"], "url": WX["url"], "dest": WX["dest"],
             "ok": WX["ok"], "count": WX["count"],
             "done": WX["done"], "total": WX["total"],
             "resumed": bool(WX.get("resumed")),
             "elapsed": round((time.time() - WX["t0"]) if WX["t0"] else 0, 1),
             "lines": list(WX["lines"][-300:])}
    sp = _speed_sample("wx", DOCS / d["dest"]) if (d["running"] and d["dest"]) else {"bytes": 0, "bps": 0.0}
    d["bytes"] = sp["bytes"]
    d["bps"] = int(max(0, sp["bps"]))
    d["phase"] = ("下载中" if d["total"] and d["done"] < d["total"] else
                  "收尾" if d["running"] else "")
    return d


# ---------------------------------------------------------------- 微信专辑整本下载
WXA = {"running": False, "url": "", "dest": "", "album": "", "lines": [], "ok": None,
       "t0": 0.0, "count": 0, "done": 0, "total": 0}
WXA_LOCK = threading.Lock()


def _wxa_push(s: str):
    with WXA_LOCK:
        WXA["lines"].append((s or "").rstrip())
        if len(WXA["lines"]) > 600:
            del WXA["lines"][:-600]
    _log_write("album", s)
    _job_save("wxa")


def wechat_album_run(url: str, dest: str = "") -> dict:
    url = (url or "").strip()
    if not url:
        raise ValueError("请先粘贴公众号专辑链接")
    if not re.match(r"^https?://mp\.weixin\.qq\.com/\S+", url):
        raise ValueError("不是公众号链接，要含 mp.weixin.qq.com")
    if "album_id=" not in url:
        raise ValueError("这是单篇文章链接；专辑链接里要有 album_id（在公众号「专辑」页面复制）")
    d = (dest or "待归档/微信专辑").strip().strip("/") or "待归档/微信专辑"
    target = (DOCS / d).resolve()
    if DOCS not in target.parents and target != DOCS:
        raise ValueError("目标目录越界")
    script = Path(__file__).resolve().parent / "vendor" / "wechat_album.py"
    if not script.is_file():
        raise FileNotFoundError("缺少 server/vendor/wechat_album.py")
    with WXA_LOCK:
        if WXA["running"]:
            raise ValueError("上一次专辑下载还没结束")
        WXA.update({"running": True, "url": url, "dest": d, "album": "", "lines": [],
                    "ok": None, "t0": time.time(), "count": 0, "done": 0, "total": 0,
                    "resumed": False})
    _job_save("wxa", force=True)
    target.mkdir(parents=True, exist_ok=True)
    py = str(VENV / "bin" / "python") if (VENV / "bin" / "python").exists() else "python3"

    def worker():
        ok_all = True
        re_album = re.compile(r"专辑：(.+?) ｜ 公众号：(.+?) ｜ 共 (\d+) 篇")
        re_prog = re.compile(r"^\[3/4\] \((\d+)/(\d+)\)")
        try:
            cmd = [py, "-u", str(script), url, str(target), "--delay", "1.2"]
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, encoding="utf-8", errors="replace",
                                 cwd=str(REPO))
            for line in p.stdout:
                _wxa_push(line)
                m = re_album.search(line)
                if m:
                    with WXA_LOCK:
                        WXA["album"] = m.group(1).strip()
                        WXA["total"] = int(m.group(3))
                m = re_prog.match(line.strip())
                if m:
                    with WXA_LOCK:
                        WXA["done"] = int(m.group(1))
                        WXA["total"] = int(m.group(2))
            rc = p.wait()
            if rc != 0:
                ok_all = False
        except Exception as e:  # noqa: BLE001
            ok_all = False
            _wxa_push("异常：%r" % (e,))
        finally:
            n = count_articles(target, nested_only=True)
            with WXA_LOCK:
                WXA["running"] = False
                WXA["ok"] = ok_all
                WXA["count"] = max(0, n)
                lines = list(WXA["lines"])[-200:]
            _sp = _speed_sample("wxa", target)
            _wxa_push("[%s] 结束：%s，专辑共 %d 篇，目录 %s，用时 %ds" %
                      (time.strftime("%Y-%m-%d %H:%M:%S"),
                       "成功" if ok_all else "有失败", max(0, n),
                       "%.1f MB" % (_sp["bytes"] / 1048576.0),
                       int(time.time() - (WXA["t0"] or time.time()))))
            _speed_reset("wxa")
            try:
                with open(BACKUP / "wechat_album.log", "a", encoding="utf-8") as f:
                    f.write("\n[%s] %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), url[:160]))
                    f.write("\n".join(lines) + "\n")
            except OSError:
                pass
            _job_save("wxa", force=True)

    threading.Thread(target=worker, daemon=True).start()
    return {"ok": True, "started": True, "dest": d}


def wechat_album_status() -> dict:
    with WXA_LOCK:
        d = {"running": WXA["running"], "url": WXA["url"], "dest": WXA["dest"],
             "album": WXA["album"], "ok": WXA["ok"], "count": WXA["count"],
             "done": WXA["done"], "total": WXA["total"],
             "resumed": bool(WXA.get("resumed")),
             "elapsed": round((time.time() - WXA["t0"]) if WXA["t0"] else 0, 1),
             "lines": list(WXA["lines"][-300:])}
    if d["running"] and d["dest"]:
        sp = _speed_sample("wxa", DOCS / d["dest"])
        d["bytes"] = sp["bytes"]
        d["bps"] = int(max(0, sp["bps"]))
    else:
        d["bytes"] = 0
        d["bps"] = 0
    d["phase"] = ("读取目录" if d["running"] and not d["total"] else
                  "下载中" if d["running"] and d["done"] < d["total"] else
                  "收尾" if d["running"] else "")
    return d


job_state_load()
# 状态缓存预热：面板有人用的时候后台每 40 秒刷一次，进「运行监控」不用干等 3 秒
threading.Thread(target=_status_warmer, daemon=True).start()


# ---------------------------------------------------------------- 文档净化（去广告 / 去重复段落）
def docs_clean(action: str = "scan", root: str = "", pattern: str = "",
               apply: bool = False) -> dict:
    action = (action or "scan").strip()
    if action not in ("scan", "clean", "dedupe"):
        raise ValueError("action 只能是 scan / clean / dedupe")
    d = (root or "待归档/微信专辑").strip().strip("/") or "待归档/微信专辑"
    target = (DOCS / d).resolve()
    if DOCS not in target.parents and target != DOCS:
        raise ValueError("目标目录越界")
    if not target.is_dir():
        raise ValueError("目录不存在：docs/%s" % d)
    script = Path(__file__).resolve().parent / "vendor" / "doc_clean.py"
    if not script.is_file():
        raise FileNotFoundError("缺少 server/vendor/doc_clean.py")
    py = str(VENV / "bin" / "python") if (VENV / "bin" / "python").exists() else "python3"
    cmd = [py, str(script), action, "--root", str(target), "--json"]
    if action in ("clean", "dedupe") and apply:
        cmd.append("--apply")
    if action == "dedupe":
        cmd += ["--pattern", (pattern or "大家好，我是民工哥").strip()]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=str(REPO), timeout=1800)
    res = {}
    for line in reversed((p.stdout or "").splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                res = json.loads(line)
                break
            except ValueError:
                continue
    if not res:
        raise RuntimeError("净化脚本没有返回结果：%s" %
                           ((p.stderr or p.stdout or "")[-400:] or "无输出"))
    res["root"] = d
    return res


# ---------------------------------------------------------------- 网页 / GitHub md 抓取
# 普通网页抓正文转 Markdown；github blob 地址自动换 raw；.md 地址直取原文。
WEB_LOG = BACKUP / "web.log"
WEBJOB = {"running": False, "url": "", "dest": "", "lines": [], "ok": None,
       "t0": 0.0, "count": 0, "done": 0, "total": 0}
WEBJOB_LOCK = threading.Lock()


def _web_push(s: str):
    with WEBJOB_LOCK:
        WEBJOB["lines"].append((s or "").rstrip())
        if len(WEBJOB["lines"]) > 600:
            del WEBJOB["lines"][-600:]


def web_run(urls, dest: str = "") -> dict:
    raw = [u for u in (urls if isinstance(urls, list) else re.split(r"[\s,，]+", urls or "")) if u]
    if not raw:
        raise ValueError("请先给出网页地址")
    if len(raw) > 30:
        raise ValueError("一次最多 30 条")
    bad = [u for u in raw if not re.match(r"^https?://", u)]
    if bad:
        raise ValueError("不是 http(s) 地址：%s" % bad[0][:90])
    d = (dest or "待归档/网页下载").strip().strip("/") or "待归档/网页下载"
    target = (DOCS / d).resolve()
    if DOCS not in target.parents and target != DOCS:
        raise ValueError("目标目录越界")
    script = Path(__file__).resolve().parent / "vendor" / "web_md.py"
    if not script.is_file():
        raise FileNotFoundError("缺少 server/vendor/web_md.py")
    with WEBJOB_LOCK:
        if WEBJOB["running"]:
            raise ValueError("上一次网页抓取还没结束")
        WEBJOB.update({"running": True, "url": raw[0], "dest": d, "lines": [], "ok": None,
                    "t0": time.time(), "count": 0, "done": 0, "total": len(raw)})
    target.mkdir(parents=True, exist_ok=True)
    py = str(VENV / "bin" / "python") if (VENV / "bin" / "python").exists() else "python3"

    def worker():
        ok_all = True
        try:
            for i, u in enumerate(raw, 1):
                _web_push("")
                _web_push("======== %d/%d  %s" % (i, len(raw), u))
                try:
                    cmd = [py, "-u", str(script), u, str(target)]
                    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         text=True, encoding="utf-8", errors="replace",
                                         cwd=str(REPO))
                    for line in p.stdout:
                        _web_push(line)
                    if p.wait() != 0:
                        ok_all = False
                except Exception as e:  # noqa: BLE001
                    ok_all = False
                    _web_push("异常：%r" % (e,))
                with WEBJOB_LOCK:
                    WEBJOB["done"] = i
            n = count_articles(target)
            _web_push("")
            _web_push("共 %d 条，%s；%s 下现有 %d 篇" %
                      (len(raw), "全部成功" if ok_all else "有失败，看上面对应段落", d, n))
        except Exception as e:  # noqa: BLE001
            ok_all = False
            _web_push("异常：%r" % (e,))
        finally:
            with WEBJOB_LOCK:
                WEBJOB["running"] = False
                WEBJOB["ok"] = ok_all
                WEBJOB["count"] = count_articles(target)
                lines = list(WEBJOB["lines"])[-200:]
            try:
                with open(WEB_LOG, "a", encoding="utf-8") as f:
                    f.write("\n[%s] %d 条\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), len(raw)))
                    f.write("\n".join(lines) + "\n")
            except OSError:
                pass

    threading.Thread(target=worker, daemon=True).start()
    return {"ok": True, "started": True, "dest": d, "total": len(raw)}


def web_status() -> dict:
    with WEBJOB_LOCK:
        return {"running": WEBJOB["running"], "url": WEBJOB["url"], "dest": WEBJOB["dest"],
                "ok": WEBJOB["ok"], "count": WEBJOB["count"],
                "done": WEBJOB["done"], "total": WEBJOB["total"],
                "elapsed": round((time.time() - WEBJOB["t0"]) if WEBJOB["t0"] else 0, 1),
                "lines": list(WEBJOB["lines"][-300:])}


def _slug_web(t: str, url: str = "") -> str:
    s = re.sub(r"[\\/:*?\"<>|\r\n\t]+", " ", (t or "").strip())
    s = re.sub(r"\s+", "-", s).strip("-. ")
    if not s:
        s = (urllib.parse.urlparse(url).path.rsplit("/", 2)[-2:] and
             "-".join([x for x in urllib.parse.urlparse(url).path.rsplit("/", 2)[-2:] if x]))
    s = s.strip("-. ") or "未命名"
    return s[:80]


def web_upload(url: str, title: str = "", md: str = "", dest: str = "") -> dict:
    """浏览器端把 Markdown 原文推上来（服务器访问不了 GitHub 时的兜底）。

    扩展在页面里取到 raw 文本后调这里，直接落盘成 docs/<dest>/<标题>.md，
    front matter 带 source:，于是采集归档里立刻显示「已下载」。
    """
    u = _norm_url(url)
    if not re.match(r"^https?://", u):
        raise ValueError("不是 http(s) 地址")
    if collect_paused():
        raise ValueError("采集已暂停：面板右上角点 ▶ 开启采集后再试")
    if skip_hit(u):
        raise ValueError("这条在白名单里，不采集：%s" % u)
    body = (md or "").replace("\r\n", "\n").strip()
    if len(body) < 40:
        raise ValueError("正文太短（%d 字），不落盘" % len(body))
    d = (dest or "待归档/网页下载").strip().strip("/") or "待归档/网页下载"
    target = (DOCS / d).resolve()
    if DOCS not in target.parents and target != DOCS:
        raise ValueError("目标目录越界")
    t = re.sub(r"\s+", " ", (title or "")).strip()
    if not t:
        m = re.search(r"^#\s+(.+)$", body, re.M)
        t = m.group(1).strip() if m else (u.rsplit("/", 1)[-1] or u)
    target.mkdir(parents=True, exist_ok=True)
    outfile = target / (_slug_web(t, u) + ".md")
    lines = ["---", "title: %s" % t.replace("\n", " "),
             "source: %s" % u,
             "date: %s" % datetime.date.today().isoformat(),
             "from: 浏览器扩展", "---", ""]
    outfile.write_text("\n".join(lines) + body + "\n", encoding="utf-8")
    _SRC_CACHE["t"] = 0.0  # 让「已下载」立刻刷新
    rel = outfile.relative_to(DOCS).as_posix()
    _web_push("浏览器直传: %s → %s（%d 字）" % (u, rel, len(body)))
    links_add(u)
    return {"ok": True, "path": rel, "chars": len(body), "title": t}


# ---------------------------------------------------------------- 链接采集 / 归档
# 采集来的链接（语雀/公众号）在这里排队：待处理 → 下载 → 归档（收藏夹）。
# 「是否已下载」不靠人工标记：直接扫 docs 里 md 的 front-matter/正文里的来源网址，
# 命中就算已落库，避免二次下载。
LINKS_FILE = BACKUP / "links.json"
LINKS_LOCK = threading.Lock()
_SRC_CACHE = {"t": 0.0, "m": {}}
# 白名单：这些站点/地址一律不采集（服务器自己、本机面板等）
SKIP_FILE = BACKUP / "link_skip.json"
DEF_SKIP = ["192.168.7.130", "localhost", "127.0.0.1"]


def link_skip_get() -> dict:
    hosts = None
    try:
        raw = json.loads(SKIP_FILE.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            hosts = [str(x).strip() for x in raw if str(x).strip()]
    except (OSError, ValueError):
        hosts = None
    if not hosts:
        hosts = list(DEF_SKIP)
    return {"ok": True, "hosts": hosts}


def link_skip_set(hosts) -> dict:
    if isinstance(hosts, str):
        hosts = re.split(r"[\s,，、]+", hosts)
    out = []
    for x in (hosts or []):
        x = str(x or "").strip().lower().rstrip("/")
        if not x or x in out:
            continue
        out.append(x)
    if not out:
        raise ValueError("白名单不能为空：至少要留一条，否则面板自己的页面也会被采集")
    SKIP_FILE.parent.mkdir(parents=True, exist_ok=True)
    SKIP_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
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
    for x in link_skip_get()["hosts"]:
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
    except Exception:  # noqa: BLE001
        pass
    return {"items": []}


def _links_save(d: dict):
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
    u = (u or "").strip().strip("\"'")  # 兼容从收藏夹导出的引号
    return u.rstrip("/")


def _source_index() -> dict:
    """扫 docs 下所有 md，建立「来源网址 -> {path,title}」索引，缓存 30 秒。"""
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
            # 网页 / md 抓下来的文档用 front matter 的 source 记来源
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
        out.append({
            "url": it.get("url", ""),
            "name": name,
            "kind": it.get("kind") or _link_kind(u),
            "downloaded": bool(hit),
            "path": (hit or {}).get("path", it.get("path", "")),
            "archived": bool(it.get("archived")),
            "added": it.get("added", ""),
            "done_at": it.get("done_at", ""),
        })
    return {"ok": True, "items": out,
            "archived": sum(1 for x in out if x["archived"]),
            "pending": sum(1 for x in out if not x["archived"])}


def links_add(urls: str) -> dict:
    if collect_paused():
        return {"ok": False, "paused": True, "error": "采集已暂停（面板右上角 ⏸ 可重新开启）",
                "added": [], "skipped": []}
    raw = [x for x in re.split(r"[\s,，、]+", urls or "") if x]
    with LINKS_LOCK:
        d = _links_load()
        have = {_norm_url(i.get("url", "")) for i in d["items"]}
        added, skipped = [], []
        for u in raw:
            u = _norm_url(u)
            if not u:
                continue
            kind = _link_kind(u)
            if not kind or u in have or skip_hit(u):
                skipped.append(u)
                continue
            d["items"].insert(0, {"url": u, "kind": kind, "name": "", "archived": False,
                                  "added": time.strftime("%Y-%m-%d %H:%M")})
            have.add(u)
            added.append(u)
        _links_save(d)
    return {"ok": True, "added": added, "skipped": skipped}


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


def links_download(url: str, dest: str = "") -> dict:
    """按链接类型分发到已有的语雀/公众号下载任务。"""
    u = _norm_url(url)
    if skip_hit(u):
        raise ValueError("这条在白名单里，不采集：%s" % u)
    kind = _link_kind(u)
    if kind == "语雀":
        return yuque_run(u, dest or "语雀下载")
    if kind == "公众号":
        return wechat_run(u, dest or "待归档/微信文章")
    if kind in ("md", "网页"):
        return web_run([u], dest or "待归档/网页下载")
    raise ValueError("只支持 http(s) 链接：语雀 / 公众号 / .md / 普通网页")


# ---------------------------------------------------------------- 备份到 GitHub
BK_DIR = "backups"
_exec_lock = threading.Lock()


def _git(*args, timeout=180):
    """用当前 GitHub 认证（token 走 https，ssh 走 deploy key）执行 git 命令。"""
    return run(["git"] + list(args), timeout=timeout, env=_git_env_for())


GH_IP_STATE = Path("/var/lib/mkdocs/gh-ip.json")


def _s302_ok() -> tuple[bool, int]:
    """本机 Steamcommunity 302 是否在跑、本地反代 443 通不通，返回 (ok, 毫秒)。"""
    t0 = time.time()
    try:
        with socket.create_connection(("127.0.0.1", 443), timeout=3):
            ms = max(1, int((time.time() - t0) * 1000))
    except Exception:
        return False, 0
    rc, out, _ = run(["systemctl", "is-active", "s302-1000.service"], 5, dict(os.environ))
    return (out.strip() == "active"), ms


def gh_ip_state() -> dict:
    """GitHub 通道状态：hosts 由 Steamcommunity 302 接管，解析到本机 127.0.0.1:443 反代。"""
    ok, ms = _s302_ok()
    return {"ok": ok, "mode": "s302", "at": time.strftime("%Y-%m-%d %H:%M"),
            "best": {"github.com": {"ip": "127.0.0.1", "ms": ms}} if ok else {}}


def gh_ip_refresh() -> dict:
    """重新探一次通道（302 没起来就顺手拉起来）。"""
    ok, _ = _s302_ok()
    if not ok:
        run(["sudo", "-n", "systemctl", "restart", "s302-1000.service"], 20, dict(os.environ))
        time.sleep(2)
    return gh_ip_state()


def _kick_gh_ip():
    """GitHub 拉取失败时，确保 302 在跑（不再换 hosts）。"""
    ok, _ = _s302_ok()
    if not ok:
        try:
            subprocess.Popen(["sudo", "-n", "systemctl", "restart", "s302-1000.service"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             env=dict(os.environ))
        except Exception:
            pass


def _pull_remote() -> str:
    """拉一份最新的 main 到 FETCH_HEAD，返回远端 URL（带 token 时含凭据，勿外传）。
    超时压到 25 秒：GitHub 不通时立刻报错，而不是让页面干等 10 分钟。"""
    url = _remote_url()
    rc, out, err = _git("-c", "http.lowSpeedLimit=1500", "-c", "http.lowSpeedTime=12",
                        "fetch", url, "main", "--quiet", timeout=25)
    if rc != 0:
        _kick_gh_ip()
        raise RuntimeError("GitHub 连不上（已尝试拉起 Steamcommunity 302，约 5 秒后再点刷新）")
    return url


_REMOTE_CACHE = {"ts": 0.0, "data": None}


def backup_remote_list(force: bool = False) -> dict:
    now = time.time()
    if not force and _REMOTE_CACHE["data"] is not None and now - _REMOTE_CACHE["ts"] < 60:
        d = dict(_REMOTE_CACHE["data"])
        d["cached"] = True
        return d
    _pull_remote()
    rc, out, err = _git("ls-tree", "-r", "-l", "FETCH_HEAD", "--", BK_DIR + "/", timeout=120)
    if rc != 0:
        raise RuntimeError(_mask((err or out)[-300:]) or "读取远程备份失败")
    items = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) != 2:
            continue
        meta, path = parts[0], parts[1]
        name = path.rsplit("/", 1)[-1]
        if not name.endswith(".tar.gz"):
            continue
        try:
            size = int(meta.split()[3])
        except (IndexError, ValueError):
            size = 0
        items.append({"name": name, "path": path, "size": round(size / 1048576, 2)})
    d = {"ok": True, "dir": BK_DIR, "items": items, "cached": False,
         "at": time.strftime("%Y-%m-%d %H:%M:%S"), "line": gh_ip_state()}
    _REMOTE_CACHE["ts"], _REMOTE_CACHE["data"] = time.time(), d
    return d


def backup_push(name: str = "") -> dict:
    if not _exec_lock.acquire(blocking=False):
        raise ValueError("有另一个备份任务在跑，请稍候")
    try:
        if not name:
            name = make_backup()["name"]
        if not NAME_RE.match(name):
            raise ValueError("非法备份名")
        src = BACKUP / name
        if not src.is_file():
            raise FileNotFoundError(name)
        d = REPO / BK_DIR
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, d / name)
        rel = BK_DIR + "/" + name
        _git("add", "-f", rel, timeout=180)
        rc, out, err = _git("-c", "user.name=kb-admin", "-c", "user.email=kb@127.0.0.1",
                            "commit", "-m", "backup: " + name, "--", rel, timeout=180)
        if rc != 0 and "nothing to commit" not in (out + err) and "无文件要提交" not in (out + err):
            raise RuntimeError(_mask(err or out)[-300:])
        rc, out, err = _git("push", _remote_url(), "HEAD:main", timeout=1800)
        if rc != 0:
            raise RuntimeError(_mask((err or out)[-300:]))
        return {"ok": True, "name": name, "path": rel,
                "size": round(src.stat().st_size / 1048576, 2)}
    finally:
        _exec_lock.release()


def backup_pull(name: str) -> dict:
    if not NAME_RE.match(name or ""):
        raise ValueError("非法备份名")
    _pull_remote()
    p = subprocess.run(["git", "show", "FETCH_HEAD:%s/%s" % (BK_DIR, name)], cwd=str(REPO),
                       capture_output=True, env=_git_env_for(), timeout=1800)
    if p.returncode != 0:
        raise RuntimeError(_mask(p.stderr.decode("utf-8", "replace"))[-300:] or "下载失败")
    BACKUP.mkdir(parents=True, exist_ok=True)
    (BACKUP / name).write_bytes(p.stdout)
    r = restore_backup(name, "docs")
    r["pulled"] = True
    return r


# ---------------------------------------------------------------- SMB 共享
SMB_HELPER = "/usr/local/sbin/kb-smb"


def _kb_smb(*args) -> dict:
    if not Path(SMB_HELPER).is_file():
        raise RuntimeError("缺少 %s，请先执行 deploy/install-smb-helper.sh" % SMB_HELPER)
    p = subprocess.run(["sudo", "-n", SMB_HELPER] + [str(a) for a in args],
                       capture_output=True, text=True, timeout=90, env=dict(os.environ))
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout or "kb-smb 执行失败").strip()[-300:])
    txt = (p.stdout or "").strip()
    return json.loads(txt) if txt.startswith("{") else {"ok": True, "raw": txt}


def _lan_ip() -> str:
    for iface in ("eth0", "ens33", "ens160", "enp0s3", "bond0"):
        rc, out, _ = run(["ip", "-4", "-o", "addr", "show", "dev", iface], 8)
        m = re.search(r"inet (\d+\.\d+\.\d+\.\d+)", out)
        if rc == 0 and m:
            return m.group(1)
    rc, out, _ = run(["hostname", "-I"], 8)
    for ip in out.split():
        if not ip.startswith("127."):
            return ip
    return "127.0.0.1"


def smb_state() -> dict:
    d = _kb_smb("list")
    d["host"] = _lan_ip()
    d["ok"] = True
    return d


def smb_new(b: dict) -> dict:
    name = (b.get("name") or "").strip()
    path = (b.get("path") or "").strip() or ("docs/" + name)
    ro = "1" if b.get("readonly") else "0"
    user = (b.get("user") or "mdftp").strip()
    d = _kb_smb("add", name, path, ro, user)
    d["host"] = _lan_ip()
    return d


def smb_del(b: dict) -> dict:
    d = _kb_smb("del", (b.get("name") or "").strip())
    d["host"] = _lan_ip()
    return d


# ---------------- 面板「微服务化」：页面清单 + 容量监控 ----------------
PAGES_LIMIT = int(float(os.environ.get("PAGES_LIMIT_GB", "1.0")) * 1024 ** 3)  # GitHub Pages 配额（默认 1G）
_IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".ico", ".tiff"}
_STATIC_DIRS = {"images", "javascripts", "stylesheets", "overrides"}  # 站点静态资源，不算知识库
_size_cache = {"t": 0.0, "gh": None, "docs": {}}


def _page_meta(path: Path) -> list:
    """读页面首行 // @page key= title= icon= order= group= 元信息，支持 alias=key:title:icon:order"""
    try:
        head = path.open(encoding="utf-8").readline().strip()
    except OSError:
        return []
    m = re.match(r"^//\s*@page\s+(.+)$", head)
    if not m:
        return []
    kv = dict(re.findall(r"([A-Za-z_]+)=(\S*)", m.group(1)))
    key = kv.get("key")
    if not key:
        return []
    base = {"file": path.name, "key": key, "title": kv.get("title") or key,
            "icon": kv.get("icon") or "", "group": kv.get("group") or "",
            "order": float(kv.get("order") or 100)}
    out = [base]
    al = kv.get("alias")
    if al:
        parts = al.split(":")
        if parts and parts[0]:
            out.append({"file": path.name, "key": parts[0],
                        "title": parts[1] if len(parts) > 1 else parts[0],
                        "icon": parts[2] if len(parts) > 2 else "",
                        "group": base["group"],
                        "order": float(parts[3]) if len(parts) > 3 and parts[3].replace('.', '', 1).isdigit() else base["order"]})
    return out


def panel_pages() -> dict:
    """扫描 web/pages/*.js，一个文件就是一个页面；加文件即加功能，不用改别人。"""
    d = WEB / "pages"
    items = []
    if d.is_dir():
        for f in sorted(d.glob("*.js")):
            items += _page_meta(f)
    items.sort(key=lambda p: (p["group"] != "main", p["group"], p["order"], p["key"]))
    return {"ok": True, "pages": items, "limit": PAGES_LIMIT,
            "groups": sorted({p["group"] for p in items})}


def gh_pages_size(force: bool = False) -> dict:
    """gh-pages 分支各版本目录实占（git ls-tree 的 blob 大小之和）。"""
    if not force and _size_cache["gh"] and time.time() - _size_cache["t"] < 120:
        return _size_cache["gh"]
    ref = None
    for cand in ("gh-pages", "origin/gh-pages"):
        rc, _o, _e = run(["git", "-C", str(REPO), "rev-parse", "--verify", "-q", cand], 20)
        if rc == 0:
            ref = cand
            break
    if not ref:
        return {"ok": False, "error": "仓库里还没有 gh-pages 分支（未发布过）"}
    rc, out, err = run(["git", "-c", "core.quotepath=false", "-C", str(REPO), "ls-tree", "-r", "-l", ref], 90)
    if rc != 0:
        return {"ok": False, "error": (err or out or "git ls-tree 失败").strip()}
    total = 0
    per = {}
    files = 0
    for line in out.splitlines():
        parts = line.split(None, 4)
        if len(parts) < 5 or parts[1] != "blob":
            continue
        try:
            sz = int(parts[3])
        except ValueError:
            continue
        total += sz
        files += 1
        path = parts[4]
        top = path.split("/", 1)[0] if "/" in path else "(根文件)"
        per[top] = per.get(top, 0) + sz
    vers = [{"name": k, "size": v} for k, v in per.items() if k != "(根文件)"]
    vers.sort(key=lambda x: -x["size"])
    root = per.get("(根文件)", 0)
    d = {"ok": True, "ref": ref, "total": total, "files": files, "limit": PAGES_LIMIT,
         "root": root, "versions": vers[:20], "at": time.strftime("%Y-%m-%d %H:%M:%S")}
    _size_cache["gh"] = d
    _size_cache["t"] = time.time()
    return d


def docs_size(root: str = "", top: int = 40, force: bool = False) -> dict:
    """docs 目录占用排查：按知识库（一级目录）+ 按文档目录统计 md 与图片分别占多少。"""
    key = root or "."
    c = _size_cache["docs"].get(key)
    if not force and c and time.time() - c["t"] < 120:
        return c["d"]
    base = (DOCS / root).resolve() if root else DOCS
    try:
        base.relative_to(DOCS.resolve())
    except ValueError:
        return {"ok": False, "error": "路径不在 docs 内"}
    if not base.is_dir():
        return {"ok": False, "error": "目录不存在"}
    tot = {"bytes": 0, "md": 0, "img": 0, "other": 0, "files": 0}
    kbs = {}
    docs = {}
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [x for x in dirnames if not x.startswith(".") and x != "node_modules" and x not in _STATIC_DIRS]
        p = Path(dirpath)
        try:
            rel = p.relative_to(base).as_posix()
        except ValueError:
            continue
        kb = rel.split("/", 1)[0] if rel not in (".", "") else "(根目录)"
        kbs.setdefault(kb, {"name": kb, "bytes": 0, "md": 0, "img": 0, "files": 0, "docs": 0})
        if rel not in (".", ""):
            docs.setdefault(rel, {"path": rel, "kb": kb, "bytes": 0, "md": 0, "img": 0, "files": 0, "has_index": False})
        for fn in filenames:
            fp = p / fn
            try:
                sz = fp.stat().st_size
            except OSError:
                continue
            ext = fp.suffix.lower()
            kind = "md" if ext in (".md", ".markdown") else ("img" if ext in _IMG_EXT else "other")
            tot["bytes"] += sz
            tot["files"] += 1
            tot[kind] += sz
            kbs[kb]["bytes"] += sz
            kbs[kb]["files"] += 1
            if kind in ("md", "img"):
                kbs[kb][kind] += sz
            if rel not in (".", ""):
                drec = docs[rel]
                drec["bytes"] += sz
                drec["files"] += 1
                if kind in ("md", "img"):
                    drec[kind] += sz
                if fn.lower() in ("index.md", "readme.md"):
                    drec["has_index"] = True
    for kr in kbs.values():
        kr["docs"] = sum(1 for d in docs.values() if d["kb"] == kr["name"] and d["has_index"])
    # 待归档从「文档占用」里摘出去，单独一块给「存储」页
    arc = kbs.pop("待归档", None) or {"name": "待归档", "bytes": 0, "md": 0, "img": 0, "files": 0, "docs": 0}
    arc["docs"] = sum(1 for d in docs.values() if d["kb"] == "待归档" and d["has_index"])
    for k in ("bytes", "md", "img", "files"):
        tot[k] = max(0, tot[k] - arc[k])
    kl = sorted(kbs.values(), key=lambda x: -x["bytes"])
    dl = sorted([x for x in docs.values() if x["kb"] != "待归档"], key=lambda x: -x["bytes"])[:max(5, min(200, top))]
    d = {"ok": True, "root": root or "", "total": tot, "kbs": kl, "docs": dl, "arc": arc,
         "doc_count": sum(1 for x in docs.values() if x["kb"] != "待归档"),
         "at": time.strftime("%Y-%m-%d %H:%M:%S")}
    _size_cache["docs"][key] = {"t": time.time(), "d": d}
    return d


def trigger_autopush():
    """真正跑完一次发布再返回结果（systemctl start 对 oneshot 会阻塞到结束）。"""
    if not _push_lock.acquire(blocking=False):
        return {"ok": False, "rc": -1, "msg": "上一次推送还在进行中，请稍候", "log": []}
    try:
        rc, out, err = run(["sudo", "-n", "/usr/bin/systemctl", "start",
                            "mkdocs-autopush-hourly.service"], 240, dict(os.environ))
        _rc, log, _ = run(["journalctl", "-u", "mkdocs-autopush.service",
                           "-u", "mkdocs-autopush-hourly.service", "-n", "8",
                           "--no-pager", "-o", "cat"], 10, dict(os.environ))
        tail = [l for l in log.splitlines() if l.strip()][-4:]
        ok = rc == 0
        msg = "已构建并推送到 gh-pages" if ok else ((out or err).strip() or "推送命令返回非 0")
        return {"ok": ok, "rc": rc, "msg": msg[:400], "log": tail}
    finally:
        _push_lock.release()


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    server_version = "kbadmin/1.0"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    # --- 鉴权（多用户 + 角色）
    def _auth(self):
        tk = (self.headers.get("X-KB-Token") or "").strip()
        if tk:
            cur = ext_token()
            if cur and secrets.compare_digest(tk, cur):
                self.me = {"user": "浏览器扩展", "role": "admin", "via": "token"}
                return True
            self.me = None
            return False
        got = self.headers.get("Authorization", "")
        if not got.startswith("Basic "):
            return False
        try:
            u, p = base64.b64decode(got[6:]).decode().split(":", 1)
        except Exception:
            return False
        who = check_login(u, p)
        if not who:
            self.me = None
            return False
        self.me = who
        return True

    def _deny_ro(self):
        """只读账号不允许写操作。"""
        if not getattr(self, "me", None):
            return None
        if self.me.get("role") == "admin":
            return None
        return {"error": "只读账号没有修改权限，请联系管理员"}

    def _send(self, code, body=b"", ctype="application/json; charset=utf-8", extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if "Cache-Control" not in (extra or {}):
            self.send_header("Cache-Control", "no-store")
        # 允许浏览器扩展（chrome-extension://）直接调接口：鉴权走 Authorization 头，不用 cookie
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type, X-KB-Token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Max-Age", "600")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False))

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not n:
            return {}
        return json.loads(self.rfile.read(n).decode("utf-8") or "{}")

    def do_OPTIONS(self):
        """扩展的预检请求：只回 CORS 头，不校验凭据。"""
        self._send(204, b"", "text/plain; charset=utf-8")

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        path = u.path
        # 静态资源（CSS/JS/图片）不走认证，页面和接口照旧要登录
        if path.startswith("/static/"):
            try:
                p = _web_path(path[len("/static/"):])
                data = p.read_bytes()
            except Exception:
                return self._send(404, "not found", "text/plain; charset=utf-8")
            ctype = MIME.get(p.suffix.lower(), "application/octet-stream")
            # CSS / HTML 是「改了就得立刻生效」的一类：不设强缓存，每次用 ETag 校验，
            # 命中直接 304（几十字节），改样式后普通刷新就能看到，不用强制刷新。
            # JS 的 URL 自带 ?v=面板版本，可以放心给 1 小时缓存。
            if p.suffix.lower() in (".css", ".html"):
                _st = p.stat()
                _etag = '"%x-%x"' % (int(_st.st_mtime), _st.st_size)
                if (self.headers.get("If-None-Match") or "") == _etag:
                    return self._send(304, b"", ctype,
                                      {"ETag": _etag, "Cache-Control": "no-cache"})
                hdr = {"Cache-Control": "no-cache", "ETag": _etag}
            else:
                hdr = {"Cache-Control": "max-age=3600"}
            # JS/CSS 之类文本资源 gzip 后体积小一半多，首屏快一截；压缩结果按 (路径, mtime) 缓存
            if (p.suffix.lower() in (".js", ".css", ".html", ".json", ".svg", ".map")
                    and len(data) > 2048
                    and "gzip" in (self.headers.get("Accept-Encoding") or "")):
                key = (str(p), p.stat().st_mtime)
                blob = _STATIC_GZ.get(key)
                if blob is None:
                    if len(_STATIC_GZ) > 200:
                        _STATIC_GZ.clear()
                    blob = gzip.compress(data, 6)
                    _STATIC_GZ[key] = blob
                if len(blob) < len(data):
                    data = blob
                    hdr["Content-Encoding"] = "gzip"
                    hdr["Vary"] = "Accept-Encoding"
            return self._send(200, data, ctype, hdr)
        if not self._auth():
            # /api/* 被扩展调用：不带 WWW-Authenticate，免得浏览器弹原生登录框
            extra = {} if path.startswith("/api/") else {"WWW-Authenticate": 'Basic realm="kb-admin"'}
            return self._send(401, "need auth", "text/plain; charset=utf-8", extra)
        try:
            if path in ("/", "/index.html"):
                return self._send(200, render_page(), "text/html; charset=utf-8")
            if path == "/api/boot.js":
                return self._send(200, boot_js(self.me), "application/javascript; charset=utf-8")
            if path == "/api/ext/info":
                api = "http://" + (self.headers.get("Host") or f"127.0.0.1:{PORT}")
                if self.me.get("role") != "admin":
                    # 令牌是管理员权限，只读账号只给地址
                    return self._json({"ok": True, "api": api, "token": "", "user": self.me.get("user", ""),
                                       "ver": APP_VER, "ext_ver": EXT_VER, "paused": collect_paused()})
                return self._json({"ok": True, "api": api, "token": ext_token(create=True),
                                   "user": self.me.get("user", ""),
                                   "ver": APP_VER, "ext_ver": EXT_VER, "paused": collect_paused()})
            if path == "/api/ext/token":
                if self.me.get("role") != "admin":
                    return self._json({"error": "只读账号不能重置扩展令牌"}, 403)
                EXT_TOKEN_FILE.unlink(missing_ok=True)
                return self._json({"ok": True, "token": ext_token(create=True)})
            if path == "/logout":
                return self._send(401, "<meta charset=utf-8><p>已退出，关闭提示框后刷新页面重新登录。</p>",
                                  "text/html; charset=utf-8",
                                  {"WWW-Authenticate": 'Basic realm="kb-admin"'})
            if path == "/api/me":
                return self._json(self.me)
            if path == "/api/doc/order":
                return self._json(doc_order_info((q.get("path") or [""])[0]))
            if path == "/api/selfcheck":
                return self._json(selfcheck_last())
            if path == "/api/watermark":
                return self._json(watermark_state())
            if path == "/api/kbfiles":
                return self._json(kbfiles_status())
            if path == "/api/versions":
                return self._json(versions_status(
                    force=(q.get("force") or [""])[0] in ("1", "true", "yes"),
                    ext_actual=(q.get("ext") or [""])[0]))
            if path == "/api/upgrade":
                return self._json(upgrade_status())
            if path == "/api/users":
                if self.me.get("role") != "admin":
                    return self._json({"error": "只读账号无权查看用户列表"}, 403)
                return self._json(api_users())
            if path == "/api/mirror":
                return self._json(mirror_status(local_only=(q.get("local", ["0"])[0] in ("1", "true"))))
            if path == "/api/gh":
                return self._json(gh_status())
            if path == "/api/settings":
                return self._json(json.loads(json.dumps(DEFAULT_SETTINGS)) if q.get("default") else load_settings())
            if path == "/api/status":
                return self._json(api_status())
            if path == "/api/history":
                return self._json(api_history(q))
            if path == "/api/pushlog":
                try:
                    days = int(q.get("days", ["7"])[0])
                except ValueError:
                    days = 7
                return self._json(api_pushlog(max(1, min(30, days))))
            if path == "/api/docs":
                return self._json(api_docs(q.get("q", [""])[0]))
            if path == "/api/nav/dirs":
                return self._json(nav_dirs_api((q.get("path") or [""])[0]))
            if path == "/api/nav/status":
                return self._json(nav_status_api())
            if path == "/api/jobs":
                try:
                    lim = int((q.get("limit") or ["12"])[0] or 12)
                except ValueError:
                    lim = 12
                return self._json(jobs_list(max(1, min(60, lim))))
            if path == "/api/jobs/log":
                return self._json(job_log((q.get("id") or [""])[0]))
            if path == "/api/panel/pages":
                return self._json(panel_pages())
            if path == "/api/pages/size":
                return self._json(gh_pages_size(force=q.get("force", ["0"])[0] == "1"))
            if path == "/api/docs/size":
                try:
                    top = int(q.get("top", ["40"])[0])
                except ValueError:
                    top = 40
                return self._json(docs_size(q.get("root", [""])[0], top,
                                             force=q.get("force", ["0"])[0] == "1"))
            if path == "/api/asset":
                return self._asset(q.get("path", [""])[0])
            if path == "/api/doc/html":
                return self._json(doc_html(q.get("path", [""])[0]))
            if path == "/api/doc":
                return self._json(api_doc(q.get("path", [""])[0]))
            if path == "/api/tags":
                return self._json(api_tags())
            if path == "/api/tag-docs":
                return self._json(api_tag_docs())
            if path == "/api/yuque/status":
                return self._json(yuque_status())
            if path == "/api/wechat/status":
                return self._json(wechat_status())
            if path == "/api/wechat/album/status":
                return self._json(wechat_album_status())
            if path == "/api/web/status":
                return self._json(web_status())
            if path == "/api/links/skip":
                return self._json(link_skip_get())
            if path == "/api/collect/pause":
                return self._json({"ok": True, "paused": collect_paused(), "ver": APP_VER, "ext_ver": EXT_VER})
            if path == "/api/ver":
                return self._json({"ok": True, "ver": APP_VER, "ext_ver": EXT_VER,
                                   "paused": collect_paused()})
            if path == "/api/links/ping":
                return self._json({"ok": True, "app": "kb-admin", "links": len(links_list()["items"]),
                                   "you": (self.me or {}).get("user", ""),
                                   "ver": APP_VER, "ext_ver": EXT_VER, "paused": collect_paused()})
            if path == "/api/links":
                return self._json(links_list())
            if path == "/api/backup/remote":
                return self._json(backup_remote_list(q.get("force", ["0"])[0] == "1"))
            if path == "/api/gh/ip":
                st = gh_ip_state()
                st["github"] = (st.get("best") or {}).get("github.com", {})
                return self._json(st)
            if path == "/api/smb":
                return self._json(smb_state())
            if path == "/api/kb":
                return self._json(api_kb())
            if path == "/api/kbs":
                return self._json(kb_options())
            if path == "/api/fs":
                return self._json(fs_list(q.get("kb", [""])[0], q.get("sub", [""])[0]))
            if path == "/api/backups":
                return self._json(api_backups())
            if path == "/api/backup/download":
                if self.me.get("role") != "admin":
                    return self._json({"error": "只读账号不能下载备份包"}, 403)
                return self._download(q.get("name", [""])[0])
            if path == "/api/restore/inspect":
                return self._json(_inspect(q.get("name", [""])[0]))
            return self._json({"error": "not found"}, 404)
        except FileNotFoundError:
            return self._json({"error": "文件不存在"}, 404)
        except ValueError as e:
            return self._json({"error": str(e)}, 400)
        except Exception as e:  # noqa: BLE001
            return self._json({"error": f"{type(e).__name__}: {e}"}, 500)

    def _download(self, name):
        if not re.fullmatch(r"kb-[\d-]+\.tar\.gz", name or ""):
            raise ValueError("非法文件名")
        p = BACKUP / name
        if not p.exists():
            raise FileNotFoundError(name)
        data = p.read_bytes()
        self._send(200, data, "application/gzip",
                   {"Content-Disposition": f'attachment; filename="{name}"'})

    def _asset(self, path):
        """docs 下的原始文件（图片等），给面板内阅读用。
        图片基本不变：给 1 天缓存 + ETag，翻页/回看时直接 304，不再每次重下几 MB。"""
        p = safe_file(path)
        if not p.is_file():
            raise FileNotFoundError(path)
        st = p.stat()
        if st.st_size > 40 * 1048576:
            raise ValueError("文件太大")
        etag = '"%x-%x"' % (int(st.st_mtime), st.st_size)
        if (self.headers.get("If-None-Match") or "") == etag:
            return self._send(304, b"", "text/plain; charset=utf-8",
                              {"ETag": etag, "Cache-Control": "max-age=86400"})
        ctype = MIME.get(p.suffix.lower(), "application/octet-stream")
        self._send(200, p.read_bytes(), ctype,
                   {"Cache-Control": "max-age=86400", "ETag": etag})

    def do_POST(self):
        if not self._auth():
            extra = {} if self.path.startswith("/api/") else {"WWW-Authenticate": 'Basic realm="kb-admin"'}
            return self._send(401, "need auth", "text/plain; charset=utf-8", extra)
        u = urllib.parse.urlparse(self.path)
        try:
            if u.path == "/api/restore/upload":
                if self._deny_ro():
                    return self._json(self._deny_ro(), 403)
                n = int(self.headers.get("Content-Length") or 0)
                if n > 300 * 1048576:
                    return self._json({"error": "文件超过 300MB"}, 413)
                raw = self.rfile.read(n) if n else b""
                name = save_upload(raw)
                return self._json({"ok": True, "name": name, **_inspect(name)})
            b = self._body()
            # 只读账号放行自己的密码修改，其余写操作一律拒绝
            if self.me.get("role") != "admin" and u.path != "/api/me/password":
                return self._json({"error": "只读账号没有修改权限，请联系管理员"}, 403)
            if u.path == "/api/upgrade":
                r = upgrade_start((b.get("target") or "linux").strip())
                return self._json(r, 200 if r.get("ok") else 400)
            if u.path == "/api/kbfiles/backup":
                return self._json(kbfiles_backup())
            if u.path == "/api/kbfiles/sync":
                return self._json(run_job("sync", "同步文档到站点", kbfiles_sync))
            if u.path == "/api/kbfiles/target":
                r = kbfiles_target(b)
                if (b.get("action") or "add") != "del":
                    threading.Thread(target=lambda: run_job("sync", "同步文档到站点", kbfiles_sync), daemon=True).start()
                return self._json(r)
            if u.path == "/api/me/password":
                old = b.get("old", "")
                if not check_login(self.me["user"], old):
                    raise ValueError("原密码不正确")
                set_password(self.me["user"], b.get("new", ""))
                return self._json({"ok": True, "msg": "密码已更新，下次登录用新密码"})
            if u.path == "/api/users/add":
                return self._json(add_user(b.get("user", ""), b.get("pwd", ""), b.get("role", "viewer")))
            if u.path == "/api/users/delete":
                return self._json(del_user(b.get("user", ""), self.me["user"]))
            if u.path == "/api/users/toggle":
                return self._json(toggle_user(b.get("user", ""), self.me["user"]))
            if u.path == "/api/users/reset":
                set_password(b.get("user", ""), b.get("pwd", ""))
                return self._json({"ok": True, "msg": "密码已重置"})
            if u.path in ("/api/nav/refresh", "/api/nav/build"):
                r = nav_refresh_api(b.get("path") or "", u.path.endswith("/build"))
                return self._json(r, 200 if r.get("ok") else 400)
            if u.path == "/api/mirror/sync":
                if self.me.get("role") != "admin":
                    return self._json({"error": "只读账号不能触发同步"}, 403)
                return self._json(mirror_sync())
            if u.path == "/api/gh/config":
                return self._json(save_gh_config(b))
            if u.path == "/api/gh/test":
                return self._json(gh_test())
            if u.path == "/api/gh/release":
                return self._json(gh_release(b))
            if u.path == "/api/gh/pages":
                return self._json(gh_pages())
            if u.path == "/api/doc":
                return self._json(save_doc(b.get("path", ""), b.get("content", "")))
            if u.path == "/api/doc/new":
                return self._json(new_doc(b.get("path", ""), b.get("title", "")))
            if u.path == "/api/doc/delete":
                return self._json(run_job("delete", "删除文档：%s" % b.get("path", ""), lambda: del_doc(b.get("path", ""))))
            if u.path == "/api/tags/rename":
                return self._json(rename_tag(b.get("old", ""), b.get("new", "")))
            if u.path == "/api/tags/set":
                return self._json(set_doc_tags(b.get("path", ""), b.get("tags") or []))
            if u.path == "/api/yuque":
                return self._json(yuque_run(b.get("url", ""), b.get("dest", "")))
            if u.path == "/api/wechat":
                return self._json(wechat_run(b.get("urls", ""), b.get("dest", "")))
            if u.path == "/api/wechat/album":
                return self._json(wechat_album_run(b.get("url", ""), b.get("dest", "")))
            if u.path == "/api/job/clear":
                return self._json(job_clear(b.get("kind", "wxa")))
            if u.path == "/api/docs/clean":
                return self._json(docs_clean(b.get("action", "scan"), b.get("root", ""),
                                             b.get("pattern", ""), bool(b.get("apply"))))
            if u.path == "/api/links/add":
                return self._json(links_add(b.get("urls", "")))
            if u.path == "/api/links/archive":
                return self._json(links_update(b.get("urls") or [], archived=bool(b.get("on", True))))
            if u.path == "/api/links/delete":
                return self._json(links_update(b.get("urls") or [], remove=True))
            if u.path == "/api/links/download":
                return self._json(links_download(b.get("url", ""), b.get("dest", "")))
            if u.path == "/api/web/upload":
                return self._json(web_upload(b.get("url", ""), b.get("title", ""),
                                              b.get("md", ""), b.get("dest", "")))
            if u.path == "/api/links/skip":
                return self._json(link_skip_set(b.get("hosts", "")))
            if u.path == "/api/collect/pause":
                on = b.get("on")
                if on is None:
                    on = not collect_paused()
                return self._json(set_collect_paused(bool(on)))
            if u.path == "/api/gh/ip/refresh":
                return self._json(gh_ip_refresh())
            if u.path == "/api/backup/archive":
                return self._json(make_backup_archive())
            if u.path == "/api/backup/push":
                return self._json(backup_push(b.get("name", "")))
            if u.path == "/api/backup/pull":
                return self._json(backup_pull(b.get("name", "")))
            if u.path == "/api/smb/new":
                return self._json(smb_new(b))
            if u.path == "/api/smb/del":
                return self._json(smb_del(b))
            if u.path == "/api/backup/verify":
                return self._json(verify_backup(b.get("name", "")))
            if u.path == "/api/backup":
                return self._json(make_backup(b.get("kind") or "full"))
            if u.path == "/api/settings":
                return self._json(save_settings(b))
            if u.path == "/api/kb/new":
                return self._json(kb_new(b.get("name", ""), b.get("title", "")))
            if u.path == "/api/kb/rename":
                return self._json(kb_rename(b.get("old", ""), b.get("new", "")))
            if u.path == "/api/kb/delete":
                return self._json(run_job("delete", "删除知识库：%s" % b.get("name", ""), lambda: kb_delete(b.get("name", ""))))
            if u.path == "/api/fs/move":
                return self._json(fs_transfer(b.get("srcs") or [], b.get("dst", ""), b.get("mode", "move")))
            if u.path == "/api/fs/delete":
                return self._json(run_job("delete", "删除文件（%d 项）" % len(b.get("paths") or []), lambda: fs_delete(b.get("paths") or [])))
            if u.path == "/api/fs/rename":
                return self._json(fs_rename(b.get("path", ""), b.get("name", "")))
            if u.path == "/api/fs/mkdir":
                return self._json(fs_mkdir(b.get("kb", ""), b.get("sub", ""), b.get("name", "")))
            if u.path == "/api/doc/order/move":
                return self._json(doc_order_move(b.get("path", ""), b.get("action", "up"),
                                                 b.get("target", "")))
            if u.path == "/api/unit/check":
                return self._json(unit_check(b.get("name", "")))
            if u.path == "/api/selfcheck":
                return self._json(selfcheck())
            if u.path == "/api/watermark":
                return self._json(watermark_run(b.get("mode", "scan"), b.get("limit") or 0))
            if u.path == "/api/restore":
                nm = b.get("name", "")
                if nm.startswith("arc-") or nm.startswith("kb-arc-"):
                    return self._json(run_job("restore", "恢复归档包 %s" % nm, lambda: restore_archive(nm)))
                return self._json(run_job("restore", "恢复备份 %s" % nm, lambda: restore_backup(nm, b.get("mode", "docs"))))
            if u.path == "/api/autopush":
                return self._json(trigger_autopush())
            if u.path == "/api/backup/delete":
                name = b.get("name", "")
                if not re.fullmatch(r"(kb|arc|up|pre-restore)-[\w.\-]+\.tar\.gz", name):
                    raise ValueError("非法文件名")
                (BACKUP / name).unlink(missing_ok=True)
                return self._json({"ok": True})
            return self._json({"error": "not found"}, 404)
        except FileNotFoundError as e:
            return self._json({"error": f"不存在：{e}"}, 404)
        except ValueError as e:
            return self._json({"error": str(e)}, 400)
        except Exception as e:  # noqa: BLE001
            return self._json({"error": f"{type(e).__name__}: {e}"}, 500)


# ---------------------------------------------------------------- 前端资源
# 页面在 server/web/ 下：index.html + panel.css + panel.js，改前端不用碰这个文件。
WEB = Path(__file__).resolve().parent / "web"

MIME = {
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
}


def _web_path(name: str) -> Path:
    """只允许读 web/ 下的文件，挡掉 ../ 穿越。"""
    p = (WEB / name).resolve()
    if p != WEB.resolve() and WEB.resolve() not in p.parents:
        raise ValueError("非法静态路径")
    return p


def render_page() -> bytes:
    # 版本号注入到 script 的 ?v=，改前端后刷新即生效，不再被浏览器缓存困住
    html = _web_path("index.html").read_text(encoding="utf-8")
    return html.replace("__VER__", APP_VER).encode("utf-8")


def boot_js(me) -> bytes:
    """把设置与当前账号注入成 window.CFG，页面不再依赖模板替换。"""
    cfg = load_settings()
    cfg["me"] = me
    cfg["ver"] = APP_VER
    cfg["extVer"] = EXT_VER
    cfg["paused"] = collect_paused()
    raw = json.dumps(cfg, ensure_ascii=True).replace("</", "<\\/")
    return ("window.CFG=" + raw + ";").encode("utf-8")




# ---------------------------------------------------------------- 站点镜像状态
MIRROR_FILE = BACKUP / "mirror.json"
MIRROR_LOG = Path("/var/log/kb-mirror-sync.log")
NODE_BK_DIR = BACKUP.parent / "node"   # /srv/mkdocs/backup/node（不是 admin/node）


def _local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("223.5.5.5", 53))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _mirror_peer() -> str:
    ip = _local_ip()
    # 站在 7.40 上对端是 7.130，站在 7.130 上对端是 7.40
    return "192.168.7.130" if ip.endswith(".40") else "192.168.7.40"


def _tail_file(p, n=40):
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return [l.rstrip("\n") for l in f.readlines()[-n:]]
    except OSError:
        return []


def _node_backups():
    out = []
    try:
        for f in sorted(NODE_BK_DIR.glob("*.tar.gz"), key=lambda x: x.stat().st_mtime, reverse=True)[:10]:
            st = f.stat()
            out.append({"name": f.name, "size": round(st.st_size / 1048576, 2),
                        "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime))})
    except OSError:
        pass
    return out


def _read_mirror_file():
    try:
        return json.loads(MIRROR_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _peer_mirror(peer: str):
    try:
        auth = base64.b64encode(TOKEN_FILE.read_text(encoding="utf-8").strip().splitlines()[0].encode()).decode()
        req = urllib.request.Request(f"http://{peer}:8090/api/mirror?local=1")
        req.add_header("Authorization", "Basic " + auth)
        with urllib.request.urlopen(req, timeout=6) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:
        return {"error": str(e)[:200]}


def mirror_status(local_only: bool = False) -> dict:
    d = {"ok": True, "host": socket.gethostname(), "ip": _local_ip(), "peer": _mirror_peer(),
         "local": _read_mirror_file(), "log": _tail_file(MIRROR_LOG, 40),
         "backups": _node_backups(), "at": time.strftime("%Y-%m-%d %H:%M:%S")}
    if local_only:
        return d
    ps = _peer_mirror(d["peer"])
    d["peer_reach"] = bool(ps) and "error" not in ps
    d["peer_state"] = ps
    return d


def mirror_sync() -> dict:
    rc, out, err = run(["sudo", "-n", "systemctl", "start", "kb-mirror-sync.service"], 30)
    if rc != 0:
        return {"ok": False, "error": _mask((err or out).strip())[-300:] or "启动同步失败"}
    return {"ok": True, "msg": "已触发同步，约 1 分钟后刷新看结果"}



def main():
    BACKUP.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    srv.daemon_threads = True
    print(f"[kbadmin] http://0.0.0.0:{PORT}  repo={REPO}  backup={BACKUP}", flush=True)
    threading.Thread(target=_hist_sampler, daemon=True).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()