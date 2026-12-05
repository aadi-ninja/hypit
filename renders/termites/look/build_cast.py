# Termite film, look board: the cast tiles (bru3D style).
#   blender -b --factory-startup --python build_cast.py -- OUT_DIR [samples] [only=worker,soldier,...]
# Termites stand on a mound-soil floor in macro units; the aardvark on savanna soil in metres (separate area, x=100).
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
ONLY = set(argv[2].split('=')[1].split(',')) if len(argv) > 2 and argv[2].startswith('only=') else None
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, common, sky, look
from lib3 import key_outlines
from rigbase import set_expression
from motion import set_rest
from mathutils import Vector

sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-35)); sc.collection.objects.link(so)
sky.STATES['savanna'] = ('#bfe3fa', '#4b93d8', 0.0)
sky.build('world'); sky.set_state('savanna')
g = common.box('ground', -40, 160, -40, 40, -0.1, 0.0, [common.toon('soil', '#c9824e')]); g['kind'] = 'set'
look.speckle(bpy.data.materials['soil'], scale=6.0, dark=(0.86, 0.84, 0.82), light=(1.06, 1.05, 1.03))

POS = {'worker': (0, 0), 'soldier': (3, 0), 'alate': (6, 0), 'queen': (20, 0), 'aardvark': (100, 0)}
R = {}
R['worker'] = cast.termite('worker'); R['soldier'] = cast.termite('soldier'); R['alate'] = cast.termite('alate')
R['queen'] = cast.termite('queen'); R['aardvark'] = cast.aardvark()
# queen's attendants: two workers beside her head, for scale (true size)
R['w2'] = cast.termite('worker', 'w2'); R['w3'] = cast.termite('worker', 'w3')
look.pass2(bodies=tuple(r.name.replace('_rig', '') + '_body' for r in R.values()))
for k, r in R.items():
    if k in POS: set_rest(r, (*POS[k], 0.0), 0.0)
set_rest(R['w2'], (20.1, -0.95, 0.0), math.radians(120)); set_rest(R['w3'], (19.4, 0.75, 0.0), math.radians(-60))
sc.frame_set(1)

def head(r):
    p = r.pose.bones['head']; return r.matrix_world @ ((p.head + p.tail) / 2)
def mid(r, dz=0.0):
    p = r.pose.bones['hips']; q = r.pose.bones['chest']
    return (r.matrix_world @ p.head + r.matrix_world @ q.tail) / 2 + Vector((0, 0, dz))

cd = bpy.data.cameras.new('cam'); cd.lens = 50; cd.clip_start = 0.005; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 900
def only(*names):
    for k, r in R.items():
        on = k in names
        for o in [r] + list(r.children_recursive): o.hide_render = not on

w = mid(R['worker'], 0.01); wh = head(R['worker']); s_ = mid(R['soldier'], 0.02); sh = head(R['soldier'])
a = mid(R['alate'], 0.05); ah = head(R['alate']); qh = head(R['queen']); A = mid(R['aardvark']); Ah = head(R['aardvark'])
V = []   # (file, visible, cam loc, target, lens, expression for termites or None)
V += [('01_worker_side', ('worker',), w + Vector((0.0, -1.0, 0.12)), w, 50, 'calm'),
      ('02_worker_threeq', ('worker',), w + Vector((0.7, -0.7, 0.35)), w, 50, 'calm'),
      ('03_worker_front', ('worker',), wh + Vector((0.6, -0.04, 0.08)), w + Vector((0.08, 0, 0)), 50, 'calm'),
      ('04_worker_happy', ('worker',), wh + Vector((0.42, -0.14, 0.13)), wh + Vector((0.03, 0, -0.005)), 60, 'happy'),
      ('05_worker_scared', ('worker',), wh + Vector((0.42, -0.14, 0.13)), wh + Vector((0.03, 0, -0.005)), 60, 'scared'),
      ('06_worker_determined', ('worker',), wh + Vector((0.42, -0.14, 0.13)), wh + Vector((0.03, 0, -0.005)), 60, 'determined'),
      ('07_soldier_side', ('soldier',), s_ + Vector((0.08, -1.2, 0.14)), s_ + Vector((0.08, 0, 0)), 50, 'calm'),
      ('08_soldier_threeq', ('soldier',), s_ + Vector((0.9, -0.75, 0.4)), s_ + Vector((0.06, 0, 0)), 50, 'determined'),
      ('09_soldier_face', ('soldier',), sh + Vector((0.45, -0.25, 0.1)), sh + Vector((0.05, 0, -0.02)), 60, 'determined'),
      ('10_alate_threeq', ('alate',), a + Vector((1.2, -1.2, 0.8)), a + Vector((-0.12, 0, 0)), 50, 'calm'),
      ('11_queen_threeq', ('queen', 'w2', 'w3'), Vector((21.9, -2.6, 1.4)), Vector((19.0, 0.1, 0.3)), 50, 'calm'),
      ('12_queen_face', ('queen', 'w2', 'w3'), qh + Vector((1.0, -1.0, 0.55)), qh + Vector((-0.35, 0, 0.05)), 50, 'calm'),
      ('13_aardvark_side', ('aardvark',), A + Vector((0.0, -3.4, 0.1)), A + Vector((-0.05, 0, -0.05)), 50, None),
      ('14_aardvark_threeq', ('aardvark',), A + Vector((2.4, -2.3, 0.6)), A, 50, None),
      ('15_aardvark_front', ('aardvark',), Ah + Vector((2.2, -0.1, 0.05)), A + Vector((0.3, 0, 0.05)), 50, None),
      ('16_aardvark_face', ('aardvark',), Ah + Vector((0.95, -0.7, 0.15)), Ah + Vector((0.0, 0, 0.02)), 70, None)]
if ONLY: V = [v for v in V if any(n in v[0] for n in ONLY)]
for i, (fn, vis_, loc, tgt, lens, ex) in enumerate(V):
    f = 10 + i; cd.lens = lens
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    for k in ('worker', 'soldier', 'alate', 'queen', 'w2', 'w3'):
        set_expression(R[k], ex or 'calm', frame=f)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(V)), px=2.6)
for i, (fn, vis_, *_r) in enumerate(V):
    only(*vis_); sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png')
    bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
print('CAST DONE', flush=True)
