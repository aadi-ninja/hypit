# r5 check: body speed per frame (world) 1.15-5.3 s, landing times on each hold, hoof gap at each touch-down, the stop
# window 5.8-7.24 s, planted-hoof slide 1.1-8.5 s, camera continuity at 1.0 s.
import bpy, json
from mathutils import Vector as V3
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera
def F(t): return int(round(t * 60)) + 1
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
mum, cat = O['mum_rig'], O['leopard_rig']
def spd(r, a, b):
    out = []; prev = None
    for f in range(F(a), F(b)):
        sc.frame_set(f); p = r.matrix_world.translation.copy()
        if prev is not None: out.append(round((p - prev).length * 60, 2))
        prev = p
    return out
g = spd(mum, 1.15, 5.3); l = spd(cat, 1.15, 3.6); hold = spd(mum, 5.8, 7.24)
def gz(p, dg):
    o = p + V3((0, 0, 0.3))
    for _ in range(25):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'mist', 'cloud', 'dust')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
H = [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad')]
touch = []
for t in (2.06, 2.08, 2.68, 2.70, 3.30, 3.32, 3.92, 3.94, 4.54, 4.56, 5.30, 5.34):
    sc.frame_set(F(t)); dg = bpy.context.evaluated_depsgraph_get(); gaps = []
    for h in H:
        q = min((h.matrix_world @ v.co for v in list(h.data.vertices)[::20]), key=lambda v: v.z); gg = gz(q, dg); gaps.append(round((q.z - gg) * 100, 1) if gg is not None else None)
    touch.append((t, gaps))
last = {}; bad = []
for f in range(F(1.1), F(8.5)):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for h in H:
        q = min((h.matrix_world @ v.co for v in list(h.data.vertices)[::20]), key=lambda v: v.z); gg = gz(q, dg)
        on = gg is not None and q.z - gg < 0.015
        if on and last.get(h.name) is not None:
            d = (q - last[h.name]).xy.length
            if d > 0.01: bad.append((round((f - 1) / 60, 2), h.parent_bone, round(d * 100, 1)))
        last[h.name] = q.copy() if on else None
cams = []
for f in (59, 60, 61, 62):
    sc.frame_set(f); cams.append([round(x, 3) for x in cam.matrix_world.translation])
print('CHECKR5', json.dumps(dict(goat_min=min(g), goat_mean=round(sum(g) / len(g), 2), goat_by_0_25s=g[::15], leopard_min=min(l), leopard_mean=round(sum(l) / len(l), 2),
      touchdown_hoof_gaps_cm=touch, hold_max_speed=max(hold), slide_frames_over_1cm=len(bad), worst_slides=sorted(bad, key=lambda b: -b[2])[:6], cam_59_62=cams)))
