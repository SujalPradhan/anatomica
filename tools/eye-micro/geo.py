import math
import random
from mathutils import Vector, Matrix, noise
import lib
from lib import M, Blob, lathe, tube, catmull, grid, orient_z


def prof(ctrl, sub=6):
    pts = catmull([(r, z, 0) for r, z in ctrl], sub)
    return [(max(1e-4, p.x), p.y) for p in pts]


def revolve(ctrl, seg=16, sub=6, closed=True):
    return lathe(prof(ctrl, sub), seg, closed)


def saucer(R, bow, seg=14, rings=5):
    def fn(u, v):
        a = 2 * math.pi * u
        r = R * v
        return (r * math.cos(a), r * math.sin(a), bow * (v ** 2) - bow * 0.3)
    return grid(fn, seg, rings)


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    t = max(0.0, min(1.0, t))
    t = round(t * 6) / 6
    return '#%02x%02x%02x' % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def noisy(c1, c2, freq=8.0, off=(0, 0, 0)):
    o = Vector(off)

    def f(p):
        n = noise.noise(Vector(p) * freq + o)
        return mix(c1, c2, n * 0.9 + 0.5)
    return f


def helix_tube(r, z0, z1, turns, phase, rad, sides=6, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = phase + turns * 2 * math.pi * t
        rr = r + 0.012 * math.sin(t * 17 + phase)
        pts.append((rr * math.cos(a), rr * math.sin(a), z0 + (z1 - z0) * t))
    return tube(pts, rad, sides)


def rbox(lo, hi, p=10, n=18):
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    r = [(hi[i] - lo[i]) / 2 for i in range(3)]
    return Blob(c, r, (0, 0, 0), 0.0, 0, 1.0, p).mesh(n)
