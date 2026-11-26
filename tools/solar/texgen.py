import math
import numpy as np
from lib import hexc, fbm, ridged, sph_dirs, craters, mixc


def band_tex(W, H, seed, cols, bands, warp=0.05, swirl=3.0, spot=None, streak=0.25, detail=0.05):
    d, TH, PS = sph_dirs(W, H)
    lat = d[..., 2]
    n1 = fbm(d * swirl, 5, seed)
    n2 = fbm(np.stack([d[..., 0] * 1.5, d[..., 1] * 1.5, lat * 9.0], -1), 5, seed + 3)
    y = lat + (n1 - 0.5) * warp * 2 + (n2 - 0.5) * streak * 0.15
    t = np.zeros_like(y)
    for f, a, ph in bands:
        t += a * np.sin(y * f + ph)
    t = (t - t.min()) / (t.max() - t.min() + 1e-9)
    k = len(cols) - 1
    pos = np.clip(t, 0, 0.9999) * k
    i = np.floor(pos).astype(int)
    fr = (pos - i)[..., None]
    carr = np.array([hexc(c) for c in cols])
    out = carr[i] * (1 - fr) + carr[np.minimum(i + 1, k)] * fr
    fine = fbm(d * 14 + 3, 4, seed + 9)
    out = out * (1 + (fine[..., None] - 0.5) * detail * 4)
    if spot:
        la, lo, rx, ry, col = spot
        dl = (np.arcsin(np.clip(lat, -1, 1)) - la)
        lon = np.arctan2(d[..., 1], d[..., 0])
        dlo = np.arctan2(np.sin(lon - lo), np.cos(lon - lo))
        e = (dlo / rx) ** 2 + (dl / ry) ** 2
        m = np.exp(-e * 1.4)
        sw = 0.5 + 0.5 * fbm(d * 8, 3, seed + 20)
        out = out * (1 - m[..., None] * 0.9) + hexc(col) * (m * (0.65 + 0.35 * sw))[..., None] * 0.9
        ring = np.exp(-((np.sqrt(e) - 1.5) / 0.35) ** 2) * 0.35
        out = out * (1 + ring[..., None] * 0.35)
    return np.clip(out, 0, 1).astype(np.float32)


def jupiter(W, H):
    cols = ['#6b3f27', '#a2603a', '#d19a62', '#efe0c0', '#c78a55', '#8f522f', '#f5ecd8', '#b9754a']
    bands = [(22, 1.0, 0.3), (47, 0.7, 1.7), (9, 0.6, 0.9), (73, 0.35, 2.5)]
    return band_tex(W, H, 5, cols, bands, warp=0.05, swirl=2.6, spot=(math.radians(-21), math.radians(35), 0.28, 0.1, '#b8422a'), detail=0.06)


def saturn(W, H):
    cols = ['#b59258', '#d6b777', '#ecd9a6', '#f4e6bd', '#dcc088', '#c4a46a']
    bands = [(18, 1.0, 0.4), (41, 0.6, 1.1), (7, 0.5, 2.0)]
    return band_tex(W, H, 9, cols, bands, warp=0.03, swirl=2.0, detail=0.03)


def uranus(W, H):
    cols = ['#78cbd6', '#92dce3', '#a9eaee', '#8dd6df']
    bands = [(10, 1.0, 0.2), (23, 0.4, 1.0)]
    return band_tex(W, H, 13, cols, bands, warp=0.02, swirl=1.5, detail=0.015)


def neptune(W, H):
    cols = ['#1d3ca8', '#2c5bd6', '#3d78f0', '#2a52c4', '#5b94ff']
    bands = [(16, 1.0, 0.5), (38, 0.5, 2.0), (6, 0.5, 0.8)]
    t = band_tex(W, H, 21, cols, bands, warp=0.05, swirl=2.4, spot=(math.radians(-20), math.radians(80), 0.22, 0.09, '#12256e'), detail=0.05)
    d, _, _ = sph_dirs(W, H)
    st = ridged(d * np.array([3.0, 3.0, 9.0]), 3, 33)
    cl = np.clip((st - 0.88) * 8, 0, 1) * np.clip(1 - np.abs(d[..., 2]) * 1.4, 0, 1)
    return np.clip(t + cl[..., None] * 0.55, 0, 1).astype(np.float32)


def venus(W, H):
    d, _, _ = sph_dirs(W, H)
    q = d * 2.2
    w = fbm(q + 1.7 * np.stack([fbm(q * 1.3, 3, 4), fbm(q * 1.3, 3, 5), fbm(q * 1.3, 3, 6)], -1), 5, 7)
    s = np.sin(d[..., 2] * 9 + w * 6) * 0.5 + 0.5
    t = 0.6 * w + 0.4 * s
    t = (t - t.min()) / (t.max() - t.min())
    out = mixc(mixc(hexc('#c9964f'), hexc('#ecd29a'), t * 2), hexc('#fbf0cf'), (t - 0.5) * 2)
    return out.astype(np.float32)


