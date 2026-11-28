"""Check delivered assets against the rules in 素材交辦手冊.md (standard library only).

Run from the hello-island folder:   python tools/check_assets.py
Exit code 0 = everything passes, 1 = something must be fixed.
"""
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
TPL = A / "_template"
VIEWBOX = "-10 -22 220 312"
SLOTS = ["top", "dress", "bottom", "shoes", "hat", "back", "face", "held", "hair"]
SVG_OK = {"svg", "g", "path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "defs", "clipPath", "title", "desc"}
WORD_MAX = 100 * 1024
SVG_MAX = 8192

errors, warnings = [], []


def err(m):
    errors.append(m)


def warn(m):
    warnings.append(m)


def slugify(w):
    return re.sub(r"[^a-z0-9]+", "-", w.lower()).strip("-")


def image_info(p: Path):
    """(width, height, has_alpha, format) from the file header, or None."""
    b = p.read_bytes()[:64]
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
        return w, h, b[25] in (4, 6), "png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        kind = b[12:16]
        if kind == b"VP8X":
            w = int.from_bytes(b[24:27], "little") + 1
            h = int.from_bytes(b[27:30], "little") + 1
            return w, h, bool(b[20] & 0x10), "webp"
        if kind == b"VP8L":
            bits = int.from_bytes(b[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1, bool((bits >> 28) & 1), "webp"
        if kind == b"VP8 ":
            return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF, False, "webp"
    return None


# ---------------------------------------------------------------- word pictures
def check_words(extra_slugs):
    rows = list(csv.DictReader((TPL / "words-checklist.csv").open(encoding="utf-8-sig")))
    wanted = {r["slug"]: r for r in rows}
    wanted.update({s: {"priority": "pack"} for s in extra_slugs})
    folder = A / "words"
    have = {}
    for f in sorted(folder.glob("*")) if folder.exists() else []:
        if f.name.startswith(".") or f.is_dir():
            continue
        if f.suffix.lower() != ".webp":
            err(f"words/{f.name}: 最後交件要 .webp（原始檔請放 assets-src/）")
            continue
        if f.stem not in wanted:
            err(f"words/{f.name}: 檔名不在清單裡（要用 words-checklist.csv 的 slug，或先加進 packs/*.json）")
        info = image_info(f)
        if not info:
            err(f"words/{f.name}: 讀不到圖片格式")
            continue
        w, h, alpha, _ = info
        if (w, h) != (512, 512):
            err(f"words/{f.name}: 尺寸 {w}×{h}，要 512×512")
        if not alpha:
            err(f"words/{f.name}: 沒有透明背景（alpha）")
        if f.stat().st_size > WORD_MAX:
            err(f"words/{f.name}: {f.stat().st_size // 1024} KB，上限 {WORD_MAX // 1024} KB")
        have[f.stem] = f
    for prio in ("P1", "P2"):
        todo = [s for s, r in wanted.items() if r["priority"] == prio and s not in have]
        total = sum(1 for r in wanted.values() if r["priority"] == prio)
        print(f"  單字圖 {prio}: {total - len(todo)}/{total}" + (f"（還缺 {len(todo)} 張：{', '.join(todo[:12])}{' …' if len(todo) > 12 else ''}）" if todo else " ✓"))
    missing_pack = [s for s in extra_slugs if s not in have]
    if missing_pack:
        err(f"packs 用到但 words/ 裡沒有的圖：{', '.join(missing_pack)}")


# ---------------------------------------------------------------- clothes
def check_svg(p: Path, slot: str):
    if not p.exists():
        err(f"clothes/{p.name}: 檔案不存在")
        return ""
    text = p.read_text(encoding="utf-8")
    if len(text.encode("utf-8")) > SVG_MAX:
        err(f"clothes/{p.name}: {len(text.encode('utf-8'))} bytes，上限 {SVG_MAX}")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        err(f"clothes/{p.name}: 不是合法的 SVG/XML（{e}）")
        return text
    tag = lambda el: el.tag.split("}")[-1]
    if tag(root) != "svg":
        err(f"clothes/{p.name}: 最外層要是 <svg>")
    if root.get("viewBox") != VIEWBOX:
        err(f"clothes/{p.name}: viewBox 是 {root.get('viewBox')!r}，必須是 {VIEWBOX!r}")
    for el in root.iter():
        t = tag(el)
        if t not in SVG_OK:
            err(f"clothes/{p.name}: 不允許 <{t}>（只能用 {', '.join(sorted(SVG_OK))}）")
        for k, v in el.attrib.items():
            name = k.split("}")[-1]
            if name.lower().startswith("on") or "javascript:" in v.lower():
                err(f"clothes/{p.name}: 不允許事件屬性 {name}")
            if name == "href" or (re.search(r"url\(", v) and not re.fullmatch(r"url\(#[\w-]+\)", v.strip())):
                err(f"clothes/{p.name}: 不允許外部連結（{name}={v}）")
            if name == "style":
                warn(f"clothes/{p.name}: 請改用 fill= / stroke= 屬性，不要用 style=")
    if re.search(r"Gradient", text):
        warn(f"clothes/{p.name}: 用了漸層，風格要平塗")
    return text


def check_clothes():
    folder = A / "clothes"
    manifest = folder / "clothes.json"
    if not manifest.exists():
        print("  衣服：還沒有 assets/clothes/clothes.json")
        return
    try:
        items = json.loads(manifest.read_text(encoding="utf-8"))["items"]
    except Exception as e:  # noqa: BLE001 - report any malformed manifest
        err(f"clothes/clothes.json 讀不到：{e}")
        return
    existing = {i["id"] for i in json.loads((TPL / "existing-items.json").read_text(encoding="utf-8"))}
    seen, used_files = set(), {"clothes.json"}
    for it in items:
        iid = it.get("id", "")
        where = f"clothes.json [{iid or '?'}]"
        if not re.fullmatch(r"(%s)-[a-z0-9]+(-[a-z0-9]+)*" % "|".join(SLOTS), iid):
            err(f"{where}: id 要用 slot 開頭的小寫連字號格式，例如 top-raincoat-yellow")
        if iid in existing:
            err(f"{where}: id 跟遊戲裡現有的衣服重複")
        if iid in seen:
            err(f"{where}: id 重複")
        seen.add(iid)
        slot = it.get("slot")
        if slot not in SLOTS:
            err(f"{where}: slot {slot!r} 不存在（{', '.join(SLOTS)}）")
        elif not iid.startswith(slot + "-"):
            err(f"{where}: id 開頭要跟 slot 一樣")
        en = it.get("en", "")
        if not en or en != en.strip() or re.search(r"[A-Z]", en.replace("T-shirt", "")):
            err(f"{where}: en 要是小寫英文（T-shirt 例外）")
        if not it.get("zh"):
            err(f"{where}: 缺 zh")
        price = it.get("price")
        if not isinstance(price, int) or not 5 <= price <= 80:
            err(f"{where}: price 要是 5–80 的整數")
        for key in ("plural", "mass"):
            if key in it and not isinstance(it[key], bool):
                err(f"{where}: {key} 要是 true/false")
        if it.get("file") != f"{iid}.svg":
            err(f"{where}: file 要叫 {iid}.svg")
        front = it.get("front")
        if front and front != f"{iid}.front.svg":
            err(f"{where}: front 要叫 {iid}.front.svg")
        if front and slot not in ("back", "hair"):
            err(f"{where}: 只有 back 和 hair 可以有 front 檔")
        if slot == "hair" and not front:
            err(f"{where}: 髮型一定要有 .front.svg（前髮）")
        body = check_svg(folder / it.get("file", f"{iid}.svg"), slot)
        used_files.add(it.get("file", ""))
        if front:
            body += check_svg(folder / front, slot)
            used_files.add(front)
        if slot == "hair" and "currentColor" not in body:
            err(f"{where}: 髮型要用 fill=\"currentColor\" 才能換髮色")
    extra = [f.name for f in folder.glob("*") if f.is_file() and not f.name.startswith(".") and f.name not in used_files]
    if extra:
        warn(f"clothes/ 裡有 clothes.json 沒列到的檔案：{', '.join(extra)}")
    print(f"  衣服：{len(items)} 件")


# ---------------------------------------------------------------- new word packs
def check_packs():
    slugs = []
    folder = A / "packs"
    known = {r["slug"] for r in csv.DictReader((TPL / "words-checklist.csv").open(encoding="utf-8-sig"))}
    for f in sorted(folder.glob("*.json")) if folder.exists() else []:
        try:
            pk = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            err(f"packs/{f.name}: JSON 讀不到（{e}）")
            continue
        if pk.get("id") != f.stem or not re.fullmatch(r"[a-z][a-z0-9-]*", f.stem):
            err(f"packs/{f.name}: id 要跟檔名一樣，小寫英文")
        for k in ("en", "zh", "icon"):
            if not pk.get(k):
                err(f"packs/{f.name}: 缺 {k}")
        items = pk.get("items", [])
        if not 6 <= len(items) <= 14:
            err(f"packs/{f.name}: items 要 6–14 個（現在 {len(items)}）")
        for t in ("sentence", "question"):
            if t in pk and "{w}" not in pk[t]:
                err(f"packs/{f.name}: {t} 裡要有 {{w}}")
        for it in items:
            en, zh = it.get("en", ""), it.get("zh", "")
            if not en or not zh:
                err(f"packs/{f.name}: 每個單字都要有 en 和 zh")
                continue
            if en != en.lower():
                err(f"packs/{f.name}: {en!r} 要小寫")
            s = slugify(en)
            if s in known:
                warn(f"packs/{f.name}: {en!r} 已經在原本的單字清單裡，會共用同一張圖")
            slugs.append(s)
        if pk.get("icon") and slugify(pk["icon"]) not in {slugify(i.get('en', '')) for i in items}:
            err(f"packs/{f.name}: icon 要填這包裡其中一個單字")
        print(f"  單字包 {f.name}: {len(items)} 個字")
    return slugs


# ---------------------------------------------------------------- story pictures (故事繪本交辦手冊.md)
STORY_MAX = 150 * 1024


def check_stories():
    index = A / "stories" / "index.json"
    if not index.exists():
        return
    have = total = 0
    for sid in json.loads(index.read_text(encoding="utf-8")):
        meta = A / "stories" / f"{sid}.json"
        if not meta.exists():
            err(f"stories/{sid}.json 不見了（故事文字由 Claude 提供，請不要刪改）")
            continue
        st = json.loads(meta.read_text(encoding="utf-8"))
        names = ["cover"] + [f"p{i:02d}" for i in range(1, len(st["pages"]) + 1)]
        folder = A / "stories" / sid
        for name in names:
            total += 1
            f = folder / f"{name}.webp"
            if not f.exists():
                continue
            have += 1
            info = image_info(f)
            if not info:
                err(f"stories/{sid}/{f.name}: 讀不到圖片格式")
                continue
            w, h, _, _ = info
            if (w, h) != (1024, 768):
                err(f"stories/{sid}/{f.name}: 尺寸 {w}×{h}，要 1024×768")
            if f.stat().st_size > STORY_MAX:
                err(f"stories/{sid}/{f.name}: {f.stat().st_size // 1024} KB，上限 {STORY_MAX // 1024} KB")
        if folder.exists():
            extra = [p.name for p in folder.iterdir() if p.is_file() and not p.name.startswith(".") and p.stem not in names]
            if extra:
                err(f"stories/{sid}/ 有多出來的檔案（檔名要是 cover.webp、p01.webp…）：{', '.join(extra)}")
    print(f"  故事圖：{have}/{total}" + (" ✓" if have == total else ""))


def check_ui():
    folder = A / "ui"
    if not folder.exists():
        return
    for f in sorted(folder.glob("*")):
        if f.name.startswith(".") or f.is_dir():
            continue
        info = image_info(f) if f.suffix.lower() == ".webp" else None
        if not info:
            err(f"ui/{f.name}: 要是 .webp")
            continue
        w, h, alpha, _ = info
        if (w, h) != (512, 512) or not alpha:
            err(f"ui/{f.name}: 要 512×512、透明背景")
        if f.stat().st_size > WORD_MAX:
            err(f"ui/{f.name}: {f.stat().st_size // 1024} KB，上限 {WORD_MAX // 1024} KB")
    games = ["words", "find", "prep", "pop", "abc", "read", "odd", "memo", "count", "say", "talk", "story", "paint"]
    todo = [g for g in games if not (folder / f"game-{g}.webp").exists()]
    print(f"  遊戲按鈕圖：{len(games) - len(todo)}/{len(games)}" + (f"（還缺 {', '.join('game-' + g for g in todo)}）" if todo else " ✓"))


def main():
    print("Hello Island 素材檢查")
    pack_slugs = check_packs()
    check_words(pack_slugs)
    check_clothes()
    check_ui()
    check_stories()
    for w in warnings:
        print("  ⚠", w)
    for e in errors:
        print("  ✗", e)
    print("結果：" + ("全部通過 ✓" if not errors else f"有 {len(errors)} 個問題要修"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
