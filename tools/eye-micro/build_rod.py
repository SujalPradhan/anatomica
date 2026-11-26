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
from lib import M, Blob, tube, catmull, lathe, grid, orient_z, sphere
from geo import revolve, saucer, noisy, helix_tube, mix
import meta_rod as meta

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT_GLB = os.environ.get('ROD_RAW', os.path.join(HERE, 'build', 'rod_raw.glb'))
OUT_MAN = os.environ.get('ROD_MANIFEST', os.path.join(ROOT, 'app', 'public', 'models', 'rod.manifest.json'))

kit.reset()
rng = random.Random(11)
CUT = ((0, -5, -1), (5, 0, 5))
SIDE = 0.6
DZ = {'os': 0.0, 'cil': 0.22, 'is': 0.44, 'myoid': 0.66, 'nuc': 0.84, 'axon': 1.04, 'term': 1.24}

R_OS = 0.17
os_ctrl = [(0.02, 0.0), (0.11, 0.012), (R_OS, 0.07), (R_OS, 0.4), (R_OS, 0.76), (0.14, 0.86), (0.055, 0.92)]
kit.part('os-plasma-membrane', 'Outer segment membrane', 'outer-segment', 2, [(revolve(os_ctrl, 22, 5), '#bfe7ff')], alpha=0.2, rough=0.2, coat=0.5, solid=0.008, cut=CUT, ex=(SIDE, 0, DZ['os']))

PITCH = 0.0215
GAP_Z = 0.5
disc_ctrl = [(0.0, -0.006), (0.12, -0.006), (R_OS - 0.022, -0.006), (R_OS - 0.008, -0.002), (R_OS - 0.008, 0.002), (R_OS - 0.022, 0.006), (0.12, 0.006), (0.0, 0.006)]
disc_proto = lathe([(max(1e-4, r), z) for r, z in disc_ctrl], 22, True)
discs = []
z = 0.05
while z < 0.8:
    if abs(z - GAP_Z) > 0.06:
        discs.append((disc_proto.xf((0, 0, z)), mix('#2f7dff', '#6cc4ff', (z / 0.8))))
    z += PITCH
kit.part('os-discs', 'Outer segment discs', 'outer-segment', 0, discs, parent='os-plasma-membrane', rough=0.3, coat=0.4, ex=(0, 0, DZ['os']))
print('discs', len(discs))

tilt = Vector((0.42, -0.42, 0.8)).normalized()
Rm = orient_z(tilt)
cen = Vector((0.045, -0.045, GAP_Z))
ex_disc = disc_proto.mat(Matrix.Translation(cen) @ Rm)
kit.part('exposed-disc', 'Exposed disc', 'outer-segment', 0, [(ex_disc, '#7fd0ff')], parent='os-discs', rough=0.3, coat=0.4, ex=(-SIDE * 0.5, 0, DZ['os'] + 0.0))

rh = M()
pts = []
step = 0.033
rr = 0.0
while rr < 0.125:
    n = max(1, int(2 * math.pi * rr / step)) if rr > 0 else 1
    for k in range(n):
        a = 2 * math.pi * k / n + rr * 5
        pts.append((rr * math.cos(a) + rng.uniform(-0.004, 0.004), rr * math.sin(a) + rng.uniform(-0.004, 0.004)))
    rr += step
for (px, py) in pts:
    tl = rng.uniform(0, 6.28)
    for k in range(3):
        a = tl + k * 2.094
        cx, cy = px + 0.0115 * math.cos(a), py + 0.0115 * math.sin(a)
        h = 0.05 + rng.uniform(-0.005, 0.008)
        rh.add(tube([(cx, cy, 0.0), (cx, cy, h * 0.5), (cx, cy, h)], 0.0105, 6))
rho = rh.mat(Matrix.Translation(cen) @ Rm @ Matrix.Translation((0, 0, 0.004)))
kit.part('rhodopsin', 'Rhodopsin', 'outer-segment', 1, [(rho, '#ff5a1f')], parent='exposed-disc', rough=0.25, coat=0.5, ex=(-SIDE * 0.5, 0, DZ['os']))
print('rhodopsin', len(pts))

