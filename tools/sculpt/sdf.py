"""Signed-distance sculpting kit.
Author space: units = 1/16 block, x = character's left, y = up from the ground, z = forward.
Every primitive is (fn(P)->d, centre, radius); layers combine them, a Model stacks layers (skin, shirt, hair ...)."""
import numpy as np, numba as nb

FAR = 50.0

# ---------------------------------------------------------------- noise
@nb.njit(cache=True, fastmath=True)
def _h(x, y, z, s):
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

@nb.njit(cache=True, fastmath=True, parallel=True)
def _vn(P, s):
    out = np.empty(P.shape[0], np.float32)
    for i in nb.prange(P.shape[0]):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]
        xi, yi, zi = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        fx, fy, fz = x - xi, y - yi, z - zi
        fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz)
        r = 0.0
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    r += _h(xi + a, yi + b, zi + c, s) * (fx if a else 1 - fx) * (fy if b else 1 - fy) * (fz if c else 1 - fz)
        out[i] = r * 2 - 1
    return out

@nb.njit(cache=True, fastmath=True, parallel=True)
def _worley(P, s):
    out = np.empty((P.shape[0], 2), np.float32)
    for i in nb.prange(P.shape[0]):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]
        xi, yi, zi = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        f1 = 9.0; f2 = 9.0
        for a in range(-1, 2):
            for b in range(-1, 2):
                for c in range(-1, 2):
                    X, Y, Z = xi + a, yi + b, zi + c
                    dx = X + _h(X, Y, Z, s) - x; dy = Y + _h(X, Y, Z, s + 7) - y; dz = Z + _h(X, Y, Z, s + 13) - z
                    d = dx * dx + dy * dy + dz * dz
                    if d < f1: f2 = f1; f1 = d
                    elif d < f2: f2 = d
        out[i, 0] = np.sqrt(f1); out[i, 1] = np.sqrt(f2)
    return out

def noise(P, f=1.0, s=0, oct=3, gain=.5):
    """fbm value noise, about -1..1; f may be a 3-vector for stretched noise"""
    P = np.asarray(P, np.float32) * np.asarray(f, np.float32)
    r = 0; a = 1.0; t = 0
    for o in range(oct):
        r = r + a * _vn((P * 2 ** o + 100.5).astype(np.float32), s + o * 17); t += a; a *= gain
    return r / t
def cells(P, f=1.0, s=0): return _worley((np.asarray(P, np.float32) * np.asarray(f, np.float32) + 100.5).astype(np.float32), s)
def ridge(P, f=1.0, s=0, oct=2): return 1 - np.abs(noise(P, f, s, oct)) * 2
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- primitives
V = lambda *a: np.array(a, np.float32)
def rot(rx=0, ry=0, rz=0):
    """degrees; applied x, then y, then z"""
    a, b, c = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return (Z @ Y @ X).astype(np.float32)
def frame(d, up=(0, 0, 1)):
    """rotation whose local y axis points along d, local z as close to `up` as possible"""
    y = np.array(d, float); y /= np.linalg.norm(y); z = np.array(up, float); z = z - y * (z @ y)
    if np.linalg.norm(z) < 1e-3: z = np.array([1., 0, 0]) - y * y[0]
    z /= np.linalg.norm(z); return np.stack([np.cross(y, z), y, z], 1).astype(np.float32)
_ln = lambda q: np.sqrt((q * q).sum(-1))

def ell(c, r, R=None):
    c = V(*c); r = V(*(r if hasattr(r, '__len__') else (r,) * 3))
    def f(P):
        q = P - c
        if R is not None: q = q @ R
        k0 = _ln(q / r); k1 = _ln(q / (r * r)) + 1e-6
        return np.where(k0 < 1e-4, -r.min(), k0 * (k0 - 1) / k1)
    return f, c, float(r.max())
def cone(a, b, ra, rb=None):
    """round cone / capsule from a to b"""
    a = V(*a); b = V(*b); rb = ra if rb is None else rb; ba = b - a; L = float(ba @ ba)
    def f(P):
        h = np.clip((P - a) @ ba / L, 0, 1); return _ln(P - a - h[:, None] * ba) - (ra + (rb - ra) * h)
    return f, (a + b) / 2, float(np.sqrt(L) / 2 + max(ra, rb))
def flat(a, b, ra, rb, up, ratio):
    """capsule with an elliptical section: thickness along `up` is scaled by ratio"""
    a = V(*a); b = V(*b); F = frame(b - a, up); L = float(np.linalg.norm(b - a))
    def f(P):
        q = (P - a) @ F; h = np.clip(q[:, 1] / L, 0, 1); q = q.copy(); q[:, 1] -= h * L; q[:, 2] /= ratio
        return (_ln(q) - (ra + (rb - ra) * h)) * min(1, ratio) ** .5
    return f, (a + b) / 2, L / 2 + max(ra, rb) * max(1, ratio)
def box(c, h, r=.2, R=None):
    c = V(*c); h = V(*h) - r
    def f(P):
        q = P - c
        if R is not None: q = q @ R
        q = np.abs(q) - h
        return _ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
    return f, c, float(np.linalg.norm(h) + r)
