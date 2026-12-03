#!/usr/bin/env python3
"""Delningsbilden (Open Graph, 1200 × 630) som LinkedIn, Teams och Slack visar när någon delar en länk till sidan.

Samma uttryck som hero: svart yta med röd/bärnstensglöd, loggan, rubriken i Hanken Grotesk och en rad i JetBrains Mono.
Kör från repots rot när rubriken eller loggan ändras (filen checkas in, deployen behöver inte köra detta):
    pip install playwright
    python3 scripts/og.py
Skriver src/assets/og.png.
"""
import pathlib
import tempfile

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "src" / "fonts"
LOGO = (ROOT / "src" / "assets" / "logo.svg").read_text(encoding="utf-8")
OUT = ROOT / "src" / "assets" / "og.png"

HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:H;font-weight:400;src:url({(FONTS / 'hanken-grotesk-latin-400-normal.woff2').as_uri()})}}
@font-face{{font-family:M;font-weight:500;src:url({(FONTS / 'jetbrains-mono-latin-500-normal.woff2').as_uri()})}}
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#000;color:#f0efeb}}
.g{{position:absolute;border-radius:50%}}
.g1{{width:1100px;height:1100px;right:-460px;top:-240px;background:radial-gradient(closest-side,rgba(229,53,43,.62),rgba(229,53,43,.18) 55%,rgba(229,53,43,0))}}
.g2{{width:720px;height:720px;right:-140px;top:120px;background:radial-gradient(closest-side,rgba(255,170,90,.42),rgba(255,170,90,0))}}
.in{{position:absolute;inset:0;padding:72px 80px;display:flex;flex-direction:column;justify-content:space-between}}
.logo{{width:150px;color:#f0efeb}} .logo svg{{display:block;width:100%;height:auto}}
h1{{font:400 84px/0.98 H;letter-spacing:-.045em;margin:0;max-width:10.5em}}
p{{font:500 20px/1 M;letter-spacing:.08em;text-transform:uppercase;color:#a3a29c;margin:34px 0 0}}
</style></head><body><i class="g g1"></i><i class="g g2"></i><div class="in">
<div class="logo">{LOGO}</div>
<div><h1>AI, data och system som går i drift.</h1><p>JBM Systems AB · Stockholm · jbmsystems.se</p></div>
</div></body></html>"""


def launch(pw):
    try:
        return pw.chromium.launch()
    except Exception:
        # Förinstallerad Chromium i vissa miljöer (t.ex. Claude Code i molnet).
        return pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")


with sync_playwright() as pw:
    browser = launch(pw)
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    # Sidan måste ligga som fil (inte set_content) för att typsnitten i src/fonts ska få laddas.
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as f:
        f.write(HTML)
    page.goto(pathlib.Path(f.name).as_uri(), wait_until="networkidle")
    page.evaluate("document.fonts.ready.then(() => document.fonts.size)")
    pathlib.Path(f.name).unlink()
    page.screenshot(path=str(OUT))
    browser.close()
print(f"Skrev {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} kB)")
