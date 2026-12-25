"""Special infected and bosses. Original designs."""
import numpy as np
from sdf import *
from body import *
import mats as M
from mats import C, mix
from creatures import creature, base, gorefeed
from body import _surf
from rig import Rig

def glowmap(m, *items):
    """items: (prim, colour hex, strength, soft)"""
    def g(P, N):
        r = np.zeros((len(P), 3), np.float32)
        for pr, col, st, soft in items: r = np.maximum(r, C(col) * (st * sstep(soft, -soft, pr[0](P)))[:, None])
        return r
    m.glow = g
def eyes_glow(m, col='d8c060', st=.75, f=.62): return [(ell(e + A([0, 0, m.eye_r * .7]), m.eye_r * f), col, st, .08) for e in m.eyes]
def tear_wounds(m, n, region, r, seed, layer='skin', mat='gore'):
    """open splits in the hide"""
    rng = np.random.default_rng(seed); d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); P, g = on_surface([m[layer]], A(region[0]) + d * A(region[1]))
    for p, nn in zip(P, g): u = np.cross(nn, rng.normal(size=3)); u /= np.linalg.norm(u) + 1e-6; k = rng.uniform(*r); F = frame(u, nn); m[layer].cut(ell(p, (k * .2, k, k * .24), F), k=.15 * k + .05); m[layer].paint(ell(p, (k * .3, k * 1.12, k * .45), F), mat, .12)

# ----------------------------------------------------------------- bloaters
def bloat_skin(b, d, l, seed, stretch=((0, 18, 3), 5)):
    s = M.skin(b, d, l, seed=seed, veins=.8, blotch=.7); c, r = V(*stretch[0]), stretch[1]
    def f(P, N, ctx):
        col = s(P, N, ctx); w = sstep(r * 1.25, r * .7, np.linalg.norm(P - c, axis=1)); ang = np.arctan2(P[:, 0] - c[0], P[:, 1] - c[1] + 6); q = 1 - np.abs(noise(np.stack([ang * 9, np.linalg.norm(P - c, axis=1) * .22, P[:, 0] * 0], 1), 1.3, seed + 3, 2)) * 7
        col = mix(col, C('a06a62'), np.clip(q, 0, 1) * w * .6); return mix(col, col * 1.16 + .03, w * .5 * sstep(.2, .9, N[:, 2]))
    return f
@creature('boomer', tris=2300, res=256)
def boomer():
    r = humanoid(hip=13.4, sh=4.3, shy=22.6, neck=23.4, head=24.4, leg_x=2.6, up=5.0, fo=4.4, spread=48, chest_z=.2, head_z=1.1); r.bone('belly', 'spine', (0, 17.2, 1.6)).bone('sac', 'neck', (0, 23.2, 2.6)); m = Model(r)
    flesh(m, muscle=1.15, thick=1.42, belly=1.6, w=1.45, d=1.5, hipw=1.15, hand=1.05, bare=True, butt=1.35); s = m['skin']
    s.add(ell((0, 17.0, 1.9), (5.6, 5.4, 5.0)), k=1.6, bone='belly'); s.add(ell((0, 13.6, 2.6), (4.6, 3.0, 4.0)), k=1.6, bone='belly'); s.sym(ell((2.2, 21.2, 2.4), (2.2, 1.7, 1.7)), k=.8, bone='chest'); s.add(ell((1.4, 22.5, -2.6), (3.4, 3.2, 2.8)), k=1.0, bone='chest'); s.sym(ell((4.6, 16.2, .2), (1.9, 2.6, 2.6)), k=1.4, bone='belly')
    head(m, 1.02, mouth=.62, mw=1.15, cheek=1.5, hollow=0, jaw=1.45, brow=1.2, eye=.72, ears=True, nose=.8, narrow=1.12); hand_detail(m); s.add(ell((0, 23.6, 2.7), (2.5, 1.7, 1.7)), k=.6, bone='sac'); s.add(ell((0, 22.9, 1.2), (3.2, 1.5, 2.2)), k=1.0, bone='sac')
    lumps(m, 'boil', (1.2, 22.5, -3), (4, 3.6, 3), 26, (.35, .85), 201, k=.3, name='boils'); lumps(m, 'boil', (0, 17, 3), (6, 5, 5), 16, (.22, .5), 202, k=.25, name='boils'); s.cut(ell((0, 15.4, 7.0), (.45, .5, .6)), k=.35)
    pants(m, M.cloth('4a4e58', seed=203, stain=.8), hem=(4.2, 2.6), waist=12.8, tear=.8, seed=203, off_=.3, fold=.18); sh = shirt(m, M.cloth('8e8868', seed=204, stain=1, stainc='5f6428'), sleeve=(.75, .5), hem=19.2, tear=1.7, seed=204, off_=.24, k=1.4, neck=23.4); belt(m, 11.6, off_=.5, buckle=None)
    hair(m, 'hair', 'bald_top', thin=.55, seed=205); m.splats += [M.blood([(r['head'] + A([0, .2, 2.2]), 1.6), ((0, 21, 4.6), 2.6), ((.5, 17, 6.6), 2.6)], 206, col='4c5312', col2='7d8422', drip=2.2), M.blood([(r['fing_l'], 1.2), (r['fing_r'], 1.4)], 207), M.grime(5, .6, seed=208)]
    return m, base(skin=bloat_skin('93966e', '55543a', '7a4a44', 210, ((0, 17, 2), 6)), boil=M.flatc('a8a452', .3), hair=M.hairm('3a3020'), eye=M.eye('d8d4a8', blood=.9))
@creature('boomette', tris=2300, res=256)
def boomette():
    r = humanoid(hip=13.6, sh=3.1, shy=24.0, neck=24.8, head=26.2, leg_x=2.5, up=5.2, fo=4.8, spread=42, head_z=.7); r.bone('belly', 'spine', (0, 16.6, 1.4)).bone('sac', 'neck', (0, 24.6, 1.9)); m = Model(r)
    flesh(m, muscle=.8, thick=1.18, belly=1.2, w=1.12, d=1.2, bust=1.3, hipw=1.5, hand=.95, bare=True, butt=1.6); s = m['skin']
    s.add(ell((0, 15.8, 1.7), (4.9, 4.9, 4.3)), k=1.6, bone='belly'); s.add(ell((-.3, 12.2, 2.7), (4.3, 3.2, 3.6)), k=1.4, bone='belly'); s.sym(ell((4.0, 12.8, -.2), (2.2, 3.0, 2.8)), k=1.2, bone='hips'); [s.sym(ell((2.9, y, .1), (1.9, 2.6, 2.1)), k=1.0, bone='leg') for y in (10.6,)]; s.sym(ell((1.7, 20.3, 2.7), (1.75, 1.9, 1.75)), k=.6, bone='chest')
    head(m, 1.0, mouth=.7, mw=1.0, cheek=1.3, hollow=0, jaw=1.2, brow=.6, eye=.8, nose=.75, narrow=1.02); hand_detail(m); s.add(ell((.9, 24.5, 1.8), (1.4, 1.5, 1.3)), k=.5, bone='sac'); s.add(ell((-.9, 24.0, 1.9), (1.6, 1.4, 1.4)), k=.5, bone='sac')
    lumps(m, 'boil', (0, 24.4, 1.6), (2.4, 1.6, 1.8), 10, (.3, .6), 211, k=.25, name='boils'); lumps(m, 'boil', (0, 14, 3), (5, 5, 5), 18, (.22, .5), 212, k=.25, name='boils')
    sm = shirt(m, M.cloth('9d8f8a', pattern=lambda P, N, q: np.where((cells(P, 1.15, 6)[:, 0] < .22)[:, None], C('7a5a62'), C('a39a8e')).astype(np.float32), seed=213, stain=1, stainc='5e5f2a'), sleeve=(.42, .3), hem=16.6, tear=2.4, seed=213, off_=.26, k=1.6, vneck=1.6, flare=.2); sk = pants(m, M.cloth('5a4850', seed=214, stain=.8), hem=(8.4, 9.4), waist=13.4, tear=1.1, seed=214, off_=.3, fold=.2)
    q = hair(m, 'hair', 'long', seed=215, thin=.18, line=3.4); long_locks(m, q, 20, 8.5, 216, front=False); shoes(m, M.leather('7a5a5a'), sides=('_r',), top=1.5)
    m.splats += [M.blood([(r['head'] + A([0, .1, 2.0]), 1.5), ((0, 20.6, 4.3), 2.4), ((-.6, 15, 6), 2.6)], 217, col='4c5312', col2='7d8422', drip=2.4), M.blood([(r['fing_l'], 1.2), (r['fing_r'], 1.2)], 218), M.grime(5, .55, seed=219)]
    return m, base(skin=bloat_skin('a09484', '5e5044', '8a5058', 220, ((0, 14.5, 2), 6)), boil=M.flatc('a89c58', .3), hair=M.hairm('4a3a2c'), eye=M.eye('d8d4b8', blood=.9))

