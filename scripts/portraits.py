#!/usr/bin/env python3
"""Gör om porträtten i src/assets/*.jpg (600 px) till WebP i 520 px (2 × 260 px, största visningen på sidan).

Kör från repots rot när ett porträtt byts (filerna checkas in, deployen behöver inte köra detta):
    pip install pillow
    python3 scripts/portraits.py
JPG-filerna är kvar som källa och används i profil-PDF:erna.
"""
import pathlib

from PIL import Image

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "src" / "assets"
SIZE = 520

for name in ["johan", "malik", "bari", "sylwester"]:
    im = Image.open(ASSETS / f"{name}.jpg").convert("RGB")
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    out = ASSETS / f"{name}.webp"
    im.save(out, "WEBP", quality=82, method=6)
    print(f"{out.name}: {out.stat().st_size // 1024} kB")
