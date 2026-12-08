# blender -b --factory-startup --python cast_test.py -- OUT [res=540]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 540))
bpy.ops.wm.read_factory_settings(use_empty=True)
import toon2, reef, cast
from mathutils import Vector
toon2.render_setup(res=(RES, RES * 16 // 9), samples=8); sc = bpy.context.scene
reef.water_world(); reef.sun(); setc = reef.build(cut=False)
castc = bpy.data.collections.new('cast'); sc.collection.children.link(castc)
sr, sa, sm = cast.load_shrimp('shrimp', castc)
sr.location = (0.06, -0.03, reef.G(0.06, -0.03) + 0.009); sr.rotation_euler = (0, 0, math.radians(200))
cast.shrimp_pose(sa, cock=float(OPT.get('cock', 1)), claw_raise=0.5, step=0.25, feel=1)
gr, ga, gm = cast.load_goby('goby', castc)
print('GOBY actions', [a.name for a in bpy.data.actions if 'goby' in a.name.lower()])
gr.rotation_euler[2] += math.radians(150)
er, ea, em = cast.load_eel('eel', castc)
er.location = (-0.25, 0.25, reef.G(-0.25, 0.25) + 0.002)
try: cast.play(ea, '05_Swim', 1)
except Exception as e: print('EELPLAY', e)
try: cast.play(ga, 'goby_GLTF_created_0', 1)
except Exception as e: print('GOBYPLAY', e)
sc.frame_set(12)
cast.settle(sr, [sm], (0.06, -0.03), reef.G(0.06, -0.03), 0.0)
cast.settle(gr, gm, (-0.035, 0.03), reef.G(-0.035, 0.03), 0.002)
cast.settle(er, em, (-0.25, 0.25), reef.G(-0.25, 0.25), 0.0)
toon2.ink(setc, thickness=max(1, round(2 * RES / 1080)), crease_deg=120, name='ink_set')
toon2.ink(castc, thickness=max(2, round(3 * RES / 1080)), crease_deg=None, name='ink_cast')
reef.water_fade(start=0.6, depth=7.0)
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.002; cd.clip_end = 60; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
SH = {'C4_eelclose': ((-0.05, -0.15, 0.12), (-0.25, 0.25, 0.02), 35), 'C5_goby': ((-0.03 + 0.12, 0.03 - 0.1, 0.04), (-0.03, 0.03, 0.02), 40), 'C1_shrimp': ((0.13, -0.12, 0.05), (0.05, -0.02, 0.012), 40), 'C2_pair': ((0.08, -0.3, 0.1), (0.0, 0.0, 0.015), 35), 'C3_eel': ((0.3, -0.8, 0.3), (-0.2, 0.2, 0.02), 30)}
ONLY = OPT['only'].split(',') if 'only' in OPT else None
for k, (l, t, lens) in SH.items():
    if ONLY and k[:2] not in ONLY: continue
    l = Vector(l); t = Vector(t); cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    sc.frame_set(12); sc.render.filepath = os.path.join(OUT, k + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', k, flush=True)
