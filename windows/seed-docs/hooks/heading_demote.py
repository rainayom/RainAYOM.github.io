"""文档标题层级归一：一篇文档里有多个一级标题时，保留第一个，
其余标题统一降一级（#→##，##→### …），让右侧「本页目录」能正常生成。

背景：Material 的页内目录从二级标题开始收集，一篇全用 # 写的文档（课堂笔记常见）
目录是空的；多个 # 并列时结构也会断层。这里在渲染前把前言之后的第二级起点整体下移，
不改文字、不改锚点，只改层级。
"""

import re

_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_HEADING = re.compile(r"^(#{1,6})([ \t]+)(\S.*)$")


def _heading_line(line):
    """返回 (level, rest_without_hashes, gap) 或 None；围栏代码块需调用方先排除。"""
    m = _HEADING.match(line)
    if not m:
        return None
    return len(m.group(1)), m.group(2), m.group(3)


def on_page_markdown(markdown, page, config, files):
    lines = markdown.split("\n")

    fence = False
    fence_mark = ""
    h1_positions = []

    for i, line in enumerate(lines):
        fm = _FENCE.match(line)
        if fm:
            marker = fm.group(1)[0]
            if not fence:
                fence, fence_mark = True, marker
            elif marker == fence_mark:
                fence, fence_mark = False, ""
            continue
        if fence:
            continue
        h = _heading_line(line)
        if h and h[0] == 1:
            h1_positions.append(i)

    if len(h1_positions) < 2:
        return markdown

    # 从第二个一级标题开始，其后的所有标题整体降一级（最多到六级）
    cut = h1_positions[1]

    fence = False
    fence_mark = ""
    for i in range(cut, len(lines)):
        line = lines[i]
        fm = _FENCE.match(line)
        if fm:
            marker = fm.group(1)[0]
            if not fence:
                fence, fence_mark = True, marker
            elif marker == fence_mark:
                fence, fence_mark = False, ""
            continue
        if fence:
            continue
        h = _heading_line(line)
        if not h:
            continue
        level, gap, text = h
        if level >= 6:
            continue
        lines[i] = "#" * (level + 1) + gap + text

    return "\n".join(lines)
