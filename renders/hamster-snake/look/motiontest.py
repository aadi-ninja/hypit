# Hamster vs whip snake: ~15 s motion test of the hardest moves, on the approved look.
#   blender -b --factory-startup --python motiontest.py -- OUT clip=A|B [samples=2] [res=432] [frames=a-b]
#   A (surface, 7 s): the snake slides out of the grass toward her, she bolts home with full cheeks through the rock gap and under
#     the branch while the snake follows round the rocks, she dives into the 5 cm door; the snake arrives at the door.
#   B (cutaway, 8 s): she drops down the shaft, stands up and pushes dirt up into a plug (it grows above her paws), the snake's
#     head comes down the shaft and bumps the plug (contact), pulls back and leaves; she relaxes below.
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); CLIP = OPT.get('clip', 'A')
SAMPLES = int(OPT.get('samples', 2)); RES = int(OPT.get('res', 432))
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, field, sky, look, common, motion, stage
from lib3 import key_outlines
from rigbase import set_expression
from motion import apply
from stage import F, pose_rigid, jump_to, bone_pitch, SlideSnake, hide_except, unsquash
from mathutils import Vector, Euler
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 30
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-30)); sc.collection.objects.link(so)
sky.STATES['field'] = ('#d6efff', '#5aa2e0', 0.0); sky.build('world'); sky.set_state('field')
G = field.G
ham = cast.hamster('hamster'); look.fur(bpy.data.materials['zone_hamster_body'], along=40, across=130, dark=(0.8, 0.78, 0.82), light=(1.12, 1.1, 1.06))
look.pass2(bodies=('hamster_body',))
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.004; cd.clip_end = 300; camo = bpy.data.objects.new('cam', cd); sc.collection.objects.link(camo); sc.camera = camo
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9
def key_cam(f, loc, tgt, lens, shift=-0.15):
    camo.location = loc; camo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; cd.shift_y = shift
    camo.keyframe_insert('location', frame=f); camo.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f); cd.keyframe_insert('shift_y', frame=f)
def hpos(f): sc.frame_set(f); return ham.matrix_world.translation.copy()

