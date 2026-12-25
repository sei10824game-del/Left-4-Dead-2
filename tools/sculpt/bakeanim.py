"""bakeanim.py [names..]: clips -> assets/l4dinfected/anim/NAME.bin (needs tools/preview/NAME.pkl from build.py)"""
import sys, os, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import anim, clips, creatures, creatures2
def one(n):
    r = pickle.load(open(f'{HERE}/../preview/{n}.pkl', 'rb'))['rig']; o = f'{HERE}/../../src/main/resources/assets/l4dinfected/anim'; os.makedirs(o, exist_ok=True); c = clips.clips(n, r); anim.bake(r, c, f'{o}/{n}.bin'); print(n, len(c), os.path.getsize(f'{o}/{n}.bin') // 1024, 'kB', flush=True)
if __name__ == '__main__':
    from multiprocessing import get_context
    with get_context('spawn').Pool(4) as p: p.map(one, sys.argv[1:] or [n for n in creatures.REG if clips.has(n)], chunksize=1)
