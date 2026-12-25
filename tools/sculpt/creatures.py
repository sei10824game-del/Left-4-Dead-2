"""Every infected: rig + sculpt + clothes + paint. Original designs."""
import numpy as np
from sdf import *
from body import *
from body import _surf
import mats as M
from mats import C, mix

REG = {}
def creature(n, **o):
    def d(fn): REG[n] = (fn, o); return fn
    return d
def base(**kw): d = dict(M.BASE); d.update(kw); return d
def gorefeed(m, seed=0, mouth=1.3, chest=1.6, hands=1.3, extra=()):
    r = m.rig; h = r['head']; s = [(h + A([0, .1, 2.0]), mouth), ((h[0] + .3, r['chest'][1] + 1.6, r['chest'][2] + 2), chest), (r['fing_l'], hands), (r['fing_r'], hands * 1.15)]; m.splats.append(M.blood(s + list(extra), seed))

# =============================================================== common infected
@creature('common_0', tris=1900, res=256)
def common_0():   # lumberjack: plaid shirt, one sleeve torn off at the elbow
    m = Model(humanoid()); flesh(m, muscle=.95, gaunt=.35); head(m, 1.06, mouth=.34); hand_detail(m)
    shirt(m, M.cloth('8a8570', pattern=M.plaid('6e3a34', '3a2628', '94886e'), seed=1), sleeve=(1.55, .8), hem=14.6, tear=.7, seed=3); pants(m, M.denim(), seed=4, hem=(1.4, 2.2)); shoes(m)
    hair(m, style='messy', thin=.2); gorefeed(m, 2); m.splats.append(M.grime())
    return m, base(skin=M.skin(), hair=M.hairm('3a2a1c'))
@creature('common_1', tris=1900, res=256)
def common_1():   # drifter: zip hoodie with the hood down over a grey tee, cargo trousers
    m = Model(humanoid(sh=3.45)); flesh(m, muscle=.85, gaunt=.6); head(m, 1.05, mouth=.22, brow=1.15, nose=1.15); hand_detail(m)
    shirt(m, M.cloth('8f8d86', seed=5), sleeve=.5, hem=15.0, seed=5); hd = shirt(m, M.cloth('4c5a4a', seed=6, stain=.6), name='hoodie', off_=.55, sleeve=(1.85, 1.9), hem=14.2, over=('skin',), open_=1.5, seed=7, fold=.2, tear=.4, loose=.05)
    c = m.rig['neck']; hd.add(ell(c + A([0, .1, -1.7]), (2.3, 1.1, 1.5)), k=.8); hd.add(torus(c + A([0, .1, -.1]), 1.75, .5, (0, 1, .35)), k=.4)
    pants(m, M.cloth('5a5142', seed=8), hem=(.9, 1.0), seed=8, off_=.38, fold=.2); shoes(m, M.leather('4a4a4c')); hair(m, style='short', thin=.35, seed=8); gorefeed(m, 9, chest=1.9)
    m.splats.append(M.grime(seed=3)); return m, base(skin=M.skin('8b8d86', '4c4c50', '6e4450', seed=4), hair=M.hairm('1e1a18'))
@creature('common_2', tris=1900, res=256)
def common_2():   # mechanic: navy coveralls, name patch, bald on top
    m = Model(humanoid(sh=3.8, leg_x=1.85)); flesh(m, muscle=1.12, belly=.35); head(m, 1.06, mouth=.4, cheek=1.1, jaw=1.15); hand_detail(m)
    mt = M.cloth('34445c', seed=11, stain=.8, stainc='15130f'); s = shirt(m, mt, sleeve=(1.3, 1.35), hem=13.5, off_=.34, seed=11, vneck=2.2, fold=.18); pants(m, mt, hem=(.9, .9), waist=17.5, off_=.36, seed=12, fold=.18)
    s.paint(field(lambda P: np.maximum(np.maximum(np.abs(P[:, 0] - 1.7) - .8, np.abs(P[:, 1] - 23) - .35), -P[:, 2])), 'patch'); s.paint(field(lambda P: np.maximum(np.abs(P[:, 0]) - .07, -P[:, 2])), 'metal'); belt(m, 16.6, off_=.5); shoes(m, sc=1.08, top=3)
    hair(m, 'hair', 'bald_top', seed=12); gorefeed(m, 13); m.splats.append(M.grime(9, .7, seed=6, col='191512', all_=.35)); return m, base(skin=M.skin('958a78', '57493c', '7a463e', seed=8), hair=M.hairm('55504a', gray=.5), patch=M.cloth('b8ad92', stain=.3))
@creature('common_3', tris=1900, res=256)
def common_3():   # hospital orderly (f): teal scrubs, hair in a bun
    m = Model(humanoid(sh=3.2, leg_x=1.7, hip=16)); flesh(m, muscle=.72, thick=.9, gaunt=.4, bust=.55, w=.9, hipw=1.08, hand=.92); head(m, 1.03, mouth=.36, brow=.6, jaw=.85, nose=.85, narrow=.94); hand_detail(m)
    mt = M.cloth('4f8580', seed=21, stain=.35); shirt(m, mt, sleeve=(.62, .62), hem=14.0, vneck=1.7, seed=21, off_=.36, flare=.25, tear=.15); pants(m, mt, hem=(1.2, 1.2), seed=22, off_=.36, fold=.18); shoes(m, M.leather('8c8a84'), sole=M.rubber('8a867c'), sc=.92, top=1.9)
    hair(m, style='bun', seed=22); gorefeed(m, 23, chest=2.3, extra=[((-1.5, 17, 2), 1.4)]); m.splats.append(M.grime(5, .5, seed=8)); return m, base(skin=M.skin('a0a08e', '5a5a50', '80505a', seed=12), hair=M.hairm('6a4a2a'))
