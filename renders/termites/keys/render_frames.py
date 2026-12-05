# render chosen frames (or a range) of a built .blend:  blender -b X.blend --python render_frames.py -- OUT_DIR f1,f2,..|a-b [WxH] [samples]
import bpy, sys, os
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene
spec = argv[1]
frames = list(range(int(spec.split('-')[0]), int(spec.split('-')[1]) + 1)) if '-' in spec else [int(x) for x in spec.split(',')]
if len(argv) > 2: sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in argv[2].split('x'))
if len(argv) > 3: sc.eevee.taa_render_samples = int(argv[3])
for f in frames:
    p = os.path.join(OUT, 'f_%05d.png' % f)
    if os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', f, flush=True)
print('FRAMES DONE', flush=True)
