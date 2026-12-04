# One-off patch for an animatic v2 film.blend built from bace39a (same as build.py after b2 fix):
# removes the log in front of the bush shot and makes the ending fangs bigger. Run:
#   blender -b film.blend -P patch_v2.py      (saves film.blend in place)
import bpy
from mathutils import Vector as V
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('bark', 'log'))]:
    c = sum((o.matrix_world @ V(k) for k in o.bound_box), V()) / 8
    if (c.xy - V((-5.9, 1.15))).length < 0.9: print('PATCH removed', o.name); bpy.data.objects.remove(o)
n = 0
for o in bpy.data.objects:
    if o.name.startswith(('fang_up', 'fang_lo')) and o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == 'scale':
                ks = sorted(fc.keyframe_points, key=lambda k: k.co.x)
                base = ks[0].co.y
                for k in ks:
                    if abs(k.co.y - base * 2.4) < 1e-6 * max(1, base): k.co.y = base * 3.6; k.handle_left.y = k.handle_right.y = k.co.y; n += 1
print('PATCH fang keys', n)
bpy.ops.wm.save_mainfile()
