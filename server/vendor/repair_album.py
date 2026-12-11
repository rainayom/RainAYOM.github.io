#!/usr/bin/env python3
# 修复「专辑接口不给 pos_num → 目录全是 000-」的老数据：按接口顺序重编号，重写 .album.json / index.md / .pages
import json, re, sys, shutil
from pathlib import Path

sys.path.insert(0, "/srv/mkdocs/repo/server/vendor")
import wechat_album as wa
import wechat_md


def front_date(md_path):
    try:
        txt = md_path.read_text(encoding="utf-8")[:800]
    except Exception:
        return ""
    m = re.search(r"^date:\s*\"?([\d-]{8,10})\"?", txt, re.M)
    return m.group(1) if m else ""


def words_of(md_path):
    try:
        t = md_path.read_text(encoding="utf-8")
    except Exception:
        return 0
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"[#>*`_\-|\[\]()]", " ", t)
    return len(re.sub(r"\s+", "", t))


def fix(album_url, album_dir):
    album_dir = Path(album_dir)
    print("== %s" % album_dir.name)
    base, arts = wa.list_articles(album_url)
    base["__url"] = album_url
    old = []
    for p in sorted(album_dir.iterdir()):
        if p.is_dir() and re.match(r"^\d{3}-", p.name):
            old.append(p)
    by_slug = {}
    for p in old:
        slug = re.sub(r"^\d{3}-", "", p.name)
        by_slug.setdefault(slug, p)
    rows, renamed = [], 0
    for i, a in enumerate(arts, 1):
        slug = wechat_md.safe_dirname(a.get("title") or "")
        src = by_slug.get(slug)
        if not src:
            continue
        dst = album_dir / ("%03d-%s" % (i, slug))
        if src != dst:
            if dst.exists():
                shutil.rmtree(dst)
            src.rename(dst)
            renamed += 1
        md = dst / "index.md"
        rows.append({
            "pos": i, "dir": dst.name, "title": a.get("title") or slug,
            "words": words_of(md), "images": len(list((dst / "assets").glob("*"))) if (dst / "assets").is_dir() else 0,
            "date": front_date(md), "msgid": str(a.get("msgid")), "itemidx": str(a.get("itemidx")),
            "url": (a.get("url") or "").replace("http://", "https://", 1),
        })
    if not rows:
        print("  跳过：没有匹配到已下载目录")
        return
    (album_dir / ".album.json").write_text(json.dumps(
        {"base": base, "articles": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    wa.build_index(album_dir, base, rows)
    wa.build_pages(album_dir)
    print("  重命名 %d 个，收录 %d 篇，共 %d 篇" % (renamed, len(rows), int(base.get("article_count") or 0)))


if __name__ == "__main__":
    BIZ = "MzI0MDQ4MTM5NQ=="
    pairs = [
        ("2796093473857929216", "MySQL 数据库"),
        ("2977746367114936326", "PostgreSQL 数据库"),
    ]
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    for aid, name in pairs:
        if only and only != name:
            continue
        d = Path("/srv/mkdocs/repo/docs/微信专辑") / name
        if not d.is_dir():
            print("跳过（不存在）：%s" % name)
            continue
        url = ("https://mp.weixin.qq.com/mp/appmsgalbum?__biz=%s&action=getalbum&album_id=%s&scene=21"
               "#wechat_redirect" % (BIZ, aid))
        try:
            fix(url, d)
        except Exception as e:
            print("  失败：%s" % e)