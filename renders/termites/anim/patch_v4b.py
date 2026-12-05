# Termite animatic v004b (on the built v004 blend): the cutaway queen close-up at 142.5-143.6 s is seen from the front-left,
# so her face, eyes and legs read (straight on she was a white sausage).
#   blender -b V4/anim.blend --python patch_v4b.py -- V4/anim.blend   (then re-render 4250-4340)
import bpy, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene; cam = sc.camera; Xc = 300.0
def F(t): return int(round(t * 30)) + 1
for t, loc, tgt in ((142.5, (Xc - 0.35, -0.95, 0.32), (Xc + 0.12, 0, 0.02)), (143.6, (Xc - 0.22, -0.85, 0.3), (Xc + 0.14, 0, 0.02))):
    f = F(t); sc.frame_set(f); prev = cam.rotation_euler.copy()
    loc = Vector(loc); q = (Vector(tgt) - loc).to_track_quat('-Z', 'Y')
    cam.location = loc; cam.rotation_euler = q.to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED V4B', argv[0], flush=True)
