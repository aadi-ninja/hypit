# r6 opening chase camera (1.0-5.46 s), owner's ground-only chase: continues exactly from the accepted frame-60 camera,
# cranes up and back to a raised camera that keeps ONE heading (north, toward the cliff): it backs away as she runs the out
# leg at it, and on the run home it rides square behind the leopard, looking over it at her; aim goat-weighted, yaw <= 20
# deg/s (no swinging); glides to the shot camera on
# her at the two-finger lip by 5.46 s.   blender -b film_p.blend --python chasecam_r6.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target
mum, cat = O['mum_rig'], O['leopard_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def fcs(a): return sorted([c for c in a.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
CC, TC = fcs(cam.animation_data.action), fcs(tgt.animation_data.action)
def ev(C, f): return V3([c.evaluate(f) for c in C])
A, B = F(1.0), F(5.46)
P = {}
for f in range(A - 40, B + 41): sc.frame_set(f); P[f] = (mum.matrix_world.translation.copy(), cat.matrix_world.translation.copy())
def avg(f, k, fn): return sum((fn(P[j]) for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
c0, g0 = ev(CC, A - 1), ev(TC, A - 1)            # the accepted frame-60 camera (untouched)
cB, gB = ev(CC, B), ev(TC, B)                    # the shot camera on her at the lip
raw = {}
for f in range(A, B + 1):
    t = (f - 1) / 60
    Gs = avg(f, 24, lambda p: p[0]); Ls = avg(f, 24, lambda p: p[1]); C = (Gs + Ls) / 2
    wb = sm((t - 3.0) / 0.7)                                         # on the run home: square behind the leopard
    x = C.x + (Ls.x - C.x) * wb
    wl = sm((t - 3.3) / 0.5)                                         # r7: the run home: lower and closer behind the leopard (ground rushing past)
    y = min(Gs.y, Ls.y) - (3.6 - 1.3 * wl); z = max(Gs.z, Ls.z) + 3.0 - 1.1 * wl
    x = x - 0.75 * wl                                                # a touch to the leopard's outside so she stays clear of it ahead
    z = z + 1.6 * sm((t - 1.25) / 0.4) * (1 - sm((t - 2.1) / 0.45))   # higher while she runs at it: the leopard reads above her, never on her
    G = avg(f, 8, lambda p: p[0] * 0.6 + p[1] * 0.4) + V3((0, 0, 0.3))
    c = c0.lerp(V3((x, y, z)), sm((t - 1.0) / 0.5)); g = g0.lerp(G, sm((t - 1.0) / 0.5))
    w = sm((t - 4.25) / 1.21); c = c.lerp(cB, w); g = g.lerp(gB, w)
    raw[f] = (c, g)
K = {}
for f in range(A, B + 1):
    k = min(10, f - A, B - f); K[f] = tuple(sum((raw[j][i] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1) for i in (0, 1))
prev = None
for f in range(A, B + 1):
    c, g = K[f]; v = g - c; yaw = math.atan2(v.y, v.x)
    if prev is not None:
        dy = (yaw - prev + math.pi) % (2 * math.pi) - math.pi; lim = math.radians(20.0) / 60
        if abs(dy) > lim: yaw = prev + math.copysign(lim, dy); r = v.xy.length; K[f] = (c, c + V3((math.cos(yaw) * r, math.sin(yaw) * r, v.z)))
    prev = yaw
for f, (c, g) in K.items():
    for i, cc in enumerate(CC): cc.keyframe_points.insert(f, c[i], options={'REPLACE', 'FAST'})
    for i, cc in enumerate(TC): cc.keyframe_points.insert(f, g[i], options={'REPLACE', 'FAST'})
for c in CC + TC: c.update()
def inframe(r):
    pts = [w2c(sc, cam, r.matrix_world @ b.head) for b in r.pose.bones]; return sum(1 for p in pts if 0.02 < p.x < 0.98 and 0.02 < p.y < 0.98 and p.z > 0) / len(pts), pts
def box(pts): xs = [p.x for p in pts]; ys = [p.y for p in pts]; return min(xs), max(xs), min(ys), max(ys)
prev = None; worst = 0.0; low = []; ovl = []
for f in range(A - 2, B + 1):
    sc.frame_set(f); fw = cam.matrix_world.to_3x3() @ V3((0, 0, -1)); y = math.degrees(math.atan2(fw.y, fw.x))
    if prev is not None: worst = max(worst, abs((y - prev + 180) % 360 - 180) * 60)
    prev = y; t = (f - 1) / 60
    if 1.3 <= t <= 5.3 and f % 3 == 0:
        (gi, gp), (li, lp) = inframe(mum), inframe(cat)
        if gi < 0.9 or (li < 0.6 and t < 4.8): low.append((round(t, 2), round(gi, 2), round(li, 2)))
        a, b = box(gp), box(lp); ox = min(a[1], b[1]) - max(a[0], b[0]); oy = min(a[3], b[3]) - max(a[2], b[2])
        if ox > 0 and oy > 0: ovl.append((round(t, 2), round(ox * oy / ((a[1] - a[0]) * (a[3] - a[2]) + 1e-9), 2)))
beh = []
for f in range(F(3.4), F(4.3), 6):
    sc.frame_set(f - 3); a_ = cat.matrix_world.translation.copy(); sc.frame_set(f + 3); v = cat.matrix_world.translation - a_; sc.frame_set(f); fw = cam.matrix_world.to_3x3() @ V3((0, 0, -1)); v.z = 0; fw.z = 0
    if v.length > 1e-3: beh.append(round(math.degrees(v.angle(fw)), 0))
print('BEHIND (cam heading vs leopard run, 3.4-4.3 s, deg)', beh)
print('CHASECAM6 max yaw %.1f deg/s; goat<90%%/leopard<60%% frames: %d %s; screen box overlaps: %d %s' % (worst, len(low), low[:10], len(ovl), ovl[:10]))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
