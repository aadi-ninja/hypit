# Shot 12: the hoof close-up follows the hoof frame by frame (smoothed) so the stepping leg never sweeps into the lens.
#   blender -b film_patch.blend --python hoof_cam_v3.py -- [save]
import bpy, sys
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def hoof(): return mum.matrix_world @ mum.pose.bones['fpR'].head + V3((0.02, 0.0, -0.03))
T0, T1 = 19.85, 23.72; OFF = V3((0.08, -0.26, 0.01)); TO = V3((0, 0, 0.02))
raw = {}
for f in range(F(T0) - 10, F(T1) + 11): sc.frame_set(f); raw[f] = hoof()
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
new = {}
for f in range(F(T0), F(T1) + 1):
    t = (f - 1) / 60; d = sum((raw[k] for k in range(f - 10, f + 11)), V3()) / 21
    w = sm((t - T0 - 0.02) / 0.3) * sm((T1 - 0.02 - t) / 0.3)
    new[f] = (ev(ac, f).lerp(d + OFF, w), ev(at, f).lerp(d + TO, w))
for f, (c, g) in new.items():
    cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
body = [o for o in mum.children_recursive if o.type == 'MESH' and not o.hide_render]
dg = bpy.context.evaluated_depsgraph_get()
for f in range(F(T0), F(T1) + 1, 12):
    sc.frame_set(f); p = w2c(sc, cam, hoof()); c = cam.matrix_world.translation; dmin = 9
    for o in body:
        ok, loc, n, i = o.closest_point_on_mesh(o.matrix_world.inverted() @ c)
        if ok: dmin = min(dmin, ((o.matrix_world @ loc) - c).length)
    print('HOOF %.2fs  x %.2f y %.2f  body %.3f m' % ((f - 1) / 60, p.x, p.y, dmin))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
