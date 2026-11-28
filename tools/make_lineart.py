"""Turn the story pictures into coloring pages (line art) for the Coloring game.

  assets-src/stories/<id>/cover.png, p01.png …   (2048×1536 flat-colour originals from the story handoff)
  -> assets/coloring/<id>/cover.webp, p01.webp …  (1024×768, dark lines on a transparent background)

The originals are flat colours with thick navy outlines, so:
  1. find the picture's palette (colours that fill solid areas) and snap every pixel to it (removes anti-aliasing)
  2. navy outline + small dark spots (pupils) -> thick lines
  3. every flat-colour area becomes a white space; where two areas meet, a thin line is drawn
  4. thin strokes (cloud rims, grass blades, plank lines) become thin lines instead of tiny areas
The game finds the areas again from the lines (alpha >= 128 = wall), so every line must be closed.

Needs numpy, scipy and Pillow.   Run:  python tools/make_lineart.py [story-id …]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets-src" / "stories"
OUT = ROOT / "assets" / "coloring"
SIZE = (1024, 768)
NAVY = np.array([35, 52, 75])
INK = (38, 42, 52)           # outline colour in the coloring page
INK2 = (88, 96, 110)         # thin inner lines
THIN = 4.0                   # an area narrower than ~2×THIN px (at 2048) is a stroke, not a space to colour
PAL_MIN = 120                # interior pixels a colour needs to count as a fill colour
CROSS = ndi.generate_binary_structure(2, 1)


def lum(c):
    c = np.asarray(c, dtype=np.float32)
    return c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114


def palette(rgb):
    """Colours that fill solid areas: a pixel counts when its 8 neighbours are the same colour."""
    k = (rgb[..., 0].astype(np.int32) << 16) | (rgb[..., 1].astype(np.int32) << 8) | rgb[..., 2]
    c = k[1:-1, 1:-1]
    inner = np.ones_like(c, dtype=bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                inner &= c == k[1 + dy:k.shape[0] - 1 + dy, 1 + dx:k.shape[1] - 1 + dx]
    vals, cnt = np.unique(c[inner], return_counts=True)
    keep = vals[cnt >= PAL_MIN][np.argsort(-cnt[cnt >= PAL_MIN])]
    cols = np.stack([(keep >> 16) & 255, (keep >> 8) & 255, keep & 255], 1).astype(np.int32)
    out = []
    for col in cols:                                 # drop near-duplicates (keep the more common one)
        if all(np.abs(col - o).max() > 10 for o in out):
            out.append(col)
    return k, np.array(out)


def snap(k, pal):
    uniq, inv = np.unique(k.ravel(), return_inverse=True)
    uc = np.stack([(uniq >> 16) & 255, (uniq >> 8) & 255, uniq & 255], 1).astype(np.int32)
    near = np.empty(len(uniq), dtype=np.int32)
    for s in range(0, len(uniq), 20000):
        d = ((uc[s:s + 20000, None, :] - pal[None, :, :]) ** 2).sum(-1)
        near[s:s + 20000] = d.argmin(1)
    return near[inv].reshape(k.shape)


def lineart(png: Path) -> Image.Image:
    im = Image.open(png).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    rgb = np.asarray(Image.alpha_composite(bg, im).convert("RGB"))
    k, pal = palette(rgb)
    idx = snap(k, pal)
    pl = lum(pal)
    is_ink = (np.abs(pal - NAVY).max(1) < 24) | (pl < 30)

    # crumbs left by anti-aliasing (a few pixels of an in-between colour) join their nearest real area
    crumbs = np.zeros(idx.shape, dtype=bool)
    for p in range(len(pal)):
        l, m = ndi.label(idx == p, structure=CROSS)
        if m:
            a = np.bincount(l.ravel())
            small = a < 48
            small[0] = False
            crumbs |= small[l]
    if crumbs.any():
        _, (iy, ix) = ndi.distance_transform_edt(crumbs, return_indices=True)
        idx = idx[iy, ix]
    ink = is_ink[idx]

    # areas: connected pixels of one palette colour
    lab = np.zeros(idx.shape, dtype=np.int32)
    n = 0
    for p in range(len(pal)):
        if is_ink[p]:
            continue
        l, m = ndi.label(idx == p, structure=CROSS)
        if m:
            lab[l > 0] = l[l > 0] + n
            n += m
    ids = np.arange(1, n + 1)
    area = ndi.sum(np.ones_like(lab), lab, ids)
    # how wide is each area: distance from its inside to its edge
    same = np.ones(lab.shape, dtype=bool)
    same[:, 1:] &= lab[:, 1:] == lab[:, :-1]
    same[:, :-1] &= lab[:, :-1] == lab[:, 1:]
    same[1:, :] &= lab[1:, :] == lab[:-1, :]
    same[:-1, :] &= lab[:-1, :] == lab[1:, :]
    same &= lab > 0
    width = ndi.maximum(ndi.distance_transform_edt(same), lab, ids)
    meanl = ndi.mean(lum(rgb), lab, ids)

    dark = np.zeros(n + 1, dtype=bool); dark[1:] = (meanl < 60) & (area < 7000)       # pupils, nostrils
    thin = np.zeros(n + 1, dtype=bool); thin[1:] = (width < THIN) & ~dark[1:]
    main = ink | dark[lab]
    sec = thin[lab]

    # thin line wherever two colour areas meet
    reg = np.where(main | sec, 0, lab)
    edge = np.zeros(reg.shape, dtype=bool)
    d = (reg[:, 1:] != reg[:, :-1]) & (reg[:, 1:] > 0) & (reg[:, :-1] > 0)
    edge[:, 1:] |= d
    d = (reg[1:, :] != reg[:-1, :]) & (reg[1:, :] > 0) & (reg[:-1, :] > 0)
    edge[1:, :] |= d
    edge = ndi.binary_dilation(edge, structure=CROSS, iterations=2)
    sec = (sec | edge) & ~main
    # thin strokes look better a little rounder
    sec = ndi.binary_closing(sec, structure=CROSS) & ~main

    h, w = main.shape
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[sec] = INK2 + (255,)
    out[main] = INK + (255,)
    return Image.fromarray(out, "RGBA").resize(SIZE, Image.LANCZOS)


def main():
    ids = sys.argv[1:] or json.loads((ROOT / "assets" / "stories" / "index.json").read_text(encoding="utf-8"))
    total = 0
    for sid in ids:
        src = SRC / sid
        if not src.is_dir():
            print(f"skip {sid}: no {src}")
            continue
        dst = OUT / sid
        dst.mkdir(parents=True, exist_ok=True)
        for png in sorted(src.glob("*.png")):
            if png.stem != "cover" and not (png.stem.startswith("p") and png.stem[1:].isdigit()):
                continue                              # characters.png etc.
            img = lineart(png)
            img.save(dst / f"{png.stem}.webp", "WEBP", lossless=True, quality=100, method=6)
            total += 1
            print(f"{sid}/{png.stem}.webp  {(dst / f'{png.stem}.webp').stat().st_size // 1024} KB")
    print(f"{total} coloring pages in {OUT}")


if __name__ == "__main__":
    main()
