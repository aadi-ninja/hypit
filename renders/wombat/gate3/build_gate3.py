# Wombat vs dingo, Gate 3 build: characters (turnarounds, expressions, close-ups, old-vs-new, scale),
# a motion test on the real set, and the woodland + burrow set at dusk and at night.
#   blender -b --factory-startup --python build_gate3.py -- OUT_DIR [turn,motion,env]
# Writes OUT_DIR/turnaround.blend, motion.blend, environment.blend. Rendering happens on the GPU (run_gate3.py, viewport method).
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, SRC)
import chars                                     # puts library, rigs and motion on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
PARTS = set(argv[1].split(',')) if len(argv) > 1 else {'turn', 'motion', 'env'}
T0 = time.time()
from mathutils import Vector

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import common, sky
    for m in ('common', 'lib3'):
        mod = sys.modules.get(m)
        if mod and hasattr(mod, 'MATS'): mod.MATS.clear()
    M = sys.modules.get('motion')
    if M: M._IKPREV.clear(); M._REAR.clear(); M.SPLASH.clear(); M._SETTLE.clear()
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
    sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
    sky.build('world')
    return sc

def look(co, loc, target):
    d = Vector(target) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(name, loc, target, lens=40):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 1000; co = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(co)
    co.location = loc; look(co, loc, target); return co

def key_cam(co, f, loc, target):
    co.location = loc; look(co, loc, target); co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)

