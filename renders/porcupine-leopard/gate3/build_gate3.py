# Porcupine vs leopard, Gate 3 build: characters (turnarounds, quills down/raised, expressions, close-ups, old-vs-new),
# a motion test on the real set, and the savanna set at sunset and at night.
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
    """every keyed channel (camera, visibility, expression and quill shape keys, sky, lamp) steps instead of blending"""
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

def centre(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    c = sum((o.matrix_world @ v.co for v in me.vertices), Vector()) / max(1, len(me.vertices)); e.to_mesh_clear(); return c

def show_only(rig, f0, f1):
    import common
    for o in [rig] + list(rig.children_recursive):
        common.vis(o, f0, True); common.vis(o, f1 + 1, False)

# ------------------------------------------------------------------------------------------------ turnaround, expressions, close-ups
# 101-104 porcupine (quills lying) side/front/three_q/back   105-108 the same with quills RAISED   109-112 leopard
# 113-117 porcupine moods   118-122 leopard moods   123 rattle close-up (raised)   124 porcupine face (eye, nose, orange incisors)
# 125 leopard eye   126 scale: porcupine   127 scale: leopard   128 old hero (beaver base)   129 old predator (snow leopard)
# 130 crest close-up (raised)
if 'turn' in PARTS:
    sc = fresh(); import common, motion, sky
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    import set as S
    sky.set_state('day')
    g = common.box('ground', -20, 60, -20, 20, -0.1, 0.0, [common.toon('ground', '#c7b452')]); g['kind'] = 'set'
    por = chars.porcupine('porcupine'); leo = chars.leopard('leopard'); bev = chars.old_beaver('old_beaver'); snw = chars.old_snow_leopard('old_snow')
    CAST = [('porcupine', por, 0.0, 2.1, 0.24), ('leopard', leo, 10.0, 3.4, 0.38), ('old_beaver', bev, 20.0, 2.1, 0.24), ('old_snow', snw, 30.0, 3.4, 0.38)]
    for nm, rig, x, d, tz in CAST:
        set_rest(rig, (x, 0.0, 0.0), 0.0); apply(rig, 'idle_breathe', (1, 140)); set_expression(rig, 'calm', frame=1)
        for o in [rig] + list(rig.children_recursive): common.vis(o, 1, False)
    chars.set_quills(por, 0.0, frame=1)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=40); VIEWS = []; f = 101
    VW = (('side', (0.05, -1, 0.18)), ('front', (1, 0.0, 0.2)), ('three_q', (0.72, -0.72, 0.3)), ('back', (-1, 0.15, 0.25)))
    def turn(nm, rig, x, d, tz, tag=''):
        global f
        cx = x - (0.25 if 'leopard' in nm else 0.0)
        show_only(rig, f, f + 3)
        for vn, (dx, dy, dz) in VW:
            key_cam(cam, f, (cx + dx * d, dy * d, tz + dz * d), (cx, 0.0, tz)); VIEWS.append(nm + tag + ' ' + vn); f += 1
    turn(*CAST[0])                                                         # 101-104 lying
    chars.set_quills(por, 1.0, frame=f); turn('porcupine', por, 0.0, 2.4, 0.3, ' raised')     # 105-108 raised
    chars.set_quills(por, 0.0, frame=f); turn(*CAST[1])                    # 109-112 leopard
    EXPR = ('calm', 'scared', 'determined', 'happy', 'sleepy')
    for (nm, rig, off) in (('porcupine', por, (0.42, -0.36, 0.05)), ('leopard', leo, (0.62, -0.5, 0.05))):
        show_only(rig, f, f + 4)
        for ex in EXPR:
            sc.frame_set(f); hp = bone_world(rig, 'head')
            key_cam(cam, f, (hp.x + off[0], hp.y + off[1], hp.z + off[2]), (hp.x, hp.y, hp.z)); set_expression(rig, ex, frame=f)
            VIEWS.append(nm + ' ' + ex); f += 1
    for rig in (por, leo): set_expression(rig, 'calm', frame=f)
    # 123: the rattle, quills raised, from behind-low
    show_only(por, f, f + 1); chars.set_quills(por, 1.0, frame=f); sc.frame_set(f)
    rt = centre(next(o for o in por.children if o.name.startswith('porcupine_rattle')))
    key_cam(cam, f, (rt.x - 0.42, rt.y - 0.32, rt.z + 0.12), (rt.x, rt.y, rt.z)); VIEWS.append('rattle close-up'); f += 1
    # 124: the face, quills down: small eye, big dark nose, orange incisors
    chars.set_quills(por, 0.0, frame=f); sc.frame_set(f); hp = bone_world(por, 'head')
    eyes = [o for o in por.children_recursive if o.name.startswith('porcupine_eye')]
    eye = min((o.matrix_world.translation for o in eyes), key=lambda v: v.y) if eyes else hp
    key_cam(cam, f, (hp.x + 0.30, hp.y - 0.26, hp.z - 0.01), (hp.x + 0.06, hp.y, hp.z - 0.02)); VIEWS.append('porcupine face close-up'); f += 1
    # 125: leopard eye
    show_only(leo, f, f); sc.frame_set(f)
    eyes = [o for o in leo.children_recursive if o.name.startswith('leopard_eye')]; eye = min((o.matrix_world.translation for o in eyes), key=lambda v: v.y)
    key_cam(cam, f, (eye.x + 0.30, eye.y - 0.45, eye.z + 0.04), (eye.x - 0.02, eye.y, eye.z)); VIEWS.append('leopard eye close-up'); f += 1
    # 126-129: same camera distance + lens per character (true relative scale), then the old hero and old predator
    for nm, rig, x, d, tz in (CAST[0], CAST[1], CAST[2], CAST[3]):
        cx = x - (0.25 if 'leopard' in nm or 'snow' in nm else 0.0)
        show_only(rig, f, f); key_cam(cam, f, (cx, -6.0, 0.5), (cx, 0.0, 0.45)); VIEWS.append('scale ' + nm); f += 1
    # 130: the crest, raised, from the front-side, a little above
    show_only(por, f, f); chars.set_quills(por, 1.0, frame=f); sc.frame_set(f); hp = bone_world(por, 'head')
    key_cam(cam, f, (hp.x + 0.55, hp.y - 0.62, hp.z + 0.28), (hp.x - 0.12, hp.y, hp.z + 0.12)); VIEWS.append('crest close-up'); f += 1
    sc.frame_start, sc.frame_end = 101, f - 1; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    cam['views'] = json.dumps(VIEWS)
    const_all()
    if os.environ.get('LOOK') == '1':             # look B + the v2 leopard (aadi 2026-12-03): check the new model on the turnaround first
        import look_pl; look_pl.apply()
    key_outlines(range(101, f), px=4.0)
    save('turnaround.blend')

