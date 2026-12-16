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


# ---- 顺序：与左导航同一份 .kborders.json（kb-docorder 维护）----------------
_ORD_CACHE = {}


def _order_map():
    """{目录: {条目: 序号}}，目录用相对 docs 的路径（根为 ""）。"""
    import json
    import os
    if _ORD_CACHE:
        return _ORD_CACHE["m"]
    m = {}
    try:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, ".kborders.json"), encoding="utf-8") as f:
            dirs = json.load(f).get("dirs") or {}
        for d, items in dirs.items():
            m[d] = {x: i for i, x in enumerate(items)}
    except (OSError, ValueError):
        pass
    _ORD_CACHE["m"] = m
    return m


def _sort_key(fs: str):
    """按目录逐层取序号；不在顺序表里的排到最后。"""
    m = _order_map()
    key = []
    cur = ""
    parts = fs.split("/")
    for p in parts:
        key.append((m.get(cur, {}).get(p, 99999), ""))
        cur = p if not cur else cur + "/" + p
    # 层数少的前面，再按路径名兜底，保证同一类型可比
    key.append((0, fs))
    return key


def _sort_rows(rows):
    """rows: [(title, rel)]，按顺序表排。"""
    return sorted(rows, key=lambda r: _sort_key(r[1]))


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
        archive = {}  # 待归档下的二级分组：目录 -> 篇数
        archive_n = 0
        # 只有内网构建（-f .mkdocs.inner.yml）才列待归档：归档只在 8000 看。
        # 不能再用 site_url 判断，内网配置的 site_url 也是 github.io。
        conf_path = str(config.get("config_file_path") or "")
        inner_build = conf_path.endswith(".mkdocs.inner.yml")
        public = not inner_build
        for f in files:
            fs = _normalize(f.src_path)
            if not fs.endswith(".md") or fs == "index.md":
                continue
            # 隐藏目录（.incoming 下载中转等）不列，构建时本来也不收
            if any(seg.startswith(".") for seg in fs.split("/")):
                continue
            if fs.startswith("待归档/"):
                if not inner_build:
                    continue
                # 只统计到二级目录，避免首页铺开上千行
                parts = fs.split("/")
                if len(parts) > 3:
                    key = "/".join(parts[:3])
                elif len(parts) == 3:
                    key = "/".join(parts[:2])
                else:
                    continue
                archive[key] = archive.get(key, 0) + 1
                archive_n += 1
                continue
            parent = str(Path(fs).parent)
            label = "根目录" if parent == "." else parent
            groups.setdefault(label, []).append(
                (_title_from(docs_dir / fs, Path(fs).stem), fs)
            )
            count += 1

        head = "共 **%d** 篇文档。" % count
        if archive_n:
            head += "另有 **待归档 %d 篇**（仅内网可见，见文末）。" % archive_n
        lines = [head, ""]
        for label in sorted(groups):
            lines += ["### %s" % label, ""]
            lines += _doc_table(_sort_rows(groups[label]))
            lines.append("")
        if archive:
            lines += ["### 待归档（仅内网，%d 篇）" % archive_n, ""]
            lines += ["| 目录 | 篇数 |", "| --- | --- |"]
            for key in sorted(archive):
                nm = key.split("/")[-1]
                lines.append("| [%s](%s/) | %d |" % (nm, key, archive[key]))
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
        rows = _sort_rows(rows)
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
