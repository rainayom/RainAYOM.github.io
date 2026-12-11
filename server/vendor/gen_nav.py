#!/usr/bin/env python3
# 扫描 docs/微信专辑 下所有专辑目录，重写总览 index.md 与 .pages 导航
import json, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "/srv/mkdocs/repo/docs/微信专辑")
rows = []
for d in sorted(ROOT.iterdir()):
    if not d.is_dir() or d.name.startswith(("_", ".")):
        continue
    ap = d / ".album.json"
    arts = []
    base = {}
    if ap.is_file():
        try:
            j = json.loads(ap.read_text(encoding="utf-8"))
            arts = j.get("articles") or []
            base = j.get("base") or {}
        except Exception:
            pass
    if not arts and not (d / "index.md").is_file():
        continue
    rows.append({
        "name": d.name,
        "nick": base.get("nickname") or "民工哥技术之路",
        "count": len(arts),
        "total": int(base.get("article_count") or len(arts)),
    })

rows.sort(key=lambda r: (-r["count"], r["name"]))
lines = [
    "---",
    "tags:",
    "  - 微信专辑",
    "---",
    "",
    "# 微信专辑",
    "",
    "公众号「专辑」（`appmsgalbum` 页面）整本下载：专辑里每篇文章单独成篇，专辑目录下自动生成一个**目录主页**，"
    "主页表格里逐篇链接过去。正文已自动去掉头尾引流、关注、推荐阅读与广告图。",
    "",
    "## 已有专辑（%d 本 · %d 篇）" % (len(rows), sum(r["count"] for r in rows)),
    "",
    "| 专辑 | 公众号 | 篇数 |",
    "| --- | --- | ---: |",
]
for r in rows:
    lines.append("| [%s](%s/index.md) | %s | %d |" % (r["name"], r["name"], r["nick"], r["count"]))
lines += [
    "",
    "## 怎么再下一本",
    "",
    "管理面板 →「内容中心 → 微信下载」→「📚 整本专辑」，粘贴专辑链接（地址里必须带 `album_id=`）即可。",
    "",
    "- 已下载的篇目会自动跳过，重复点只补新增和失败的；",
    "- 产物结构：`微信专辑/<专辑名>/index.md`（目录主页）+ `微信专辑/<专辑名>/001-标题/index.md`（单篇，图片在 `assets/`）；",
    "- 下载完自动净化正文（去引流段、推荐阅读、广告图），也可在面板「🧹 正文净化」里对已有目录重跑一次。",
    "",
]
(ROOT / "index.md").write_text("\n".join(lines), encoding="utf-8")

pages = ["nav:", "  - index.md"]
pages += ["  - %s" % r["name"] for r in rows]
(ROOT / ".pages").write_text("\n".join(pages) + "\n", encoding="utf-8")
print("专辑 %d 本，共 %d 篇" % (len(rows), sum(r["count"] for r in rows)))
for r in rows:
    print("  %-28s %3d 篇" % (r["name"], r["count"]))