def const_all():
    ads = [o.animation_data for o in bpy.data.objects] + [o.data.animation_data for o in bpy.data.objects if o.data and hasattr(o.data, 'animation_data')]
    ads += [o.data.shape_keys.animation_data for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
    ads += [w.node_tree.animation_data for w in bpy.data.worlds if w.node_tree] + [bpy.context.scene.animation_data]
    for m in bpy.data.materials:
        if m.node_tree: ads.append(m.node_tree.animation_data)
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

def centre(objs):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); pts += [o.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
    return sum(pts, Vector()) / max(1, len(pts))

def show_only(rig, f0, f1):
    import common
    for o in [rig] + list(rig.children_recursive):
        common.vis(o, f0, True); common.vis(o, f1 + 1, False)

# ------------------------------------------------------------------------------------------------ turnaround, expressions, close-ups
# 101-104 wombat side/front/three_q/back   105-108 joey   109-112 dingo   113-117 wombat moods   118-122 dingo moods
# 123 claws close-up   124 wombat face   125 the rump shield from behind   126 dingo eye
# 127 scale: wombat   128 scale: dingo   129 old hero (beaver)   130 old predator (wolf)   131 scale: joey
if 'turn' in PARTS:
    sc = fresh(); import common, motion, sky
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    sky.set_state('day')
    g = common.box('ground', -20, 70, -20, 20, -0.1, 0.0, [common.toon('ground', '#a9a86c')]); g['kind'] = 'set'
    wom = chars.wombat('wombat'); joy = chars.joey('joey'); din = chars.dingo('dingo'); bev = chars.old_beaver('old_beaver'); wlf = chars.old_wolf('old_wolf')
    CAST = [('wombat', wom, 0.0, 2.0, 0.22), ('joey', joy, 10.0, 0.95, 0.1), ('dingo', din, 20.0, 3.1, 0.45), ('old_beaver', bev, 30.0, 2.1, 0.24), ('old_wolf', wlf, 40.0, 3.4, 0.45)]
    for nm, rig, x, d, tz in CAST:
        set_rest(rig, (x, 0.0, 0.0), 0.0); apply(rig, 'idle_breathe', (1, 140)); set_expression(rig, 'calm', frame=1)
        for o in [rig] + list(rig.children_recursive): common.vis(o, 1, False)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=40); VIEWS = []; f = 101
    VW = (('side', (0.05, -1, 0.18)), ('front', (1, 0.0, 0.2)), ('three_q', (0.72, -0.72, 0.3)), ('back', (-1, 0.15, 0.25)))
    def turn(nm, rig, x, d, tz):
        global f
        cx = x - (0.2 if nm in ('dingo', 'old_wolf') else 0.0)
        show_only(rig, f, f + 3)
        for vn, (dx, dy, dz) in VW:
            key_cam(cam, f, (cx + dx * d, dy * d, tz + dz * d), (cx, 0.0, tz)); VIEWS.append(nm + ' ' + vn); f += 1
    for c_ in CAST[:3]: turn(*c_)                                              # 101-112
    EXPR = ('calm', 'scared', 'determined', 'happy', 'sleepy')
    for (nm, rig, off) in (('wombat', wom, (0.75, -0.62, 0.08)), ('dingo', din, (0.85, -0.7, 0.07))):
        show_only(rig, f, f + 4)
        for ex in EXPR:
            sc.frame_set(f); hp = bone_world(rig, 'head')
            key_cam(cam, f, (hp.x + off[0], hp.y + off[1], hp.z + off[2]), (hp.x, hp.y, hp.z)); set_expression(rig, ex, frame=f)
            VIEWS.append(nm + ' ' + ex); f += 1
    for rig in (wom, din): set_expression(rig, 'calm', frame=f)
    # 123: the front claws, low and close
    show_only(wom, f, f + 2); sc.frame_set(f)
    cl = centre([o for o in wom.children_recursive if o.name.startswith('wombat_claw')][:4])
    key_cam(cam, f, (cl.x + 0.32, cl.y - 0.30, cl.z + 0.12), (cl.x - 0.02, cl.y, cl.z + 0.02)); VIEWS.append('claws close-up'); f += 1
    # 124: the face: wide bare nose, small far-set eyes, small round ears
    sc.frame_set(f); hp = bone_world(wom, 'head')
    key_cam(cam, f, (hp.x + 0.62, hp.y - 0.22, hp.z + 0.10), (hp.x + 0.05, hp.y, hp.z)); VIEWS.append('wombat face close-up'); f += 1
    # 125: the rump shield from behind, a little low (the flat back end that plugs the tunnel)
    sc.frame_set(f); hp = bone_world(wom, 'hips')
    key_cam(cam, f, (hp.x - 0.95, hp.y - 0.30, hp.z + 0.10), (hp.x - 0.1, hp.y, hp.z)); VIEWS.append('rump shield close-up'); f += 1
    # 126: dingo eye
    show_only(din, f, f); sc.frame_set(f)
    eyes = [o for o in din.children_recursive if o.name.startswith('dingo_eye')]
    eye = min((o.matrix_world.translation for o in eyes), key=lambda v: v.y) if eyes else bone_world(din, 'head')
    key_cam(cam, f, (eye.x + 0.30, eye.y - 0.42, eye.z + 0.04), (eye.x - 0.02, eye.y, eye.z)); VIEWS.append('dingo eye close-up'); f += 1
    # 127-131: same camera distance + lens for each character (true relative scale)
    for nm, rig, x, d, tz in (CAST[0], CAST[2], CAST[3], CAST[4], CAST[1]):
        cx = x - (0.2 if nm in ('dingo', 'old_wolf') else 0.0)
        show_only(rig, f, f); key_cam(cam, f, (cx, -6.0, 0.5), (cx, 0.0, 0.45)); VIEWS.append('scale ' + nm); f += 1
    sc.frame_start, sc.frame_end = 101, f - 1; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    cam['views'] = json.dumps(VIEWS)
    const_all()
    key_outlines(range(101, f), px=4.0)
    save('turnaround.blend')

