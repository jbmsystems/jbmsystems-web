#!/usr/bin/env python3
"""Genererar loggan (förslag B, beslut 2026-12-03) och alla loggfiler från typsnitten i src/fonts.

Loggan är "jbm" i Hanken Grotesk 600 där pricken över j:et är en röd kvadrat (#e5352b). Glyferna
görs om till banor så att filerna ser likadana ut överallt, utan typsnitt.

Kör från repots rot när loggan ändras (filerna checkas in, deployen behöver inte köra detta):
    pip install fonttools brotli playwright
    python3 scripts/logo.py

Skriver:
  src/assets/logo.svg              ordbilden med currentColor, bäddas in i sidan och profilerna
  src/assets/favicon.svg           ikonen (j med röd prick på mörk ruta), favicon
  src/assets/favicon-32.png        reservfavicon för webbläsare utan SVG-favicon
  src/assets/apple-touch-icon.png  180 px, för hemskärmen på iPhone
  brand/jbm-logo-svart.svg, brand/jbm-logo-vit.svg        ordbilden för ljus/mörk bakgrund
  brand/jbm-systems-svart.svg, brand/jbm-systems-vit.svg  med SYSTEMS (anbud, CV-mallar, mejlsignatur)
  brand/jbm-ikon.svg, brand/jbm-ikon-512.png              ikonen
  brand/jbm-profilbild.png (512 px), brand/jbm-avatar-200.png  LinkedIn och liknande
"""
import math
import pathlib
import sys

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "src" / "fonts"
ASSETS = ROOT / "src" / "assets"
BRAND = ROOT / "brand"

RED = "#e5352b"
INK_DARK = "#121211"   # text på ljus bakgrund
INK_LIGHT = "#f0efeb"  # text på mörk bakgrund
SUB_DARK = "#6b6b66"
SUB_LIGHT = "#a3a29c"
TILE = "#151515"
TRACK = -40      # samma täta spärr som .logo på sidan (-.04em)
DOT_SCALE = 1.18  # den röda kvadraten är lite större än j:ets vanliga prick


class Face:
    def __init__(self, file: str):
        self.t = TTFont(FONTS / file)
        self.gs = self.t.getGlyphSet()
        self.cm = self.t.getBestCmap()

    def adv(self, c: str) -> int:
        return self.t["hmtx"][self.cm[ord(c)]][0]

    def contours(self, c: str):
        rp = DecomposingRecordingPen(self.gs)
        self.gs[self.cm[ord(c)]].draw(rp)
        out, cur = [], []
        for op, args in rp.value:
            cur.append((op, args))
            if op in ("closePath", "endPath"):
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
        return out


def cbounds(contour):
    pts = [p for _, args in contour for p in args]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


HG = Face("hanken-grotesk-latin-600-normal.woff2")
JM = Face("jetbrains-mono-latin-500-normal.woff2")


class Mark:
    """Former i typsnittsenheter (y uppåt, baslinje 0). Roller: ink, red, sub."""

    def __init__(self):
        self.items = []
        self.box = [1e9, 1e9, -1e9, -1e9]

    def _grow(self, x0, y0, x1, y1):
        b = self.box
        self.box = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]

    def glyph(self, face, c, x, role="ink", s=1.0, drop_dot=False):
        cs = face.contours(c)
        dot = None
        if drop_dot:  # j:ets prick är konturen som ligger högst; den ersätts av den röda kvadraten
            dot = max(cs, key=lambda k: cbounds(k)[1])
            cs = [k for k in cs if k is not dot]
            d = cbounds(dot)
            dot = (x + d[0] * s, d[1] * s, x + d[2] * s, d[3] * s)
        self.items.append((role, "path", (cs, x, s)))
        for k in cs:
            b = cbounds(k)
            self._grow(x + b[0] * s, b[1] * s, x + b[2] * s, b[3] * s)
        return dot

    def rect(self, x, y, w, h, role="red"):
        self.items.append((role, "rect", (x, y, w, h)))
        self._grow(x, y, x + w, y + h)

    def svg(self, colors, pad=0.0, tile=None, attrs='role="img" aria-label="JBM Systems"'):
        x0, y0, x1, y1 = self.box
        w, h = x1 - x0, y1 - y0
        body = []
        if tile:  # (storlek, radie, fyllnad, andel av rutan som märket fyller)
            size, rad, fill, inner = tile
            sc = min(size * inner / w, size * inner / h)
            ox = (size - w * sc) / 2 - x0 * sc
            oy = (size - h * sc) / 2 + y1 * sc
            vw = vh = size
            if fill:
                body.append(f'<rect width="{size}" height="{size}" rx="{rad}" fill="{fill}"/>')
        else:
            p = pad * h
            sc = 1
            ox, oy = -x0 + p, y1 + p
            vw, vh = math.ceil(w + 2 * p), math.ceil(h + 2 * p)
        for role, kind, d in self.items:
            col = colors[role]
            if kind == "rect":
                x, y, rw, rh = d
                body.append(f'<rect x="{ox + x * sc:.1f}" y="{oy - (y + rh) * sc:.1f}" '
                            f'width="{rw * sc:.1f}" height="{rh * sc:.1f}" fill="{col}"/>')
            else:
                cs, x, s = d
                pen = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
                tp = TransformPen(pen, (s * sc, 0, 0, -s * sc, ox + x * sc, oy))
                for k in cs:
                    for op, args in k:
                        getattr(tp, op)(*args)
                body.append(f'<path d="{pen.getCommands()}" fill="{col}"/>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" {attrs}>'
                + "".join(body) + "</svg>\n")


