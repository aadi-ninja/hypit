# Prairie dogs vs coyotes, Gate 3 build: characters, motion test and the prairie cutaway set.
#   blender -b --factory-startup --python build_gate3.py -- OUT_DIR [turn,motion,env]
# Writes OUT_DIR/turnaround.blend, motion.blend, environment.blend. Rendering happens on the PC GPU (render_gate3.py).
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, SRC)
import chars                                     # puts library, rigs and motion on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'D:/renders/prairie-dogs/gate3'; os.makedirs(OUT, exist_ok=True)
PARTS = set(argv[1].split(',')) if len(argv) > 1 else {'turn', 'motion', 'env'}
T0 = time.time()

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import common, sky
    for m in ('common', 'lib3'):                 # material caches point at the old file's data: reset them
        mod = sys.modules.get(m)
        if mod and hasattr(mod, 'MATS'): mod.MATS.clear()
    for mod in ('motion',):
        M = sys.modules.get(mod)
        if M: M._IKPREV.clear(); M._REAR.clear(); M.SPLASH.clear()
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
    sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(45), math.radians(15), math.radians(-35)); sc.collection.objects.link(so)
    sky.build('world')
    return sc

def camera(name, loc, target, lens=40):
    cd = bpy.data.cameras.new(name); cd.lens = lens; co = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(co)
    co.location = loc; look(co, loc, target); return co

def look(co, loc, target):
    from mathutils import Vector
    d = Vector(target) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def key_cam(co, f, loc, target):
    co.location = loc; look(co, loc, target); co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)

def const_keys(o):
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def save(name):
    p = os.path.join(OUT, name); bpy.ops.wm.save_as_mainfile(filepath=p); print('SAVED', p, '%.1f s' % (time.time() - T0), flush=True)

# ------------------------------------------------------------------------------------------------ turnaround + expressions
# Each character stands on its own spot (no overlaps), posed by the motion library (IK feet planted), 4 views each,
# then mood close-ups of mum and the coyote. Rendered frames: 101..126 (see VIEWS in the camera's 'views' property).
if 'turn' in PARTS:
    sc = fresh(); import common, motion
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    g = common.box('ground', -20, 60, -20, 20, -0.1, 0.0, [common.toon('grass', '#9fd16b')]); g['kind'] = 'set'
    CAST = [('mum', chars.prairie_dog('mum'), 0.0, 'idle_breathe', 1.7, 0.12),
            ('mum_sentinel', chars.prairie_dog('mum_sentinel'), 10.0, 'stand_sentinel', 1.7, 0.2),
            ('pup', chars.prairie_dog('pup', pup=True), 20.0, 'stand_sentinel', 1.0, 0.1),
            ('coyote', chars.coyote('coyote'), 30.0, 'idle_breathe', 4.2, 0.42)]
    for nm, rig, x, act, d, tz in CAST:
        set_rest(rig, (x, 0.0, 0.0), 0.0); apply(rig, act, (1, 130)); set_expression(rig, 'calm', frame=1)
    def show_only(rig, f0, f1):                       # only the character being turned is visible in its frames
        for o in [rig] + list(rig.children_recursive):
            common.vis(o, 1, False); common.vis(o, f0, True); common.vis(o, f1 + 1, False)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=40); VIEWS = []; f = 101
    for nm, rig, x, act, d, tz in CAST:
        for vn, (dx, dy, dz) in (('side', (0.05, -1, 0.22)), ('front', (1, 0.0, 0.22)), ('three_q', (0.72, -0.72, 0.32)), ('back', (-1, 0.15, 0.25))):
            key_cam(cam, f, (x + dx * d, dy * d, tz + dz * d), (x, 0.0, tz)); VIEWS.append(nm + ' ' + vn); f += 1
    for i, (nm, rig, x, act, d, tz) in enumerate(CAST): show_only(rig, 101 + 4 * i, 104 + 4 * i)
    for rig, f0 in ((CAST[0][1], 117), (CAST[3][1], 122)):
        for o in [rig] + list(rig.children_recursive): common.vis(o, f0, True); common.vis(o, f0 + 5, False)
    EXPR = ('calm', 'scared', 'determined', 'happy', 'sleepy')
    for nm, rig, off in (('mum', CAST[0][1], (0.42, -0.36, 0.06)), ('coyote', CAST[3][1], (1.0, -0.85, 0.12))):
        for ex in EXPR:
            sc.frame_set(f); hb = rig.pose.bones['head']; hp = rig.matrix_world @ ((hb.head + hb.tail) / 2)
            key_cam(cam, f, (hp.x + off[0], hp.y + off[1], hp.z + off[2]), (hp.x, hp.y, hp.z)); set_expression(rig, ex, frame=f)
            VIEWS.append(nm + ' ' + ex); f += 1
    const_keys(cam)
    for o in bpy.data.objects:
        ad = o.animation_data
        if o.data and getattr(o.data, 'shape_keys', None) and o.data.shape_keys.animation_data and o.data.shape_keys.animation_data.action:
            for fc in o.data.shape_keys.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    sc.frame_start, sc.frame_end = 101, f - 1; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    cam['views'] = json.dumps(VIEWS)
    key_outlines(range(101, f), px=4.0)
    save('turnaround.blend')

