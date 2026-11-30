# Mountain goat vs snow leopard, Gate 3 build: characters, close-ups, motion test and the cliff set.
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
    for m in ('common', 'lib3'):                 # material caches point at the old file's data: reset them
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

def const_keys(o):
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def save(name):
    p = os.path.join(OUT, name); bpy.ops.wm.save_as_mainfile(filepath=p); print('SAVED', p, '%.1f s' % (time.time() - T0), flush=True)

def bone_world(rig, bone, at='mid'):
    pb = rig.pose.bones[bone]; p = (pb.head + pb.tail) / 2 if at == 'mid' else getattr(pb, at)
    return rig.matrix_world @ p

# ------------------------------------------------------------------------------------------------ turnaround, expressions, close-ups
# Frames 101..112: mum, kid, leopard x (side, front, three-quarter, back). 113..122: mum and leopard moods.
# 123: hoof close-up (cloven toes + dewclaws). 124: eye close-up (horizontal pupil). 125: mum + kid + leopard side by side for scale.
if 'turn' in PARTS:
    sc = fresh(); import common, motion
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    g = common.box('ground', -20, 60, -20, 20, -0.1, 0.0, [common.toon('grass', '#9dcf68')]); g['kind'] = 'set'
    CAST = [('mum', chars.ibex('mum'), 0.0, 2.6, 0.5), ('kid', chars.ibex('kid', kid=True), 10.0, 1.7, 0.32),
            ('leopard', chars.snow_leopard('leopard'), 20.0, 3.4, 0.38)]
    for nm, rig, x, d, tz in CAST:
        set_rest(rig, (x, 0.0, 0.0), 0.0); apply(rig, 'idle_breathe', (1, 130)); set_expression(rig, 'calm', frame=1)
    def show_only(rig, f0, f1):
        for o in [rig] + list(rig.children_recursive):
            common.vis(o, 1, False); common.vis(o, f0, True); common.vis(o, f1 + 1, False)
    cam = camera('cam', (0, 0, 0), (0, 0, 0), lens=40); VIEWS = []; f = 101
    for nm, rig, x, d, tz in CAST:
        cx = x - (0.25 if nm == 'leopard' else 0.0)
        for vn, (dx, dy, dz) in (('side', (0.05, -1, 0.18)), ('front', (1, 0.0, 0.2)), ('three_q', (0.72, -0.72, 0.3)), ('back', (-1, 0.15, 0.25))):
            key_cam(cam, f, (cx + dx * d, dy * d, tz + dz * d), (cx, 0.0, tz)); VIEWS.append(nm + ' ' + vn); f += 1
    for i, (nm, rig, x, d, tz) in enumerate(CAST): show_only(rig, 101 + 4 * i, 104 + 4 * i)
    EXPR = ('calm', 'scared', 'determined', 'happy', 'sleepy')
    for (nm, rig, off) in (('mum', CAST[0][1], (0.55, -0.42, 0.06)), ('leopard', CAST[2][1], (0.62, -0.5, 0.05))):
        for o in [rig] + list(rig.children_recursive): common.vis(o, f, True); common.vis(o, f + 5, False)
        for ex in EXPR:
            sc.frame_set(f); hp = bone_world(rig, 'head')
            key_cam(cam, f, (hp.x + off[0], hp.y + off[1], hp.z + off[2]), (hp.x, hp.y, hp.z)); set_expression(rig, ex, frame=f)
            VIEWS.append(nm + ' ' + ex); f += 1
    mum = CAST[0][1]
    for o in [mum] + list(mum.children_recursive): common.vis(o, f, True); common.vis(o, f + 2, False)
    set_expression(mum, 'calm', frame=f)                                   # the expression keys are constant: reset after 'sleepy'
    sc.frame_set(f); hf = bone_world(mum, 'fpR', 'head')                    # right front hoof from behind-outside, low: heel pads, dewclaws, cleft
    hc = (hf.x + 0.02, hf.y, 0.04)
    key_cam(cam, f, (hc[0] - 0.21, hc[1] - 0.19, 0.10), (hc[0], hc[1], 0.05)); VIEWS.append('mum hoof close-up'); f += 1
    sc.frame_set(f); hp = bone_world(mum, 'head')
    eyes = [o for o in mum.children_recursive if o.name.startswith('mum_eye')]; eye = min((o.matrix_world.translation for o in eyes), key=lambda v: v.y)
    key_cam(cam, f, (eye.x + 0.10, eye.y - 0.30, eye.z + 0.03), (eye.x, eye.y, eye.z)); VIEWS.append('mum eye close-up'); f += 1
    # scale line-up: the same camera distance and lens for each character (frames 125-127); make_sheets puts them side by side
    for nm, rig, x, d, tz in CAST:
        cx = x - (0.25 if nm == 'leopard' else 0.0)
        for o in [rig] + list(rig.children_recursive): common.vis(o, f, True); common.vis(o, f + 1, False)
        key_cam(cam, f, (cx, -6.0, 0.55), (cx, 0.0, 0.5)); VIEWS.append('scale ' + nm); f += 1
    for o in [mum] + list(mum.children_recursive): common.vis(o, f, True); common.vis(o, f + 1, False)
    set_expression(mum, 'calm', frame=f)                                   # 128: the same hoof from the front-outside, low: the V between the toes
    key_cam(cam, f, (hc[0] + 0.21, hc[1] - 0.12, 0.07), (hc[0] + 0.01, hc[1] + 0.005, 0.035)); VIEWS.append('mum hoof front'); f += 1
    const_keys(cam)
    for o in bpy.data.objects:
        if o.data and getattr(o.data, 'shape_keys', None) and o.data.shape_keys.animation_data and o.data.shape_keys.animation_data.action:
            for fc in o.data.shape_keys.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    sc.frame_start, sc.frame_end = 101, f - 1; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    cam['views'] = json.dumps(VIEWS)
    key_outlines(range(101, f), px=4.0)
    save('turnaround.blend')