# ----------------------------------------------------------------- hunter / jockey / smoker / spitter
@creature('hunter', tris=2300, res=256)
def hunter():    # ash-blue corpse, stitched autopsy cut, tarp mantle, bandaged forearms, bone claws
    m = Model(humanoid(sh=3.6, spread=38, up=5.7, fo=5.6)); flesh(m, muscle=1.2, gaunt=.65, claw=.75, curl=.6, hand=1.12, bare=True); s = m['skin']
    head(m, 1.02, mouth=.5, mw=1.2, jaw=1.05, brow=1.35, hollow=1, nose=.35, cheek=1.1, eye=1.05, narrow=.97, jut=.12); hand_detail(m, 1.5)
    # Y-incision with stitches
    cut_ = [cone((2.3, 24.4, 1.9), (0, 21.6, 2.5), .14), cone((-2.3, 24.4, 1.9), (0, 21.6, 2.5), .14), cone((0, 21.6, 2.5), (0, 16.2, 2.2), .15)]; [s.cut(c, k=.12) for c in cut_]; [s.paint(cone(a, b, .5), 'gore', .22) for a, b in (((2.3, 24.4, 1.9), (0, 21.6, 2.5)), ((-2.3, 24.4, 1.9), (0, 21.6, 2.5)), ((0, 21.6, 2.4), (0, 16.2, 2.0)))]
    st = m.layer('stitch', M.leather('1c1a18')); 
    for a, b, n in (((2.3, 24.4), (0, 21.6), 4), ((-2.3, 24.4), (0, 21.6), 4), ((0, 21.6), (0, 16.4), 6)):
        for i in range(n):
            p = L(a, b, (i + .5) / n); d = A(b) - A(a); d = d / np.linalg.norm(d); o = A([-d[1], d[0]]) * .52; e = [_surf(s, (*(p + o * t), 6), (0, 0, -1)) + A([0, 0, .06]) for t in (-1, 0, 1)]; rope(st, e, .085)
    tp = M.cloth('5a5a3a', seed=221, stain=.7, weave=1.8); c = m.rig['neck']
    mt = shirt(m, tp, name='mantle', off_=.42, sleeve=(.62, .4), hem=19.6, tear=1.9, seed=222, k=1.3, fold=.05, neck=26.2, flare=.35); mt.add(torus(c + A([0, .1, .1]), 2.0, .75, (0, 1, .25), (1.05, 1)), k=.7); mt.cut(cone((0, 27, .3), (0, 24.5, .2), 1.5), k=.2); mt.cut(cone((-.3, 25.4, 4), (-.1, 20.5, 5), .7, 2.2), k=.2); mt.disp(folds(m, .2, 223))
    r = m.rig; r.bone('tail', 'chest', (0, 21.5, -2.4)); tl = m.layer('tail', tp); tl.add(flat((0, 23, -2.3), (.2, 13.2, -3.0), 2.6, 1.7, (0, 0, 1), .11), k=0); tl.disp(lambda P: -.25 * np.sin(P[:, 0] * 2.1 + noise(P, .5, 225))); hh = torn(13.8, 1.8, 224, 1.0); tl.clip(field(lambda P: hh(P) - P[:, 1]), k=.05); s.ops.append(('+', cone((0, 21, -2.8), (.2, 13.6, -3.0), .02), 0, 'tail'))
    bd = M.cloth('a89f86', seed=226, stain=.9); wraps(m, bd, L(r['fore_l'], r['hand_l'], .12), L(r['hand_l'], r['fing_l'], .6), 2.2, off_=.1); wraps(m, None, L(r['fore_r'], r['hand_r'], .3), L(r['hand_r'], r['fing_r'], .6), 2.2)
    pants(m, M.cloth('34342f', seed=227, stain=.6), hem=(4.6, 6.6), tear=1.2, seed=227, off_=.26, fold=.16); wraps(m, None, L(r['shin_l'], r['foot_l'], .5), r['foot_l'] + A([0, -.3, 0]), 2.0); q = hair(m, style='messy', thin=.5, seed=228, line=3.4)
    s.paint(field(lambda P: np.min([np.linalg.norm((P - V(*r['fing' + sd])), axis=1) for sd in ('_l', '_r')], 0) - 99), 'skin'); nails(m); gorefeed(m, 229, hands=2.1, chest=1.3); m.splats.append(M.grime(6, .55, seed=230)); glowmap(m, *eyes_glow(m, 'c8d8e8', .55, .5))
    return m, base(skin=M.skin('76808c', '3c4454', '5a3a50', '34405a', seed=231, veins=.9), hair=M.hairm('17171c'), eye=M.eye('c8d8e0', blood=.4, white='6a7078'))
def nails(m, mat='nail', sides=('_l', '_r'), reach=2.2, k=1.0):
    """darken the finger ends of the skin layer"""
    r = m.rig
    for sd in sides:
        W, K = r['hand' + sd], r['fing' + sd]; f = V(*((K - W) / np.linalg.norm(K - W))); m['skin'].paint(field(lambda P, K=V(*K), f=f: np.maximum(reach - (P - K) @ f, np.linalg.norm(P - K, axis=1) - 7)), mat, .5 * k)
