import json
import os
import re
import struct
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GLB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'app', 'public', 'models', 'cell.glb')
MAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'app', 'public', 'models', 'cell.manifest.json')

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
if len(mesh_nodes) != len(nodes):
    err('non-mesh nodes present')
for n in nodes:
    if any(k in n for k in ('matrix', 'translation', 'rotation', 'scale')):
        err('node has transform: ' + n.get('name', '?'))
    if 'children' in n:
        err('node has children: ' + n.get('name', '?'))
if len(set(node_names)) != len(node_names):
    err('duplicate node names')
if sorted(g['scenes'][g.get('scene', 0)]['nodes']) != list(range(len(nodes))):
    err('not every node is a scene root')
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
if len(ms) != len(mesh_parts):
    err('duplicate meshes')
gids = [x['id'] for x in man['groups']]
idset = set(ids)
layers = sorted(set(p['layer'] for p in man['parts']))
if layers != list(range(len(layers))):
    err('layers not contiguous from 0: %s' % layers)
for p in man['parts']:
    for k in ('id', 'mesh', 'name', 'group', 'parent', 'description', 'facts', 'center', 'explode', 'layer'):
        if k not in p:
            err('missing key %s in %s' % (k, p.get('id')))
    if p['group'] not in gids:
        err('bad group ' + p['id'])
    if p['parent'] is not None and p['parent'] not in idset:
        err('bad parent ' + p['id'])
    if p['parent'] == p['id']:
        err('self parent ' + p['id'])
    if len(p['center']) != 3 or len(p['explode']) != 3:
        err('bad vec ' + p['id'])
    if not isinstance(p['layer'], int) or p['layer'] < 0:
        err('bad layer ' + p['id'])
    if len(p['facts']) > 3:
        err('too many facts ' + p['id'])
    if not p['description']:
        err('null description ' + p['id'])
    else:
        sc = len([s for s in re.split(r'(?<=[.!?])\s+', p['description'].strip()) if s])
        if sc < 1 or sc > 3:
            err('description sentence count %d: %s' % (sc, p['id']))
    if not p['name']:
        err('empty name ' + p['id'])
for gr in man['groups']:
    for k in ('id', 'name', 'color', 'description'):
        if k not in gr:
            err('missing group key ' + k)
    if not re.match(r'^#[0-9a-fA-F]{6}$', gr.get('color', '')):
        err('bad group colour ' + gr.get('id', '?'))
for k in ('subject', 'title', 'model', 'units', 'up', 'attribution', 'groups', 'parts'):
    if k not in man:
        err('missing manifest key ' + k)
if man.get('subject') != 'cell' or man.get('model') != '/models/cell.glb' or man.get('units') != 'meters' or man.get('up') != 'y' or man.get('title') != 'Plant cell':
    err('manifest header mismatch')
if 'plant' not in ' '.join(p['description'] or '' for p in man['parts'] if p['id'] in ('cell-wall',)).lower() and 'plant' not in ' '.join(' '.join(p['facts']) for p in man['parts'] if p['id'] in ('cell-wall',)).lower():
    err('cell wall does not mention plant-only')
for pid in ('cell-wall', 'plasmodesmata', 'central-vacuole'):
    p = next((q for q in man['parts'] if q['id'] == pid), None)
    if p is None or 'plant' not in (p['description'] + ' '.join(p['facts'])).lower():
        err('plant-only structure not flagged: ' + pid)
if not any('plant' in (p['description'] or '').lower() for p in man['parts'] if p['id'].startswith('chloroplast')):
    err('chloroplast not flagged plant-only')

acc = g['accessors']
tris = 0
bounds = {}
for n in mesh_nodes:
    m = g['meshes'][n['mesh']]
    if len(m['primitives']) != 1:
        err('node has %d primitives: %s' % (len(m['primitives']), n['name']))
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for pr in m['primitives']:
        tris += acc[pr['indices']]['count'] // 3
        if 'COLOR_0' not in pr['attributes']:
            err('no vertex colour: ' + n['name'])
        if 'NORMAL' not in pr['attributes']:
            err('no normals: ' + n['name'])
        a = acc[pr['attributes']['POSITION']]
        for i in range(3):
            lo[i] = min(lo[i], a['min'][i])
            hi[i] = max(hi[i], a['max'][i])
    bounds[n['name']] = (lo, hi)

worst = 0.0
for p in mesh_parts:
    if p['mesh'] not in bounds:
        continue
    lo, hi = bounds[p['mesh']]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    d = max(abs(c[i] - p['center'][i]) for i in range(3))
    worst = max(worst, d)
    if d > 3e-4:
        err('center mismatch %s %s vs %s' % (p['id'], [round(x, 4) for x in c], p['center']))

glo = [min(b[0][i] for b in bounds.values()) for i in range(3)]
ghi = [max(b[1][i] for b in bounds.values()) for i in range(3)]
size = [ghi[i] - glo[i] for i in range(3)]
ctr = [(ghi[i] + glo[i]) / 2 for i in range(3)]
if abs(ctr[0]) > 0.03 or abs(ctr[2]) > 0.03:
    err('not centred x/z: %s' % ctr)
if abs(glo[1]) > 0.005:
    err('bottom not on y=0: %s' % glo[1])
if not 0.9 <= max(size[0], size[2]) <= 1.1:
    err('cell width not about 1: %s' % size)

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
ratio = max(esize) / max(size)
if ratio > 1.6:
    err('explode extent ratio %.2f > 1.6' % ratio)
nparts = len(mesh_parts)
if not 60 <= len(man['parts']) <= 120:
    err('part count outside 60-120')
if tris > 500000:
    err('triangles %d > 500k' % tris)
mb = os.path.getsize(GLB) / 1e6
if mb > 12:
    err('file size %.2f MB > 12' % mb)

cnt = collections.Counter(p['group'] for p in man['parts'])
mcnt = collections.Counter(p['group'] for p in mesh_parts)
print('parts total', len(man['parts']), 'mesh parts', nparts, 'grouping parts', len(man['parts']) - nparts)
for gid in gids:
    print('  %-13s parts %3d meshes %3d' % (gid, cnt[gid], mcnt[gid]))
print('layers', layers)
print('triangles', tris)
print('file size MB %.2f' % mb)
print('assembled size x %.3f y %.3f z %.3f' % tuple(size))
print('exploded size x %.3f y %.3f z %.3f ratio %.2f' % (esize[0], esize[1], esize[2], ratio))
print('max centre error %.6f' % worst)
print('ERRORS', len(errors))
for e in errors:
    print('  ', e)
sys.exit(1 if errors else 0)
