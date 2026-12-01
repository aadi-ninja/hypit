# Shot 12 (20.16-23.72 s), "a soft, rubbery pad": an UNDER angle. A low camera looks up at the sole while the hoof is
# lifted, then follows it down as it presses onto the rock (never below the rock). The pad squashes on contact
# (shape key driven by the real sole-to-rock gap).   blender -b film.blend --python pad_cam_v3.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2'); dg = bpy.context.evaluated_depsgraph_get()
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def gz(p):
    o = p + V3((0, 0, 0.3))
    for _ in range(30):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=2.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
hoof = [o for o in mum.children if o.name.startswith('mum_hoof') and o.parent_bone == 'fpR' and not o.name.startswith('mum_hoof_pad')][0]
pad = O[hoof['pad']]
def padc():
    W = [pad.matrix_world @ V3(c) for c in pad.bound_box]; c = sum(W, V3()) / 8; return V3((c.x, c.y, min(w.z for w in W)))
T0, T1 = 20.16, 23.72; A, B = F(T0), F(T1)
P = {}; Z = {}
for f in range(A - 12, B + 13):
    sc.frame_set(f); P[f] = padc(); Z[f] = gz(P[f])
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a, f): return V3([fc.evaluate(f) for fc in a.fcurves if fc.data_path == 'location'][:3])
fwd = (mum.matrix_world.to_3x3() @ V3((1, 0, 0))); fwd.z = 0; fwd.normalize(); side = V3((fwd.y, -fwd.x, 0))     # side: toward the camera (-y)
new = {}
for f in range(A, B + 1):
    t = (f - 1) / 60; k = 10; p = sum((P[j] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
    rock = Z[f] if Z[f] is not None else p.z - 0.15
    c = p + fwd * 0.075 + side * 0.075 + V3((0, 0, -0.075))
    c.z = max(c.z, rock + 0.022)                                       # never under the rock: as the hoof lands we drop to the ground line
    g = p + V3((0, 0, 0.004))
    e = sm((t - T0) / 0.3) * sm((T1 - t) / 0.3)
    new[f] = (ev(ac, f).lerp(c, e), ev(at, f).lerp(g, e))
K = {}
for f in range(A, B + 1):                                              # light smoothing, ends pinned
    k = min(6, f - A, B - f); K[f] = tuple(sum((new[j][i] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1) for i in (0, 1))
for f, (c, g) in K.items():
    cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
# pad squash from the real contact (all four of mum's hooves, whole film: the pad always flattens under weight)
for h in [o for o in mum.children if o.get('pad')]:
    po = O[h['pad']]; kb = po.data.shape_keys.key_blocks['squash']; prev = None
    for f in range(1, sc.frame_end + 1, 2):
        sc.frame_set(f); W = [po.matrix_world @ V3(c) for c in po.bound_box]; lo = min(w.z for w in W); c = sum(W, V3()) / 8
        gzz = gz(V3((c.x, c.y, lo))); gap = lo - gzz if gzz is not None else 1.0
        v = round(max(0.0, min(1.0, 1 - (gap + 0.002) / 0.010)), 2)
        if v != prev: kb.value = v; kb.keyframe_insert('value', frame=f); prev = v
for f in range(A, B + 1, 15):
    sc.frame_set(f); q = w2c(sc, cam, padc()); kb = pad.data.shape_keys.key_blocks['squash']
    print('PAD %.2fs x %.2f y %.2f  cam-above-rock %.3f  squash %.2f' % ((f - 1) / 60, q.x, q.y, cam.matrix_world.translation.z - (Z[f] or -9), kb.value))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
