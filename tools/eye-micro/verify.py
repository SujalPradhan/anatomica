import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
M = os.path.join(ROOT, 'app', 'public', 'models')
subject = sys.argv[1]
GLB = os.path.join(M, subject + '.glb')
MAN = os.path.join(M, subject + '.manifest.json')
RAW = os.path.join(HERE, 'build', subject + '_raw.glb')
EXPECT = {'retina': ('eye', 'rod-cell', 'rod'), 'rod': ('retina', None, None)}
errors = []


def err(m):
    errors.append(m)


def load(path):
    raw = open(path, 'rb').read()
    magic, ver, total = struct.unpack('<4sII', raw[:12])
    if magic != b'glTF' or total != len(raw):
        err('bad glb header ' + path)
    clen, ctype = struct.unpack('<I4s', raw[12:20])
    return json.loads(raw[20:20 + clen])


def meshes(g):
    return [n for n in g['nodes'] if 'mesh' in n]


g = load(GLB)
r = load(RAW)
man = json.load(open(MAN))
names = [n['name'] for n in meshes(g)]
if len(set(names)) != len(names):
    err('duplicate node names')
mp = [p for p in man['parts'] if p['mesh']]
if sorted(names) != sorted(p['mesh'] for p in mp):
    err('mesh names differ from manifest: %s' % (set(names) ^ set(p['mesh'] for p in mp)))
ids = [p['id'] for p in man['parts']]
if len(set(ids)) != len(ids):
    err('duplicate ids')
gids = [x['id'] for x in man['groups']]
idset = set(ids)
for p in man['parts']:
    for k in ('id', 'mesh', 'name', 'group', 'parent', 'description', 'facts', 'center', 'explode', 'layer'):
        if k not in p:
            err('missing key %s %s' % (k, p.get('id')))
    if p['group'] not in gids:
        err('bad group ' + p['id'])
    if p['parent'] is not None and p['parent'] not in idset:
        err('bad parent ' + p['id'])
    if len(p['facts']) > 3:
        err('facts >3 ' + p['id'])
    if not p['description'] or len([s for s in re.split(r'(?<=[.!?])\s+', p['description'].strip()) if s]) > 3:
        err('description ' + p['id'])
    if 'drill' in p and p['drill'] != EXPECT[subject][2]:
        err('unexpected drill ' + p['id'])
layers = sorted(set(p['layer'] for p in man['parts']))
if layers != list(range(len(layers))):
    err('layers not contiguous %s' % layers)
parent_level, drill_id, drill_to = EXPECT[subject]
if man.get('subject') != subject or man.get('parentLevel') != parent_level or not man.get('scale'):
    err('manifest header')
if man.get('attribution') != 'Procedural model by Anatomica, based on OpenStax Anatomy and Physiology 2e (CC BY 4.0)':
    err('attribution')
if man.get('model') != '/models/%s.glb' % subject or man.get('units') != 'meters' or man.get('up') != 'y':
    err('manifest model/units/up')
if drill_id:
    dp = [p for p in man['parts'] if p.get('drill')]
    if [p['id'] for p in dp] != [drill_id] or dp[0]['drill'] != drill_to:
        err('drill wiring')
else:
    if any('drill' in p for p in man['parts']):
        err('rod must not drill')
if subject == 'retina':
    want = ['choroid', 'bruchs-membrane', 'rpe', 'photoreceptor-layer', 'outer-limiting-membrane', 'outer-nuclear-layer', 'outer-plexiform-layer', 'inner-nuclear-layer', 'inner-plexiform-layer', 'ganglion-cell-layer', 'nerve-fibre-layer', 'inner-limiting-membrane']
    for i, k in enumerate(want):
        p = next((q for q in man['parts'] if q['id'] == k), None)
        if p is None or p['layer'] != i or p['group'] != k:
            err('layer slab wrong ' + k)

acc = r['accessors']
bounds = {}
tris = 0
for n in meshes(r):
    pr = r['meshes'][n['mesh']]['primitives']
    if len(pr) != 1:
        err('primitives %s' % n['name'])
    a = acc[pr[0]['attributes']['POSITION']]
    bounds[n['name']] = (a['min'], a['max'])
    tris += acc[pr[0]['indices']]['count'] // 3
for p in mp:
    lo, hi = bounds[p['mesh']]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    if max(abs(c[i] - p['center'][i]) for i in range(3)) > 3e-4:
        err('center mismatch ' + p['id'])
glo = [min(b[0][i] for b in bounds.values()) for i in range(3)]
ghi = [max(b[1][i] for b in bounds.values()) for i in range(3)]
size = [ghi[i] - glo[i] for i in range(3)]
if abs((ghi[0] + glo[0]) / 2) > 0.03 or abs((ghi[2] + glo[2]) / 2) > 0.03:
    err('not centred')
if abs(glo[1]) > 0.005:
    err('not on y=0')
if not 0.6 <= max(size) <= 3.0:
    err('bbox %s' % size)
elo = [min(bounds[p['mesh']][0][i] + p['explode'][i] for p in mp) for i in range(3)]
ehi = [max(bounds[p['mesh']][1][i] + p['explode'][i] for p in mp) for i in range(3)]
esize = [ehi[i] - elo[i] for i in range(3)]
ratio = max(esize) / max(size)
if ratio > 1.5:
    err('explode ratio %.2f' % ratio)
if len(mp) > 160:
    err('meshes > 160')
mb = os.path.getsize(GLB) / 1e6
if mb > 3:
    err('size %.2f MB' % mb)
if 'EXT_meshopt_compression' not in (g.get('extensionsUsed') or []):
    err('not meshopt compressed')
print('subject', subject, 'meshes', len(mp), 'parts', len(man['parts']), 'groups', len(gids))
print('layers', layers, 'triangles', tris, 'size MB %.2f' % mb)
print('bbox %.3f %.3f %.3f' % tuple(size), 'explode bbox %.3f %.3f %.3f ratio %.2f' % (tuple(esize) + (ratio,)))
print('ERRORS', len(errors))
for e in errors:
    print('  ', e)
sys.exit(1 if errors else 0)
