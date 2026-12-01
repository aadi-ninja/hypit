# Mountain goats v2 look test: the reworked look (set, characters, in-scene graphics) as stills, before the film build.
#   blender -b --factory-startup --python look_test.py -- OUT_DIR     -> OUT_DIR/look.blend (+ look.json: frame -> name)
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
T0 = time.time(); PI = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion, graphics as GX
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines
from mathutils import Vector
import set as S
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
sky.build('world')
W = S.build(); G = W['ground']; face = W['face']; R = W['route']; wy = W['walk_y']; MZ = W['meadow_z']; NUR = len(R) - 1
print('SET %.1f s' % (time.time() - T0), flush=True)
mum = chars.ibex('mum'); kid = chars.ibex('kid', kid=True); cat = chars.snow_leopard('leopard'); wolf = chars.wolf('wolf'); goat2 = chars.ibex2('goat2')
CAST = dict(mum=mum, kid=kid, leopard=cat, wolf=wolf, goat2=goat2)
TT = common.box('turntable', 95, 125, -10, 10, -0.1, 0.0, [common.toon('grass', '#9dcf68')]); TT['kind'] = 'set'
def P(i, x, dy=0.0): sg = R[i]; return (x, wy(sg, x) + dy, S._interp(sg['path'], x))
def M(x, y): return (x, y, MZ(x, y))
ST = dict(stance=(0.0, 0.05), lower=0.035)
# graphics
sc.frame_set(1); hx = 0.85; zt = S._interp(R[0]['path'], hx)
yw = face(hx, zt) + 0.06; ye = yw - R[0]['w']                     # wall line .. lip edge, at her hoof
meas = GX.measure((hx + 0.13, yw - 0.035, zt + 0.016), (hx + 0.13, ye + 0.004, zt + 0.016), w=0.016, head=0.035)
fing = GX.fingers((hx + 0.24, yw - 0.035, zt + 0.02), (hx + 0.24, ye + 0.012, zt + 0.02))
tow = GX.tower(16.0, -24.0, S.FLOOR, 150.0)
circ = GX.view_circle(0.95)
rings = [GX.ring((x, wy(R[i], x) + 0.03, S._interp(R[i]['path'], x) + 0.02)) for i, x in ((4, 7.7), (4, 8.1), (NUR, 9.7))]
GFX = dict(measure=[meas] + fing, tower=tow, circle=circ, rings=rings)
# frames: (name, cast {name: (start, heading, action, kwargs, expr)}, camera (loc, target, lens) or callable, graphics)
FR = [
 ('wide_environment', dict(mum=(P(1, 2.7), 0.0, 'idle_breathe', ST, 'calm'), kid=(P(NUR, 11.65, 0.05), PI, 'idle_breathe', {}, 'calm'),
                           leopard=(M(-0.25, 0.75), 0.25, 'crouch_lash', dict(target=P(1, 2.7)), 'determined')), ((4.8, -17.0, 2.4), (4.8, 2.5, 3.0), 21), []),
 ('meadow_close', dict(goat2=(M(-3.0, -1.1), 0.5, 'bite_grass', {}, 'calm')), ((-2.2, -3.6, 0.55), (-3.0, -0.6, 0.35), 30), []),
 ('turn_mum_side', dict(mum=((100, 0, 0), 0.0, 'idle_breathe', {}, 'calm')), ((100.05, -2.6, 0.55), (100, 0, 0.5), 30), []),
 ('turn_mum_3q', dict(mum=((100, 0, 0), 0.0, 'idle_breathe', {}, 'happy')), ((101.9, -1.9, 0.9), (100, 0, 0.5), 30), []),
 ('turn_kid_side', dict(kid=((100, 0, 0), 0.0, 'idle_breathe', {}, 'happy')), ((100.05, -1.7, 0.35), (100, 0, 0.32), 30), []),
 ('turn_kid_3q', dict(kid=((100, 0, 0), 0.0, 'idle_breathe', {}, 'happy')), ((101.2, -1.25, 0.6), (100, 0, 0.32), 30), []),
 ('turn_leopard_side', dict(leopard=((100, 0, 0), 0.0, 'idle_breathe', {}, 'calm')), ((99.8, -3.4, 0.5), (99.8, 0, 0.38), 30), []),
 ('turn_leopard_3q', dict(leopard=((100, 0, 0), 0.0, 'idle_breathe', {}, 'determined')), ((102.2, -2.4, 0.9), (99.9, 0, 0.38), 30), []),
 ('turn_wolf_side', dict(wolf=((100, 0, 0), 0.0, 'idle_breathe', {}, 'calm')), ((100.0, -3.2, 0.55), (100, 0, 0.45), 30), []),
 ('turn_wolf_3q', dict(wolf=((100, 0, 0), 0.0, 'idle_breathe', {}, 'determined')), ((102.0, -2.2, 0.9), (100, 0, 0.45), 30), []),
 ('shot05_two_fingers', dict(mum=(P(0, 0.72), 0.0, 'idle_breathe', ST, 'determined')), 'hoof_measure', ['measure']),
 ('shot06_50_storeys', dict(mum=(P(1, 2.7), 0.0, 'idle_breathe', ST, 'determined')), ((8.0, -205.0, -70.0), (8.0, 0.0, -80.0), 30), ['tower']),
 ('shot10_hoof_split', dict(mum=(P(1, 2.75), 0.0, 'idle_breathe', ST, 'calm')), 'hoof_front', []),
 ('shot16_dewclaw_brake', dict(mum=(P(3, 5.7), 0.0, 'walk', dict(path=[P(3, 5.95)], head=0.0, follow_slope=True, **ST), 'determined')), 'dewclaw', []),
 ('shot18_wrong_step', dict(mum=(P(4, 7.75), 0.0, 'idle_breathe', ST, 'scared')), 'down_past', []),
 ('shot20_view_circle', dict(mum=(P(4, 7.75), 0.0, 'idle_breathe', ST, 'calm')), 'overhead', ['circle']),
 ('shot27_meadow_pounce', dict(goat2=(M(-3.0, -1.1), 0.5, 'bite_grass', {}, 'calm'), leopard=(M(-6.2, -0.4), -0.1, 'stalk', dict(path=[M(-5.6, -0.6)]), 'determined'),
                                wolf=(M(-0.2, -2.2), 2.75, 'stalk', dict(path=[M(-0.7, -1.9)]), 'determined')), ((-3.0, -8.2, 1.5), (-3.0, -1.0, 0.3), 30), []),
]
def bw(r, b, at='head'): return r.matrix_world @ getattr(r.pose.bones[b], at)
def macro(kind):
    if kind in ('hoof_measure', 'hoof_front'):
        c = bw(mum, 'fpR') + Vector((0.025, 0.0, -0.03))
        if kind == 'hoof_measure': return (c + Vector((0.42, -0.05, 0.13)), c + Vector((0.05, 0.02, -0.04)), 30)      # along the lip: its depth runs across the frame
        return (c + Vector((0.12, -0.1, 0.02)), c, 30)
    if kind == 'dewclaw':
        d = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw')]
        d = min(d, key=lambda o: (o.matrix_world.translation - Vector((mum.location.x, mum.location.y - 2, mum.location.z))).length)
        c = d.matrix_world @ Vector(d.data.vertices[0].co); return (c + Vector((-0.12, -0.42, 0.06)), c, 30)
    if kind == 'down_past':
        p = mum.matrix_world.translation; return (p + Vector((-0.25, -0.55, 2.4)), p + Vector((0.1, -0.75, -6.0)), 30)      # above and beside: straight down the face, hooves in the top third
    if kind == 'overhead':
        p = bw(mum, 'head'); return (p + Vector((-0.6, -0.9, 2.6)), p + Vector((0.1, 0, 0)), 30)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.clip_end = 2000; sc.camera = cam
