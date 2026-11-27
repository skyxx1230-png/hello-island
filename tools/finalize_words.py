"""Turn raw generated pictures into finished word pictures (needs Pillow:  pip install pillow).

    python tools/finalize_words.py                 # every file in assets-src/words/
    python tools/finalize_words.py cat dog         # only these slugs
    python tools/finalize_words.py --keep-bg cat   # the source is already transparent: skip background removal

For each assets-src/words/<slug>.png|jpg|webp it
  1. removes a flat background (flood fill from the border, so white INSIDE the drawing stays),
  2. trims to the drawing and centres it with the same margin on every picture,
  3. writes assets/words/<slug>.webp at 512 × 512 with transparency.
"""
import argparse
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
except ImportError:
    sys.exit("需要 Pillow：請先執行  pip install pillow")

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "assets-src" / "words", ROOT / "assets" / "words"
SIZE, FILL = 512, 0.86          # finished size, share of the canvas the drawing's longer side takes
KEY = (1, 254, 3)               # temporary colour used while flood filling


def slugify(w):
    return re.sub(r"[^a-z0-9]+", "-", w.lower()).strip("-")


def has_clear_border(im):
    a = im.getchannel("A")
    w, h = a.size
    pts = [(x, y) for x in (0, w // 2, w - 1) for y in (0, h // 2, h - 1) if (x, y) != (w // 2, h // 2)]
    return all(a.getpixel(p) < 10 for p in pts)


def cut_background(im, tol):
    rgb = im.convert("RGB")
    w, h = rgb.size
    step = max(1, min(w, h) // 64)
    seeds = [(x, 0) for x in range(0, w, step)] + [(x, h - 1) for x in range(0, w, step)] + \
            [(0, y) for y in range(0, h, step)] + [(w - 1, y) for y in range(0, h, step)]
    for p in seeds:
        if rgb.getpixel(p) != KEY:
            ImageDraw.floodfill(rgb, p, KEY, thresh=tol)
    r, g, b = rgb.split()
    is_bg = ImageChops.multiply(ImageChops.multiply(
        r.point(lambda v: 255 if v == KEY[0] else 0), g.point(lambda v: 255 if v == KEY[1] else 0)),
        b.point(lambda v: 255 if v == KEY[2] else 0))
    alpha = ImageChops.subtract(im.getchannel("A"), is_bg)
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))   # drop the light halo, soften the edge
    out = im.copy()
    out.putalpha(alpha)
    return out


def finish(src: Path, keep_bg: bool, tol: int):
    im = Image.open(src).convert("RGBA")
    if not keep_bg and not has_clear_border(im):
        im = cut_background(im, tol)
    box = im.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox()
    if not box:
        raise ValueError("圖裡面沒有東西（背景去掉後全空）")
    im = im.crop(box)
    side = round(max(im.size) / FILL)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
    canvas = canvas.resize((SIZE, SIZE), Image.LANCZOS)
    DST.mkdir(parents=True, exist_ok=True)
    out = DST / f"{slugify(src.stem)}.webp"
    for q in (88, 80, 70, 60):
        canvas.save(out, "WEBP", quality=q, method=6, alpha_quality=90)
        if out.stat().st_size <= 100 * 1024:
            break
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*", help="只處理這些（不填 = 全部）")
    ap.add_argument("--keep-bg", action="store_true", help="原圖已經是透明背景，不要去背")
    ap.add_argument("--tol", type=int, default=48, help="去背的顏色容差（預設 48）")
    args = ap.parse_args()
    files = sorted(p for p in SRC.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))
    if args.slugs:
        want = {slugify(s) for s in args.slugs}
        files = [p for p in files if slugify(p.stem) in want]
    if not files:
        sys.exit(f"{SRC} 裡沒有要處理的圖")
    for p in files:
        try:
            out = finish(p, args.keep_bg, args.tol)
            print(f"✓ {p.name} → assets/words/{out.name} ({out.stat().st_size // 1024} KB)")
        except Exception as e:  # noqa: BLE001 - keep going with the other pictures
            print(f"✗ {p.name}: {e}")


if __name__ == "__main__":
    main()
