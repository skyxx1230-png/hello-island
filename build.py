"""Build the stand-alone pages from index.html (the claude.ai artifact source).

index.html          -> artifact body (no <html>/<head>; claude.ai adds them)
docs/index.html     -> full page served by GitHub Pages
英文小島.html        -> same full page, for opening offline on this computer

Run:  python build.py
"""
from pathlib import Path

ROOT = Path(__file__).parent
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


def main() -> None:
    body = (ROOT / "index.html").read_text(encoding="utf-8")
    page = HEAD + body + "</body></html>"
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "英文小島.html").write_text(page, encoding="utf-8")
    print("built docs/index.html and 英文小島.html")


if __name__ == "__main__":
    main()
