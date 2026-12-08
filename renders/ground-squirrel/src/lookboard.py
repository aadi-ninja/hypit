# Ground squirrel LOOK board: one golden-grassland set + side-view burrow cutaway, real rigs (toon + Line Art).
#   blender -b --factory-startup --python lookboard.py -- OUT [res=540] [samples=8] [only=L01,L02]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 8))
ONLY = OPT['only'].split(',') if 'only' in OPT else None
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix
import toon2, squirrel, snake, gsset
sc = bpy.context.scene
toon2.render_setup(res=(RES, RES * 16 // 9), samples=SAMPLES, sky_col=(0.55, 0.74, 0.93), ambient=0.3)
sun = toon2.hard_sun(rot=(math.radians(52), 0, math.radians(float(OPT.get('sunz', -100)))), energy=4.2, color=(1.0, 0.95, 0.86))
sc.eevee.shadow_pool_size = '1024'; sun.data.shadow_maximum_resolution = 0.0004; sc.eevee.shadow_resolution_scale = 1.0
setc = bpy.data.collections.new('set'); sc.collection.children.link(setc)
cast = bpy.data.collections.new('cast'); sc.collection.children.link(cast)
G = gsset.G
import resource
def MEM(t): bpy.context.view_layer.update(); print('MEM', t, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024, flush=True)
# ---- set
gsset.KEEP_CLEAR[:] = [(0.95, -0.55, 0.55), (0.6, -0.95, 0.5)]
gsset.ground(setc); gsset.tufts(setc); gsset.rocks(setc)
gsset.oak(setc, (-5.5, 9.0), h=4.6, R=3.2, seed=2); gsset.oak(setc, (9.0, 14.0), h=4.0, R=2.8, seed=5)
gsset.hole(setc, (0.0, 0.0), r=0.075, heading=0.0, name='door')
gsset.mound(setc, pos=(0.42, 0.34), r=0.36, h=0.22)
for i, (x, y) in enumerate(((-1.1, 0.6), (0.9, -1.0), (-0.5, -1.3), (1.4, 0.9))):
    gsset.hole(setc, (x, y), r=0.07, heading=i * 1.3, name='esc%d' % i)
gsset.clods(setc, (0.0, 0.0), 0.28, n=25, seed=9); gsset.clods(setc, (0.2, 0.0), 1.3, n=35, seed=11, name='pebbles')
gsset.tufts(setc, n=160, inner=0.7, outer=2.2, seed=12, name='yardtufts', green=0.3)
MEM('set')
CUTX = 200.0
cut = gsset.cutaway(setc, origin=(CUTX, 0.0))
MEM('cut')
# ---- cast
SQ = 0.19
def place(arm, pos, heading, scale, z=None):
    arm.scale = (scale,) * 3; arm.rotation_mode = 'XYZ'; arm.rotation_euler = (0, 0, heading)
    arm.location = (pos[0], pos[1], G(pos[0], pos[1]) if z is None else z)
hero = squirrel.load('hero', cast, pose='base'); place(hero['arm'], (-0.32, -0.12), math.radians(-60), SQ)
squirrel.tail_pose(hero, curl_up=0.1)
alert = squirrel.load('alert', cast, pose='alert'); place(alert['arm'], (0.42, 0.34), math.radians(float(OPT.get('alerth', 40))), SQ, z=0.2)
squirrel.tail_pose(alert, curl_up=0.42, flare=1.15)
pups = []
for i, (x, y, h) in enumerate(((0.18, -0.2, -30), (0.05, -0.3, 10), (-0.12, 0.25, 160))):
    p = squirrel.load('pup%d' % i, cast, pose='base' if i != 1 else 'alert'); place(p['arm'], (x, y), math.radians(h), SQ * 0.52); squirrel.tail_pose(p, curl_up=0.15); pups.append(p)
MEM('squirrels')
# snake coiled in the grass at the yard edge, head toward the door
sn = snake.load('sn', cast, clip='06_Coiled_Rest', offset=-60)   # clip frame 90 at film frame 30: coiled ambush, head up on the coils
snake.place(sn, (0.95, -0.55, G(0.95, -0.55)), math.radians(200))
MEM('snake')
# cutaway cast: adult in the tunnel, pups in the nest, snake entering from the top
cad = squirrel.load('cadult', cast, pose='base')
pth = cut['path']; pa = pth[5]
place(cad['arm'], (pa.x, pa.y + 0.05), math.radians(-90), SQ, z=pa.z - cut['R'] * 0.95)
squirrel.tail_pose(cad, droop=0.05)
cpups = []
for i, dx in enumerate((-0.12, 0.0, 0.12)):
    p = squirrel.load('cpup%d' % i, cast, pose='base'); place(p['arm'], (cut['nest'].x + dx, cut['nest'].y + 0.06), math.radians(-30 * (i - 1)), SQ * 0.5, z=cut['nest'].z - 0.12)
    squirrel.tail_pose(p, curl_up=0.0, droop=0.1); cpups.append(p)
MEM('cast')
toon2.ink(cast, thickness=max(2, round(3 * RES / 1080)), crease_deg=120, name='ink_cast')
INKSET = OPT.get('inkset','1')=='1'
if INKSET: toon2.ink(setc, thickness=max(2, round(3 * RES / 1080)), crease_deg=140, name='ink_set')
MEM('ink')
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 600; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def hp(sq): a = sq['arm']; return a.matrix_world @ a.pose.bones['head'].head
def snh(s): a = s['arm']; return a.matrix_world @ a.pose.bones['head_101'].head
def snhdir(s):
    a = s['arm']; b = a.pose.bones['head_101']; d = (a.matrix_world @ b.tail - a.matrix_world @ b.head); d.z = 0; d.normalize()
    side = Vector((-d.y, d.x, 0)); return (d * 0.8 + side * 0.6).normalized()
SHOTS = [
    ('L01_map', lambda: Vector((1.2, -2.9, 2.3)), lambda: Vector((0.55, -0.2, 0.0)), 30),
    ('L02_hero', lambda: Vector((-0.05, -0.95, 0.12)), lambda: Vector((-0.3, -0.12, 0.1)), 40),
    ('L03_face', lambda: hp(hero) + Vector((0.12, -0.3, 0.02)), lambda: hp(hero) + Vector((0.0, 0.0, -0.02)), 50),
    ('L04_alert', lambda: Vector((0.64, -0.18, 0.36)), lambda: Vector((0.42, 0.33, 0.3)), 32),
    ('L05_ambush', lambda: snh(sn) + snhdir(sn) * 0.5 + Vector((0, 0, 0.14)), lambda: snh(sn) + Vector((0, 0, -0.05)), 30),
    ('L06_snakehead', lambda: snh(sn) + snhdir(sn) * 0.17 + Vector((0, 0, 0.2)), lambda: snh(sn) + Vector((0, 0, -0.005)), 50),
    ('L07_cut_entrance', lambda: hp(cad) + Vector((0.15, -1.1, 0.12)), lambda: hp(cad) + Vector((0.1, 0.0, 0.02)), 35),
    ('L09_cut_nest', lambda: Vector((CUTX + 2.6, -0.95, -0.78)), lambda: Vector((CUTX + 2.62, 0.0, -0.84)), 40),
    ('L08_pups', lambda: Vector((0.12, -0.92, 0.17)), lambda: Vector((0.05, -0.1, 0.04)), 40),
]
HIDE = {'L08': [hero, alert], 'L02': pups}
for key, lf, tf, lens in SHOTS:
    if ONLY and key[:3] not in ONLY: continue
    for k2, lst in HIDE.items():
        for q in lst:
            for o in squirrel.objects(q): o.hide_render = (k2 == key[:3])
    sc.frame_set(int(OPT.get('frame', 30))); bpy.context.view_layer.update()
    if key[:3] in ('L05', 'L06'): snake.lift_rattle(sn)
    l = lf(); t = tf(); cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    sc.render.filepath = os.path.join(OUT, key + '.png'); bpy.ops.render.render(write_still=True)
    print('SHOT', key, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'lookboard.blend'))
