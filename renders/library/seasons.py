# Season dressing: snow caps, frost rim, spreading ice (origin at the bank edge: key scale.x 0->1), falling leaves, snowfall.
#   build('snowcap', x0,x1,y0,y1, z)                      -> thin white cap on a bank top
#   build('frost', x0,x1,y0,y1, z)                        -> pale frost rim strip along a bank edge (grows first)
#   build('ice_spread', bank_x=-0.45, mid_x=0.35, y0,y1, z) -> ice half-slab hinged at the bank: animate obj.scale.x 0..1
#   build('falling_leaves', n=40, area=(x0,x1,y0,y1,ztop,zground), t0, dur, fps=60, color='#e0a03a') -> leaf particles, keyed
#   build('snowfall', n=90, area=(...), t0, t1, fps=60)   -> flakes on one global clock
import math, random
from common import prim, outline, toon, box, vis, group
VARIANTS = ('snowcap', 'frost', 'ice_spread', 'falling_leaves', 'snowfall')

def build(variant='snowcap', x0=-2.0, x1=-0.45, y0=-1.4, y1=3.0, z=0.18, bank_x=-0.45, mid_x=0.35, n=40,
          area=(-2.5, 2.5, 0.5, 3.0, 1.6, 0.18), t0=0.0, t1=3.0, dur=1.4, fps=60, color='#e0a03a', seed=7, col=None):
    rnd = random.Random(seed)
    if variant == 'snowcap': return box('snowcap', x0, x1, y0, y1, z, z + 0.02, [toon('snow', '#f7fbff')], col)
    if variant == 'frost': return box('frost', x0, x1, y0, y1, z, z + 0.006, [toon('frost', '#eaf6ff')], col)
    if variant == 'ice_spread':
        lo, hi = min(bank_x, mid_x) - bank_x, max(bank_x, mid_x) - bank_x
        o = box('ice_spread', lo, hi, y0, y1, z - 0.03, z + 0.035, [toon('ice', '#e4f4ff')], col); o.location.x = bank_x; outline(o, 0.004)
        for k in range(4):   # cracks ride on the slab
            cr = prim('plane', 'crack', (rnd.uniform(lo, hi) * 0.9, rnd.uniform(y0 + 0.2, y1 - 0.2), z + 0.037), (0.004, rnd.uniform(0.06, 0.18), 1), toon('crack', '#9cc6e4', emit=True), rot=(0, 0, rnd.uniform(-1, 1)), col=col)
            cr.parent = o; cr.location.x = rnd.uniform(lo, hi) * 0.9
        return o
    if variant == 'falling_leaves':
        ax0, ax1, ay0, ay1, zt, zg = area; g = group('falling_leaves', (0, 0, 0), col); LM = toon('leafdry' + color, color)
        for i in range(n):
            lf = prim('ico_sphere', 'fallingleaf', (0, 0, -20), (0.035, 0.024, 0.006), LM, subdivisions=1, col=col); lf.parent = g
            x, y, zz = rnd.uniform(ax0, ax1), rnd.uniform(ay0, ay1), rnd.uniform(zt * 0.7, zt); s = t0 + rnd.uniform(0, dur * 0.6); d = rnd.uniform(dur * 0.6, dur)
            vis(lf, 1, False); vis(lf, int(s * fps) + 1, True); vis(lf, int((s + d) * fps) + 1, False)
            for f in range(int(s * fps) + 1, int((s + d) * fps) + 2, 2):
                k = ((f - 1) / fps - s) / d
                lf.location = (x + 0.25 * math.sin(k * 9 + i), y + 0.1 * math.cos(k * 7 + i), zz + (zg - zz) * k); lf.rotation_euler = (k * 8 + i, k * 5, k * 3)
                lf.keyframe_insert('location', frame=f); lf.keyframe_insert('rotation_euler', frame=f)
        return g
    if variant == 'snowfall':
        ax0, ax1, ay0, ay1, zt, zg = area; g = group('snowfall', (0, 0, 0), col); SN = toon('snow', '#f7fbff')
        for i in range(n):
            fl = prim('ico_sphere', 'flake', (0, 0, -20), (0.012,) * 3, SN, subdivisions=1, col=col); fl.parent = g
            x, y, ph, sp = rnd.uniform(ax0, ax1), rnd.uniform(ay0, ay1), rnd.random(), rnd.uniform(0.25, 0.4)
            vis(fl, 1, False); vis(fl, int(t0 * fps) + 1, True); vis(fl, int(t1 * fps) + 1, False)
            for f in range(int(t0 * fps) + 1, int(t1 * fps) + 2, 3):
                t = (f - 1) / fps; h = zt - zg; fl.location = (x + 0.05 * math.sin(t * 2 + ph * 6), y, zt - ((t * sp + ph * h) % h)); fl.keyframe_insert('location', frame=f)
        return g
    raise ValueError(variant)
