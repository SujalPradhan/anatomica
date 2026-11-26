import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

rng = random.Random(21)
CUT = ((0.0, -5, -5), (5, 0.0, 5))

GROUPS = [
    {'id': 'presynaptic', 'name': 'Presynaptic terminal', 'color': '#ff8fd0', 'description': 'The axon terminal of the sending neuron: its membrane, the synaptic vesicles full of neurotransmitter, voltage-gated calcium channels and a mitochondrion.'},
    {'id': 'cleft', 'name': 'Synaptic cleft', 'color': '#b9e6ff', 'description': 'The narrow gap between the two cells, where released neurotransmitter diffuses across and where reuptake transporters clear it away.'},
    {'id': 'postsynaptic', 'name': 'Postsynaptic cell', 'color': '#8f9bff', 'description': 'A dendritic spine of the receiving neuron: its membrane, the dense protein layer beneath it and the ligand-gated receptor channels.'},
    {'id': 'glia', 'name': 'Astrocyte', 'color': '#3fe0a0', 'description': 'A process of an astrocyte, a glial cell, lying next to the synapse.'},
]

L = Level('synapse', 'Chemical synapse', 'neuron', 'Synaptic cleft about 20 nm wide; drawn greatly enlarged and not to scale', GROUPS, 2.6)


def lat(prof, seg=36):
    m = lathe(prof, seg, True)
    return m


ZP = 0.07
pre_prof = [(0.02, ZP), (0.3, ZP + 0.002), (0.55, ZP + 0.015), (0.7, ZP + 0.07), (0.78, ZP + 0.2), (0.78, ZP + 0.4), (0.7, ZP + 0.6), (0.52, ZP + 0.78), (0.3, ZP + 0.9), (0.17, ZP + 1.0), (0.14, ZP + 1.15), (0.14, ZP + 1.25)]
pre = lat(pre_prof)
pre = shellcut(pre, 0.018, CUT)
L.part('presynaptic-membrane', 'Presynaptic terminal (membrane)', 'presynaptic', pre, '#ff8fd0', 3, 'The swollen end of the sending neuron\'s axon. Its membrane faces the synaptic cleft, and the terminal holds the vesicles and mitochondrion needed to release neurotransmitter.', ['Shown cut open', 'Neurotransmitter is released from here'], alpha=0.34, rough=0.25, coat=0.5, ex=(0, 0.4, 0.55))

ZQ = -0.07
post_prof = [(0.02, ZQ), (0.3, ZQ - 0.002), (0.55, ZQ - 0.015), (0.68, ZQ - 0.08), (0.75, ZQ - 0.22), (0.74, ZQ - 0.42), (0.64, ZQ - 0.64), (0.45, ZQ - 0.82), (0.26, ZQ - 0.95), (0.16, ZQ - 1.07), (0.15, ZQ - 1.22), (0.15, ZQ - 1.3)]
post = lat(post_prof)
post = shellcut(post, 0.018, CUT)
L.part('postsynaptic-membrane', 'Postsynaptic membrane (dendritic spine)', 'postsynaptic', post, '#8f9bff', 3, 'The membrane of a dendritic spine on the receiving neuron. The part facing the cleft carries the receptors that respond to neurotransmitter.', ['Shown cut open', 'A spine is a small bump on a dendrite'], alpha=0.34, rough=0.25, coat=0.5, ex=(0, 0.4, -0.55))

cl = Blob((0, 0, 0), (0.74, 0.64, 0.066), p=8).mesh(20)
L.part('synaptic-cleft', 'Synaptic cleft', 'cleft', cl, '#b9e6ff', 0, 'The narrow space between the presynaptic membrane and the postsynaptic membrane. Neurotransmitter crosses it by diffusion.', ['About 20 nm wide', 'Filled with extracellular fluid'], alpha=0.2, rough=0.2, coat=0.6, ex=(0, 0.3, 0))

mito = CM()
mb = Blob((0, 0, 0), (0.2, 0.09, 0.09), (0, 0, 0), 0.03, 2, 1.5).mesh(14)
mo = shellcut(mb, 0.012, ((0.0, -5, -5), (5, 0.0, 5)))
mito.add(mo, '#ffb02e')
for i in range(6):
    x = -0.14 + i * 0.056
    cr = Blob((x, 0.0, 0.0), (0.008, 0.07 * (1 - abs(x) * 1.5) * 0.9, 0.065 * (1 - abs(x) * 1.5)), (0, 0, 0), 0.05, i, 2).mesh(6)
    cr = M([(v[0], v[1] * (1 if i % 2 else 1), v[2]) for v in cr.v], cr.f)
    mito.add(cr, '#ffe08a')
mc = Vector((-0.32, 0.18, 0.78))
mit = put(mito, mc, 1.35, (0.0, 0.0, 0.3))
L.part('mitochondrion', 'Mitochondrion', 'presynaptic', mit, '#ffb02e', 1, 'An organelle that makes ATP. The terminal needs a steady supply of energy to refill vesicles and restore ion gradients after signalling.', ['Has a folded inner membrane', 'Shown cut open'], parent='presynaptic-membrane', emit=0.12, rough=0.4, ex=(-0.75, -0.2, 0.95))

