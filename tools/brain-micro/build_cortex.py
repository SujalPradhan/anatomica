import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

rng = random.Random(4)
HX, HY = 1.1, 0.5
LAY = [('wm', 0.0, 0.22), ('vi', 0.22, 0.44), ('v', 0.44, 0.70), ('iv', 0.70, 0.84), ('iii', 0.84, 1.12), ('ii', 1.12, 1.23), ('i', 1.23, 1.38)]
ZT = 1.38
OFF = {'wm': 0.0, 'vi': 0.2, 'v': 0.4, 'iv': 0.6, 'iii': 0.8, 'ii': 1.0, 'i': 1.2, 'pia': 1.4, 'vessel': 1.55}

GROUPS = [
    {'id': 'meninges', 'name': 'Pia mater', 'color': '#ff8fb8', 'description': 'The thin pia mater, the innermost of the three meninges, which clings to the surface of the brain.'},
    {'id': 'layers', 'name': 'Cortical layers', 'color': '#ffe27a', 'description': 'The six layers of the cerebral cortex, numbered I to VI from the surface inwards. They differ in the kinds of neurons they contain and in the connections they make.'},
    {'id': 'white-matter', 'name': 'White matter', 'color': '#cfc4ff', 'description': 'Deep to the cortex, the white matter is made of myelinated axons that carry signals to and from the cortex.'},
    {'id': 'neurons', 'name': 'Neurons', 'color': '#ff5fa8', 'description': 'Pyramidal neurons and stellate cells, shown enlarged and in small numbers. The cortex holds vastly more neurons than can be drawn.'},
    {'id': 'glia', 'name': 'Glial cells', 'color': '#35e0b0', 'description': 'Glial cells support neurons. Astrocytes, oligodendrocytes and microglia are three types found in the central nervous system.'},
    {'id': 'vessels', 'name': 'Blood vessels', 'color': '#ff4d5e', 'description': 'A vessel on the brain surface and the capillaries that supply the cortex with blood.'},
]


def slab(key, z0, z1, gap=0.003):
    h = (z1 - z0) / 2 - gap
    return Blob((0, 0, (z0 + z1) / 2), (HX, HY, h), p=8, wob=0.0, seed=1).mesh(22)


def pyr(c, r, apical, seed, cs, cd, spiny=False, axon_to=0.04, thick=1.0):
    g = random.Random(seed)
    m = CM()
    c = Vector(c)
    soma = Blob(c, (r, r * 0.95, r * 1.3), (0, 0, 0), 0.05, seed, 1.6).mesh(10)
    m.add(soma, cs)
    sp = [] if spiny else None
    top = c + Vector((0, 0, r * 1.1))
    pts = [top, top + Vector((g.uniform(-.02, .02), g.uniform(-.02, .02), apical * 0.35)), top + Vector((g.uniform(-.03, .03), g.uniform(-.03, .03), apical * 0.7)), top + Vector((g.uniform(-.03, .03), g.uniform(-.03, .03), apical))]
    m.add(taper_tube(pts, r * 0.36 * thick, r * 0.1 * thick, 8, 5, 1.6), cd)
    tip = pts[-1]
    for k in range(3):
        a = g.uniform(0, 6.28)
        d = Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.5))
        m.add(branch_tree(g, tip, d, apical * 0.2, r * 0.09 * thick, 1, 0.6, sp, 5, 0.0018, (0, 0, 1)), cd)
    for k in range(2):
        a = g.uniform(0, 6.28)
        q = pts[1] + Vector((0, 0, g.uniform(0, apical * 0.1)))
        d = Vector((math.cos(a), math.sin(a), 0.25))
        m.add(branch_tree(g, q, d, apical * 0.2, r * 0.1 * thick, 1, 0.5, sp, 5, 0.0018), cd)
    for k in range(5):
        a = k / 5 * 6.28 + g.uniform(-.3, .3)
        d = Vector((math.cos(a), math.sin(a), -0.35))
        st = c + Vector((math.cos(a) * r * 0.85, math.sin(a) * r * 0.85, -r * 0.7))
        m.add(branch_tree(g, st, d, apical * 0.2, r * 0.17 * thick, 1, 0.55, sp, 5, 0.0018, (0, 0, -0.5)), cd)
    if axon_to is not None:
        s0 = c + Vector((0, 0, -r * 1.2))
        ap = [s0, Vector((s0.x + g.uniform(-.02, .02), s0.y, (s0.z + axon_to) / 2)), Vector((s0.x + g.uniform(-.05, .05), s0.y + g.uniform(-.03, .03), axon_to + 0.01))]
        m.add(taper_tube(ap, r * 0.07, r * 0.05, 6, 5, 1.8), cs)
    if sp:
        for (q, s, rr) in sp:
            m.add(spine_mesh(q, s, rr, 0.022), cd)
    return m


