# Rabbit vs fox look v3 (fresh, 16 Dec 2026): the cast in our wombat/beaver style (flat colour, cel shadow, thin ink),
# body structure true to the species, cuteness/proportions from aadi's Little Wild refs 16-18.
#   blender -b --factory-startup --python build_chars.py -- OUT_DIR [samples]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (os.path.join(R, 'wombat', 'src'), os.path.join(R, 'library'), os.path.join(R, 'library', 'rigs'), os.path.join(R, 'library', 'motion'), os.path.join(R, 'beaver-v3', 'src')):
    sys.path.insert(0, p)
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
ONLY = argv[2].split(',') if len(argv) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase, lagomorph, vulpes
from lib3 import key_outlines
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.4; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-35)); sc.collection.objects.link(so)
sky.STATES['meadow'] = ('#cfe9f7', '#7fb8e6', 0.0); sky.build('world'); sky.set_state('meadow')
g = common.box('ground', -30, 60, -30, 30, -0.1, 0.0, [common.toon('meadow', '#8cc55a')]); g['kind'] = 'set'
look.speckle(bpy.data.materials['meadow'], scale=9.0, dark=(0.88, 0.9, 0.86), light=(1.06, 1.06, 1.03))

mum = lagomorph.build('mother', name='mum'); sit = lagomorph.build('mother', name='sit')
kit = lagomorph.build('kit', name='kit')
nbs = [lagomorph.build('newborn', name='nb%d' % i) for i in range(5)]
fox = vulpes.build('fox', name='fox')
look.pass2(bodies=('mum_body', 'sit_body', 'kit_body', 'fox_body') + tuple('nb%d_body' % i for i in range(5)))
from motion import set_rest
POS = {'mum': (0, 0), 'sit': (4, 0), 'kit': (8, 0), 'fox': (16, 0)}
for nm, rig in (('mum', mum), ('sit', sit), ('kit', kit), ('fox', fox)): set_rest(rig, (*POS[nm], 0.0), 0.0)
for i, r in enumerate(nbs): set_rest(r, (12.0 + (i - 2) * 0.1, (i % 2) * 0.03 - 0.015, 0.0), (i - 2) * 8.0)
for i, r in enumerate(nbs): rigbase.set_expression(r, 'sleepy', frame=1)
rigbase.set_expression(fox, os.environ.get('FOXEX', 'calm'), frame=1)
# the mother sits up (ref 17): body pitched up on her haunches, front paws together on the ground
hb = sit.pose.bones['hips']; hb.rotation_euler = (math.radians(float(os.environ.get('SITX', '38'))), 0, 0)
sit.pose.bones['chest'].rotation_euler = (math.radians(float(os.environ.get('SITC', '0'))), 0, 0)
cb = sit.pose.bones['head']; cb.rotation_euler = (math.radians(float(os.environ.get('SITH', '-28'))), 0, 0)
sc.frame_set(1)
import json
for sd in ('L', 'R'):
    t = bpy.data.objects.get('sit_ik_F' + sd)
    if t: t.location = Vector(t.location) + Vector((float(os.environ.get('SITFX', '-0.05')), 0, 0))
sc.frame_set(1)
fu = sit.matrix_world @ sit.pose.bones['fuL'].head; print('SHOULDER', tuple(round(v, 3) for v in fu), flush=True)
for bn in ('fuL', 'flL', 'fuR', 'flR'): sit.pose.bones[bn].ik_stretch = 0.6      # legs stretch to reach the floor (long thin front legs, ref 17)
for sd in ('L', 'R'):                                    # front paws straight down under the shoulder, on the floor
    t = bpy.data.objects.get('sit_ik_F' + sd)
    if t: t.location = (fu.x + 0.012, t.location.y, t.location.z)
sc.frame_set(1)
def head(rig):
    p = rig.pose.bones['head']; return rig.matrix_world @ ((p.head + p.tail) / 2)
def mid(rig, dz=0.0):
    p = rig.pose.bones['hips']; q = rig.pose.bones['chest']
    return (rig.matrix_world @ p.head + rig.matrix_world @ q.tail) / 2 + Vector((0, 0, dz))
cd = bpy.data.cameras.new('cam'); cd.lens = 50; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('RES', '900'))
ALL = {'mum': [mum], 'sit': [sit], 'kit': [kit], 'nb': nbs, 'fox': [fox]}
def only(*names):
    for k, rs in ALL.items():
        for r in rs:
            for o in [r] + list(r.children_recursive): o.hide_render = k not in names
