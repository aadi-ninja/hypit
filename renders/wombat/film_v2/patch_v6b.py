# v6b patch on the BUILT + v6a-patched v6 film.blend (aadi 2026-12-06 5:49 PM, after the final):
#  A) "the teeth skidding sfx must be timed when the dingo actually bites the butt": print the frames where the dingo's jaw
#     actually SHUTS (jaw bone angle falls from open to closed) from 93 s to 103.3 s, so the chomp / teeth_skid cues sit on them.
#  B) "while the squashing the dingo's face and the wombat's butt are not in contact": from 114.2 s to 119.4 s, measure per frame
#     the gap between the dingo's head skin and the wombat's body skin, and move the wombat (delta_location, her feet are IK
#     targets so they stay planted) by exactly that gap toward the head, so they touch on every frame. Smoothed, eased in/out.
# usage: blender -b film.blend --python patch_v6b.py -- [--save OUT.blend] [--dry]
import bpy, sys, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sc = bpy.context.scene; FPS = 30
def F(t): return int(round(t * FPS)) + 1
def T(f): return (f - 1) / FPS
dg = bpy.context.evaluated_depsgraph_get()
wrig = bpy.data.objects['wombat_rig']; drig = bpy.data.objects['dingo_rig']
wb = bpy.data.objects['wombat_body']; db = bpy.data.objects['dingo_body']

# ---- A) jaw shut moments
jfc = [fc for fc in drig.animation_data.action.fcurves if fc.data_path == 'pose.bones["jaw"].rotation_euler']
ang = []
for f in range(F(93.0), F(103.4) + 1):
    a = sum(abs(fc.evaluate(f)) for fc in jfc); ang.append((f, a))
amax = max(a for _, a in ang) or 1.0
shut = []; was_open = False
for f, a in ang:
    if a > 0.6 * amax: was_open = True
    elif was_open and a < 0.2 * amax: shut.append(round(T(f), 3)); was_open = False
print('PATCH v6b A: jaw SHUT at (s):', shut, flush=True)

# ---- B) contact in the squash
gh = db.vertex_groups.get('head'); gj = db.vertex_groups.get('jaw')
HEADV = [v.index for v in db.data.vertices if any(g.group in (gh.index, gj.index if gj else -1) and g.weight > 0.5 for g in v.groups)]
def measure(f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    we = wb.evaluated_get(dg); wm = we.to_mesh(); M = we.matrix_world
    bvh = BVHTree.FromPolygons([M @ v.co for v in wm.vertices], [tuple(p.vertices) for p in wm.polygons])
    de = db.evaluated_get(dg); dm = de.to_mesh(); Md = de.matrix_world
    best = None
    for i in HEADV:
        p = Md @ dm.vertices[i].co; q, n, _, d = bvh.find_nearest(p)
        if q is None: continue
        inside = (p - q).dot(n) < 0
        d = -d if inside else d
        if best is None or d < best[0]: best = (d, p, q)
    we.to_mesh_clear(); de.to_mesh_clear()
    return best
T0, T1 = 114.2, 119.4; ED = 0.25                      # ease in/out (s)
fr = list(range(F(T0), F(T1) + 1))
wrig.delta_location = (0, 0, 0)
raw = {}
for f in fr:
    d, p, q = measure(f)
    raw[f] = (p - q) * (max(0.0, d) / max(d, 1e-6)) if d > 0.004 else Vector((0, 0, 0))   # move her toward the head by the gap
    print('  f %d t %.2f gap %.3f m' % (f, T(f), d), flush=True)
sm = {}
for f in fr:
    nb = [raw[g] for g in range(f - 2, f + 3) if g in raw]; v = sum(nb, Vector()) / len(nb)
    t = T(f); e = min(1.0, (t - T0) / ED, (T1 - t) / ED); sm[f] = v * max(0.0, e)
mx = max(v.length for v in sm.values())
print('PATCH v6b B: max wombat shift %.3f m' % mx, flush=True)
if mx > 0.2: print('WARNING: shift over 0.2 m, check the stills', flush=True)
if '--dry' not in argv:
    for f in [fr[0] - 1] + fr + [fr[-1] + 1]:
        wrig.delta_location = sm.get(f, Vector()); wrig.keyframe_insert('delta_location', frame=f)
    after = [measure(f)[0] for f in fr]
    print('PATCH v6b B after: gap max %.3f m, min %.3f m (negative = pressed in)' % (max(after), min(after)), flush=True)
    sc.frame_set(1)
    out = argv[argv.index('--save') + 1] if '--save' in argv else None
    if out: bpy.ops.wm.save_as_mainfile(filepath=out, copy=False)
    else: bpy.ops.wm.save_mainfile()
    print('PATCH v6b done', flush=True)
