"""Anatomy, faces and clothes built from sdf primitives on a rig."""
import numpy as np
from sdf import *
from rig import humanoid

A = np.array
def L(a, b, t): return A(a) + (A(b) - A(a)) * t
def off(p, x=0, y=0, z=0): return A(p) + A([x, y, z])

# ------------------------------------------------------------------ flesh
def torso(m, w=1., d=1., belly=0., gaunt=0., muscle=1., bust=0., hipw=1., butt=1.):
    s = m['skin']; r = m.rig; hp, sp, ch, nk = r['hips'], r['spine'], r['chest'], r['neck']; sh = r['arm_l'][0] / 3.6; cz = ch[2]
    H = nk[1] - hp[1]; y = lambda t: hp[1] + H * t; g = 1 - .16 * gaunt
    s.add(ell((0, y(.66), cz), (3.05 * w * sh * g, 3.5 * H / 9.4, 1.95 * d * g)), k=.6, bone='chest')
    s.add(ell((0, y(.83), cz - .15), (3.2 * w * sh, 1.5, 1.5 * d)), k=.8, bone='chest')
    s.add(ell((0, y(.32), .1), (2.45 * w * g, 2.6 * H / 9.4, 1.55 * d * g)), k=.8, bone='spine')
    s.add(ell((0, y(.02), -.05), (2.75 * w * hipw, 1.9, 1.7 * d)), k=.8, bone='hips')
    s.sym(ell((1.25 * w * hipw, y(-.08), -1.0 * d), (1.45 * butt, 1.55, 1.25 * butt)), k=.6, bone='hips')
    s.sym(ell((1.42 * w * sh, y(.76), cz + 1.15 * d), (1.45 * w * sh, 1.05, .75 * muscle)), k=.5, bone='chest')           # pecs
    if bust: s.sym(ell((1.3 * w, y(.68), cz + 1.35 * d), (1.15, 1.1, 1.15 * bust)), k=.5, bone='chest')
    s.sym(ell((2.35 * w * sh, y(.62), cz - .65), (.95, 2.4, 1.1 * muscle)), k=.6, bone='chest')                            # lats
    s.sym(cone((.75, nk[1] + .6, cz - .55), (3.0 * sh, r['arm_l'][1] + .55, cz - .35), .8 * muscle, .7), k=.7, bone='chest')  # traps
    s.sym(cone((.35, nk[1] - .35, cz + 1.0), (2.9 * sh, r['arm_l'][1] + .5, cz + .25), .3, .33), k=.35, bone='chest')        # clavicles
    if belly: s.add(ell((0, y(.26), .5 + .55 * belly), (2.6 * w + .9 * belly, 2.3 + .7 * belly, 1.4 + 1.25 * belly)), k=1.2, bone='spine')
    s.cut(cone((0, y(.12), -2.15 * d), (0, y(.8), cz - 2.25 * d), .32), k=.7)                                             # spine furrow
    if gaunt:
        # ribs, hollow belly, hip bones
        def ribs(P):
            yy = P[:, 1] + np.abs(P[:, 0]) * .45 - np.maximum(P[:, 2] - cz, 0) * .1; mk = sstep(y(.38), y(.46), P[:, 1]) * sstep(y(.86), y(.74), P[:, 1]) * sstep(.25, .9, np.abs(P[:, 0])) * (np.abs(P[:, 0]) < 3.4)
            return -.13 * gaunt * mk * np.cos(yy * 2 * np.pi / 1.05)
        s.disp(ribs); s.cut(ell((0, y(.27), 2.3 * d), (1.9 * w, 1.9, .95 * gaunt)), k=1.0); s.sym(cone((1.1, y(.03), 1.25 * d), (2.35 * w * hipw, y(.17), .55), .35), k=.5, bone='hips')
    s.add(cone((0, nk[1] - 1.0, nk[2] - .1), off(r['head'], 0, .9, -.35), 1.3 * (.75 + .25 * muscle), 1.12), k=.5, bone='neck')
    s.sym(cone((.35, nk[1] - .3, nk[2] + 1.0), off(r['head'], 1.15, .8, -.3), .3, .4), k=.35, bone='neck')

