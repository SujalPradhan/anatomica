import bpy
import bmesh
import os
import sys
import json
import math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import lib
import geo
import defs
from lib import hexc, fbm, mix, smooth

OUT_GLB = os.environ.get('EARTH_GLB', os.path.join(ROOT, 'app', 'public', 'models', 'earth.glb'))
OUT_RAW = os.environ.get('EARTH_RAW', os.path.join(HERE, 'parts_raw.json'))
Q = float(os.environ.get('EARTH_Q', '1'))

_cache = {}


def landD(D):
    key = (D.shape, hash(D.tobytes()))
    if key not in _cache:
        lon, lat = geo.dirs_to_lonlat(D)
        best = np.full(len(D), -1e9)
        for name in defs.CONT_ORDER:
            best = np.maximum(best, geo.land_field(name, lon, lat))
        _cache[key] = best
    return _cache[key]


def rootS(D):
    return smooth(landD(D) / 6.0)


def res(a, b):
    na = max(8, int(round(a * Q / 4)) * 4)
    nb = max(4, int(round(b * Q / 2)) * 2)
    return na, nb


def N(x):
    return np.asarray(x, float)


def tile(c, n):
    return np.tile(np.asarray(c, float)[None, :], (n, 1))


def shell_cf(hexv, tone=0.12, f=2.2, seed=0, wt='#ffffff', wb='#ffffff', bot=1.0):
    base = hexc(hexv)
    ct = hexc(wt) if wt != '#ffffff' else np.clip(base * 1.12, 0, 1)
    cb = hexc(wb) if wb != '#ffffff' else base * 0.82

    def cf(D, kind):
        n = len(D)
        if kind == 'top':
            nz = fbm(D, f, 4, seed)
            return np.clip(base[None, :] * (1 - tone + 2 * tone * nz)[:, None], 0, 1)
        if kind == 'bot':
            return tile(base * bot, n)
        if kind == 'wt':
            return tile(ct, n)
        return tile(cb, n)
    return cf


def ocean_cf(D, kind):
    n = len(D)
    if kind == 'top':
        nz = smooth((fbm(D, 3.2, 4, 21) - 0.3) / 0.4)
        base = mix(hexc('#1559c4'), hexc('#2f8cec'), nz)
        ld = landD(D)
        sh = smooth(1 - np.clip(-ld, 0, None) / 14.0) * (ld < 1e8)
        return mix(base, hexc('#58c8f5'), sh * 0.85)
    if kind == 'bot':
        return tile(hexc('#2a6fd0'), n)
    if kind == 'wt':
        return tile(hexc('#7fd6ff'), n)
    return tile(hexc('#1c64c4'), n)


BIOME = {k: hexc(v) for k, v in dict(trop='#1fae48', sav='#b4d04a', des='#f0c46a', temp='#4cc24a', bor='#2a9a5a', tun='#c4d8b8', mtn='#a88260', snow='#f4f8fc').items()}


def land_top(D):
    lon, lat = geo.dirs_to_lonlat(D)
    al = np.abs(lat)
    n1 = fbm(D, 2.5, 4, 3)
    n2 = fbm(D, 7.0, 4, 5)
    n3 = fbm(D, 1.6, 3, 9)
    col = np.tile(BIOME['trop'][None, :], (len(D), 1))
    col = mix(col, BIOME['sav'], smooth((al - 12) / 8))
    col = mix(col, BIOME['temp'], smooth((al - 30) / 12))
    col = mix(col, BIOME['bor'], smooth((al - 52) / 10))
    col = mix(col, BIOME['tun'], smooth((al - 66) / 6))
    des = smooth((n3 - 0.47) / 0.12) * np.exp(-((al - 24) / 9.0) ** 2)
    col = mix(col, BIOME['des'], des)
    mt = smooth((n2 - 0.56) / 0.14)
    col = mix(col, BIOME['mtn'], mt * 0.85)
    snow = np.clip(smooth((n2 - 0.68) / 0.08) * 0.95 + smooth((al - 74) / 5) * 0.4, 0, 1)
    col = mix(col, BIOME['snow'], snow)
    return np.clip(col * (1.0 + 0.2 * n1)[:, None], 0, 1)


