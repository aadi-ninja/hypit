# Dewclaws stay ATTACHED: rebuild the hind contact key as a reach (the claw tips stretch down into the slab, the root on the
# fetlock does not move), then lighten the grooves to a rock tone.   blender -b film_d.blend --python dewreach_v3.py -- [save]
import bpy, sys
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
sc.frame_set(F(29.4)); bpy.context.view_layer.update(); L = 0.066
for sd in 'LR':
    o = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hm' + sd][0]
    kb = o.data.shape_keys.key_blocks['down']; base = o.data.shape_keys.key_blocks[0]
    M = o.matrix_world; dl = M.inverted().to_3x3() @ V3((0, 0, -L))
    zs = [(M @ v.co).z for v in base.data]; zt, zb = max(zs), min(zs)
    for i, d in enumerate(base.data):
        w = (zt - zs[i]) / max(zt - zb, 1e-6)                    # 0 at the root, 1 at the tip
        kb.data[i].co = d.co + dl * (w ** 1.3)
    o.data.update()
for m in [m for m in bpy.data.materials if m.name.startswith('groove_v3')]:
    m.diffuse_color = (0.80, 0.62, 0.48, 1)
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Base Color'].default_value = (0.62, 0.42, 0.30, 1)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
