#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""微信公众号文章 → Markdown（零依赖，只用标准库）

用法:
    python3 wechat_md.py <文章URL> <目标目录>

产物（与语雀下载保持一致的结构）:
    <目标目录>/<标题>.md
    <目标目录>/<标题>/img_001.png ...
"""
from __future__ import annotations

import datetime
import hashlib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

VOID = {"br", "img", "hr", "meta", "link", "input", "source", "area",
        "base", "col", "embed", "param", "track", "wbr", "mpvideo"}

SKIP_TAGS = {"script", "style", "svg", "iframe", "mpvideo", "mp-common-videosnap",
             "mp-miniprogram", "qqmusic", "audio", "video"}

# 这些命令后紧跟 -x 时几乎一定是选项；刻意排除 firewall-cmd / apt-get /
# docker-compose / ssh-keygen / yum-config-manager 等本身就是连字符的命令。
CMD_WHITELIST = {
    "sed", "ping", "mkdir", "cp", "chown", "chmod", "rm", "mv", "tar", "ls", "cat",
    "grep", "egrep", "curl", "wget", "echo", "ln", "touch", "find", "awk", "cut",
    "sort", "uniq", "head", "tail", "du", "df", "ps", "kill", "journalctl", "systemctl",
    "mount", "umount", "useradd", "usermod", "groupadd", "passwd", "crontab", "rsync",
    "chkconfig", "unzip", "zip", "nohup", "tee", "source", "export",
}


def log(msg=""):
    print(msg, flush=True)


# ---------------------------------------------------------------- 迷你 DOM
class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.children = []
        self.parent = parent

    def get(self, k, default=""):
        return self.attrs.get(k, default) or default

    def find_all(self, tag=None):
        out = []
        for ch in self.children:
            if isinstance(ch, Node):
                if tag is None or ch.tag == tag:
                    out.append(ch)
                out.extend(ch.find_all(tag))
        return out

    def find_id(self, ident):
        for ch in self.children:
            if isinstance(ch, Node):
                if ch.get("id") == ident:
                    return ch
                hit = ch.find_id(ident)
                if hit is not None:
                    return hit
        return None

    def text(self):
        buf = []
        for ch in self.children:
            if isinstance(ch, str):
                buf.append(ch)
            else:
                buf.append(ch.text())
        return "".join(buf)


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        node = self.cur
        while node is not None and node.tag != tag:
            node = node.parent
        if node is not None and node.parent is not None:
            self.cur = node.parent

    def handle_data(self, data):
        if data:
            self.cur.children.append(data)


# ---------------------------------------------------------------- 抓取
def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Referer": "https://mp.weixin.qq.com/",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read()
    for enc in ("utf-8", "gbk"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def check_url(url):
    """只接受 mp.weixin.qq.com 的文章链接，挡掉 SSRF。"""
    u = urllib.parse.urlparse((url or "").strip())
    if u.scheme not in ("http", "https"):
        raise ValueError("链接格式不对，要以 https:// 开头")
    host = (u.hostname or "").lower()
    if host not in ("mp.weixin.qq.com", "mp.weixin.qq.cn"):
        raise ValueError("只支持 mp.weixin.qq.com 的公众号文章链接")


# ---------------------------------------------------------------- 元信息
def parse_meta(page):
    meta = {}
    m = re.search(r"var\s+msg_title\s*=\s*[\"']([^\"']*)", page)
    if m:
        meta["title"] = html.unescape(m.group(1)).strip()
    else:
        m = re.search(r'<h1[^>]*class="[^"]*rich_media_title[^"]*"[^>]*>(.*?)</h1>',
                      page, re.S)
        meta["title"] = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else "未命名文章"
    m = re.search(r"var\s+nickname\s*=\s*htmlDecode\(\"([^\"]*)\"\)", page)
    if m:
        meta["author"] = html.unescape(m.group(1)).strip()
    else:
        m = re.search(r'id="js_name"[^>]*>([^<]{1,40})', page)
        meta["author"] = html.unescape(m.group(1)).strip() if m else ""
    m = re.search(r"var\s+ct\s*=\s*[\"']?(\d{10})", page)
    if m:
        meta["date"] = datetime.datetime.fromtimestamp(int(m.group(1))).strftime("%Y-%m-%d")
    else:
        meta["date"] = ""
    return meta


# ---------------------------------------------------------------- 空格修复
def fix_cmd_spaces(code):
    changes, out = [], []
    for ln in code.split("\n"):
        orig = ln
        while True:
            new = re.sub(r"(--[A-Za-z0-9][\w-]*?)--([A-Za-z][\w-]*)", r"\1 --\2", ln)
            if new == ln:
                break
            ln = new

        def repl(m):
            cmd, opt = m.group(1), m.group(2)
            return "%s %s" % (cmd, opt) if cmd in CMD_WHITELIST else m.group(0)

        ln = re.sub(r"\b([a-z][a-z0-9_]{1,15})(-[a-zA-Z0-9])", repl, ln)
        ln = re.sub(r"(\s-[A-Za-z0-9]+)(['\"])", r"\1 \2", ln)
        if ln != orig:
            changes.append((orig.strip(), ln.strip()))
        out.append(ln)
    return "\n".join(out), changes


# ---------------------------------------------------------------- 渲染
class Ctx:
    def __init__(self, asset_dir, prefix="assets/"):
        self.asset_dir = asset_dir
        self.prefix = prefix
        self.seq = 0
        self.cache = {}
        self.warn = []
        self.fixes = []
        self.images = 0


def save_image(src, ctx):
    if not src:
        return ""
    if src.startswith("//"):
        src = "https:" + src
    if "mmbiz" not in src and "qpic.cn" not in src:
        return ""
    key = hashlib.md5(src.encode()).hexdigest()[:12]
    if key in ctx.cache:
        return ctx.cache[key]
    ctx.seq += 1
    ext = ".png"
    m = re.search(r"wx_fmt=(\w+)", src)
    if m:
        ext = "." + m.group(1)
    elif ".jpg" in src.lower():
        ext = ".jpg"
    elif ".gif" in src.lower():
        ext = ".gif"
    name = "img_%03d%s" % (ctx.seq, ext)
    path = ctx.asset_dir / name
    for _ in range(2):
        try:
            req = urllib.request.Request(src, headers={
                "User-Agent": UA, "Referer": "https://mp.weixin.qq.com/"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            if len(data) < 200:
                raise ValueError("返回内容过小，可能被防盗链拦了")
            path.write_bytes(data)
            ctx.images += 1
            rel = ctx.prefix + name
            ctx.cache[key] = rel
            log("      %s  %.1f KB" % (name, len(data) / 1024))
            return rel
        except Exception as e:  # noqa: BLE001
            last = e
    ctx.warn.append("图片 %s 下载失败：%s" % (name, last))
    log("      ! %s 失败：%s" % (name, last))
    return ""


def inline(el, ctx):
    out = []
    for ch in el.children:
        if isinstance(ch, str):
            out.append(ch.replace("\u00a0", " ").replace("\u200b", ""))
            continue
        tag = ch.tag
        if tag in SKIP_TAGS:
            continue
        if tag == "br":
            out.append("\n")
            continue
        if tag == "img":
            rel = save_image(ch.get("data-src") or ch.get("src"), ctx)
            if rel:
                out.append("![](%s)" % rel)
            continue
        inner = inline(ch, ctx)
        if tag in ("strong", "b"):
            s = inner.strip()
            out.append("**%s**" % s if s else "")
        elif tag in ("em", "i"):
            s = inner.strip()
            out.append("*%s*" % s if s else "")
        elif tag == "code":
            s = inner.strip()
            out.append("`%s`" % s if s else "")
        elif tag == "a":
            href = ch.get("href")
            s = inner.strip()
            if s and href.startswith("http"):
                out.append("[%s](%s)" % (s, href))
            else:
                out.append(s)
        else:
            out.append(inner)
    return "".join(out)


def render(el, ctx):
    tag = el.tag
    mdtype = el.get("mdtype")
    if tag in SKIP_TAGS:
        return []

    if re.fullmatch(r"h[1-6]", tag):
        txt = inline(el, ctx).strip().replace("\n", " ")
        return ["%s %s" % ("#" * int(tag[1]), txt)] if txt else []

    if tag == "pre":
        for br in el.find_all("br"):
            br.tag = "#br"
        blocks = []
        buf = []

        def walk(n):
            for c in n.children:
                if isinstance(c, str):
                    buf.append(c.replace("\u00a0", " ").replace("\u200b", ""))
                elif c.tag == "#br":
                    buf.append("\n")
                elif c.tag == "br":
                    buf.append("\n")
                else:
                    walk(c)

        walk(el)
        code = "".join(buf).replace("\r", "")
        code = re.sub(r"\n{3,}", "\n\n", code).strip("\n")
        if not code.strip():
            return []
        lang = (el.get("lang") or "").strip()
        if not lang:
            m = re.search(r"language-([\w+-]+)", el.get("class"))
            if m:
                lang = m.group(1)
        code, ch = fix_cmd_spaces(code)
        ctx.fixes.extend(ch)
        return ["```%s\n%s\n```" % (lang, code)]

    if tag == "table":
        rows = []
        for tr in el.find_all("tr"):
            cells = [inline(td, ctx).strip().replace("\n", " ") for td in tr.find_all("td")]
            if not cells:
                cells = [inline(td, ctx).strip().replace("\n", " ") for td in tr.find_all("th")]
            if cells:
                rows.append(cells)
        if not rows:
            return []
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        lines = ["| " + " | ".join(rows[0]) + " |",
                 "| " + " | ".join(["---"] * width) + " |"]
        for r in rows[1:]:
            lines.append("| " + " | ".join(r) + " |")
        return ["\n".join(lines)]

    if tag in ("ul", "ol"):
        out = []
        for i, li in enumerate([c for c in el.children if isinstance(c, Node) and c.tag == "li"], 1):
            marker = "%d." % i if tag == "ol" else "-"
            txt = re.sub(r"\s*\n\s*", " ", inline(li, ctx).strip())
            if txt:
                out.append("%s %s" % (marker, txt))
        return ["\n".join(out)] if out else []

    if tag == "blockquote":
        sub = []
        for ch in el.children:
            if isinstance(ch, Node):
                sub.extend(render(ch, ctx))
        if not sub:
            txt = inline(el, ctx).strip()
            return ["> " + txt] if txt else []
        out = []
        for b in sub:
            for line in b.split("\n"):
                out.append("> " + line)
        return out

    if tag == "p" or mdtype == "paragraph":
        txt = inline(el, ctx)
        txt = re.sub(r"[ \t]+\n", "\n", txt).strip()
        if not txt:
            return []
        return [txt]

    if tag == "img":
        rel = save_image(el.get("data-src") or el.get("src"), ctx)
        return ["![](%s)" % rel] if rel else []

    out = []
    for ch in el.children:
        if isinstance(ch, Node):
            out.extend(render(ch, ctx))
    return out


def safe_dirname(title):
    t = re.sub(r'[\\/:*?"<>|\r\n\t]', "", title or "").strip().strip(".")
    t = re.sub(r"\s+", " ", t)
    return (t[:60] or "未命名文章")


def ensure_home(dest_dir):
    """知识库根目录补一个 index.md，否则 /<目录>/ 会 404。

    用 <!-- SECTION-LIST --> 让 hooks/index_listing.py 在构建时自动列出文章，
    因此导入新文章不需要重写首页。
    """
    p = dest_dir / "index.md"
    if p.exists():
        return False
    p.write_text(
        "# %s\n\n"
        "本页由管理面板「微信」导入的文章自动汇总，构建时刷新列表。\n\n"
        "<!-- SECTION-LIST -->\n" % dest_dir.name,
        encoding="utf-8")
    log("      已补建知识库首页 %s" % p)
    return True


def convert(url, dest_dir):
    check_url(url)
    log("[1/6] 抓取页面 …")
    page = fetch(url)
    if "js_content" not in page:
        if re.search(r"环境异常|去验证|请输入验证码|访问过于频繁", page):
            raise RuntimeError("被微信风控拦了（要验证码）。稍等几分钟再试，或在浏览器里打开一次后再抓。")
        raise RuntimeError("页面里没找到正文，可能链接失效或文章已删除")
    meta = parse_meta(page)
    log("      标题：%s" % meta["title"])
    log("      公众号：%s" % (meta["author"] or "（未识别）"))
    log("      发布：%s" % (meta["date"] or "（未识别）"))

    log("[2/6] 解析正文 …")
    b = Builder()
    b.feed(page)
    body = b.root.find_id("js_content")
    if body is None:
        raise RuntimeError("正文容器 js_content 解析失败")

    slug = safe_dirname(meta["title"])
    art_dir = dest_dir / slug          # 图片直接放这个同名文件夹里
    asset_dir = art_dir
    asset_dir.mkdir(parents=True, exist_ok=True)
    for old in asset_dir.glob("img_*"):
        try:
            old.unlink()
        except OSError:
            pass

    ctx = Ctx(asset_dir, prefix=slug + "/")
    blocks = []
    for ch in body.children:
        if isinstance(ch, Node):
            blocks.extend(render(ch, ctx))

    log("[3/6] 图片：%d 张下载完成，%d 张失败" % (ctx.images, len(ctx.warn)))

    lines = [x.strip("\n") for x in blocks if x and x.strip()]
    text = "\n\n".join(lines)
    text = re.sub(r"\n{4,}", "\n\n\n", text)

    log("[4/6] 生成 Markdown …")
    fm = [
        "---",
        "title: %s" % json.dumps(meta["title"], ensure_ascii=False),
        "author: %s" % json.dumps(meta["author"], ensure_ascii=False),
        "date: %s" % meta["date"],
        "source: %s" % url,
        "tags: [wechat]",
        "---",
        "",
    ]
    md = "\n".join(fm) + text + "\n"
    out = dest_dir / (slug + ".md")
    # 落盘前先净化：去掉头尾引流/关注/推荐阅读/广告图，删掉正文里的运营话术
    try:
        import doc_clean
        cleaned, _h, _t, _i = doc_clean.clean_text(md)
        if cleaned != md:
            doc_clean.purge_assets(str(out), md, cleaned)
            md = cleaned
            log("      已净化：去掉头尾引流与广告段落")
    except Exception as e:  # noqa: BLE001
        log("      ! 净化跳过：%s" % e)
    out.write_text(md, encoding="utf-8")

    log("[5/6] 写入 %s" % out)
    ensure_home(dest_dir)
    words = len(re.sub(r"\s", "", text))
    log("[6/6] 完成：%d 字，%d 张图，%d 个代码块，%d 处空格修复" % (
        words, ctx.images, text.count("```") // 2, len(ctx.fixes)))
    if ctx.fixes:
        log("      空格修复明细：")
        for a, bb in ctx.fixes[:20]:
            log("        - %s" % a[:70])
            log("        + %s" % bb[:70])
    for w in ctx.warn:
        log("      ! " + w)
    return {"title": meta["title"], "path": str(out), "words": words,
            "images": ctx.images, "fixes": len(ctx.fixes)}


def main():
    if len(sys.argv) < 3:
        log("用法: python3 wechat_md.py <文章URL> <目标目录>")
        return 2
    url = sys.argv[1].strip()
    dest = Path(sys.argv[2]).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    try:
        r = convert(url, dest)
        log("OK %s" % json.dumps(r, ensure_ascii=False))
        return 0
    except Exception as e:  # noqa: BLE001
        log("失败：%s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())