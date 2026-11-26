import math
import numpy as np
import bpy

WEDGE = 100.0
PHI_C = -90.0
PHI_A = math.radians(PHI_C + WEDGE / 2)
PHI_SPAN = math.radians(360.0 - WEDGE)


def s2l(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def hexl(h):
    return s2l(hexc(h))


def _h(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 1274126177 + seed * 144665 + 12345) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h & 0xFFFF) / 65535.0


def vnoise(p, seed=0):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    xi, yi, zi = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - xi, y - yi, z - zi
    xi, yi, zi = xi.astype(np.int64), yi.astype(np.int64), zi.astype(np.int64)
    fx, fy, fz = [t * t * (3 - 2 * t) for t in (fx, fy, fz)]
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                out = out + w * _h(xi + dx, yi + dy, zi + dz, seed)
    return out


def fbm(p, octv=5, seed=0, lac=2.0, gain=0.5):
    a = 0.5
    s = 0
    tot = 0
    q = np.asarray(p, dtype=np.float64)
    for o in range(octv):
        s = s + a * vnoise(q, seed + o * 7)
        tot += a
        q = q * lac + 11.3
        a *= gain
    return s / tot


def ridged(p, octv=4, seed=0):
    return 1 - np.abs(2 * fbm(p, octv, seed) - 1)


def sph_dirs(W, H, psi0=0.0):
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(H) + 0.5) / H
    psi = u * 2 * math.pi + PHI_A
    th = (1 - v) * math.pi
    TH, PS = np.meshgrid(th, psi, indexing='ij')
    d = np.stack([np.sin(TH) * np.cos(PS), np.sin(TH) * np.sin(PS), np.cos(TH)], -1)
    return d, TH, PS


def craters(d, n, seed, rmin=0.02, rmax=0.22, depth=0.5):
    rng = np.random.default_rng(seed)
    shp = d.shape[:-1]
    out = np.zeros(shp)
    rim = np.zeros(shp)
    for i in range(n):
        c = rng.normal(size=3)
        c /= np.linalg.norm(c)
        r = rmin + (rmax - rmin) * rng.random() ** 3
        ang = np.arccos(np.clip(d @ c, -1, 1))
        x = ang / r
        m = x < 1.6
        if not m.any():
            continue
        bowl = np.where(x < 1, -(1 - x * x), 0)
        ring = np.exp(-((x - 1.05) / 0.18) ** 2) * 0.5
        out = out + np.where(m, bowl * depth, 0)
        rim = rim + np.where(m, ring, 0)
    return out, rim


