# Termite animatic v007c (on the built anim_b blend at 3603825), same key as anim.py at the next commit: the opening push-in
# reached the dark chamber 10 frames before the swap (it read as diving through a hole). A key at 4.27 s holds the push on the
# queen's face so only the last 3 frames before the 4.4 s swap go dark.
#   blender -b V7/anim_b.blend --python patch_v7c.py -- V7/anim_c.blend V7/anim_b_overlays.json   (re-render frames 117-133, post as usual)
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene; cam = sc.camera; Xs = 1200.0
def F(t): return int(round(t * 30)) + 1
NPUSH = Vector((Xs + 2.45, -0.25 - 0.03, -1.95))
f = F(4.27); loc = Vector((Xs + 2.19, -1.55, -1.89))
sc.frame_set(f - 1); prev = cam.rotation_euler.copy()
cam.location = loc; cam.rotation_euler = (NPUSH - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', prev)
cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
cam.data.lens = 31.0; cam.data.keyframe_insert('lens', frame=f)
bpy.context.view_layer.update()
if len(argv) > 1:
    OV = json.load(open(argv[1])); n = 0
    for sg in OV['signs']:
        if not (sg['t0'] < 4.4 and sg['t1'] > 3.9) or 'frames' not in sg or not any(k in sg for k in ('a', 'b', 'at')): continue
        for fr in range(F(3.9), F(4.4) + 1):
            if str(fr) not in sg['frames']: continue
            sc.frame_set(fr); d = {}
            for k in ('a', 'b', 'at'):
                if k in sg:
                    v = world_to_camera_view(sc, cam, Vector(sg[k])); d[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
            sg['frames'][str(fr)] = d; n += 1
    json.dump(OV, open(argv[1], 'w')); print('signs re-tracked', n)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED', argv[0])
