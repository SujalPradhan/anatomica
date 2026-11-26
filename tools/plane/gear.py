import math
from lib import *
import reg
from fuselage import inlay, fair_scale

MAIN_S = 20.2
MAIN_Y = 2.9
NOSE_S = 6.4


def wheel(cx, cy, cz, r, w, seg=40):
    prof = [(-0.40 * w, 0.0), (-0.40 * w, 0.33 * r), (-0.5 * w, 0.55 * r), (-0.5 * w, 0.7 * r), (-0.46 * w, 0.9 * r),
            (-0.3 * w, 0.985 * r), (0.0, r), (0.3 * w, 0.985 * r), (0.46 * w, 0.9 * r), (0.5 * w, 0.7 * r),
            (0.5 * w, 0.55 * r), (0.40 * w, 0.33 * r), (0.40 * w, 0.0)]
    m = revolve(prof, seg, False)
    return m.tf(lambda p: (cx + p[1], cy + p[0], cz + p[2]))


def main_strut():
    x = X(MAIN_S)
    y = MAIN_Y
    m = Mesh()
    m.add(tube((x, y, 2.12), (x, y, 1.15), 0.1, 0.1, 20))
    m.add(tube((x, y, 1.25), (x, y, 0.6), 0.065, 0.065, 16))
    m.add(tube((x, y - 0.56, 0.58), (x, y + 0.56, 0.58), 0.05, 0.05, 12))
    m.add(tube((x + 0.02, y + 0.09, 1.2), (x - 0.3, y + 0.09, 0.93), 0.025, 0.025, 8))
    m.add(tube((x - 0.3, y + 0.09, 0.93), (x - 0.04, y + 0.09, 0.72), 0.025, 0.025, 8))
    m.add(tube((x + 0.02, y - 0.09, 1.2), (x - 0.3, y - 0.09, 0.93), 0.025, 0.025, 8))
    m.add(tube((x - 0.3, y - 0.09, 0.93), (x - 0.04, y - 0.09, 0.72), 0.025, 0.025, 8))
    return m


def nose_strut():
    x = X(NOSE_S)
    m = Mesh()
    m.add(tube((x, 0.0, 1.9), (x, 0.0, 0.95), 0.075, 0.075, 18))
    m.add(tube((x, 0.0, 1.05), (x, 0.0, 0.42), 0.05, 0.05, 14))
    m.add(tube((x, -0.26, 0.4), (x, 0.26, 0.4), 0.04, 0.04, 10))
    m.add(tube((x + 0.02, 0.06, 1.0), (x - 0.26, 0.06, 0.78), 0.022, 0.022, 8))
    m.add(tube((x - 0.26, 0.06, 0.78), (x - 0.04, 0.06, 0.6), 0.022, 0.022, 8))
    m.add(tube((x + 0.02, -0.06, 1.0), (x - 0.26, -0.06, 0.78), 0.022, 0.022, 8))
    m.add(tube((x - 0.26, -0.06, 0.78), (x - 0.04, -0.06, 0.6), 0.022, 0.022, 8))
    return m


def build():
    G = 'landing-gear'
    reg.add_group_part('main-landing-gear', 'Main landing gear', G, None, 2, [])
    reg.add_group_part('nose-landing-gear', 'Nose landing gear', G, None, 2, [])
    x = X(MAIN_S)
    reg.add_pair('main-gear-strut', 'main gear strut', G, main_strut(), parent='main-landing-gear', mat='gear-metal', smooth_deg=50)
    reg.add_pair('main-wheel-inboard', 'main wheel, inboard', G, wheel(x, MAIN_Y - 0.28, 0.58, 0.58, 0.38), parent='main-landing-gear', mat='rubber')
    reg.add_pair('main-wheel-outboard', 'main wheel, outboard', G, wheel(x, MAIN_Y + 0.28, 0.58, 0.58, 0.38), parent='main-landing-gear', mat='rubber')
    door = inlay(20.5, math.radians(292), 1.15, 13, 3.0, 20, 1.0, 1.012, 0.003, fair_scale)
    reg.add_pair('main-gear-door', 'main gear door', G, door, parent='main-landing-gear')
    xn = X(NOSE_S)
    reg.add('nose-gear-strut', 'Nose gear strut', G, nose_strut(), parent='nose-landing-gear', mat='gear-metal', smooth_deg=50)
    reg.add_pair('nose-wheel', 'nose wheel', G, wheel(xn, 0.2, 0.4, 0.4, 0.26), parent='nose-landing-gear', mat='rubber')
    ndoor = inlay(6.4, math.radians(281), 0.85, 9, 3.0, 16, 1.0, 1.012, 0.003)
    reg.add_pair('nose-gear-door', 'nose gear door', G, ndoor, parent='nose-landing-gear')
