"""知识库首页自动生成。

docs 下每个一级目录视为一个知识库。若其中已有文档但缺 `index.md`，
在构建开始（on_config）时按模板补一份首页：
- 标题取目录名，目录内有 `.pages` 的 `title:` 则优先用它；
- 简介、文档数、分类卡片 / 文档列表按目录结构自动生成，之后由
  `index_listing.py`、`kb_cards.py` 两个钩子负责填充具体列表；
- 已存在 `index.md` 的一律不动，所以手工写过首页的知识库不会被覆盖。

模板参考 `docs/Linux运维/index.md`（卡片墙 + 新增文档 + 写作约定三段式）。
"""

import re
from pathlib import Path

# 不是知识库、不该生成首页的目录
SKIP_DIRS = {
    "images",
    "assets",
    "javascripts",
    "stylesheets",
    "overrides",
    "tags",
    "__pycache__",
    "site",
    # 待归档是外采文章，只在 7.130:8000 内部看，首页/导航一律不列
    "待归档",
}

TEMPLATE = """---
tags:
  - 索引
---

# {title}

{intro}

当前收录 **{doc_count}** 篇文档{cat_part}。

{nav_section}

## 新增一篇文档

1. 在{kb_hint}新建 `xxx.md`，建议文件名用中文短标题，如 `磁盘扩容.md`；
2. 文件第一行写 `# 标题`，侧边栏与文档列表都用它当显示名；
3. 保存即可——本页列表由钩子扫描目录生成，新增文件不用手工维护导航。

需要固定顺序时，在同目录的 `.pages` 里写 `nav:` 列表；不写则按文件名排序，新增文件自动追加在末尾。

## 写作约定

- 每篇开头写 `---` 围起来的 front-matter，至少带 `tags`，便于标签页聚合；
- 命令一律用围栏代码块并标语言（`bash` / `yaml` / `conf`），前台才有高亮与复制按钮；
- 图片放在同目录的 `assets/` 下，用相对路径引用（MkDocs 只收 docs 目录内的静态资源）；
- 结尾保留一节「速查卡」或「常见问题」，让文档可当手册用而不只是笔记。

!!! tip "这个首页是自动生成的"
    想改文案直接编辑本文件即可；只要 `index.md` 存在，钩子就不会再覆盖它。
"""


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _pages_title(dir_path: Path) -> str:
    text = _read(dir_path / ".pages")
    m = re.search(r"^title:\s*(.+?)\s*$", text, re.MULTILINE)
    if m:
        return m.group(1).strip().strip("'\"")
    return dir_path.name


def _doc_files(dir_path: Path):
    return [
        p
        for p in dir_path.rglob("*.md")
        if p.name != "index.md" and ".assets" not in p.parts
    ]


def _sub_dirs(dir_path: Path):
    out = []
    for p in sorted(dir_path.iterdir()):
        if not p.is_dir():
            continue
        if p.name.startswith((".", "_")) or p.name.endswith(".assets"):
            continue
        if p.name in SKIP_DIRS:
            continue
        if _doc_files(p):
            out.append(p)
    return out


def _heading(title: str) -> str:
    if title.endswith(("知识库", "总览", "手册", "合集")):
        return title
    return title + "知识库"


def _render(dir_path: Path) -> str:
    title = _heading(_pages_title(dir_path))
    docs = _doc_files(dir_path)
    subs = _sub_dirs(dir_path)

    if subs:
        names = "、".join("「%s」" % _pages_title(d) for d in subs)
        cat_part = "，分 **%d** 个分类：%s" % (len(subs), names)
        intro = (
            "按主题分类整理的知识库：**每个分类是一个子目录，每篇文档是一个 md 文件**。"
            "新增文件会自动出现在下面的分类卡片里，不需要手工维护导航。"
        )
        nav_section = (
            "## 分类\n\n"
            "下面每张卡片是一个分类，点卡片左侧的下三角即可收起／展开该分类的文档列表。"
            "卡片里的文档列表由钩子扫描目录自动生成，新增文件不用手工维护。\n\n"
            "<!-- KB-CARDS -->"
        )
        kb_hint = "对应分类目录下"
    else:
        cat_part = ""
        intro = (
            "本知识库按文档平铺组织：**每篇文档是一个 md 文件**，直接放在本目录下。"
            "新增文件会自动出现在下面的文档列表里，不需要手工维护导航。"
        )
        nav_section = (
            "## 文档列表\n\n"
            "下面列出本知识库的全部文档，按文件名排序；要调整顺序，在本目录的 "
            "`.pages` 里写 `nav:`。\n\n"
            "<!-- SECTION-LIST -->"
        )
        kb_hint = "本目录下"

    return TEMPLATE.format(
        title=title,
        intro=intro,
        doc_count=len(docs),
        cat_part=cat_part,
        nav_section=nav_section,
        kb_hint=kb_hint,
    )


def on_config(config, **kwargs):
    docs_dir = Path(config["docs_dir"])
    if not docs_dir.is_dir():
        return config

    for d in sorted(docs_dir.iterdir()):
        if not d.is_dir():
            continue
        if d.name.startswith((".", "_")) or d.name.endswith(".assets"):
            continue
        if d.name in SKIP_DIRS:
            continue
        index = d / "index.md"
        if index.exists():
            continue
        if not _doc_files(d):
            continue
        try:
            index.write_text(_render(d), encoding="utf-8")
            print("[kb-homepage] 生成首页: %s" % index)
        except OSError as e:
            print("[kb-homepage] 跳过 %s: %s" % (index, e))

    return config
