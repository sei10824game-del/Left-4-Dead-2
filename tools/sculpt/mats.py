"""Albedo materials. mat(P, N, ctx) -> rgb 0..1. ctx: a (occlusion), curv (+edge / -crease), m (model)."""
import numpy as np
from sdf import *
def C(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def mix(a, b, w): w = np.asarray(w)[:, None] if np.ndim(w) else w; return a * (1 - w) + b * w

def skin(base='8f9a80', dark='5a5648', livid='7a4a52', vein='4a5560', veins=.5, blotch=.6, seed=0, pores=1., wet=0.):
    b, d, l, v = C(base), C(dark), C(livid), C(vein)
    def f(P, N, c):
        n = noise(P, .33, seed, 3); n2 = noise(P, 1.1, seed + 3, 3); n3 = noise(P, 5.5, seed + 5, 2)
        col = mix(np.tile(b, (len(P), 1)), d, np.clip(sstep(.0, .7, n) * .55 * blotch + (1 - c['a']) * .35, 0, 1)); col = mix(col, l, sstep(.12, .55, n2) * .5 * blotch)
        w = P + .5 * noise(P, .9, seed + 8, 2)[:, None]; r = 1 - np.abs(noise(w, .7, seed + 11, 2)) * 9; col = mix(col, v, np.clip(r, 0, 1) * veins * sstep(-.25, .3, noise(P, .25, seed + 12, 2)))
        k = cells(P, 3.2, seed + 6)[:, 0]; col = col * (1 + .09 * pores * (n3 + (k - .45)))[:, None]; col = mix(col, l * .8, np.clip(-c['curv'], 0, 1) * .4)
        return col
    return f
def cloth(col, col2=None, seed=0, stain=.5, worn=.4, pattern=None, weave=1., stainc='3a3024'):
    a = C(col) if isinstance(col, str) else col; st = C(stainc)
    def f(P, N, c):
        r = np.tile(a, (len(P), 1))
        if pattern is not None: r = pattern(P, N, r)
        n = noise(P, .5, seed + 1, 4); w = noise(P, 7, seed + 2, 1) * .5 + noise(P, (3, 12, 3), seed + 3, 1) * .5
        r = r * (1 + .12 * n + .09 * weave * w)[:, None]; r = mix(r, st, sstep(.12, .6, noise(P, .42, seed + 5, 4)) * stain)
        r = mix(r, r * 1.35 + .06, np.clip(c['curv'], 0, 1) * worn); return r
    return f
def denim(col='3b4a63', seed=0, fade=.6):
    b = cloth(col, seed=seed, stain=.35, worn=.7, weave=1.3)
    def f(P, N, c):
        r = b(P, N, c); k = c['m'].rig['shin_l'][1]; w = np.exp(-((P[:, 1] - k - .3) / 1.5) ** 2) + .7 * np.exp(-((P[:, 1] - k - 4.2) / 2.2) ** 2)
        r = mix(r, C('8d9aad'), np.clip(w * sstep(.2, .9, N[:, 2]) * fade * (.6 + .5 * noise(P, 1.5, seed + 4)), 0, .75)); return r
    return f
def plaid(c1, c2, c3, s=1.6):
    a, b, d = C(c1), C(c2), C(c3)
    def f(P, N, r):
        u = np.where(np.abs(N[:, 0]) > .7, P[:, 2], P[:, 0]); x = (u / s) % 1; y = (P[:, 1] / s) % 1; h = (x < .45).astype(float); v = (y < .45).astype(float)
        col = np.where((h + v)[:, None] == 2, b, np.where((h + v)[:, None] == 1, (a + b) / 2, a)); ln = (np.abs(x - .72) < .045) | (np.abs(y - .72) < .045); return np.where(ln[:, None], d, col).astype(np.float32)
    return f
def stripes(c1, c2, s=1., ax=1, duty=.5):
    a, b = C(c1), C(c2); return lambda P, N, r: np.where((((P[:, ax] / s) % 1) < duty)[:, None], a, b).astype(np.float32)
def leather(col='3a2a20', seed=0, scuff=.6):
    a = C(col)
    def f(P, N, c):
        k = cells(P, 2.4, seed); r = a * (1 + .18 * noise(P, 1.2, seed + 1, 3) - .25 * sstep(.12, .0, k[:, 1] - k[:, 0]))[:, None]; return mix(r, a * 1.9 + .08, np.clip(c['curv'], 0, 1) * scuff * (.5 + .5 * noise(P, 2.5, seed + 3)))
    return f
def metal(col='8a8d90', rust=.4, seed=0):
    a = C(col)
    def f(P, N, c):
        r = a * (1 + .1 * noise(P, 3, seed, 3) + .22 * N[:, 1])[:, None]; r = mix(r, C('6b3a1e'), sstep(.1, .5, noise(P, .9, seed + 2, 4) - .3 * c['curv']) * rust); return mix(r, a * 1.4 + .1, np.clip(c['curv'], 0, 1) * .6)
    return f
def rubber(col='22221f', seed=0): 
    a = C(col); return lambda P, N, c: mix(a * (1 + .15 * noise(P, 1.5, seed, 3))[:, None], C('6d6250'), sstep(.0, .6, noise(P, .8, seed + 2, 3)) * .3)
def plastic(col, seed=0, scratch=.5):
    a = C(col); return lambda P, N, c: mix(a * (1 + .06 * noise(P, 2, seed, 3) + .1 * N[:, 1])[:, None], a * 1.5 + .12, np.clip(c['curv'], 0, 1) * .5 + scratch * .4 * sstep(.86, .97, ridge(P, (3, .6, 3), seed + 4, 1)))
def gore(seed=0, fresh=1.):
    def f(P, N, c):
        n = noise(P, 1.6, seed, 3); k = cells(P, 1.7, seed + 2); r = mix(np.tile(C('7a1414'), (len(P), 1)), C('330607'), sstep(-.3, .5, n)); r = mix(r, C('b8504a'), sstep(.25, .0, k[:, 1] - k[:, 0]) * .55); r = mix(r, C('d8b07a'), sstep(.42, .6, noise(P, 1.3, seed + 6, 2)) * .5)
        return r * (.7 + .3 * fresh)
    return f
def hairm(col='2b2019', seed=0, gray=0.):
    a = C(col)
    def f(P, N, c):
        o = c['m'].rig['head']; q = P - o; th = np.arctan2(q[:, 0], q[:, 2] + .3); s = noise(np.stack([th * 5, P[:, 1] * .35, q[:, 2] * .3], 1), 2.2, seed, 2); r = a * (1 + .75 * s)[:, None]
        return mix(r, C('9a948a'), sstep(.2, .7, s) * gray) * (.65 + .35 * c['a'])[:, None]
    return f
def flatc(col, var=.08, seed=0): a = C(col); return lambda P, N, c: a * (1 + var * noise(P, 2.5, seed, 3))[:, None]
def eye(iris='b9b36a', pupil=.0, white='c9c2a0', blood=.7, look=(0, -.05, 1)):
    i, w = C(iris), C(white)
    def f(P, N, c):
        m = c['m']; E = np.array(m.eyes); d = np.linalg.norm(P[:, None] - E[None], axis=2); q = (P - E[d.argmin(1)]) / m.eye_r; l = np.array(look) / np.linalg.norm(look); a = np.arccos(np.clip(q @ l / (np.linalg.norm(q, axis=1) + 1e-6), -1, 1))
        r = mix(np.tile(w, (len(P), 1)), C('8a2a22'), np.clip(sstep(.55, 1.3, a) * .8 + (np.abs(noise(P, 5, 1, 2)) < .06) * .5, 0, 1) * blood); r = mix(r, i, sstep(.62, .52, a)); r = mix(r, i * .35, (np.abs(a - .56) < .08) * .8)
        if pupil: r = mix(r, C('0a0806'), sstep(pupil + .06, pupil, a))
        return np.where(((q - l * .75) ** 2).sum(1)[:, None] < .0, 1, r) * 1.15
    return f
BASE = dict(mouth=lambda P, N, c: C('2a0a0a') * (1 + .4 * noise(P, 2))[:, None], lip=lambda P, N, c: C('5e2f2e') * (1 + .25 * noise(P, 3))[:, None], teeth=lambda P, N, c: mix(np.tile(C('c2ad78'), (len(P), 1)), C('4a3420'), sstep(-.1, .6, noise(P, 2.2, 3)) * .7),
            eye=eye(), shoe=leather('2e241d'), sole=rubber('1c1a18'), leather=leather(), metal=metal(), gore=gore(), hair=hairm(), bone=flatc('cdbf9a', .15), nail=flatc('3b3024', .2))

# ------------------------------------------------- overlays: fn(P, N, C, layer, ao) -> C
def blood(spots, seed=0, drip=1.4, amount=1., col='360a09', col2='581210'):
    """spots: [(centre, radius)], ragged edge, running downwards"""
    a, b = C(col), C(col2)
    def f(P, N, c, lay, ao):
        w = np.zeros(len(P)); n = noise(P, 1.3, seed, 4); dr = noise(P, (2.2, .28, 2.2), seed + 3, 2)
        for s, r in spots:
            q = P - V(*s); q = q * np.where(q[:, 1:2] < 0, np.array([[1, 1 / (1 + drip * .5), 1]]), 1); d = np.linalg.norm(q, axis=1) / r; w = np.maximum(w, sstep(1.0, .72, d + .55 * n + .35 * np.where(q[:, 1] < 0, -dr, 0)))
        sp = cells(P, 1.6, seed + 5)[:, 0]; near = np.zeros(len(P))
        for s, r in spots: near = np.maximum(near, sstep(2.3, .8, np.linalg.norm(P - V(*s), axis=1) / r))
        w = np.maximum(w, (sp < .13) * near) * amount; return mix(c, mix(np.tile(a, (len(P), 1)), b, sstep(-.2, .5, n)), np.clip(w * (.72 + .5 * noise(P, 3.1, seed + 9, 2)), 0, .92))
    return f
def grime(top=7., amount=.6, col='3b3125', seed=0, all_=.12):
    a = C(col)
    def f(P, N, c, lay, ao): n = noise(P, .6, seed + 21, 4); return mix(c, a, np.clip(sstep(top, 0, P[:, 1] + 2.5 * n) * amount + sstep(.15, .7, n) * all_ + (1 - ao) * .15, 0, .85))
    return f