def wordmark(lockup=False):
    m = Mark()
    x = 0
    dot = m.glyph(HG, "j", x, drop_dot=True)
    x += HG.adv("j") + TRACK
    m.glyph(HG, "b", x)
    x += HG.adv("b") + TRACK
    m.glyph(HG, "m", x)
    x += HG.adv("m") + TRACK
    cx, cy = (dot[0] + dot[2]) / 2, (dot[1] + dot[3]) / 2
    q = max(dot[2] - dot[0], dot[3] - dot[1]) * DOT_SCALE
    m.rect(cx - q / 2, cy - q / 2, q, q)
    if lockup:  # SYSTEMS i JetBrains Mono, versaler och spärrat, på samma baslinje
        s = 697 / 730 * 0.30
        x += 130
        for c in "SYSTEMS":
            m.glyph(JM, c, x, role="sub", s=s)
            x += (JM.adv(c) + 180) * s
    return m


def icon():
    m = Mark()
    dot = m.glyph(HG, "j", 0, drop_dot=True)
    cx, cy = (dot[0] + dot[2]) / 2, (dot[1] + dot[3]) / 2
    q = max(dot[2] - dot[0], dot[3] - dot[1]) * 1.25
    m.rect(cx - q / 2, cy - q / 2, q, q)
    return m


def png(page, svg: str, size: int, target: pathlib.Path, bg="transparent"):
    page.set_viewport_size({"width": size, "height": size})
    page.set_content(f'<style>html,body{{margin:0;background:{bg}}}svg{{display:block;width:{size}px;height:{size}px}}</style>{svg}')
    page.screenshot(path=str(target), omit_background=(bg == "transparent"))


def main() -> int:
    BRAND.mkdir(exist_ok=True)
    cur = {"ink": "currentColor", "red": RED, "sub": "currentColor"}
    dark = {"ink": INK_DARK, "red": RED, "sub": SUB_DARK}
    light = {"ink": INK_LIGHT, "red": RED, "sub": SUB_LIGHT}
    files = {
        ASSETS / "logo.svg": wordmark().svg(cur, attrs='aria-hidden="true" focusable="false"'),
        BRAND / "jbm-logo-svart.svg": wordmark().svg(dark, pad=0.12),
        BRAND / "jbm-logo-vit.svg": wordmark().svg(light, pad=0.12),
        BRAND / "jbm-systems-svart.svg": wordmark(True).svg(dark, pad=0.12),
        BRAND / "jbm-systems-vit.svg": wordmark(True).svg(light, pad=0.12),
    }
    ikon = icon().svg(light, tile=(64, 14, TILE, 0.72))
    files[ASSETS / "favicon.svg"] = ikon
    files[BRAND / "jbm-ikon.svg"] = ikon
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
        print(f"{path.relative_to(ROOT)}  ({len(text) // 1024 or 1} kB)")

    from playwright.sync_api import sync_playwright
    square = icon().svg(light, tile=(64, 0, TILE, 0.66))           # utan rundade hörn: iOS rundar själv
    profile = wordmark().svg(light, tile=(64, 0, TILE, 0.56))      # ordbilden centrerad på mörk ruta
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_page()
        png(page, ikon, 32, ASSETS / "favicon-32.png")
        png(page, square, 180, ASSETS / "apple-touch-icon.png")
        png(page, ikon, 512, BRAND / "jbm-ikon-512.png")
        png(page, profile, 512, BRAND / "jbm-profilbild.png")
        png(page, profile, 200, BRAND / "jbm-avatar-200.png")
        b.close()
    for f in ("favicon-32.png", "apple-touch-icon.png"):
        print(f"src/assets/{f}")
    for f in ("jbm-ikon-512.png", "jbm-profilbild.png", "jbm-avatar-200.png"):
        print(f"brand/{f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
