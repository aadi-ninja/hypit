# Look board, cast tiles: blender -b --factory-startup --python build_cast.py -- OUT [samples]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True); SAMPLES = int(argv[1]) if len(argv) > 1 else 16
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, field, sky, look, common
from lib3 import key_outlines
from rigbase import set_expression
from motion import set_rest
from mathutils import Vector
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-30)); sc.collection.objects.link(so)
sky.STATES['field'] = ('#d6efff', '#5aa2e0', 0.0); sky.build('world'); sky.set_state('field')
g = common.box('ground', -6, 12, -6, 12, -0.1, 0.0, [common.toon('fieldsoil', field.SOIL_TOP)]); g['kind'] = 'set'
look.speckle(bpy.data.materials['fieldsoil'], scale=9.0, dark=(0.7, 0.66, 0.62), light=(1.12, 1.1, 1.05))
import random; rnd = random.Random(3); pm = [common.toon('peb' + c, c) for c in ('#e0d6c2', '#b9a48a', '#cdbfa6')]
for i in range(500):
    x, y = rnd.uniform(-1.5, 4.0), rnd.uniform(-1.5, 2.5); r = rnd.uniform(0.003, 0.01)
    o = common.prim('uv_sphere', 'pebble', (x, y, r * 0.2), (r, r * 0.8, r * 0.5), pm[i % 3], segments=8, ring_count=5); common.outline(o, 0.0008)
# hamsters: rest, pouch-full, three moods
H = {}
for k, pos in (('h', (0, 0)), ('hp', (0, 0.6)), ('he', (0, 1.2))):
    H[k] = cast.hamster('hamster_' + k)
    look.fur(bpy.data.materials['zone_hamster_%s_body' % k], along=40, across=130, dark=(0.8, 0.78, 0.82), light=(1.12, 1.1, 1.06))
    set_rest(H[k], (*pos, 0.0), 0.0)
look.pass2(bodies=tuple('hamster_%s_body' % k for k in H))
cast.set_pouch(H['hp'], 1.0)
# snakes: S-curve on the ground; raised-head pose; and a coil for the size tile
X0 = 2.0
s_pts = [(X0, 0, 0.012), (X0 + 0.12, 0.0, 0.01), (X0 + 0.28, 0.16, 0), (X0 + 0.5, 0.2, 0), (X0 + 0.68, 0.02, 0), (X0 + 0.85, -0.2, 0), (X0 + 1.05, -0.22, 0),
         (X0 + 1.22, -0.02, 0), (X0 + 1.38, 0.18, 0), (X0 + 1.6, 0.2, 0), (X0 + 1.85, 0.02, 0), (X0 + 2.2, -0.05, 0), (X0 + 2.5, 0, 0)]
SB, SP = cast.snake('snakeA', s_pts)
Y1 = 1.4
r_pts = [(X0 + 0.0, Y1, 0.26), (X0 + 0.08, Y1, 0.28), (X0 + 0.17, Y1 + 0.02, 0.25), (X0 + 0.24, Y1 + 0.03, 0.15), (X0 + 0.27, Y1, 0.05), (X0 + 0.33, Y1 - 0.03, 0.01), (X0 + 0.5, Y1 + 0.12, 0),
         (X0 + 0.7, Y1 + 0.18, 0), (X0 + 0.85, Y1 + 0.0, 0), (X0 + 0.9, Y1 - 0.2, 0), (X0 + 1.1, Y1 - 0.3, 0), (X0 + 1.35, Y1 - 0.15, 0), (X0 + 1.5, Y1 + 0.1, 0), (X0 + 1.75, Y1 + 0.2, 0), (X0 + 2.1, Y1 + 0.1, 0), (X0 + 2.4, Y1, 0)]
RB, RP = cast.snake('snakeB', r_pts)
bpy.data.objects['snakeB_tongue'].hide_render = False
# size tile: the hamster next to the full stretched-out snake (13x her length)
YS = -1.2
SC, SCP = cast.snake('snakeC', [(0.4 + k * 0.25, YS, 0.0) + () for k in range(10)][:1] + [(0.4 + 0.25 * k, YS + 0.03 * math.sin(k * 1.3), 0.0) for k in range(1, 10)])
H['hs'] = cast.hamster('hamster_hs'); look.fur(bpy.data.materials['zone_hamster_hs_body'], along=40, across=130, dark=(0.8, 0.78, 0.82), light=(1.12, 1.1, 1.06)); look.pass2(bodies=('hamster_hs_body',))
set_rest(H['hs'], (0.12, YS, 0.0), 0.0)
sc.frame_set(1)
cd = bpy.data.cameras.new('cam'); cd.lens = 50; cd.clip_start = 0.003; cd.clip_end = 300; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 900
V = []
def T(fn, loc, tgt, lens, mood=None): V.append((fn, Vector(loc), Vector(tgt), lens, mood))
c0 = Vector((0.0, 0, 0.04)); cp = Vector((0.0, 0.6, 0.04)); ce = Vector((0.0, 1.2, 0.045))
T('01_hamster_threeq', c0 + Vector((0.24, -0.24, 0.1)), c0 + Vector((0.005, 0, 0)), 50)
T('02_hamster_side', c0 + Vector((0.0, -0.36, 0.03)), c0 + Vector((0.005, 0, 0)), 50)
T('03_hamster_front', c0 + Vector((0.3, -0.03, 0.05)), c0 + Vector((0.03, 0, 0.005)), 50)
T('04_hamster_back', c0 + Vector((-0.26, 0.17, 0.1)), c0, 50)
T('05_pouch_full', cp + Vector((0.22, -0.16, 0.07)), cp + Vector((0.035, 0, 0.0)), 50)
T('06_pouch_front', cp + Vector((0.27, -0.02, 0.04)), cp + Vector((0.04, 0, 0.0)), 50)
T('07_happy', ce + Vector((0.17, -0.1, 0.035)), ce + Vector((0.05, 0, 0.0)), 60, 'happy')
T('08_scared', ce + Vector((0.17, -0.1, 0.035)), ce + Vector((0.05, 0, 0.0)), 60, 'scared')
T('09_determined', ce + Vector((0.17, -0.1, 0.035)), ce + Vector((0.05, 0, 0.0)), 60, 'determined')
T('10_snake_full', (X0 + 1.25, -2.1, 1.0), (X0 + 1.25, -0.05, 0.0), 40)
T('11_snake_head_side', (X0 + 0.05, -0.2, 0.03), (X0 + 0.05, 0, 0.02), 60)
T('12_snake_head_threeq', (X0 - 0.13, -0.12, 0.08), (X0 + 0.04, 0, 0.015), 60)
T('13_snake_raised', (X0 - 0.3, Y1 - 0.6, 0.2), (X0 + 0.22, Y1, 0.14), 45)
T('14_size_vs_snake', (1.25, YS - 2.6, 0.9), (1.25, YS, 0.0), 40)
for i, (fn, loc, tgt, lens, mood) in enumerate(V):
    f = 10 + i; cd.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    set_expression(H['he'], mood or 'calm', frame=f)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(V)), px=2.6)
pass  # metaball mesh is already dense (res 0.005); subsurf took 10 GB per process. look.smooth(bodies=tuple('hamster_%s_body' % k for k in H))
ONLY = argv[2].split(',') if len(argv) > 2 else None
for i, (fn, *_r) in enumerate(V):
    if ONLY and not any(fn.startswith(o) for o in ONLY): continue
    sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
print('CAST DONE', flush=True)
