# Termite final v008b (on the built 60 fps blend anim60.blend), from the full-film glitch scan:
#  1. 0:55.78-0:55.87 the camera came out of the wall tunnel THROUGH the aardvark (2 flat grey frames). Now the shot opens
#     straight on the 56.0 s framing (out of the tunnel's black frame), pulled back a little and pushing in to it.
#  2. 0:56.2 a grass stalk swept across the bottom of the frame right at the lens. Every grass blade island that comes within
#     1.6 m of the camera and is in frame on any frame of 55.67-59.7 s is removed (the v008 pass only cleared the aardvark box).
#   blender -b anim60.blend --python patch_v8b.py -- anim60b.blend      then re-render frames 3335-3590 and re-post/mux
import bpy, sys, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene; cam = sc.camera; cd = cam.data
assert sc.render.fps == 60
def F60(t): return 2 * (int(round(t * 30)) + 1) - 1
f_sw, f_56 = F60(55.67), F60(56.0)                  # 3341, 3361
act = cam.animation_data.action; dact = cd.animation_data.action
sc.frame_set(f_56); loc56 = cam.location.copy(); rot56 = cam.rotation_euler.copy(); lens56 = cd.lens
# where is the aardvark? keep the new start pose clear of it
avb = bpy.data.objects['aardvark_body']
sc.frame_set(f_56); d56 = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
start = loc56 - d56 * 0.35                            # 35 cm further back along the same view, same angle
for fc in list(act.fcurves) + list(dact.fcurves):
    for kp in [k for k in fc.keyframe_points if f_sw <= k.co.x < f_56]: fc.keyframe_points.remove(kp)
cam.location = start; cam.rotation_euler = rot56
cam.keyframe_insert('location', frame=f_sw); cam.keyframe_insert('rotation_euler', frame=f_sw)
cd.lens = lens56; cd.keyframe_insert('lens', frame=f_sw)
for fc in list(act.fcurves) + list(dact.fcurves):
    for k in fc.keyframe_points:
        if int(round(k.co.x)) == f_sw - 2: k.interpolation = 'CONSTANT'      # the black tunnel frame holds, then jumps
        if int(round(k.co.x)) == f_sw: k.interpolation = 'BEZIER'
    fc.update()
# check: the aardvark's box never contains the camera on 3335-3400
bad = []
for f in range(f_sw - 6, f_56 + 40):
    sc.frame_set(f); inv = avb.matrix_world.inverted(); p = inv @ cam.matrix_world.translation
    mn = Vector([min(c[i] for c in avb.bound_box) for i in range(3)]); mx = Vector([max(c[i] for c in avb.bound_box) for i in range(3)])
    if all(mn[i] - 0.05 <= p[i] <= mx[i] + 0.05 for i in range(3)): bad.append(f)
print('CAMERA INSIDE AARDVARK BOX on frames:', bad, flush=True)
# 2. grass at the lens
fr = list(range(f_sw, F60(59.7), 2)); poses = []
for f in fr:
    sc.frame_set(f); poses.append((f, cam.matrix_world.translation.copy()))
killed = 0
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('drygrass')]:
    mw = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    near = {}
    lo = Vector([min(cp[i] for f, cp in poses) - 2.2 for i in range(3)]); hi = Vector([max(cp[i] for f, cp in poses) + 2.2 for i in range(3)])
    for fc in bm.faces:
        c = mw @ fc.calc_center_median()
        if not all(lo[i] <= c[i] <= hi[i] for i in range(3)): continue
        hits = [f for f, cp in poses if (c - cp).length < 2.2]
        if hits: near[fc.index] = hits
    if not near: bm.free(); continue
    seen = set(); kill = []
    for fi in near:
        if fi in seen: continue
        isl = []; stack = [bm.faces[fi]]; seen.add(fi)
        while stack:
            g = stack.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); stack.append(h)
        vs = [mw @ v.co for v in {v for g in isl for v in g.verts}]
        frames = sorted({f for g in isl for f in near.get(g.index, [])})
        hit = False
        for f in frames:
            sc.frame_set(f); cp = cam.matrix_world.translation
            for w in vs:
                if (w - cp).length > 1.6: continue
                v = world_to_camera_view(sc, cam, w)
                if v.z > 0 and -0.05 <= v.x <= 1.05 and -0.05 <= v.y <= 1.05: hit = True; break
            if hit: break
        if hit: kill.extend(isl)
    if kill:
        bmesh.ops.delete(bm, geom=list(set(kill)), context='FACES'); bm.to_mesh(o.data); killed += len(set(kill))
    bm.free()
print('LENS GRASS removed', killed, 'faces', flush=True)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED', argv[0], flush=True)
