# Dewclaw brake, final touch: (a) the hind dewclaws sit just behind the heel (mesh moved 6.6 cm down the cannon), so with the
# hoof flat they rest on the slab and dig in a few mm; (b) during the slide every frame re-plants the hind hooves on the
# slab (IK target height), so the hoof never lifts.   blender -b film_d.blend --python dewfix3_v3.py -- [save]
import bpy, sys
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def gz(p):
    o = p + V3((0, 0, 0.3)); d_ = bpy.context.evaluated_depsgraph_get()
    for _ in range(30):
        h = sc.ray_cast(d_, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
def lows(o, k):
    vs = o.data.vertices; st = max(1, len(vs) // 200); P = [o.matrix_world @ vs[i].co for i in range(0, len(vs), st)]; P.sort(key=lambda p: p.z); return P[:k]
DEW = {sd: [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hm' + sd] for sd in 'LR'}
sc.frame_set(F(29.4)); bpy.context.view_layer.update()
for sd in 'LR':
    for o in DEW[sd]:
        if o.get('moved'): continue
        dl = o.matrix_world.inverted().to_3x3() @ V3((0, 0, -0.066))
        for v in o.data.vertices: v.co += dl
        o.data.update(); o['moved'] = 1
fc = [c for c in O['mum_ik_HL'].animation_data.action.fcurves if c.data_path == 'location' and c.array_index == 2][0]
fr = [c for c in O['mum_ik_HR'].animation_data.action.fcurves if c.data_path == 'location' and c.array_index == 2][0]
hoof = {sd: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == 'hp' + sd][0] for sd in 'LR'}
A, B = F(30.25), F(33.0); D = {}
for f in range(A, B + 1, 2):
    sc.frame_set(f)
    for sd, c in (('L', fc), ('R', fr)):
        bpy.context.view_layer.update(); g = [p.z - (gz(p) or -9) for p in lows(hoof[sd], 10)]; h = min(g)
        D[(sd, f)] = h + 0.001 if -0.03 < h < 0.2 else 0.0
for sd, c in (('L', fc), ('R', fr)):
    vals = {}
    for f in range(A, B + 1):
        ks = [k for k in range(f - 6, f + 7) if (sd, k) in D]; d = sum(D[(sd, k)] for k in ks) / len(ks)
        e = min(1.0, (f - A) / 12, (B - f) / 12); vals[f] = c.evaluate(f) - d * max(0.0, e)
    for f, z in vals.items(): c.keyframe_points.insert(f, z, options={'REPLACE', 'FAST'})
    c.update()
for t in (28.6, 29.4, 30.5, 31.2, 31.8, 32.4, 33.2, 34.0, 34.8):
    sc.frame_set(F(t)); bpy.context.view_layer.update(); s = 'FIX3 %.1fs' % t
    for sd in 'LR':
        h = min(p.z - (gz(p) or -9) for p in lows(hoof[sd], 10)); d = min(p.z - (gz(p) or -9) for o in DEW[sd] for p in lows(o, 5))
        s += '  H%s hoof %+.3f dew %+.3f' % (sd, h, d)
    print(s)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
