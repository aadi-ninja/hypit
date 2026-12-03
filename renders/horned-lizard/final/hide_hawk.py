# pre-script for the v005 tease pass: hide the hawk (and its blood/glass extras) so the flash-forward shows only her
import bpy
root = bpy.data.objects.get('hawk_root')
objs = ([root] + list(root.children_recursive)) if root else []
for o in objs:
    if o.animation_data and o.animation_data.action:
        for fc in list(o.animation_data.action.fcurves):
            if fc.data_path in ('hide_render', 'hide_viewport'): o.animation_data.action.fcurves.remove(fc)
    o.hide_render = True; o.hide_viewport = True
print('tease pass: hawk hidden (%d objects)' % len(objs))
