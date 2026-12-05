# animatic v3 patch (run on the built film.blend before rendering): the jellybean beside the joey was too big -> x0.555
#   blender -b film.blend -P patch_v3_jbean.py   (saves in place)
import bpy
o = bpy.data.objects['jellybean']
for fc in o.animation_data.action.fcurves:
    if fc.data_path == 'scale':
        for kp in fc.keyframe_points:
            kp.co[1] *= 2.0 / 3.6; kp.handle_left[1] *= 2.0 / 3.6; kp.handle_right[1] *= 2.0 / 3.6
bpy.ops.wm.save_mainfile()
print('JBEAN PATCHED')
