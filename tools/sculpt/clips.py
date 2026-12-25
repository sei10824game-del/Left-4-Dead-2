"""Every animation clip. clips(name, rig) -> {clip name: Clip}. a<ID> = server action id, 'm' suffix = mirrored hand, '_n' = random variants."""
import numpy as np
from anim import *
from gait import *
def P(**k): return k
def LR(**k):
    """arms/legs given once for both sides: key without suffix -> _l and _r"""
    o = {}
    for n, v in sorted(k.items(), key=lambda q: q[0][-2:] in ('_l', '_r')):
        if n in S3 + S1: o[n + '_l'] = o[n + '_r'] = v
        else: o[n] = v
    return o
def J(*d, **k):
    o = {}; [o.update(LR(**x)) for x in d]; o.update(LR(**k)); return o
class K:
    """rig scale helper: positions authored for the 16.2 px hip height human"""
    def __init__(s, r): s.r = r; s.k = r['hips'][1] / 16.2
    def __call__(s, *v): return tuple(np.array(v) * s.k)
def mir_clip(c):
    d = Clip.__new__(Clip); d.__dict__.update(c.__dict__); d.src = c; d.at = lambda t: mirror(c.at(t)); return d
KNEEL = lambda k: J(P(hip=k(0, -7.2, 1.0)))

STAND = J(LR(arm=(8, 9, 10), el=22, ha=(8, 5, 0), foot=(0, 0, 0), knee=6), hip=(0, -.55, 0), hipr=(5, 0, 0), spine=(7, 0, 0), chest=(9, 0, 0), neck=(6, 0, 0), head=(-14, 0, 0), jaw=8, foot_l=(.4, 0, 1.0), foot_r=(-.4, 0, -1.0), footr_l=(0, 10, 0), footr_r=(0, 12, 0))
def breathe(n, a=1.):
    def m(p, t):
        s = np.sin(2 * np.pi * t / n); p['chest'] = np.add(p['chest'], (-1.6 * a * s, 0, 0)); p['spine'] = np.add(p['spine'], (.8 * a * s, 0, 0)); p['head'] = np.add(p['head'], (1.2 * a * s, 0, 0)); p['jaw'] += 2 * a * s; p['hip'] = np.add(p['hip'], (0, -.08 * a * s, 0))
        for d in ('_l', '_r'): p['clav' + d] = np.add(p['clav' + d], (2.2 * a * s, 0, 0)); p['arm' + d] = np.add(p['arm' + d], (0, .9 * a * s, 0))
    return m

