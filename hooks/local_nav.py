"""内网构建专用：把「待归档」挂到一级导航（顶部标签栏，与 Linux运维/kylin 并列）。

为什么用 hook 而不是往 docs/.pages 里写 `待归档`：
6.15.4 踩过坑 —— Pages 构建走 mkdocs.yml，待归档被 exclude_docs 排除，
`.pages` 里一旦列了它，mkdocs-awesome-pages 会报
`Nav entry "待归档" not found` 让整个发布失败。

这里只在 `-f .mkdocs.inner.yml` / `mkdocs.local.yml` 的构建里注入，
公网构建完全不经过，因此不会影响 Release / Pages。

层级（6.33 起按磁盘结构完整铺开，与 Linux运维 / kylin 的目录树一致）：
    待归档
      index（待归档知识库）
      微信专辑
        index + 各专辑（Section）
          index + 该专辑下每一篇文章（逐篇进左侧目录）
      微信文章 / 网页下载 同理
文章标题取 md 的 H1，取不到退回文件名（去 .md），排序按自然序（001 < 002 < 010）。
"""

import os
import re

ROOT = "待归档"
ALLOWED_CONF = (".mkdocs.inner.yml", "mkdocs.local.yml")

_NUM = re.compile(r"(\d+)")
_H1 = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
_FM_TITLE = re.compile(r"^title:\s*(.+?)\s*$", re.MULTILINE)


def _src(f):
    return str(getattr(f, "src_path", "")).replace("\\", "/")


def _natural(s):
    """自然序：把数字段按数值比较，避免 10 排在 2 前面。"""
    return [int(t) if t.isdigit() else t.lower() for t in _NUM.split(s)]


def _title_of(abs_path, fallback):
    """优先 H1，其次 front matter 的 title，再退回文件名。只读前 8KB。"""
    try:
        with open(abs_path, encoding="utf-8", errors="ignore") as fh:
            text = fh.read(8192)
    except (OSError, AttributeError, TypeError):
        return fallback
    m = _H1.search(text)
    if m:
        return m.group(1).strip()
    m = _FM_TITLE.search(text)
    if m:
        return m.group(1).strip().strip('"\'')
    return fallback


def on_nav(nav, config, files):
    conf = os.path.basename(str(config.get("config_file_path") or ""))
    if conf not in ALLOWED_CONF:
        return nav
    # 已经注入过（或别的 hook 已建）就不要再建一次，否则 Page 会重复进 nav
    for it in nav.items:
        if getattr(it, "title", "") == ROOT and getattr(it, "is_section", False):
            return nav

    from mkdocs.structure.nav import Section
    from mkdocs.structure.pages import Page

    # ---- 一次遍历建出目录树 ----
    tree = {}
    for f in files:
        s = _src(f)
        if not s.startswith(ROOT + "/") or not s.lower().endswith(".md"):
            continue
        parts = s.split("/")
        for i in range(1, len(parts)):
            d = "/".join(parts[:i])
            node = tree.setdefault(d, {"files": {}, "dirs": set()})
            if i < len(parts) - 1:
                node["dirs"].add("/".join(parts[: i + 1]))
            else:
                node["files"][parts[-1]] = f

    if not tree:
        return nav

    def build(dir_rel):
        node = tree.get(dir_rel) or {"files": {}, "dirs": set()}
        kids = []

        # 1) 目录自身首页
        ifile = node["files"].get("index.md")
        if ifile is not None:
            kids.append(Page(_title_of(ifile.abs_src_path, dir_rel.rsplit("/", 1)[-1]), ifile, config))

        # 2) 直接子文章（index.md 之外），自然序
        for name in sorted((n for n in node["files"] if n.lower() != "index.md"), key=_natural):
            f = node["files"][name]
            kids.append(Page(_title_of(f.abs_src_path, name[:-3]), f, config))

        # 3) 子目录 → Section（标题优先取该目录 index.md 的 H1）
        for d in sorted(node["dirs"], key=lambda p: _natural(p.rsplit("/", 1)[-1])):
            sub = build(d)
            if not sub:
                continue
            name = d.rsplit("/", 1)[-1]
            dnode = tree.get(d) or {}
            dindex = (dnode.get("files") or {}).get("index.md")
            title = _title_of(dindex.abs_src_path, name) if dindex is not None else name
            sec = Section(title, sub)
            for c in sub:
                c.parent = sec
            kids.append(sec)

        return kids

    kids = build(ROOT)
    if not kids:
        return nav

    sec = Section(ROOT, kids)
    sec.parent = nav
    for k in kids:
        k.parent = sec
    nav.items.append(sec)

    def add_pages(node):
        if getattr(node, "is_page", False):
            if node not in nav.pages:
                nav.pages.append(node)
        elif getattr(node, "is_section", False):
            for c in node.children:
                add_pages(c)

    for k in kids:
        add_pages(k)
    return nav
