# v4c patch on a BUILT film.blend (no rebuild): 44.3-47.0 s the follow-out camera still had the den mound 1.0-1.3 m in front
# of the lens (dark blob on the right). Same occluder test as build.py with a 1.6 m reach; the lift is smoothed to 0 at both
# ends and the camera keeps aiming at the same point, so nothing snaps.
# usage: blender -b film.blend --python patch_v4c.py   (saves in place)
import bpy
from mathutils import Vector as V
sc = bpy.context.scene; cam = sc.camera; FPS = sc.render.fps
F0, F1 = int(43.5 * FPS) + 1, int(47.4 * FPS) + 1
OCC = ('bmound', 'mound.', 'bush', 'tree_bush', 'gum', 'rock')
def occ(dg, q_, o_, reach=1.6):
    for sx, sy in ((0, 0), (-0.3, -0.4), (0.3, -0.4), (0, -0.25), (-0.3, 0.3), (0.3, 0.3), (0.45, 0), (-0.45, 0), (0.45, -0.45), (-0.45, -0.45), (0.2, -0.47)):
        d_ = (q_ @ V((sx * 0.6, sy * 0.9, -1))).normalized(); st = o_.copy(); trav = 0.0
        for _i in range(6):
            h_, p_, n_, i_, ob_, m_ = sc.ray_cast(dg, st, d_, distance=reach - trav)
            if not h_: break
            if ob_.hide_render or ob_.name.startswith(('wombat', 'dingo', 'mound_glass', 'glass')): trav += (p_ - st).length + 0.01; st = p_ + d_ * 0.01; continue
            if ob_.name == 'mound' or ob_.name.startswith(OCC): return True
            break
    return False
wb = bpy.data.objects['wombat_body']
import sys
side = -1.0   # slide LEFT (the den mound is on the right of the lens)
raw, aim = {}, {}
for f in range(F0, F1 + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); q_ = cam.matrix_world.to_quaternion(); o_ = cam.matrix_world.translation.copy()
    fwd = q_ @ V((0, 0, -1)); c_ = sum((wb.matrix_world @ V(k) for k in wb.bound_box), V()) / 8
    aim[f] = o_ + fwd * max(0.5, (c_ - o_).dot(fwd))
    rt = q_ @ V((1, 0, 0)); rt.z = 0; rt.normalize(); up = 0.0
    while up < 1.6 and occ(dg, q_, o_ + side * rt * up + V((0, 0, up * 0.25))): up += 0.1
    raw[f] = up
for f in range(F0, F1 + 1): raw.setdefault(f, max(raw.get(f - 1, 0), raw.get(f + 1, 0)))
mx = {f: max(raw[g] for g in range(max(F0, f - 12), min(F1, f + 12) + 1)) for f in raw}
sm = {f: sum(mx[g] for g in range(max(F0, f - 10), min(F1, f + 10) + 1)) / len(range(max(F0, f - 10), min(F1, f + 10) + 1)) for f in mx}
ramp = lambda f: min(1.0, (f - F0) / 12.0, (F1 - f) / 12.0)
n = 0
for f in range(F0, F1 + 1):
    l = sm[f] * max(0.0, ramp(f))
    if l < 1e-3: continue
    sc.frame_set(f); rt = cam.matrix_world.to_quaternion() @ V((1, 0, 0)); rt.z = 0; rt.normalize(); cam.location = cam.location + side * rt * l + V((0, 0, l * 0.25)); cam.keyframe_insert('location', frame=f)
    cam.rotation_euler = (aim[f] - cam.location).to_track_quat('-Z', 'Y').to_euler('XYZ', cam.rotation_euler); cam.keyframe_insert('rotation_euler', frame=f); n += 1
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
print('PATCH v4c slid %d frames, max %.2f m' % (n, max(sm.values())), flush=True)
bpy.ops.wm.save_mainfile()
