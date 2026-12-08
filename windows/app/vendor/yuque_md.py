#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语雀文档 / 知识库 -> Markdown 下载工具  v1.0.0

支持:
    单篇文档    https://www.yuque.com/<用户>/<知识库>/<文档slug>
    整个知识库  https://www.yuque.com/<用户>/<知识库>
                按目录层级生成文件夹与 Markdown，并生成 _目录.md 索引

图片:
    默认把图片下载到与 md 同目录的「<文档名>.assets」文件夹，正文用相对路径，离线可看。
    加 --remote 则保留网络链接，不下载图片。

用法:
    yuque_md                              # 交互模式，粘贴网址
    yuque_md <网址> [输出目录] [选项]

选项:
    --remote         不下载图片，正文保留网络链接
    --workers N      并发线程数，默认 4
    --force          覆盖已存在文件（默认跳过，支持断点续传）
    --all            在文档页上也下载整个知识库

依赖: beautifulsoup4
"""
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from bs4 import BeautifulSoup, NavigableString, Tag
except ImportError:
    sys.stderr.write("缺少依赖 beautifulsoup4，请先安装: pip install beautifulsoup4\n")
    try:
        input("按回车键退出...")
    except Exception:
        pass
    sys.exit(1)

# 保证 Windows 控制台中文正常显示
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

__version__ = "1.0.0"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

_print_lock = threading.Lock()


def log(msg):
    with _print_lock:
        print(msg, flush=True)


# ============================ HTTP ============================
def http_get(url, referer="", binary=False, retries=3, timeout=40):
    headers = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"}
    if referer:
        headers["Referer"] = referer
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
            return raw if binary else raw.decode("utf-8", errors="ignore")
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
        except Exception as e:
            last = e
            time.sleep(1.0 * (attempt + 1))
    raise last


def extract_app_data(html):
    m = re.search(
        r'window\.appData\s*=\s*JSON\.parse\(decodeURIComponent\("([^"]+)"\)\)', html)
    if not m:
        raise RuntimeError("页面未内嵌数据：文档可能私有，或需要登录后查看。")
    return json.loads(urllib.parse.unquote(m.group(1)))


def fetch_doc(doc_id, book_id, referer):
    api = f"https://www.yuque.com/api/docs/{doc_id}?book_id={book_id}"
    data = json.loads(http_get(api, referer=referer))
    if "data" not in data:
        raise RuntimeError(str(data.get("message", data))[:120])
    return data["data"]


# ============================ 转换 ============================
class Converter:
    def __init__(self):
        self.cards = []

    def card_md(self, name, value):
        if value.startswith("data:"):
            value = urllib.parse.unquote(value[5:])
        try:
            vj = json.loads(value) if value else {}
        except Exception:
            vj = {}
        if name == "codeblock":
            code = vj.get("code", "")
            lang = "bash"
            m = (re.match(r"^\s*#!\s*\S*/env\s+(\w+)", code)
                 or re.match(r"^\s*#!\s*\S*/(\w+)", code))
            if m:
                lang = {"sh": "bash", "python3": "python", "py": "python"}.get(
                    m.group(1), m.group(1))
            return "```" + lang + "\n" + code + "\n```"
        if name == "image":
            src = vj.get("src", "")
            alt = vj.get("title") or "图片"
            return f"![{alt}]({src})" if src else ""
        if name == "hr":
            return "---"
        if name == "math":
            src = vj.get("src", "")
            return f"![数学公式]({src})" if src else ""
        return ""

    def inline(self, node):
        out = []
        for child in node.children:
            if isinstance(child, NavigableString):
                out.append(str(child))
                continue
            if not isinstance(child, Tag):
                continue
            n = child.name
            if n == "br":
                out.append("  \n")
            elif n in ("strong", "b"):
                out.append("**" + self.inline(child) + "**")
            elif n in ("em", "i"):
                out.append("*" + self.inline(child) + "*")
            elif n == "code":
                out.append("`" + self.inline(child).strip() + "`")
            elif n == "a":
                href = child.get("href", "")
                txt = self.inline(child).strip()
                out.append(f"[{txt}]({href})" if href else txt)
            else:
                out.append(self.inline(child))
        return "".join(out)

    def convert(self, content):
        content = re.sub(r"<!doctype lake>.*?(?=<h1|<p|<card|<blockquote|<ul|<table)",
                         "", content, flags=re.S | re.I)
        soup = BeautifulSoup(content, "html.parser")

        for card in soup.find_all("card"):
            ph = f"@@CARD{len(self.cards)}@@"
            self.cards.append(self.card_md(card.get("name", ""),
                                           card.get("value", "") or ""))
            card.replace_with(NavigableString(ph))

        def restore(text):
            return re.sub(r"@@CARD(\d+)@@",
                          lambda m: self.cards[int(m.group(1))], text)

        blocks = []

        def add(kind, text):
            text = restore(text)
            if text.strip():
                blocks.append((kind, text.strip()))

        def render_table(table):
            rows = []
            for tr in table.find_all("tr"):
                rows.append([self.inline(td).strip().replace("\n", " ")
                             for td in tr.find_all(["td", "th"])])
            if not rows:
                return
            header = rows[0]
            lines = ["| " + " | ".join(header) + " |",
                     "| " + " | ".join(["---"] * len(header)) + " |"]
            for r in rows[1:]:
                r = r + [""] * (len(header) - len(r))
                lines.append("| " + " | ".join(r[:len(header)]) + " |")
            add("table", "\n".join(lines))

        def render_block(node):
            if isinstance(node, NavigableString):
                t = str(node).strip()
                if t:
                    add("p", t)
                return
            if not isinstance(node, Tag):
                return
            n = node.name
            if n in ("h1", "h2", "h3", "h4"):
                add("h", "#" * int(n[1]) + " " + self.inline(node))
            elif n == "p":
                add("p", self.inline(node))
            elif n == "ul":
                for li in node.find_all("li", recursive=False):
                    add("li", "- " + self.inline(li))
            elif n == "ol":
                for i, li in enumerate(node.find_all("li", recursive=False), 1):
                    add("li", f"{i}. " + self.inline(li))
            elif n == "blockquote":
                for p in node.find_all("p") or [node]:
                    t = self.inline(p).strip()
                    if t:
                        add("quote", "> " + t)
            elif n == "table":
                render_table(node)
            elif n in ("div", "section", "body"):
                for sub in node.children:
                    render_block(sub)

        top = soup.body or soup
        for child in top.children:
            render_block(child)

        out, prev = [], None
        for kind, text in blocks:
            if prev == "li" and kind == "li":
                out.append(text)
            else:
                if out:
                    out.append("")
                out.append(text)
            prev = kind

        text = "\n".join(out)
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip() + "\n"


# ============================ 文件工具 ============================
BAD_CHARS = re.compile(r'[\\/:*?"<>|\r\n\t]')


def safe_name(name, limit=70):
    name = BAD_CHARS.sub("", str(name or "")).strip().strip(".")
    name = re.sub(r"\s+", " ", name)
    if len(name) > limit:
        name = name[:limit].rstrip()
    return name or "未命名"


def unique_path(path, used):
    if path not in used:
        used.add(path)
        return path
    base, ext = os.path.splitext(path)
    i = 2
    while f"{base} ({i}){ext}" in used:
        i += 1
    p = f"{base} ({i}){ext}"
    used.add(p)
    return p


def write_text(path, text):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def guess_img_name(url):
    clean = url.split("?")[0].split("#")[0].rstrip("/")
    fname = os.path.basename(clean)
    fname = safe_name(fname, 80)
    if not re.search(r"\.(png|jpe?g|gif|svg|webp|bmp)$", fname, re.I):
        fname = (fname or "image") + ".png"
    return fname


def unique_img_name(fname, used):
    if fname not in used:
        used.add(fname)
        return fname
    base, ext = os.path.splitext(fname)
    i = 2
    while f"{base}_{i}{ext}" in used:
        i += 1
    name = f"{base}_{i}{ext}"
    used.add(name)
    return name


def download_images(md, md_path, referer):
    """把图片下载到 md 同目录下的 <文档名>.assets，正文改为相对路径。"""
    links = re.findall(r"!\[[^\]]*\]\((https?://[^)\s]+)\)", md)
    if not links:
        return md
    stem = os.path.splitext(os.path.basename(md_path))[0]
    assets_dir = os.path.join(os.path.dirname(md_path), stem + ".assets")
    os.makedirs(assets_dir, exist_ok=True)

    mapping, used = {}, set()
    for url in dict.fromkeys(links):
        fname = unique_img_name(guess_img_name(url), used)
        target = os.path.join(assets_dir, fname)
        if not (os.path.exists(target) and os.path.getsize(target) > 0):
            try:
                raw = http_get(url, referer=referer, binary=True)
                if not raw:
                    raise ValueError("empty")
                with open(target, "wb") as f:
                    f.write(raw)
            except Exception:
                used.discard(fname)
                continue
        mapping[url] = f"{stem}.assets/{fname}"

    for url, rel in mapping.items():
        md = md.replace("](" + url + ")", "](" + rel + ")")

    try:
        if os.path.isdir(assets_dir) and not os.listdir(assets_dir):
            os.rmdir(assets_dir)
    except OSError:
        pass
    return md


def render_doc(data, doc_url, md_path=None, local_images=True):
    conv = Converter()
    body = conv.convert(data.get("content", ""))
    title = data.get("title") or "未命名"
    # 去掉正文里与标题重复的首个一级标题
    body = re.sub(r"^#\s+[^\n]*\n+", "", body, count=1) if body.startswith("# ") else body
    md = f"# {title}\n\n" + body
    if local_images and md_path:
        md = download_images(md, md_path, doc_url)
    return md


# ============================ 目录规划 ============================
def build_plan(toc, root_title=""):
    """返回 [(rel_dir, name, doc_id, slug, kind)]

    kind: 'file' 普通文档 | 'folder' 带子文档的容器 | 'root' 与知识库同名的首页
    """
    nodes = [t for t in toc
             if t.get("visible", 1) and t.get("type") in ("DOC", "TITLE")]
    if not nodes:
        return []
    min_lvl = min(int(n.get("level") or 0) for n in nodes)

    plan, stack = [], []
    for i, n in enumerate(nodes):
        lvl = int(n.get("level") or 0) - min_lvl
        nxt = (int(nodes[i + 1].get("level") or 0) - min_lvl) if i + 1 < len(nodes) else -1
        has_child = nxt > lvl
        while stack and stack[-1][0] >= lvl:
            stack.pop()
        dir_parts = [s[1] for s in stack if s[1]]
        rel_dir = os.path.join(*dir_parts) if dir_parts else ""
        title = safe_name(n.get("title"))

        if n.get("type") == "TITLE":
            stack.append((lvl, title))
            continue

        if has_child and lvl == 0:
            # 根节点（知识库首页）：不额外套一层同名文件夹，正文落在 README.md
            plan.append((rel_dir, title, n.get("doc_id"), n.get("url"), "root"))
            stack.append((lvl, ""))
        elif has_child:
            plan.append((rel_dir, title, n.get("doc_id"), n.get("url"), "folder"))
            stack.append((lvl, title))
        else:
            plan.append((rel_dir, title, n.get("doc_id"), n.get("url"), "file"))
    return plan


# ============================ 下载 ============================
def download_single(url, out_dir, doc, book, opts):
    book_id = book.get("id") or doc.get("book_id")
    print(f"[2/4] 单篇模式 doc={doc['id']} book={book_id}")
    data = fetch_doc(doc["id"], book_id, url)
    if not data.get("content"):
        raise RuntimeError("正文为空（可能私有或无正文）。")
    print("[3/4] 转换 Markdown")
    path = os.path.join(out_dir, safe_name(data.get("title") or "doc") + ".md")
    md = render_doc(data, url, path, opts["images"])
    write_text(path, md)
    print(f"[4/4] 完成 -> {os.path.abspath(path)}")


def download_book(url, out_dir, book, opts):
    book_id = book["id"]
    book_name = book.get("name") or "知识库"
    root_title = safe_name(book_name)
    plan = build_plan(book.get("toc") or [], root_title)
    if not plan:
        raise RuntimeError("目录为空，或该知识库未公开。")

    parts = url.rstrip("/").split("/")
    origin = "/".join(parts[:-1]) if len(parts) >= 2 else url  # .../<用户>
    namespace = parts[-1]

    root = os.path.join(out_dir, root_title)
    print(f"[2/4] 知识库《{book_name}》共 {len(plan)} 篇")
    print(f"      输出: {os.path.abspath(root)}")

    used, tasks = set(), []
    for rel_dir, title, doc_id, slug, kind in plan:
        if kind == "root":
            path = unique_path(os.path.join(root, "README.md"), used)
        elif kind == "folder":
            path = unique_path(os.path.join(root, rel_dir, title, title + ".md"), used)
        else:
            path = unique_path(os.path.join(root, rel_dir, title + ".md"), used)
        doc_url = f"{origin}/{namespace}/{slug}" if slug else f"{origin}/{namespace}"
        tasks.append((path, doc_id, doc_url, title, kind))

    total = len(tasks)
    state = {"done": 0, "ok": 0, "skip": 0}
    failures = []

    def work(task):
        path, doc_id, doc_url, title, kind = task
        if not opts["force"] and os.path.exists(path) and os.path.getsize(path) > 0:
            return ("skip", path, title)
        try:
            data = fetch_doc(doc_id, book_id, doc_url)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise RuntimeError("需访问密码或已私有")
            raise
        content = (data.get("content") or "").strip()
        if not content:
            if kind in ("root", "folder"):
                # 纯目录型文档：生成占位说明，不算失败
                write_text(path, f"# {title}\n\n"
                                 "> 本篇为目录/分类页，原文档无正文，内容见同级子文档。\n")
                return ("stub", path, title)
            raise RuntimeError("正文为空")
        write_text(path, render_doc(data, doc_url, path, opts["images"]))
        return ("ok", path, title)

    print(f"[3/4] 开始下载（并发 {opts['workers']}）")
    with ThreadPoolExecutor(max_workers=opts["workers"]) as ex:
        futures = {ex.submit(work, t): t for t in tasks}
        for fut in as_completed(futures):
            task = futures[fut]
            with _print_lock:
                state["done"] += 1
                n = state["done"]
            rel = os.path.relpath(task[0], root).replace("\\", "/")
            try:
                st, _p, _t = fut.result()
                if st == "skip":
                    state["skip"] += 1
                    log(f"  [{n}/{total}] 跳过 {rel}")
                elif st == "stub":
                    state["ok"] += 1
                    log(f"  [{n}/{total}] 目录页 {rel}")
                else:
                    state["ok"] += 1
                    log(f"  [{n}/{total}] OK   {rel}")
            except Exception as e:
                failures.append((task[3], task[2], str(e)[:120]))
                log(f"  [{n}/{total}] 失败 {rel} — {str(e)[:60]}")

    # 索引
    idx = [f"# {book_name}\n", f"> 来源：{url}  \n"]
    idx.append(f"> 共 {total} 篇，成功 {state['ok']} 篇，"
               f"跳过 {state['skip']} 篇，失败 {len(failures)} 篇\n")
    for path, _id, _url, _title, _kind in tasks:
        rel = os.path.relpath(path, root).replace("\\", "/")
        idx.append(f"- [{rel[:-3]}]({urllib.parse.quote(rel)})")
    write_text(os.path.join(root, "_目录.md"), "\n".join(idx) + "\n")

    if failures:
        lines = ["# 未下载清单\n", "> 以下文档需要在浏览器中单独访问（通常设置了访问密码或已转为私有）。\n"]
        for title, doc_url, err in failures:
            lines.append(f"- [{title}]({doc_url}) — {err}")
        write_text(os.path.join(root, "_未下载清单.md"), "\n".join(lines) + "\n")

    print(f"[4/4] 完成：成功 {state['ok']}，跳过 {state['skip']}，失败 {len(failures)}")
    print(f"      输出目录：{os.path.abspath(root)}")
    if failures:
        print("      未下载（多为需访问密码的文档，已记录到 _未下载清单.md）：")
        for t, _u, e in failures[:20]:
            print(f"        - {t}: {e}")


# ============================ 入口 ============================
def main():
    flags = {"--force": False, "--all": False, "--images": True}
    workers = 4
    pos, argv, i = [], sys.argv[1:], 0
    while i < len(argv):
        a = argv[i]
        if a in ("--remote", "--no-images", "--remote-images"):
            flags["--images"] = False
        elif a in flags:
            flags[a] = True
        elif a == "--workers" and i + 1 < len(argv):
            try:
                workers = max(1, int(argv[i + 1]))
            except ValueError:
                workers = 4
            i += 1
        elif a in ("-h", "--help"):
            print(__doc__)
            return
        elif a in ("-v", "--version"):
            print(f"yuque_md {__version__}")
            return
        else:
            pos.append(a)
        i += 1

    if pos:
        url, out_dir = pos[0], (pos[1] if len(pos) > 1 else ".")
    else:
        print(f"=== 语雀 Markdown 下载工具 v{__version__} ===")
        print("支持：单篇文档 / 整个知识库。")
        url = input("网址: ").strip()
        out_dir = input("输出目录（回车=当前目录）: ").strip() or "."
        if not url:
            print("未输入网址，退出。")
            return

    url = url.split("#")[0].split("?")[0].rstrip("/")
    os.makedirs(out_dir, exist_ok=True)

    print(f"[1/4] 读取页面: {url}")
    app = extract_app_data(http_get(url))
    doc = app.get("doc") if isinstance(app.get("doc"), dict) else None
    book = app.get("book") or {}

    opts = {"images": flags["--images"], "force": flags["--force"],
            "workers": workers}

    doc_mode = bool(doc and doc.get("id")) and not flags["--all"]
    if doc_mode:
        download_single(url, out_dir, doc, book, opts)
    else:
        if not book.get("id"):
            raise RuntimeError("既不是文档页也不是知识库页，请检查网址。")
        download_book(url, out_dir, book, opts)


def _pause():
    try:
        input("\n按回车键退出...")
    except Exception:
        pass


if __name__ == "__main__":
    code = 0
    try:
        main()
    except KeyboardInterrupt:
        print("\n已取消。")
    except Exception as e:
        sys.stderr.write(f"错误: {e}\n")
        code = 1
    if code or len(sys.argv) == 1:
        _pause()
    sys.exit(code)
