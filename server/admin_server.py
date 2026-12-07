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
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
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
KEEP_BACKUPS = int(os.environ.get("KEEP_BACKUPS", "15"))
GIT_ENV = {**os.environ,
           "GIT_SSH_COMMAND": "ssh -i /var/lib/mkdocs/.ssh/github_deploy2 -o IdentitiesOnly=yes -o StrictHostKeyChecking=no"}
LOCK = threading.Lock()
FM = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
USERS_FILE = BACKUP / "users.json"
_token_lock = threading.Lock()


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
    rc1, out1, _ = run(["systemctl", "is-active", name], 6, dict(os.environ))
    rc2, out2, _ = run(["systemctl", "is-enabled", name], 6, dict(os.environ))
    return {"name": name, "active": out1 or "unknown", "enabled": out2 or "-",
            "ok": out1 == "active"}


# ---------------------------------------------------------------- 主机资源
_cpu_prev = {"total": 0, "idle": 0}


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
def api_status():
    services = [svc(s) for s in ("mkdocs-serve.service", "mkdocs-versions.service",
                                 "mkdocs-editor.service", "mkdocs-autopush.timer",
                                 "mkdocs-autopush-hourly.timer",
                                 "smb.service", "nginx.service")]
    rc, failed, _ = run(["systemctl", "list-units", "--state=failed", "--no-legend",
                         "--no-pager", "--plain"], 8, dict(os.environ))
    failed_units = [l.split()[0] for l in failed.splitlines() if l.strip()]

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
    total_words = 0
    md_bytes = 0
    img_bytes = 0
    img_set = set()
    newest = 0.0
    for p in md_files:
        try:
            st = p.stat()
            md_bytes += st.st_size
            newest = max(newest, st.st_mtime)
            text = p.read_text(encoding="utf-8", errors="ignore")
            total_words += words_of(text)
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
                if DOCS not in ip.parents or ip in img_set or not ip.is_file():
                    continue
                img_set.add(ip)
                img_bytes += ip.stat().st_size
            except OSError:
                continue
    total_bytes = md_bytes + img_bytes

    host = host_metrics()
    ok_cnt = sum(1 for s in services if s["ok"])
    global _last_sample
    _last_sample = (len(md_files), total_bytes, ok_cnt, len(services),
                    df_line[4] if len(df_line) > 4 else "0%",
                    host.get("cpu"), host.get("mem_pct"), img_bytes, md_bytes)
    hist_add(*_last_sample)

    return {
        "services": services,
        "host": host,
        "failed_units": failed_units,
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
        "docs": {"files": len(md_files), "words": total_words, "bytes": total_bytes,
                 "md_bytes": md_bytes, "img_bytes": img_bytes, "images": len(img_set),
                 "newest": time.strftime("%Y-%m-%d %H:%M", time.localtime(newest)) if newest else "-"},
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
             disk_pct, cpu=None, mem_pct=None, img_bytes=None, md_bytes=None):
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
                    "c": cpu, "m": mem_pct})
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
        for k in ("d", "b", "s", "n", "u", "c", "m", "i", "x"):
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
        {"label": "服务器站点 :8000", "url": "http://192.168.7.130:8000/"},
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
    if ssh_key and not os.path.exists(ssh_key):
        raise ValueError(f"私钥文件不存在：{ssh_key}")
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
        rows.append({"name": d.name, "files": len(files), "words": w,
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


def api_backups():
    if not BACKUP.exists():
        return []
    rows = []
    for p in sorted(BACKUP.glob("*.tar.gz"), reverse=True):
        st = p.stat()
        kind = "pre" if p.name.startswith("pre-restore-") else ("up" if p.name.startswith("up-") else "kb")
        rows.append({"name": p.name, "size": round(st.st_size / 1048576, 2), "kind": kind,
                     "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime))})
    return rows


def make_backup(prefix="kb"):
    BACKUP.mkdir(parents=True, exist_ok=True)
    name = f"{prefix}-{time.strftime('%Y%m%d-%H%M%S')}.tar.gz"
    dest = BACKUP / name
    targets = []
    for rel in ("docs", "mkdocs.yml", "hooks", "overrides", "requirements.txt", "requirements.lock.txt"):
        p = REPO / rel
        if p.exists():
            targets.append(rel)
    with tarfile.open(dest, "w:gz") as tar:
        for rel in targets:
            tar.add(str(REPO / rel), arcname=rel,
                    filter=lambda ti: None if ("/site/" in ti.name or "/.git/" in ti.name) else ti)
    size = round(dest.stat().st_size / 1048576, 2)
    # 普通备份保留 15 份，恢复前快照保留 5 份
    for pat, keep in (("kb-*.tar.gz", KEEP_BACKUPS), ("pre-restore-*.tar.gz", 5)):
        for p in sorted(BACKUP.glob(pat), reverse=True)[keep:]:
            try:
                p.unlink()
            except OSError:
                pass
    return {"ok": True, "name": name, "size": size}


SAFE_TOP = {"docs", "mkdocs.yml", "hooks", "overrides", "requirements.txt",
            "requirements.lock.txt", "VERSION", "mkdocs.yml.bak"}
NAME_RE = re.compile(r"^(kb|pre-restore|up)-[\w.\-]+\.tar\.gz$")


def _inspect(name):
    p = BACKUP / name
    if not p.exists():
        raise FileNotFoundError(name)
    with tarfile.open(p, "r:gz") as tar:
        ms = tar.getmembers()
    tops = sorted({m.name.split("/")[0] for m in ms})
    md = [m for m in ms if m.name.endswith(".md") and m.isfile()]
    return {"name": name, "size": round(p.stat().st_size / 1048576, 2),
            "entries": len(ms), "md": len(md), "tops": tops,
            "bad": [t for t in tops if t not in SAFE_TOP]}


def restore_backup(name, mode="docs"):
    if not NAME_RE.match(name or ""):
        raise ValueError("非法备份名")
    info = _inspect(name)
    if info["bad"]:
        raise ValueError(f"包内含非预期顶层路径：{info['bad']}")
    tops = [t for t in info["tops"] if t in ("docs", "hooks", "overrides", "mkdocs.yml")
            or t.startswith("requirements")]
    if mode != "all":
        tops = [t for t in tops if t == "docs"]
    if not tops:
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
            if dst.is_dir():
                shutil.rmtree(dst)
            elif dst.exists():
                dst.unlink()
            if src.is_dir():
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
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
        self.send_header("Cache-Control", "no-store")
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

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if not self._auth():
            return self._send(401, "need auth", "text/plain; charset=utf-8",
                              {"WWW-Authenticate": 'Basic realm="kb-admin"'})
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        path = u.path
        try:
            if path in ("/", "/index.html"):
                cfg = load_settings()
                cfg["me"] = self.me
                html = ADMIN_HTML.replace(
                    "__CFG_JSON__",
                    json.dumps(cfg, ensure_ascii=True).replace("</", "<\\/"))
                return self._send(200, html, "text/html; charset=utf-8")
            if path == "/logout":
                return self._send(401, "<meta charset=utf-8><p>已退出，关闭提示框后刷新页面重新登录。</p>",
                                  "text/html; charset=utf-8",
                                  {"WWW-Authenticate": 'Basic realm="kb-admin"'})
            if path == "/api/me":
                return self._json(self.me)
            if path == "/api/users":
                if self.me.get("role") != "admin":
                    return self._json({"error": "只读账号无权查看用户列表"}, 403)
                return self._json(api_users())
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
            if path == "/api/doc":
                return self._json(api_doc(q.get("path", [""])[0]))
            if path == "/api/tags":
                return self._json(api_tags())
            if path == "/api/kb":
                return self._json(api_kb())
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

    def do_POST(self):
        if not self._auth():
            return self._send(401, "need auth", "text/plain; charset=utf-8",
                              {"WWW-Authenticate": 'Basic realm="kb-admin"'})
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
                return self._json(del_doc(b.get("path", "")))
            if u.path == "/api/tags/rename":
                return self._json(rename_tag(b.get("old", ""), b.get("new", "")))
            if u.path == "/api/backup":
                return self._json(make_backup())
            if u.path == "/api/settings":
                return self._json(save_settings(b))
            if u.path == "/api/kb/new":
                return self._json(kb_new(b.get("name", ""), b.get("title", "")))
            if u.path == "/api/kb/rename":
                return self._json(kb_rename(b.get("old", ""), b.get("new", "")))
            if u.path == "/api/kb/delete":
                return self._json(kb_delete(b.get("name", "")))
            if u.path == "/api/restore":
                return self._json(restore_backup(b.get("name", ""), b.get("mode", "docs")))
            if u.path == "/api/autopush":
                return self._json(trigger_autopush())
            if u.path == "/api/backup/delete":
                name = b.get("name", "")
                if not re.fullmatch(r"kb-[\d-]+\.tar\.gz", name):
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


ADMIN_HTML = r"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>知识库管理面板</title>
<style>
:root{--bg:#0f1115;--panel:#171a21;--line:#262b36;--fg:#d7dce5;--dim:#8b93a3;--acc:#4f8cff;--code:#0b0d12;--ok:#2ec27e;--warn:#e5a50a;--bad:#e01b24}
body[data-theme=light]{--bg:#f5f7fb;--panel:#fff;--line:#e1e6ef;--fg:#1f2430;--dim:#667085;--code:#f0f3f8;--ok:#12805c;--warn:#a06a00;--bad:#c01c28}
body[data-theme=light] tr:hover td{background:#f2f5fa}
body[data-theme=light] nav button.on{background:#e8eefc;color:#1b3a75;border-color:#d3ddf2}
body[data-theme=light] .list div:hover,body[data-theme=light] .list div.on{background:#e8eefc;color:#12233f}
body[data-theme=light] .tag{background:#e7efff;color:#2a54a8}
body[data-theme=light] input[type=text],body[data-theme=light] input[type=search],body[data-theme=light] textarea{background:#fff}
body[data-theme=light] .btn{background:#fff}
body[data-theme=light] .btn.pri{background:var(--acc);border-color:var(--acc);color:#fff}
body[data-theme=light] .btn.danger{color:#c01c28}
body[data-theme=light] .btn:hover{border-color:var(--acc)}
body[data-theme=light] .toast{background:#fff}
body[data-theme=light] select{background:#fff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.55 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;zoom:.9}
header{display:flex;align-items:center;gap:14px;padding:10px 16px;border-bottom:1px solid var(--line);background:var(--panel);position:sticky;top:0;z-index:5}
h1{font-size:15px;margin:0;font-weight:600}
nav{display:flex;gap:4px;flex-wrap:wrap}
nav button{background:transparent;border:1px solid transparent;color:var(--dim);padding:5px 11px;border-radius:6px;cursor:pointer;font-size:13px;transition:background .15s,color .15s}
nav button:hover{background:#1c2029;color:var(--fg)}
nav button.on{color:#fff;background:#222836;border-color:var(--line)}
body[data-theme=light] nav button:hover{background:#eef2fa;color:#1b3a75}
main{padding:16px;max-width:1280px;margin:0 auto}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px}
.card h3{margin:0 0 8px;font-size:12px;color:var(--dim);font-weight:500;letter-spacing:.4px;text-transform:uppercase}
.kpi{font-size:22px;font-weight:600}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:6px;vertical-align:1px}
.ok{background:var(--ok)}.bad{background:var(--bad)}.warn{background:var(--warn)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line)}
th{color:var(--dim);font-weight:500;font-size:12px}
tr:hover td{background:#1c2029}
code,pre{font-family:ui-monospace,Consolas,monospace}
pre{background:var(--code);border:1px solid var(--line);border-radius:6px;padding:10px;overflow:auto;font-size:12px;max-height:260px;margin:0}
input,textarea,button{font:inherit;color:var(--fg)}
input[type=text],input[type=search],textarea{background:var(--code);border:1px solid var(--line);border-radius:6px;padding:6px 8px;width:100%;color:var(--fg)}
textarea{min-height:340px;resize:vertical;line-height:1.6;font-family:ui-monospace,Consolas,monospace;font-size:13px}
.btn{background:#222836;border:1px solid var(--line);border-radius:6px;padding:6px 12px;cursor:pointer;transition:box-shadow .18s,transform .18s,border-color .18s,background .18s,color .18s}
.btn:hover{border-color:var(--acc);box-shadow:0 3px 12px rgba(0,0,0,.28);transform:translateY(-1px)}
.btn:active{transform:translateY(0);box-shadow:0 1px 4px rgba(0,0,0,.2)}
.btn.pri:hover{box-shadow:0 4px 16px rgba(79,140,255,.45)}
.btn:disabled{cursor:not-allowed;opacity:.55;transform:none;box-shadow:none;border-color:var(--line)}
.btn.pri:disabled{background:#2b303b;border-color:var(--line);color:var(--dim)}
body[data-theme=light] .btn:hover{box-shadow:0 3px 12px rgba(20,40,90,.16)}
body[data-theme=light] .btn:disabled{background:#eef1f6;color:#98a2b3;box-shadow:none}
body[data-theme=light] .btn.pri:disabled{background:#eef1f6;border-color:#dde3ee;color:#98a2b3}
a.btn{display:inline-block;color:var(--fg);text-decoration:none;line-height:1.4}
a.btn:hover{color:var(--fg)}
.btn.pri{background:var(--acc);border-color:var(--acc);color:#fff}
.btn.danger{color:#ff9b9b}
.btn.icon{padding:5px 9px;font-size:15px;line-height:1;min-width:34px;text-align:center}
select{padding:5px 6px;border:1px solid var(--line);border-radius:6px;background:#222836;color:var(--fg);font-size:12px;outline:none;cursor:pointer}
select:hover,select:focus{border-color:var(--acc)}
@keyframes sp{to{transform:rotate(360deg)}}
.btn.icon.sp{animation:sp .7s linear infinite}
.btn.set{border-color:var(--acc);color:var(--acc);background:transparent}
.btn.set:hover{background:rgba(79,140,255,.14);color:var(--acc)}
body[data-theme=light] .btn.set{background:#fff}
body[data-theme=light] .btn.set:hover{background:#eaf2ff}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.5);display:none;align-items:center;justify-content:center;z-index:70;padding:18px}
.modal.show{display:flex}
.mbox{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;width:min(660px,96vw);max-height:88vh;overflow:auto;box-shadow:0 24px 60px rgba(0,0,0,.5)}
.form{display:flex;flex-direction:column;gap:10px;margin-top:12px}
.form label{font-size:12px;color:var(--dim);display:flex;flex-direction:column;gap:5px}
.form input,.form select{background:var(--code);border:1px solid var(--line);border-radius:6px;padding:6px 8px;color:var(--fg);font-size:12.5px;width:100%}
.form input:focus,.form select:focus{border-color:var(--acc);outline:none}
body[data-theme=light] .form input,body[data-theme=light] .form select{background:#fff}
.lrow{display:grid;grid-template-columns:150px 1fr 52px;gap:6px;align-items:center;margin-bottom:6px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.crow{display:grid;grid-template-columns:1fr 1.35fr 68px 92px 62px 34px;gap:6px;align-items:center;margin-bottom:6px}
.crow input,.crow select{background:var(--code);border:1px solid var(--line);border-radius:6px;padding:6px 7px;color:var(--fg);font-size:12px;min-width:0}
body[data-theme=light] .crow input,body[data-theme=light] .crow select{background:#fff}
@media (max-width:760px){.crow{grid-template-columns:1fr 1fr}}
@media (max-width:620px){.lrow{grid-template-columns:1fr}.grid2{grid-template-columns:1fr}}
.chart{color:var(--fg);margin-top:2px;position:relative}
.chart svg{display:block}
.ctip{position:absolute;pointer-events:none;display:none;z-index:4;padding:6px 9px;border-radius:7px;
 background:rgba(24,28,36,.62);border:1px solid rgba(255,255,255,.18);box-shadow:0 8px 24px rgba(0,0,0,.28);
 backdrop-filter:blur(3px);-webkit-backdrop-filter:blur(3px);
 font-size:11.5px;line-height:1.6;white-space:nowrap;color:#fff}
body[data-theme=light] .ctip{background:rgba(255,255,255,.68);color:#1a1a1a;border-color:rgba(0,0,0,.14)}
.ctip b{display:block;font-size:11px;color:var(--dim);font-weight:500;margin-bottom:2px}
.ctip i{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:5px;vertical-align:0}
.fh{font-size:11.5px;color:var(--dim);line-height:1.6;margin:-2px 0 4px}
.fh a{color:var(--acc);text-decoration:none}
.fh a:hover{text-decoration:underline}
.plrow{border-bottom:1px solid var(--line);padding:9px 2px}
.plrow b{font-size:12.5px}
.plog{margin:5px 0 0;font-size:11.5px;line-height:1.6;color:var(--dim);white-space:pre-wrap;max-height:104px;overflow:hidden}
/* 可折叠分区 */
.sect{margin-top:12px}
.sect .secthead{display:flex;align-items:center;gap:8px;margin-bottom:8px}
.sect .secthead b{font-size:13px;letter-spacing:.2px}
.sect .secthead .line{flex:1;height:1px;background:var(--line)}
.sect.collapsed .sectbody{display:none}
.foldb{font-size:11.5px;padding:2px 9px;line-height:1.7}
/* 卡片放大 */
.card{position:relative}
.zoomBtn{position:absolute;right:8px;top:8px;font-size:12px;line-height:1;padding:4px 7px;opacity:.65}
.zoomBtn:hover{opacity:1}
.card.zoomed{position:fixed;inset:14px;z-index:85;margin:0;max-height:none;overflow:auto;
 box-shadow:0 30px 80px rgba(0,0,0,.6);border-color:var(--acc)}
.card.zoomed .zoomBtn{opacity:1}
.card.zoomed pre.log{max-height:none}
.card.zoomed .chart{margin-top:10px}
.card.zoomed .chips{font-size:13px;gap:8px 22px}
.zoombg{position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:84;display:none}
.zoombg.show{display:block}
.chips{display:flex;flex-wrap:wrap;gap:6px 16px;margin-top:10px}
.chip{font-size:12px;color:var(--dim);display:flex;align-items:center}
pre.log{max-height:360px;font-size:13px;line-height:1.7}
.spin{display:inline-block;width:14px;height:14px;border:2px solid currentColor;border-right-color:transparent;border-radius:50%;animation:sp .7s linear infinite;vertical-align:-2px;color:var(--acc)}
.banner{position:fixed;top:16px;left:50%;transform:translate(-50%,-18px);opacity:0;pointer-events:none;z-index:60;
 display:flex;align-items:center;gap:10px;padding:11px 18px;border-radius:10px;font-size:14px;
 background:var(--panel);border:1px solid var(--line);box-shadow:0 10px 30px rgba(0,0,0,.28);transition:.28s cubic-bezier(.2,.8,.2,1);max-width:min(760px,86vw)}
.banner.show{opacity:1;transform:translate(-50%,0)}
.banner .ico{width:22px;height:22px;border-radius:50%;flex:0 0 22px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:14px;font-weight:700;line-height:1}
.banner.ok{border-color:rgba(31,157,85,.55)}
.banner.ok .ico{background:#1f9d55}
.banner.bad{border-color:rgba(214,69,69,.55)}
.banner.bad .ico{background:#d64545}
.banner .txt{overflow:hidden;text-overflow:ellipsis}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.spread{display:flex;justify-content:space-between;align-items:center;gap:10px}
.muted{color:var(--dim);font-size:12.5px}
.hint{background:rgba(79,140,255,.12);border-left:3px solid var(--acc);border-radius:6px;padding:9px 12px;font-size:12.5px;line-height:1.65;color:var(--fg)}
.hint.inline{display:inline-block;padding:5px 10px;font-size:12px}
body[data-theme=light] .hint{background:#eaf2ff}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-top:10px}
.metrics .m{border:1px solid var(--line);border-radius:8px;padding:8px 11px}
/* 用户头像 + 下拉菜单 */
.usr{position:relative}
.avatar{width:32px;height:32px;border-radius:50%;border:1px solid var(--acc);background:rgba(79,140,255,.16);
 color:var(--acc);font-size:13px;font-weight:700;cursor:pointer;display:flex;align-items:center;justify-content:center;padding:0}
.avatar:hover{background:rgba(79,140,255,.28)}
.umenu{position:absolute;right:0;top:40px;min-width:196px;background:var(--panel);border:1px solid var(--line);
 border-radius:9px;box-shadow:0 14px 36px rgba(0,0,0,.45);padding:6px;display:none;z-index:40}
.umenu.show{display:block}
.umenu .who{padding:8px 10px 9px;border-bottom:1px solid var(--line);margin-bottom:5px;line-height:1.5}
.umenu .who b{display:block;font-size:13px}
.umenu .who span{font-size:11.5px;color:var(--dim)}
.umenu .mi{padding:8px 10px;border-radius:6px;font-size:12.5px;cursor:pointer}
.umenu .mi:hover{background:rgba(127,127,127,.14)}
.umenu .mi.danger{color:#ff9b9b}
/* 只读账号隐藏写操作 */
body.ro .needAdmin{display:none!important}
.roTag{font-size:11px;padding:2px 7px;border-radius:99px;border:1px solid rgba(214,160,50,.6);color:#d6a032}
/* 发布向导 */
.steps{display:flex;gap:6px;margin:12px 0 4px;flex-wrap:wrap}
.steps .st{font-size:11.5px;padding:5px 10px;border-radius:99px;border:1px solid var(--line);color:var(--dim);cursor:pointer;white-space:nowrap}
.steps .st.on{border-color:var(--acc);color:var(--acc);background:rgba(79,140,255,.12)}
.steps .st.done{border-color:rgba(31,157,85,.6);color:#37b26e}
.wiz{min-height:196px}
.wiz h4{margin:6px 0 2px;font-size:13px}
.wiz p.tip{font-size:12px;color:var(--dim);line-height:1.7;margin:2px 0 8px}
.wiz code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:11.5px}
tbody tr:hover{background:rgba(127,127,127,.08)}
.mini{font-size:11.5px;padding:3px 8px}
.metrics .m b{display:block;font-size:11.5px;color:var(--dim);font-weight:500;letter-spacing:.3px}
.metrics .m span{font-size:19px;font-weight:600}
.metrics .m em{font-style:normal;font-size:11.5px;color:var(--dim);margin-left:4px}
.bar{display:block;height:4px;background:var(--line);border-radius:3px;margin-top:7px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--acc);border-radius:3px;transition:width .4s}
.legend{display:flex;gap:14px;margin-top:4px;font-size:11.5px;color:var(--dim)}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:0}
.tbox{position:relative}
.tmenu{position:absolute;right:0;top:calc(100% + 6px);min-width:200px;background:var(--panel);border:1px solid var(--line);border-radius:8px;box-shadow:0 12px 30px rgba(0,0,0,.3);padding:6px;display:none;z-index:40}
.tmenu.show{display:block}
.tmenu .it{padding:7px 10px;border-radius:6px;cursor:pointer;font-size:12.5px;color:var(--fg);white-space:nowrap}
.tmenu .it:hover{background:#1c2029}
body[data-theme=light] .tmenu .it:hover{background:#eef2fa}
.tmenu .it.on{color:var(--acc);font-weight:600}
.tmenu .sep{height:1px;background:var(--line);margin:6px 4px}
.tmenu .cust{display:flex;flex-direction:column;gap:6px;padding:4px 6px 6px}
.tmenu .cust input{background:var(--code);border:1px solid var(--line);border-radius:6px;padding:4px 6px;color:var(--fg);font-size:12px;width:100%}
body[data-theme=light] .tmenu .cust input{background:#fff}
.split{display:grid;grid-template-columns:minmax(220px,320px) 1fr;gap:12px}
.list{max-height:calc(100vh / .9 - 230px);overflow:auto}
.list div{padding:5px 8px;border-radius:5px;cursor:pointer;font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.list div:hover{background:#1c2029}
.list div.on{background:#233;color:#fff}
.tag{display:inline-block;background:#243044;color:#a9c4ff;border-radius:10px;padding:1px 8px;font-size:11.5px;margin:2px 3px 2px 0}
.toast{position:fixed;right:16px;bottom:16px;background:#222836;border:1px solid var(--line);border-radius:8px;padding:9px 14px;opacity:0;transition:.25s;font-size:13px}
.toast.show{opacity:1}
.hide{display:none}
</style></head><body>
<header><h1 id="ptitle">知识库管理面板</h1>
<nav id="nav"></nav>
<div style="flex:1"></div>
<div class="tbox">
 <button class="btn" id="rangeBtn" title="选择监控时间范围">近 1 小时 ▾</button>
 <div class="tmenu" id="tmenu">
  <div class="it" data-r="3600">近 1 小时</div>
  <div class="it" data-r="21600">近 6 小时</div>
  <div class="it" data-r="86400">近 24 小时</div>
  <div class="it" data-r="604800">近 7 天</div>
  <div class="sep"></div>
  <div class="cust">
   <input type="datetime-local" id="tFrom" title="开始时间">
   <input type="datetime-local" id="tTo" title="结束时间">
   <button class="btn" id="tApply" style="padding:4px 8px">应用自定义区间</button>
  </div>
 </div>
</div>
<button class="btn icon" id="refreshBtn" title="立即刷新（当前页）">↻</button>
<select id="refreshSel" title="自动刷新间隔">
<option value="0">手动刷新</option><option value="5">5 秒</option><option value="30">30 秒</option><option value="60">1 分钟</option>
</select>
<button class="btn set" id="setBtn" title="设置入口地址、发布参数、账号等">⚙ 设置</button>
<button class="btn set needAdmin" id="ghBtn" title="发布到自己的 GitHub 仓库：仓库参数、认证、Pages、Release">🚀 推送到 GitHub</button>
<button class="btn" id="themeBtn" title="切换明暗">🌙</button>
<div class="usr">
<button class="avatar" id="avBtn" title="用户设置">A</button>
<div class="umenu" id="umenu">
 <div class="who"><b id="uName">-</b><span id="uRole">-</span></div>
 <div class="mi" id="uPwd">修改密码</div>
 <div class="mi needAdmin" id="uUsers">用户管理</div>
 <div class="mi" id="uMe">当前账号信息</div>
 <div class="mi danger" id="uOut">退出登录</div>
</div>
</div>
<span class="muted" id="clock" style="margin-left:8px"></span></header>
<main id="view"></main>
<div class="toast" id="toast"></div>
<div class="zoombg" id="zoombg"></div>
<div class="banner" id="banner"><span class="ico" id="bIco">✓</span><span class="txt" id="bMsg"></span></div>
<div class="modal" id="modal"></div>
<script>
const CFG=__CFG_JSON__;
const ME=CFG.me||{user:"admin",role:"admin"};
const IS_ADMIN=ME.role==="admin";
const TABS=[["overview","概览"],["docs","文档"],["tags","标签"],["kb","知识库"],["backup","备份"]];
let TAB="overview", CUR=null;
const $=s=>document.querySelector(s);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function toast(m){const t=$("#toast");t.textContent=m;t.classList.add("show");clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("show"),2600);}
/* 入口按钮图标：名称里已带 emoji 就用名称的，否则按地址补 */
const EMOJI_RE=/^(?:[\u2600-\u27BF\uFE0F\u{1F000}-\u{1FAFF}]|\uD83C|\uD83D|\uD83E)/u;
function linkIcon(url,label){
  if(EMOJI_RE.test(String(label||"").trim()))return "";
  if(/github\.com/i.test(url))return "🐙 ";
  if(/github\.io/i.test(url))return "🌐 ";
  return "🖥 ";
}
/* 顶部居中结果条：成功绿勾，失败红叉 */
let BT=null;
function banner(kind,msg){
  const b=$("#banner");if(!b)return;
  b.className="banner "+(kind==="ok"?"ok":"bad");
  $("#bIco").textContent=kind==="ok"?"✓":"✕";
  $("#bMsg").textContent=msg;
  void b.offsetWidth;
  requestAnimationFrame(()=>b.classList.add("show"));
  clearTimeout(BT);BT=setTimeout(()=>b.classList.remove("show"),4200);
}

/* ---------------- 外观（仅明暗，配色用默认） ---------------- */
let UI=JSON.parse(localStorage.getItem("kb_ui")||"{}");
function applyUI(){
  document.body.dataset.theme=UI.theme||"dark";
  $("#themeBtn").textContent=(UI.theme==="light")?"☀️":"🌙";
}
function saveUI(){localStorage.setItem("kb_ui",JSON.stringify(UI));applyUI();}
$("#themeBtn").onclick=()=>{UI.theme=(UI.theme==="light")?"dark":"light";saveUI();render();};
applyUI();
/* ---------------- 站点设置（存服务器，换浏览器/新部署都跟着走） ---------------- */
function applyCfg(){
  const t=CFG.title||"知识库管理面板";
  const el=$("#ptitle");if(el)el.textContent=t;
  document.title=t;
  if(UI.range==null)UI.range=CFG.range||3600;
  /* 管理员改了默认时间范围，所有人跟着切一次；之后各自的临时选择仍然保留 */
  if(CFG.range&&UI.defRange!==CFG.range){UI.range=CFG.range;UI.defRange=CFG.range;UI.rf=0;UI.rt=0;}
  if(UI.refresh==null)UI.refresh=CFG.refresh||0;
  const sel=$("#refreshSel");if(sel)sel.value=String(UI.refresh);
}
applyCfg();
/* ---------------- 刷新 + 时间范围（Grafana 风格） ---------------- */
let RT=null;
function refreshLabel(){return UI.refresh>=60?"1 分钟":(UI.refresh||0)+" 秒"}
/* 刷新只服务概览页：其他页签隐藏控件并停掉定时器 */
function syncRefresh(){
  const on=TAB==="overview";
  ["refreshBtn","refreshSel","rangeBtn"].forEach(id=>{const e=$("#"+id);if(e)e.style.display=on?"":"none"});
  if(RT){clearInterval(RT);RT=null}
  if(!on){const m=$("#tmenu");if(m)m.classList.remove("show");return}
  if(UI.refresh>0)RT=setInterval(()=>doRefresh(true),UI.refresh*1000);
}
function setRefresh(sec){
  UI.refresh=Number(sec)||0;localStorage.setItem("kb_ui",JSON.stringify(UI));
  const sel=$("#refreshSel");if(sel)sel.value=String(UI.refresh);
  syncRefresh();
}
/* 时间范围 */
const RANGES=[[3600,"近 1 小时"],[21600,"近 6 小时"],[86400,"近 24 小时"],[604800,"近 7 天"]];
const fmtT=t=>new Date(t*1000).toLocaleString("zh-CN",{month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hour12:false});
function rangeLabel(){
  if(UI.rf&&UI.rt)return fmtT(UI.rf)+" → "+fmtT(UI.rt);
  const r=RANGES.find(x=>x[0]===(UI.range||3600));
  return r?r[1]:"近 1 小时";
}
function syncRangeUI(){
  const b=$("#rangeBtn");if(b)b.textContent=rangeLabel()+" ▾";
  document.querySelectorAll("#tmenu .it").forEach(el=>{
    el.classList.toggle("on",!UI.rf&&!UI.rt&&Number(el.dataset.r)===(UI.range||3600))});
}
function histUrl(){
  const now=Math.floor(Date.now()/1000);
  let q="/api/history?max=600";
  if(UI.rf&&UI.rt)q+="&from="+UI.rf+"&to="+UI.rt;
  else q+="&from="+(now-(UI.range||3600));
  return q;
}
$("#rangeBtn").onclick=e=>{e.stopPropagation();$("#tmenu").classList.toggle("show")};
document.addEventListener("click",e=>{
  if(!e.target.closest("#tmenu")&&!e.target.closest("#rangeBtn")){const m=$("#tmenu");if(m)m.classList.remove("show")}});
$("#tmenu").onclick=e=>{
  const it=e.target.closest(".it");if(!it)return;
  UI.range=Number(it.dataset.r);UI.rf=0;UI.rt=0;saveUI();syncRangeUI();
  $("#tmenu").classList.remove("show");
  if(TAB==="overview")vOverview();
};
$("#tApply").onclick=()=>{
  const f=$("#tFrom").value,t=$("#tTo").value;
  if(!f||!t)return toast("请先选开始和结束时间");
  const fs=Math.floor(new Date(f).getTime()/1000),ts=Math.floor(new Date(t).getTime()/1000);
  if(!fs||!ts)return toast("时间格式不对");
  if(ts<=fs)return toast("结束时间要晚于开始时间");
  UI.rf=fs;UI.rt=ts;saveUI();syncRangeUI();
  $("#tmenu").classList.remove("show");
  if(TAB==="overview")vOverview();
};
syncRangeUI();
/* ---------------- 设置弹窗 ---------------- */
const RANGE_OPTS=[[3600,"近 1 小时"],[21600,"近 6 小时"],[86400,"近 24 小时"],[604800,"近 7 天"]];
const REFRESH_OPTS=[[0,"手动刷新"],[5,"5 秒"],[30,"30 秒"],[60,"1 分钟"]];
function lrowHtml(l){
  l=l||{};
  return `<div class="lrow"><input class="lbn" value="${esc(l.label||"")}" placeholder="名称" maxlength="24"><input class="lurl" value="${esc(l.url||"")}" placeholder="https://…"><button class="btn danger ldel" title="删除这个入口">✕</button></div>`;
}
/* 自定义指标：数据源 + 单位换算 + 小数位 */
const CUSTOM_SRC=[["b","文档整体占用（字节）"],["i","引用图片占用（字节）"],["x","正文占用（字节）"],
 ["d","文档篇数"],["s","在线服务数"],["u","磁盘使用率 %"],["c","CPU 使用率 %"],["m","内存使用率 %"]];
const CUSTOM_DIV=[[1,"不换算"],[1048576,"÷1 MB"],[1073741824,"÷1 GB"]];
function crowHtml(c){
  c=c||{};const key=c.key||"b";
  return `<div class="crow">
   <input class="clb" value="${esc(c.label||"")}" placeholder="指标名称" maxlength="16">
   <select class="ckey">${CUSTOM_SRC.map(([v,n])=>`<option value="${v}"${v===key?" selected":""}>${n}</option>`).join("")}</select>
   <input class="cunit" value="${esc(c.unit||"")}" placeholder="单位" maxlength="8">
   <select class="cdiv">${CUSTOM_DIV.map(([v,n])=>`<option value="${v}"${v===Number(c.div||1)?" selected":""}>${n}</option>`).join("")}</select>
   <input class="cdec" type="number" min="0" max="3" value="${c.dec==null?1:c.dec}">
   <button class="btn danger cdel" title="删除这个指标">✕</button></div>`;
}
function openSettings(cfg){
  cfg=cfg||CFG;
  const m=$("#modal");
  m.innerHTML=`<div class="mbox">
   <div class="spread"><h3 style="margin:0">设置</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="form">
    <label>面板标题<input id="sTitle" value="${esc(cfg.title||"")}" maxlength="40"></label>
    <label>线上站点根地址（「线上预览」跳转用，需以 / 结尾）<input id="sBase" value="${esc(cfg.site_base||"")}" placeholder="https://xxx.github.io/"></label>
    <div class="row" style="margin-top:4px"><b style="font-size:12.5px">入口按钮</b><span class="muted">显示在概览页顶部，最多 6 个</span></div>
    <div id="sLinks">${(cfg.links||[]).map(lrowHtml).join("")}</div>
    <div class="row"><button class="btn" id="sAdd">＋ 添加入口</button></div>
    <div class="grid2">
     <label>默认时间范围<select id="sRange">${RANGE_OPTS.map(([v,n])=>`<option value="${v}"${v===cfg.range?" selected":""}>${n}</option>`).join("")}</select></label>
     <label>默认自动刷新<select id="sRefresh">${REFRESH_OPTS.map(([v,n])=>`<option value="${v}"${v===cfg.refresh?" selected":""}>${n}</option>`).join("")}</select></label>
    </div>
    ${(()=>{const g=cfg.github||{};return `
    <div class="row" style="margin-top:10px;padding-top:10px;border-top:1px solid var(--line)">
     <b style="font-size:12.5px">GitHub 发布</b><span class="muted">推送到自己的仓库，换仓库只改这里</span>
     <button class="btn mini" id="sGhWiz" type="button">打开发布向导 →</button>
     <a class="muted" href="${MURL("github","step1")}" target="_blank" rel="noopener" style="font-size:12px">手册</a></div>
    <div class="grid2">
     <label>仓库 owner/repo<input id="sGr" value="${esc(g.owner_repo||"")}" placeholder="用户名/仓库名"></label>
     <label>发布分支<input id="sGb" value="${esc(g.branch||"gh-pages")}" placeholder="gh-pages"></label>
    </div>
    <div class="grid2">
     <label>认证方式<select id="sGa"><option value="ssh"${g.auth!=="token"?" selected":""}>SSH 私钥</option><option value="token"${g.auth==="token"?" selected":""}>Personal Access Token</option></select></label>
     <label>Pages 访问地址<input id="sGp" value="${esc(g.pages_url||"")}" placeholder="https://用户名.github.io/"></label>
    </div>
    <label>SSH 私钥路径<input id="sGk" value="${esc(g.ssh_key||"")}" placeholder="/var/lib/mkdocs/.ssh/github_deploy2"></label>
    <label>GitHub Token（只写不读，留空表示不修改）<input id="sGt" type="password" placeholder="已配置则这里显示为空"></label>`})()}
    <div class="row" style="margin-top:10px;padding-top:10px;border-top:1px solid var(--line)">
     <b style="font-size:12.5px">自定义指标</b><span class="muted">画在概览的「自定义指标」卡里</span></div>
    <div class="fh">「单位」只是显示文字；<b>÷1 MB</b> 把字节换算成 MB 再画；小数位同时作用于纵轴刻度与悬停读数。</div>
    <div id="sCus">${((cfg.custom)||[]).map(crowHtml).join("")}</div>
    <div class="row"><button class="btn" id="sCusAdd" type="button">＋ 添加指标</button><span class="muted">最多 4 条</span></div>
    <div class="hint">保存后写入服务器 settings.json；Token 单独存 <code>backup/admin/gh_token</code>（600 权限），页面上永远不会回显。</div>
   </div>
   <div class="row" style="margin-top:14px;justify-content:flex-end">
    <button class="btn" id="sReset">恢复默认</button><button class="btn pri" id="sSave">保存设置</button></div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  const wiz=$("#sGhWiz");if(wiz)wiz.onclick=()=>openGh();
  $("#sAdd").onclick=()=>{const box=$("#sLinks");if(box.children.length>=6)return toast("最多 6 个入口");box.insertAdjacentHTML("beforeend",lrowHtml({}));};
  $("#sLinks").onclick=e=>{if(e.target.classList.contains("ldel")){if($("#sLinks").children.length<=1)return toast("至少保留一个入口");e.target.closest(".lrow").remove();}};
  const cusAdd=$("#sCusAdd");
  if(cusAdd)cusAdd.onclick=()=>{const box=$("#sCus");if(box.children.length>=4)return toast("最多 4 条自定义指标");box.insertAdjacentHTML("beforeend",crowHtml({}));};
  const cusBox=$("#sCus");
  if(cusBox)cusBox.onclick=e=>{if(e.target.classList.contains("cdel"))e.target.closest(".crow").remove();};
  $("#sReset").onclick=async()=>{try{const d=await api("/api/settings?default=1");openSettings(d);toast("已填入默认值，确认后点保存")}catch(e){toast(e.message)}};
  $("#sSave").onclick=async()=>{
    const links=[...$("#sLinks").querySelectorAll(".lrow")].map(r=>({
      label:r.querySelector(".lbn").value.trim(),url:r.querySelector(".lurl").value.trim()})).filter(l=>l.url);
    const custom=[...$("#sCus").querySelectorAll(".crow")].map(r=>({
      label:r.querySelector(".clb").value.trim(),
      key:r.querySelector(".ckey").value,
      unit:r.querySelector(".cunit").value.trim(),
      div:Number(r.querySelector(".cdiv").value)||1,
      dec:Math.max(0,Math.min(3,Number(r.querySelector(".cdec").value)||0))})).filter(c=>c.label);
    try{
      const r=await api("/api/settings",{method:"POST",body:JSON.stringify({
        title:$("#sTitle").value,site_base:$("#sBase").value,links,custom,
        range:Number($("#sRange").value),refresh:Number($("#sRefresh").value)})});
      CFG=r.settings;UI.range=CFG.range;UI.refresh=CFG.refresh;
      /* GitHub 段单独走 /api/gh/config（token 要写文件、校验更严） */
      const ghBody={owner_repo:$("#sGr").value,branch:$("#sGb").value,auth:$("#sGa").value,
        pages_url:$("#sGp").value,ssh_key:$("#sGk").value};
      const tk=$("#sGt").value.trim();if(tk)ghBody.token=tk;
      try{const g=await api("/api/gh/config",{method:"POST",body:JSON.stringify(ghBody)});
        CFG.github=g.config;}catch(e){banner("bad","GitHub 参数没保存："+e.message);return}
      saveUI();applyCfg();syncRangeUI();syncRefresh();
      closeSettings();banner("ok","设置已保存并生效");
      if(TAB==="overview")vOverview();else render();
    }catch(e){banner("bad","保存失败："+e.message)}
  };
}
function closeSettings(){const m=$("#modal");m.classList.remove("show");m.innerHTML="";}
$("#setBtn").onclick=()=>openSettings();
$("#modal").addEventListener("click",e=>{if(e.target.id==="modal")closeSettings()});
/* ---------------- 账号：头像 / 改密码 / 用户管理 ---------------- */
document.body.classList.toggle("ro",!IS_ADMIN);
(function initMe(){
  const av=$("#avBtn");
  av.textContent=(ME.user||"?").slice(0,1).toUpperCase();
  av.title=ME.user+"（"+(IS_ADMIN?"管理员":"只读账号")+"）";
  $("#uName").textContent=ME.user;
  $("#uRole").textContent=IS_ADMIN?"管理员 · 可读写":"只读账号 · 仅查看";
  av.onclick=e=>{e.stopPropagation();$("#umenu").classList.toggle("show")};
  document.addEventListener("click",e=>{
    if(!e.target.closest("#umenu")&&!e.target.closest("#avBtn"))$("#umenu").classList.remove("show")});
  $("#uMe").onclick=()=>{$("#umenu").classList.remove("show");
    banner("ok",`当前账号 ${ME.user} · ${IS_ADMIN?"管理员":"只读"} · 认证方式 HTTP Basic`);};
  $("#uOut").onclick=()=>{$("#umenu").classList.remove("show");location.href="/logout"};
  $("#uPwd").onclick=()=>{$("#umenu").classList.remove("show");openPwd()};
  $("#uUsers").onclick=()=>{$("#umenu").classList.remove("show");openUsers()};
})();
function openPwd(){
  const m=$("#modal");
  m.innerHTML=`<div class="mbox" style="width:min(430px,96vw)">
   <div class="spread"><h3 style="margin:0">修改密码 · ${esc(ME.user)}</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="form">
    <label>原密码<input type="password" id="po" autocomplete="current-password"></label>
    <label>新密码（至少 6 位）<input type="password" id="pn" autocomplete="new-password"></label>
    <label>再输一次<input type="password" id="pn2" autocomplete="new-password"></label>
    <div class="hint">改完立即生效。浏览器缓存的旧密码不会自动更新，重新打开页面并输入新密码即可。<a href="${MURL("users","pwd")}" target="_blank" rel="noopener">看说明 ↗</a></div>
   </div>
   <div class="row" style="margin-top:12px;justify-content:flex-end">
    <button class="btn" id="pc">取消</button><button class="btn pri" id="ps">确认修改</button></div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=$("#pc").onclick=closeSettings;
  $("#ps").onclick=async()=>{
    const o=$("#po").value,n=$("#pn").value,n2=$("#pn2").value;
    if(!o||!n)return toast("原密码和新密码都要填");
    if(n!==n2)return toast("两次输入的新密码不一致");
    if(n.length<6)return toast("新密码至少 6 位");
    try{const r=await api("/api/me/password",{method:"POST",body:JSON.stringify({old:o,new:n})});
      closeSettings();banner("ok",r.msg||"密码已更新");
    }catch(e){banner("bad","修改失败："+e.message)}
  };
}
function roleTag(r){return r==="admin"?'<span class="roTag" style="border-color:rgba(79,140,255,.6);color:var(--acc)">管理员</span>':'<span class="roTag">只读</span>'}
function userRows(list){
  return list.map(u=>`<tr>
   <td><b>${esc(u.user)}</b>${u.user===ME.user?' <span class="muted">（我）</span>':""}</td>
   <td>${roleTag(u.role)}</td>
   <td>${u.disabled?'<span style="color:#ff9b9b">已禁止登录</span>':'<span style="color:#37b26e">正常</span>'}</td>
   <td class="muted">${esc(u.created||"-")}</td>
   <td style="text-align:right;white-space:nowrap">
    <button class="btn mini ureset" data-u="${esc(u.user)}">重置密码</button>
    <button class="btn mini utog" data-u="${esc(u.user)}" ${u.user===ME.user?"disabled":""}>${u.disabled?"允许登录":"禁止登录"}</button>
    <button class="btn danger mini udel" data-u="${esc(u.user)}" ${u.user===ME.user?"disabled":""}>删除</button>
   </td></tr>`).join("");
}
async function openUsers(){
  const m=$("#modal");
  m.innerHTML=`<div class="mbox" style="width:min(760px,96vw)">
   <div class="spread"><h3 style="margin:0">用户管理</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="hint" style="margin-top:10px">只读账号能看概览、文档、标签、知识库和备份列表，但不能改任何东西。删除用户不影响已登录的浏览器会话缓存，必要时让对方刷新。<a href="${MURL("users","users")}" target="_blank" rel="noopener">权限说明 ↗</a></div>
   <div id="uList" style="margin-top:10px" class="muted">加载中…</div>
   <div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--line)">
    <b style="font-size:12.5px">添加用户</b>
    <div class="form" style="margin-top:8px">
     <div class="grid2">
      <label>用户名<input id="nu" placeholder="字母数字_-. 2-24 位"></label>
      <label>初始密码<input id="np" type="password" placeholder="至少 6 位"></label>
     </div>
     <label>角色<select id="nr"><option value="viewer">只读（仅查看）</option><option value="admin">管理员（可读写）</option></select></label>
    </div>
    <div class="row" style="margin-top:10px;justify-content:flex-end"><button class="btn pri" id="nuAdd">添加用户</button></div>
   </div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  const load=async()=>{
    try{const list=await api("/api/users");
      $("#uList").innerHTML=`<table style="width:100%;border-collapse:collapse;font-size:12.5px">
       <thead><tr class="muted" style="text-align:left"><th style="padding:6px 4px">用户</th><th>角色</th><th>状态</th><th>创建时间</th><th></th></tr></thead>
       <tbody>${userRows(list)}</tbody></table>`;
    }catch(e){$("#uList").innerHTML='<span style="color:#ff9b9b">'+esc(e.message)+'</span>'}
  };
  load();
  $("#nuAdd").onclick=async()=>{
    try{await api("/api/users/add",{method:"POST",body:JSON.stringify({
        user:$("#nu").value.trim(),pwd:$("#np").value,role:$("#nr").value})});
      $("#nu").value="";$("#np").value="";banner("ok","用户已添加");load();
    }catch(e){banner("bad","添加失败："+e.message)}
  };
  $("#uList").onclick=async e=>{
    const b=e.target.closest("button");if(!b)return;
    const u=b.dataset.u;
    try{
      if(b.classList.contains("utog")){const r=await api("/api/users/toggle",{method:"POST",body:JSON.stringify({user:u})});
        banner("ok",u+(r.disabled?" 已禁止登录":" 已恢复登录"));load();}
      else if(b.classList.contains("udel")){
        if(!confirm(`确认删除用户 ${u}？此操作不可恢复。`))return;
        await api("/api/users/delete",{method:"POST",body:JSON.stringify({user:u})});
        banner("ok",u+" 已删除");load();}
      else if(b.classList.contains("ureset")){
        const pw=prompt(`给 ${u} 设置新密码（至少 6 位）`);
        if(!pw)return;
        await api("/api/users/reset",{method:"POST",body:JSON.stringify({user:u,pwd:pw})});
        banner("ok",u+" 密码已重置");}
    }catch(err){banner("bad",err.message)}
  };
}
/* ---------------- 历史推送日志 ---------------- */
function plRows(rows,filter){
  const list=rows.filter(r=>filter==="all"||(filter==="ok"&&r.ok)||(filter==="bad"&&r.bad));
  if(!list.length)return '<div class="muted" style="padding:14px">这个时间范围内没有符合条件的记录</div>';
  return list.map(r=>`<div class="plrow">
   <div class="spread"><b>${esc(r.time)}</b>
    <span class="roTag" style="${r.ok?"border-color:rgba(31,157,85,.6);color:#37b26e":(r.bad?"border-color:rgba(214,69,69,.6);color:#ff9b9b":"")}">${r.ok?"成功":(r.bad?"失败":"跳过/无改动")}</span></div>
   <pre class="plog">${esc(r.text)}</pre></div>`).join("");
}
function openPushLog(){
  const m=$("#modal");
  m.innerHTML=`<div class="mbox" style="width:min(880px,96vw)">
   <div class="spread"><h3 style="margin:0">历史推送日志</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="hint" style="margin-top:10px">来自 <code>journalctl -u mkdocs-autopush -u mkdocs-autopush-hourly</code>，每次发布聚合成一条：起止时间、是否推送、失败原因。最近的十几条同时显示在概览页底部。</div>
   <div class="row" style="margin-top:10px">
    <select id="plDays"><option value="1">近 1 天</option><option value="7" selected>近 7 天</option><option value="30">近 30 天</option></select>
    <select id="plF"><option value="all">全部</option><option value="ok">只看成功</option><option value="bad">只看失败</option></select>
    <button class="btn" id="plRe">刷新</button><span class="muted" id="plCnt"></span>
   </div>
   <div id="plList" style="margin-top:10px;max-height:56vh;overflow:auto">加载中…</div></div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  let rows=[];
  const paint=()=>{$("#plList").innerHTML=plRows(rows,$("#plF").value);
    $("#plCnt").textContent=`共 ${rows.length} 条`};
  const load=async()=>{
    $("#plList").innerHTML='<div class="muted" style="padding:14px">读日志中…</div>';
    try{const d=await api("/api/pushlog?days="+$("#plDays").value);rows=d.entries||[];paint()}
    catch(e){$("#plList").innerHTML='<div style="color:#ff9b9b;padding:14px">'+esc(e.message)+'</div>'}
  };
  $("#plDays").onchange=load;$("#plF").onchange=paint;$("#plRe").onclick=load;
  load();
}
/* ---------------- 推送到 GitHub：分步向导 ---------------- */
let GH=null,GHSTEP=1,GHRES=null;
async function openGh(){
  try{GH=await api("/api/gh")}catch(e){return banner("bad","读取发布配置失败："+e.message)}
  GHSTEP=1;GHRES=null;drawGh();
}
function ghSteps(){
  const names=["1 仓库","2 认证","3 Pages","4 Release"];
  return `<div class="steps">${names.map((n,i)=>`<div class="st ${i+1===GHSTEP?"on":""} ${i+1<GHSTEP?"done":""}" data-s="${i+1}">${n}</div>`).join("")}</div>`;
}
function drawGh(){
  const g=(GH&&GH.config)||{},m=$("#modal");
  let body="";
  if(GHSTEP===1)body=`
   <h4>仓库与分支</h4>
   <p class="tip">换成自己的仓库时只改这里：仓库写成 <code>用户名/仓库名</code>，发布分支默认 <code>gh-pages</code>（mike 把站点推到这个分支）。</p>
   <div class="form">
    <div class="grid2">
     <label>仓库 owner/repo<input id="gR" value="${esc(g.owner_repo||"")}" placeholder="rainayom/RainAYOM.github.io"></label>
     <label>发布分支<input id="gB" value="${esc(g.branch||"gh-pages")}"></label>
    </div>
    <div class="fh">仓库填 <code>用户名/仓库名</code>，不带 <code>https://github.com/</code>；分支是 mike 的部署分支，通常 <code>gh-pages</code>。<a href="${MURL("github","step1")}" target="_blank" rel="noopener">看不懂？看第 1 步图解 ↗</a></div>
    <label>Git 远端地址（SSH 方式用）<input id="gRem" value="${esc(g.remote||"")}" placeholder="git@github.com:用户名/仓库.git"></label>
    <div class="fh">以 <code>.git</code> 结尾；SSH 填 <code>git@github.com:用户名/仓库.git</code>，HTTPS 填完整地址即可。</div>
    <label>Pages 访问地址<input id="gP" value="${esc(g.pages_url||"")}" placeholder="https://用户名.github.io/"></label>
    <div class="fh">仓库名是 <code>用户名.github.io</code> 时就是站点根；普通仓库要带 <code>/仓库名/</code>。<a href="${MURL("github","step3")}" target="_blank" rel="noopener">Pages 怎么配 ↗</a></div>
   </div>`;
  else if(GHSTEP===2)body=`
   <h4>认证：让服务器能推得动</h4>
   <p class="tip">两种方式二选一。SSH 私钥最稳（仓库已配好 deploy key）；Token 适合换机器或不想管密钥，需要 <code>repo</code> 权限，配好后同样能调 API 建 Release。</p>
   <div class="form">
    <label>认证方式<select id="gA"><option value="ssh"${g.auth!=="token"?" selected":""}>SSH 私钥（推荐）</option><option value="token"${g.auth==="token"?" selected":""}>Personal Access Token</option></select></label>
    <div class="fh">SSH：公钥贴到仓库 <code>Settings → Deploy keys</code> 并勾 <b>Allow write access</b>；Token：classic token 勾 <code>repo</code>。<a href="${MURL("github","step2")}" target="_blank" rel="noopener">两种方式的操作步骤 ↗</a></div>
    <label>SSH 私钥路径<input id="gK" value="${esc(g.ssh_key||"")}" placeholder="/var/lib/mkdocs/.ssh/github_deploy2"></label>
    <div class="fh">服务器上的绝对路径，权限必须 <code>600</code>、属主 <code>mkdocs</code>，否则 ssh 直接拒绝。</div>
    <label>GitHub Token（只写不读，留空表示不修改）<input id="gT" type="password" placeholder="${GH&&GH.token_set?"已保存，需要换才填":"未配置"}"></label>
    <div class="fh">只有换 token 时才填；保存后写入 <code>backup/admin/gh_token</code>（600），页面永远不回显。</div>
    <div class="hint">服务器上私钥权限必须 600、属主 mkdocs；deploy key 要勾选允许写入（Allow write access）。</div>
   </div>`;
  else if(GHSTEP===3)body=`
   <h4>GitHub Pages</h4>
   <p class="tip">站点地址：<code>${esc(g.pages_url||"-")}</code>，发布分支 <code>${esc(g.branch||"gh-pages")}</code>。点下面的按钮会调 GitHub API 把 Pages 源指到这个分支；已经开过会提示无需重复。</p>
   <div class="form">
    <div class="hint">如果仓库是 <code>用户名.github.io</code>，Pages 根路径即站点根；普通仓库会挂在 <code>/仓库名/</code> 下，记得把上面的访问地址一起改。</div>
    <div class="fh">按钮走 GitHub API，需要第 2 步的 Token；不想给 token 就点右边链接去网页手动开。<a href="${MURL("github","step3")}" target="_blank" rel="noopener">Pages 配置说明 ↗</a></div>
   </div>
   <div class="row" style="margin-top:10px"><button class="btn" id="gPg">检查并启用 Pages</button>
    <a class="btn" href="https://github.com/${esc(g.owner_repo||"")}/settings/pages" target="_blank" rel="noopener">打开仓库 Pages 设置 ↗</a></div>`;
  else body=`
   <h4>创建 Release</h4>
   <p class="tip">发布前先把版本号写进 <code>mkdocs.yml</code>，再在这里打 tag。可勾选服务器上的打包产物一并上传（离线安装包）。</p>
   <div class="form">
    <div class="grid2">
     <label>版本号<input id="gTag" value="${esc(GH&&GH.last_tag&&GH.last_tag[0]==="v"?GH.last_tag:"v1.4.0")}" placeholder="v1.4.0"></label>
     <label>标题<input id="gName" placeholder="留空则与版本号一致"></label>
    </div>
    <div class="fh">版本号形如 <code>v1.4.0</code>，可带 <code>-rc.1</code> 后缀；当前仓库最新 tag：<code>${esc((GH&&GH.last_tag)||"无")}</code>。<a href="${MURL("github","step4")}" target="_blank" rel="noopener">Release 说明 ↗</a></div>
    <label>更新说明<textarea id="gBody" rows="6" style="background:var(--code);border:1px solid var(--line);border-radius:6px;padding:8px;color:var(--fg);font-size:12.5px;font-family:inherit" placeholder="## 变更&#10;- 管理面板新增发布向导"></textarea></label>
    <label style="flex-direction:row;align-items:center;gap:8px"><input type="checkbox" id="gPre" style="width:auto"> 标记为预发布（prerelease）</label>
    ${(GH&&GH.assets&&GH.assets.length)?`<label>随版本上传的离线包（packaging/out/）
      <div style="display:flex;flex-direction:column;gap:5px;margin-top:2px">
      ${GH.assets.map(a=>`<label style="flex-direction:row;align-items:center;gap:7px;font-size:12px;color:var(--fg)"><input type="checkbox" class="gAsset" value="${esc(a)}" checked style="width:auto">${esc(a)}</label>`).join("")}
      </div></label>`:`<div class="muted">服务器上暂无打包产物（packaging/out/*.tar.gz），只建 Release 不上传附件。</div>`}
    <div class="hint">创建后到 Releases 页面即可看到；附件文件名保持 <code>.tar.gz</code> 结尾。</div>
   </div>
   ${GHRES?`<div class="hint" style="margin-top:10px;${GHRES.ok?"":"border-left-color:#d64545"}">${esc(GHRES.msg||"")}${GHRES.html_url?` · <a href="${esc(GHRES.html_url)}" target="_blank" rel="noopener">查看 Release ↗</a>`:""}${(GHRES.assets||[]).map(a=>`<div>${esc(a)}</div>`).join("")}</div>`:""}`;
  m.innerHTML=`<div class="mbox" style="width:min(700px,96vw)">
   <div class="spread"><h3 style="margin:0">🚀 推送到 GitHub</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   ${ghSteps()}
   <div class="wiz">${body}</div>
   <div class="row" style="margin-top:14px;justify-content:space-between">
    <div class="row">
     <button class="btn" id="gPrev" ${GHSTEP===1?"disabled":""}>← 上一步</button>
     <button class="btn" id="gNext" ${GHSTEP===4?"disabled":""}>下一步 →</button>
    </div>
    <div class="row">
     <button class="btn" id="gTest">测试连接</button>
     <button class="btn pri" id="gSave">${GHSTEP===4?"创建 Release":(GHSTEP===3?"保存":"保存本步")}</button>
    </div>
   </div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  document.querySelectorAll(".steps .st").forEach(el=>el.onclick=()=>{GHSTEP=Number(el.dataset.s);drawGh()});
  $("#gPrev").onclick=()=>{if(GHSTEP>1){GHSTEP--;drawGh()}};
  $("#gNext").onclick=()=>{if(GHSTEP<4){GHSTEP++;drawGh()}};
  $("#gTest").onclick=async()=>{
    const b=$("#gTest");b.disabled=true;b.innerHTML='<span class="spin"></span>';
    try{const r=await api("/api/gh/test",{method:"POST",body:"{}"});
      banner(r.ok?"ok":"bad",r.msg);
    }catch(e){banner("bad","测试失败："+e.message)}
    b.disabled=false;b.textContent="测试连接";
  };
  const pg=$("#gPg");
  if(pg)pg.onclick=async()=>{
    pg.disabled=true;
    try{const r=await api("/api/gh/pages",{method:"POST",body:"{}"});banner(r.ok?"ok":"bad",r.msg)}
    catch(e){banner("bad",e.message)}
    pg.disabled=false;
  };
  $("#gSave").onclick=async()=>{
    try{
      if(GHSTEP===1){
        const r=await api("/api/gh/config",{method:"POST",body:JSON.stringify({
          owner_repo:$("#gR").value,branch:$("#gB").value,remote:$("#gRem").value,
          pages_url:$("#gP").value,ssh_key:g.ssh_key||"",auth:g.auth||"ssh"})});
        GH.config=r.config;CFG.github=r.config;banner("ok","仓库参数已保存");GHSTEP=2;drawGh();return;
      }
      if(GHSTEP===2){
        const body={owner_repo:g.owner_repo,branch:g.branch,remote:g.remote,pages_url:g.pages_url,
          auth:$("#gA").value,ssh_key:$("#gK").value};
        const t=$("#gT").value.trim();if(t)body.token=t;
        const r=await api("/api/gh/config",{method:"POST",body:JSON.stringify(body)});
        GH.config=r.config;GH.token_set=r.token_set;CFG.github=r.config;banner("ok","认证参数已保存");GHSTEP=3;drawGh();return;
      }
      if(GHSTEP===3){banner("ok","Pages 参数已就绪，可以进入第 4 步创建 Release");GHSTEP=4;drawGh();return;}
      const r=await api("/api/gh/release",{method:"POST",body:JSON.stringify({
        tag:$("#gTag").value.trim(),name:$("#gName").value.trim(),body:$("#gBody").value,
        prerelease:$("#gPre").checked,
        assets:[...document.querySelectorAll(".gAsset:checked")].map(x=>x.value)})});
      GHRES=r;banner(r.ok?"ok":"bad",r.msg||"已提交");drawGh();
      if(r.ok&&TAB==="overview")vOverview();
    }catch(e){banner("bad","操作失败："+e.message)}
  };
}
$("#ghBtn").onclick=()=>openGh();
function editDirty(){const ed=$("#ed");return TAB==="docs"&&ed&&!ed.disabled&&ed.value!==(window._saved||"")}
async function doRefresh(auto){
  if(TAB!=="overview"||window._pushing)return;
  const b=$("#refreshBtn");if(b)b.classList.add("sp");
  window.SILENT=auto;
  try{ await vOverview(); }
  catch(e){if(!auto)toast(e.message)}
  finally{
    window.SILENT=false;
    setTimeout(()=>{const x=$("#refreshBtn");if(x)x.classList.remove("sp")},420);
    syncRefresh();
  }
}
$("#refreshBtn").onclick=()=>doRefresh(false);
$("#refreshSel").onchange=e=>setRefresh(e.target.value);
$("#refreshSel").value=String(UI.refresh||0);
setRefresh(UI.refresh||0);
/* 二次确认：两次都点确定才执行 */
function confirm2(a,b){return confirm(a)&&confirm(b||a)}

/* ---------------- 文档路径 -> 线上 URL ---------------- */
function siteUrl(p){
  let s=p.replace(/\.md$/,"");
  if(s.endsWith("/index"))s=s.slice(0,-6); else if(s==="index")s="";
  const parts=s.split("/").filter(Boolean).map(encodeURIComponent).join("/");
  const base=CFG.site_base||"https://rainayom.github.io/";
  return base+"latest/"+(parts?parts+"/":"");
}
async function api(p,opt){const r=await fetch(p,{headers:{"Content-Type":"application/json"},...opt});
 if(!r.ok){let e={};try{e=await r.json()}catch{};throw new Error(e.error||r.status+" "+r.statusText)}
 return r.headers.get("content-type").includes("json")?r.json():r.text();}
function nav(){$("#nav").innerHTML=TABS.map(([k,t])=>`<button data-k="${k}" class="${k===TAB?"on":""}">${t}</button>`).join("");
 $("#nav").onclick=e=>{const k=e.target.dataset.k;if(k&&k!==TAB){TAB=k;nav();render();}};}
function render(){nav();syncRefresh();({overview:vOverview,docs:vDocs,tags:vTags,kb:vKb,backup:vBackup})[TAB]();}
setInterval(()=>{$("#clock").textContent=new Date().toLocaleString("zh-CN",{hour12:false})},1000);

/* ---------------- 概览（唯一带刷新/自动刷新的页面） ---------------- */
function fmtB(b){b=Number(b)||0;return b>=1048576?(b/1048576).toFixed(1)+" MB":b>=1024?(b/1024).toFixed(0)+" KB":b+" B"}
/* 服务单元 → 中文标识（面板里不再直接暴露 unit 名） */
const SVC_CN={
 "mkdocs-serve.service":"文档站点",
 "mkdocs-versions.service":"版本服务",
 "mkdocs-editor.service":"网页编辑器",
 "mkdocs-autopush.timer":"自动发布（5 分钟）",
 "mkdocs-autopush-hourly.timer":"全量发布（每小时）",
 "smb.service":"文件共享 SMB",
 "nginx.service":"Nginx 网关"};
const svcName=n=>SVC_CN[n]||n.replace(/\.(service|timer)$/,"");
/* 手册链接：面板里凡是需要解释的地方都指到线上指南对应小节 */
function MURL(page,anchor){
  const base=(CFG.site_base||"https://rainayom.github.io/").replace(/\/?$/,"/");
  return base+"latest/admin-guide/"+page+(anchor?"#"+anchor:"");
}
function drawChart(host,series,opt){
 if(!host)return;opt=opt||{};
 const acc=getComputedStyle(document.body).getPropertyValue("--acc").trim()||"#4f8cff";
 series=(series||[]).filter(s=>s&&s.pts&&s.pts.length);
 const pts=series.flatMap(s=>s.pts||[]);
 if(pts.length<2){host.innerHTML='<div class="muted" style="padding:34px 0;text-align:center">采样中：每 1 分钟 1 点，满 2 点后出曲线</div>';return}
 const W=Math.max(240,host.clientWidth||520),H=opt.h||150,P={l:46,r:14,t:14,b:20};
 const iw=Math.max(40,W-P.l-P.r),ih=H-P.t-P.b;
 const vals=pts.map(p=>p.v);let min=Math.min(...vals),max=Math.max(...vals);
 if(opt.zero)min=0;
 if(max<=min)max=min+Math.max(1,Math.abs(min)*0.1);
 const ts=pts.map(p=>p.t),t0=Math.min(...ts),t1=Math.max(...ts);
 const X=t=>P.l+(t-t0)/((t1-t0)||1)*iw,Y=v=>P.t+ih-(v-min)/(max-min)*ih;
 const hhmm=t=>new Date(t*1000).toLocaleTimeString("zh-CN",{hour:"2-digit",minute:"2-digit",hour12:false});
 const spanH=(t1-t0)/3600;
 const tickTxt=t=>spanH>6
   ?`${String(new Date(t*1000).getMonth()+1).padStart(2,"0")}-${String(new Date(t*1000).getDate()).padStart(2,"0")} ${hhmm(t)}`
   :hhmm(t);
 const fullTime=t=>new Date(t*1000).toLocaleString("zh-CN",{month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit",hour12:false});
 let s=`<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
 for(let i=0;i<=3;i++){const y=P.t+ih*i/3,v=max-(max-min)*i/3;
  s+=`<line x1="${P.l}" y1="${y.toFixed(1)}" x2="${W-P.r}" y2="${y.toFixed(1)}" stroke="currentColor" stroke-opacity=".10"/>`;
  s+=`<text x="${P.l-8}" y="${(y+3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="currentColor" fill-opacity=".5">${opt.fmt?opt.fmt(v):v.toFixed(0)}</text>`}
 [[t0,0,"start"],[(t0+t1)/2,.5,"middle"],[t1,1,"end"]].forEach(([t,f,an])=>{
  s+=`<text x="${(P.l+f*iw).toFixed(1)}" y="${H-4}" text-anchor="${an}" font-size="10" fill="currentColor" fill-opacity=".5">${tickTxt(t)}</text>`});
 series.forEach(se=>{
  const col=se.color||acc;
  const d=se.pts.map((p,i)=>(i?"L":"M")+X(p.t).toFixed(1)+" "+Y(p.v).toFixed(1)).join(" ");
  s+=`<path d="${d} L${X(se.pts[se.pts.length-1].t).toFixed(1)} ${P.t+ih} L${X(se.pts[0].t).toFixed(1)} ${P.t+ih} Z" fill="${col}" fill-opacity=".10"/>`;
  s+=`<path d="${d}" fill="none" stroke="${col}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>`;
  const last=se.pts[se.pts.length-1];
  s+=`<circle cx="${X(last.t).toFixed(1)}" cy="${Y(last.v).toFixed(1)}" r="3" fill="${col}"/>`});
 s+=`<g class="hxg" style="display:none"><line class="hxl" y1="${P.t}" y2="${P.t+ih}" stroke="currentColor" stroke-opacity=".35" stroke-dasharray="3 3"/>`;
 series.forEach(se=>{s+=`<circle class="hxc" r="3.4" fill="${se.color||acc}" stroke="#fff" stroke-width="1" stroke-opacity=".8"/>`});
 s+=`</g><rect class="hxr" x="${P.l}" y="${P.t}" width="${iw}" height="${ih}" fill="transparent" style="cursor:crosshair"/>`;
 s+="</svg>";
 if(series.length>1){
  s+='<div class="legend">'+series.map(se=>`<span><i style="background:${se.color||acc}"></i>${esc(se.name||"")}</span>`).join("")+"</div>";
 }
 host.innerHTML=s;
 host._series=series;host._opt=opt;   /* 放大/缩小时按这份数据重画 */
 if(host._h0==null)host._h0=opt.h||150;
 /* 悬停读数：竖线 + 每条曲线最近点 + 浮层（时间与具体数值） */
 const svg=host.querySelector("svg"),g=host.querySelector(".hxg"),rect=host.querySelector(".hxr");
 if(!svg||!g||!rect)return;
 const tip=document.createElement("div");tip.className="ctip";host.appendChild(tip);
 const fmtOf=se=>se.fmt||opt.fmt||(v=>String(Math.round(v*100)/100));
 const svgNS="http://www.w3.org/2000/svg";
 const line=g.querySelector(".hxl"),dots=[...g.querySelectorAll(".hxc")];
 const scaleX=()=>{const r=svg.getBoundingClientRect();return r.width?W/r.width:1};
 const move=e=>{
  const box=svg.getBoundingClientRect(),k=box.width?W/box.width:1;
  let px=(e.clientX-box.left)*k;
  if(px<P.l||px>P.l+iw){g.style.display="none";tip.style.display="none";return}
  const t=t0+(px-P.l)/iw*((t1-t0)||1);
  let rows=[],anchorT=t,anchorX=px;
  series.forEach((se,i)=>{
   let best=null,bd=Infinity;
   for(const p of se.pts){const d=Math.abs(p.t-t);if(d<bd){bd=d;best=p}}
   if(!best)return;
   if(i===0){anchorT=best.t;anchorX=X(best.t)}
   const dot=dots[i];
   if(dot){dot.setAttribute("cx",X(best.t).toFixed(1));dot.setAttribute("cy",Y(best.v).toFixed(1))}
   rows.push(`<div><i style="background:${se.color||acc}"></i>${esc(se.name||"")} <b style="display:inline;color:var(--fg);font-size:11.5px">${fmtOf(se)(best.v)}</b></div>`);
  });
  line.setAttribute("x1",anchorX.toFixed(1));line.setAttribute("x2",anchorX.toFixed(1));
  g.style.display="";
  tip.innerHTML=`<b>${fullTime(anchorT)}</b>${rows.join("")}`;
  tip.style.display="block";
  const hostW=host.clientWidth||W;
  const left=(anchorX/k)+12;
  tip.style.left=Math.min(left,hostW-tip.offsetWidth-4)+"px";
  tip.style.top="6px";
 };
 rect.addEventListener("mousemove",move);
 rect.addEventListener("mouseleave",()=>{g.style.display="none";tip.style.display="none"});
}
let RZ=null;
/* 折叠 / 放大：统一事件代理，重渲染后依然有效 */
function redrawCharts(root,big){
  (root||document).querySelectorAll(".chart").forEach(h=>{
    if(!h._series)return;
    const opt={...(h._opt||{})};
    opt.h=big?Math.max(280,Math.min(560,Math.round(window.innerHeight*0.55))):(h._h0||150);
    drawChart(h,h._series,opt);
  });
}
function closeZoom(){
  document.querySelectorAll(".card.zoomed").forEach(c=>{
    c.classList.remove("zoomed");
    const b=c.querySelector(".zoomBtn");if(b)b.textContent="⛶";
    redrawCharts(c,false);
  });
  const bg=$("#zoombg");if(bg)bg.classList.remove("show");
}
document.addEventListener("click",e=>{
  const fb=e.target.closest(".foldb");
  if(fb){
    const sec=fb.closest(".sect"),k=sec.dataset.k,col=sec.classList.toggle("collapsed");
    UI.folds=UI.folds||{};UI.folds[k]=col?1:0;saveUI();
    fb.textContent=col?"展开":"收起";
    if(!col)requestAnimationFrame(()=>redrawCharts(sec));
    return;
  }
  const zb=e.target.closest(".zoomBtn");
  if(zb){
    const card=zb.closest(".card"),was=card.classList.contains("zoomed");
    closeZoom();
    if(!was){
      card.classList.add("zoomed");
      const bg=$("#zoombg");if(bg)bg.classList.add("show");
      zb.textContent="✕";
      requestAnimationFrame(()=>redrawCharts(card,true));
    }
    return;
  }
  if(e.target.id==="zoombg")closeZoom();
});
document.addEventListener("keydown",e=>{if(e.key==="Escape")closeZoom()});
window.addEventListener("resize",()=>{clearTimeout(RZ);RZ=setTimeout(()=>{
 if(TAB==="overview"&&window._ovData){const o=window._ovData;
  drawChart($("#cSvc"),o.svc,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  drawChart($("#cRes"),o.res,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  drawChart($("#cDoc"),o.doc,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  if($("#cCus")&&o.cus&&o.cus.length)drawChart($("#cCus"),o.cus,{zero:true,h:150,fmt:v=>v.toFixed(0)})}},200)});

async function vOverview(){
 if(!window.SILENT)$("#view").innerHTML='<div class="muted">加载中…</div>';
 let d,h;
 try{[d,h]=await Promise.all([api("/api/status"),api(histUrl()).catch(()=>null)])}
 catch(e){$("#view").innerHTML=`<div class="card">加载失败：${esc(e.message)}</div>`;return}
 const P=(h&&h.points)||[];
 const GAP=(h&&h.gap)||60;
 const H0=d.host||{};
 const push=d.git.ahead==="0"&&d.git.changed===0;
 const okCnt=d.services.filter(s=>s.ok).length;
 const cpu=H0.cpu==null?"-":H0.cpu.toFixed(0)+"%";
 const memp=(H0.mem_pct||0).toFixed(0);
 const chips=d.services.map(s=>`<span class="chip" title="${esc(s.name)}"><span class="dot ${s.ok?"ok":"bad"}"></span>${esc(svcName(s.name))}<span class="muted" style="margin-left:5px">${esc(s.name)}</span><span style="margin-left:5px">${esc(s.active)}</span></span>`).join("");
 const bar=v=>`<i style="width:${Math.max(0,Math.min(100,v))}%"></i>`;
 const linkHtml=(CFG.links||[]).map(l=>`<a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">${linkIcon(l.url,l.label)}${esc(l.label)}</a>`).join("");
 const folded=k=>!!(UI.folds&&UI.folds[k]);
 const foldS=(k,title,body,extra="")=>`<section class="sect ${folded(k)?"collapsed":""}" data-k="${k}">
   <div class="secthead"><b>${title}</b>${extra}<span class="line"></span>
    <button class="btn mini foldb" data-k="${k}">${folded(k)?"展开":"收起"}</button></div>
   <div class="sectbody">${body}</div></section>`;
 const zoomBtn=`<button class="btn zoomBtn" title="放大查看（Esc 退出）">⛶</button>`;
 $("#view").innerHTML=`
 <div class="row" style="margin-bottom:10px">
  ${linkHtml}
  <span style="flex:1"></span>
  <span class="muted">时间范围：${esc(rangeLabel())} · ${P.length} 个采样点</span>
 </div>
 ${foldS("kpi","关键指标",`<div class="grid">
  <div class="card"><h3>文档总数</h3><div class="kpi">${d.docs.files}</div><div class="muted">约 ${(d.docs.words/10000).toFixed(1)} 万字 · 最近更新 ${esc(d.docs.newest)}</div></div>
  <div class="card"><h3>推送状态</h3><div class="kpi" style="color:${push?"var(--ok)":"var(--warn)"}">${push?"已同步":"待推送"}</div>
    <div class="muted">本地改动 ${d.git.changed} 个 · 领先 ${esc(d.git.ahead)} / 落后 ${esc(d.git.behind)}</div></div>
  <div class="card"><h3>自动发布</h3><div class="kpi">${esc(d.autopush.last_run||"-")}</div>
    <div class="muted">下次 ${esc(d.autopush.timer_next)}</div></div>
  <div class="card"><h3>当前版本</h3><div class="kpi">${esc(d.git.tag||"-")}</div>
    <div class="muted">mike：${esc((d.mike||[]).join(" · ")||"-")}</div></div>
 </div>`)}
 ${foldS("host","服务器状态",`<div class="card">
  <div class="spread"><h3 style="margin:0">${esc(H0.ip||"-")}${H0.host?" · "+esc(H0.host):""}</h3>
   <span class="muted">已运行 ${esc(H0.uptime||"-")} · 负载 ${esc(H0.load1??"-")} / ${esc(H0.load5??"-")} / ${esc(H0.load15??"-")}</span></div>
  <div class="metrics">
   <div class="m"><b>CPU 使用率</b><span>${cpu}</span><i class="bar">${bar(H0.cpu||0)}</i></div>
   <div class="m"><b>内存</b><span>${memp}%</span><em>${fmtB(H0.mem_used||0)} / ${fmtB(H0.mem_total||0)}</em><i class="bar">${bar(H0.mem_pct||0)}</i></div>
   <div class="m"><b>磁盘 ${esc(d.disk.mount||"")}</b><span>${esc(d.disk.pct||"-")}</span><em>剩 ${esc(d.disk.avail||"-")}</em><i class="bar">${bar(parseFloat(d.disk.pct)||0)}</i></div>
   <div class="m"><b>服务</b><span>${okCnt}/${d.services.length}</span><em>在线单元</em><i class="bar">${bar(okCnt/d.services.length*100)}</i></div>
  </div>
 </div>`)}
 ${foldS("charts","趋势图",`<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">服务可用趋势</h3>
    <span class="muted">${okCnt}/${d.services.length} 在线</span></div>
   <div class="chart" id="cSvc"></div>
   <div class="chips">${chips}</div>
   ${d.failed_units.length?`<div class="muted" style="margin-top:8px;color:#d14343">失败单元：${esc(d.failed_units.join(", "))}</div>`:""}
  </div>
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">资源占用趋势</h3>
    <span class="muted">${esc(H0.ip||"-")} · CPU ${cpu} · 内存 ${memp}%</span></div>
   <div class="chart" id="cRes"></div>
  </div>
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">文档占用趋势</h3>
    <span class="muted">${d.docs.files} 篇 · 图 ${d.docs.images||0} 张 · 共 ${fmtB(d.docs.bytes||0)}</span></div>
   <div class="chart" id="cDoc"></div>
   <div class="muted" style="margin-top:6px">整体 ${fmtB(d.docs.bytes||0)} = 正文 ${fmtB(d.docs.md_bytes||0)} + 引用图片 ${fmtB(d.docs.img_bytes||0)}；${GAP} 秒一点，滚动保留 7 天</div>
  </div>
  ${(CFG.custom&&CFG.custom.length)?`<div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">自定义指标</h3>
    <span class="muted">${CFG.custom.length} 条 · 在设置里改</span></div>
   <div class="chart" id="cCus"></div>
   <div class="muted" style="margin-top:6px">数据源与单位换算在「⚙ 设置 → 自定义指标」里配</div>
  </div>`:""}
 </div>`)}
 ${foldS("log","推送与日志",`<div class="card">${zoomBtn}
  <div class="spread" style="padding-right:34px"><h3 style="margin:0">最近提交与自动发布日志</h3>
   <span class="row" style="gap:8px"><span class="muted">HEAD ${esc(d.git.head)}</span>
    <button class="btn mini" id="btnPLog">历史推送日志</button></span></div>
  ${d.git.changed_files.length?`<div class="muted" style="margin-top:6px">改动：${esc(d.git.changed_files.slice(0,8).join("、"))}${d.git.changed>8?" …":""}</div>`:""}
  <pre class="log" style="margin-top:8px">${esc((d.autopush.log||[]).join("\n"))}</pre>
  <div class="row" style="margin-top:10px"><button class="btn pri" id="btnPush">立即推送发布</button>
   <span class="spin" id="pushSpin" style="display:none"></span>
   <span class="hint inline" id="pushTip">全量提交（含 server/）并构建发布，约 30 秒</span></div>
 </div>`)}`;
 const svcS=[{name:"在线服务",pts:P.map(p=>({t:p.t,v:p.s})),fmt:v=>v.toFixed(0)+" 个"}];
 const cpuPts=P.filter(p=>p.c!=null).map(p=>({t:p.t,v:p.c}));
 const memPts=P.filter(p=>p.m!=null).map(p=>({t:p.t,v:p.m}));
 const diskPts=P.filter(p=>p.u!=null).map(p=>({t:p.t,v:p.u}));
 const resS=[{name:"CPU %",color:"#4f8cff",pts:cpuPts,fmt:v=>v.toFixed(1)+" %"},
             {name:"内存 %",color:"#f0a33a",pts:memPts,fmt:v=>v.toFixed(1)+" %"},
             {name:"磁盘 %",color:"#9b6cf0",pts:diskPts,fmt:v=>v.toFixed(1)+" %"}].filter(s=>s.pts.length);
 const mb=v=>(v||0)/1048576;
 const docS=[
   {name:"整体占用",color:"#4f8cff",pts:P.filter(p=>p.b!=null).map(p=>({t:p.t,v:mb(p.b)})),fmt:v=>v.toFixed(2)+" MB"},
   {name:"引用图片",color:"#f0a33a",pts:P.filter(p=>p.i!=null).map(p=>({t:p.t,v:mb(p.i)})),fmt:v=>v.toFixed(2)+" MB"},
   {name:"正文文档",color:"#37b26e",pts:P.filter(p=>p.x!=null).map(p=>({t:p.t,v:mb(p.x)})),fmt:v=>v.toFixed(2)+" MB"}
 ].filter(s=>s.pts.length);
 const CUS_COLORS=["#4f8cff","#f0a33a","#37b26e","#9b6cf0"];
 const cusS=(CFG.custom||[]).map((c,i)=>{
   const pts=P.filter(p=>p[c.key]!=null).map(p=>({t:p.t,v:p[c.key]/(c.div||1)}));
   return {name:c.label+(c.unit?" ("+c.unit+")":""),color:CUS_COLORS[i%4],pts,
           fmt:v=>v.toFixed(c.dec||0)+(c.unit?" "+c.unit:"")};
 }).filter(s=>s.pts.length);
 drawChart($("#cSvc"),svcS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 drawChart($("#cRes"),resS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 drawChart($("#cDoc"),docS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 if($("#cCus")&&cusS.length)drawChart($("#cCus"),cusS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 window._ovData={svc:svcS,res:resS,doc:docS,cus:cusS};
 const plb=$("#btnPLog");if(plb)plb.onclick=openPushLog;
 $("#btnPush").onclick=async()=>{
  const b=$("#btnPush"),sp=$("#pushSpin"),tip=$("#pushTip");
  if(b.disabled)return;
  window._pushing=true;
  b.disabled=true;b.textContent="推送中…";
  if(sp)sp.style.display="inline-block";
  if(tip)tip.textContent="正在构建并推送，完成前按钮不可用…";
  try{
   const r=await api("/api/autopush",{method:"POST",body:"{}"});
   if(r.ok)banner("ok","推送成功，gh-pages 已更新，约 1 分钟后线上生效");
   else banner("bad","推送失败："+String(r.msg||"未知错误").split("\n").filter(Boolean).pop());
  }catch(e){
   banner("bad","推送失败："+e.message);
  }finally{
   window._pushing=false;
   b.disabled=false;b.textContent="立即推送发布";
   if(sp)sp.style.display="none";
   if(tip)tip.textContent="全量提交（含 server/）并构建发布，约 30 秒";
   setTimeout(()=>{if(TAB==="overview")vOverview()},1200);
  }
 };
}

/* ---------------- 文档 ---------------- */
async function vDocs(){
 $("#view").innerHTML=`<div class="card"><div class="row"><input type="search" id="q" placeholder="搜索路径，如 kylin 或 05-mall">
 <button class="btn" id="bn">新建</button><span class="muted" id="cnt"></span></div></div>
 <div class="split" style="margin-top:12px"><div class="card list" id="list"></div>
 <div class="card"><div class="spread"><div class="muted" id="dp">未选择文件</div>
 <div class="row"><button class="btn" id="open">线上预览</button><button class="btn" id="save">保存</button><button class="btn danger" id="del">删除</button></div></div>
 <textarea id="ed" placeholder="从左侧选择文件…" style="margin-top:8px"></textarea>
 <div class="muted" id="meta" style="margin-top:6px"></div></div></div>`;
 const load=async()=>{if(!$("#list"))return;const q=$("#q").value.trim();const rows=await api("/api/docs?q="+encodeURIComponent(q));
  $("#cnt").textContent=`${rows.length} 篇`;
  $("#list").innerHTML=rows.map(r=>`<div data-p="${esc(r.path)}" title="${esc(r.path)}">${esc(r.path)}<span class="muted"> · ${r.words}字</span></div>`).join("")||'<div class="muted">无匹配</div>';
  $("#list").querySelectorAll("div[data-p]").forEach(el=>el.onclick=()=>open(el.dataset.p));
  $("#list").querySelectorAll("div[data-p]").forEach(el=>el.classList.toggle("on",el.dataset.p===CUR));};
 window._reloadDocs=load;
 const open=async p=>{CUR=p;const d=await api("/api/doc?path="+encodeURIComponent(p));
  $("#dp").textContent=p;$("#ed").value=d.content;$("#ed").disabled=false;window._saved=d.content;
  $("#meta").textContent=`${d.words} 字 · 标签：${(d.tags||[]).join(" / ")||"无"}`;
  $("#list").querySelectorAll("div").forEach(x=>x.classList.toggle("on",x.dataset.p===p));};
 $("#q").oninput=()=>{clearTimeout(window._t);window._t=setTimeout(load,220)};
 $("#bn").onclick=async()=>{const p=prompt("新文件路径（相对 docs，需 .md）","新目录/新文档.md");if(!p)return;
  try{await api("/api/doc/new",{method:"POST",body:JSON.stringify({path:p})});toast("已创建");await load();open(p)}catch(e){toast(e.message)}};
 $("#save").onclick=async()=>{if(!CUR)return;try{const r=await api("/api/doc",{method:"POST",
  body:JSON.stringify({path:CUR,content:$("#ed").value})});toast(`已保存（${r.words} 字）`);window._saved=$("#ed").value;load()}catch(e){toast(e.message)}};
 $("#del").onclick=async()=>{if(!CUR)return;
  if(!confirm2("删除文档？\n\n"+CUR, "再次确认：文件将移入回收站 backup/admin/_deleted/。"))return;
  try{await api("/api/doc/delete",{method:"POST",body:JSON.stringify({path:CUR})});toast("已移入回收站");CUR=null;$("#ed").value="";window._saved="";$("#dp").textContent="未选择文件";load()}catch(e){toast(e.message)}};
 $("#open").onclick=()=>{if(!CUR)return toast("先选一个文件");window.open(siteUrl(CUR),"_blank")};
 load();
}

/* ---------------- 标签 ---------------- */
async function vTags(){
 if(!window.SILENT)$("#view").innerHTML='<div class="muted">加载中…</div>';
 const rows=await api("/api/tags");
 localStorage.setItem("kb_tags",JSON.stringify(rows));
 $("#view").innerHTML=`<div class="card"><div class="spread"><h3>标签统计（${rows.length} 个）</h3>
  <span class="hint inline">点击标签名可重命名（全局替换 front-matter）</span></div>
  <table><thead><tr><th style="width:38%">标签</th><th style="width:12%">篇数</th><th>文件</th></tr></thead><tbody>
  ${rows.map(r=>`<tr><td><a href="#" data-tag="${esc(r.tag)}" style="color:#a9c4ff">${esc(r.tag)}</a></td>
   <td>${r.count}</td><td class="muted">${esc(r.files.slice(0,4).join("、"))}${r.count>4?" …":""}</td></tr>`).join("")}
  </tbody></table></div>`;
 $("#view").querySelectorAll("a[data-tag]").forEach(a=>a.onclick=async e=>{e.preventDefault();
  const old=a.dataset.tag;const nv=prompt(`把标签「${old}」重命名为：`,old);if(!nv||nv===old)return;
  try{const r=await api("/api/tags/rename",{method:"POST",body:JSON.stringify({old,new:nv})});
   toast(`已更新 ${r.changed} 篇`);vTags()}catch(err){toast(err.message)}});
}

/* ---------------- 知识库管理 ---------------- */
async function vKb(){
 const rows=await api("/api/kb");
 const tot=rows.reduce((a,b)=>({f:a.f+b.files,w:a.w+b.words}),{f:0,w:0});
 $("#view").innerHTML=`<div class="card"><div class="spread"><h3>知识库（${rows.length} 个 · ${tot.f} 篇 · ${tot.w.toLocaleString()} 字）</h3>
  <div class="row"><button class="btn pri" id="kbNew">新建知识库</button>
  <button class="btn" id="kbRef">刷新</button></div></div>
 <table><thead><tr><th>知识库</th><th>篇数</th><th>字数</th><th>导航</th><th>最近更新</th><th style="width:270px">操作</th></tr></thead><tbody>
 ${rows.map(r=>`<tr><td>${esc(r.name)}</td><td>${r.files}</td><td>${r.words.toLocaleString()}</td>
  <td class="muted">${r.index?"索引页":"<span style='color:var(--warn)'>无索引</span>"} · ${r.pages?".pages":"自动"}</td>
  <td class="muted">${esc(r.mtime)}</td>
  <td class="row"><button class="btn" data-add="${esc(r.name)}">加文档</button>
   <button class="btn" data-rn="${esc(r.name)}">重命名</button>
   <button class="btn danger" data-dl="${esc(r.name)}">删除</button></td></tr>`).join("")||'<tr><td colspan="6" class="muted">还没有知识库</td></tr>'}
 </tbody></table>
 <div class="hint" style="margin-top:10px">知识库 = <code>docs/</code> 下的一级目录；导航顺序由目录里的 <code>.pages</code> 决定。<br>
 重命名会自动改父级 <code>.pages</code> 里的引用；删除会移入回收站并从导航中摘掉（否则 <code>build --strict</code> 会报缺失）。</div></div>`;

 $("#kbRef").onclick=vKb;
 $("#kbNew").onclick=async()=>{
  const n=prompt("新知识库名称（目录名，如 中间件运维）");if(!n)return;
  const t=prompt("导航显示标题（留空同目录名）",n)||n;
  try{await api("/api/kb/new",{method:"POST",body:JSON.stringify({name:n.trim(),title:t.trim()})});
   toast("已创建："+n);vKb()}catch(e){toast(e.message)}};

 $("#view").querySelectorAll("button[data-add]").forEach(b=>b.onclick=()=>{
  TAB="docs";nav();render();
  setTimeout(()=>{const q=$("#q");if(q){q.value=b.dataset.add;q.dispatchEvent(new Event("input"))}},60);});

 $("#view").querySelectorAll("button[data-rn]").forEach(b=>b.onclick=async()=>{
  const old=b.dataset.rn;const nv=prompt(`把知识库「${old}」重命名为：`,old);
  if(!nv||nv.trim()===old)return;
  if(!confirm(`确认重命名？\n\n${old} → ${nv}\n目录会整体移动，父级 .pages 引用同步更新。\n文档里的站内链接不会自动改写。`))return;
  try{const r=await api("/api/kb/rename",{method:"POST",body:JSON.stringify({old,new:nv.trim()})});
   toast(`已重命名，更新导航 ${r.pages_refs} 处`);vKb()}catch(e){toast(e.message)}});

 $("#view").querySelectorAll("button[data-dl]").forEach(b=>b.onclick=async()=>{
  const n=b.dataset.dl;
  if(!confirm2(`删除知识库「${n}」？\n\n将移入回收站 backup/admin/_deleted/，并从导航摘除。`,
               `再次确认：确定删除「${n}」？此操作会影响线上，需重新发布才生效。`))return;
  try{const r=await api("/api/kb/delete",{method:"POST",body:JSON.stringify({name:n})});
   toast(`已移入回收站（${r.pages_refs} 处导航引用已清理）`);vKb()}catch(e){toast(e.message)}});
}

/* ---------------- 备份 / 恢复 ---------------- */
async function vBackup(){
 const rows=await api("/api/backups");
 const tot=rows.reduce((a,b)=>a+b.size,0);
 const kindTxt={kb:"常规",pre:"恢复前快照",up:"上传"};
 $("#view").innerHTML=`<div class="card"><div class="spread"><h3>整库备份（${rows.length} 份，共 ${tot.toFixed(1)} MB）</h3>
  <div class="row"><button class="btn pri" id="mk">立即备份</button>
   <label class="btn" style="cursor:pointer">上传备份包<input type="file" id="up" accept=".gz,.tgz" class="hide"></label>
   <span class="muted">常规保留 15 份 · 快照保留 5 份</span></div></div>
  <table><thead><tr><th>文件</th><th>类型</th><th>大小</th><th>时间</th><th style="width:230px"></th></tr></thead><tbody>
  ${rows.map(r=>`<tr><td>${esc(r.name)}</td><td class="muted">${kindTxt[r.kind]||r.kind}</td><td>${r.size} MB</td><td class="muted">${esc(r.mtime)}</td>
   <td class="row"><button class="btn" data-rs="${esc(r.name)}">恢复</button>
   <a class="btn" href="/api/backup/download?name=${encodeURIComponent(r.name)}">下载</a>
   <button class="btn danger" data-x="${esc(r.name)}">删</button></td></tr>`).join("")||'<tr><td colspan="5" class="muted">还没有备份</td></tr>'}
  </tbody></table>
  <div class="muted" style="margin-top:8px">备份内容：docs/ + mkdocs.yml + hooks/ + overrides/ + requirements*.txt（不含 site、.git）。<br>
  恢复会先把当前状态快照为 <code>pre-restore-*</code>，再整体覆盖；恢复完点「立即推送发布」重建站点。</div></div>`;

 $("#mk").onclick=async()=>{const b=$("#mk");b.disabled=true;b.textContent="打包中…";
  try{const r=await api("/api/backup",{method:"POST",body:"{}"});toast(`已生成 ${r.name}（${r.size} MB）`);vBackup()}catch(e){toast(e.message);b.disabled=false;b.textContent="立即备份"}};

 $("#up").onchange=async e=>{const f=e.target.files[0];if(!f)return;
  if(!confirm(`上传「${f.name}」并准备恢复？\n当前状态会先自动快照。`))return;
  toast("上传中…");
  try{
    const r=await fetch("/api/restore/upload",{method:"POST",headers:{"Content-Type":"application/gzip"},body:f});
    const j=await r.json(); if(!r.ok) throw new Error(j.error||r.status);
    toast(`已上传：${j.name}（${j.md} 篇 md）`);
    if(confirm(`包内 ${j.md} 篇文档、${j.entries} 个条目。\n确认恢复到当前仓库？`)) await doRestore(j.name);
  }catch(err){toast(err.message)}};

 $("#view").querySelectorAll("button[data-x]").forEach(x=>x.onclick=async()=>{const n=x.dataset.x;
  if(!confirm2("删除备份 "+n+" ？","再次确认：备份包将被永久删除，无法恢复。"))return;
  try{await api("/api/backup/delete",{method:"POST",body:JSON.stringify({name:n})});toast("已删除");vBackup()}catch(e){toast(e.message)}});

 $("#view").querySelectorAll("button[data-rs]").forEach(x=>x.onclick=async()=>{const n=x.dataset.rs;
  try{
    const i=await api("/api/restore/inspect?name="+encodeURIComponent(n));
    if(i.bad&&i.bad.length)return toast("包内含非预期路径："+i.bad.join(","));
    if(!confirm(`恢复 ${n} ？\n\n• 含 ${i.md} 篇 md、${i.entries} 个条目\n• 会先快照当前状态（pre-restore-*）\n• docs/ 将被整体覆盖，包里没有的新文件会消失\n\n确认继续？`))return;
    await doRestore(n);
  }catch(e){toast(e.message)}});
}
async function doRestore(name){
 toast("恢复中，请稍候…");
 const mode = confirm("是否同时恢复 mkdocs.yml / hooks / overrides 等配置？\n\n确定 = 全部恢复\n取消 = 只恢复 docs/（推荐）") ? "all" : "docs";
 try{
  const r=await api("/api/restore",{method:"POST",body:JSON.stringify({name,mode})});
  toast(`已恢复 ${r.restored.join("、")}（快照：${r.snapshot}）`);
  if(confirm("恢复完成。现在立即推送发布？")){
   toast("正在推送…");
   try{const p=await api("/api/autopush",{method:"POST",body:"{}"});
    if(p.ok)banner("ok","推送成功，约 1 分钟后线上生效");
    else banner("bad","推送失败："+String(p.msg||"").split("\n").filter(Boolean).pop());
   }catch(e){banner("bad","推送失败："+e.message)}
  }
  vBackup();
 }catch(e){toast("恢复失败："+e.message)}
}
render();
</script></body></html>
"""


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