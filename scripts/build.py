#!/usr/bin/env python3
"""Bygger sidan till dist/ från src/.

  dist/index.html        från src/template.html (loggan inbäddad som SVG-kod, Azure-loggan som base64)
  dist/404.html          från src/404.html
  dist/img/*.webp        porträtten (520 px, skapade av scripts/portraits.py)
  dist/fonts/*.woff2     typsnitten, så att inget hämtas från Google
  dist/favicon.svg, favicon-32.png, apple-touch-icon.png, og.png
  dist/robots.txt, sitemap.xml, profiler/*.pdf

Kör från repots rot:  python3 scripts/build.py   och öppna sedan dist/index.html.
Deployen (.github/workflows/deploy.yml) kör samma skript och publicerar dist/.
"""
import base64
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
ASSETS = SRC / "assets"
DIST = ROOT / "dist"

# Små bilder som bäddas in som base64 i stället för egna filer.
EMBED = {"L_AZURE": "azure.png"}
# Loggan (från scripts/logo.py) bäddas in som SVG-kod, så att den tar färgen från CSS (currentColor).
INLINE = {"LOGO": "logo.svg"}
PORTRAITS = ["johan", "malik", "bari", "sylwester"]
ICONS = ["favicon.svg", "favicon-32.png", "apple-touch-icon.png", "og.png"]
PAGES = {"template.html": "index.html", "404.html": "404.html"}


def render(path: pathlib.Path) -> str:
    html = path.read_text(encoding="utf-8")
    for key, name in EMBED.items():
        data = (ASSETS / name).read_bytes()
        mime = {"png": "image/png", "svg": "image/svg+xml"}.get(name.rsplit(".", 1)[1], "image/jpeg")
        html = html.replace("{{" + key + "}}", f"data:{mime};base64," + base64.b64encode(data).decode())
    for key, name in INLINE.items():
        html = html.replace("{{" + key + "}}", (ASSETS / name).read_text(encoding="utf-8").strip())
    if "{{" in html and "}}" in html.split("{{", 1)[1]:
        left = html.split("{{", 1)[1].split("}}", 1)[0]
        raise SystemExit(f"Okänd platshållare kvar i {path.name}: {{{{{left}}}}}")
    return html


def main() -> int:
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "img").mkdir(parents=True)
    for src, out in PAGES.items():
        (DIST / out).write_text(render(SRC / src), encoding="utf-8")
    for name in PORTRAITS:
        shutil.copy2(ASSETS / f"{name}.webp", DIST / "img" / f"{name}.webp")
    for name in ICONS:
        shutil.copy2(ASSETS / name, DIST / name)
    shutil.copytree(SRC / "fonts", DIST / "fonts")
    shutil.copytree(SRC / "static", DIST, dirs_exist_ok=True)
    shutil.copytree(ROOT / "profiler", DIST / "profiler")
    (DIST / ".nojekyll").touch()
    total = sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file() and f.parent.name != "profiler")
    page = (DIST / "index.html").stat().st_size
    print(f"Byggde dist/ (index.html {page // 1024} kB, allt utom profilerna {total // 1024} kB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
