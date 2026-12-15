"""首页与章节首页自动生成文档索引。

- 根 `index.md` 中写 `<!-- DOC-LIST -->`：列出 docs 下全部 md，按目录分组；
- 任意目录的 `index.md` 中写 `<!-- SECTION-LIST -->`：只列本目录（含子目录）的 md。
- 这两种页面里如果写了「当前收录 **N** 篇文档」，构建时会自动改成真实篇数，
  不需要手工维护数字（新增/删除文档后数字自动跟上）。

两个标记都保留原文件内容，只做替换，因此重复构建结果一致。
"""
import re
from pathlib import Path

MARKER_ALL = "<!-- DOC-LIST -->"
MARKER_SECTION = "<!-- SECTION-LIST -->"
COUNT_RE = re.compile(r"当前收录\s*\*\*\d+\*\*\s*篇文档")


def _title_from(path: Path, fallback: str) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return fallback
    m = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
    return m.group(1).strip() if m else fallback


def _normalize(src_path: str) -> str:
    return src_path.replace("\\", "/")


def _doc_table(rows):
    lines = ["| 文档 | 文件 |", "| --- | --- |"]
    for title, src in rows:
        lines.append("| [%s](%s) | `%s` |" % (title, src, src))
    return lines


def _fix_count(markdown: str, count: int) -> str:
    """把「当前收录 **N** 篇文档」改成真实篇数；没有这句就原样返回。"""
    return COUNT_RE.sub("当前收录 **%d** 篇文档" % count, markdown)


def on_page_markdown(markdown, page, config, files):
    src = _normalize(page.file.src_path)
    if not src.endswith("index.md"):
        return markdown

    docs_dir = Path(config["docs_dir"])
    section_dir = str(Path(src).parent)
    if section_dir == ".":
        section_dir = ""

    if MARKER_ALL in markdown:
        groups = {}
        count = 0
        # 公网（GitHub Pages）不列待归档：归档只在 7.130:8000 看
        public = "github.io" in (config.get("site_url") or "")
        for f in files:
            fs = _normalize(f.src_path)
            if not fs.endswith(".md") or fs == "index.md":
                continue
            # 隐藏目录（.incoming 下载中转等）不列，构建时本来也不收
            if any(seg.startswith(".") for seg in fs.split("/")):
                continue
            if public and fs.startswith("待归档/"):
                continue
            parent = str(Path(fs).parent)
            label = "根目录" if parent == "." else parent
            groups.setdefault(label, []).append(
                (_title_from(docs_dir / fs, Path(fs).stem), fs)
            )
            count += 1

        lines = ["共 **%d** 篇文档。" % count, ""]
        for label in sorted(groups):
            lines += ["### %s" % label, ""]
            lines += _doc_table(sorted(groups[label], key=lambda x: x[1]))
            lines.append("")
        return _fix_count(markdown, count).replace(MARKER_ALL, "\n".join(lines))

    if MARKER_SECTION in markdown:
        rows = []
        for f in files:
            fs = _normalize(f.src_path)
            if not fs.endswith(".md") or fs == src:
                continue
            if section_dir:
                if not fs.startswith(section_dir + "/"):
                    continue
                rel = fs[len(section_dir) + 1:]
            else:
                rel = fs
            rows.append((_title_from(docs_dir / fs, Path(fs).stem), rel))
        rows.sort(key=lambda x: x[1])
        markdown = _fix_count(markdown, len(rows))
        if not rows:
            return markdown.replace(MARKER_SECTION, "*本目录暂无文档。*")
        lines = ["共 **%d** 篇文档。" % len(rows), ""]
        lines += _doc_table(rows)
        lines.append("")
        return markdown.replace(MARKER_SECTION, "\n".join(lines))

    # 没有标记但有「当前收录 N 篇」的页面也顺手修正
    if COUNT_RE.search(markdown):
        n = 0
        for f in files:
            fs = _normalize(f.src_path)
            if not fs.endswith(".md") or fs == src:
                continue
            if section_dir and not fs.startswith(section_dir + "/"):
                continue
            n += 1
        return _fix_count(markdown, n)

    return markdown
