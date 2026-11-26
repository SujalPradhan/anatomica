import json
import os
import struct
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GLB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'app', 'public', 'models', 'plane.glb')
MAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'app', 'public', 'models', 'plane.manifest.json')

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
scene_nodes = set(g['scenes'][g.get('scene', 0)]['nodes'])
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
idset = set(ids)
for p in man['parts']:
    if p['group'] not in gids:
        err('bad group ' + p['id'])
    if p['parent'] is not None and p['parent'] not in idset:
        err('bad parent ' + p['id'])
    if len(p['center']) != 3 or len(p['explode']) != 3:
        err('bad vec ' + p['id'])
    if p['layer'] not in (0, 1, 2, 3):
        err('bad layer ' + p['id'])
    if len(p['facts']) > 3:
        err('too many facts ' + p['id'])
    if p['mesh'] == '' and p['description'] is None:
        err('group part without description ' + p['id'])
    for k in ('id', 'mesh', 'name', 'group', 'parent', 'description', 'facts', 'center', 'explode', 'layer'):
        if k not in p:
            err('missing key %s in %s' % (k, p['id']))
for k in ('subject', 'title', 'model', 'units', 'up', 'attribution', 'groups', 'parts'):
    if k not in man:
        err('missing manifest key ' + k)
if man['subject'] != 'plane' or man['model'] != '/models/plane.glb' or man['units'] != 'meters' or man['up'] != 'y':
    err('manifest header mismatch')


def acc_info(i):
    a = g['accessors'][i]
    return a


tris = 0
meshes = g['meshes']
bounds = {}
for n in nodes:
    if 'mesh' not in n:
        continue
    m = meshes[n['mesh']]
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for pr in m['primitives']:
        tris += acc_info(pr['indices'])['count'] // 3
        a = acc_info(pr['attributes']['POSITION'])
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
        err('center mismatch ' + p['id'] + ' %s vs %s' % (c, p['center']))

glo = [min(b[0][i] for b in bounds.values()) for i in range(3)]
ghi = [max(b[1][i] for b in bounds.values()) for i in range(3)]
size = [ghi[i] - glo[i] for i in range(3)]
ctr = [(ghi[i] + glo[i]) / 2 for i in range(3)]
if abs(ctr[0]) > 0.05 or abs(ctr[2]) > 0.05:
    err('not centred x/z: %s' % ctr)
if abs(glo[1]) > 0.01:
    err('wheels not on y=0: %s' % glo[1])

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

cnt = collections.Counter(p['group'] for p in man['parts'])
mcnt = collections.Counter(p['group'] for p in mesh_parts)
print('parts total', len(man['parts']), 'mesh parts', len(mesh_parts), 'non-mesh', len(man['parts']) - len(mesh_parts))
for gid in gids:
    print('  %-13s parts %3d meshes %3d' % (gid, cnt[gid], mcnt[gid]))
print('mesh parts with null description', len([p for p in mesh_parts if p['description'] is None]), [p['id'] for p in mesh_parts if p['description'] is None])
print('triangles', tris)
print('file size MB %.2f' % (os.path.getsize(GLB) / 1e6))
print('assembled bounds x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]  size (L,H,W) %.2f x %.2f x %.2f' % (glo[0], ghi[0], glo[1], ghi[1], glo[2], ghi[2], size[0], size[1], size[2]))
print('exploded size (x,y,z) %.1f x %.1f x %.1f  max/length = %.2f' % (esize[0], esize[1], esize[2], max(esize) / size[0]))
print('materials', len(g.get('materials', [])))
print('ERRORS', len(errors))
for e in errors:
    print('  ', e)
sys.exit(1 if errors else 0)
