import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

rng = random.Random(12)
K = 1.65
XO = 0.2
SR = 0.2
SC = Vector((0, 0, 0))
CUT = ((0.0, -5, -5), (5, 0.0, 5))

GROUPS = [
    {'id': 'cell-body', 'name': 'Cell body', 'color': '#5ec8ff', 'description': 'The soma, or cell body, contains the nucleus and most of the cell\'s organelles. It is shown cut open so the inside is visible.'},
    {'id': 'nucleus', 'name': 'Nucleus', 'color': '#9b7bff', 'description': 'The nucleus holds the neuron\'s DNA and directs the cell\'s activities.'},
    {'id': 'organelles', 'name': 'Organelles', 'color': '#ffb02e', 'description': 'Organelles in the cell body: rough endoplasmic reticulum (Nissl bodies), the Golgi apparatus and mitochondria.'},
    {'id': 'dendrites', 'name': 'Dendrites', 'color': '#38b6ff', 'description': 'Branching extensions that receive signals from other neurons, and the small spines that carry many of the receiving synapses.'},
    {'id': 'axon', 'name': 'Axon', 'color': '#3fd6c0', 'description': 'The single long process that carries signals away from the cell body, from the axon hillock to the axon terminals.'},
    {'id': 'myelin', 'name': 'Myelin and glia', 'color': '#ffe9a8', 'description': 'Myelin sheath segments, the nodes of Ranvier between them, and the oligodendrocyte that makes myelin in the central nervous system.'},
]

L = Level('neuron', 'Neuron', 'cortex', 'Cell body about 20 µm across; axon length shortened and not to scale', GROUPS, 2.6)

soma = Blob(SC, (SR, SR * 0.97, SR * 0.98), (0, 0, 0), 0.025, 3, 1.5).shell(0.008, 20)
soma = bcut(soma, *CUT)
L.part('soma', 'Soma (cell body)', 'cell-body', soma.xf((0, 0, 0), (0, 0, 0), (K, K, K)), '#5ec8ff', 3, 'The cell body of the neuron. It contains the nucleus and the organelles that keep the cell alive and make its proteins.', ['Also called the soma or perikaryon', 'Dendrites and the axon extend from it'], alpha=0.3, rough=0.25, coat=0.5, ex=(0, 0.35, 0))

N = Blob((-0.015, 0.02, 0.005), (0.092, 0.09, 0.09), (0, 0, 0), 0.02, 5, 1.4)
nuc = bcut(N.shell(0.006, 18), (-0.015, -5, -5), (5, 0.02, 5))
L.part('nucleus', 'Nucleus', 'nucleus', nuc.xf((0, 0, 0), (0, 0, 0), (K, K, K)), '#9b7bff', 1, 'The nucleus stores the neuron\'s DNA. It is surrounded by a double-membrane nuclear envelope and is shown cut open.', ['Surrounded by a double-membrane nuclear envelope'], alpha=0.6, rough=0.3, coat=0.4, ex=(0.0, -0.9, -0.8))

nl = Blob((-0.03, 0.045, 0.0), (0.03, 0.03, 0.03), (0, 0, 0), 0.07, 9, 2.4).mesh(12)
L.part('nucleolus', 'Nucleolus', 'nucleus', nl.xf((0, 0, 0), (0, 0, 0), (K, K, K)), '#ff4fa3', 0, 'A dense region inside the nucleus where ribosomal RNA is made and ribosome parts are assembled.', ['Has no membrane around it'], parent='nucleus', emit=0.35, ex=(0.0, -1.35, -0.8))


def in_front(rr, lo=0.09, hi=0.15, tries=300):
    for _ in range(tries):
        d = Vector((rng.uniform(0.0, 1), rng.uniform(-1, 0.0), rng.uniform(-1, 1)))
        if d.length < 0.3:
            continue
        p = d.normalized() * rng.uniform(lo, hi)
        return p
    return Vector((0.1, -0.1, 0))


