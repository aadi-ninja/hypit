# Termite film, look board: the sets.
#   blender -b --factory-startup --python build_sets.py -- OUT_DIR [samples] [only=S1,S3]
# S1 savanna wide with the cathedral mound (aadi refs 06/07)   S2 mound close (flutes, holes)   S3 cutaway of the whole mound
# S4 macro fungus farm with workers (termite units)          S5 macro royal chamber with the queen   S6 aardvark vs mound scale
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out_sets'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
ONLY = set(argv[2].split('=')[1].split(',')) if len(argv) > 2 and argv[2].startswith('only=') else None
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)      # bru3D: softer, lighter cel shadow (aadi 2026-12-05)
import cast, mound, common, sky, look, savanna
from lib3 import key_outlines
from rigbase import set_expression
from motion import set_rest
from mathutils import Vector

sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(5)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(52), math.radians(8), math.radians(-40)); sc.collection.objects.link(so)
sky.STATES['savanna'] = ('#f6e6c4', '#4f8fd0', 0.0)            # warm golden horizon, deep blue top (refs 06/07)
sky.build('world'); sky.set_state('savanna')
SETS = {}
def group(name):
    c = common.coll(name); SETS[name] = c; return c

# ---------------- outside world (metres), mound at the origin
C1 = group('outside')
gr = common.box('ground', -80, 80, -80, 120, -0.2, 0.0, [common.toon('veld', '#c79a55')], col=C1); gr['kind'] = 'set'
look.speckle(bpy.data.materials['veld'], scale=3.0, dark=(0.85, 0.83, 0.8), light=(1.06, 1.05, 1.02))
apron = common.prim('uv_sphere', 'apron', (0, 0.2, -0.02), (2.6, 2.4, 0.06), common.toon('apron', '#b9673a'), segments=48, ring_count=12, col=C1)
common.disp(apron, 0.04, 0.6); apron['kind'] = 'set'
M = mound.spire('mound', H=5.5, seed=3, col=C1)
GC = ['#d6b25e', '#c9a24f', '#e2c26c', '#b8994c']
savanna.build('drygrass', x0=-14, x1=14, y0=-16, y1=10, z=0.0, height=0.45, density=12, colors=GC, seed=2, clip=(0, 0.2, 2.6), col=C1)
savanna.build('drygrass', x0=-40, x1=40, y0=10, y1=60, z=0.0, height=0.4, density=1.5, colors=GC, seed=5, ink=0.0, col=C1)
for i, (x, y, h) in enumerate(((-9, 14, 4.2), (12, 22, 5.0), (-20, 35, 4.6), (25, 40, 4.0), (-4, 45, 3.8))):
    savanna.build('acacia', loc=(x, y, 0), height=h, radius=h * 0.62, seed=i, col=C1)
for i, (x, y) in enumerate(((-6, 6), (5, 9), (8, 3), (-12, 4), (15, 12))):
    t = __import__('trees'); t.build('bush', loc=(x, y, 0), radius=random.Random(i).uniform(0.5, 0.8), leaf=['#7f9b4a', '#8ca655', '#6f8c42'][i % 3], seed=i, col=C1)
hl = savanna.build('hills', loc=(0, 70, -1.5), size=4.0, col=C1)
for i, (x, z) in enumerate(((-18, 16), (6, 20), (24, 15))):
    sky.build('clouds', loc=(x, 70, z), size=4.0, seed=i, col=C1)
AV = cast.aardvark('aardvark'); look.pass2(bodies=('aardvark_body',))
set_rest(AV, (2.6, -1.4, 0.0), math.radians(160))

# ---------------- cutaway (metres), far off at x = 300
C3 = group('cutaway')
MC = mound.spire('mound_cut', H=5.5, seed=3, cut=True, col=C3)
soil = mound.cut_soil('soil', depth=9.0, w=16.0, back=4.0, col=C3)
cg = common.box('cground', -60, 60, 4.0, 90, -0.2, 0.0, [bpy.data.materials['veld']], col=C3); cg['kind'] = 'set'
savanna.build('hills', loc=(0, 70, -1.5), size=4.0, col=C3)
mound.cut_face_decals('inside', H=5.5, col=C3)
WET = common.toon('wet', '#3b5a78')
for k, x1 in enumerate((-1.3, 1.1, 0.2)):        # water at the bottom of each well
    common.prim('uv_sphere', 'water', (x1, -0.02, -4.12), (0.1, 0.01, 0.05), WET, segments=16, ring_count=8, col=C3)
rnd = random.Random(4)
for k, (x, z) in enumerate(((-0.6, 0.45), (0.6, 0.5), (-0.35, 0.85), (0.4, 0.9), (0.0, 1.05), (-0.75, 0.15), (0.75, 0.2))):
    mound.combs('comb%d' % k, (x, -0.04, z), size=0.17, seed=k, col=C3)
