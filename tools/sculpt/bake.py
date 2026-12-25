"""Sculpt -> low poly skinned mesh + baked texture. SDF -> marching cubes -> decimate -> xatlas uv -> bake -> export."""
import numpy as np, struct, os, sys
from sdf import *
import fast_simplification, xatlas, meshoptimizer as mo
from skimage.measure import marching_cubes
from scipy import ndimage

# ------------------------------------------------- importance warp: detail areas get more triangles and texels
def warp(P, warps):
    P = np.array(P, float)
    for c, r0, s, r1 in warps:
        q = P - c; r = np.linalg.norm(q, axis=1) + 1e-9; sl = (r1 - r0 * s) / (r1 - r0)
        r2 = np.where(r < r0, r * s, np.where(r < r1, r0 * s + (r - r0) * sl, r)); P = c + q * (r2 / r)[:, None]
    return P
def unwarp(P, warps):
    P = np.array(P, float)
    for c, r0, s, r1 in reversed(warps):
        q = P - c; r = np.linalg.norm(q, axis=1) + 1e-9; sl = (r1 - r0 * s) / (r1 - r0)
        r2 = np.where(r < r0 * s, r / s, np.where(r < r1, r0 + (r - r0 * s) / sl, r)); P = c + q * (r2 / r)[:, None]
    return P

def polygonize(m, vox):
    J = m.rig.pos_array(); lo, hi = m.bounds if getattr(m, 'bounds', None) else (np.minimum(J.min(0) - 6, (-99, -1, -8)), np.maximum(J.max(0) + 6, (-99, -99, 9)))
    n = np.ceil((np.array(hi) - lo) / vox).astype(int) + 1
    # coarse pass finds the active blocks, fine pass only evaluates those
    B = 8; nb_ = (n + B - 1) // B; vol = np.full(nb_ * B + 1, 1.0, np.float32)
    c = np.stack(np.meshgrid(*[(np.arange(k) + .5) * B * vox + l for k, l in zip(nb_, lo)], indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    act = np.abs(m.dist(c)) < B * vox * 1.4
    g = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
    idx = np.stack(np.unravel_index(np.nonzero(act)[0], nb_), 1) * B
    for i in range(0, len(idx), 400):
        G = (idx[i:i + 400, None] + g[None]).reshape(-1, 3); v = m.dist((G * vox + lo).astype(np.float32)); vol[G[:, 0], G[:, 1], G[:, 2]] = np.clip(v, -1, 1)
    # untouched interior blocks are inside the body
    inside = np.zeros(nb_, bool).reshape(-1); ds = m.dist(c); inside[(~act) & (ds < 0)] = True
    ins = np.kron(inside.reshape(nb_), np.ones((B, B, B), bool)); sub = vol[:-1, :-1, :-1]; sub[ins & (sub == 1.0)] = -1
    v, f, _, _ = marching_cubes(vol, 0.0); v = v * vox + lo
    f = f[:, ::-1]
    return v.astype(np.float32), f

def drop_islands(v, f, keep=.004):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([f[:, :2], f[:, 1:]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),) * 2), directed=False)
    cnt = np.bincount(lab[f[:, 0]], minlength=lab.max() + 1); ok = cnt[lab[f[:, 0]]] > keep * len(f); f = f[ok]
    # discard closed cavities (negative volume)
    vol = np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]]))
    if vol.sum() < 0: f = f[:, ::-1]; vol = -vol
    lf = lab[f[:, 0]]; vs = np.bincount(lf, vol, minlength=lab.max() + 1); f = f[vs[lf] > 0]
    u, inv = np.unique(f, return_inverse=True); return v[u], inv.reshape(-1, 3)

def project(m, P, it=3):
    P = P.astype(np.float32)
    for _ in range(it):
        d = np.clip(m.dist(P), -.6, .6); P = P - m.grad(P) * d[:, None] * .9
    return P.astype(np.float32)

def weights(m, P, tau=.55):
    """bone weights from the distance to each bone's own sculpted flesh"""
    names = m.rig.names; D = np.full((len(P), len(names)), FAR, np.float32)
    for l in m.layers:
        if l.base or l.bone: continue
        for op, p, k, b in l.ops:
            if op != '+' or b is None: continue
            d = p[0](P); i = names.index(b); D[:, i] = np.fmin(D[:, i], d)
    W = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, 30) / tau)
    # only the dominant bone's neighbourhood may contribute (keeps hands from dragging the thigh)
    dom = W.argmax(1); W *= m.rig.near[dom]
    _, lay = m.eval(P)
    for i, l in enumerate(m.layers):
        if l.bone: q = lay == i; W[q] = 0; W[q, names.index(l.bone)] = 1
    return W

def smooth_w(W, f, rigid, it=4):
    n = len(W); A = np.zeros_like(W); 
    for _ in range(it):
        A[:] = 0; c = np.zeros(n)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            np.add.at(A, f[:, a], W[f[:, b]]); np.add.at(A, f[:, b], W[f[:, a]]); np.add.at(c, f[:, a], 1); np.add.at(c, f[:, b], 1)
        S = A / np.maximum(c, 1)[:, None]; W = np.where(rigid[:, None], W, .5 * W + .5 * S)
    return W