def stellate(c, r, g):
    m = CM()
    m.add(Blob(c, (r, r, r), (0, 0, 0), 0.06, g.randint(0, 99), 2.0).mesh(6), '#4cc9ff')
    n = 5
    for k in range(n):
        a = k / n * 6.28 + g.uniform(-.4, .4)
        d = Vector((math.cos(a), math.sin(a) * g.uniform(.5, 1), g.uniform(-.6, .6)))
        st = Vector(c) + d.normalized() * r * 0.8
        m.add(branch_tree(g, st, d, 0.085, r * 0.2, 1, 0.6, None, 5, 0.0016), '#8fdcff')
    return m


def astro(c, g):
    m = CM()
    r = 0.034
    m.add(Blob(c, (r, r, r), (0, 0, 0), 0.08, g.randint(0, 99), 2.0).mesh(7), '#35e0b0')
    for k in range(9):
        d = Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-1, 1))).normalized()
        st = Vector(c) + d * r * 0.8
        m.add(branch_tree(g, st, d, 0.12, r * 0.22, 1, 0.55, None, 5, 0.0016), '#7dffd6')
        end = st + d * 0.1
        m.add(Blob(end, (0.014, 0.014, 0.006), (0, 0, 0)).mesh(3), '#35e0b0')
    return m


def oligo(c, g, tow=None):
    m = CM()
    r = 0.03
    m.add(Blob(c, (r, r, r * 0.9), (0, 0, 0), 0.05, g.randint(0, 99), 2.0).mesh(7), '#ff9a3c')
    for k in range(4):
        d = Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-.4, .4))).normalized()
        st = Vector(c) + d * r * 0.8
        pts = [st, st + d * 0.05 + Vector((0, 0, g.uniform(-.02, .02))), st + d * 0.1 + Vector((0, 0, g.uniform(-.03, .03)))]
        m.add(taper_tube(pts, 0.007, 0.0035, 5, 4), '#ffc38a')
        m.add(Blob(pts[-1] + d * 0.012, (0.02, 0.012, 0.004), (0, 0, g.uniform(0, 3))).mesh(3), '#ff9a3c')
    return m


def micro(c, g):
    m = CM()
    r = 0.02
    m.add(Blob(c, (r, r * 0.85, r), (0, 0, 0), 0.1, g.randint(0, 99), 2.0).mesh(6), '#ffe14d')
    for k in range(6):
        d = Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-1, 1))).normalized()
        st = Vector(c) + d * r * 0.8
        m.add(branch_tree(g, st, d, 0.07, r * 0.2, 2, 0.8, None, 4, 0.0012, None, 0.5), '#fff1a0')
    return m


def vessel(pts, r):
    return taper_tube(pts, r, r, 10, 5)


L = Level('cortex', 'Cerebral cortex', 'brain', 'Cortical block, about 2.5 mm thick; cells enlarged for clarity', GROUPS, 2.6)

