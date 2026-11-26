import os
import re
import sys
import json
import math
import random
import bpy
from mathutils import Vector, Euler, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
import lib
from lib import Blob, M, tube, catmull, lathe, torus, sphere, orient_z, grid, hex_lin

ATTR = 'Procedural model by Anatomica, based on OpenStax Anatomy and Physiology 2e (CC BY 4.0)'
RAW = os.path.join(HERE, 'raw')
OUTM = os.path.join(ROOT, 'app', 'public', 'models')


class CM(M):
    def __init__(self):
        M.__init__(self)
        self.c = []

    def add(self, o, color=None):
        M.add(self, o)
        if color is None and getattr(o, 'c', None):
            self.c.extend(o.c)
        else:
            lin = hex_lin(color or '#ffffff')
            self.c.extend([lin] * len(o.v))
        return self


def paint(m, fn):
    cm = CM()
    cm.v = list(m.v)
    cm.f = list(m.f)
    cm.c = [hex_lin(fn(Vector(p))) if isinstance(fn(Vector(p)), str) else fn(Vector(p)) for p in m.v]
    return cm


def lerp_hex(a, b, t):
    t = max(0.0, min(1.0, t))
    la, lb = hex_lin(a), hex_lin(b)
    return tuple(la[i] * (1 - t) + lb[i] * t for i in range(3))


def slug(s):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')


_MAT = {}


def material(alpha, rough, coat, emit, ecol):
    key = (round(alpha, 3), round(rough, 3), round(coat, 3), round(emit, 3), ecol)
    if key in _MAT:
        return _MAT[key]
    m = bpy.data.materials.new('m%d' % len(_MAT))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Alpha'].default_value = alpha
    b.inputs['Metallic'].default_value = 0.0
    try:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.25
    except KeyError:
        pass
    if emit > 0:
        l = hex_lin(ecol)
        b.inputs['Emission Color'].default_value = (l[0], l[1], l[2], 1)
        b.inputs['Emission Strength'].default_value = emit
    m.use_backface_culling = False
    _MAT[key] = m
    return m


