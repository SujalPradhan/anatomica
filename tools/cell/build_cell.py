import sys
import os
import re
import json
import math
import random
import bpy
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
import lib
from lib import Blob, M, tube, catmull, lathe, torus, sphere, orient_z, grid, material, make_object, boolcut, solidify, apply_mods
import meta

OUT_GLB = os.environ.get('CELL_GLB', os.path.join(ROOT, 'app', 'public', 'models', 'cell.glb'))
OUT_MAN = os.environ.get('CELL_MANIFEST', os.path.join(ROOT, 'app', 'public', 'models', 'cell.manifest.json'))
ONLY = os.environ.get('CELL_ONLY', '')

bpy.ops.wm.read_factory_settings(use_empty=True)

PARTS = []
GPARTS = []
OCC = []
CUTX, CUTY = -0.10, 0.10
WH = 0.62


def slug(s):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')


def qcut(c, zlo=-1.0):
    return ((c[0], -5.0, zlo), (5.0, c[1], 5.0))


def add(name, group, mesh, color, layer, parent=None, alpha=1.0, rough=0.38, coat=0.25, anchor=None, sep=0.0, cut=None, solid=None, ex=None, emit=0.0, zlift=None):
    ob = make_object(name, mesh, color, material(color, alpha, rough, coat, emit))
    if solid:
        solidify(ob, solid)
    if cut:
        boolcut(ob, cut[0], cut[1])
    lo, hi = lib.world_bounds(ob)
    PARTS.append(dict(id=slug(name), name=name, group=group, parent=parent, layer=layer, ob=ob, lo=lo, hi=hi, anchor=anchor, sep=sep, ex=ex, zlift=zlift))
    return ob


def gpart(name, group, parent=None):
    GPARTS.append(dict(id=slug(name), name=name, group=group, parent=parent))
    return slug(name)


def wanted(key):
    return not ONLY or key in ONLY.split(',')


def occ(c, r):
    OCC.append((Vector(c), r))


VAC = Blob((-0.19, 0.16, 0.30), (0.25, 0.235, 0.215), (0, 0, 0.3), wob=0.04, seed=11, freq=1.3)
NUC = Blob((0.20, -0.12, 0.27), (0.145, 0.14, 0.135), (0, 0, 0.4), wob=0.03, seed=5, freq=1.4)


def free_point(rng, zr=(0.08, 0.5), lim=0.43):
    for _ in range(400):
        p = Vector((rng.uniform(-lim, lim), rng.uniform(-lim, lim), rng.uniform(*zr)))
        if VAC.inside(p, -0.02) or NUC.inside(p, -0.07):
            continue
        if any((p - c).length < r for c, r in OCC):
            continue
        return p
    return Vector((0, 0, 0.3))