LD = {
    'wm': ('White matter', 'white-matter', '#eae6ff', 0.55, 0, 'The layer beneath the cortex, made mostly of myelinated axons. It is pale because of the fatty myelin around them.', ['Carries signals between cortical areas and to other parts of the nervous system', 'Contains few neuron cell bodies']),
    'vi': ('Layer VI: multiform layer', 'layers', '#ff8fa8', 0.18, 1, 'The deepest layer of the cortex, containing neurons of varied shapes. Many of its neurons send axons to the thalamus.', ['Also called the multiform layer', 'Sits directly above the white matter']),
    'v': ('Layer V: internal pyramidal layer', 'layers', '#ffb06b', 0.18, 2, 'A layer of large pyramidal neurons. Their axons leave the cortex to reach deeper brain regions and the spinal cord.', ['The largest pyramidal neurons of the cortex are found here', 'Called the internal pyramidal layer']),
    'iv': ('Layer IV: internal granular layer', 'layers', '#ffe27a', 0.18, 3, 'A layer packed with small stellate cells. It is the main layer that receives incoming signals from the thalamus.', ['Also called the internal granular layer', 'Especially thick in sensory areas']),
    'iii': ('Layer III: external pyramidal layer', 'layers', '#a8ef8a', 0.18, 4, 'A layer of medium-sized pyramidal neurons. Many of its axons link one cortical area with another.', ['Also called the external pyramidal layer']),
    'ii': ('Layer II: external granular layer', 'layers', '#7fe3c8', 0.18, 5, 'A thin layer of small, densely packed neurons.', ['Also called the external granular layer']),
    'i': ('Layer I: molecular layer', 'layers', '#7fd6ff', 0.18, 6, 'The outermost layer of the cortex. It has very few neuron cell bodies and is made mostly of dendrites and axons running through it.', ['Also called the molecular layer', 'Lies just beneath the pia mater']),
}
LDESC = {}
for key, z0, z1 in LAY:
    n, g, col, a, lay, d, f = LD[key]
    par = None
    L.part('layer-' + key if key != 'wm' else 'white-matter', n, g, slab(key, z0, z1), col, lay, d, f, ex=(0, 0, OFF[key]), alpha=a, rough=0.3, coat=0.4)

pia = Blob((0, 0, ZT + 0.012), (HX + 0.01, HY + 0.01, 0.009), p=8).mesh(22)
L.part('pia-mater', 'Pia mater', 'meninges', pia, '#ff8fb8', 7, 'The thinnest and innermost of the three meninges. It follows the surface of the brain closely.', ['Lies directly on the surface of the brain', 'The arachnoid mater and dura mater lie outside it'], alpha=0.22, rough=0.25, coat=0.5, ex=(0, 0, OFF['pia']))

vp = [(-1.12, -0.25, ZT + 0.07), (-0.7, -0.12, ZT + 0.065), (-0.3, -0.3, ZT + 0.07), (0.1, -0.1, ZT + 0.065), (0.5, -0.28, ZT + 0.07), (1.12, -0.12, ZT + 0.065)]
sv = CM()
sv.add(taper_tube(vp, 0.038, 0.038, 12, 6), '#e0283f')
bp = [(0.1, -0.1, ZT + 0.065), (0.12, -0.14, ZT - 0.1), (0.16, -0.17, ZT - 0.45), (0.14, -0.2, ZT - 0.75)]
sv.add(taper_tube(bp, 0.026, 0.014, 10, 6), '#ff5a6e')
L.part('surface-blood-vessel', 'Surface blood vessel', 'vessels', sv, '#e0283f', 8, 'A blood vessel running along the brain surface above the pia mater. Smaller vessels branch from vessels like this and dive into the cortex to supply it.', ['Branches dive into the cortex and give rise to capillaries'], rough=0.25, coat=0.5, emit=0.25, ex=(0, -0.3, OFF['vessel']))


