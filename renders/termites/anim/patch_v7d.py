# Termite animatic v007d (on the built anim_c blend), same keys as anim.py at the next commit: the "cold at night" -> cutaway
# swap no longer tilts up to 13 frames of empty sky (aadi: "camera still pointing up"). The night shot stays level to the end,
# dips to black for 2 frames, and the cutaway comes up out of the black already on the tower.
#   blender -b V7/anim_c.blend --python patch_v7d.py -- V7/anim_d.blend V7/anim_b_overlays.json  (re-render 1866-1894, post as usual)
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene; cam = sc.camera; Xc = 300.0; FPS = 30
def F(t): return int(round(t * 30)) + 1
OUT_CUT = 62.57
for owner in (cam, cam.data):
    if owner.animation_data and owner.animation_data.action:
        for fc in owner.animation_data.action.fcurves:
            for kp in [k for k in fc.keyframe_points if int(round(k.co.x)) in (F(62.5), F(OUT_CUT))]: fc.keyframe_points.remove(kp)
def key(f, loc, tgt, lens):
    sc.frame_set(f - 1); prev = cam.rotation_euler.copy()
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
key(F(OUT_CUT - 1 / FPS), Vector((4.4, -11.0, 2.4)), Vector((-0.3, 0, 3.0)), 28)
key(F(OUT_CUT), Vector((Xc + 1.2, -6.0, 1.9)), Vector((Xc + 0.1, 0, 0.9)), 30)
for owner in (cam, cam.data):
    for fc in owner.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            if F(62.43) <= kp.co.x < F(OUT_CUT): kp.interpolation = 'CONSTANT' if kp.co.x == F(OUT_CUT - 1 / FPS) else 'BEZIER'
bpy.context.view_layer.update()
if len(argv) > 1:
    OV = json.load(open(argv[1])); n = 0
    OV.setdefault('flash', []).append([OUT_CUT - 1 / FPS, 1.0, 0.25, [0, 0, 0], 0.2])
    for sg in OV['signs']:
        if 'frames' not in sg or not any(k in sg for k in ('a', 'b', 'at')): continue
        for fr in range(F(62.1), F(63.2) + 1):
            if str(fr) not in sg['frames']: continue
            sc.frame_set(fr); d = {}
            for k in ('a', 'b', 'at'):
                if k in sg:
                    v = world_to_camera_view(sc, cam, Vector(sg[k])); d[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
            sg['frames'][str(fr)] = d; n += 1
    json.dump(OV, open(argv[1], 'w')); print('signs re-tracked', n)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED', argv[0])
