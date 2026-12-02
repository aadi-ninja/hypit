# r5: at every touch-down on a wall hold, all four hooves gather onto the hold (like real goats on a tiny hold): the IK
# targets are moved so each sole lands inside the hold footprint, on its top (eased in/out around the touch).
#   blender -b film_p.blend --python holdland_r5.py -- [save]
import bpy, sys, math
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
HO = sorted([o for o in O if o.name.startswith('facehold')], key=lambda o: min(v.co.x for v in o.data.vertices))
LANDS = [2.07, 2.69, 3.31, 3.93, 4.55]                       # touch-down on hold 0..4
LEG = {'FL': 'fpL', 'FR': 'fpR', 'HL': 'hpL', 'HR': 'hpR'}
OFF = {'FL': (0.035, 0.03), 'FR': (0.035, -0.03), 'HL': (-0.035, 0.03), 'HR': (-0.035, -0.03)}   # gathered, in the goat's frame
HOOF = {ln: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == b][0] for ln, b in LEG.items()}
FC = {ln: sorted([c for c in O['mum_ik_' + ln].animation_data.action.fcurves if c.data_path == 'location'], key=lambda c: c.array_index) for ln in LEG}
def sole(h): P = [h.matrix_world @ v.co for v in list(h.data.vertices)[::10]]; m = min(P, key=lambda p: p.z); c = sum(P, V3()) / len(P); return V3((c.x, c.y, m.z))
def top(o): W = [o.matrix_world @ V3(c) for c in o.bound_box]; return max(w.z for w in W)
res = []
for i, tl in enumerate(LANDS):
    hold = HO[i]; W_ = [hold.matrix_world @ v.co for v in hold.data.vertices]; ht = max(w.z for w in W_)     # mesh top (bound box includes the ink shell)
    TOPV = [w for w in W_ if w.z > ht - 0.02]; hc = sum(TOPV, V3()) / len(TOPV)          # centre of the shelf's top face
    _mum = O['mum_rig']; sc.frame_set(F(tl)); hc = V3((hc.x, _mum.matrix_world.translation.y, hc.z)) if abs(_mum.matrix_world.translation.y - hc.y) < 0.6 else hc   # under her body line
    fL = F(tl)
    for it in range(3):
        for f in range(fL - 11, fL + 12):
            w = 1.0 if abs(f - fL) <= 7 else max(0.0, 1 - (abs(f - fL) - 7) / 4.0); w = w * w * (3 - 2 * w)
            sc.frame_set(f); M = mum.matrix_world.to_3x3(); fw = M @ V3((1, 0, 0)); fw.z = 0; fw.normalize(); sd = V3((-fw.y, fw.x, 0))
            for ln in LEG:
                s = sole(HOOF[ln]); want = V3((hc.x, hc.y, ht)) + fw * OFF[ln][0] + sd * OFF[ln][1]
                d = (want - s) * w
                if it > 0: d = V3((d.x, d.y, d.z)) * 1.0
                for k in range(3):
                    c = FC[ln][k]; c.keyframe_points.insert(f, c.evaluate(f) + d[k], options={'REPLACE', 'FAST'})
            for ln in LEG:
                for c in FC[ln]: c.update()
    sc.frame_set(fL); gaps = []
    for ln in LEG:
        s = sole(HOOF[ln]); gaps.append((ln, round((s.z - ht) * 100, 1), round(((s - hc).xy.length) * 100, 1)))
    res.append((tl, gaps))
print('HOLDLAND (time, [(leg, sole-to-top cm, off-centre cm)])', res)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