def envelope():
    outer = Blob((0, 0, WH / 2), (0.5, 0.5, WH / 2), p=8, wob=0.004, seed=2, freq=3)
    inner = Blob((0, 0, 0.03 + 0.28), (0.468, 0.468, 0.28), p=8, wob=0.004, seed=2, freq=3)
    wall = outer.mesh(30).add(inner.mesh(30).flip())
    add('Cell wall', 'envelope', wall, '#7fe04a', 5, alpha=0.24, rough=0.3, coat=0.4, anchor=(0, 0), ex=(-0.36, 0.36, 0.78), cut=((CUTX, -5, 0.02), (5, CUTY, 5)))
    mo = Blob((0, 0, 0.31), (0.462, 0.462, 0.272), p=8, wob=0.004, seed=3, freq=3)
    pm = mo.mesh(30).add(mo.shrunk(0.006).mesh(30).flip())
    add('Plasma membrane', 'envelope', pm, '#ff9ec4', 4, alpha=0.32, rough=0.25, coat=0.5, anchor=(0, 0), ex=(-0.19, 0.19, 0.56), cut=((CUTX, -5, -1), (5, CUTY, 5)))
    prof = [(0.0125, -0.03), (0.0085, -0.017), (0.0058, -0.006), (0.0058, 0.006), (0.0085, 0.017), (0.0125, 0.03)]
    pd = M()
    spots = [((-0.485, -0.28, 0.40), 'x'), ((-0.485, -0.02, 0.24), 'x'), ((-0.485, -0.30, 0.18), 'x'),
             ((-0.30, 0.485, 0.42), 'y'), ((-0.04, 0.485, 0.2), 'y'), ((0.2, 0.485, 0.36), 'y')]
    rng = random.Random(7)
    for c, ax in spots:
        for k in range(3):
            o = Vector((rng.uniform(-0.022, 0.022), 0, rng.uniform(-0.02, 0.02)))
            tube_m = lathe(prof, 12, True)
            core = tube([(0, 0, -0.034), (0, 0, 0.034)], 0.0025, 6)
            both = M().add(tube_m).add(core)
            if ax == 'x':
                m = orient_z((1, 0, 0))
                pos = Vector(c) + Vector((0, o.x, o.z))
            else:
                m = orient_z((0, 1, 0))
                pos = Vector(c) + Vector((o.x, 0, o.z))
            m.translation = pos
            pd.add(both.mat(m))
    add('Plasmodesmata', 'envelope', pd, '#ffb02e', 5, anchor=(0, 0), ex=(-0.36, 0.36, 0.78), rough=0.35)


def nucleus():
    gp = gpart('Nucleus', 'nucleus')
    N = NUC
    c = N.center
    add('Nuclear envelope - outer membrane', 'nucleus', N.shell(0.006, 20), '#9b7bff', 2, gp, alpha=1.0, anchor=(c.x, c.y), sep=0.24, cut=qcut(c))
    inner = Blob(c, [r - 0.013 for r in N.radii], N.rot, N.wob, N.seed, N.freq)
    add('Nuclear envelope - inner membrane', 'nucleus', inner.shell(0.005, 20), '#c9b4ff', 1, gp, anchor=(c.x, c.y), sep=0.15, cut=qcut(c))
    rng = random.Random(21)
    pores = M()
    n = 70
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - y * y)
        a = i * 2.399963
        d = (r * math.cos(a), r * math.sin(a), y)
        if d[0] > -0.02 and d[1] < 0.02:
            continue
        p = N.pt(d, 0.0)
        nrm = N.nrm(d)
        t = torus(0.0105, 0.0032, 12, 7)
        m = orient_z(nrm)
        m.translation = p
        pores.add(t.mat(m))
    add('Nuclear pores', 'nucleus', pores, '#ffe27a', 2, gp, anchor=(c.x, c.y), sep=0.29)
    core = Blob(c, [r - 0.019 for r in N.radii], N.rot, N.wob, N.seed, N.freq)
    add('Nucleoplasm', 'nucleus', core.mesh(20), '#6a4fe0', 1, gp, alpha=0.38, rough=0.3, anchor=(c.x, c.y), sep=0.075, cut=qcut(c))
    nl = Blob((c.x - 0.03, c.y + 0.03, c.z + 0.005), (0.042, 0.04, 0.04), (0, 0, 0), 0.07, 9, 2.4)
    add('Nucleolus', 'nucleus', nl.mesh(14), '#ff4fa3', 0, gp, anchor=(c.x, c.y), sep=0.0)
    ch = M()
    rng = random.Random(33)
    core2 = Blob(c, [r - 0.03 for r in N.radii], N.rot)
    nlc = nl.center
    for s in range(9):
        pts = []
        p = None
        for _ in range(200):
            q = c + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.1
            if core2.inside(q) and q.x < c.x + 0.01 and q.y > c.y - 0.01:
                p = q
                break
        if p is None:
            continue
        dirv = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        for k in range(16):
            dirv = (dirv + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.9).normalized()
            q = p + dirv * 0.03
            tries = 0
            while (not core2.inside(q) or q.x > c.x + 0.01 or q.y < c.y - 0.01 or (q - nlc).length < 0.05) and tries < 12:
                dirv = (dirv + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))).normalized()
                q = p + dirv * 0.03
                tries += 1
            p = q
            pts.append(p)
        ch.add(tube(catmull(pts, 3), 0.0032, 6))
    add('Chromatin', 'nucleus', ch, '#4fd8ff', 0, gp, anchor=(c.x, c.y), sep=0.04)
    occ(c, 0.17)