@creature('jockey', tris=2100, res=256)
def jockey():    # small jaundiced gremlin: tumour hump, frog mouth, mismatched eyes, teal smock rags
    r = humanoid(hip=7.0, sh=2.9, shy=12.6, neck=13.2, head=13.6, leg_x=1.7, up=4.0, fo=4.2, ha=1.6, spread=44, chest_z=.5, head_z=1.7, knee=.5, ankle=1.2, foot=1.9); m = Model(r); m.layer('skin', 'skin'); s = m['skin']
    s.add(ell((0, 11.0, .4), (2.9, 2.5, 2.1)), k=.6, bone='chest'); s.add(ell((0, 8.8, .3), (2.2, 2.0, 1.8)), k=.7, bone='spine'); s.add(ell((0, 7.1, 0), (2.3, 1.5, 1.6)), k=.7, bone='hips'); s.add(ell((-.7, 13.0, -1.6), (2.7, 2.4, 2.2)), k=.8, bone='chest'); s.sym(ell((1.0, 6.6, -.8), (1.2, 1.2, 1.1)), k=.5, bone='hips'); s.add(cone((0, 12.6, .6), r['head'] + A([0, .8, -.2]), 1.35, 1.2), k=.6, bone='neck')
    for sd in ('_l', '_r'): arm(m, sd, 1.15, .86, .35, claw=.5, curl=.55, hand=1.12); leg(m, sd, 1.1, .82, .3, True)
    head(m, 1.12, mouth=.7, mw=1.65, jaw=1.7, brow=1.1, eye=1.2, nose=.55, cheek=1.3, hollow=.2, narrow=1.06, jut=.1, cran=1.02, teeth=True); hand_detail(m, 1.3); o = r['head']; s.add(ell(o + A([1.1, 3.8, -.6]), (1.4, 1.2, 1.5)), k=.6, bone='head')
    lumps(m, 'boil', (-.7, 13.3, -1.8), (3, 2.8, 2.5), 22, (.35, .8), 241, k=.3, name='boils'); lumps(m, 'boil', o + A([.6, 3.6, -.8]), (1.9, 1.6, 2), 7, (.3, .5), 242, k=.25, name='boils')
    mt = M.cloth('3d6660', seed=243, stain=.9); shirt(m, mt, sleeve=(.4, 0), hem=7.4, tear=1.3, seed=243, off_=.26, neck=12.3, k=1.0, open_=.9, fold=.14); pants(m, M.cloth('6a6250', seed=244, stain=.9), hem=(3.6, 2.6), waist=7.6, tear=.7, seed=244, off_=.24); q = m.layer('belt', M.cloth('9a8858', seed=245, weave=3), base=([s], .55, 1)); q.clip(field(lambda P: np.maximum(np.abs(P[:, 1] - 7.5 - .1 * np.sin(P[:, 0] * 2)) - .26, np.abs(P[:, 0]) - 3.4)), k=.05)
    hair(m, 'hair', 'bald_top', thin=.75, seed=246, s=1.12); nails(m, reach=2.0); wraps(m, M.cloth('9d9478', stain=.8), L(r['shin_l'], r['foot_l'], .0), L(r['shin_l'], r['foot_l'], .4), 1.7); gorefeed(m, 247, hands=1.8, chest=.9, mouth=1.5); m.splats.append(M.grime(4, .5, seed=248)); glowmap(m, (ell(m.eyes[1] + A([0, 0, .35]), .3), 'ff4028', .9, .1), (ell(m.eyes[0] + A([0, 0, .35]), .3), 'd8d0a0', .35, .1))
    e1 = M.eye('c8c8b8', blood=.3, white='b8b4a0'); e2 = M.eye('c03020', pupil=.18, blood=1); ey = lambda P, N, c: np.where((P[:, 0] > 0)[:, None], e1(P, N, c), e2(P, N, c)); return m, base(skin=M.skin('a8955a', '5c4a2a', '8a5038', '5a5a3a', seed=249, blotch=.85), boil=M.flatc('b8984e', .3), eye=ey, hair=M.hairm('6a5a40'))
@creature('smoker', tris=2500, res=256)
def smoker():    # gaunt, over-long limbs, throat sac, split jaw, smouldering spore tumours, raincoat rags
    r = humanoid(hip=17.6, sh=3.5, shy=26.4, neck=27.2, head=28.8, leg_x=1.7, up=6.4, fo=6.4, ha=2.2, spread=32, knee=.5, head_z=.5); r.bone('sac', 'neck', (.6, 27.0, 1.6)); m = Model(r); flesh(m, muscle=.8, gaunt=.9, thick=.88, claw=.7, curl=.45, hand=1.18, bare=False); s = m['skin']
    head(m, 1.06, mouth=.85, mw=.9, jaw=.85, brow=1.2, hollow=1, nose=1.1, cheek=1.1, narrow=.92, eye=.95, eyes=('_l',)); hand_detail(m, 1.45); o = r['head']; s.add(ell((.7, 27.0, 1.9), (1.7, 1.9, 1.7)), k=.7, bone='sac'); s.add(ell((1.9, 28.4, .9), (1.2, 1.4, 1.3)), k=.5, bone='neck'); s.add(ell(o + A([-.9, 2.2, 1.5]), (1.0, 1.1, .8)), k=.5, bone='head')
    lumps(m, 'boil', o + A([-1.2, 2.3, 1.2]), (1.2, 1.5, 1.2), 9, (.3, .55), 251, k=.2, name='boils'); lumps(m, 'boil', (1.2, 27.2, 1.6), (2, 1.8, 1.6), 10, (.3, .6), 252, k=.25, name='boils'); tum = lumps(m, 'spore', (0, 24.5, -2.0), (3.2, 3.6, 1.6), 13, (.7, 1.35), 253, k=.45, name='spores', sink=.2, flat_=1.05); vents = [(A(op[1][1]) + A([0, .35, -.5]), op[1][2]) for op in tum.ops if op[1][1] is not None]
    [tum.cut(ell(c + A([0, rr * .55, -rr * .2]), rr * .45), k=.15) for c, rr in vents]
    ct = M.cloth('33353a', seed=254, stain=.5, weave=.5); j = shirt(m, ct, name='coat', off_=.45, sleeve=(1.5, .95), hem=9.8, tear=2.6, open_=2.2, seed=254, fold=.18, flare=.9, vneck=2.5, k=1.5); j.cut(ell((0, 24.4, -3.4), (2.9, 3.6, 2.6)), k=.3); j.add(torus(r['neck'] + A([0, .0, -.1]), 2.3, .5, (0, 1, .3)), k=.4); j.cut(cone((0, 27.8, 0), (0, 25.6, .1), 1.6), k=.1); j.cut(cone((0, 28, 3), (0, 24.8, 3.6), 1.7), k=.2)
    shirt(m, M.cloth('6e6656', seed=255, stain=.9), sleeve=0, hem=17, tear=1.2, seed=255, off_=.18, vneck=3.5, fold=.1); pants(m, M.cloth('4a4438', seed=256, stain=.6), hem=(1.2, 2.6), seed=256, off_=.32, fold=.2, tear=.5); belt(m, 17.8); shoes(m, M.leather('2a231d'), top=2.2, sc=.98); q = hair(m, style='messy', thin=.55, seed=257, line=3.2, length=1.5); nails(m, reach=2.0)
    gorefeed(m, 258, chest=1.2); m.splats.append(M.grime(7, .5, seed=259)); glowmap(m, *eyes_glow(m, 'e0c850', .6), *[(ell(c + A([0, rr * .4, -rr * .1]), rr * .42), 'ff7020', .8, .22) for c, rr in vents])
    return m, base(skin=M.skin('8c8a80', '4a4640', '6a4a56', seed=261, veins=1), boil=M.skin('9a7a70', '5a3a3a', '8a3a3a', seed=262), spore=lambda P, N, c: mix(M.skin('5a5250', '2c2828', '6a3a3a', seed=263)(P, N, c), C('d05a20'), np.clip(-c['curv'], 0, 1) * .8), hair=M.hairm('55504a', gray=.4))