nis = CM()
for k in range(6):
    c = in_front(0, 0.12, 0.155)
    piece = CM()
    for j in range(4):
        piece.add(Blob((0, 0, j * 0.012 - 0.018), (0.027, 0.027, 0.0055), (0, 0, 0), 0.05, k * 5 + j, 2.5).mesh(6), '#3d78ff')
        for q in range(5):
            a = rng.uniform(0, 6.28)
            r2 = rng.uniform(0.0, 0.03)
            piece.add(sphere((math.cos(a) * r2, math.sin(a) * r2, j * 0.012 - 0.018 + 0.0085), 0.0042, 2), '#c8d8ff')
    mt = orient_z(c)
    mt.translation = c
    mp = piece.mat(mt)
    o = CM()
    o.v, o.f, o.c = mp.v, mp.f, list(piece.c)
    nis.add(o)
L.part('nissl-bodies', 'Nissl bodies (rough ER)', 'organelles', put(nis, (0, 0, 0), K), '#3d78ff', 2, 'Clusters of rough endoplasmic reticulum, flattened membrane sacs studded with ribosomes. They make proteins for the neuron and stain darkly in tissue sections.', ['Rough ER is covered with ribosomes', 'Found in the cell body and the bases of dendrites'], emit=0.2, rough=0.4, ex=(-0.75, -0.9, -0.7))

gol = CM()
gc = Vector((0.08, -0.09, -0.07))
for j in range(5):
    sac = Blob((0, 0, 0), (0.07 - j * 0.004, 0.045, 0.006), (0, 0, 0), 0.04, 30 + j, 2.0).mesh(8)
    sac = M([(v[0], v[1], v[2] - 3.2 * v[0] * v[0] + j * 0.015) for v in sac.v], sac.f)
    gol.add(sac, '#ffc23d')
mt = Euler((0.3, 0.9, 0.5), 'XYZ').to_matrix().to_4x4()
mt.translation = gc
g2 = gol.mat(mt)
go = CM()
go.v, go.f, go.c = g2.v, g2.f, list(gol.c)
L.part('golgi-apparatus', 'Golgi apparatus', 'organelles', put(go, (0, 0, 0), K), '#ffc23d', 2, 'A stack of flattened membrane sacs that modifies, sorts and packages proteins made in the rough ER before they are sent on in vesicles.', ['Works closely with the rough ER'], emit=0.2, ex=(0.75, -0.9, -0.8))

mi = CM()
for k in range(8):
    c = in_front(0, 0.11, 0.16)
    b = Blob((0, 0, 0), (0.04, 0.0165, 0.0165), (0, 0, 0), 0.06, 40 + k, 2.2).mesh(7)
    mt = Euler((rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)), 'XYZ').to_matrix().to_4x4()
    mt.translation = c
    mm = b.mat(mt)
    o = CM()
    o.v, o.f = mm.v, mm.f
    o.c = [hex_lin('#ff6a3d')] * len(mm.v)
    mi.add(o)
L.part('mitochondria', 'Mitochondria', 'organelles', put(mi, (0, 0, 0), K), '#ff6a3d', 2, 'Organelles that release usable energy as ATP from nutrients. Neurons need a great deal of ATP, for example to restore ion gradients after signalling.', ['Often called the powerhouses of the cell'], emit=0.15, ex=(0.3, -0.9, 0.9))


def surf(d, r=SR * K - 0.05):
    return Vector(d).normalized() * r


sp = []
dd = CM()
roots = [((-1, 0.0, 0.55), 0.46), ((-1, 0.45, -0.35), 0.44), ((-0.35, 0.0, 1), 0.38), ((-0.4, -0.4, -1), 0.4), ((-1, -0.5, 0.0), 0.42), ((-0.2, 0.7, 0.8), 0.32)]
for d, ln in roots:
    t = branch_tree(rng, surf(d), Vector(d), ln, 0.065, 2, 0.5, sp, 7, 0.007, (-0.4, 0, 0), 0.25)
    dd.add(t, '#38b6ff')