def land_cf(D, kind):
    n = len(D)
    if kind == 'top':
        return land_top(D)
    if kind == 'bot':
        return tile(hexc('#7a4f35'), n)
    if kind == 'wt':
        return land_top(D) * 0.82
    return tile(hexc('#8a5a3a'), n)


def ice_cf(D, kind):
    n = len(D)
    if kind == 'top':
        nz = fbm(D, 5.0, 4, 41)
        return mix(hexc('#cfeaff'), hexc('#ffffff'), nz)
    if kind == 'bot':
        return tile(hexc('#9fd0ee'), n)
    if kind == 'wt':
        return tile(hexc('#f2fbff'), n)
    return tile(hexc('#8cc4e6'), n)


PLATE_COL = {
    'pacific-plate': '#2aa9d0', 'north-american-plate': '#f2b134', 'eurasian-plate': '#e8604c', 'african-plate': '#8cc63f',
    'antarctic-plate': '#a9dcf5', 'indo-australian-plate': '#c05ad8', 'south-american-plate': '#f27ab4',
}

LAYER_COL = {
    'oceanic-crust': '#c4703c', 'continental-crust': '#e8ac5c', 'lithospheric-mantle': '#a45ee0', 'asthenosphere': '#e0467e',
    'upper-mantle': '#ef5a3a', 'transition-zone': '#f4802c', 'lower-mantle': '#d93a30', 'd-double-prime': '#b02a78',
}

MATS = {}


