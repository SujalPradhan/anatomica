import math
from lib import *
import reg

L = 37.6
A = 1.98
B = 2.05
ZC0 = 3.4
E = 2.25
NOSE = 5.8
TAIL0 = 26.0
FLOOR = 2.88
NB = 56


def fk(s):
    if s <= 0:
        return 0.0
    if s < NOSE:
        t = s / NOSE
        return (1 - (1 - t) ** 2.6) ** 0.75
    if s <= TAIL0:
        return 1.0
    u = min((s - TAIL0) / (L - TAIL0), 1.0)
    return 0.1 + 0.9 * (1 - u ** 1.9) ** 0.85


def fz(s):
    if s < NOSE:
        t = max(s, 0) / NOSE
        return ZC0 - 0.62 * (1 - t) ** 1.7
    if s > TAIL0:
        u = (s - TAIL0) / (L - TAIL0)
        return ZC0 + 1.15 * u ** 1.8
    return ZC0


def fus_pt(s, th, sc=1.0):
    c, sn = superpt(math.cos(th), math.sin(th), E)
    k = fk(s) * sc
    return (X(s), A * k * c, fz(s) + B * k * sn)


def ring(s, th0, th1, n, sc=1.0, closed=False):
    pts = []
    cnt = n if closed else n + 1
    for i in range(cnt):
        th = th0 + (th1 - th0) * i / n
        pts.append(fus_pt(s, th, sc))
    return pts


def step_at(s):
    if s < 0.4:
        return 0.06
    if s < 1.5:
        return 0.15
    if s < NOSE + 0.2 or s > TAIL0 - 0.5:
        return 0.3
    return 1.4


def stations(s0, s1):
    out = [s0]
    s = s0
    while s < s1 - 1e-6:
        s = min(s + step_at(s), s1)
        out.append(s)
    return out


def axis_ref(c):
    return (c[0], 0.0, fz(XN - c[0]))


