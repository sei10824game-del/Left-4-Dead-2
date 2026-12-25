"""Procedural gaits as Clip mods: planted feet, matching stride length, pelvis/chest counter rotation."""
import numpy as np
from anim import *
sm = lambda x: x * x * (3 - 2 * x)
def herm(u, a, b, va, vb): return a * (2 * u**3 - 3 * u**2 + 1) + va * (u**3 - 2 * u**2 + u) + b * (-2 * u**3 + 3 * u**2) + vb * (u**3 - u**2)
def pk(x, *kv):
    """cyclic pchip through (phase, value) pairs"""
    a = np.array(kv, float).reshape(-1, 2); t = np.r_[a[:, 0] - 1, a[:, 0], a[:, 0] + 1]; return float(PchipInterpolator(t, np.tile(a[:, 1], 3))(x % 1))
def foot(ph, S, d, lift, off, heel, flen, drag=0.):
    """one foot over a cycle, phase 0 = contact in front. returns z, y, toe-down pitch, toe bend"""
    ph %= 1; V = S / d
    if ph < d:
        u = ph / d; z = S * (.5 - u); p = -heel * (1 - sm(min(1, u / .22))) + off * sm(max(0, (u - .62) / .38)) ; y = 0
    else:
        u = (ph - d) / (1 - d); z = herm(u, -S / 2, S / 2, -V * (1 - d), -V * (1 - d)); y = lift * np.sin(np.pi * u ** .85) ** 1.2; p = pk(u * .999, 0, off, .3, off * 1.25, .62, off * .2, .86, -heel * .9, .999, -heel) if off or heel else 0
        p = float(np.interp(u, [0, .28, .62, .86, 1], [off, off * 1.3, off * .15, -heel, -heel]))
    a = np.radians(max(p, 0)); y += flen * np.sin(a) * (1 if ph < d else max(0, 1 - (ph - d) / (1 - d) * 3)); z += flen * (1 - np.cos(a)) * (ph < d)
    if p < 0 and ph < d: y += .5 * np.sin(np.radians(-p))
    return z, y, p, (max(p, 0) * .85 if ph < d else 0)
def gait(r, n, S, d, lift=2.2, off=38, heel=16, bob=.6, sway=.5, lean=4, pel=8, tw=10, arm=28, width=0., run=False, crouch=.5, roll=2.5, limp=0., asym=0., toe_out=6, el=None, headbob=2, clav=0):
    """S = stance travel in px (ground covered under one foot), d = duty factor. The clip must use stride=stride(S, d)."""
    fl = r['toe_l'][2] - r['foot_l'][2] + .8
    def m(p, t):
        ph = t / n
        for s, o, k in (('_l', 0, 1), ('_r', .5, -1)):
            L = 1 - limp * (s == '_r'); z, y, pt, tb = foot(ph + o + asym * (s == '_r'), S * (1 - .0 * limp), d, lift * L, off * L, heel * L, fl)
            p['foot' + s] = np.add(p['foot' + s], (-width * k, y, z)); p['footr' + s] = np.add(p['footr' + s], (pt, toe_out + limp * 14 * (s == '_r'), 0)); p['toe' + s] += tb
        c, sn, c2 = np.cos(2 * np.pi * ph), np.sin(2 * np.pi * ph), np.cos(4 * np.pi * (ph - d / 2)) if run else -np.cos(4 * np.pi * ph)
        p['hip'] = np.add(p['hip'], (sway * np.sin(2 * np.pi * (ph + .5 - d / 2 + .25)) if not run else sway * sn, -crouch + (-bob * c2 if run else bob * c2) - limp * .9 * max(0, -sn), 0)); lp = limp * max(0, -sn)
        p['hipr'] = np.add(p['hipr'], (lean * .45 + 1.5 * c2, -pel * c, roll * sn)); p['spine'] = np.add(p['spine'], (lean * .3, tw * .45 * c, -roll * .8 * sn + lp * 6)); p['chest'] = np.add(p['chest'], (lean * .25 - 2 * c2 + lp * 5, tw * .9 * c, -roll * .6 * sn))
        p['neck'] = np.add(p['neck'], (-lean * .3, -tw * .25 * c, 0)); p['head'] = np.add(p['head'], (-lean * .5 + headbob * c2, -tw * .4 * c + pel * .2 * c, roll * .5 * sn))
        c_ = np.cos(2 * np.pi * (ph - .04))
        for s, k in (('_l', -1), ('_r', 1)): p['arm' + s] = np.add(p['arm' + s], (arm * k * c_, 0, 0)); p['el' + s] = p['el' + s] + (el if el is not None else arm * .45) * (.5 + .5 * k * c_); p['clav' + s] = np.add(p['clav' + s], (clav * c2, arm * .12 * k * c_, 0))
    return m
