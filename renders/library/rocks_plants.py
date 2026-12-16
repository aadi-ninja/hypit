# Rocks and small plants. Origin on the ground.
#   build('rock'|'flower'|'cattail'|'tuft'|'reeds', loc, size=1.0, color=None, seed=0, col=None) -> group empty
import math, random
from common import prim, disp, outline, toon, group, parent_all
VARIANTS = ('rock', 'flower', 'cattail', 'tuft', 'reeds')

def build(variant='rock', loc=(0, 0, 0), size=1.0, color=None, seed=0, col=None, height=None):
    rnd = random.Random(seed); g = group(variant, loc, col); parts = []
    if variant == 'rock':
        s = 0.07 * size
        r = prim('ico_sphere', 'rock', (0, 0, s * 0.35), (s, s * 0.8, s * 0.6), toon('rock', color or '#8c95a3'), subdivisions=2, col=col); disp(r, 0.3 * s, 0.5 * s); outline(r, 0.005); parts.append(r)
    elif variant == 'flower':
        c = color or rnd.choice(['#ffd23f', '#ffffff', '#ff7fa8'])
        parts.append(prim('cylinder', 'stem', (0, 0, 0.04 * size), (0.004 * size, 0.004 * size, 0.04 * size), toon('stem', '#3f9e2e'), vertices=5, col=col))
        hd = prim('uv_sphere', 'fl', (0, 0, 0.085 * size), (0.018 * size, 0.018 * size, 0.01 * size), toon('fl' + c, c), segments=8, ring_count=6, col=col); outline(hd, 0.003); parts.append(hd)
    elif variant in ('cattail', 'reeds'):
        n = 1 if variant == 'cattail' else 5
        for i in range(n):
            h = (height or 0.6) * size * rnd.uniform(0.8, 1.1); x, y = (0, 0) if n == 1 else (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05))
            parts.append(prim('cylinder', 'reed', (x, y, h / 2), (0.006, 0.006, h / 2), toon('reed', '#4a9a32'), vertices=5, col=col))
            c = prim('cylinder', 'cat', (x, y, h - 0.05), (0.016, 0.016, 0.05), toon('cat', '#6b3f22'), vertices=8, col=col); outline(c, 0.003); parts.append(c)
    elif variant == 'tuft':
        cc = color or rnd.choice(['#5aa83f', '#4c9a38'])
        for k in range(3):
            parts.append(prim('cone', 'blade', (rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0.04 * size), (0.012 * size, 0.012 * size, 0.05 * size),
                              toon('blade' + cc, cc), vertices=4, rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0), col=col))
    else: raise ValueError(variant)
    return parent_all(parts, g)