def place(layer, n, margin=0.15):
    k = {a: (b, c) for a, b, c in LAY}[layer]
    return [Vector((rng.uniform(-HX + margin, HX - margin), rng.uniform(-HY + 0.12, HY - 0.12), rng.uniform(k[0] + margin * 0.5, k[1] - margin * 0.5))) for _ in range(n)]


big = pyr((0.05, -0.2, 0.575), 0.085, 0.66, 11, '#ffd23f', '#ffe27a', spiny=True, axon_to=0.03, thick=1.25)
L.part('pyramidal-neuron', 'Pyramidal neuron', 'neurons', big, '#ffd23f', 2, 'A large layer V pyramidal neuron. Its long apical dendrite climbs through the layers towards the cortical surface, and its axon descends into the white matter.', ['Pyramidal cells have a triangular cell body', 'Dendrites carry small spines that receive inputs'], parent='layer-v', emit=0.55, rough=0.3, coat=0.5, ex=(0, -0.75, OFF['v'] + 0.15), drill='neuron')

m5 = CM()
for i, c in enumerate([(-0.75, 0.05, 0.55), (-0.35, 0.15, 0.6), (0.55, 0.1, 0.52), (0.9, -0.1, 0.6)]):
    m5.add(pyr(c, 0.062, 0.6, 20 + i, '#ff5fa8', '#ff9acb'), None)
L.part('layer-v-pyramidal-neurons', 'Layer V pyramidal neurons', 'neurons', m5, '#ff5fa8', 2, 'More pyramidal neurons of layer V, drawn smaller than the highlighted one. Like it, each has an apical dendrite pointing towards the surface and an axon heading deep.', ['Their axons can leave the cortex'], parent='layer-v', rough=0.35, emit=0.3, ex=(0, -0.5, OFF['v'] - 0.05))

m3 = CM()
for i, c in enumerate([(-0.9, -0.05, 0.93), (-0.5, 0.12, 0.98), (-0.1, 0.2, 0.9), (0.4, -0.05, 0.96), (0.75, 0.2, 0.92), (1.0, -0.15, 0.97)]):
    m3.add(pyr(c, 0.05, 0.34, 40 + i, '#b07cff', '#cfb0ff', axon_to=0.04), None)
L.part('layer-iii-pyramidal-neurons', 'Layer III pyramidal neurons', 'neurons', m3, '#b07cff', 4, 'Medium-sized pyramidal neurons of layer III. Their axons tend to connect one area of the cortex with other cortical areas.', ['Smaller than the layer V pyramidal neurons'], parent='layer-iii', rough=0.35, emit=0.3, ex=(0, -0.5, OFF['iii'] - 0.05))

ms = CM()
g = random.Random(5)
for c in place('iv', 20, 0.06):
    ms.add(put(stellate((0, 0, 0), 0.026, g), c, 1.2, (g.uniform(0, 3), g.uniform(0, 3), g.uniform(0, 3))), None)
L.part('stellate-cells', 'Stellate cells', 'neurons', ms, '#4cc9ff', 3, 'Small star-shaped neurons concentrated in layer IV. They receive much of the input arriving from the thalamus.', ['Also called granule cells in some layers', 'Their dendrites radiate in all directions'], parent='layer-iv', rough=0.35, emit=0.3, ex=(0, -0.5, OFF['iv'] + 0.05))

ga = random.Random(8)
ma = CM()
for c in [(-0.8, -0.1, 0.35), (-0.3, 0.25, 0.78), (0.3, 0.15, 0.3), (0.8, -0.2, 0.65), (-0.5, -0.25, 1.05), (0.5, 0.3, 1.2)]:
    ma.add(put(astro((0, 0, 0), ga), c, 1.1, (ga.uniform(0, 3), ga.uniform(0, 3), 0)), None)
