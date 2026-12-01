# Critic fixes 3 + 4 on the camera:
#  3. hoof macros 16.36-20.16 s: the hoof centre sits at 0.35-0.6 H (aim 0.47) and its sole/anchors stay above 0.72 H
#     (out of the caption band); footholds 45.9-47.9 s: foothold_1-4 kept above 0.72 H. Done by tilting the camera target
#     (smoothed, eased at the window ends).
#  4. 74.72 s: no hard cut: an eased 0.5 s glide from the nursery framing into the kid shot.
#   blender -b film_r.blend --python reframe_v3d.py -- [save]
import bpy, sys, os, json, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
meta = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))); AW = meta['anchor_world']
ac = cam.animation_data.action; at = tgt.animation_data.action
def fcs(a): return sorted([c for c in a.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
CC, TC = fcs(ac), fcs(at)
def ev(cs, f): return V3([c.evaluate(f) for c in cs])
def put(cs, f, v):
    for i, c in enumerate(cs): c.keyframe_points.insert(f, v[i], options={'REPLACE', 'FAST'})
hoof = [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == 'fpR'][0]
def hoof_pts():
    W = [hoof.matrix_world @ V3(c) for c in hoof.bound_box]; return sum(W, V3()) / 8, W
def ytop(p): q = w2c(sc, cam, p); return 1 - q.y                     # 0 = top of frame, 1 = bottom
def need(f, mode):
    """vertical correction (fraction of frame height, + = move subject UP) for the current frame"""
    if mode == 'hoof':
        c, W = hoof_pts(); yc = ytop(c); yb = max(ytop(w) for w in W)
        return max(yc - 0.47, yb - 0.66, 0.0) if (yc > 0.6 or yb > 0.66) else (yc - 0.47 if yc < 0.35 else 0.0)
    ys = [ytop(V3(AW[k])) for k in ('foothold_1', 'foothold_2', 'foothold_3', 'foothold_4')]
    return max(0.0, max(ys) - 0.68)
def fix(t0, t1, mode):
    A, B = F(t0), F(t1); corr = {}
    for f in range(A, B + 1, 3):
        sc.frame_set(f); c = ev(CC, f); g = ev(TC, f); tot = 0.0
        for _ in range(3):
            cam.location = c; tgt.location = g - (cam.matrix_world.to_3x3() @ V3((0, 1, 0))) * tot; bpy.context.view_layer.update()
            n = need(f, mode)
            if abs(n) < 0.01: break
            d = (g - c).length; tot += n * 1.2 * d
        corr[f] = tot
    ks = sorted(corr); moved = 0
    for f in range(A, B + 1):
        near = [corr[k] for k in ks if abs(k - f) <= 9]; v = sum(near) / len(near) if near else 0.0
        t = (f - 1) / 60; e = sm((t - t0) / 0.25) * sm((t1 - t) / 0.25)
        if abs(v * e) < 1e-5: continue
        sc.frame_set(f); c = ev(CC, f); g = ev(TC, f); cam.location = c; tgt.location = g; bpy.context.view_layer.update()
        up = cam.matrix_world.to_3x3() @ V3((0, 1, 0)); put(TC, f, g - up * v * e); moved += 1
    for c in TC: c.update()
    out = []
    for f in range(A, B + 1, 12):
        sc.frame_set(f)
        if mode == 'hoof': c, W = hoof_pts(); out.append((round((f - 1) / 60, 2), round(ytop(c), 2), round(max(ytop(w) for w in W), 2)))
        else: out.append((round((f - 1) / 60, 2), round(max(ytop(V3(AW[k])) for k in ('foothold_1', 'foothold_2', 'foothold_3', 'foothold_4')), 2)))
    print('REFRAME', mode, t0, t1, 'moved', moved, out)
fix(16.36, 20.16, 'hoof')
fix(45.9, 47.9, 'foot')
# 4. the 74.72 s cut -> eased 0.5 s glide
G0, G1 = F(74.47), F(74.97)
c0, g0 = ev(CC, G0), ev(TC, G0); c1, g1 = ev(CC, G1), ev(TC, G1)
for cs in (CC, TC):
    for c in cs:
        for k in c.keyframe_points:
            if G0 - 2 <= k.co.x <= G1 + 2: k.interpolation = 'BEZIER'
for f in range(G0, G1 + 1):
    w = sm((f - G0) / (G1 - G0)); put(CC, f, c0.lerp(c1, w) + V3((0, 0, 0.15 * math.sin(math.pi * w)))); put(TC, f, g0.lerp(g1, w))
for c in CC + TC: c.update()
prev = None; worst = 0.0
for f in range(G0 - 6, G1 + 7):
    sc.frame_set(f); p = cam.matrix_world.translation.copy()
    if prev is not None: worst = max(worst, (p - prev).length)
    prev = p
print('GLIDE 74.47-74.97 max camera step per frame %.3f m' % worst)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
