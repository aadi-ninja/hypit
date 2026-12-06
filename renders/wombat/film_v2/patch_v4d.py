# v4d patch on the BUILT + v4c-patched film.blend (no rebuild). From the v4 frame scan:
#  A) the camera clipped gum trunks (blue-grey walls at 0:48, 0:54, 1:20, 2:23): any gum tree whose trunk/limb/leaf comes within
#     2.5 m in front of the lens on any frame is hidden for the WHOLE film (static, so all render copies match).
#  B) short glides that pass through her body or the mound (1.38, 4.52, 93.40, 125.24, 150.44 s; and into 123.75) become clean
#     cuts: the glide frames hold the last settled frame of the old shot, then the first settled frame of the new one.
#  C) 123.75-125.24 "to wait for her to starve" (her face from inside): the occluder lift had raised the lens into the mound shell;
#     put it back at its built height (HZ + 0.03 -> + 0.02) aiming at the same point.
# usage: blender -b film.blend --python patch_v4d.py   (saves in place)
import bpy, math
from mathutils import Vector as V
sc = bpy.context.scene; cam = sc.camera; cd = cam.data; FPS = sc.render.fps; NF = sc.frame_end
fr = lambda t: int(round(t * FPS)) + 1
# ---- A: trees in front of the lens
trunks = [o for o in bpy.data.objects if o.name.startswith('gum_trunk')]
def base(o): return (o.matrix_world @ sum((V(k) for k in o.bound_box), V()) / 8).xy
tb = {t.name: base(t) for t in trunks}
def owner(o):
    p = base(o); return min(tb, key=lambda n: (tb[n] - p).length)
gum_parts = [o for o in bpy.data.objects if o.name.startswith(('gum_trunk', 'gum_limb', 'gum_leaf'))]
own = {o.name: owner(o) for o in gum_parts}
hit_trees = set()
for f in range(1, NF + 1, 3):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); q_ = cam.matrix_world.to_quaternion(); o_ = cam.matrix_world.translation.copy()
    for ix in range(5):
        for iy in range(7):
            d_ = (q_ @ V(((ix / 4 - 0.5) * 0.62, (iy / 6 - 0.5) * 1.1, -1))).normalized(); st = o_.copy(); trav = 0.0
            for _i in range(8):
                h_, p_, n_, i_, ob_, m_ = sc.ray_cast(dg, st, d_, distance=2.5 - trav)
                if not h_: break
                if ob_.name in own and not ob_.hide_render: hit_trees.add(own[ob_.name]); break
                trav += (p_ - st).length + 0.01; st = p_ + d_ * 0.01
                if trav >= 2.5: break
n_hidden = 0
for o in gum_parts:
    if own[o.name] in hit_trees:
        if o.animation_data: o.animation_data_clear()
        o.hide_render = True; o.hide_viewport = True; n_hidden += 1
print('PATCH v4d A: hid %d gum trees (%d parts): %s' % (len(hit_trees), n_hidden, sorted(hit_trees)), flush=True)
# ---- C: undo the lift inside the burrow (before B, so the cut at 125.24 holds the corrected pose)
HZ = 0.3
f0, f1 = fr(123.75), fr(125.24 - 0.27)
for f in range(f0, f1 + 1):
    sc.frame_set(f); q_ = cam.matrix_world.to_quaternion(); fwd = q_ @ V((0, 0, -1)); loc = cam.location.copy()
    zt = HZ - 0.02; tg = loc + fwd * ((zt - loc.z) / fwd.z) if abs(fwd.z) > 1e-4 else loc + fwd
    u = (f - f0) / max(1, f1 - f0); loc.z = HZ + 0.03 - 0.01 * u
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', cam.rotation_euler); cam.keyframe_insert('rotation_euler', frame=f)
print('PATCH v4d C: inside-burrow lens back at HZ height, frames %d-%d' % (f0, f1), flush=True)
# ---- B: glides that pass through bodies / the mound become cuts
REKEY = set(range(f0 - 2, f1 + 3))
def grab(f):
    sc.frame_set(f); return cam.location.copy(), cam.rotation_euler.copy(), cd.lens
def put(f, p):
    cam.location, cam.rotation_euler, cd.lens = p[0], p[1], p[2]
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for b, g in ((1.38, 0.27), (4.52, 0.27), (93.40, 0.27), (123.75, 0.27), (125.24, 0.27), (143.54, 0.27), (150.44, 0.27)):
    a_, c_ = fr(b - g) - 1, fr(b + g) + 1; pa, pc = grab(a_), grab(c_); fb = fr(b)
    for f in range(a_ + 1, c_): put(f, pa if f < fb else pc)
    REKEY.update(range(a_ - 2, c_ + 3))
    print('PATCH v4d B: cut at %.2f s (frames %d-%d)' % (b, a_ + 1, c_ - 1), flush=True)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# ---- D: ink widths follow the camera: re-key every frame of the changed windows (stale widths from the old glide = fat black hulls)
inkobs = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers and not o.hide_render]
resx = max(sc.render.resolution_x, sc.render.resolution_y)
bb = {}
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
        w = o.get('ink_px', 3.0) * d * sw / lens / resx
        m = o.modifiers['ink']; m.thickness = w / max(max(o.matrix_world.to_scale()), 1e-6); m.keyframe_insert('thickness', frame=f)
print('PATCH v4d D: ink re-keyed on %d frames x %d objects' % (len(REKEY), len(inkobs)), flush=True)
print('PATCH v4d done', flush=True)
bpy.ops.wm.save_mainfile()
