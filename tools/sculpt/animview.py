"""animview.py CREATURE clip[:frames] ... : contact sheet of clips -> tools/preview/anim_CREATURE.png"""
import sys, os, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import anim, view, clips
PV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'preview')
def strip(n, names, cols=10, W=200, H=230, yaw=-50, px=None, lift=.42, out=None, ts=None):
    r = pickle.load(open(f'{PV}/{n}.pkl', 'rb')); cl = clips.clips(n, r['rig']); rows = []; top = r['pos'][:, 1].max(); px = px or 155 / max(top, 26)
    for s in names:
        nm, *a = s.split(':'); c = cl[nm]; k = int(a[0]) if a else cols; yw = float(a[1]) if len(a) > 1 else yaw; ims = []
        for i in range(k):
            t = c.n * i / (k if c.loop else k - 1); G, X = anim.solve(r['rig'], c.at(t)); P, N = anim.skin(r, G, X); im = view.render(r, P, N, yaw=yw, pitch=6, W=W, H=H, px=px, centre=(0, H * lift / px, 0), ss=2); d = ImageDraw.Draw(im); gy = H / 2 + H * lift * np.cos(np.radians(6)); d.line((0, gy, W, gy), fill=(70, 74, 84)); d.text((3, 2), f'{nm} {t:.1f}', fill=(255, 255, 255)); ims.append(im)
        ims += [Image.new('RGB', (W, H))] * (cols - k) if k < cols else []; rows += ims
    o = view.sheet(rows, cols); o.save(out or f'{PV}/anim_{n}.png'); return o
if __name__ == '__main__':
    kw = dict(a[2:].split('=') for a in sys.argv[1:] if a.startswith('--')); a = [x for x in sys.argv[1:] if not x.startswith('--')]
    strip(a[0], a[1:], **{k: float(v) if '.' in v or k in ('yaw', 'px') else int(v) for k, v in kw.items()})