if CLIP == 'A':
    W = field.build_surface()
    N = F(7.0)
    # snake: out of the margin grass, toward her, then after her round the far side of the rocks to the door
    route = [(1.82, 4.2, 0.0), (1.86, 3.7, 0.0), (1.9, 3.25, 0.03), (1.98, 2.9, 0.035), (2.0, 2.4, 0.0), (1.8, 1.75, 0.0), (1.5, 1.28, 0.0),
             (1.1, 1.05, 0.0), (0.72, 0.88, 0.0), (0.4, 0.55, 0.0), (0.16, 0.2, 0.0), (0.06, 0.06, 0.02)]
    sn = SlideSnake(cast, 'snake', route)
    for t, s_ in ((0.0, 0.25), (0.8, 1.2), (1.5, 1.7), (2.5, 2.5), (4.0, 3.45), (5.4, 4.15), (6.4, 4.42), (7.0, 4.46)):   # out of the grass by 0.8 s
        sn.head_at(s_, F(t))
    sn.flick(F(0.9), n=2); sn.flick(F(6.3), n=2)
    # hamster: walking home with full cheeks, sees it, bolts along the escape route, dives into the door
    cast.set_pouch(ham, 1.0, frame=1); set_expression(ham, 'calm', frame=1)
    jump_to(ham, (2.2, 2.86, 0.0), -1.85, 1)
    apply(ham, 'walk', (1, F(1.0)), path=[(2.15, 2.66, 0.0)], ground=G)
    set_expression(ham, 'scared', frame=F(0.9)); set_expression(ham, 'determined', frame=F(1.6))
    path = [(2.12, 2.5, 0.0)] + [p + (0.0,) for p in field.ESC_PATH[:-1]] + [(0.07, 0.03, 0.0)]
    apply(ham, 'gallop', (F(1.0) + 1, F(5.0)), path=path, ground=G, flow=True)
    # the dive: nose down into the 5 cm door, squeezed, gone in a blink (the door's dark throat hides her)
    p0 = hpos(F(5.0)); hd = math.atan2(-0.03, -0.07)
    pose_rigid(ham, F(5.0) + 1, (0.05, 0.02, 0.0), head=hd, pitch=math.radians(25), squash=0.95)
    pose_rigid(ham, F(5.17), (0.02, 0.01, -0.015), head=hd, pitch=math.radians(70), squash=0.85)
    pose_rigid(ham, F(5.33), (0.0, 0.0, -0.11), head=hd, pitch=math.radians(88), squash=0.8)
    pose_rigid(ham, F(5.5), (0.0, 0.0, -0.3), head=hd, pitch=math.radians(88), squash=0.8)
    hide_except([ham] + list(ham.children_recursive), [(0.0, 5.45)], F)
    # one continuous camera: starts low in front of her with the snake behind, swings to her front-side as she runs, ends at the door
    for f in range(1, N + 1, 3):
        t = (f - 1) / 30; hp = hpos(min(f, F(5.0))); sc.frame_set(f)
        sh = sn.body.matrix_world @ Vector((0, 0, 0))
        tgt = hp + Vector((0, 0, 0.04)) if t < 5.0 else Vector((0.05, 0.05, 0.03))
        if t < 1.3: tgt = hp.lerp(Vector((1.92, 3.05, 0.04)), 0.3 * min(1.0, t / 0.8)) + Vector((0, 0, 0.04))
        az = math.radians(-100 + (-45) * min(1.0, max(0.0, (t - 1.0) / 2.5)) + 25 * min(1.0, max(0.0, (t - 4.2) / 1.5)))
        dist = 0.7 - 0.18 * min(1.0, max(0.0, (t - 1.0) / 1.5)) + 0.1 * min(1.0, max(0.0, (t - 4.6) / 1.2)); el = math.radians(12 + 8 * min(1.0, max(0.0, (t - 4.0) / 2.0)) + 26 * math.sin(math.pi * min(1.0, max(0.0, (t - 3.1) / 1.8))) ** 2)   # rises over the fallen branch (no glide through it)
        loc = tgt + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * dist
        loc.z = max(loc.z, G(loc.x, loc.y) + 0.09)
        key_cam(f, loc, tgt, 32)
    # nothing in front of her: clear stubble between the camera path and her run (screen test per sampled frame)
    blockers = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('stubble', 'drygrass'))]
    smalls = [o for o in bpy.data.objects if o.name.startswith(('thistle', 'drygrass')) and o.dimensions.x < 0.4]
    blockers = [o for o in blockers if o not in smalls]
    for f in range(1, F(5.4), 6):
        sc.frame_set(f); bb = stage.eval_bbox(bpy.data.objects['hamster_body'], f)[0]
        stage.corridor_clear(camo.matrix_world.translation.copy(), bb, blockers, smalls, cam_rot=camo.matrix_world.to_euler(), lens=30)
