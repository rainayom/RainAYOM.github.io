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
import hmac
import json
import os
import re
import shutil
import subprocess
import tarfile
import threading
import time
import urllib.parse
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
    return {"cpu": cpu, "mem_total": total_mem, "mem_used": used,
            "mem_pct": round(used / total_mem * 100, 1) if total_mem else 0,
            "load1": round(load1, 2), "load5": round(load5, 2), "load15": round(load15, 2),
            "uptime": uptime_str(up), "uptime_sec": int(up)}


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
                    host.get("cpu"), host.get("mem_pct"))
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
             disk_pct, cpu=None, mem_pct=None):
    """按最小间隔追加一个采样点，返回全部点。"""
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
        for k in ("d", "b", "s", "n", "u", "c", "m"):
            vals = [p[k] for p in chunk if isinstance(p.get(k), (int, float))]
            row[k] = (sum(vals) / len(vals)) if vals else None
        for k in ("b",):   # 体积取桶内最大值，涨了看得见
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
DEFAULT_SETTINGS = {
    "title": "知识库管理面板",
    "site_base": "https://rainayom.github.io/",
    "links": [
        {"label": "服务器站点 :8000", "url": "http://192.168.7.130:8000/"},
        {"label": "GitHub 仓库", "url": "https://github.com/rainayom/RainAYOM.github.io"},
        {"label": "线上 Pages", "url": "https://rainayom.github.io/"},
    ],
    "range": 3600,
    "refresh": 0,
}


def load_settings() -> dict:
    d = json.loads(json.dumps(DEFAULT_SETTINGS))
    try:
        raw = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return d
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
    return d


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
    cur.update({"title": title, "site_base": base, "links": links, "range": rng, "refresh": ref})
    try:
        tmp = SETTINGS_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(SETTINGS_FILE)
    except OSError as e:
        raise ValueError(f"写入设置失败：{e}")
    return {"ok": True, "settings": cur}