# ------------------------------------------------------------------------------------------------ motion test (two lanes)
if 'motion' in PARTS:
    sc = fresh(); import common, motion, prairie
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    g = common.box('ground', -10, 40, -10, 20, -0.2, 0.0, [common.toon('grass', '#9fd16b')]); g['kind'] = 'set'
    prairie.build('tallgrass', x0=-2, x1=12, y0=0.7, y1=4.6, density=30, seed=2)
    prairie.build('tallgrass', x0=-2, x1=14, y0=4.6, y1=7, density=20, seed=3, height=0.65, clip=(4.95, 5.0, 1.0))
    prairie.MOUNDS.clear(); m0 = prairie.build('crater_mound', loc=(2.35, 0.0, 0.0), seed=1)
    m1 = prairie.build('crater_mound', loc=(4.95, 5.0, 0.0), seed=4)
    GR = prairie.height
    pd = chars.prairie_dog('mum'); set_rest(pd, (0.0, 0.0, 0.0), 0.0)
    clods = [common.prim('ico_sphere', 'clod', (0, 0, -20), (0.012,) * 3, common.toon('clodsoil', '#9a6a45'), subdivisions=1) for _ in range(8)]
    for d in clods: d['kind'] = 'fx'; common.vis(d, 1, False)
    SEQ = [('walk', 90, dict(path=[(0.9, 0, 0)])), ('bite_grass', 90, {}), ('walk', 50, dict(path=[(1.25, 0, 0)])),
           ('dig_forward', 100, dict(path=[(1.45, 0, 0)])), ('walk', 100, dict(path=[(2.18, 0, 0)])),
           ('stand_sentinel', 90, {}), ('jump_yip', 120, dict(yips=2)), ('stand_sentinel', 40, {})]
    EX = {'dig_forward': 'determined', 'stand_sentinel': 'calm', 'jump_yip': 'happy', 'bite_grass': 'calm'}
    f = 1; BEATS = []
    for act, n, kw in SEQ:
        kw = dict(kw)
        if act == 'dig_forward':
            for d in clods: common.vis(d, f, True); common.vis(d, f + n, False)
        apply(pd, act, (f, f + n - 1), ground=GR, particles=clods if act == 'dig_forward' else None, **kw)
        set_expression(pd, EX.get(act, 'calm'), frame=f); BEATS.append(dict(actor='mum', action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_pd')); f += n
    NF_pd = f - 1
    coy = chars.coyote('coyote'); set_rest(coy, (-0.5, 5.0, 0.0), 0.0)
    SEQ = [('walk', 120, dict(path=[(1.6, 5.0, 0)])), ('trot', 130, dict(path=[(4.05, 5.0, 0)])), ('walk', 60, dict(path=[(4.3, 5.0, 0)])),
           ('poke_head', 120, dict(target=(4.95, 5.0, 0.2))), ('dig_forward', 140, dict(path=[(4.3, 5.0, 0)], target=(4.95, 5.0, 0.1)))]
    f = 1
    for act, n, kw in SEQ:
        apply(coy, act, (f, f + n - 1), ground=GR, **kw); set_expression(coy, 'determined' if act in ('poke_head', 'dig_forward') else 'calm', frame=f)
        BEATS.append(dict(actor='coyote', action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_coy')); f += n
    NF = max(NF_pd, f - 1); sc.frame_start, sc.frame_end = 1, NF
    # two follow cameras (prairie dog, coyote), high 3/4 view
    for name, rig, dist, h in (('cam_pd', pd, 1.45, 0.62), ('cam_coy', coy, 2.4, 1.0)):
        cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cd.lens = 32
        for fr in range(1, NF + 1, 2):
            sc.frame_set(fr); x = rig.location.x; y = rig.location.y
            z = rig.location.z; key_cam(cam, fr, (x + 0.25 * dist, y - dist, h + z), (x + 0.05 * dist, y, z + (0.1 if name == 'cam_pd' else 0.3)))
    sc.camera = bpy.data.objects['cam_pd']; sc.render.resolution_x, sc.render.resolution_y = 720, 640; sc.eevee.taa_render_samples = 8
    sc['beats'] = json.dumps(BEATS)
    for cname in ('cam_pd', 'cam_coy'):
        sc.camera = bpy.data.objects[cname]
    sc.camera = bpy.data.objects['cam_pd']; key_outlines(range(1, NF + 1, 6), px=3.6)
    save('motion.blend')

# ------------------------------------------------------------------------------------------------ prairie cutaway set
if 'env' in PARTS:
    # the ONE story set (src/set.py) in the beaver style: frame 90 = day establishing shot, frame 91 = storm water close-up
    sc = fresh(); import common, motion
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    import set as SET
    FY = SET.FY; sc['front_y'] = FY; H = SET.build()
    SET.state(H, 90, soil='vent', grass='half', crater=1.0, dome=1.0)
    SET.state(H, 91, soil='deep', grass='done', crater=0.0, ring=True, sky_state='storm', rain=True, stream=True, puddle=True)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    TOP = lambda x, y: 0.25; NUR = lambda x, y: SET.NURSERY_FLOOR
    mum = chars.prairie_dog('mum'); set_rest(mum, (0.12, FY + 0.16, 0.25), -0.25); apply(mum, 'stand_sentinel', (1, 91), ground=TOP); set_expression(mum, 'calm', frame=1)
    pups = []
    for i, x in enumerate((0.44, 0.62, 0.80)):
        p = chars.prairie_dog('pup%d' % i, pup=True); set_rest(p, (x, FY + 0.12, SET.NURSERY_FLOOR), (0.4, -0.3, 2.6)[i]); apply(p, 'sleep', (1, 91), ground=NUR)
        set_expression(p, 'sleepy', frame=1); set_expression(p, 'scared', frame=91); pups.append(p)
    coy = chars.coyote('coyote'); set_rest(coy, (2.4, 1.9, 0.0), 3.6); apply(coy, 'walk', (1, 91), path=[(2.1, 1.7, 0.0)], ground=SET.height_fn(1.0, 1.0))
    set_expression(coy, 'determined', frame=1)
    for o in [mum, coy] + list(mum.children_recursive) + list(coy.children_recursive): common.vis(o, 90, True); common.vis(o, 91, False)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=24)
    key_cam(cam, 90, (0.55, -3.3, 1.55), (0.55, 1.2, -0.75))            # high three-quarter diorama view, like the beaver establishing shot
    cam.data.lens = 24; cam.data.keyframe_insert('lens', frame=90)
    key_cam(cam, 91, (0.2, -3.1, -0.55), (0.15, -0.5, -1.05))            # straight-on cutaway: rain runs down the shaft into the nursery
    cam.data.lens = 30; cam.data.keyframe_insert('lens', frame=91)
    const_keys(cam)
    for fc in cam.data.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    sc.frame_start, sc.frame_end = 90, 91; sc.frame_set(90)
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    key_outlines([90, 91], px=3.6)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
