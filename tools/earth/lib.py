import math
import numpy as np

_rng = np.random.default_rng(11)
_LAT = _rng.random((32, 32, 32))


def srgb_lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def vnoise(p, f, seed=0):
    q = p * f + seed * 7.31
    i = np.floor(q).astype(int)
    t = q - i
    t = t * t * (3 - 2 * t)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                out = out + w * _LAT[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out


def fbm(p, f, octaves=4, seed=0):
    a = 0.5
    s = 0
    tot = 0
    for o in range(octaves):
        s = s + a * vnoise(p, f * (2 ** o), seed + o)
        tot += a
        a *= 0.5
    return s / tot


def mix(a, b, t):
    t = np.asarray(t)
    if t.ndim == 1:
        t = t[:, None]
    return a * (1 - t) + b * t


class Grid:
    def __init__(self, nlon, nlat):
        self.nlon = nlon
        self.nlat = nlat
        lat = np.radians(-90 + 180.0 * np.arange(1, nlat) / nlat)
        phi = np.radians(360.0 * np.arange(nlon) / nlon)
        PH, LA = np.meshgrid(phi, lat)
        ring = np.stack([np.cos(LA) * np.cos(PH), np.sin(LA), np.cos(LA) * np.sin(PH)], -1).reshape(-1, 3)
        self.dirs = np.vstack([[[0, -1, 0]], ring, [[0, 1, 0]]]).astype(float)
        V = len(self.dirs)

        def vid(i, j):
            if j == 0:
                return 0
            if j == nlat:
                return V - 1
            return 1 + (j - 1) * nlon + (i % nlon)

        tris = []
        for j in range(nlat):
            latc = -90 + (j + 0.5) * 180.0 / nlat
            for i in range(nlon):
                phic = (i + 0.5) * 360.0 / nlon
                if 0 < phic < 90 and latc > 0:
                    continue
                a, b, c, d = vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)
                for t in ((a, c, d), (a, b, c)):
                    if len(set(t)) == 3:
                        tris.append(t)
        self.tris = np.array(tris, int)


class Mesh:
    def __init__(self):
        self.v = np.zeros((0, 3))
        self.c = np.zeros((0, 3))
        self.f = []

    def add(self, v, c, faces):
        o = len(self.v)
        self.v = np.vstack([self.v, v])
        self.c = np.vstack([self.c, c])
        for f in faces:
            self.f.append(tuple(int(i) + o for i in f))
        return o


def region(nlon, nlat, rout, rin, colfn, field=None):
    g = Grid(nlon, nlat)
    D = g.dirs.copy()
    T = g.tris
    if field is not None:
        F = field(D)
        keep = F[T].max(axis=1) > 0
        T = T[keep]
        out = np.where(F <= 0)[0]
        cu, cv, ct = [], [], []
        for k in range(3):
            u = T[:, k]
            for m in range(3):
                if m == k:
                    continue
                v = T[:, m]
                sel = (F[u] <= 0) & (F[v] > 0)
                if sel.any():
                    uu, vv = u[sel], v[sel]
                    cu.append(uu)
                    cv.append(vv)
                    ct.append(-F[uu] / (F[vv] - F[uu]))
        if cu:
            cu = np.concatenate(cu)
            cv = np.concatenate(cv)
            ct = np.concatenate(ct)
            order = np.lexsort((ct, cu))
            cu, cv, ct = cu[order], cv[order], ct[order]
            first = np.concatenate([[True], cu[1:] != cu[:-1]])
            cu, cv, ct = cu[first], cv[first], ct[first]
            nd = D[cu] + ct[:, None] * (D[cv] - D[cu])
            nd /= np.linalg.norm(nd, axis=1)[:, None]
            D[cu] = nd
    used = np.unique(T)
    ro = rout(D[used])
    top_pos = D[used] * ro[:, None]
    idx = -np.ones(len(D), int)
    idx[used] = np.arange(len(used))
    P = top_pos[idx[T]]
    nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    flip = (nrm * (P[:, 0] + P[:, 1] + P[:, 2])).sum(1) < 0
    T = T.copy()
    T[flip] = T[flip][:, [0, 2, 1]]
    m = Mesh()
    ud = D[used]
    m.add(top_pos, colfn(ud, 'top'), [tuple(idx[t]) for t in T])
    zero_in = rin is None
    if not zero_in:
        ri = rin(ud)
        bpos = ud * ri[:, None]
        m.add(bpos, colfn(ud, 'bot'), [tuple(idx[t][[0, 2, 1]]) for t in T])
    dedges = {}
    for t in T:
        for k in range(3):
            a, b = int(t[k]), int(t[(k + 1) % 3])
            dedges[(a, b)] = True
    bnd = [(a, b) for (a, b) in dedges if (b, a) not in dedges]
    if bnd:
        bv = sorted(set([a for a, b in bnd] + [b for a, b in bnd]))
        bidx = {v: k for k, v in enumerate(bv)}
        bd = D[bv]
        wt = bd * rout(bd)[:, None]
        wtc = colfn(bd, 'wt')
        if zero_in:
            wb = np.zeros((1, 3))
            wbc = colfn(np.array([[0, 1.0, 0]]), 'wb')
        else:
            wb = bd * rin(bd)[:, None]
            wbc = colfn(bd, 'wb')
        o = m.add(np.vstack([wt, wb]), np.vstack([wtc, wbc]), [])
        nb = len(bv)
        faces = []
        for a, b in bnd:
            ia, ib = bidx[a], bidx[b]
            if zero_in:
                faces.append((o + ia, o + nb, o + ib))
            else:
                faces.append((o + ia, o + nb + ia, o + nb + ib, o + ib))
        m.f.extend(faces)
    return m


