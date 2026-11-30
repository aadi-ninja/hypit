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
if 'turn' in PARTS:
    sc = fresh(); import common, motion
    from rigbase import set_expression
    from lib3 import key_outlines
    g = common.box('ground', -20, 20, -20, 20, -0.1, 0.0, [common.toon('grass', '#9fd16b')]); g['kind'] = 'set'
    mum = chars.prairie_dog('mum'); mum.location = (0, 0, 0)
    pup = chars.prairie_dog('pup', pup=True); pup.location = (0.05, 0.42, 0)
    coy = chars.coyote('coyote'); coy.location = (0.0, 1.25, 0)
    # one sentinel pose next to the 4-legged one, so the sheet shows the stance used for the lookout and alarm call
    mum2 = chars.prairie_dog('mum_stand'); motion.set_rest(mum2, (0.0, -0.5, 0.0), 0.0); motion.apply(mum2, 'stand_sentinel', (1, 120))
    # views: whole cast (frames 1-4), then mum's face for each expression (frames 5-9)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=40)
    tgt = (0.15, 0.45, 0.32)
    views = {'side': (0.25, -4.2, 0.9), 'front': (4.4, 0.45, 0.95), 'three_q': (3.0, -2.9, 1.3), 'back': (-4.2, 1.0, 1.0)}
    for i, loc in enumerate(views.values()): key_cam(cam, i + 1, loc, tgt)
    head = (0.16, 0.0, 0.11)
    EXPR = ('calm', 'scared', 'determined', 'happy', 'sleepy')
    for j, ex in enumerate(EXPR):
        f = 5 + j; key_cam(cam, f, (0.62, -0.42, 0.2), head)
        for r in (mum, pup, coy): set_expression(r, ex, frame=f)
    for r in (mum, pup, coy): set_expression(r, 'calm', frame=1); set_expression(r, 'calm', frame=4)
    set_expression(mum2, 'calm', frame=1)
    const_keys(cam)
    for o in mum2.children_recursive: pass
    sc.frame_start, sc.frame_end = 1, 9; sc.frame_set(120);
    # freeze mum2 in its final sentinel pose for every frame
    for o in [mum2] + [bpy.data.objects[n] for n in json.loads(mum2['rigmeta'])['ik'].values()]:
        ad = o.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                v = fc.evaluate(120); fc.keyframe_points.clear(); fc.keyframe_points.insert(1, v)
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    cam['views'] = json.dumps(list(views) + ['expr_' + e for e in EXPR])
    key_outlines(range(1, 10), px=4.0)
    save('turnaround.blend')

