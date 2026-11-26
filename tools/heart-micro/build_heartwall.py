import os
import sys
import math
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from lib import tube, catmull, sphere
import meta_heartwall as MT

L = Level('heartwall', 'Heart wall', 'Heart wall, about 1 cm thick', 'heart', MT.GROUPS, MT.META, target=2.4)

W, D = 1.15, 0.85
CUT = {'myo': 0.30, 'epi': 0.60, 'cav': 0.92, 'par': 0.98, 'fib': 1.04}


def rect(c):
    return (-W, W - c, -D + c, D)


def hexrand(i, j, s):
    h = (i * 73856093) ^ (j * 19349663) ^ (s * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0


def endo():
    m = rbox((-W, -D, 0.0), (W, D, 0.05), 0.012, 0.02)

    def cell(p):
        row = math.floor(p[1] / 0.075)
        cx = math.floor((p[0] + (row % 2) * 0.0375) / 0.075)
        return row, cx

    def f(p):
        if p[2] < 0.03:
            return (0, 0, 0)
        row, cx = cell(p)
        ccx = (cx + 0.5) * 0.075 - (row % 2) * 0.0375
        ccy = (row + 0.5) * 0.075
        r2 = ((p[0] - ccx) ** 2 + (p[1] - ccy) ** 2) / (0.04 ** 2)
        return (0, 0, 0.006 * max(0.0, 1 - r2))

    m = disp(m, f)

    def col(p):
        row, cx = cell(p)
        t = hexrand(row, cx, 3)
        return mix('#27c9b0', '#7cf5dd', t)
    return merge([(m, col)])


def purkinje():
    rnd = random.Random(7)
    items = []
    zc = 0.078
    lim_x, lim_y = W - 0.05, D - 0.05

    def clampp(p):
        return (max(-lim_x, min(lim_x, p[0])), max(-lim_y, min(lim_y, p[1])), zc)

    def branch(p0, ang, length, rad, depth):
        pts = [p0]
        a = ang
        n = max(3, int(length / 0.12))
        for _ in range(n):
            a += rnd.uniform(-0.35, 0.35)
            q = pts[-1]
            pts.append(clampp((q[0] + math.cos(a) * 0.12, q[1] + math.sin(a) * 0.12, zc)))
        sm = catmull(pts, 4)
        items.append((tube(sm, [rad] * len(sm), 8), '#ffe45e'))
        items.append((sphere(p0, rad * 1.25, 2), '#ffe45e'))
        if depth > 0:
            for k in (1, 2):
                idx = rnd.randint(1, len(pts) - 2)
                sgn = 1 if rnd.random() < 0.5 else -1
                branch(pts[idx], a + sgn * rnd.uniform(0.6, 1.1), length * 0.65, rad * 0.8, depth - 1)
        return pts

    for xi in (-0.8, -0.3, 0.25, 0.75):
        pts = [(xi, D - 0.05, zc)]
        x = xi
        y = D - 0.05
        while y > -D + 0.1:
            y -= 0.2
            x += rnd.uniform(-0.07, 0.07)
            pts.append((x, y, zc))
        sm = catmull(pts, 4)
        items.append((tube(sm, [0.032] * len(sm), 8), '#fff06a'))
        for p in pts[1:-1]:
            if rnd.random() < 0.85:
                branch(p, rnd.choice((-1, 1)) * math.pi / 2 + rnd.uniform(-0.4, 0.4), 0.5, 0.024, 2)
    return merge(items)


TOP_ANG = math.radians(10)
ANGS = [math.radians(a) for a in (-62, -42, -22, -6, 10)]
SUB = 0.12
BUN_R = 0.058
SP = 0.125
Z0 = 0.10
TARGET = (-0.15, -0.40)


def cell_geom():
    d = Vector((math.cos(TOP_ANG), math.sin(TOP_ANG), 0))
    n = Vector((-d.y, d.x, 0))
    s = round((TARGET[0] * n.x + TARGET[1] * n.y) / SP) * SP
    tc = TARGET[0] * d.x + TARGET[1] * d.y
    return d, n, s, tc - 0.45, tc + 0.38


def myocardium():
    items = []
    rr = random.Random(11)
    r0 = rect(CUT['myo'])
    cd, cn, cs, ta, tb = cell_geom()
    for j, th in enumerate(ANGS):
        d = Vector((math.cos(th), math.sin(th), 0))
        n = Vector((-d.y, d.x, 0))
        zc = Z0 + SUB * (j + 0.5)
        shade = 0.85 + 0.075 * j
        corners = [(r0[0], r0[2]), (r0[1], r0[2]), (r0[0], r0[3]), (r0[1], r0[3])]
        ss = [c[0] * n.x + c[1] * n.y for c in corners]
        k0 = int(math.floor(min(ss) / SP))
        k1 = int(math.ceil(max(ss) / SP))
        for k in range(k0, k1 + 1):
            s = k * SP + (0.0 if j % 2 == 0 else SP / 2)
            p0 = n * s
            rg = seg_range((p0.x, p0.y), (d.x, d.y), r0)
            if not rg:
                continue
            segs = [rg]
            if j == len(ANGS) - 1 and abs(s - cs) < 1e-6:
                segs = []
                if ta - 0.03 > rg[0] + 0.02:
                    segs.append((rg[0], ta - 0.03))
                if tb + 0.03 < rg[1] - 0.02:
                    segs.append((tb + 0.03, rg[1]))
            hue = rr.uniform(0, 1)
            for (t0, t1) in segs:
                ext = 0.05 + 0.06 / max(0.2, min(abs(d.x), abs(d.y)))
                a = t0 - ext
                b = t1 + ext
                nr = max(2, int((b - a) / 0.07))
                pts = []
                rad = []
                for i in range(nr + 1):
                    t = a + (b - a) * i / nr
                    q = p0 + d * t
                    pts.append((q.x, q.y, zc))
                    rad.append(BUN_R * (0.96 + 0.04 * math.sin(t * 17 + k)))
                m = tube(pts, rad, 8)
                m = M([(p[0], p[1], zc + (p[2] - zc) * 0.9) for p in m.v], m.f)
                m = slide_clip(m, d, r0)

                def col(p, d=d, hue=hue, shade=shade):
                    band = 0.93 + 0.07 * math.sin((p[0] * d.x + p[1] * d.y) * 55)
                    base = mix('#c81f45', '#ff4a5e', hue)
                    return tuple(c * shade * band for c in base)
                items.append((m, col))
    return merge(items)


def cardiac_cell():
    d, n, s, ta, tb = cell_geom()
    zc = Z0 + SUB * 4.5 + 0.012
    p0 = n * s
    items = []
    N = 40
    pts = []
    rad = []
    for i in range(N + 1):
        t = ta + (tb - ta) * i / N
        q = p0 + d * t
        pts.append((q.x, q.y, zc))
        e = min(i, N - i) / 6.0
        rad.append(0.064 * (0.45 + 0.55 * smoothstep(e)))

    def col(p):
        u = (p[0] * d.x + p[1] * d.y)
        k = 0.5 + 0.5 * math.sin(u * 90)
        return mix('#e0149a', '#ff5cc4', k * 0.8)
    items.append((tube(pts, rad, 12), col))
    base = Vector(pts[N - 5])
    for sg in (-1, 1):
        ang = math.radians(10 + sg * 24)
        dd = Vector((math.cos(ang), math.sin(ang), 0))
        ap = [base + dd * (0.04 * i) + Vector((0, 0, 0)) for i in range(7)]
        ar = [0.052 * (1 - 0.35 * (i / 6.0)) * (0.55 if i == 6 else 1.0) for i in range(7)]
        items.append((tube([(q.x, q.y, zc) for q in ap], ar, 10), col))
    return merge(items)


def epicardium():
    r = rect(CUT['epi'])
    return rbox((r[0], r[2], 0.70), (r[1], r[3], 0.75), 0.01, 0.05)


def fat():
    r = rect(CUT['epi'])
    m = rbox((r[0], r[2], 0.75), (r[1], r[3], 0.88), 0.03, 0.03)

    def f(p):
        if p[2] < 0.82:
            return (0, 0, 0)
        v = noise.noise(Vector((p[0] * 7, p[1] * 7, 1.3))) * 0.5 + noise.noise(Vector((p[0] * 17, p[1] * 17, 4.1))) * 0.5
        return (0, 0, 0.03 * max(0.0, v + 0.35))
    m = disp(m, f)

    def col(p):
        k = noise.noise(Vector((p[0] * 9, p[1] * 9, p[2] * 9)))
        return mix('#ff9f43', '#ffd27a', 0.5 + 0.5 * k)
    return merge([(m, col)])


def vessel(y, rad, color, phase):
    r = rect(CUT['epi'])
    pts = []
    n = 14
    for i in range(n + 1):
        x = r[0] + (r[1] - r[0]) * i / n
        pts.append((x, y + 0.012 * math.sin(i * 0.9 + phase), 0.855 + 0.008 * math.cos(i * 0.7 + phase)))
    sm = catmull(pts, 3)
    sm[0] = (r[0],) + tuple(sm[0][1:])
    sm[-1] = (r[1],) + tuple(sm[-1][1:])
    return tube(sm, [rad] * len(sm), 14)


def cavity():
    r = rect(CUT['cav'])
    return rbox((r[0], r[2], 0.88), (r[1], r[3], 0.98), 0.02, 0.05)


def parietal():
    r = rect(CUT['par'])
    return rbox((r[0], r[2], 0.98), (r[1], r[3], 1.03), 0.012, 0.05)


def fibrous():
    r = rect(CUT['fib'])
    m = rbox((r[0], r[2], 1.03), (r[1], r[3], 1.17), 0.025, 0.02)

    def f(p):
        if p[2] < 1.12:
            return (0, 0, 0)
        return (0, 0, 0.007 * math.sin((p[0] + 0.55 * p[1]) * 38))

    m = disp(m, f)

    def col(p):
        k = 0.5 + 0.5 * math.sin((p[0] + 0.55 * p[1]) * 38 + noise.noise(Vector((p[0] * 5, p[1] * 5, 0))) * 3)
        return mix('#e9c98a', '#fff0c4', k)
    return merge([(m, col)])


def lift(k, dz, dx=0.0):
    return (dx + 0.04 * k, -0.07 * k, dz)


L.add('endocardium', 'Endocardium', 'endocardium', endo(), 0, rough=0.3, coat=0.5, ex=lift(0, 0.0))
L.add('purkinje-fibres', 'Purkinje fibres', 'endocardium', purkinje(), 1, rough=0.3, coat=0.4, emit=0.15, ex=lift(1, 0.2))
L.add('myocardium', 'Myocardium', 'myocardium', myocardium(), 2, rough=0.42, coat=0.3, ex=lift(2, 0.42))
L.add('cardiac-muscle-cell', 'Cardiac muscle cell', 'myocardium', cardiac_cell(), 2, parent='myocardium', rough=0.3, coat=0.5, emit=0.18, ex=(0.25, -0.5, 0.78), drill='myocyte')
L.add('epicardium', 'Epicardium', 'epicardium', epicardium(), 3, color='#ff8fb8', alpha=0.5, rough=0.2, coat=0.6, ex=lift(3, 0.66))
L.add('epicardial-fat', 'Epicardial fat', 'epicardium', fat(), 3, parent='epicardium', rough=0.5, coat=0.2, ex=lift(3, 0.8))
L.add('coronary-artery', 'Coronary artery', 'epicardium', vessel(-0.15, 0.058, '#ff3b30', 0), 3, parent='epicardium', color='#ff3b30', rough=0.28, coat=0.6, emit=0.1, ex=lift(3, 0.98, 0.0))
L.add('coronary-vein', 'Coronary vein', 'epicardium', vessel(-0.01, 0.062, '#6b6bff', 2), 3, parent='epicardium', color='#6e6bff', rough=0.28, coat=0.6, emit=0.1, ex=lift(3, 0.98, 0.0))
L.add('pericardial-cavity', 'Pericardial cavity', 'pericardium', cavity(), 4, color='#4fd8ff', alpha=0.3, rough=0.05, coat=1.0, ex=lift(4, 1.2))
L.add('parietal-serous-pericardium', 'Parietal serous pericardium', 'pericardium', parietal(), 5, color='#a9b8ff', alpha=0.6, rough=0.2, coat=0.6, ex=lift(5, 1.5))
L.add('fibrous-pericardium', 'Fibrous pericardium', 'pericardium', fibrous(), 6, rough=0.55, coat=0.15, ex=lift(6, 1.85))
L.finish()
