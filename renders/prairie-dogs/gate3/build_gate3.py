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
            ('pup', chars.prairie_dog('pup', pup=True), 20.0, 'idle_breathe', 1.0, 0.07),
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
    sc = fresh(); import common, motion, prairie, ground, trees, rocks_plants, sky
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    FY = -0.6                                         # front cut face
    sc['front_y'] = FY; prairie.MOUNDS.clear()
    # burrow (about 3 m deep for a 35 cm animal, scaled): crater door at x=0, listening post just inside,
    # deep grass-lined nursery, back tunnel up to a low dome door at x=1.45
    TUBES = [[(0.0, 0.30), (0.0, -0.32), (-0.06, -0.50)],
             [(-0.04, -0.46), (0.22, -0.48)],                                           # side passage to the listening post
             [(-0.06, -0.50), (-0.24, -1.05), (-0.14, -1.70), (0.30, -2.02)],
             [(0.92, -2.02), (1.22, -1.50), (1.40, -0.80), (1.45, 0.30)]]
    ROOMS = [((0.38, -0.48), (0.20, 0.20, 0.13)),                                        # listening post
             ((0.62, -2.06), (0.42, 0.26, 0.21))]                                       # nursery
    cut = [prairie.build('tube', path=p, radius=0.15, face_y=FY, seed=i) for i, p in enumerate(TUBES)]
    cut += [prairie.build('room', centre=c, size=s_, face_y=FY, seed=7 + i) for i, (c, s_) in enumerate(ROOMS)]
    soil = ground.build('cutaway', x0=-2.6, x1=3.4, y0=FY, y1=3.2, top=0.0, bottom=-4.2, cutters=cut); soil['kind'] = 'set'
    for c in cut: c.hide_viewport = True
    far = common.box('far_ground', -20, 20, 3.2, 60, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); far['kind'] = 'set'
    for x0, x1 in ((-20, -2.6), (3.4, 20)):
        sd = common.box('side_ground', x0, x1, FY, 3.2, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); sd['kind'] = 'set'
    floor = common.box('floor', -20, 20, -12, 60, -4.4, -4.2, [common.toon('floorsoil', '#9a6745')]); floor['kind'] = 'set'
    prairie.build('crater_mound', loc=(0.0, FY, 0.0), cut_y=FY, seed=2)
    prairie.build('dome_mound', loc=(1.45, FY, 0.0), cut_y=FY, seed=3)
    for i, (x, y) in enumerate([(-1.8, 2.2), (2.6, 2.6), (-0.6, 6.0), (1.9, 8.5), (-3.0, 10.0), (4.0, 12.5), (0.7, 15.0)]):
        prairie.build('crater_mound' if i % 2 == 0 else 'dome_mound', loc=(x, y, 0.0), seed=10 + i)
    prairie.build('straw_bed', loc=(0.62, FY + 0.12, -2.26), seed=4)
    LAWN = (0.7, 0.6, 1.6)
    prairie.build('stubble', x0=-2.6, x1=3.4, y0=FY + 0.02, y1=3.2, density=55, seed=1, clip=LAWN)
    prairie.build('tallgrass', x0=-2.6, x1=3.4, y0=FY + 0.04, y1=3.2, density=30, seed=2, clip=LAWN)
    prairie.build('tallgrass', x0=-20, x1=20, y0=3.2, y1=22, density=4, seed=5, height=0.62)
    for i, (x, y) in enumerate([(-2.2, 2.9), (3.0, 1.8), (-3.8, 7.0), (4.8, 9.0), (-1.4, 13.0)]):
        trees.build('bush', loc=(x, y, 0.0), radius=0.32, leaf='#9db07a', seed=i)
    for i, (x, y) in enumerate([(-1.1, 0.1), (2.2, 0.3), (1.2, 2.5), (-2.0, 1.0)]):
        rocks_plants.build('rock', loc=(x, y, 0.0), size=1.4, seed=i)
    for i in range(14):
        rocks_plants.build('flower', loc=(-2.4 + 0.42 * i, 0.9 + 1.9 * ((i * 0.37) % 1), 0.0), size=1.6, color=['#ffd23f', '#ffffff', '#c58cff'][i % 3], seed=i)
    sky.build('hills', loc=(0.6, 40.0, -0.8), size=1.0)
    for loc, sz in (((-2.5, 30.0, 4.2), 1.4), ((3.5, 34.0, 5.6), 1.1)):
        g_ = sky.build('clouds', loc=loc, size=sz)
        for c in g_.children: c.visible_shadow = False                # no dark cloud shadows on the hills
    import random; rr = random.Random(9)                  # pebbles and roots in the cut face, so the deep soil isn't a blank wall
    for i in range(34):
        x, z = rr.uniform(-2.5, 3.3), rr.uniform(-4.0, -0.15)
        if any(abs(x - px) < 0.3 and abs(z - pz) < 0.3 for px, pz in sum(TUBES, []) + [c for c, _ in ROOMS]): continue
        sz = rr.uniform(0.03, 0.08); pb = common.prim('ico_sphere', 'pebble', (x, FY + 0.005, z), (sz, sz * 0.5, sz * 0.7), common.toon('pebble', rr.choice(['#8f7a68', '#a08f7d', '#7d6a5a'])), subdivisions=2); pb['kind'] = 'set'
    near_tunnel = lambda x, z: any(math.hypot(x - px, z - pz) < 0.3 for P_ in TUBES for (ax, az), (bx, bz) in zip(P_[:-1], P_[1:])
                                   for px, pz in [(ax + (bx - ax) * k / 8, az + (bz - az) * k / 8) for k in range(9)]) or \
                                   any(math.hypot((x - c[0]) / (s_[0] + 0.12), (z - c[1]) / (s_[2] + 0.12)) < 1 for c, s_ in ROOMS)
    for i in range(9):
        x0 = rr.uniform(-2.4, 3.2); pts = [(x0, -0.02)]
        for k in range(5): pts.append((pts[-1][0] + rr.uniform(-0.08, 0.08), pts[-1][1] - rr.uniform(0.06, 0.12)))
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            if near_tunnel(bx, bz): break                 # roots stop at the tunnel wall, never cross in front of it
            L = math.hypot(bx - ax, bz - az); rt = common.prim('cylinder', 'root', ((ax + bx) / 2, FY + 0.004, (az + bz) / 2), (0.007, 0.007, L / 2), common.toon('root', '#6e4a30'),
                                                              rot=(0, math.atan2(bx - ax, bz - az), 0), vertices=6); rt['kind'] = 'set'
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    # cast for scale: mum on watch on the crater flank, three pups asleep on the straw, the coyote in the tall grass behind
    mum = chars.prairie_dog('mum'); set_rest(mum, (0.17, FY + 0.17, 0.0), -0.25); apply(mum, 'stand_sentinel', (1, 90), ground=prairie.height)
    NUR = lambda x, y: -2.24
    for i, x in enumerate((0.44, 0.62, 0.80)):
        p = chars.prairie_dog('pup%d' % i, pup=True); set_rest(p, (x, FY + 0.12, -2.24), (0.4, -0.3, 2.6)[i]); apply(p, 'sleep', (1, 90), ground=NUR); set_expression(p, 'sleepy', frame=1)
    coy = chars.coyote('coyote'); set_rest(coy, (2.55, 2.1, 0.0), 3.6); apply(coy, 'walk', (1, 90), path=[(2.2, 1.85, 0.0)], ground=prairie.height)
    set_expression(mum, 'calm', frame=1); set_expression(coy, 'determined', frame=1)
    sc.frame_start, sc.frame_end = 90, 90; sc.frame_set(90)
    cam = camera('cam', (0.72, -5.4, 0.9), (0.72, 0.4, -1.0), lens=32)
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    key_outlines([90], px=3.6)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
