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

标题必须与专辑首页右侧表格里的一致，所以取值顺序是：
front matter 的 title（生成器写入的原标题，884/886 篇都有）→ md 的 H1（跳过围栏代码块
里的 `# 注释`）→ 文件名（去掉 .md）。排序按自然序（001 < 002 < 010）。
"""

import os
import re

ROOT = "待归档"
ALLOWED_CONF = (".mkdocs.inner.yml", "mkdocs.local.yml")

_NUM = re.compile(r"(\d+)")
_H1 = re.compile(r"^#\s+(.+?)\s*$")
_FM_TITLE = re.compile(r"^title:\s*(.+?)\s*$")


def _src(f):
    return str(getattr(f, "src_path", "")).replace("\\", "/")


def _natural(s):
    """自然序：把数字段按数值比较，避免 10 排在 2 前面。"""
    return [int(t) if t.isdigit() else t.lower() for t in _NUM.split(s)]


def _clean(t):
    t = (t or "").strip()
    if len(t) >= 2 and t[0] == t[-1] and t[0] in "\"'":
        q = t[0]
        t = t[1:-1]
        # YAML 双引号串里的转义（\" → "，\\ → \），否则目录里会出现反斜杠
        t = t.replace("\\" + q, q).replace("\\\\", "\\")
    return t.strip().strip("*_` ").strip()


def _title_of(abs_path, fallback):
    """front matter title 优先（与右侧表格同源），其次 H1（跳过代码块），最后文件名。"""
    try:
        with open(abs_path, encoding="utf-8", errors="ignore") as fh:
            lines = fh.read(12288).splitlines()
    except (OSError, AttributeError, TypeError):
        return fallback

    fm_title = None
    in_fm = False
    in_code = False
    h1_title = None
    for i, raw in enumerate(lines):
        stripped = raw.strip()
        if i == 0 and stripped == "---":
            in_fm = True
            continue
        if in_fm:
            if stripped == "---" or stripped == "...":
                in_fm = False
                continue
            if fm_title is None:
                m = _FM_TITLE.match(stripped)
                if m:
                    fm_title = _clean(m.group(1))
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code = not in_code
            continue
        if in_code or stripped.startswith("<!--"):
            continue
        if h1_title is None:
            m = _H1.match(raw.rstrip())
            if m:
                h1_title = _clean(m.group(1))

    return fm_title or h1_title or fallback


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
            fallback = dir_rel.rsplit("/", 1)[-1]
            kids.append(Page(_title_of(ifile.abs_src_path, fallback), ifile, config))

        # 2) 直接子文章（index.md 之外），自然序
        for name in sorted((n for n in node["files"] if n.lower() != "index.md"), key=_natural):
            f = node["files"][name]
            kids.append(Page(_title_of(f.abs_src_path, name[:-3]), f, config))

        # 3) 子目录 → Section（标题优先取该目录 index.md 的标题）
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