def sweep(path, radius, cols, nseg=14, cap=True):
    P = np.asarray(path, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    ref = np.array([0, 1.0, 0]) if abs(T[0, 1]) < 0.9 else np.array([1.0, 0, 0])
    N = np.cross(T[0], ref)
    N /= np.linalg.norm(N)
    verts, colors, faces = [], [], []
    for i in range(n):
        B = np.cross(T[i], N)
        B /= np.linalg.norm(B)
        N = np.cross(B, T[i])
        N /= np.linalg.norm(N)
        r = radius[i]
        for k in range(nseg):
            a = 2 * math.pi * k / nseg
            verts.append(P[i] + r * (math.cos(a) * N + math.sin(a) * B))
            colors.append(cols[i])
    for i in range(n - 1):
        for k in range(nseg):
            k2 = (k + 1) % nseg
            faces.append((i * nseg + k, (i + 1) * nseg + k, (i + 1) * nseg + k2, i * nseg + k2))
    m = Mesh()
    m.add(np.array(verts), np.array(colors), faces)
    if cap:
        for end, rev in ((0, True), (n - 1, False)):
            ctr = len(m.v)
            m.add(np.array([P[end]]), np.array([cols[end]]), [])
            ring = [end * nseg + k for k in range(nseg)]
            for k in range(nseg):
                a, b = ring[k], ring[(k + 1) % nseg]
                m.f.append((ctr, b, a) if rev else (ctr, a, b))
    return m


def ribbon(path, up, profile, cols_fn):
    P = np.asarray(path, float)
    U = np.asarray(up, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    verts, colors = [], []
    for i in range(n):
        B = np.cross(T[i], U[i])
        B /= np.linalg.norm(B)
        for (w, h) in profile:
            verts.append(P[i] + w * B + h * U[i])
            colors.append(cols_fn(i / (n - 1), w, h))
    k = len(profile)
    faces = []
    for i in range(n - 1):
        for j in range(k):
            j2 = (j + 1) % k
            faces.append((i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j))
    m = Mesh()
    m.add(np.array(verts), np.array(colors), faces)
    for end, rev in ((0, True), (n - 1, False)):
        ring = [end * k + j for j in range(k)]
        f = tuple(reversed(ring)) if rev else tuple(ring)
        m.f.append(f)
    return m


def lathe(center, axis, profile, colfn, nseg=40):
    ax = np.asarray(axis, float)
    ax /= np.linalg.norm(ax)
    ref = np.array([0, 1.0, 0]) if abs(ax[1]) < 0.9 else np.array([1.0, 0, 0])
    e1 = np.cross(ax, ref)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    verts, cols = [], []
    for (rho, h) in profile:
        for k in range(nseg):
            a = 2 * math.pi * k / nseg
            verts.append(np.asarray(center) + h * ax + rho * (math.cos(a) * e1 + math.sin(a) * e2))
            cols.append(colfn(rho, h))
    faces = []
    rows = len(profile)
    for i in range(rows - 1):
        for k in range(nseg):
            k2 = (k + 1) % nseg
            faces.append((i * nseg + k, (i + 1) * nseg + k, (i + 1) * nseg + k2, i * nseg + k2))
    m = Mesh()
    m.add(np.array(verts), np.array(cols), faces)
    for end, rev in ((0, True), (rows - 1, False)):
        ring = [end * nseg + k for k in range(nseg)]
        m.f.append(tuple(reversed(ring)) if rev else tuple(ring))
    return m
