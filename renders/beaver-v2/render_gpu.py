# blender.exe -b beaver.blend -P render_gpu.py -- OUTDIR [first last]
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
exec(open(os.path.join(os.path.dirname(bpy.data.filepath), 'shadowfix.py')).read())
sc = bpy.context.scene
sc.eevee.taa_render_samples = 32; sc.render.resolution_percentage = 100
if len(a) > 2: sc.frame_start, sc.frame_end = int(a[1]), int(a[2])
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.render.filepath = os.path.join(a[0], 'f_'); sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(animation=True)
