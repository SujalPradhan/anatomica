import math
import bpy
import bmesh

XN = 18.8


def X(s):
    return XN - s


def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vmul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def vlen(a):
    return math.sqrt(vdot(a, a))


def vnorm(a):
    l = vlen(a)
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 0.0, 1.0)


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def clean_face(f):
    out = []
    for i in f:
        if not out or out[-1] != i:
            out.append(i)
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    if len(set(out)) < 3:
        return None
    return tuple(out)


class Mesh:
    def __init__(self, v=None, f=None):
        self.v = list(v) if v else []
        self.f = list(f) if f else []

    def add(self, other):
        o = len(self.v)
        self.v.extend(other.v)
        self.f.extend([tuple(i + o for i in f) for f in other.f])
        return self

    def tf(self, fn):
        return Mesh([fn(p) for p in self.v], self.f)

    def move(self, dx=0.0, dy=0.0, dz=0.0):
        return self.tf(lambda p: (p[0] + dx, p[1] + dy, p[2] + dz))

    def bounds(self):
        xs = [p[0] for p in self.v]
        ys = [p[1] for p in self.v]
        zs = [p[2] for p in self.v]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def join(meshes):
    m = Mesh()
    for x in meshes:
        m.add(x)
    return m


def loft(rings, closed_v=True, closed_u=False, cap_start=False, cap_end=False):
    m = Mesh()
    idx = []
    for ring in rings:
        ids = []
        for j, p in enumerate(ring):
            if j > 0 and vlen(vsub(p, ring[0])) < 1e-7:
                ids.append(ids[0])
                continue
            m.v.append(p)
            ids.append(len(m.v) - 1)
        idx.append(ids)
    n = len(rings[0])
    nr = len(rings)
    last_u = nr if closed_u else nr - 1
    last_v = n if closed_v else n - 1
    for i in range(last_u):
        a = idx[i]
        b = idx[(i + 1) % nr]
        for j in range(last_v):
            j2 = (j + 1) % n
            f = clean_face((a[j], a[j2], b[j2], b[j]))
            if f:
                m.f.append(f)
    if cap_start:
        f = clean_face(tuple(idx[0]))
        if f:
            m.f.append(f)
    if cap_end:
        f = clean_face(tuple(reversed(idx[-1])))
        if f:
            m.f.append(f)
    return m


def revolve(profile, segs=32, closed_profile=False, origin=(0.0, 0.0, 0.0), cap_start=False, cap_end=False):
    rings = []
    for (u, r) in profile:
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            ring.append((origin[0] + u, origin[1] + r * math.cos(a), origin[2] + r * math.sin(a)))
        rings.append(ring)
    return loft(rings, closed_v=True, closed_u=closed_profile, cap_start=cap_start, cap_end=cap_end)


def box(x0, x1, y0, y1, z0, z1):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return Mesh(v, f)


def sbox(s0, s1, y0, y1, z0, z1):
    return box(X(s1), X(s0), y0, y1, z0, z1)


def frame_of(t):
    ref = (0.0, 0.0, 1.0) if abs(t[2]) < 0.95 else (1.0, 0.0, 0.0)
    n1 = vnorm(vcross(t, ref))
    n2 = vcross(t, n1)
    return n1, n2


def tube(p0, p1, r0, r1=None, seg=12, caps=True):
    if r1 is None:
        r1 = r0
    t = vnorm(vsub(p1, p0))
    n1, n2 = frame_of(t)
    rings = []
    for p, r in ((p0, r0), (p1, r1)):
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ring.append(vadd(p, vadd(vmul(n1, r * math.cos(a)), vmul(n2, r * math.sin(a)))))
        rings.append(ring)
    return loft(rings, True, False, caps, caps)


def tube_path(pts, r, seg=8, caps=True, radii=None):
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        t = vnorm(vsub(b, a))
        n1, n2 = frame_of(t)
        rr = radii[i] if radii else r
        ring = []
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            ring.append(vadd(p, vadd(vmul(n1, rr * math.cos(ang)), vmul(n2, rr * math.sin(ang)))))
        rings.append(ring)
    return loft(rings, True, False, caps, caps)


def poly_prism(poly, x0, x1):
    r0 = [(x0, y, z) for (y, z) in poly]
    r1 = [(x1, y, z) for (y, z) in poly]
    return loft([r0, r1], True, False, True, True)


def poly_prism_s(poly, s0, s1):
    return poly_prism(poly, X(s1), X(s0))