cil_ctrl = [(0.05, 0.84), (0.05, 0.9), (0.055, 0.96), (0.075, 1.0)]
kit.part('connecting-cilium', 'Connecting cilium', 'connecting-cilium', 2, [(revolve(cil_ctrl, 14, 4), '#9cf0d0')], alpha=0.3, rough=0.25, coat=0.5, solid=0.004, ex=(SIDE * 0.5, 0, DZ['cil']))
ax = M()
for k in range(9):
    a = 2 * math.pi * k / 9
    px, py = 0.03 * math.cos(a), 0.03 * math.sin(a)
    ax.add(tube([(px, py, 0.8), (px, py, 0.9), (px, py, 1.0)], 0.0075, 6))
kit.part('cilium-microtubules', 'Cilium microtubules', 'connecting-cilium', 0, [(ax, '#ffe14d')], parent='connecting-cilium', rough=0.3, ex=(0, 0, DZ['cil']))

is_ctrl = [(0.075, 0.96), (0.15, 1.02), (0.205, 1.1), (0.21, 1.3), (0.205, 1.5), (0.18, 1.62)]
kit.part('is-plasma-membrane', 'Inner segment membrane', 'inner-segment', 2, [(revolve(is_ctrl, 22, 5), '#a9ffc9')], alpha=0.2, rough=0.2, coat=0.5, solid=0.008, cut=CUT, ex=(SIDE, 0, DZ['is']))

mit = []
levels = [(1.12, 1.27), (1.30, 1.45)]
for li, (za, zb) in enumerate(levels):
    for k in range(8):
        a = 2 * math.pi * (k + 0.5 * li) / 8
        rrad = 0.125
        zc = (za + zb) / 2 + rng.uniform(-0.01, 0.01)
        b = Blob((rrad * math.cos(a), rrad * math.sin(a), zc), (0.045, 0.045, 0.085), (0, 0, 0), 0.04, rng.randint(0, 999), 2.0)
        mit.append((b.mesh(7), noisy('#ff7a1f', '#ffb15c', 5, (k, li, 0))))
for k in range(5):
    a = 2 * math.pi * k / 5 + 0.3
    zc = 1.08 + 0.1 * k + rng.uniform(-0.01, 0.01)
    b = Blob((0.045 * math.cos(a), 0.045 * math.sin(a), zc), (0.04, 0.04, 0.08), (0, 0, 0), 0.04, rng.randint(0, 999), 2.0)
    mit.append((b.mesh(7), noisy('#ff7a1f', '#ffb15c', 5, (k, 9, 0))))
b = Blob((0.0, 0.0, 1.52), (0.04, 0.04, 0.07), (0, 0, 0), 0.04, 5, 2.0)
mit.append((b.mesh(7), '#ff9a3d'))
kit.part('mitochondria', 'Mitochondria', 'inner-segment', 0, mit, parent='is-plasma-membrane', rough=0.35, coat=0.4, ex=(0, 0, DZ['is']))

gol = M()
for i in range(5):
    s = saucer(0.105 - 0.004 * i, 0.03)
    gol.add(s.xf((0, 0, (i - 2) * 0.03)))
gol_m = gol.mat(Matrix.Translation((0.03, -0.03, 1.74)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(30), 4, 'Z'))
gp = kit.part('golgi-apparatus', 'Golgi apparatus', 'inner-segment', 0, [(gol_m, '#ff5ca8')], parent='is-plasma-membrane', rough=0.35, coat=0.35, solid=0.008, ex=(0, 0, DZ['myoid']))

er = M()
for k in range(4):
    h = helix_tube(0.1 + 0.01 * (k % 2), 1.64, 1.86, 1.6, k * 1.57, 0.0105, 6, 36)
    er.add(h)