# ------------------------------------------------------------------------------------------------ motion test on the real set (two lanes)
# Lane 1 (cam_por): she waddles out of the rocks into the open, digs for roots, turns her back (to the right, where the
#                   leopard comes from), raises her quills and rattles her tail with stamps, then charges BACKWARDS.
# Lane 2 (cam_leo): the leopard walks, stalks low through the grass, charges (gallop) along the front, slows, crouches.
if 'motion' in PARTS:
    sc = fresh(); import common, motion, set as S
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    W = S.build(); G = W['ground']; S.set_time('dusk', W=W)
    por = chars.porcupine('porcupine'); set_rest(por, (-2.3, 1.0, 0.0), -0.25)
    DX, DY = W['DIG']; BEATS = []; f = 1
    parts = []                                                             # dirt clods flung back while she digs
    for i in range(12):
        c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.028 + 0.008 * (i % 3),) * 3, common.toon('clod', '#9c5a37'), subdivisions=1)
        common.outline(c_, 0.003); c_['kind'] = 'fx'; parts.append(c_)
    SEQ = [('walk', 230, dict(path=[(-1.2, 0.6, 0.0), (DX - 0.38, DY, 0.0)])), ('dig_forward', 140, dict(path=[(DX - 0.3, DY, 0.0)], particles=parts)),
           ('idle_breathe', 30, {}), ('turn_in_place', 120, dict(angle=math.pi)), ('rattle', 150, {}),
           ('trot', 34, dict(path=[(DX + 1.1, DY, 0.0)], backward=True)), ('idle_breathe', 60, {})]       # the charge: ~1.4 m, rump first
    for act, n, kw in SEQ:
        apply(por, act, (f, f + n - 1), ground=G, **kw)
        set_expression(por, {'walk': 'calm', 'dig_forward': 'happy', 'idle_breathe': 'calm', 'turn_in_place': 'scared'}.get(act, 'determined'), frame=f)
        if act == 'rattle': chars.set_quills(por, 0.0, frame=f); chars.set_quills(por, 1.0, frame=f + 24)
        if act == 'dig_forward':
            for c_ in parts: common.vis(c_, 1, False); common.vis(c_, f, True); common.vis(c_, f + n, False)
        BEATS.append(dict(actor=por.name, action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_por')); f += n
    chars.set_quills(por, 1.0, frame=f + 10); chars.set_quills(por, 0.4, frame=f + 40)
    NF_p = f - 1
    # the leopard's lane is its own stretch of savanna to the right (x 12..21), so it never crosses the porcupine's camera (r1)
    leo = chars.leopard('leopard'); set_rest(leo, (21.0, 0.3, 0.0), math.pi)
    f = 1; LT = (12.6, 1.2, 0.2)                                                              # what it stares at when it stops
    SEQ = [('walk', 120, dict(path=[(19.8, 0.3, 0.0)])), ('stalk', 180, dict(path=[(17.4, 0.3, 0.0)])), ('idle_breathe', 30, {}),
           ('gallop', 150, dict(path=[(12.2, 0.3, 0.0)])), ('trot', 70, dict(path=[(10.9, 0.32, 0.0)])), ('walk', 60, dict(path=[(10.0, 0.35, 0.0)])),
           ('turn_in_place', 90, dict(angle=math.atan2(LT[1] - 0.35, LT[0] - 10.0) - math.pi)),
           ('crouch_lash', max(60, NF_p - 620), dict(target=LT, crouch=0.05))]   # heavy chest: a shallower crouch keeps it off the ground
    for act, n, kw in SEQ:
        apply(leo, act, (f, f + n - 1), ground=G, **kw); set_expression(leo, 'determined', frame=f)
        BEATS.append(dict(actor=leo.name, action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_leo')); f += n
    NF = max(NF_p, f - 1); sc.frame_start, sc.frame_end = 1, NF
    for name, rig, dist, h, lens in (('cam_por', por, 2.6, 1.15, 30), ('cam_leo', leo, 3.6, 1.5, 30)):
        cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cd.lens = lens; cd.clip_end = 1000
        sm = None; hold = [b for b in BEATS if b['actor'] == rig.name and b['action'] == 'trot']      # the charge: camera holds, she crosses the frame
        for fr in range(1, NF + 1, 2):
            sc.frame_set(fr); p = rig.matrix_world.translation.copy()
            if rig is por and hold and hold[-1]['f0'] - 30 <= fr <= hold[-1]['f1'] + 40: p = Vector((DX + 0.4, DY, 0.0))
            sm = p if sm is None else sm.lerp(p, 0.12)
            key_cam(cam, fr, (sm.x + 0.30 * dist, sm.y - dist, sm.z + h), (sm.x + 0.1 * dist, sm.y + 0.2, sm.z + 0.25))
    sc.camera = bpy.data.objects['cam_por']; sc.render.resolution_x, sc.render.resolution_y = 720, 640; sc.eevee.taa_render_samples = 8
    sc['beats'] = json.dumps(BEATS)
    key_outlines(range(1, NF + 1, 6), px=3.6)
    def _right(o):                                                          # set pieces only the leopard's camera sees (its lane, x > 9)
        if o.type != 'MESH' or o.parent is not None and o.parent.type == 'ARMATURE': return False
        return min((o.matrix_world @ Vector(c)).x for c in o.bound_box) > 9.0
    sc.camera = bpy.data.objects['cam_leo']; key_outlines(range(1, NF + 1, 6), px=3.6, only=set(leo.children_recursive) | {o for o in sc.objects if _right(o)}); sc.camera = bpy.data.objects['cam_por']
    save('motion.blend')

# ------------------------------------------------------------------------------------------------ the set at sunset and at night, with the cast for scale
# 90: wide, sunset (she digs in the open, the leopard crouched in the grass)   91: wide, night (same framing)
# 92: low close at night: she has turned her back, quills raised; the leopard in front of her face
# 93: low close at sunset: the dig patch and the rocks behind
if 'env' in PARTS:
    sc = fresh(); import common, motion, set as S
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    W = S.build(); G = W['ground']; DX, DY = W['DIG']
    por = chars.porcupine('porcupine'); set_rest(por, (DX - 0.42, DY + 0.05, 0.0), math.pi); apply(por, 'idle_breathe', (1, 95), ground=G)   # rump to the leopard
    leo = chars.leopard('leopard'); set_rest(leo, (3.3, 0.9, 0.0), math.pi + 0.15); apply(leo, 'crouch_lash', (1, 95), ground=G, target=(DX, DY, 0.2), crouch=0.05)
    set_expression(por, 'calm', frame=1); set_expression(leo, 'determined', frame=1)
    chars.set_quills(por, 0.0, frame=90); chars.set_quills(por, 0.0, frame=91); chars.set_quills(por, 1.0, frame=92); chars.set_quills(por, 0.0, frame=93)
    S.set_time('dusk', frame=90, W=W); S.set_time('night', frame=91, W=W); S.set_time('night', frame=92, W=W); S.set_time('dusk', frame=93, W=W)
    sc.frame_start, sc.frame_end = 90, 93; sc.frame_set(90)
    cam = camera('cam', (0.8, -6.6, 3.3), (0.8, 1.2, -0.25), lens=24)                 # high three-quarter: the set fills the frame, a strip of cut soil below
    key_cam(cam, 90, (0.8, -6.6, 3.3), (0.8, 1.2, -0.25))
    key_cam(cam, 91, (0.8, -6.6, 3.3), (0.8, 1.2, -0.25))
    key_cam(cam, 92, (1.2, -3.6, 1.45), (1.5, 0.7, 0.2))                            # above the grass tips
    key_cam(cam, 93, (-0.4, -3.4, 1.4), (-0.5, 1.0, 0.1))
    const_all()
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    key_outlines([90, 91, 92, 93], px=3.6)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
