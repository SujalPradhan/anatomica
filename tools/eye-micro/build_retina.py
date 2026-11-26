import os
import sys
import math
import random
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit
import lib
from lib import M, Blob, tube, catmull, lathe, grid, sphere
from geo import revolve, noisy, mix, rbox, prof
import meta_retina as meta

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT_GLB = os.environ.get('RETINA_RAW', os.path.join(HERE, 'build', 'retina_raw.glb'))
OUT_MAN = os.environ.get('RETINA_MANIFEST', os.path.join(ROOT, 'app', 'public', 'models', 'retina.manifest.json'))

kit.reset()
rng = random.Random(7)
HX, HY = 1.2, 0.8
STEP = 0.19
FRONT = 0.62

TH = [0.14, 0.03, 0.08, 0.32, 0.03, 0.16, 0.07, 0.16, 0.18, 0.08, 0.07, 0.03]
ALPHA = [0.16, 0.4, 1.0, 0.1, 0.2, 0.11, 0.12, 0.11, 0.11, 0.13, 0.14, 0.2]
KEYS = [l[0] for l in meta.LAYERS]
COL = [l[2] for l in meta.LAYERS]
NAME = [l[3] for l in meta.LAYERS]
ZB = [0.0]
for t in TH:
    ZB.append(ZB[-1] + t)
Z = {k: (ZB[i], ZB[i + 1]) for i, k in enumerate(KEYS)}
ZM = {k: (Z[k][0] + Z[k][1]) / 2 for k in KEYS}
LI = {k: i for i, k in enumerate(KEYS)}
Z0 = Z['photoreceptor-layer'][0]
ONL0, ONL1 = Z['outer-nuclear-layer']
OPLM = ZM['outer-plexiform-layer']


def lex(layer, front=0.0, dx=0.0, dz=0.0):
    return (dx, -front, layer * STEP + dz)


for i, k in enumerate(KEYS):
    if k == 'rpe':
        continue
    lo, hi = ZB[i], ZB[i + 1]
    kit.part(k, NAME[i], k, i, [(rbox((-HX, -HY, lo), (HX, HY, hi), 10, 18), COL[i])], alpha=ALPHA[i], rough=0.6, coat=0.0, ex=lex(i))

hexes = []
HR = 0.068
dxs = HR * math.sqrt(3)
rpe_ctrl = [(HR * 0.8, 0.0), (HR * 0.97, 0.012), (HR * 0.97, TH[2] - 0.012), (HR * 0.82, TH[2])]
proto = lathe([(max(1e-4, r), z) for r, z in rpe_ctrl], 6, True)
row = 0
y = -HY + HR
while y < HY - HR * 0.4:
    x = -HX + HR + (dxs / 2 if row % 2 else 0)
    while x < HX - HR * 0.6:
        m = proto.xf((x, y, Z['rpe'][0]), (0, 0, math.radians(30)))
        hexes.append((m, mix('#c9742c', '#f0a85a', rng.random())))
        x += dxs
    y += HR * 1.5
    row += 1
kit.part('rpe', NAME[2], 'rpe', 2, hexes, alpha=1.0, rough=0.4, coat=0.3, ex=lex(2))
print('hex', len(hexes))

cap = []
zc = [Z['choroid'][0] + 0.045, Z['choroid'][0] + 0.095]
for k in range(5):
    xs = -0.95 + k * 0.48
    pts = [(xs + 0.07 * math.sin(j * 1.3 + k), -HY + 0.03 + j * 0.32, zc[k % 2] + 0.012 * math.sin(j + k)) for j in range(6)]
    cap.append((tube(catmull(pts, 4), 0.024, 8), '#ff3b52'))
for k in range(3):
    ys = -0.5 + k * 0.5
    pts = [(-HX + 0.03 + j * 0.4, ys + 0.06 * math.sin(j * 1.1 + k), zc[(k + 1) % 2] + 0.01 * math.sin(j)) for j in range(7)]
    cap.append((tube(catmull(pts, 4), 0.031 if k == 1 else 0.022, 8), '#ff7a8c'))
kit.part('choroid-capillaries', 'Choroid capillaries', 'choroid', 0, cap, parent='choroid', rough=0.3, coat=0.4, ex=lex(0, 0, 0, 0.0))

CELLP = {'rod': (0.0, -0.42), 'cone-s': (-0.62, -0.3), 'cone-l': (-0.4, -0.18), 'cone-m': (0.5, -0.3)}


def far(x, y, d):
    return all((x - cx) ** 2 + (y - cy) ** 2 > d * d for cx, cy in CELLP.values())


