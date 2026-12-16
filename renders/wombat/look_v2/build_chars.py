# Wombat film v2, look board step 1: the cast, matched to aadi's refs (refs/aadi/visual_v2, 2026-12-04).
#   blender -b --factory-startup --python build_chars.py -- OUT_DIR [samples]
# Renders square tiles straight to OUT_DIR (EEVEE, works in the cloud):
#   wombat side / three-quarter / front / face, mum from behind with the joey in her backwards pouch,
#   furred pouch joey, pink newborn joey, dingo side / three-quarter / front / face, wombat + dingo to scale.
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, SRC); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src')))
import chars
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(argv[1]) if len(argv) > 1 else 16

bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase
from lib3 import key_outlines
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-35)); sc.collection.objects.link(so)
sky.STATES['outback'] = ('#a9d6f6', '#2f78cf', 0.0)            # deep clear outback blue (aadi refs 12, 13)
sky.build('world'); sky.set_state('outback')

# red-dirt studio floor (ref 12/13 colour) with grain
g = common.box('ground', -30, 60, -30, 30, -0.1, 0.0, [common.toon('reddirt', '#c8744a')]); g['kind'] = 'set'
look.speckle(bpy.data.materials['reddirt'], scale=6.0, dark=(0.86, 0.84, 0.82), light=(1.06, 1.05, 1.03))

# ---- cast. Wombat recoloured from aadi's refs: grizzled grey-brown, dark grey-black nose pad, paler muzzle sides
WOMBAT_PAL = ['#8b7d6e', '#ab9d8c', '#4b4038', '#26211f', '#7b6d60']
wom = chars.wombat('wombat', palette=WOMBAT_PAL)
mum = chars.wombat('mum', palette=WOMBAT_PAL)                   # the rear view with the pouch joey
pj = chars.joey('pouchjoey', palette=['#8f8274', '#b0a392', '#4b4038', '#26211f', '#80725f'], scale=0.24)
din = chars.dingo('dingo')
# bru3D style (aadi 2026-12-04): clean flat colour + cel shadow + thin ink, no painted fur blotches
look.pass2(bodies=('wombat_body', 'mum_body', 'pouchjoey_body', 'newborn_body', 'dingo_body'))

from motion import set_rest, apply
PK = common.toon('newborn_skin', '#f2b5a6'); PD = common.toon('newborn_dark', '#b8584f'); EY = common.toon('newborn_eye', '#5a3a3a')
NBO = []
def nbp(kind, loc, sc_, mat, **kw):
    o = common.prim(kind, 'newborn_part', loc, sc_, mat, **kw)
    for f_ in o.data.polygons: f_.use_smooth = True
    common.outline(o, 0.002); NBO.append(o); return o
X = 12.0                                                           # lying on its side, curled, head tucked down (ref 05)
nbp('uv_sphere', (X, 0, 0.075), (0.12, 0.075, 0.075), PK, segments=40, ring_count=20, rot=(0, math.radians(-12), 0))     # curled body
nbp('uv_sphere', (X + 0.12, 0, 0.085), (0.075, 0.068, 0.068), PK, segments=40, ring_count=20, rot=(0, math.radians(20), 0))   # big head
nbp('uv_sphere', (X + 0.188, 0, 0.065), (0.022, 0.03, 0.022), common.toon('newborn_snout', '#e79a8c'), segments=24, ring_count=12)   # blunt snout
for s_ in (-1, 1):
    nbp('uv_sphere', (X + 0.148, s_ * 0.058, 0.105), (0.014, 0.005, 0.005), EY, segments=16, ring_count=8, rot=(0, math.radians(-20), 0))   # sealed eye slit
    nbp('uv_sphere', (X + 0.1, s_ * 0.055, 0.02), (0.035, 0.016, 0.014), PK, segments=16, ring_count=8, rot=(0, math.radians(-15), 0))  # tiny forelimbs reaching forward
    nbp('uv_sphere', (X + 0.135, s_ * 0.058, 0.014), (0.012, 0.012, 0.008), common.toon('newborn_hand', '#e8a090'), segments=12, ring_count=6)   # grasping hands
    nbp('uv_sphere', (X - 0.09, s_ * 0.045, 0.025), (0.022, 0.012, 0.016), PK, segments=16, ring_count=8)                       # hind-leg buds
class _NB:                                                         # quacks like a rig for only()/cameras
    pass