def arm(m, sd, muscle=1., thick=1., gaunt=0., fingers=True, claw=0., curl=.35, hand=1.):
    """fingers are long and hooked when claw > 0"""
    s = m['skin']; r = m.rig; S, E, W, K = r['arm' + sd], r['fore' + sd], r['hand' + sd], r['fing' + sd]; x = 1 if sd == '_l' else -1; g = 1 - .25 * gaunt; t = thick * g
    d = (E - S) / np.linalg.norm(E - S); f = (W - E) / np.linalg.norm(W - E); ul = np.linalg.norm(E - S); fl = np.linalg.norm(W - E); fr = A([0, 0, 1.])
    s.add(ell(S + d * .55 + A([x * .1, .1, 0]), A([1.2, 1.55, 1.25]) * t * (.8 + .2 * muscle), frame(d)), k=.7, bone='arm' + sd)
    s.add(cone(S + d * .5, E, 1.0 * t, .74 * t), k=.4, bone='arm' + sd)
    s.add(ell(L(S, E, .52) + fr * .32 * t, A([.72 * muscle, ul * .3, .72 * muscle]) * t, frame(d)), k=.35, bone='arm' + sd)
    s.add(ell(L(S, E, .5) - fr * .36 * t, A([.78 * muscle, ul * .33, .66 * muscle]) * t, frame(d)), k=.35, bone='arm' + sd)
    s.add(cone(E, W, .74 * t, .47 * thick * (1 - .1 * gaunt)), k=.35, bone='fore' + sd)
    s.add(ell(L(E, W, .27) + A([x * .18, 0, .1]) * t, A([.84 * muscle, fl * .3, .8 * muscle]) * t, frame(f)), k=.4, bone='fore' + sd)
    s.add(ell(E - fr * .5 * t, .42 * t), k=.3, bone='fore' + sd)
    hand_(m, sd, hand, fingers, claw, curl)

def hand_(m, sd, h=1., fingers=True, claw=0., curl=.35, nail=None):
    s = m['skin']; r = m.rig; W, K = r['hand' + sd], r['fing' + sd]; x = 1 if sd == '_l' else -1; f = (K - W) / np.linalg.norm(K - W)
    inw = A([-x, 0, 0]) - f * (A([-x, 0, 0]) @ f); inw /= np.linalg.norm(inw); wd = np.cross(f, inw); wd *= np.sign(wd[2])  # wd: towards the thumb (front)
    pl = np.linalg.norm(K - W)
    s.add(flat(W - f * .1, K - f * .1, .62 * h, .82 * h, inw, .5), k=.3, bone='hand' + sd)
    s.add(ell(W + f * pl * .4 + wd * .45 * h + inw * .15, A([.42, .7, .4]) * h, frame(f)), k=.3, bone='hand' + sd)
    n = s if nail is None else nail
    ln = 1 + claw * .9
    for i in range(4):
        o = (i - 1.5) * .42 * h; a = K + wd * -o * 1.02 + f * (-.12 * abs(i - 1.2)); sp = wd * (-o * .16)
        l1, l2 = (A([.95, 1.05, .98, .75])[i] * h * ln, A([.85, .95, .88, .65])[i] * h * ln)
        d1 = f + inw * curl * .5 + sp; d1 /= np.linalg.norm(d1); d2 = f + inw * (curl * 1.7) + sp; d2 /= np.linalg.norm(d2)
        b = a + d1 * l1; c = b + d2 * l2; rr = .255 * h
        s.add(cone(a - f * .3, b, rr, rr * .95), k=.1, bone='fing' + sd); s.add(cone(b, c, rr * .97, rr * (.72 if claw < .3 else .5)), k=.08, bone='fing' + sd); s.add(ell(b, rr * 1.12), k=.08, bone='fing' + sd)
        if claw: n.add(cone(c - d2 * .1, c + (d2 + inw * .35) * claw * 1.1 * h, rr * .62, .05), k=.05, bone='fing' + sd)
    T = r['thumb' + sd]; d1 = f * .75 + wd * .65 + inw * .25; d1 /= np.linalg.norm(d1); d2 = f + wd * .2 + inw * .35; d2 /= np.linalg.norm(d2); b = T + d1 * .95 * h; c = b + d2 * .85 * h * ln
    s.add(cone(T, b, .36 * h, .29 * h), k=.2, bone='thumb' + sd); s.add(cone(b, c, .29 * h, .2 * h), k=.08, bone='thumb' + sd)
    if claw: n.add(cone(c, c + (d2 + inw * .3) * claw * .9 * h, .17 * h, .05), k=.05, bone='thumb' + sd)