bg = []
yy = -HY + 0.1
r_ = 0
while yy < HY - 0.05:
    xx = -HX + 0.1 + (0.1 if r_ % 2 else 0)
    while xx < HX - 0.08:
        px, py = xx + rng.uniform(-0.03, 0.03), yy + rng.uniform(-0.03, 0.03)
        if far(px, py, 0.1) and not (py < -0.1 and abs(px) < 0.95):
            bg.append((px, py))
        xx += 0.2
    yy += 0.17
    r_ += 1
rng.shuffle(bg)
n_cone = 14
bg_cones, bg_rods = bg[:n_cone], bg[n_cone:]
print('bg rods', len(bg_rods), 'cones', len(bg_cones))


def rod_seg(x, y, s=1.0, c1='#d9bfff', c2='#f0e4ff', seg=8):
    ctrl = [(0.012 * s, Z0 + 0.005), (0.03 * s, Z0 + 0.02), (0.03 * s, Z0 + 0.13), (0.02 * s, Z0 + 0.15), (0.012 * s, Z0 + 0.17)]
    a = revolve(ctrl, seg, 3).xf((x, y, 0))
    ctrl2 = [(0.012 * s, Z0 + 0.16), (0.034 * s, Z0 + 0.185), (0.037 * s, Z0 + 0.24), (0.03 * s, Z0 + 0.3), (0.016 * s, Z0 + 0.34)]
    b = revolve(ctrl2, seg, 3).xf((x, y, 0))
    return [(a, c1), (b, c2)]


rods = []
for (x, y) in bg_rods:
    rods.extend(rod_seg(x, y, 1.0, mix('#cdb4ff', '#e6d6ff', rng.random()), '#f4ecff'))
kit.part('other-rods', 'Other rods', 'photoreceptor-layer', 3, rods, parent='photoreceptor-layer', rough=0.35, coat=0.3, ex=lex(3))

CC = ['#4f7dff', '#2fe36b', '#ff4a4a']


def cone_seg(x, y, col, c2, seg=8, s=1.0):
    ctrl = [(0.006 * s, Z0 + 0.03), (0.02 * s, Z0 + 0.07), (0.033 * s, Z0 + 0.15), (0.02 * s, Z0 + 0.165)]
    a = revolve(ctrl, seg, 3).xf((x, y, 0))
    ctrl2 = [(0.02 * s, Z0 + 0.165), (0.048 * s, Z0 + 0.2), (0.05 * s, Z0 + 0.26), (0.035 * s, Z0 + 0.33), (0.02 * s, Z0 + 0.35)]
    b = revolve(ctrl2, seg, 3).xf((x, y, 0))
    return [(a, col), (b, c2)]


cones = []
for i, (x, y) in enumerate(bg_cones):
    c = CC[i % 3]
    cones.extend(cone_seg(x, y, mix(c, '#ffffff', 0.12), c))
kit.part('other-cones', 'Other cones', 'photoreceptor-layer', 3, cones, parent='photoreceptor-layer', rough=0.35, coat=0.3, ex=lex(3, 0, 0, 0.0))

nuc = []
for (x, y) in bg_rods:
    z = rng.uniform(ONL0 + 0.05, ONL1 - 0.05)
    nuc.append((Blob((x, y, z), (0.04, 0.04, 0.05), (0, 0, 0), 0.04, rng.randint(0, 99), 2.0).mesh(4), mix('#2f6dff', '#7fb8ff', rng.random())))
for (x, y) in bg_cones:
    nuc.append((Blob((x, y, ONL0 + 0.04), (0.05, 0.05, 0.036), (0, 0, 0), 0.04, 3, 2.0).mesh(4), '#c8dcff'))
kit.part('photoreceptor-nuclei', 'Photoreceptor nuclei', 'outer-nuclear-layer', 5, nuc, parent='outer-nuclear-layer', rough=0.4, coat=0.3, ex=lex(5))

term = []
for (x, y) in bg_rods:
    term.append((sphere((x, y, OPLM + rng.uniform(-0.01, 0.01)), 0.03, 3), '#69f5f0'))
for (x, y) in bg_cones:
    term.append((Blob((x, y, OPLM), (0.055, 0.055, 0.016), (0, 0, 0), 0.0, 0, 2.0).mesh(4), '#b6fffb'))
kit.part('photoreceptor-terminals', 'Photoreceptor terminals', 'outer-plexiform-layer', 6, term, parent='outer-plexiform-layer', rough=0.35, coat=0.3, ex=lex(6))


