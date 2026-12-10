#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网页 / GitHub Markdown → Markdown（零依赖，只用标准库）

用法:
    python3 web_md.py <URL> <目标目录> [--force]

行为:
    1) github.com/<owner>/<repo>/blob/<ref>/<path>.md  → 换成 raw.githubusercontent.com 直取原文
    2) github.com/<owner>/<repo>（仓库首页）           → 依次试 README.md / readme.md / README_CN.md
    3) 其它以 .md 结尾的地址                            → 当作纯文本 Markdown 直接存
    4) 其它网页                                        → 抓 HTML，挑正文容器，转成 Markdown

产物（与语雀 / 公众号下载保持一致的目录结构）:
    <目标目录>/<标题>/index.md
"""
from __future__ import annotations

import datetime
import hashlib
import html
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

VOID = {"br", "img", "hr", "meta", "link", "input", "source", "area", "base",
        "col", "embed", "param", "track", "wbr"}

SKIP = {"script", "style", "svg", "noscript", "iframe", "nav", "header", "footer",
        "aside", "form", "button", "select", "textarea", "video", "audio", "canvas"}

BAD_NAME = re.compile(r'[\\/:*?"<>|\r\n\t]+')


def log(*a):
    print(*a, flush=True)


def fetch(url: str, timeout: int = 25, tries: int = 2) -> tuple[bytes, str]:
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,text/plain,*/*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    })
    last = None
    for i in range(max(1, tries)):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(), r.headers.get("Content-Type", "") or ""
        except urllib.error.HTTPError:
            raise
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5)
    raise last


def mirrors(url: str) -> list:
    """GitHub 直连不稳时的备用镜像（jsdelivr 无需登录）。"""
    m = re.match(r"^https?://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)$", url)
    if m:
        owner, repo, ref, path = m.groups()
        return ["https://cdn.jsdelivr.net/gh/%s/%s@%s/%s" % (owner, repo, ref, path),
                "https://github.moeyy.xyz/%s" % url]
    return []


def to_raw(url: str) -> str:
    """github.com/.../blob/... → raw.githubusercontent.com/...；仓库首页 → README 候选"""
    m = re.match(r"^https?://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)$", url)
    if m:
        owner, repo, ref, path = m.groups()
        return "https://raw.githubusercontent.com/%s/%s/%s/%s" % (owner, repo, ref, path)
    m = re.match(r"^https?://github\.com/([^/]+)/([^/]+)/?$", url)
    if m:
        owner, repo = m.groups()
        return "https://raw.githubusercontent.com/%s/%s/HEAD/README.md" % (owner, repo)
    return url


class MD(HTMLParser):
    """够用的 HTML → Markdown：标题、段落、列表、代码、引用、链接、图片、表格。"""

    def __init__(self, base: str):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.out: list[str] = []
        self.buf: list[str] = []
        self.skip = 0
        self.pre = 0
        self.list_stack: list[str] = []
        self.quote = 0
        self.li_open = False
        self.href = ""
        self.in_table = 0
        self.row: list[str] = []
        self.cell = ""
        self.title = ""
        self.in_h1 = False

    # ---------- 工具 ----------
    def abs_url(self, u: str) -> str:
        u = html.unescape(u or "").strip()
        if not u or u.startswith(("data:", "javascript:")):
            return ""
        return urllib.parse.urljoin(self.base, u)

    def flush(self, end: str = "\n\n"):
        s = "".join(self.buf)
        self.buf = []
        s = re.sub(r"[ \t\u3000]+", " ", s)
        s = re.sub(r"\s*\n\s*", " ", s).strip()
        if not s:
            return
        if self.quote:
            s = "> " + s
        if self.li_open:
            s = s
        self.out.append(s + end)

    def emit(self, line: str, end: str = "\n\n"):
        self.flush()
        self.out.append(line + end)

    # ---------- 事件 ----------
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP:
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "title":
            self.in_title = True
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.flush()
            self.out.append("\n" + "#" * int(tag[1]) + " ")
            if tag == "h1":
                self.in_h1 = True
        elif tag == "p":
            self.flush()
        elif tag == "br":
            self.buf.append("  \n")
        elif tag == "hr":
            self.emit("---")
        elif tag == "pre":
            self.flush()
            self.out.append("\n```\n")
            self.pre += 1
        elif tag == "code" and not self.pre:
            self.buf.append("`")
        elif tag in ("ul", "ol"):
            self.flush()
            self.list_stack.append(tag)
        elif tag == "li":
            self.flush("\n" if not self.li_open else "\n")
            indent = "  " * max(0, len(self.list_stack) - 1)
            self.out.append("\n" + indent + ("1. " if self.list_stack[-1:] == ["ol"] else "- "))
            self.li_open = True
        elif tag == "blockquote":
            self.flush()
            self.quote += 1
        elif tag == "a":
            self.href = self.abs_url(a.get("href", ""))
        elif tag == "img":
            src = self.abs_url(a.get("src") or a.get("data-src") or "")
            alt = (a.get("alt") or "").replace("]", "")
            if src:
                self.buf.append("![%s](%s)" % (alt, src))
        elif tag in ("strong", "b"):
            self.buf.append("**")
        elif tag in ("em", "i"):
            self.buf.append("*")
        elif tag == "table":
            self.flush()
            self.in_table += 1
        elif tag == "tr" and self.in_table:
            self.row = []
        elif tag in ("td", "th") and self.in_table:
            self.cell = ""

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            if tag == "h1":
                self.in_h1 = False
            self.flush()
        elif tag == "p":
            self.flush()
        elif tag == "pre":
            self.pre = max(0, self.pre - 1)
            self.out.append("\n```\n")
        elif tag == "code" and not self.pre:
            self.buf.append("`")
        elif tag in ("ul", "ol"):
            self.flush()
            if self.list_stack:
                self.list_stack.pop()
            self.li_open = False
        elif tag == "li":
            self.flush("\n")
            self.li_open = False
        elif tag == "blockquote":
            self.flush()
            self.quote = max(0, self.quote - 1)
        elif tag == "a":
            if self.href:
                txt = "".join(self.buf).strip()
                self.buf = []
                self.buf.append("[%s](%s)" % (re.sub(r"\s+", " ", txt) or self.href, self.href))
            self.href = ""
        elif tag in ("strong", "b"):
            self.buf.append("**")
        elif tag in ("em", "i"):
            self.buf.append("*")
        elif tag in ("td", "th") and self.in_table:
            self.row.append(re.sub(r"\s+", " ", self.cell).strip())
            self.cell = ""
        elif tag == "tr" and self.in_table:
            if self.row:
                self.out.append("\n| " + " | ".join(self.row) + " |")
                if len([1 for l in self.out[-3:] if l.startswith("\n| ")]) <= 1:
                    self.out.append("\n|" + "---|" * len(self.row))
            self.row = []
        elif tag == "table":
            self.in_table = max(0, self.in_table - 1)
            self.flush()

    def handle_data(self, data):
        if self.skip or not data:
            return
        if data.strip() in ("¶", "§", "&para;"):
            return
        if getattr(self, "in_title", False):
            self.title += data
            return
        if self.in_h1:
            self.title += data
        if self.in_table:
            self.cell += data
            return
        if self.pre:
            self.out.append(data.replace("```", "ˋˋˋ"))
            return
        self.buf.append(data)

    def result(self) -> str:
        self.flush()
        txt = "".join(self.out)
        txt = re.sub(r"\n{3,}", "\n\n", txt)
        txt = re.sub(r"[ \t]+\n", "\n", txt)
        return txt.strip()


def pick_main(html_text: str) -> str:
    """挑正文容器：article > main > 常见 class > body"""
    html_text = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", "", html_text)
    for pat in (r"(?is)<article[^>]*>(.*?)</article>",
                r"(?is)<main[^>]*>(.*?)</main>",
                r'(?is)<div[^>]+(?:id|class)="[^"]*(?:content|article|post|markdown|entry|detail)[^"]*"[^>]*>(.*?)</div>\s*</div>',
                r"(?is)<body[^>]*>(.*?)</body>"):
        m = re.search(pat, html_text)
        if m and len(m.group(1)) > 400:
            return m.group(1)
    return html_text


def slugify(title: str, url: str) -> str:
    s = BAD_NAME.sub(" ", title or "").strip()
    s = re.sub(r"\s+", "-", s)[:80]
    if not s:
        s = hashlib.md5(url.encode("utf-8")).hexdigest()[:10]
    return s


def main() -> int:
    if len(sys.argv) < 3:
        log("用法: web_md.py <URL> <目标目录>")
        return 2
    url = sys.argv[1].strip()
    dest = Path(sys.argv[2]).resolve()
    dest.mkdir(parents=True, exist_ok=True)

    target = to_raw(url)
    log("源地址: %s" % url)
    if target != url:
        log("换成原始地址: %s" % target)

    got = None
    for cand in [target] + mirrors(target):
        try:
            raw, ctype = fetch(cand, timeout=20, tries=2)
            if raw:
                got = (raw, ctype, cand)
                if cand != target:
                    log("直连失败，改用镜像: %s" % cand)
                break
            log("空响应，换下一个地址: %s" % cand)
        except urllib.error.HTTPError as e:
            log("拉取失败 HTTP %s: %s" % (e.code, cand))
        except Exception as e:  # noqa: BLE001
            log("拉取失败: %r  %s" % (e, cand))
    if not got:
        log("所有地址都失败，放弃")
        return 1
    raw, ctype, target = got

    text = raw.decode("utf-8", "replace")
    is_md = (target.lower().split("?")[0].endswith((".md", ".markdown"))
             or "markdown" in ctype or target.startswith("https://raw.githubusercontent.com/"))

    title = ""
    if is_md:
        body = text
        m = re.search(r"^#\s+(.+)$", body, re.M)
        if m:
            title = m.group(1).strip()
        if not title and target.startswith("https://raw.githubusercontent.com/"):
            parts = target.split("/")
            if len(parts) >= 6:
                title = "%s/%s" % (parts[3], parts[4])
    else:
        m = re.search(r"(?is)<title[^>]*>(.*?)</title>", text)
        title = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m else ""
        p = MD(target)
        p.feed(pick_main(text))
        body = p.result()
        if not title:
            title = (p.title or "").strip()
        if not title:
            title = urllib.parse.urlparse(url).path.rsplit("/", 1)[-1] or "未命名"

    if not body.strip():
        log("正文为空，放弃")
        return 1

    safe = slugify(title, url)
    outdir = dest / safe
    outdir.mkdir(parents=True, exist_ok=True)
    head = ["---",
            "title: %s" % re.sub(r"\s+", " ", title).strip().replace("\n", " "),
            "source: %s" % url,
            "date: %s" % datetime.date.today().isoformat(),
            "---", ""]
    (outdir / "index.md").write_text("\n".join(head) + body + "\n", encoding="utf-8")
    log("写入: %s（%d 字）" % (outdir / "index.md", len(body)))
    return 0


if __name__ == "__main__":
    sys.exit(main())