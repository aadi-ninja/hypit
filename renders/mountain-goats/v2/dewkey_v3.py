# Dewclaw contact as a shape key: the hind dewclaws can slide down the back of the fetlock (up to 6.6 cm, toward the heel);
# per frame of the brake the key is set so they rest ~3 mm INTO the slab (keyed every 2 frames, 0 outside 28.16-35.22 s).
#   blender -b film_d.blend --python dewkey_v3.py -- [save]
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
DEW = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone in ('hmL', 'hmR')]
sc.frame_set(F(29.4)); bpy.context.view_layer.update(); L = 0.066
for o in DEW:
    dl = o.matrix_world.inverted().to_3x3() @ V3((0, 0, -L))
    if o.get('moved'):                                   # undo the fixed move of the previous pass
        for v in o.data.vertices: v.co -= dl
        o.data.update(); del o['moved']
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    kb = o.data.shape_keys.key_blocks.get('down') or o.shape_key_add(name='down', from_mix=False)
    for i, v in enumerate(o.data.vertices): kb.data[i].co = v.co + dl
    kb.slider_max = 1.2
def low(o):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    return min(P, key=lambda p: p.z)
A, B = F(28.16), F(35.22)
for o in DEW:
    kb = o.data.shape_keys.key_blocks['down']; kb.value = 0; kb.keyframe_insert('value', frame=A - 12); kb.keyframe_insert('value', frame=B + 12)
for f in range(A, B + 1, 2):
    sc.frame_set(f)
    for o in DEW:
        kb = o.data.shape_keys.key_blocks['down']; kb.value = 0; bpy.context.view_layer.update(); p = low(o); g = gz(p)
        gap = p.z - g if g is not None else 1.0
        kb.value = max(0.0, min(1.0, (gap + 0.003) / L)) if gap < L + 0.01 else 0.0
        kb.keyframe_insert('value', frame=f)
for t in (28.6, 29.4, 30.5, 31.2, 31.8, 32.4, 33.2, 34.0, 34.8):
    sc.frame_set(F(t)); bpy.context.view_layer.update(); s = 'KEY %.1fs' % t
    for o in DEW:
        p = low(o); g = gz(p); s += '  %s %+.3f (%.2f)' % (o.parent_bone, p.z - g if g is not None else 9, o.data.shape_keys.key_blocks['down'].value)
    print(s)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
