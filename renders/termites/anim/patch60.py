# Termite film, gate 6: turn the built 30 fps film blend into a 60 fps one without changing any animation.
#   blender -b anim.blend --python patch60.py -- anim60.blend
# Every keyframe (objects, rigs, shape keys, materials, world, camera, lights, scene) moves from frame x to 2x-1, so frame n
# of the new file shows time (n-1)/60 s, exactly the old frame's time when n is odd. The new even frames are the in-betweens.
# Teleports: anything keyed to jump between two neighbouring 30 fps frames (props parked at z=-5 popping in, scale 0 -> 1,
# ink width jumps) is held CONSTANT, so the new in-between frame never shows it halfway (e.g. flying in from under the set).
# Visibility (hide_render / hide_viewport) is always CONSTANT.
import bpy, sys, math
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene
assert sc.render.fps == 30, 'expects the 30 fps build'
NF30 = sc.frame_end
def big_jump(path, a, b):
    da = abs(b - a)
    if path.endswith('location'): return da > 0.25
    if path.endswith('rotation_euler'): return da > 0.6
    if path.endswith('scale'): return da > 0.5 * max(abs(a), abs(b), 1e-4)
    return da > 0.5 * max(abs(a), abs(b), 1e-4) and da > 1e-4
n_keys = n_hold = n_vis = 0
for act in bpy.data.actions:
    for fc in act.fcurves:
        for kp in fc.keyframe_points:
            kp.co.x = 2 * kp.co.x - 1
            kp.handle_left.x = 2 * kp.handle_left.x - 1
            kp.handle_right.x = 2 * kp.handle_right.x - 1
            n_keys += 1
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        if fc.data_path.endswith(('hide_render', 'hide_viewport')):
            for kp in kps: kp.interpolation = 'CONSTANT'
            n_vis += 1
            continue
        for a, b in zip(kps, kps[1:]):
            if b.co.x - a.co.x <= 2.01 and big_jump(fc.data_path, a.co.y, b.co.y):
                a.interpolation = 'CONSTANT'; n_hold += 1
        for m in fc.modifiers:
            if m.type == 'CYCLES': continue
            if hasattr(m, 'frame_start'): m.frame_start = 2 * m.frame_start - 1; m.frame_end = 2 * m.frame_end - 1
        fc.update()
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2 * NF30 - 1
for mk in sc.timeline_markers: mk.frame = 2 * mk.frame - 1
print('PATCH60 keys %d, teleport holds %d, visibility curves %d, frames 1-%d' % (n_keys, n_hold, n_vis, sc.frame_end), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('SAVED', argv[0], flush=True)