def quad(r, n, S, d, hip, pitch, hz, hw=3.6, lift=3., fz=0., fw=.6, off=(0., .12, .5, .6), rock=9., bob=.9, wrist=1.5, handp=62, tb=30, el=(.5, .5, -1)):
    """bounding run on hands and feet. hip = (y, z) offset of the pelvis, pitch = lean of the pelvis, hz = where the hands land; off = phases of foot l/r, hand l/r"""
    fl = r['toe_l'][2] - r['foot_l'][2] + .8
    def m(p, t):
        ph = t / n; c, s2 = np.cos(2 * np.pi * (ph - .12)), np.sin(2 * np.pi * (ph - .12)); p['hip'] = np.add(p['hip'], (0, hip[0] + bob * s2, hip[1])); p['hipr'] = np.add(p['hipr'], (pitch + rock * s2, 0, 0)); p['spine'] = np.add(p['spine'], (-rock * .7 * c, 0, 0)); p['chest'] = np.add(p['chest'], (-rock * .9 * c, 0, 0)); p['neck'] = np.add(p['neck'], (rock * .3 * (c - s2), 0, 0)); p['head'] = np.add(p['head'], (rock * .8 * c - rock * .7 * s2, 0, 0))
        for i, (s, k) in enumerate((('_l', 1), ('_r', -1))):
            z, y, pt, b = foot(ph + off[i], S, d, lift, tb, 6, fl); p['foot' + s] = np.add(p['foot' + s], (fw * k, y, z + fz)); p['footr' + s] = np.add(p['footr' + s], (pt, 10, 0)); p['toe' + s] += b
            z, y, pt, b = foot(ph + off[2 + i], S, d, lift * 1.15, 24, 0, 0.); p['at' + s] = (hw * k, wrist + y, hz + z); p['pole' + s] = (el[0] * k, el[1], el[2]); p['ik' + s] = 1.; p['ha' + s] = (0, handp - pt * 1.6 - y * 9, 0); p['grip' + s] = 6 + y * 8; p['clav' + s] = np.add(p['clav' + s], (0, 14 * np.cos(2 * np.pi * (ph + off[2 + i])), 0))
    return m
def stride(S, d): return S / d / 16
def wob(ch, amp, per, ph=0.):
    """slow periodic drift; amp scalar or triple"""
    def m(p, t): p[ch] = np.asarray(p.get(ch, (0., 0., 0.))) + 0. + np.asarray(amp) * np.sin(2 * np.pi * (t / per + ph)) if np.ndim(amp) else p[ch] + amp * np.sin(2 * np.pi * (t / per + ph))
    return m
def shake(amp, t0, t1, chs=('head', 'chest', 'spine'), f=1.9, seed=0):
    """fast tremor between ticks t0..t1 (roars, chokes, strain)"""
    def m(p, t):
        w = np.clip((t - t0) / 3, 0, 1) * np.clip((t1 - t) / 3, 0, 1)
        if w > 0:
            for i, c in enumerate(chs): a = amp / (i + 1); v = w * a * np.array([np.sin(t * f * 2.1 + i + seed), np.sin(t * f * 2.7 + 2 * i), np.sin(t * f * 1.7 + 4)]); q = p.get(c, (0., 0., 0.)); p[c] = np.add(q, v) if np.ndim(q) else q + v[0]
    return m
