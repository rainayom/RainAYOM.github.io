#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""微信公众号「专辑」→ 一组独立 Markdown 文档 + 目录主页

用法:
    python3 wechat_album.py <专辑URL> <目标目录> [--force] [--limit N] [--delay S]

产物:
    <目标目录>/<专辑名>/index.md          ← 目录主页（链接到每一篇）
    <目标目录>/<专辑名>/001-标题.md        ← 单篇文档
    <目标目录>/<专辑名>/001-标题/          ← 单篇图片
    <目标目录>/<专辑名>/.album.json        ← 增量状态（下次只补新增）

专辑页走微信的 action=getalbum 接口（加 &f=json 直接拿结构化列表），
分页靠 begin_msgid + begin_itemidx，每页 10 篇。单篇正文复用 wechat_md.convert()。
"""
from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wechat_md  # noqa: E402

UA = wechat_md.UA
STATE = ".album.json"


def log(msg=""):
    print(msg, flush=True)


# ---------------------------------------------------------------- 链接解析
def parse_album_url(url):
    """从专辑链接里取 __biz / album_id；不合格直接报错。"""
    u = urllib.parse.urlparse((url or "").strip())
    if u.scheme not in ("http", "https"):
        raise ValueError("链接格式不对，要以 https:// 开头")
    if (u.hostname or "").lower() not in ("mp.weixin.qq.com", "mp.weixin.qq.cn"):
        raise ValueError("只支持 mp.weixin.qq.com 的专辑链接")
    q = urllib.parse.parse_qs(u.query)
    biz = (q.get("__biz") or [""])[0]
    album = (q.get("album_id") or q.get("albumid") or [""])[0]
    if not album:
        raise ValueError("链接里没有 album_id，请从专辑页面复制完整地址")
    return biz, album


# ---------------------------------------------------------------- 抓列表
def fetch_json(url, retry=3):
    last = None
    for i in range(retry):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Referer": "https://mp.weixin.qq.com/",
                "Accept": "application/json, text/plain, */*",
                "Accept-Language": "zh-CN,zh;q=0.9",
            })
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 + i * 3)
    raise RuntimeError("专辑列表拉取失败：%s" % last)


def article_url(biz, album, msgid, idx, count=10):
    return ("https://mp.weixin.qq.com/mp/appmsgalbum?__biz=%s&action=getalbum"
            "&album_id=%s&scene=21&f=json&count=%d&begin_msgid=%s&begin_itemidx=%s"
            % (biz, album, count, msgid, idx))


def list_articles(url):
    """返回 (base_info, articles)，articles 已按 pos_num 升序、按 msgid+itemidx 去重。"""
    biz, album = parse_album_url(url)
    root = ("https://mp.weixin.qq.com/mp/appmsgalbum?__biz=%s&action=getalbum"
            "&album_id=%s&scene=21&f=json" % (biz, album))
    data = fetch_json(root)
    resp = data.get("getalbum_resp") or {}
    base = resp.get("base_info") or {}
    total = int(base.get("article_count") or 0)
    arts, seen = [], set()
    page = 0
    while True:
        page += 1
        cur = resp.get("article_list") or []
        for a in cur:
            key = (str(a.get("msgid")), str(a.get("itemidx")))
            if key in seen:
                continue
            seen.add(key)
            arts.append(a)
        log("      第 %d 页：%d 条，累计 %d/%d" % (page, len(cur), len(arts), total or 0))
        if str(resp.get("continue_flag")) != "1":
            break
        if not cur:
            break
        if total and len(arts) >= total:
            break
        if page > 80:
            break
        last = cur[-1]
        resp = fetch_json(article_url(biz, album, last["msgid"], last["itemidx"]))["getalbum_resp"]
        time.sleep(0.6)
    arts.sort(key=lambda a: int(a.get("pos_num") or 0))
    return base, arts


# ---------------------------------------------------------------- 目录主页
def fmt_date(ts):
    try:
        return datetime.datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d")
    except Exception:  # noqa: BLE001
        return ""


def build_index(album_dir, base, rows):
    title = base.get("title") or album_dir.name
    nick = base.get("nickname") or ""
    desc = (base.get("description") or "").strip().replace("\n", " ")
    read = base.get("read_count") or 0
    total = int(base.get("article_count") or len(rows))
    words = sum(r.get("words") or 0 for r in rows)
    imgs = sum(r.get("images") or 0 for r in rows)
    latest = max([r.get("date") or "" for r in rows] or [""])
    lines = [
        "---",
        "title: %s" % json.dumps(title, ensure_ascii=False),
        "tags: [wechat-album]",
        "---",
        "",
        "# %s" % title,
        "",
    ]
    if desc:
        lines += ["> %s" % desc, ""]
    lines += [
        "| 公众号 | 篇数 | 总字数 | 图片 | 最近更新 |",
        "| --- | --- | --- | --- | --- |",
        "| %s | %d | %s | %d | %s |" % (nick or "—", total, f"{words:,}", imgs, latest or "—"),
        "",
        "共 %d 篇，已收录 %d 篇。点标题进入单篇文档；专辑原文地址："
        " [打开微信专辑](%s)。" % (total, len(rows), base.get("__url") or ""),
        "",
        "| # | 文章 | 字数 | 图片 | 日期 |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for r in rows:
        href = urllib.parse.quote("%s.md" % r["dir"])
        lines.append("| %03d | [%s](%s) | %s | %d | %s |" % (
            r["pos"], r["title"].replace("|", "\\|"), href,
            f'{r["words"]:,}' if r.get("words") else "—",
            r.get("images") or 0, r.get("date") or "—"))
    if len(rows) < total:
        miss = total - len(rows)
        lines += ["", "> 还有 %d 篇未收录（页面可能已删除，或上次抓取被风控中断）。"
                      "重新执行一次即可补齐。" % miss]
    lines.append("")
    (album_dir / "index.md").write_text("\n".join(lines), encoding="utf-8")
    log("      目录主页：%s（%d 行）" % (album_dir / "index.md", len(rows)))


def build_pages(album_dir):
    p = album_dir / ".pages"
    p.write_text("nav:\n  - index.md\n  - ...\n", encoding="utf-8")


# ---------------------------------------------------------------- 主流程
KB_DOCS = Path("/srv/mkdocs/repo/docs")


def _strip_watermark(dir_path):
    """下载落地后清掉右下角公众号水印（依赖 /usr/local/bin/kb-watermark，缺了不影响下载）。"""
    exe = Path("/usr/local/bin/kb-watermark")
    if not exe.exists():
        return
    try:
        rel = Path(dir_path).resolve().relative_to(KB_DOCS).as_posix()
    except Exception:                                        # noqa: BLE001
        return
    try:
        subprocess.run([str(exe), "clean", "--dir", rel], timeout=1800,
                       capture_output=True, check=False)
        log("      去水印完成：%s" % rel)
    except Exception as e:                                   # noqa: BLE001
        log("      ! 去水印跳过：%s" % e)

def _fix_layout(dir_path):
    """下载落地后统一目录规范：正文落 <目录>.md，同名目录只放图片（依赖 /usr/local/bin/kb-layout）。"""
    exe = Path("/usr/local/bin/kb-layout")
    if not exe.exists():
        return
    try:
        subprocess.run([str(exe), "fix", "--root", str(dir_path)], timeout=600,
                       capture_output=True, check=False)
        log("      目录规范检查完成（正文 <文章>.md + 同名图片目录）")
    except Exception as e:                                   # noqa: BLE001
        log("      ! 目录规范跳过：%s" % e)

def sync(url, dest_root, force=False, limit=0, delay=1.5):
    dest_root = Path(dest_root).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    log("[1/4] 读取专辑目录 …")
    base, arts = list_articles(url)
    title = base.get("title") or "微信专辑"
    base["__url"] = url
    album_dir = dest_root / wechat_md.safe_dirname(title)
    album_dir.mkdir(parents=True, exist_ok=True)
    state_p = album_dir / STATE
    state = {}
    if state_p.is_file():
        try:
            state = json.loads(state_p.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            state = {}
    rows = state.get("articles") or []
    by_pos = {int(r["pos"]): r for r in rows if r.get("pos")}
    log("      专辑：%s ｜ 公众号：%s ｜ 共 %s 篇" % (
        title, base.get("nickname") or "—", base.get("article_count") or len(arts)))

    todo = []
    for i, a in enumerate(arts, 1):
        # 有的专辑接口不给 pos_num（全是 0/空），这时按抓取顺序补编号，避免全部落成 000- 互相覆盖
        pos = int(a.get("pos_num") or 0) or i
        rec = by_pos.get(pos)
        slug = wechat_md.safe_dirname(a.get("title") or "")
        d = "%03d-%s" % (pos, slug)
        if rec and (album_dir / (rec["dir"] + ".md")).is_file() and not force:
            continue
        todo.append((pos, d, a))
    if limit:
        todo = todo[:limit]
    log("[2/4] 待下载 %d 篇（已有 %d 篇）" % (len(todo), len(arts) - len(todo)))

    ok = fail = 0
    fails = []
    for n, (pos, d, a) in enumerate(todo, 1):
        log("[3/4] (%d/%d) %03d %s" % (n, len(todo), pos, a.get("title")))
        url_a = a.get("url") or ""
        url_a = url_a.replace("http://", "https://", 1)
        for attempt in (1, 2):
            try:
                r = wechat_md.convert(url_a, album_dir)
                src_md = Path(r["path"])
                src_dir = src_md.with_suffix("")
                tgt_md = album_dir / (d + ".md")
                tgt_dir = album_dir / d
                if src_md.stem != d:
                    txt = src_md.read_text(encoding="utf-8", errors="ignore")
                    txt = txt.replace("](" + src_md.stem + "/", "](" + d + "/")
                    txt = txt.replace('src="' + src_md.stem + "/", 'src="' + d + "/")
                    if tgt_dir.exists():
                        shutil.rmtree(tgt_dir)
                    if src_dir.is_dir():
                        src_dir.rename(tgt_dir)
                    tgt_md.write_text(txt, encoding="utf-8")
                    src_md.unlink()
                r["path"] = str(tgt_md)
                by_pos[pos] = {"pos": pos, "dir": d, "title": r["title"],
                               "words": r["words"], "images": r["images"],
                               "date": fmt_date(a.get("create_time")),
                               "msgid": str(a.get("msgid")), "itemidx": str(a.get("itemidx")),
                               "url": url_a}
                ok += 1
                break
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                if attempt == 2:
                    fail += 1
                    fails.append({"pos": pos, "title": a.get("title"), "err": msg})
                    log("      ! 失败：%s" % msg)
                else:
                    log("      ! 重试一次：%s" % msg)
                    time.sleep(8)
        time.sleep(delay)

    _strip_watermark(album_dir)
    _fix_layout(album_dir)
    log("[4/4] 重写目录主页 …")
    # 按 pos 排序输出；未下载的先跳过
    ordered = [by_pos[k] for k in sorted(by_pos)]
    build_index(album_dir, base, ordered)
    build_pages(album_dir)
    state = {"album": {"title": title, "nickname": base.get("nickname"),
                       "count": int(base.get("article_count") or len(arts)),
                       "url": url, "synced_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
             "articles": ordered}
    state_p.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    words = sum(r.get("words") or 0 for r in ordered)
    imgs = sum(r.get("images") or 0 for r in ordered)
    res = {"album": title, "dir": str(album_dir), "total": len(arts),
           "have": len(ordered), "ok": ok, "fail": fail,
           "words": words, "images": imgs, "fails": fails[:10]}
    log("OK %s" % json.dumps(res, ensure_ascii=False))
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) < 2:
        log("用法: python3 wechat_album.py <专辑URL> <目标目录> [--force] [--limit N] [--delay S]")
        return 2
    limit = 0
    delay = 1.5
    for i, a in enumerate(sys.argv):
        if a == "--limit" and i + 1 < len(sys.argv):
            limit = int(sys.argv[i + 1])
        if a == "--delay" and i + 1 < len(sys.argv):
            delay = float(sys.argv[i + 1])
    try:
        sync(args[0], args[1], force="--force" in flags, limit=limit, delay=delay)
        return 0
    except Exception as e:  # noqa: BLE001
        log("失败：%s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())