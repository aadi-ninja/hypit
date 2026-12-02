# r4 chase check: goat and leopard body speed per frame (world), the stop window 5.8-7.24 s, planted-hoof slide 4.0-8.5 s.
import bpy, json
from mathutils import Vector as V3
sc = bpy.context.scene; O = bpy.data.objects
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
g = spd(mum, 1.5, 5.7); l = spd(cat, 1.45, 4.75); hold = spd(mum, 5.8, 7.24); after = spd(mum, 7.24, 8.45)
sc.frame_set(F(5.8)); p0 = mum.matrix_world.translation.copy(); sc.frame_set(F(7.24)); p1 = mum.matrix_world.translation.copy()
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
last = {}; bad = []
for f in range(F(1.3), F(8.5)):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for h in H:
        q = min((h.matrix_world @ v.co for v in list(h.data.vertices)[::20]), key=lambda v: v.z); gg = gz(q, dg)
        on = gg is not None and q.z - gg < 0.015
        if on and last.get(h.name) is not None:
            d = (q - last[h.name]).xy.length
            if d > 0.01: bad.append((round((f - 1) / 60, 2), h.parent_bone, round(d * 100, 1)))
        last[h.name] = q.copy() if on else None
print('CHECKR4', json.dumps(dict(goat_sprint_peak=max(g), goat_sprint_mean=round(sum(g[:171]) / 171, 2), goat_min_1_5_to_4_3=min(g[:168]), goat_min_1_5_to_5_7=min(g), goat_speed_4_2_to_5_4=g[::4], leopard_peak=max(l), leopard_mean=round(sum(l) / len(l), 2), leopard_min=min(l),
      hold_max_speed=max(hold), hold_drift_m=round((p1 - p0).length, 3), moves_after_7_24=max(after), slide_frames_over_1cm=len(bad), worst_slides=sorted(bad, key=lambda b: -b[2])[:6])))
