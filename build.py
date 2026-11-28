"""Build the stand-alone pages from index.html (the claude.ai artifact source).

index.html          -> artifact body (no <html>/<head>; claude.ai adds them)
docs/index.html     -> full page served by GitHub Pages
英文小島.html        -> same full page, for opening offline on this computer

Before that it syncs the drawn assets into the game:
  assets/clothes/clothes.json + *.svg  -> inlined into index.html (ASSET_CLOTHES)
  assets/words/*.webp, assets/ui/*.webp -> list of available pictures (PICS, UI_PICS); files copied to docs/assets/
  assets/packs/*.json                   -> extra word topics (PACKS)
  assets/stories/<id>.json              -> Story time text (STORIES); pictures copied to docs/assets/stories/
  assets/coloring/<id>/*.webp           -> Coloring pages (line art from tools/make_lineart.py); copied to docs/assets/coloring/
The generated parts of index.html sit between "@assets:" / "@end:" markers; never edit them by hand.

Run:  python build.py
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
A = ROOT / "assets"
HEAD = (
    '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
    '<meta name="apple-mobile-web-app-capable" content="yes">'
    '<meta name="mobile-web-app-capable" content="yes">'
    '<meta name="apple-mobile-web-app-title" content="英文小島">'
    '<meta name="theme-color" content="#DDF4FF">'
    '<link rel="apple-touch-icon" href="icon-180.png">'
    '<link rel="icon" href="icon-180.png">'
    '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
    'img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
)
# shown only if a word picture fails to load
PACK_EMOJI = {
    "ant": "🐜", "bee": "🐝", "butterfly": "🦋", "ladybug": "🐞", "spider": "🕷️", "worm": "🪱", "snail": "🐌",
    "caterpillar": "🐛", "doctor": "🧑‍⚕️", "nurse": "🧑‍⚕️", "teacher": "🧑‍🏫", "firefighter": "🧑‍🚒",
    "police officer": "👮", "chef": "🧑‍🍳", "farmer": "🧑‍🌾", "pilot": "🧑‍✈️", "whale": "🐳", "shark": "🦈",
    "octopus": "🐙", "crab": "🦀", "turtle": "🐢", "starfish": "⭐", "jellyfish": "🪼", "dolphin": "🐬",
    "park": "🏞️", "school": "🏫", "zoo": "🦁", "beach": "🏖️", "store": "🏪", "farm": "🚜", "library": "📚",
    "hospital": "🏥", "crayon": "🖍️", "pencil": "✏️", "book": "📕", "glue": "🧴", "scissors": "✂️",
    "paper": "📄", "chair": "🪑", "desk": "🗄️", "ball": "⚽", "doll": "🪆", "blocks": "🧱", "robot": "🤖",
    "puzzle": "🧩", "drum": "🥁", "kite": "🪁", "teddy bear": "🧸",
}


def js(v) -> str:
    """JSON that is safe inside a <script> element."""
    return json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def svg_body(p: Path) -> str:
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"<\?xml[^>]*\?>|<!--[\s\S]*?-->", "", t)
    t = re.sub(r"^[\s\S]*?<svg\b[^>]*>", "", t, count=1)
    t = re.sub(r"</svg>\s*$", "", t.strip())
    return re.sub(r"\s+", " ", re.sub(r">\s+<", "><", t)).strip()


def clothes_block() -> str:
    items = []
    man = A / "clothes" / "clothes.json"
    if man.exists():
        for it in json.loads(man.read_text(encoding="utf-8"))["items"]:
            e = {k: it[k] for k in ("id", "slot", "en", "zh", "price")}
            if it.get("plural"):
                e["pl"] = 1
            if it.get("mass"):
                e["mass"] = 1
            e["svg"] = svg_body(A / "clothes" / it["file"])
            if it.get("front"):
                e["svgFront"] = svg_body(A / "clothes" / it["front"])
            items.append(e)
    rows = ",\n  ".join(js(e) for e in items)
    return f"const ASSET_CLOTHES = [\n  {rows}\n];"


def words_block() -> str:
    pics = sorted(p.stem for p in (A / "words").glob("*.webp"))
    ui = sorted(p.stem[5:] for p in (A / "ui").glob("game-*.webp"))
    packs = []
    for f in sorted((A / "packs").glob("*.json")):
        pk = json.loads(f.read_text(encoding="utf-8"))
        for it in pk["items"]:
            it.setdefault("e", PACK_EMOJI.get(it["en"], "⭐"))
        packs.append(pk)
    rows = ",\n  ".join(js(p) for p in packs)
    return (f"const PICS = new Set({js(pics)});\n"
            f"const UI_PICS = new Set({js(ui)});\n"
            f"const PACKS = [\n  {rows}\n];")


def story_ids() -> list:
    index = A / "stories" / "index.json"
    return json.loads(index.read_text(encoding="utf-8")) if index.exists() else []


def stories_block() -> str:
    """Story text for Story time; the pictures stay files (assets/stories/<id>/cover.webp, p01.webp …).
    ln:1 marks a page that also has a coloring page (assets/coloring/<id>/p01.webp …)."""
    books = []
    for sid in story_ids():
        st = json.loads((A / "stories" / f"{sid}.json").read_text(encoding="utf-8"))
        folder = A / "stories" / sid
        lines = A / "coloring" / sid
        pages = []
        for i, p in enumerate(st["pages"], 1):
            e = {"text": p["text"], "zh": p["zh"]}
            if (folder / f"p{i:02d}.webp").exists():
                e["pic"] = 1
            if (lines / f"p{i:02d}.webp").exists():
                e["ln"] = 1
            pages.append(e)
        books.append({"id": sid, "en": st["en"], "zh": st["zh"], "level": st.get("level", 1),
                      "cover": int((folder / "cover.webp").exists()),
                      "coverLn": int((lines / "cover.webp").exists()), "pages": pages})
    rows = ",\n  ".join(js(b) for b in books)
    return f"const STORIES = [\n  {rows}\n];"


def inject(src: str, name: str, body: str) -> str:
    pat = re.compile(r"(/\* @assets:%s [^*]*\*/\n)[\s\S]*?(\n/\* @end:%s \*/)" % (name, name))
    if not pat.search(src):
        raise SystemExit(f"index.html 裡找不到 @assets:{name} 標記")
    return pat.sub(lambda m: m.group(1) + body + m.group(2), src, count=1)


def copy_dir(src: Path, dst: Path) -> int:
    dst.mkdir(parents=True, exist_ok=True)
    want = {p.name for p in src.glob("*.webp")}
    for old in dst.glob("*"):
        if old.name not in want:
            old.unlink()
    for name in want:
        s, d = src / name, dst / name
        if not d.exists() or d.stat().st_size != s.stat().st_size or d.stat().st_mtime < s.stat().st_mtime:
            shutil.copy2(s, d)
    return len(want)


def main() -> None:
    ip = ROOT / "index.html"
    body = ip.read_text(encoding="utf-8")
    new = inject(inject(inject(body, "words", words_block()), "clothes", clothes_block()), "stories", stories_block())
    if new != body:
        ip.write_text(new, encoding="utf-8")
        print("index.html: assets synced")
    page = HEAD + new + "</body></html>"
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "英文小島.html").write_text(page, encoding="utf-8")
    n = sum(copy_dir(A / d, ROOT / "docs" / "assets" / d) for d in ("words", "ui"))
    ids = story_ids()
    n += sum(copy_dir(A / "stories" / s, ROOT / "docs" / "assets" / "stories" / s) for s in ids if (A / "stories" / s).is_dir())
    n += sum(copy_dir(A / "coloring" / s, ROOT / "docs" / "assets" / "coloring" / s) for s in ids if (A / "coloring" / s).is_dir())
    for kind in ("stories", "coloring"):
        for old in (ROOT / "docs" / "assets" / kind).glob("*"):
            if old.is_dir() and old.name not in ids:
                shutil.rmtree(old)
    print(f"built docs/index.html and 英文小島.html ({n} pictures in docs/assets)")


if __name__ == "__main__":
    main()