vs = []
R = 0.042
T0 = Vector((0, 0, ZP + 0.55))
tries = 0
while len(vs) < 40 and tries < 6000:
    tries += 1
    p = Vector((rng.uniform(-0.65, 0.65), rng.uniform(-0.55, 0.55), rng.uniform(ZP + 0.2, ZP + 0.95)))
    q = (p - T0)
    if (q.x / 0.68) ** 2 + (q.y / 0.58) ** 2 + (q.z / 0.46) ** 2 > 0.78:
        continue
    if (p - mc).length < 0.26:
        continue
    if any((p - o).length < 0.1 for o in vs):
        continue
    vs.append(p)


def vesicle(c, r=R, n=3):
    return Blob(c, (r, r, r), (0, 0, 0), 0.0, 1).mesh(n)


rp = CM()
for p in vs:
    rp.add(vesicle(p, R, 4), '#4cc9ff')
    rp.add(vesicle(p, R * 0.5, 2), '#e8fbff')
L.part('synaptic-vesicles', 'Synaptic vesicles', 'presynaptic', rp, '#4cc9ff', 1, 'Small membrane-bound spheres in the terminal, each filled with neurotransmitter molecules. A reserve of vesicles waits in the cytoplasm until the terminal is stimulated.', ['Each vesicle holds many neurotransmitter molecules'], parent='presynaptic-membrane', emit=0.3, rough=0.25, coat=0.5, ex=(-0.15, -0.8, 1.05))

dk = CM()
dpos = [(-0.42, 0.12), (-0.28, -0.25), (0.3, -0.32), (0.4, 0.15), (-0.05, 0.32), (-0.35, 0.38)]
ZV = ZP + 0.018 + R
for x, y in dpos:
    dk.add(vesicle(Vector((x, y, ZV)), R, 4), '#2f6bff')
    dk.add(vesicle(Vector((x, y, ZV)), R * 0.5, 2), '#cfe0ff')
L.part('docked-vesicles', 'Docked vesicles', 'presynaptic', dk, '#2f6bff', 1, 'Vesicles held against the presynaptic membrane at the active zone, ready to release their contents when calcium enters the terminal.', ['The active zone is the release site on the membrane'], parent='presynaptic-membrane', emit=0.3, rough=0.25, coat=0.5, ex=(0.55, -0.75, 0.6))

fu = CM()
FC = Vector((0.08, -0.08, 0.0))
fu.add(Blob(FC + Vector((0, 0, ZP + 0.07)), (R * 1.1, R * 1.1, R * 1.3), (0, 0, 0), 0.0, 1).mesh(4), '#9fe8ff')
fu.add(torus(0.036, 0.011, 16, 7).mat(__import__('mathutils').Matrix.Translation(FC + Vector((0, 0, ZP - 0.002)))), '#ffffff')
L.part('fusing-vesicle', 'Fusing vesicle', 'presynaptic', fu, '#9fe8ff', 1, 'A vesicle caught in the act of merging with the presynaptic membrane. Its membrane joins the terminal membrane and its neurotransmitter is released into the synaptic cleft.', ['This release is called exocytosis', 'Triggered by calcium entering the terminal'], parent='presynaptic-membrane', emit=0.6, rough=0.25, coat=0.5, ex=(0.1, -0.9, 0.3))


def barrel(prof, seg=14):
    m = lathe(prof, seg, True)
    if m.volume() < 0:
        m = m.flip()
    return m


ca_prof = [(0.014, -0.02), (0.026, -0.015), (0.027, 0.0), (0.02, 0.02), (0.02, 0.04), (0.026, 0.05)]
cap = CM()
for (x, y) in [(-0.2, 0.0), (0.0, -0.18), (0.18, 0.05), (0.2, -0.2), (-0.1, 0.22), (0.05, 0.12), (-0.3, -0.12), (0.3, 0.2)]:
    b = barrel(ca_prof, 12).mat(__import__('mathutils').Matrix.Translation((x, y, ZP - 0.002)))
    cap.add(b, '#ff4fa3')
L.part('calcium-channels', 'Voltage-gated calcium channels', 'presynaptic', cap, '#ff4fa3', 2, 'Channel proteins in the presynaptic membrane that open when an action potential arrives. Calcium ions rush into the terminal and trigger vesicles to fuse with the membrane.', ['Open in response to a change in membrane voltage', 'Calcium entry triggers neurotransmitter release'], parent='presynaptic-membrane', emit=0.3, rough=0.3, ex=(-0.5, -0.75, 0.45))

nt = CM()
for i in range(46):
    a = rng.uniform(0, 6.28)
    r = abs(rng.gauss(0, 0.28))
    p = FC + Vector((math.cos(a) * r, math.sin(a) * r * 0.9, rng.uniform(-0.05, 0.05)))
    if abs(p.x) > 0.74 or abs(p.y) > 0.65:
        continue
    nt.add(Blob(p, (0.014, 0.014, 0.014), (0, 0, 0)).mesh(2), '#c4ff3d')
