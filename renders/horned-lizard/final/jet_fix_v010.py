# v010 (aadi: "the blood goes inside the body of the hawk and comes back to its face"): during the jet the hawk reaches
# its head down and forward to her (neck +3 cm forward, -6 cm down, eased in/out with the jet pose weight), so the STRAIGHT
# eye-to-face stream runs through open air. Everything else in v009 stays. The 300 jet drops are re-keyed on the new line.
# blender -b gates/g5_v009/film.blend --python jet_fix_v010.py -- --save gates/g5_v010/film.blend
import bpy, sys, math
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; FPS = 30
fm = (sc.render.frame_map_old, sc.render.frame_map_new); sc.render.frame_map_old = sc.render.frame_map_new = 1   # 30 fps key frames
F = lambda t: int(round(t * FPS)) + 1
sm = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else x * x * (3 - 2 * x)
J0, J1 = 63.95, 66.4
def jw(t): return sm((t - (J0 - 0.6)) / 0.45) * (1 - sm((t - (J1 + 0.5)) / 0.5))
NX, NZ = 0.03, 0.06
hk = bpy.data.objects['hawk_root']; N = bpy.data.objects['hawk_neck']; cam = bpy.data.objects['cam']
liz = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith('lizard')][0]
EYES = [o for o in liz.children_recursive if o.type == 'MESH' and o.name.startswith('lizard_eye')]
NS = set(N.children_recursive)
BODY = [o for o in hk.children_recursive if o.type == 'MESH' and o not in NS and not o.hide_render]
print('neck anim:', [ (fc.data_path, fc.array_index) for fc in (N.animation_data.action.fcurves if N.animation_data and N.animation_data.action else [])])
def face(f): sc.frame_set(f); return N.matrix_world @ Vector((0.075, 0.0, 0.030))
def eye(f):
    fc_ = face(f); return min((e.matrix_world.translation.copy() for e in EYES), key=lambda p: (p - fc_).length)   # copy: matrix_world vectors are live views
fa, fb = F(J0 - 0.6) - 1, F(J1 + 1.0) + 1
OLD = {f: (eye(f), face(f)) for f in range(fa, fb + 12)}
# 1. key the neck reach
NL0 = N.location.copy()
for f in range(fa - 1, fb + 2):
    sc.frame_set(f); w = jw((f - 1) / FPS); hd = hk.matrix_world.to_euler().z
    wd = Vector((math.cos(hd), math.sin(hd), 0.0)) * NX * w + Vector((0, 0, -NZ * w))
    N.location = NL0 + N.parent.matrix_world.to_3x3().inverted() @ wd; N.keyframe_insert('location', frame=f)
for fc in N.animation_data.action.fcurves:
    if fc.data_path == 'location':
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
NEW = {f: (eye(f), face(f)) for f in OLD}
# 2. re-key the jet drops on the new straight line (same jitter, same timing)
drops = [o for o in bpy.data.objects if o.name == 'blood' or o.name.startswith('blood.')]
nd = 0
for d in drops:
    act = d.animation_data.action; loc = [act.fcurves.find('location', index=i) for i in range(3)]
    if not loc[0]: continue
    fr = sorted({int(round(kp.co.x)) for kp in loc[0].keyframe_points}); f0 = fr[0]; tf = len(fr) - 1
    if tf < 1 or f0 not in OLD: continue
    for k, f in enumerate(fr):
        (e0, a0), (e1, a1) = OLD[f], NEW[f]; u = k / tf
        delta = e1.lerp(a1, u) - e0.lerp(a0, u)
        for i in range(3):
            kp = [p for p in loc[i].keyframe_points if int(round(p.co.x)) == f][0]; kp.co.y += delta[i]; kp.handle_left.y += delta[i]; kp.handle_right.y += delta[i]
        rf = [act.fcurves.find('rotation_euler', index=i) for i in range(3)]
        if all(rf):                                             # turn each drop by the change of the line's direction
            kps = [[p for p in rf[i].keyframe_points if int(round(p.co.x)) == f][0] for i in range(3)]
            old = Euler([kp.co.y for kp in kps]); q = (a0 - e0).rotation_difference(a1 - e1)
            new = (q.to_matrix() @ old.to_matrix()).to_euler('XYZ', old)
            if d.name == 'blood.100' and k == 0: print('DBG f', f, 'old dir', tuple(round(v, 3) for v in (a0 - e0)), 'new dir', tuple(round(v, 3) for v in (a1 - e1)), 'rot', tuple(round(v, 3) for v in old), '->', tuple(round(v, 3) for v in new))
            for i in range(3):
                dd = new[i] - kps[i].co.y; kps[i].co.y += dd; kps[i].handle_left.y += dd; kps[i].handle_right.y += dd
    nd += 1
print('JETFIX re-keyed %d drops' % nd)
# 3. check every jet frame: the stream vs the body (ray hits, clearance), and from the camera
bad = []; mn = 9.0; hid = 0
for f in range(F(J0), F(J1) + 9):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); e, a = NEW[f][0], NEW[f][1]
    e = min((x.matrix_world.translation for x in EYES), key=lambda p: (p - a).length); a = N.matrix_world @ Vector((0.075, 0.0, 0.030))
    pts = [e.lerp(a, k / 12) for k in range(13)]; cp = cam.matrix_world.translation; h = 0; hd_ = set()
    for o in BODY:
        try: bvh = BVHTree.FromObject(o.evaluated_get(dg), dg)
        except Exception: continue
        mi = o.matrix_world.inverted()
        for k in range(2, 11):
            r = bvh.find_nearest(mi @ pts[k])
            if r[0] is not None: mn = min(mn, (o.matrix_world @ r[0] - pts[k]).length)
        for k in range(12):
            q0, q1 = mi @ pts[k], mi @ pts[k + 1]; dv = q1 - q0
            if bvh.ray_cast(q0, dv.normalized(), dv.length)[0] is not None: h += 1
        for k in range(1, 12):
            q0 = mi @ cp; dv = mi @ pts[k] - q0
            if bvh.ray_cast(q0, dv.normalized(), dv.length * 0.98)[0] is not None: hd_.add(k)
    hid += len(hd_)
    if h: bad.append(f)
print('JETFIX CHECK %d frames: frames with body hits %s, min clearance %.4f m, stream points hidden from camera %d' % (F(J1) + 9 - F(J0), bad, mn, hid))
sc.render.frame_map_old, sc.render.frame_map_new = fm; sc.frame_set(sc.frame_start)
if '--save' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--save') + 1]); print('JETFIX SAVED')