def endomembrane():
    N = NUC
    c = N.center
    rng = random.Random(41)
    patches = [(1.30, 5, 100, 35, 130), (1.46, 12, 95, 50, 125), (1.62, 8, 88, 30, 115)]
    rer = M()
    sites = []
    for si, (mult, p0, p1, t0, t1) in enumerate(patches):
        def fn(u, v, mult=mult, p0=p0, p1=p1, t0=t0, t1=t1, si=si):
            ph = math.radians(p0 + (p1 - p0) * u)
            th = math.radians(t0 + (t1 - t0) * v)
            wav = 1 + 0.045 * math.sin(7 * ph + si) + 0.035 * math.sin(9 * th + 2 * si)
            d = (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
            return N.pt(d, N.radii[0] * (mult - 1) * wav)
        g = grid(fn, 40, 22)
        rer.add(g)
        sites.append((mult, p0, p1, t0, t1, si))
    ob = add('Rough ER', 'endomembrane', rer, '#3b82ff', 2, anchor=(c.x, c.y), solid=0.007, rough=0.4)
    rib = M()
    for (mult, p0, p1, t0, t1, si) in sites:
        for k in range(55):
            u = rng.random()
            v = rng.random()
            ph = math.radians(p0 + (p1 - p0) * u)
            th = math.radians(t0 + (t1 - t0) * v)
            wav = 1 + 0.045 * math.sin(7 * ph + si) + 0.035 * math.sin(9 * th + 2 * si)
            d = (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
            side = 1 if rng.random() < 0.65 else -1
            p = N.pt(d, N.radii[0] * (mult - 1) * wav + side * 0.0085)
            rib.add(sphere(p, 0.0042, 2))
    add('Rough ER ribosomes', 'endomembrane', rib, '#fff0c2', 2, anchor=(c.x, c.y), rough=0.5)
    ser = M()
    for pth in range(7):
        for _ in range(200):
            th = math.radians(rng.uniform(95, 150))
            ph = math.radians(rng.uniform(100, 260))
            d = (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
            start = N.pt(d, 0.02)
            if start.z > 0.07:
                break
        pts = [start]
        dirv = (start - c).normalized()
        for k in range(8):
            dirv = (dirv + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.6))) * 0.8).normalized()
            for _ in range(15):
                q = pts[-1] + dirv * 0.05
                if q.z > 0.075 and q.z < 0.42 and abs(q.x) < 0.42 and abs(q.y) < 0.42 and not VAC.inside(q, -0.02) and not N.inside(q, -0.015) and (q.x > CUTX - 0.05 or True):
                    break
                dirv = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.5))).normalized()
            pts.append(q)
        pc = catmull(pts, 4)
        ser.add(tube(pc, [0.0062] * len(pc), 8))
        for q in pts[::3]:
            ser.add(sphere(q, 0.0105, 2))
    add('Smooth ER', 'endomembrane', ser, '#2ee6c4', 2, anchor=(0.05, -0.3), rough=0.4)

    gp = gpart('Golgi apparatus', 'endomembrane')
    gc = Vector((-0.03, -0.33, 0.19))
    rot = (-0.45, 0.35, 0.5)
    cols = ['#ffd34d', '#ffbe3d', '#ffa23f', '#ff8548', '#ff6a58']
    for k in range(5):
        sc = 1.0 - 0.05 * k
        b = Blob((0, 0, 0), (0.088 * sc, 0.056 * sc, 0.0105), (0, 0, 0), 0.05, 50 + k, 2.2, wob2=0.05)
        m = b.mesh(14)
        m = M([(x, y, z + 0.9 * (x * x + y * y) / 0.0775 * 0.5 * 0.1 * 1.0) for x, y, z in m.v], m.f)
        m = m.xf((0, 0, (k - 2) * 0.026), (0, 0, 0))
        m = m.xf(gc, rot)
        add('Golgi cisterna %d' % (k + 1), 'endomembrane', m, cols[k], 2, gp, anchor=(gc.x, gc.y), sep=k * 0.03)
    occ(gc, 0.13)
    tv = [(0.105, -0.285, 0.19), (0.07, -0.32, 0.25), (0.045, -0.255, 0.12), (0.13, -0.33, 0.10)]
    for i, p in enumerate(tv):
        add('Transport vesicle %d' % (i + 1), 'endomembrane', Blob(p, (0.0125, 0.0125, 0.0125), (0, 0, 0), 0.04, 70 + i, 2).mesh(6), '#ff8ac8', 2, anchor=(p[0], p[1]))
        occ(p, 0.03)
    sv = [(-0.115, -0.37, 0.24), (-0.07, -0.43, 0.14)]
    for i, p in enumerate(sv):
        add('Secretory vesicle %d' % (i + 1), 'endomembrane', Blob(p, (0.019, 0.019, 0.019), (0, 0, 0), 0.04, 80 + i, 2).mesh(6), '#ffc2e2', 2, anchor=(p[0], p[1]))
        occ(p, 0.04)