def _hist_sampler():
    """后台定时采样，页面没开也能攒出曲线。"""
    while True:
        time.sleep(SAMPLE_EVERY)
        try:
            api_status()
        except Exception:  # noqa: BLE001
            pass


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

    # --- 鉴权
    def _auth(self):
        try:
            user, pwd = TOKEN_FILE.read_text().strip().splitlines()[0].split(":", 1)
        except Exception:
            return False
        got = self.headers.get("Authorization", "")
        if not got.startswith("Basic "):
            return False
        try:
            u, p = base64.b64decode(got[6:]).decode().split(":", 1)
        except Exception:
            return False
        return hmac.compare_digest(u, user) and hmac.compare_digest(p, pwd)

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
                html = ADMIN_HTML.replace(
                    "__CFG_JSON__",
                    json.dumps(load_settings(), ensure_ascii=True).replace("</", "<\\/"))
                return self._send(200, html, "text/html; charset=utf-8")
            if path == "/api/settings":
                return self._json(json.loads(json.dumps(DEFAULT_SETTINGS)) if q.get("default") else load_settings())
            if path == "/api/status":
                return self._json(api_status())
            if path == "/api/history":
                return self._json(api_history(q))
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
                n = int(self.headers.get("Content-Length") or 0)
                if n > 300 * 1048576:
                    return self._json({"error": "文件超过 300MB"}, 413)
                raw = self.rfile.read(n) if n else b""
                name = save_upload(raw)
                return self._json({"ok": True, "name": name, **_inspect(name)})
            b = self._body()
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
@media (max-width:620px){.lrow{grid-template-columns:1fr}.grid2{grid-template-columns:1fr}}
.chart{color:var(--fg);margin-top:2px}
.chart svg{display:block}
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
<button class="btn set" id="setBtn" title="设置入口地址等">⚙ 设置</button>
<button class="btn" id="themeBtn" title="切换明暗">🌙</button>
<span class="muted" id="clock" style="margin-left:8px"></span></header>
<main id="view"></main>
<div class="toast" id="toast"></div>
<div class="banner" id="banner"><span class="ico" id="bIco">✓</span><span class="txt" id="bMsg"></span></div>
<div class="modal" id="modal"></div>
<script>
const CFG=__CFG_JSON__;
const TABS=[["overview","概览"],["docs","文档"],["tags","标签"],["kb","知识库"],["backup","备份"]];
let TAB="overview", CUR=null;
const $=s=>document.querySelector(s);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function toast(m){const t=$("#toast");t.textContent=m;t.classList.add("show");clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("show"),2600);}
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
    <div class="hint">保存后写入服务器 <code>backup/admin/settings.json</code>，换电脑或重新部署都沿用这套配置。</div>
   </div>
   <div class="row" style="margin-top:14px;justify-content:flex-end">
    <button class="btn" id="sReset">恢复默认</button><button class="btn pri" id="sSave">保存设置</button></div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  $("#sAdd").onclick=()=>{const box=$("#sLinks");if(box.children.length>=6)return toast("最多 6 个入口");box.insertAdjacentHTML("beforeend",lrowHtml({}));};
  $("#sLinks").onclick=e=>{if(e.target.classList.contains("ldel")){if($("#sLinks").children.length<=1)return toast("至少保留一个入口");e.target.closest(".lrow").remove();}};
  $("#sReset").onclick=async()=>{try{const d=await api("/api/settings?default=1");openSettings(d);toast("已填入默认值，确认后点保存")}catch(e){toast(e.message)}};
  $("#sSave").onclick=async()=>{
    const links=[...$("#sLinks").querySelectorAll(".lrow")].map(r=>({
      label:r.querySelector(".lbn").value.trim(),url:r.querySelector(".lurl").value.trim()})).filter(l=>l.url);
    try{
      const r=await api("/api/settings",{method:"POST",body:JSON.stringify({
        title:$("#sTitle").value,site_base:$("#sBase").value,links,
        range:Number($("#sRange").value),refresh:Number($("#sRefresh").value)})});
      CFG=r.settings;UI.range=CFG.range;UI.refresh=CFG.refresh;
      saveUI();applyCfg();syncRangeUI();syncRefresh();
      closeSettings();banner("ok","设置已保存并生效");
      if(TAB==="overview")vOverview();else render();
    }catch(e){banner("bad","保存失败："+e.message)}
  };
}
function closeSettings(){const m=$("#modal");m.classList.remove("show");m.innerHTML="";}
$("#setBtn").onclick=()=>openSettings();
$("#modal").addEventListener("click",e=>{if(e.target.id==="modal")closeSettings()});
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
function drawChart(host,series,opt){
 if(!host)return;opt=opt||{};
 const acc=getComputedStyle(document.body).getPropertyValue("--acc").trim()||"#4f8cff";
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
 let s=`<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
 for(let i=0;i<=3;i++){const y=P.t+ih*i/3,v=max-(max-min)*i/3;
  s+=`<line x1="${P.l}" y1="${y.toFixed(1)}" x2="${W-P.r}" y2="${y.toFixed(1)}" stroke="currentColor" stroke-opacity=".10"/>`;
  s+=`<text x="${P.l-8}" y="${(y+3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="currentColor" fill-opacity=".5">${opt.fmt?opt.fmt(v):v.toFixed(0)}</text>`}
 [[t0,0,"start"],[(t0+t1)/2,.5,"middle"],[t1,1,"end"]].forEach(([t,f,an])=>{
  s+=`<text x="${(P.l+f*iw).toFixed(1)}" y="${H-4}" text-anchor="${an}" font-size="10" fill="currentColor" fill-opacity=".5">${hhmm(t)}</text>`});
 series.forEach(se=>{
  const col=se.color||acc;
  const d=se.pts.map((p,i)=>(i?"L":"M")+X(p.t).toFixed(1)+" "+Y(p.v).toFixed(1)).join(" ");
  s+=`<path d="${d} L${X(se.pts[se.pts.length-1].t).toFixed(1)} ${P.t+ih} L${X(se.pts[0].t).toFixed(1)} ${P.t+ih} Z" fill="${col}" fill-opacity=".10"/>`;
  s+=`<path d="${d}" fill="none" stroke="${col}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>`;
  const last=se.pts[se.pts.length-1];
  s+=`<circle cx="${X(last.t).toFixed(1)}" cy="${Y(last.v).toFixed(1)}" r="3" fill="${col}"/>`});
 s+="</svg>";
 if(series.length>1){
  s+='<div class="legend">'+series.map(se=>`<span><i style="background:${se.color||acc}"></i>${esc(se.name||"")}</span>`).join("")+"</div>";
 }
 host.innerHTML=s;
}
let RZ=null;
window.addEventListener("resize",()=>{clearTimeout(RZ);RZ=setTimeout(()=>{
 if(TAB==="overview"&&window._ovData){const o=window._ovData;
  drawChart($("#cSvc"),o.svc,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  drawChart($("#cRes"),o.res,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  drawChart($("#cDoc"),o.doc,{zero:true,h:150,fmt:v=>v.toFixed(1)+"M"})}},200)});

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
 const chips=d.services.map(s=>`<span class="chip"><span class="dot ${s.ok?"ok":"bad"}"></span>${esc(s.name.replace(/\.(service|timer)$/,""))}<span style="margin-left:5px">${esc(s.active)}</span></span>`).join("");
 const bar=v=>`<i style="width:${Math.max(0,Math.min(100,v))}%"></i>`;
 const linkHtml=(CFG.links||[]).map(l=>`<a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.label)}</a>`).join("");
 $("#view").innerHTML=`
 <div class="row" style="margin-bottom:10px">
  ${linkHtml}
  <span style="flex:1"></span>
  <span class="muted">时间范围：${esc(rangeLabel())} · ${P.length} 个采样点</span>
 </div>
 <div class="grid">
  <div class="card"><h3>文档总数</h3><div class="kpi">${d.docs.files}</div><div class="muted">约 ${(d.docs.words/10000).toFixed(1)} 万字 · 最近更新 ${esc(d.docs.newest)}</div></div>
  <div class="card"><h3>推送状态</h3><div class="kpi" style="color:${push?"var(--ok)":"var(--warn)"}">${push?"已同步":"待推送"}</div>
    <div class="muted">本地改动 ${d.git.changed} 个 · 领先 ${esc(d.git.ahead)} / 落后 ${esc(d.git.behind)}</div></div>
  <div class="card"><h3>自动发布</h3><div class="kpi">${esc(d.autopush.last_run||"-")}</div>
    <div class="muted">下次 ${esc(d.autopush.timer_next)}</div></div>
  <div class="card"><h3>当前版本</h3><div class="kpi">${esc(d.git.tag||"-")}</div>
    <div class="muted">mike：${esc((d.mike||[]).join(" · ")||"-")}</div></div>
 </div>
 <div class="card" style="margin-top:12px">
  <div class="spread"><h3 style="margin:0">服务器状态</h3>
   <span class="muted">已运行 ${esc(H0.uptime||"-")} · 负载 ${esc(H0.load1??"-")} / ${esc(H0.load5??"-")} / ${esc(H0.load15??"-")}</span></div>
  <div class="metrics">
   <div class="m"><b>CPU 使用率</b><span>${cpu}</span><i class="bar">${bar(H0.cpu||0)}</i></div>
   <div class="m"><b>内存</b><span>${memp}%</span><em>${fmtB(H0.mem_used||0)} / ${fmtB(H0.mem_total||0)}</em><i class="bar">${bar(H0.mem_pct||0)}</i></div>
   <div class="m"><b>磁盘 ${esc(d.disk.mount||"")}</b><span>${esc(d.disk.pct||"-")}</span><em>剩 ${esc(d.disk.avail||"-")}</em><i class="bar">${bar(parseFloat(d.disk.pct)||0)}</i></div>
   <div class="m"><b>服务</b><span>${okCnt}/${d.services.length}</span><em>在线单元</em><i class="bar">${bar(okCnt/d.services.length*100)}</i></div>
  </div>
 </div>
 <div class="grid" style="margin-top:12px;grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
  <div class="card">
   <div class="spread"><h3 style="margin:0">服务可用趋势</h3>
    <span class="muted">${okCnt}/${d.services.length} 在线</span></div>
   <div class="chart" id="cSvc"></div>
   <div class="chips">${chips}</div>
   ${d.failed_units.length?`<div class="muted" style="margin-top:8px;color:#d14343">失败单元：${esc(d.failed_units.join(", "))}</div>`:""}
  </div>
  <div class="card">
   <div class="spread"><h3 style="margin:0">资源占用趋势</h3>
    <span class="muted">CPU ${cpu} · 内存 ${memp}%</span></div>
   <div class="chart" id="cRes"></div>
  </div>
  <div class="card">
   <div class="spread"><h3 style="margin:0">文档占用趋势</h3>
    <span class="muted">${d.docs.files} 篇 · 图 ${d.docs.images||0} 张 · ${fmtB(d.docs.bytes||0)}</span></div>
   <div class="chart" id="cDoc"></div>
   <div class="muted" style="margin-top:6px">正文 ${fmtB(d.docs.md_bytes||0)} + 引用图片 ${fmtB(d.docs.img_bytes||0)}；${GAP} 秒一点，滚动保留 7 天</div>
  </div>
 </div>
 <div class="card" style="margin-top:12px">
  <div class="spread"><h3 style="margin:0">最近提交与自动发布日志</h3>
   <span class="muted">HEAD ${esc(d.git.head)}</span></div>
  ${d.git.changed_files.length?`<div class="muted" style="margin-top:6px">改动：${esc(d.git.changed_files.slice(0,8).join("、"))}${d.git.changed>8?" …":""}</div>`:""}
  <pre class="log" style="margin-top:8px">${esc((d.autopush.log||[]).join("\n"))}</pre>
  <div class="row" style="margin-top:10px"><button class="btn pri" id="btnPush">立即推送发布</button>
   <span class="spin" id="pushSpin" style="display:none"></span>
   <span class="hint inline" id="pushTip">全量提交（含 server/）并构建发布，约 30 秒</span></div>
 </div>`;
 const svcS=[{name:"在线服务",pts:P.map(p=>({t:p.t,v:p.s}))}];
 const resS=[{name:"CPU %",color:"#4f8cff",pts:P.filter(p=>p.c!=null).map(p=>({t:p.t,v:p.c}))},
             {name:"内存 %",color:"#f0a33a",pts:P.filter(p=>p.m!=null).map(p=>({t:p.t,v:p.m}))}];
 const docS=[{name:"体积 MB",pts:P.map(p=>({t:p.t,v:p.b/1048576}))}];
 window._ovData={svc:svcS,res:resS,doc:docS};
 drawChart($("#cSvc"),svcS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 drawChart($("#cRes"),resS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 drawChart($("#cDoc"),docS,{zero:true,h:150,fmt:v=>v.toFixed(1)+"M"});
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