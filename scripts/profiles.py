#!/usr/bin/env python3
"""Genererar konsultprofiler (PDF, en sida per person och språk) från src/profiles.json.

Kör från repots rot när innehållet ändras:
    pip install playwright && python3 -m playwright install chromium
    python3 scripts/profiles.py

PDF:erna hamnar i profiler/ och checkas in. Deployen kopierar dem till sajten.
Inga personliga kontaktuppgifter i profilerna: kontakt sker via kontakt@jbmsystems.se.
"""
import base64
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "src" / "profiles.json").read_text(encoding="utf-8"))
OUT = ROOT / "profiler"
FONTS = ROOT / "src" / "fonts"
# Loggan från scripts/logo.py (currentColor + röd kvadrat som prick över j:et)
LOGO = (ROOT / "src" / "assets" / "logo.svg").read_text(encoding="utf-8").strip()


def b64(path: pathlib.Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def font_face(family: str, weight: int, file: str) -> str:
    return (
        f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
        f"src:url(data:font/woff2;base64,{b64(FONTS / file)}) format('woff2')}}"
    )


FONT_CSS = "".join(
    [
        font_face("Hanken Grotesk", 400, "hanken-grotesk-latin-400-normal.woff2"),
        font_face("Hanken Grotesk", 500, "hanken-grotesk-latin-500-normal.woff2"),
        font_face("Hanken Grotesk", 600, "hanken-grotesk-latin-600-normal.woff2"),
        font_face("JetBrains Mono", 400, "jetbrains-mono-latin-400-normal.woff2"),
        font_face("JetBrains Mono", 500, "jetbrains-mono-latin-500-normal.woff2"),
    ]
)

CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:210mm;height:297mm;overflow:hidden}
body{font-family:'Hanken Grotesk',sans-serif;color:#151515;background:#fff;font-size:9.6pt;line-height:1.45;
  -webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:210mm;height:297mm;padding:15mm 16mm 0;display:flex;flex-direction:column}
.mono{font-family:'JetBrains Mono',monospace}
.top{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:1px solid #151515;padding-bottom:3mm}
.logo{line-height:0;color:#151515}
.logo svg{display:block;height:14pt;width:auto;margin-bottom:-3.2pt}
.top .doc{line-height:1}
.doc{font-size:7.6pt;letter-spacing:.08em;text-transform:uppercase;color:#6b6b66}
.hero{display:flex;gap:7mm;align-items:center;margin:8mm 0 6mm}
.hero img{width:30mm;height:30mm;border-radius:50%;object-fit:cover}
h1{font-size:25pt;font-weight:600;letter-spacing:-.025em;line-height:1.05}
.role{font-size:12.5pt;margin-top:1.5mm}
.role span{color:#e5352b}
.years{font-size:8pt;color:#6b6b66;margin-top:1.5mm;letter-spacing:.04em}
.grid{display:grid;grid-template-columns:1fr 52mm;gap:9mm;flex:1}
h2{font-size:7.6pt;letter-spacing:.1em;text-transform:uppercase;color:#6b6b66;font-weight:500;margin:0 0 2.2mm}
h2::before{content:"/ ";color:#e5352b}
.sum{font-size:10.6pt;line-height:1.5;margin-bottom:6mm}
.as{padding:3.2mm 0;border-top:1px solid #e3e1db}
.as:last-of-type{border-bottom:1px solid #e3e1db}
.as h3{font-size:10.2pt;font-weight:600;letter-spacing:-.005em}
.as .meta{font-size:7.6pt;color:#6b6b66;margin:.6mm 0 1.4mm}
.as p{color:#2b2b28}
.earlier{margin-top:5mm}
.side section{margin-bottom:6mm}
.tags{display:flex;flex-wrap:wrap;gap:1.4mm}
.tags span{font-size:7.6pt;border:1px solid #d6d3cc;border-radius:99px;padding:.8mm 2.4mm;white-space:nowrap}
.side p{font-size:9pt}
.page{padding-bottom:22mm}
.foot{position:absolute;left:0;right:0;bottom:0;height:17mm;background:#151515;color:#f1efe9;padding:0 16mm;
  display:flex;justify-content:space-between;align-items:center;font-size:8.6pt}
.foot b{font-weight:600;color:#fff}
.foot .r{color:#e5352b}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def render(p: dict, lang: str) -> str:
    lab = DATA["labels"][lang]
    photo = b64(ROOT / "src" / "assets" / p["photo"])
    assignments = "".join(
        f'<div class="as"><h3>{esc(a["title"][lang])}</h3>'
        f'<div class="meta mono">{esc(a["meta"][lang])}</div><p>{esc(a["text"][lang])}</p></div>'
        for a in p["assignments"]
    )
    earlier = (
        f'<div class="earlier"><h2>{lab["earlier"]}</h2><p>{esc(p["earlier"][lang])}</p></div>'
        if p.get("earlier")
        else ""
    )
    cert = (
        f'<section><h2>{lab["cert"]}</h2><p>{esc(p["cert"][lang])}</p></section>'
        if p.get("cert")
        else ""
    )
    tags = "".join(f"<span>{esc(t)}</span>" for t in p["tech"])
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8">
<title>{esc(p['name'])}, {lab['doc']}, JBM Systems</title>
<style>{FONT_CSS}{CSS}</style></head><body><div class="page">
<div class="top"><div class="logo">{LOGO}</div><div class="doc mono">{lab['doc']} · JBM Systems AB</div></div>
<div class="hero"><img src="data:image/jpeg;base64,{photo}" alt="">
<div><h1>{esc(p['name'])}</h1><div class="role">{esc(p['role'][lang])}<span>.</span></div>
<div class="years mono">{esc(p['years'][lang])}{' · ' + esc(p['focus'][lang]) if p.get('focus') else ''}</div></div></div>
<div class="grid"><div class="main">
<h2>{lab['summary']}</h2><p class="sum">{esc(p['summary'][lang])}</p>
<h2>{lab['assignments']}</h2>{assignments}{earlier}
</div><div class="side">
<section><h2>{lab['tech']}</h2><div class="tags">{tags}</div></section>
<section><h2>{lab['edu']}</h2><p>{esc(p['edu'][lang])}</p></section>
{cert}
<section><h2>{lab['lang']}</h2><p>{esc(p['lang'][lang])}</p></section>
<section><h2>{lab['work']}</h2><p>{esc(lab['workText'])}</p></section>
</div></div>
<div class="foot"><span>{lab['footer']} <b>kontakt@jbmsystems.se</b></span><span class="mono">jbmsystems.se<span class="r">.</span></span></div>
</div></body></html>"""


def main() -> int:
    from playwright.sync_api import sync_playwright

    OUT.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception:
            # Förinstallerad Chromium i vissa miljöer (t.ex. Claude Code i molnet).
            browser = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        page = browser.new_page()
        for p in DATA["people"]:
            for lang in ("sv", "en"):
                page.set_content(render(p, lang), wait_until="load")
                page.evaluate("document.fonts.ready")
                h = page.evaluate("document.querySelector('.page').scrollHeight")
                target = OUT / f"{p['slug']}-{lang}.pdf"
                page.pdf(path=str(target), format="A4", print_background=True,
                         margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
                flag = "  VARNING: mer än en sida" if h > 1123 else ""
                print(f"{target.relative_to(ROOT)}  ({target.stat().st_size // 1024} kB){flag}")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