def bcut(mesh, lo, hi):
    me = bpy.data.meshes.new('t')
    me.from_pydata(mesh.v, [], mesh.f)
    me.update()
    ob = bpy.data.objects.new('t', me)
    bpy.context.scene.collection.objects.link(ob)
    cutter = lib.box_obj(lo, hi)
    md = ob.modifiers.new('b', 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = cutter
    md.solver = 'EXACT'
    lib.apply_mods(ob)
    bpy.data.objects.remove(cutter)
    out = M([tuple(v.co) for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
    bpy.data.objects.remove(ob)
    return out


class Level:
    def __init__(self, subject, title, parent, scale, groups, target=2.6):
        self.subject = subject
        self.title = title
        self.parent = parent
        self.scale = scale
        self.groups = groups
        self.target = target
        self.parts = []
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def part(self, id, name, group, mesh, color, layer, desc, facts, parent=None, alpha=1.0, rough=0.4, coat=0.25, emit=0.0, ex=(0, 0, 0), drill=None):
        assert id not in [p['id'] for p in self.parts], id
        assert len(mesh.v) > 0, 'empty mesh ' + id
        assert 1 <= len(facts) + 1 and len(facts) <= 3
        self.parts.append(dict(id=id, name=name, group=group, mesh=mesh, color=color, layer=layer, desc=desc, facts=facts, parent=parent, alpha=alpha, rough=rough, coat=coat, emit=emit, ex=Vector(ex), drill=drill))

    def finalize(self, name):
        allv = [p for q in self.parts for p in q['mesh'].v]
        lo = [min(v[i] for v in allv) for i in range(3)]
        hi = [max(v[i] for v in allv) for i in range(3)]
        size = [hi[i] - lo[i] for i in range(3)]
        s = self.target / max(size)
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        objs = []
        for q in self.parts:
            m = q['mesh']
            q['mesh'] = None
            vs = [((v[0] - cx) * s, (v[1] - cy) * s, (v[2] - lo[2]) * s) for v in m.v]
            me = bpy.data.meshes.new(q['name'])
            me.from_pydata(vs, [], m.f)
            me.update()
            ob = bpy.data.objects.new(q['name'], me)
            bpy.context.scene.collection.objects.link(ob)
            attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
            vals = []
            cols = getattr(m, 'c', None)
            if cols:
                assert len(cols) == len(vs), q['id']
                for c in cols:
                    vals.extend((c[0], c[1], c[2], 1.0))
            else:
                lin = hex_lin(q['color'])
                for _ in vs:
                    vals.extend((lin[0], lin[1], lin[2], 1.0))
            attr.data.foreach_set('color', vals)
            me.materials.append(material(q['alpha'], q['rough'], q['coat'], q['emit'], q['color']))
            q['ob'] = ob
            q['vs'] = vs
            objs.append(ob)
        lib.smooth_all(objs)
        gl = lambda v: (v[0], v[2], -v[1])
        parts = []
        for q in self.parts:
            vs = q['vs']
            l = [min(v[i] for v in vs) for i in range(3)]
            h = [max(v[i] for v in vs) for i in range(3)]
            c = gl([(l[i] + h[i]) / 2 for i in range(3)])
            e = gl(q['ex'] * s)
            d = {'id': q['id'], 'mesh': q['name'], 'name': q['name'], 'group': q['group'], 'parent': q['parent'], 'description': q['desc'], 'facts': q['facts'], 'center': [round(x, 5) for x in c], 'explode': [round(x, 4) for x in e], 'layer': q['layer']}
            if q['drill']:
                d['drill'] = q['drill']
            parts.append(d)
        man = {'subject': self.subject, 'parentLevel': self.parent, 'scale': self.scale, 'title': self.title, 'model': '/models/%s.glb' % self.subject, 'units': 'meters', 'up': 'y', 'attribution': ATTR, 'groups': self.groups, 'parts': parts}
        os.makedirs(RAW, exist_ok=True)
        os.makedirs(OUTM, exist_ok=True)
        json.dump(man, open(os.path.join(OUTM, self.subject + '.manifest.json'), 'w'), indent=1)
        bpy.ops.object.select_all(action='DESELECT')
        for q in self.parts:
            q['ob'].select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(RAW, self.subject + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_cameras=False, export_lights=False, export_normals=True, export_texcoords=False, export_vertex_color='MATERIAL')
        print('EXPORTED', self.subject, len(self.parts), 'meshes scale', s)


def taper_tube(pts, r0, r1, sides=8, sub=4, flare=1.0):
    pc = catmull(pts, sub)
    n = len(pc)
    rad = []
    for i in range(n):
        t = i / (n - 1)
        r = r0 + (r1 - r0) * t
        r *= 1 + (flare - 1) * max(0.0, 1 - t * 5)
        rad.append(r)
    return tube(pc, rad, sides)


def branch_tree(rng, root, direction, length, r0, depth, spread=0.5, spines=None, sides=6, rmin=0.0022, bias=None, curl=0.3):
    out = M()
    d = Vector(direction).normalized()
    p0 = Vector(root)
    pts = [p0]
    n = 4
    cur = p0
    dd = d.copy()
    for i in range(n):
        dd = (dd + Vector((rng.uniform(-curl, curl), rng.uniform(-curl, curl), rng.uniform(-curl, curl)))).normalized()
        if bias is not None:
            dd = (dd + Vector(bias) * 0.18).normalized()
        cur = cur + dd * length / n
        pts.append(cur)
    r1 = max(rmin, r0 * 0.55)
    out.add(taper_tube(pts, r0, r1, sides, 3))
    ends = []
    if spines is not None:
        k = max(2, int(length / 0.045))
        pc = catmull(pts, 3)
        for j in range(k):
            q = pc[int((j + 0.5) / k * (len(pc) - 1))]
            side = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
            spines.append((q, side, r0))
    if depth > 0:
        for b in range(2):
            ax = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            nd = (dd + ax * spread).normalized()
            if bias is not None:
                nd = (nd + Vector(bias) * 0.2).normalized()
            out.add(branch_tree(rng, cur, nd, length * rng.uniform(0.6, 0.8), r1 * 0.95, depth - 1, spread, spines, sides, rmin, bias, curl))
    else:
        ends.append(cur)
    return out


def spine_mesh(p, side, rr, size=0.02):
    pts = [p, p + side * size * 0.9, p + side * size * 1.5]
    neck = tube(pts, [size * 0.18, size * 0.14, size * 0.14], 5)
    head = Blob(pts[-1] + side * size * 0.25, (size * 0.42, size * 0.42, size * 0.5), (0, 0, 0), 0.0, 1).mesh(2)
    return neck.add(head)


def put(cm, c, k=1.0, rot=(0, 0, 0)):
    o = CM()
    m = cm.xf(c, rot, (k, k, k))
    o.v = m.v
    o.f = m.f
    o.c = list(cm.c)
    return o


def shellcut(mesh, t, cut=None):
    if mesh.volume() < 0:
        mesh = mesh.flip()
    me = bpy.data.meshes.new('t')
    me.from_pydata(mesh.v, [], mesh.f)
    me.update()
    ob = bpy.data.objects.new('t', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('s', 'SOLIDIFY')
    md.thickness = t
    md.offset = -1.0
    lib.apply_mods(ob)
    if cut:
        cutter = lib.box_obj(*cut)
        md = ob.modifiers.new('b', 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = cutter
        md.solver = 'EXACT'
        lib.apply_mods(ob)
        bpy.data.objects.remove(cutter)
    out = M([tuple(v.co) for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
    bpy.data.objects.remove(ob)
    return out
