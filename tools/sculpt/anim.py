"""Animation kit: pose channels -> FK/IK -> baked clips.
Angles in degrees, positions in px of the sculpt space (x = own left, y up, z forward).
 hip [x,y,z] offset   hipr/spine/chest/neck/head [pitch fwd, yaw left, roll right]   jaw open
 arm_* [swing fwd, out, twist in]  el_* flex  fo_* forearm twist  ha_* [flex to palm, bend fwd, 0]  grip_*  clav_* [up, fwd]
 foot_* [x,y,z] offset of the planted ankle   footr_* [toe down, yaw out, roll]   knee_* pole out   toe_* up
 leg_* [swing fwd, out, twist] + kn_* flex: FK instead of IK, used in proportion to fk_* (0..1)
 at_* [x,y,z]: hand IK target in root space, used in proportion to ik_* (0..1), pole_* elbow direction"""
import numpy as np, struct
from scipy.interpolate import PchipInterpolator

V3 = ('hip', 'hipr', 'spine', 'chest', 'neck', 'head'); S3 = ('arm', 'ha', 'clav', 'foot', 'footr', 'leg', 'at', 'pole'); S1 = ('el', 'fo', 'grip', 'knee', 'toe', 'kn', 'fk', 'ik', 'thumb')
REST = {**{k: (0., 0., 0.) for k in V3}, 'jaw': 0., **{k + s: (0., 0., 0.) for k in S3 for s in ('_l', '_r')}, **{k + s: 0. for k in S1 for s in ('_l', '_r')}}
for s in ('_l', '_r'): REST['arm' + s] = (4., 9., 0.); REST['el' + s] = 14.; REST['grip' + s] = 18.; REST['pole' + s] = (0., 0., -1.)
def mirror(p):
    """swap left/right"""
    o = {}
    for k, v in p.items():
        b = k[:-2] if k[-2:] in ('_l', '_r') else k; n = b + {'_l': '_r', '_r': '_l'}[k[-2:]] if b != k else k
        if b in ('hip', 'foot', 'at', 'pole'): v = (-v[0], v[1], v[2])
        elif b in ('hipr', 'spine', 'chest', 'neck', 'head'): v = (v[0], -v[1], -v[2])
        o[n] = v
    return o
def pose(base=None, **k): p = dict(base or {}); p.update(k); return p
def add(p, **k):
    p = dict(p)
    for n, v in k.items(): q = p.get(n, REST.get(n, 0.)); p[n] = tuple(np.add(q, v)) if np.ndim(v) else q + v
    return p

LAG = {'hip': 0, 'hipr': 0, 'spine': .15, 'chest': .35, 'clav': .4, 'arm': .55, 'el': .95, 'fo': 1.1, 'ha': 1.5, 'grip': 1.6, 'neck': .5, 'head': .8, 'jaw': .4}
class Clip:
    """keys: [(tick, pose)], a pose only needs the channels it changes. Channels flow through keys (pchip) and trail each other by LAG."""
    def __init__(s, keys, n=None, loop=False, lag=1., stride=0., mods=(), upper=False, ticks=None, fin=2.5, fout=4., rate=1.):
        s.loop, s.lag, s.stride, s.mods, s.upper, s.fin, s.fout = loop, lag, stride, mods, upper, fin, fout; s.n = n or int(keys[-1][0]); s.ticks = ticks or s.n; T = {}; cur = dict(REST)
        first = dict(keys[0][1])
        chs = {k for _, p in keys for k in p}
        for t, p in keys:   # a channel a key leaves out is at rest there; IK targets instead flow on between the keys that name them
            for k in chs:
                if k in p or not k.startswith(('at_', 'pole_')): T.setdefault(k, []).append((t, p.get(k, REST.get(k, (0., 0., 0.)))))
        s.ch = {}
        for k, kv in T.items():
            t = np.array([a for a, _ in kv], float); v = np.array([np.atleast_1d(b) for _, b in kv], float)
            if t[0] > 0 and not loop: t = np.r_[0, t]; v = np.r_[np.atleast_1d(REST.get(k, 0.))[None] if k not in first else v[:1], v]
            if loop:
                if t[-1] < s.n: t = np.r_[t, s.n + t[0]]; v = np.r_[v, v[:1]]
                t = np.r_[t[:-1] - s.n, t, t[1:] + s.n]; v = np.r_[v[:-1], v, v[1:]]
            s.ch[k] = PchipInterpolator(t, v, axis=0) if len(t) > 1 else (lambda x, v=v[0]: v)
            s.ch[k].rng = None if loop or len(t) < 2 else (t[0], t[-1]) if len(t) > 1 else None
    def at(s, t):
        p = dict(REST)
        for k, f in s.ch.items():
            b = k[:-2] if k[-2:] in ('_l', '_r') else k; x = t - LAG.get(b, 0) * s.lag
            r = getattr(f, 'rng', None); x = np.clip(x, *r) if r else x; v = f(x); p[k] = np.asarray(v) if len(np.atleast_1d(v)) > 1 else float(np.atleast_1d(v)[0])
        for m in s.mods: m(p, t)
        return p
