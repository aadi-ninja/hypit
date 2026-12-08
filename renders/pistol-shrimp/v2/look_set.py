# set test: blender -b --factory-startup --python look_set.py -- OUT [res=540] [only=S1,S2]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 540))
bpy.ops.wm.read_factory_settings(use_empty=True)
import toon2, reef
from mathutils import Vector
CUT = OPT.get('cut', '0') == '1'
toon2.render_setup(res=(RES, RES * 16 // 9), samples=int(OPT.get('samples', 8)))
sc = bpy.context.scene
reef.water_world(); reef.sun(); coll = reef.build(cut=CUT)
toon2.ink(coll, thickness=max(2, round(3 * RES / 1080)), crease_deg=120)
reef.water_fade(start=0.6, depth=7.0)
if OPT.get('night', '0') == '1': reef.night()
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.003; cd.clip_end = 60; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
SH = {
 'S1_map':   ((0.55, -0.9, 0.75), (0.0, 0.25, 0.0), 24),
 'S2_door':  ((0.0, -0.16, 0.07), (0.0, 0.0, 0.0), 30),
 'S3_reef':  ((0.1, -0.5, 0.08), (0.0, 1.2, 0.1), 22),
 'S4_cut':   ((-0.08, -0.55, -0.05), (-0.08, 0.0, -0.06), 35),
 'S5_cutclose': ((-0.06, -0.22, -0.05), (-0.07, 0.0, -0.07), 35),
}
ONLY = OPT['only'].split(',') if 'only' in OPT else None
for k, (l, t, lens) in SH.items():
    if ONLY and k[:2] not in ONLY: continue
    l = Vector(l); t = Vector(t); cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    sc.frame_set(1); sc.render.filepath = os.path.join(OUT, k + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', k, flush=True)
