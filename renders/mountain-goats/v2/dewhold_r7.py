# r7 (critic): the dewclaw shot (shot 16, 30.32-33.78 s) followed her leg and swung. Now ONE slow eased glide with a fixed
# viewing direction (no turning at all) from the shot's own opening framing to its own closing framing (the braking front
# hooves and dewclaws on the slab), at the same distance. The glides in from
# shot 15 and out to shot 17 are re-made to meet it (same eased glide + small arc).
#   blender -b film_sq.blend --python dewhold_r7.py -- [save]      (run after steadycam_r6.py --range 28.16-35.22)
import bpy, sys, math, json, os
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def fcs(a): return sorted([c for c in a.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
CC, TC = fcs(cam.animation_data.action), fcs(tgt.animation_data.action)
def ev(C, f): return V3([c.evaluate(f) for c in C])
meta = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))); TS = meta['shot_t']; GL = meta['glide']
si = [i for i, t in enumerate(TS) if abs(t - 30.32) < 0.02][0]
a = F(TS[si] + GL[si - 1]); b = F(TS[si + 1] - GL[si])
b15 = F(TS[si] - GL[si - 1]); a17 = F(TS[si + 1] + GL[si])
DW = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.type == 'MESH']
sc.frame_set(F(31.5)); _ref = mum.matrix_world.translation + V3((0, -2, 0))
DW = [min(DW, key=lambda o: (o.matrix_world.translation - _ref).length)]          # the camera-side dewclaw the shot is about (as the build's dew())
pts = {}
for f in range(a, b + 1, 2):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    pts[f] = [o.matrix_world @ v.co for o in DW for v in list(o.data.vertices)[::3]]
TA, TB = ev(TC, a), ev(TC, b)                                       # the shot's own framing at its start and end (steadied r6 aim)
dA, dB = ev(TC, a) - ev(CC, a), ev(TC, b) - ev(CC, b)
def Tf(f): return TA.lerp(TB, sm((f - a) / max(1, b - a)))
fm = (a + b) // 2; dirv = (dA.normalized() + dB.normalized()).normalized(); d0 = (dA.length + dB.length) / 2
def ok(d):
    for f, v in pts.items():
        cam.location = Tf(f) - dirv * d; tgt.location = Tf(f); bpy.context.view_layer.update()
        for p in v[::4]:
            q = w2c(sc, cam, p)
            if not (0.15 < q.x < 0.85 and 0.3 < q.y < 0.85 and q.z > 0): return False
    return True
d = d0
cE, tE = ev(CC, b15), ev(TC, b15); cS, tS = ev(CC, a17), ev(TC, a17); C0, C1 = TA - dirv * d, TB - dirv * d
new = {}
for f in range(a, b + 1): new[f] = (Tf(f) - dirv * d, Tf(f))
for f0, f1, c0, t0, c1, t1 in ((b15, a, cE, tE, C0, TA), (b, a17, C1, TB, cS, tS)):
    for f in range(f0 + 1, f1):
        w = sm((f - f0) / (f1 - f0)); dist = (c1 - c0).length
        new[f] = (c0.lerp(c1, w) + V3((0, 0, 1)) * 0.06 * min(dist, 20) * math.sin(math.pi * w), t0.lerp(t1, w))
for f, (c, g) in new.items():
    for i, cc in enumerate(CC): cc.keyframe_points.insert(f, c[i], options={'REPLACE', 'FAST'})
    for i, cc in enumerate(TC): cc.keyframe_points.insert(f, g[i], options={'REPLACE', 'FAST'})
for c in CC + TC:
    for k in c.keyframe_points:
        if b15 <= k.co.x <= a17: k.interpolation = 'LINEAR'
    c.update()
print('DEWHOLD shot %d one eased glide %.2f-%.2f s (%.2f m, fixed direction, no turn) at %.2f m (was %.2f m, following the leg); glides %.2f-%.2f and %.2f-%.2f re-made' % (
    si + 1, (a - 1) / 60, (b - 1) / 60, (TB - TA).length, d, d0, (b15 - 1) / 60, (a - 1) / 60, (b - 1) / 60, (a17 - 1) / 60))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