L.part('dendrites', 'Dendrites', 'dendrites', dd, '#38b6ff', 4, 'Branching extensions of the neuron that receive signals from other neurons and carry them towards the cell body. More branches give more places to receive input.', ['Receive input; the axon sends output', 'Branch repeatedly'], rough=0.3, coat=0.4, emit=0.12, ex=(-0.9, 0.3, 0.15))

ss = CM()
for (q, s, rr) in sp:
    ss.add(spine_mesh(q, s, rr, 0.03), '#cfe4ff')
L.part('dendritic-spines', 'Dendritic spines', 'dendrites', ss, '#cfe4ff', 4, 'Tiny protrusions from the surface of a dendrite. Each spine commonly receives the signal from one incoming axon terminal at a synapse.', ['Found on many dendrites in the cortex'], parent='dendrites', rough=0.3, emit=0.2, ex=(-0.9, -0.45, 0.15))

AX = 0.03


def az(x):
    return 0.035 * math.sin(2.2 * x)


hp = [(0.28 + 0.026 * i, 0, 0) for i in range(8)]
hr = [0.032 + 0.045 * math.exp(-i / 7 * 4.5) for i in range(8)]
L.part('axon-hillock', 'Axon hillock', 'axon', tube(hp, hr, 12), '#7fe8ff', 3, 'The cone-shaped region of the cell body where the axon begins. Action potentials are normally initiated here, at the start of the axon.', ['Marks the transition from cell body to axon'], rough=0.3, coat=0.4, emit=0.15, ex=(0.1, 0, 0.35))

xs = [0.42 + 0.04 * i for i in range(46)]
L.part('axon', 'Axon', 'axon', tube([(x, 0, az(x)) for x in xs], AX, 10), '#3fd6c0', 4, 'The long, thin process that carries action potentials away from the cell body towards other cells.', ['A neuron has one axon', 'Can be very long compared with the cell body'], rough=0.3, coat=0.4, emit=0.12, ex=(0, 0, -0.05))

SEG = [(0.75, 1.03), (1.08, 1.36), (1.41, 1.69), (1.74, 2.02)]
for i, (a, b) in enumerate(SEG):
    n = 14
    pts = [(a + (b - a) * j / (n - 1), 0, az(a + (b - a) * j / (n - 1))) for j in range(n)]
    rad = [0.078 * (1 - 0.5 * abs(2 * j / (n - 1) - 1) ** 8) for j in range(n)]
    L.part('myelin-sheath-%d' % (i + 1), 'Myelin sheath segment %d' % (i + 1), 'myelin', tube(pts, rad, 14), '#fff4c9', 5, 'A segment of the fatty myelin sheath wrapped around the axon. Myelin insulates the axon and makes signals travel faster.', ['In the central nervous system, myelin is made by oligodendrocytes', 'Gaps between segments are the nodes of Ranvier'], alpha=0.78, emit=0.3, rough=0.25, coat=0.5, ex=(-0.12 + 0.1 * i, 0, 0.65))

nr = CM()
for i in range(3):
    x0 = SEG[i][1]
    x1 = SEG[i + 1][0]
    n = 8
    pts = [(x0 - 0.004 + (x1 - x0 + 0.008) * j / (n - 1), 0, az(x0 + (x1 - x0) * j / (n - 1))) for j in range(n)]
    rad = [AX + 0.011 + 0.01 * math.sin(math.pi * j / (n - 1)) for j in range(n)]
    nr.add(tube(pts, rad, 12), '#b6ff3d')
L.part('nodes-of-ranvier', 'Nodes of Ranvier', 'myelin', nr, '#b6ff3d', 5, 'The short gaps between myelin segments where the axon membrane is exposed. Action potentials appear to jump from node to node, which speeds up conduction.', ['This jumping conduction is called saltatory conduction'], emit=0.3, rough=0.3, ex=(0, -0.4, 0.3))

