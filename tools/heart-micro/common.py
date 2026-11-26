import os
import sys
import json
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
import lib
from lib import M, hex_lin

ATTR = 'Procedural model by Anatomica, based on OpenStax Anatomy and Physiology 2e (CC BY 4.0)'


def lin(c):
    return hex_lin(c) if isinstance(c, str) else tuple(c)


def merge(items):
    m = M()
    cols = []
    for g, c in items:
        n = len(g.v)
        if callable(c):
            cl = [lin(c(p)) for p in g.v]
        elif isinstance(c, list):
            cl = [lin(x) for x in c]
        else:
            cl = [lin(c)] * n
        m.add(g)
        cols.extend(cl)
    return m, cols


def mix(a, b, t):
    a = hex_lin(a) if isinstance(a, str) else a
    b = hex_lin(b) if isinstance(b, str) else b
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def make_obj(name, mesh, cols, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(mesh.v, [], mesh.f)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    vals = []
    for c in cols:
        vals.extend((c[0], c[1], c[2], 1.0))
    attr.data.foreach_set('color', vals)
    me.materials.append(mat)
    return ob


def _axis_list(h, ih, step):
    n = max(1, int(math.ceil(2 * ih / step))) if ih > 1e-6 else 1
    inner = [-ih + 2 * ih * i / n for i in range(n + 1)] if ih > 1e-6 else [0.0]
    ts = (0.3, 0.62, 0.88, 1.0)
    hi = [ih + (h - ih) * t for t in ts]
    lo = [-v for v in reversed(hi)]
    return lo + inner + hi


def rbox(lo, hi, r, step=0.06):
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    h = [(hi[i] - lo[i]) / 2 for i in range(3)]
    r = min(r, min(h) * 0.98)
    ih = [h[i] - r for i in range(3)]
    lists = [_axis_list(h[i], ih[i], step) for i in range(3)]
    ids = {}
    vl = []
    faces = []

    def vid(q):
        k = tuple(round(x, 6) for x in q)
        if k not in ids:
            kk = [max(-ih[i], min(ih[i], q[i])) for i in range(3)]
            d = [q[i] - kk[i] for i in range(3)]
            l = math.sqrt(sum(x * x for x in d))
            if l < 1e-9:
                p = list(q)
            else:
                p = [kk[i] + r * d[i] / l for i in range(3)]
            ids[k] = len(vl)
            vl.append((p[0] + c[0], p[1] + c[1], p[2] + c[2]))
        return ids[k]

    for axis in range(3):
        a1 = (axis + 1) % 3
        a2 = (axis + 2) % 3
        for s in (-1, 1):
            A = lists[a1]
            B = lists[a2]
            for i in range(len(A) - 1):
                for j in range(len(B) - 1):
                    quad = []
                    for (ii, jj) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        q = [0.0, 0.0, 0.0]
                        q[axis] = s * h[axis]
                        q[a1] = A[ii]
                        q[a2] = B[jj]
                        quad.append(vid(q))
                    p0, p1, p2 = (Vector(vl[quad[k]]) for k in range(3))
                    nrm = (p1 - p0).cross(p2 - p1)
                    cen = (p0 + p2) / 2 - Vector(c)
                    if nrm.dot(cen) < 0:
                        quad.reverse()
                    faces.append(tuple(quad))
    return M(vl, faces)


def disp(mesh, fn):
    out = []
    for p in mesh.v:
        d = fn(p)
        out.append((p[0] + d[0], p[1] + d[1], p[2] + d[2]))
    return M(out, mesh.f)


def slide_clip(mesh, d, rect):
    x0, x1, y0, y1 = rect
    d = Vector(d).normalized()
    out = []
    for p in mesh.v:
        best = None
        for ax, lo, hi in ((0, x0, x1), (1, y0, y1)):
            if abs(d[ax]) < 1e-6:
                continue
            if p[ax] > hi:
                t = (hi - p[ax]) / d[ax]
            elif p[ax] < lo:
                t = (lo - p[ax]) / d[ax]
            else:
                continue
            if best is None or abs(t) > abs(best):
                best = t
        if best is None:
            out.append(tuple(p))
        else:
            q = Vector(p) + d * best
            out.append((q.x, q.y, q.z))
    return M(out, mesh.f)


def seg_range(p0, d, rect):
    x0, x1, y0, y1 = rect
    t0, t1 = -1e9, 1e9
    for ax, lo, hi in ((0, x0, x1), (1, y0, y1)):
        if abs(d[ax]) < 1e-9:
            if p0[ax] < lo or p0[ax] > hi:
                return None
            continue
        ta = (lo - p0[ax]) / d[ax]
        tb = (hi - p0[ax]) / d[ax]
        if ta > tb:
            ta, tb = tb, ta
        t0 = max(t0, ta)
        t1 = min(t1, tb)
    if t1 <= t0:
        return None
    return t0, t1


def ellipse_scale(mesh, center, sy, sz):
    out = []
    for p in mesh.v:
        out.append((p[0], center[1] + (p[1] - center[1]) * sy, center[2] + (p[2] - center[2]) * sz))
    return M(out, mesh.f)


class Level:
    def __init__(self, subject, title, scale, parent_level, groups, meta, target=2.4, fit='xy'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.subject = subject
        self.title = title
        self.scale = scale
        self.parent_level = parent_level
        self.groups = groups
        self.meta = meta
        self.target = target
        self.fit = fit
        self.parts = []

    def add(self, pid, name, group, geom, layer, color=None, parent=None, alpha=1.0, rough=0.38, coat=0.25, emit=0.0, ex=(0, 0, 0), drill=None):
        if isinstance(geom, tuple):
            mesh, cols = geom
        else:
            mesh = geom
            cols = [lin(color)] * len(mesh.v)
        assert pid in self.meta, 'no meta for ' + pid
        mat = lib.material('#ffffff', alpha, rough, coat, emit)
        ob = make_obj(pid, mesh, cols, mat)
        self.parts.append(dict(id=pid, name=name, group=group, layer=layer, parent=parent, ob=ob, ex=Vector(ex), drill=drill))
        return ob

    def finish(self):
        P = self.parts
        vs = [v.co for p in P for v in p['ob'].data.vertices]
        lo = [min(v[i] for v in vs) for i in range(3)]
        hi = [max(v[i] for v in vs) for i in range(3)]
        ext = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
        ref = max(ext[0], ext[1]) if self.fit == 'xy' else max(ext)
        s = self.target / ref
        T = Matrix.Translation((-(lo[0] + hi[0]) / 2 * s, -(lo[1] + hi[1]) / 2 * s, -lo[2] * s)) @ Matrix.Scale(s, 4)
        for p in P:
            p['ob'].data.transform(T)
            p['ob'].data.update()
        lib.smooth_all([p['ob'] for p in P])
        parts = []
        for p in P:
            vv = [v.co for v in p['ob'].data.vertices]
            l = [min(v[i] for v in vv) for i in range(3)]
            h = [max(v[i] for v in vv) for i in range(3)]
            c = [(l[i] + h[i]) / 2 for i in range(3)]
            e = p['ex'] * s
            d, f = self.meta[p['id']]
            o = {'id': p['id'], 'mesh': p['id'], 'name': p['name'], 'group': p['group'], 'parent': p['parent'], 'description': d, 'facts': f,
                 'center': [round(c[0], 5), round(c[2], 5), round(-c[1], 5)], 'explode': [round(e.x, 4), round(e.z, 4), round(-e.y, 4)], 'layer': p['layer']}
            if p['drill']:
                o['drill'] = p['drill']
            parts.append(o)
        man = {'subject': self.subject, 'parentLevel': self.parent_level, 'scale': self.scale, 'title': self.title, 'model': '/models/%s.glb' % self.subject,
               'units': 'meters', 'up': 'y', 'attribution': ATTR, 'groups': self.groups, 'parts': parts}
        mp = os.path.join(ROOT, 'app', 'public', 'models', self.subject + '.manifest.json')
        json.dump(man, open(mp, 'w'), indent=1)
        raw = os.path.join(HERE, 'build', self.subject + '_raw.glb')
        bpy.ops.object.select_all(action='DESELECT')
        for p in P:
            p['ob'].select_set(True)
        bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                                  export_materials='EXPORT', export_cameras=False, export_lights=False, export_normals=True,
                                  export_texcoords=False, export_vertex_color='MATERIAL')
        print('EXPORTED', raw, len(P), 'meshes scale', s)
