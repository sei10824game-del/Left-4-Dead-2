"""Flat textures: tongue, acid pool, effect particles."""
import os, numpy as np
from PIL import Image
from sdf import noise, cells, sstep
from mats import C, mix
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/main/resources/assets/l4dinfected/textures/entity/')
def save(n, rgb, a=None): im = np.concatenate([np.clip(rgb, 0, 1), np.clip(np.ones(rgb.shape[:2]) if a is None else a, 0, 1)[..., None]], -1); Image.fromarray((im * 255).round().astype(np.uint8), 'RGBA').save(O + n + '.png', optimize=True)
def grid(w, h): y, x = np.mgrid[0:h, 0:w].astype(np.float32); return x, y
def tongue(w=32, h=64):   # wraps in both directions: sampled on a cylinder / loop
    x, y = grid(w, h); a = x / w * 2 * np.pi; b = y / h * 2 * np.pi; P = np.stack([np.cos(a) * 1.4 + 6, np.sin(a) * 1.4, np.cos(b) * 3], -1).reshape(-1, 3); P2 = P + np.stack([0 * b, np.sin(b) * 3, 0 * b], -1).reshape(-1, 3)
    n = noise(P2, 1.6, 3, 4).reshape(h, w); c = cells(P2, 2.6, 5); pap = sstep(.45, .1, c[:, 0]).reshape(h, w); base = mix(np.tile(C('7c2f38'), (h * w, 1)), C('b8606a'), sstep(-.4, .5, n).ravel()).reshape(h, w, 3)
    seam = np.abs(np.sin(a / 2))[..., None] ** 6; img = base * (.86 + .3 * pap[..., None]) * (1 - .35 * (1 - seam) * (np.cos(a) > .9)[..., None]); wet = sstep(.35, .6, noise(P2, (1, 5, 1), 9, 2)).reshape(h, w); return img + .22 * wet[..., None]
def pool(s=256):
    x, y = grid(s, s); u, v = (x + .5) / s * 2 - 1, (y + .5) / s * 2 - 1; r = np.hypot(u, v); th = np.arctan2(v, u); Q = np.stack([np.cos(th), np.sin(th), 0 * th], -1).reshape(-1, 3); edge = .8 + .16 * noise(Q, 1.7, 4, 3).reshape(s, s); P = np.stack([u, v, 0 * u], -1).reshape(-1, 3); a = sstep(edge + .03, edge - .05, r)
    n = noise(P, 3.2, 8, 4).reshape(s, s); c = cells(P, 5.5, 3); d = c[:, 0].reshape(s, s); rim = sstep(.0, .05, np.abs(d - .26)); bub = sstep(.27, .2, d); col = mix(np.tile(C('3f6a0c'), (s * s, 1)), C('a6dc24'), sstep(-.45, .55, n + .5 * (r / edge) ** 3).ravel()).reshape(s, s, 3)
    col = col * (1 - .3 * (1 - rim)[..., None]) + bub[..., None] * C('283c08') * .7 + sstep(.12, .05, np.hypot(d, 0))[..., None] * .35; ring = sstep(.12, 0, np.abs(r - edge + .06)); col = mix(col.reshape(-1, 3), C('d8ff62'), .7 * ring.ravel()).reshape(s, s, 3); return col, a * (.9 - .12 * bub)
if __name__ == '__main__': save('tongue', tongue()); save('acid_pool', *pool())
