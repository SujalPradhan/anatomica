import math
import random
import bpy
from mathutils import Vector, Matrix, Euler, noise

_CS = {}


def hex_lin(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


class M:
    def __init__(self, v=None, f=None):
        self.v = list(v) if v else []
        self.f = [tuple(x) for x in f] if f else []

    def add(self, o):
        k = len(self.v)
        self.v.extend(o.v)
        self.f.extend([tuple(i + k for i in f) for f in o.f])
        return self

    def flip(self):
        return M(self.v, [tuple(reversed(f)) for f in self.f])

    def xf(self, center=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        R = Euler(rot, 'XYZ').to_matrix()
        c = Vector(center)
        out = []
        for p in self.v:
            q = R @ Vector((p[0] * scale[0], p[1] * scale[1], p[2] * scale[2])) + c
            out.append((q.x, q.y, q.z))
        return M(out, self.f)

    def mat(self, m):
        out = []
        for p in self.v:
            q = m @ Vector(p)
            out.append((q.x, q.y, q.z))
        return M(out, self.f)

    def volume(self):
        s = 0.0
        for f in self.f:
            a = Vector(self.v[f[0]])
            for i in range(1, len(f) - 1):
                b = Vector(self.v[f[i]])
                c = Vector(self.v[f[i + 1]])
                s += a.dot(b.cross(c))
        return s / 6.0

    def bounds(self):
        xs = [p[0] for p in self.v]
        ys = [p[1] for p in self.v]
        zs = [p[2] for p in self.v]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def cube_sphere(n):
    if n in _CS:
        return _CS[n]
    ids = {}
    vl = []
    faces = []

    def vid(p):
        k = (round(p[0], 6), round(p[1], 6), round(p[2], 6))
        if k not in ids:
            ids[k] = len(vl)
            vl.append(k)
        return ids[k]

    for axis in range(3):
        for s in (-1, 1):
            for i in range(n):
                for j in range(n):
                    def pt(a, b):
                        p = [0, 0, 0]
                        p[axis] = s
                        p[(axis + 1) % 3] = -1 + 2 * a / n
                        p[(axis + 2) % 3] = -1 + 2 * b / n
                        return p
                    q = [vid(pt(i, j)), vid(pt(i + 1, j)), vid(pt(i + 1, j + 1)), vid(pt(i, j + 1))]
                    if s < 0:
                        q.reverse()
                    faces.append(tuple(q))
    _CS[n] = (vl, faces)
    return _CS[n]


class Blob:
    def __init__(self, center, radii, rot=(0, 0, 0), wob=0.0, seed=0, freq=1.6, p=2.0, wob2=0.0):
        self.center = Vector(center)
        self.radii = tuple(radii)
        self.rot = rot
        self.wob = wob
        self.wob2 = wob2
        self.seed = seed
        self.freq = freq
        self.p = p
        self.R = Euler(rot, 'XYZ').to_matrix()
        r = random.Random(seed)
        self.off = Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))

    def shrunk(self, t):
        b = Blob(self.center, [max(1e-4, r - t) for r in self.radii], self.rot, self.wob, self.seed, self.freq, self.p, self.wob2)
        return b

    def local(self, d, off=0.0):
        r = 1 + self.wob * noise.noise(Vector(d) * self.freq + self.off)
        if self.wob2:
            r += self.wob2 * noise.noise(Vector(d) * self.freq * 3.1 + self.off * 0.7)
        return Vector((d[0] * r * self.radii[0] + d[0] * off, d[1] * r * self.radii[1] + d[1] * off, d[2] * r * self.radii[2] + d[2] * off))

    def pt(self, d, off=0.0):
        return self.R @ self.local(d, off) + self.center

    def nrm(self, d):
        n = Vector((d[0] / self.radii[0], d[1] / self.radii[1], d[2] / self.radii[2]))
        return (self.R @ n).normalized()

    def inside(self, p, margin=0.0):
        q = self.R.transposed() @ (Vector(p) - self.center)
        s = 0.0
        for i in range(3):
            s += (q[i] / max(1e-6, self.radii[i] - margin)) ** 2
        return s < 1.0

    def mesh(self, n=16):
        vl, faces = cube_sphere(n)
        out = []
        for (x, y, z) in vl:
            a, b, c = (math.tan(t * math.pi / 4) for t in (x, y, z))
            if self.p == 2.0:
                l = math.sqrt(a * a + b * b + c * c)
            else:
                l = (abs(a) ** self.p + abs(b) ** self.p + abs(c) ** self.p) ** (1.0 / self.p)
            d = (a / l, b / l, c / l)
            q = self.R @ self.local(d) + self.center
            out.append((q.x, q.y, q.z))
        return M(out, faces)

    def shell(self, thick, n=16):
        return self.mesh(n).add(self.shrunk(thick).mesh(n).flip())


def sphere(center, r, n=4, wob=0.0, seed=0, freq=2.0):
    return Blob(center, (r, r, r), (0, 0, 0), wob, seed, freq).mesh(n)


