# Per-frame refinement for the dewclaw hard check: for every braking frame whose claw gap is outside [-5, 0] mm, move the
# hock (IK target) by the error, keep the hoof flat (toe-up tilt if it would sink), then trim with the reach key; re-check.
import bpy, sys, math, json, os
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else r'C:/Users/Mohith Raj/Downloads/renders/hypit/renders/mountain-goats/v2', 'dewclaw_v3c.py')).read().split('# a. no round holds')[0], 'h', 'exec')) if False else None
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def dgr(): return bpy.context.evaluated_depsgraph_get()
def gz(p):
    o = p + V3((0, 0, 0.3)); d_ = dgr()
    for _ in range(30):
        h = sc.ray_cast(d_, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud', 'dust', 'groove')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
def fc(idb, path, i):
    for c in idb.animation_data.action.fcurves:
        if c.data_path == path and c.array_index == i: return c
def pts(o):
    d_ = dgr(); oe = o.evaluated_get(d_); me = oe.to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def low(o, k=1): P = pts(o); P.sort(key=lambda p: p.z); return P[:k]
HOOF = {sd: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == 'hp' + sd][0] for sd in 'LR'}
DEW = {sd: [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hm' + sd][0] for sd in 'LR'}
IK = {sd: O['mum_ik_H' + sd] for sd in 'LR'}; HP = {sd: mum.pose.bones['hp' + sd] for sd in 'LR'}
ikz = {sd: fc(IK[sd], 'location', 2) for sd in 'LR'}; hpr = {sd: fc(mum, 'pose.bones["hp%s"].rotation_euler' % sd, 0) for sd in 'LR'}
def hoofgap(sd): return min(p.z - (gz(p) or -9) for p in low(HOOF[sd], 10))
def dewgap(sd): p = low(DEW[sd])[0]; g = gz(p); return p.z - g if g is not None else 9.0
sc.frame_set(F(29.4)); SIGN = {}
for sd in 'LR':
    r0 = HP[sd].rotation_euler.x; HP[sd].rotation_euler.x = r0 + 0.3; bpy.context.view_layer.update(); a = hoofgap(sd)
    HP[sd].rotation_euler.x = r0 - 0.3; bpy.context.view_layer.update(); b = hoofgap(sd); HP[sd].rotation_euler.x = r0; SIGN[sd] = 1 if a > b else -1
A, B = F(28.16), F(35.22); RL = 0.010
rep = {}
for sd in 'LR':
    kb = DEW[sd].data.shape_keys.key_blocks['reach']; G = []
    for f in range(A, B + 1):
        sc.frame_set(f); bpy.context.view_layer.update(); hg = hoofgap(sd); g = dewgap(sd)
        if hg > 0.04 or g > 0.08: continue                       # leg off the slab (lifted / over the drop): not braking
        z = ikz[sd].evaluate(f); r = hpr[sd].evaluate(f); kv = kb.value
        for _ in range(4):
            if -0.005 <= g <= 0.0: break
            if abs(g + 0.0025) <= RL * 0.9 and abs(kv + (g + 0.0025) / RL) <= 1.0:
                kv = kv + (g + 0.0025) / RL; kb.value = kv
            else:
                z -= (g + 0.0025); IK[sd].location.z = z
                bpy.context.view_layer.update(); hg = hoofgap(sd)
                if hg < -0.004: r += SIGN[sd] * min(0.6, math.asin(min(1.0, (-hg + 0.001) / 0.06))); HP[sd].rotation_euler.x = r
            bpy.context.view_layer.update(); g = dewgap(sd)
        ikz[sd].keyframe_points.insert(f, z, options={'REPLACE', 'FAST'}); hpr[sd].keyframe_points.insert(f, r, options={'REPLACE', 'FAST'}); kb.keyframe_insert('value', frame=f)
        G.append((f, g))
    ikz[sd].update(); hpr[sd].update()
    # final verify (fresh evaluation from the keys)
    V = []
    for f, _ in G:
        sc.frame_set(f); bpy.context.view_layer.update(); V.append((f, dewgap(sd)))
    bad = [(f, g) for f, g in V if not (-0.005 <= g <= 0.0005)]
    rep['H' + sd] = dict(frames=len(V), min_mm=round(min(g for f, g in V) * 1000, 1), max_mm=round(max(g for f, g in V) * 1000, 1), out_of_range=len(bad),
                         worst=[(round((f - 1) / 60, 2), round(g * 1000, 1)) for f, g in sorted(bad, key=lambda x: -abs(x[1]))[:6]])
    for name, (a_, b_) in (('shot15', (28.16, 30.32)), ('shot16', (30.32, 33.78)), ('shot17', (33.78, 35.22))):
        gg = [g for f, g in V if F(a_) <= f < F(b_)]
        rep['H' + sd][name] = (round(min(gg) * 1000, 1), round(max(gg) * 1000, 1), len(gg)) if gg else None
print('DEWCHECK2', json.dumps(rep))
json.dump(rep, open(os.path.join(os.path.dirname(bpy.data.filepath), 'dewclaw_check.json'), 'w'), indent=1)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
