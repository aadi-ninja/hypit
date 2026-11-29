# D:\renders\blender\blender.exe -b film.blend -P render_film.py -- [--frames 1,200,300] [--range a b] [--out dir] [--pct 100]
# Renders JPEG frames into frames\f_#####.jpg, skipping frames already on disk (safe to restart).
import bpy, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sc = bpy.context.scene
OUT = os.path.join(HERE, argv[argv.index('--out') + 1] if '--out' in argv else 'frames'); os.makedirs(OUT, exist_ok=True)
if '--frames' in argv: frames = [int(x) for x in argv[argv.index('--frames') + 1].split(',')]
elif '--range' in argv: i = argv.index('--range'); frames = list(range(int(argv[i + 1]), int(argv[i + 2]) + 1))
else: frames = list(range(sc.frame_start, sc.frame_end + 1))
if '--pct' in argv: sc.render.resolution_percentage = int(argv[argv.index('--pct') + 1])
if '--samples' in argv: sc.eevee.taa_render_samples = int(argv[argv.index('--samples') + 1])
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
import json
GL = [s_['glide'] for s_ in json.load(open(os.path.join(HERE, 'shots.json'))) if s_.get('glide')]
def in_glide(f):
    t = (f - 1) / 60.0
    return any(b - g - 0.03 <= t <= b + g + 0.03 for b, g, d in GL)
t0 = time.time(); n = 0
for f in frames:
    p = os.path.join(OUT, 'f_%05d.jpg' % f)
    if os.path.exists(p) and os.path.getsize(p) > 1000: continue
    sc.render.use_motion_blur = in_glide(f); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); n += 1
    if n % 20 == 0: print('PROGRESS frame %d  %.2f s/frame' % (f, (time.time() - t0) / n), flush=True)
print('DONE %d frames, %.2f s/frame' % (n, (time.time() - t0) / max(n, 1)))