def limb(p0, p1, r0, r1, seed, wig=0.012, n=4, sides=6):
    r = random.Random(seed)
    a, b = Vector(p0), Vector(p1)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t)
        if 0 < i < n:
            p += Vector((r.uniform(-wig, wig), r.uniform(-wig, wig), r.uniform(-wig, wig) * 0.3))
        pts.append(p)
    cp = catmull(pts, 3)
    rad = [r0 + (r1 - r0) * i / (len(cp) - 1) for i in range(len(cp))]
    return tube(cp, rad, sides)


def soma(c, rr, col, seed, sq=1.0):
    return (Blob(c, (rr[0], rr[1], rr[2] * sq), (0, 0, 0), 0.05, seed, 2.0).mesh(8), noisy(col, mix(col, '#ffffff', 0.45), 6, (seed, 1, 2)))


def rod_cell_comps(x, y, s, col_os, col_is, col_nuc, col_ax, seg, detail):
    comps = []
    ctrl = [(0.014 * s, Z0 + 0.005), (0.033 * s, Z0 + 0.02), (0.034 * s, Z0 + 0.13), (0.022 * s, Z0 + 0.15), (0.013 * s, Z0 + 0.17)]
    os_ = revolve(ctrl, seg, 4)
    if detail:
        scal = []
        zz = Z0 + 0.025
        while zz < Z0 + 0.125:
            scal.append((0.0355 * s, zz))
            scal.append((0.031 * s, zz + 0.0045))
            zz += 0.009
        os_ = lathe([(0.012 * s, Z0 + 0.005), (0.026 * s, Z0 + 0.012)] + scal + [(0.034 * s, Z0 + 0.13), (0.022 * s, Z0 + 0.15), (0.013 * s, Z0 + 0.17)], seg, True)
    comps.append((os_.xf((x, y, 0)), col_os))
    ctrl2 = [(0.013 * s, Z0 + 0.16), (0.036 * s, Z0 + 0.185), (0.04 * s, Z0 + 0.24), (0.032 * s, Z0 + 0.3), (0.016 * s, Z0 + 0.34)]
    comps.append((revolve(ctrl2, seg, 4).xf((x, y, 0)), col_is))
    zn = ONL0 + 0.1
    comps.append((tube([(x, y, Z0 + 0.33), (x, y, ONL0 + 0.02), (x, y, zn - 0.04)], 0.012 * s, 6), col_ax))
    comps.append((Blob((x, y, zn), (0.044 * s, 0.044 * s, 0.056 * s), (0, 0, 0), 0.03, 4, 2.0).mesh(8), col_nuc))
    zt = OPLM
    comps.append((tube([(x, y, zn + 0.05), (x, y, (zn + zt) / 2), (x, y, zt - 0.02)], 0.01 * s, 6), col_ax))
    comps.append((Blob((x, y, zt), (0.036 * s, 0.036 * s, 0.03 * s), (0, 0, 0), 0.02, 5, 2.0).mesh(8), col_ax))
    return comps


rx, ry = CELLP['rod']
rc = rod_cell_comps(rx, ry, 1.6, '#ff5ce1', '#ff9bf0', '#c43bff', '#ffd0f6', 16, True)
kit.part('rod-cell', 'Rod cell', 'photoreceptor-layer', 3, rc, parent='photoreceptor-layer', drill='rod', rough=0.3, coat=0.4, ex=lex(3, FRONT + 0.1, 0, 0.1))


def cone_cell(key, name, col):
    x, y = CELLP[key]
    comps = cone_seg(x, y, mix(col, '#ffffff', 0.15), col, 12, 1.25)
    zn = ONL0 + 0.05
    comps.append((Blob((x, y, zn), (0.064, 0.064, 0.044), (0, 0, 0), 0.03, 6, 2.0).mesh(8), mix(col, '#ffffff', 0.35)))
    comps.append((tube([(x, y, zn + 0.04), (x, y, OPLM - 0.02)], 0.016, 6), mix(col, '#ffffff', 0.3)))
    comps.append((Blob((x, y, OPLM), (0.075, 0.075, 0.02), (0, 0, 0), 0.0, 0, 2.0).mesh(8), mix(col, '#ffffff', 0.2)))
    for k in range(5):
        a = 2 * math.pi * k / 5
        comps.append((limb((x, y, OPLM + 0.01), (x + 0.07 * math.cos(a), y + 0.07 * math.sin(a), OPLM + 0.03), 0.01, 0.006, k, 0.002, 2), mix(col, '#ffffff', 0.2)))
    kit.part(key, name, 'photoreceptor-layer', 3, comps, parent='photoreceptor-layer', rough=0.3, coat=0.4, ex=lex(3, FRONT * 0.7, 0, 0.1))


