# Quick check stills from a built part: blender -b PART.blend --python stills.py -- OUT_DIR t1,t2,... [res=270] [samples=2]
import bpy, sys, os
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True); TS = [float(x) for x in argv[1].split(',')]
OPT = dict(a.split('=') for a in argv[2:] if '=' in a); res = int(OPT.get('res', 270))
sc = bpy.context.scene; sc.eevee.taa_render_samples = int(OPT.get('samples', 2))
sc.render.resolution_x, sc.render.resolution_y = res, res * 16 // 9; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'
for t in TS:
    f = int(round(t * 30)) + 1; sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%05d.jpg' % f); bpy.ops.render.render(write_still=True); print('STILL', t, f, flush=True)