for k in range(2):
    def fn(u, v, k=k):
        a = 0.7 + k * 3.0 + u * 1.5
        r = 0.1 + 0.015 * math.sin(v * 9 + k)
        return (r * math.cos(a), r * math.sin(a), 1.64 + v * 0.22)
    er.add(grid(fn, 12, 14))
er_m = er
kit.part('endoplasmic-reticulum', 'Endoplasmic reticulum', 'inner-segment', 0, [(er_m, '#2fe0c4')], parent='is-plasma-membrane', rough=0.35, coat=0.3, ex=(0, 0, DZ['myoid']))

cb_ctrl = [(0.18, 1.6), (0.17, 1.72), (0.185, 1.86), (0.205, 2.0), (0.205, 2.18), (0.14, 2.3), (0.045, 2.38)]
kit.part('cell-body-membrane', 'Cell body membrane', 'cell-body', 2, [(revolve(cb_ctrl, 22, 5), '#c9b8ff')], alpha=0.2, rough=0.2, coat=0.5, solid=0.008, cut=CUT, ex=(SIDE, 0, DZ['nuc']))

nuc = Blob((0, 0, 2.1), (0.165, 0.165, 0.2), (0, 0, 0), 0.04, 3, 2.2, 2.0, 0.02).mesh(16)
kit.part('nucleus', 'Nucleus', 'cell-body', 0, [(nuc, noisy('#6d4bff', '#c3acff', 7, (3, 1, 2)))], parent='cell-body-membrane', rough=0.4, coat=0.2, ex=(0, 0, DZ['nuc']))

axp = catmull([(0, 0, 2.3), (0.004, 0, 2.4), (0.0, 0.004, 2.5), (0, 0, 2.62)], 6)
kit.part('axon', 'Axon', 'synaptic', 0, [(tube(axp, 0.032, 8), '#ffe06a')], rough=0.35, coat=0.3, ex=(0, 0, DZ['axon']))

sph = Blob((0, 0, 2.7), (0.15, 0.15, 0.115), (0, 0, 0), 0.015, 2, 1.8).mesh(16)
kit.part('spherule', 'Spherule', 'synaptic', 2, [(sph, '#ff9ec4')], alpha=0.22, rough=0.2, coat=0.5, solid=0.008, cut=CUT, ex=(SIDE, 0, DZ['term']))


def rib(u, v):
    x = (u - 0.5) * 0.2
    zz = 2.6 + 0.1 * (1 - (2 * u - 1) ** 2) ** 0.5 * 0.9 + v * 0.045
    return (x, 0.0, zz)


ribbon = grid(rib, 16, 3)
kit.part('synaptic-ribbon', 'Synaptic ribbon', 'synaptic', 0, [(ribbon, '#fff27a')], parent='spherule', rough=0.3, coat=0.4, solid=0.014, ex=(0, 0, DZ['term']))

ves = []
for k in range(14):
    u = (k + 0.5) / 14
    x = (u - 0.5) * 0.2
    zz = 2.6 + 0.1 * (1 - (2 * u - 1) ** 2) ** 0.5 * 0.9
    for side in (-1, 1):
        ves.append(sphere((x, side * 0.032, zz + 0.02), 0.0145, 3))
for k in range(34):
    for _ in range(40):
        p = Vector((rng.uniform(-0.13, 0.13), rng.uniform(-0.13, 0.13), rng.uniform(2.6, 2.8)))
        if (p.x / 0.12) ** 2 + (p.y / 0.12) ** 2 + ((p.z - 2.7) / 0.085) ** 2 < 1 and abs(p.y) > 0.05 or (abs(p.x) > 0.11 and False):
            ves.append(sphere(p, 0.0145, 3))
            break
kit.part('synaptic-vesicles', 'Synaptic vesicles', 'synaptic', 0, [(v, '#4cd8ff') for v in ves], parent='spherule', rough=0.25, coat=0.5, ex=(0, 0, DZ['term']))

kit.finish('rod', 'Rod photoreceptor', 'About 2 µm wide and 100 µm long', 'retina', meta.GROUPS, meta.D, OUT_GLB, OUT_MAN)