def leg(m, sd, muscle=1., thick=1., gaunt=0., bare=True):
    s = m['skin']; r = m.rig; H, K, F, T = r['leg' + sd], r['shin' + sd], r['foot' + sd], r['toe' + sd]; x = 1 if sd == '_l' else -1; g = 1 - .22 * gaunt; t = thick * g
    tl, cl = np.linalg.norm(K - H), np.linalg.norm(F - K)
    s.add(cone(H + A([0, -.2, 0]), K, 1.55 * t, .92 * t), k=.7, bone='leg' + sd)
    s.add(ell(L(H, K, .42) + A([x * .15, 0, .45]) * t, A([1.15 * muscle, tl * .36, .95 * muscle]) * t), k=.5, bone='leg' + sd)
    s.add(ell(L(H, K, .5) + A([0, 0, -.5]) * t, A([1.0 * muscle, tl * .34, .8 * muscle]) * t), k=.5, bone='leg' + sd)
    s.add(cone(K, F, .84 * t, .52 * thick), k=.4, bone='shin' + sd)
    s.add(ell(L(K, F, .3) + A([x * .1, 0, -.48]) * t, A([.86 * muscle, cl * .27, .78 * muscle]) * t), k=.4, bone='shin' + sd)
    s.add(ell(K + A([0, .05, .5]) * t, A([.6, .72, .5]) * t), k=.3, bone='shin' + sd)
    fw = (T - F) * A([1, 0, 1]); fw = fw / np.linalg.norm(fw)
    s.add(ell(F, .62 * thick), k=.3, bone='foot' + sd); s.add(ell((F[0] - fw[0] * .5, .62, F[2] - fw[2] * .6), (.62 * thick, .6, .75)), k=.4, bone='foot' + sd)
    s.add(cone((F[0], 1.0, F[2] + .1), (T[0], .55, T[2] - .2), .62 * thick, .5), k=.4, bone='foot' + sd)
    s.add(ell((T[0], .5, T[2] + .15), (.88 * thick, .45, .95)), k=.35, bone='toe' + sd)
    if bare:
        for i in range(5): s.add(cone((T[0] + x * (i - 2) * .33, .38, T[2] + .5), (T[0] + x * (i - 2) * .38, .3, T[2] + 1.35 - .12 * i + (.1 if i == 0 else 0)), .24 if i else .32, .2 if i else .27), k=.08, bone='toe' + sd)

def flesh(m, muscle=1., thick=1., gaunt=0., claw=0., curl=.35, hand=1., bare=False, **kw):
    m.layer('skin', 'skin'); torso(m, gaunt=gaunt, muscle=muscle, **kw)
    for sd in ('_l', '_r'): arm(m, sd, muscle, thick, gaunt, claw=claw, curl=curl, hand=hand); leg(m, sd, muscle, thick, gaunt, bare)

