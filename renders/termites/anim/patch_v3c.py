# Termite animatic v003c (on top of v003b): at 80.57 s the cut-set sky key and the outside sky key were on the same frame,
# so the camera slid 300 m across the empty world for 0.8 s (frames 2392-2417). Put the cut sky key on the frame before.
#   blender -b V3/anim.blend --python patch_v3c.py -- V3/anim.blend   (then re-render 2386-2420)
import bpy, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene; cam = sc.camera
FS = 2418                                   # F(80.57) = outside sky key
loc = Vector((300 - 1.4, -12.6, 2.6)); tgt = loc + Vector((0, 0.02, 10))
sc.frame_set(2389); prev = cam.rotation_euler.copy()
e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', prev)
cam.location = loc; cam.rotation_euler = e
cam.keyframe_insert('location', frame=FS - 1); cam.keyframe_insert('rotation_euler', frame=FS - 1)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        if int(round(kp.co.x)) == FS - 1: kp.interpolation = 'CONSTANT'
    fc.update()
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED C', argv[0], flush=True)
