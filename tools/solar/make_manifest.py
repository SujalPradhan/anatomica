import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
M = os.path.join(ROOT, 'app', 'public', 'models')
GLB = os.path.join(M, 'solar.glb')
OUT = os.path.join(M, 'solar.manifest.json')
raw = json.load(open(os.path.join(HERE, 'parts_raw.json')))
try:
    from solar_text import TEXT, GROUPS, BODY_TEXT
except ImportError:
    TEXT, GROUPS, BODY_TEXT = {}, [], {}

b = open(GLB, 'rb').read()
cl, _ = struct.unpack('<I4s', b[12:20])
g = json.loads(b[20:20 + cl])
bounds = {}
for n in g['nodes']:
    if 'mesh' in n:
        lo = [1e9] * 3
        hi = [-1e9] * 3
        for pr in g['meshes'][n['mesh']]['primitives']:
            a = g['accessors'][pr['attributes']['POSITION']]
            for i in range(3):
                lo[i] = min(lo[i], a['min'][i])
                hi[i] = max(hi[i], a['max'][i])
        bounds[n['name']] = (lo, hi)

parts = []
for p in raw['parts']:
    if p['mesh']:
        lo, hi = bounds[p['mesh']]
        c = [round((lo[i] + hi[i]) / 2, 5) for i in range(3)]
        nm = p['mesh']
    else:
        c = p['center']
        nm = BODY_TEXT.get(p['id'], {}).get('name', p['id'])
    t = TEXT.get(p['id']) or BODY_TEXT.get(p['id']) or {}
    parts.append(dict(id=p['id'], mesh=p['mesh'], name=nm, group=p['group'], parent=p['parent'],
                      description=t.get('description'), facts=t.get('facts', []), center=c, explode=p['explode'], layer=p['layer']))

man = dict(subject='solar', title='Solar system', model='/models/solar.glb', units='meters', up='y',
           attribution='Procedural model built for this app. Sizes and distances not to scale.',
           groups=GROUPS, parts=parts)
json.dump(man, open(OUT, 'w'), indent=1)
print('manifest parts', len(parts))