@creature('spitter', tris=2400, res=256)
def spitter():   # bald, long forward-thrust neck with a glowing acid sac, split tusked jaw, spine nubs
    r = humanoid(hip=16.8, sh=3.1, shy=24.2, neck=25.0, head=28.0, leg_x=1.65, up=6.0, fo=6.2, ha=2.1, spread=34); 
    for n, p in (('head', (0, 27.9, 2.6)), ('jaw', (0, 28.7, 3.4)), ('neck', (0, 24.8, .1))): r.pos[n] = A(p, float)
    r.bone('sac', 'neck', (0, 25.8, 2.0)).bone('mand_l', 'jaw', (.5, 28.0, 4.2)).bone('mand_r', 'jaw', (-.5, 28.0, 4.2)); m = Model(r); flesh(m, muscle=.75, gaunt=1, thick=.84, w=.9, claw=.8, curl=.5, hand=1.15, bare=True, bust=.25); s = m['skin']; o = r['head']
    head(m, 1.04, mouth=.8, mw=1.0, jaw=.75, brow=.7, hollow=1, nose=.35, cheek=1.0, narrow=.92, eye=1.1, ears=False, jut=0); hand_detail(m, 1.45)
    s.add(cone((0, 24.8, 0), (0, 27.4, 1.6), 1.25, 1.05), k=.5, bone='neck'); sc = m.layer('sac', 'sac'); sc.add(ell((0, 25.4, 2.3), (1.75, 1.95, 1.6)), k=.3); sc.add(ell((.9, 24.2, 2.1), (1.1, 1.1, 1.0)), k=.5); s.ops.append(('+', ell((0, 25.4, 2.0), (1.5, 1.7, 1.3)), .5, 'sac'))
    for sd, x in (('_l', 1), ('_r', -1)): md = m.layer('mand' + sd, 'skin', bone='mand' + sd); pts = spline([o + A([x * 1.1, .2, 1.4]), o + A([x * 1.35, -.6, 2.2]), o + A([x * .9, -1.2, 3.0])], 8); rope(md, pts, .5, .3, k=.2); tk = m.layer('tusk' + sd, 'bone', bone='mand' + sd); rope(tk, spline([pts[-1], pts[-1] + A([x * .1, .1, .6]), pts[-1] + A([-x * .1, .8, .8])], 6), .2, .05)
    nb = m.layer('nubs', 'bone'); 
    for i in range(9): y = 17.2 + i * .95; q = _surf(s, (0, y, -6), (0, 0, 1)); nb.add(cone(q + A([0, 0, .1]), q + A([0, .35, -.55 - .25 * np.sin(i / 8 * 3.14)]), .3, .08), k=.05)
    pants(m, M.cloth('4a4234', seed=271, stain=.9), hem=(11.0, 12.6), tear=2.6, waist=17.4, seed=271, off_=.32, fold=.2); sh = shirt(m, M.cloth('6e6a5a', seed=272, stain=1, stainc='5a6420'), sleeve=(.35, 0), hem=18.4, tear=2.2, seed=272, off_=.22, open_=1.0); sh.cut(cone((-3.4, 25.4, 0), (-2.0, 20.5, 2), 1.7), k=.2)
    nails(m, reach=2.0); lumps(m, 'boil', (0, 21, 1), (3, 4, 2.5), 12, (.25, .5), 273, k=.2, name='boils'); m.splats += [M.blood([(o + A([0, -.3, 2.2]), 1.7), ((0, 22.5, 2.2), 2.2), (r['fing_l'], 1.3), (r['fing_r'], 1.3)], 274, col='4c6a10', col2='8ab81e', drip=2.6), M.grime(6, .5, seed=275)]
    vein = field(lambda P: np.maximum(np.abs(noise(P + .4 * noise(P, .8, 276, 2)[:, None], .62, 277, 2)) * 5 - .16, np.linalg.norm(P - V(0, 24, 1.5), axis=1) - 6.5)); glowmap(m, *eyes_glow(m, 'c8e060', .7), (ell((.2, 25.2, 2.7), (1.9, 2.1, 1.7)), '6a9a14', .34, .3), (ell((.2, 25.0, 3.6), (1.0, 1.25, .9)), 'a8e020', .7, .8), (vein, '5a9010', .55, .1), (ell(o + A([0, .5, 2.2]), (.7, .5, .7)), '80b820', .5, .2))
    return m, base(skin=M.skin('8a9072', '4a4c38', '6a4a48', '5a7a28', seed=278, veins=1), sac=lambda P, N, c: mix(np.tile(C('86a832'), (len(P), 1)), C('3e5a14'), np.clip(1 - np.abs(noise(P, 1.1, 279, 2)) * 7, 0, 1) * .8), boil=M.flatc('98a83c', .3), eye=M.eye('c8dc70', blood=.5))

