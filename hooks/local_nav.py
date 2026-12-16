"""内网构建专用：把「待归档」挂到一级导航（顶部标签栏，与 Linux运维/kylin 并列）。

为什么用 hook 而不是往 docs/.pages 里写 `待归档`：
6.15.4 踩过坑 —— Pages 构建走 mkdocs.yml，待归档被 exclude_docs 排除，
`.pages` 里一旦列了它，mkdocs-awesome-pages 会报
`Nav entry "待归档" not found` 让整个发布失败。

这里只在 `-f .mkdocs.inner.yml` / `mkdocs.local.yml` 的构建里注入，
公网构建完全不经过，因此不会影响 Release / Pages。

注入层级只到二级（待归档 → 首页/微信专辑/微信文章/网页下载），
892 篇文章不铺进左侧树，避免首页 DOM 过大。
"""
import os

TARGETS = [
    ("待归档/index.md", "待归档"),
    ("待归档/微信专辑/index.md", "微信专辑"),
    ("待归档/微信文章/index.md", "微信文章"),
    ("待归档/网页下载/index.md", "网页下载"),
]

ALLOWED_CONF = (".mkdocs.inner.yml", "mkdocs.local.yml")


def _src(f):
    return str(getattr(f, "src_path", "")).replace("\\", "/")


def on_nav(nav, config, files):
    conf = os.path.basename(str(config.get("config_file_path") or ""))
    if conf not in ALLOWED_CONF:
        return nav
    for it in nav.items:
        if getattr(it, "title", "") == "待归档":
            return nav

    by_src = {}
    for f in files:
        s = _src(f)
        if s in dict(TARGETS):
            by_src[s] = f

    home = by_src.get("待归档/index.md")
    if home is None:
        return nav

    from mkdocs.structure.nav import Section
    from mkdocs.structure.pages import Page

    kids = []
    for src, title in TARGETS:
        f = by_src.get(src)
        if f is not None:
            kids.append(Page(title, f, config))

    sec = Section("待归档", kids)
    sec.parent = nav
    for k in kids:
        k.parent = sec
    nav.items.append(sec)
    for k in kids:
        if k not in nav.pages:
            nav.pages.append(k)
    return nav
