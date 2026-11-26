import os
import sys
import math
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from lib import tube, catmull, sphere, lathe
import meta_sarcomere as MT

L = Level('sarcomere', 'Sarcomere', 'Sarcomere, about 2 µm long', 'myocyte', MT.GROUPS, MT.META, target=2.4)
rnd = random.Random(3)

D = 0.30
ZX = 1.0
TH = 0.6
BARE = 0.08
THIN_END = 0.2
THICK = [(0.0, 0.0)] + [(D * math.cos(math.radians(60 * k)), D * math.sin(math.radians(60 * k))) for k in range(6)]


def thin_positions():
    a1 = (D, 0.0)
    a2 = (D / 2, D * math.sqrt(3) / 2)
    out = []
    for i in range(-4, 5):
        for j in range(-4, 5):
            n0 = (i * a1[0] + j * a2[0], i * a1[1] + j * a2[1])
            for tri in (((0, 0), a1, a2), ((a1[0], a1[1]), (a1[0] + a2[0], a1[1] + a2[1]), a2)):
                cx = n0[0] + sum(t[0] for t in tri) / 3
                cy = n0[1] + sum(t[1] for t in tri) / 3
                if math.hypot(cx, cy) <= 1.2 * D and not any(abs(cx - o[0]) < 1e-6 and abs(cy - o[1]) < 1e-6 for o in out):
                    out.append((cx, cy))
    return out


THIN = thin_positions()


def disc_mesh(r, x0, x1, rim=0.03):
    prof = [(0.0, x0), (r - rim, x0), (r - rim * 0.3, x0 + rim * 0.3), (r, (x0 + x1) / 2), (r - rim * 0.3, x1 - rim * 0.3), (r - rim, x1), (0.0, x1)]
    m = lathe(prof, 48)
    return m.xf((0, 0, 0), (0, math.pi / 2, 0))


def zdisc(sg):
    m = disc_mesh(0.62, sg * ZX - 0.03, sg * ZX + 0.03)

    def col(p):
        r = math.hypot(p[1], p[2])
        k = 0.5 + 0.5 * math.cos(r * 38)
        return mix('#ff3f99', '#ff8cc6', k * 0.5)
    return merge([(m, col)])


def helix_pts(yc, zc, x0, x1, rho, pitch, ph, step=0.0075):
    n = int(abs(x1 - x0) / step)
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        a = ph + 2 * math.pi * (x - x0) / pitch * (1 if x1 > x0 else -1) * (1 if x1 > x0 else 1)
        pts.append((x, yc + rho * math.cos(a), zc + rho * math.sin(a)))
    return pts


def actin():
    items = []
    for (y, z) in THIN:
        ph = rnd.uniform(0, 6.28)
        for sg in (-1, 1):
            x0 = sg * (ZX - 0.03)
            x1 = sg * THIN_END
            for off in (0, math.pi):
                pts = helix_pts(y, z, x0, x1, 0.0135, 0.12 * sg, ph + off)
                rad = []
                for i, p in enumerate(pts):
                    rad.append(0.0085 * (1 + 0.2 * math.cos(2 * math.pi * abs(p[0] - x0) / 0.03)))
                col = (lambda p, o=off: mix('#2f86ff', '#6fc0ff', 0.5 + 0.5 * math.cos(abs(p[0]) * 210 + o)))
                items.append((tube(pts, rad, 6), col))
    return merge(items)


def tropomyosin():
    items = []
    rr = random.Random(3)
    for (y, z) in THIN:
        ph = rr.uniform(0, 6.28)
        for sg in (-1, 1):
            x0 = sg * (ZX - 0.06)
            x1 = sg * (THIN_END + 0.01)
            for off in (math.pi / 2, 3 * math.pi / 2):
                pts = helix_pts(y, z, x0, x1, 0.0215, 0.12 * sg, ph + off, 0.012)
                items.append((tube(pts, 0.0058, 5), '#3dffc0'))
    return merge(items)


def troponin():
    items = []
    rr = random.Random(3)
    for (y, z) in THIN:
        ph = rr.uniform(0, 6.28)
        for sg in (-1, 1):
            x0 = sg * (ZX - 0.06)
            k = 0
            while True:
                x = x0 - sg * (0.04 + 0.077 * k)
                if abs(x) < THIN_END + 0.03:
                    break
                a = ph + math.pi / 2 + 2 * math.pi * (x - x0) / (0.12 * sg)
                a = ph + math.pi / 2 + 2 * math.pi * (x - x0) / (0.12 * sg) * 1.0
                p = (x, y + 0.03 * math.cos(a), z + 0.03 * math.sin(a))
                items.append((sphere((0, 0, 0), 1, 3).xf(p, (0, 0, 0), (0.019, 0.015, 0.015)), '#b36bff'))
                k += 1
    return merge(items)


def thick_filaments():
    items = []
    for (y, z) in THICK:
        n = 30
        pts = []
        rad = []
        for i in range(n + 1):
            x = -TH + 2 * TH * i / n
            pts.append((x, y, z))
            e = min(i, n - i) / 3.0
            r = 0.034 * (0.6 + 0.4 * smoothstep(e))
            if abs(x) < BARE:
                r *= 0.88
            rad.append(r)
        items.append((tube(pts, rad, 10), lambda p: mix('#ff4a3a', '#ff8a6a', 0.5 + 0.5 * math.cos(p[0] * 60))))
    return merge(items)