# ------------------------------------------------------------------ head
def head(m, s=1., mouth=.32, mw=1., brow=1., nose=1., jaw=1., cheek=1., hollow=.6, eye=1., eye_y=0., lids=.5, ears=True, teeth=True, jut=0., cran=1., narrow=1., age=.5, eyes=('_l', '_r'), lidmat=None):
    """face in head-bone space; s scales everything. Mouth is sculpted slightly open so the jaw bone can act."""
    k_ = m['skin']; o = m.rig['head']; S = lambda x, y, z: o + A([x * narrow, y, z]) * s
    ad = lambda pr, k=.3, bone='head': k_.add(pr, k=k * s, bone=bone)
    def E(x, y, z, rx, ry, rz, R=None): return ell(S(x, y, z), A([rx * narrow, ry, rz]) * s, R)
    ad(E(0, 3.05, -.3, 1.95 * cran, 2.0 * cran, 2.3 * cran), .6); ad(E(0, 3.0, .75, 1.6, 1.35, 1.2), .6); ad(E(0, 1.45, .75, 1.38, 1.7, 1.35), .5); ad(E(0, 1.7, -.9, 1.5, 1.4, 1.2), .6)
    for x in (1, -1):
        ad(E(x * 1.08, 1.6, 1.22, .58 * cheek, .36, .62), .35); ad(cone(S(x * .28, 2.72, 2.0), S(x * 1.35, 2.72, 1.35), .27 * brow * s, .24 * brow * s), .3)
        if hollow: k_.cut(E(x * 1.45, .85, 1.35, .42, .62, .75 * hollow + .1), k=.5 * s)
        k_.cut(E(x * .76, 2.18 + eye_y, 2.18, .56, .4 * eye, .58), k=.3 * s)
        ad(cone(S(x * 1.3, .95, -.05), S(x * .42 * jaw, -.2, 1.55 + jut), .46 * s, .42 * s), .4, 'jaw')
        k_.add(E(x * .24, 1.22, 2.2, .2 * nose, .17, .24), k=.12 * s, bone='head')
    ad(cone(S(0, 2.4, 1.85), S(0, 1.42, 1.98 + .5 * nose), .2 * s, .28 * s * nose), .25)
    for x in (1, -1): k_.cut(E(x * .15, 1.12, 2.38, .085, .1, .15), k=.05 * s)
    ad(E(0, .86, 1.62, .8 * mw, .42, .55), .35); ad(E(0, -.12, 1.62 + jut, .62 * jaw, .42, .5), .35, 'jaw'); ad(E(0, .2, .8 + jut * .6, 1.05, .45, 1.15), .4, 'jaw')
    ad(E(0, .2 - mouth * .12, 1.86 + jut, .62 * mw, .2, .3), .2, 'jaw')
    mc = E(0, .5, 1.95 + jut * .5, .78 * mw, max(.1, mouth), .85); k_.cut(mc, k=.1 * s)
    k_.paint(E(0, .5, 1.95 + jut * .5, .8 * mw, max(.12, mouth + .02), .9), 'mouth', .05); k_.paint(E(0, .5, 2.0 + jut * .5, .98 * mw, mouth + .17, 1.0), 'lip', .06)
    if ears:
        for x in (1, -1): R = rot(0, x * -20, x * 6); ad(ell(S(x * 1.95 * cran, 1.95, -.3), A([.2, .62, .42]) * s, R), .12); k_.cut(ell(S(x * 2.2 * cran, 1.98, -.22), A([.14, .4, .24]) * s, R), k=.1)
    ey = m.layer('eye', 'eye', bone='head')
    for sd, x in (('_l', 1), ('_r', -1)):
        if sd in eyes: ey.add(E(x * .75, 2.2 + eye_y, 1.55, .43, .43 * min(1.15, eye), .43), k=0)
        if lids: ad(E(x * .76, 2.52 + eye_y - .1 * lids, 1.66, .56, .23, .42), .12); ad(E(x * .76, 1.86 + eye_y + .06 * lids, 1.62, .52, .17, .4), .12)
    m.eyes = [S(x * .75, 2.2 + eye_y, 1.55) for sd, x in (('_l', 1), ('_r', -1)) if sd in eyes]; m.eye_r = .43 * s
    if teeth:
        for nm, bn, y, h in (('teeth_u', 'head', .5 + mouth * .72, .16), ('teeth_d', 'jaw', .5 - mouth * .72, .14)):
            t = m.layer(nm, 'teeth', bone=bn)
            for i in range(8):
                a = (i - 3.5) * .235; t.add(box(S(np.sin(a) * .72 * mw, y + (.03 if i % 3 else -.02), 1.32 + np.cos(a) * .82 + (jut if bn == 'jaw' else 0)), A([.083 * mw, h, .07]) * s, .03 * s, rot(0, np.degrees(a), 0)), k=0)
    if age: k_.disp(lambda P: -.035 * age * s * np.clip(noise(P, (1.2 / s, 3.4 / s, 1.2 / s), 5, 2), -1, 1) * (P[:, 1] > o[1] - .5))
    m.hc = o + A([0, 2.2, .3]) * s
    m.warps.append((m.hc, 3.2 * s, 1.75, 10. * s))

def hand_detail(m, f=1.45):
    for sd in ('_l', '_r'): c = m.rig['fing' + sd] + (m.rig['fing' + sd] - m.rig['hand' + sd]) * .2; m.warps.append((c, 2.4, f, 5.0))

