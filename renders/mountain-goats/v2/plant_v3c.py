# 30.3-32.0 s: hooves planted ON the slab (sole 0..10 mm above the rock top, never sunk), dewclaws kept touching via the
# small reach key (<= 1.5 cm), stray dark pebbles near the lens hidden. Reports per-frame hoof and dewclaw gaps.
#   blender -b film_q.blend --python plant_v3c.py -- [save]
import bpy, sys, json, os
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']; cam = sc.camera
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
def pts(o):
    d_ = dgr(); oe = o.evaluated_get(d_); me = oe.to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def low(o, k=1): P = pts(o); P.sort(key=lambda p: p.z); return P[:k]
def fc(idb, path, i):
    for c in idb.animation_data.action.fcurves:
        if c.data_path == path and c.array_index == i: return c
A, B = F(30.3), F(32.0)
LEGS = {}
for ln, foot, can in (('HL', 'hpL', 'hmL'), ('HR', 'hpR', 'hmR'), ('FL', 'fpL', 'flL'), ('FR', 'fpR', 'flR')):
    hoof = [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == foot][0]
    pad = O.get(hoof.get('pad', ''))
    dew = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == can]
    LEGS[ln] = (O['mum_ik_' + ln], hoof, pad, dew[0] if dew else None)
def hoofgap(ln):
    ik, hoof, pad, dew = LEGS[ln]; P = low(hoof, 12) + (low(pad, 6) if pad else [])
    G = [p.z - g for p in P for g in [gz(p)] if g is not None]; return min(G) if G else 9.0
def dewgap(ln):
    d = LEGS[ln][3]
    if d is None: return 9.0
    p = low(d)[0]; g = gz(p); return p.z - g if g is not None else 9.0
rep = {}
for ln in LEGS:
    ik = LEGS[ln][0]; cz = fc(ik, 'location', 2); dew = LEGS[ln][3]
    kb = dew.data.shape_keys.key_blocks.get('reach') if (dew is not None and dew.data.shape_keys) else None
    H = []; D = []
    for f in range(A, B + 1):
        sc.frame_set(f); bpy.context.view_layer.update(); z = cz.evaluate(f); hg = hoofgap(ln)
        if hg > 0.06 or hg < -0.25: continue                         # this leg is up / over the drop: not standing on the slab here
        for _ in range(3):
            if 0.0 <= hg <= 0.008: break
            z += (0.003 - hg); ik.location.z = z; bpy.context.view_layer.update(); hg = hoofgap(ln)
        cz.keyframe_points.insert(f, z, options={'REPLACE', 'FAST'}); H.append(hg)
        if kb is not None:
            g = dewgap(ln)
            if g < 0.05:
                for _ in range(3):
                    if -0.005 <= g <= 0.0: break
                    kb.value = max(-1.0, min(1.5, kb.value + (g + 0.0025) / 0.010)); bpy.context.view_layer.update(); g = dewgap(ln)
                kb.keyframe_insert('value', frame=f); D.append(g)
    cz.update()
    rep[ln] = dict(frames=len(H), hoof_mm=(round(min(H) * 1000, 1), round(max(H) * 1000, 1)) if H else None, dew_mm=(round(min(D) * 1000, 1), round(max(D) * 1000, 1)) if D else None)
print('PLANT', json.dumps(rep))
sc.frame_set(F(31.2)); c0 = cam.matrix_world.translation.copy(); hid = 0
for o in [o for o in O if o.name.split('.')[0] == 'pebble']:
    near = False
    for t in (30.4, 30.8, 31.2, 31.6, 31.95):
        sc.frame_set(F(t))
        if (o.matrix_world.translation - cam.matrix_world.translation).length < 1.5: near = True
    if near:
        for f, v in ((A - 3, True), (B + 3, False)):
            o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        hid += 1
print('PEBBLES hidden', hid)
json.dump(rep, open(os.path.join(os.path.dirname(bpy.data.filepath), 'plant_check.json'), 'w'), indent=1)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
