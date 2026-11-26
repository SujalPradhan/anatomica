import json
import os
import re
import struct
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GLB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'app', 'public', 'models', 'solar.glb')
MAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'app', 'public', 'models', 'solar.manifest.json')
GROUP_IDS = ['sun', 'inner-planets', 'outer-planets', 'moons', 'small-bodies', 'orbits']
ATTR = 'Procedural model built for this app. Sizes and distances not to scale.'

raw = open(GLB, 'rb').read()
magic, ver, total = struct.unpack('<4sII', raw[:12])
assert magic == b'glTF' and total == len(raw), 'bad glb header'
clen, ctype = struct.unpack('<I4s', raw[12:20])
assert ctype == b'JSON'
g = json.loads(raw[20:20 + clen])
man = json.load(open(MAN))
errors = []


def err(m):
    errors.append(m)


nodes = g['nodes']
node_names = [n['name'] for n in nodes if 'mesh' in n]
for n in nodes:
    if any(k in n for k in ('matrix', 'translation', 'rotation', 'scale')):
        err('node has transform: ' + n.get('name', '?'))
if len(set(node_names)) != len(node_names):
    err('duplicate node names')
mesh_parts = [p for p in man['parts'] if p['mesh']]
ms = set(p['mesh'] for p in mesh_parts)
ns = set(node_names)
for m in sorted(ms - ns):
    err('manifest mesh missing in glb: ' + m)
for m in sorted(ns - ms):
    err('glb node missing in manifest: ' + m)
ids = [p['id'] for p in man['parts']]
if len(set(ids)) != len(ids):
    err('duplicate ids')
if len(set(p['mesh'] for p in mesh_parts)) != len(mesh_parts):
    err('duplicate meshes')
gids = [x['id'] for x in man['groups']]
if gids != GROUP_IDS:
    err('group ids differ: %s' % gids)
idset = set(ids)
KEYS = ('id', 'mesh', 'name', 'group', 'parent', 'description', 'facts', 'center', 'explode', 'layer')
layers = set()
for p in man['parts']:
    for k in KEYS:
        if k not in p:
            err('missing key %s in %s' % (k, p.get('id')))
    if any(k not in p for k in KEYS):
        continue
    if p['group'] not in gids:
        err('bad group ' + p['id'])
    if p['parent'] is not None and p['parent'] not in idset:
        err('bad parent ' + p['id'])
    if len(p['center']) != 3 or len(p['explode']) != 3:
        err('bad vec ' + p['id'])
    if not isinstance(p['layer'], int) or p['layer'] < 0:
        err('bad layer ' + p['id'])
    layers.add(p['layer'])
    if len(p['facts']) > 3:
        err('too many facts ' + p['id'])
    d = p['description']
    if d is None or not d.strip():
        err('missing description ' + p['id'])
    else:
        ns_ = len(re.findall(r'[.!?](?:\s|$)', d))
        if ns_ < 1 or ns_ > 3:
            err('description sentences %d: %s' % (ns_, p['id']))
    if p['mesh'] and p['mesh'] != p['name']:
        err('name/mesh differ ' + p['id'])
for k in ('subject', 'title', 'model', 'units', 'up', 'attribution', 'groups', 'parts'):
    if k not in man:
        err('missing manifest key ' + k)
if man.get('subject') != 'solar' or man.get('title') != 'Solar system' or man.get('model') != '/models/solar.glb' or man.get('units') != 'meters' or man.get('up') != 'y':
    err('manifest header mismatch')
if man.get('attribution') != ATTR:
    err('attribution mismatch')
if not 50 <= len(man['parts']) <= 110:
    err('part count out of range %d' % len(man['parts']))

tris = 0
bounds = {}
for n in nodes:
    if 'mesh' not in n:
        continue
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for pr in g['meshes'][n['mesh']]['primitives']:
        tris += g['accessors'][pr['indices']]['count'] // 3
        a = g['accessors'][pr['attributes']['POSITION']]
        for i in range(3):
            lo[i] = min(lo[i], a['min'][i])
            hi[i] = max(hi[i], a['max'][i])
    bounds[n['name']] = (lo, hi)

for p in mesh_parts:
    if p['mesh'] not in bounds:
        continue
    lo, hi = bounds[p['mesh']]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    if max(abs(c[i] - p['center'][i]) for i in range(3)) > 2e-3:
        err('center mismatch ' + p['id'])

glo = [min(b[0][i] for b in bounds.values()) for i in range(3)]
ghi = [max(b[1][i] for b in bounds.values()) for i in range(3)]
size = [ghi[i] - glo[i] for i in range(3)]
ctr = [(ghi[i] + glo[i]) / 2 for i in range(3)]
if abs(ctr[0]) > 0.05 or abs(ctr[2]) > 0.05:
    err('not centred x/z: %s' % ctr)
if abs(glo[1]) > 0.005:
    err('bottom not at y=0: %s' % glo[1])
if not 1.6 <= max(size[0], size[2]) <= 2.6:
    err('width not about 2 units: %.2f' % max(size[0], size[2]))

elo = [1e9] * 3
ehi = [-1e9] * 3
for p in mesh_parts:
    if p['mesh'] not in bounds:
        continue
    lo, hi = bounds[p['mesh']]
    for i in range(3):
        elo[i] = min(elo[i], lo[i] + p['explode'][i])
        ehi[i] = max(ehi[i], hi[i] + p['explode'][i])
esize = [ehi[i] - elo[i] for i in range(3)]
if max(esize) > 1.5 * max(size) + 1e-6:
    err('exploded extent %.2f exceeds 1.5x assembled %.2f' % (max(esize), max(size)))
if tris > 500000:
    err('too many triangles %d' % tris)
mb = os.path.getsize(GLB) / 1e6
if mb > 12:
    err('glb too big %.2f MB' % mb)

cnt = collections.Counter(p['group'] for p in man['parts'])
mcnt = collections.Counter(p['group'] for p in mesh_parts)
print('parts total', len(man['parts']), 'mesh parts', len(mesh_parts), 'non-mesh', len(man['parts']) - len(mesh_parts))
for gid in gids:
    print('  %-13s parts %3d meshes %3d' % (gid, cnt[gid], mcnt[gid]))
print('layers used', sorted(layers))
print('triangles', tris)
print('file size MB %.2f' % mb)
print('assembled bounds x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]  size %.2f x %.2f x %.2f' % (glo[0], ghi[0], glo[1], ghi[1], glo[2], ghi[2], size[0], size[1], size[2]))
print('exploded size %.2f x %.2f x %.2f  max/assembled = %.2f' % (esize[0], esize[1], esize[2], max(esize) / max(size)))
print('ERRORS', len(errors))
for e in errors:
    print('  ', e)
sys.exit(1 if errors else 0)
