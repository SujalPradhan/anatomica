import numpy as np
import geo

CY = 1.055
K = 0.7071
SC = 0.92

R_ATM = (1.030, 1.055)
R_OCEAN = (0.990, 1.000)
R_PLATE = (0.972, 0.990)
R_OCRUST = (0.958, 0.972)
R_LITHO = (0.934, 0.958)
R_ASTH = (0.915, 0.934)
R_UPPER = (0.895, 0.915)
R_TRANS = (0.858, 0.895)
R_LOWER = (0.5762, 0.858)
R_DPP = (0.5462, 0.5762)
R_OUTER = (0.1917, 0.5462)
R_INNER = (0.0, 0.1917)
ROOT = 0.010

PLATE_ORDER = ['pacific-plate', 'north-american-plate', 'eurasian-plate', 'african-plate', 'antarctic-plate', 'indo-australian-plate', 'south-american-plate']
CONT_ORDER = ['north-america', 'south-america', 'europe', 'africa', 'asia', 'australia', 'antarctica']
CONT_CENTER = {
    'north-america': (-100, 50), 'south-america': (-60, -15), 'europe': (15, 52), 'africa': (20, 3),
    'asia': (90, 45), 'australia': (134, -25), 'antarctica': (0, -85),
}

CAM = np.array([0.55, 0.26, 1.0])
CAM = CAM / np.linalg.norm(CAM)
RIGHT = np.cross(-CAM, np.array([0.0, 1.0, 0.0]))
RIGHT = RIGHT / np.linalg.norm(RIGHT)
COL_STEP = 2.3
ROW_STEP = 2.3

SLOT = {
    'atmosphere': (0, 2), 'oceans': (1, 2), 'plates': (2, 2), 'crust': (3, 2),
    'lithospheric-mantle': (0, 1), 'asthenosphere': (1, 1), 'upper-mantle': (2, 1), 'transition-zone': (3, 1),
    'lower-mantle': (0, 0), 'd-double-prime': (1, 0), 'outer-core': (2, 0), 'inner-core': (3, 0),
}


def slot(name):
    c, r = SLOT[name]
    v = RIGHT * ((c - 1.5) * COL_STEP)
    return (float(v[0]), r * ROW_STEP, float(v[2]))


def dg(lon, lat):
    return geo.lonlat_to_dirs(lon, lat)


def radial(d, k):
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    return tuple(d * k)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def build_parts():
    parts = []

    def part(pid, group, layer, explode):
        parts.append({'id': pid, 'mesh': pid, 'group': group, 'layer': layer, 'explode': [round(float(x), 3) for x in explode], 'parent': None})

    part('inner-core', 'core', 0, slot('inner-core'))
    part('outer-core', 'core', 1, slot('outer-core'))
    part('d-double-prime', 'mantle', 2, slot('d-double-prime'))
    part('lower-mantle', 'mantle', 3, slot('lower-mantle'))
    part('mantle-plume', 'features', 4, slot('lower-mantle'))
    part('transition-zone', 'mantle', 4, slot('transition-zone'))
    part('upper-mantle', 'mantle', 5, slot('upper-mantle'))
    part('subducting-slab', 'features', 6, slot('transition-zone'))
    part('asthenosphere', 'mantle', 6, slot('asthenosphere'))
    part('lithospheric-mantle', 'mantle', 7, slot('lithospheric-mantle'))
    part('oceanic-crust', 'crust', 8, slot('crust'))
    part('continental-crust', 'crust', 8, slot('crust'))
    base = slot('plates')
    for pid in PLATE_ORDER:
        (lon, lat), w = geo.PLATES[pid]
        part(pid, 'plates', 9, add(base, radial(dg(lon, lat), 0.2)))
    part('mid-ocean-ridge', 'plates', 9, add(base, radial(dg(-112, -25), 0.2)))
    part('oceanic-trench', 'plates', 9, add(base, radial(dg(-74, -20), 0.2)))
    ob = slot('oceans')
    part('oceans', 'surface', 10, ob)
    part('hotspot-volcano', 'features', 10, ob)
    part('arc-volcano', 'features', 10, ob)
    for c in CONT_ORDER:
        lon, lat = CONT_CENTER[c]
        part(c, 'surface', 11, add(ob, radial(dg(lon, lat), 0.1)))
    part('arctic-ice-cap', 'surface', 11, add(ob, (0, 0.1, 0)))
    part('antarctic-ice-sheet', 'surface', 12, add(ob, (0, -0.12, 0)))
    part('atmosphere', 'surface', 13, slot('atmosphere'))
    return parts


PARTS = build_parts()
