import math
from lib import *
import reg
from fuselage import inlay, fz, FLOOR
from wing import wframe

SEAT_Y = [0.54, 1.01, 1.48]
ROW0 = 8.6
PITCH = 0.762
NROWS = 25


def seat_row(s0, ys=SEAT_Y, h=1.0):
    m = Mesh()
    for y in ys:
        m.add(sbox(s0, s0 + 0.46, y - 0.22, y + 0.22, FLOOR + 0.38, FLOOR + 0.48))
        m.add(sbox(s0 + 0.4, s0 + 0.5, y - 0.22, y + 0.22, FLOOR + 0.46, FLOOR + 0.98 * h))
        m.add(sbox(s0 + 0.38, s0 + 0.5, y - 0.14, y + 0.14, FLOOR + 0.94 * h, FLOOR + 1.12 * h))
    arms = sorted(set([y - 0.235 for y in ys] + [y + 0.235 for y in ys]))
    for yb in arms:
        m.add(sbox(s0 + 0.08, s0 + 0.42, yb - 0.02, yb + 0.02, FLOOR + 0.5, FLOOR + 0.56))
    for y in (ys[0], ys[-1]):
        m.add(sbox(s0 + 0.16, s0 + 0.3, y - 0.03, y + 0.03, FLOOR + 0.03, FLOOR + 0.38))
    return m


def seats(r0, r1):
    return join([seat_row(ROW0 + PITCH * i) for i in range(r0, r1)])


HOLD_POLY = [(-1.36, 2.66), (1.36, 2.66), (1.36, 2.2), (1.0, 1.8), (-1.0, 1.8), (-1.36, 2.2)]
BIN_POLY = [(0.62, 4.40), (1.62, 4.40), (1.56, 4.72), (1.28, 4.93), (0.62, 4.93)]


def path_pts(s0, s1, yf, zf, n=24):
    return [(X(s0 + (s1 - s0) * i / n), yf(s0 + (s1 - s0) * i / n), zf(s0 + (s1 - s0) * i / n)) for i in range(n + 1)]


def bundle(s0, s1, y, z, offs, r, rz=True):
    m = Mesh()
    for (dy, dz) in offs:
        m.add(tube_path(path_pts(s0, s1, lambda s: y + dy, lambda s: z + dz + (fz(s) - 3.4 if rz else 0.0), 20), r, 8))
    return m


