# Dewclaw brake, redo (shots 15-17, 28.16-35.22 s), coordinator review: legs stay NORMAL, hooves flat on the slab, the
# two dewclaws just above the heel dig ~3 mm into the rock, no round holds on the slab, a clean steady side-on low camera
# on the hind lower leg, scrape lines + grit from the dewclaw contact.
#   blender -b film_d.blend --python dewbrake2_v3.py -- [save]          (needs orig_brake.json next to the blend)
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector as V3, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']; cam = sc.camera; tgt = cam.constraints[0].target
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
T0, T1 = 28.16, 35.22; A, B = F(T0), F(T1)
def dg(): return bpy.context.evaluated_depsgraph_get()
def gz(p, skip_holds=False):
    o = p + V3((0, 0, 0.3)); d_ = dg()
    for _ in range(30):
        h = sc.ray_cast(d_, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
def fc(idb, path, i):
    for c in idb.animation_data.action.fcurves:
        if c.data_path == path and c.array_index == i: return c
# 1. undo the first brake pass (it buried hooves and tilted them pads-up): restore the original leg keys
orig = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'orig_brake.json')))
for ln in ('HL', 'HR', 'FL', 'FR'):
    c = fc(O['mum_ik_' + ln], 'location', 2)
    for i, v in enumerate(orig['ik_' + ln]): c.keyframe_points.insert(A + i, v, options={'REPLACE', 'FAST'})
    c.update()
for b in ('hpL', 'hpR', 'fpL', 'fpR'):
    c = fc(mum, 'pose.bones["%s"].rotation_euler' % b, 0)
    for i, v in enumerate(orig['rot_' + b]): c.keyframe_points.insert(A + i, v, options={'REPLACE', 'FAST'})
    c.update()
# 2. no round holds on the braking slab
gone = 0
for f in range(A, B + 1, 30):
    sc.frame_set(f); p = mum.matrix_world.translation
    for o in [o for o in O if o.name.startswith('hold')]:
        if (o.location - p).xy.length < 0.9: bpy.data.objects.remove(o); gone += 1
