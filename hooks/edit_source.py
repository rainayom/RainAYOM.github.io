"""给每页 <head> 注入源码路径，供「编辑本页」按钮拼 GitHub 编辑链接。

输出形如：<meta name="mdg-source" content="docs/guide/nginx.md">
这样前端不用猜 URL 与文件名的对应关系，目录页（xxx/index.md）也不会拼错。
"""

from __future__ import annotations


def on_post_page(output: str, page, config) -> str:
    src = (page.file.src_path or "").replace("\\", "/").lstrip("/")
    if not src.endswith(".md"):
        return output
    tag = '<meta name="mdg-source" content="docs/%s">' % src
    if '<meta name="mdg-source"' in output:
        return output
    idx = output.rfind("</head>")
    if idx == -1:
        return output
    return output[:idx] + tag + "\n" + output[idx:]