def get_mat(name, rough=0.6, metal=0.0, emit=None, strength=1.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (1, 1, 1, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit is not None:
        c = lib.srgb_lin(hexc(emit))
        b.inputs['Emission Color'].default_value = (c[0], c[1], c[2], 1)
        b.inputs['Emission Strength'].default_value = strength
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha
        if hasattr(m, 'surface_render_method'):
            m.surface_render_method = 'BLENDED'
        m.use_backface_culling = False
    return m


def to_object(pid, mesh, mat):
    V = mesh.v.copy()
    V[:, 1] += defs.CY
    bv = [(float(x), float(-z), float(y)) for x, y, z in V]
    faces = []
    for f in mesh.f:
        ff = []
        for i in f:
            if not ff or ff[-1] != i:
                ff.append(i)
        if len(ff) > 1 and ff[0] == ff[-1]:
            ff.pop()
        if len(set(ff)) >= 3:
            faces.append(tuple(ff))
    me = bpy.data.meshes.new(pid)
    me.from_pydata(bv, [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lay = bm.loops.layers.color.new('Col')
    lin = lib.srgb_lin(np.clip(mesh.c, 0, 1))
    bm.verts.ensure_lookup_table()
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            c = lin[l.vert.index]
            l[lay] = (float(c[0]), float(c[1]), float(c[2]), 1.0)
    thr = math.radians(38)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < thr
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.color_attributes.active_color = me.color_attributes['Col']
    me.color_attributes.render_color_index = 0
    me.materials.append(mat)
    ob = bpy.data.objects.new(pid, me)
    bpy.context.scene.collection.objects.link(ob)
    lo = V.min(axis=0)
    hi = V.max(axis=0)
    return ob, lo.tolist(), hi.tolist(), len(faces)


def catmull(pts, per=8):
    P = np.asarray(pts, float)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def plate_field(pid):
    seeds = {k: [(geo.lonlat_to_dirs(lo, la), w) for lo, la, w in v] for k, v in geo.PLATE_SEEDS.items()}

    def fld(D):
        a = {}
        for k, lst in seeds.items():
            a[k] = np.min(np.stack([np.degrees(np.arccos(np.clip(D @ s, -1, 1))) / w for s, w in lst]), axis=0)
        others = np.min(np.stack([a[k] for k in a if k != pid]), axis=0)
        return others - a[pid]
    return fld


def build_all():
    parts = {}
    mats = {}
    r = lambda lo_hi: (lambda D: np.full(len(D), lo_hi[1]))
    ri = lambda lo_hi: (lambda D: np.full(len(D), lo_hi[0]))

    parts['atmosphere'] = (lib.region(*res(96, 48), r(defs.R_ATM), ri(defs.R_ATM), shell_cf('#7fd2ff', 0.06, 2.0, 1, '#a9e3ff', '#7fd2ff', 1.0)), get_mat('atmosphere', 0.4, 0.0, '#5fc4ff', 0.25, 0.07))
    parts['oceans'] = (lib.region(*res(144, 72), r(defs.R_OCEAN), ri(defs.R_OCEAN), ocean_cf), get_mat('oceans', 0.22, 0.0))

    for c in defs.CONT_ORDER:
        def mk(c=c):
            def field(D):
                lon, lat = geo.dirs_to_lonlat(D)
                return geo.land_field(c, lon, lat)
            top = lambda D: 1.0 + 0.007 + 0.006 * fbm(D, 5.0, 3, 17) + (0.002 if c == 'antarctica' else 0.0)
            return lib.region(*res(240, 120), top, lambda D: np.full(len(D), 1.0), land_cf, field)
        parts[c] = (mk(), get_mat(c, 0.8))

    def arctic(D):
        lon, lat = geo.dirs_to_lonlat(D)
        edge = 77.5 + 4.0 * np.sin(np.radians(lon) * 3 + 1) + 2.5 * np.sin(np.radians(lon) * 7)
        return lat - edge
    parts['arctic-ice-cap'] = (lib.region(*res(180, 90), lambda D: np.full(len(D), 1.012), lambda D: np.full(len(D), 1.0), ice_cf, arctic), get_mat('arctic-ice-cap', 0.5))

    def aice(D):
        lon, lat = geo.dirs_to_lonlat(D)
        return geo.antarctica_edge(lon) - lat - 4.5
    parts['antarctic-ice-sheet'] = (lib.region(*res(180, 90), lambda D: 1.022 + 0.004 * fbm(D, 6.0, 3, 19), lambda D: np.full(len(D), 1.0), ice_cf, aice), get_mat('antarctic-ice-sheet', 0.5))

    for pid in defs.PLATE_ORDER:
        parts[pid] = (lib.region(*res(152, 76), r(defs.R_PLATE), ri(defs.R_PLATE), shell_cf(PLATE_COL[pid], 0.1, 3.0, 5), plate_field(pid)), get_mat(pid, 0.55))

    parts['oceanic-crust'] = (lib.region(*res(120, 60), r(defs.R_OCRUST), ri(defs.R_OCRUST), shell_cf(LAYER_COL['oceanic-crust'], 0.12, 3.0, 7), lambda D: -landD(D)), get_mat('oceanic-crust', 0.75))
    parts['continental-crust'] = (lib.region(*res(200, 100), r(defs.R_OCRUST), lambda D: defs.R_OCRUST[0] - defs.ROOT * rootS(D), shell_cf(LAYER_COL['continental-crust'], 0.12, 3.0, 8), lambda D: landD(D)), get_mat('continental-crust', 0.75))
    parts['lithospheric-mantle'] = (lib.region(*res(120, 60), lambda D: defs.R_LITHO[1] - defs.ROOT * rootS(D), ri(defs.R_LITHO), shell_cf(LAYER_COL['lithospheric-mantle'], 0.12, 2.5, 9)), get_mat('lithospheric-mantle', 0.7))
    parts['asthenosphere'] = (lib.region(*res(88, 44), r(defs.R_ASTH), ri(defs.R_ASTH), shell_cf(LAYER_COL['asthenosphere'], 0.14, 2.5, 10)), get_mat('asthenosphere', 0.7))
    parts['upper-mantle'] = (lib.region(*res(88, 44), r(defs.R_UPPER), ri(defs.R_UPPER), shell_cf(LAYER_COL['upper-mantle'], 0.14, 2.5, 11)), get_mat('upper-mantle', 0.7))
    parts['transition-zone'] = (lib.region(*res(88, 44), r(defs.R_TRANS), ri(defs.R_TRANS), shell_cf(LAYER_COL['transition-zone'], 0.14, 2.2, 12, '#f08a28', '#ffb03a')), get_mat('transition-zone', 0.7))
    parts['lower-mantle'] = (lib.region(*res(96, 48), r(defs.R_LOWER), ri(defs.R_LOWER), shell_cf(LAYER_COL['lower-mantle'], 0.14, 2.0, 13, '#c4283a', '#ff6a2a'), None), get_mat('lower-mantle', 0.7, 0.0, '#ff3b1a', 0.07))
    parts['d-double-prime'] = (lib.region(*res(88, 44), r(defs.R_DPP), ri(defs.R_DPP), shell_cf(LAYER_COL['d-double-prime'], 0.16, 2.0, 14, '#c0328a', '#ff4a90', 0.8), None), get_mat('d-double-prime', 0.6, 0.0, '#ff2d7a', 0.18))
    parts['outer-core'] = (lib.region(*res(96, 48), r(defs.R_OUTER), ri(defs.R_OUTER), shell_cf('#ff8a1c', 0.2, 4.0, 15, '#ff7a18', '#ffcf4d', 0.85), None), get_mat('outer-core', 0.4, 0.0, '#ff7410', 1.0))
    parts['inner-core'] = (lib.region(*res(72, 36), r(defs.R_INNER), None, shell_cf('#fff0a8', 0.1, 5.0, 16, '#fff3b0', '#fff9d6', 1.0), None), get_mat('inner-core', 0.35, 0.0, '#ffe99a', 1.0))

    build_features(parts)
    return parts


def build_features(parts):
    n = 90
    t = np.linspace(0, 1, n)
    rr = 0.585 + (0.985 - 0.585) * t
    lat = np.radians(24 + 18 * t + 1.4 * np.sin(3.0 * math.pi * t))
    path = np.stack([rr * np.cos(lat), rr * np.sin(lat), np.zeros(n)], 1)
    head = 0.058 * np.exp(-(((t - 0.7) / 0.095) ** 2))
    taper = np.minimum(1, np.minimum(np.sqrt(np.maximum(t, 1e-4) / 0.03), np.sqrt(np.maximum(1 - t, 1e-4) / 0.03)))
    rad = (0.015 + 0.006 * t + head) * taper + 1e-4
    cols = [mix(hexc('#ffb02a'), hexc('#fff07a'), np.array([min(1.0, tt * 1.2)]))[0] for tt in t]
    parts['mantle-plume'] = (lib.sweep(path, rad, cols, 20), get_mat('mantle-plume', 0.45, 0.0, '#ffa81a', 0.55))

    def cone(center_dir, axis, scale=1.0):
        prof = [(1e-4, -0.02), (0.07, -0.02), (0.07, 0.0), (0.056, 0.012), (0.04, 0.03), (0.026, 0.05), (0.016, 0.066), (0.011, 0.07), (0.008, 0.062), (1e-4, 0.058)]
        prof = [(a_ * scale, b_ * scale) for a_, b_ in prof]

        def cfn(rho, h):
            hh = h / scale
            c = mix(hexc('#8e3a26'), hexc('#d65a34'), np.array([smooth(np.array([(hh + 0.02) / 0.08]))[0]]))[0]
            if hh > 0.06:
                c = mix(c, hexc('#ffd24a'), 1.0)
            return c
        return lib.lathe(center_dir, axis, prof, cfn, 44)

    la = math.radians(24 + 18 + 1.4 * math.sin(3.0 * math.pi))
    d1 = np.array([math.cos(la), math.sin(la), 0.0])
    parts['hotspot-volcano'] = (cone(d1 * 0.998, d1), get_mat('hotspot-volcano', 0.7, 0.0, '#ff8a1a', 0.35))

    r0 = 0.992
    l0 = math.radians(66)
    u0, v0 = r0 * math.cos(l0), r0 * math.sin(l0)
    rad0 = np.array([math.cos(l0), math.sin(l0)])
    tan0 = np.array([math.sin(l0), -math.cos(l0)])
    pts = [(u0, v0)]
    steps = 40
    for i in range(steps):
        a = math.radians(22 + 40 * i / steps)
        d = math.cos(a) * tan0 + math.sin(a) * (-rad0)
        pts.append((pts[-1][0] + d[0] * 0.3 / steps, pts[-1][1] + d[1] * 0.3 / steps))
    pts = np.array(pts)
    path = np.stack([np.zeros(len(pts)), pts[:, 1], pts[:, 0]], 1)
    T = np.gradient(path, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    U = np.stack([np.zeros(len(T)), -T[:, 2], T[:, 1]], 1)
    prof = [(0.0, -0.017), (0.16, -0.017), (0.16, 0.017), (0.0, 0.017)]
    parts['subducting-slab'] = (lib.ribbon(path, U, prof, lambda t, w, h: mix(hexc('#3ef0e0'), hexc('#3d78ff'), np.array([t ** 0.8]))[0] * (0.92 + 0.08 * (h > 0))), get_mat('subducting-slab', 0.5, 0.0, '#2dd4c4', 0.25))

    l1 = math.radians(61.0)
    d2 = np.array([0.0, math.sin(l1), math.cos(l1)])
    parts['arc-volcano'] = (cone(d2 * 0.998, d2, 0.9), get_mat('arc-volcano', 0.7, 0.0, '#ff7a1a', 0.4))

    rp = [(-104, 0), (-108, -8), (-113, -18), (-114, -30), (-112, -40), (-120, -50), (-138, -56)]
    rp = np.array(rp, float)
    cp = catmull(rp, 10)
    dirs = geo.lonlat_to_dirs(cp[:, 0], cp[:, 1])
    prof = [(-0.017, -0.012), (0.017, -0.012), (0.017, 0.002), (0.008, 0.010), (-0.008, 0.010), (-0.017, 0.002)]
    parts['mid-ocean-ridge'] = (lib.ribbon(dirs * 1.0, dirs, prof, lambda t, w, h: mix(hexc('#ff4a12'), hexc('#ffb02e'), np.array([smooth(np.array([(h + 0.012) / 0.022]))[0]]))[0]), get_mat('mid-ocean-ridge', 0.5, 0.0, '#ff4a12', 0.1))

    tp = np.array([(-81, -5), (-79, -10), (-76, -15), (-72.5, -22), (-71.5, -30), (-73, -38), (-75, -46)], float)
    ct = catmull(tp, 10)
    dirs = geo.lonlat_to_dirs(ct[:, 0], ct[:, 1])
    prof = [(-0.011, -0.012), (0.011, -0.012), (0.011, 0.005), (-0.011, 0.005)]
    parts['oceanic-trench'] = (lib.ribbon(dirs * 1.0, dirs, prof, lambda t, w, h: mix(hexc('#5a58f0'), hexc('#8d8bff'), np.array([0.5 + 0.5 * (h > 0)]))[0]), get_mat('oceanic-trench', 0.5))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts = build_all()
    raw = {}
    sel = []
    tris = 0
    order = [p['id'] for p in defs.PARTS]
    for pid in order:
        mesh, mat = parts[pid]
        ob, lo, hi, nf = to_object(pid, mesh, mat)
        raw[pid] = {'lo': lo, 'hi': hi, 'faces': nf}
        sel.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in sel:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_yup=True,
                              export_apply=False, export_materials='EXPORT', export_cameras=False, export_lights=False,
                              export_normals=True, export_texcoords=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    json.dump(raw, open(OUT_RAW, 'w'))
    print('EXPORTED', OUT_GLB, len(sel))


main()
