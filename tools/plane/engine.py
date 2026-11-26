import math
from lib import *
import reg
from fuselage import fz, fk, fus_pt, XN, L
from wing import wframe, zref, le_s

ENG_Y = 5.7
ENG_Z = 1.4
ENG_S = 14.2
SEG = 48


def prof_mesh(prof, segs=SEG, closed=True, cap_start=False, cap_end=False):
    pr = [(ENG_S + u, r) for (u, r) in prof]
    m = revolve([(XN - s, r) for (s, r) in pr], segs, closed, (0.0, ENG_Y, ENG_Z), cap_start, cap_end)
    return m


def inlet():
    prof = [(1.45, 0.805), (0.75, 0.805), (0.75, 1.0), (0.5, 0.995), (0.25, 0.97), (0.1, 0.935), (0.03, 0.895), (0.0, 0.855),
            (0.03, 0.82), (0.12, 0.795), (0.3, 0.785), (0.55, 0.78), (1.45, 0.78)]
    return prof_mesh(prof)


def fan_cowl():
    prof = [(0.75, 1.0), (1.1, 1.03), (1.5, 1.035), (1.95, 1.0), (1.95, 0.965), (1.5, 0.995), (1.1, 0.995), (0.75, 0.965)]
    return prof_mesh(prof)


def reverser_cowl():
    prof = [(1.95, 1.0), (2.4, 0.96), (2.9, 0.885), (3.35, 0.80), (3.35, 0.765), (2.9, 0.85), (2.4, 0.925), (1.95, 0.965)]
    return prof_mesh(prof)


def core_cowl():
    prof = [(1.6, 0.43), (2.0, 0.52), (2.6, 0.5), (3.1, 0.46), (3.5, 0.405), (3.5, 0.375), (3.1, 0.43), (2.6, 0.47), (2.0, 0.49), (1.6, 0.4)]
    return prof_mesh(prof)


def spinner():
    prof = [(0.38, 0.0), (0.45, 0.09), (0.6, 0.19), (0.78, 0.24), (0.92, 0.25), (0.92, 0.0)]
    return prof_mesh(prof, 36, False, False, True)


def blade_ring(u0, r, chord, thick, twist, sweep=0.0):
    c = math.cos(twist)
    s = math.sin(twist)
    pts = []
    for (a, b) in [(-0.5, 0.0), (-0.25, 0.5), (0.25, 0.5), (0.5, 0.0), (0.25, -0.5), (-0.25, -0.5)]:
        du = a * chord
        dt = b * thick
        pts.append((u0 + sweep + du * c - dt * s, dt * c + du * s))
    return [(u, r, t) for (u, t) in pts]


def blade(u0, r0, r1, chord0, chord1, thick0, thick1, tw0, tw1, sweep1, n=6):
    rings = []
    for i in range(n + 1):
        f = i / n
        r = lerp(r0, r1, f)
        ring = blade_ring(u0, r, lerp(chord0, chord1, f), lerp(thick0, thick1, f), lerp(tw0, tw1, f), sweep1 * f * f)
        rings.append(ring)
    return rings


def place_ring(ring, ang):
    out = []
    ca = math.cos(ang)
    sa = math.sin(ang)
    for (u, r, t) in ring:
        y = r * ca - t * sa
        z = r * sa + t * ca
        out.append((XN - (ENG_S + u), ENG_Y + y, ENG_Z + z))
    return out


def blades_mesh(u0, r0, r1, n, c0, c1, t0, t1, tw0, tw1, sweep1, nsec=6):
    base = blade(u0, r0, r1, c0, c1, t0, t1, tw0, tw1, sweep1, nsec)
    m = Mesh()
    for k in range(n):
        ang = 2 * math.pi * k / n
        rings = [place_ring(rg, ang) for rg in base]
        m.add(loft(rings, True, False, True, True))
    return m


def fan():
    m = prof_mesh([(0.9, 0.0), (0.9, 0.22), (1.0, 0.26), (1.22, 0.27), (1.3, 0.24), (1.3, 0.0)], 36, False, False, True)
    m.add(blades_mesh(1.08, 0.24, 0.775, 22, 0.2, 0.3, 0.02, 0.007, math.radians(62), math.radians(32), 0.12, 7))
    return m


def stages(us, r_hub, r_tips, n, chord, thick, tw, drum):
    m = prof_mesh(drum, 36, False, False, True)
    for u, rt in zip(us, r_tips):
        m.add(blades_mesh(u, r_hub, rt, n, chord, chord, thick, thick, tw, tw, 0.0, 1))
        m.add(prof_mesh([(u - 0.012, r_hub - 0.02), (u - 0.012, r_hub + 0.02), (u + 0.012, r_hub + 0.02), (u + 0.012, r_hub - 0.02)], 36, True))
    return m


def lpc():
    us = [1.3, 1.4, 1.5, 1.6]
    return stages(us, 0.2, [0.34, 0.33, 0.32, 0.31], 34, 0.05, 0.008, math.radians(35),
                  [(1.28, 0.0), (1.28, 0.2), (1.65, 0.23), (1.65, 0.0)])


def hpc():
    us = [1.72 + 0.1 * i for i in range(6)]
    tips = [0.31 - 0.02 * i for i in range(6)]
    return stages(us, 0.18, tips, 40, 0.04, 0.007, math.radians(40),
                  [(1.7, 0.0), (1.7, 0.18), (2.3, 0.2), (2.3, 0.0)])