PchipInterpolator.rng = None

# ------------------------------------------------------------------ solver
def rx(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eul(v): return ry(v[1]) @ rx(v[0]) @ rz(v[2])
def unit(v): return v / (np.linalg.norm(v) + 1e-9)
def minrot(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return -np.eye(3) + 2 * np.outer(*(unit(np.cross(a, [1, 0, .1])),) * 2)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def basis(y, z):
    """frame with -y along the bone, z near `z`"""
    Y = -unit(y); Z = unit(z - Y * (z @ Y)); return np.stack([np.cross(Y, Z), Y, Z], 1)
def quat(M):
    t = np.trace(M)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(M))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-12, 1 + M[i, i] - M[j, j] - M[k, k])) * 2; q = [0] * 4; q[i] = s / 4; q[3] = (M[k, j] - M[j, k]) / s; q[j] = (M[j, i] + M[i, j]) / s; q[k] = (M[k, i] + M[i, k]) / s
    return unit(np.array(q))
def unq(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def mixr(A, B, w):
    if w <= 0: return A
    if w >= 1: return B
    a, b = quat(A), quat(B); b = b if a @ b >= 0 else -b; return unq(unit(a * (1 - w) + b * w))
def two_bone(p, tgt, l1, l2, pole):
    d = tgt - p; L = np.clip(np.linalg.norm(d), abs(l1 - l2) + .05, (l1 + l2) * .9985); u = unit(d); pole = unit(pole - u * (pole @ u)); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(max(l1 * l1 - a * a, 0)); m = p + u * a + pole * h; return m, p + u * L

def floor(P, f, g, l1, l2, me, mw):
    """keep elbow/knee and wrist/ankle above the ground: slide the limb along the floor instead of through it"""
    E = P + f @ [0, -l1, 0]; W = E + g @ [0, -l2, 0]
    if E[1] >= me and W[1] >= mw: return f, g
    T = np.array([W[0], max(W[1], mw), W[2]]); mid = (P + T) / 2; pole = E - mid; up = np.array([0, 1., 0]); out = np.array([pole[0], 0, pole[2]]) + unit(np.cross(up, T - P)) * .3
    for w in np.linspace(0, 1, 11):
        for q in (pole * (1 - w) + unit(out) * w * l1, pole * (1 - w) + (unit(out) + up * w) * w * l1): 
            m, e = two_bone(P, T, l1, l2, q)
            if m[1] >= me: f2 = minrot(f @ [0, -1, 0], m - P) @ f; g2 = minrot(g @ [0, -1, 0], e - m) @ g; return f2, g2
    m, e = two_bone(P, T, l1, l2, up); return minrot(f @ [0, -1, 0], m - P) @ f, minrot(g @ [0, -1, 0], e - m) @ g
def level(M, off, X, m, ext):
    """tilt a hand/foot so its tip stays above height m"""
    d = M @ off * ext; L = np.linalg.norm(d); need = m - X[1]
    if d[1] >= need or need >= L * .95: return M
    h = np.array([d[0], 0, d[2]]); h = unit(h) if np.linalg.norm(h) > 1e-3 else unit(np.array([M[0, 2], 0, M[2, 2]])); y = np.clip(need, -L, L); return minrot(d, h * np.sqrt(max(L * L - y * y, 1e-6)) + np.array([0, y, 0])) @ M
def rest_on_floor(rig, b, M, X):
    """turn a finger bone until its lowest vertex lies on the ground instead of in it (rig.tip: vertices relative to the joint, see bakeanim)"""
    V = getattr(rig, 'tip', {}).get(b)
    for _ in range(4 if V is not None else 0):
        y = V @ M[1] + X[1]; i = y.argmin()
        if y[i] > .05: break
        M = level(M, V[i], X, .12, 1.)
    return M
def solve(rig, p):
    """-> {bone: world rotation}, {bone: world position}; extra bones may be posed with '@bone': [pitch,yaw,roll]"""
    G, X = {}, {}; rp = rig.pos; kf = rig.pos['head'][1] / 27; par = {n: (rig.names[rig.parent[n]] if rig.parent[n] >= 0 else None) for n in rig.names}; S = {}
    def place(b): a = par[b]; X[b] = rp[b] + p['hip'] if a is None else X[a] + G[a] @ (rp[b] - rp[a])
    for b in rig.names:
        place(b); a = par[b]; PG = np.eye(3) if a is None else G[a]; n, sd = (b[:-2], b[-2:]) if b[-2:] in ('_l', '_r') else (b, ''); s = 1 if sd == '_l' else -1
        if b == 'hips': G[b] = eul(p['hipr'])
        elif b in ('spine', 'chest', 'neck', 'head'): G[b] = PG @ eul(p[b])
        elif b == 'jaw': G[b] = PG @ rx(p['jaw'])
        elif n == 'clav': c = p[b]; G[b] = PG @ ry(-s * c[1]) @ rz(s * c[0])
        elif n == 'arm':
            v = p[b]; A = minrot(rp['fore' + sd] - rp[b], (0, -1, 0)); f = PG @ rx(-v[0]) @ rz(s * v[1]) @ ry(-s * v[2]); A2 = minrot(rp['hand' + sd] - rp['fore' + sd], (0, -1, 0)); g = f @ rx(-p['el' + sd]) @ ry(-s * p['fo' + sd]); w = p['ik' + sd]
            if w > 0:
                l1, l2 = np.linalg.norm(rp['fore' + sd] - rp[b]), np.linalg.norm(rp['hand' + sd] - rp['fore' + sd]); m, e = two_bone(X[b], np.asarray(p['at' + sd], float), l1, l2, np.asarray(p['pole' + sd], float) + 1e-3); hinge = -(np.asarray(p['pole' + sd]) + 1e-3); f2 = basis(m - X[b], hinge); g2 = basis(e - m, hinge) @ ry(-s * p['fo' + sd]); f, g = mixr(f, f2, w), mixr(g, g2, w)
            K_, F_ = 'fore' + sd, 'hand' + sd; f, g = floor(X[b], f, g, np.linalg.norm(rp[K_] - rp[b]), np.linalg.norm(rp[F_] - rp[K_]), kf * .9, kf * .8); G[b] = f @ A; S[K_] = g @ A2; S[F_] = g
        elif n == 'fore': G[b] = S[b]
        elif n == 'hand': A = minrot(rp['fing' + sd] - rp[b], (0, -1, 0)); v = p['ha' + sd]; S[b] = S[b] @ rx(v[1]) @ rz(-s * v[0]) @ ry(-s * v[2]); G[b] = level(S[b] @ A, rp['fing' + sd] - rp[b], X[b], kf * .45, 1.9)
        elif n == 'fing': G[b] = G['hand' + sd] @ rz(-s * p['grip' + sd]); G[b] = rest_on_floor(rig, b, G[b], X[b])
        elif n == 'thumb': G[b] = G['hand' + sd] @ rx(p['grip' + sd] * .35 + p['thumb' + sd]) @ rz(-s * p['grip' + sd] * .3); G[b] = rest_on_floor(rig, b, G[b], X[b])
        elif n == 'leg':
            K, F = 'shin' + sd, 'foot' + sd; v = p[b]; A = minrot(rp[K] - rp[b], (0, -1, 0)); A2 = minrot(rp[F] - rp[K], (0, -1, 0)); fk = p['fk' + sd]
            f = PG @ rx(-v[0]) @ rz(s * v[1]) @ ry(s * v[2]); g = f @ rx(p['kn' + sd]); r_ = p['footr' + sd]; fr = ry(s * r_[1]) @ rx(r_[0]) @ rz(-s * r_[2]); fkf = g @ rx(r_[0]) @ rz(-s * r_[2])
            if fk < 1:
                l1, l2 = np.linalg.norm(rp[K] - rp[b]), np.linalg.norm(rp[F] - rp[K]); yaw = p['hipr'][1] * .5 + s * (p['knee' + sd] + r_[1] * .6); pole = ry(yaw) @ np.array([0, .05, 1.]); tg = rp[F] + np.asarray(p['foot' + sd], float); ball = rp['toe' + sd] - rp[F]; tg = tg + [0, max(0, rp['toe' + sd][1] - tg[1] - (fr @ ball)[1]), 0]; m, e = two_bone(X[b], tg, l1, l2, pole); f2 = basis(m - X[b], pole); g2 = basis(e - m, pole); f, g, fr = mixr(f2, f, fk), mixr(g2, g, fk), mixr(fr, fkf, fk)
            else: fr = fkf
            f, g = floor(X[b], f, g, np.linalg.norm(rp[K] - rp[b]), np.linalg.norm(rp[F] - rp[K]), kf * 1.0, kf * 1.0) if fk > 0 else (f, g); G[b] = f @ A; S[K] = g @ A2; S[F] = level(fr, rp['toe' + sd] - rp[F], X[b] + f @ [0, -np.linalg.norm(rp[K] - rp[b]), 0] + g @ [0, -np.linalg.norm(rp[F] - rp[K]), 0], kf * .5, 1.7) if fk > 0 else fr
        elif n in ('shin', 'foot'): G[b] = S[b]
        elif n == 'toe': G[b] = G['foot' + sd] @ rx(-p['toe' + sd])
        else: G[b] = PG @ eul(p.get('@' + b, (0, 0, 0)))
    return G, X

def skin(r, G, X):
    """linear blend skinning, exactly what the game does"""
    rig, W = r['rig'], r['W']; top = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, top, 1); w = w / w.sum(1, keepdims=True); w[w < .04] = 0; w /= w.sum(1, keepdims=True)
    R = np.stack([G[n] for n in rig.names]); T = np.stack([X[n] - G[n] @ rig.pos[n] for n in rig.names]); P = 0; N = 0
    for i in range(4): m = R[top[:, i]]; P = P + w[:, i:i + 1] * (np.einsum('nij,nj->ni', m, r['pos']) + T[top[:, i]]); N = N + w[:, i:i + 1] * np.einsum('nij,nj->ni', m, r['nor'])
    return P, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)