def mito_core(i, c, rot, cut):
    a, b, cc = 0.105, 0.047, 0.045
    R = Euler(rot, 'XYZ').to_matrix()
    outer = Blob(c, (a, b, cc), rot, 0.025, 100 + i, 1.8)
    ci = Vector(c)
    if not cut:
        add('Mitochondrion %d' % i, 'energy', outer.mesh(14), '#ff7a30', 2, anchor=(ci.x, ci.y), rough=0.35)
        occ(c, 0.1)
        return
    gp = gpart('Mitochondrion %d' % i, 'energy')
    cu = qcut(c)
    add('Mitochondrion %d - outer membrane' % i, 'energy', outer.shell(0.0035, 16), '#ff8a3d', 2, gp, anchor=(ci.x, ci.y), sep=0.15, cut=cu)
    inner = Blob(c, (a - 0.009, b - 0.009, cc - 0.009), rot, 0.025, 100 + i, 1.8)
    add('Mitochondrion %d - inner membrane' % i, 'energy', inner.shell(0.0032, 16), '#ff5a36', 1, gp, anchor=(ci.x, ci.y), sep=0.075, cut=cu)
    cr = M()
    n = 7
    for k in range(n):
        t = (-0.78 + 1.56 * k / (n - 1)) * (a - 0.012)
        s = math.sqrt(max(0.05, 1 - (t / (a - 0.012)) ** 2))
        side = 1 if k % 2 == 0 else -1
        bb = Blob((t, 0, side * 0.12 * (cc - 0.012) * s), (0.0032, 0.74 * (b - 0.012) * s, 0.74 * (cc - 0.012) * s), (0, 0, 0), 0.08, 120 + k, 3.0, wob2=0.06)
        wp = (R @ Vector((t, 0, 0))) + Vector(c)
        if wp.x > c[0] and wp.y < c[1]:
            continue
        cr.add(bb.mesh(8).xf(c, rot))
    add('Mitochondrion %d - cristae' % i, 'energy', cr, '#ffc15a', 1, gp, anchor=(ci.x, ci.y), sep=0.045, rough=0.4)
    mx = Blob(c, (a - 0.013, b - 0.013, cc - 0.013), rot, 0.025, 100 + i, 1.8)
    add('Mitochondrion %d - matrix' % i, 'energy', mx.mesh(14), '#ffe0b0', 1, gp, alpha=0.32, rough=0.3, anchor=(ci.x, ci.y), sep=0.0, cut=cu)
    occ(c, 0.1)