L.part('astrocytes', 'Astrocytes', 'glia', ma, '#35e0b0', 1, 'Star-shaped glial cells that support neurons and help maintain the chemical environment around them. Some of their processes contact capillaries and help form the blood-brain barrier.', ['Support the blood-brain barrier', 'Star-shaped, with many fine processes'], rough=0.35, emit=0.3, ex=(0.75, -0.55, 0.3))

mo = CM()
for c in [(-0.6, 0.15, 0.1), (0.2, -0.1, 0.12), (0.8, 0.1, 0.08), (-0.9, -0.2, 0.3), (0.45, 0.25, 0.5)]:
    mo.add(put(oligo((0, 0, 0), ga), c, 1.3, (0, 0, ga.uniform(0, 3))), None)
L.part('oligodendrocytes', 'Oligodendrocytes', 'glia', mo, '#ff9a3c', 1, 'Glial cells that make the myelin sheath around axons in the central nervous system. A single oligodendrocyte extends processes to myelinate several axons.', ['Produce myelin in the central nervous system', 'Myelin speeds up signal conduction'], rough=0.35, emit=0.3, ex=(-0.75, -0.55, 0.15))

mm = CM()
for c in [(-0.2, -0.3, 0.95), (0.7, 0.0, 0.5), (-0.7, 0.2, 0.55), (0.1, 0.1, 1.28)]:
    mm.add(put(micro((0, 0, 0), ga), c, 1.3, (ga.uniform(0, 3), 0, ga.uniform(0, 3))), None)
L.part('microglia', 'Microglia', 'glia', mm, '#ffe14d', 1, 'Small glial cells with fine branching processes. They act as the phagocytes of the central nervous system, clearing away debris and damaged cells.', ['The immune defence cells of the central nervous system'], rough=0.35, emit=0.3, ex=(0.2, -0.75, 0.9))

cp = CM()
for i, (x, y) in enumerate([(-0.85, -0.2), (-0.5, 0.2), (-0.15, -0.35), (0.35, 0.3), (0.65, -0.3), (0.95, 0.1), (0.1, -0.1)]):
    pts = [(x, y, 1.36), (x + 0.05, y + 0.04, 1.1), (x - 0.04, y - 0.03, 0.8), (x + 0.05, y + 0.03, 0.5), (x - 0.03, y, 0.25)]
    cp.add(taper_tube(pts, 0.011, 0.011, 8, 5), '#ff6b6b')
    for z in (1.0, 0.6):
        q = Vector((x, y, z))
        o = Vector((0.18 * (1 if i % 2 else -1), 0.06, 0.04))
        cp.add(taper_tube([q, q + o * 0.5 + Vector((0, 0.03, 0.03)), q + o], 0.008, 0.007, 6, 4), '#ff8f8f')
L.part('capillaries', 'Capillaries', 'vessels', cp, '#ff6b6b', 1, 'The smallest blood vessels. Their thin walls let oxygen and nutrients pass to the surrounding nervous tissue.', ['Branch from larger vessels on the brain surface'], rough=0.3, coat=0.4, emit=0.15, ex=(-0.3, -0.7, 0.55))

wf = CM()
for i in range(18):
    y = rng.uniform(-0.38, 0.38)
    z = rng.uniform(0.03, 0.19)
    pts = [(-1.08, y, z), (-0.5, y + rng.uniform(-.05, .05), z + rng.uniform(-.02, .02)), (0.2, y + rng.uniform(-.05, .05), z + rng.uniform(-.02, .02)), (1.08, y + rng.uniform(-.05, .05), z)]
    wf.add(taper_tube(pts, 0.011, 0.011, 7, 6), '#d9d0ff')
L.part('white-matter-fibres', 'Myelinated axons', 'white-matter', wf, '#d9d0ff', 0, 'Bundles of myelinated axons run through the white matter, carrying signals to and from the cortex.', ['Myelin is made by oligodendrocytes in the central nervous system'], parent='white-matter', emit=0.2, rough=0.3, coat=0.4, ex=(0, -0.55, 0.0))

L.finalize('cortex')
