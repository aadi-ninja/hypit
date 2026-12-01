# Shots 15-17 (28.16-35.22 s): the camera follows the braking hind dewclaws (hmL), smoothed, blended into the shot cameras at both ends.
#   blender -b film_patch.blend --python dew_cam_v3.py -- [save]
import bpy, sys
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
DEW = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hmL']   # the braking hind leg (dug in)
def dew():
    p = mum.matrix_world.translation + V3((0, -2, 0)); d = min(DEW, key=lambda o: (o.matrix_world.translation - p).length)
    return d.matrix_world @ V3(d.data.vertices[0].co)
T0, T1 = 28.16, 35.22
_a = [x for x in sys.argv[sys.argv.index('--') + 1:] if x != 'save']; OFF = V3(tuple(float(v) for v in _a[0].split(','))) if _a else V3((0.2, -0.5, 0.35))
raw = {}
for f in range(F(T0) - 8, F(T1) + 9): sc.frame_set(f); raw[f] = dew()
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
new = {}
for f in range(F(T0), F(T1) + 1):
    t = (f - 1) / 60; d = sum((raw[k] for k in range(f - 8, f + 9)), V3()) / 17
    w = sm((t - T0 - 0.05) / 0.4) * sm((T1 - 0.05 - t) / 0.4)
    new[f] = (ev(ac, f).lerp(d + OFF, w), ev(at, f).lerp(d, w))
for f, (c, g) in new.items():
    cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
OCC = []
for f in range(F(T0), F(T1) + 1, 6):
    sc.frame_set(f); dgv = bpy.context.evaluated_depsgraph_get(); c = cam.matrix_world.translation; q = dew(); v = q - c
    h = sc.ray_cast(dgv, c, v.normalized(), distance=v.length - 0.01); OCC.append(1 if (h[0] and not h[4].name.startswith('mum_dewclaw')) else 0)
print('OCCLUDED %.2f  OFF %s' % (sum(OCC) / len(OCC), tuple(OFF)))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
