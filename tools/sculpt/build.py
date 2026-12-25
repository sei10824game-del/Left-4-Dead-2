"""build.py [names..] [-p]: sculpt creatures -> assets (mesh + texture) and tools/preview sheets"""
import sys, os, time
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pickle
from PIL import Image
import creatures, creatures2, bake, view
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); PV = os.path.join(HERE, '..', 'preview'); ASSET = os.path.join(ROOT, 'src/main/resources/assets/l4dinfected')
def one(n):
    try: return bool(one_(n))
    except Exception as e:
        import traceback; tb = traceback.extract_tb(e.__traceback__); print(f'FAILED {n}: {type(e).__name__} {str(e)[:200]} @', *[f'{os.path.basename(f.filename)}:{f.lineno}' for f in tb[-4:]], flush=True)
def one_(n):
    t = time.time(); fn, o = creatures.REG[n]; m, mats = fn(); o = dict(o); r = bake.build(m, n, mats, **{k: v for k, v in o.items() if k in ('tris', 'res', 'vox', 'tau')})
    os.makedirs(PV, exist_ok=True); r['opt'] = o; pickle.dump({k: v for k, v in r.items()}, open(f'{PV}/{n}.pkl', 'wb'))
    os.makedirs(ASSET + '/mesh', exist_ok=True); bake.export(r, f'{ASSET}/mesh/{n}.bin'); q = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    q(r['img']).save(f'{ASSET}/textures/entity/{n}.png', optimize=True)
    if r['glow'] is not None: q(r['glow']).save(f'{ASSET}/textures/entity/{n}_glow.png', optimize=True)
    print(f'{n}: verts {len(r["pos"])} quads {[len(l) for l in r["lods"]]} glow {0 if r["gquads"] is None else len(r["gquads"])} tex {r["img"].shape[1]}x{r["img"].shape[0]} {time.time() - t:.1f}s', flush=True); preview(r, n); return r
def preview(r, n):
    J = r['rig']; top = r['pos'][:, 1].max(); wd = np.abs(r['pos'][:, 0]).max(); k = min(17 * 31 / top, 200 / max(wd, 1)); c = (0, top / 2, 0); h = J.pos.get('head', np.zeros(3)) + [0, 2.3 * (top / 31) ** .5, 0]
    ims = [view.render(r, yaw=a, px=k, centre=c) for a in (-25, 65, 180)] + [view.render(r, yaw=a, px=k * 4, centre=h, W=420, H=320, pitch=2) for a in (0, -50)]
    o = Image.new('RGB', (1680, 640)); [o.paste(i, (j * 420, 0)) for j, i in enumerate(ims[:3])]; o.paste(ims[3], (1260, 0)); o.paste(ims[4], (1260, 320)); o.save(f'{PV}/{n}.png')
if __name__ == '__main__':
    ns = [a for a in sys.argv[1:] if not a.startswith('-')] or list(creatures.REG)
    if len(ns) > 1:
        from multiprocessing import get_context
        with get_context('spawn').Pool(4) as p: p.map(one, ns, chunksize=1)
    else: one(ns[0])
