"""Offline preview: rasterises a built mesh with Minecraft's entity lighting."""
import numpy as np, numba as nb
from PIL import Image

L0 = np.array([.2, 1, .7]); L0 = L0 / np.linalg.norm(L0); L1 = np.array([-.2, 1, -.7]); L1 = L1 / np.linalg.norm(L1)

@nb.njit(cache=True, fastmath=True)
def _tri(img, zb, S, uv, li, f, tex, W, H, TW, TH, gl, hasg):
    for t in range(f.shape[0]):
        a, b, c = f[t, 0], f[t, 1], f[t, 2]
        ax, ay, bx, by, cx, cy = S[a, 0], S[a, 1], S[b, 0], S[b, 1], S[c, 0], S[c, 1]
        det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if det >= -1e-9: continue
        x0 = max(0, int(min(ax, bx, cx))); x1 = min(W - 1, int(max(ax, bx, cx)) + 1); y0 = max(0, int(min(ay, by, cy))); y1 = min(H - 1, int(max(ay, by, cy)) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5
                w1 = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / det; w2 = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / det; w0 = 1 - w1 - w2
                if w0 < 0 or w1 < 0 or w2 < 0: continue
                z = w0 * S[a, 2] + w1 * S[b, 2] + w2 * S[c, 2]
                if z <= zb[y, x]: continue
                zb[y, x] = z
                u = (w0 * uv[a, 0] + w1 * uv[b, 0] + w2 * uv[c, 0]) * TW; v = (w0 * uv[a, 1] + w1 * uv[b, 1] + w2 * uv[c, 1]) * TH
                ui = min(TW - 1, max(0, int(u))); vi = min(TH - 1, max(0, int(v))); l = w0 * li[a] + w1 * li[b] + w2 * li[c]
                for k in range(3):
                    img[y, x, k] = min(1, tex[vi, ui, k] * l + (gl[vi, ui, k] if hasg else 0))

def render(r, pos=None, nor=None, yaw=0, pitch=8, W=420, H=640, px=17., centre=None, bg=(.36, .39, .44), ss=2, persp=0):
    pos = r['pos'] if pos is None else pos; nor = r['nor'] if nor is None else nor
    a, b = np.radians(yaw), np.radians(pitch); Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    c = np.array([0, 15.5, 0]) if centre is None else np.array(centre, float)
    q = (pos - c) @ Ry.T @ Rx.T; k = px * ss
    if persp: k = k * persp / (persp - q[:, 2])
    S = np.stack([W * ss / 2 + q[:, 0] * k, H * ss / 2 - q[:, 1] * k, q[:, 2]], 1)
    nw = nor @ Ry.T  # light is fixed to the world the viewer stands in
    li = np.minimum(1, .4 + .6 * (np.clip(nw @ L0, 0, None) + np.clip(nw @ L1, 0, None)))
    img = np.empty((H * ss, W * ss, 3)); g = np.linspace(1.12, .8, H * ss)[:, None, None]; img[:] = np.array(bg) * g; zb = np.full((H * ss, W * ss), -1e9)
    tex = r['img'].astype(np.float64); gl = r['glow']; _tri(img, zb, S, r['uv'], li, r['tri'], tex, W * ss, H * ss, tex.shape[1], tex.shape[0], tex * 0 if gl is None else gl.astype(np.float64), gl is not None)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); return im.resize((W, H), Image.BOX) if ss > 1 else im
def sheet(ims, cols=None):
    cols = cols or len(ims); w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols; o = Image.new('RGB', (w * cols, h * rows))
    for i, im in enumerate(ims): o.paste(im, (i % cols * w, i // cols * h))
    return o