def mixc(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def make_image(name, rgb):
    H, W, _ = rgb.shape
    img = bpy.data.images.new(name, W, H, alpha=False)
    a = np.ones((H, W, 4), dtype=np.float32)
    a[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(a.ravel())
    img.pack()
    return img


def with_strip(rgb, strip_rgb, sw):
    H, W, _ = rgb.shape
    out = np.zeros((H, W + sw, 3), dtype=np.float32)
    out[:, :W] = rgb
    out[:, W:] = np.asarray(strip_rgb)[None, None, :]
    return out


def _grid_faces(P, off, nd, flip_fn):
    nu = P.shape[0] - 1
    nv = P.shape[1] - 1
    faces = []
    for i in range(nu):
        for j in range(nv):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            idx = [off + a * (nv + 1) + b for a, b in q]
            pts = [P[a, b] for a, b in q]
            keep = []
            for k in range(4):
                if k and np.linalg.norm(pts[k] - pts[k - 1]) < 1e-9:
                    continue
                keep.append(k)
            if len(keep) > 1 and np.linalg.norm(pts[keep[0]] - pts[keep[-1]]) < 1e-9:
                keep.pop()
            if len(keep) < 3:
                continue
            f = [idx[k] for k in keep]
            pp = np.array([pts[k] for k in keep])
            n = np.cross(pp[1] - pp[0], pp[2] - pp[0])
            c = pp.mean(0)
            if np.dot(n, nd(c)) < 0:
                f = f[::-1]
            faces.append(tuple(f))
    return faces


class Builder:
    def __init__(self):
        self.V = []
        self.N = []
        self.UV = []
        self.C = []
        self.F = []

    def patch(self, P, N, UV, C, nd):
        off = len(self.V)
        sh = P.shape[:2]
        self.V.extend(P.reshape(-1, 3))
        self.N.extend(N.reshape(-1, 3))
        self.UV.extend(UV.reshape(-1, 2))
        self.C.extend(C.reshape(-1, 4))
        self.F.extend(_grid_faces(P, off, nd, None))


def shell_mesh(center, r0, r1, nlat, naz, cut, colfn, cap_col, uvmode, strip_u):
    b = Builder()
    cx = np.asarray(center, dtype=np.float64)
    span = PHI_SPAN if cut else 2 * math.pi
    th = np.linspace(0, math.pi, nlat + 1)
    for r, sgn in ((r1, 1), (r0, -1)):
        if r <= 1e-9:
            continue
        na = naz if sgn > 0 else max(8, naz // 2)
        ps = PHI_A + np.linspace(0, span, na + 1)
        TH, PS = np.meshgrid(th, ps, indexing='ij')
        D = np.stack([np.sin(TH) * np.cos(PS), np.sin(TH) * np.sin(PS), np.cos(TH)], -1)
        U = (PS - PHI_A) / (2 * math.pi) * (1 - strip_u)
        Vv = 1 - TH / math.pi
        uv = np.stack([U, Vv], -1)
        if sgn < 0 and uvmode == 'tex':
            uv = np.stack([np.full(U.shape, 1 - strip_u * 0.5), np.full(U.shape, 0.5)], -1)
        P = cx + D * r
        b.patch(P, D * sgn, uv, colfn(D, sgn), (lambda c, s=sgn: (c - cx) * s))
    if cut:
        nr = 1
        for ph, sg in ((PHI_A, 1), (PHI_A + span, -1)):
            tang = np.array([-math.sin(ph), math.cos(ph), 0.0])
            nrm = tang * (-sg)
            rr = np.array([r0, r1])
            thh = np.linspace(0, math.pi, nlat + 1)
            Dd = np.stack([np.sin(thh) * math.cos(ph), np.sin(thh) * math.sin(ph), np.cos(thh)], -1)
            P = cx + rr[None, :, None] * Dd[:, None, :]
            N = np.broadcast_to(nrm, P.shape).copy()
            if uvmode == 'tex':
                uv = np.stack([np.full(P.shape[:2], 1 - strip_u * 0.5), np.zeros(P.shape[:2])], -1)
                uv[..., 1] = 0.5
            else:
                uv = np.zeros(P.shape[:2] + (2,))
            C = np.broadcast_to(cap_col, P.shape[:2] + (4,)).copy()
            b.patch(P, N, uv, C, (lambda c, n=nrm: n))
    return b


def build_object(name, b, mat, smooth=True, custom_normals=True):
    V = np.array(b.V, dtype=np.float64)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], b.F)
    me.update()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if custom_normals and b.N:
        me.normals_split_custom_set_from_vertices([tuple(n) for n in b.N])
    if len(b.UV):
        uvl = me.uv_layers.new(name='UVMap')
        vi = np.zeros(len(me.loops), dtype=np.int32)
        me.loops.foreach_get('vertex_index', vi)
        uvs = np.array(b.UV, dtype=np.float32)[vi]
        uvl.data.foreach_set('uv', uvs.ravel())
    if len(b.C):
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        arr = np.array(b.C, dtype=np.float32)
        ca.data.foreach_set('color', arr.ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def mat_vcol(name, rough=0.7, emis=None, emis_str=0.0, alpha=1.0, metal=0.0, tint=None, spec=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], bsdf.inputs['Base Color'])
    _finish(m, bsdf, rough, emis, emis_str, alpha, metal, spec)
    return m


def mat_flat(name, color, rough=0.7, emis=None, emis_str=0.0, alpha=1.0, metal=0.0, spec=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    c = hexl(color)
    bsdf.inputs['Base Color'].default_value = (c[0], c[1], c[2], 1)
    _finish(m, bsdf, rough, emis, emis_str, alpha, metal, spec)
    return m


def mat_tex(name, img, rough=0.75, emission_tex=False, emis_str=0.0, alpha=1.0, spec=0.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img
    tx.extension = 'EXTEND'
    if emission_tex:
        nt.links.new(tx.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emis_str
        bsdf.inputs['Base Color'].default_value = (0.02, 0.01, 0.0, 1)
    else:
        nt.links.new(tx.outputs['Color'], bsdf.inputs['Base Color'])
    _finish(m, bsdf, rough, None, 0.0, alpha, 0.0, spec)
    return m


def _finish(m, bsdf, rough, emis, emis_str, alpha, metal, spec):
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    try:
        bsdf.inputs['Specular IOR Level'].default_value = spec
    except KeyError:
        pass
    if emis is not None:
        c = hexl(emis)
        bsdf.inputs['Emission Color'].default_value = (c[0], c[1], c[2], 1)
        bsdf.inputs['Emission Strength'].default_value = emis_str
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