def build():
    G = 'cabin'
    zones = [('forward', 0, 12), ('aft', 12, 25)]
    for sid, a, b in zones:
        mm = seats(a, b)
        reg.add_pair('passenger-seats-' + sid, 'passenger seats, %s section' % sid, G, mm, bevel=0.012)
    bins = join([poly_prism_s(BIN_POLY, a, b) for a, b in ((8.2, 13.2), (13.4, 18.4), (18.6, 23.4), (23.6, 28.2))])
    reg.add_pair('overhead-bins', 'overhead bins', G, bins, bevel=0.05, bevel_seg=2)
    reg.add('forward-galley', 'Forward galley', G, sbox(6.4, 8.2, -1.68, -0.4, FLOOR, FLOOR + 1.75), bevel=0.05, bevel_seg=2)
    reg.add('aft-galley', 'Aft galley', G, sbox(28.5, 30.0, -0.45, 0.45, FLOOR, FLOOR + 1.7), bevel=0.05, bevel_seg=2)
    reg.add('forward-lavatory', 'Forward lavatory', G, sbox(6.4, 8.2, 0.4, 1.65, FLOOR, FLOOR + 1.75), bevel=0.05, bevel_seg=2)
    reg.add_pair('aft-lavatory', 'aft lavatory', G, sbox(28.5, 30.0, 0.5, 1.55, FLOOR, FLOOR + 1.7), bevel=0.05, bevel_seg=2)
    reg.add_pair('forward-passenger-door', 'forward passenger door', G, inlay(6.7, math.radians(4), 0.42, 26, 3.2, 24, 0.988, 1.008, 0.002), bevel=0.0)
    reg.add_pair('aft-passenger-door', 'aft passenger door', G, inlay(27.3, math.radians(4), 0.42, 26, 3.2, 24, 0.988, 1.008, 0.002))
    reg.add_pair('overwing-exit', 'overwing emergency exit', G, inlay(19.0, math.radians(20), 0.3, 11, 3.0, 20, 0.988, 1.008, 0.002))

    G = 'cockpit'
    reg.add_pair('cockpit-windshield', 'windshield panel', G, inlay(3.0, math.radians(73), 0.45, 12, 3.4, 24, 0.994, 1.006, 0.003), mat='glass', smooth_deg=50)
    reg.add_pair('cockpit-side-window', 'side window', G, inlay(4.15, math.radians(42), 0.5, 6.5, 3.4, 24, 0.994, 1.006, 0.003), mat='glass', smooth_deg=50)
    reg.add('instrument-panel', 'Instrument panel', G, join([sbox(2.6, 2.9, -0.9, 0.9, 3.3, 3.95), sbox(2.45, 2.95, -0.95, 0.95, 3.95, 4.03)]), bevel=0.03, bevel_seg=2)
    reg.add('overhead-panel', 'Overhead panel', G, sbox(3.2, 3.9, -0.45, 0.45, 4.72, 4.82), bevel=0.02, bevel_seg=2)
    reg.add('centre-pedestal', 'Centre pedestal', G, sbox(3.0, 3.7, -0.16, 0.16, FLOOR, FLOOR + 0.52), bevel=0.03, bevel_seg=2)
    reg.add('captain-seat', 'Captain seat', G, seat_row(3.5, [0.62], 1.1), bevel=0.015)
    reg.add('first-officer-seat', 'First officer seat', G, seat_row(3.5, [-0.62], 1.1), bevel=0.015)

    def yoke():
        m = Mesh()
        y = 0.62
        m.add(tube((X(2.9), y, 3.1), (X(3.15), y, 3.55), 0.03, 0.03, 10))
        m.add(tube((X(3.15), y - 0.2, 3.6), (X(3.15), y + 0.2, 3.6), 0.02, 0.02, 10))
        m.add(tube((X(3.15), y - 0.2, 3.6), (X(3.2), y - 0.2, 3.38), 0.02, 0.02, 10))
        m.add(tube((X(3.15), y + 0.2, 3.6), (X(3.2), y + 0.2, 3.38), 0.02, 0.02, 10))
        return m

    reg.add_pair('control-yoke', 'control yoke', G, yoke(), mat='gear-metal')

    G = 'systems'
    reg.add('avionics-bay', 'Avionics bay', G, sbox(3.4, 5.3, -0.9, 0.9, 1.65, 2.7), bevel=0.06, bevel_seg=2)
    reg.add('forward-cargo-hold', 'Forward cargo hold', G, poly_prism_s(HOLD_POLY, 7.8, 14.0), bevel=0.06, bevel_seg=2)
    reg.add('aft-cargo-hold', 'Aft cargo hold', G, poly_prism_s(HOLD_POLY, 22.6, 27.0), bevel=0.06, bevel_seg=2)
    reg.add('forward-cargo-door', 'Forward cargo door', G, inlay(10.8, math.radians(-50), 0.7, 12, 3.0, 20, 0.988, 1.008, 0.002), side=-1)
    reg.add('aft-cargo-door', 'Aft cargo door', G, inlay(25.0, math.radians(-50), 0.6, 12, 3.0, 20, 0.988, 1.008, 0.002), side=-1)
    hyd = bundle(5.5, 28.5, 1.62, 2.5, [(0.0, 0.0), (-0.1, -0.1)], 0.025, False)
    reg.add_pair('fuselage-hydraulic-lines', 'fuselage hydraulic lines', G, hyd, smooth_deg=60)

    loom = bundle(5.5, 27.5, 1.0, 5.0, [(0.0, 0.0), (0.05, 0.03), (-0.05, 0.03), (0.0, 0.07)], 0.018)
    reg.add_pair('fuselage-wiring-loom', 'fuselage wiring loom', G, loom, smooth_deg=60)