# ------------------------------------------------------------------ bake
def bake(rig, clips, path):
    """clip block: name, flags(1 loop, 2 upper), ticks, stride (blocks per cycle), fade in, fade out, frames, frame data (hip xyz + a quat per bone as shorts)"""
    from bake import utf
    o = [struct.pack('>BH', len(rig.names), len(clips))]
    for name, c in clips.items():
        fr = max(2, int(np.ceil(c.n)) + 1); q = np.zeros((fr, len(rig.names), 4)); hp = np.zeros((fr, 3))
        for i in range(fr):
            t = c.n * i / (fr - 1); p = c.at(t); G, _ = solve(rig, p); hp[i] = p['hip']
            for j, b in enumerate(rig.names):
                a = rig.parent[b]; L = G[b] if a < 0 else G[rig.names[a]].T @ G[b]; k = quat(L)
                if i and k @ q[i - 1, j] < 0: k = -k
                q[i, j] = k
        o.append(utf(name) + struct.pack('>BffffH', (1 if c.loop else 0) | (2 if c.upper else 0), c.ticks, c.stride, c.fin, c.fout, fr))
        o.append(np.round(np.clip(hp * 256, -32767, 32767)).astype('>i2').tobytes()); o.append(np.round(q * 32767).astype('>i2').tobytes())
    open(path, 'wb').write(b''.join(o))
