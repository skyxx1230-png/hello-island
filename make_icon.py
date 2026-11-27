"""Draw the 180x180 home-screen icon (sky, sun, sea, a little whale) with plain Python.

No image library needed: shapes are rasterised with 4x supersampling and written as PNG.
Run:  python make_icon.py   ->  icon-180.png and docs/icon-180.png
"""
import math
import struct
import zlib
from pathlib import Path

N, SS = 180, 4                      # output size, supersampling factor


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


SKY_TOP, SKY_BOT = hexrgb("#DDF4FF"), hexrgb("#BDE8FA")
SUN, SEA, FOAM = hexrgb("#FFD04A"), hexrgb("#22A9BA"), hexrgb("#E9FBFD")
WHALE, BELLY, INK = hexrgb("#4FA8E8"), hexrgb("#BFE4FA"), hexrgb("#22354A")
BALLS = [hexrgb("#FF6A58"), hexrgb("#FFB21E"), hexrgb("#46B862")]


def ell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def colour(x, y):
    """Colour of one sample point in 0..180 space (later layers win)."""
    t = y / N
    c = tuple(round(a + (b - a) * t) for a, b in zip(SKY_TOP, SKY_BOT))
    if ell(x, y, 152, 26, 30, 30):
        c = SUN
    for i, bc in enumerate(BALLS):                       # three toy balls = "A B C"
        bx = 50 + i * 40
        if ell(x, y, bx, 38, 15, 15):
            c = bc
            if ell(x, y, bx - 5, 33, 4.5, 4.5):
                c = (255, 255, 255)
    # spout
    for dx, dy, r in ((90, 72, 5), (82, 64, 4), (98, 64, 4), (90, 58, 3.5)):
        if ell(x, y, dx, dy, r, r):
            c = WHALE
    # tail (triangle-ish fan on the right)
    if 128 <= x <= 160 and abs(y - (112 - (x - 128) * 0.9)) <= (x - 128) * 0.55 + 3:
        c = WHALE
    if ell(x, y, 88, 112, 44, 30):                        # body
        c = BELLY if y > 118 and ell(x, y, 86, 124, 34, 14) else WHALE
    if ell(x, y, 70, 104, 5, 5.5):                       # eye
        c = INK
        if ell(x, y, 71.5, 102, 1.8, 1.8):
            c = (255, 255, 255)
    if ell(x, y, 60, 114, 5, 3) and y > 114:             # smile
        c = INK
    # sea with round wave tops, drawn over the whale's lower half
    wave = 132 - 6 * max(0.0, math.cos((x % 18 - 9) / 9 * math.pi / 2))
    if y >= wave:
        c = SEA
        if 150 <= y <= 153 and (x % 36) < 18:
            c = FOAM
    return c


def render():
    rows = []
    for py in range(N):
        row = bytearray([0])                             # PNG filter: none
        for px in range(N):
            acc = [0, 0, 0]
            for sy in range(SS):
                for sx in range(SS):
                    r, g, b = colour(px + (sx + 0.5) / SS, py + (sy + 0.5) / SS)
                    acc[0] += r; acc[1] += g; acc[2] += b
            row += bytes(round(v / (SS * SS)) for v in acc)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    root = Path(__file__).parent
    png = render()
    (root / "docs").mkdir(exist_ok=True)
    for p in (root / "icon-180.png", root / "docs" / "icon-180.png"):
        p.write_bytes(png)
    print("wrote icon-180.png", len(png), "bytes")