def solidify(m, t, ref=None):
    nv = len(m.v)
    fn = []
    for f in m.f:
        nx = ny = nz = 0.0
        for i in range(len(f)):
            a = m.v[f[i]]
            b = m.v[f[(i + 1) % len(f)]]
            nx += (a[1] - b[1]) * (a[2] + b[2])
            ny += (a[2] - b[2]) * (a[0] + b[0])
            nz += (a[0] - b[0]) * (a[1] + b[1])
        fn.append((nx, ny, nz))
    faces = list(m.f)
    if ref is not None:
        tot = 0.0
        for f, n in zip(faces, fn):
            c = (sum(m.v[i][0] for i in f) / len(f), sum(m.v[i][1] for i in f) / len(f), sum(m.v[i][2] for i in f) / len(f))
            d = vsub(c, ref(c))
            tot += vdot(vnorm(n), d)
        if tot < 0:
            faces = [tuple(reversed(f)) for f in faces]
            fn = [(-n[0], -n[1], -n[2]) for n in fn]
    vn = [[0.0, 0.0, 0.0] for _ in range(nv)]
    for f, n in zip(faces, fn):
        for i in f:
            vn[i][0] += n[0]
            vn[i][1] += n[1]
            vn[i][2] += n[2]
    vn = [vnorm(tuple(x)) for x in vn]
    nverts = list(m.v) + [vsub(m.v[i], vmul(vn[i], t)) for i in range(nv)]
    nfaces = list(faces)
    for f in faces:
        nfaces.append(tuple(i + nv for i in reversed(f)))
    ecount = {}
    for f in faces:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            ecount[(a, b)] = ecount.get((a, b), 0) + 1
    for (a, b) in list(ecount.keys()):
        if (b, a) not in ecount:
            nfaces.append((b, a, a + nv, b + nv))
    return Mesh(nverts, nfaces)


def superpt(c, s, e):
    return math.copysign(abs(c) ** (2.0 / e), c), math.copysign(abs(s) ** (2.0 / e), s)


def naca_t(x, t):
    return 5 * t * (0.2969 * math.sqrt(max(x, 0.0)) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4)


def naca_c(x, m, p=0.4):
    if m <= 0:
        return 0.0
    if x < p:
        return m / (p * p) * (2 * p * x - x * x)
    return m / ((1 - p) ** 2) * ((1 - 2 * p) + 2 * p * x - x * x)


class Frame:
    def __init__(self, o, d, n, chord, tc, m=0.0):
        self.o = o
        self.d = d
        self.n = n
        self.chord = chord
        self.tc = tc
        self.m = m

    def pt(self, x, y):
        return vadd(self.o, vadd(vmul(self.d, x * self.chord), vmul(self.n, y * self.chord)))


def xs_between(c0, c1, n):
    return [c0 + (c1 - c0) * 0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]


def contour(fr, c0=0.0, c1=1.0, n=10, infl=0.0, shrink=1.0):
    xs = xs_between(c0, c1, n)
    up = []
    lo = []
    for x in xs:
        yc = naca_c(x, fr.m)
        yt = naca_t(x, fr.tc) * shrink
        up.append(fr.pt(x, yc + yt))
        lo.append(fr.pt(x, yc - yt))
    ring = up + list(reversed(lo))
    if c0 <= 1e-9:
        ring.pop()
    if infl != 0.0:
        cx = sum(p[0] for p in ring) / len(ring)
        cy = sum(p[1] for p in ring) / len(ring)
        cz = sum(p[2] for p in ring) / len(ring)
        c = (cx, cy, cz)
        out = []
        for p in ring:
            v = vsub(p, c)
            dn = vdot(v, fr.d)
            dm = vdot(v, fr.n)
            w = vnorm(vadd(vmul(fr.d, dn), vmul(fr.n, dm)))
            out.append(vadd(p, vmul(w, infl)))
        ring = out
    return ring


def surface_line(fr, c0, c1, n, upper=True, infl=0.0):
    xs = xs_between(c0, c1, n)
    out = []
    for x in xs:
        yc = naca_c(x, fr.m)
        yt = naca_t(x, fr.tc)
        y = yc + yt if upper else yc - yt
        p = fr.pt(x, y)
        if infl:
            p = vadd(p, vmul(fr.n, infl if upper else -infl))
        out.append(p)
    return out


MATS = {}


def srgb_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def get_mat(key, hexcol, rough=0.55, metal=0.0):
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    r, g, bl = hex_rgb(hexcol)
    b.inputs['Base Color'].default_value = (srgb_lin(r), srgb_lin(g), srgb_lin(bl), 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (srgb_lin(r), srgb_lin(g), srgb_lin(bl), 1.0)
    MATS[key] = m
    return m


def emit(name, mesh, mat, side=1, closed=True, bevel=0.0, bevel_seg=1, smooth_deg=38.0, recalc=True):
    verts = [(p[0], p[1] * side, p[2]) for p in mesh.v]
    faces = [tuple(reversed(f)) if side < 0 else tuple(f) for f in mesh.f]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    if closed and recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(30)]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, offset_type='OFFSET', segments=bevel_seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    thr = math.radians(smooth_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < thr
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def world_bounds(ob):
    vs = [v.co for v in ob.data.vertices]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    return lo, hi


def to_gltf(p):
    return (p[0], p[2], -p[1])


def obj_volume(ob):
    me = ob.data
    vs = [tuple(v.co) for v in me.vertices]
    vol = 0.0
    for p in me.polygons:
        idx = list(p.vertices)
        a = vs[idx[0]]
        for i in range(1, len(idx) - 1):
            vol += vdot(a, vcross(vs[idx[i]], vs[idx[i + 1]])) / 6.0
    return vol
