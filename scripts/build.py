#!/usr/bin/env python3
"""Bygger index.html från src/template.html.

Porträtten, bildloggorna (azure.png) och favicon i src/assets bäddas in som base64, och loggan (logo.svg) som SVG-kod, så att sidan blir en enda
fristående fil som kan laddas upp var som helst (one.com, Netlify, GitHub Pages).

Kör från repots rot:  python3 scripts/build.py
"""
import base64
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "template.html"
OUT = ROOT / "index.html"

PORTRAITS = {
    "P_MALIK": "malik.jpg",
    "P_BARI": "bari.jpg",
    "P_JOHAN": "johan.jpg",
    "P_SYLWESTER": "sylwester.jpg",
    "L_AZURE": "azure.png",
    "FAV_PNG": "favicon-32.png",
    "FAV_SVG": "favicon.svg",
    "TOUCH": "apple-touch-icon.png",
}
# Loggan (från scripts/logo.py) bäddas in som SVG-kod, så att den tar färgen från CSS (currentColor).
INLINE = {"LOGO": "logo.svg"}


def main() -> int:
    html = SRC.read_text(encoding="utf-8")
    for key, name in PORTRAITS.items():
        data = (ROOT / "src" / "assets" / name).read_bytes()
        mime = {"png": "image/png", "svg": "image/svg+xml"}.get(name.rsplit(".", 1)[1], "image/jpeg")
        uri = f"data:{mime};base64," + base64.b64encode(data).decode()
        html = html.replace("{{" + key + "}}", uri)
    for key, name in INLINE.items():
        html = html.replace("{{" + key + "}}", (ROOT / "src" / "assets" / name).read_text(encoding="utf-8").strip())
    if "{{" in html and "}}" in html.split("{{", 1)[1]:
        left = html.split("{{", 1)[1].split("}}", 1)[0]
        print(f"Varning: okänd platshållare kvar: {{{{{left}}}}}", file=sys.stderr)
        return 1
    OUT.write_text(html, encoding="utf-8")
    print(f"Byggde {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} kB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
