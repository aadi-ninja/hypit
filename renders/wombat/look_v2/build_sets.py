# Wombat film v2, look board: the sets in bru3D style, matched to aadi's refs (red-dirt scrub, white gums, mossy burrow arch,
# several burrow holes, the cutaway, and the night version).
#   blender -b --factory-startup --python build_sets.py -- OUT_DIR [samples]
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, SRC); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src')))
import chars
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out_sets'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(argv[1]) if len(argv) > 1 else 16

bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase, savanna, trees, prairie
import set as S, burrow
from lib3 import key_outlines
from motion import set_rest
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
sky.STATES['outback'] = ('#a9d6f6', '#2f78cf', 0.0)
sky.build('world')

# outback recolour of the woodland set (refs 12-15): red dirt floor and strata, sparse dry grass, white-trunk gums
S.FLOOR = '#c8744a'
S.STRATA = [(-8.0, '#9c4a2c'), (-2.6, '#b0583a'), (-2.2, '#c46a45'), (-1.55, '#b35d3c'), (-1.42, '#d9895c'), (-1.3, '#c26843'),
            (-0.92, '#d27a50'), (-0.5, '#bf6742'), (-0.42, '#dc8e60'), (-0.12, '#a85536')]
_pb = prairie.build
def _sparse(variant, *a, **k):                                   # red dirt shows through: far thinner, drier grass
    if variant == 'tallgrass':
        prairie.GRASS_COLS[:] = ['#b9a35e', '#a99a55', '#c8b26c']; k['density'] = k.get('density', 1) * 0.22
    return _pb(variant, *a, **k)
prairie.build = _sparse
W = S.build(dress=True); YC, FY = W['YC'], W['FY']
prairie.build = _pb
def recol(m, c):
    for n in m.node_tree.nodes:
        if n.type == 'RGB': n.outputs[0].default_value = (*common.srgb(c), 1)
RECOL = {'far_floor': '#cf8455', 'under': '#7d3a24', 'spoil': '#d3865a', 'spoil_l': '#b8673f', 'hill#a6d796': '#d9a271', 'hill#98cd8a': '#cf9364'}
for m in bpy.data.materials:
    if m.name in RECOL: recol(m, RECOL[m.name])
    elif m.name.startswith('gumbark'): recol(m, '#f2eee6')            # white gum trunks (ref 13)
look.apply(chars=(), soils=('soilbands_0.00', 'wood_floor', 'spoil', 'spoil_l', 'under', 'far_floor'))

# the mossy burrow arch (ref 14) over her door
F = lambda x: x
mound = burrow.mound(W, F, [(1, 500)])
# saltbush / mallee shrubs and a small termite mound (ref 13), several more burrow holes in the scrub (ref 15)
rnd = random.Random(7)
for i, (x, y) in enumerate(((-3.2, 1.2), (-6.0, 2.6), (3.2, 3.4), (-9.5, 1.8), (4.4, 2.0), (-2.0, 3.6), (-7.6, 0.9))):
    trees.build('bush', loc=(x, YC + y, 0.0), radius=rnd.uniform(0.28, 0.45), leaf=rnd.choice(['#8a9a6a', '#7d8f62', '#98a676']), seed=i)
tm = common.prim('uv_sphere', 'termite', (-8.6, YC + 3.4, 0.0), (0.26, 0.24, 0.55), common.toon('termite', '#b5603a'), segments=32, ring_count=16)
for v in tm.data.vertices:                                       # one knobbly cone, no chimneys (the chimneys read as ears)
    if v.co.z < 0: v.co.z *= 0.3
    else: k = 1 - 0.45 * v.co.z; v.co.x *= k; v.co.y *= k
common.disp(tm, 0.03, 0.12); common.outline(tm, 0.004); tm['kind'] = 'set'
HOLE = common.toon('hole', '#2a1712'); RIM = common.toon('hole_rim', '#b5623d')
for i, (x, y, s) in enumerate(((-0.3, 2.5, 1.0), (1.1, 3.5, 0.85), (-1.2, 4.3, 0.9))):
    rim = common.prim('uv_sphere', 'hole_mound', (x, YC + y, -0.02), (0.42 * s, 0.34 * s, 0.14 * s), RIM, segments=32, ring_count=12)
    common.disp(rim, 0.02, 0.1); common.outline(rim, 0.004)
    h = common.prim('uv_sphere', 'hole', (x, YC + y - 0.29 * s, 0.03 * s), (0.2 * s, 0.05 * s, 0.13 * s), HOLE, segments=24, ring_count=12)
    for o in (rim, h): o['kind'] = 'set'