def quads(f):
    """pair triangles that share an edge into quads (0,1,2)+(2,3,0); leftovers become degenerate quads"""
    edge = {}; used = np.zeros(len(f), bool); out = []
    for i, t in enumerate(f):
        for k in range(3): edge[(t[k], t[(k + 1) % 3])] = i
    def nbr(i): 
        t = f[i]; return [(k, edge.get((t[(k + 1) % 3], t[k]), -1)) for k in range(3)]
    order = np.argsort([sum(j >= 0 for _, j in nbr(i)) for i in range(len(f))])
    for i in order:
        if used[i]: continue
        c = [(k, j) for k, j in nbr(i) if j >= 0 and not used[j]]; used[i] = True; t = f[i]
        if not c: out.append((t[0], t[1], t[2], t[2])); continue
        k, j = min(c, key=lambda q: sum(not used[x] for _, x in nbr(q[1]) if x >= 0)); used[j] = True
        a, b = t[k], t[(k + 1) % 3]; o = t[(k + 2) % 3]; p = [x for x in f[j] if x != a and x != b][0]
        # shared edge a-b must be the 0-2 diagonal: (b, o, a) + (a, p, b)
        out.append((b, o, a, p))
    return np.array(out, np.int32)

def ao(m, P, N):
    r = 0
    for h, w in ((.25, .9), (.6, .7), (1.2, .45), (2.2, .25)): r = r + w * np.clip(h - np.minimum(m.dist((P + N * h).astype(np.float32)), h), 0, None) / h
    return np.clip(1 - r * .62, 0, 1)

def shade(m, P, N, mats):
    """final texel colours: material colour * baked occlusion * crease/edge accents, then splatter"""
    d, lay = m.eval(P); a = ao(m, P, N); e = .22
    # curvature: + on edges, - in creases
    T = np.cross(N, V(.3, 1, .2)); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; B = np.cross(N, T)
    curv = np.clip((sum(m.dist((P + o * e).astype(np.float32)) for o in (T, -T, B, -B)) / 4 - d) / e * 3.2, -1, 1)
    C = np.zeros((len(P), 3), np.float32); ctx = dict(a=a, curv=curv, m=m)
    spec = np.zeros(len(P), np.float32)
    for i, l in enumerate(m.layers):
        q = lay == i
        if not q.any(): continue
        c = {k: (x[q] if isinstance(x, np.ndarray) else x) for k, x in ctx.items()}
        col = mats[l.mat](P[q], N[q], c) if isinstance(l.mat, str) else l.mat(P[q], N[q], c)
        for prim, mt, soft in l.paints:
            w = sstep(soft + 1e-3, -soft, prim[0](P[q]))[:, None]
            if (w > 0).any(): col = col * (1 - w) + (mats[mt] if isinstance(mt, str) else mt)(P[q], N[q], c) * w
        C[q] = col
    for fn in m.splats: C = fn(P, N, C, lay, a)
    light = 1.12 * (.46 + .54 * a) * (1 + .38 * np.where(curv < 0, curv * 1.1, curv * .7)) * (.9 + .16 * N[:, 1] + .05 * N[:, 2])
    return np.clip(C * light[:, None], 0, 1)

