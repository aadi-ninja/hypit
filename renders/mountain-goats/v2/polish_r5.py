# r5 polish passes (run after the chase camera passes):
#  - camera holds still 6.85-7.24 s (the 'ONLY THIS WIDE' graphic sits on a still shot), then eases into the existing move by 7.70;
#  - dust/grit puffs never sit in the caption band: any puff projected into the lower 25% of the frame, or within 1 m of the
#    lens, is hidden on that frame (1.0-8.5 s).
#   blender -b film_p.blend --python polish_r5.py -- [save]
import bpy, sys
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def fcs(a): return sorted([c for c in a.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
for ob in (cam, tgt):
    C = fcs(ob.animation_data.action); h0 = F(6.85); h1 = F(7.24); e1 = F(7.70)
    hold = [c.evaluate(h0) for c in C]; end = [c.evaluate(e1) for c in C]
    for f in range(h0, e1 + 1):
        w = 0.0 if f <= h1 else sm((f - h1) / (e1 - h1))
        for i, c in enumerate(C):
            c.keyframe_points.insert(f, hold[i] + (end[i] - hold[i]) * w, options={'REPLACE', 'FAST'})
    for c in C:
        for k in c.keyframe_points:
            if h0 <= k.co.x <= e1: k.interpolation = 'BEZIER'
        c.update()
P = [o for o in O if o.name.split('.')[0] in ('dust', 'grit', 'pebble') and o.type == 'MESH']
hid = 0; state = {}
for o in P:
    o.hide_render = False; o.keyframe_insert('hide_render', frame=F(0.9))
for f in range(F(1.0), F(8.5) + 1):
    sc.frame_set(f); c0 = cam.matrix_world.translation
    for o in P:
        p = o.matrix_world.translation; q = w2c(sc, cam, p)
        bad = q.z > 0 and ((0 <= q.x <= 1 and (1 - q.y) > 0.75 and o.scale.length > 0.01) or (p - c0).length < 1.0)
        if state.get(o.name) != bad:
            o.hide_render = bad; o.keyframe_insert('hide_render', frame=f); state[o.name] = bad; hid += bad
for o in P:
    o.hide_render = False; o.keyframe_insert('hide_render', frame=F(8.55))
print('POLISH camera held 6.85-7.24; puff hides', hid)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