# ------------------------------------------------------------------------------------------------ motion test (two lanes)
if 'motion' in PARTS:
    sc = fresh(); import common, motion, prairie
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    g = common.box('ground', -10, 40, -10, 20, -0.2, 0.0, [common.toon('grass', '#9fd16b')]); g['kind'] = 'set'
    prairie.build('tallgrass', x0=-2, x1=12, y0=0.7, y1=2.2, density=30, seed=2)
    prairie.build('tallgrass', x0=-2, x1=14, y0=4.6, y1=7, density=20, seed=3, height=0.55)
    m0 = prairie.build('crater_mound', loc=(2.15, 0.0, 0.0), seed=1)
    pd = chars.prairie_dog('mum'); set_rest(pd, (0.0, 0.0, 0.0), 0.0)
    clods = [common.prim('ico_sphere', 'clod', (0, 0, -20), (0.012,) * 3, common.toon('clodsoil', '#9a6a45'), subdivisions=1) for _ in range(8)]
    for d in clods: d['kind'] = 'fx'; common.vis(d, 1, False)
    SEQ = [('walk', 90, dict(path=[(0.9, 0, 0)])), ('bite_grass', 90, {}), ('walk', 50, dict(path=[(1.25, 0, 0)])),
           ('dig_forward', 100, dict(path=[(1.45, 0, 0)])), ('walk', 70, dict(path=[(1.85, 0, 0)])),
           ('stand_sentinel', 90, {}), ('jump_yip', 120, dict(yips=2)), ('stand_sentinel', 40, {})]
    EX = {'dig_forward': 'determined', 'stand_sentinel': 'calm', 'jump_yip': 'happy', 'bite_grass': 'calm'}
    f = 1; BEATS = []
    for act, n, kw in SEQ:
        kw = dict(kw)
        if act == 'dig_forward':
            for d in clods: common.vis(d, f, True); common.vis(d, f + n, False)
        apply(pd, act, (f, f + n - 1), particles=clods if act == 'dig_forward' else None, **kw)
        set_expression(pd, EX.get(act, 'calm'), frame=f); BEATS.append(dict(actor='mum', action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_pd')); f += n
    NF_pd = f - 1
    coy = chars.coyote('coyote'); set_rest(coy, (-0.5, 5.0, 0.0), 0.0)
    SEQ = [('walk', 120, dict(path=[(1.6, 5.0, 0)])), ('trot', 120, dict(path=[(4.4, 5.0, 0)])), ('turn_in_place', 70, dict(angle=-math.pi / 2)),
           ('poke_head', 110, {}), ('dig_forward', 130, dict(path=[(4.42, 4.9, 0)], target=(4.4, 4.3, 0.0)))]
    f = 1
    for act, n, kw in SEQ:
        apply(coy, act, (f, f + n - 1), **kw); set_expression(coy, 'determined' if act in ('poke_head', 'dig_forward') else 'calm', frame=f)
        BEATS.append(dict(actor='coyote', action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_coy')); f += n
    NF = max(NF_pd, f - 1); sc.frame_start, sc.frame_end = 1, NF
    # two follow cameras (prairie dog, coyote), high 3/4 view
    for name, rig, dist, h in (('cam_pd', pd, 1.15, 0.45), ('cam_coy', coy, 3.2, 1.3)):
        cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cd.lens = 32
        for fr in range(1, NF + 1, 2):
            sc.frame_set(fr); x = rig.location.x; y = rig.location.y
            key_cam(cam, fr, (x + 0.25 * dist, y - dist, h), (x + 0.05 * dist, y, 0.18 * dist / 1.15 * (0.4 if name == 'cam_pd' else 0.35)))
    sc.camera = bpy.data.objects['cam_pd']; sc.render.resolution_x, sc.render.resolution_y = 720, 640; sc.eevee.taa_render_samples = 8
    sc['beats'] = json.dumps(BEATS)
    for cname in ('cam_pd', 'cam_coy'):
        sc.camera = bpy.data.objects[cname]
    sc.camera = bpy.data.objects['cam_pd']; key_outlines(range(1, NF + 1, 6), px=3.6)
    save('motion.blend')

# ------------------------------------------------------------------------------------------------ prairie cutaway set
if 'env' in PARTS:
    sc = fresh(); import common, motion, prairie, ground, trees, rocks_plants, sky
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    FY = -0.6                                         # front cut face
    sc['front_y'] = FY
    # burrow: crater door at x=0, listening post just inside, deep nursery, back tunnel up to a low dome door at x=1.85
    TUBES = [[(0.0, 0.25), (0.0, -0.30), (-0.06, -0.48)],
             [(-0.04, -0.42), (0.24, -0.44)],                                           # side passage to the listening post
             [(-0.06, -0.48), (-0.26, -0.92), (-0.16, -1.36), (0.30, -1.56)],
             [(1.00, -1.56), (1.45, -1.12), (1.76, -0.58), (1.85, 0.25)]]
    ROOMS = [((0.38, -0.44), (0.20, 0.20, 0.13)),                                        # listening post
             ((0.66, -1.60), (0.44, 0.26, 0.21))]                                       # nursery
    cut = [prairie.build('tube', path=p, radius=0.15, face_y=FY, seed=i) for i, p in enumerate(TUBES)]
    cut += [prairie.build('room', centre=c, size=s, face_y=FY, seed=7 + i) for i, (c, s) in enumerate(ROOMS)]
    soil = ground.build('cutaway', x0=-2.4, x1=3.0, y0=FY, y1=3.2, top=0.0, bottom=-3.4, cutters=cut); soil['kind'] = 'set'
    for c in cut: c.hide_viewport = True
    far = common.box('far_ground', -14, 16, 3.2, 40, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); far['kind'] = 'set'
    for x0, x1 in ((-14, -2.4), (3.0, 16)):
        sd = common.box('side_ground', x0, x1, FY - 0.0, 3.2, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); sd['kind'] = 'set'
    floor = common.box('floor', -14, 16, -12, 40, -3.6, -3.4, [common.toon('floorsoil', '#9a6745')]); floor['kind'] = 'set'
    prairie.build('crater_mound', loc=(0.0, FY, 0.0), cut_y=FY, seed=2)
    prairie.build('dome_mound', loc=(1.85, FY, 0.0), cut_y=FY, seed=3)
    for i, (x, y) in enumerate([(-1.7, 1.9), (2.4, 2.5), (-0.4, 5.2), (1.6, 7.4), (-2.8, 9.0), (3.6, 11.0), (0.6, 13.5)]):
        prairie.build('crater_mound' if i % 2 == 0 else 'dome_mound', loc=(x, y, 0.0), seed=10 + i)
    prairie.build('straw_bed', loc=(0.66, FY + 0.12, -1.80), seed=4)
    LAWN = (0.9, 0.5, 1.55)
    prairie.build('stubble', x0=-2.4, x1=3.0, y0=FY + 0.02, y1=3.2, density=55, seed=1, clip=LAWN)
    prairie.build('tallgrass', x0=-2.4, x1=3.0, y0=FY + 0.04, y1=3.2, density=34, seed=2, clip=LAWN)
    prairie.build('tallgrass', x0=-14, x1=16, y0=3.2, y1=16, density=6, seed=5, height=0.5)
    for i, (x, y) in enumerate([(-2.0, 2.8), (2.8, 1.6), (-3.5, 6.0), (4.5, 8.0), (-1.2, 12.0)]):
        trees.build('bush', loc=(x, y, 0.0), radius=0.32, leaf='#9db07a', seed=i)
    for i, (x, y) in enumerate([(-1.0, 0.0), (2.3, 0.2), (1.2, 2.4), (-1.9, 0.8)]):
        rocks_plants.build('rock', loc=(x, y, 0.0), size=1.4, seed=i)
    for i in range(14):
        rocks_plants.build('flower', loc=(-2.2 + 0.39 * i, 0.9 + 1.9 * ((i * 0.37) % 1), 0.0), size=1.6, color=['#ffd23f', '#ffffff', '#c58cff'][i % 3], seed=i)
    sky.build('hills', loc=(0.6, 22.0, -0.6), size=2.6); sky.build('clouds', loc=(-1.5, 18.0, 5.2), size=1.3); sky.build('clouds', loc=(3.0, 20.0, 6.4), size=1.0)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    # cast for scale: mum on watch at the crater rim, three pups asleep in the nursery, the coyote in the tall grass behind
    mum = chars.prairie_dog('mum'); set_rest(mum, (-0.02, FY + 0.18, 0.12), 0.0); apply(mum, 'stand_sentinel', (1, 90))
    for i, x in enumerate((0.48, 0.66, 0.84)):
        p = chars.prairie_dog('pup%d' % i, pup=True); set_rest(p, (x, FY + 0.12, -1.76), (0.4, -0.3, 2.6)[i]); apply(p, 'sleep', (1, 90)); set_expression(p, 'sleepy', frame=1)
    coy = chars.coyote('coyote'); set_rest(coy, (-1.6, 1.4, 0.0), -0.45); apply(coy, 'walk', (1, 90), path=[(-1.25, 1.25, 0.0)])
    set_expression(mum, 'calm', frame=1)
    sc.frame_start, sc.frame_end = 90, 90; sc.frame_set(90)
    cam = camera('cam', (0.6, -4.6, 0.75), (0.6, 0.4, -0.85), lens=30)
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    key_outlines([90], px=3.6)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