cone_cell('cone-s', 'Cone S', CC[0])
cone_cell('cone-m', 'Cone M', CC[1])
cone_cell('cone-l', 'Cone L', CC[2])

INL0, INL1 = Z['inner-nuclear-layer']
IPL0, IPL1 = Z['inner-plexiform-layer']
GCL0, GCL1 = Z['ganglion-cell-layer']
NFL0, NFL1 = Z['nerve-fibre-layer']
ILM0, ILM1 = Z['inner-limiting-membrane']
BX, BY = rx + 0.04, ry

bc = '#ffe14d'
sz = INL0 + 0.05
comps = [soma((BX, BY, sz), (0.05, 0.05, 0.065), bc, 9)]
for k in range(4):
    a = 2 * math.pi * k / 4
    tip = (rx + 0.035 * math.cos(a + 0.5), ry + 0.035 * math.sin(a + 0.5), OPLM + 0.03)
    comps.append((limb((BX, BY, sz - 0.05), tip, 0.014, 0.005, 20 + k, 0.01, 4), bc))
ax_top = IPL1 - 0.04
comps.append((limb((BX, BY, sz + 0.06), (BX, BY, ax_top), 0.014, 0.012, 33, 0.006, 6), bc))
comps.append((sphere((BX, BY, ax_top + 0.01), 0.032, 4), '#fff08a'))
for k in range(4):
    a = 2 * math.pi * k / 4 + 0.4
    comps.append((limb((BX, BY, ax_top), (BX + 0.06 * math.cos(a), BY + 0.06 * math.sin(a), ax_top + 0.02), 0.01, 0.005, 40 + k, 0.004, 2), bc))
kit.part('bipolar-cell', 'Bipolar cell', 'inner-nuclear-layer', 7, comps, parent='inner-nuclear-layer', rough=0.3, coat=0.4, ex=lex(7, FRONT + 0.05, 0, 0.05))

hc = '#ff9f40'
hx0, hy0 = rx - 0.16, ry - 0.07
hz = INL0 + 0.04
comps = [soma((hx0, hy0, hz), (0.052, 0.052, 0.05), hc, 12)]
for k in range(7):
    a = 2 * math.pi * k / 7 + 0.3
    L = 0.18 + 0.05 * (k % 2)
    tip = (hx0 + L * math.cos(a), hy0 + L * math.sin(a), OPLM + 0.02)
    comps.append((limb((hx0, hy0, hz - 0.04), tip, 0.014, 0.006, 50 + k, 0.014, 5), hc))
    comps.append((sphere(tip, 0.014, 3), '#ffc78a'))
kit.part('horizontal-cell', 'Horizontal cell', 'inner-nuclear-layer', 7, comps, parent='inner-nuclear-layer', rough=0.3, coat=0.4, ex=lex(7, FRONT + 0.2, -0.25, 0.05))

ac = '#5ff0ff'
ax0, ay0 = 0.42, -0.5
az0 = INL1 - 0.05
comps = [soma((ax0, ay0, az0), (0.05, 0.05, 0.06), ac, 14)]
comps.append((limb((ax0, ay0, az0 + 0.05), (ax0, ay0, IPL0 + 0.09), 0.016, 0.012, 60, 0.004, 4), ac))
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.2
    L = 0.14 + 0.05 * (k % 3)
    tip = (ax0 + L * math.cos(a), ay0 + L * math.sin(a), IPL0 + 0.09 + 0.02 * (k % 2))
    comps.append((limb((ax0, ay0, IPL0 + 0.09), tip, 0.011, 0.005, 70 + k, 0.014, 5), ac))
    comps.append((sphere(tip, 0.012, 3), '#b5fbff'))
kit.part('amacrine-cell', 'Amacrine cell', 'inner-nuclear-layer', 7, comps, parent='inner-nuclear-layer', rough=0.3, coat=0.4, ex=lex(7, FRONT + 0.05, 0.3, 0.05))

gc = '#ff5ca8'
gx0, gy0 = BX, BY
gz0 = ZM['ganglion-cell-layer']
comps = [soma((gx0, gy0, gz0), (0.075, 0.075, 0.05), gc, 16)]
for k in range(5):
    a = 2 * math.pi * k / 5
    mid = (gx0 + 0.04 * math.cos(a), gy0 + 0.04 * math.sin(a), IPL1 - 0.03)
    tip = (gx0 + 0.09 * math.cos(a + 0.4), gy0 + 0.09 * math.sin(a + 0.4), IPL0 + 0.12 + 0.02 * k % 3)
    comps.append((limb((gx0, gy0, gz0 - 0.03), mid, 0.016, 0.01, 80 + k, 0.006, 2), gc))
    comps.append((limb(mid, tip, 0.01, 0.005, 90 + k, 0.01, 3), gc))