@creature('common_4', tris=1900, res=256)
def common_4():   # runner (f): torn tank top, track shorts, one shoe lost
    m = Model(humanoid(sh=3.2, hip=16.4)); flesh(m, muscle=.85, thick=.92, gaunt=.55, bust=.45, w=.88, hipw=1.05, bare=True, hand=.92); head(m, 1.03, mouth=.42, brow=.6, jaw=.82, nose=.8, narrow=.94, hollow=.9); hand_detail(m)
    s = shirt(m, M.cloth('a8503e', seed=31), sleeve=0, hem=16.4, tear=.9, off_=.16, seed=31, fold=.08); s.symcut(cone((3.4, 25.6, 0), (3.6, 21.5, 0), 1.35), k=.2); pants(m, M.cloth('2f3440', seed=32), hem=(11.2, 10.6), tear=.3, seed=32, off_=.34)
    m['pants'].paint(field(lambda P: np.abs(np.abs(P[:, 2]) - 0) - .22 + 9 * (np.abs(P[:, 0]) < 2.2)), 'stripe'); shoes(m, M.cloth('b8b4aa', stain=.7), sides=('_l',), sc=.92, top=1.9, sole=M.rubber('9a3a30')); hair(m, style='pony', seed=33)
    m['skin'].cut(ell(m.rig['arm_r'] + A([-1.3, -1.6, .8]), (.8, 1.2, .8)), k=.2).paint(ell(m.rig['arm_r'] + A([-1.3, -1.6, .8]), (1.15, 1.6, 1.15)), 'gore', .25); gorefeed(m, 34, extra=[((-1, 11, 1.5), 1.6)]); m.splats.append(M.grime(6, .5, seed=9))
    return m, base(skin=M.skin('93917a', '544a42', '7c4650', seed=17, veins=.8), hair=M.hairm('7c6a48'), stripe=M.cloth('b0aea4'))
@creature('common_5', tris=2000, res=256)
def common_5():   # office worker: open suit jacket, loose tie
    m = Model(humanoid(sh=3.55)); flesh(m, muscle=.85, gaunt=.25, belly=.15); head(m, 1.06, mouth=.3, nose=1.2, cheek=.9); hand_detail(m)
    shirt(m, M.cloth('b9b5a8', seed=41), sleeve=(1.95, 1.95), hem=15.5, seed=41, fold=.08); pants(m, M.cloth('2c2d33', seed=42, stain=.3), hem=(1.0, 1.0), seed=42); j = shirt(m, M.cloth('34353d', seed=43, stain=.35, weave=.6), name='jacket', off_=.58, sleeve=(1.75, 1.05), hem=13.6, tear=.5, open_=1.7, seed=43, vneck=2.5, fold=.14)
    t = m.layer('tie', M.cloth('6b2028', seed=44)); f = lambda y: m['shirt'].eval(np.stack([np.zeros(40), np.full(40, y), np.linspace(0, 5, 40)], 1).astype(np.float32)); zs = [np.linspace(0, 5, 40)[np.argmax(f(y) > 0)] for y in (24.6, 22.5, 20, 17.8)]
    t.add(box((0.05, 24.7, zs[0] + .05), (.42, .38, .28), .15)); rope(t, [(.05, 24.4, zs[0]), (.15, 22.5, zs[1] + .1), (.35, 20, zs[2] + .1), (.2, 17.8, zs[3] + .1)], .28, .55, k=.1); t.disp(lambda P: 0 * P[:, 0]); shoes(m, M.leather('1c1614'), top=2.0); hair(m, 'hair', 'bald_top', seed=45); gorefeed(m, 46); m.splats.append(M.grime(4, .5, seed=12, all_=.2))
    return m, base(skin=M.skin('a39a88', '5c5046', '84504c', seed=22), hair=M.hairm('4a3c30', gray=.3))
@creature('common_6', tris=2000, res=256)
def common_6():   # long-haired woman: mustard cardigan, knee skirt
    r = humanoid(sh=3.15, leg_x=1.65, hip=16.1); r.bone('skirt', 'hips', (0, 14.6, 0)); m = Model(r); flesh(m, muscle=.7, thick=.88, gaunt=.45, bust=.6, w=.88, hipw=1.1, hand=.92); head(m, 1.02, mouth=.38, brow=.55, jaw=.8, nose=.8, narrow=.93); hand_detail(m)
    shirt(m, M.cloth('b3aca0', seed=51), sleeve=0, hem=15.8, seed=51, off_=.18); shirt(m, M.cloth('9a7434', seed=52, stain=.5, weave=2.2), name='cardi', sleeve=(1.6, 1.85), hem=14.4, off_=.42, open_=1.3, seed=52, tear=.35, fold=.16)
    s = m.layer('skirt', M.cloth('4a3a44', pattern=M.stripes('4a3a44', '3a2d38', .9, 0), seed=53)); s.add(cone((0, 15.8, 0), (0, 9.4, 0), 2.6, 3.7), k=.2); h = torn(9.3, .5, 54); s.clip(field(lambda P: np.maximum(h(P) - P[:, 1], P[:, 1] - 16.6)), k=.05); s.cut(cone((0, 13.5, 0), (0, 6, 0), 2.3, 3.4), k=.1); s.disp(lambda P: -.22 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 11 + noise(P, .4, 5)) * sstep(16, 10, P[:, 1]))
    m.skirt = 'skirt'; shoes(m, M.leather('3a2420'), sc=.86, top=1.6); q = hair(m, style='long', seed=55, line=3.3); long_locks(m, q, 26, 6.6, 56); gorefeed(m, 57, chest=2.1); m.splats.append(M.grime(7, .5, seed=13))
    return m, base(skin=M.skin('9c9a8a', '555048', '7c4a55', seed=27), hair=M.hairm('2a1c18'))
@creature('common_7', tris=2000, res=256)
def common_7():   # heavy tourist: loud shirt over a paunch, shorts
    m = Model(humanoid(sh=3.95, leg_x=2.05, neck=25.4, head=26.7)); flesh(m, muscle=1.0, thick=1.18, belly=.95, w=1.08, d=1.1); head(m, 1.1, mouth=.36, cheek=1.25, hollow=0, jaw=1.2, brow=.9, narrow=1.08); hand_detail(m)
    def pat(P, N, r): k = cells(P, .62, 4); return np.where((k[:, 0] < .36)[:, None], C('b9973a'), np.where((k[:, 0] < .46)[:, None], C('7c2f3a'), C('2d5a5c'))).astype(np.float32)
    s = shirt(m, M.cloth('2d5a5c', pattern=pat, seed=61), sleeve=(.9, .9), hem=13.4, open_=.8, seed=61, off_=.42, flare=.3, tear=.3); pants(m, M.cloth('86795c', seed=62), hem=(8.2, 7.8), seed=62, off_=.4); shoes(m, M.leather('5a4a3a'), top=1.7); hair(m, style='short', thin=.55, seed=63); gorefeed(m, 64, chest=2.0, extra=[((1.2, 18.5, 4), 1.7)]); m.splats.append(M.grime(5, .5, seed=14))
    return m, base(skin=M.skin('a08e7e', '5e4a42', '8a4a48', seed=31), hair=M.hairm('6a5238'))

