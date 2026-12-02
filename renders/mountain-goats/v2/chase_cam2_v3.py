# Opening chase, owner's note: ONE smooth camera from 1.35 s. Over the leopard's shoulder during the chase, then an eased glide
# to the goat on the first ledge, landing on the shot 2 camera by 5.46 s (where the glide into shot 3 begins).
#   blender -b film_patch.blend --python chase_cam2_v3.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; dg = bpy.context.evaluated_depsgraph_get()
mum = O['mum_rig']; cat = O['leopard_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pos(r): return r.matrix_world.translation.copy()
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
A, B = F(1.35), F(5.46); CH = F(4.66) + 25; ARC = float(sys.argv[sys.argv.index('--') + 1]) if len(sys.argv) > sys.argv.index('--') + 1 and sys.argv[sys.argv.index('--') + 1] != 'save' else 1.2
P = {}
for f in range(A - 60, B + 61): sc.frame_set(f); P[f] = (pos(cat), pos(mum))
def avg(f, k, i): return sum((P[j][i] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
start = (ev(ac, A), ev(at, A))
raw = {}
for f in range(A, B + 1):
    t = (f - 1) / 60; L_ = avg(f, 26, 0); G_ = avg(f, 6, 1)
    d = avg(f + 14, 30, 0) - avg(f - 14, 30, 0); d.z = 0
    fl = d.normalized() if d.length > 0.05 else V3((1, 0, 0)); sl = V3((-fl.y, fl.x, 0))
    behind = (L_ - fl * 2.7 + V3((0, 0, 1.25)) - sl * 0.15, L_.lerp(G_, 0.45) + V3((0, 0, 0.25)))
    bf = max(f, CH); base = (ev(ac, bf), ev(at, bf)); base = (base[0], base[1].lerp(G_ + V3((0, 0, 0.3)), 0.5))
    w0 = sm((t - 1.35) / 0.3); w1 = sm((t - 4.3) / 1.2)
    c = start[0].lerp(behind[0], w0).lerp(base[0], w1) + V3((0, 0, ARC * math.sin(math.pi * w1))); g = start[1].lerp(behind[1], w0).lerp(base[1], w1)
    if t > 5.1: e = sm((t - 5.1) / 0.36); c = c.lerp(ev(ac, f), e); g = g.lerp(ev(at, f), e)      # land exactly on the shot 2 camera
    raw[f] = (c, g)
K = {}
for f in range(A, B + 1):            # centred moving average (no lag), window shrinks at the ends so they stay pinned
    k = min(18, f - A, B - f)
    K[f] = tuple(sum((raw[j][i] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1) for i in (0, 1))
for f, (c, g) in K.items():
    cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
def vis(r):
    pts = [r.matrix_world @ b.head for b in r.pose.bones]; return sum(1 for p in pts if 0 <= w2c(sc, cam, p).x <= 1 and 0 <= w2c(sc, cam, p).y <= 1) / len(pts)
BODY = [o for r in (mum, cat) for o in r.children_recursive if o.type == 'MESH' and not o.hide_render]
def bodyd(c):
    m = 9
    for o in BODY:
        ok, loc, n, i = o.closest_point_on_mesh(o.matrix_world.inverted() @ c)
        if ok: m = min(m, ((o.matrix_world @ loc) - c).length)
    return m
def clear(c):
    m = bodyd(c)
    for d in (V3((1, 0, 0)), V3((-1, 0, 0)), V3((0, 1, 0)), V3((0, -1, 0)), V3((0, 0, 1)), V3((0, 0, -1))):
        h = sc.ray_cast(dg, c, d, distance=9)
        if h[0]: m = min(m, (h[1] - c).length)
    return m
prev = None; worst = 0
for f in range(A - 6, B + 7):
    sc.frame_set(f); dg.update(); c = cam.matrix_world.translation.copy(); fw = cam.matrix_world.to_3x3() @ V3((0, 0, -1))
    if prev is not None: worst = max(worst, math.degrees(fw.angle(prev[1])) )
    prev = (c, fw)
    if (f - A) % 12 == 0:
        print('CAM %.2fs goat %3d%% leo %3d%% clear %.2f m  ang/frame %.2f' % ((f - 1) / 60, vis(mum) * 100, vis(cat) * 100, clear(c), worst)); worst = 0
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
