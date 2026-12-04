#!/usr/bin/env python3
"""ANVÄNDS INTE sedan 2026-12-04 kväll: sidan och profilerna har de vanliga fotona i färg (src/assets/*.jpg = originalen).
Kör inte skriptet om ni inte vill tillbaka till de svartvita porträtten, eftersom det skriver över src/assets/*.jpg.

Gör de enhetliga porträtten: friställer originalen i src/assets/original/*.jpg, gör dem svartvita och lägger dem på
samma svarta bakgrund med ett svagt rött och bärnstensfärgat sken (som i hero). Skriver src/assets/<namn>.jpg (600 px),
som profil-PDF:erna använder och som scripts/portraits.py gör WebP av.

Beslut 2026-12-04 (Johan): svartvitt på mörk bakgrund, eftersom originalen är tagna i väldigt olika ljus. Omgjort samma
dag ("lite ojämna"): alla har nu samma ansiktsstorlek och placering, samma ljus och kontrast i ansiktet, samma bakgrund
och samma övertoning i botten, och friläggningskanten är renare.

Kör från repots rot när ett original byts (namn efter skriptet gör bara de porträtten, t.ex. `portraits_bw.py bari`):
    pip install "rembg[cpu]" pillow numpy scipy scikit-image
    python3 scripts/portraits_bw.py && python3 scripts/portraits.py && python3 scripts/profiles.py
Första körningen laddar ner modellen isnet-general-use (cirka 180 MB) till ~/.u2net.

FACE = ansiktsrutan i originalet (överkant, vänsterkant, storlek i px av 600), från scikit-images ansiktsdetektor
(LBP frontal face). Kör `python3 scripts/portraits_bw.py --detect` för att mäta om när ett original byts.
Ansiktsrutan skalas till FS px och placeras med överkanten på FY, mitt i bilden. Kroppen tonas ut mot botten mellan
FADE. Där originalet tar slut ovanför bildens nederkant (Sylwester och Bari är beskurna vid halsen) förlängs kroppen
nedåt, men den delen ligger helt i övertoningen.

SOFT = mjukare ton för den som behöver det (beslut 2026-12-04, Johan: Bari såg "lite evil" ut med hård kontrast och
mörka ögonhålor i solljuset). mix = gråskala med mer rött (slätare hud, ljusare skuggor), smooth = dämpar den finaste
detaljen (porer, stubb), flat = mindre storskalig kontrast (ögonhålor mot kinder), lo/k/mid = tonkurvan (ljusare
skuggor, lägre kontrast, ljusare mellantoner) och eyes = lyfter skuggorna runt ögonen. Bakgrunden är densamma för alla.

Ljusare 2026-12-04 kväll (Johan: "lite för mörkt"): TONE ger ljusare skuggor och mellantoner (ansiktets median runt 0,67
i stället för 0,51) och FADE börjar längre ned, så att mer av kroppen syns. Bakgrunden är oförändrad.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parent.parent / "src" / "assets"
S = 600
FACE = {"johan": (136, 167, 230), "malik": (179, 213, 154), "bari": (187, 143, 254), "sylwester": (190, 161, 292)}
FS, FY = 204, 172
FADE = (410, 600)
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
TONE = dict(mix=LUM, smooth=0.0, flat=1.0, lo=0.24, k=0.68, mid=0.68, eyes=0.0)
SOFT = {"bari": dict(mix=(0.55, 0.4, 0.05), smooth=0.45, flat=0.7, lo=0.31, k=0.57, mid=0.68, eyes=0.4)}


def detect():
    from skimage import io
    from skimage.data import lbp_frontal_face_cascade_filename
    from skimage.feature import Cascade

    det = Cascade(lbp_frontal_face_cascade_filename())
    for name in FACE:
        im = io.imread(ROOT / "original" / f"{name}.jpg")
        found = det.detect_multi_scale(img=im, scale_factor=1.1, step_ratio=1, min_size=(80, 80), max_size=(500, 500))
        f = max(found, key=lambda f: f["width"])
        print(f'"{name}": ({f["r"]}, {f["c"]}, {f["width"]}),')


def clean(cut):
    """Renare kant: kantpixlarna får färgen en bit inifrån (så att himmel och lampor inte lyser igenom), kanten dras in
    lite, och där personen når originalets sidor tonas axlarna ut i stället för att sluta i en rak kant."""
    a = np.asarray(cut.convert("RGBA")).astype(np.float32) / 255.0
    rgb, al = a[..., :3], a[..., 3]
    inside = ndimage.binary_erosion(al > 0.98, iterations=3)
    _, (iy, ix) = ndimage.distance_transform_edt(~inside, return_indices=True)
    near = rgb[iy, ix]
    w = ndimage.uniform_filter(inside.astype(np.float32), 11)
    avg = ndimage.uniform_filter(rgb * inside[..., None], (11, 11, 1)) / np.maximum(w[..., None], 1e-4)
    est = np.where(w[..., None] > 0.05, avg, near)
    band = ~inside & (al > 0)
    rgb = np.where(band[..., None], est, rgb)
    al = np.clip((ndimage.uniform_filter(al, 3) - 0.3) / 0.7, 0, 1)
    al = ndimage.gaussian_filter(al, 0.7)
    x = np.arange(al.shape[1], dtype=np.float32)
    side = np.clip(np.minimum(x, x[::-1]) / 60, 0, 1)
    return rgb, al * (side * side * (3 - 2 * side))[None, :]


def extend(lum, al, rows):
    """Förlänger kroppen nedåt där originalet är beskuret: den sista raden blir en mjuk, bredare och mörkare
    fortsättning, och originalets nedersta rader tonas över i den så att skarven inte syns."""
    if rows <= 0 or al[-1].max() < 0.5:
        return lum, al
    lum, al = lum.copy(), al.copy()
    xs = np.arange(lum.shape[1], dtype=np.float32)
    base_a = al[-3:].mean(0)
    base_l = (lum[-3:] * al[-3:]).sum(0) / np.maximum(al[-3:].sum(0), 1e-4)
    soft_l = ndimage.gaussian_filter1d(base_l * base_a, 14) / np.maximum(ndimage.gaussian_filter1d(base_a, 14), 1e-4)
    soft_a = ndimage.gaussian_filter1d(base_a, 6)
    n = 56
    for j in range(n):
        t = (j + 1) / n
        y = lum.shape[0] - n + j
        bl = ndimage.gaussian_filter1d(lum[y] * al[y], 1 + 8 * t) / np.maximum(ndimage.gaussian_filter1d(al[y], 1 + 8 * t), 1e-4)
        lum[y] = ((1 - t) * lum[y] + t * (0.5 * bl + 0.5 * soft_l)) * (1 - 0.25 * t)
    cx = (xs * soft_a).sum() / soft_a.sum()
    half = max(40.0, (soft_a > 0.5).sum() / 2)
    new_l, new_a = [], []
    for i in range(1, rows + 1):
        src = cx + (xs - cx) / (1 + 0.5 * i / half)
        lrow = np.interp(src, xs, soft_l)
        lrow = ndimage.gaussian_filter1d(lrow, 1 + i * 0.08) * 0.75 * (1 - 0.45 * min(1.0, i / 70))
        new_l.append(lrow)
        new_a.append(ndimage.gaussian_filter1d(np.interp(src, xs, soft_a), 1 + i * 0.05))
    return np.vstack([lum, np.array(new_l)]), np.vstack([al, np.array(new_a)])


def tone(rgb, al, box, soft=None):
    """Svartvitt med samma ljus och kontrast i ansiktet för alla: percentilerna i ansiktsrutan läggs på samma värden,
    med en mjuk tå så att skuggorna inte blir helt svarta. soft (se SOFT) gör tonen mjukare för en person."""
    t = {**TONE, **(soft or {})}
    lum = rgb @ np.asarray(t["mix"], np.float32)
    r, c, s = box
    m = np.zeros_like(al, bool)
    m[r + s // 6 : r + s * 5 // 6, c + s // 6 : c + s * 5 // 6] = True
    if t["smooth"]:
        w = ndimage.gaussian_filter(al, 1.6)
        b = ndimage.gaussian_filter(lum * al, 1.6) / np.maximum(w, 1e-4)
        lum = np.where(al > 0.5, b + (1 - t["smooth"]) * (lum - b), lum)
    if t["flat"] != 1:
        w = ndimage.gaussian_filter(al, 10)
        b = ndimage.gaussian_filter(lum * al, 10) / np.maximum(w, 1e-4)
        lum = lum + (t["flat"] - 1) * (b - np.median(b[m & (al > 0.95)]))
    v = lum[m & (al > 0.95)]
    lo, mid, hi = np.percentile(v, [4, 50, 96])
    a0, k = t["lo"], t["k"]
    x = (lum - lo) / max(hi - lo, 1e-3)
    y = np.where(x >= 0, a0 + k * x, a0 * np.exp(k * np.minimum(x, 0) / a0))
    ym = a0 + k * (mid - lo) / max(hi - lo, 1e-3)
    y = np.clip(y, 1e-4, None) ** (np.log(t["mid"]) / np.log(np.clip(ym, 0.05, 0.95)))
    y = np.where(y > 0.8, 0.8 + 0.15 * np.tanh((y - 0.8) / 0.15), y)
    if t["eyes"]:
        yy, xx = np.mgrid[0 : al.shape[0], 0 : al.shape[1]].astype(np.float32)
        d = ((xx - (c + 0.5 * s)) / (0.34 * s)) ** 2 + ((yy - (r + 0.38 * s)) / (0.12 * s)) ** 2
        y = np.clip(y, 1e-4, 1) ** (1 - t["eyes"] * np.exp(-1.5 * d))
    return np.clip(y, 0, 1)


def background():
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    base = np.array([0.067, 0.067, 0.063]) * np.ones((S, S, 3), np.float32)

    def glow(cx, cy, r, col, a):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
        return (np.clip(1 - d, 0, 1) ** 2 * a)[..., None] * np.array(col)

    g = glow(S * 0.86, S * 0.18, S * 0.95, [0.9, 0.21, 0.17], 0.44) + glow(S * 0.74, S * 0.46, S * 0.55, [1.0, 0.66, 0.36], 0.2)
    out = base * (1 - np.clip(g.max(2, keepdims=True), 0, 1)) + g
    out += np.random.default_rng(11).normal(0, 0.008, (S, S, 1))
    return np.clip(out, 0, 1)


def portrait(cut, name):
    r, c, s = FACE[name]
    sc = FS / s
    ox, oy = S / 2 - (c + s / 2) * sc, FY - r * sc
    rgb, al = clean(cut)
    lum = tone(rgb, al, FACE[name], SOFT.get(name))
    rows = int(np.ceil((S + 8 - (oy + cut.height * sc)) / sc))
    lum, al = extend(lum, al, rows)
    src = Image.fromarray((np.dstack([lum, al]) * 255).astype(np.uint8), "LA")
    w, h = round(src.width * sc), round(src.height * sc)
    src = src.resize((w, h), Image.LANCZOS)
    if sc > 1:
        alpha = src.getchannel("A")
        src = src.convert("L").filter(ImageFilter.UnsharpMask(1.2, 60, 2)).convert("LA")
        src.putalpha(alpha)
    layer = Image.new("LA", (S, S), (0, 0))
    layer.paste(src, (round(ox), round(oy)))
    la = np.asarray(layer).astype(np.float32) / 255.0
    f = np.clip((FADE[1] - np.arange(S, dtype=np.float32)[:, None]) / (FADE[1] - FADE[0]), 0, 1)
    a = la[..., 1] * f * f * (3 - 2 * f)
    out = background() * (1 - a[..., None]) + la[..., :1] * a[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


if __name__ == "__main__":
    if "--detect" in sys.argv:
        detect()
        sys.exit()
    from rembg import new_session, remove

    session = new_session("isnet-general-use")
    for name in [a for a in sys.argv[1:] if a in FACE] or list(FACE):
        cut = remove(Image.open(ROOT / "original" / f"{name}.jpg").convert("RGB"), session=session)
        out = ROOT / f"{name}.jpg"
        portrait(cut, name).save(out, quality=92)
        print(f"{out.name}: {out.stat().st_size // 1024} kB")