# =============================================================== uncommon infected
@creature('ceda', tris=2200, res=256)
def ceda():       # field decontamination worker: sagging ochre suit, porthole hood, twin filters, tank
    m = Model(humanoid(sh=3.6)); flesh(m, muscle=.95, belly=.15); head(m, 1.0, ears=False, teeth=False); m['skin'].paint(field(lambda P: P[:, 1] * 0 - 1), 'skin')
    mt = M.plastic('b9a03c', 3, .5); sm = lambda P, N, c: mix(mt(P, N, c), C('5b4a28'), sstep(.05, .5, noise(P, .5, 9, 4)) * .5)
    s = shirt(m, sm, sleeve=(1.95, 1.95), hem=14, neck=27.4, off_=.6, seed=71, fold=.3, k=1.4, loose=.35, tear=0); pants(m, sm, hem=(1.5, 1.5), waist=17.4, off_=.62, seed=72, fold=.3)
    o = m.rig['head']; h = m.layer('hood', sm, bone='head'); h.add(ell(o + A([0, 2.3, -.1]), (2.75, 3.1, 2.85))); h.add(cone(o + A([0, 0, -.2]), o + A([0, -1.6, -.2]), 2.4, 2.7), k=1.0); h.disp(lambda P: -.12 * ridge(P, (.6, .9, .6), 74, 2)); h.cut(cyl(o + A([0, 2.55, 1.6]), o + A([0, 2.65, 4]), 1.75, .1), k=.1)
    g = m.layer('ring', M.rubber('26241f'), bone='head'); g.add(torus(o + A([0, 2.55, 2.25]), 1.75, .24, (0, .05, 1))); v = m.layer('visor', 'visor', bone='head'); v.add(ell(o + A([0, 2.55, 1.75]), (1.68, 1.68, .85)))
    f = m.layer('filt', M.rubber('2b2a27', 2), bone='head'); f.add(ell(o + A([0, .55, 2.35]), (.95, .75, .8)), k=.2); [f.add(cyl(o + A([x * .7, .35, 2.5]), o + A([x * 1.45, .0, 3.35]), .58, .08), k=.05) for x in (1, -1)]; c = m.layer('cap', M.metal('8c8f86', .5), bone='head'); [c.add(cyl(o + A([x * 1.38, .03, 3.27]), o + A([x * 1.55, -.05, 3.47]), .5, .05)) for x in (1, -1)]
    t = m.layer('tank', M.metal('8d5a34', .6, 4), bone='chest'); [t.add(cyl((x * 1.05, 17.6, -3.2), (x * 1.05, 23.8, -3.2), 1.0, .35)) for x in (1, -1)]; t2 = m.layer('straps', M.leather('2a2622'), base=([m['shirt']], .16, 1)); t2.clip(field(lambda P: np.maximum(np.abs(np.abs(P[:, 0]) - 1.9) - .32, 17 - P[:, 1])), field(lambda P: np.maximum(np.abs(P[:, 1] - 17.2) - .32, np.abs(P[:, 0]) - 4)), k=.03)
    ho = m.layer('hose', M.rubber('1d1c1a')); rope(ho, spline([(-1.05, 23.9, -3.2), (-2.9, 26, -2.2), (-2.6, 26.6, 1.0), (-1.0, 26.9, 2.7)], 14), .3); gloves(m, M.rubber('34362e'), off_=.2, cuff=.35); shoes(m, M.rubber('2c2b27'), sc=1.18, top=3.6); hand_detail(m, 1.3)
    m['shirt'].cut(ell((2.3, 19.5, 2.2), (.7, 1.5, 1.2)), k=.1); m['shirt'].paint(ell((2.3, 19.5, 2.2), (1.0, 1.9, 1.5)), 'gore', .2); gorefeed(m, 75, mouth=.01, chest=1.9, hands=1.9); m.splats.append(M.grime(8, .7, seed=16, all_=.25))
    v.cut(field(lambda P: P[:, 0] * .8 - (P[:, 1] - o[1] - 2.6) * .5 + .7 - .5 * noise(P, 1.3, 78, 2)), k=.02); [f_.cut(ell(o + A([-1.0, 3.0, 3.2]), (.01, .01, .01)), k=0) for f_ in ()]; gl = lambda P: sstep(.35, .9, N_(P)); N_ = lambda P: noise(P, (.9, .5, .9), 5, 2)
    vis = lambda P, N, c: mix(np.tile(C('2c3830'), (len(P), 1)), C('b0bfa0'), np.clip(sstep(.5, .95, N[:, 1] * .8 + N[:, 0] * .5) * .6 + gl(P) * .4, 0, .8)); return m, base(skin=M.skin('8e8a70'), visor=vis)
