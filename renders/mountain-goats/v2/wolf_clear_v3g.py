# Shift the wolf's meadow run (eased in from 56.6 s, out after 60.4 s) to the offset with no on-screen overlap with the
# goat or the leopard (mesh boxes, 55.8-61 s) and the largest margin.  blender -b film_p.blend --python wolf_clear_v3g.py -- [save]
import bpy, sys, itertools
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
RIG = {n: O[n + '_rig'] for n in ('goat2', 'wolf', 'leopard')}
def mbox(r):
    P = [m.matrix_world @ V3(c) for m in r.children_recursive if m.type == 'MESH' and not m.hide_render for c in m.bound_box]
    q = [w2c(sc, cam, p) for p in P]; q = [p for p in q if p.z > 0]
    if not q: return None
    b = (min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)); dx, dy = (b[1] - b[0]) * 0.12, (b[3] - b[2]) * 0.12
    return (b[0] + dx, b[1] - dx, b[2] + dy, b[3] - dy)
def on(b): return b is not None and b[1] > 0.02 and b[0] < 0.98 and b[3] > 0.02 and b[2] < 0.98
def inter(a, b): return not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2])
objs = [RIG['wolf']] + [o for o in O if o.name.startswith('wolf_ik_')]
base = {}
for o in objs:
    for c in o.animation_data.action.fcurves:
        if c.data_path == 'location' and c.array_index in (0, 1): base[(o.name, c.array_index)] = {f: c.evaluate(f) for f in range(F(56.0), F(61.5) + 1)}
def setshift(D):
    for o in objs:
        for c in o.animation_data.action.fcurves:
            if c.data_path == 'location' and c.array_index in (0, 1):
                for f in range(F(56.0), F(61.5) + 1):
                    t = (f - 1) / 60; w = sm((t - 56.6) / 0.6) * (1 - sm((t - 60.4) / 0.8))
                    c.keyframe_points.insert(f, base[(o.name, c.array_index)][f] + D[c.array_index] * w, options={'REPLACE', 'FAST'})
                c.update()
def score():
    bad = 0; marg = 9.0
    for f in range(F(55.8), F(61.0), 2):
        sc.frame_set(f); B = {n: mbox(r) for n, r in RIG.items()}
        for a in ('goat2', 'leopard'):
            if on(B[a]) and on(B['wolf']):
                if inter(B[a], B['wolf']): bad += 1
                else:
                    gx = max(B[a][0] - B['wolf'][1], B['wolf'][0] - B[a][1]); gy = max(B[a][2] - B['wolf'][3], B['wolf'][2] - B[a][3]); marg = min(marg, max(gx, gy))
    return bad, marg
res = []
for D in ((0.0, 0.0), (0.4, 0.0), (0.7, 0.0), (0.5, -0.4), (0.0, -0.6), (0.9, -0.3), (1.1, 0.0)):
    setshift(D); b, m = score(); res.append((b, -m, D)); print('WSHIFT', D, b, round(m, 3))
best = min(res); setshift(best[2]); print('WPICK', best[2], best[0], round(-best[1], 3))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
