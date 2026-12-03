# pre-script for the v006 tease pass (the thought bubble): the glass head/beak OFF, so the bubble shows a solid hawk chomping her
import bpy
n = 0
for m in bpy.data.materials:
    nt = m.node_tree
    if not nt: continue
    ad = nt.animation_data
    if ad and ad.action:
        for fc in list(ad.action.fcurves):
            if 'nodes["ghost"]' in fc.data_path: ad.action.fcurves.remove(fc); n += 1
    g = nt.nodes.get('ghost')
    if g: g.outputs[0].default_value = 0.0
print('tease pass: glass off (%d curves)' % n)