for k in range(5):
    nt.add(Blob(FC + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), ZP + 0.07 + rng.uniform(-0.03, 0.03))), (0.013, 0.013, 0.013), (0, 0, 0)).mesh(2), '#c4ff3d')
L.part('neurotransmitter', 'Neurotransmitter molecules', 'cleft', nt, '#c4ff3d', 0, 'Chemical messengers released from vesicles. They diffuse across the cleft and bind to receptors on the postsynaptic membrane.', ['Binding is specific to the receptor'], parent='synaptic-cleft', emit=0.8, rough=0.3, ex=(0, -0.95, 0.0))

psd = CM()
psd.add(Blob((0, 0, ZQ - 0.034), (0.42, 0.34, 0.03), (0, 0, 0), 0.08, 3, 2.0).mesh(14), '#6a6cff')
L.part('postsynaptic-density', 'Postsynaptic density', 'postsynaptic', psd, '#6a6cff', 1, 'A thick, protein-rich layer just under the postsynaptic membrane. It anchors the receptors and the proteins that relay their signals into the cell.', ['Looks dense in electron micrographs'], parent='postsynaptic-membrane', emit=0.3, rough=0.4, ex=(0.2, -0.7, -0.5))

rc_prof = [(0.045, 0.045), (0.034, 0.035), (0.022, 0.015), (0.022, -0.03), (0.026, -0.05), (0.02, -0.07)]
rec = CM()
import mathutils
for (x, y) in [(-0.22, 0.1), (0.0, -0.12), (0.2, 0.12), (-0.1, 0.25), (0.25, -0.15), (-0.28, -0.12), (0.05, 0.2), (0.1, -0.28)]:
    rec.add(barrel(rc_prof, 14).mat(mathutils.Matrix.Translation((x, y, ZQ - 0.002))), '#ff5a3c')
L.part('receptor-channels', 'Ligand-gated receptor channels', 'postsynaptic', rec, '#ff5a3c', 2, 'Channel proteins in the postsynaptic membrane. When neurotransmitter binds, the channel opens and ions flow through, which changes the voltage across the membrane.', ['Neurotransmitter is the ligand', 'Open when the ligand binds'], parent='postsynaptic-membrane', emit=0.3, rough=0.3, ex=(-0.5, -0.75, -0.55))

ac = Vector((1.1, 0.05, 0.0))
ast = CM()
ast.add(Blob(ac, (0.3, 0.5, 0.3), (0, 0, 0), 0.06, 4, 1.5).mesh(14), '#3fe0a0')
for sgn in (1, -1):
    ast.add(taper_tube([ac + Vector((-0.05, -0.1, sgn * 0.15)), Vector((0.9, -0.25, sgn * 0.3)), Vector((0.82, -0.3, sgn * 0.55)), Vector((0.62, -0.3, sgn * 0.8))], 0.1, 0.045, 12, 6), '#6bf0b8')
ast.add(taper_tube([ac + Vector((0.1, 0.3, 0.0)), Vector((1.4, 0.6, 0.15)), Vector((1.6, 0.7, 0.4))], 0.12, 0.05, 12, 6), '#3fe0a0')
L.part('astrocyte-process', 'Astrocyte process', 'glia', ast, '#3fe0a0', 4, 'A fine extension of an astrocyte that lies beside the synapse. Astrocytes help regulate the surroundings of the synapse, for example by taking up neurotransmitter.', ['Astrocytes are glial cells', 'Can take up neurotransmitter such as glutamate'], alpha=0.5, rough=0.3, coat=0.4, emit=0.15, ex=(0.7, 0.3, 0.0))

tp = [(0.028, 0.04), (0.02, 0.025), (0.011, 0.0), (0.02, -0.025), (0.028, -0.04)]
tr = CM()
for k in range(4):
    a = k / 4 * 6.28 + 0.4
    p = Vector((math.cos(a) * 0.52, math.sin(a) * 0.5, ZP + 0.004))
    tr.add(barrel(tp, 12).mat(mathutils.Matrix.Translation(p)), '#ffe14d')
for k in range(4):
    z = (k - 1.5) * 0.17
    y = rng.uniform(-0.1, 0.1) + (-0.18 if k % 2 else 0.18)
    m = barrel(tp, 12).mat(orient_z((1, 0, 0)))
    m = m.mat(mathutils.Matrix.Translation((0.0, 0.0, 0.0)))
    m2 = barrel(tp, 12)
    mt = orient_z((1, 0, 0))
    mt.translation = (0.74, y, z * 0.5)
    tr.add(m2.mat(mt), '#ffe14d')
L.part('reuptake-transporters', 'Reuptake transporters', 'cleft', tr, '#ffe14d', 2, 'Transporter proteins in the presynaptic and astrocyte membranes that pump neurotransmitter back out of the cleft. Clearing it ends the signal and lets the terminal recycle the transmitter.', ['Reuptake clears neurotransmitter from the cleft'], parent='synaptic-cleft', emit=0.3, rough=0.3, ex=(0.95, -0.7, 0.35))

L.finalize('synapse')