oc = Vector((1.22, 0.0, -0.42))
oc2 = CM()
oc2.add(Blob(oc, (0.075, 0.07, 0.07), (0, 0, 0), 0.05, 6, 2.0).mesh(10), '#ff9a3c')
a0, a1 = SEG[1]


def wrap(u, v):
    ang = -1.3 + v * 3.7
    x = a0 + 0.01 + (a1 - a0 - 0.02) * u
    r = 0.086 + 0.0
    return (x, r * math.sin(ang), az(x) + r * -math.cos(ang))


oc2.add(grid(wrap, 8, 16).flip(), '#ffb56b')
oc2.add(grid(wrap, 8, 16), '#ffb56b')
base = Vector((1.22, 0, -0.32))
oc2.add(taper_tube([base, Vector((1.22, 0.0, -0.24)), Vector((1.22, 0.0, -0.14)), Vector((1.22, -0.0, -0.08))], 0.026, 0.012, 7, 4), '#ff9a3c')
for d, ln in [((0.9, 0.3, -0.3), 0.25), ((-0.9, 0.2, -0.3), 0.25), ((0.3, 0.9, -0.5), 0.2)]:
    st = oc + Vector(d).normalized() * 0.07
    oc2.add(taper_tube([st, st + Vector(d).normalized() * ln * 0.5, st + Vector(d).normalized() * ln], 0.018, 0.008, 6, 4), '#ff9a3c')
    oc2.add(Blob(st + Vector(d).normalized() * ln, (0.035, 0.035, 0.008), (0, 0, 0)).mesh(4), '#ffb56b')
L.part('oligodendrocyte', 'Oligodendrocyte', 'myelin', oc2, '#ff9a3c', 6, 'A glial cell of the central nervous system that makes myelin. Its flattened process wraps around a stretch of axon, and one cell can myelinate segments of several axons.', ['Schwann cells do this job in the peripheral nervous system'], rough=0.35, coat=0.3, emit=0.2, ex=(0.0, 0.5, -0.75))

tm = CM()
T0 = Vector((2.1, 0, az(2.1)))
tm.add(tube([(2.02, 0, az(2.02)), tuple(T0)], AX, 10), '#ff5fa8')
for k, (dy, dz, ln) in enumerate([(0.22, 0.2, 0.35), (-0.2, 0.22, 0.4), (0.18, -0.22, 0.42), (-0.2, -0.2, 0.36), (0.0, 0.02, 0.5)]):
    e = T0 + Vector((ln, dy, dz))
    mid = T0 + Vector((ln * 0.55, dy * 0.5, dz * 0.5 + 0.02))
    tm.add(taper_tube([T0, mid, e], AX * 0.8, AX * 0.45, 8, 5), '#ff7dbb')
    tm.add(Blob(e + Vector((0.03, 0, 0)), (0.06, 0.05, 0.05), (0, 0, 0), 0.05, 50 + k, 2.0).mesh(8), '#ff5fa8')
    if k < 4:
        e2 = e + Vector((0.12, dy * 0.4, dz * 0.4))
        tm.add(taper_tube([e, (e + e2) / 2, e2], AX * 0.4, AX * 0.3, 6, 3), '#ff7dbb')
        tm.add(Blob(e2 + Vector((0.02, 0, 0)), (0.038, 0.034, 0.034), (0, 0, 0), 0.05, 70 + k, 2.0).mesh(6), '#ff5fa8')
L.part('axon-terminal', 'Axon terminal', 'axon', tm, '#ff5fa8', 4, 'The branched end of the axon, swollen into terminal boutons. Each bouton can release neurotransmitter onto another cell at a synapse.', ['Also called a synaptic terminal', 'Contains vesicles filled with neurotransmitter'], emit=0.35, rough=0.3, coat=0.4, ex=(0.6, 0, 0.3), drill='synapse')

L.finalize('neuron')
