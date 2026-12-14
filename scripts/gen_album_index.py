import os, re, subprocess, sys

ROOT = "/srv/mkdocs/repo/docs/待归档/微信专辑"
IDX = os.path.join(ROOT, "index.md")

def title_of(d):
    p = os.path.join(ROOT, d, "index.md")
    if not os.path.exists(p):
        return d
    try:
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line.startswith("# "):
                return line[2:].strip()
            if line.startswith("- ") or line:
                continue
    except Exception:
        pass
    return d

def count_md(d):
    n = 0
    for base, dirs, files in os.walk(os.path.join(ROOT, d)):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for f in files:
            if f.endswith(".md") and os.path.basename(base) != d:
                n += 1
            elif f.endswith(".md") and base == os.path.join(ROOT, d):
                n += 0
    # 上面只数子目录里的 md；目录根的 index.md 不算
    return n

def count_articles(d):
    n = 0
    base_dir = os.path.join(ROOT, d)
    for base, dirs, files in os.walk(base_dir):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        if base == base_dir:
            continue
        if "index.md" in files:
            n += 1
    return n

albums = []
for d in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, d)
    if not os.path.isdir(p) or d.startswith("."):
        continue
    albums.append((d, title_of(d), count_articles(d)))

total = sum(a[2] for a in albums)
rows = "\n".join(
    f"| [{t}]({os.path.basename(d)}/index.md) | 民工哥技术之路 | {n} |" if os.path.basename(d) == t
    else f"| [{d}]({d}/index.md) | 民工哥技术之路 | {n} |"
    for d, t, n in albums
)

text = f"""---
tags:
  - 微信专辑
---

# 微信专辑

公众号「专辑」（`appmsgalbum` 页面）整本下载：专辑里每篇文章单独成篇，专辑目录下自动生成一个**目录主页**，主页表格里逐篇链接过去。正文已自动去掉头尾引流、关注、推荐阅读与广告图。

## 已有专辑（{len(albums)} 本 · {total} 篇）

| 专辑 | 公众号 | 篇数 |
| --- | --- | ---: |
{rows}

## 怎么再下一本

管理面板 →「内容中心 → 微信下载」→「📚 整本专辑」，粘贴专辑链接（地址里必须带 `album_id=`）即可。下载默认落到 `docs/待归档/微信专辑/`。

- 已下载的篇目会自动跳过，重复点只补新增和失败的；
- 产物结构：`待归档/微信专辑/<专辑名>/index.md`（目录主页）+ `<专辑名>/001-标题/index.md`（单篇，图片在 `assets/`）；
- 下载完自动净化正文（去引流段、推荐阅读、广告图），也可在面板「🧹 正文净化」里对已有目录重跑一次。
"""

open(IDX, "w", encoding="utf-8").write(text)
print(f"专辑 {len(albums)} 本，文章 {total} 篇")
for d, t, n in albums:
    print(f"  {n:4d}  {d}")