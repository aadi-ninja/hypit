# Run on the PC from this folder:  D:\renders\blender\blender.exe -b -P render_story.py -- [--frames 3,7,12] [--half]
# Renders one storyboard frame per shot (frame n = shot n) into out\sb_####.png and prints s/frame.
import bpy, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'storyboard.blend')); sc = bpy.context.scene
frames = [int(x) for x in argv[argv.index('--frames') + 1].split(',')] if '--frames' in argv else list(range(sc.frame_start, sc.frame_end + 1))
if '--half' in argv: sc.render.resolution_percentage = 50
sc.render.image_settings.file_format = 'PNG'; t0 = time.time()
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, 'sb_%04d.png' % f); bpy.ops.render.render(write_still=True)
print('STORY s/frame:', round((time.time() - t0) / len(frames), 2), 'frames:', len(frames))
