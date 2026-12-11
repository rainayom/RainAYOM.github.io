#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公众号文档净化器：去掉正文头尾的引流/广告/推荐段，可选清理无引用图片。

用法：
  python3 doc_clean.py scan   --root docs/微信专辑
  python3 doc_clean.py clean  --root docs/微信专辑 --apply --purge
  python3 doc_clean.py dedupe --root docs/微信专辑 --pattern "大家好，我是民工哥！" --apply

三个子命令都支持 --json，输出机器可读报告（面板用）。
"""
import argparse
import json
import os
import re
import sys

# 头部引流/引导关注类
HEAD_PAT = [
    re.compile(r"点击(上方|下方).{0,16}(民工哥|公众号)"),
    re.compile(r"点击(上方|下方).{0,5}名片"),
    re.compile(r"^\s*\**\s*设为星标"),
    re.compile(r"戳下方名片"),
    re.compile(r"关注并\s*\**\s*星标"),
    re.compile(r"选择\s*[“\"']?设为星标"),
    re.compile(r"回复\s*[“\"'「]?\s*1024"),
    re.compile(r"获取\s*\**\s*2\s*T\s*B", re.I),
    re.compile(r"体系化学习"),
    re.compile(r"大家好\s*[，,]\s*我是民工哥"),
    re.compile(r"^我是民工哥"),
    re.compile(r"长按识别.{0,12}(二维码|关注)"),
    re.compile(r"^扫码关注"),
    re.compile(r"^关注公众号"),
    re.compile(r"点个\s*[「“\"]?在看"),
    re.compile(r"阅读原文"),
]
# 尾部截断标记：命中即从这里删到文末
TAIL_MARK = re.compile(
    r"^(?:#{0,6}\s*)?(?:\*\*)?\s*(推荐阅读|往期推荐|相关阅读|推荐内容|猜你喜欢|更多推荐|好文推荐|热门推荐|延伸阅读|往期精选)"
)
# 头部「昨日推荐」这类导流链接行
HEAD_LINKISH = re.compile(
    r"^(?:\*\*)?\s*(昨日推荐|推荐阅读|往期|上一篇|下一篇|相关内容|更多精彩|好文)"
)
# 任意位置都要删的公众号运营话术行
AD_ANY = [
    re.compile(r"推送规则"),
    re.compile(r"在看.{0,12}星标"),
    re.compile(r"星标.{0,12}在看"),
    re.compile(r"点一下\s*[“\"']?在看"),
    re.compile(r"扫码加我|拉你进群|技术交流群|加我好友|扫码进群"),
    re.compile(r"欢迎.{0,12}进群"),
]
# 尾部噪声行（只在收尾阶段判定）
NOISE_PAT = re.compile(
    r"关注|星标|二维码|名片|扫码|长按|点赞|在看|分享|收藏|广告|推荐|公众号|阅读原文|点击下方|点击上方|回复\s*[“\"']?\s*1024"
)
IMG_LINE = re.compile(r"^\[?!\[[^\]]*\]\((?P<u>[^)\s]+)\)\]?(?:\([^)]*\))?\s*$")
# 混在正文行尾的引流话术：从命中处截断
INLINE_AD = re.compile(r"(?:微信搜索公众号|微信搜索[:：]|搜索公众号|回复\s*[:：]?\s*1024\s*(?:领取|获取)|领取资料)")
LINK_LINE = re.compile(r"^\[[^\]]{0,120}\]\((?P<u>https?://[^)\s]+)\)\s*$")
TAIL_KW = re.compile(
    r"关注|星标|在看|点赞|二维码|扫码|加我|进群|交流群|读者群|技术群|公众号|推送|商务合作|投稿|小编|转发|收藏|阅读原文|点个|广告|拉你"
)


def norm(s):
    """去掉包裹的 * _ 和空白，便于识别加粗/斜体的行。"""
    t = s.strip()
    t = re.sub(r"^[\s*_`]+|[\s*_`]+$", "", t)
    return t.strip()


def tail_noise(line):
    s = norm(line)
    if not s:
        return True
    if IMG_LINE.match(s) or LINK_LINE.match(s) or HR_LINE.match(s):
        return True
    if len(s) <= 120 and TAIL_KW.search(s):
        return True
    return False
HR_LINE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
SRC_LINE = re.compile(r"^\s*\*{0,2}来源\s*[:：]")
ASSET_REF = re.compile(r"\]\((assets/[^)\s]+)")
FM_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.S)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


def is_noise(line):
    s = norm(line)
    if not s:
        return True
    if IMG_LINE.match(s) or LINK_LINE.match(s) or HR_LINE.match(s):
        return True
    plain = re.sub(r"[*_`\[\]()]|!\[\]|\]\([^)]*\)", "", s).strip()
    if not plain:
        return True
    return len(plain) <= 60 and bool(NOISE_PAT.search(plain))


def only_links(s):
    """整行除了链接和分隔符几乎没别的内容。"""
    t = s
    for _ in range(3):
        t = re.sub(r"\([^()]*\)", "", t)
    t = re.sub(r"[\[\]!]", "", t)
    t = re.sub(r"[\s*`_>—–\-·、，。:：!！?？\"'“”‘’/|]+", "", t)
    return len(t) <= 2


def is_wechat_links(s):
    """整行都是公众号站内链接（专辑/文章导航），头部见到就当引流删掉。"""
    us = re.findall(r"\]\((https?://[^)\s]+)\)", s)
    if not us:
        return False
    if not all("mp.weixin.qq.com" in u for u in us):
        return False
    return len(s) < 2000 and len(us) >= 2


def is_ad_line(s):
    if any(p.search(s) for p in HEAD_PAT):
        return True
    if any(p.search(s) for p in AD_ANY):
        return True
    if HEAD_LINKISH.match(s):
        return True
    return False


def head_end(lines):
    """正文起点：第一个标题行，或第一个明显长段落。"""
    for i, ln in enumerate(lines[:40]):
        s = ln.strip()
        if not s:
            continue
        if s.startswith("#"):
            return i
        if len(s) > 120 and not only_links(s) and not is_ad_line(s) and not is_wechat_links(s):
            return i
    return len(lines)


def strip_head(lines):
    """返回 (新行列表, 删掉的行, 删掉的图片)"""
    end = head_end(lines)
    keep, gone, imgs = [], [], []
    for i, ln in enumerate(lines):
        s = ln.strip()
        if i < end and s:
            img = IMG_LINE.match(s)
            if is_ad_line(s) or img or only_links(s) or is_wechat_links(s):
                gone.append(s)
                if img:
                    imgs.append(img.group("u"))
                continue
        keep.append(ln)
    # 去掉正文开头的空行
    while keep and not keep[0].strip():
        keep.pop(0)
    return keep, gone, imgs


def strip_tail(lines, keep_source=True):
    gone, imgs = [], []
    # 1) 推荐阅读之类，直接砍到尾（必须确实是结尾段：后面不能再有小标题）
    H2 = re.compile(r"^#{1,6}\s")
    for i, ln in enumerate(lines):
        if TAIL_MARK.match(ln.strip()):
            rest = lines[i + 1:]
            if any(H2.match(x.strip()) for x in rest):
                continue
            if len("\n".join(lines[:i]).strip()) < 200:
                continue
            sect = lines[i:]
            gone = [x.strip() for x in sect if x.strip()]
            for x in sect:
                m = IMG_LINE.match(x.strip())
                if m:
                    imgs.append(m.group("u"))
            lines = lines[:i]
            break
    # 2) 「来源：」之后全是噪声 → 砍掉噪声（默认保留来源行本身）
    for i, ln in enumerate(lines):
        if SRC_LINE.match(ln):
            rest = lines[i + 1:]
            if rest and all(is_noise(x) for x in rest):
                for x in rest:
                    if x.strip():
                        gone.append(x.strip())
                    m = IMG_LINE.match(x.strip())
                    if m:
                        imgs.append(m.group("u"))
                lines = lines[:i + 1] if keep_source else lines[:i]
            break
    # 3) 通用收尾：从末尾往上吃掉噪声行
    while lines and (is_noise(lines[-1]) or tail_noise(lines[-1])):
        x = lines[-1]
        if x.strip():
            gone.append(x.strip())
        m = IMG_LINE.match(x.strip())
        if m:
            imgs.append(m.group("u"))
        lines.pop()
    return lines, gone, imgs


def tidy(text):
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.rstrip() + "\n"


def clean_text(text, keep_source=True):
    m = FM_RE.match(text)
    fm = m.group(0) if m else ""
    body = text[len(fm):]
    lines = body.split("\n")
    lines, hg, hi = strip_head(lines)
    # 全文范围内先扫一遍「推送规则/在看星标」这类运营话术，避免它们挡住尾部裁剪
    kept, ag = [], []
    for ln in lines:
        if ln.strip() and any(p.search(ln) for p in AD_ANY):
            ag.append(ln.strip())
            continue
        kept.append(ln)
    lines = kept
    lines, tg, ti = strip_tail(lines, keep_source)
    # 行尾夹带的引流话术：截到命中位置（跳过代码块）
    out, in_code, ig = [], False, []
    for ln in lines:
        s = ln.strip()
        if s.startswith("```"):
            in_code = not in_code
            out.append(ln)
            continue
        if not in_code:
            m = INLINE_AD.search(ln)
            if m:
                cut = ln[:m.start()].rstrip(" \t，,、;；。:：")
                ig.append(s[max(0, m.start() - 10):][:60])
                if len(cut.strip()) < 4:
                    continue
                ln = cut
        out.append(ln)
    lines = out
    new = fm + tidy("\n".join(lines))
    return new, hg, tg + ag, hi + ti


def iter_md(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if not d.startswith(".") and d != "assets"]
        for fn in fns:
            if fn == "index.md":
                yield os.path.join(dp, fn)


def purge_assets(md_path, old_text, new_text):
    """删除被删掉的、且新文本里不再引用的 assets 图片。"""
    old = set(ASSET_REF.findall(old_text))
    now = set(ASSET_REF.findall(new_text))
    drop = old - now
    base = os.path.dirname(md_path)
    n = 0
    freed = 0
    for rel in drop:
        p = os.path.join(base, rel)
        if os.path.isfile(p):
            try:
                freed += os.path.getsize(p)
                os.remove(p)
                n += 1
            except OSError:
                pass
    return n, freed


def do_clean(root, apply=False, keep_source=True, purge=True):
    files = changed = lines_n = imgs_n = freed = 0
    samples = []
    for p in iter_md(root):
        files += 1
        old = read(p)
        new, hg, tg, imgs = clean_text(old, keep_source)
        if new == old:
            continue
        changed += 1
        lines_n += len(hg) + len(tg)
        if apply:
            write(p, new)
            if purge:
                n, sz = purge_assets(p, old, new)
                imgs_n += n
                freed += sz
        else:
            imgs_n += len(set(imgs))
        if len(samples) < 8:
            samples.append({
                "path": os.path.relpath(p, root),
                "head_removed": hg[:6],
                "tail_removed": tg[:6],
                "head_count": len(hg),
                "tail_count": len(tg),
            })
    return {
        "ok": True, "apply": apply, "root": root,
        "files": files, "changed": changed, "lines_removed": lines_n,
        "images_removed": imgs_n, "bytes_freed": freed, "samples": samples,
    }


def do_scan(root):
    res = do_clean(root, apply=False)
    res["mode"] = "scan"
    return res


def do_dedupe(root, pattern, apply=False):
    pats = [x.strip() for x in pattern.split("|") if x.strip()]
    if not pats:
        return {"ok": False, "error": "empty pattern"}
    rxs = [re.compile(re.escape(x)) for x in pats]
    files = changed = 0
    removed = 0
    samples = []
    for p in iter_md(root):
        files += 1
        old = read(p)
        out = []
        hit = 0
        for ln in old.split("\n"):
            s = ln.strip()
            if s and any(r.search(s) for r in rxs) and len(s) <= 120:
                hit += 1
                continue
            out.append(ln)
        if not hit:
            continue
        changed += 1
        removed += hit
        new = tidy("\n".join(out))
        if apply:
            write(p, new)
        if len(samples) < 8:
            samples.append({"path": os.path.relpath(p, root), "removed": hit})
    return {"ok": True, "apply": apply, "root": root, "files": files,
            "changed": changed, "lines_removed": removed, "samples": samples}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["scan", "clean", "dedupe"])
    ap.add_argument("--root", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--keep-source", action="store_true", default=True)
    ap.add_argument("--drop-source", action="store_true")
    ap.add_argument("--no-purge", action="store_true")
    ap.add_argument("--pattern", default="大家好，我是民工哥|我是民工哥")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.root):
        print(json.dumps({"ok": False, "error": "no such dir: " + a.root}, ensure_ascii=False))
        return 1
    if a.cmd == "scan":
        r = do_scan(a.root)
    elif a.cmd == "clean":
        r = do_clean(a.root, a.apply, not a.drop_source, not a.no_purge)
    else:
        r = do_dedupe(a.root, a.pattern, a.apply)
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
    else:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())