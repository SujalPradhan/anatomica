import math
from lib import *
import reg

TIP = 17.0
TE_PTS = [(0.0, 21.5), (5.6, 22.5), (17.0, 25.42)]
DIH = 0.052
PHI = math.atan(DIH)
CAMBER = 0.02


def le_s(y):
    return 15.3 + 0.51 * y


def te_s(y):
    for (y0, s0), (y1, s1) in zip(TE_PTS, TE_PTS[1:]):
        if y <= y1:
            return lerp(s0, s1, (y - y0) / (y1 - y0))
    return TE_PTS[-1][1]


def chord(y):
    return te_s(y) - le_s(y)


def tcr(y):
    return 0.14 - 0.04 * y / TIP


def zref(y):
    return 2.2 + DIH * y


def wframe(y):
    n = (0.0, -math.sin(PHI), math.cos(PHI))
    return Frame((X(le_s(y)), y, zref(y)), (-1.0, 0.0, 0.0), n, chord(y), tcr(y), CAMBER)


def ys(y0, y1, n):
    v = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    if y0 < 5.6 < y1:
        v.append(5.6)
    return sorted(set(round(a, 6) for a in v))


def patch(y0, y1, c0, c1, ny=6, nc=8, infl=0.0):
    rings = [contour(wframe(y), c0, c1, nc, infl) for y in ys(y0, y1, ny)]
    return loft(rings, True, False, True, True)


def spoiler(y0, y1, c0, c1, ny=5, nc=6, infl=0.012, depth=0.07):
    rings = []
    for y in ys(y0, y1, ny):
        fr = wframe(y)
        up = surface_line(fr, c0, c1, nc, True, infl)
        lo = [vsub(p, vmul(fr.n, depth)) for p in up]
        rings.append(up + list(reversed(lo)))
    return loft(rings, True, False, True, True)


def skin(upper):
    rings = [surface_line(wframe(y), 0.0, 1.0, 26, upper) for y in ys(1.4, TIP, 30)]
    m = loft(rings, closed_v=False)
    if upper:
        return solidify(m, 0.012, lambda c: (c[0], c[1], c[2] - 1.0))
    return solidify(m, 0.012, lambda c: (c[0], c[1], c[2] + 1.0))


def ispar(xc, y0, y1, n=12, fw=0.07, web=0.01, ft=0.018, shrink=0.96):
    rings = []
    for y in ys(y0, y1, n):
        fr = wframe(y)
        vt = naca_c(xc, fr.m) + naca_t(xc, fr.tc) * shrink
        vb = naca_c(xc, fr.m) - naca_t(xc, fr.tc) * shrink
        u = lambda du, v: fr.pt(xc + du / fr.chord, v)
        d = fw
        w = web
        t = ft / fr.chord
        rings.append([u(-d, vt), u(d, vt), u(d, vt - t), u(w, vt - t), u(w, vb + t), u(d, vb + t),
                      u(d, vb), u(-d, vb), u(-d, vb + t), u(-w, vb + t), u(-w, vt - t), u(-d, vt - t)])
    return loft(rings, True, False, True, True)


def rib(y, c0=0.17, c1=0.57):
    fr = wframe(y)
    out = contour(fr, c0, c1, 8, 0.0, 0.95)
    cx = [sum(p[i] for p in out) / len(out) for i in range(3)]
    inn = [vadd(tuple(cx), vmul(vsub(p, tuple(cx)), 0.62)) for p in out]
    dy = (0.0, 0.009, 0.0)
    prof = [[vsub(p, dy) for p in out], [vadd(p, dy) for p in out], [vadd(p, dy) for p in inn], [vsub(p, dy) for p in inn]]
    return loft(prof, True, True)


def tank(y0, y1, c0=0.19, c1=0.55):
    rings = [contour(wframe(y), c0, c1, 8, 0.0, 0.86) for y in ys(y0, y1, 8)]
    return loft(rings, True, False, True, True)


def hollow_box(s0, s1, y0, y1, z0, z1, t=0.03):
    return join([sbox(s0, s1, y0, y1, z1 - t, z1), sbox(s0, s1, y0, y1, z0, z0 + t),
                 sbox(s0, s0 + t, y0, y1, z0 + t, z1 - t), sbox(s1 - t, s1, y0, y1, z0 + t, z1 - t)])


def wlpath(t):
    a0 = math.radians(1)
    a1 = math.radians(88)
    a = a0 + (a1 - a0) * t
    ry, rz = 0.7, 2.4
    y = TIP + ry * (math.sin(a) - math.sin(a0)) / (1 - math.sin(a0))
    z = zref(TIP) + rz * (math.cos(a0) - math.cos(a)) / math.cos(a0)
    return y, z


def wlframe(t):
    y, z = wlpath(t)
    e = 1e-3
    y2, z2 = wlpath(min(t + e, 1.0))
    y1, z1 = wlpath(max(t - e, 0.0))
    ph = math.atan2(z2 - z1, y2 - y1)
    n = (0.0, -math.sin(ph), math.cos(ph))
    s = le_s(TIP) + 2.1 * t ** 1.6
    return Frame((X(s), y, z), (-1.0, 0.0, 0.0), n, lerp(1.45, 0.72, t), lerp(0.10, 0.08, t), 0.012)