# ------------------------------------------------------------------ clothes
def torn(y, amp, seed, f=1.3): return lambda P: (P[:, 1] * 0 + y) + amp * noise(P * A([1, 0, 1]), f, seed, 3)
def shirt(m, mat, name='shirt', off_=.28, hem=15.2, neck=None, sleeve=.55, k=1.1, tear=.25, seed=1, open_=0., fold=.13, vneck=0., over=('skin',), flare=0., loose=.0):
    r = m.rig; ny = (r['neck'][1] + .15) if neck is None else neck; c = r['neck']
    s = m.layer(name, mat, base=([m[o] for o in over], (lambda P: off_ + flare * sstep(19, hem, P[:, 1])) if flare else off_, k))
    if loose: s.add(ell((0, (hem + 21) / 2, .1), (2.75 + loose, (24 - hem) / 2, 1.8 + loose)), k=1.0)
    reg = [box((0, (hem - 3 + ny) / 2, 0), (r['arm_l'][0] + .55, (ny - hem + 3) / 2, 8), .3)]
    for i, sd in enumerate(('_l', '_r')):
        sl = sleeve[i] if isinstance(sleeve, (tuple, list)) else sleeve
        if sl <= 0: continue
        S, E, W = r['arm' + sd], r['fore' + sd], r['hand' + sd]; d = (E - S) / np.linalg.norm(E - S)
        if sl <= 1: reg.append(cyl(S - d * 2.2, L(S, E, sl), 3.2, .05))
        else: reg += [cyl(S - d * 2.2, E, 3.2, .05), ell(E, 2.2), cyl(E, L(E, W, sl - 1), 2.4, .05)]
    s.clip(*reg, k=.06)
    h = torn(hem, tear, seed); s.ops.append(('&', [field(lambda P: h(P) - P[:, 1])], .06, None))
    s.cut(cone((0, ny - .1, c[2]), (0, ny + 3, c[2] + .2), 1.62, 2.4), k=.15)
    if vneck: s.cut(cone((0, ny + .3, c[2] + 2), (0, ny - vneck, c[2] + 3), .9, .15), k=.1)
    if open_: 
        w = open_; s.cut(field(lambda P: np.maximum(np.abs(P[:, 0] + .1 * noise(P * A([0, 1, 0]), .8, seed + 3)) - (w * .35 + w * .65 * sstep(24.5, hem, P[:, 1])), -P[:, 2])), k=.12)
    s.disp(folds(m, fold, seed)); return s
def folds(m, amp, seed):
    r = m.rig
    def f(P):
        n = noise(P + .6 * noise(P, .4, seed)[:, None], (.42, .8, .42), seed + 9, 2); z = ridge(P, (.5, 1.15, .5), seed + 4, 2) - .4
        e = 0
        for sd in ('_l', '_r'):
            for j in (b for b in ('fore' + sd, 'shin' + sd) if b in r.pos): q = np.linalg.norm(P - r[j], axis=1); e = e + np.exp(-(q / 1.9) ** 2)
        return -amp * (1.0 * n + (.35 + 1.3 * np.minimum(e, 1)) * z * .8)
    return f
def pants(m, mat, name='pants', off_=.26, waist=None, hem=(1.6, 1.6), k=1.0, fold=.13, seed=2, tear=.12, over=('skin',)):
    r = m.rig; wy = r['hips'][1] + 1.0 if waist is None else waist
    s = m.layer(name, mat, base=([m[o] for o in over], off_, k))
    reg = [box((0, (wy + r['leg_l'][1] - 2) / 2, 0), (6, (wy - r['leg_l'][1] + 2) / 2, 6), .1)]
    for sd, x, h in (('_l', 1, hem[0]), ('_r', -1, hem[1])):
        reg.append(field(lambda P, x=x, h=h: np.maximum(np.maximum(-x * P[:, 0] - .05, torn(h, tear, seed + x)(P) - P[:, 1]), P[:, 1] - r['leg_l'][1])))
    s.clip(*reg, k=.05); s.clip(field(lambda P: np.maximum(P[:, 1] - wy, np.abs(P[:, 0]) - r['leg_l'][0] - 2.7 * max(1, r['leg_l'][0] / 1.75))), k=.05); s.disp(folds(m, fold, seed)); return s