def build(m, name, mats, tris=1800, res=256, vox=.2, tau=.55, log=True):
    v, f = polygonize(m, vox); v, f = drop_islands(v, f)
    w = warp(v, m.warps); lo = w.min(0); sc = np.ptp(w)
    lv, lf = fast_simplification.simplify(((w - lo) / sc).astype(np.float32), f.astype(np.int32), target_count=tris, agg=4)
    lv = unwarp(lv * sc + lo, m.warps); lv = project(m, lv, 2); N = m.grad(lv, .25)
    # flip-check: triangle orientation must agree with the field
    fn = np.cross(lv[lf[:, 1]] - lv[lf[:, 0]], lv[lf[:, 2]] - lv[lf[:, 0]])
    if (fn * N[lf].mean(1)).sum() < 0: lf = lf[:, ::-1]
    lf = lf[np.linalg.norm(fn, axis=1) > 1e-5]
    W = weights(m, lv, tau); rig = np.zeros(len(lv), bool); _, lay = m.eval(lv)
    for i, l in enumerate(m.layers): rig |= (lay == i) & bool(l.bone)
    W = smooth_w(W, lf, rig)
    at = xatlas.Atlas(); at.add_mesh(warp(lv, m.warps).astype(np.float32), lf.astype(np.uint32), N.astype(np.float32))
    co = xatlas.ChartOptions(); co.max_iterations = 4; co.normal_deviation_weight = 1.2; co.max_cost = 3.0
    po = xatlas.PackOptions(); po.resolution = res; po.padding = 3; po.bilinear = True; po.bruteForce = True
    at.generate(co, po); vm, qf, uv = at[0]; TW, TH = at.width, at.height
    if at.atlas_count > 1: print('  !! multi atlas', name)
    if os.environ.get('SDBG'): print(name, 'hi', len(f), 'lo', len(lf), 'verts', len(vm), 'atlas', TW, TH, at.chart_count)
    TW2, TH2 = [int(np.ceil(x / 16) * 16) for x in (TW, TH)]; px = uv * [TW, TH]
    pos, nor = lv[vm], N[vm]
    # ---- bake
    img = np.zeros((TH2, TW2, 3), np.float32); cov = np.zeros((TH2, TW2), bool)
    X, Y, tri, bc = _raster(px.astype(np.float32), qf.astype(np.int32), TW2, TH2)
    p = np.einsum('ij,ijk->ik', bc, pos[qf[tri]]); p = project(m, p, 3); n = m.grad(p, .05)
    img[Y, X] = shade(m, p, n, mats); cov[Y, X] = True
    ix = ndimage.distance_transform_edt(~cov, return_distances=False, return_indices=True); img = img[ix[0], ix[1]]
    glow = None
    if getattr(m, 'glow', None):
        g = np.zeros((TH2, TW2, 3), np.float32); g[Y, X] = m.glow(p, n); glow = g[ix[0], ix[1]]
    uv = px / [TW2, TH2]
    qs = quads(qf); lods = [qs]
    for frac in (.45, .16):
        idx = np.asarray(qf, np.uint32).reshape(-1); out = np.zeros_like(idx); cnt = mo.simplify(out, idx, np.ascontiguousarray(pos, np.float32), target_index_count=int(len(idx) * frac) // 3 * 3, target_error=.12)
        lods.append(quads(out[:cnt].reshape(-1, 3).astype(np.int32)))
    gl = None
    if glow is not None:
        lit = np.array([glow[np.clip((uv[q][:, 1] * TH2).astype(int), 0, TH2 - 1), np.clip((uv[q][:, 0] * TW2).astype(int), 0, TW2 - 1)].max() for q in qs])
        tl = set(tri[(glow[Y, X].max(1) > .02)].tolist()); keys = {frozenset(qf[t]) for t in tl}
        gl = np.array([q for q in qs if frozenset(q[:3]) in keys or frozenset((q[2], q[3], q[0])) in keys], np.int32).reshape(-1, 4)
    return dict(name=name, pos=pos, nor=nor, uv=uv, W=W[vm], lods=lods, tri=qf, img=img, glow=glow, gquads=gl, rig=m.rig)

def _raster(uv, f, W, H):
    T = np.full((H, W), -1, np.int32); B = np.zeros((H, W, 3), np.float32); _rast(uv, f, W, H, T, B); Y, X = np.nonzero(T >= 0); return X, Y, T[Y, X], B[Y, X]
@nb.njit(cache=True)
def _rast(uv, f, W, H, T, B):
    for t in range(len(f)):
        ax, ay = uv[f[t, 0]]; bx, by = uv[f[t, 1]]; cx, cy = uv[f[t, 2]]
        det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(det) < 1e-9: continue
        x0 = max(0, int(min(ax, bx, cx) - 1)); x1 = min(W - 1, int(max(ax, bx, cx) + 1)); y0 = max(0, int(min(ay, by, cy) - 1)); y1 = min(H - 1, int(max(ay, by, cy) + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5
                w1 = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / det; w2 = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / det; w0 = 1 - w1 - w2
                if w0 >= -.02 and w1 >= -.02 and w2 >= -.02 and T[y, x] < 0: T[y, x] = t; B[y, x, 0] = w0; B[y, x, 1] = w1; B[y, x, 2] = w2

# ------------------------------------------------- export
def utf(s): b = s.encode(); return struct.pack('>H', len(b)) + b
def export(r, path):
    rig = r['rig']; o = [struct.pack('>B', len(rig.names))]
    for n in rig.names: o.append(utf(n) + struct.pack('>b3f', rig.parent[n], *rig.pos[n]))
    W = r['W']; W = np.pad(W, ((0, 0), (0, max(0, 4 - W.shape[1])))); top = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, top, 1); w = w / w.sum(1, keepdims=True); w[w < .04] = 0; w = w / w.sum(1, keepdims=True); wb = np.round(w * 255).astype(np.uint8)
    n = len(r['pos']); o.append(struct.pack('>H', n))
    o.append(r['pos'].astype('>f4').tobytes()); o.append(np.round(np.clip(r['nor'], -1, 1) * 127).astype('i1').tobytes()); o.append(r['uv'].astype('>f4').tobytes())
    o.append(np.minimum(top, len(rig.names) - 1).astype("u1").tobytes()); o.append(wb.tobytes())
    ls = r['lods'] + ([r['gquads']] if r['gquads'] is not None else [np.zeros((0, 4), int)])
    for q in ls: o.append(struct.pack('>I', len(q)) + q.astype('>u2').tobytes())
    open(path, 'wb').write(b''.join(o))
