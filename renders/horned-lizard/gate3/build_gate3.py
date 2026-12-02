# Texas horned lizard vs red-tailed hawk, Gate 3 build: characters (turnarounds normal / puffed / flattened, hawk perched
# and in flight, expressions, close-ups, old-vs-new and scale), a motion test on the real set, and the set stills.
#   blender -b --factory-startup --python build_gate3.py -- OUT_DIR [turn,motion,env]
# Writes OUT_DIR/turnaround.blend, motion.blend, environment.blend (30 fps). Rendering: run_gate3.py on the GPU (viewport).
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, SRC)
import chars                                     # puts library, rigs and motion on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
PARTS = set(argv[1].split(',')) if len(argv) > 1 else {'turn', 'motion', 'env'}
T0 = time.time(); FPS = 30
from mathutils import Vector

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import common, sky, motion
    for m in ('common', 'lib3'):
        mod = sys.modules.get(m)
        if mod and hasattr(mod, 'MATS'): mod.MATS.clear()
    motion.FPS = FPS
    M = sys.modules.get('motion')
    if M: M._IKPREV.clear(); M._REAR.clear(); M.SPLASH.clear(); M._SETTLE.clear()
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
    sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-30)); sc.collection.objects.link(so)
    sky.build('world')
    return sc

def look(co, loc, target):
    d = Vector(target) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(name, loc, target, lens=40):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 1000; co = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(co)
    co.location = loc; look(co, loc, target); return co

def key_cam(co, f, loc, target, lens=None):
    co.location = loc; look(co, loc, target); co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
    if lens: co.data.lens = lens; co.data.keyframe_insert('lens', frame=f)

