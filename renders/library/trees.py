# Trees and bushes (beaver v3 env.py blobtree/pine, aspen hero tree). Origin = base of the trunk on the ground.
#   build('deciduous'|'pine'|'aspen'|'bush', loc=(x,y,z), height=1.2, radius=0.45, leaf='#7cc45c', seed=0, col=None) -> group empty
import math, random
from common import prim, disp, outline, toon, group, parent_all
VARIANTS = ('deciduous', 'pine', 'aspen', 'bush')

def build(variant='deciduous', loc=(0, 0, 0), height=None, radius=None, leaf=None, trunk=None, seed=0, col=None):
    rnd = random.Random(seed); g = group('tree_' + variant, loc, col); parts = []
    if variant in ('deciduous', 'aspen'):
        h = height or (1.3 if variant == 'deciduous' else 1.4); r = radius or (0.45 if variant == 'deciduous' else 0.28)
        lc = leaf or ('#7cc45c' if variant == 'deciduous' else '#86c96a'); tc = trunk or ('#7a4a2a' if variant == 'deciduous' else '#e8e2d6')
        tw = 0.045 * h if variant == 'deciduous' else 0.06
        tr = prim('cylinder', 'trunk', (0, 0, h / 2), (tw, tw, h / 2), toon('trunk' + tc, tc), vertices=10, col=col); outline(tr, 0.006); parts.append(tr)
        n = 5
        for i in range(n):
            a = i * 2.1 + rnd.uniform(-0.2, 0.2); rr = r * rnd.uniform(0.55, 0.8)
            c = prim('ico_sphere', 'leaf', (math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, h + rnd.uniform(-0.1, 0.25) * r), (rr, rr, rr * 0.85), toon('leaf' + lc, lc), subdivisions=3, col=col)
            disp(c, 0.10 * r, 0.4 * r); outline(c, 0.008); parts.append(c)
        top = prim('ico_sphere', 'leaf', (0, 0, h + 0.35 * r), (r * 0.7,) * 3, toon('leaf' + lc, lc), subdivisions=3, col=col); disp(top, 0.1 * r, 0.4 * r); outline(top, 0.008); parts.append(top)
    elif variant == 'pine':
        h = height or 1.4; lc = leaf or '#3f8f5a'
        tr = prim('cylinder', 'ptrunk', (0, 0, h * 0.15), (0.03 * h, 0.03 * h, h * 0.15), toon('trunk#6b4226', '#6b4226'), vertices=8, col=col); outline(tr, 0.005); parts.append(tr)
        for i in range(3):
            c = prim('cone', 'pine', (0, 0, h * (0.35 + i * 0.22)), (h * (0.26 - i * 0.06),) * 2 + (h * 0.22,), toon('pine' + lc, lc), vertices=10, col=col); outline(c, 0.007); parts.append(c)
    elif variant == 'bush':
        r = radius or 0.36; lc = leaf or '#5fae4c'
        for i in range(3):
            a = i * 2.2; rr = r * rnd.uniform(0.7, 1.0)
            c = prim('ico_sphere', 'bush', (math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, rr * 0.7), (rr, rr * 0.85, rr * 0.8), toon('leaf' + lc, lc), subdivisions=3, col=col)
            disp(c, 0.08 * r, 0.4 * r); outline(c, 0.008); parts.append(c)
    else: raise ValueError(variant)
    return parent_all(parts, g)
