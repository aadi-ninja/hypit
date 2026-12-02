# r5d: the aim leans to the goat later so the leopard stays in frame to 4.5 s.
# r5 chase camera (1.0-5.46 s): continues exactly from the accepted frame-60 camera, eases in behind the leopard as both
# break, then cranes up and round to face the wall as she bounds up it, keeping both in frame (to ~4.5 s) with the camera
# yaw rate held under ~20 deg/s; lands on the shot camera by 5.46 s.   blender -b film_p.blend --python climbcam_r5.py -- [save]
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
for f in range(A - 30, B + 31): sc.frame_set(f); P[f] = (mum.matrix_world.translation.copy(), cat.matrix_world.translation.copy())
def avg(f, k, i): return sum((P[j][i] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
c0, g0 = ev(CC, A - 1), ev(TC, A - 1)            # the accepted frame-60 camera (untouched)
def az(v): return math.degrees(math.atan2(v.y, v.x)) % 360
def focus(f):
    t = (f - 1) / 60; G = avg(f, 8, 0); L = avg(f, 12, 1)
    wf = 0.5 + 0.4 * sm((t - 4.45) / 0.65) + 0.1 * sm((t - 4.8) / 0.4)
    return L.lerp(G, wf) + V3((0, 0, 0.35))
fA = focus(A); AZ0 = az(c0 - fA); D0 = (c0 - fA).xy.length; H0 = c0.z - fA.z
AZ1 = 236.0; AZ2 = 266.0                                  # behind the leopard (it runs ENE), then square to the wall
raw = {}
for f in range(A, B + 1):
    t = (f - 1) / 60; fc = focus(f)
    a = AZ0 + (AZ1 - AZ0) * sm((t - 1.0) / 1.8) + (AZ2 - AZ1) * sm((t - 2.8) / 2.2)
    d = D0 + (5.0 - D0) * sm((t - 1.0) / 1.2) + (4.2 - 5.0) * sm((t - 4.4) / 0.8)
    h = H0 + (0.8 - H0) * sm((t - 1.0) / 1.2) + 0.3 * sm((t - 2.4) / 1.6)
    cpos = fc + V3((math.cos(math.radians(a)) * d, math.sin(math.radians(a)) * d, h))
    e = sm((t - 5.1) / 0.36)                               # hand over to the shot camera
    fc = g0.lerp(fc, sm((t - 1.0) / 0.5))                  # the aim eases off the accepted frame-60 aim
    raw[f] = (cpos.lerp(ev(CC, f), e), fc.lerp(ev(TC, f), e))
K = {}
for f in range(A, B + 1):
    k = min(10, f - A, B - f); K[f] = tuple(sum((raw[j][i] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1) for i in (0, 1))
# yaw rate cap: never turn faster than 20 deg/s (aim rotated about the camera, pitch kept)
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
    pts = [w2c(sc, cam, r.matrix_world @ b.head) for b in r.pose.bones]; return sum(1 for p in pts if 0 < p.x < 1 and 0 < p.y < 1 and p.z > 0) / len(pts)
prev = None; worst = 0.0; low = []
for f in range(A - 2, B + 1):
    sc.frame_set(f); fw = cam.matrix_world.to_3x3() @ V3((0, 0, -1)); y = math.degrees(math.atan2(fw.y, fw.x))
    if prev is not None: worst = max(worst, abs((y - prev + 180) % 360 - 180) * 60)
    prev = y; t = (f - 1) / 60
    if t <= 4.5 and f % 3 == 0:
        gi, li = inframe(mum), inframe(cat)
        if gi < 0.9 or li < 0.6: low.append((round(t, 2), round(gi, 2), round(li, 2)))
print('CLIMBCAM max yaw %.1f deg/s; frames with goat<90%% or leopard<60%% in frame (to 4.5 s): %d %s' % (worst, len(low), low[:8]))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
