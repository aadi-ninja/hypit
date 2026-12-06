# v5b patch on the PATCHED v5 film.blend (after v5a). The v5 frame scan found 4 short glides that pass through her body or the
# mound (0:02, 0:04, 2:23, 2:30). Each becomes a clean cut: the glide frames hold the old shot's last settled frame, then the new
# shot's first settled frame. Ink is re-keyed every frame there. Prints the frame list to re-render.
# usage: blender -b film.blend --python patch_v5b.py   (saves in place)
import bpy
from mathutils import Vector as V
sc = bpy.context.scene; cam = sc.camera; cd = cam.data; FPS = sc.render.fps
F = lambda t: int(round(t * FPS)) + 1
def grab(f): sc.frame_set(f); return cam.location.copy(), cam.rotation_euler.copy(), cd.lens
def put(f, p):
    cam.location, cam.rotation_euler, cd.lens = p
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
REKEY = set(); RENDER = set()
for b, gi, go in ((2.58, 0.46, 0.46), (4.52, 0.46, 0.46), (143.36, 0.28, 0.64), (150.15, 0.02, 0.76)):
    a_, c_ = F(b - gi) - 1, F(b + go) + 1; pa, pc = grab(a_), grab(c_); fb = F(b)
    for f in range(a_ + 1, c_): put(f, pa if f < fb else pc)
    REKEY.update(range(a_ - 2, c_ + 3)); RENDER.update(range(a_ - 8, c_ + 9))   # ink keys every 6 frames interpolate into the window
    print('PATCH v5b: cut at %.2f s (frames %d-%d)' % (b, a_ + 1, c_ - 1), flush=True)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
inkobs = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers and not o.hide_render]
resx = max(sc.render.resolution_x, sc.render.resolution_y); bb = {}
for o in inkobs:
    if not (o.parent is not None and o.parent.type == 'ARMATURE') and not o.animation_data:
        W = [o.matrix_world @ V(c) for c in o.bound_box]; bb[o.name] = ([min(v[i] for v in W) for i in range(3)], [max(v[i] for v in W) for i in range(3)])
for f in sorted(REKEY):
    sc.frame_set(f); cw = cam.matrix_world.translation; lens = cd.lens; sw = cd.sensor_width
    for o in inkobs:
        if o.parent is not None and o.parent.type == 'ARMATURE': d = (o.parent.matrix_world.translation - cw).length
        else:
            if o.name in bb: lo, hi = bb[o.name]
            else:
                W = [o.matrix_world @ V(c) for c in o.bound_box]; lo, hi = [min(v[i] for v in W) for i in range(3)], [max(v[i] for v in W) for i in range(3)]
            q = V([min(max(cw[i], lo[i]), hi[i]) for i in range(3)]); d = max((q - cw).length, 1.0)
        m = o.modifiers['ink']; m.thickness = o.get('ink_px', 3.0) * d * sw / lens / resx / max(max(o.matrix_world.to_scale()), 1e-6); m.keyframe_insert('thickness', frame=f)
# the ink keys before/after each window interpolate into it: re-render those too
fr = sorted(RENDER | REKEY)
print('PATCH v5b RENDER FRAMES: ' + ','.join(map(str, fr)), flush=True)
print('PATCH v5b done (%d frames to re-render)' % len(fr), flush=True)
bpy.ops.wm.save_mainfile()
