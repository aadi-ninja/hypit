# Rabbit vs fox look v4: short motion test of the new cast (proves the models move like the real animals).
#   blender -b --factory-startup --python motion_test.py -- OUT_DIR [res] [samples] [fps]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (os.path.join(R, 'wombat', 'src'), os.path.join(R, 'library'), os.path.join(R, 'library', 'rigs'), os.path.join(R, 'library', 'motion'), os.path.join(R, 'beaver-v3', 'src')):
    sys.path.insert(0, p)
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out_motion'); os.makedirs(OUT, exist_ok=True)
RES = int(argv[1]) if len(argv) > 1 else 540; SAMPLES = int(argv[2]) if len(argv) > 2 else 8; FPS_ = int(argv[3]) if len(argv) > 3 else 30
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase, lagomorph, vulpes, motion
motion.FPS = FPS_
from motion import apply, set_rest
from lib3 import key_outlines
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS_
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.4; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-35)); sc.collection.objects.link(so)
sky.STATES['meadow'] = ('#cfe9f7', '#7fb8e6', 0.0); sky.build('world'); sky.set_state('meadow')
common.box('ground', -30, 60, -30, 30, -0.1, 0.0, [common.toon('meadow', '#8cc55a')])
look.speckle(bpy.data.materials['meadow'], scale=9.0, dark=(0.88, 0.9, 0.86), light=(1.06, 1.06, 1.03))
mum = lagomorph.build('mother', name='mum'); fox = vulpes.build('fox', name='fox')
look.pass2(bodies=('mum_body', 'fox_body'))
S = lambda t: int(round(t * FPS_)) + 1
set_rest(mum, (0.0, 0.0, 0.0), 0.0); set_rest(fox, (-1.2, 6.0, 0.0), 0.0)
# part 1 (rabbit): three hops, a pause, sits up tall on her haunches, then two quick running hops and settles
x = 0.0; t = 0.0
for i in range(3):
    apply(mum, 'hop', (S(t), S(t + 0.5)), path=[(x + 0.3, 0, 0)], height=0.09); x += 0.3; t += 0.5
apply(mum, 'idle_breathe', (S(t), S(t + 0.6))); t += 0.6
apply(mum, 'stand_sentinel', (S(t), S(t + 1.8)), rear=0.75); t += 1.8
for i in range(2):
    apply(mum, 'hop', (S(t), S(t + 0.4)), path=[(x + 0.4, 0, 0)], height=0.11, flow=True); x += 0.4; t += 0.4
apply(mum, 'idle_breathe', (S(t), S(t + 0.9))); T1 = t + 0.9
# part 2 (fox): walks in, breaks into a trot, stops, head down sniffing the ground, walks on
t = T1
apply(fox, 'idle_breathe', (S(0), S(t)))
apply(fox, 'walk', (S(t), S(t + 1.8)), path=[(-0.1, 6.0, 0)]); t += 1.8
apply(fox, 'trot', (S(t), S(t + 1.4)), path=[(1.5, 6.0, 0)]); t += 1.4
apply(fox, 'bite_grass', (S(t), S(t + 1.5))); t += 1.5
apply(fox, 'walk', (S(t), S(t + 1.5)), path=[(2.3, 6.0, 0)]); TEND = t + 1.5
sc.frame_start, sc.frame_end = 1, S(TEND)
for rig, on_a, on_b in ((mum, 1, S(T1) - 1), (fox, S(T1), S(TEND))):      # each animal only in its own part (no far-away extras)
    for o in [rig] + list(rig.children_recursive):
        if o.type != 'MESH': continue
        for f_, h_ in ((1, on_a > 1), (on_a, False), (on_b + 1, True)):
            o.hide_render = h_; o.keyframe_insert('hide_render', frame=f_)
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = RES; sc.render.resolution_y = int(RES * 16 / 9) // 2 * 2
cd.lens = 35
sm_ = None
for f in range(1, sc.frame_end + 1, 2):            # slow continuous follow, side-on, low like the refs
    sc.frame_set(f)
    if f < S(T1): r, dist, h, up, dx = mum, 1.3, 0.12, 0.17, 0.0
    else: r, dist, h, up, dx = fox, 2.75, 0.28, 0.42, -0.12
    c = r.matrix_world.translation; tgt = Vector((c.x + dx, c.y, up))        # animal sits mid-frame (aadi: action never in a corner), whole tail in frame
    sm_ = tgt if (sm_ is None or (sm_ - tgt).length > 2.0) else sm_.lerp(tgt, 0.35)
    cam.location = sm_ + Vector((0.0, -dist, h)); cam.rotation_euler = (sm_ - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
for fc in cam.animation_data.action.fcurves:              # hard cut between the two parts (no glide across the field)
    for k in fc.keyframe_points:
        if abs(k.co[0] - S(T1)) < 3: k.interpolation = 'CONSTANT'
key_outlines(range(1, sc.frame_end + 1, 6), px=2.6)
look.smooth(bodies=('mum_body', 'fox_body'))
sc.render.image_settings.file_format = 'FFMPEG'; sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'HIGH'
sc.render.filepath = os.path.join(OUT, 'motion_test_'); bpy.ops.render.render(animation=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'motion_test.blend'))
print('MOTION DONE', sc.frame_end, flush=True)