def skin_shell(s0, s1, th0, th1, sc, thick, full=False):
    rings = []
    for s in stations(s0, s1):
        if full:
            rings.append(ring(s, 0.0, 2 * math.pi, NB, sc, True))
        else:
            rings.append(ring(s, th0, th1, NB // 2, sc))
    m = loft(rings, closed_v=full)
    return solidify(m, thick, axis_ref)


def inlay(s_c, th_c, hs, hth_deg, exp=2.6, n=16, sc_in=0.994, sc_out=1.006, bump=0.002, scf=None, layers=5):
    hth = math.radians(hth_deg)

    def rim(f, sc, extra=0.0):
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n
            c, sn = superpt(math.cos(a), math.sin(a), exp)
            s = s_c + f * hs * c
            th = th_c + f * hth * sn
            fs = scf(s, th) if scf else 1.0
            pts.append(fus_pt(s, th, (sc + extra) * fs))
        return pts

    rings = [rim(1.0, sc_in), rim(1.0, sc_out)]
    for i in range(1, layers + 1):
        f = 1.0 - i / layers
        rings.append(rim(f, sc_out, bump * (1 - f * f)))
    return loft(rings, True, False, True, False)


def frame_ring(s, w, sc_out, sc_in):
    rings = []
    for (ss, sc) in ((s - w, sc_out), (s + w, sc_out), (s + w, sc_in), (s - w, sc_in)):
        rings.append(ring(ss, 0.0, 2 * math.pi, NB, sc, True))
    return loft(rings, True, True)


def stringer(th, s0, s1, sc_out=0.984, depth=0.05, width=0.016):
    rings = []
    for s in stations(s0, s1):
        pts = [fus_pt(s, th - width, sc_out), fus_pt(s, th + width, sc_out),
               fus_pt(s, th + width, sc_out - depth / (B * max(fk(s), 0.2))),
               fus_pt(s, th - width, sc_out - depth / (B * max(fk(s), 0.2)))]
        rings.append(pts)
    return loft(rings, True, False, True, True)


def fair_g(s):
    s0, s1 = 14.8, 24.8
    if s <= s0 or s >= s1:
        return 0.0
    return math.sin(math.pi * (s - s0) / (s1 - s0)) ** 0.8


def fair_scale(s, th):
    w = max(0.0, -math.sin(th)) ** 1.1
    return 1.0 + fair_g(s) * 0.15 * w


def dome(s_base, depth, sc, thick, forward):
    rings = []
    n = 8
    zc = fz(s_base)
    for i in range(n + 1):
        f = i / n
        ang = f * math.pi / 2
        base = ring(s_base, 0.0, 2 * math.pi, NB, sc, True)
        sh = depth * math.sin(ang) * (-1 if forward else 1)
        k = math.cos(ang)
        out = []
        for p in base:
            out.append((p[0] - sh, p[1] * k, zc + (p[2] - zc) * k))
        rings.append(out)
    m = loft(rings, True, False)
    return solidify(m, thick, lambda c: (X(s_base), 0.0, zc))


def build():
    G = 'structure'
    sec = [('nose', 'Nose', 0.0, 5.5), ('forward', 'Forward', 5.5, 14.5), ('centre', 'Centre', 14.5, 23.5),
           ('aft', 'Aft', 23.5, 30.0), ('tail-cone', 'Tail cone', 30.0, L)]
    for sid, nm, s0, s1 in sec:
        m = skin_shell(s0, s1, 0, 0, 0.985, 0.012, True)
        reg.add('fuselage-barrel-' + sid, nm + ' fuselage barrel', G, m, closed=True, recalc=False)

    for i, s in enumerate([8.0, 13.5, 19.5, 25.0]):
        reg.add('fuselage-frame-%d' % (i + 1), 'Fuselage frame %d' % (i + 1), G, frame_ring(s, 0.03, 0.984, 0.935), smooth_deg=60)

    strs = [('upper', 'Upper stringers', list(range(40, 141, 10))), ('lower', 'Lower stringers', list(range(220, 321, 10)))]
    for sid, nm, ths in strs:
        m = join([stringer(math.radians(t), 6.0, 31.0) for t in ths])
        reg.add('stringers-' + sid, nm, G, m, smooth_deg=60)

    beams = join([sbox(s - 0.025, s + 0.025, -1.82, 1.82, FLOOR - 0.17, FLOOR - 0.03) for s in [7.0 + 0.5 * i for i in range(44)]])
    reg.add('passenger-floor-beams', 'Passenger floor beams', G, beams, bevel=0.008)
    lbeams = join([sbox(s - 0.025, s + 0.025, -1.1, 1.1, 1.8, 1.9) for s in [7.6 + 0.6 * i for i in range(11)]] +
                  [sbox(s - 0.025, s + 0.025, -1.1, 1.1, 1.8, 1.9) for s in [22.6 + 0.6 * i for i in range(8)]])
    reg.add('cargo-floor-beams', 'Cargo floor beams', G, lbeams, bevel=0.008)
    reg.add('cabin-floor-panels', 'Cabin floor panels', G, sbox(6.8, 29.0, -1.84, 1.84, FLOOR - 0.03, FLOOR), bevel=0.004)
    tracks = join([sbox(7.0, 29.4, y - 0.025, y + 0.025, FLOOR, FLOOR + 0.03) for y in (-1.5, -0.55, 0.55, 1.5)])
    reg.add('seat-tracks', 'Seat tracks', G, tracks, bevel=0.004)
    reg.add('keel-beam', 'Keel beam', G, sbox(13.8, 22.8, -0.22, 0.22, 1.43, 1.82), bevel=0.04, bevel_seg=2)
    reg.add('forward-pressure-bulkhead', 'Forward pressure bulkhead', G, dome(2.0, 0.5, 0.955, 0.025, True), recalc=False)
    reg.add('aft-pressure-bulkhead', 'Aft pressure bulkhead', G, dome(30.9, 1.1, 0.975, 0.03, False), recalc=False)

    G = 'skin'
    reg.add('radome', 'Radome', G, skin_shell(0.0, 2.3, 0, 0, 1.0, 0.014, True), recalc=False)
    for sid, nm, s0, s1 in [('nose', 'Nose', 2.3, 5.5), ('forward', 'Forward', 5.5, 14.5), ('centre', 'Centre', 14.5, 23.5), ('aft', 'Aft', 23.5, 30.0), ('tail-cone', 'Tail cone', 30.0, L)]:
        reg.add('%s-fuselage-skin-upper' % sid, '%s fuselage skin, upper' % nm, G, skin_shell(s0, s1, 0, math.pi, 1.0, 0.012), recalc=False)
        reg.add('%s-fuselage-skin-lower' % sid, '%s fuselage skin, lower' % nm, G, skin_shell(s0, s1, math.pi, 2 * math.pi, 1.0, 0.012), recalc=False)

    def fairing():
        rings = []
        for s in stations(14.8, 24.8):
            rr = []
            for i in range(21):
                th = math.pi + math.pi * i / 20
                rr.append(fus_pt(s, th, 1.003 * fair_scale(s, th)))
            rings.append(rr)
        m = loft(rings, closed_v=False)
        return solidify(m, 0.012, axis_ref)

    reg.add('wing-to-body-fairing', 'Wing-to-body fairing', G, fairing(), recalc=False)

    wins = []
    for i in range(46):
        s = 6.9 + 0.508 * i
        if s > 29.2:
            break
        if abs(s - 6.7) < 0.8 or abs(s - 27.3) < 0.8 or abs(s - 19.0) < 1.0:
            continue
        wins.append(inlay(s, math.radians(25), 0.11, 4.4, 2.6, 12, 0.996, 1.004, 0.0015))
    wm = join(wins)
    reg.add_pair('cabin-windows', 'cabin windows', G, wm, mat='glass', smooth_deg=50)
