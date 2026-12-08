"""把 X.md 里 X.assets/ 的相对引用补一层 ../。

mkdocs 默认 use_directory_urls=true：X.md 渲染成 /X/，正文里的
`X.assets/a.png` 会被浏览器解析成 /X/X.assets/a.png，比实际文件多一层，
图片就 404。这里在渲染前把这类路径抬一级，文件本身不用动。
"""

def on_page_markdown(markdown, page, config, files):
    src = (page.file.src_path or "").replace("\\", "/")
    base = src.rsplit("/", 1)[-1]
    if base.lower() == "index.md":
        # 已经是目录页，assets 同级，不用处理
        return markdown
    stem = base[:-3] if base.lower().endswith(".md") else base
    if not stem:
        return markdown
    out = markdown
    out = out.replace("(./%s.assets/" % stem, "(../%s.assets/" % stem)
    out = out.replace("(%s.assets/" % stem, "(../%s.assets/" % stem)
    out = out.replace('src="./%s.assets/' % stem, 'src="../%s.assets/' % stem)
    out = out.replace('src="%s.assets/' % stem, 'src="../%s.assets/' % stem)
    return out