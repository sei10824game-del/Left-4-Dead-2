"""Shared humanoid skeleton. All bones have an identity rest rotation; the sculpt is made in an A-pose."""
import numpy as np

class Rig:
    def __init__(s): s.names, s.parent, s.pos = [], {}, {}
    def bone(s, n, parent, p): s.parent[n] = s.names.index(parent) if parent else -1; s.names.append(n); s.pos[n] = np.array(p, float); return s
    def pos_array(s): return np.array([s.pos[n] for n in s.names])
    def __getitem__(s, n): return s.pos[n]
    @property
    def near(s):
        """bone adjacency: itself, parent, children, siblings"""
        n = len(s.names); A = np.eye(n, dtype=np.float32); par = [s.parent[b] for b in s.names]
        for i, p in enumerate(par):
            if p >= 0: A[i, p] = A[p, i] = 1
            for j, q in enumerate(par):
                if p >= 0 and p == q: A[i, j] = 1
        g = {b: i for i, b in enumerate(s.names)}
        for a, b in (('hips', 'belly'), ('leg_l', 'belly'), ('leg_r', 'belly'), ('chest', 'belly'), ('neck', 'sac'), ('head', 'sac'), ('jaw', 'sac'), ('chest', 'sac'), ('chest', 'arm_l'), ('chest', 'arm_r'), ('neck', 'clav_l'), ('neck', 'clav_r'), ('leg_l', 'spine'), ('leg_r', 'spine'), ('neck', 'jaw')):
            if a in g and b in g: A[g[a], g[b]] = A[g[b], g[a]] = 1
        for a in (('leg_l', 'leg_r'), ('arm_l', 'arm_r'), ('clav_l', 'clav_r')):
            if a[0] in g: A[g[a[0]], g[a[1]]] = A[g[a[1]], g[a[0]]] = 0
        return A

def humanoid(H=30.5, hip=16.2, sh=3.6, shy=24.9, leg_x=1.75, up=5.4, fo=5.0, ha=1.9, neck=25.6, head=27.0, knee=.52, spread=35, chest_z=0., head_z=.2, ankle=1.5, foot=1.9, arm_z=0., legs=True, jaw=None):
    """joint layout in px; spread = arm angle from vertical (deg). Asymmetry can be applied by overriding rig.pos afterwards."""
    r = Rig(); a = np.radians(spread); d = np.array([np.sin(a), -np.cos(a), 0]); d2 = np.array([np.sin(a * .8), -np.cos(a * .8), .12]); d2 /= np.linalg.norm(d2)
    r.bone('hips', None, (0, hip, 0)).bone('spine', 'hips', (0, hip + (shy - hip) * .22, 0)).bone('chest', 'spine', (0, hip + (shy - hip) * .55, chest_z))
    r.bone('neck', 'chest', (0, neck, chest_z - .25)).bone('head', 'neck', (0, head, chest_z + head_z - .2)).bone('jaw', 'head', (0, head + 1.0, chest_z + head_z + .3))
    for s, m in (('_l', 1), ('_r', -1)):
        S = np.array([sh, shy, chest_z - .15 + arm_z]); E = S + d * up; W = E + d2 * fo; K = W + d2 * ha
        T = lambda p: (p[0] * m, p[1], p[2])
        r.bone('clav' + s, 'chest', T((sh * .25, shy - .1, chest_z))).bone('arm' + s, 'clav' + s, T(S)).bone('fore' + s, 'arm' + s, T(E)).bone('hand' + s, 'fore' + s, T(W))
        r.bone('fing' + s, 'hand' + s, T(K)).bone('thumb' + s, 'hand' + s, T(W + d2 * ha * .35 + np.array([-.15, 0, .55])))
        if not legs: continue
        hy = hip - .9; ky = ankle + (hy - ankle) * knee
        r.bone('leg' + s, 'hips', T((leg_x, hy, 0))).bone('shin' + s, 'leg' + s, T((leg_x * 1.08, ky, .25))).bone('foot' + s, 'shin' + s, T((leg_x * 1.12, ankle, -.25))).bone('toe' + s, 'foot' + s, T((leg_x * 1.18, .55, foot)))
    return r
