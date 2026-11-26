import json
from lib import emit, get_mat, world_bounds, to_gltf, obj_volume

GROUPS = [
    ('structure', 'Structure', '#9aa7ba',
     'The load-bearing airframe skeleton: fuselage barrels, frames, stringers, floor beams, wing box and keel beam.'),
    ('skin', 'Skin', '#e8edf3',
     'The outer aerodynamic shell: fuselage skin panels, radome, wing skins, fairings and the cabin windows set into them.'),
    ('wings', 'Wings', '#c9d6e6',
     'Movable surfaces and tip devices on the wing: slats, flaps, ailerons, spoilers and winglets.'),
    ('empennage', 'Empennage', '#b7cde6',
     'The tail assembly that gives stability and control in yaw and pitch: fin, rudder, horizontal stabilisers and elevators.'),
    ('propulsion', 'Propulsion', '#d3996b',
     'Two turbofan engines with their nacelles and pylons, plus the auxiliary power unit in the tail.'),
    ('landing-gear', 'Landing gear', '#7f8a99',
     'The nose and main undercarriage with wheels and doors, which carry the aircraft on the ground.'),
    ('cabin', 'Cabin', '#9cc0dd',
     'The passenger compartment: seats, overhead bins, galleys, lavatories and doors.'),
    ('cockpit', 'Cockpit', '#6f93bd',
     'The flight deck: windows, instrument panels, pilot seats and flight controls.'),
    ('systems', 'Systems', '#86b5a5',
     'Fuel, hydraulic, electrical, avionics and cargo systems that support the aircraft in flight.'),
]

LAYERS = {'structure': 0, 'systems': 1, 'cabin': 1, 'cockpit': 1, 'wings': 2, 'empennage': 2, 'landing-gear': 2, 'skin': 3}

SPECIAL = {
    'glass': ('#3b4b62', 0.12, 0.2),
    'rubber': ('#3a4048', 0.85, 0.0),
    'engine-metal': ('#b9b3ac', 0.4, 0.2),
    'engine-dark': ('#7d7a78', 0.45, 0.2),
    'gear-metal': ('#a9b0bb', 0.4, 0.2),
}

PARTS = []
BY_ID = {}


def group_mat(g):
    for gid, _, col, _ in GROUPS:
        if gid == g:
            rough = 0.5
            metal = 0.0
            if g == 'propulsion':
                rough, metal = 0.45, 0.25
            return get_mat('mat-' + g, col, rough, metal)
    raise KeyError(g)


def add(pid, name, group, mesh, parent=None, layer=None, side=1, mat=None, closed=True, bevel=0.0, bevel_seg=1, recalc=True, smooth_deg=38.0):
    if pid in BY_ID:
        raise ValueError('dup ' + pid)
    if mat in SPECIAL:
        c, r, m = SPECIAL[mat]
        material = get_mat('mat-' + mat, c, r, m)
    else:
        material = group_mat(group)
    ob = emit(pid, mesh, material, side, closed, bevel, bevel_seg, smooth_deg, recalc)
    lo, hi = world_bounds(ob)
    p = {
        'id': pid,
        'mesh': pid,
        'name': name,
        'group': group,
        'parent': parent,
        'layer': LAYERS[group] if layer is None else layer,
        'side': side,
        'obj': ob,
    }
    gl_lo = (lo[0], lo[2], -hi[1])
    gl_hi = (hi[0], hi[2], -lo[1])
    p['lo'] = gl_lo
    p['hi'] = gl_hi
    p['center'] = [round((gl_lo[i] + gl_hi[i]) / 2, 4) for i in range(3)]
    p['vol'] = obj_volume(ob)
    PARTS.append(p)
    BY_ID[pid] = p
    return p


def add_group_part(pid, name, group, parent, layer, children):
    p = {'id': pid, 'mesh': '', 'name': name, 'group': group, 'parent': parent, 'layer': layer, 'children': children, 'side': 0}
    PARTS.append(p)
    BY_ID[pid] = p
    return p


def sidename(base, side):
    return ('left' if side > 0 else 'right') + '-' + base


def sidelabel(base, side):
    return ('Left ' if side > 0 else 'Right ') + base


def add_pair(base_id, base_name, group, mesh, parent=None, **kw):
    out = []
    for side in (1, -1):
        par = parent.replace('{s}', 'left' if side > 0 else 'right') if parent else None
        out.append(add(sidename(base_id, side), sidelabel(base_name, side), group, mesh, par, side=side, **kw))
    return out


def dump(path):
    out = []
    for p in PARTS:
        q = {k: v for k, v in p.items() if k not in ('obj', 'lo', 'hi', 'vol')}
        if p['mesh']:
            q['lo'] = list(p['lo'])
            q['hi'] = list(p['hi'])
        out.append(q)
    with open(path, 'w') as f:
        json.dump(out, f, indent=1)