@creature('mudman', tris=1900, res=256)
def mudman():     # swamp dweller buried in dried mud, reeds and roots
    m = Model(humanoid(sh=3.7, spread=38)); flesh(m, muscle=1.1, gaunt=.45, bare=True, claw=.25); head(m, 1.04, mouth=.4, brow=1.3, ears=False, hollow=.9); hand_detail(m)
    pants(m, M.cloth('4a4030', seed=81), hem=(5.5, 8.5), tear=1.1, seed=81, off_=.2); mud = m.layer('mud', 'mud', base=([m['skin'], m['pants']], .18, .8)); mud.clip(field(lambda P: -(noise(P, .42, 82, 3) + .16 + .5 * sstep(9, 0, P[:, 1]) - .9 * np.exp(-(np.linalg.norm(P - V(*(m.rig['head'] + A([0, 1.7, 2.2]))), axis=1) / 1.8) ** 2)) * .9), k=.15); mud.disp(lambda P: -.22 * np.abs(noise(P, 1.3, 83, 3)) + .07 * noise(P, (2.2, .4, 2.2), 91, 2))
    lumps(m, 'mud', (0, 24, -1.2), (4, 3, 2.5), 16, (.5, .95), 85, over=('skin',), k=.5, name='clods'); rng = np.random.default_rng(8); q = m.layer('reed', M.flatc('5f6a34', .4))
    P, g = on_surface([m['skin']], A([0, 25, -1.5]) + rng.normal(size=(11, 3)) * A([2.6, 1.5, 1]))
    for p, n in zip(P, g): d = n * .6 + A([rng.uniform(-.4, .4), rng.uniform(-1, .5), -.2]); rope(q, [p, p + d * 1.1, p + d * 1.7 + A([0, -1.2, 0])], .14, .05)
    gorefeed(m, 86, hands=.8, chest=.9); f = lambda P, N, c: mix(np.tile(C('5b4a34'), (len(P), 1)), C('332719'), np.clip(sstep(-.4, .5, noise(P, .8, 87, 4)) * .8 + sstep(.08, 0, np.diff(cells(P + .5 * noise(P, .7, 89, 2)[:, None], .75, 84), axis=1)[:, 0]) * .55 * sstep(-.1, .35, noise(P, .35, 90, 2)), 0, 1)) * (1 + .2 * noise(P, 4, 88, 2))[:, None]
    m.splats.append(M.grime(12, .5, '2c2218', 17, .3)); return m, base(skin=M.skin('77705a', '40382a', '5e4038', seed=36), mud=f, eye=M.eye('d8d0a0', white='d8d2b8'))
@creature('roadcrew', tris=2200, res=256)
def roadcrew():   # road worker: hi-vis vest, hard hat, ear defenders grown into the skull, pry bar
    m = Model(humanoid(sh=3.9, leg_x=1.9)); flesh(m, muscle=1.2, belly=.25); head(m, 1.04, mouth=.32, jaw=1.2, brow=1.2); hand_detail(m, 1.35)
    shirt(m, M.cloth('6d6a5c', seed=91), sleeve=(1.2, 1.1), hem=15, seed=91); v = shirt(m, M.cloth('c25a1c', seed=92, stain=.6), name='vest', sleeve=0, hem=14.6, off_=.52, open_=.7, seed=92, vneck=2.4, fold=.08); v.paint(field(lambda P: np.minimum(np.abs(P[:, 1] - 18) - .5, np.maximum(np.abs(np.abs(P[:, 0]) - 2.35) - .42, 18 - P[:, 1]))), 'refl')
    pants(m, M.denim('3d4650', 93), hem=(.9, .9), seed=93, off_=.34); belt(m, 16.2, w=.42, off_=.5); b = m.layer('pouch', M.leather('4a3320', 5), bone='hips'); b.add(box((-3.1, 14.9, .6), (.6, 1.1, .9), .2)); b.add(box((3.0, 15.0, -.6), (.55, .9, 1.0), .2)); shoes(m, M.leather('6b5230'), sc=1.12, top=3.4)
    o = m.rig['head']; h = m.layer('hat', M.plastic('c9a227', 6, .8), bone='head'); h.add(ell(o + A([0, 3.55, -.3]), (2.55, 2.35, 2.85))); h.add(cone(o + A([0, 3.7, -2.2]), o + A([0, 5.55, .2]), .5, .5), k=.4); h.add(flat(o + A([0, 3.35, -.4]), o + A([0, 3.2, 2.3]), 2.65, 2.1, (0, 1, 0), .08), k=.15); h.cut(box(o + A([0, 1.2, 0]), (5, 1.95, 5), .05), k=.05); h.cut(ell(o + A([0, 3.0, -.3]), (2.25, 2.1, 2.5)), k=.05)
    e = m.layer('muffs', M.plastic('2f3134', 7), bone='head'); [e.add(cyl(o + A([x * 1.9, 1.95, -.25]), o + A([x * 2.75, 1.95, -.25]), .85, .2)) for x in (1, -1)]; rope(e, spline([o + A([2.45, 2.2, -.25]), o + A([2.9, 4.3, -.3]), o + A([0, 6.1, -.3]), o + A([-2.9, 4.3, -.3]), o + A([-2.45, 2.2, -.25])], 18), .16)
    K = m.rig['fing_r']; W = m.rig['hand_r']; f = (K - W) / np.linalg.norm(K - W); g = K + f * .75 + A([.3, 0, 0]); p = m.layer('tool', M.metal('6d3a30', .8, 8), bone='hand_r'); rope(p, spline([g + A([0, .4, -4.5]), g, g + A([0, 0, 5.5]), g + A([0, .1, 7.6]), g + A([0, -1.0, 8.6])], 16), .3); p.add(box(g + A([0, -1.5, 8.7]), (.45, .6, .12), .05), k=.1)
    gorefeed(m, 95, chest=1.5, extra=[(g + A([0, 0, 8]), 1.3)]); m.splats.append(M.grime(6, .6, seed=18)); return m, base(skin=M.skin('998672', '574638', '80423a', seed=41), refl=M.plastic('c9ccb8', 2, .2))