print('HOLDS REMOVED', gone)
DEW = {sd: [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hm' + sd] for sd in 'LR'}
LEG = {sd: (O['mum_ik_H' + sd], mum.pose.bones['hm' + sd], mum.pose.bones['hp' + sd],
            [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == 'hp' + sd][0]) for sd in 'LR'}
def lows(o, k):
    vs = o.data.vertices; st = max(1, len(vs) // 200); P = [o.matrix_world @ vs[i].co for i in range(0, len(vs), st)]; P.sort(key=lambda p: p.z); return P[:k]
def meas(sd):
    ik, hm, hp, hoof = LEG[sd]; bpy.context.view_layer.update()
    hl = lows(hoof, 12); pad = O.get(hoof.get('pad', ''))
    if pad: hl += lows(pad, 6)
    hg = [p.z - (gz(p) or -9) for p in hl]; dl = [p for o in DEW[sd] for p in lows(o, 5)]
    dgap = min(p.z - (gz(p) or -9) for p in dl); return min(hg), max(hg) - min(hg), dgap
# 4. per leg: plant the hoof flat (IK target height) and rock the cannon back (pastern flexes) until the dewclaws touch
SOL = {sd: {} for sd in 'LR'}
for f in range(A, B + 1, 12):
    sc.frame_set(f)
    for sd in 'LR':
        ik, hm, hp, hoof = LEG[sd]; z0 = ik.location.z; r0 = hm.rotation_euler.x; p0 = hp.rotation_euler.x
        hmin, spread, dgap = meas(sd)
        if hmin > 0.15: SOL[sd][f] = (0.0, 0.0); continue                       # leg lifted / over a drop: leave it
        best = None
        for a in (-0.4, -0.2, 0.0, 0.2, 0.4):
            hm.rotation_euler.x = r0 + a; hp.rotation_euler.x = p0 - a; ik.location.z = z0
            h1, s1, d1 = meas(sd); d = h1 + 0.001; ik.location.z = z0 - d
            h2, s2, d2 = meas(sd)
            c = abs(d2 + 0.003) * 10 + abs(h2) * 20 + s2 * 2 + 0.05 * abs(a)
            if best is None or c < best[0]: best = (c, a, d, d2, h2)
        hm.rotation_euler.x = r0; hp.rotation_euler.x = p0; ik.location.z = z0
        SOL[sd][f] = (best[1], best[2])
def interp(sd, f, i):
    ks = sorted(SOL[sd]); lo = max([k for k in ks if k <= f] or [ks[0]]); hi = min([k for k in ks if k >= f] or [ks[-1]])
    return SOL[sd][lo][i] if hi == lo else SOL[sd][lo][i] + (SOL[sd][hi][i] - SOL[sd][lo][i]) * (f - lo) / (hi - lo)
for sd in 'LR':
    ik, hm, hp, hoof = LEG[sd]; cz = fc(ik, 'location', 2); cm = fc(mum, 'pose.bones["hm%s"].rotation_euler' % sd, 0); cp = fc(mum, 'pose.bones["hp%s"].rotation_euler' % sd, 0)
    V = {}
    for f in range(A, B + 1):
        t = (f - 1) / 60; e = sm((t - T0) / 0.35) * sm((T1 - t) / 0.35); k = 5
        a = sum(interp(sd, g, 0) for g in range(f - k, f + k + 1)) / (2 * k + 1); d = sum(interp(sd, g, 1) for g in range(f - k, f + k + 1)) / (2 * k + 1)
        V[f] = (cz.evaluate(f) - d * e, cm.evaluate(f) + a * e, cp.evaluate(f) - a * e)
    for f, (z, r, q) in V.items():
        cz.keyframe_points.insert(f, z, options={'REPLACE', 'FAST'}); cm.keyframe_points.insert(f, r, options={'REPLACE', 'FAST'}); cp.keyframe_points.insert(f, q, options={'REPLACE', 'FAST'})
    for c in (cz, cm, cp): c.update()
# 6. scrape lines + grit behind the HL dewclaws while she slides (30.32-33.0)
for o in [o for o in O if o.name.startswith('scrape')]: bpy.data.objects.remove(o)
path = []
for f in range(F(30.32), F(33.0) + 1, 3):
    sc.frame_set(f); bpy.context.view_layer.update(); lw = min((p for o in DEW['L'] for p in lows(o, 3)), key=lambda p: p.z); g = gz(lw)
    if g is not None and lw.z - g < 0.012: path.append((f, V3((lw.x, lw.y, g + 0.002))))
mat = bpy.data.materials.get('scrape') or bpy.data.materials.new('scrape')
for i in range(len(path) - 1):
    (f0, a), (f1, b) = path[i], path[i + 1]
    if (b - a).length > 0.2: continue
    side = (b - a).cross(V3((0, 0, 1))); side = side.normalized() * 0.006 if side.length > 1e-6 else V3((0, 0.006, 0))
    for off in (-1.6, 1.6):                        # two grooves: one per dewclaw
        me = bpy.data.meshes.new('scrape'); vv = [a + side * (off - 0.5), a + side * (off + 0.5), b + side * (off + 0.5), b + side * (off - 0.5)]
        me.from_pydata(vv, [], [(0, 1, 2, 3)]); me.materials.append(mat); o = bpy.data.objects.new('scrape', me); sc.collection.objects.link(o); o['kind'] = 'fx'
        o.visible_shadow = False; o.hide_render = o.hide_viewport = True; o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
        o.hide_render = o.hide_viewport = False; o.keyframe_insert('hide_render', frame=f1); o.keyframe_insert('hide_viewport', frame=f1)
        o.hide_render = o.hide_viewport = True; o.keyframe_insert('hide_render', frame=F(36.0)); o.keyframe_insert('hide_viewport', frame=F(36.0))
grits = [o for o in O if o.name.startswith('grit')]; random.seed(3)
for k, o in enumerate(grits):
    if not path: break
    f0, p0 = path[min(len(path) - 1, (k * len(path)) // max(1, len(grits)))]; vx, vy, vz = random.uniform(-0.35, -0.15), random.uniform(-0.12, 0.12), random.uniform(0.35, 0.7)
    for i in range(0, 50, 2):
        tt = i / 60; o.location = p0 + V3((vx * tt, vy * tt, vz * tt - 4.9 * tt * tt)); o.keyframe_insert('location', frame=f0 + i)
    o.location = (0, -40, -300); o.keyframe_insert('location', frame=f0 - 1); o.keyframe_insert('location', frame=f0 + 52)
print('SCRAPES', len(path), 'contact points;', len(grits), 'grit')
# 7. camera: a clean, steady, slightly low side-on close-up of the hind lower leg (HL), heavily smoothed
HL = DEW['L']; P = {}
for f in range(A - 40, B + 41):
    sc.frame_set(f); pts = [o.matrix_world @ v.co for o in HL for v in o.data.vertices]; P[f] = sum(pts, V3()) / len(pts)
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a_, f): return V3([c.evaluate(f) for c in a_.fcurves if c.data_path == 'location'][:3])
sc.frame_set(F(31.5)); fw = mum.matrix_world.to_3x3() @ V3((1, 0, 0)); fw.z = 0; fw.normalize(); side = V3((fw.y, -fw.x, 0))     # toward the open (-y) side
def camfor(f):
    k = 30; p = sum((P[j] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
    return p + side * 0.62 + fw * 0.06 + V3((0, 0, 0.07)), p + V3((0, 0, 0.035))
K = {}
for f in range(A, B + 1):
    t = (f - 1) / 60; e = sm((t - T0) / 0.3) * sm((T1 - t) / 0.3); c, g = camfor(f)
    K[f] = (ev(ac, f).lerp(c, e), ev(at, f).lerp(g, e))
for f, (c, g) in K.items():
    cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
occ = 0; n = 0
for f in range(A, B + 1, 12):
    sc.frame_set(f); bpy.context.view_layer.update(); c = cam.matrix_world.translation; s = 'DEW2 %.2fs' % ((f - 1) / 60)
    for sd in 'LR':
        hmin, spread, dgap = meas(sd); s += '  H%s hoof %+.3f tilt %.3f dew %+.3f' % (sd, hmin, spread, dgap)
    for o in HL:
        q = sum((o.matrix_world @ v_.co for v_ in o.data.vertices), V3()) / len(o.data.vertices); v = q - c; h = sc.ray_cast(dg(), c, v.normalized(), distance=v.length - 0.01); n += 1
        if h[0] and not h[4].name.startswith('mum_dewclaw'): occ += 1
        pp = w2c(sc, cam, q); s += '  px %.2f,%.2f' % (pp.x, pp.y)
    print(s)
print('OCCLUDED %.2f' % (occ / max(n, 1)))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