axn = catmull([(gx0, gy0, gz0 + 0.04), (gx0, gy0, NFL0 + 0.02), (gx0 + 0.15, gy0 + 0.01, ZM['nerve-fibre-layer'] - 0.01), (gx0 + 0.5, gy0, ZM['nerve-fibre-layer']), (HX - 0.02, gy0 + 0.03, ZM['nerve-fibre-layer'])], 6)
comps.append((tube(axn, 0.012, 6), '#ffb3da'))
kit.part('ganglion-cell', 'Ganglion cell', 'ganglion-cell-layer', 9, comps, parent='ganglion-cell-layer', rough=0.3, coat=0.4, ex=lex(9, FRONT, 0.0, 0.05))

gax = []
for k in range(9):
    y0 = -0.7 + k * 0.17
    if abs(y0 - gy0) < 0.06:
        continue
    zz = NFL0 + 0.02 + 0.03 * ((k * 7) % 3) / 2
    pts = [(-HX + 0.03, y0, zz), (-0.4, y0 * 0.9, zz), (0.4, y0 * 0.7 + 0.08, zz), (HX - 0.02, y0 * 0.4 + 0.1, zz)]
    gax.append((tube(catmull(pts, 6), 0.011, 6), '#d4b0ff'))
kit.part('ganglion-axons', 'Ganglion axons', 'nerve-fibre-layer', 10, gax, parent='nerve-fibre-layer', rough=0.3, coat=0.4, ex=lex(10))


def muller(x, y, seed):
    r = random.Random(seed)
    col = '#b8ff6b'
    comps = []
    top = ILM0 - 0.001
    comps.append((Blob((x, y, top - 0.012), (0.055, 0.055, 0.02), (0, 0, 0), 0.05, seed, 2.0).mesh(8), '#e0ffb0'))
    zs = [top - 0.02, GCL1, IPL0 + 0.09, INL1, INL0 + 0.07, ONL1, ONL0 + 0.08, ONL0 - 0.0]
    pts = [(x + r.uniform(-0.012, 0.012), y + r.uniform(-0.012, 0.012), z) for z in zs]
    rad = [0.026, 0.02, 0.02, 0.022, 0.03, 0.015, 0.014, 0.012]
    cp = catmull(pts, 4)
    rr = []
    for i in range(len(cp)):
        t = i / (len(cp) - 1) * (len(rad) - 1)
        i0 = int(t)
        i1 = min(len(rad) - 1, i0 + 1)
        rr.append(rad[i0] + (rad[i1] - rad[i0]) * (t - i0))
    comps.append((tube(cp, rr, 8), col))
    comps.append((Blob((x + 0.012, y, INL0 + 0.07), (0.036, 0.036, 0.05), (0, 0, 0), 0.04, seed + 1, 2.0).mesh(8), '#ecffb8'))
    for k in range(4):
        a = 2 * math.pi * k / 4 + seed
        comps.append((limb((x, y, IPL0 + 0.07 + 0.03 * k), (x + 0.07 * math.cos(a), y + 0.07 * math.sin(a), IPL0 + 0.07 + 0.03 * k + 0.02), 0.01, 0.004, seed * 3 + k, 0.004, 2), col))
    for k in range(3):
        a = 2 * math.pi * k / 3 + seed
        comps.append((limb((x, y, ONL0 + 0.07), (x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), ONL0 + 0.04), 0.008, 0.004, seed * 5 + k, 0.003, 2), col))
    for k in range(6):
        a = 2 * math.pi * k / 6
        comps.append((limb((x, y, ONL0), (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), Z0 + 0.25), 0.007, 0.002, seed * 7 + k, 0.002, 3), col))
    return comps


mc = muller(rx - 0.28, ry + 0.03, 3) + muller(rx + 0.34, ry + 0.02, 5)
kit.part('muller-glia', 'Müller glia', 'inner-nuclear-layer', 7, mc, parent='inner-nuclear-layer', alpha=0.7, rough=0.3, coat=0.4, ex=lex(7, FRONT, 0.0, 0.0))

kit.finish('retina', 'Retina', 'Retina, about 0.25 mm thick', 'eye', meta.GROUPS, meta.D, OUT_GLB, OUT_MAN)
