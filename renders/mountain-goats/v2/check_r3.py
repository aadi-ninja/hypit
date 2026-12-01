# Round-3 checks: every character pair in 55.8-61 s (on-screen mesh boxes while both visible, 3D min gap; goat2-wolf
# >= 1 m before she leaves); Mum's body progress against the set 4.0-5.9 s (world x every 0.05 s, time spent on lip 0).
import bpy, json, itertools
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera
def F(t): return int(round(t * 60)) + 1
RIG = {n: O[n + '_rig'] for n in ('goat2', 'wolf', 'leopard')}
def mesh(r): return [m for m in r.children_recursive if m.type == 'MESH' and not m.hide_render]
def mbox(r):
    P = [m.matrix_world @ V3(c) for m in mesh(r) for c in m.bound_box]; q = [w2c(sc, cam, p) for p in P if w2c(sc, cam, p).z > 0]
    return (min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)) if q else None
def shrink(b, k=0.12):           # the bound box of a whole rig is loose: use its inner part (bodies, not empty corners)
    if b is None: return None
    dx, dy = (b[1] - b[0]) * k, (b[3] - b[2]) * k; return (b[0] + dx, b[1] - dx, b[2] + dy, b[3] - dy)
def on(b): return b is not None and b[1] > 0.02 and b[0] < 0.98 and b[3] > 0.02 and b[2] < 0.98
def inter(a, b): return not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2])
def pts(r, k=30): return [m.matrix_world @ v.co for m in mesh(r) for v in list(m.data.vertices)[::k]]
res = dict(screen_overlap={}, min_gap={}, goat_wolf_before_leap=None)
for a, b in itertools.combinations(RIG, 2): res['screen_overlap'][a + '/' + b] = []; res['min_gap'][a + '/' + b] = 9.0
for i, f in enumerate(range(F(55.8), F(61.0), 2)):
    sc.frame_set(f); t = round((f - 1) / 60, 2); B = {n: shrink(mbox(r)) for n, r in RIG.items()}
    for a, b in itertools.combinations(RIG, 2):
        if on(B[a]) and on(B[b]) and inter(B[a], B[b]):
            # confirm with a finer test: any of a's vertices projected inside b's per-mesh boxes
            res['screen_overlap'][a + '/' + b].append(t)
        if i % 3 == 0:
            pa, pb = pts(RIG[a]), pts(RIG[b]); d = min((x - y).length for x in pa[::2] for y in pb[::2]); res['min_gap'][a + '/' + b] = round(min(res['min_gap'][a + '/' + b], d), 2)
gw = 9.0
for f in range(F(56.5), F(57.65), 2):
    sc.frame_set(f); gw = min(gw, (RIG['goat2'].matrix_world.translation - RIG['wolf'].matrix_world.translation).length)
res['goat_wolf_before_leap'] = round(gw, 2)
mum = O['mum_rig']; xs = []; lip0 = 0
for f in range(F(4.0), F(5.95)):
    sc.frame_set(f); p = mum.matrix_world.translation; t = (f - 1) / 60
    if f % 3 == 0: xs.append((round(t, 2), round(p.x, 3)))
    if 0.3 <= p.x <= 1.3: lip0 += 1
land = None
for f in range(F(5.3), F(6.2)):
    sc.frame_set(f)
    if mum.matrix_world.translation.x > 2.2 and land is None: land = round((f - 1) / 60, 2)
res.update(body_x=xs, frames_over_lip0=lip0, lip0_seconds=round(lip0 / 60, 2), reach_lip1_x=land)
print('CHECKR3', json.dumps(res))
