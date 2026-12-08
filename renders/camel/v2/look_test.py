# Camel v2 look test: approved desert set + the REAL rigged camel (toon2: 3 bands + Line Art creases), Lockopia framing.
#   blender -b --factory-startup --python look_test.py -- OUT [res=540] [samples=8]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (HERE, os.path.join(R, 'camel', 'src'), os.path.join(R, 'library', 'motion'), os.path.join(R, 'wombat', 'src'), os.path.join(R, 'beaver-v3', 'src')): sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 8))
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import desert, toon2, camel2
from lib3 import key_outlines
from mathutils import Vector
sc = bpy.context.scene
so = desert.setup_scene(SAMPLES, res=(RES, RES * 16 // 9))
desert.PAD[:] = [24.0, 8.0]; desert.build_dunes()
desert.acacia((-6.0, 9.0, desert.G(-6.0, 9.0)), h=4.2, R_=3.2, seed=4); desert.dry_shrubs(n=18, ring=(4, 22), seed=5)
cast = bpy.data.collections.new('cast'); sc.collection.children.link(cast)
def camel(nm, pos, heading, leg, neck, hump, size, clip='WalkCycle', frame0=0):
    root, arm, meshes = camel2.load_camel(nm, cast)
    root.scale = tuple(v * size for v in root.scale); camel2.turn(root, heading); root.location = Vector(pos)
    camel2.set_stage(root, arm, meshes[0], leg, neck, hump)
    arm.animation_data.action = None; camel2.play(arm, clip, offset=frame0)
    return root, arm, meshes
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o, do_unlink=True)
anc = camel('anc', (0.0, 0.0, 0.0), math.radians(-90), 0.5, 0.5, 0.0, 0.62)       # the ancestor (faces +x)
mid = camel('mid', (4.2, 1.0, 0.0), math.radians(-90), 1.0, 0.5, 0.0, 0.85, 'Idle_02')
big = camel('big', (9.0, 1.0, 0.0), math.radians(-90), 1.0, 1.0, 1.0, 1.0, 'Idle_01')
toon2.toonify_objects(anc[2] + mid[2] + big[2], val=1.5, sat=1.45, cuts=(float(OPT.get('c0', 0.9)), float(OPT.get('c1', 1.6))), shadow_tint=(0.6, 0.45, 0.55), mid=0.88, light=1.05)
toon2.ink(cast, thickness=max(3, RES // 180), crease_deg=120)
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.02; cd.clip_end = 900; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def head(a): return a[1].matrix_world @ a[1].pose.bones['Head_018'].head
SHOTS = []
def shot(key, frame, loc_fn, tgt_fn, lens):
    SHOTS.append((key, frame, loc_fn, tgt_fn, lens))
shot('L01_map', 10, lambda: Vector((6, -10, 16)), lambda: Vector((0.5, 1.5, 0)), 28)
shot('L02_ancestor_walk', 14, lambda: Vector((1.0, -3.2, 0.55)), lambda: Vector((0.25, 0, 0.45)), 32)
shot('L03_camel_hero', 30, lambda: Vector((12.5, -3.6, 0.5)), lambda: Vector((9.0, 1.0, 1.25)), 30)
shot('L04_camel_head', 40, lambda: head(big) + Vector((0.95, -0.75, 0.0)), lambda: head(big) + Vector((0.1, 0.0, -0.08)), 42)
shot('L05_stages', 20, lambda: Vector((4.6, -13.5, 1.6)), lambda: Vector((4.6, 1.0, 1.0)), 24)
for key, f, lf, tf, lens in SHOTS:
    sc.frame_set(f)
    for a in (anc, mid, big): camel2.ground(a[0], a[2])
    bpy.context.view_layer.update()
    l = lf(); t = tf(); cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    key_outlines([f], px=2.0)
    sc.render.filepath = os.path.join(OUT, key + '.png'); bpy.ops.render.render(write_still=True)
    print('SHOT', key, flush=True)