def mercury(W, H):
    d, _, _ = sph_dirs(W, H)
    base = fbm(d * 3, 5, 31)
    cr, rim = craters(d, 260, 3, 0.015, 0.2, 0.55)
    v = 0.55 + 0.28 * base + cr * 0.35 + rim * 0.25
    return np.clip(mixc(hexc('#7d7873'), hexc('#c4bcb2'), v), 0, 1).astype(np.float32)


def moon(W, H, seed=2, dark='#6b6b6d', light='#c9c8c6', maria=0.5, ncr=180):
    d, _, _ = sph_dirs(W, H)
    mar = fbm(d * 1.8, 4, seed + 40)
    cr, rim = craters(d, ncr, seed, 0.015, 0.16, 0.5)
    v = 0.55 + 0.3 * fbm(d * 6, 4, seed) + cr * 0.3 + rim * 0.3
    v = v - np.clip((mar - 0.55) * 3, 0, 1) * maria * 0.5
    return np.clip(mixc(hexc(dark), hexc(light), v), 0, 1).astype(np.float32)


def mars(W, H):
    d, _, _ = sph_dirs(W, H)
    lat = d[..., 2]
    n = fbm(d * 2.3, 6, 51)
    n2 = fbm(d * 7, 4, 57)
    t = 0.6 * n + 0.4 * n2
    t = (t - 0.25) / 0.5
    out = mixc(mixc(hexc('#6e2f1d'), hexc('#c4592f'), t * 1.6), hexc('#e9a46c'), (t - 0.6) * 2.2)
    cr, rim = craters(d, 70, 8, 0.03, 0.12, 0.3)
    out = out * (1 + (cr * 0.4 + rim * 0.2)[..., None])
    cap = np.clip((np.abs(lat) - 0.9 + (n2 - 0.5) * 0.08) * 40, 0, 1)
    out = out * (1 - cap[..., None]) + hexc('#f6f1ea') * cap[..., None]
    return np.clip(out, 0, 1).astype(np.float32)


def earth(W, H):
    d, _, _ = sph_dirs(W, H)
    lat = d[..., 2]
    el = 0.62 * fbm(d * 1.55, 6, 61) + 0.38 * fbm(d * 3.4, 5, 67)
    land = el > 0.545
    h = np.clip((el - 0.545) / 0.2, 0, 1)
    deep = np.clip((0.545 - el) / 0.2, 0, 1)
    ocean = mixc(hexc('#2b7fd0'), hexc('#0b2f78'), deep * 1.4)
    wet = fbm(d * 3 + 9, 4, 71)
    arid = np.clip(1 - np.abs(np.abs(lat) - 0.38) * 3.2, 0, 1) * (1 - wet) * 1.4
    green = mixc(hexc('#2f7d3c'), hexc('#6fa045'), wet)
    land_c = mixc(green, hexc('#c9a25e'), arid)
    land_c = mixc(land_c, hexc('#7d6a55'), (h - 0.55) * 3)
    land_c = mixc(land_c, hexc('#fbfdff'), (h - 0.82) * 6)
    out = np.where(land[..., None], land_c, ocean)
    ice = np.clip((np.abs(lat) - 0.86 + (fbm(d * 5, 3, 75) - 0.5) * 0.12) * 28, 0, 1)
    out = out * (1 - ice[..., None]) + hexc('#f2f7ff') * ice[..., None]
    return np.clip(out, 0, 1).astype(np.float32)


def sun(W, H):
    d, _, _ = sph_dirs(W, H)
    g1 = ridged(d * 38, 3, 81)
    g2 = fbm(d * 11, 5, 83)
    g3 = fbm(d * 3.2, 4, 85)
    t = 0.45 * g1 + 0.35 * g2 + 0.2 * g3
    t = (t - t.min()) / (t.max() - t.min())
    out = mixc(mixc(hexc('#d9490a'), hexc('#ff9a1c'), t * 1.7), hexc('#fff0a0'), (t - 0.62) * 3.0)
    spots = np.zeros(t.shape)
    rng = np.random.default_rng(5)
    for i in range(7):
        la = rng.uniform(-0.35, 0.35)
        lo = rng.uniform(0, 6.28)
        c = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
        ang = np.arccos(np.clip(d @ c, -1, 1))
        r = rng.uniform(0.02, 0.05)
        spots += np.exp(-(ang / r) ** 2 * 2)
    sp = np.clip(spots, 0, 1)
    out = out * (1 - sp[..., None] * 0.8) + hexc('#5a1a05') * sp[..., None] * 0.55
    return np.clip(out, 0, 1).astype(np.float32)
