# Run on the PC from this folder:  D:\renders\blender\blender.exe -b -P render_gate3.py
# Renders all Gate 3 material on the GPU (EEVEE) into out\ and prints seconds per frame.
import bpy, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
times = {}
def still(name, path):
    t = time.time(); sc = bpy.context.scene; sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); return time.time() - t
def anim(prefix):
    sc = bpy.context.scene; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, prefix)
    t = time.time(); bpy.ops.render.render(animation=True); n = sc.frame_end - sc.frame_start + 1; return (time.time() - t) / n
# 1 turnaround (4 views, 1600x900)
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'turnaround.blend')); sc = bpy.context.scene; co = sc.camera
views = json.loads(co['views']); tt = []
for i, k in enumerate(views):
    sc.frame_set(i + 1); tt.append(still(k, os.path.join(OUT, f'turn_{k}.png')))
times['turnaround'] = sum(tt) / len(tt)
# 2 environment: still + 3 s flowing-river clip (1080x1920, 30 fps)
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'environment.blend')); sc = bpy.context.scene
sc.frame_set(1); still('env', os.path.join(OUT, 'environment.png'))
times['environment'] = anim('env_')
# 3 walk cycle (960x540 -> render at 1920x1080, 30 fps)
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'walktest.blend')); sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.eevee.taa_render_samples = 16
times['walk'] = anim('walk_')
with open(os.path.join(OUT, 'times.json'), 'w') as f: json.dump(times, f, indent=1)
print('GATE3 TIMES (s/frame):', times)
