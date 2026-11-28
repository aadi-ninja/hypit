# Run on the PC from this folder:
#   D:\renders\blender\blender.exe -b -P render_gate3.py -- [--only env,turn,walk] [--still]
# --only   render just these parts (default: all three)
# --still  one check frame per part instead of full clips (env frame 1, walk frame 45, turnaround all 4 views)
import bpy, os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = set(argv[argv.index('--only') + 1].split(',')) if '--only' in argv else {'env', 'turn', 'walk'}
STILL = '--still' in argv
times = {}
def still(path):
    t = time.time(); sc = bpy.context.scene; sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); return time.time() - t
def anim(prefix):
    sc = bpy.context.scene; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, prefix)
    t = time.time(); bpy.ops.render.render(animation=True); n = sc.frame_end - sc.frame_start + 1; return (time.time() - t) / n
if 'turn' in ONLY:   # 4 views, 1600x900
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'turnaround.blend')); sc = bpy.context.scene
    views = json.loads(sc.camera['views']); tt = []
    for i, k in enumerate(views):
        sc.frame_set(i + 1); tt.append(still(os.path.join(OUT, f'turn_{k}.png')))
    times['turnaround'] = sum(tt) / len(tt)
if 'env' in ONLY:    # still + 3 s flowing-river clip, 1080x1920, 30 fps
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'environment.blend')); sc = bpy.context.scene
    sc.frame_set(1); times['environment_still'] = still(os.path.join(OUT, 'environment.png'))
    if not STILL: times['environment'] = anim('env_')
if 'walk' in ONLY:   # 1920x1080, 30 fps
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'walktest.blend')); sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.eevee.taa_render_samples = 16
    if STILL: sc.frame_set(45); times['walk_still'] = still(os.path.join(OUT, 'walk_check.png'))
    else: times['walk'] = anim('walk_')
with open(os.path.join(OUT, 'times.json'), 'w') as f: json.dump(times, f, indent=1)
print('GATE3 TIMES (s/frame):', times)