# ----------------------------------------------------------------- charger / tank / witch / meat wall
@creature('charger', tris=2600, res=304)
def charger():   # hunched brute, right arm a calcified club, left arm withered
    r = humanoid(hip=15.2, sh=5.0, shy=26.2, neck=26.6, head=27.0, leg_x=2.7, up=6.0, fo=5.4, spread=38, chest_z=.9, head_z=2.6, foot=2.3)
    r.pos['arm_r'] = A([-5.6, 26.0, .8]); r.pos['fore_r'] = A([-10.2, 20.6, 1.2]); r.pos['hand_r'] = A([-13.4, 14.2, 2.0]); r.pos['fing_r'] = A([-14.2, 11.4, 2.3]); r.pos['thumb_r'] = A([-13.2, 13.0, 3.4]); r.pos['arm_l'] = A([4.4, 26.0, .8]); r.pos['fore_l'] = A([6.8, 22.4, .7]); r.pos['hand_l'] = A([8.5, 19.0, 1.3]); r.pos['fing_l'] = A([9.0, 17.6, 1.5]); r.pos['thumb_l'] = A([8.5, 18.6, 1.9])
    m = Model(r); m.layer('skin', 'skin'); torso(m, w=1.35, d=1.5, muscle=1.5, belly=.5, hipw=1.0); s = m['skin']; [leg(m, sd, 1.45, 1.42, 0, True) for sd in ('_l', '_r')]; arm(m, '_l', .7, .72, .7, hand=.78, claw=.2)
    s.add(ell((-1.6, 26.0, -1.4), (4.8, 3.3, 3.4)), k=1.4, bone='chest'); s.add(ell((-5.6, 26.0, .6), (3.2, 3.2, 3.1)), k=1.2, bone='arm_r'); s.add(cone(r['arm_r'], r['fore_r'], 2.7, 2.3), k=1.0, bone='arm_r'); s.add(cone(r['fore_r'], r['hand_r'], 2.4, 2.9), k=1.0, bone='fore_r'); s.add(ell(L(r['fore_r'], r['hand_r'], .4) + A([-.6, 0, .3]), (2.8, 3.4, 3.0)), k=.8, bone='fore_r'); s.add(ell(r['hand_r'] + A([-.4, -1.0, .1]), (3.1, 3.2, 3.3)), k=1.0, bone='hand_r')
    for i in range(3): z = 1.0 + i * 1.3 - .3; s.add(cone(r['fing_r'] + A([-.2, .2, z - 1.8]), r['fing_r'] + A([.6, -1.5, z - 1.7]), 1.0, .85), k=.35, bone='fing_r')
    s.add(cone(r['thumb_r'], r['thumb_r'] + A([1.4, -1.6, 1.2]), .9, .7), k=.4, bone='thumb_r'); pl = m.layer('plates', 'bone'); rng = np.random.default_rng(28)
    for a, b, n, rad, bn in ((r['arm_r'], r['fore_r'], 5, 3.1, 'arm_r'), (r['fore_r'], r['hand_r'], 9, 3.3, 'fore_r'), (r['hand_r'], r['fing_r'] + A([0, -.5, 0]), 7, 3.6, 'hand_r')):
        P0 = np.array([L(a, b, (i + .5) / n) + rng.normal(size=3) * .3 + A([-2.6 * np.cos(t), .8, 2.6 * np.sin(t)]) for i, t in zip(range(n), rng.uniform(-1.2, 1.4, n))]); P, g = on_surface([s], P0)
        for p, nn in zip(P, g): k = rng.uniform(1.0, 1.75); pl.add(ell(p + nn * .12, (k, .42, k * 1.25), frame(nn) @ rot(0, rng.uniform(0, 90), 0)), k=.12)
    pl.disp(lambda P: .13 * sstep(.1, 0, np.diff(cells(P, .8, 282), axis=1)[:, 0]) - .1 * noise(P, 1.2, 283)); tear_wounds(m, 13, (L(r['arm_r'], r['hand_r'], .45), (4, 5.5, 3.6)), (1.0, 2.1), 284); tear_wounds(m, 6, ((-1, 24, 1), (4, 3, 3)), (.9, 1.6), 285)
    head(m, .98, mouth=.55, mw=1.05, jaw=1.5, brow=1.7, cheek=1.2, hollow=0, eye=.8, nose=.7, jut=.35, narrow=1.05); s.add(cone((0, 25.8, 1.4), r['head'] + A([0, 1.0, -.6]), 2.1, 1.7), k=.8, bone='neck'); hand_detail(m, 1.2)
    pants(m, M.denim('4a4a42', 286, .4), hem=(3.2, 2.2), waist=16.4, tear=.9, seed=286, off_=.34, fold=.2); st = m.layer('strap', M.cloth('8a7448', seed=287, weave=3), base=([s], .3, 1.2)); st.clip(field(lambda P: np.maximum(np.abs(P[:, 0] - 2.6 - .12 * (P[:, 1] - 20)) - .42, np.abs(P[:, 1] - 21.4) - 5.6)), k=.04); belt(m, 16.0, 'leather', .45, off_=.55); hair(m, 'hair', 'bald_top', thin=.45, seed=288); shoes(m, M.leather('4a3a28'), sides=('_l',), sc=1.35, top=2.6)
    m.bounds = (A([-20, -1, -8.]), A([12, 35, 9.])); gorefeed(m, 289, chest=1.8, hands=1.0, extra=[(r['fing_r'] + A([0, -1, 0]), 2.6)]); m.splats.append(M.grime(6, .55, seed=290)); glowmap(m, *eyes_glow(m, 'e8b040', .7)); return m, base(skin=M.skin('94806c', '54443a', '84403a', seed=291, veins=.8), bone=lambda P, N, c: mix(M.flatc('b8a684', .3)(P, N, c), C('5a3a28'), np.clip(-c['curv'], 0, 1) * .8), hair=M.hairm('4a3626'))
