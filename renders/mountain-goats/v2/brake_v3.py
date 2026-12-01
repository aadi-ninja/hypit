# Dewclaw brake (shots 15-17, 28.16-35.22 s): the hind fetlocks drop and the hooves rock back onto the heel, so both
# dewclaws dig INTO the slab (about 3 mm deep) while the hoof stays planted. Per sampled frame and per hind leg, search
# the hock lowering (IK target z) and the hoof tilt (hp bone) for the best contact, smooth it, key it.
#   blender -b film.blend --python brake_v3.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
dg = bpy.context.evaluated_depsgraph_get()
def gz(p):
    o = p + V3((0, 0, 0.3))
    for _ in range(30):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
T0, T1 = 28.16, 35.22; A, B = F(T0), F(T1)
LEGS = {}
for ln, foot, cannon in (('HL', 'hpL', 'hmL'), ('HR', 'hpR', 'hmR')):      # the hind legs carry the brake (and the close-ups)
    ik = O['mum_ik_' + ln]; hp = mum.pose.bones[foot]
    hoof = [o for o in mum.children if o.name.startswith('mum_hoof') and o.parent_bone == foot and not o.name.startswith('mum_hoof_pad')][0]
    pad = O.get(hoof.get('pad', ''))
    dews = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == cannon]
    LEGS[ln] = (ik, hp, hoof, pad, dews)
def fc_of(idb, path, i):
    for fc in idb.animation_data.action.fcurves:
        if fc.data_path == path and fc.array_index == i: return fc
def pts_of(o, n=40):
    vs = o.data.vertices; st = max(1, len(vs) // n); return [o.matrix_world @ vs[i].co for i in range(0, len(vs), st)]
def lows(o, k=12):
    P = pts_of(o, 200); P.sort(key=lambda p: p.z); return P[:k]
def cost(sd):
    ik, hp, hoof, pad, dews = LEGS[sd]; bpy.context.view_layer.update()
    dl = [p for d in dews for p in lows(d, 6)]; dgap = min((p.z - (gz(p) or -9)) for p in dl)
    hl = lows(hoof, 10) + (lows(pad, 6) if pad else []); hg = [(p.z - (gz(p) or -9)) for p in hl]
    pen = max(0.0, -min(hg)); hgap = max(0.0, min(hg))
    return abs(dgap + 0.003) * 10 + max(0, pen - 0.005) * 25 + max(0, hgap - 0.008) * 12, dgap, min(hg)
def meas(sd):
    ik, hp, hoof, pad, dews = LEGS[sd]; bpy.context.view_layer.update()
    dl = [p for d in dews for p in lows(d, 6)]; dgap = min((p.z - (gz(p) or -9)) for p in dl) if dl else 0.0
    hl = lows(hoof, 10) + (lows(pad, 6) if pad else []); hmin = min((p.z - (gz(p) or -9)) for p in hl)
    return dgap, hmin
SIGN = {}
sc.frame_set(F(31.0))
for sd in LEGS:                                   # which way of the hoof bone lifts the toe (once per leg)
    ik, hp, hoof, pad, dews = LEGS[sd]; r0 = hp.rotation_euler.x
    hp.rotation_euler.x = r0 + 0.3; a = meas(sd)[1]; hp.rotation_euler.x = r0 - 0.3; b = meas(sd)[1]; hp.rotation_euler.x = r0
    SIGN[sd] = 1 if a > b else -1
best = {sd: {} for sd in LEGS}
for f in range(A, B + 1, 6):
    sc.frame_set(f)
    for sd in LEGS:
        ik, hp, hoof, pad, dews = LEGS[sd]; z0 = ik.location.z; r0 = hp.rotation_euler.x
        dgap, hmin = meas(sd)
        if dgap > 0.20 or hmin > 0.20: best[sd][f] = (0, 0.0, 0.0, dgap, hmin); continue      # leg lifted on purpose (or over a drop): leave it
        d = max(-0.12, min(0.16, dgap + 0.003)); ik.location.z = z0 - d
        dg2, hm2 = meas(sd); th = 0.0
        for _ in range(3):                         # tilt the toe up until the hoof is not buried (> 5 mm)
            if hm2 >= -0.005: break
            th += SIGN[sd] * min(0.9, math.asin(min(1.0, (-hm2 + 0.002) / 0.06)))
            hp.rotation_euler.x = r0 + th; dg2, hm2 = meas(sd)
        ik.location.z = z0; hp.rotation_euler.x = r0
        best[sd][f] = (0, d, th, dg2, hm2)
def interp(sd, f, i):
    ks = sorted(best[sd]); lo = max([k for k in ks if k <= f] or [ks[0]]); hi = min([k for k in ks if k >= f] or [ks[-1]])
    if hi == lo: return best[sd][lo][i]
    w = (f - lo) / (hi - lo); return best[sd][lo][i] * (1 - w) + best[sd][hi][i] * w
for sd in LEGS:
    ik, hp, hoof, pad, dews = LEGS[sd]
    fz = fc_of(ik, 'location', 2); fr = fc_of(mum, 'pose.bones["%s"].rotation_euler' % hp.name, 0)
    vals = {}
    for f in range(A, B + 1):
        t = (f - 1) / 60; e = sm((t - T0) / 0.35) * sm((T1 - t) / 0.35)
        k = 4; d_ = sum(interp(sd, g, 1) for g in range(f - k, f + k + 1)) / (2 * k + 1); b_ = sum(interp(sd, g, 2) for g in range(f - k, f + k + 1)) / (2 * k + 1)
        vals[f] = (fz.evaluate(f) - d_ * e, fr.evaluate(f) + b_ * e)
    for f, (z, r) in vals.items():
        fz.keyframe_points.insert(f, z, options={'REPLACE', 'FAST'}); fr.keyframe_points.insert(f, r, options={'REPLACE', 'FAST'})
    fz.update(); fr.update()
for f in range(A, B + 1, 24):
    sc.frame_set(f); s = 'BRAKE %.2fs' % ((f - 1) / 60)
    for sd in LEGS: dgap, hmin = meas(sd); s += '  %s dew %+.3f hoof %+.3f' % (sd, dgap, hmin)
    print(s)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
