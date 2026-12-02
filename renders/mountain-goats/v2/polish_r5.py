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
# camera: ease into a still hold 6.70->6.85 (no bump), hold to 7.24, then ONE eased glide 7.24->8.20 that joins the old
# move with matched speed (cubic Hermite: zero velocity at the hold, the old keys' velocity at 8.20)
def herm(p0, v0, p1, v1, s, n):
    h00 = 2 * s**3 - 3 * s**2 + 1; h10 = s**3 - 2 * s**2 + s; h01 = -2 * s**3 + 3 * s**2; h11 = s**3 - s**2
    return p0 * h00 + v0 * (h10 * n) + p1 * h01 + v1 * (h11 * n)
for ob in (cam, tgt):
    C = fcs(ob.animation_data.action); a0, h0, h1, e1 = F(6.70), F(6.85), F(7.24), F(8.20)
    old = {f: [c.evaluate(f) for c in C] for f in range(a0 - 2, e1 + 3)}
    hold = old[h0]
    for i, c in enumerate(C):
        va = (old[a0 + 1][i] - old[a0 - 1][i]) / 2; ve = (old[e1 + 1][i] - old[e1 - 1][i]) / 2
        for f in range(a0, h0 + 1): c.keyframe_points.insert(f, herm(old[a0][i], va, hold[i], 0.0, (f - a0) / (h0 - a0), h0 - a0), options={'REPLACE', 'FAST'})
        for f in range(h0, h1 + 1): c.keyframe_points.insert(f, hold[i], options={'REPLACE', 'FAST'})
        for f in range(h1, e1 + 1): c.keyframe_points.insert(f, herm(hold[i], 0.0, old[e1][i], ve, (f - h1) / (e1 - h1), e1 - h1), options={'REPLACE', 'FAST'})
        for k in c.keyframe_points:
            if a0 <= k.co.x <= e1: k.interpolation = 'BEZIER'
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
# ink: re-key the outline width for the new camera (lines stay ~constant on screen through the hold and glide)
sys.path.insert(0, r'C:/Users/Mohith Raj/Downloads/renders/hypit/renders/beaver-v3/src')
from lib3 import key_outlines
fr = list(range(F(1.0), F(12.3), 2)); key_outlines(fr, px=3.6); chars = set(o for n in ('mum', 'kid', 'leopard', 'wolf', 'goat2') for o in O[n + '_rig'].children_recursive)
key_outlines(fr, px=4.4, only=chars)
print('POLISH camera eased 6.70-6.85, held to 7.24, glide 7.24-8.20; puff hides', hid, '; ink re-keyed', len(fr), 'frames')
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