def const_all():
    ads = [o.animation_data for o in bpy.data.objects] + [o.data.animation_data for o in bpy.data.objects if o.data and hasattr(o.data, 'animation_data')]
    ads += [o.data.shape_keys.animation_data for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
    ads += [w.node_tree.animation_data for w in bpy.data.worlds if w.node_tree] + [bpy.context.scene.animation_data]
    for ad in ads:
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path.startswith('pose.'): continue
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def save(name):
    p = os.path.join(OUT, name); bpy.ops.wm.save_as_mainfile(filepath=p); print('SAVED', p, '%.1f s' % (time.time() - T0), flush=True)

def bone_world(rig, bone, at='mid'):
    pb = rig.pose.bones[bone]; p = (pb.head + pb.tail) / 2 if at == 'mid' else getattr(pb, at)
    return rig.matrix_world @ p

def objs_of(root):
    return [root] + list(root.children_recursive) + ([o for o in bpy.data.objects if o.name.startswith(root.name.replace('_rig', '') + '_ik')] if root.type == 'ARMATURE' else [])

def show_only(root, f0, f1):
    import common
    for o in objs_of(root):
        if o.type in ('MESH', 'EMPTY', 'ARMATURE'): common.vis(o, f0, True); common.vis(o, f1 + 1, False)

def hide_from(root, f):
    import common
    for o in objs_of(root): common.vis(o, f, False)

# ------------------------------------------------------------------------------------------------ turnaround, expressions, close-ups
# 101-104 lizard side/front/three_q/back   105-108 lizard PUFFED   109-112 hawk perched   113-116 hawk wings open (flight)
# 117-121 lizard moods   122-126 hawk moods   127 lizard head close-up (crown of horns)   128 lizard back close-up (spots, spines, fringe)
# 129 hawk head close-up   130 hawk talons close-up   131 scale: lizard | hawk | old hero, same camera   132 lizard FLATTENED (hiding)
if 'turn' in PARTS:
    sc = fresh(); import common, motion, sky
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    sky.set_state('day')
    g = common.box('ground', -20, 60, -20, 20, -0.1, 0.0, [common.toon('ground', '#c99d68')]); g['kind'] = 'set'
    liz = chars.lizard('lizard'); set_rest(liz, (0.0, 0.0, 0.0), 0.0); apply(liz, 'idle_breathe', (1, 140)); set_expression(liz, 'calm', frame=1)
    hk = chars.hawk('hawk')
    perch = common.prim('cylinder', 'perch', (10.0, 0.0, 0.42), (0.035, 0.035, 0.45), common.toon('bark', '#4a3326'), rot=(math.pi / 2, 0, 0), vertices=14); common.outline(perch, 0.004); perch['kind'] = 'set'
    old = chars.old_porcupine('old_porc'); set_rest(old, (20.0, 0.0, 0.0), 0.0); apply(old, 'idle_breathe', (1, 140))
    for f in range(1, 141): chars.hawk_pose(hk, f, (10.0, 0.0, 0.62), heading=0.0, spread=0.0, legs=1.0, grip=0.6, fan=0.3)
    for r in (liz, hk, old):
        for o in objs_of(r): common.vis(o, 1, False)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=40); VIEWS = []; f = 101
    VW = (('side', (0.02, -1, 0.25)), ('front', (1, 0.0, 0.3)), ('three_q', (0.72, -0.72, 0.45)), ('back', (-1, 0.15, 0.35)))
    def turn(nm, root, cx, d, tz, tag='', views=VW):
        global f
        show_only(root, f, f + len(views) - 1)
        for vn, (dx, dy, dz) in views:
            key_cam(cam, f, (cx + dx * d, dy * d, tz + dz * d), (cx, 0.0, tz)); VIEWS.append(nm + tag + ' ' + vn); f += 1
    chars.set_puff(liz, 0.0, frame=1); chars.set_puff(liz, 0.0, frame=f); turn('lizard', liz, 0.0, 0.30, 0.015)                 # 101-104
    chars.set_puff(liz, 1.0, frame=f); turn('lizard', liz, 0.0, 0.30, 0.02, ' PUFFED'); chars.set_puff(liz, 0.0, frame=f)       # 105-108
    show_only(perch, f, f + 3); turn('hawk', hk, 10.0, 1.5, 0.62)                                                                # 109-112
    for k in range(4): chars.hawk_pose(hk, f + k, (10.0, 0.0, 2.6), heading=0.0, spread=1.0, amp=0.0, legs=0.0, fan=0.8)        # high: the from-below camera stays above the ground
    turn('hawk', hk, 10.0, 2.4, 2.6, ' WINGS OPEN', views=(('top', (0.05, -0.35, 1.0)), ('below', (0.2, -0.45, -0.9)), ('front', (1, -0.15, 0.1)), ('side', (0.0, -1, 0.2))))   # 113-116
    for k in range(20): chars.hawk_pose(hk, f + k, (10.0, 0.0, 0.62), heading=0.0, spread=0.0, legs=1.0, grip=0.6, fan=0.3)
    EXPR = ('calm', 'scared', 'determined', 'happy', 'sleepy')
    show_only(liz, f, f + 4)
    for ex in EXPR:
        sc.frame_set(f); hp = bone_world(liz, 'head')
        key_cam(cam, f, (hp.x + 0.12, hp.y - 0.10, hp.z + 0.035), (hp.x, hp.y, hp.z)); set_expression(liz, ex, frame=f); VIEWS.append('lizard ' + ex); f += 1   # 117-121
    set_expression(liz, 'calm', frame=f)
    show_only(hk, f, f + 4); show_only(perch, f, f + 4)
    for ex in EXPR:
        hp = Vector((10.0 + 0.19, 0.0, 0.62 + 0.09))
        key_cam(cam, f, (hp.x + 0.38, hp.y - 0.30, hp.z + 0.06), (hp.x, hp.y, hp.z)); chars.hawk_expression(hk, ex, frame=f); VIEWS.append('hawk ' + ex); f += 1   # 122-126
    chars.hawk_expression(hk, 'determined', frame=f)
    show_only(liz, f, f + 1); sc.frame_set(f); hp = bone_world(liz, 'head')
    key_cam(cam, f, (hp.x + 0.07, hp.y - 0.11, hp.z + 0.07), (hp.x - 0.01, hp.y, hp.z + 0.005)); VIEWS.append('lizard head: crown of horns'); f += 1        # 127
    key_cam(cam, f, (-0.02, -0.12, 0.16), (-0.005, 0.0, 0.01)); VIEWS.append('lizard back: spots, spines, fringe'); f += 1                                  # 128
    show_only(hk, f, f + 1); show_only(perch, f, f + 1)
    hp = Vector((10.19, 0.0, 0.71)); key_cam(cam, f, (hp.x + 0.3, hp.y - 0.26, hp.z + 0.04), (hp.x + 0.02, hp.y, hp.z)); VIEWS.append('hawk head: hooked beak, cere, brow'); f += 1  # 129
    key_cam(cam, f, (10.25, -0.3, 0.5), (10.02, 0.0, 0.47)); VIEWS.append('hawk talons on the branch'); f += 1                                                # 130
    # 131: scale, one camera over all three (moved together so the relative size is true)
    for r, x in ((liz, 0.0), (hk, 10.0), (old, 20.0)): show_only(r, f, f)
    show_only(perch, f, f)
    sc.frame_set(f)
    for k in range(1): chars.hawk_pose(hk, f, (0.75, 0.0, 0.18), heading=math.pi, spread=0.0, legs=1.0)          # hawk standing next to her for scale
    key_cam(cam, f, (0.35, -2.2, 0.35), (0.35, 0.0, 0.15), lens=40); VIEWS.append('scale: lizard | hawk (same camera)'); f += 1
    chars.hawk_pose(hk, f, (10.0, 0.0, 0.62), heading=0.0, spread=0.0, legs=1.0, grip=0.6, fan=0.3)
    # 132: flattened against the ground (hiding)
    show_only(liz, f, f); chars.set_flat(liz, 0.0, frame=f - 1); chars.set_flat(liz, 1.0, frame=f)
    key_cam(cam, f, (0.25, -0.32, 0.12), (0.0, 0.0, 0.01)); VIEWS.append('lizard FLATTENED (hiding)'); chars.set_flat(liz, 0.0, frame=f + 1); f += 1
    # 133: the old hero (porcupine) vs the new hero, same camera
    show_only(old, f, f); show_only(liz, f, f); sc.frame_set(f)
    old.location = (0.55, 0.3, 0.0); old.keyframe_insert('location', frame=f)                      # r1: the two stood 20 m apart (empty tile)
    old.location = (20.0, 0.0, 0.0); old.keyframe_insert('location', frame=f + 1)
    key_cam(cam, f, (0.28, -1.25, 0.32), (0.28, 0.15, 0.05), lens=40); VIEWS.append('old hero (porcupine) | new hero'); f += 1
    sc.frame_start, sc.frame_end = 101, f - 1; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    cam['views'] = json.dumps(VIEWS)
    const_all()
    import anim
    LZ = set(objs_of(liz)) | set(liz.children_recursive)
    anim.key_outlines(range(101, f), px=3.6, only={o for o in sc.objects if o not in LZ})
    anim.key_outlines(range(101, f), px=2.2, only=LZ)                                                   # r1: her ink was as thick as her legs
    save('turnaround.blend')

