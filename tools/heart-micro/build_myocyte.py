import os
import sys
import math
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from lib import tube, catmull, sphere, torus, Blob, orient_z
import meta_myocyte as MT

L = Level('myocyte', 'Cardiac muscle cell', 'Cardiac muscle cell, about 100 µm long', 'heartwall', MT.GROUPS, MT.META, target=2.6)
rnd = random.Random(5)

ZS = 0.74
XL = -1.0
FK = Vector((0.30, 0, 0))
ARM_END = [Vector((1.05, 0.42, 0)), Vector((1.05, -0.42, 0))]
ARM_DIR = [(a - FK).normalized() for a in ARM_END]
TAN = 0.42 / 0.75
FR = 0.036
NUC = [(-0.52, 0.13), (-0.05, 0.13)]
PERIOD = 0.05

C_Z, C_I, C_A, C_H = '#8a0f3c', '#ffb3c8', '#ff3b6b', '#ff7a99'
BREAK = [(0.0, C_Z, 0.86), (0.035, C_Z, 0.86), (0.045, C_I, 0.95), (0.2, C_I, 0.97), (0.215, C_A, 1.0), (0.42, C_A, 1.0),
         (0.43, C_H, 1.0), (0.57, C_H, 1.0), (0.58, C_A, 1.0), (0.785, C_A, 1.0), (0.8, C_I, 0.97), (0.955, C_I, 0.95), (0.965, C_Z, 0.86)]


