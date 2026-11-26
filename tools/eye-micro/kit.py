import os
import sys
import json
import re
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib
from lib import M, material, hex_lin, solidify, boolcut

ATTRIBUTION = 'Procedural model by Anatomica, based on OpenStax Anatomy and Physiology 2e (CC BY 4.0)'
PARTS = []


def slug(s):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()


def merge(comps):
    out = M()
    cols = []
    for m, c in comps:
        out.add(m)
        if callable(c):
            cols.extend([c(p) for p in m.v])
        else:
            cols.extend([c] * len(m.v))
    return out, cols


def make_multi(name, comps, mat):
    mesh, cols = merge(comps)
    me = bpy.data.meshes.new(name)
    me.from_pydata(mesh.v, [], mesh.f)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    vals = []
    cache = {}
    for c in cols:
        if c not in cache:
            cache[c] = hex_lin(c)
        l = cache[c]
        vals.extend((l[0], l[1], l[2], 1.0))
    attr.data.foreach_set('color', vals)
    me.materials.append(mat)
    return ob


def part(pid, name, group, layer, comps, parent=None, alpha=1.0, rough=0.38, coat=0.25, drill=None, ex=(0, 0, 0), solid=None, cut=None):
    if not isinstance(comps, list):
        raise SystemExit('comps must be list')
    base = comps[0][1] if isinstance(comps[0][1], str) else '#ffffff'
    ob = make_multi(name, comps, material(base, alpha, rough, coat, 0.0))
    if solid:
        solidify(ob, solid)
    if cut:
        boolcut(ob, cut[0], cut[1])
    lo, hi = lib.world_bounds(ob)
    PARTS.append(dict(id=pid, name=name, group=group, layer=layer, parent=parent, drill=drill, ex=ex, ob=ob, lo=lo, hi=hi))
    return ob


def g3(v):
    return [v[0], v[2], -v[1]]


def finish(subject, title, scale, parentLevel, groups, meta, out_glb, out_man):
    ids = set()
    for p in PARTS:
        assert p['id'] not in ids, p['id']
        ids.add(p['id'])
    lib.smooth_all([p['ob'] for p in PARTS])
    parts = []
    for p in PARTS:
        lo, hi = p['lo'], p['hi']
        c = g3([(lo[i] + hi[i]) / 2 for i in range(3)])
        desc, facts = meta[p['id']]
        d = {'id': p['id'], 'mesh': p['name'], 'name': p['name'], 'group': p['group'], 'parent': p['parent'], 'description': desc, 'facts': facts, 'center': [round(x, 5) for x in c], 'explode': [round(x, 4) for x in g3(p['ex'])], 'layer': p['layer']}
        if p['drill']:
            d['drill'] = p['drill']
        parts.append(d)
    man = {'subject': subject, 'parentLevel': parentLevel, 'scale': scale, 'title': title, 'model': '/models/%s.glb' % subject, 'units': 'meters', 'up': 'y', 'attribution': ATTRIBUTION, 'groups': groups, 'parts': parts}
    json.dump(man, open(out_man, 'w'), indent=1)
    bpy.ops.object.select_all(action='DESELECT')
    for p in PARTS:
        p['ob'].select_set(True)
    bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_cameras=False, export_lights=False, export_normals=True, export_texcoords=False, export_vertex_color='MATERIAL')
    print('EXPORTED', out_glb, len(PARTS))