@creature('tank', tris=3400, res=400)
def tank():      # hunched colossus: arms like trunks, calcified right shoulder, raw fissures, surgical scar
    r = humanoid(hip=19.0, sh=8.2, shy=36.0, neck=36.2, head=36.6, leg_x=3.7, up=9.2, fo=9.0, ha=3.2, spread=33, chest_z=2.4, head_z=4.4, foot=3.2, ankle=2.0, knee=.5); r.pos['neck'] = A([0, 36.0, 4.2]); r.pos['head'] = A([0, 36.6, 7.6]); r.pos['jaw'] = A([0, 37.9, 8.2]); m = Model(r); m.layer('skin', 'skin'); s = m['skin']
    s.add(ell((0, 30.5, 2.0), (7.6, 6.6, 5.2)), k=1.5, bone='chest'); s.add(ell((0, 35.2, .8), (8.4, 4.4, 4.6)), k=2.0, bone='chest'); s.sym(ell((3.6, 31.6, 5.6), (4.0, 3.2, 2.6)), k=1.0, bone='chest'); s.sym(ell((6.0, 30.0, 0), (2.8, 5.6, 3.4)), k=1.4, bone='chest'); s.sym(cone((1.6, 38.6, 2.0), (7.6, 37.8, 1.2), 2.7, 2.2), k=1.6, bone='chest')
    s.add(ell((0, 24.0, .9), (5.4, 5.2, 4.2)), k=1.6, bone='spine'); [s.sym(ell((1.35, y, 4.6 + .12 * (y - 22)), (1.35, 1.1, .9)), k=.45, bone='spine') for y in (21.4, 23.7, 26.0)]; s.add(ell((0, 19.2, 0), (5.2, 3.4, 3.9)), k=1.6, bone='hips'); s.sym(ell((2.4, 17.8, -2.2), (2.6, 2.7, 2.4)), k=1.0, bone='hips'); s.cut(cone((0, 21, -4.6), (0, 36, -4.8), .8), k=1.4)
    for sd, x, t in (('_l', 1, 1.0), ('_r', -1, 1.16)):
        S, E, W, K = [r[b + sd] for b in ('arm', 'fore', 'hand', 'fing')]; d = (E - S) / np.linalg.norm(E - S); f = (W - E) / np.linalg.norm(W - E)
        s.add(ell(S + d * .8 + A([x * .3, .4, 0]), A([3.7, 4.2, 3.9]) * t, frame(d)), k=1.4, bone='arm' + sd); s.add(cone(S + d, E, 2.9 * t, 2.2 * t), k=.8, bone='arm' + sd); s.add(ell(L(S, E, .55) + A([0, 0, 1.0]), A([2.3, 3.6, 2.2]) * t, frame(d)), k=.8, bone='arm' + sd); s.add(ell(L(S, E, .55) + A([x * .4, 0, -1.1]), A([2.4, 3.7, 2.1]) * t, frame(d)), k=.8, bone='arm' + sd)
        s.add(cone(E, W, 2.35 * t, 1.9 * t), k=.8, bone='fore' + sd); s.add(ell(L(E, W, .32) + A([x * .5, 0, .5]), A([3.0, 3.6, 3.0]) * t, frame(f)), k=.9, bone='fore' + sd); s.add(ell(E + A([x * .2, 0, -1.4]), 1.4 * t), k=.7, bone='fore' + sd); hand_(m, sd, 2.35 * t, claw=0, curl=.6); leg(m, sd, 1.5, 2.15, 0, True)
    head(m, 1.32, mouth=.5, mw=1.1, jaw=1.55, brow=1.7, cheek=1.15, hollow=.3, eye=.78, nose=.7, jut=.5, narrow=1.05); s.add(cone((0, 34.8, 2.6), r['head'] + A([0, 1.0, -.8]), 3.1, 2.2), k=1.2, bone='neck'); [s.sym(cone((.9, 34.0, 6.2), r['head'] + A([1.2, .6, -.2]), .55, .6), k=.5, bone='neck')]
    # calcified growth on the right shoulder
    pl = m.layer('calc', 'bone'); rng = np.random.default_rng(30); P, g = on_surface([s], r['arm_r'] + A([-1, 1.5, -.6]) + rng.normal(size=(20, 3)) * A([3.0, 2.4, 3.0])); [pl.add(cone(p - n * .5, p + n * rng.uniform(.5, 2.0) + A([0, .5, 0]), rng.uniform(.9, 1.7), .35), k=.35) for p, n in zip(P, g)]; pl.disp(lambda P: -.2 * noise(P, .8, 301, 2))
    tear_wounds(m, 9, ((0, 31, 2), (8, 6, 5)), (1.6, 3.2), 302); tear_wounds(m, 7, (L(r['arm_l'], r['hand_l'], .5), (3.4, 7, 3.4)), (1.4, 2.6), 303); tear_wounds(m, 7, (L(r['arm_r'], r['hand_r'], .55), (3.8, 7, 3.8)), (1.4, 2.8), 304)
    st = m.layer('stitch', M.leather('241e1a')); pth = [_surf(s, (x, y, 14), (0, 0, -1), 300, 16) for x, y in zip(np.linspace(-3.6, 2.4, 15), np.linspace(34.0, 22.6, 15))]; [s.cut(cone(a, b, .3), k=.3) for a, b in zip(pth, pth[1:])]; [s.paint(cone(a, b, .75), 'gore', .3) for a, b in zip(pth, pth[1:])]; [rope(st, [p + A([-.75, -.45, -.1]), p + A([0, 0, .2]), p + A([.9, .5, -.1])], .17) for p in pth[::1]]
    pants(m, M.cloth('3a3a3c', seed=305, stain=.7), hem=(6.4, 4.2), waist=19.6, tear=1.6, seed=305, off_=.5, fold=.3, k=1.6); q = m.layer('rope', M.cloth('94804e', seed=306, weave=3), base=([s], 1.0, 2)); q.clip(field(lambda P: np.maximum(np.abs(P[:, 1] - 19.0 - .25 * np.sin(P[:, 0] * .8)) - .55, np.abs(P[:, 0]) - 7)), k=.1); q.disp(lambda P: -.14 * np.sin((P[:, 0] + P[:, 2] + P[:, 1] * 2) * 3)); q.add(ell((1.5, 19.0, 5.1), 1.0), k=.2); rope(q, [(1.5, 18.6, 5.2), (2.0, 15.5, 5.4), (1.7, 13.4, 5.2)], .38, .28)
    hair(m, 'hair', 'bald_top', thin=.62, seed=307, s=1.32); hand_detail(m, 1.0); m.warps[-1] = (m.warps[-1][0], 3.6, 1.0, 8.); m.warps[-2] = (m.warps[-2][0], 3.6, 1.0, 8.)
    m.bounds = (A([-23, -1, -9.]), A([23, 46, 15.])); m.splats += [M.blood([(r['head'] + A([0, 0, 2.2]), 1.7), (r['fing_l'] + A([0, -1, 0]), 3.4), (r['fing_r'] + A([0, -1, 0]), 3.8), ((2, 28, 6), 3.2)], 308), M.grime(9, .55, seed=309, all_=.18)]; glowmap(m, *eyes_glow(m, 'ff9030', .8))
    def hide(P, N, c, b=M.skin('8c7c68', '4e4438', '8a4038', '5a4048', seed=310, veins=1.0, blotch=.8)): r_ = b(P, N, c); k = 1 - np.abs(noise(P, (.55, .22, .55), 311, 2)) * 6; return mix(r_, C('a8685a'), np.clip(k, 0, 1) * .3)
    return m, base(skin=hide, bone=lambda P, N, c: mix(M.flatc('b0a07e', .3)(P, N, c), C('5a3a28'), np.clip(-c['curv'], 0, 1) * .8), hair=M.hairm('3a2e24'))
def _witch(bride):
    r = humanoid(hip=15.4, sh=2.8, shy=22.6, neck=23.3, head=24.8, leg_x=1.45, up=5.5, fo=5.6, ha=1.9, spread=34, knee=.5); r.bone('skirt', 'hips', (0, 13.8, 0)).bone('hair', 'head', (0, 26.6, -1.6)); m = Model(r); m.layer('skin', 'skin'); s = m['skin']; torso(m, w=.78, d=.8, gaunt=1, muscle=.7, bust=.35, hipw=1.0)
    for sd in ('_l', '_r'): arm(m, sd, .68, .72, .8, claw=2.6, curl=.42, hand=1.0); leg(m, sd, .72, .72, .8, True)
    head(m, .98, mouth=.5, mw=.95, jaw=.78, brow=.5, hollow=1, nose=.7, cheek=1.0, narrow=.9, eye=1.15, lids=.3); hand_detail(m, 1.35); nails(m, 'nail', reach=1.0, k=1.6)
    cl = M.cloth('b8a878', seed=322, stain=.8, stainc='6a4a34', weave=2) if bride else M.cloth('7c7a78', seed=321, stain=.8)
    d = shirt(m, cl, sleeve=(.9, .75) if bride else (0, .2), hem=14.9, tear=.1, seed=321, off_=.16, vneck=1.2, fold=.1); sk = m.layer('skirt', cl); y0, y1, r1 = (15.6, 1.2, 5.6) if bride else (15.6, 6.2, 3.3); sk.add(cone((0, y0, 0), (0, y1 - 1, -.2), 2.2, r1), k=.2); h = torn(y1 + .4, 1.4 if bride else 1.9, 323, .8); sk.clip(field(lambda P: np.maximum(h(P) - P[:, 1], P[:, 1] - 16.2)), k=.05); sk.cut(cone((0, 13.2, 0), (0, y1 - 3.5, -.2), 1.75, r1 * .98), k=.1); sk.disp(lambda P: (-.3 if bride else -.2) * np.sin(np.arctan2(P[:, 0], P[:, 2]) * (13 if bride else 9) + 2 * noise(P, .3, 324)) * sstep(16, 10, P[:, 1])); m.skirt = 'skirt'
    q = hair(m, style='long', seed=325, line=3.35, s=.98); long_locks(m, q, 30, 8.6 if not bride else 7.2, 326, s=.95); o = r['head']; [rope(q, spline([o + A([x, 3.9, 1.5]), o + A([x * 1.1, 2.4, 2.5]), o + A([x * 1.35, -.5, 2.7]), o + A([x * 1.5, -3.4, 2.5])], 9), .4, .1, k=.15) for x in ((.95, -.5, -1.15) if not bride else (-1.0,))]
    if bride:
        v = m.layer('veil', M.cloth('c0b694', seed=327, stain=.5, weave=3), base=([q], .22, 1.0)); hv = torn(18.5, 2.2, 328, .9); v.clip(field(lambda P: np.maximum(np.maximum(hv(P) - P[:, 1], P[:, 2] - o[2] - .7 + .45 * (P[:, 1] - o[1] - 3)), (noise(P, .8, 329, 2) - .42) * .8)), k=.05); wr = m.layer('wreath', M.flatc('8a7a62', .5), bone='head'); [wr.add(ell(o + A([np.sin(t) * 2.15, 3.9 + .15 * np.cos(t * 5), np.cos(t) * 2.5 - .3]), .42), k=.1) for t in np.linspace(-2.6, 2.6, 17)]; wr.disp(lambda P: -.12 * noise(P, 3, 330))
    m.splats += [M.blood([(r['fing_l'] + (r['fing_l'] - r['hand_l']) * 1.2, 2.8), (r['fing_r'] + (r['fing_r'] - r['hand_r']) * 1.2, 2.8), ((.4, 18, 2), 1.5), ((0, 9, 3), 1.6)], 331, amount=.95), M.grime(4 if not bride else 7, .6, seed=332)]; glowmap(m, *eyes_glow(m, 'ff5030', 1.0, .8)); return m, base(skin=M.skin('b8b8b4', '64666c', '7a5866', '58607a', seed=333, veins=1), hair=M.hairm('1b1a20' if not bride else '5c2f1c'), nail=M.flatc('3a1a16', .3), eye=M.eye('ff7040', blood=1, white='a04030'))