# a standalone mossy burrow mound on solid ground, like aadi's ref 14 (the film's outside door)
BX, BY = -14.5, YC + 2.4
MOSS = common.toon('moss2', '#7f9c55'); MOSD = common.toon('moss2_dark', '#5d7a3e'); DRT = common.toon('mound_dirt', '#c57a52')
hump = common.prim('uv_sphere', 'bmound', (BX, BY + 0.25, -0.12), (1.0, 0.85, 0.62), MOSS, segments=48, ring_count=24)
common.disp(hump, 0.05, 0.18)
for v in hump.data.vertices:                                     # bare red dirt on the lower flanks, moss on top
    pass
cut = common.prim('cylinder', 'bcut', (BX, BY - 0.4, 0.2), (0.27, 0.27, 0.9), MOSS, rot=(math.radians(80), 0, 0), vertices=40)
bo = hump.modifiers.new('bore', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(hump.evaluated_get(dg)); hump.modifiers.remove(bo); hump.data = me
bpy.data.objects.remove(cut); common.outline(hump, 0.006)
back = common.prim('uv_sphere', 'bmouth', (BX, BY + 0.05, 0.2), (0.27, 0.1, 0.27), HOLE, segments=32, ring_count=16)   # the dark inside of the mouth
lipm = common.prim('torus', 'blip', (BX, BY - 0.52, 0.2), (1, 1, 1), MOSD, rot=(math.radians(80), 0, 0), major_radius=0.29, minor_radius=0.03, major_segments=40, minor_segments=10)
common.disp(lipm, 0.03, 0.08); common.outline(lipm, 0.003)
apron = common.prim('uv_sphere', 'bapron', (BX, BY - 0.75, -0.03), (0.55, 0.4, 0.06), DRT, segments=32, ring_count=12)    # worn dirt path out of the door
common.disp(apron, 0.015, 0.1)
for o in (hump, back, lipm, apron): o['kind'] = 'set'

WP = ['#8b7d6e', '#ab9d8c', '#4b4038', '#26211f', '#7b6d60']
mum = chars.wombat('mum', palette=WP); look.pass2(bodies=('mum_body',))
set_rest(mum, (-1.25, YC + 0.05, 0.0), 0.0); rigbase.set_expression(mum, 'calm', frame=1)

cd = bpy.data.cameras.new('cam'); cd.lens = 30; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 720, 1280                     # 9:16, the film's frame
T = [('21_midday_scrub_wide', 'day', Vector((-1.9, FY - 4.6, 1.55)), Vector((-2.2, YC + 1.2, 0.45)), 30),
     ('22_mossy_burrow_arch', 'day', Vector((BX + 0.7, BY - 2.6, 0.55)), Vector((BX, BY, 0.2)), 35),
     ('23_burrow_holes_scrub', 'day', Vector((0.1, YC + 0.4, 0.8)), Vector((0.1, YC + 3.4, 0.0)), 26),
     ('24_cutaway_tunnel', 'day', Vector((1.3, FY - 3.4, -0.25)), Vector((1.3, YC, -0.5)), 30),
     ('25_night_field', 'night', Vector((-1.9, FY - 4.6, 1.55)), Vector((-2.2, YC + 1.2, 0.45)), 30)]
for i, (fn, tod, loc, tgt, lens) in enumerate(T):
    f = 10 + i; cd.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    S.set_time(tod, frame=f, W=W)
    if tod == 'day': sky.set_state('outback', frame=f)
for ad in (cam.animation_data, sc.world.node_tree.animation_data):
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
for m in bpy.data.materials:
    ad = m.node_tree.animation_data if m.node_tree else None
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
mound.animation_data_clear()
for i, (fn, *_r) in enumerate(T):                                # the cutaway view looks inside the hill
    mound.hide_render = fn.startswith('24'); mound.keyframe_insert('hide_render', frame=10 + i)
key_outlines(range(10, 10 + len(T)), px=3.0)
for i, (fn, *_r) in enumerate(T):
    sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
print('SETS DONE', flush=True)
