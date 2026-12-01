# Re-solve the hind dewclaw contact key both ways (the key may also lift a buried claw), so the claws sit 0-5 mm in the rock.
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
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud', 'dust', 'groove')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
def evlow(o):
    d_ = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(d_); me = oe.to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return min(P, key=lambda p: p.z)
A, B = F(28.16), F(35.22); L = 0.066
for sd in 'LR':
    o = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hm' + sd][0]; kb = o.data.shape_keys.key_blocks['down']; kb.slider_min = -1.5
    for f in range(A, B + 1, 1):
        sc.frame_set(f); v0 = kb.value; bpy.context.view_layer.update(); p = evlow(o); g = gz(p)
        if g is None: continue
        gap = p.z - g
        if abs(gap + 0.002) > 0.002 and abs(gap) < 0.15: kb.value = max(-1.4, min(1.9, v0 + (gap + 0.002) / L)); kb.keyframe_insert('value', frame=f)
    for t in (30.8, 31.2, 31.6, 32.0, 32.4):
        sc.frame_set(F(t)); bpy.context.view_layer.update(); p = evlow(o); g = gz(p); print('DEPTH H%s %.1fs %+.3f' % (sd, t, p.z - g if g is not None else 9))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
