import os
import sys
import json
import math
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib
import texgen
from lib import hexl, hexc, fbm, Builder

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT_GLB = os.path.join(ROOT, 'app', 'public', 'models', 'solar.glb')
OUT_RAW = os.path.join(HERE, 'parts_raw.json')
TEXW = int(os.environ.get('SOLAR_TEXW', '1024'))

bpy.ops.wm.read_factory_settings(use_empty=True)

SUN_R = 0.16
H0 = SUN_R * 1.18
LINE_SHIFT = 0.0
PARTS = []
TRIS = [0]


def lin4(hexcol, a=1.0):
    c = hexl(hexcol)
    return np.array([c[0], c[1], c[2], a])


def vc_fn(base, alt, freq=4.0, amp=1.0, seed=1):
    cb, ca = hexl(base), hexl(alt)

    def f(D, sgn):
        n = fbm(D * freq, 4, seed)
        t = np.clip((n - 0.5) * 2.6 * amp + 0.5, 0, 1)[..., None]
        c = cb * (1 - t) + ca * t
        return np.concatenate([c, np.ones(c.shape[:-1] + (1,))], -1)
    return f


def add_part(pid, mesh, group, parent, layer, explode, ob=None):
    PARTS.append(dict(id=pid, mesh=mesh, group=group, parent=parent, layer=layer, explode=[round(float(x), 5) for x in explode]))
    if ob is not None:
        TRIS[0] += lib.tri_count(ob)


def to_final(v):
    return np.array([v[0], v[2], -v[1]])


LINE_X = {'sun': -1.35, 'mercury': -1.0, 'venus': -0.76, 'earth': -0.5, 'mars': -0.25, 'jupiter': 0.08, 'saturn': 0.57, 'uranus': 0.97, 'neptune': 1.3}

BODIES = {}


def body(key, name, group, orbit_r, ang, R):
    a = math.radians(ang)
    pos = np.array([orbit_r * math.cos(a), orbit_r * math.sin(a), H0]) if key != 'sun' else np.array([0.0, 0.0, H0])
    BODIES[key] = dict(key=key, name=name, group=group, R=R, pos=pos, orbit_r=orbit_r)
    return BODIES[key]


def line_target(key):
    return np.array([LINE_X[key], H0, 0.0])