def combustor():
    prof = [(2.32, 0.2), (2.32, 0.34), (2.45, 0.37), (2.62, 0.37), (2.7, 0.32), (2.7, 0.22), (2.55, 0.2), (2.45, 0.19)]
    m = prof_mesh(prof)
    for k in range(16):
        a = 2 * math.pi * k / 16
        p0 = (XN - (ENG_S + 2.3), ENG_Y + 0.3 * math.cos(a), ENG_Z + 0.3 * math.sin(a))
        p1 = (XN - (ENG_S + 2.2), ENG_Y + 0.3 * math.cos(a), ENG_Z + 0.3 * math.sin(a))
        m.add(tube(p0, p1, 0.02, 0.012, 8))
    return m


def hpt():
    us = [2.76, 2.84]
    return stages(us, 0.2, [0.3, 0.32], 36, 0.05, 0.012, math.radians(45),
                  [(2.72, 0.0), (2.72, 0.2), (2.9, 0.21), (2.9, 0.0)])


def lpt():
    us = [2.98 + 0.1 * i for i in range(5)]
    tips = [0.34, 0.36, 0.38, 0.4, 0.42]
    return stages(us, 0.2, tips, 44, 0.05, 0.01, math.radians(40),
                  [(2.94, 0.0), (2.94, 0.2), (3.5, 0.2), (3.5, 0.0)])


def shaft():
    return prof_mesh([(0.9, 0.0), (0.9, 0.05), (3.5, 0.05), (3.5, 0.0)], 20, False, False, True)


def nozzle():
    prof = [(3.45, 0.405), (3.9, 0.36), (3.9, 0.335), (3.45, 0.375)]
    return prof_mesh(prof)


def plug():
    return prof_mesh([(3.55, 0.0), (3.55, 0.3), (3.8, 0.27), (4.25, 0.12), (4.45, 0.0)], 32, False, False, True)


def pylon_frame(z):
    f = (z - 1.9) / 0.5
    le = lerp(15.3, 16.0, f)
    te = lerp(18.6, 18.9, f)
    return Frame((X(le), ENG_Y, z), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), te - le, 0.1, 0.0)


def pylon():
    rings = [contour(pylon_frame(1.9 + 0.5 * i / 6), 0.0, 1.0, 10) for i in range(7)]
    return loft(rings, True, False, True, True)


def apu():
    zc = 3.85
    m = Mesh()
    m.add(revolve([(XN - 32.4, 0.0), (XN - 32.4, 0.4), (XN - 33.0, 0.46), (XN - 34.2, 0.44), (XN - 34.6, 0.3), (XN - 34.6, 0.0)], 32, False, (0.0, 0.0, zc), False, True))
    path = []
    for i in range(9):
        s_ = 34.4 + (37.45 - 34.4) * i / 8
        z = zc + (fz(s_) - zc) * smooth((s_ - 34.4) / (37.45 - 34.4)) ** 1.5
        path.append((X(s_), 0.0, z))
    radii = [0.12 - 0.03 * i / 8 for i in range(9)]
    m.add(tube_path(path, 0.1, 20, True, radii))
    m.add(box(XN - 33.4, XN - 32.9, -0.3, 0.3, zc + 0.35, zc + 0.5))
    return m


def build():
    G = 'propulsion'
    for sd, name in ((1, 'left'), (-1, 'right')):
        reg.add_group_part('%s-engine' % name, '%s engine' % name.capitalize(), G, None, 1, [])
    P = '{s}-engine'
    reg.add_pair('engine-inlet', 'engine inlet', G, inlet(), parent=P, layer=3, mat='engine-metal', recalc=True)
    reg.add_pair('fan-cowl', 'fan cowl', G, fan_cowl(), parent=P, layer=3)
    reg.add_pair('thrust-reverser-cowl', 'thrust reverser cowl', G, reverser_cowl(), parent=P, layer=3)
    reg.add_pair('core-cowl', 'core cowl', G, core_cowl(), parent=P, layer=2, mat='engine-dark')
    reg.add_pair('fan-spinner', 'fan spinner', G, spinner(), parent=P, layer=1)
    reg.add_pair('fan', 'fan', G, fan(), parent=P, layer=1, mat='engine-metal', smooth_deg=50)
    reg.add_pair('low-pressure-compressor', 'low-pressure compressor', G, lpc(), parent=P, layer=1, mat='engine-metal', smooth_deg=50)
    reg.add_pair('high-pressure-compressor', 'high-pressure compressor', G, hpc(), parent=P, layer=1, mat='engine-metal', smooth_deg=50)
    reg.add_pair('combustor', 'combustor', G, combustor(), parent=P, layer=1, mat='engine-dark')
    reg.add_pair('high-pressure-turbine', 'high-pressure turbine', G, hpt(), parent=P, layer=1, mat='engine-dark', smooth_deg=50)
    reg.add_pair('low-pressure-turbine', 'low-pressure turbine', G, lpt(), parent=P, layer=1, mat='engine-dark', smooth_deg=50)
    reg.add_pair('engine-shaft', 'low-pressure shaft', G, shaft(), parent=P, layer=1, mat='engine-metal')
    reg.add_pair('exhaust-nozzle', 'exhaust nozzle', G, nozzle(), parent=P, layer=1, mat='engine-dark')
    reg.add_pair('exhaust-plug', 'exhaust plug', G, plug(), parent=P, layer=1, mat='engine-dark')
    reg.add_pair('pylon', 'pylon', G, pylon(), parent=P, layer=2)
    reg.add('apu', 'Auxiliary power unit', G, apu(), layer=1, mat='engine-metal')