@creature('fallen', tris=2300, res=256)
def fallen():     # dead militia scout: field jacket, plate carrier, bandolier, pack full of supplies
    m = Model(humanoid(sh=3.75)); flesh(m, muscle=1.05, gaunt=.3); head(m, 1.05, mouth=.3, jaw=1.1, brow=1.1, nose=1.1); hand_detail(m)
    def camo(P, N, r): n = noise(P, .55, 7, 2); k = noise(P, .75, 17, 2); return np.where((n > .18)[:, None], C('3b4028'), np.where((k > .2)[:, None], C('6e6444'), C('545a3a'))).astype(np.float32)
    mt = M.cloth('545a3a', pattern=camo, seed=101); shirt(m, mt, sleeve=(1.4, 1.9), hem=14, seed=101, off_=.34, fold=.16, neck=26); pants(m, mt, hem=(1.8, 1.8), seed=102, off_=.36, fold=.18); belt(m, 16.1, w=.4)
    v = shirt(m, M.cloth('4a4433', seed=103, weave=2), name='rig', sleeve=0, hem=17.0, neck=24.6, off_=.8, k=1.6, fold=.04, tear=0, seed=103); v.symcut(cone((4.1, 25.5, 0), (4.4, 20.5, 0), 1.5), k=.2); p = m.layer('pouch', M.cloth('5a5238', seed=104), bone='chest'); [p.add(box((x, 18.4, 2.95), (.62, 1.0, .45), .15)) for x in (-1.5, 0, 1.5)]; [p.add(box((x, 19.35, 3.1), (.68, .22, .5), .1), k=.02) for x in (-1.5, 0, 1.5)]; p.add(box((-1.9, 22.9, 2.45), (.5, .9, .4), .12))
    bp = m.layer('pack', M.cloth('3f4230', seed=105), bone='chest'); bp.add(box((0, 20.8, -3.6), (2.5, 3.2, 1.35), .6)); bp.add(box((0, 19.2, -5.0), (1.7, 1.3, .6), .3), k=.1); roll = m.layer('roll', M.cloth('7a5a34', seed=106), bone='chest'); roll.add(cyl((-2.9, 24.6, -3.5), (2.9, 24.6, -3.5), .95, .3)); aid = m.layer('aid', M.plastic('a8382e'), bone='chest'); aid.add(box((-2.75, 20.6, -3.7), (.55, 1.1, .9), .15)); aid.paint(field(lambda P: np.minimum(np.maximum(np.abs(P[:, 1] - 20.6) - .2, np.abs(P[:, 2] + 3.7) - .6), np.maximum(np.abs(P[:, 1] - 20.6) - .6, np.abs(P[:, 2] + 3.7) - .2))), 'refl')
    ba = m.layer('bando', M.leather('3a2c1e', 3), base=([m['rig'], m['shirt']], .2, 1)); ba.clip(field(lambda P: np.maximum(np.abs(P[:, 0] * .8 + (P[:, 1] - 20.5) * .62) - .42, 15.5 - P[:, 1])), k=.03); o = m.rig['head']; b = m.layer('beanie', M.cloth('33362c', seed=107, weave=2.5), bone='head'); b.add(ell(o + A([0, 3.3, -.4]), (2.3, 2.35, 2.65))); b.clip(field(lambda P: o[1] + 2.95 + .22 * (P[:, 2] - o[2]) - P[:, 1]), k=.12); b.add(torus(o + A([0, 3.15, -.35]), 2.1, .28, (0, 1, -.22), (1, 1.14)), k=.1)
    sc = m.layer('scarf', M.cloth('6a5c42', seed=108)); sc.add(torus(m.rig['neck'] + A([0, .3, .1]), 1.75, .62, (0, 1, .2)), k=.1); sc.disp(lambda P: -.16 * ridge(P, .9, 109, 2)); gloves(m, M.leather('2e2a22'), sides=('_l',)); shoes(m, M.leather('3a2e22'), sc=1.1, top=4.2)
    m['shirt'].cut(ell((1.6, 16.6, 2.4), (1.1, .9, 1.3)), k=.1).paint(ell((1.6, 16.6, 2.4), (1.6, 1.3, 1.6)), 'gore', .2); gorefeed(m, 110, extra=[((1.6, 15.5, 2.4), 1.6)]); m.splats.append(M.grime(8, .6, seed=19)); return m, base(skin=M.skin('8a8a72', '4c4638', '704038', seed=46), refl=M.plastic('d8d4c4'))
@creature('riot', tris=2300, res=256)
def riot():       # shield infected: slate fatigues, steel-blue plates, smoked amber visor, dented slab shield
    m = Model(humanoid(sh=3.95, leg_x=1.95)); flesh(m, muscle=1.1); head(m, 1.02, ears=False, mouth=.3); hand_detail(m, 1.2)
    mt = M.cloth('3c4a50', seed=121); shirt(m, mt, sleeve=(1.95, 1.95), hem=14, seed=121, off_=.36, neck=26); pants(m, mt, hem=(1.6, 1.6), seed=122, off_=.36, fold=.17); pl = M.plastic('3a5068', 9, .9)
    v = shirt(m, pl, name='plate', sleeve=0, hem=16.6, neck=25.2, off_=.95, k=1.8, fold=.02, tear=0, seed=123); v.symcut(cone((4.4, 25.6, 0), (4.6, 20.4, 0), 1.45), k=.25); v.disp(lambda P: .07 * (np.abs(((P[:, 1] - .25 * np.abs(P[:, 0])) % 2.1) - 1.05) < .1)); v.paint(decal('X-7', (0, 23.2), .3), 'sten')
    for sd in ('_l', '_r'):
        x = 1 if sd == '_l' else -1; S, E, W, H, K, F = [m.rig[b + sd] for b in ('arm', 'fore', 'hand', 'leg', 'shin', 'foot')]; p = m.layer('sh' + sd, pl, bone='arm' + sd); p.add(ell(S + A([x * .55, -.1, 0]), (1.85, 1.75, 1.85))); p.cut(field(lambda P, S=S, E=E: ((P - V(*S)) @ V(*(E - S) / np.linalg.norm(E - S))) - 1.0), k=.05)
        p = m.layer('kn' + sd, pl); f = lambda a, b, r, bn: p.add(flat(a, b, r, r * .85, (0, 0, 1), .35), k=.1); p.add(ell(K + A([0, .1, .85]), (1.15, 1.3, .7)), k=.1); f(K + A([0, -1.1, .85]), L(K, F, .85) + A([0, 0, .75]), 1.0, 'shin' + sd); p2 = m.layer('fa' + sd, pl, bone='fore' + sd); p2.add(flat(L(E, W, .12) + A([x * .55, .1, 0]), L(E, W, .85) + A([x * .4, .1, 0]), 1.05, .8, (x * .85, .5, 0), .5))
    belt(m, 15.9, w=.45, over=('skin',), off_=.62); gloves(m, M.leather('1f2022'), off_=.16, cuff=.2); shoes(m, M.leather('1d1b1a'), sc=1.14, top=4.0); o = m.rig['head']
    h = m.layer('helm', M.plastic('2f4256', 10, .9), bone='head'); h.add(ell(o + A([0, 2.75, -.3]), (2.65, 2.95, 3.0))); h.cut(ell(o + A([0, 2.3, -.2]), (2.25, 2.6, 2.55)), k=.05); h.cut(box(o + A([0, .9, 2.6]), (1.95, 2.0, 2.0), .5), k=.15); h.cut(field(lambda P: P[:, 1] - (o[1] - .35)), k=.1); h.add(torus(o + A([0, 2.95, 0]), 2.6, .22, (0, 1, .1), (1, 1.12)), k=.08); h.paint(decal('48', (-.3, o[1] + 4.0), .28, ax=2), 'sten')
    vz = m.layer('visor', 'visor', bone='head'); vz.add(ell(o + A([0, 1.6, .35]), (2.35, 2.3, 2.6))); vz.cut(ell(o + A([0, 1.6, .2]), (2.15, 2.2, 2.45)), k=.03); vz.clip(box(o + A([0, 1.45, 2.4]), (2.2, 1.7, 1.75), .3), k=.05)
    E, W = m.rig['fore_l'], m.rig['hand_l']; c = L(E, W, .55) + A([1.0, .2, .2]); s = m.layer('shield', M.metal('5d6e7c', .55, 11), bone='fore_l'); R = rot(0, 90, 0) @ rot(0, 0, 0); s.add(box(c + A([.6, -.5, 0]), (.28, 8.2, 4.1), .22)); s.disp(lambda P: -.0 * P[:, 0]); s.cut(box(c + A([.6, 4.6, 0]), (1, .5, 2.3), .15), k=.05); s.add(box(c + A([.8, 3.4, 0]), (.16, .18, 3.7), .1), k=.05); s.add(box(c + A([.8, -4.6, 0]), (.16, .18, 3.7), .1), k=.05); [s.cut(ell(c + A([1.2, y, z]), (.45, 1.0, .9)), k=.3) for y, z in ((1.0, 1.5), (-2.4, -1.7), (-6.3, 1.4))]
    s.paint(field(lambda P: np.maximum(np.abs(P[:, 1] - c[1] + 1.0) - .75, c[0] + .5 - P[:, 0])), 'haz'); hz = lambda P, N, cc: np.where(((((P[:, 2] + P[:, 1]) / 1.5) % 1) < .5)[:, None], C('b8541c'), C('26221e')) * (1 + .25 * noise(P, 1.5, 3))[:, None]
    m.bounds = (A([-16, -1, -9.]), A([16, 34, 9.])); m.splats += [M.blood([(c + A([1, 1.5, .5]), 2.2), (c + A([1, -5, -1]), 1.6), ((0, 21, 3), 1.4), (m.rig['fing_r'], 1.6)], 125, amount=.85), M.grime(6, .6, seed=20)]
    vis = lambda P, N, c: mix(mix(np.tile(C('4a3414'), (len(P), 1)), C('c08a34'), np.clip(sstep(.2, .9, N[:, 1] + .3 * N[:, 0]) * .8, 0, 1)), C('d8c090'), sstep(.3, .8, noise(P, (.5, 1.4, .5), 6, 2)) * .35); return m, base(skin=M.skin('7f8a80', seed=51), visor=vis, sten=M.flatc('b8c0c0', .2), haz=hz)
