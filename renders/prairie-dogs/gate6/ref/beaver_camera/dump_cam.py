# Dump the beaver film's camera work (read-only; nothing is saved back).
# blender -b beaver_film_r6d.blend --python dump_cam.py -- OUT_DIR
import bpy, sys, json, math, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; fps = sc.render.fps / sc.render.fps_base
cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
markers = sorted([(m.frame, m.name, m.camera.name if m.camera else None) for m in sc.timeline_markers])
# characters: armatures / objects whose name hints an animal; used for subject distance + screen size
subj = [o for o in bpy.data.objects if o.type == 'ARMATURE']
info = dict(fps=fps, frame_start=sc.frame_start, frame_end=sc.frame_end, res=[sc.render.resolution_x, sc.render.resolution_y],
            cameras=[dict(name=c.name, lens=c.data.lens, sensor=c.data.sensor_width, type=c.data.type,
                          ortho=c.data.ortho_scale, dof=c.data.dof.use_dof, clip=[c.data.clip_start, c.data.clip_end]) for c in cams],
            markers=markers, subjects=[s.name for s in subj])
rows = []
from bpy_extras.object_utils import world_to_camera_view
for f in range(sc.frame_start, sc.frame_end + 1, 2):
    sc.frame_set(f); cam = sc.camera
    if cam is None: continue
    mw = cam.matrix_world; loc = mw.to_translation(); fwd = (mw.to_quaternion() @ Vector((0, 0, -1)))
    r = dict(f=f, t=round((f - 1) / fps, 3), cam=cam.name, lens=round(cam.data.lens, 2),
             loc=[round(v, 3) for v in loc], fwd=[round(v, 3) for v in fwd],
             tilt_deg=round(math.degrees(math.asin(max(-1, min(1, fwd.z)))), 1))
    vis = []
    for s in subj:
        p = s.matrix_world.to_translation(); v = world_to_camera_view(sc, cam, p)
        if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0:
            # rough on-screen height of the subject from its bounding box
            bb = [s.matrix_world @ Vector(c) for c in s.bound_box]; ys = [world_to_camera_view(sc, cam, b).y for b in bb]
            vis.append(dict(name=s.name, dist=round((p - loc).length, 2), x=round(v.x, 2), y=round(v.y, 2), h=round(max(ys) - min(ys), 3)))
    r['in_view'] = vis; rows.append(r)
json.dump(info, open(os.path.join(OUT, 'beaver_cam_info.json'), 'w'), indent=1)
json.dump(rows, open(os.path.join(OUT, 'beaver_cam_frames.json'), 'w'))
print('DUMPED', len(rows), 'rows', len(cams), 'cams', len(markers), 'markers', len(subj), 'subjects')
