# Story props. The REAL branch: a brown stick with side twigs and small attached leaf clusters (never lollipop discs).
#   build('branch'|'branch_bare'|'stick'|'log'|'mud_blob', loc, length=0.62, leaves='summer'|'fall'|'none', outer_only=False, seed=1, col=None)
# The branch's butt end is at the origin and it extends along +x: grip the origin in a character's mouth (parent to the head bone).
import math, random
from common import prim, disp, outline, toon, group, parent_all
VARIANTS = ('branch', 'branch_fall', 'branch_bare', 'stick', 'log', 'mud_blob')
LEAF = {'summer': '#7cc45c', 'fall': '#e0a03a', 'winter': '#eef3f7'}

def _stick(name, p, length, r, rot, mat, col, line=0.003):
    o = prim('cylinder', name, p, (r, r, length / 2), mat, rot=rot, vertices=7, col=col); outline(o, line); return o

def build(variant='branch', loc=(0, 0, 0), length=0.62, leaves=None, outer_only=False, seed=1, col=None):
    rnd = random.Random(seed); g = group(variant, loc, col); parts = []
    BARK = toon('bark', '#7a4a2a'); TWIG = toon('twig', '#6e4426')
    if variant in ('branch', 'branch_fall', 'branch_bare'):
        lv = leaves or {'branch': 'summer', 'branch_fall': 'fall', 'branch_bare': 'none'}[variant]
        parts.append(_stick('stick', (length / 2, 0, 0), length, 0.019, (0, math.radians(90), 0), BARK, col))
        tips = [(length, 0.0, 0.0)]
        for k in range(5):
            x = 0.16 + k * 0.095 * length / 0.62; sg = 1 if (k % 2 or outer_only) else -1
            ang = sg * math.radians(rnd.uniform(35, 55)); tl = rnd.uniform(0.09, 0.15)
            parts.append(_stick('twig', (x + math.cos(ang) * tl / 2, math.sin(ang) * tl / 2, 0.0), tl, 0.006, (0, math.radians(90), ang), TWIG, col, 0.002))
            for fr in (0.45, 0.75, 1.0):      # leaves sit ALONG the twig (attached), not as one ball on a stalk
                tips.append((x + math.cos(ang) * tl * fr, math.sin(ang) * tl * fr, 0.0))
        if lv != 'none':
            LM = toon('leaf' + LEAF[lv], LEAF[lv])
            for (tx, ty, tz) in tips:
                for j in range(2):
                    lf = prim('ico_sphere', 'leaf', (tx + rnd.uniform(-0.012, 0.012), ty + rnd.uniform(-0.012, 0.012), tz + rnd.uniform(-0.004, 0.01)),
                              (0.022, 0.011, 0.005), LM, subdivisions=1, rot=(rnd.uniform(-0.4, 0.4), 0, rnd.uniform(0, 3.1)), col=col)
                    outline(lf, 0.0015); parts.append(lf)
    elif variant == 'stick':
        parts.append(_stick('stick', (length / 2, 0, 0), length, 0.014, (0, math.radians(90), 0), toon('stick', '#8a5a32'), col))
        parts.append(_stick('twig', (length * 0.6, 0.03, 0), 0.08, 0.005, (0, math.radians(90), 0.7), TWIG, col, 0.002))
    elif variant == 'log':
        o = prim('cylinder', 'log', (length / 2, 0, 0.06), (0.06, 0.06, length / 2), BARK, rot=(0, math.radians(90), 0), vertices=12, col=col); outline(o, 0.005); parts.append(o)
        for sx in (0.0, length):
            parts.append(prim('cylinder', 'logend', (sx, 0, 0.06), (0.055, 0.055, 0.004), toon('chew', '#f2c27a'), rot=(0, math.radians(90), 0), vertices=12, col=col))
    elif variant == 'mud_blob':
        o = prim('ico_sphere', 'mud', (0, 0, 0.04), (0.09, 0.07, 0.06), toon('mud', '#6a4128'), subdivisions=2, col=col); disp(o, 0.02, 0.05); outline(o, 0.004); parts.append(o)
    else: raise ValueError(variant)
    return parent_all(parts, g)
