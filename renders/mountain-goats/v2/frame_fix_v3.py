# Pull the camera back over a time window (offset added to the existing keys, eased in/out) so the named animals are whole
# and unblocked. Picks the smallest offset that works.  blender -b film_patch.blend --python frame_fix_v3.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; dg = bpy.context.evaluated_depsgraph_get()
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
def score(rigs, clear, ta, tb, d):
    bad = 0.0
    for f in range(F(ta), F(tb), 6):
        sc.frame_set(f); c = ev(ac, f) + d; cam.location = c; tgt.location = ev(at, f); dg.update()
        up = sc.ray_cast(dg, c, V3((0, 0, 1)), distance=60)
        if up[0] and up[2].z > 0: bad += 10
        for r in rigs:
            pts = [r.matrix_world @ b.head for b in r.pose.bones]
            bad += sum(1 for p in pts if not (0.03 < w2c(sc, cam, p).x < 0.97 and 0.03 < w2c(sc, cam, p).y < 0.97)) / len(pts) * 3
        for r in clear:
            pts = [r.matrix_world @ b.head for b in r.pose.bones][::3]; occ = 0
            for p in pts:
                v = p - c; h = sc.ray_cast(dg, c, v.normalized(), distance=v.length - 0.15)
                occ += h[0] and not h[4].name.startswith(r.name.split('_')[0])
            bad += occ / len(pts) * 3
    return bad
def fix(name, rigs, clear, ta, tb, cands):
    S = sorted((score(rigs, clear, ta, tb, V3(d)), i, d) for i, d in enumerate(cands)); print(name, 'SCORES', [(round(s, 1), d) for s, i, d in S])
    d = V3(S[0][2]); keys = {}
    for f in range(F(ta), F(tb) + 1):
        t = (f - 1) / 60; w = sm((t - ta) / 0.3) * sm((tb - t) / 0.3); keys[f] = ev(ac, f) + d * w
    for f, c in keys.items(): cam.location = c; cam.keyframe_insert('location', frame=f)
    print(name, 'PICK', tuple(d), 'score', round(S[0][0], 1))
g2 = O['goat2_rig']; wolf = O['wolf_rig']; cat = O['leopard_rig']
fix('shot27', [g2, wolf, cat], [g2], 56.0, 58.62,
    [(0, 0, 0), (0, -1.5, 0.6), (0, -2.5, 1.0), (-0.6, -2.0, 0.8), (0.6, -2.0, 0.8), (0, -3.5, 1.4), (-1.0, -3.0, 1.3), (1.0, -3.0, 1.3), (0, -4.5, 1.9)])
vd = V3((0.7, 0.68, 0.24))
fix('shot33-34', [cat], [cat], 71.3, 74.6, [tuple(-vd * k + V3(s)) for k in (0.0, 0.8, 1.3, 1.8, 2.4) for s in ((0, 0, 0), (0.4, -0.4, 0.2), (-0.4, 0.4, 0.2))])
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