def make_layers(b, specs, lf):
    lift_step = lf * b['R'] * (1.0 if b['key'] == 'sun' else 1.6)
    pos = b['pos']
    tgt = line_target(b['key'])
    delta = to_final(tgt) - to_final(pos)
    for k, sp in enumerate(specs):
        r0 = sp['r0'] * b['R']
        r1 = sp['r1'] * b['R']
        nl, na = sp.get('res', (28, 56))
        strip = 0.0
        cap_col = lin4(sp['cap'])
        if 'tex' in sp:
            sw = TEXW // 64
            img_arr = sp['tex'](TEXW, TEXW // 2)
            img_arr = lib.with_strip(img_arr, lib.hexc(sp['cap']), sw)
            img = lib.make_image(b['name'] + '_' + sp['label'], img_arr)
            strip = sw / (TEXW + sw)
            kind = 'tex'
            colfn = lambda D, s: np.ones(D.shape[:-1] + (4,))
            if sp.get('emis_tex'):
                mat = lib.mat_tex(b['name'] + ' ' + sp['label'], img, rough=0.5, emission_tex=True, emis_str=sp['emis_tex'])
            else:
                mat = lib.mat_tex(b['name'] + ' ' + sp['label'], img, rough=sp.get('rough', 0.75), spec=sp.get('spec', 0.3), alpha=sp.get('alpha', 1.0))
        else:
            kind = 'vc'
            colfn = vc_fn(sp['col'], sp.get('alt', sp['col']), sp.get('freq', 4.0), sp.get('amp', 1.0), sp.get('seed', 1))
            mat = lib.mat_vcol(b['name'] + ' ' + sp['label'], rough=sp.get('rough', 0.7), emis=sp.get('emis'), emis_str=sp.get('emis_str', 0.0), alpha=sp.get('alpha', 1.0), spec=sp.get('spec', 0.3))
        bd = lib.shell_mesh(pos, r0, r1, nl, na, True, colfn, cap_col, kind, strip)
        if kind == 'tex':
            bd.C = []
        mesh_name = '%s - %s' % (b['name'], sp['label'])
        ob = lib.build_object(mesh_name, bd, mat)
        lift = sp.get('lift', lift_step * k)
        ex = delta + np.array([0, lift, 0])
        add_part(sp['id'], mesh_name, b['group'], b['key'], sp.get('layer', k), ex, ob)


def L(id_, label, r0, r1, cap, **kw):
    d = dict(id=id_, label=label, r0=r0, r1=r1, cap=cap)
    d.update(kw)
    return d


OUTER_RES = (40, 80)
IN_RES = (28, 56)

# ---------------- Sun
sun = body('sun', 'Sun', 'sun', 0, 0, SUN_R)
make_layers(sun, [
    L('sun-core', 'core', 0.0, 0.25, '#fff4c2', col='#fff2b0', alt='#ffffff', emis='#ffe27a', emis_str=3.2, res=IN_RES, rough=0.4),
    L('sun-radiative-zone', 'radiative zone', 0.25, 0.70, '#ffd048', col='#ffc23a', alt='#ffdd6a', emis='#ffb92e', emis_str=1.7, res=IN_RES, freq=3.0, amp=0.7),
    L('sun-convective-zone', 'convective zone', 0.70, 0.95, '#ff8a22', col='#ff6a14', alt='#ff9a2a', emis='#ff6a14', emis_str=1.5, res=IN_RES, freq=7.0),
    L('sun-photosphere', 'photosphere', 0.95, 1.0, '#ff9a1c', tex=texgen.sun, emis_tex=1.25, res=(56, 112)),
    L('sun-chromosphere', 'chromosphere', 1.0, 1.045, '#ff4f6e', col='#ff4d6a', alt='#ff7a8a', emis='#ff4060', emis_str=1.3, alpha=0.30, res=IN_RES),
    L('sun-corona', 'corona', 1.045, 1.18, '#ffe2b0', col='#ffd9a0', alt='#fff3d8', emis='#ffd090', emis_str=1.1, alpha=0.16, res=(36, 72), freq=5.0),
], 1.15)

# ---------------- Inner planets
mer = body('mercury', 'Mercury', 'inner-planets', 0.24, 40, 0.028)
make_layers(mer, [
    L('mercury-core', 'core', 0.0, 0.72, '#f0b06a', col='#e8a05a', alt='#ffd08a', emis='#d98a40', emis_str=0.8, res=IN_RES),
    L('mercury-mantle', 'mantle', 0.72, 0.93, '#b3623f', col='#a85a3a', alt='#c97a52', res=IN_RES),
    L('mercury-crust', 'crust', 0.93, 1.0, '#8a847d', tex=texgen.mercury, res=OUTER_RES, rough=0.9, spec=0.15),
], 1.1)

ven = body('venus', 'Venus', 'inner-planets', 0.31, 330, 0.046)
make_layers(ven, [
    L('venus-core', 'core', 0.0, 0.5, '#ffc26a', col='#f5b25a', alt='#ffe08a', emis='#e89a3a', emis_str=0.8, res=IN_RES),
    L('venus-mantle', 'mantle', 0.5, 0.93, '#c4572c', col='#b8502a', alt='#e07040', res=IN_RES),
    L('venus-crust', 'crust', 0.93, 1.0, '#7d5a45', col='#8a6248', alt='#5a3c2c', freq=6.0, res=IN_RES, rough=0.9),
    L('venus-atmosphere', 'atmosphere', 1.0, 1.07, '#f3dca0', tex=texgen.venus, res=OUTER_RES, rough=0.8),
], 1.0)

ear = body('earth', 'Earth', 'inner-planets', 0.39, 255, 0.049)
make_layers(ear, [
    L('earth-inner-core', 'inner core', 0.0, 0.19, '#fff0a0', col='#ffe58a', alt='#ffffff', emis='#ffd25a', emis_str=2.5, res=(20, 40)),
    L('earth-outer-core', 'outer core', 0.19, 0.55, '#ff8a30', col='#ff7a22', alt='#ffa040', emis='#ff6a1a', emis_str=1.6, res=IN_RES, freq=5.0),
    L('earth-mantle', 'mantle', 0.55, 0.93, '#d6482a', col='#c8401f', alt='#e8643a', emis='#a02a10', emis_str=0.35, res=IN_RES, freq=4.0),
    L('earth-crust', 'crust and oceans', 0.93, 1.0, '#6a4a3a', tex=texgen.earth, res=OUTER_RES, rough=0.55),
    L('earth-atmosphere', 'atmosphere', 1.0, 1.06, '#cfe6ff', col='#5aa8ff', alt='#d8ecff', alpha=0.17, res=OUTER_RES, rough=0.3, freq=3.5, amp=1.2),
], 1.0)

mar = body('mars', 'Mars', 'inner-planets', 0.47, 205, 0.036)
make_layers(mar, [
    L('mars-core', 'core', 0.0, 0.5, '#ffc070', col='#f2b060', alt='#ffdca0', emis='#d98a3a', emis_str=0.7, res=IN_RES),
    L('mars-mantle', 'mantle', 0.5, 0.92, '#b24a2a', col='#a8442a', alt='#d0653a', res=IN_RES),
    L('mars-crust', 'crust', 0.92, 1.0, '#7a3a24', tex=texgen.mars, res=OUTER_RES, rough=0.9, spec=0.15),
], 1.0)

# ---------------- Outer planets
jup = body('jupiter', 'Jupiter', 'outer-planets', 0.70, 305, 0.108)
make_layers(jup, [
    L('jupiter-core', 'core', 0.0, 0.2, '#e0e4f0', col='#c8cede', alt='#f0f2fa', emis='#9aa6d0', emis_str=0.6, res=(20, 40)),
    L('jupiter-metallic-hydrogen', 'metallic hydrogen layer', 0.2, 0.78, '#8fb0ff', col='#7a9cff', alt='#b4caff', emis='#5a82ff', emis_str=1.1, res=IN_RES, freq=4.0),
    L('jupiter-molecular-hydrogen', 'molecular hydrogen layer', 0.78, 0.95, '#f4c08a', col='#eab07a', alt='#fbd9ae', res=IN_RES, freq=5.0),
    L('jupiter-atmosphere', 'cloud-top atmosphere', 0.95, 1.0, '#efe0c0', tex=texgen.jupiter, res=(48, 96), rough=0.6),
], 0.9)

sat = body('saturn', 'Saturn', 'outer-planets', 0.80, 225, 0.092)
make_layers(sat, [
    L('saturn-core', 'core', 0.0, 0.2, '#e0e4f0', col='#c8cede', alt='#f0f2fa', emis='#9aa6d0', emis_str=0.6, res=(20, 40)),
    L('saturn-metallic-hydrogen', 'metallic hydrogen layer', 0.2, 0.6, '#8fb0ff', col='#7a9cff', alt='#b4caff', emis='#5a82ff', emis_str=1.1, res=IN_RES),
    L('saturn-molecular-hydrogen', 'molecular hydrogen layer', 0.6, 0.94, '#f5dca0', col='#ecd08e', alt='#fbeab8', res=IN_RES),
    L('saturn-atmosphere', 'cloud-top atmosphere', 0.94, 1.0, '#ecd9a6', tex=texgen.saturn, res=OUTER_RES, rough=0.6),
], 0.95)

ura = body('uranus', 'Uranus', 'outer-planets', 0.88, 20, 0.062)
make_layers(ura, [
    L('uranus-core', 'rocky core', 0.0, 0.25, '#e8eaf0', col='#d0d4e0', alt='#f4f6fc', emis='#a0b0d0', emis_str=0.5, res=(20, 40)),
    L('uranus-icy-mantle', 'icy mantle', 0.25, 0.8, '#55c0e8', col='#42b0dc', alt='#7ad4f4', emis='#2a90c0', emis_str=0.6, res=IN_RES),
    L('uranus-atmosphere', 'atmosphere', 0.8, 1.0, '#9fe5ea', tex=texgen.uranus, res=OUTER_RES, rough=0.5),
], 1.0)

nep = body('neptune', 'Neptune', 'outer-planets', 0.945, 280, 0.055)
make_layers(nep, [
    L('neptune-core', 'rocky core', 0.0, 0.25, '#e8eaf0', col='#d0d4e0', alt='#f4f6fc', emis='#a0b0d0', emis_str=0.5, res=(20, 40)),
    L('neptune-icy-mantle', 'icy mantle', 0.25, 0.8, '#3a8cf0', col='#2a78e0', alt='#58a0ff', emis='#1a58c8', emis_str=0.7, res=IN_RES),
    L('neptune-atmosphere', 'atmosphere', 0.8, 1.0, '#4a7cf0', tex=texgen.neptune, res=OUTER_RES, rough=0.5),
], 1.0)


def make_ring(name, pid, b, rin, rout, cols, nrad, alpha, seed, layer, group):
    pos = b['pos']
    tgt = line_target(b['key'])
    delta = to_final(tgt) - to_final(pos)
    naz = 192
    ph = np.linspace(0, 2 * math.pi, naz + 1)
    rr = np.linspace(rin, rout, nrad + 1)
    PH, RR = np.meshgrid(ph, rr, indexing='ij')
    out = Builder()
    stri = fbm(np.stack([RR / 0.006, np.zeros_like(RR), np.zeros_like(RR) + seed], -1), 4, seed) 
    stri2 = fbm(np.stack([RR / 0.0015, PH * 0.01, np.zeros_like(RR) + seed], -1), 3, seed + 5)
    t = np.clip(0.5 + (stri - 0.5) * 1.8 + (stri2 - 0.5) * 0.6, 0, 1)[..., None]
    c0, c1 = hexl(cols[0]), hexl(cols[1])
    C = c0 * (1 - t) + c1 * t
    C = np.concatenate([C, np.ones(C.shape[:-1] + (1,))], -1)
    for z, sg in ((0.0007, 1), (-0.0007, -1)):
        P = np.stack([pos[0] + RR * np.cos(PH), pos[1] + RR * np.sin(PH), pos[2] + np.zeros_like(RR) + z], -1)
        N = np.broadcast_to(np.array([0, 0, sg], dtype=float), P.shape).copy()
        out.patch(P, N, np.zeros(P.shape[:2] + (2,)), C, (lambda c, s=sg: np.array([0, 0, s], dtype=float)))
    mat = lib.mat_vcol(name, rough=0.8, alpha=alpha, spec=0.2)
    ob = lib.build_object(name, out, mat)
    add_part(pid, name, group, b['key'], layer, delta, ob)


make_ring('Saturn - C ring', 'saturn-c-ring', sat, 0.113, 0.133, ('#6a5a48', '#9a8870'), 8, 0.55, 3, 6, 'outer-planets')
make_ring('Saturn - B ring', 'saturn-b-ring', sat, 0.136, 0.169, ('#b69a6c', '#f0dcae'), 16, 1.0, 4, 6, 'outer-planets')
make_ring('Saturn - A ring', 'saturn-a-ring', sat, 0.177, 0.194, ('#a89070', '#e0cca0'), 10, 1.0, 5, 6, 'outer-planets')


# ---------------- Moons
def make_moon(pid, name, host, dist, ang, R, texfn, cap, front_off, tkw=None, rough=0.85):
    h = BODIES[host]
    a = math.radians(ang)
    pos = h['pos'] + np.array([dist * math.cos(a), dist * math.sin(a), 0.0])
    img_arr = texfn(512, 256)
    sw = 8
    img = lib.make_image(name, lib.with_strip(img_arr, hexc(cap), sw))
    strip = sw / (512 + sw)
    mat = lib.mat_tex(name, img, rough=rough, spec=0.2)
    bd = lib.shell_mesh(pos, 0.0, R, 28, 56, False, lambda D, s: np.ones(D.shape[:-1] + (4,)), lin4(cap), 'tex', strip)
    bd.C = []
    ob = lib.build_object(name, bd, mat)
    tgt = np.array([LINE_X[host] + front_off[0], H0, front_off[1]])
    ex = tgt - to_final(pos)
    add_part(pid, name, 'moons', host, 3, ex, ob)


make_moon('moon', 'Moon', 'earth', 0.095, 20, 0.012, lambda W, H: texgen.moon(W, H, 2), '#bdbab6', (0.0, 0.17))
make_moon('io', 'Io', 'jupiter', 0.15, 70, 0.011, lambda W, H: texgen.moon(W, H, 12, '#c8a020', '#f2e070', 0.9, 40), '#e8d060', (-0.2, 0.27))
make_moon('europa', 'Europa', 'jupiter', 0.18, 140, 0.009, lambda W, H: texgen.moon(W, H, 14, '#b8a898', '#f2ede4', 0.3, 30), '#eee8dc', (-0.07, 0.27))
make_moon('ganymede', 'Ganymede', 'jupiter', 0.22, 215, 0.0145, lambda W, H: texgen.moon(W, H, 16, '#6d6258', '#bdb2a4', 0.7, 120), '#a89c8c', (0.07, 0.27))
make_moon('callisto', 'Callisto', 'jupiter', 0.26, 300, 0.013, lambda W, H: texgen.moon(W, H, 18, '#4e4238', '#8e8070', 0.2, 300), '#7e7060', (0.2, 0.27))
make_moon('titan', 'Titan', 'saturn', 0.245, 80, 0.013, lambda W, H: texgen.moon(W, H, 22, '#c88a30', '#e8b45c', 0.0, 6), '#e0a850', (0.0, 0.27), rough=0.6)
make_moon('triton', 'Triton', 'neptune', 0.095, 110, 0.011, lambda W, H: texgen.moon(W, H, 24, '#b0a090', '#f0e0d8', 0.3, 50), '#e8d8d0', (0.0, 0.2))


# ---------------- Orbits and tori
def torus(name, R, r, seg=192, tube=8):
    ph = np.linspace(0, 2 * math.pi, seg + 1)
    th = np.linspace(0, 2 * math.pi, tube + 1)
    PH, TH = np.meshgrid(ph, th, indexing='ij')
    cx = (R + r * np.cos(TH)) * np.cos(PH)
    cy = (R + r * np.cos(TH)) * np.sin(PH)
    cz = r * np.sin(TH)
    P = np.stack([cx, cy, cz + H0], -1)
    Nn = np.stack([np.cos(TH) * np.cos(PH), np.cos(TH) * np.sin(PH), np.sin(TH)], -1)
    b = Builder()
    b.patch(P, Nn, np.zeros(P.shape[:2] + (2,)), np.ones(P.shape[:2] + (4,)), (lambda c, R=R: c - np.array([R * c[0] / max(math.hypot(c[0], c[1]), 1e-9), R * c[1] / max(math.hypot(c[0], c[1]), 1e-9), H0])))
    return b


TOWER = ['mercury', 'venus', 'earth', 'mars', 'belt', 'jupiter', 'saturn', 'uranus', 'neptune', 'kuiper']
TOWER_BASE = 0.12
TOWER_STEP = 0.065
TOWER_Z = -1.15
TOWER_X = 0.0


def tower_ex(key):
    k = TOWER.index(key)
    return np.array([TOWER_X, TOWER_BASE + TOWER_STEP * k, TOWER_Z])


orbit_cols = {'mercury': '#b7b0a8', 'venus': '#f0cf8a', 'earth': '#5aa8ff', 'mars': '#ff7a4a', 'jupiter': '#f0b27a', 'saturn': '#f1dc9a', 'uranus': '#7ee6ee', 'neptune': '#6a8cff'}
for key in ['mercury', 'venus', 'earth', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune']:
    bd = BODIES[key]
    nm = '%s orbit' % bd['name']
    mat = lib.mat_flat(nm, orbit_cols[key], rough=0.5, emis=orbit_cols[key], emis_str=0.9, spec=0.5)
    tb_ = torus(None, bd['orbit_r'], 0.0024)
    tb_.C = []
    ob = lib.build_object(nm, tb_, mat)
    add_part(key + '-orbit', nm, 'orbits', None, 7, tower_ex(key), ob)


# ---------------- Small bodies
def rock_belt(name, pid, rin, rout, n, smin, smax, cols, seed, tkey, layer, thick):
    rng = np.random.default_rng(seed)
    t = (1 + math.sqrt(5)) / 2
    iv = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], dtype=float)
    iv /= np.linalg.norm(iv[0])
    fc = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = []
    F = []
    C = []
    cl = [hexl(c) for c in cols]
    for i in range(n):
        r = rin + (rout - rin) * rng.random() ** 0.9
        a = rng.uniform(0, 2 * math.pi)
        z = rng.normal() * thick
        s = smin + (smax - smin) * rng.random() ** 3
        sc = s * rng.uniform(0.7, 1.3, 3)
        jit = rng.uniform(0.75, 1.15, 12)[:, None]
        q = rng.normal(size=4)
        q /= np.linalg.norm(q)
        w, x, y, zz = q
        Rm = np.array([[1 - 2 * (y * y + zz * zz), 2 * (x * y - w * zz), 2 * (x * zz + w * y)], [2 * (x * y + w * zz), 1 - 2 * (x * x + zz * zz), 2 * (y * zz - w * x)], [2 * (x * zz - w * y), 2 * (y * zz + w * x), 1 - 2 * (x * x + y * y)]])
        pv = (iv * jit * sc) @ Rm.T + np.array([r * math.cos(a), r * math.sin(a), H0 + z])
        c = cl[rng.integers(len(cl))] * rng.uniform(0.7, 1.2)
        o = len(V)
        V.extend(pv)
        C.extend([np.append(c, 1.0)] * 12)
        ctr = pv.mean(0)
        for f in fc:
            tri = pv[list(f)]
            n_ = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            F.append(tuple(o + k for k in (f if np.dot(n_, tri.mean(0) - ctr) >= 0 else f[::-1])))
    b = Builder()
    b.V = [tuple(v) for v in V]
    b.F = F
    b.C = C
    mat = lib.mat_vcol(name, rough=0.85, spec=0.2)
    ob = lib.build_object(name, b, mat, smooth=True, custom_normals=False)
    add_part(pid, name, 'small-bodies', None, layer, tower_ex(tkey), ob)