# ------------------------------------------------------------------------------------------------ motion test on the real set (two lanes)
# Lane 1 (cam_liz): she walks to the ant trail, licks up ants (tongue), sprints under the bush, flattens and freezes,
#                   then walks out onto the pale sand, puffs up with her horns out.
# Lane 2 (cam_hawk): the hawk on its branch looks around, takes off (flapping), glides a circle, swoops down, lands with
#                   its legs forward and looks around.
if 'motion' in PARTS:
    sc = fresh(); import common, motion, set as S, anim
    from motion import apply, set_rest
    from rigbase import set_expression
    W = S.build(dress=False); G = W['ground']; AX, AY = W['ANTS']; BX, BY = W['BUSH']
    liz = chars.lizard('lizard'); set_rest(liz, (AX + 0.5, AY - 0.35, 0.0), 2.6); BEATS = []; f = 1
    SEQ = [('walk', 90, dict(path=[(AX - 0.12, AY - 0.1, 0.0)])), ('idle_breathe', 75, dict(target=(AX - 0.2, AY - 0.1, 0.0))),
           ('trot', 36, dict(path=[(BX + 0.12, BY - 0.12, 0.0), (BX + 0.02, BY - 0.02, 0.0)])), ('idle_breathe', 60, {}),
           ('walk', 120, dict(path=[(W['PALE'][0] - 0.3, W['PALE'][1] - 0.1, 0.0)])), ('idle_breathe', 75, {})]
    for act, n, kw in SEQ:
        apply(liz, act, (f, f + n - 1), ground=G, **kw)
        BEATS.append(dict(actor=liz.name, action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_liz')); f += n
    b = BEATS
    for k in range(3):                                                    # licking up ants: three tongue flicks
        t0 = b[1]['f0'] + 12 + k * 20; chars.lizard_tongue(liz, t0, 0.0); chars.lizard_tongue(liz, t0 + 3, 1.0); chars.lizard_tongue(liz, t0 + 6, 0.0)
    set_expression(liz, 'calm', frame=1); set_expression(liz, 'happy', frame=b[1]['f0']); set_expression(liz, 'scared', frame=b[2]['f0'])
    chars.set_flat(liz, 0.0, frame=b[3]['f0']); chars.set_flat(liz, 1.0, frame=b[3]['f0'] + 6); chars.set_flat(liz, 1.0, frame=b[3]['f1']); chars.set_flat(liz, 0.0, frame=b[3]['f1'] + 8)
    set_expression(liz, 'calm', frame=b[4]['f0']); set_expression(liz, 'determined', frame=b[5]['f0'])
    chars.set_puff(liz, 0.0, frame=b[5]['f0']); chars.set_puff(liz, 1.0, frame=b[5]['f0'] + 9)
    NF_l = f - 1
    S.make_ants(f1=NF_l + 2)
    # lane 2: the hawk, from the tree branch
    hk = chars.hawk('hawk'); bx, by, bz = W['branch']; P0 = (bx, by, bz + chars.PERCH_H)
    LAND = (0.6, 0.6, 0.0 + 0.155)
    keys = [(1, P0), (60, P0), (75, (bx + 0.25, by - 0.05, bz + 0.45)), (110, (bx + 1.4, by - 0.4, bz + 1.3)), (150, (bx + 2.8, by + 0.4, bz + 1.6)),
            (190, (bx + 2.0, by + 1.6, bz + 1.5)), (230, (bx + 1.0, by + 0.8, bz + 1.2)), (262, (LAND[0] - 0.4, LAND[1] + 0.05, 0.45)), (280, LAND), (390, LAND)]
    def ctrl(f):
        if f < 60: return dict(amp=0.0, spread=0.0, legs=1.0, grip=0.7, look=(0.5 * math.sin(f / 12.0), 0.15), heading=-0.6, fan=0.3)
        if f < 110: return dict(amp=0.9, rate=3.4, spread=1.0, legs=max(0.0, 1.0 - (f - 60) / 12.0), fan=0.6)
        if f < 236: return dict(amp=0.25 if f < 150 else 0.0, rate=2.6, spread=1.0, fan=0.5)
        if f < 268: return dict(amp=0.0, spread=0.85, legs=min(2.0, (f - 236) / 10.0), grip=0.0, fan=0.9, pitch=0.25)
        if f < 282: return dict(amp=0.7, rate=4.0, spread=1.0, legs=1.6, grip=0.2, fan=1.0, pitch=-0.5)
        k = min(1.0, (f - 282) / 10.0)
        return dict(amp=0.0, spread=1.0 - k, legs=1.0, grip=0.5, look=(0.7 * math.sin((f - 282) / 14.0), 0.25), fan=0.4)
    anim.fly(hk, 1, 390, keys, ctrl, chars.hawk_pose, heading0=-0.6, fps=FPS)
    chars.hawk_expression(hk, 'calm', frame=1); chars.hawk_expression(hk, 'determined', frame=60)
    BEATS.append(dict(actor=hk.name, action='perch_fly_swoop_land', f0=1, f1=390, subject=True, camera='cam_hawk'))
    NF = max(NF_l, 390); sc.frame_start, sc.frame_end = 1, NF
    # cameras: a smoothed follow cam on each lane
    for name, src, dist, h, lens in (('cam_liz', liz, 0.75, 0.38, 32), ('cam_hawk', hk, 3.0, 0.9, 30)):
        cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 1000
        sm = None
        for fr in range(1, NF + 1, 2):
            sc.frame_set(fr); p = src.matrix_world.translation.copy()
            sm = p if sm is None else sm.lerp(p, 0.12)
            key_cam(cam, fr, (sm.x + 0.25 * dist, sm.y - dist, max(0.08, sm.z * 0.5) + h), (sm.x + 0.05 * dist, sm.y + 0.05, sm.z + 0.02))
    sc.render.resolution_x, sc.render.resolution_y = 720, 640; sc.eevee.taa_render_samples = 8
    sc['beats'] = json.dumps(BEATS)
    for c in ('cam_liz', 'cam_hawk'):
        sc.camera = bpy.data.objects[c]; anim.key_outlines(range(1, NF + 1, 6), px=3.4, only=(set(liz.children_recursive) if c == 'cam_liz' else set(hk.children_recursive)) | {o for o in sc.objects if o.get('kind') == 'set'})
    sc.camera = bpy.data.objects['cam_liz']
    save('motion.blend')

# ------------------------------------------------------------------------------------------------ the set stills, with the cast for scale
# 90: wide high three-quarter (the whole clearing: tree with the hawk, ant nest, bush, puddle on pale sand, grass)
# 91: low close at the ant nest (she licks ants; her back against the dirt and pebbles = camouflage)
# 92: low close at the puddle (pale sand: she stands out), the hawk landing beside her
# 93: the bush: she hides flattened under its edge
if 'env' in PARTS:
    sc = fresh(); import common, motion, set as S, anim
    from motion import apply, set_rest
    from rigbase import set_expression
    W = S.build(); G = W['ground']; AX, AY = W['ANTS']; BX, BY = W['BUSH']; PX, PY = W['PUDDLE'][:2]
    S.make_ants(f1=100)
    liz = chars.lizard('lizard'); set_rest(liz, (AX - 0.2, AY - 0.14, 0.0), 0.5); apply(liz, 'idle_breathe', (1, 95), ground=G)
    hk = chars.hawk('hawk'); bx, by, bz = W['branch']
    for f in range(1, 96): chars.hawk_pose(hk, f, (bx, by, bz + chars.PERCH_H), heading=-0.6, spread=0.0, legs=1.0, grip=0.7, look=(0.3, 0.2), fan=0.3)
    chars.hawk_pose(hk, 92, (PX - 0.55, PY - 0.25, 0.155), heading=0.2, spread=0.3, legs=1.0, grip=0.4, look=(0.0, 0.3), fan=0.6)
    chars.hawk_pose(hk, 93, (bx, by, bz + chars.PERCH_H), heading=-0.6, spread=0.0, legs=1.0, grip=0.7, look=(0.3, 0.2), fan=0.3)
    liz.location = (AX - 0.2, AY - 0.14, 0.0); liz.keyframe_insert('location', frame=90)
    liz.location = (PX - 0.75, PY - 0.35, 0.0); liz.keyframe_insert('location', frame=92)
    liz.location = (BX + 0.03, BY - 0.24, 0.0); liz.keyframe_insert('location', frame=93)
    chars.set_flat(liz, 0.0, frame=92); chars.set_flat(liz, 1.0, frame=93)
    set_expression(liz, 'calm', frame=90); set_expression(hk if False else liz, 'scared', frame=92)
    sc.frame_start, sc.frame_end = 90, 93; sc.frame_set(90)
    cam = camera('cam', (0.0, -4.2, 2.0), (0.0, 0.5, 0.0), lens=22)
    key_cam(cam, 90, (-0.2, -4.4, 1.6), (-0.2, 0.5, 0.25))
    key_cam(cam, 91, (AX - 0.05, AY - 0.62, 0.20), (AX - 0.25, AY - 0.05, 0.02))
    key_cam(cam, 92, (PX - 0.35, PY - 1.4, 0.45), (PX - 0.65, PY - 0.25, 0.08))
    key_cam(cam, 93, (BX + 0.22, BY - 0.72, 0.14), (BX + 0.03, BY - 0.24, 0.015))
    const_all()
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    LZ = set(liz.children_recursive) | {liz}
    anim.key_outlines([90, 91, 92, 93], px=3.6, only={o for o in sc.objects if o not in LZ}); anim.key_outlines([90, 91, 92, 93], px=2.2, only=LZ)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
