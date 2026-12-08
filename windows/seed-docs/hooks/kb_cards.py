"""知识库首页卡片墙（通用）。

把任意知识库首页 `index.md` 里的 `<!-- KB-CARDS -->` 换成分类卡片：
每个子目录一张卡，卡头带可点击的下三角（details/summary），点一下收起/展开卡内文档列表。

不再绑定具体的知识库目录——页面所在目录即知识库，所以 `Linux运维`、`Shell脚本编程`
等任何一级目录都能用同一份模板。新增文档、新增分类都不用改这个文件，下次构建自动重算。
"""
import re
from pathlib import Path

MARKER = "<!-- KB-CARDS -->"


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return ""


def _title(text: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
    return m.group(1).strip() if m else fallback


def _tagline(text: str) -> str:
    body = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)
    for line in body.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("<!--"):
            continue
        if s.startswith(("|", "-", "*", ">", "```")):
            continue
        return s
    return ""


def _ordered_dirs(kb: Path):
    text = _read(kb / ".pages")
    navs = re.findall(r"^\s*-\s*(\S+)\s*$", text, re.MULTILINE)
    dirs = [n for n in navs if (kb / n).is_dir()]
    for p in sorted(kb.iterdir()):
        if p.is_dir() and p.name not in dirs and not p.name.endswith(".assets"):
            dirs.append(p.name)
    return dirs


def _docs(dir_path: Path):
    rows = []
    for f in sorted(dir_path.rglob("*.md")):
        if f.name == "index.md" or ".assets" in f.parts:
            continue
        rel = f.relative_to(dir_path).as_posix()
        rows.append((_title(_read(f), f.stem), rel[:-3]))
    return rows


def on_page_markdown(markdown, page, config, files):
    if MARKER not in markdown:
        return markdown

    src = page.file.src_path.replace("\\", "/")
    if not src.endswith("/index.md"):
        return markdown

    kb = Path(config["docs_dir"]) / src.rsplit("/", 1)[0]
    if not kb.is_dir():
        return markdown

    cards = []
    for name in _ordered_dirs(kb):
        dp = kb / name
        if not dp.is_dir():
            continue
        idx_src = _read(dp / "index.md")
        title = _title(idx_src, name) if idx_src else name
        tag = _tagline(idx_src) if idx_src else ""
        docs = _docs(dp)

        links = "".join(
            '<li><a href="%s/%s/">%s</a></li>' % (name, rel, t) for t, rel in docs
        ) or '<li class="kb-card__empty">还没有文档，等第一篇</li>'

        cards.append(
            '<details class="kb-card" open>'
            '<summary><span class="kb-card__chev"></span>'
            '<span class="kb-card__name">%s</span>'
            '<span class="kb-card__count">%d 篇</span></summary>'
            '%s<ul class="kb-card__list">%s</ul>'
            '<p class="kb-card__more"><a href="%s/">进入分类 →</a></p>'
            "</details>"
            % (
                title,
                len(docs),
                '<p class="kb-card__tag">%s</p>' % tag if tag else "",
                links,
                name,
            )
        )

    return markdown.replace(MARKER, '<div class="kb-grid">%s</div>' % "".join(cards))