def shoes(m, mat='shoe', name='shoe', top=2.3, sole='sole', sc=1., sides=('_l', '_r'), toe=1.):
    s = m.layer(name, mat); so = m.layer(name + '_s', sole) if sole else None
    for sd in sides:
        F, T = m.rig['foot' + sd], m.rig['toe' + sd]; x = 1 if sd == '_l' else -1
        s.add(cone((F[0], 1.1, F[2]), (F[0], top, F[2] - .02), .92 * sc, .84 * sc), k=.3); s.add(ell((F[0], .85, F[2] - .35), A([.86, .8, .9]) * sc), k=.3)
        s.add(cone((F[0], 1.15, F[2] + .3), (T[0], .78, T[2] + .1), .85 * sc, .72 * sc), k=.4); s.add(ell((T[0], .68, T[2] + .45), (.98 * sc, .62 * toe, 1.05 * sc)), k=.4)
        s.cut(cyl((F[0], top - .15, F[2]), (F[0], top + 2, F[2]), .72 * sc, .05), k=.05)
        if so: so.add(flat((F[0], .2, F[2] - .45), (T[0], .2, T[2] + .5), .95 * sc, 1.06 * sc, (0, 1, 0), .26), k=.1)
    m.near_shoe = True; return s
def belt(m, y, mat='leather', w=.32, off_=.42, name='belt', buckle='metal', over=('skin',)):
    s = m.layer(name, mat, base=([m[o] for o in over], off_, 1.1)); s.clip(field(lambda P: np.maximum(np.abs(P[:, 1] - y) - w, np.abs(P[:, 0]) - 4.5)), k=.05)
    if buckle: q = m.layer(name + '_b', buckle, bone='hips'); z = _surf(m[name], (0, y, 5), (0, 0, -1)); q.add(box((0, y, z[2] + .02), (.48, w * 1.15, .12), .05), k=0).cut(box((0, y, z[2] + .12), (.3, w * .7, .2), .02), k=0)
    return s
def _surf(layer, p, d, n=160, L_=8):
    """first hit of a ray on a layer"""
    P = A(p, np.float32) + A(d, np.float32) * np.linspace(0, L_, n)[:, None].astype(np.float32); e = layer.eval(P.astype(np.float32)); i = np.nonzero(e < .02)[0]; return P[i[0]] if len(i) else A(p, float)

def hair(m, mat='hair', style='short', seed=3, s=1., thin=0., line=2.95, name='hair', length=1.):
    """scalp shell plus clumps. style: short, messy, long, bun, pony, bald_top"""
    o = m.rig['head']; q = m.layer(name, mat, base=([m['skin']], .13 * s, .5)); rng = np.random.default_rng(seed)
    front = lambda P: (line + .5 * noise(P * A([1, .15, 1]), 1.9 / s, seed, 2) + .32 * np.minimum(np.abs(P[:, 0] - o[0]) / s, 1.3) - .2) * s + o[1] - np.maximum(0, -(P[:, 2] - o[2] - .7 * s)) * (1.55 if style != 'bald_top' else 1.2)
    def reg(P):
        d = np.maximum(front(P) - P[:, 1], o[1] + .7 * s - P[:, 1])
        d = np.maximum(d, np.linalg.norm(P - (o + A([0, 2.6, -.4]) * s).astype(np.float32), axis=1) - 3.3 * s)   # never spill onto shoulders
        if style == 'bald_top': d = np.maximum(d, P[:, 1] - (o[1] + 3.9 * s))
        if thin: d = np.maximum(d, (noise(P, 1.1 / s, seed + 5, 2) + .75 - 1.3 * (1 - thin)) * .5)
        return d
    q.clip(field(reg), k=.1)
    n = dict(short=80, messy=130, long=90, bun=60, pony=60, bald_top=40)[style]
    for i in range(n):
        th = rng.uniform(-np.pi, np.pi); ph = rng.uniform(.05, 1.35) if style != 'bald_top' else rng.uniform(1.0, 1.5); dr = A([np.sin(ph) * np.sin(th), np.cos(ph), np.sin(ph) * np.cos(th)])
        b = o + A([0, 3.05, -.3]) * s + dr * A([1.95, 2.0, 2.3]) * s * .98
        if b[1] < front(b[None].astype(np.float32))[0] + .1 or rng.random() < thin * .8: continue
        l = {'short': .55, 'messy': 1.05, 'long': .8, 'bun': .5, 'pony': .5, 'bald_top': .5}[style] * rng.uniform(.7, 1.3) * s * length
        if style == 'long':
            if dr[2] > .55 and abs(dr[0]) < .55: d = A([dr[0] * 1.2, .1, .3])
            else: d = A([dr[0] * .5, -1.4, dr[2] * .4 - .3]); 
            l *= 1.2
        else:
            g = A([rng.uniform(-.4, .4), -.75, -.35 if dr[2] < .5 else .5]); g = g - dr * (g @ dr); d = dr * (.5 if style == 'messy' else .22) + g / (np.linalg.norm(g) + .1) * .8 + rng.uniform(-.25, .25, 3)
        d = d / np.linalg.norm(d); q.add(cone(b, b + d * l, rng.uniform(.3, .46) * s, .1 * s), k=.22 * s)
    if style == 'bun': q.add(ell(o + A([0, 3.7, -2.7]) * s, .85 * s), k=.3)
    if style == 'pony':
        p = o + A([0, 3.4, -2.4]) * s
        for i in range(7): b = p + A([rng.uniform(-.25, .25), 0, 0]) * s; q.add(cone(b, b + A([rng.uniform(-.7, .7), -rng.uniform(2.6, 4), -rng.uniform(.3, 1.3)]) * s * length, .4 * s, .1 * s), k=.25)
    return q
