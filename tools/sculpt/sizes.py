"""Measures what the game really shows: skins the shipped mesh/anim files and compares them with the hitboxes in L4D.java.  python sizes.py"""
import os, re, struct, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/main/'); A = R + 'resources/assets/l4dinfected/'; J = R + 'java/com/l4d/infected/'

class Buf:
    def __init__(s, p): s.b = open(p, 'rb').read(); s.i = 0
    def u(s, f): v = struct.unpack_from('>' + f, s.b, s.i); s.i += struct.calcsize('>' + f); return v if len(v) > 1 else v[0]
    def a(s, t, n): v = np.frombuffer(s.b, '>' + t, n, s.i); s.i += v.nbytes; return v
    def s(s): n = s.u('H'); v = s.b[s.i:s.i + n].decode(); s.i += n; return v

def load(n):
    f = Buf(A + f'mesh/{n}.bin'); names, par, rest = [], [], []
    for _ in range(f.u('B')): names.append(f.s()); par.append(f.u('b')); rest.append(f.u('3f'))
    nv = f.u('H'); P = f.a('f4', nv * 3).reshape(-1, 3).astype(float); f.a('i1', nv * 3); f.a('f4', nv * 2); B = f.a('u1', nv * 4).reshape(-1, 4); W = f.a('u1', nv * 4).reshape(-1, 4) / 255.
    f = Buf(A + f'anim/{n}.bin'); nb, nc = f.u('B'), f.u('H'); C = {}
    for _ in range(nc):
        cn = f.s(); f.u('B'); f.u('4f'); fr = f.u('H'); C[cn] = (f.a('i2', fr * 3).reshape(fr, 3) / 256., f.a('i2', fr * nb * 4).reshape(fr, nb, 4) / 32767.)
    return names, par, np.array(rest, float), P, B, W, C

def skin(m, clip, f):
    names, par, rest, P, B, W, C = m; hip, q = C[clip][0][f], C[clip][1][f]; G = []; T = []
    for i, p in enumerate(par):
        x, y, z, w = q[i] / np.linalg.norm(q[i]); r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        G.append(r if p < 0 else G[p] @ r); T.append(rest[i] + hip if p < 0 else T[p] + G[p] @ (rest[i] - rest[p]))
    G, T = np.array(G), np.array(T); V = np.einsum('vkij,vkj->vki', G[B], P[:, None] - rest[B]) + T[B]
    return (V * W[..., None]).sum(1) / W.sum(1, keepdims=True), T

def table():
    box = {n: (float(w), float(h)) for n, w, h in re.findall(r'inf\("(\w+)", \w+::new, ([\d.]+)f, ([\d.]+)f', open(J + 'L4D.java').read())}
    cls = dict(re.findall(r'inf\("(\w+)", (\w+)::new', open(J + 'L4D.java').read())); at = lambda c: re.search(r'float eyeAt\(\) \{ return ([\d.]+)f', open(J + f'entity/{c}.java').read())
    eye = {n: float((at(c) or at('Infected'))[1]) * box[n][1] for n, c in cls.items()}
    return [(n, float(s), int(v) if v.isdigit() else 8, *box[n], eye[n]) for n, s, v in re.findall(r'Reg<>\("(\w+)", L4D\.\w+, [\d.]+f, ([\d.]+)f, ([\w.]+)\)', open(J + 'client/ClientSetup.java').read())]

if __name__ == '__main__':
    print(f"{'name':10} {'upright':>7} | {'idle top':>8} {'walk':>5} {'run':>5} | {'box h':>5} {'d':>5} | {'body w':>6} {'depth':>5} {'box w':>5} | {'eye':>5} {'box eye':>7} | foot")
    for n, s, v, w, h, e in table():
        for k in range(v or 1):
            f = n + (f'_{k}' if v else ''); m = load(f); names, par, rest, P, B, W, C = m; hd = names.index('head'); r = {}
            core = np.isin(B[:, 0], [i for i, b in enumerate(names) if re.fullmatch(r'hips|spine|chest|neck|belly|head|leg_.|shin_.', b)])
            for c in ('idle', 'walk', 'run'):
                L = [skin(m, cn, i) for cn in C if cn.startswith(c + '_') or cn == c for i in range(0, len(C[cn][0]), 3)]; t = [x[0] for x in L]
                r[c] = (np.mean([x[:, 1].max() for x in t]), np.mean([np.ptp(x[core, 0]) for x in t]), np.mean([np.ptp(x[core, 2]) for x in t]), np.mean([x[1][hd, 1] for x in L]) , min(x[:, 1].min() for x in t))
            u = s / 16; i, a, b = r['idle'], r['walk'], r['run']; hh = P[:, 1].max() - rest[hd][1]
            print(f"{f:10} {P[:, 1].max() * u:7.2f} | {i[0] * u:8.2f} {a[0] * u:5.2f} {b[0] * u:5.2f} | {h:5.2f} {h - a[0] * u:+5.2f} | {i[1] * u:6.2f} {i[2] * u:5.2f} {w:5.2f} | {(a[3] + hh * .35) * u:5.2f} {e:7.2f} | {min(i[4], a[4], b[4]) * u:+.2f}")
