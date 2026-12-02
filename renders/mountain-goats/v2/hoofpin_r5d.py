# r5d: front hooves reach the shelf tops at every landing (1.9-4.7 s). The front legs were fully stretched (IK targets
# far below an unreachable sole), so: lower the body at each landing by the measured front gap (+2.5 cm knee bend), put the
# front IK targets back onto the hold, then re-run holdland. Also lifts the body (and all 4 IK targets) clear of shelf 5
# at 4.98-5.00.   blender -b film_p.blend --python hoofpin_r5d.py -- [save]
import bpy, sys, os
from mathutils import Vector as V3
SAVE_D = "save" in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def fcs(ob): return sorted([c for c in ob.animation_data.action.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
RZ = fcs(mum)[2]; IK = {ln: fcs(O['mum_ik_' + ln]) for ln in ('FL', 'FR', 'HL', 'HR')}
HO = sorted([o for o in O if o.name.startswith('facehold')], key=lambda o: min(v.co.x for v in o.data.vertices))
HOOF = {ln: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == b][0] for ln, b in (('FL', 'fpL'), ('FR', 'fpR'))}
def sole_z(h): return min((h.matrix_world @ v.co).z for v in list(h.data.vertices)[::4])
LANDS = [2.07, 2.69, 3.31, 3.93, 4.55]
# bake body z and the IK targets per frame first, so new keys never bend the curve between sparse old keys
for c in [RZ] + [k for l in IK for k in IK[l]]:
    vals = {f: c.evaluate(f) for f in range(F(1.2), F(5.6) + 1)}
    for f, v in vals.items(): c.keyframe_points.insert(f, v, options={'REPLACE', 'FAST'})
    c.update()
def win(f, fL): w = 1.0 if abs(f - fL) <= 7 else max(0.0, 1 - (abs(f - fL) - 7) / 4.0); return w * w * (3 - 2 * w)
for i, tl in enumerate(LANDS):
    fL = F(tl); ht = max((HO[i].matrix_world @ v.co).z for v in HO[i].data.vertices)
    gaps = []
    for f in range(fL - 7, fL + 8):
        sc.frame_set(f); gaps.append(max(sole_z(HOOF[l]) - ht for l in HOOF))
    drop = max(0.0, max(gaps)) + 0.025
    for f in range(fL - 11, fL + 12):
        w = win(f, fL)
        if w <= 0: continue
        sc.frame_set(f); hold_xy = None
        RZ.keyframe_points.insert(f, RZ.evaluate(f) - drop * w, options={'REPLACE', 'FAST'})
    RZ.update()
    # front targets: pull back up from the unreachable depth (holdland pushed them down chasing the stretched leg)
    for f in range(fL - 11, fL + 12):
        w = win(f, fL)
        for ln in ('FL', 'FR'):
            c = IK[ln][2]; v = c.evaluate(f)
            if v < ht - 0.02: c.keyframe_points.insert(f, v + (ht - 0.01 - v) * w, options={'REPLACE', 'FAST'})
        for ln in ('FL', 'FR'): IK[ln][2].update()
    print('LAND', tl, 'front gap cm %.1f' % (max(gaps) * 100), 'drop cm %.1f' % (drop * 100))
# shelf 5: at 4.98-5.02 she drops past the shelf's outer (+x) side 3-9 cm off it -> slide her (and her feet) 12 cm
# further out in x over 4.80-5.20 (peak 4.93-5.07) so the body stays >= 10 cm clear
RX = fcs(mum)[0]
for c in [RX] + [IK[l][0] for l in IK]:
    vals = {f: c.evaluate(f) for f in range(F(4.6), F(5.4) + 1)}
    for f, v in vals.items():
        t = (f - 1) / 60; u = sm((t - 4.80) / 0.13) if t <= 4.93 else (1.0 if t <= 5.07 else sm((5.20 - t) / 0.13))
        c.keyframe_points.insert(f, v + 0.12 * u, options={'REPLACE', 'FAST'})
    c.update()
for c in [RZ] + [IK[l][2] for l in IK]: c.update()
sys.argv = [a for a in sys.argv if a != 'save']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'holdland_r5.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'holdland_r5.py')).read())
# clamp: no front sole below a shelf top it stands over (window edges, where the body comes down onto the hold)
SH = [(o, [o.matrix_world @ v.co for v in o.data.vertices]) for o in HO]
SH = [(max(w.z for w in W), min(w.x for w in W), max(w.x for w in W), min(w.y for w in W), max(w.y for w in W)) for o, W in SH]
nfix = 0
for _it in range(2):
 for f in range(F(1.85), F(4.8)):
    sc.frame_set(f)
    for l, h in HOOF.items():
        P = [h.matrix_world @ v.co for v in list(h.data.vertices)[::4]]; q = min(P, key=lambda v: v.z)
        for top, x0, x1, y0, y1 in SH:
            if x0 - 0.03 < q.x < x1 + 0.03 and y0 - 0.03 < q.y < y1 + 0.03 and -0.05 < q.z - top < 0.06:
                g = q.z - top
                want = 0.008 if g < 0.003 else (0.015 if g > 0.02 and abs(g) < 0.06 and False else None)
                if want is not None:
                    c = IK[l][2]; c.keyframe_points.insert(f, c.evaluate(f) + (want - g), options={'REPLACE', 'FAST'}); c.update(); nfix += 1
print('CLAMP front-hoof frames raised', nfix)
if SAVE_D: bpy.ops.wm.save_mainfile(); print("SAVED")