def long_locks(m, q, n=26, len_=6., seed=4, s=1., spread=1.0, bone=None, front=True):
    """hanging strands around the back and sides of the head, following neck and shoulders"""
    o = m.rig['head']; rng = np.random.default_rng(seed)
    for i in range(n):
        th = np.pi + (i / (n - 1) - .5) * 2 * (2.35 if front else 1.7); b = o + A([np.sin(th) * 1.95, 2.7 + .9 * abs(np.cos(th / 2 + 1.57)), np.cos(th) * 2.15 - .25]) * s; l = len_ * rng.uniform(.7, 1.1); p = b
        for j in range(3):
            c = p + A([np.sin(th) * .16 * spread + rng.uniform(-.12, .12), -l / 3, np.cos(th) * .1 * spread + rng.uniform(-.1, .1)]); q.add(cone(p, c, (.42 - .1 * j) * s, (.32 - .11 * j) * s), k=.22); p = c

# ------------------------------------------------------------------ props and growths
def on_surface(layers, P, it=8):
    P = np.asarray(P, np.float32); ev = lambda Q: np.min([l.eval(Q.astype(np.float32)) for l in layers], 0)
    for _ in range(it):
        d = np.clip(ev(P), -1, 1); g = np.stack([ev(P + V(*e)) - ev(P - V(*e)) for e in ((.1, 0, 0), (0, .1, 0), (0, 0, .1))], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; P = P - g * d[:, None]
    return P, g
def lumps(m, mat, c, r, n, rr, seed=0, over=('skin',), k=.25, name='lumps', sink=.35, flat_=.75):
    """boils / tumours scattered over the surface inside an ellipsoid region"""
    rng = np.random.default_rng(seed); d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); P, g = on_surface([m[o] for o in over], A(c) + d * A(r))
    q = m.layer(name, mat) if name not in [l.name for l in m.layers] else m[name]
    for p, nn in zip(P, g): x = rng.uniform(*rr) * (1 if rng.random() < .75 else 1.5); q.add(ell(p - nn * x * sink, (x, x * flat_, x), frame(nn)), k=k)
    return q
def rope(layer, pts, r, r2=None, k=.05, bone=None, knots=0):
    pts = [A(p, float) for p in pts]; r2 = r if r2 is None else r2; n = len(pts) - 1
    for i in range(n): layer.add(cone(pts[i], pts[i + 1], r + (r2 - r) * i / n, r + (r2 - r) * (i + 1) / n), k=k, bone=bone)
def spline(pts, n=16):
    from scipy.interpolate import CubicSpline
    pts = np.array(pts, float); t = np.linspace(0, 1, len(pts)); return CubicSpline(t, pts)(np.linspace(0, 1, n))
