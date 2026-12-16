"""quick look tiles of the restyled rigs. args: OUT res [fox_frame]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models, toon2
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/lv5'; RES = int(argv[1]) if len(argv) > 1 else 600
FF = int(argv[2]) if len(argv) > 2 else 900
FOXK = dict(sat=float(os.environ.get('FSAT', 1.7)), val=float(os.environ.get('FVAL', 1.6)), hue=float(os.environ.get('FHUE', 0.51)))
RABK = dict(sat=float(os.environ.get('RSAT', 1.15)), val=float(os.environ.get('RVAL', 1.1)), hue=0.5)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
chars = bpy.data.collections.new('chars'); sc.collection.children.link(chars)
fr, fa, fm = models.load_fox(chars); sc.frame_set(FF); models.fit(fr, fm, 1.0)
rr, ra, rm = models.load_rabbit(chars); models.fit(rr, rm, 0.42); models.turn(rr, math.radians(90)); models.ground(rr, rm)
rr.location.x += 1.6
if os.environ.get('FLAT'): models.flatten_texture(fm + rm, int(os.environ['FLAT']))
fm_t = [m for m in fm if not m.get('no_ink')]
toon2.toonify_objects(fm, shadow_tint=(0.6, 0.5, 0.62), **FOXK)
toon2.toonify_objects(rm, shadow_tint=(0.62, 0.52, 0.6), **RABK)
toon2.render_setup(res=(RES, RES), samples=16, sky_col=(0.66, 0.82, 0.95))
toon2.hard_sun(rot=(math.radians(50), 0, math.radians(-30)))
bpy.ops.mesh.primitive_plane_add(size=20); g = bpy.context.object
gm = bpy.data.materials.new('grass'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.55, 0.14, 1)
toon2.toonify(gm, sat=1.0); g.data.materials.append(gm)
gp = toon2.ink(chars, thickness=int(os.environ.get('INK', 3)), crease_deg=float(os.environ.get('CREASE', 150)))
la = gp.grease_pencil_modifiers[0]
if os.environ.get('SIL', '1') == '1':
    la.silhouette_filtering = 'INDIVIDUAL'; la.use_crease = False; la.use_material = False
if os.environ.get('SMOOTH'):
    for m in fm:
        sm = m.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.8; sm.iterations = int(os.environ['SMOOTH'])
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
def shoot(name, target, d, lens=50):
    target = Vector(target); d = Vector(d)
    cam.location = target + d; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True)
lo, hi = models.bbox(fm); c = (lo + hi) / 2
shoot('fox_side', (c.x, c.y, c.z), (0.15, -2.4, 0.35))
hd = fa.matrix_world @ fa.pose.bones['Bip01_Head_022'].head
shoot('fox_face', hd, (0.55, -0.5, 0.12), lens=70)
lo, hi = models.bbox(rm); c = (lo + hi) / 2
shoot('rab_side', (c.x, c.y, c.z), (0.1, -1.1, 0.2))
hd = ra.matrix_world @ ra.pose.bones['Head_M_020'].head
shoot('rab_face', hd, (0.35, -0.35, 0.08), lens=70)