for r in CAST.values(): set_rest(r, (0, -60, -300), 0)
allg = [o for v in GFX.values() for o in v]
RF = []; NAMES = {}
for i, (nm, cast, camspec, gfx) in enumerate(FR):
    f0, F = 100 * (i + 1) + 1, 100 * (i + 1) + 60; RF.append(F); NAMES[F] = nm
    for key, rig in CAST.items():
        on = key in cast
        for o in [rig] + list(rig.children_recursive): common.vis(o, f0, on)
        if not on: continue
        p0, hd, act, kw, ex = cast[key]; set_rest(rig, p0, hd)
        gfn = G if p0[0] < 50 else (lambda x, y: 0.0)
        apply(rig, act, (f0, F), ground=gfn, **dict(kw)); set_expression(rig, ex, frame=f0)
    for o in allg: common.vis(o, f0, False)
    for g in gfx:
        for o in GFX[g]: common.vis(o, f0, True)
    sc.frame_set(F)
    if 'circle' in gfx:
        hp = bw(mum, 'head'); eyez = hp.z + 0.02
        for o in GFX['circle']: o.location = (hp.x + 0.05, hp.y, eyez); o.keyframe_insert('location', frame=f0)
    l, t, lens = macro(camspec) if isinstance(camspec, str) else camspec
    cam.location = l; cam.rotation_euler = (Vector(t) - Vector(l)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.keyframe_insert('location', frame=f0); cam.keyframe_insert('rotation_euler', frame=f0); cam.data.keyframe_insert('lens', frame=f0)
    if nm == 'shot06_50_storeys':                            # the gorge mist would hide the bottom of the 150 m comparison
        for o in bpy.data.objects:
            if o.name.startswith('gorge_mist'): common.vis(o, f0, False); common.vis(o, f0 + 99, True)
    print('FRAME', nm, '%.1f s' % (time.time() - T0), flush=True)
for ob in [cam, cam.data] + allg:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.frame_start, sc.frame_end = 101, RF[-1]; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
key_outlines(RF, px=3.6)
json.dump(dict(frames=RF, names=NAMES), open(os.path.join(OUT, 'look.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'look.blend')); print('LOOK BUILD DONE %.1f s' % (time.time() - T0))
