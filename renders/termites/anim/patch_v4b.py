# Termite animatic v004b (on the built v004 blend): the cutaway queen close-up at 142.5-143.6 s is seen from the front-left,
# so her face, eyes and legs read (straight on she was a white sausage).
#   blender -b V4/anim.blend --python patch_v4b.py -- V4/anim.blend V4/anim_overlays.json   (then re-render 4250-4340, post as usual)
#   (the overlays json is re-projected in place for the signs in that window)
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene; cam = sc.camera; Xc = 300.0
def F(t): return int(round(t * 30)) + 1
for t, loc, tgt in ((142.5, (Xc - 0.35, -0.95, 0.32), (Xc + 0.12, 0, 0.02)), (143.6, (Xc - 0.22, -0.85, 0.3), (Xc + 0.14, 0, 0.02))):
    f = F(t); sc.frame_set(f); prev = cam.rotation_euler.copy()
    loc = Vector(loc); q = (Vector(tgt) - loc).to_track_quat('-Z', 'Y')
    cam.location = loc; cam.rotation_euler = q.to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
if len(argv) > 1:
    OV = json.load(open(argv[1])); n = 0
    for sg in OV['signs']:
        if not (sg['t0'] < 144.4 and sg['t1'] > 142.0) or not any(k in sg for k in ('a', 'b', 'at')) or 'frames' not in sg: continue
        for f in range(F(sg['t0']) - 1, F(sg['t1']) + 1):
            t = (f - 1) / 30
            if not (sg['t0'] - 0.01 <= t <= sg['t1']): continue
            sc.frame_set(f); d = {}
            for k in ('a', 'b', 'at'):
                if k in sg:
                    v = world_to_camera_view(sc, cam, Vector(sg[k])); d[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
            sg['frames'][str(f)] = d
        n += 1
    json.dump(OV, open(argv[1], 'w')); print('REPROJECTED', n, 'signs', flush=True)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED V4B', argv[0], flush=True)