# ------------------------------------------------------------------------------------------------ motion test on the real set (two lanes)
# Lane 1 (cam_wom): she walks, then sprints along the woodland floor to her door, runs head-first down the tunnel,
#                   stops and braces (rump to the door), the twerk (visual gag), the shove-up, braces again, walks on to the
#                   sleeping chamber, digs at the chamber wall, and sleeps.
# Lane 2 (cam_din): the dingo walks, trots, gallops, stops, bites (snaps at a target), pokes its head forward, wrenches back
#                   (head stuck), then lies down to wait.
if 'motion' in PARTS:
    sc = fresh(); import common, motion, set as S
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    W = S.build(); G = W['ground']; YC = W['YC']; S.set_time('dusk', W=W)
    wom = chars.wombat('wombat'); set_rest(wom, (-6.6, YC, 0.0), 0.0)
    parts = []
    for i in range(10):
        c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.024 + 0.008 * (i % 3),) * 3, common.toon('clod', '#a8693f'), subdivisions=1)
        common.outline(c_, 0.003); c_['kind'] = 'fx'; parts.append(c_)
    BEATS = []; f = 1
    SEQ = [('walk', 90, dict(path=[(-5.7, YC, 0.0)])), ('gallop', 110, dict(path=[(-1.1, YC, 0.0)])),
           ('walk', 170, dict(path=[(-0.4, YC, 0.0), (0.4, YC, 0.0), (1.0, YC, 0.0)], follow_slope=True)),
           ('brace', 60, {}), ('twerk', 75, {}), ('shove_up', 45, dict(rise=0.06)), ('brace', 50, {}),
           ('walk', 170, dict(path=[(2.0, YC, 0.0), (3.0, YC, 0.0)], follow_slope=True)), ('dig_forward', 100, dict(path=[(3.25, YC, 0.0)], particles=parts)),
           ('sleep', 100, dict(drop=0.07))]
    MOOD = {'walk': 'calm', 'gallop': 'scared', 'brace': 'determined', 'twerk': 'happy', 'shove_up': 'determined', 'dig_forward': 'happy', 'sleep': 'sleepy'}
    for act, n, kw in SEQ:
        apply(wom, act, (f, f + n - 1), ground=G, **kw); set_expression(wom, MOOD.get(act, 'calm'), frame=f)
        if act == 'dig_forward':
            for c_ in parts: common.vis(c_, 1, False); common.vis(c_, f, True); common.vis(c_, f + n, False)
        BEATS.append(dict(actor=wom.name, action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_wom')); f += n
    NF_w = f - 1
    din = chars.dingo('dingo'); set_rest(din, (-16.2, YC + 0.35, 0.0), 0.0); f = 1; TG = (-9.0, YC + 0.35, 0.25)
    SEQ = [('walk', 100, dict(path=[(-15.3, YC + 0.35, 0.0)])), ('trot', 70, dict(path=[(-14.0, YC + 0.35, 0.0)])),
           ('gallop', 100, dict(path=[(-10.6, YC + 0.35, 0.0)])), ('walk', 50, dict(path=[(-10.0, YC + 0.35, 0.0)])),
           ('bite', 130, dict(target=TG)), ('poke_head', 70, dict(target=TG)), ('wrench', 80, dict(target=TG)),
           ('lie_down', max(120, NF_w - 600), dict(target=TG))]
    MOOD = {'walk': 'calm', 'trot': 'determined', 'gallop': 'determined', 'bite': 'determined', 'poke_head': 'determined', 'wrench': 'scared', 'lie_down': 'sleepy'}
    for act, n, kw in SEQ:
        apply(din, act, (f, f + n - 1), ground=G, **kw); set_expression(din, MOOD.get(act, 'calm'), frame=f)
        BEATS.append(dict(actor=din.name, action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_din')); f += n
    NF = max(NF_w, f - 1); sc.frame_start, sc.frame_end = 1, NF
    for name, rig, dist, h, lens in (('cam_wom', wom, 2.5, 0.55, 30), ('cam_din', din, 3.4, 0.9, 30)):
        cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cd.lens = lens; cd.clip_end = 1000
        sm = None
        for fr in range(1, NF + 1, 2):
            sc.frame_set(fr); p = rig.matrix_world.translation.copy()
            sm = p if sm is None else sm.lerp(p, 0.12)
            key_cam(cam, fr, (sm.x + 0.2 * dist, W['FY'] - dist, sm.z + h), (sm.x + 0.05 * dist, sm.y, sm.z + 0.15))
    sc.camera = bpy.data.objects['cam_wom']; sc.render.resolution_x, sc.render.resolution_y = 720, 640; sc.eevee.taa_render_samples = 8
    sc['beats'] = json.dumps(BEATS)
    key_outlines(range(1, NF + 1, 6), px=3.6)
    def _left(o):                                                          # set pieces only the dingo's camera sees (its lane, x < -8)
        if o.type != 'MESH' or o.parent is not None and o.parent.type == 'ARMATURE': return False
        return max((o.matrix_world @ Vector(c)).x for c in o.bound_box) < -8.0
    sc.camera = bpy.data.objects['cam_din']; key_outlines(range(1, NF + 1, 6), px=3.6, only=set(din.children_recursive) | {o for o in sc.objects if _left(o)}); sc.camera = bpy.data.objects['cam_wom']
    save('motion.blend')

# ------------------------------------------------------------------------------------------------ the set at dusk and at night, with the cast for scale
# 90: wide, dusk (she runs for her door, the dingo behind her)   91: wide, night (same framing)
# 92: cutaway close at dusk: she is braced in the tunnel, rump to the door   93: the sleeping chamber at night, she sleeps
if 'env' in PARTS:
    sc = fresh(); import common, motion, set as S
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    W = S.build(); G = W['ground']; YC = W['YC']
    wom = chars.wombat('wombat'); set_rest(wom, (-1.4, YC, 0.0), 0.0); apply(wom, 'idle_breathe', (1, 91), ground=G)
    din = chars.dingo('dingo'); set_rest(din, (-3.4, YC + 0.5, 0.0), -0.1); apply(din, 'idle_breathe', (1, 95), ground=G)
    set_expression(wom, 'scared', frame=90); set_expression(din, 'determined', frame=90)
    set_rest_ = motion.set_rest
    # frame 92-93: she has moved into the tunnel / the chamber (teleport keys are fine: these are stills)
    def place(rig, f_, pos, hd):
        rig.location = pos; rig.rotation_euler = (0, 0, hd); rig.keyframe_insert('location', frame=f_); rig.keyframe_insert('rotation_euler', frame=f_)
        M = motion.info(rig); from mathutils import Euler
        for ln, rest in M['legs'].items():
            t = M['ikobj'][ln]; w = Vector(pos) + Euler((0, 0, hd)).to_matrix() @ (Vector(rest) * M['s']); w.z = G(w.x, w.y) + rest[2] * M['s'] + 0.008
            t.location = w; t.keyframe_insert('location', frame=f_)
    place(wom, 92, (1.0, YC, G(1.0, YC)), 0.0); set_expression(wom, 'determined', frame=92)
    place(wom, 93, (3.25, YC, W['ROOM_FLOOR']), 0.0); set_expression(wom, 'sleepy', frame=93)
    place(din, 92, (-0.9, YC + 0.1, 0.0), 0.0); place(din, 93, (-3.0, YC + 0.9, 0.0), 0.2)
    S.set_time('dusk', frame=90, W=W); S.set_time('night', frame=91, W=W); S.set_time('dusk', frame=92, W=W); S.set_time('night', frame=93, W=W)
    sc.frame_start, sc.frame_end = 90, 93; sc.frame_set(90)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=22)
    key_cam(cam, 90, (-0.6, -5.4, 1.5), (-0.4, 1.0, 0.0))
    key_cam(cam, 91, (-0.6, -5.4, 1.5), (-0.4, 1.0, 0.0))
    key_cam(cam, 92, (0.6, -2.6, 0.1), (0.6, 0.0, -0.35))
    key_cam(cam, 93, (3.0, -2.5, -0.1), (3.1, 0.0, -0.55))
    const_all()
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    key_outlines([90, 91, 92, 93], px=3.6)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
