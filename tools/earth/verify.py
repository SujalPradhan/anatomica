import collections
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GLB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'app', 'public', 'models', 'earth.glb')
MAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'app', 'public', 'models', 'earth.manifest.json')
ATTR = 'Procedural model built for this app. Layer thicknesses approximate.'
KEYS = ('id', 'mesh', 'name', 'group', 'parent', 'description', 'facts', 'center', 'explode', 'layer')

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
mesh_nodes = [n for n in nodes if 'mesh' in n]
node_names = [n['name'] for n in mesh_nodes]
for n in nodes:
    if any(k in n for k in ('matrix', 'translation', 'rotation', 'scale')):
        err('node has transform: ' + n.get('name', '?'))
if len(set(node_names)) != len(node_names):
    err('duplicate node names')
scene_nodes = set(g['scenes'][g.get('scene', 0)]['nodes'])
if len(scene_nodes) != len(nodes):
    err('not every node is a root scene node')

mesh_parts = [p for p in man['parts'] if p['mesh']]
ms = [p['mesh'] for p in mesh_parts]
for m in sorted(set(ms) - set(node_names)):
    err('manifest mesh missing in glb: ' + m)
for m in sorted(set(node_names) - set(ms)):
    err('glb node missing in manifest: ' + m)
if len(set(ms)) != len(ms):
    err('duplicate meshes')
ids = [p['id'] for p in man['parts']]
if len(set(ids)) != len(ids):
    err('duplicate ids')
gids = [x['id'] for x in man['groups']]
if len(set(gids)) != len(gids):
    err('duplicate group ids')
idset = set(ids)
hexre = re.compile(r'^#[0-9a-fA-F]{6}$')
for x in man['groups']:
    if not hexre.match(x['color']):
        err('bad group colour ' + x['id'])
    for k in ('id', 'name', 'color', 'description'):
        if k not in x:
            err('missing group key %s in %s' % (k, x.get('id')))
used_groups = set()
for p in man['parts']:
    for k in KEYS:
        if k not in p:
            err('missing key %s in %s' % (k, p.get('id')))
    if any(k not in p for k in KEYS):
        continue
    used_groups.add(p['group'])
    if p['group'] not in gids:
        err('bad group ' + p['id'])
    if p['parent'] is not None and p['parent'] not in idset:
        err('bad parent ' + p['id'])
    if len(p['center']) != 3 or len(p['explode']) != 3:
        err('bad vec ' + p['id'])
    if not isinstance(p['layer'], int) or p['layer'] < 0:
        err('bad layer ' + p['id'])
    if len(p['facts']) > 3:
        err('too many facts ' + p['id'])
    if p['mesh']:
        if not p['description']:
            err('mesh part without description ' + p['id'])
        else:
            n = len(re.findall(r'[.!?](\s|$)', p['description']))
            if n < 1 or n > 3:
                err('description sentence count %d: %s' % (n, p['id']))
        if not p['facts']:
            err('mesh part without facts ' + p['id'])
for gid in gids:
    if gid not in used_groups:
        err('unused group ' + gid)
hdr = (man.get('subject'), man.get('title'), man.get('model'), man.get('units'), man.get('up'), man.get('attribution'))
if hdr != ('earth', "Earth's interior", '/models/earth.glb', 'meters', 'y', ATTR):
    err('manifest header mismatch: %s' % (hdr,))

tris = 0
bounds = {}
has_color = {}
for n in mesh_nodes:
    m = g['meshes'][n['mesh']]
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for pr in m['primitives']:
        tris += g['accessors'][pr['indices']]['count'] // 3
        a = g['accessors'][pr['attributes']['POSITION']]
        for i in range(3):
            lo[i] = min(lo[i], a['min'][i])
            hi[i] = max(hi[i], a['max'][i])
        has_color[n['name']] = 'COLOR_0' in pr['attributes']
    bounds[n['name']] = (lo, hi)
for k, v in has_color.items():
    if not v:
        err('no COLOR_0 on ' + k)

for p in mesh_parts:
    if p['mesh'] not in bounds:
        continue
    lo, hi = bounds[p['mesh']]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    if max(abs(c[i] - p['center'][i]) for i in range(3)) > 2e-3:
        err('center mismatch ' + p['id'] + ' %s vs %s' % (c, p['center']))

glo = [min(b[0][i] for b in bounds.values()) for i in range(3)]
ghi = [max(b[1][i] for b in bounds.values()) for i in range(3)]
size = [ghi[i] - glo[i] for i in range(3)]
ctr = [(ghi[i] + glo[i]) / 2 for i in range(3)]
if abs(ctr[0]) > 0.05 or abs(ctr[2]) > 0.05:
    err('not centred x/z: %s' % ctr)
if abs(glo[1]) > 0.01:
    err('bottom not on y=0: %s' % glo[1])
if not 0.95 <= size[0] / 2 / 1.0 <= 1.1:
    err('globe radius not ~1: %s' % (size[0] / 2))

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
if max(esize) > 4.5 * 2.0 + 1e-6:
    err('exploded extent %.2f exceeds 4.5x globe diameter' % max(esize))

layers = {}
for p in mesh_parts:
    layers.setdefault(p['layer'], []).append(p['id'])
if layers and sorted(layers) != list(range(len(layers))):
    err('layers not contiguous from 0: %s' % sorted(layers))
by = {p['id']: p for p in man['parts']}
if 'inner-core' in by and by['inner-core']['layer'] != 0:
    err('inner core not layer 0')
if 'atmosphere' in by and by['atmosphere']['layer'] != max(p['layer'] for p in man['parts']):
    err('atmosphere not highest layer')
if tris > 400000:
    err('too many triangles %d' % tris)
if os.path.getsize(GLB) > 10 * 1024 * 1024:
    err('glb larger than 10 MB')

cnt = collections.Counter(p['group'] for p in mesh_parts)
print('mesh parts', len(mesh_parts), 'of', len(man['parts']))
for gid in gids:
    print('  %-10s meshes %3d' % (gid, cnt[gid]))
print('triangles', tris)
print('file size MB %.2f' % (os.path.getsize(GLB) / 1e6))
print('assembled bounds x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]' % (glo[0], ghi[0], glo[1], ghi[1], glo[2], ghi[2]))
print('exploded size (x,y,z) %.2f x %.2f x %.2f' % tuple(esize))
print('layers', len(layers))
print('ERRORS', len(errors))
for e in errors:
    print('  ', e)
sys.exit(1 if errors else 0)