def cyl(a, b, r, e=.1, rb=None):
    """hard-ended cylinder / truncated cone with edge rounding e"""
    a = V(*a); b = V(*b); L = float(np.linalg.norm(b - a)); d = (b - a) / L; rb = r if rb is None else rb
    def f(P):
        q = P - a; h = q @ d; rad = _ln(q - h[:, None] * d); rr = r + (rb - r) * np.clip(h / L, 0, 1)
        x = rad - rr + e; y = np.abs(h - L / 2) - L / 2 + e
        return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - e
    return f, (a + b) / 2, float(np.hypot(L / 2, max(r, rb)))
def torus(c, R0, r, n=(0, 1, 0), sq=(1, 1)):
    """ring around axis n; sq squashes the ring in its own plane"""
    c = V(*c); F = frame(n, (0, 0, 1))
    def f(P):
        q = (P - c) @ F; x = np.hypot(q[:, 0] / sq[0], q[:, 2] / sq[1]) - R0; return np.hypot(x * min(sq), q[:, 1]) - r
    return f, c, R0 * max(sq) + r
def half(p, n):
    """half space: inside is opposite to n"""
    p = V(*p); n = V(*n); n = n / np.linalg.norm(n)
    return (lambda P: (P - p) @ n), None, None
def field(fn): return fn, None, None
def mir(prim):
    f, c, r = prim; m = V(-1, 1, 1)
    return (lambda P: f(P * m)), (None if c is None else c * m), r

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)

# ---------------------------------------------------------------- layers
class Layer:
    """add / cut / clip ordered ops; optional base = (layers, offset, k) makes a shell draped over other layers"""
    def __init__(s, name, mat, base=None, bone=None):
        s.name, s.mat, s.base, s.bone, s.ops, s.disps, s.paints = name, mat, base, bone, [], [], []
    def add(s, *prims, k=.3, bone=None):
        for p in prims: s.ops.append(('+', p, k, bone))
        return s
    def sym(s, *prims, k=.3, bone=None):
        """bone 'arm' -> arm_l / arm_r"""
        for p in prims:
            sfx = bone is not None and bone in SIDED
            s.ops.append(('+', p, k, bone + '_l' if sfx else bone)); s.ops.append(('+', mir(p), k, bone + '_r' if sfx else bone))
        return s
    def cut(s, *prims, k=.15):
        for p in prims: s.ops.append(('-', p, k, None))
        return s
    def symcut(s, *prims, k=.15):
        for p in prims: s.cut(p, mir(p), k=k)
        return s
    def clip(s, *prims, k=.1):
        """keep only what lies inside the (hard) union of prims"""
        s.ops.append(('&', prims, k, None)); return s
    def disp(s, fn): s.disps.append(fn); return s
    def paint(s, prim, mat, soft=0.0): s.paints.append((prim, mat, soft)); return s
    def eval(s, P, kmin=None, disp=True):
        N = len(P)
        if s.base:
            ls, off, bk = s.base; d = np.full(N, FAR, np.float32)
            for l in ls: d = np.minimum(d, l.eval(P, bk, l.name != 'skin'))   # cloth bridges skin detail
            d = d - (off(P) if callable(off) else off)
        else: d = np.full(N, FAR, np.float32)
        for op, p, k, _ in s.ops:
            if kmin is not None and op == '+': k = max(k, kmin)
            if op == '&':
                e = np.full(N, FAR, np.float32)
                for q in p: _into(e, q, P, 2.5, lambda a, b: np.minimum(a, b))
                d = smax(d, e, k)
            elif op == '+': _into(d, p, P, max(2.5, k), lambda a, b, k=k: smin(a, b, k))
            else: _into(d, p, P, max(2.5, k), lambda a, b, k=k: smax(a, -b, k))
        if disp:
            for fn in s.disps:
                m = np.abs(d) < 2
                if m.any(): d[m] += fn(P[m])
        return d

def _into(d, prim, P, margin, fn):
    f, c, r = prim
    if c is None: d[:] = fn(d, f(P)); return
    q = P - c; m = (q * q).sum(-1) < (r + margin) ** 2
    if m.any(): d[m] = fn(d[m], f(P[m]))

SIDED = {'clav', 'arm', 'fore', 'hand', 'fing', 'thumb', 'leg', 'shin', 'foot', 'toe'}

class Model:
    def __init__(s, rig): s.rig = rig; s.layers = []; s.splats = []; s.warps = []; s.skin_layers = []
    def layer(s, name, mat, **kw): l = Layer(name, mat, **kw); s.layers.append(l); return l
    def __getitem__(s, n): return next(l for l in s.layers if l.name == n)
    def eval(s, P):
        d = np.full(len(P), FAR, np.float32); m = np.zeros(len(P), np.int16)
        for i, l in enumerate(s.layers):
            e = l.eval(P); q = e < d; d = np.where(q, e, d); m[q] = i
        return d, m
    def dist(s, P): return s.eval(P)[0]
    def grad(s, P, e=.06):
        o = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], np.float32)
        g = sum(o[i] * s.dist(P + o[i] * e)[:, None] for i in range(4)); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
