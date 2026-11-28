# Re-frame shot 6 (wolf half out of frame on the right) and re-render its frames.
#   blender -b film.blend -P patch_cam.py
import bpy, os, json, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sc = bpy.context.scene
shots = json.load(open(os.path.join(HERE, 'shots.json'))); s = shots[5]
co = sc.objects['cam']; tgt = sc.objects['tgt']
d = 3.0 / 0.675; v = Vector((0.25, -0.70, 0.85)).normalized() * d; ct = Vector((1.25, -0.85, -0.3))
cl = ct + v; cl2 = cl + (ct - cl) * 0.07
for f in range(s['f0'], s['f1'] + 1):
    k = (f - s['f0']) / max(1, s['f1'] - s['f0']); k = k * k * (3 - 2 * k)
    co.location = cl.lerp(cl2, k); tgt.location = ct
    co.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
sc.eevee.taa_render_samples = 12; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
for f in range(s['f0'], s['f1'] + 1):
    sc.frame_set(f); sc.render.filepath = os.path.join(HERE, 'frames', 'f_%05d.jpg' % f); bpy.ops.render.render(write_still=True)
print('PATCHED', s['f0'], s['f1'])