rock_belt('Asteroid belt', 'asteroid-belt', 0.515, 0.585, 2200, 0.0022, 0.0075, ['#9a8f84', '#7d746c', '#b3a595', '#a08a74', '#6d665f'], 3, 'belt', 5, 0.006)
rock_belt('Kuiper belt', 'kuiper-belt', 1.0, 1.08, 2600, 0.0024, 0.0085, ['#b8d4f0', '#9ab8e0', '#d8e6f8', '#8aa0c8', '#c8d8ee'], 4, 'kuiper', 5, 0.012)

cer_pos = np.array([0.55 * math.cos(math.radians(60)), 0.56 * math.sin(math.radians(60)), H0])
img = lib.make_image('Ceres', lib.with_strip(texgen.moon(512, 256, 31, '#5c5a58', '#a8a5a0', 0.1, 70), hexc('#8a8884'), 8))
mat = lib.mat_tex('Ceres', img, rough=0.9, spec=0.15)
bd = lib.shell_mesh(cer_pos, 0.0, 0.011, 24, 48, False, lambda D, s: np.ones(D.shape[:-1] + (4,)), lin4('#8a8884'), 'tex', 8 / 520)
bd.C = []
ob = lib.build_object('Ceres', bd, mat)
add_part('ceres', 'Ceres', 'small-bodies', None, 4, np.array([-0.17, H0, 0.30]) - to_final(cer_pos), ob)

