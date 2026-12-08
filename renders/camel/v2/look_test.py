# Camel v2 look test: approved desert set + the REAL rigged camel (toon2: 3 bands + Line Art creases), Lockopia framing.
#   blender -b --factory-startup --python look_test.py -- OUT [res=540] [samples=8]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (HERE, os.path.join(R, 'camel', 'src'), os.path.join(R, 'library', 'motion'), os.path.join(R, 'wombat', 'src'), os.path.join(R, 'beaver-v3', 'src')): sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 8))
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=False, mul=1.0, dark=0.74)   # hard, deep Lockopia cast shadows
import desert, toon2, camel2
from lib3 import key_outlines
from mathutils import Vector
sc = bpy.context.scene
desert.SAND = '#f6dcb0'; desert.SAND_FAR = '#f9e6c6'           # lighter, cooler sand so the warm camel pops
so = desert.setup_scene(SAMPLES, res=(RES, RES * 16 // 9))
so.rotation_euler = (math.radians(50), 0, math.radians(float(OPT.get('sunz', -35)))); so.data.angle = math.radians(0.6); so.data.energy = 4.2
# (world ambient left as is: the hard sand ramp gives the deep shadow)
desert.PAD[:] = [24.0, 8.0]; desert.build_dunes()
if OPT.get('farout', '0') == '0':   # NOFAROUT test
    for o in bpy.data.objects:
        if o.name.startswith('dunes'):
            for md in list(o.modifiers):
                if md.type == 'SOLIDIFY': o.modifiers.remove(md)
desert.acacia((-6.0, 9.0, desert.G(-6.0, 9.0)), h=4.2, R_=3.2, seed=4); desert.dry_shrubs(n=18, ring=(4, 22), seed=5)
for o in [o for o in bpy.data.objects if o.name.startswith(('fgpatch', 'fgridge'))]: bpy.data.objects.remove(o, do_unlink=True)   # blotchy patches read as dirt once shadows are deep
toon2.quiet(('shrub', 'leaf', 'bush', 'acacia', 'canopy', 'green'), 0.4, 0.9)
toon2.decals((4.0, 1.0), 9.0, n=1400, G=desert.G); toon2.grass_tufts((4.0, 1.0), 10.0, n=90, G=desert.G)
cast = bpy.data.collections.new('cast'); sc.collection.children.link(cast)
def camel(nm, pos, heading, leg, neck, hump, size, clip='WalkCycle', frame0=0, muzzle=1.0, foot=1.0, toes=False):
    root, arm, meshes = camel2.load_camel(nm, cast)
    camel2.eye_kit(arm, meshes[0], nm, cast)
    root.scale = tuple(v * size for v in root.scale); camel2.turn(root, heading); root.location = Vector(pos)
    if toes: camel2.hooves(arm, nm, cast)
    camel2.set_stage(root, arm, meshes[0], leg, neck, hump, muzzle=muzzle, foot=foot)
    arm.animation_data.action = None; camel2.play(arm, clip, offset=frame0)
    return root, arm, meshes
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o, do_unlink=True)
LEG = float(OPT.get('leg', 0.6)); UNI = OPT.get('uni', '0') == '1'
camel2.UNIFORM_LEGS = UNI
anc = camel('anc', (0.0, 0.0, 0.0), math.radians(-90), LEG, 0.5, 0.0, 0.62, muzzle=0.8, foot=0.6, toes=False)       # the ancestor (faces +x)
mid = camel('mid', (4.2, 1.0, 0.0), math.radians(-90), 1.0, 0.5, 0.0, 0.85, 'Idle_02')
big = camel('big', (9.0, 1.0, 0.0), math.radians(-90), 1.0, 1.0, 1.0, 1.0, 'Idle_01')
toon2.toonify_objects(anc[2] + mid[2] + big[2], val=1.55, sat=1.6, hue=0.49, cuts=(float(OPT.get('c0', 0.9)), float(OPT.get('c1', 1.6))), shadow_tint=(0.6, 0.45, 0.55), mid=0.88, light=1.05)
toon2.ink(cast, thickness=max(2, round(3 * RES / 1080)), crease_deg=100)
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.02; cd.clip_end = 900; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def head(a): return a[1].matrix_world @ a[1].pose.bones['Head_018'].head
SHOTS = []
def shot(key, frame, loc_fn, tgt_fn, lens):
    SHOTS.append((key, frame, loc_fn, tgt_fn, lens))
shot('L01_map', 10, lambda: Vector((2.2, -3.4, 5.2)), lambda: Vector((0.1, 0.2, 0.2)), 30)
shot('L02_ancestor_walk', 14, lambda: Vector((1.0, -3.2, 0.55)), lambda: Vector((0.25, 0, 0.45)), 32)
shot('L06_ancestor_feet', 14, lambda: Vector((0.9, -1.3, 0.12)), lambda: Vector((0.3, 0, 0.12)), 40)
shot('L03_camel_hero', 30, lambda: Vector((12.5, -3.6, 0.5)), lambda: Vector((9.0, 1.0, 1.25)), 30)
shot('L04_camel_head', 40, lambda: head(big) + Vector((0.95, -0.75, 0.0)), lambda: head(big) + Vector((0.1, 0.0, -0.08)), 42)
shot('L05_stages', 20, lambda: Vector((4.6, -9.5, 1.4)), lambda: Vector((4.6, 1.0, 0.9)), 15)
ONLY = OPT['only'].split(',') if 'only' in OPT else None
for key, f, lf, tf, lens in SHOTS:
    if ONLY and key[:3] not in ONLY: continue
    sc.frame_set(f)
    for a in (anc, mid, big): camel2.ground(a[0], a[2])
    bpy.context.view_layer.update()
    l = lf(); t = tf(); cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    key_outlines([f], px=2.0)
    sc.render.filepath = os.path.join(OUT, key + '.png'); bpy.ops.render.render(write_still=True)
    print('SHOT', key, flush=True)
