# Shot 34 (72.96-74.72 s), "That's the nursery ledge": ease from the leopard up to the nursery ledge so the ledge, the kid
# on it and the 'nursery' anchor are clearly in frame from 73.45 s to the cut. Picks the closest clear camera.
#   blender -b film.blend --python nursery_cam_v3.py -- [save]
import bpy, sys, os, json, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; kid = O['kid_rig']
dg = bpy.context.evaluated_depsgraph_get()
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
meta = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))); NU = V3(meta['anchor_world']['nursery'])
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
T0, TH, T1 = 72.96, 73.45, 74.72; A, B = F(T0), F(T1) - 1
sc.frame_set(F(74.0)); K0 = kid.matrix_world.translation.copy(); mid = NU.lerp(K0 + V3((0, 0, 0.25)), 0.5)
def score(c, tg):
    cam.location = c; tgt.location = tg; bad = 0.0
    for f in range(F(TH), B, 8):
        sc.frame_set(f); cam.location = c; tgt.location = tg; dg.update()
        q = w2c(sc, cam, NU); bad += 0 if (0.1 < q.x < 0.9 and 0.1 < q.y < 0.9 and q.z > 0) else 5
        pts = [kid.matrix_world @ b.head for b in kid.pose.bones]
        qs = [w2c(sc, cam, p) for p in pts]; bad += sum(1 for p in qs if not (0.05 < p.x < 0.95 and 0.05 < p.y < 0.95)) / len(qs) * 4
        hgt = max(p.y for p in qs) - min(p.y for p in qs); bad += max(0, 0.10 - hgt) * 20
        for p in pts[::4] + [NU]:
            v = p - c; h = sc.ray_cast(dg, c, v.normalized(), distance=v.length - 0.12)
            if h[0] and not h[4].name.startswith('kid'): bad += 0.6
        up = sc.ray_cast(dg, c, V3((0, 0, 1)), distance=60)
        if up[0] and up[2].z > 0: bad += 10
    return bad
C = []
for dist in (2.4, 3.2, 4.2):
    for az in (-110, -90, -70, -50):
        for el in (5, 15, 28):
            a, e = math.radians(az), math.radians(el)
            C.append(mid + V3((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist)
S = sorted((score(c, mid), i) for i, c in enumerate(C)); print('NURSERY best', [(round(s, 1), tuple(round(x, 2) for x in C[i])) for s, i in S[:4]])
cbest = C[S[0][1]]
c0, g0 = ev(ac, A), ev(at, A)
for f in range(A, B + 1):
    t = (f - 1) / 60; w = sm((t - T0) / (TH - T0))
    c = c0.lerp(cbest, w) + V3((0, 0, 0.3 * math.sin(math.pi * w))); g = g0.lerp(mid, w)
    if t > TH: u = (t - TH) / (T1 - TH); c = cbest + (mid - cbest) * 0.06 * u          # slow push-in on the ledge
    cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
for a_ in (ac, at):                                                       # a clean cut into the kid shot at 74.72
    for fc in a_.fcurves:
        for k in fc.keyframe_points:
            if B - 1 <= k.co.x <= B: k.interpolation = 'CONSTANT'
for f in range(A, B + 1, 12):
    sc.frame_set(f); q = w2c(sc, cam, NU); pts = [w2c(sc, cam, kid.matrix_world @ b.head) for b in kid.pose.bones]
    print('NUR %.2fs anchor x %.2f y %.2f | kid in %3d%% height %.2f' % ((f - 1) / 60, q.x, q.y, 100 * sum(1 for p in pts if 0 < p.x < 1 and 0 < p.y < 1) / len(pts), max(p.y for p in pts) - min(p.y for p in pts)))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
