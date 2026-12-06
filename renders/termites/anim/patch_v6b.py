# Termite animatic v006b (on the built v006 blend at 6018190): the camera's trip from the egg chamber back up to the tunnel
# entrance (3.92-4.37 s) looked past the cut edge into the empty space in front of it. It now rises facing the cut face, over
# the edge, and down into the entrance. Same keys as anim.py at the next commit.
#   blender -b V6/anim.blend --python patch_v6b.py -- V6/anim_v6b.blend V6/anim_overlays.json   (then re-render frames 117-132, post as usual)
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene; cam = sc.camera; Xs = 1200.0; HOLE_S = Vector((Xs + 0.62, 0.0, 0.0))
def F(t): return int(round(t * 30)) + 1
for fc in cam.animation_data.action.fcurves:
    for kp in [k for k in fc.keyframe_points if int(round(k.co.x)) == F(4.27)]: fc.keyframe_points.remove(kp)
KEYS = ((4.12, Vector((Xs + 0.75, -1.6, -0.3)), Vector((Xs + 0.66, 0.0, -0.35))),
        (4.24, Vector((Xs + 0.62, -1.0, 0.55)), Vector((Xs + 0.62, 0.3, 0.0))),
        (4.32, HOLE_S + Vector((0.0, -0.15, 0.45)), HOLE_S))
for t, loc, tgt in KEYS:
    f = F(t); sc.frame_set(f - 1); prev = cam.rotation_euler.copy()
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
if len(argv) > 1:
    OV = json.load(open(argv[1])); n = 0
    for sg in OV['signs']:
        if not (sg['t0'] < 4.4 and sg['t1'] > 3.9) or not any(k in sg for k in ('a', 'b', 'at')) or 'frames' not in sg: continue
        for f in range(F(3.9), F(4.4) + 1):
            t = (f - 1) / 30
            if not (sg['t0'] - 0.01 <= t <= sg['t1']): continue
            sc.frame_set(f); d = {}
            for k in ('a', 'b', 'at'):
                if k in sg:
                    v = world_to_camera_view(sc, cam, Vector(sg[k])); d[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
            sg['frames'][str(f)] = d
        n += 1
    json.dump(OV, open(argv[1], 'w')); print('REPROJECTED', n, 'signs', flush=True)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED V6B', argv[0], flush=True)