cpos = np.array([0.72 * math.cos(math.radians(150)), 0.72 * math.sin(math.radians(150)), H0 + 0.03])
cdir = cpos[:2] / np.linalg.norm(cpos[:2])
cn = lib.shell_mesh(cpos, 0.0, 0.0105, 20, 40, False, lambda D, s: (lambda n: np.concatenate([np.repeat(hexl('#40382f')[None, None, :], D.shape[0], 0).repeat(D.shape[1], 1) * (0.5 + n[..., None]), np.ones(D.shape[:2] + (1,))], -1))(fbm(D * 5, 4, 90)), lin4('#40382f'), 'vc', 0)
V = np.array(cn.V)
dv = V - cpos
nz = fbm(dv / 0.0105 * 1.8, 4, 91)
cn.V = [tuple(cpos + dv[i] * (0.75 + 0.5 * nz[i])) for i in range(len(V))]
ob = lib.build_object('Comet - nucleus', cn, lib.mat_vcol('Comet nucleus', rough=0.9, spec=0.2), custom_normals=False)
cex = np.array([-0.17 - 0.36 + 0.0, H0 + 0.0, 0.30]) - to_final(cpos)
cex = np.array([-0.62, H0, 0.30]) - to_final(cpos)
add_part('comet-nucleus', 'Comet - nucleus', 'small-bodies', None, 3, cex, ob)
cb = lib.shell_mesh(cpos, 0.0, 0.03, 24, 48, False, vc_fn('#a8e8ff', '#ffffff', 3, 1, 5), lin4('#a8e8ff'), 'vc', 0)
ob = lib.build_object('Comet - coma', cb, lib.mat_vcol('Comet coma', rough=0.5, emis='#9ee0ff', emis_str=2.0, alpha=0.28), custom_normals=True)
add_part('comet-coma', 'Comet - coma', 'small-bodies', None, 4, cex, ob)


