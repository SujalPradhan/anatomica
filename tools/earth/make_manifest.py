import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import defs
import meta

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))


def main():
    raw = json.load(open(os.environ.get('EARTH_RAW', os.path.join(HERE, 'parts_raw.json'))))
    parts = []
    for p in defs.PARTS:
        r = raw[p['id']]
        name, desc, facts = meta.M[p['id']]
        c = [round((r['lo'][i] + r['hi'][i]) / 2, 4) for i in range(3)]
        parts.append({
            'id': p['id'], 'mesh': p['mesh'], 'name': name, 'group': p['group'], 'parent': p['parent'],
            'description': desc, 'facts': facts, 'center': c, 'explode': p['explode'], 'layer': p['layer'],
        })
    man = {
        'subject': 'earth', 'title': "Earth's interior", 'model': '/models/earth.glb', 'units': 'meters', 'up': 'y',
        'attribution': 'Procedural model built for this app. Layer thicknesses approximate.',
        'groups': [{'id': a, 'name': b, 'color': c, 'description': d} for a, b, c, d in meta.GROUPS],
        'parts': parts,
    }
    out = os.environ.get('EARTH_MANIFEST', os.path.join(ROOT, 'app', 'public', 'models', 'earth.manifest.json'))
    json.dump(man, open(out, 'w'), indent=1, ensure_ascii=False)
    print('MANIFEST', out, len(parts))


main()