# ------------------------------------------------------------------------------------------------ motion test on the real set (two lanes)
# Lane 1 (cam_goat): mum walks in the meadow, trots to the lip, runs out along the hero ledge (climbing), hops onto the nursery
#                    shelf, where the kid is waiting; the kid walks a few steps to her.
# Lane 2 (cam_cat):  the leopard stalks across the meadow, charges (gallop), and stops at the lip, crouched, tail lashing.
if 'motion' in PARTS:
    sc = fresh(); import common, motion, set as S
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    W = S.build()
    G = W['ground']; ly, lz = W['ledge_y'], W['ledge_z']; ny, nz = W['nursery_y'], W['nursery_z']
    mum = chars.ibex('mum'); set_rest(mum, (-6.0, -1.2, W['meadow_z'](-6.0, -1.2)), 0.25)
    kid = chars.ibex('kid', kid=True); set_rest(kid, (12.25, ny(12.25), nz(12.25)), math.pi)
    BEATS = []; f = 1
    R = W['route']; wy = W['walk_y']
    def P(i, x): sg = R[i]; return (x, wy(sg, x), S._interp(sg['path'], x))
    # Round 4 route (natural-mountain reference): run along each broken ledge, JUMP the gaps between ledges, the wedged block
    # and the slanted slab, land on the nursery shelf
    ST = dict(stance=(0.0, 0.13))      # hooves pulled in under the body onto the thin lips (world m, + toward the face)
    SEQ = [('walk', 150, dict(path=[(-3.0, -0.4, 0.0)], **ST)),
           ('trot', 170, dict(path=[(-2.0, 1.4, 0.0), (-1.0, min(W['face'](x_, 0.3) for x_ in (-1.2, -0.8, -0.4, 0.0, 0.4)) - 0.3, 0.0), P(0, 0.45)], **ST)),       # arrive along the face, not head-on into it
           ('trot', 50, dict(head=0.0, path=[P(0, 0.85), P(0, 1.1)], follow_slope=True, **ST)), ('hop', 40, dict(head=0.0, path=[P(1, 2.45)], height=0.36, **ST)),
           ('trot', 40, dict(head=0.0, path=[P(1, 2.75), P(1, 2.95)], follow_slope=True, **ST)), ('hop', 44, dict(head=0.0, path=[P(2, 4.1)], height=0.42, **ST)),
           ('trot', 20, dict(head=0.0, path=[P(2, 4.3)], **ST)), ('hop', 42, dict(head=0.0, path=[P(3, 5.55)], height=0.42, **ST)),
           ('trot', 45, dict(head=0.0, path=[P(3, 5.9), P(3, 6.25)], follow_slope=True, **ST)), ('hop', 42, dict(head=0.0, path=[P(4, 7.6)], height=0.45, **ST)),
           ('trot', 35, dict(head=0.0, path=[P(4, 8.15)], follow_slope=True, **ST)), ('hop', 54, dict(head=0.0, path=[P(5, 9.7)], height=0.48, **ST)),
           ('walk', 50, dict(path=[P(5, 10.3)], **ST)), ('idle_breathe', 120, dict(**ST))]
    for act, n, kw in SEQ:
        apply(mum, act, (f, f + n - 1), ground=G, **kw); set_expression(mum, 'determined' if act in ('trot', 'hop', 'climb_down_bank') else 'calm', frame=f)
        BEATS.append(dict(actor=mum.name, action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_goat')); f += n
    NF_g = f - 1
    apply(kid, 'idle_breathe', (1, 720), ground=G); apply(kid, 'walk', (721, 780), path=[(11.65, ny(11.65), nz(11.65))], ground=G)        # stops nose to nose, not inside her
    apply(kid, 'idle_breathe', (781, NF_g), ground=G, target=(10.3, ny(10.3), nz(10.3))); set_expression(kid, 'happy', frame=721)
    cat = chars.snow_leopard('leopard'); set_rest(cat, (-9.0, 1.4, W['meadow_z'](-9.0, 1.4)), -0.3)
    f = 1
    SEQ = [('stalk', 200, dict(path=[(-6.5, 0.6, 0.0), (-5.6, 0.2, 0.0)])), ('idle_breathe', 40, {}),
           ('gallop', 130, dict(path=[(-3.0, 0.1, 0.0), (-0.3, 0.55, 0.0)])), ('walk', 50, dict(path=[(0.0, 0.7, 0.0)])),
           ('crouch_lash', NF_g - 420 + 1, dict(target=(3.5, ly(3.5), lz(3.5))))]
    for act, n, kw in SEQ:
        apply(cat, act, (f, f + n - 1), ground=G, **kw); set_expression(cat, 'determined', frame=f)
        BEATS.append(dict(actor=cat.name, action=act, f0=f, f1=f + n - 1, subject=True, camera='cam_cat')); f += n
    NF = max(NF_g, f - 1); sc.frame_start, sc.frame_end = 1, NF
    # follow cameras, high three-quarter from the front (camera at -y), smoothed so they glide instead of jitter
    # cam_goat frames mum AND the kid once they are close (nursery), pulling back a little so neither is cut at the edge
    for name, rig, dist, h, lens in (('cam_goat', mum, 3.4, 1.5, 30), ('cam_cat', cat, 3.8, 1.6, 30)):
        cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); cd.lens = lens; cd.clip_end = 1000
        sm = None; sw = 0.0
        for fr in range(1, NF + 1, 2):
            sc.frame_set(fr); p = rig.matrix_world.translation.copy(); w = 0.0
            if rig is mum:
                kp = kid.matrix_world.translation.copy(); dd = (kp - p).length; w = max(0.0, min(1.0, (4.2 - dd) / 1.6))
                sw += (w - sw) * 0.1; p = p.lerp((p + kp) / 2, sw)
            sm = p if sm is None else sm.lerp(p, 0.12); dd_ = dist + 0.9 * sw
            key_cam(cam, fr, (sm.x + 0.30 * dd_, sm.y - dd_, sm.z + h + 0.2 * sw), (sm.x + 0.1 * dd_ * (1 - sw), sm.y + 0.2, sm.z + 0.35))
    sc.camera = bpy.data.objects['cam_goat']; sc.render.resolution_x, sc.render.resolution_y = 720, 640; sc.eevee.taa_render_samples = 8
    sc['beats'] = json.dumps(BEATS)
    key_outlines(range(1, NF + 1, 6), px=3.6)
    # the leopard is filmed by cam_cat: key its ink for that camera (keyed for cam_goat it came out far too heavy at the lip)
    sc.camera = bpy.data.objects['cam_cat']; key_outlines(range(1, NF + 1, 6), px=3.6, only=set(cat.children_recursive)); sc.camera = bpy.data.objects['cam_goat']
    save('motion.blend')

# ------------------------------------------------------------------------------------------------ the set, dressed, with the cast for scale
if 'env' in PARTS:
    sc = fresh(); import common, motion, set as S
    from motion import apply, set_rest
    from rigbase import set_expression
    from lib3 import key_outlines
    W = S.build(); G = W['ground']; ly, lz = W['ledge_y'], W['ledge_z']; ny, nz = W['nursery_y'], W['nursery_z']
    mum = chars.ibex('mum'); set_rest(mum, (4.2, ly(4.2), lz(4.2)), 0.0); apply(mum, 'idle_breathe', (1, 90), ground=G, stance=(0.0, 0.13))
    kid = chars.ibex('kid', kid=True); set_rest(kid, (10.6, ny(10.6), nz(10.6)), math.pi + 0.3); apply(kid, 'idle_breathe', (1, 90), ground=G)
    cat = chars.snow_leopard('leopard'); set_rest(cat, (-0.2, 0.5, W['meadow_z'](-0.2, 0.5)), 0.1); apply(cat, 'crouch_lash', (1, 90), ground=G, target=(4.2, ly(4.2), lz(4.2)))
    set_expression(mum, 'determined', frame=1); set_expression(kid, 'calm', frame=1); set_expression(cat, 'determined', frame=1)
    sc.frame_start, sc.frame_end = 90, 91; sc.frame_set(90)
    cam = camera('cam', (4.8, -16.5, 2.2), (4.8, 2.5, 2.6), lens=21)                # frame 90: the whole set, portrait (sky + peaks on top, gorge below)
    key_cam(cam, 90, (4.8, -16.5, 2.2), (4.8, 2.5, 2.6))
    key_cam(cam, 91, (3.2, -5.2, -2.2), (6.0, 2.6, 5.5))                            # frame 91: low, looking UP the broken face: route, jumps, nursery, ridge
    const_keys(cam)
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    key_outlines([90, 91], px=3.6)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
