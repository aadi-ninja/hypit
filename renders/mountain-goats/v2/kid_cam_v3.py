# Shots 31-32 (66.1-71.14 s): one camera that follows the kid (smoothed), side-on at eye level, then a gentle rise
# while the kid stays >= 1/4 of the frame height. Also reports shot 34's end.   blender -b film_patch.blend --python kid_cam_v3.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
a_ = sys.argv[sys.argv.index('--') + 1:]; KX = float([x for x in a_ if x != 'save'][0]) if [x for x in a_ if x != 'save'] else 0.18
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; dg = bpy.context.evaluated_depsgraph_get()
kid = O['kid_rig']; cat = O['leopard_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
T0, T1 = 66.1, 71.14; A, B = F(T0), F(T1)
P = {}
for f in range(A - 30, B + 31): sc.frame_set(f); P[f] = kid.matrix_world.translation.copy()
def avg(f, k): return sum((P[j] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
C0, G0 = V3((0.05, -1.4, 0.3)), V3((0.05, 0.2, 0.32))        # shot 31: side-on, eye level
C1, G1 = V3((-0.3, -1.3, -0.2)), V3((0.0, 0.3, 0.18))         # shot 32 start: a little below, the drop under her
C2, G2 = V3((-0.25, -1.25, 0.36)), V3((0.0, 0.3, 0.25))           # shot 32 end: risen to her level
SH = V3((KX, 0, 0))                                             # target slides ahead of her face: head keeps >= 8% margin
new = {}
for f in range(A, B + 1):
    t = (f - 1) / 60; k_ = avg(f, 24)
    if t < 68.2: c, g = C0, G0
    else: w = sm((t - 68.2) / 0.5); u = sm((t - 68.7) / 2.3); c = C0.lerp(C1, w).lerp(C2, u); g = G0.lerp(G1, w).lerp(G2, u)
    e = sm((t - T0) / 0.3) * sm((T1 - t) / 0.3)
    new[f] = (ev(ac, f).lerp(k_ + V3((c.x, c.y * 1.12, c.z)) + SH * 0.5, e), ev(at, f).lerp(k_ + g + SH, e))
if SAVE or True:
    for f, (c, g) in new.items():
        cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
# shot 34's end: hold on the leopard (no drift up onto empty ledges), then cut straight to the kid shot
H0, HC, H1 = F(74.72), F(74.72), F(76.4)
hc, hg = ev(ac, H0), ev(at, H0); hold = {}
for f in range(HC - 30, H1 + 31): sc.frame_set(f); P[f] = kid.matrix_world.translation.copy()
for f in range(H0, H1):
    if f < HC: continue                     # shot 34 itself is framed by nursery_cam_v3.py
    t = (f - 1) / 60; k_ = avg(f, 24); e = sm((76.4 - t) / 0.35)          # shot 35 follows the kid, then settles onto its own camera
    hold[f] = (ev(ac, f).lerp(k_ + V3((0.75, -1.5, 0.35)), e), ev(at, f).lerp(k_ + V3((0.2, 0.2, 0.0)), e))
for f, (c, g) in hold.items():
    cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
for fc in list(ac.fcurves) + list(at.fcurves):           # a clean cut: constant keys across the boundary
    for k in fc.keyframe_points:
        if H0 <= k.co.x < HC: k.interpolation = 'CONSTANT'
def meas(r):
    pts = [w2c(sc, cam, r.matrix_world @ b.head) for b in r.pose.bones]
    v = sum(1 for p in pts if 0 <= p.x <= 1 and 0 <= p.y <= 1) / len(pts); return v, max(p.y for p in pts) - min(p.y for p in pts)
def occl(r):
    c = cam.matrix_world.translation; n = 0; pts = [r.matrix_world @ b.head for b in r.pose.bones][::3]
    for p in pts:
        v = p - c; h = sc.ray_cast(dg, c, v.normalized(), distance=v.length - 0.1); n += h[0] and not h[4].name.startswith('kid')
    return n / len(pts)
def headm():
    hb = kid.pose.bones['head']; pts = [kid.matrix_world @ hb.head, kid.matrix_world @ hb.tail] + [kid.matrix_world @ b.tail for b in kid.pose.bones if b.name.startswith(('jaw', 'ear', 'horn', 'nose'))]
    pts += [o.matrix_world.translation for o in kid.children_recursive if o.name.startswith(('kid_eye',))]
    q = [w2c(sc, cam, p) for p in pts]; global HD; HD = (min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)); return min(min(p.x, 1 - p.x, p.y, 1 - p.y) for p in q)
mm = 9; worst = None
for f in range(F(66.4), F(70.85), 3):
    sc.frame_set(f); m_ = headm()
    if m_ < mm: mm = m_; worst = (f, HD)
print('HEAD MIN MARGIN %.3f (KX %.2f) at %.2fs  x[%.2f,%.2f] y[%.2f,%.2f]' % (mm, KX, (worst[0] - 1) / 60, *worst[1]))
for f in list(range(A, B + 1, 15)) + list(range(F(74.6), F(76.6), 9)):
    sc.frame_set(f); dg.update(); v, hgt = meas(kid); lv, _ = meas(cat)
    print('KID %.2fs vis %3d%% height %.2f occl %.2f | leo %3d%%' % ((f - 1) / 60, v * 100, hgt, occl(kid), lv * 100))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
