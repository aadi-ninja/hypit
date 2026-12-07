# Look board, cast tiles: blender -b --factory-startup --python build_cast.py -- OUT [samples] [only,prefixes] [res]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True); SAMPLES = int(argv[1]) if len(argv) > 1 else 16
ONLY = argv[2].split(',') if len(argv) > 2 and argv[2] != 'all' else None
RES = int(argv[3]) if len(argv) > 3 else 900
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, desert, look
from lib3 import key_outlines
from rigbase import set_expression
from motion import set_rest
from mathutils import Vector
sc = bpy.context.scene
desert.setup_scene(SAMPLES)
desert.PAD[:] = [24.0, 8.0]
desert.build_dunes(plain=True)
C = {}
C['c'] = cast.camel('camel_c'); set_rest(C['c'], (0, 0, 0), 0.0)
C['e'] = cast.camel('camel_e'); set_rest(C['e'], (0, 5, 0), 0.0)          # expressions / close-ups
C['k'] = cast.camel('camel_k'); set_rest(C['k'], (-20, 0, 0), 0.0)         # skinny + hump used up
A = {}
A['a'] = cast.ancestor('anc_a'); set_rest(A['a'], (6, 0, 0), 0.0)
A['e'] = cast.ancestor('anc_e'); set_rest(A['e'], (6, 3, 0), 0.0)
A['s'] = cast.ancestor('anc_s'); set_rest(A['s'], (-5.3, 15.0, 0), 0.0)    # size line-up next to camel_s
C['s'] = cast.camel('camel_s'); set_rest(C['s'], (-2.6, 15.0, 0), 0.0)
for k in C: look.fur(bpy.data.materials['zone_camel_%s_body' % k], along=26, across=80, dark=(0.82, 0.8, 0.84), light=(1.1, 1.08, 1.04))
for k in A: look.fur(bpy.data.materials['zone_anc_%s_body' % k], along=30, across=90, dark=(0.8, 0.78, 0.82), light=(1.1, 1.08, 1.04))
look.pass2(bodies=tuple('camel_%s_body' % k for k in C) + tuple('anc_%s_body' % k for k in A)); desert.black_ink()
cast.set_hunger(C['k'], 1.0); cast.set_hump(C['k'], 1.0)
sc.frame_set(1)
cd = bpy.data.cameras.new('cam'); cd.lens = 50; cd.clip_start = 0.01; cd.clip_end = 600; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = RES
V = []
def T(fn, loc, tgt, lens, mood=None, rig=None): V.append((fn, Vector(loc), Vector(tgt), lens, mood, rig))
S = 1.9; ac = Vector((6, 0, 0)); SA = 0.62
T('01_camel_side', (0.05, -7.2, 1.35), (0.05, 0, 1.25), 40)
T('02_camel_threeq', (4.2, -4.6, 2.0), (0.1, 0, 1.2), 40)
T('03_camel_front', (6.0, -0.6, 1.9), (0.5, 0, 1.4), 40)
T('04_camel_back', (-4.6, 3.2, 2.3), (0, 0, 1.2), 40)
T('05_anc_side', ac + Vector((0.0, -1.6, 0.3)), ac + Vector((0.02, 0, 0.27)), 45)
T('06_anc_threeq', ac + Vector((1.0, -1.0, 0.45)), ac + Vector((0.05, 0, 0.26)), 45)
T('07_anc_front', ac + Vector((1.5, -0.3, 0.35)), ac + Vector((0.2, 0, 0.3)), 45)
ce = Vector((0, 5, 0)); hd = ce + Vector((1.0 * S, 0, 1.12 * S))
T('08_head_side', hd + Vector((0.0, -1.25, 0.05)), hd, 50)
T('09_head_threeq', hd + Vector((0.95, -0.8, 0.1)), hd + Vector((0.05, 0, -0.03)), 50)
T('10_eye_lashes', ce + Vector((1.0 * S + 0.25, -0.62, 1.22 * S)), ce + Vector((1.02 * S, 0, 1.17 * S)), 50)
T('11_nose_lips', ce + Vector((1.62 * S, -0.35, 1.13 * S)), ce + Vector((1.17 * S, 0, 1.08 * S)), 50)
FT = ce + Vector((0.37 * S, -0.11 * S, 0.0))
T('12_foot', FT + Vector((0.5, -0.29, 0.3)), FT + Vector((0.04, 0, 0.05)), 50)   # front 3/4, a little above: both toes + the cleft (checker v3)
T('13_happy', hd + Vector((1.25, -1.05, 0.12)), hd + Vector((0.06, 0, -0.03)), 50, 'happy', 'e')
T('14_scared', hd + Vector((1.25, -1.05, 0.12)), hd + Vector((0.06, 0, -0.03)), 50, 'scared', 'e')
T('15_determined', hd + Vector((1.25, -1.05, 0.12)), hd + Vector((0.06, 0, -0.03)), 50, 'determined', 'e')
T('16_skinny_hump_gone', (-20 + 2.5, -6.8, 1.6), (-20 + 0.05, 0, 1.25), 40)
T('17_size', (-3.6, 15 - 6.4, 1.0), (-3.6, 15, 0.95), 40)
T('19_anc_foot', ac + Vector((0.5, -0.45, 0.09)), ac + Vector((0.2 * SA + 0.02, -0.065 * SA, 0.02)), 50)
T('18_anc_scared', ac + Vector((0, 3, 0)) + Vector((0.75, -0.6, 0.42)), ac + Vector((0, 3, 0)) + Vector((0.33, 0, 0.36)), 50, 'scared', 'ae')
for i, (fn, loc, tgt, lens, mood, rig) in enumerate(V):
    f = 10 + i; cd.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    cast.set_mood(C['e'], mood if rig == 'e' else 'calm', frame=f)
    set_expression(A['e'], mood if rig == 'ae' else 'calm', frame=f)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(V)), px=3.4)
for i, (fn, *_r) in enumerate(V):
    if ONLY and not any(fn.startswith(o) for o in ONLY): continue
    sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
print('CAST DONE', flush=True)