@creature('witch_0', tris=2500, res=256)
def witch_0(): return _witch(False)
@creature('witch_1', tris=2700, res=288)
def witch_1(): return _witch(True)
@creature('meatwall', tris=4200, res=512, vox=.28)
def meatwall():  # a wide slab of fused, stitched corpses with a tiny sunken head and huge fists
    r = humanoid(hip=15.0, sh=11.0, shy=35.0, neck=36.0, head=36.0, leg_x=5.2, up=9.5, fo=9.0, ha=3.4, spread=27, chest_z=1.0, head_z=5.2, foot=3.4, ankle=2.2, knee=.5); r.pos['neck'] = A([0, 34.4, 4.6]); r.pos['head'] = A([0, 36.0, 8.4]); r.pos['jaw'] = A([0, 37.2, 9.0]); r.bone('belly', 'spine', (0, 21, 4)); m = Model(r); m.layer('skin', 'skin'); s = m['skin']; rng = np.random.default_rng(34)
    s.add(ell((0, 31, .8), (12.2, 8.6, 6.6)), k=2.2, bone='chest'); s.add(ell((0, 37.0, -1), (9.6, 5.2, 5.4)), k=2.5, bone='chest'); s.add(ell((0, 20.5, 1.4), (10.4, 7.6, 6.8)), k=2.4, bone='belly'); s.add(ell((0, 15.4, 0), (8.4, 4.0, 5.4)), k=2.2, bone='hips'); s.sym(ell((5.4, 31, 6.0), (5.2, 4.2, 3.0)), k=1.4, bone='chest')
    for sd, x, t in (('_l', 1, 1.0), ('_r', -1, 1.12)):
        S, E, W, K = [r[b + sd] for b in ('arm', 'fore', 'hand', 'fing')]; d = (E - S) / np.linalg.norm(E - S); f = (W - E) / np.linalg.norm(W - E); s.add(ell(S + d * 1.0, A([4.8, 5.6, 5.2]) * t, frame(d)), k=1.8, bone='arm' + sd); s.add(cone(S + d * 2, E, 3.8 * t, 3.3 * t), k=1.2, bone='arm' + sd); s.add(cone(E, W, 3.4 * t, 3.2 * t), k=1.2, bone='fore' + sd); s.add(ell(L(E, W, .5) + A([x * .8, 0, .4]), A([4.2, 4.6, 4.2]) * t, frame(f)), k=1.2, bone='fore' + sd); hand_(m, sd, 3.1 * t, curl=.65)
        H, K2, F, T = [r[b + sd] for b in ('leg', 'shin', 'foot', 'toe')]; s.add(cone(H, K2, 4.6, 3.6), k=1.6, bone='leg' + sd); s.add(cone(K2, F, 3.5, 2.8), k=1.2, bone='shin' + sd); s.add(ell(F + A([0, -.4, 0]), (2.8, 1.8, 2.8)), k=1.0, bone='foot' + sd); s.add(ell((T[0], 1.1, T[2] + .4), (3.0, 1.1, 2.8)), k=1.0, bone='toe' + sd); [s.add(ell((T[0] + (i - 1.5) * 1.35, .85, T[2] + 2.9), (.8, .8, 1.1)), k=.25, bone='toe' + sd) for i in range(4)]
    P, g = on_surface([s], A([0, 29, 0]) + rng.normal(size=(34, 3)) * A([7, 6, 5])); [s.add(ell(p - n * .8, rng.uniform(1.6, 3.4) * A([1, .75, 1]), frame(n)), k=1.0, bone='chest' if p[1] > 25.5 else 'belly') for p, n in zip(P, g)]
    head(m, 1.3, mouth=.6, mw=1.1, jaw=1.35, brow=1.3, cheek=1.2, hollow=.3, eye=.85, nose=.5, jut=.2); s.add(cone((0, 32.6, 3.0), r['head'] + A([0, 1.2, -1.0]), 3.6, 2.4), k=1.3, bone='neck')
    # swallowed corpses: faces and arms surfacing from the slab
    face = m.layer('faces', 'skin2'); hol = lambda c, R, k: [face.add(ell(c, A([1.75, 2.35, 1.3]) * k, R), k=.5), face.cut(ell(A(c) + R @ (A([.7, .5, 1.2]) * k), A([.42, .34, .6]) * k, R), k=.15), face.cut(ell(A(c) + R @ (A([-.7, .5, 1.2]) * k), A([.42, .34, .6]) * k, R), k=.15), face.add(cone(A(c) + R @ (A([0, .5, 1.15]) * k), A(c) + R @ (A([0, -.35, 1.45]) * k), .2 * k, .28 * k), k=.2), face.cut(ell(A(c) + R @ (A([0, -1.15, 1.1]) * k), A([.55, .62, .8]) * k, R), k=.15)]
    for x, y, k, roll in ((-5.6, 24.2, 1.25, 14), (4.6, 20.0, 1.35, -22), (6.8, 28.6, 1.05, 30), (-2.0, 16.4, 1.1, -8)): q = _surf(s, (x, y, 16), (0, 0, -1), 400, 20); _, n = on_surface([s], q[None], 1); hol(q + n[0] * -.35, frame([0, 1, 0], n[0]) @ rot(0, 0, roll), k)
    for a, b, c in (((-8.4, 20, 5), (-10.6, 18.4, 8.6), (-9.4, 21.4, 11.4)), ((2.2, 25.2, 7), (3.4, 27.4, 10.8), (1.4, 25.6, 12.8)), ((8.2, 24, 4), (11.0, 25.0, 7.0), (10.6, 21.8, 9.6))): rope(face, [a, b], 1.15, .8, k=.5); rope(face, [b, c], .8, .55, k=.15); [face.add(cone(A(c), A(c) + (A(c) - A(b)) * .25 + rng.normal(size=3) * .5, .32, .16), k=.12) for _ in range(5)]
    tear_wounds(m, 22, ((0, 27, 1), (11, 10, 6)), (2.2, 4.4), 342); [tear_wounds(m, 5, (L(r['arm' + sd], r['hand' + sd], .5), (4.6, 7, 4.6)), (2, 3.6), 343 + i) for i, sd in enumerate(('_l', '_r'))]
    st = m.layer('stitch', M.leather('241c18')); 
    for pts, n in (([(-9, 34), (-3, 27), (1, 22), (6, 14.6)], 22), ([(9.5, 33), (5.5, 25), (1.2, 22)], 13), ([(-10, 22.5), (-5, 19.6), (0, 20.8)], 11)):
        q = [_surf(s, (x, y, 18), (0, 0, -1), 400, 22) for x, y in spline(pts, n)]; [s.cut(cone(a, b, .42), k=.5) for a, b in zip(q, q[1:])]; [s.paint(cone(a, b, 1.0), 'gore', .4) for a, b in zip(q, q[1:])]
        for a, b in zip(q, q[1:]): d = (b - a) / np.linalg.norm(b - a); o = A([-d[1], d[0], 0]) * 1.25; c = L(a, b, .5); rope(st, [c - o, c + A([0, 0, .35]), c + o], .24)
    lumps(m, 'boil', (0, 30, -2), (11, 9, 6), 34, (.6, 1.5), 345, k=.5, name='boils'); sp = m.layer('ribs', 'bone'); [rope(sp, spline([_surf(s, (3.0, y, 18), (0, 0, -1), 400, 22) - A([0, 0, .4]), _surf(s, (5.4, y + .6, 18), (0, 0, -1), 400, 22) + A([0, 0, .8]), _surf(s, (7.8, y - .3, 18), (0, 0, -1), 400, 22) - A([0, 0, .5])], 8), .5, .4) for y in (31.4, 29.8, 28.2)]
    q = m.layer('cloth', M.cloth('4e4a3e', seed=346, stain=1), base=([s], .5, 2)); hh = torn(11.2, 2.6, 347, .5); q.clip(field(lambda P: np.maximum(np.maximum(hh(P) - P[:, 1], P[:, 1] - 16.6 - .5 * np.sin(P[:, 0] * .6)), np.abs(P[:, 0]) - 11)), k=.1); q.disp(lambda P: -.35 * noise(P, .4, 348, 2)); ch = m.layer('chain', M.metal('5a5650', .9, 5)); [ch.add(torus(p_ + A([0, 0, .2]), .8, .24, (0, 0, 1) if i % 2 else (0, 1, .3), (1.35, 1))) for i, x in enumerate(np.linspace(-8.6, 8.6, 12)) for p_ in [_surf(q, (x, 15.6, 18), (0, 0, -1), 400, 22)] if p_[2] < 15]
    m.warps = [(m.warps[0][0], 3.8, 1.35, 9.)]; m.bounds = (A([-28, -1, -12.]), A([28, 47, 19.])); m.splats += [M.blood([(r['head'] + A([0, .2, 2.8]), 1.3), (r['fing_l'] + A([0, -2, 0]), 4.6), (r['fing_r'] + A([0, -2, 0]), 5), ((-3, 25, 9), 5), ((5, 17, 8), 4)], 349), M.grime(10, .5, seed=350, all_=.2)]; glowmap(m, *eyes_glow(m, 'ff7030', .9))
    def flesh_(P, N, c, a=M.skin('a07464', '5e3a34', '8e3c38', '5a3444', seed=351, veins=.9, blotch=.9), b=M.skin('b09a84', '6a5448', '8a4a48', seed=352)): k = cells(P, .11, 353); r_ = np.where((cells(P * V(1, .8, 1), .11, 353)[:, 0] < .42)[:, None], b(P, N, c), a(P, N, c)); return mix(r_, C('6e2a26'), sstep(.09, .02, k[:, 1] - k[:, 0]) * .8)
    return m, base(skin=flesh_, skin2=M.skin('a8988a', '54443e', '7a4448', seed=354), boil=M.flatc('b08a5a', .35), bone=M.flatc('c0ac84', .3))