# ------------------------------------------------------------------ shared human set
def idles(k, base=STAND):
    slump = J(base, spine=(12, 0, 3), chest=(12, 0, 4), neck=(14, 0, 4), head=(6, 0, 7), arm_r=(6, 8, 14), arm_l=(2, 6, 6))
    i0 = Clip([(0, slump), (22, J(slump, hip=k(.45, -.6, 0), hipr=(5, 3, 2), chest=(11, 5, 1), head=(4, 12, 5), neck=(12, 5, 2))), (44, J(slump, hip=k(-.5, -.6, .1), hipr=(5, -3, -2), chest=(12, -5, 6), head=(8, -14, 9), neck=(12, -5, 5))), (52, J(slump, hip=k(-.5, -.7, .1), hipr=(5, -3, -2), chest=(6, -9, 9), head=(-18, -26, 14), neck=(4, -8, 8), jaw=22)), (58, J(slump, hip=k(-.4, -.6, .1), hipr=(5, -2, -2), chest=(11, -4, 6), head=(2, -10, 8), jaw=8)), (80, slump)], loop=True, mods=(breathe(20, 1.3),))
    tw = J(base, arm_l=(24, 12, 20), el_l=58, ha_l=(28, 10, 0), grip_l=40, arm_r=(2, 7, 8))   # one clawed arm held up, head jerking
    i1 = Clip([(0, tw), (14, J(tw, head=(-10, 22, 8), neck=(6, 8, 2), chest=(9, 6, 0))), (17, J(tw, head=(-6, 8, -12), neck=(6, 3, -4), chest=(9, 3, 0), arm_l=(34, 14, 24), el_l=72)), (19, J(tw, head=(-12, 24, 12), neck=(6, 8, 4))), (34, J(tw, head=(-10, -4, 0), hip=k(.4, -.6, 0))), (50, J(tw, head=(-12, -24, -6), neck=(6, -8, -2), chest=(8, -7, 0), hip=k(-.4, -.6, 0))), (54, J(tw, head=(-4, -20, 14), neck=(6, -8, 4), chest=(12, -7, 0), arm_l=(18, 10, 20), el_l=44)), (70, tw)], loop=True, mods=(breathe(14, 1.5),))
    sway = J(base, hipr=(6, 0, 0), arm_l=(16, 10, 8), arm_r=(16, 10, 8))
    i2 = Clip([(0, sway), (15, J(sway, hip=k(.8, -.7, .3), hipr=(7, 4, 4), spine=(6, 2, -5), chest=(10, 4, -5), head=(-10, 4, 9), arm_l=(20, 16, 8), arm_r=(10, 4, 8))), (30, J(sway, hip=k(0, -.5, .6), head=(-20, 0, 0), jaw=20)), (45, J(sway, hip=k(-.8, -.7, .2), hipr=(7, -4, -4), spine=(6, -2, 5), chest=(10, -4, 5), head=(-10, -6, -10), arm_l=(10, 4, 8), arm_r=(20, 16, 8))), (60, sway)], loop=True, mods=(breathe(15, 1.2),))
    return {'idle_0': i0, 'idle_1': i1, 'idle_2': i2}
def walks(k, r, sc=1.):
    S = 8.8 * k.k * sc
    shamble = J(LR(arm=(14, 10, 10), el=26, ha=(14, 6, 0)), spine=(6, 0, 0), chest=(9, 0, 3), neck=(8, 0, 0), head=(-10, 0, 5), jaw=14)
    w0 = Clip([(0, shamble)], n=26, loop=True, stride=stride(S, .64), mods=(gait(r, 26, S, .64, lift=1.6 * k.k, arm=16, lean=6, limp=.0, tw=9, sway=.8 * k.k),))
    drag = J(shamble, arm_l=(58, 12, 14), el_l=48, grip_l=30, arm_r=(4, 8, 8), el_r=14, chest=(9, 5, -5), head=(-10, -4, 10))
    w1 = Clip([(0, drag)], n=30, loop=True, stride=stride(S * .85, .66), mods=(gait(r, 30, S * .85, .66, lift=1.5 * k.k, arm=7, lean=7, limp=.55, tw=8, sway=1.1 * k.k, off=34),))
    return {'walk_0': w0, 'walk_1': w1}
def runs(k, r):
    S = 9.2 * k.k; d = .345; st = stride(S, d); n = 13
    g = lambda **o: gait(r, n, S, d, **{**dict(lift=5.2 * k.k, off=48, heel=12, bob=.75 * k.k, sway=.35, lean=20, pel=13, tw=15, arm=44, run=True, crouch=1.35 * k.k, roll=3.5, toe_out=4), **o})
    pump = J(LR(arm=(12, 14, 12), el=68, grip=30, ha=(10, 5, 0)), neck=(4, 0, 0), head=(-4, 0, 0), jaw=24)      # sprint, arms pumping
    reach = J(LR(arm=(74, 10, 6), el=34, ha=(-14, -8, 0), grip=10, clav=(6, 14, 0)), chest=(4, 0, 0), neck=(3, 0, 0), head=(-6, 0, 0), jaw=32)  # both hands out for you
    flail = J(LR(arm=(-22, 26, 0), el=22, ha=(-10, 10, 0), grip=16, clav=(4, -10, 0)), chest=(6, 0, 0), spine=(4, 0, 0), neck=(6, 0, 0), head=(-16, 0, 8), jaw=36)  # arms trailing behind
    return {'run_0': Clip([(0, pump)], n=n, loop=True, stride=st, mods=(g(),)), 'run_1': Clip([(0, reach)], n=n, loop=True, stride=st, mods=(g(arm=15, tw=11, el=20, clav=3), wob('head', (3, 5, 6), 13))),
            'run_2': Clip([(0, flail)], n=n, loop=True, stride=st, mods=(g(arm=24, tw=20, roll=6, lean=24, el=8), wob('head', (4, 6, 9), 6.5)))}
