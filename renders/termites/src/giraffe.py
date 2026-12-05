# Termite film animatic: a giraffe for "taller than a giraffe" (metres, ~5.0 m to the top of the ossicones).
# Same rig system as the aardvark (rigbase.make_rig, canine-family legs with IK feet). Reticulated coat: brown polygon
# patches split by pale cream lines (a Voronoi edge test on the body surface), pale belly and legs, dark hooves.
import bpy, math, random, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs')):
    if p not in sys.path: sys.path.insert(0, p)
from common import toon, outline, prim
from rigbase import make_rig, set_expression
import cast

GPAL = ['#b8692e', '#f3e2bd', '#3b2a20', '#5a3a2a', '#3b2a20']   # patch brown, cream lines/belly, hooves/brows, nose, tail tuft

_rnd = random.Random(21)
CELLS = [Vector((_rnd.uniform(-1.4, 2.4), _rnd.uniform(-0.6, 0.6), _rnd.uniform(0.6, 5.2))) for _ in range(260)]

def _edge(x, y, z):
    p = Vector((x, y * 0.6, z)); d = sorted((p - c).length for c in CELLS)[:2]
    return (d[1] - d[0]) < 0.045

def giraffe(name='giraffe', col=None):
    sh, hp = 2.05, 1.85         # shoulder top / hip top of the legs (body above)
    parts = [('ell', (0.15, 0, 2.3), (0.95, 0.42, 0.5)),            # deep barrel body, high at the shoulders
             ('ell', (0.75, 0, 2.45), (0.45, 0.4, 0.55)),           # shoulders / withers
             ('ell', (-0.55, 0, 2.2), (0.42, 0.38, 0.42)),          # rump, lower than the withers
             ('cap', (0.95, 0, 2.6), (1.55, 0, 4.2), 0.2),          # long neck (thick at the base)
             ('cap', (1.55, 0, 4.2), (1.72, 0, 4.62), 0.13),
             ('ell', (1.85, 0, 4.66), (0.26, 0.12, 0.13)),          # head
             ('cap', (1.95, 0, 4.62), (2.12, 0, 4.5), 0.085),       # muzzle
             ('cap', (-0.9, 0, 2.3), (-1.05, 0, 1.4), 0.045)]       # thin tail
    for s in (-1, 1):
        y = 0.22 * s
        parts += [('cap', (0.75, y, 2.1), (0.78, y, 1.05), 0.12), ('cap', (0.78, y, 1.05), (0.8, y, 0.1), 0.07), ('ell', (0.82, y, 0.06), (0.09, 0.075, 0.06)),
                  ('ell', (-0.55, y, 2.0), (0.28, 0.14, 0.42)), ('cap', (-0.62, y, 1.6), (-0.7, y, 0.95), 0.11), ('cap', (-0.7, y, 0.95), (-0.64, y, 0.1), 0.07),
                  ('ell', (-0.6, y, 0.06), (0.09, 0.075, 0.06))]
    def zone(x, y, z, nz):
        if x > 2.1: return 3
        if z < 0.13: return 2
        if x < -0.98 and z < 1.6: return 4
        if z < 1.4 or (nz < -0.5 and z < 2.1): return 1            # pale legs and belly
        return 1 if _edge(x, y, z) else 0
    B = [('hips', (-0.6, 0, 2.3), (0.3, 0, 2.35), None), ('chest', (0.3, 0, 2.35), (0.95, 0, 2.6), 'hips'),
         ('neck', (0.95, 0, 2.6), (1.6, 0, 4.3), 'chest'), ('head', (1.6, 0, 4.3), (2.14, 0, 4.5), 'neck'),
         ('jaw', (1.95, 0, 4.55), (2.12, 0, 4.46), 'head'),
         ('tail1', (-0.9, 0, 2.3), (-1.0, 0, 1.8), 'hips'), ('tail2', (-1.0, 0, 1.8), (-1.05, 0, 1.4), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = 0.22 * s
        B += [('fu' + sd, (0.75, y, 2.1), (0.78, y, 1.05), 'chest'), ('fl' + sd, (0.78, y, 1.05), (0.8, y, 0.1), 'fu' + sd),
              ('fp' + sd, (0.8, y, 0.1), (0.9, y, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.62, y, 1.9), (-0.7, y, 0.95), 'hips'), ('hl' + sd, (-0.7, y, 0.95), (-0.64, y, 0.1), 'hu' + sd),
              ('hp' + sd, (-0.64, y, 0.1), (-0.54, y, 0.02), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.8, y, 0.1), (1.4, y, 1.1)), ('H' + sd, 'hl' + sd, 2, (-0.64, y, 0.1), (-1.4, y, 0.95))]
    extra = []
    SK = toon(name + '_oss', GPAL[0]); DK = toon(name + '_ossdk', '#3b2a20')
    for s in (-1, 1):            # ossicones (dark tufted tips) and ears
        o = prim('cylinder', name + '_oss', (1.72, 0.06 * s, 4.86), (0.035, 0.035, 0.12), SK, rot=(s * math.radians(-8), math.radians(-18), 0), vertices=16, col=col)
        cast._bake(o); outline(o, 0.008); extra.append((o, 'head'))
        t = prim('uv_sphere', name + '_osstip', (1.70, 0.07 * s, 4.98), (0.05, 0.05, 0.045), DK, segments=16, ring_count=8, col=col); extra.append((t, 'head'))
        e = prim('uv_sphere', name + '_ear', (1.68, 0.15 * s, 4.78), (0.11, 0.035, 0.045), toon(name + '_ear', GPAL[1]), rot=(s * math.radians(25), 0, s * math.radians(-30)), segments=24, ring_count=12, col=col)
        cast._bake(e); outline(e, 0.008); extra.append((e, 'head'))
    mane = prim('uv_sphere', name + '_mane', (1.1, 0, 3.47), (0.045, 0.03, 0.85), toon(name + '_mane', '#8a4a22'), rot=(0, math.radians(20.5), 0), segments=24, ring_count=16, col=col)
    cast._bake(mane); outline(mane, 0.008); extra.append((mane, 'neck'))
    tuft = prim('uv_sphere', name + '_tuft', (-1.06, 0, 1.3), (0.07, 0.07, 0.16), DK, segments=16, ring_count=8, col=col); extra.append((tuft, 'tail2'))
    ao = make_rig(name, parts, zone, GPAL, B, Lg, dict(eye=(1.83, 0.115, 4.72), eye_r=0.045, mouth=(2.1, 0, 4.44), lid_line='#2a1c16', brow_gain=1.2, brow_thick=0.22,
                                                     iris='#2a1a12', pupil='round', look=0.3),
                  extra, col=col, res=0.03,
                  meta=dict(family='canine', preset='giraffe', stride=1.3, lift=0.12, swim_depth=1.5, tail='thin'))
    set_expression(ao, 'calm', weight=0.0)
    return cast._tag(ao)