POS = {'wombat': (0.0, 0.0), 'mum': (6.0, 0.0), 'newborn': (12.0, 0.0), 'dingo': (18.0, 0.0)}
for nm, rig in (('wombat', wom), ('mum', mum), ('dingo', din)):
    set_rest(rig, (*POS[nm], 0.0), 0.0); rigbase.set_expression(rig, 'calm', frame=1)
sc.frame_set(1)

# pouch joey: the backwards pouch opens toward her hind legs, so the joey's head pokes out low under her rump, facing back
set_rest(pj, (6.0 - 0.26, 0.0, 0.035), 180.0); rigbase.set_expression(pj, 'happy', frame=1)
pb = mum.pose.bones['hips']; hp = mum.matrix_world @ pb.head
lip = common.prim('uv_sphere', 'pouch_lip', (hp.x + 0.03, 0.0, 0.095), (0.02, 0.085, 0.06), common.toon('pouchlip', '#4b4038'), segments=24, ring_count=12)
common.outline(lip, 0.002)                                       # the dark pouch opening behind the joey's head

def head(rig):
    p = rig.pose.bones['head']; return rig.matrix_world @ ((p.head + p.tail) / 2)
def mid(rig, dz=0.0):
    p = rig.pose.bones['hips']; q = rig.pose.bones['chest']
    return (rig.matrix_world @ p.head + rig.matrix_world @ q.tail) / 2 + Vector((0, 0, dz))

cd = bpy.data.cameras.new('cam'); cd.lens = 50; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 900
ALL = {'wombat': wom, 'mum': mum, 'pouchjoey': pj, 'dingo': din}
def only(*names):
    for k, r in ALL.items():
        on = k in names
        for o in [r] + list(r.children_recursive): o.hide_render = not on
    lip.hide_render = 'mum' not in names
    for o in NBO: o.hide_render = 'newborn' not in names

VIEWS = []                                                     # (file, visible, cam loc, target, lens)
w, d = mid(wom, 0.05), mid(din, 0.12); wh, dh = head(wom), head(din); m = mid(mum)
VIEWS += [('01_wombat_side', ('wombat',), w + Vector((0.0, -2.3, 0.35)), w, 50),
          ('02_wombat_threeq', ('wombat',), w + Vector((1.55, -1.55, 0.55)), w, 50),
          ('03_wombat_front', ('wombat',), w + Vector((2.1, -0.05, 0.25)), w, 50),
          ('04_wombat_face', ('wombat',), wh + Vector((1.05, -0.6, 0.12)), wh + Vector((0.03, 0, -0.03)), 85),
          ('05_mum_pouch_joey_rear', ('mum', 'pouchjoey'), m + Vector((-1.35, -0.45, 0.08)), m + Vector((-0.2, 0, -0.06)), 50),
          ('06_pouch_joey_close', ('mum', 'pouchjoey'), head(pj) + Vector((-0.55, -0.3, 0.06)), head(pj) + Vector((0.04, 0, 0.0)), 85),
          ('07_newborn_joey', ('newborn',), Vector((12.1, -0.95, 0.32)), Vector((12.04, 0, 0.07)), 85),
          ('08_dingo_side', ('dingo',), d + Vector((0.0, -3.0, 0.2)), d, 50),
          ('09_dingo_threeq', ('dingo',), d + Vector((2.0, -2.0, 0.45)), d, 50),
          ('10_dingo_front', ('dingo',), dh + Vector((1.9, -0.1, -0.05)), d + Vector((0.3, 0, 0.05)), 50),
          ('11_dingo_face', ('dingo',), dh + Vector((0.95, -0.55, 0.05)), dh + Vector((0.05, 0, -0.02)), 85)]

for i, (fn, vis_, loc, tgt, lens) in enumerate(VIEWS):
    f = 10 + i; cd.lens = lens
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for fc in cam.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
for fc in cd.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(VIEWS)), px=3.0)
for i, (fn, vis_, loc, tgt, lens) in enumerate(VIEWS):
    only(*vis_); sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png')
    bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)

# scale: wombat and dingo side by side, same camera
only('wombat', 'dingo'); set_rest(din, (1.3, 0.35, 0.0), 0.0); sc.frame_set(40)
cam.animation_data_clear(); cd.animation_data_clear(); cd.lens = 50
c = Vector((0.6, 0.15, 0.35)); cam.location = c + Vector((0, -4.2, 0.3)); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
key_outlines([40], px=3.0); sc.frame_set(40); sc.render.filepath = os.path.join(OUT, '12_scale.png'); bpy.ops.render.render(write_still=True)
print('CHARS DONE', flush=True)