def winglet():
    rings = [contour(wlframe(i / 16), 0.0, 1.0, 14) for i in range(17)]
    return loft(rings, True, False, True, True)


FIN_Z0 = 4.6
FIN_Z1 = 11.5


def fin_frame(z):
    f = (z - 4.7) / 6.8
    le = 29.0 + 0.7 * (z - 4.7)
    te = lerp(35.4, 35.76, f)
    return Frame((X(le), 0.0, z), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), te - le, lerp(0.10, 0.085, f), 0.0)


def fin_patch(z0, z1, c0, c1, infl=0.0, n=8):
    rings = [contour(fin_frame(z0 + (z1 - z0) * i / n), c0, c1, 10, infl) for i in range(n + 1)]
    return loft(rings, True, False, True, True)


def hs_frame(y):
    f = (y - 0.5) / 5.7
    le = lerp(31.9, 35.1, f)
    ch = lerp(3.6, 1.25, f)
    ph = math.atan(0.04)
    return Frame((X(le), y, 4.0 + 0.04 * y), (-1.0, 0.0, 0.0), (0.0, -math.sin(ph), math.cos(ph)), ch, lerp(0.095, 0.08, f), 0.0)


def hs_patch(y0, y1, c0, c1, infl=0.0, n=6):
    rings = [contour(hs_frame(y0 + (y1 - y0) * i / n), c0, c1, 10, infl) for i in range(n + 1)]
    return loft(rings, True, False, True, True)


def build():
    G = 'structure'
    P = '{s}-wing-box'
    reg.add_group_part('left-wing-box', 'Left wing box', G, None, 0, [])
    reg.add_group_part('right-wing-box', 'Right wing box', G, None, 0, [])
    reg.add_pair('front-spar', 'front spar', G, ispar(0.17, 1.9, 16.5), parent=P, bevel=0.0, smooth_deg=60)
    reg.add_pair('rear-spar', 'rear spar', G, ispar(0.57, 1.9, 16.5), parent=P, smooth_deg=60)
    ribs = join([rib(y) for y in [1.9 + 1.1 * i for i in range(14)] + [16.4]])
    reg.add_pair('wing-ribs', 'wing ribs', G, ribs, parent=P, smooth_deg=60)
    reg.add('centre-wing-box', 'Centre wing box', G, hollow_box(16.3, 18.9, -1.9, 1.9, 1.78, 2.66), bevel=0.012, smooth_deg=50)

    G = 'skin'
    reg.add_pair('wing-skin-upper', 'wing skin, upper', G, skin(True), closed=True, recalc=False)
    reg.add_pair('wing-skin-lower', 'wing skin, lower', G, skin(False), closed=True, recalc=False)

    G = 'wings'
    slats = [(2.3, 5.2), (6.2, 16.6)]
    for i, (a, b) in enumerate(slats):
        reg.add_pair('slat-%d' % (i + 1), 'leading-edge slat %d' % (i + 1), G, patch(a, b, 0.0, 0.14, 5, 6, 0.012))
    reg.add_pair('inboard-flap', 'inboard flap', G, patch(2.0, 6.3, 0.74, 1.0, 5, 6, 0.012))
    reg.add_pair('outboard-flap', 'outboard flap', G, patch(6.5, 12.0, 0.74, 1.0, 6, 6, 0.012))
    reg.add_pair('aileron', 'aileron', G, patch(12.2, 16.5, 0.76, 1.0, 5, 6, 0.012))
    sp = [(3.4, 7.0), (7.2, 11.0), (11.2, 15.7)]
    for i, (a, b) in enumerate(sp):
        reg.add_pair('spoiler-%d' % (i + 1), 'spoiler %d' % (i + 1), G, spoiler(a, b, 0.57, 0.74))
    reg.add_pair('winglet', 'winglet', G, winglet())

    G = 'empennage'
    reg.add('vertical-stabiliser', 'Vertical stabiliser', G, fin_patch(FIN_Z0, FIN_Z1, 0.0, 0.68, 0.0))
    reg.add('rudder', 'Rudder', G, fin_patch(5.6, 11.4, 0.70, 1.0, 0.01))
    reg.add_pair('horizontal-stabiliser', 'horizontal stabiliser', G, hs_patch(0.5, 6.2, 0.0, 0.70, 0.0))
    reg.add_pair('elevator', 'elevator', G, hs_patch(1.8, 5.95, 0.72, 1.0, 0.008))

    G = 'systems'
    reg.add_pair('wing-fuel-tank', 'wing fuel tank', G, tank(2.0, 12.8))
    reg.add('centre-fuel-tank', 'Centre fuel tank', G, sbox(16.45, 18.75, -1.3, 1.3, 1.88, 2.5), bevel=0.1, bevel_seg=2, smooth_deg=50)
