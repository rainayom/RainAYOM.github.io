"""内网构建专用：把「待归档」挂到一级导航（顶部标签栏，与 Linux运维/kylin 并列）。

为什么用 hook 而不是往 docs/.pages 里写 `待归档`：
6.15.4 踩过坑 —— Pages 构建走 mkdocs.yml，待归档被 exclude_docs 排除，
`.pages` 里一旦列了它，mkdocs-awesome-pages 会报
`Nav entry "待归档" not found` 让整个发布失败。

这里只在 `-f .mkdocs.inner.yml` / `mkdocs.local.yml` 的构建里注入，
公网构建完全不经过，因此不会影响 Release / Pages。

层级（与磁盘目录一致，但文章不铺进树，避免每页 nav DOM 过大）：
    待归档
      微信专辑 → 17 个专辑（每个专辑一张 index 页，文章在页内表格里点）
      微信文章 → 子目录
      网页下载
"""
import os

ROOT = "待归档"
LEVEL2 = ["微信专辑", "微信文章", "网页下载"]
ALLOWED_CONF = (".mkdocs.inner.yml", "mkdocs.local.yml")


def _src(f):
    return str(getattr(f, "src_path", "")).replace("\\", "/")


def _title_of(index_file):
    """取 index.md 的 H1 当标题，取不到就用目录名。"""
    import re
    try:
        text = open(index_file.abs_src_path, encoding="utf-8").read()
    except (OSError, AttributeError):
        return None
    m = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def on_nav(nav, config, files):
    conf = os.path.basename(str(config.get("config_file_path") or ""))
    if conf not in ALLOWED_CONF:
        return nav
    for it in nav.items:
        if getattr(it, "title", "") == ROOT:
            return nav

    from mkdocs.structure.nav import Section
    from mkdocs.structure.pages import Page

    # src_path -> File
    idx = {}
    for f in files:
        s = _src(f)
        if s.startswith(ROOT + "/") and s.endswith("/index.md"):
            idx[s] = f

    home = idx.get(ROOT + "/index.md")
    if home is None:
        return nav

    def page(src, fallback):
        f = idx.get(src)
        if f is None:
            return None
        t = _title_of(f) or fallback
        return Page(t, f, config)

    kids = []
    p_home = page(ROOT + "/index.md", ROOT)
    if p_home:
        kids.append(p_home)

    for lv2 in LEVEL2:
        p2 = page("%s/%s/index.md" % (ROOT, lv2), lv2)
        subs = []
        if p2:
            subs.append(p2)
        # 三级：该二级目录下带 index.md 的子目录（如 微信专辑/进击大数据）
        prefix = "%s/%s/" % (ROOT, lv2)
        seen = set()
        sec3_list = []
        for src in sorted(idx):
            if not src.startswith(prefix):
                continue
            rest = src[len(prefix):]
            if rest.count("/") != 1:      # 只要直接子目录
                continue
            sub = rest.split("/")[0]
            if sub in seen:
                continue
            seen.add(sub)
            p3 = page(src, sub)
            if p3 is None:
                continue
            sec3 = Section(p3.title, [p3])
            p3.parent = sec3
            sec3_list.append(sec3)
        subs.extend(sec3_list)
        if not subs:
            continue
        sec2 = Section(lv2, subs)
        for s in subs:
            s.parent = sec2
        kids.append(sec2)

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