def gloves(m, mat, name='glove', off_=.12, cuff=.25, sides=('_l', '_r'), flare=.0):
    s = m.layer(name, mat, base=([m['skin']], off_, .15)); reg = []
    for sd in sides: W, E, K = m.rig['hand' + sd], m.rig['fore' + sd], m.rig['fing' + sd]; f = (K - W) / np.linalg.norm(K - W); reg.append(cyl(L(W, E, cuff), W + f * 7, 3.2, .05))
    return s.clip(*reg, k=.04)
def wraps(m, mat, a, b, r=2.4, name='wrap', off_=.12, pitch=.62, seed=0):
    """bandage strips around a limb section"""
    a, b = A(a, float), A(b, float); d = (b - a) / np.linalg.norm(b - a); F = frame(d); s = m.layer(name, mat, base=([m['skin']], off_, .3)) if name not in [l.name for l in m.layers] else m[name]
    if not s.ops: s.ops.append(('&', [], .05, None)); s.disp(lambda P: 0 * P[:, 0])
    s.ops[0][1].append(cyl(a, b, r, .05))
    def f(P):
        q = (P - V(*a)) @ F; u = q[:, 1] / pitch + np.arctan2(q[:, 0], q[:, 2]) / (2 * np.pi) + .15 * noise(P, 1.5, seed); return np.where((np.linalg.norm(q[:, [0, 2]], axis=1) < r) & (q[:, 1] > -.3) & (q[:, 1] < np.linalg.norm(b - a) + .3), .11 * np.abs((u % 1) - .5) * 2 - .04, 0)
    return s.disp(f)
def hood(m, mat, s=1., name='hood', open_=1., tilt=0., collar=True):
    o = m.rig['head']; c = o + A([0, 2.35, -.45]) * s; q = m.layer(name, mat); R = rot(tilt)
    q.add(ell(c, A([2.62, 3.05, 2.95]) * s, R)); q.add(cone(o + A([0, 4.0, -1.6]) * s, o + A([0, 3.6, -3.4]) * s, 1.3 * s, .35 * s), k=1.0 * s)
    if collar: q.add(ell(o + A([0, -.9, -.45]) * s, A([2.7, 1.5, 2.3]) * s), k=1.0)
    q.cut(ell(c + A([0, -.25, .25]) * s, A([2.3, 2.75, 2.65]) * s, R), k=.1); q.cut(ell(o + A([0, 1.9, 2.9]) * s, A([1.75 * open_, 2.6 * open_, 2.4]) * s), k=.25); q.cut(cone(o + A([0, 0, .1]), o + A([0, -3, -.2]), 1.7 * s), k=.2)
    q.disp(lambda P: -.09 * noise(P, (.8, .5, .8), 77, 2)); return q
FONT = {'1': ['010', '110', '010', '010', '111'], '3': ['111', '001', '111', '001', '111'], '7': ['111', '001', '010', '010', '010'], '0': ['111', '101', '101', '101', '111'], 'X': ['101', '101', '010', '101', '101'], '8': ['111', '101', '111', '101', '111'], '4': ['101', '101', '111', '001', '001'], '9': ['111', '101', '111', '001', '111'], '-': ['000', '000', '111', '000', '000']}
def decal(text, c, px, back=False, ax=0):
    """stencil text as a paint volume; ax: 0 = seen from front/back, 2 = seen from the side"""
    rows = ['0'.join(FONT[ch][r] for ch in text) for r in range(5)]; B = A([[int(ch) for ch in r] for r in rows]); h, w = B.shape
    def f(P):
        u = (P[:, 0] if ax == 0 else P[:, 2]) - c[0]; u = u if (ax == 0) ^ back else -u; i = np.floor(u / px + w / 2).astype(int); j = np.floor((c[1] - P[:, 1]) / px + h / 2).astype(int)
        sd = P[:, 2] if ax == 0 else P[:, 0]; ok = (i >= 0) & (i < w) & (j >= 0) & (j < h) & ((sd < 0) if back else (sd > 0)); r = np.ones(len(P)); r[ok] = 1 - 2 * B[j[ok], i[ok]]; return r
    return field(f)
def zones(fn): return field(lambda P: np.where(fn(P), -1.0, 1.0))
