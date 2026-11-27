"""Turn raw story illustrations into finished story pages (needs Pillow:  pip install pillow).

    python tools/finalize_stories.py                      # every story
    python tools/finalize_stories.py three-little-pigs    # one story

For each assets-src/stories/<id>/<name>.png|jpg|webp (name = cover, p01, p02, ...) it
  1. scales and centre-crops the picture to 4:3 (nothing is stretched),
  2. writes assets/stories/<id>/<name>.webp at 1024 x 768, at most 150 KB.
Other files in the source folder (for example characters.png) are left alone.
"""
import re
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("需要 Pillow：請先執行  pip install pillow")

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "assets-src" / "stories", ROOT / "assets" / "stories"
W, H, MAX = 1024, 768, 150 * 1024
NAME = re.compile(r"^(cover|p\d{2})$")


def finish(src: Path, out: Path) -> int:
    im = Image.open(src).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left, top = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((left, top, left + W, top + H))
    out.parent.mkdir(parents=True, exist_ok=True)
    for q in (86, 80, 74, 68, 60, 52):
        im.save(out, "WEBP", quality=q, method=6)
        if out.stat().st_size <= MAX:
            break
    return out.stat().st_size


def main():
    want = set(sys.argv[1:])
    folders = sorted(p for p in SRC.glob("*") if p.is_dir() and (not want or p.name in want))
    if not folders:
        sys.exit(f"{SRC} 裡沒有故事資料夾")
    for folder in folders:
        for f in sorted(folder.glob("*")):
            if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp") or not NAME.match(f.stem):
                continue
            try:
                size = finish(f, DST / folder.name / f"{f.stem}.webp")
                print(f"✓ {folder.name}/{f.name} → assets/stories/{folder.name}/{f.stem}.webp ({size // 1024} KB)")
            except Exception as e:  # noqa: BLE001 - keep going with the other pages
                print(f"✗ {folder.name}/{f.name}: {e}")


if __name__ == "__main__":
    main()