def comet_tail(origin, direction, length, r0):
    seg_l = 14
    seg_a = 24
    ph = np.linspace(0, 2 * math.pi, seg_a + 1)
    tt = np.linspace(0, 1, seg_l + 1)
    d3 = np.array([direction[0], direction[1], 0.0])
    side = np.array([-direction[1], direction[0], 0.0])
    up = np.array([0, 0, 1.0])
    P = np.zeros((seg_l + 1, seg_a + 1, 3))
    N = np.zeros_like(P)
    C = np.zeros(P.shape[:2] + (4,))
    for i, t in enumerate(tt):
        rad = r0 * (1 - t) ** 0.9 + 0.0008
        for j, a in enumerate(ph):
            off = side * math.cos(a) + up * math.sin(a)
            P[i, j] = origin + d3 * (t * length) + off * rad + side * (0.03 * t * t)
            N[i, j] = off
            C[i, j] = np.append(hexl('#bfeaff') * (1 - t) + hexl('#7ab4ff') * t, 1.0)
    b = Builder()
    b.patch(P, N, np.zeros(P.shape[:2] + (2,)), C, (lambda c, o=origin: c - o))
    return b


tb = comet_tail(cpos, cdir, 0.26, 0.026)
ob = lib.build_object('Comet - tail', tb, lib.mat_vcol('Comet tail', rough=0.5, emis='#a8dcff', emis_str=1.4, alpha=0.22))
add_part('comet-tail', 'Comet - tail', 'small-bodies', None, 5, cex, ob)

# ---------------- Body grouping parts
for key, bd in BODIES.items():
    PARTS.append(dict(id=key, mesh='', group=bd['group'], parent=None, layer=0, center=[round(float(x), 5) for x in to_final(bd['pos'])], explode=[round(float(x), 5) for x in (to_final(line_target(key)) - to_final(bd['pos']))]))

bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.data.objects:
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                          export_materials='EXPORT', export_cameras=False, export_lights=False, export_normals=True,
                          export_texcoords=True, export_vertex_color='MATERIAL', export_image_format='JPEG', export_jpeg_quality=86,
                          export_try_sparse_sk=False)
json.dump(dict(parts=PARTS, h0=H0), open(OUT_RAW, 'w'), indent=1)
print('EXPORTED', OUT_GLB, 'tris', TRIS[0], 'parts', len(PARTS))