def chloro_core(i, c, rot, cut):
    R3 = (0.125, 0.08, 0.055)
    ci = Vector(c)
    Rm = Euler(rot, 'XYZ').to_matrix()
    outer = Blob(c, R3, rot, 0.02, 200 + i, 1.8)
    if not cut:
        add('Chloroplast %d' % i, 'energy', Blob(c, R3, rot, 0.02, 200 + i, 1.8, wob2=0.015).mesh(14), '#2fc25a', 2, anchor=(ci.x, ci.y), rough=0.35)
        occ(c, 0.12)
        return
    gp = gpart('Chloroplast %d' % i, 'energy')
    cu = qcut(c)
    add('Chloroplast %d - outer envelope' % i, 'energy', outer.shell(0.004, 18), '#3dbb5c', 2, gp, anchor=(ci.x, ci.y), sep=0.17, cut=cu)
    inner = outer.shrunk(0.008)
    add('Chloroplast %d - inner envelope' % i, 'energy', inner.shell(0.0035, 18), '#79e394', 1, gp, anchor=(ci.x, ci.y), sep=0.115, cut=cu)
    st = outer.shrunk(0.013)
    add('Chloroplast %d - stroma' % i, 'energy', st.mesh(16), '#bff5b0', 1, gp, alpha=0.3, rough=0.3, anchor=(ci.x, ci.y), sep=0.0, cut=cu)
    rng = random.Random(300 + i)
    core = Blob((0, 0, 0), (R3[0] - 0.02, R3[1] - 0.02, R3[2] - 0.016), (0, 0, 0))
    stacks = []
    tries = 0
    while len(stacks) < 7 and tries < 600:
        tries += 1
        lp = Vector((rng.uniform(-1, 1) * R3[0], rng.uniform(-1, 1) * R3[1], 0))
        if not core.inside(lp, 0.022):
            continue
        wp = Rm @ lp + Vector(c)
        if wp.x > c[0] - 0.004 and wp.y < c[1] + 0.004:
            continue
        if any((lp - s).length < 0.048 for s in stacks):
            continue
        stacks.append(lp)
    grana = M()
    for lp in stacks:
        k = rng.randint(4, 6)
        rr = rng.uniform(0.015, 0.019)
        for j in range(k):
            z = (j - (k - 1) / 2) * 0.0075
            d = Blob((lp.x, lp.y, z), (rr, rr, 0.0028), (0, 0, 0), 0.05, 400 + j, 3)
            grana.add(d.mesh(6).xf(c, rot))
    add('Chloroplast %d - grana (thylakoid stacks)' % i, 'energy', grana, '#14a84a', 1, gp, anchor=(ci.x, ci.y), sep=0.055, rough=0.35)
    lam = M()
    for a_i in range(len(stacks)):
        b_i = (a_i + 1) % len(stacks)
        if a_i == b_i:
            continue
        pa, pb = stacks[a_i], stacks[b_i]
        z0 = rng.choice([-0.008, 0.0, 0.008])
        mid = (pa + pb) / 2 + Vector((0, 0, rng.choice([-0.012, 0.012])))
        pts = catmull([pa + Vector((0, 0, z0)), mid, pb + Vector((0, 0, z0))], 6)
        pts = [Rm @ Vector(q) + Vector(c) for q in pts]
        lam.add(tube(pts, 0.0024, 6))
    if lam.v:
        add('Chloroplast %d - stroma lamellae' % i, 'energy', lam, '#a8ee73', 1, gp, anchor=(ci.x, ci.y), sep=0.085, rough=0.4)
    occ(c, 0.12)
    return stacks, Rm


STARCH = []