for o in list(C3.all_objects):
    if o.parent is None: o.location.x += 300
look.speckle(bpy.data.materials['mound_lat'], scale=4.0, dark=(0.84, 0.82, 0.8), light=(1.08, 1.06, 1.03))

# ---------------- macro fungus farm (termite units, 1 = 1.2 cm), at x = 600
C4 = group('macro')
fl = common.box('mfloor', 590, 612, -6, 6, -0.2, 0.0, [common.toon('mfloor', '#9a4a28')], col=C4); fl['kind'] = 'set'
look.speckle(bpy.data.materials['mfloor'], scale=12.0, dark=(0.82, 0.8, 0.78), light=(1.08, 1.06, 1.03))
wall = common.prim('uv_sphere', 'mwall', (600, 0.5, 0.0), (11.0, 8.0, 5.5), common.toon('mwall', '#8a3c20'), segments=64, ring_count=32, col=C4)
for f in wall.data.polygons: f.flip() if False else None
common.disp(wall, 0.03, 0.15); wall['kind'] = 'set'
mound.combs('mcomb', (600.0, 1.4, 0.75), size=2.2, seed=9, col=C4)
mound.combs('mcomb2', (603.8, 2.6, 0.9), size=1.8, seed=11, col=C4)
W = []
for k, (x, y, hd) in enumerate(((598.4, -0.9, 30), (599.6, -1.3, 95), (601.4, -0.8, 160), (602.4, -1.6, 210))):
    w = cast.termite('worker', 'mw%d' % k); W.append(w); set_rest(w, (x, y, 0.0), math.radians(hd))
S = cast.termite('soldier', 'ms'); set_rest(S, (597.0, -0.4, 0.0), math.radians(-20))

# ---------------- macro royal chamber with the queen (termite units), at x = 900
C5 = group('royal')
fl2 = common.box('rfloor', 885, 915, -8, 8, -0.2, 0.0, [bpy.data.materials['mfloor']], col=C5); fl2['kind'] = 'set'
dome = common.prim('uv_sphere', 'rdome', (899.5, 0.5, 0.0), (8.0, 6.0, 3.4), common.toon('rdome', '#9c4626'), segments=64, ring_count=32, col=C5)
common.disp(dome, 0.03, 0.15); dome['kind'] = 'set'
Q = cast.termite('queen', 'rq'); set_rest(Q, (901.0, 0.6, 0.0), math.radians(-12))
RW = []
for k, (x, y, hd) in enumerate(((901.6, -0.5, 150), (900.0, -1.0, 100), (898.0, -1.0, 60), (896.6, 1.9, -30), (902.4, 1.5, -150))):
    w = cast.termite('worker', 'rw%d' % k); RW.append(w); set_rest(w, (x, y, 0.0), math.radians(hd))
look.pass2(bodies=tuple(o.name for o in bpy.data.objects if o.name.endswith('_body')))
sc.frame_set(1)

cd = bpy.data.cameras.new('cam'); cd.lens = 35; cd.clip_start = 0.01; cd.clip_end = 600; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = 900; sc.render.resolution_y = 1600
V = [('S1_savanna_wide', 'outside', Vector((7.5, -13.0, 2.2)), Vector((0.5, 0, 2.8)), 26),
     ('S2_mound_close', 'outside', Vector((3.6, -4.4, 1.2)), Vector((0, 0, 1.6)), 30),
     ('S3_cutaway', 'cutaway', Vector((300.0, -12.5, 0.4)), Vector((300.0, 0, 0.3)), 30),
     ('S4_fungus_farm', 'macro', Vector((602.8, -3.8, 1.7)), Vector((600.3, 0.6, 0.6)), 28),
     ('S5_royal_chamber', 'royal', Vector((902.6, -2.3, 1.25)), Vector((899.4, 0.5, 0.35)), 26),
     ('S6_aardvark_scale', 'outside', Vector((6.2, -7.5, 1.3)), Vector((1.2, -0.4, 1.6)), 30)]
if ONLY: V = [v for v in V if v[0].split('_')[0] in ONLY]
for i, (fn, grp, loc, tgt, lens) in enumerate(V):
    f = 10 + i; cd.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(V)), px=2.6)
for i, (fn, grp, *_r) in enumerate(V):
    lo, hi = {'outside': (-200, 200), 'cutaway': (200, 450), 'macro': (450, 750), 'royal': (750, 1200)}[grp]
    for o in sc.objects:
        if o.type != 'MESH': continue
        if o.name.startswith('cutbox'): continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; cx = sum(v.x for v in bb) / 8
        o.hide_render = not (lo < cx < hi)
    sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
print('SETS DONE', flush=True)
