# v005 environment test stills (aadi 2026-12-03 on v004: 'environment trash, too low poly, use bright beaver colours, void visible').
#   blender -b --factory-startup --python env_stills.py -- <out.blend> <v004_cams.json>
# Frames: 1 wide, 2 her eye level (camo dirt), 3 high 3/4, 4-7 the four v004 screenshot cameras (ants 18.85 s, grab 55.1 s,
# cutaway 61.3 s, blood 65.6 s), 8 low angle to the hot sun with her.
import bpy, os, sys, math, json
os.environ['LOOK_B'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC)
import chars
argv = sys.argv[sys.argv.index('--') + 1:]; OUT, CAMS = argv[0], json.load(open(argv[1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, anim, look_b
from motion import set_rest
from mathutils import Vector, Matrix
import set as S
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 30
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6      # the film's settings
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-30)); sc.collection.objects.link(so)
sky.build('world'); W = S.build(); G = W['ground']
S.make_ants(f1=12)
LA = (-0.80, -0.10); LB = (1.20, -0.15)
la = chars.lizard('lizard'); set_rest(la, (LA[0], LA[1], G(*LA)), 2.37)
lb = chars.lizard('lizardB'); set_rest(lb, (LB[0], LB[1], G(*LB)), 3.0)
bx, by, bz = W['branch']; BR = Vector((bx, by, bz + chars.PERCH_H))
hk = chars.hawk('hawk')
for f in range(1, 9): chars.hawk_pose(hk, f, tuple(BR), heading=math.atan2(LA[1] - BR.y, LA[0] - BR.x), legs=1.0, spread=0.0, grip=0.7, look=(0.0, 0.3), fan=0.3)
look_b.apply(roots=('hawk_root',), cool=(0.88, 0.92, 1.08), inner=0.9, smooth_skip=('_talon', '_claw', '_beak'))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_start = 0.01; cam.data.clip_end = 3000; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0
def key(f, loc, aim, lens):
    anim.key_cam(cam, f, tuple(loc), tuple(aim), lens)
L_ = Vector((LA[0], LA[1], 0.02))
key(1, (0.4, -4.6, 1.25), (0.1, 0.7, 0.25), 24)                         # wide
key(2, L_ + Vector((0.30, -0.30, 0.02)), L_ + Vector((-0.35, 0.55, 0.02)), 26)   # her eye level, looking past her over the dirt
key(3, (2.8, -3.3, 2.3), (-0.1, 0.4, 0.1), 26)                           # high 3/4
for k, t in enumerate(('18.85', '55.1', '61.3', '65.6')):
    c = CAMS[t]; M = Matrix(c['cam']); f = 4 + k
    cam.matrix_world = M; cam.data.lens = c['lens']; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)
sp = Vector(W['SUN'])
key(8, L_ + Vector((0.10, -0.32, 0.015)), L_ + (sp - L_).normalized() * 0.6 + Vector((0, 0, -0.25)), 20)   # low angle up to the hot sun, her in front
for ob in (cam, cam.data):
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.frame_start, sc.frame_end = 1, 8; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
anim.key_outlines(list(range(1, 9)), px=3.6)
for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if 'thickness' in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('ENV LAB SAVED', OUT, 'objects', len(bpy.data.objects), flush=True)