def falls(k):
    f = J(LR(arm=(70, 58, 0), el=30, grip=6, clav=(10, 0, 0)), chest=(8, 0, 0), head=(6, 0, 0), jaw=30, foot_l=k(.6, 1.2, 2.6), foot_r=k(-.6, 3.4, -2.6), footr_l=(18, 8, 0), footr_r=(40, 8, 0))
    def m(p, t):
        for s, o in (('_l', 0), ('_r', 2.2)): a = 2 * np.pi * t / 16 + o; p['arm' + s] = np.add(p['arm' + s], (26 * np.sin(a), 14 * np.cos(a), 0)); p['foot' + s] = np.add(p['foot' + s], k(0, .7 * np.cos(a), 1.6 * np.sin(a)))
    return {'fall': Clip([(0, f)], n=16, loop=True, mods=(m,))}

def claws(k, n=14, h=6, pw=1.):
    """right-hand overhead slash, right-hand hook, two-handed rake; hit on tick h"""
    G = J(LR(arm=(38, 14, 16), el=74, ha=(10, 0, 0), grip=32), spine=(8, 0, 0), chest=(10, 0, 0), head=(-12, 0, 0), jaw=20, hip=k(0, -.9, .2), foot_l=k(.3, 0, 2.0), foot_r=k(-.3, 0, -2.0), footr_r=(8, 14, 0), footr_l=(0, 8, 0))
    e, b, c = h - 1.2, h + 1.6, n
    slash = Clip([(0, G), (h * .55, J(G, hip=k(-.4, -.6, -1.2), hipr=(-4, -16, 3), spine=(-6, -14, 0), chest=(-12, -24, 6), neck=(0, 12, 0), head=(-8, 22, 0), arm_r=(158, 34, 0), el_r=66, ha_r=(-24, -20, 0), grip_r=8, clav_r=(20, -6, 0), arm_l=(48, 8, 24), el_l=80, jaw=38)),
                  (e, J(G, hip=k(-.1, -.8, .2), hipr=(4, -6, 1), spine=(2, -6, 0), chest=(4, -8, 4), head=(-10, 10, 0), arm_r=(150, 22, 4), el_r=48, grip_r=14, ha_r=(-10, -20, 0), clav_r=(16, 10, 0), arm_l=(30, 14, 20), jaw=44)),
                  (h, J(G, hip=k(.4, -1.5, 1.6), hipr=(10, 10, -2), spine=(12, 10, 0), chest=(18, 18, -6), head=(-20, -14, 0), arm_r=(78, -4, 10), el_r=16, grip_r=34, ha_r=(12, 14, 0), clav_r=(0, 18, 0), arm_l=(6, 24, 10), el_l=60, foot_l=k(.3, 0, 3.2), jaw=30)),
                  (b, J(G, hip=k(.6, -1.8, 1.7), hipr=(12, 16, -3), spine=(15, 14, 0), chest=(22, 26, -8), head=(-22, -22, 0), arm_r=(34, -26, 20), el_r=34, grip_r=48, ha_r=(24, 10, 0), clav_r=(-4, 14, 0), arm_l=(-14, 30, 0), el_l=44, foot_l=k(.3, 0, 3.2), jaw=18)), (c, G)], upper=True, ticks=n, fin=1.5)
    hook = Clip([(0, G), (h * .6, J(G, hip=k(-.5, -1.2, -.6), hipr=(2, -20, 2), spine=(4, -14, 4), chest=(4, -26, 8), neck=(0, 12, 0), head=(-10, 26, -6), arm_r=(24, 74, -20), el_r=82, grip_r=12, ha_r=(-20, -10, 0), clav_r=(8, -16, 0), arm_l=(56, 10, 28), el_l=70, jaw=30)),
                 (h, J(G, hip=k(.3, -1.3, 1.3), hipr=(8, 10, -2), spine=(10, 12, -2), chest=(12, 22, -4), head=(-14, -16, 4), arm_r=(84, 10, 14), el_r=44, grip_r=40, ha_r=(16, 6, 0), clav_r=(4, 20, 0), arm_l=(10, 30, 10), el_l=60, foot_l=k(.3, 0, 2.8), jaw=36)),
                 (b, J(G, hip=k(.5, -1.4, 1.2), hipr=(8, 18, -3), spine=(10, 18, -4), chest=(14, 34, -6), head=(-14, -28, 4), arm_r=(80, -38, 24), el_r=52, grip_r=50, ha_r=(28, 0, 0), clav_r=(0, 22, 0), arm_l=(-10, 34, 0), el_l=40, foot_l=k(.3, 0, 2.8), jaw=20)), (c, G)], upper=True, ticks=n, fin=1.5)
    rake = Clip([(0, G), (h * .6, J(G, LR(arm=(150, 22, -6), el=52, grip=6, ha=(-26, -26, 0), clav=(20, 0, 0)), hip=k(0, -.5, -1.2), hipr=(-6, 0, 0), spine=(-8, 0, 0), chest=(-16, 0, 0), head=(4, 0, 0), jaw=50)),
                 (h, J(G, LR(arm=(82, 6, 8), el=22, grip=36, ha=(10, 16, 0), clav=(2, 20, 0)), hip=k(0, -1.7, 1.8), hipr=(12, 0, 0), spine=(14, 0, 0), chest=(20, 0, 0), head=(-30, 0, 0), foot_l=k(.3, 0, 3.4), jaw=40)),
                 (b, J(G, LR(arm=(26, -4, 22), el=52, grip=56, ha=(24, 14, 0), clav=(-4, 10, 0)), hip=k(0, -2.0, 1.6), hipr=(14, 0, 0), spine=(18, 0, 0), chest=(24, 0, 0), head=(-34, 4, 6), foot_l=k(.3, 0, 3.4), jaw=26)), (c, G)], upper=True, ticks=n, fin=1.5)
    return {'a1_0': slash, 'a1_1': hook, 'a1_2': rake, 'a1m_0': mir_clip(slash), 'a1m_1': mir_clip(hook), 'a1m_2': rake}