m, s_, k, f = mid(mum, 0.02), mid(sit, 0.05), mid(kit, 0.0), mid(fox, 0.02); mh, kh, fh, sh = head(mum), head(kit), head(fox), head(sit)
nbc = Vector((12.0, 0, 0.03))
VIEWS = [('01_rabbit_side', ('mum',), m + Vector((0, -1.05, 0.12)), m, 50),
         ('02_rabbit_threeq', ('mum',), m + Vector((0.75, -0.75, 0.25)), m, 50),
         ('03_rabbit_front', ('mum',), m + Vector((1.0, -0.05, 0.12)), m + Vector((0, 0, 0.02)), 50),
         ('04_rabbit_face', ('mum',), mh + Vector((0.42, -0.3, 0.05)), mh + Vector((0, 0, 0.03)), 85),
         ('05_mother_sits', ('sit',), s_ + Vector((0.15, -1.0, 0.1)), s_ + Vector((0.02, 0, 0.04)), 50),
         ('06_newborn_kits', ('nb',), nbc + Vector((0.15, -0.6, 0.25)), nbc, 70),
         ('07_kit_3weeks', ('kit',), k + Vector((0.35, -0.45, 0.12)), k + Vector((0.01, 0, 0.02)), 60),
         ('08_fox_side', ('fox',), f + Vector((0.05, -2.3, 0.15)), f + Vector((-0.05, 0, 0)), 50),
         ('09_fox_threeq', ('fox',), f + Vector((1.6, -1.5, 0.35)), f, 50),
         ('10_fox_front', ('fox',), fh + Vector((1.3, -0.08, -0.05)), f + Vector((0.2, 0, 0.05)), 50),
         ('11_fox_face', ('fox',), fh + Vector((0.55, -0.42, 0.03)), fh + Vector((0.04, 0, -0.01)), 85)]
if ONLY: VIEWS = [v for v in VIEWS if v[0][:2] in ONLY]
for i, (fn, vis_, loc, tgt, lens) in enumerate(VIEWS):
    fr = 10 + i; cd.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_euler', frame=fr); cd.keyframe_insert('lens', frame=fr)
for a in (cam, cd):
    for fc in a.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(VIEWS)), px=3.0)
look.smooth(bodies=('mum_body', 'sit_body', 'kit_body', 'fox_body') + tuple('nb%d_body' % i for i in range(5)))
for i, (fn, vis_, loc, tgt, lens) in enumerate(VIEWS):
    only(*vis_); sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
if not ONLY or '12' in ONLY:                      # scale: rabbit and fox side by side
    only('mum', 'fox'); set_rest(mum, (16.55, 0.3, 0.0), 0.0); sc.frame_set(40)
    cam.animation_data_clear(); cd.animation_data_clear(); cd.lens = 50
    c = Vector((16.2, 0.15, 0.25)); cam.location = c + Vector((0, -2.8, 0.25)); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    key_outlines([40], px=3.0); sc.frame_set(40); sc.render.filepath = os.path.join(OUT, '12_scale.png'); bpy.ops.render.render(write_still=True)
if not ONLY or '13' in ONLY:                      # nest test (ref 17): mother sits up over her pink newborns, chamber colours
    only('sit', 'nb'); rigbase.set_expression(fox, 'calm', frame=50)
    for i, r in enumerate(nbs): set_rest(r, (4.0 + (i - 2) * 0.105, -0.16 + (i % 2) * 0.03, 0.0), 180.0 * (i % 2) + (i - 2) * 6.0)
    wall = common.box('chamber_wall', 2.5, 5.5, 0.35, 0.6, 0.0, 1.2, [common.toon('soil_dark', '#6b4528')]); look.speckle(bpy.data.materials['soil_dark'], scale=12.0)
    flo = common.box('chamber_floor', 2.5, 5.5, -1.0, 0.35, -0.02, 0.004, [common.toon('nest_floor', '#b98a55')])
    for j in range(140):                         # loose straw
        import random; random.seed(j)
        st = common.prim('cylinder', 'straw', (4.0 + random.uniform(-0.45, 0.45), random.uniform(-0.35, 0.2), 0.006), (0.0025, 0.0025, random.uniform(0.03, 0.06)), common.toon('straw', '#e2c27a'),
                         rot=(math.radians(90), 0, random.uniform(0, 6.3)), vertices=6)
    sc.frame_set(50); cam.animation_data_clear(); cd.animation_data_clear(); cd.lens = 50
    c = Vector((4.0, 0.0, 0.14)); cam.location = c + Vector((0.05, -1.25, 0.18)); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    key_outlines([50], px=3.0); sc.frame_set(50); sc.render.filepath = os.path.join(OUT, '13_nest.png'); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'cast.blend'))
print('CHARS DONE', flush=True)