else:
    C = field.build_cutaway(); FY = C['face_y']; YT = FY + 0.1
    N = F(8.0)
    plug = [o for o in bpy.data.objects if o.get('kind') == 'plug']; pl = [o for o in plug if o.name == 'plug'][0]; crumbs = [o for o in plug if o is not pl]
    # she drops down the shaft (fast), lands at the bottom, rears up and pushes earth up above her: the plug grows
    cast.set_pouch(ham, 1.0, frame=1); set_expression(ham, 'determined', frame=1)
    pose_rigid(ham, 1, (-0.03, YT, -0.07), pitch=math.radians(88), squash=0.82)
    pose_rigid(ham, F(0.45), (-0.03, YT, -0.24), pitch=math.radians(88), squash=0.82)
    pose_rigid(ham, F(0.65), (0.037, YT, -0.29), pitch=math.radians(-80), squash=0.9)
    for i, t in enumerate([0.9 + 0.33 * k for k in range(7)]):                 # 7 pushes: paws up into the earth, back down
        up = (i % 2 == 0); ext = 0.13 if up else 0.07
        pose_rigid(ham, F(t), (0.037, YT, -0.29 + (0.008 if up else 0.0)), pitch=math.radians(-80), feet_off={'FL': (0.03, 0, ext), 'FR': (0.03, 0, ext)})
        bone_pitch(ham, F(t), {'head': -25})
    pose_rigid(ham, F(3.4), (0.037, YT, -0.29), pitch=math.radians(-80), feet_off={'FL': (0.03, 0, 0.11), 'FR': (0.03, 0, 0.11)})
    # the plug: earth packs in from her paws upward (scale from the bottom face)
    top = -0.10; full_h = 0.07; zb = top - full_h
    pl.scale = (1, 1, 1)
    for t, h in ((0.0, 0.0), (0.9, 0.004), (1.6, 0.03), (2.3, 0.052), (3.0, 0.07)):
        hh = max(h, 0.001); pl.scale.z = hh / full_h; pl.location.z = zb + hh / 2
        pl.keyframe_insert('scale', frame=F(t)); pl.keyframe_insert('location', frame=F(t))
    hide_except(crumbs, [(3.0, 9.0)], F); hide_except([pl], [(0.88, 9.0)], F)
    # she drops back to all fours in the side tunnel and looks up while the snake's head comes down the shaft
    jump_to(ham, (-0.11, YT, -0.384), 0.0, F(3.7)); apply(ham, 'idle_breathe', (F(3.7), N), ground=lambda x, y: -0.384, pitch_add={'head': -22})
    set_expression(ham, 'scared', frame=F(4.6)); set_expression(ham, 'happy', frame=F(6.4))
    cast.set_pouch(ham, 1.0, frame=F(3.6))
    route = [(1.4, YT + 0.05, 0.0), (1.0, YT + 0.1, 0.0), (0.7, YT + 0.0, 0.0), (0.45, YT + 0.08, 0.0), (0.2, YT + 0.02, 0.025), (0.05, YT, 0.03), (0.0, YT, 0.0), (0.0, YT, -0.06), (0.0, YT, -0.098)]
    sn = SlideSnake(cast, 'snake', route, twist='MINIMUM')        # goes down the vertical shaft: Z_UP is undefined there
    L = sum((Vector(b) - Vector(a)).length for a, b in zip(route[:-1], route[1:]))
    for t, d_ in ((0.0, sn.L - sn.L0), (3.6, sn.L - sn.L0), (4.6, 0.17), (5.25, 0.008), (5.4, 0.0), (5.55, 0.018), (5.75, 0.003), (6.3, 0.05), (8.0, 0.75)):
        sn.head_d(d_, F(t))                                     # d = 0: snout touching the top of the plug (contact)
    sn.flick(F(4.2), n=1); sn.flick(F(5.9), n=2)
    # camera: wide on the shaft and lid, slow push toward the plug for the bump, small pull back as it leaves
    for t, (x, z, d, lens) in ((0.0, (0.05, -0.12, 0.95, 32)), (3.0, (0.03, -0.18, 0.82, 32)), (5.3, (0.0, -0.15, 0.62, 32)), (8.0, (0.0, -0.17, 0.75, 32))):
        key_cam(F(t), (x, FY - d, z + 0.02), (x, FY + 0.1, z), lens, shift=-0.12)
    for o in [camo, cd]:
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'EASE_IN_OUT'
sc.frame_start, sc.frame_end = 1, N
fr = OPT.get('frames');
if fr: a, b = fr.split('-'); sc.frame_start, sc.frame_end = int(a), int(b)
key_outlines(range(1, N + 1, 6), px=2.4)
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, CLIP + '_')
bpy.ops.render.render(animation=True); print('CLIP DONE', CLIP, flush=True)