def lathe(profile, seg=12, closed_ends=False):
    rings = len(profile)
    v = []
    for (r, z) in profile:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((r * math.cos(a), r * math.sin(a), z))
    f = []
    for i in range(rings - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            f.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    m = M(v, f)
    if closed_ends:
        c0 = len(m.v)
        m.v.append((0, 0, profile[0][1]))
        c1 = len(m.v)
        m.v.append((0, 0, profile[-1][1]))
        for k in range(seg):
            k2 = (k + 1) % seg
            m.f.append((c0, k2, k))
            m.f.append((c1, (rings - 1) * seg + k, (rings - 1) * seg + k2))
    return m


def torus(R, r, a=14, b=8):
    prof_pts = []
    v = []
    for i in range(a):
        t = 2 * math.pi * i / a
        for j in range(b):
            s = 2 * math.pi * j / b
            rr = R + r * math.cos(s)
            v.append((rr * math.cos(t), rr * math.sin(t), r * math.sin(s)))
    f = []
    for i in range(a):
        i2 = (i + 1) % a
        for j in range(b):
            j2 = (j + 1) % b
            f.append((i * b + j, i2 * b + j, i2 * b + j2, i * b + j2))
    m = M(v, f)
    if m.volume() < 0:
        m = m.flip()
    return m


def orient_z(n):
    n = Vector(n).normalized()
    q = Vector((0, 0, 1)).rotation_difference(n)
    return q.to_matrix().to_4x4()


def catmull(pts, sub=4):
    P = [Vector(p) for p in pts]
    if len(P) < 3:
        return P
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in range(sub):
            t = s / sub
            t2 = t * t
            t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return out


def tube(pts, radius, sides=8, cap=True):
    P = [Vector(p) for p in pts]
    n = len(P)
    if isinstance(radius, (int, float)):
        rad = [radius] * n
    else:
        rad = list(radius)
    T = []
    for i in range(n):
        a = P[max(0, i - 1)]
        b = P[min(n - 1, i + 1)]
        t = (b - a)
        T.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    t0 = T[0]
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    v = []
    for i in range(n):
        if i > 0:
            nrm = nrm - T[i] * nrm.dot(T[i])
            nrm = nrm.normalized() if nrm.length > 1e-9 else Vector((0, 1, 0))
        b = T[i].cross(nrm)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            q = P[i] + (nrm * math.cos(a) + b * math.sin(a)) * rad[i]
            v.append((q.x, q.y, q.z))
    f = []
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            f.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k))
    m = M(v, f)
    if cap:
        c0 = len(m.v)
        m.v.append((P[0].x, P[0].y, P[0].z))
        c1 = len(m.v)
        m.v.append((P[-1].x, P[-1].y, P[-1].z))
        for k in range(sides):
            k2 = (k + 1) % sides
            m.f.append((c0, k2, k))
            m.f.append((c1, (n - 1) * sides + k, (n - 1) * sides + k2))
    return m


def grid(fn, nu, nv, wrap_u=False):
    v = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            q = fn(i / nu, j / nv)
            v.append((q[0], q[1], q[2]))
    f = []
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            f.append((a, a + (nv + 1), a + (nv + 1) + 1, a + 1))
    return M(v, f)


_MATS = {}


def material(color, alpha=1.0, rough=0.38, coat=0.25, emit=0.0):
    key = (color, round(alpha, 3), round(rough, 3), round(coat, 3), round(emit, 3))
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new('m%d' % len(_MATS))
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Alpha'].default_value = alpha
    bsdf.inputs['Metallic'].default_value = 0.0
    try:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.25
    except KeyError:
        pass
    if emit > 0:
        nt.links.new(ca.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emit
    m.use_backface_culling = False
    _MATS[key] = m
    return m


def make_object(name, mesh, color, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(mesh.v, [], mesh.f)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    lin = hex_lin(color)
    vals = []
    for _ in me.vertices:
        vals.extend((lin[0], lin[1], lin[2], 1.0))
    attr.data.foreach_set('color', vals)
    me.materials.append(mat)
    return ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def box_obj(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new('cutter')
    me.from_pydata(v, [], f)
    me.update()
    ob = bpy.data.objects.new('cutter', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def boolcut(ob, lo, hi):
    cutter = box_obj(lo, hi)
    md = ob.modifiers.new('b', 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = cutter
    md.solver = 'EXACT'
    before = len(ob.data.vertices)
    apply_mods(ob)
    bpy.data.objects.remove(cutter)
    assert len(ob.data.vertices) > 0, 'empty after cut ' + ob.name
    return ob


def solidify(ob, t, offset=0.0):
    md = ob.modifiers.new('s', 'SOLIDIFY')
    md.thickness = t
    md.offset = offset
    apply_mods(ob)
    return ob


def smooth_all(obs, angle=0.75):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.shade_smooth()
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=angle)
    except Exception:
        pass


def world_bounds(ob):
    vs = [v.co for v in ob.data.vertices]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    return lo, hi
