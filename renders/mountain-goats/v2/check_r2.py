# Round-2 checks on the rebuilt scene: meadow (57-61 s) 3D body gap + on-screen head/body box overlap + faces toward the
# camera; chase (1.9-7.6 s) body travel per frame, landing time on lip 1, planted-hoof slide.
import bpy, math, json
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera
def F(t): return int(round(t * 60)) + 1
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def box(pts):
    q = [w2c(sc, cam, p) for p in pts]; return min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)
def inter(a, b): return not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2])
def headpts(r):
    pb = r.pose.bones; M = r.matrix_world; P = [M @ pb['head'].head, M @ pb['head'].tail]
    if 'jaw' in pb: P += [M @ pb['jaw'].tail]
    c = sum(P, V3()) / len(P); return [c + (p - c) * 1.25 for p in P] + [c + V3((0, 0, 0.06)), c - V3((0, 0, 0.05))]
def bodypts(r): return [r.matrix_world @ b.head for b in r.pose.bones]
cat, wolf = O['leopard_rig'], O['wolf_rig']
res = dict(head_overlap=[], body_overlap=[], min_gap=9.0, faces=[])
def meshpts(r):
    out = []
    for m in r.children_recursive:
        if m.type == 'MESH': out += [m.matrix_world @ v.co for v in list(m.data.vertices)[::25]]
    return out
def onscr(b): return b[1] > 0 and b[0] < 1 and b[3] > 0 and b[2] < 1
for i_, f in enumerate(range(F(57.0), F(61.0), 3)):
    sc.frame_set(f); t = round((f - 1) / 60, 2)
    hc, hw = box(headpts(cat)), box(headpts(wolf)); bc, bw_ = box(bodypts(cat)), box(bodypts(wolf))
    vis = onscr(hc) and onscr(hw)
    if vis and (inter(hc, hw) or inter(hc, bw_) or inter(hw, bc)): res['head_overlap'].append(t)
    if vis and inter(bc, bw_): res['body_overlap'].append(t)
    if i_ % 3 == 0:
        a = meshpts(cat); b = meshpts(wolf); res['min_gap'] = min(res['min_gap'], min((x - y).length for x in a[::3] for y in b[::3]))
    if 58.0 <= t <= 59.6 and i_ % 4 == 0:
        fa = []
        for r in (cat, wolf):
            pb = r.pose.bones['head']; fwd = (r.matrix_world @ pb.tail - r.matrix_world @ pb.head).normalized(); to = (cam.matrix_world.translation - r.matrix_world @ pb.head).normalized()
            fa.append(round(math.degrees(fwd.angle(to))))
        res['faces'].append((t, fa))
mum = O['mum_rig']; prev = None; sp = []; land = None
H = [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad')]
lastp = {}; slide = 0.0; slide_t = None
dgr = bpy.context.evaluated_depsgraph_get()
def gz(p):
    o = p + V3((0, 0, 0.3))
    for _ in range(25):
        h = sc.ray_cast(dgr, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'mist', 'cloud', 'dust')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
for f in range(F(1.9), F(7.6)):
    sc.frame_set(f); p = mum.matrix_world.translation.copy(); t = (f - 1) / 60
    if prev is not None: sp.append((round(t, 2), round((p - prev).length * 60, 2)))
    prev = p
    if land is None and p.x > 2.15: land = round(t, 2)
    if f % 2 == 0:
        dgr = bpy.context.evaluated_depsgraph_get()
        for h in H:
            q = min((h.matrix_world @ v.co for v in list(h.data.vertices)[::20]), key=lambda v: v.z); g = gz(q)
            on = g is not None and q.z - g < 0.015
            if on and h.name in lastp and lastp[h.name] is not None:
                d = (q - lastp[h.name]).xy.length / 2
                if d > slide: slide, slide_t = d, round(t, 2)
            lastp[h.name] = q.copy() if on else None
slow = [s for s in sp if 2.0 < s[0] < 7.0 and s[1] < 0.5]
res.update(min_gap=round(res['min_gap'], 2), lip1_landing=land, speed_min=min(s[1] for s in sp if 2.0 < s[0] < 6.9), speed_samples=sp[::30], slow_frames=len(slow), max_slide_cm_per_frame=round(slide * 100, 2), max_slide_at=slide_t)
print('CHECKR2', json.dumps(res))