@creature('clown', tris=2300, res=256)
def clown():      # rotting jester: two-point cap with bells, ruffle, striped baggy suit, horn
    r = humanoid(sh=3.55); o = r['head']
    r.bone('cap_l', 'head', o + A([1.6, 4.6, -.4])).bone('cap_r', 'head', o + A([-1.6, 4.6, -.4])); m = Model(r); flesh(m, muscle=.85, gaunt=.45); head(m, 1.08, mouth=.42, mw=1.25, nose=1.0, cheek=1.35, brow=.8); hand_detail(m, 1.25)
    a = M.stripes('8c2a36', 'b8a878', 1.5, 0); b = M.stripes('2e4a78', 'b8a878', 1.5, 0); pat = lambda P, N, q: np.where((P[:, 0] > 0)[:, None], a(P, N, q), b(P, N, q)).astype(np.float32); pat2 = lambda P, N, q: np.where((P[:, 0] < 0)[:, None], a(P, N, q), b(P, N, q)).astype(np.float32)
    shirt(m, M.cloth('8c2a36', pattern=pat, seed=131), sleeve=(1.7, 1.75), hem=13.5, off_=.6, loose=.55, seed=131, fold=.26, tear=0); pants(m, M.cloth('2e4a78', pattern=pat2, seed=132), hem=(3.0, 3.0), waist=17.5, off_=.75, seed=132, fold=.28, k=1.5, tear=.4)
    ru = m.layer('ruff', M.cloth('bdb6a4', seed=133, stain=.6)); c = r['neck'] + A([0, -.25, .1])
    def rf(P): q = P - V(*c); t = np.arctan2(q[:, 0], q[:, 2]); R = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1] - .42 * np.sin(t * 11) * sstep(1.3, 3.2, R) + .1 * R; return np.maximum(np.maximum(np.abs(y) - .2, R - 3.4 - .25 * np.sin(t * 11)), 1.3 - R) * .7
    ru.add(field(rf), k=0); pm = m.layer('pom', M.cloth('b0382e', seed=134)); [pm.add(ell((0, y, 3.2 if y > 18 else 3.1), .62)) for y in (22.6, 20.2, 17.8)]; pm.disp(lambda P: -.12 * np.abs(noise(P, 3, 135)))
    for sd, x, col in (('_l', 1, '8c2a36'), ('_r', -1, '2e4a78')):
        h = m.layer('cap' + sd, M.cloth(col, seed=136 + x)); bn = 'cap' + sd; h.add(ell(o + A([x * .75, 3.6, -.3]), (1.7, 2.3, 2.55)), k=.3); h.clip(field(lambda P, x=x: np.maximum(o[1] + 3.0 - .12 * (P[:, 2] - o[2]) - P[:, 1], -x * P[:, 0] - .02)), k=.05); pts = spline([o + A([x * 1.0, 4.6, -.4]), o + A([x * 2.6, 6.6, -.5]), o + A([x * 4.6, 5.8, -.5]), o + A([x * 5.3, 3.2, -.3])], 9); rope(h, pts, 1.5, .3, k=.5)
        be = m.layer('bell' + sd, M.metal('b8923a', .4), bone=bn); be.add(ell(pts[-1] + A([0, -.45, 0]), .55))
        for pr in list(h.ops): 
            if pr[0] == '+' : pass
        m['skin'].ops.append(('+', cone(o + A([x * 1.5, 4.6, -.4]), pts[-2], .02, .02), 0, bn))
    m['skin'].paint(ell(o + A([0, 1.3, 1.6]), (1.75, 1.9, 1.5)), 'white', .25); m['skin'].paint(ell(o + A([0, .5, 2.2]), (1.25, .62, 1.3)), 'red', .1); [m['skin'].paint(box(o + A([x * .8, 2.4, 2]), (.3, 1.25, 1.2), .1), 'blue', .08) for x in (1, -1)]; n = m.layer('nose', M.plastic('a8261e'), bone='head'); n.add(ell(o + A([0, 1.5, 2.95]), .5))
    K, W = r['fing_r'], r['hand_r']; f = (K - W) / np.linalg.norm(K - W); g = K + f * .7; hn = m.layer('horn', M.metal('a8823a', .5, 3), bone='hand_r'); hn.add(cone(g + A([0, 0, .6]), g + A([0, .1, 3.0]), .28, .35)); hn.add(cyl(g + A([0, .1, 2.6]), g + A([0, .15, 5.0]), .35, .08, 1.5), k=.2); hn.cut(cyl(g + A([0, .1, 3.8]), g + A([0, .15, 5.4]), .1, .05, 1.35), k=.05); bl = m.layer('bulb', M.rubber('6a2020'), bone='hand_r'); bl.add(ell(g + A([0, 0, -.9]), (.75, .75, 1.3)))
    shoes(m, M.leather('9a3028', 4), sc=1.25, top=2.4, toe=1.25); s = m['shoe']; [s.add(ell(r['toe' + sd] + A([0, .35, 1.4]), (1.35, 1.0, 1.6)), k=.5) for sd in ('_l', '_r')]; gloves(m, M.cloth('b8b0a0', stain=.8), off_=.14, cuff=.12)
    gorefeed(m, 138, mouth=1.0); m.splats.append(M.grime(7, .55, seed=21, all_=.25)); return m, base(skin=M.skin('8f8a78', seed=56), white=M.flatc('c4bfae', .25), red=M.flatc('7a1a18', .3), blue=M.flatc('2c3e66', .3))
