#!/usr/bin/env python3
"""Gör de enhetliga porträtten: friställer originalen i src/assets/original/*.jpg, gör dem svartvita och lägger dem på
samma svarta bakgrund med ett svagt rött och bärnstensfärgat sken (som i hero). Skriver src/assets/<namn>.jpg (600 px),
som profil-PDF:erna använder och som scripts/portraits.py gör WebP av.

Beslut 2026-12-04 (Johan): svartvitt på mörk bakgrund, eftersom originalen är tagna i väldigt olika ljus.

Kör från repots rot när ett original byts:
    pip install "rembg[cpu]" pillow numpy
    python3 scripts/portraits_bw.py && python3 scripts/portraits.py && python3 scripts/profiles.py
Första körningen laddar ner modellen isnet-general-use (cirka 180 MB) till ~/.u2net.

P = huvudets överkant, hakans nederkant och ansiktets mitt i x, i pixlar i originalet (600 × 600). Mät om dem om ett
original byts. Huvudet skalas till cirka HEAD px högt, men högst 1,25× och minst 0,7× (Malik står långt bort och
Sylwester nära i originalen), och axlarna tonas ut mot botten.
"""
import pathlib

import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove

ROOT = pathlib.Path(__file__).resolve().parent.parent / "src" / "assets"
S = 600
P = {"johan": (62, 395, 292), "malik": (137, 335, 290), "bari": (84, 443, 276), "sylwester": (26, 518, 290)}
HEAD, TOP = 290, 60


def box(a, r):
    """Boxoskärpa i båda led med kumulativa summor."""
    for ax in (0, 1):
        p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)], mode="edge")
        c = np.cumsum(p, axis=ax)
        n = c.shape[ax]
        a = (np.take(c, range(2 * r + 1, n), axis=ax) - np.take(c, range(0, n - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a


def clean(im):
    """Mjukare kant och kantfärger hämtade inifrån, så att den gamla bakgrunden (himmel, träd) inte lyser igenom."""
    a = np.asarray(im).astype(np.float32) / 255.0
    rgb, al = a[..., :3], a[..., 3]
    al = np.clip((box(al, 1) - 0.18) / 0.82, 0, 1)
    al = box(al, 1)
    est = box(rgb * al[..., None], 4) / np.maximum(box(al, 4)[..., None], 1e-4)
    edge = ((al > 0) & (al < 0.97))[..., None]
    return np.where(edge, est, rgb), al


def mono(rgb, al):
    """Svartvitt med jämnad ljusstyrka och lite mer kontrast."""
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    m = al > 0.9
    lum = lum * (0.46 / lum[m].mean()) ** 0.5
    lum = np.clip((lum - 0.5) * 1.12 + 0.5, 0, 1)
    return np.repeat(lum[..., None], 3, 2)


def background(seed):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    base = np.array([0.067, 0.067, 0.063]) * np.ones((S, S, 3), np.float32)

    def glow(cx, cy, r, col, a):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
        return (np.clip(1 - d, 0, 1) ** 2 * a)[..., None] * np.array(col)

    g = glow(S * 0.86, S * 0.18, S * 0.95, [0.9, 0.21, 0.17], 0.44) + glow(S * 0.74, S * 0.46, S * 0.55, [1.0, 0.66, 0.36], 0.2)
    out = base * (1 - np.clip(g.max(2, keepdims=True), 0, 1)) + g
    out += np.random.default_rng(seed).normal(0, 0.008, (S, S, 1))
    return np.clip(out, 0, 1)


def portrait(session, name, seed):
    top, chin, cx = P[name]
    sc = min(1.25, max(0.7, HEAD / (chin - top)))
    cut = remove(Image.open(ROOT / "original" / f"{name}.jpg").convert("RGB"), session=session)
    rgb, al = clean(cut.convert("RGBA"))
    rgb = mono(rgb, al)
    src = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), "RGBA")
    w = round(S * sc)
    src = src.resize((w, w), Image.LANCZOS)
    if sc > 1:
        alpha = src.getchannel("A")
        src = src.convert("RGB").filter(ImageFilter.UnsharpMask(1.4, 70, 2)).convert("RGBA")
        src.putalpha(alpha)
    ox, oy = round(S / 2 - cx * sc), round(TOP - top * sc)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer.alpha_composite(src, (max(ox, 0), max(oy, 0)), (max(-ox, 0), max(-oy, 0)))
    la = np.asarray(layer).astype(np.float32) / 255.0
    end = min(S * 0.97, oy + w - 4)
    start = end - min(S * 0.24, 0.5 * (end - (oy + chin * sc)))
    f = np.clip((end - np.arange(S)[:, None]) / (end - start), 0, 1)
    la[..., 3] *= f * f * (3 - 2 * f)
    out = background(seed) * (1 - la[..., 3:]) + la[..., :3] * la[..., 3:]
    return Image.fromarray((out * 255).astype(np.uint8))


if __name__ == "__main__":
    session = new_session("isnet-general-use")
    for i, name in enumerate(P):
        out = ROOT / f"{name}.jpg"
        portrait(session, name, 11 + i).save(out, quality=92)
        print(f"{out.name}: {out.stat().st_size // 1024} kB")