def metashape(balls, res=0.024):
    mb = bpy.data.metaballs.new('m')
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    for (c, r) in balls:
        e = mb.elements.new()
        e.type = 'BALL'
        e.co = c
        e.radius = r
        e.stiffness = 2.0
    ob = bpy.data.objects.new('m', mb)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(ev)
    v = [tuple(x.co) for x in me.vertices]
    f = [tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(ob)
    return M(v, f)


def flatten(mesh, pt, nrm):
    pt = Vector(pt)
    nrm = Vector(nrm).normalized()
    out = []
    for p in mesh.v:
        q = Vector(p)
        d = (q - pt).dot(nrm)
        if d > 0:
            q = q - nrm * d
        out.append((q.x, q.y, q.z))
    return M(out, mesh.f)


def shell_mesh():
    K = 1.0 / 0.52
    balls = []
    rt = 0.31 * K * 0.62
    n = int((FK.x - (XL + 0.05)) / 0.04)
    for i in range(n + 1):
        x = XL + 0.05 + (FK.x - (XL + 0.05)) * i / n
        balls.append(((x, 0, 0), rt))
    for ad, ae in zip(ARM_DIR, ARM_END):
        L_ = (ae - FK).length
        m = int(L_ / 0.04)
        for i in range(1, m + 1):
            t = i / m
            p = FK + (ae - FK) * t
            r = (0.31 + (0.21 - 0.31) * smoothstep(t * 1.4)) * K * 0.62
            balls.append(((p.x, p.y, 0), r))
    m = metashape(balls)
    m = flatten(m, (XL, 0, 0), (-1, 0, 0))
    for ad, ae in zip(ARM_DIR, ARM_END):
        m = flatten(m, ae, ad)
    return M([(p[0], p[1], p[2] * ZS) for p in m.v], m.f)


def smooth_mesh(m, it=2):
    nb = [set() for _ in m.v]
    for f in m.f:
        for i in range(len(f)):
            nb[f[i]].add(f[(i + 1) % len(f)])
            nb[f[i]].add(f[i - 1])
    v = [Vector(p) for p in m.v]
    for _ in range(it):
        nv = []
        for i, p in enumerate(v):
            if not nb[i]:
                nv.append(p)
                continue
            c = sum((v[j] for j in nb[i]), Vector()) / len(nb[i])
            nv.append(p * 0.5 + c * 0.5)
        v = nv
    return M([(p.x, p.y, p.z) for p in v], m.f)


FIB = [(y, z) for y in (-0.15, -0.05, 0.05, 0.15) for z in (-0.075, 0.075)]


def fibril_path(y0, z0):
    sg = 1 if y0 > 0 else -1
    ai = 0 if sg > 0 else 1
    dy = y0 - sg * 0.10
    u = ARM_DIR[ai]
    ae = ARM_END[ai]
    xe = ae.x - dy * u.y / u.x - 0.03
    xs = XL + 0.02
    pts = []
    n = 400
    for i in range(n + 1):
        x = xs + (xe - xs) * i / n
        w = smoothstep((x - (FK.x - 0.15)) / 0.45)
        yt = sg * TAN * max(0.0, x - FK.x) + dy
        y = y0 + (yt - y0) * w
        z = z0 * (1 - 0.0 * w)
        push = 0.0
        for (nx, nh) in NUC:
            push += 0.105 * math.exp(-((x - nx) / (nh * 1.1)) ** 2)
        r = math.hypot(y0, z0)
        wy = 1 - w
        y += (y0 / r) * push * wy
        z += (z0 / r) * push
        pts.append((x, y, z))
    return pts


def arc(pts):
    s = [0.0]
    for i in range(1, len(pts)):
        s.append(s[-1] + (Vector(pts[i]) - Vector(pts[i - 1])).length)
    return s


def at(pts, cum, s):
    lo, hi = 0, len(cum) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if cum[mid] <= s:
            lo = mid
        else:
            hi = mid
    t = (s - cum[lo]) / max(1e-9, cum[hi] - cum[lo])
    a = Vector(pts[lo])
    b = Vector(pts[hi])
    return a + (b - a) * t


def banded_tube(pts, rad, sides=10):
    cum = arc(pts)
    total = cum[-1]
    rp = []
    rc = []
    rr = []
    j = 0
    while j * PERIOD < total:
        for (fr, col, rm) in BREAK:
            s = (j + fr) * PERIOD
            if s <= total - 0.002:
                rp.append(tuple(at(pts, cum, s)))
                rc.append(col)
                rr.append(rad * rm)
        j += 1
    rp.append(tuple(at(pts, cum, total)))
    rc.append(C_Z)
    rr.append(rad * 0.86)
    m = tube(rp, rr, sides)
    cols = []
    for c in rc:
        cols.extend([c] * sides)
    cols.extend([rc[0], rc[-1]])
    return m, cols, rp


FIB_PATHS = [fibril_path(y, z) for (y, z) in FIB]


def myofibril():
    items = []
    for pth in FIB_PATHS:
        m, cols, _ = banded_tube(pth, FR)
        items.append((m, cols))
    return merge(items)


def nucleus(i):
    cx, hl = NUC[i]
    b = Blob((cx, 0, 0), (hl * 1.3, 0.135, 0.11), (0, 0, 0), wob=0.07, seed=20 + i, freq=1.6).mesh(14)
    return merge([(b, lambda p: mix('#8a5bff', '#c3a6ff', smoothstep((p[2] + 0.085) / 0.17)))])


def mito_shape(c, length, r, rot, seed):
    r2 = random.Random(seed)
    pts = []
    rad = []
    n = 9
    for i in range(n + 1):
        t = i / n - 0.5
        pts.append((t * length, 0.012 * math.sin(i * 0.9 + seed), 0.008 * math.cos(i * 0.7)))
        rad.append(r * math.sqrt(max(0.02, 1 - (2 * t) ** 2)) ** 0.8 + 0.002)
    m = tube(pts, rad, 10)
    cols = []
    for i in range(n + 1):
        band = 0.5 + 0.5 * math.sin(i * 2.6)
        cols.extend([mix('#ff7a1a', '#ffc15e', band * 0.7)] * 10)
    cols.extend([mix('#ff7a1a', '#ffc15e', 0.3)] * 2)
    m = m.xf(c, (0, 0, rot))
    return m, cols


def mitochondria():
    items = []
    k = 0
    lines = [(-0.10, 0.0), (0.0, 0.0), (0.10, 0.0), (-0.235, 0.0), (0.235, 0.0), (-0.11, 0.17), (0.11, 0.17), (-0.11, -0.17), (0.11, -0.17)]
    for (y, z) in lines:
        x = XL + 0.12 + rnd.uniform(0, 0.08)
        while x < FK.x - 0.12:
            ln = rnd.uniform(0.09, 0.14)
            clear = True
            for (nx, nh) in NUC:
                if abs(y) < 0.2 and abs(z) < 0.12 and (x + ln / 2 > nx - nh - 0.04) and (x - ln / 2 < nx + nh + 0.04):
                    clear = False
            if clear:
                m, c = mito_shape((x, y + rnd.uniform(-0.01, 0.01), z), ln, 0.036, rnd.uniform(-0.15, 0.15), k)
                items.append((m, c))
                k += 1
            x += ln + rnd.uniform(0.05, 0.13)
    for ai in range(2):
        sg = 1 if ai == 0 else -1
        for t in (0.25, 0.5, 0.75):
            p = FK + (ARM_END[ai] - FK) * t
            ang = math.atan2(ARM_DIR[ai].y, ARM_DIR[ai].x)
            for dyy in (0.0,):
                m, c = mito_shape((p.x, p.y, 0), 0.11, 0.028, ang, k)
                items.append((m, c))
                k += 1
    return merge(items)


def circle_pts(c, r_y, r_z, n=18):
    return [(c[0], c[1] + r_y * math.cos(2 * math.pi * i / n), c[2] + r_z * math.sin(2 * math.pi * i / n)) for i in range(n)]


def loop_tube(pts, rad, sides=6):
    pp = pts + [pts[0], pts[1]]
    m = tube(pp, rad, sides, cap=False)
    return m


def ttubules():
    items = []
    col = '#27e0ff'
    ry, rz = 0.265, 0.19
    for m_ in range(2, 24, 2):
        x = XL + 0.02 + m_ * PERIOD
        if x > FK.x - 0.12:
            continue
        pts = circle_pts((x, 0, 0), ry, rz, 24)
        items.append((loop_tube(pts, 0.011, 6), col))
        for (yy, zz) in ((ry, 0), (-ry, 0), (0, rz), (0, -rz)):
            a = (x, yy * 0.97, zz * 0.97)
            b = (x, yy * 1.08, zz * 1.08)
            items.append((tube([a, b], 0.011, 6), col))
        near = any(abs(x - nx) < nh + 0.05 for (nx, nh) in NUC)
        if not near:
            items.append((tube([(x, -ry, 0), (x, 0, 0), (x, ry, 0)], 0.009, 6), col))
            for yy in (-0.10, 0.10):
                items.append((tube([(x, yy, -rz * 0.97), (x, yy, 0), (x, yy, rz * 0.97)], 0.009, 6), col))
    return merge(items)


def sr():
    items = []
    col = '#7dff5c'
    for pth in FIB_PATHS:
        cum = arc(pth)
        total = cum[-1]
        j = 0
        while (j + 0.5) * 0.2 < total - 0.05:
            s = (j + 0.5) * 0.2
            c = at(pth, cum, s)
            c2 = at(pth, cum, min(total, s + 0.01))
            t = (c2 - c).normalized()
            tor = torus(FR + 0.011, 0.0055, 14, 5).mat(orient_z(t)).mat(Matrix.Translation(c))
            items.append((tor, col))
            j += 1
        for sg in (-1, 1):
            q = [tuple(at(pth, cum, total * i / 40) + Vector((0, sg * (FR + 0.011), 0))) for i in range(41)]
            items.append((tube(q, 0.0045, 5), col))
        for jj in range(0, int(total / PERIOD), 4):
            s = jj * PERIOD + 0.005
            if s < total - 0.02:
                c = at(pth, cum, s)
                items.append((sphere((0, 0, 0), 1, 2).xf(c, (0, 0, 0), (0.007, FR + 0.006, FR + 0.006)), col))
    return merge(items)


def sarcolemma():
    return shell_mesh()


def disc_surface(rot_z, pos, ry=0.37, rz=0.28, A=0.04, w=0.09, N=64, thick=0.03):
    def h(y, z):
        k = z / w
        f = k - math.floor(k)
        s = smoothstep(f / 0.12)
        return A * (s if math.floor(k) % 2 == 0 else 1 - s)

    def sq(a, b):
        return a * math.sqrt(max(0.0, 1 - b * b / 2)), b * math.sqrt(max(0.0, 1 - a * a / 2))
    v = []
    for i in range(N + 1):
        for j in range(N + 1):
            a = -1 + 2 * i / N
            b = -1 + 2 * j / N
            yy, zz = sq(a, b)
            y = yy * ry
            z = zz * rz
            v.append((h(y, z), y, z))
    top = v
    bot = [(p[0] - thick - A * 0.0, p[1], p[2]) for p in v]
    n1 = (N + 1) ** 2
    f = []
    for i in range(N):
        for j in range(N):
            a = i * (N + 1) + j
            f.append((a, a + N + 1, a + N + 2, a + 1))
            f.append((n1 + a, n1 + a + 1, n1 + a + N + 2, n1 + a + N + 1))
    loop = [(i, 0) for i in range(N)] + [(N, j) for j in range(N)] + [(N - i, N) for i in range(N)] + [(0, N - j) for j in range(N)]
    for k in range(len(loop)):
        a = loop[k][0] * (N + 1) + loop[k][1]
        b = loop[(k + 1) % len(loop)][0] * (N + 1) + loop[(k + 1) % len(loop)][1]
        f.append((a, b, n1 + b, n1 + a))
    m = M(top + bot, f)
    return m, h


def place(m, rot, pos):
    return m.xf(pos, (0, 0, rot))


def disc_defs():
    out = []
    out.append(('a', 0.0, (XL, 0, 0)))
    for ai, nm in ((0, 'b'), (1, 'c')):
        u = ARM_DIR[ai]
        ang = math.atan2(u.y, u.x) + math.pi
        out.append((nm, ang, tuple(ARM_END[ai])))
    return out


DISCS = disc_defs()


def junction_sites(h, ry, rz, w, kind, seed):
    r2 = random.Random(seed)
    sites = []
    tries = 0
    want = 8 if kind == 'gj' else 16
    while len(sites) < want and tries < 600:
        tries += 1
        y = r2.uniform(-ry * 0.8, ry * 0.8)
        z = r2.uniform(-rz * 0.8, rz * 0.8)
        if (y / ry) ** 2 + (z / rz) ** 2 > 0.62:
            continue
        k = z / w
        f = k - math.floor(k)
        if not (0.25 < f < 0.75):
            continue
        sp = 0.1 if kind == 'gj' else 0.07
        if any(math.hypot(y - s[0], z - s[1]) < sp for s in sites):
            continue
        sites.append((y, z))
    return sites


def disc_part(name):
    for (nm, ang, pos) in DISCS:
        if nm == name:
            m, h = disc_surface(ang, pos)
            return place(m, ang, pos)


def gj_part(name):
    for (nm, ang, pos) in DISCS:
        if nm == name:
            m, h = disc_surface(ang, pos)
            items = []
            for (y, z) in junction_sites(h, 0.37, 0.28, 0.09, 'gj', hash(nm) % 1000):
                x0 = h(y, z)
                for (dy, dz) in [(0, 0)] + [(0.04 * math.cos(a * math.pi / 3), 0.04 * math.sin(a * math.pi / 3)) for a in range(6)]:
                    t = torus(0.016, 0.0065, 12, 6).mat(Matrix.Rotation(math.pi / 2, 4, 'Y'))
                    t = t.xf((x0 + 0.006, y + dy, z + dz))
                    items.append((t, '#7df9ff'))
                    items.append((tube([(x0 - 0.034, y + dy, z + dz), (x0 + 0.014, y + dy, z + dz)], 0.0042, 6), '#d8fdff'))
            g, cols = merge(items)
            return place(g, ang, pos), cols


def dm_part(name):
    for (nm, ang, pos) in DISCS:
        if nm == name:
            m, h = disc_surface(ang, pos)
            items = []
            for (y, z) in junction_sites(h, 0.37, 0.28, 0.09, 'dm', hash(nm) % 977 + 5):
                x0 = h(y, z)
                for dx in (0.012, -0.012 - 0.03):
                    b = sphere((0, 0, 0), 1, 3).xf((x0 + dx + 0.0, y, z), (0, 0, 0), (0.009, 0.036, 0.028))
                    items.append((b, '#fff200'))
                items.append((tube([(x0 + 0.02, y, z), (x0 - 0.04, y, z)], 0.0035, 6), '#ffffff'))
            g, cols = merge(items)
            return place(g, ang, pos), cols


def neighbour(name):
    if name == 'a':
        x0 = XL - 0.03
        pts = [(x0 - 0.78 * i / 20, 0, 0) for i in range(21)]
        r0 = 0.31
        dirx = -1.0
    else:
        ai = 0 if name == 'b' else 1
        u = ARM_DIR[ai]
        ae = ARM_END[ai] + u * 0.03
        pts = [(ae.x + u.x * 0.75 * i / 20, ae.y + u.y * 0.75 * i / 20, 0) for i in range(21)]
        r0 = 0.21
    rad = [r0 * (1 - 0.25 * smoothstep((i - 16) / 4.0)) for i in range(21)]
    m = tube(pts, rad, 28)
    m = M([(p[0], p[1], p[2] * ZS) for p in m.v], m.f)
    cols = []
    for i in range(21):
        k = 0.5 + 0.5 * math.sin(i * 1.7)
        cols.extend([mix('#3f9cff', '#8fd0ff', k * 0.6)] * 28)
    cols.extend([lin('#3f9cff')] * 2)
    return m, cols


def dvec(name):
    for (nm, ang, pos) in DISCS:
        if nm == name:
            if nm == 'a':
                return Vector((-0.45, 0, 0.35))
            u = ARM_DIR[0 if nm == 'b' else 1]
            return Vector((u.x * 0.4, u.y * 0.4, 0.35))



def dsc(nm):
    return disc_part(nm)


L.add('myofibril', 'Myofibril', 'contractile', myofibril(), 0, rough=0.35, coat=0.4, emit=0.08, ex=(0, 0, 0), drill='sarcomere')
L.add('nucleus-1', 'Nucleus 1', 'nucleus', nucleus(0), 1, rough=0.35, coat=0.4, ex=(-0.2, 0, 0.8))
L.add('nucleus-2', 'Nucleus 2', 'nucleus', nucleus(1), 1, rough=0.35, coat=0.4, ex=(0.2, 0, 0.8))
L.add('mitochondria', 'Mitochondria', 'energy', mitochondria(), 1, rough=0.35, coat=0.4, emit=0.05, ex=(0, 0.95, 0.2))
L.add('sarcoplasmic-reticulum', 'Sarcoplasmic reticulum', 'membranes', sr(), 1, rough=0.3, coat=0.4, emit=0.1, ex=(0, -0.95, 0.2))
L.add('t-tubules', 'T-tubules', 'membranes', ttubules(), 2, rough=0.25, coat=0.5, emit=0.2, ex=(0, 0, 0.5))
L.add('sarcolemma', 'Sarcolemma', 'membranes', smooth_mesh(sarcolemma(), 1), 3, color='#fff6dc', alpha=0.17, rough=0.12, coat=0.8, emit=0.12, ex=(0, -0.25, 1.5))
for nm in ('a', 'b', 'c'):
    dv = dvec(nm)
    L.add('intercalated-disc-' + nm, 'Intercalated disc ' + nm.upper(), 'junctions', disc_part(nm), 4, color='#ff5cd2', rough=0.3, coat=0.5, ex=tuple(dv))
    L.add('gap-junctions-' + nm, 'Gap junctions ' + nm.upper(), 'junctions', gj_part(nm), 4, parent='intercalated-disc-' + nm, rough=0.25, coat=0.5, emit=0.3, ex=(dv.x, dv.y, dv.z + 0.5))
    L.add('desmosomes-' + nm, 'Desmosomes ' + nm.upper(), 'junctions', dm_part(nm), 4, parent='intercalated-disc-' + nm, rough=0.35, coat=0.3, emit=0.1, ex=(dv.x, dv.y - 0.55, dv.z + 0.1))
    nv = dv * 2.2
    L.add('neighbour-cell-' + nm, 'Neighbouring cell ' + nm.upper(), 'neighbours', neighbour(nm), 5, parent=None, alpha=0.5, rough=0.2, coat=0.6, ex=(nv.x, nv.y, 0.0))
L.finish()
