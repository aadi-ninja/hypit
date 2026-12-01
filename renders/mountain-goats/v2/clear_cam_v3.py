# Keep the camera out of Mum's body in the hoof/dewclaw close-ups (shots 10-17): where the lens comes closer than 0.14 m to
# her mesh, slide the camera back along its view line (smoothed).   blender -b film_p.blend --python clear_cam_v3.py -- [save]
import bpy, sys
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
BODY = [o for o in mum.children_recursive if o.type == 'MESH' and not o.hide_render]
def bodyd(c):
    dg = bpy.context.evaluated_depsgraph_get(); m = 9
    for o in BODY:
        oe = o.evaluated_get(dg); ok, loc, n, i = oe.closest_point_on_mesh(o.matrix_world.inverted() @ c)
        if ok: m = min(m, ((o.matrix_world @ loc) - c).length)
    return m
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
A, B = F(16.36), F(35.22); push = {}
for f in range(A, B + 1, 3):
    sc.frame_set(f); c = ev(ac, f); g = ev(at, f); d = bodyd(c); k = 0.0
    while d < 0.14 and k < 0.6:
        k += 0.04; c2 = c + (c - g).normalized() * k; d = bodyd(c2)
    push[f] = k
keys = sorted(push); n = 0
for f in range(A, B + 1):
    lo = max([k for k in keys if k <= f] or [keys[0]]); hi = min([k for k in keys if k >= f] or [keys[-1]])
    vals = [push[k] for k in keys if abs(k - f) <= 12]; k_ = max(vals) if vals else 0.0
    if k_ <= 0: continue
    sm_ = sum(max([push[k] for k in keys if abs(k - g) <= 12] or [0]) for g in range(f - 6, f + 7)) / 13
    c = ev(ac, f); g = ev(at, f); cam.location = c + (c - g).normalized() * sm_; cam.keyframe_insert('location', frame=f); n += 1
print('CLEARCAM moved', n, 'frames; worst push %.2f m' % max(push.values()))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
