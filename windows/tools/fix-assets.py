"""一次性修复：把 docs/<子目录> 下的 X.md + X.assets/ 整理成 X/index.md + X/assets/。

用法：python fix_assets.py <docs 子目录>
"""
import shutil
import sys
from pathlib import Path


def normalize_docs(root: Path) -> dict:
    moved = fixed = 0
    if not root.is_dir():
        return {"moved": 0, "fixed": 0}
    for md in sorted(root.rglob("*.md")):
        if md.name.lower() == "index.md":
            continue
        stem, parent = md.stem, md.parent
        assets = None
        for p in parent.iterdir():
            if p.is_dir() and p.name.lower() == (stem + ".assets").lower():
                assets = p
                break
        is_readme = md.name.lower() == "readme.md"
        if is_readme or parent.name.lower() == stem.lower():
            tgt_dir, tgt_md = parent, parent / "index.md"
        else:
            tgt_dir, tgt_md = parent / stem, parent / stem / "index.md"
        try:
            tgt_dir.mkdir(parents=True, exist_ok=True)
            if assets is not None:
                dst = tgt_dir / "assets"
                if dst.exists():
                    for f in list(assets.iterdir()):
                        if f.is_file():
                            shutil.move(str(f), str(dst / f.name))
                    try:
                        assets.rmdir()
                    except OSError:
                        pass
                else:
                    shutil.move(str(assets), str(dst))
            txt = md.read_text(encoding="utf-8", errors="ignore")
            new = txt
            for pre in (stem + ".assets/", "./" + stem + ".assets/"):
                new = new.replace("(" + pre, "(assets/")
            new = new.replace('src="' + stem + '.assets/', 'src="assets/')
            if new != txt:
                md.write_text(new, encoding="utf-8")
                fixed += 1
            if tgt_md.exists() and tgt_md != md:
                if is_readme:
                    tgt_md.unlink()
                else:
                    continue
            if md != tgt_md:
                shutil.move(str(md), str(tgt_md))
                moved += 1
        except Exception as e:
            print("跳过 %s：%r" % (md, e))
    return {"moved": moved, "fixed": fixed}


if __name__ == "__main__":
    target = Path(sys.argv[1]).resolve()
    print(target, normalize_docs(target))