import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
OUT = sys.argv[sys.argv.index('--') + 1]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, common, sky, look
from lib3 import key_outlines
from rigbase import set_expression
from mathutils import Vector
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 4
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-35)); sc.collection.objects.link(so)
sky.build('world'); sky.set_state('day')
g = common.box('ground', -3, 3, -3, 3, -0.1, 0.0, [common.toon('soil', '#c08a5a')])
h = cast.hamster(); look.fur(bpy.data.materials['zone_hamster_body'], along=40, across=130)
look.pass2(bodies=('hamster_body',)); look.smooth(bodies=('hamster_body',))
pts = [(0.6, 0.0, 0.06), (0.75, 0.0, 0.02), (0.9, 0.15, 0.0), (1.1, 0.25, 0), (1.3, 0.1, 0), (1.45, -0.15, 0), (1.6, -0.25, 0), (1.8, -0.05, 0), (1.95, 0.2, 0), (2.15, 0.25, 0), (2.4, 0.05, 0), (2.7, -0.05, 0), (3.0, 0, 0)]
sb, sp = cast.snake('snake', pts)
cd = bpy.data.cameras.new('cam'); cd.lens = 50; cd.clip_start = 0.002; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 700
def shot(fn, loc, tgt, lens=50, f=1):
    cd.lens = lens; cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.frame_set(f); key_outlines([f], px=2.6); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True)
shot('h_threeq', (0.26, -0.26, 0.14), (0.0, 0, 0.04))
shot('h_side', (0.0, -0.36, 0.05), (0.0, 0, 0.04))
shot('h_front', (0.3, -0.06, 0.07), (0.03, 0, 0.045))
cast.set_pouch(h, 1.0); shot('h_pouch', (0.26, -0.2, 0.1), (0.03, 0, 0.045), f=2)
shot('s_wide', (1.4, -1.9, 1.0), (1.6, 0, 0))
shot('s_head', (0.48, -0.16, 0.12), (0.62, 0, 0.03), lens=60)
print('DONE')