LIE_B = lambda k, r: -(r['hips'][1] - 1.9 * k.k)     # pelvis height when lying down
def deaths(k, r, sc=1.):
    y = LIE_B(k, r); S = STAND
    back = Clip([(0, S), (3, J(S, hip=k(0, -.8, -1.5), hipr=(-10, -14, 0), spine=(-14, -10, 0), chest=(-24, -22, 6), neck=(14, 0, 0), head=(26, 10, 0), arm_l=(60, 40, 0), arm_r=(20, 70, 0), el_l=50, el_r=30, jaw=40, clav_r=(10, -20, 0))),
                 (9, J(LR(arm=(96, 46, 0), el=36, fk=.9, leg=(38, 8, 0), kn=34), hip=(0, y * .5, -5 * k.k), hipr=(-52, -8, 4), spine=(6, 0, 0), chest=(4, -4, 0), neck=(16, 0, 0), head=(30, 0, 0), jaw=46, leg_r=(58, 6, 0), kn_r=58, footr_l=(-10, 0, 0))),
                 (14, J(LR(arm=(120, 66, 0), el=26, fk=1., leg=(24, 10, 10), kn=22), hip=(0, y, -9 * k.k), hipr=(-88, -6, 4), spine=(4, 0, 0), chest=(4, 0, 0), neck=(-6, 0, 0), head=(-12, 10, 0), jaw=36, leg_r=(52, 14, 10), kn_r=78, footr=(20, 0, 0))),
                 (17, J(LR(arm=(100, 74, 0), el=40, fk=1., leg=(10, 12, 14), kn=12), hip=(0, y + .9 * k.k, -9.4 * k.k), hipr=(-84, -6, 4), spine=(2, 0, 0), chest=(8, 0, 0), neck=(6, 0, 0), head=(8, 14, 0), jaw=26, leg_r=(46, 16, 14), kn_r=74)),
                 (22, J(LR(arm=(88, 84, 0), el=30, fk=1., leg=(-1, 13, 24), kn=4, ha=(16, 0, 0)), arm_r=(104, 62, 0), el_r=62, hip=(0, y, -9.6 * k.k), hipr=(-89, -6, 3), spine=(1, 0, 0), chest=(2, 0, 0), neck=(-4, 0, 0), head=(-6, 34, 0), jaw=30, leg_r=(30, 26, 24), kn_r=62, footr=(26, 10, 0)))], n=26, lag=.6, fin=2)
    crum = Clip([(0, S), (4, J(S, hip=k(0, -2.2, .6), hipr=(12, 0, 0), spine=(20, 0, 6), chest=(24, 6, 8), head=(20, 10, 14), arm_l=(30, 10, 30), arm_r=(10, 4, 20), el_l=60, foot_r=k(-.4, 0, -1), knee_l=-14, knee_r=-10, jaw=34)),
                 (10, J(LR(fk=1., leg=(4, 10, 0), kn=96, footr=(52, 0, 0), arm=(8, 12, 0), el=20), hip=(0, y * .62 , 2.2 * k.k), hipr=(-2, 6, 0), spine=(16, 0, 4), chest=(20, 4, 6), neck=(20, 0, 0), head=(26, 6, 10), jaw=30)),
                 (14, J(LR(fk=1., leg=(6, 11, 0), kn=100, footr=(54, 0, 0), arm=(14, 16, 0), el=14), hip=(0, y * .64, 2.4 * k.k), hipr=(6, 8, 3), spine=(20, 4, 4), chest=(18, 6, 6), neck=(8, 0, 0), head=(-4, 0, 12), jaw=16)),
                 (20, J(LR(fk=1., leg=(-16, 9, 0), kn=58, footr=(50, 0, 0), arm=(46, 40, 0), el=40), hip=(0, y * .84, 6.0 * k.k), hipr=(54, 8, 4), spine=(8, 0, 2), chest=(4, 6, 2), neck=(-8, 0, 0), head=(-14, 20, 4), jaw=24)),
                 (24, J(LR(fk=1., leg=(-3, 11, 6), kn=20, footr=(56, 0, 0), arm=(60, 70, -50), el=70), hip=(0, y + .2 * k.k, 8.4 * k.k), hipr=(88, 6, 2), spine=(0, 0, 0), chest=(-4, 2, 0), neck=(-6, 6, 0), head=(-4, 40, 0), jaw=20)),
                 (28, J(LR(fk=1., leg=(0, 12, 8), kn=8, footr=(62, 0, 0), arm=(20, 78, -80), el=70), arm_r=(10, 24, 0), el_r=14, hip=(0, y, 8.6 * k.k), hipr=(90, 6, 0), chest=(-2, 0, 0), neck=(-2, 16, 0), head=(0, 56, 0), jaw=24, leg_l=(2, 22, 10), kn_l=34))], n=32, lag=.6, fin=2)
    spin = Clip([(0, S), (4, J(S, hip=k(-.8, -1.2, 0), hipr=(4, -46, 6), spine=(6, -22, 8), chest=(6, -34, 10), head=(4, -30, 14), arm_l=(70, 60, 0), arm_r=(-20, 70, 0), el_l=30, el_r=40, foot_l=k(-1.6, .6, 1.4), footr_l=(20, -30, 0), jaw=40)),
                 (10, J(LR(arm=(60, 80, 0), el=30), hip=(-3.4 * k.k, y * .42, 1 * k.k), hipr=(20, -128, 26), spine=(14, -14, 8), chest=(10, -18, 6), head=(10, -16, 10), fk_l=1, fk_r=1, leg_l=(28, 6, 0), kn_l=62, leg_r=(-8, 10, 0), kn_r=66, footr_l=(24, 0, 0), footr_r=(30, 0, 0), jaw=34)),
                 (16, J(LR(arm=(70, 70, 0), el=50, fk=1.), hip=(-6.6 * k.k, y * .95, 1.6 * k.k), hipr=(70, -168, 20), spine=(6, -6, 4), chest=(0, -8, 0), neck=(-6, 0, 0), head=(-10, -30, 0), leg_l=(26, 8, 0), kn_l=50, leg_r=(-4, 12, 0), kn_r=30, footr_l=(40, 0, 0), footr_r=(50, 0, 0), jaw=26)),
                 (21, J(LR(fk=1.), hip=(-7.2 * k.k, y, 1.8 * k.k), hipr=(89, -176, 4), arm_l=(120, 60, -60), el_l=52, arm_r=(20, 70, -80), el_r=80, chest=(-3, -4, 0), neck=(-2, -14, 0), head=(0, -52, 0), leg_l=(30, 26, 0), kn_l=62, leg_r=(0, 10, 6), kn_r=6, footr_l=(48, 0, 0), footr_r=(62, 0, 0), jaw=22))], n=26, lag=.6, fin=2)
    trip = Clip([(0, J(S, hip=k(0, -1.6, .6), hipr=(20, 0, 0), chest=(14, 0, 0))), (4, J(LR(arm=(96, 26, 0), el=30, fk=1.), hip=(0, y * .34, 5 * k.k), hipr=(52, 6, 0), spine=(8, 0, 0), chest=(4, 0, 0), neck=(-14, 0, 0), head=(-30, 0, 0), leg_l=(20, 6, 0), kn_l=70, leg_r=(-34, 6, 0), kn_r=40, footr=(40, 0, 0), jaw=46)),
                 (8, J(LR(arm=(140, 34, 0), el=46, fk=1.), hip=(0, y * .8, 11 * k.k), hipr=(100, 8, 4), spine=(-8, 0, 0), chest=(-14, 0, 0), neck=(-12, 0, 0), head=(-24, 10, 0), leg_l=(-20, 8, 0), kn_l=78, leg_r=(-22, 8, 0), kn_r=64, footr=(50, 0, 0), jaw=40)),
                 (12, J(LR(arm=(158, 36, 0), el=30, fk=1.), hip=(0, y + 1.3 * k.k, 16 * k.k), hipr=(96, 10, 6), spine=(-4, 0, 0), chest=(-10, 0, 0), neck=(-8, 0, 0), head=(-10, 24, 0), leg_l=(-10, 10, 0), kn_l=84, leg_r=(-6, 8, 0), kn_r=58, footr=(54, 0, 0), jaw=26)),
                 (18, J(LR(arm=(150, 44, 0), el=36, fk=1.), hip=(0, y, 19 * k.k), hipr=(90, 12, 2), chest=(-2, 0, 0), neck=(-2, 8, 0), head=(0, 46, 0), leg_l=(4, 18, 0), kn_l=30, leg_r=(0, 9, 0), kn_r=10, footr=(60, 0, 0), arm_r=(30, 66, -70), el_r=60, jaw=20))], n=24, lag=.5, fin=2)
    return {'death_0': back, 'death_1': crum, 'death_2': spin, 'deathrun_0': trip}

