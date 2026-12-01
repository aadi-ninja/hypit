# Opening polish: frame the two drops a little to the left/wider (the leopard was clipped) and make the landing dust burst
# read (bigger, ring-like puffs at both landing spots).   blender -b film_p.blend --python open_fix_v3c.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
D = V3((-0.45, -0.9, 0.12)); DT = V3((-0.45, 0.0, 0.0))
for ob, dd in ((cam, D), (tgt, DT)):
    for c in [c for c in ob.animation_data.action.fcurves if c.data_path == 'location']:
        for f in range(1, F(1.75) + 1):
            t = (f - 1) / 60; w = 1.0 if t < 1.35 else 1 - sm((t - 1.35) / 0.4)
            c.keyframe_points.insert(f, c.evaluate(f) + dd[c.array_index] * w, options={'REPLACE', 'FAST'})
        c.update()
n = 0
for o in [o for o in O if o.name.split('.')[0] == 'dust' and o.animation_data and o.animation_data.action]:
    sc_ = [c for c in o.animation_data.action.fcurves if c.data_path == 'scale']
    if not sc_: continue
    k0 = min(k.co.x for c in sc_ for k in c.keyframe_points)
    if F(0.35) <= k0 <= F(0.6):
        for c in sc_:
            for k in c.keyframe_points: k.co.y *= 2.4; k.handle_left.y *= 2.4; k.handle_right.y *= 2.4
            c.update()
        n += 1
print('DUST scaled', n)
for t in (0.05, 0.25, 0.45, 0.7, 1.2):
    sc.frame_set(F(t)); s = 'OPEN %.2fs' % t
    for r in (O['mum_rig'], O['leopard_rig']):
        P = [w2c(sc, cam, r.matrix_world @ b.head) for b in r.pose.bones]
        s += '  %s in %3d%%' % (r.name[:3], 100 * sum(1 for p in P if 0.02 < p.x < 0.98 and 0.02 < p.y < 0.98) / len(P))
    print(s)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