@creature('jimmy', tris=2500, res=256)
def jimmy():      # Gridiron Brute: maroon #13, massive pads, gunmetal helmet, bone-white cage
    m = Model(humanoid(sh=4.5, shy=25.2, neck=26.0, head=27.0, leg_x=2.1, up=5.6)); flesh(m, muscle=1.45, thick=1.25, w=1.12, d=1.15); head(m, 1.05, ears=False, mouth=.3, jaw=1.2, brow=1.2); hand_detail(m, 1.3)
    jm = M.cloth('6a1c26', seed=141, stain=.5, weave=1.6); s = shirt(m, jm, sleeve=(.85, .85), hem=14.4, off_=.4, seed=141, fold=.14, tear=.4); s.paint(field(lambda P: np.minimum(np.abs(np.abs(P[:, 0]) - 7.2) - .3, np.abs(np.abs(P[:, 0]) - 8.1) - .3)), 'white')
    pd = m.layer('pads', jm); [pd.add(ell((x * 4.3, 25.7, -.1), (3.0, 1.9, 2.8)), k=.6) for x in (1, -1)]; pd.add(ell((0, 24.4, 0), (4.2, 2.3, 3.1)), k=1.2); pd.disp(folds(m, .08, 143)); [q.paint(decal('13', (0, 21.4), .72, back=b), 'white') for q in (s, pd) for b in (False, True)]; [pd.paint(field(lambda P, x=x: np.abs(np.linalg.norm((P - V(x * 4.3, 25.7, -.1)) / V(3, 1.9, 2.8), axis=1) * 0 + np.abs(P[:, 0] * x - 6.1)) - .28), 'white') for x in (1, -1)]
    pants(m, M.cloth('a89c84', seed=142, stain=.7), hem=(7.6, 7.6), off_=.3, seed=142, fold=.08, tear=.1); m['pants'].paint(field(lambda P: np.maximum(np.abs(P[:, 2]) - .4, 2.6 - np.abs(P[:, 0]))), 'mar'); belt(m, 16.1, buckle='metal'); sk = pants(m, M.cloth('6a1c26', seed=144), name='socks', hem=(1.8, 1.8), off_=.12, k=.3, seed=144, waist=8.4); shoes(m, M.leather('1e1c1c'), sc=1.25, top=2.5)
    o = m.rig['head']; h = m.layer('helm', M.plastic('565b60', 12, .9), bone='head'); h.add(ell(o + A([0, 2.7, -.35]), (2.85, 3.0, 3.25))); h.add(ell(o + A([0, 1.0, .1]), (2.7, 1.5, 2.3)), k=.4); h.cut(ell(o + A([0, 2.2, -.2]), (2.35, 2.7, 2.7)), k=.05); h.cut(box(o + A([0, 1.3, 3.0]), (1.75, 1.75, 2.0), .5), k=.2); h.cut(field(lambda P: P[:, 1] - (o[1] - .4)), k=.1); h.paint(field(lambda P: np.maximum(np.abs(P[:, 0]) - .45, 3 - P[:, 1] + o[1])), 'mar')
    cg = m.layer('cage', M.flatc('c9bf9e', .2), bone='head'); arc = lambda y, w, z: spline([o + A([w, y, .9]), o + A([w * .85, y, 2.6]), o + A([0, y - .05, z]), o + A([-w * .85, y, 2.6]), o + A([-w, y, .9])], 12); [rope(cg, arc(y, w, z), .16) for y, w, z in ((1.35, 2.45, 3.75), (.5, 2.4, 3.8), (-.35, 2.0, 3.5))]; [rope(cg, spline([o + A([x, 2.9, 2.75]), o + A([x, 1.3, 3.7]), o + A([x, -.4, 3.4])], 8), .15) for x in (.55, -.55)]
    wraps(m, M.cloth('a8a08c', stain=.7), L(m.rig['fore_l'], m.rig['hand_l'], .55), m.rig['fing_l']); wraps(m, None, L(m.rig['fore_r'], m.rig['hand_r'], .55), m.rig['fing_r'])
    gorefeed(m, 145, chest=1.7, hands=1.5); m.splats.append(M.grime(9, .55, seed=22, all_=.2)); return m, base(skin=M.skin('8c8a74', seed=61), white=M.cloth('b8ae94'), mar=M.cloth('6a1c26'))