def energy():
    mito_core(1, (0.12, -0.385, 0.105), (0.1, 0.0, 0.25), True)
    mito_core(2, (0.035, 0.0, 0.12), (0.0, 0.0, 1.45), True)
    mito_core(3, (-0.27, -0.27, 0.13), (0.2, 0.3, 0.9), False)
    mito_core(4, (0.30, 0.32, 0.12), (0.1, 0.0, 0.5), False)
    mito_core(5, (0.0, 0.34, 0.11), (0.0, 0.2, 0.2), False)
    chloro_core(1, (0.30, -0.30, 0.11), (0.0, 0.08, 0.5), True)
    chloro_core(2, (0.32, 0.03, 0.11), (0.05, 0.0, 1.35), True)
    chloro_core(3, (-0.36, -0.14, 0.38), (0.0, 1.2, 0.3), False)
    chloro_core(4, (0.08, 0.385, 0.38), (1.2, 0.0, 0.1), False)
    chloro_core(5, (-0.10, 0.385, 0.10), (0.0, 0.05, 0.1), False)
    chloro_core(6, (-0.32, -0.33, 0.10), (0.0, 0.0, 0.8), False)


def storage():
    c = VAC.center
    cu = ((CUTX, -5, -1), (5, CUTY, 5))
    tono = VAC.mesh(26).add(VAC.shrunk(0.006).mesh(26).flip())
    add('Tonoplast', 'storage', tono, '#79d7ff', 3, alpha=0.34, rough=0.2, coat=0.5, anchor=(c.x, c.y), sep=0.12)
    add('Central vacuole', 'storage', VAC.shrunk(0.011).mesh(24), '#4cc3ff', 2, alpha=0.4, rough=0.2, coat=0.4, anchor=(c.x, c.y), sep=0.0)
    occ((c.x, c.y, c.z), 0.0)
    pp = [(0.26, 0.20, 0.07), (-0.19, -0.14, 0.07), (0.45, -0.17, 0.06)]
    for i, p in enumerate(pp):
        add('Peroxisome %d' % (i + 1), 'storage', Blob(p, (0.03, 0.03, 0.03), (0, 0, 0), 0.04, 500 + i, 2, wob2=0.01).mesh(8), '#ff5d8f', 2, anchor=(p[0], p[1]))
        occ(p, 0.05)
    for i, (cc, k) in enumerate([((0.33, -0.31, 0.105), 1), ((0.33, 0.045, 0.105), 2)]):
        pass


def starch_in_chloro():
    for i, (c, rot) in enumerate([((0.30, -0.30, 0.11), (0.0, 0.08, 0.5)), ((0.32, 0.03, 0.11), (0.05, 0.0, 1.35))]):
        Rm = Euler(rot, 'XYZ').to_matrix()
        rng = random.Random(900 + i)
        pos = []
        for _ in range(300):
            lp = Vector((rng.uniform(-0.07, 0.07), rng.uniform(-0.04, 0.04), rng.uniform(-0.02, 0.02)))
            wp = Rm @ lp + Vector(c)
            if wp.x > c[0] - 0.0 and wp.y < c[1] + 0.0:
                continue
            if any((lp - q).length < 0.05 for q in pos):
                continue
            pos.append(lp)
            if len(pos) == 2:
                break
        for j, lp in enumerate(pos):
            idx = i * 2 + j + 1
            b = Blob((0, 0, 0), (0.021, 0.017, 0.013), (0, 0, 0), 0.04, 600 + idx, 2.2)
            m = b.mesh(10).xf(lp)
            m = m.xf(c, rot)
            add('Starch granule %d' % idx, 'storage', m, '#fff4cf', 1, anchor=(c[0], c[1]), sep=0.055, rough=0.5)