def common_actions(k):
    G = STAND; R = J(LR(arm=(38, 14, 16), el=74, grip=32), hip=k(0, -.9, .2), spine=(8, 0, 0), chest=(10, 0, 0), head=(-12, 0, 0), jaw=20)
    slam = Clip([(0, R), (4, J(R, LR(arm=(60, 24, 0), el=84), hip=k(0, -2.6, -.6), hipr=(14, 0, 0), spine=(14, 0, 0), chest=(14, 0, 0), head=(-26, 0, 0))),
                 (8.5, J(R, LR(arm=(176, 14, 0), el=58, grip=70, clav=(26, 0, 0)), hip=k(0, .7, -.8), hipr=(-10, 0, 0), spine=(-14, 0, 0), chest=(-20, 0, 0), head=(-4, 0, 0), jaw=56, footr_l=(22, 8, 0), footr_r=(22, 8, 0), toe_l=18, toe_r=18, foot_l=k(.2, .7, .8), foot_r=k(-.2, .7, -.8))),
                 (11, J(R, LR(arm=(70, 4, 0), el=10, grip=80, clav=(0, 22, 0)), hip=k(0, -3.6, 2.2), hipr=(26, 0, 0), spine=(22, 0, 0), chest=(26, 0, 0), head=(-44, 0, 0), foot_l=k(.4, 0, 3.6), foot_r=k(-.4, 0, -1.6), jaw=34)),
                 (13.5, J(R, LR(arm=(34, 2, 0), el=18, grip=80), hip=k(0, -4.4, 2.2), hipr=(32, 0, 0), spine=(26, 0, 0), chest=(28, 0, 0), head=(-50, 0, 0), foot_l=k(.4, 0, 3.6), foot_r=k(-.4, 0, -1.6), jaw=20)), (22, R)], ticks=22, mods=(shake(2.5, 6, 11),))
    lunge = Clip([(0, R), (5, J(R, LR(arm=(-34, 26, 0), el=50, grip=14), hip=k(0, -4.8, -1.4), hipr=(26, 0, 0), spine=(18, 0, 0), chest=(12, 0, 0), head=(-44, 0, 0), foot_l=k(.3, 0, 2.2), foot_r=k(-.3, 0, -2.6), footr_r=(24, 8, 0), jaw=14)), (7, J(R, LR(arm=(60, 20, 0), el=40, grip=6), hip=k(0, -1.0, 2.4), hipr=(34, 0, 0), spine=(4, 0, 0), chest=(-4, 0, 0), head=(-30, 0, 0), foot_l=k(.3, 0, .4), foot_r=k(-.3, .4, -4.4), footr_l=(26, 8, 0), footr_r=(52, 8, 0), toe_r=40, jaw=48)),
                 (11, J(R, LR(arm=(116, 14, -10), el=14, grip=4, ha=(-24, -20, 0), clav=(12, 22, 0), fk=1.), hip=k(0, -.6, 1.6), hipr=(52, 0, 0), spine=(-6, 0, 0), chest=(-10, 0, 0), neck=(-10, 0, 0), head=(-34, 0, 0), leg_l=(-6, 8, 0), kn_l=62, leg_r=(-28, 8, 0), kn_r=30, footr=(44, 0, 0), jaw=60)),
                 (15, J(R, LR(arm=(70, 2, 14), el=48, grip=58, fk=.2), hip=k(0, -4.4, 1.2), hipr=(30, 0, 0), spine=(18, 0, 0), chest=(18, 0, 0), head=(-46, 0, 8), foot_l=k(.4, 0, 3.8), foot_r=k(-.4, .3, -3.6), footr_r=(36, 8, 0), jaw=22)), (22, R)], ticks=22)
    stum = Clip([(0, G), (4, J(G, hip=k(1.2, -1.6, -1.2), hipr=(-6, 10, 10), spine=(-6, 6, 10), chest=(-14, 10, 12), head=(18, -10, -22), arm_l=(20, 74, 0), arm_r=(70, 40, 0), el_l=20, el_r=60, foot_l=k(1.8, 0, .4), foot_r=k(-.4, 2.0, -.6), footr_r=(20, 10, 0), jaw=36)),
                 (9, J(G, hip=k(-1.4, -3.0, 1.0), hipr=(18, -10, -8), spine=(18, -6, -8), chest=(16, -8, -10), head=(-20, 8, 14), arm_l=(50, 30, 0), arm_r=(0, 70, 0), el_l=70, el_r=24, foot_l=k(.2, 0, -1.6), footr_l=(26, 8, 0), foot_r=k(-1.6, 0, 3.2), jaw=20)), (13, J(G, hip=k(.3, -1.8, 1.2), hipr=(14, 4, 2), spine=(10, 2, 2), chest=(10, 6, 2), head=(-22, -6, -4), arm_l=(30, 26, 0), arm_r=(30, 26, 0), foot_l=k(.3, 1.2, 1.2), foot_r=k(-1.0, 0, 1.6))), (18, G)], ticks=18)
    shov = Clip([(0, R), (4.5, J(R, LR(arm=(34, 22, 0), el=128, grip=0, ha=(0, -50, 0), clav=(6, -20, 0)), hip=k(0, -1.6, -1.8), hipr=(2, 0, 0), spine=(2, 0, 0), chest=(-8, 0, 0), head=(-4, 0, 0), foot_l=k(.3, 0, 1.6), foot_r=k(-.3, 0, -2.6), jaw=20)),
                 (8, J(R, LR(arm=(88, 4, 0), el=6, grip=-6, ha=(0, -74, 0), clav=(4, 30, 0)), hip=k(0, -2.0, 3.0), hipr=(18, 0, 0), spine=(12, 0, 0), chest=(12, 0, 0), head=(-32, 0, 0), foot_l=k(.3, 0, 4.4), foot_r=k(-.3, .6, -3.0), footr_r=(34, 8, 0), toe_r=26, jaw=50)), (11, J(R, LR(arm=(78, 8, 0), el=18, grip=6, ha=(0, -50, 0), clav=(4, 22, 0)), hip=k(0, -2.0, 2.8), hipr=(18, 0, 0), spine=(12, 0, 0), chest=(12, 0, 0), head=(-32, 0, 0), foot_l=k(.3, 0, 4.4), foot_r=k(-.3, .6, -3.0), footr_r=(34, 8, 0), toe_r=26, jaw=34)), (18, R)], ticks=18)
    hold = J(R, LR(arm=(72, 12, 26), el=58, grip=70, ha=(18, 0, 0), clav=(4, 20, 0)))
    bite = Clip([(0, R), (4, J(hold, LR(arm=(84, 26, 0), el=26, grip=4), hip=k(0, -1.2, .8), chest=(6, 0, 0), head=(-8, 0, 0), jaw=30)), (7.5, J(hold, hip=k(0, -1.0, .4), hipr=(4, -6, 0), spine=(2, -6, 0), chest=(-4, -10, 0), neck=(-14, -6, 0), head=(-26, 16, 14), jaw=64)), (11, J(hold, hip=k(0, -1.8, 2.4), hipr=(16, 6, 0), spine=(14, 4, 0), chest=(16, 6, 0), neck=(26, 6, 0), head=(-4, -4, -18), jaw=46, foot_l=k(.3, 0, 3.0))), (12, J(hold, hip=k(0, -1.8, 2.4), hipr=(16, 6, 0), spine=(14, 4, 0), chest=(16, 6, 0), neck=(28, 6, 0), head=(-2, -4, -18), jaw=2, foot_l=k(.3, 0, 3.0))), (15.5, J(hold, hip=k(0, -1.4, -.4), hipr=(2, -10, 0), spine=(0, -8, 0), chest=(-4, -20, 6), neck=(-8, -10, 0), head=(-20, -28, 22), jaw=4)), (20, R)], ticks=20, mods=(shake(7, 11.5, 16, ('head', 'neck'), 2.6),))
    return {'a10': slam, 'a11': lunge, 'a12': stum, 'a12m': mir_clip(stum), 'a13': shov, 'a14': bite, 'a14m': mir_clip(bite)}

def human(r, **o):
    k = K(r); return {**idles(k), **walks(k, r), **runs(k, r), **falls(k), **claws(k), **deaths(k, r)}

def clips(n, r):
    k = K(r); import clips2; fn = getattr(clips2, 'c_' + n, None)
    if n.startswith('common'): return {**human(r), **common_actions(k)}
    return fn(r, k)
def has(n): import clips2; return n.startswith('common') or hasattr(clips2, 'c_' + n)
