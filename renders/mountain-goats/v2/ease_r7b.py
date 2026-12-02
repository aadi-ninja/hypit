# r7b (critic): (1) the camera pull-back out of the 6.85-7.24 hold started with a jolt (its acceleration jumped at 7.24).
# The first 0.6 s of the move is re-timed by g(u) = 3u^3 - 2u^4 (zero speed AND zero acceleration at 7.24, same value and
# speed as the old move at 7.84), so it eases out of the hold; nothing after 7.84 changes.
# (2) at 5.12-5.30 her hind hooves hung below the lip top, behind its left edge, as she came down (she is still in the air
# there, 20-50 cm short of the edge, so they cannot stand on it yet): the hind legs fold up so the hooves stay above the lip
# top until they reach it.
#   blender -b film_p.blend --python ease_r7b.py -- [save]
import bpy, sys
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def fcs(ob): return sorted([c for c in ob.animation_data.action.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
h1, e1 = F(7.24), F(7.84)
for ob in (cam, tgt):
    C = fcs(ob); old = {}
    for c in C: old[c.array_index] = c
    vals = {}
    for f in range(h1, e1 + 1):
        u = (f - h1) / (e1 - h1); g = 3 * u ** 3 - 2 * u ** 4; tf = h1 + (e1 - h1) * g
        vals[f] = [c.evaluate(tf) for c in C]
    for f, v in vals.items():
        for i, c in enumerate(C): c.keyframe_points.insert(f, v[i], options={'REPLACE', 'FAST'})
    for c in C: c.update()
steps = []; prev = None
for f in range(F(7.15), F(7.8)):
    sc.frame_set(f); p = cam.matrix_world.translation.copy()
    if prev is not None: steps.append(round((p - prev).length * 1000, 1))
    prev = p
print('EASE camera step per frame (mm) 7.15-7.8:', steps)
# (2) hind hooves onto the lip
dg = bpy.context.evaluated_depsgraph_get()
HO = {ln: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == b][0] for ln, b in (('HL', 'hpL'), ('HR', 'hpR'))}
IK = {ln: fcs(O['mum_ik_' + ln]) for ln in HO}
def sole(h): P = [h.matrix_world @ v.co for v in list(h.data.vertices)[::6]]; m = min(P, key=lambda p: p.z); c = sum(P, V3()) / len(P); return V3((c.x, c.y, m.z))
def rock_top(x, y, zref):
    o = V3((x, y, zref + 0.5))
    for _ in range(10):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=1.2)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(('mum', 'kid', 'leopard', 'wolf', 'goat2')) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'tuft', 'flower', 'grit', 'pebble', 'dust', 'mist', 'cloud')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z if abs(h[1].z - zref) < 0.25 else None
    return None
sc.frame_set(F(5.32)); zref = min(sole(HO[l]).z for l in HO)          # the lip top where she stands at 5.32
moved = []
for f in range(F(5.10), F(5.36) + 1):
    t = (f - 1) / 60; w = sm((t - 5.10) / 0.07) * (1 - sm((t - 5.30) / 0.06))
    if w <= 0: continue
    sc.frame_set(f)
    for ln, h in HO.items():
        s = sole(h); x = s.x
        while x < s.x + 0.5:
            z = rock_top(x, s.y, zref)
            if z is not None and rock_top(x - 0.04, s.y, zref) is not None: break
            x += 0.02
        if z is None: continue
        if s.x >= x - 0.01 or s.z >= z + 0.02: continue             # over the rock already, or already above its top
        d = V3((0, 0, z + 0.02 - s.z)) * w
        for k in range(3):
            c = IK[ln][k]; c.keyframe_points.insert(f, c.evaluate(f) + d[k], options={'REPLACE', 'FAST'})
        for c in IK[ln]: c.update()
        moved.append((round(t, 2), ln, round(d.length * 100, 1)))
for ln in HO:                                                          # soften the fold over +-4 frames (no flick)
    for c in IK[ln]:
        v = {f: c.evaluate(f) for f in range(F(5.0), F(5.5))}
        for f in range(F(5.08), F(5.4)): c.keyframe_points.insert(f, sum(v[j] for j in range(f - 4, f + 5)) / 9, options={'REPLACE', 'FAST'})
        c.update()
print('LIP hind hooves folded up above the lip top behind its edge (t, leg, cm):', moved)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