def cytoskeleton():
    def bundle(a, b, off_dir, n, sag, z0=None, seed=0):
        rng = random.Random(seed)
        m = M()
        a = Vector(a)
        b = Vector(b)
        for k in range(n):
            o = off_dir * ((k - (n - 1) / 2) * 0.0115) + Vector((0, 0, 0))
            o2 = Vector((rng.uniform(-0.003, 0.003), rng.uniform(-0.003, 0.003), rng.uniform(-0.003, 0.003)))
            pts = []
            for t in range(9):
                u = t / 8
                p = a * (1 - u) + b * u + o + o2 + sag * math.sin(math.pi * u) + Vector((0, 0, 0.004 * math.sin(6 * u + k)))
                pts.append(p)
            m.add(tube(catmull(pts, 3), 0.0042, 8))
        return m
    m1 = bundle((-0.42, 0.438, 0.42), (0.42, 0.438, 0.40), Vector((0, 0, 1)), 4, Vector((0, 0, 0.02)), seed=1)
    add('Microtubules 1', 'cytoskeleton', m1, '#ffd23f', 2, anchor=(0, 0.44), rough=0.35)
    m2 = bundle((-0.438, -0.40, 0.30), (-0.438, 0.40, 0.27), Vector((0, 0, 1)), 4, Vector((0, 0, 0.02)), seed=2)
    add('Microtubules 2', 'cytoskeleton', m2, '#ffd23f', 2, anchor=(-0.44, 0), rough=0.35)
    m3 = bundle((0.44, -0.40, 0.235), (0.44, 0.40, 0.24), Vector((0, 0, 1)), 4, Vector((0, 0, 0.015)), seed=3)
    add('Microtubules 3', 'cytoskeleton', m3, '#ffd23f', 2, anchor=(0.44, 0), rough=0.35)

    def actin(seed, region, nfib, length):
        rng = random.Random(seed)
        m = M()
        for f in range(nfib):
            p = None
            for _ in range(300):
                q = Vector((rng.uniform(*region[0]), rng.uniform(*region[1]), rng.uniform(*region[2])))
                if not VAC.inside(q, -0.02) and not NUC.inside(q, -0.02) and not any((q - c).length < r for c, r in OCC):
                    p = q
                    break
            if p is None:
                continue
            pts = [p]
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.3))).normalized()
            for k in range(length):
                d = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 0.4))) * 0.3).normalized()
                for _ in range(10):
                    q = pts[-1] + d * 0.05
                    if abs(q.x) < 0.43 and abs(q.y) < 0.43 and 0.07 < q.z < 0.5 and not VAC.inside(q, -0.02) and not NUC.inside(q, -0.02) and not any((q - c).length < r for c, r in OCC):
                        break
                    d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 0.4))).normalized()
                pts.append(q)
            pc = catmull(pts, 4)
            m.add(tube(pc, 0.0036, 6))
        return m
    a1 = actin(11, ((0.0, 0.42), (-0.42, 0.0), (0.12, 0.35)), 4, 7)
    add('Actin filaments 1', 'cytoskeleton', a1, '#ffb347', 2, anchor=(0.2, -0.2), rough=0.4)
    a2 = actin(12, ((-0.4, 0.1), (-0.42, 0.42), (0.08, 0.5)), 4, 7)
    add('Actin filaments 2', 'cytoskeleton', a2, '#ffb347', 2, anchor=(-0.1, 0.2), rough=0.4)
    a3 = actin(13, ((-0.35, 0.4), (-0.4, 0.4), (0.08, 0.2)), 4, 7)
    add('Actin filaments 3', 'cytoskeleton', a3, '#ffb347', 2, anchor=(0.0, -0.1), rough=0.4)


def cytoplasm():
    fl = Blob((0, 0, 0.035), (0.468, 0.468, 0.0155), p=8, wob=0.0)
    add('Cytoplasm floor', 'cytoplasm', fl.mesh(24), '#f6c9a1', 3, rough=0.45, coat=0.15, anchor=(0, 0), ex=(0, 0, 0))
    rng = random.Random(77)
    fr = M()
    for i in range(60):
        p = free_point(rng)
        fr.add(sphere(p, 0.0042, 2))
    add('Free ribosomes', 'cytoplasm', fr, '#fff0c2', 2, rough=0.5, anchor=(0, 0), ex=(0, 0, 0.30))
    ps = M()
    for k in range(5):
        p0 = free_point(rng)
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.3))).normalized()
        pts = [p0 + d * (0.014 * j) + Vector((0.012 * math.sin(j * 0.9 + k), 0.012 * math.cos(j * 0.9 + k), 0.006 * math.sin(j + k))) for j in range(9)]
        pc = catmull(pts, 4)
        ps.add(tube(pc, 0.0014, 5))
        for q in pts[1:-1]:
            ps.add(sphere(q + Vector((0, 0, 0.0)), 0.0048, 2))
    add('Polysomes', 'cytoplasm', ps, '#ffb3d9', 2, rough=0.5, anchor=(0, 0), ex=(0.02, -0.02, 0.38))


