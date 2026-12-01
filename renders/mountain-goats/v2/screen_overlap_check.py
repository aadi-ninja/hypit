import bpy, sys
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def mbox(r):
    P = []
    for m in r.children_recursive:
        if m.type == 'MESH' and not m.hide_render: P += [m.matrix_world @ V3(c) for c in m.bound_box]
    q = [w2c(sc, cam, p) for p in P]; return min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)
def headbox(r):
    pb = r.pose.bones; M = r.matrix_world; P = [M @ pb['head'].head, M @ pb['head'].tail] + ([M @ pb['jaw'].tail] if 'jaw' in pb else [])
    c = sum(P, V3()) / len(P); P = [c + (p - c) * 1.6 for p in P] + [c + V3((0, 0, 0.12)), c - V3((0, 0, 0.1)), c + V3((0.1, 0.1, 0)), c - V3((0.1, 0.1, 0))]
    q = [w2c(sc, cam, p) for p in P]; return min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)
def inter(a, b): return not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2])
def on(b): return b[1] > 0 and b[0] < 1 and b[3] > 0 and b[2] < 1
cat, wolf = O['leopard_rig'], O['wolf_rig']
objs = [wolf] + [o for o in O if o.name.startswith('wolf_ik_')]
base = {}
for o in objs:
    for c in o.animation_data.action.fcurves:
        if c.data_path == 'location' and c.array_index in (0, 1): base[(o.name, c.array_index)] = {f: c.evaluate(f) for f in range(F(57.5), F(61.3) + 1)}
def setshift(D):
    for o in objs:
        for c in o.animation_data.action.fcurves:
            if c.data_path == 'location' and c.array_index in (0, 1):
                for f in range(F(57.5), F(61.3) + 1):
                    t = (f - 1) / 60; w = sm((t - 57.6) / 0.8) * (1 - sm((t - 60.4) / 0.8))
                    c.keyframe_points.insert(f, base[(o.name, c.array_index)][f] + D[c.array_index] * w, options={'REPLACE', 'FAST'})
                c.update()
def score():
    bad = []
    for f in range(F(58.0), F(59.4), 1):
        sc.frame_set(f); hc, hw = headbox(cat), headbox(wolf); bc, bw = mbox(cat), mbox(wolf)
        if on(hc) and on(hw) and (inter(hc, bw) or inter(hw, bc) or inter(hc, hw) or inter(mbox(cat), mbox(wolf))): bad.append(round((f - 1) / 60, 2))
    return bad
SAVE = 'save' in sys.argv
res = []
for D in ((0.0, 0.0), (0.2, 0.0), (0.35, 0.0), (0.5, 0.0), (0.3, -0.25)):
    setshift(D); b = score(); res.append((len(b), D, b[:6])); print('SHIFT', D, len(b), b[:8])
best = min(res, key=lambda r: (r[0], abs(r[1][0]) + abs(r[1][1])))
setshift(best[1]); print('PICK', best[1], best[0])
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