@creature('screamer', tris=2100, res=256)
def screamer():   # straitjacketed wailer: buckled canvas, arms bound, jaw unhinged
    m = Model(humanoid(sh=3.3, neck=25.6, head=27.3, ha=1.2)); flesh(m, muscle=.7, thick=.9, gaunt=.85, bare=True, hand=.8); head(m, 1.08, mouth=.95, mw=.92, hollow=1.0, brow=.8, eye=1.25, lids=.1, narrow=.93, ears=True)
    mt = M.cloth('b3a88a', seed=151, stain=.8, stainc='5a4a30', weave=2); s = shirt(m, mt, sleeve=(1.99, 1.99), hem=12.8, off_=.45, loose=.2, seed=151, fold=.2, tear=.5, neck=26.2, flare=.4)
    for sd in ('_l', '_r'): W, K, E = m.rig['hand' + sd], m.rig['fing' + sd], m.rig['fore' + sd]; f = (K - W) / np.linalg.norm(K - W); s.ops.insert(0, ('+', cone(L(E, W, .7), W + f * 3.4, 1.05, 1.0), .4, None)); s.ops = [(op if op[0] != '&' or not isinstance(op[1], tuple) or len(op[1]) < 3 else (op[0], tuple(list(op[1]) + [cyl(L(E, W, .8), W + f * 3.7, 2.2, .1)]), op[2], op[3])) for op in s.ops]
    st = m.layer('straps', M.leather('4a3422', 2), base=([s], .14, 1.0)); st.clip(*[field(lambda P, y=y: np.maximum(np.maximum(np.abs(P[:, 1] - y) - .3, np.abs(P[:, 0]) - 4.0), np.abs(P[:, 2]) - 6)) for y in (22.8, 19.8, 16.8)], *[field(lambda P, x=x: np.maximum(np.abs(np.linalg.norm(P - V(x * 9.0, 16.2, .6), axis=1) - 0) - .0, 9 - 9.0 * 1)) for x in ()], k=.03)
    bk = m.layer('bk', M.metal('8a8478', .7), bone='chest'); [bk.add(box((0, y, _surf(st, (0, y, 6), (0, 0, -1))[2]), (.5, .45, .14), .06)) for y in (22.8, 19.8)]; pants(m, M.cloth('9a917a', seed=152, stain=.9), hem=(3.2, 4.6), tear=.7, seed=152, off_=.3); hair(m, style='messy', thin=.72, seed=153, line=3.3)
    lumps(m, 'skin', m.rig['neck'] + A([0, 1, .9]), (1.2, .9, .8), 8, (.3, .5), 154, name='goiter'); m.splats += [M.blood([(m.rig['head'] + A([0, -.3, 2]), 1.8), ((0, 23.5, 3), 1.8), (m.rig['fing_l'], 1.5), (m.rig['fing_r'], 1.7)], 155), M.grime(8, .55, seed=23)]
    return m, base(skin=M.skin('b0a898', '6a5c54', '8a4a52', seed=66, veins=1.0), hair=M.hairm('4a4038'), eye=M.eye('e8e2c8', blood=1.0, white='d8c8b0', pupil=.16))
@creature('crawler', tris=2000, res=256)
def crawler():    # torn in half, drags spilled bowels
    r = humanoid(sh=3.8, legs=False, up=5.8, fo=5.8, spread=48); r.bone('gut1', 'hips', (0, 14.6, -.2)).bone('gut2', 'gut1', (.1, 11.6, -.5)).bone('gut3', 'gut2', (-.2, 8.6, -.4)); m = Model(r); m.layer('skin', 'skin'); torso(m, gaunt=.8, muscle=1.05); s = m['skin']
    for sd in ('_l', '_r'): arm(m, sd, 1.3, 1.08, .25, claw=.45, hand=1.18)
    head(m, 1.08, mouth=.6, hollow=1.0, brow=1.35, mw=1.1, jut=.15, eye=1.1); hand_detail(m); h = torn(15.3, 1.0, 161, .9); s.ops.append(('&', [field(lambda P: h(P) - P[:, 1])], .15, None)); s.paint(field(lambda P: P[:, 1] - 16.5 - 1.0 * noise(P, .9, 162, 3)), 'gore', .4)
    g = m.layer('guts', 'gut'); rng = np.random.default_rng(16)
    for i in range(6):
        x = rng.uniform(-1.6, 1.6); pts = [A([x, 16.2, rng.uniform(-.8, .8)])]
        for j in range(5): pts.append(pts[-1] + A([rng.uniform(-1.1, 1.1), -rng.uniform(1.0, 2.0), rng.uniform(-.8, .8)]))
        rope(g, spline(pts, 14), rng.uniform(.42, .66), .3, k=.12)
    g.disp(lambda P: -.09 * np.sin(P[:, 1] * 7 + 3 * noise(P, .8, 163))); sp = m.layer('spine', 'bone'); [sp.add(box((0, 15.6 - i * 1.0, -.7 - .08 * i), (.5 - .03 * i, .36, .5 - .03 * i), .16)) for i in range(7)]; [sp.add(cone((0, 15.6 - i, -.9), (0, 15.3 - i, -1.75), .16, .08), k=.05) for i in range(6)]
    for b, y in (('gut1', 14.6), ('gut2', 11.6), ('gut3', 8.6)): s.ops.append(('+', cone((0, y, -.3), (0, y - 2.6, -.4), .02), 0, b))
    shirt(m, M.cloth('5a5a4c', seed=164, stain=.9), sleeve=(.7, .4), hem=17.2, tear=1.3, seed=164, off_=.2); hair(m, style='messy', thin=.65, seed=165); gorefeed(m, 166, hands=2.2, chest=1.8); m.splats.append(M.grime(20, .35, seed=24))
    gu = lambda P, N, c: mix(mix(np.tile(C('8a4a42'), (len(P), 1)), C('5a1c1c'), sstep(-.3, .5, noise(P, 1.1, 167, 3))), C('b88a6a'), sstep(.3, .6, noise(P, 1.6, 168, 2)) * .5); return m, base(skin=M.skin('86866c', '4a4236', '743c40', seed=71, veins=.8), gut=gu, hair=M.hairm('2a2420'))