envelope()
nucleus()
endomembrane()
energy()
storage()
starch_in_chloro()
cytoskeleton()
cytoplasm()

GROUPS = meta.GROUPS
HR = {'nucleus': (0.09, 0.15), 'endomembrane': (0.17, 0.07), 'energy': (0.19, 0.05), 'storage': (0.14, 0.02), 'cytoskeleton': (0.14, 0.0), 'cytoplasm': (0.1, 0.0), 'envelope': (0.0, 0.0)}


def to_gltf(v):
    return [v[0], v[2], -v[1]]


def explode_for(p):
    if p['ex'] is not None:
        return Vector(p['ex'])
    h, z = HR[p['group']]
    ax, ay = p['anchor'] if p['anchor'] else ((p['lo'][0] + p['hi'][0]) / 2, (p['lo'][1] + p['hi'][1]) / 2)
    d = Vector((ax, ay, 0))
    if d.length < 0.04:
        d = Vector((0.7, -0.7, 0))
    d = d.normalized()
    zz = z + p['sep']
    return Vector((d.x * h, d.y * h, zz))


mesh_parts = []
by_id = {}
bad = []
for p in PARTS:
    lo, hi = lib.world_bounds(p['ob'])
    p['lo'], p['hi'] = lo, hi
    if p['id'] in by_id:
        raise SystemExit('dup id ' + p['id'])
    by_id[p['id']] = p
    e = explode_for(p)
    p['e'] = e
    ctr = to_gltf([(lo[i] + hi[i]) / 2 for i in range(3)])
    p['c'] = ctr

lib.smooth_all([p['ob'] for p in PARTS])

parts_out = []
for p in PARTS:
    desc, facts = meta.lookup(p['id'])
    parts_out.append({'id': p['id'], 'mesh': p['name'], 'name': p['name'], 'group': p['group'], 'parent': p['parent'], 'description': desc, 'facts': facts, 'center': [round(x, 5) for x in p['c']], 'explode': [round(x, 4) for x in to_gltf(p['e'])], 'layer': p['layer']})
gparts_out = []
for g in GPARTS:
    kids = [p for p in PARTS if p['parent'] == g['id']]
    lo = [min(k['lo'][i] for k in kids) for i in range(3)]
    hi = [max(k['hi'][i] for k in kids) for i in range(3)]
    c = to_gltf([(lo[i] + hi[i]) / 2 for i in range(3)])
    e = Vector((sum(k['e'].x for k in kids), sum(k['e'].y for k in kids), sum(k['e'].z for k in kids))) / len(kids)
    desc, facts = meta.lookup(g['id'])
    gparts_out.append({'id': g['id'], 'mesh': '', 'name': g['name'], 'group': g['group'], 'parent': g['parent'], 'description': desc, 'facts': facts, 'center': [round(x, 5) for x in c], 'explode': [round(x, 4) for x in to_gltf(e)], 'layer': min(k['layer'] for k in kids)})

man = {
    'subject': 'cell', 'title': 'Plant cell', 'model': '/models/cell.glb', 'units': 'meters', 'up': 'y',
    'attribution': 'Procedural model built for this app. Not to scale.',
    'groups': GROUPS,
    'parts': gparts_out + parts_out,
}
os.makedirs(os.path.dirname(OUT_MAN), exist_ok=True)
json.dump(man, open(OUT_MAN, 'w'), indent=1)

bpy.ops.object.select_all(action='DESELECT')
for p in PARTS:
    p['ob'].select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                          export_materials='EXPORT', export_cameras=False, export_lights=False, export_normals=True,
                          export_texcoords=False, export_vertex_color='MATERIAL')
print('EXPORTED', OUT_GLB, len(PARTS), 'meshes', len(GPARTS), 'group parts')