def myosin_heads():
    items = []
    for (y, z) in THICK:
        for sg in (-1, 1):
            for k in range(12):
                x = sg * (BARE + 0.02 + 0.043 * k)
                for h in range(2):
                    phi = k * 2 * math.pi / 3 + h * math.pi + (0.5 if sg < 0 else 0)
                    rh = (math.cos(phi), math.sin(phi))
                    b = (x, y + 0.033 * rh[0], z + 0.033 * rh[1])
                    m1 = (x + sg * 0.022, y + 0.056 * rh[0], z + 0.056 * rh[1])
                    m2 = (x + sg * 0.05, y + 0.085 * rh[0], z + 0.085 * rh[1])
                    items.append((tube([b, m1, m2], [0.0075, 0.0065, 0.006], 5, cap=False), '#ffb13c'))
                    items.append((sphere((0, 0, 0), 1, 2).xf((m2[0] + sg * 0.012, m2[1] + 0.012 * rh[0], m2[2] + 0.012 * rh[1]), (0, 0, 0), (0.021, 0.016, 0.016)), '#ffd24a'))
    return merge(items)


def titin():
    items = []
    for (y, z) in THICK:
        for sg in (-1, 1):
            for a in range(3):
                al = math.radians(30 + 120 * a + (60 if sg < 0 else 0))
                pts = []
                turns = 6
                n_c = 60
                x_start = sg * (ZX - 0.03)
                x_end = sg * (TH + 0.0)
                ay = y + 0.075 * math.cos(al)
                az = z + 0.075 * math.sin(al)
                ty = y + 0.046 * math.cos(al)
                tz = z + 0.046 * math.sin(al)
                for i in range(n_c + 1):
                    t = i / n_c
                    x = x_start + (x_end - x_start) * t
                    cy = ay + (ty - ay) * t
                    cz = az + (tz - az) * t
                    ph = 2 * math.pi * turns * t
                    pts.append((x, cy + 0.014 * math.cos(ph), cz + 0.014 * math.sin(ph)))
                for i in range(1, 12):
                    t = i / 11
                    x = x_end + (sg * BARE * 0.2 - x_end) * t
                    pts.append((x, ty, tz))
                items.append((tube(pts, 0.0048, 5), '#a8ff3a'))
    return merge(items)


def mline():
    items = []
    ring = THICK[1:]
    for i, (y, z) in enumerate(ring):
        items.append((tube([(0, 0, 0), (0, y, z)], 0.011, 6), '#d9f6ff'))
        y2, z2 = ring[(i + 1) % 6]
        items.append((tube([(0, y, z), (0, y2, z2)], 0.011, 6), '#d9f6ff'))
    return merge(items)


def cyl(r, x0, x1):
    prof = [(0.0, x0), (r, x0), (r, x1), (0.0, x1)]
    return lathe(prof, 48).xf((0, 0, 0), (0, math.pi / 2, 0))


def iband():
    a = cyl(0.55, TH, ZX - 0.04)
    b = cyl(0.55, -ZX + 0.04, -TH)
    return merge([(a, '#4aa8ff'), (b, '#4aa8ff')])


L.add('z-disc-left', 'Z-disc (left)', 'zdisc', zdisc(-1), 3, rough=0.35, coat=0.4, emit=0.1, ex=(-0.4, 0, 0))
L.add('z-disc-right', 'Z-disc (right)', 'zdisc', zdisc(1), 3, rough=0.35, coat=0.4, emit=0.1, ex=(0.4, 0, 0))
L.add('thick-filaments', 'Thick filaments (myosin tails)', 'thick', thick_filaments(), 0, rough=0.3, coat=0.5, ex=(0, 0, 0))
L.add('myosin-heads', 'Myosin heads', 'thick', myosin_heads(), 1, parent='thick-filaments', rough=0.3, coat=0.5, emit=0.1, ex=(0, 0, 0.8))
L.add('m-line', 'M-line', 'thick', mline(), 0, rough=0.3, coat=0.5, emit=0.25, ex=(0, 0, 0))
L.add('actin', 'Actin (thin filaments)', 'thin', actin(), 1, rough=0.3, coat=0.5, ex=(0, 1.0, 0.5))
L.add('tropomyosin', 'Tropomyosin', 'thin', tropomyosin(), 2, parent='actin', rough=0.3, coat=0.5, emit=0.15, ex=(0, 1.0, 1.15))
L.add('troponin', 'Troponin', 'thin', troponin(), 2, parent='actin', rough=0.3, coat=0.5, emit=0.15, ex=(0, 1.0, 1.8))
L.add('titin', 'Titin', 'titin', titin(), 1, rough=0.3, coat=0.5, emit=0.15, ex=(0, -1.0, 0.3))
L.add('a-band', 'A band', 'bands', cyl(0.52, -TH, TH), 4, color='#ff9a3c', alpha=0.12, rough=0.1, coat=0.8, ex=(0, 0, 0))
L.add('i-band', 'I band', 'bands', iband(), 4, alpha=0.12, rough=0.1, coat=0.8, ex=(0, 0, 0))
L.add('h-zone', 'H zone', 'bands', cyl(0.46, -THIN_END, THIN_END), 4, color='#ffee55', alpha=0.2, rough=0.1, coat=0.8, ex=(0, 0, 0))
L.finish()
