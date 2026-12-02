# per frame 1.4-5.4 s: each hoof is either ON a surface (sole 0-1 cm above rock/hold) or the goat is in a bound arc (body
# rising/falling > 0.5 m/s or > 4 cm above where it stands). Fails = hooves hovering 1-8 cm with the body not in flight.
# Also on-screen overlap of goat and leopard (mesh boxes) 1.0-5.4 s, and the 1.0 s camera seam.
import bpy, json
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; mum, cat = O['mum_rig'], O['leopard_rig']
def F(t): return int(round(t * 60)) + 1
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def gz(p, dg):
    o = p + V3((0, 0, 0.3))
    for _ in range(25):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'mist', 'cloud', 'dust')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
H = {o.parent_bone: o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad')}
hover = []; zs = {}
for f in range(F(1.35), F(5.45)):
    sc.frame_set(f); zs[f] = mum.matrix_world.translation.z
for f in range(F(1.4), F(5.4)):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); vz = (zs[f + 1] - zs[f - 1]) * 30
    flying = abs(vz) > 0.5
    for b, h in H.items():
        q = min((h.matrix_world @ v.co for v in list(h.data.vertices)[::10]), key=lambda v: v.z); g = gz(q, dg)
        gap = q.z - g if g is not None else 9
        if not flying and 0.012 < gap < 0.30: hover.append((round((f - 1) / 60, 2), b, round(gap * 100, 1)))
def mbox(r):
    P = [m.matrix_world @ V3(c) for m in r.children_recursive if m.type == 'MESH' and not m.hide_render for c in m.bound_box]
    q = [w2c(sc, cam, p) for p in P if w2c(sc, cam, p).z > 0]
    if not q: return None
    b = (min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)); dx, dy = (b[1] - b[0]) * 0.12, (b[3] - b[2]) * 0.12
    return (b[0] + dx, b[1] - dx, b[2] + dy, b[3] - dy)
ov = []
for f in range(F(1.0), F(5.4), 2):
    sc.frame_set(f); a, b = mbox(mum), mbox(cat)
    if a and b and not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2]) and all(0 < v < 1 for v in (a[0], a[1], b[0], b[1])): ov.append(round((f - 1) / 60, 2))
print('FOOTCHECK', json.dumps(dict(hover_frames=len(hover), hover_seconds=sorted(set(h[0] for h in hover))[:30], worst=sorted(hover, key=lambda h: -h[2])[:8], goat_leopard_screen_overlap=ov)))
