import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from explode import explode_for
from meta import lookup

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GROUPS = [
    ('structure', 'Structure', '#9aa7ba', 'The load-bearing airframe skeleton: fuselage barrels, frames, stringers, floor beams, wing box and keel beam.'),
    ('skin', 'Skin', '#e8edf3', 'The outer aerodynamic shell: fuselage skin panels, radome, wing skins, fairings and the cabin windows set into them.'),
    ('wings', 'Wings', '#c9d6e6', 'Movable surfaces and tip devices on the wing: slats, flaps, ailerons, spoilers and winglets.'),
    ('empennage', 'Empennage', '#b7cde6', 'The tail assembly that gives stability and control in yaw and pitch: fin, rudder, horizontal stabilisers and elevators.'),
    ('propulsion', 'Propulsion', '#d3996b', 'Two turbofan engines with their nacelles and pylons, plus the auxiliary power unit in the tail.'),
    ('landing-gear', 'Landing gear', '#7f8a99', 'The nose and main undercarriage with wheels and doors, which carry the aircraft on the ground.'),
    ('cabin', 'Cabin', '#9cc0dd', 'The passenger compartment: seats, overhead bins, galleys, lavatories and doors.'),
    ('cockpit', 'Cockpit', '#6f93bd', 'The flight deck: windows, instrument panels, pilot seats and flight controls.'),
    ('systems', 'Systems', '#86b5a5', 'Fuel, hydraulic, electrical, avionics and cargo systems that support the aircraft in flight.'),
]


def main():
    raw = json.load(open(os.path.join(HERE, 'parts_raw.json')))
    by = {p['id']: p for p in raw}
    parts = []
    for p in raw:
        dx, dy, dz = explode_for(p['id'])
        e = [round(dx, 3), round(dz, 3), round(-dy, 3)]
        if p['mesh']:
            c = p['center']
        else:
            kids = [q for q in raw if q.get('parent') == p['id'] and q['mesh']]
            lo = [min(q['lo'][i] for q in kids) for i in range(3)]
            hi = [max(q['hi'][i] for q in kids) for i in range(3)]
            c = [round((lo[i] + hi[i]) / 2, 4) for i in range(3)]
        desc, facts = lookup(p['id'])
        parts.append({
            'id': p['id'], 'mesh': p['mesh'], 'name': p['name'], 'group': p['group'], 'parent': p['parent'],
            'description': desc, 'facts': facts, 'center': c, 'explode': e, 'layer': p['layer'],
        })
    man = {
        'subject': 'plane', 'title': 'Aeroplane', 'model': '/models/plane.glb', 'units': 'meters', 'up': 'y',
        'attribution': 'Procedural model built for this app',
        'groups': [{'id': a, 'name': b, 'color': c, 'description': d} for a, b, c, d in GROUPS],
        'parts': parts,
    }
    out = os.environ.get('PLANE_MANIFEST', os.path.join(ROOT, 'app', 'public', 'models', 'plane.manifest.json'))
    json.dump(man, open(out, 'w'), indent=1)
    print('manifest', out, len(parts))


main()