# ================================================================= props (one bone, centred on the origin)
def prop(r_): r = Rig(); r.bone('root', None, (0, 0, 0)); m = Model(r); m.bounds = (np.full(3, -r_), np.full(3, r_)); m.layer('skin', 'skin'); return m, m['skin']
@creature('rock', tris=700, res=160)
def rock():   # slab of torn-up ground: broken stone with a crust of soil, roots and a bent rebar
    m, s = prop(13.); rng = np.random.default_rng(7); s.add(ell((0, 0, 0), (7.6, 6.4, 7.0)), k=0, bone='root')
    for d in rng.normal(size=(9, 3)): d = d / np.linalg.norm(d); s.add(box(d * rng.uniform(3.5, 5.8), A(rng.uniform(2.2, 3.8, 3)), .5, frame(d, rng.normal(size=3))), k=.7, bone='root')
    for d in rng.normal(size=(13, 3)): d = d / np.linalg.norm(d); c = rng.uniform(6.6, 8.4); s.cut(half(d * c, -d), k=.25)
    s.disp(lambda P: .55 * noise(P, .35, 5, 4) + .35 * sstep(.09, 0, np.diff(cells(P, .22, 6), axis=1)[:, 0]) * -1); s.paint(field(lambda P: 3.4 - P[:, 1] + 1.6 * noise(P, .4, 9)), 'soil', .4)
    rt = m.layer('roots', 'root_'); [rope(rt, spline([(x, 5.0, z), (x * 1.3, 7.4, z * 1.2 + .5), (x * 1.8, 7.0, z * 1.9)], 8), .32, .1) for x, z in ((2, 1), (-3, 2), (1, -3.6), (-1.6, -1))]; rb = m.layer('bar', M.metal('6a5a50', rust=.9)); rope(rb, spline([(-4, -2, 3), (-8, -3.4, 5), (-10.4, -2.0, 7.2)], 10), .42, .42)
    g = lambda P, N, c: mix(mix(C('8a8781'), C('5f5c58'), sstep(-.3, .5, noise(P, .5, 3, 4))), C('b3aea4'), .35 * sstep(.25, .6, noise(P, 1.9, 4, 3)))
    so = lambda P, N, c: mix(np.tile(C('4a3826'), (len(P), 1)), C('6b5236'), sstep(-.2, .6, noise(P, 1.2, 14, 4)))
    return m, base(skin=g, soil=so, root_=M.flatc('8a7450', .3))
@creature('glob', tris=360, res=128)
def glob():   # spat acid: a wobbling clot with trailing droplets
    m, s = prop(9.); rng = np.random.default_rng(3); s.add(ell((0, 0, 0), (3.6, 3.2, 4.0)), k=0, bone='root')
    for d in rng.normal(size=(8, 3)): d = d / np.linalg.norm(d); s.add(ell(d * rng.uniform(2.6, 3.8), A(3 * [rng.uniform(.9, 1.7)])), k=.8, bone='root')
    for i in range(3): s.add(ell((rng.normal() * .8, rng.normal() * .8, -4.6 - i * 1.3), A(3 * [1.2 - i * .28])), k=.7, bone='root')
    f = lambda P, N, c: mix(np.tile(C('5f8f12'), (len(P), 1)), C('c8f03a'), sstep(-.3, .5, noise(P, .8, 21, 3) + .25 * N[:, 1])); m.glow = lambda P, N: C("9ae01c") * (.12 + .25 * sstep(-.2, .5, noise(P, .8, 21, 3)))[:, None]
    return m, base(skin=f)
