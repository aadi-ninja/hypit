# Mountain goats vs snow leopard: the full film (76.8 s, VO take 2), built on the approved Gate 3 set + cast.
#   blender -b --factory-startup --python build_film.py -- OUT_DIR     -> OUT_DIR/film.blend, film_meta.json
# Timeline: 60 fps (motion library clock); the 30 fps film is every other frame: f30 = (f60 + 1) / 2, f60 = round(t*60)+1.
# One continuous performance per character (beats.md, beat by beat) and ONE continuous camera glide through the storyboard
# camera keys (eased Bezier, no cuts), ending on the beat-1 framing so the Short loops.
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); PI = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines
from mathutils import Vector, Matrix
import set as S
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
sky.build('world')
W = S.build(); G = W['ground']; face = W['face']; R = W['route']; wy = W['walk_y']; MZ = W['meadow_z']; NUR = len(R) - 1
print('SET built %.1f s' % (time.time() - T0), flush=True)
mum = chars.ibex('mum'); kid = chars.ibex('kid', kid=True); cat = chars.snow_leopard('leopard')
VO_END = 76.8; NF = round(VO_END * 60) + 1
def F(t): return int(round(t * 60)) + 1
def cliff_top_z():
    m = bpy.data.objects['mountainside']; return max((m.matrix_world @ v.co).z for v in m.data.vertices if abs((m.matrix_world @ v.co).x - 3.5) < 1.0)
def P(i, x, dy=0.0): sg = R[i]; return (x, wy(sg, x) + dy, S._interp(sg['path'], x))
def M(x, y): return (x, y, MZ(x, y))
ST = (0.0, 0.13)                                               # mum's narrow hoof stance on the thin lips
BEAT_T = [0.0, 1.70, 4.66, 7.24, 10.14, 12.18, 16.36, 20.16, 23.72, 25.40, 28.16, 33.78, 35.22, 37.98, 42.48, 44.88, 47.92, 49.76, 54.72,
          58.86, 64.26, 66.10, 68.20, 72.96, 74.72]
EVENTS = []                                                    # sfx: (t, type, detail)

def run(rig, plan, name):
    """plan: [(t0, t1, action, kwargs, expression)] -> one continuous performance"""
    for t0, t1, act, kw, ex in plan:
        kw = dict(kw); apply(rig, act, (F(t0), F(t1) - 1 if t1 < VO_END else NF), ground=G, **kw)
        if ex: set_expression(rig, ex, frame=F(t0))
        if act == 'hop':
            EVENTS.append((t0 + 0.27 * (t1 - t0), 'jump', name)); EVENTS.append((t0 + 0.73 * (t1 - t0), 'hoof_land', name))
        if act == 'gallop': EVENTS.append((t0, 'gallop', name))
        if act == 'trot': EVENTS.append((t0, 'run', name))
        if act == 'gallop' and name == 'leopard' and t0 < 0.1: EVENTS.append((0.05, 'leopard_burst', ''))
        if act == 'stalk': EVENTS.append((t0 + 0.5, 'growl', name))
        if act == 'crouch_lash': EVENTS.append((t0 + 0.3, 'snarl', '')); EVENTS.extend((t0 + 0.6 + k * 0.71, 'lash', '') for k in range(int((t1 - t0 - 0.6) / 0.71)))
        print('  %s %-12s %6.2f-%6.2f  %.1f s' % (name, act, t0, t1, time.time() - T0), flush=True)

# ---------------------------------------------------------------- MUM
set_rest(mum, M(-1.4, -0.5), PI * 0.85)
_st = json.loads(mum['_state']); _st['stance_cur'] = list(ST); mum['_state'] = json.dumps(_st)     # narrow stance from frame 1 (easing it in slid her hooves)
APP_Y = min(face(x_, 0.3) for x_ in (-1.2, -0.8, -0.4, 0.0, 0.4)) - 0.3
MUM = [(0.00, 1.70, 'idle_breathe', dict(target=M(-3.2, 0.5), stance=ST), 'scared'),
       (1.70, 4.40, 'trot', dict(path=[M(-0.9, 1.0), (-0.6, APP_Y, 0.0), P(0, 0.45)], stance=ST), 'scared'),
       (4.40, 6.60, 'trot', dict(path=[P(0, 1.1)], head=0.0, follow_slope=True, stance=ST), 'determined'),
       (6.60, 7.27, 'hop', dict(path=[P(1, 2.45)], height=0.36, head=0.0, stance=ST), 'determined'),
       (7.27, 8.20, 'trot', dict(path=[P(1, 2.95)], head=0.0, follow_slope=True, stance=ST), 'determined'),
       (8.20, 8.93, 'hop', dict(path=[P(2, 4.1)], height=0.42, head=0.0, stance=ST), 'determined'),
       (8.93, 11.55, 'idle_breathe', dict(head=0.0, stance=ST), 'calm'),
       (11.55, 12.30, 'hop', dict(path=[P(3, 5.55)], height=0.42, head=0.0, stance=ST), 'determined'),
       (12.30, 20.16, 'idle_breathe', dict(head=0.0, stance=ST), 'calm'),
       (20.16, 23.72, 'idle_breathe', dict(head=0.0, stance=ST, feet_add={'FR': (-0.07, 0.0, 0.15)}), 'calm'),     # hoof lifted: the pad shows
       (23.72, 25.40, 'idle_breathe', dict(head=0.0, stance=ST), 'calm'),
       (25.40, 28.00, 'climb_down_bank', dict(path=[P(3, 6.0)], head=0.0, stance=ST), 'determined'),         # braced on the steep slab
       (28.00, 34.45, 'idle_breathe', dict(head=0.0, stance=ST), 'determined'),
       (34.45, 34.55, 'trot', dict(path=[P(3, 6.25)], head=0.0, follow_slope=True, stance=ST), 'determined'),
       (34.55, 35.20, 'hop', dict(path=[P(4, 7.6)], height=0.45, head=0.0, stance=ST), 'determined'),
       (35.20, 36.00, 'trot', dict(path=[P(4, 7.85)], head=0.0, follow_slope=True, stance=ST), 'scared'),
       (36.00, 42.48, 'idle_breathe', dict(head=0.0, stance=ST), 'calm'),
       (42.48, 44.88, 'bite_grass', dict(head=0.0, stance=ST), 'calm'),                                              # head down: pupils stay level
       (44.88, 48.90, 'idle_breathe', dict(head=0.0, stance=ST), 'calm'),
       (48.90, 49.50, 'trot', dict(path=[P(4, 8.15)], head=0.0, follow_slope=True, stance=ST), 'determined'),
       (49.50, 50.40, 'hop', dict(path=[P(NUR, 9.7)], height=0.48, head=0.0, stance=ST), 'determined'),
       (50.40, 51.80, 'walk', dict(path=[P(NUR, 10.3)], stance=ST), 'happy'),
       (51.80, 66.10, 'idle_breathe', dict(stance=ST), 'happy'),
       (66.10, 76.80, 'idle_breathe', dict(stance=ST), 'calm')]
run(mum, MUM, 'mum')
# ---------------------------------------------------------------- KID
set_rest(kid, P(NUR, 12.25, 0.05), PI)
KID = [(0.00, 49.90, 'idle_breathe', {}, 'calm'),
       (49.90, 51.10, 'walk', dict(path=[P(NUR, 11.65, 0.05)]), 'happy'),
       (51.10, 66.10, 'idle_breathe', {}, 'happy'),
       (66.10, 74.72, 'idle_breathe', {}, 'scared'),
       (74.72, 76.80, 'idle_breathe', dict(target=P(4, 8.0)), 'determined')]      # peers down at the first thin lip      # turns and toddles to the shelf edge
run(kid, KID, 'kid')
# ---------------------------------------------------------------- LEOPARD
set_rest(cat, M(-5.2, 0.15), 0.05)
LEO = [(0.00, 1.70, 'gallop', dict(path=[M(-3.2, 0.3)]), 'determined'),
       (1.70, 4.90, 'gallop', dict(path=[M(-1.2, 0.5), M(-0.35, 0.7)]), 'determined'),
       (4.90, 5.60, 'walk', dict(path=[M(-0.25, 0.75)]), 'determined'),
       (5.60, 40.00, 'crouch_lash', dict(target=P(2, 4.2)), 'determined'),
       (40.00, 50.00, 'walk', dict(path=[M(-1.6, 0.2), M(-3.0, 0.4)]), 'calm'),
       (50.00, 57.60, 'stalk', dict(path=[M(-3.7, 0.3)]), 'determined'),
       (57.60, 59.40, 'trot', dict(path=[M(-1.4, 0.5), M(-0.35, 0.7)]), 'determined'),
       (59.40, 60.00, 'walk', dict(path=[M(-0.25, 0.75)]), 'determined'),
       (60.00, 74.00, 'crouch_lash', dict(target=P(NUR, 10.8)), 'determined'),
       (74.00, 76.80, 'walk', dict(path=[M(-0.6, 0.2)]), 'calm')]
run(cat, LEO, 'leopard')

# ---------------------------------------------------------------- props: falling pebble (beat 13), sliding chips (beat 10)
pebble = common.prim('ico_sphere', 'pebble', (0, -40, -80), (0.035, 0.03, 0.028), common.toon('pebble', '#a58c78'), subdivisions=1); common.outline(pebble, 0.004); pebble['kind'] = 'fx'
common.vis(pebble, 1, False); common.vis(pebble, F(35.3), True); common.vis(pebble, F(38.2), False)
sc.frame_set(F(35.3)); h0 = mum.matrix_world @ mum.pose.bones['fpR'].head; p0 = Vector((h0.x + 0.1, h0.y - 0.16, h0.z - 0.02))
for f in range(F(35.3), F(38.2) + 1, 2):
    tt = (f - F(35.3)) / 60.0; pebble.location = p0 + Vector((0.05 * tt, -0.35 * tt, -4.9 * tt * tt)); pebble.rotation_euler = (tt * 9, tt * 5, 0)
    pebble.keyframe_insert('location', frame=f); pebble.keyframe_insert('rotation_euler', frame=f)
EVENTS.append((35.3, 'pebble', '')); EVENTS.extend([(50.6, 'bleat', 'kid reunion'), (66.4, 'bleat', 'kid close')])
CHIPS = []
sc.frame_set(F(25.6)); hh = mum.matrix_world @ mum.pose.bones['hpR'].head
for k in range(5):
    c = common.prim('ico_sphere', 'chip', (0, -40, -80), (0.018, 0.015, 0.012), common.toon('pebble', '#a58c78'), subdivisions=1); common.outline(c, 0.003); c['kind'] = 'fx'
    common.vis(c, 1, False); common.vis(c, F(25.5), True); common.vis(c, F(29.0), False); CHIPS.append(c)
    x0 = hh.x - 0.05 - 0.08 * k
    for f in range(F(25.5), F(29.0) + 1, 2):
        tt = (f - F(25.5)) / 60.0; sl = min(tt * 0.35, 0.6)
        x = x0 - sl * 0.9; c.location = (x, hh.y - 0.05 - 0.02 * k, S._interp(R[3]['path'], max(x, 5.3)) + 0.012 - (0 if x > 5.3 else 2.5 * (5.3 - x)))
        c.keyframe_insert('location', frame=f)
EVENTS.append((25.6, 'pebble', 'chips slide'))
# pupils stay level while her head is down (beat 15): counter-rotate both pupils about her lateral axis, keyed per frame
PUPILS = [o for o in mum.children_recursive if o.name.startswith('mum_pupil')]
BASIS = {o.name: o.matrix_basis.copy() for o in PUPILS}
for o in PUPILS: o.keyframe_insert('location', frame=1); o.keyframe_insert('rotation_euler', frame=1)
for f in range(F(42.3), F(45.2) + 1):
    sc.frame_set(f); hb = mum.pose.bones['head']; bone = mum.data.bones['head']; Mw = mum.matrix_world.to_3x3()
    v = (mum.matrix_world @ hb.tail) - (mum.matrix_world @ hb.head); v0 = Mw @ (bone.tail_local - bone.head_local)
    L = (Mw @ Vector((0, 1, 0))).normalized(); pv = (v - L * v.dot(L)).normalized(); q0 = (v0 - L * v0.dot(L)).normalized()
    ang = math.atan2(q0.cross(pv).dot(L), q0.dot(pv))
    for o in PUPILS:
        o.matrix_basis = BASIS[o.name]; bpy.context.view_layer.update(); c = o.matrix_world.translation.copy()
        o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(-ang, 4, L) @ Matrix.Translation(-c) @ o.matrix_world
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
for o in PUPILS: o.matrix_basis = BASIS[o.name]; o.keyframe_insert('location', frame=F(45.2) + 1); o.keyframe_insert('rotation_euler', frame=F(45.2) + 1)
print('PROPS done %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- camera: storyboard keys, posed on the film, one eased glide
def bone_w(rig, b, at='head'): return rig.matrix_world @ getattr(rig.pose.bones[b], at)
def macro(kind):
    if kind.startswith('hoof'):
        c = bone_w(mum, 'fpR', 'head') + Vector((0.025, 0.0, -0.03))
        return {'hoof_front': (c + Vector((0.26, -0.26, 0.06)), c, 45), 'hoof_front_in': (c + Vector((0.2, -0.2, 0.05)), c, 45),
                'hoof_low': (c + Vector((0.45, -0.28, -0.16)), c + Vector((0, 0, 0.05)), 40)}[kind]
    if kind == 'dewclaw':
        d = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw')]
        d = min(d, key=lambda o: (o.matrix_world.translation - Vector((mum.location.x, mum.location.y - 2, mum.location.z))).length)
        c = d.matrix_world @ Vector(d.data.vertices[0].co); return (c + Vector((-0.32, -0.28, 0.08)), c, 45)
    if kind == 'eye':
        e = min((o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_eye')), key=lambda v: v.y); return (e + Vector((0.12, -0.36, 0.04)), e, 45)
    if kind == 'head':
        hp = (bone_w(mum, 'head', 'tail') + bone_w(mum, 'head', 'head')) * 0.5; return (hp + Vector((0.12, -0.95, 0.1)), hp, 40)
def near(rig, off, look=(0, 0, 0), lens=30):
    p = rig.matrix_world.translation; return (p + Vector(off), p + Vector(look), lens)
# beat -> camera spec, evaluated at the key time (relative ones follow the cast as posed in the film)
CAMS = {1: lambda: ((-2.3, -4.8, 0.55), (-2.4, 0.8, 0.55), 24),
        2: lambda: ((-1.3, -4.6, 1.5), (-0.7, 2.0, 0.35), 20),
        3: lambda: near(mum, (0.35, -2.7, 0.5), (0.1, 0.0, 0.25), 28),
        4: lambda: ((3.5, -27.0, 4.0), (3.5, 3.0, -9.0), 20),
        5: lambda: ((-1.7, -0.9, 0.95), (4.6, 2.6, 2.0), 22),
        6: lambda: near(mum, (0.15, -2.6, 0.3), (0.1, 0.0, 0.2), 28),
        7: lambda: macro('hoof_front'), 8: lambda: macro('hoof_low'), 9: lambda: macro('hoof_front_in'),
        10: lambda: near(mum, (0.2, -2.1, 0.35), (0.0, 0.0, 0.25), 30),
        11: (lambda: macro('dewclaw'), 30.0), 12: (lambda: near(mum, (0.2, -2.1, 0.35), (0.0, 0.0, 0.25), 30), 30.0),      # posed while she stands braced
        13: lambda: near(mum, (-1.4, -1.35, 0.95), (0.45, -0.3, -0.45), 26),        # behind/beside her at hoof level, past her hooves into the drop
        14: lambda: macro('eye'), 15: lambda: macro('head'),
        16: lambda: near(mum, (-1.3, -1.55, 0.95), (2.4, 0.3, 0.6), 24),
        17: lambda: macro('head'),
        18: lambda: ((11.0, 0.65, 4.55), (10.95, 2.75, 4.05), 28),
        19: lambda: ((10.6, 1.4, 5.2), (-3.4, 0.4, -0.2), 30),
        20: lambda: ((4.8, -15.5, 1.8), (4.9, 2.5, 2.0), 22), 21: lambda: ((5.3, -15.8, 1.9), (5.1, 2.5, 2.05), 22),
        22: lambda: near(kid, (-0.1, -1.35, 0.32), (-0.2, 0.0, 0.28), 32),
        23: lambda: ((5.8, -11.5, 11.5), (5.4, 2.2, 1.7), 24), 24: lambda: ((5.9, -11.7, 11.6), (5.45, 2.2, 1.75), 24),
        25: lambda: ((2.0, -7.6, 2.4), (3.2, 2.0, 1.1), 22)}
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.clip_end = 1000; sc.camera = cam
tgt = bpy.data.objects.new('cam_target', None); sc.collection.objects.link(tgt); tgt['kind'] = 'helper'
tt_ = cam.constraints.new('TRACK_TO'); tt_.target = tgt; tt_.track_axis = 'TRACK_NEGATIVE_Z'; tt_.up_axis = 'UP_Y'
KEYS = []
for b, t in enumerate(BEAT_T, start=1):
    end = BEAT_T[b] if b < len(BEAT_T) else VO_END
    for frac in ((0.18, 0.82) if end - t > 1.2 else (0.5,)):          # arrive early, hold (two keys), then glide on
        tk = t + frac * (end - t); spec = CAMS[b]
        if isinstance(spec, tuple): fn, te = spec; sc.frame_set(F(te))
        else: fn = spec; sc.frame_set(F(tk))
        l, g, lens = fn(); KEYS.append((tk, b, list(l), list(g), lens))
sc.frame_set(1); l, g, lens = CAMS[1](); KEYS.append((VO_END, 1, list(l), list(g), lens))      # loop: end on the beat-1 framing
for tk, b, l, g, lens in KEYS:
    f = F(tk); cam.location = l; tgt.location = g; cam.data.lens = lens
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f); cam.data.keyframe_insert('lens', frame=f)
for ob in (cam, tgt, cam.data):
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
EVENTS += [(KEYS[i][0], 'glide', 'to beat %d' % KEYS[i + 1][1]) for i in range(len(KEYS) - 1)
           if (Vector(KEYS[i + 1][2]) - Vector(KEYS[i][2])).length > 3.0]
sc.frame_start, sc.frame_end = 1, NF
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
key_outlines(range(1, NF + 1, 4), px=3.6)
# beats for check_all (framing/facing): the subject of each beat, in the film camera
SUBJ = {1: ['mum_rig', 'leopard_rig'], 2: ['mum_rig'], 3: ['mum_rig'], 5: ['leopard_rig'], 6: ['mum_rig'], 10: ['mum_rig'],
        16: ['mum_rig'], 18: ['mum_rig', 'kid_rig'], 19: ['leopard_rig'], 22: ['kid_rig'], 23: ['mum_rig']}
CH = []
for b, t in enumerate(BEAT_T, start=1):
    end = BEAT_T[b] if b < len(BEAT_T) else VO_END
    for a in SUBJ.get(b, []): CH.append(dict(actor=a, action='beat%d' % b, f0=F(t + 0.3 * (end - t)), f1=F(t + 0.8 * (end - t)), subject=True, camera='cam'))
for rig, plan in ((mum, MUM), (kid, KID), (cat, LEO)):
    for t0, t1, act, kw, ex in plan:
        CH.append(dict(actor=rig.name, action=act, f0=F(t0), f1=F(t1), subject=False, camera=None, target=list(kw['target']) if 'target' in kw and act == 'crouch_lash' else None))
sc['beats'] = json.dumps(CH)
EVENTS.sort()
ztop = max(t_ for t_ in [cliff_top_z() for _ in [0]])
AW = dict(lip_edge=(0.95, face(0.95, 0.1) + 0.06 - R[0]['w'], 0.1), cliff_top=(3.5, face(3.5, ztop), ztop), cliff_bottom=(3.5, face(3.5, S.FLOOR), S.FLOOR),
          foothold_1=P(4, 7.6), foothold_2=P(4, 8.1), foothold_3=P(NUR, 9.7), foothold_4=P(NUR, 10.4),
          meadow_n=M(-3.4, 3.0), meadow_s=M(-3.4, -2.6), meadow_w=M(-6.6, 0.4), meadow_e=M(-0.6, -0.6), cliff_face=(5.2, face(5.2, 1.2), 1.2), nursery=P(NUR, 11.0))
json.dump(dict(anchor_world={k: list(v) for k, v in AW.items()}, beat_t=BEAT_T, vo_end=VO_END, keys=KEYS, events=[dict(t=round(t, 3), f30=int(round(t * 30)) + 1, type=k, detail=d) for t, k, d in EVENTS]),
          open(os.path.join(OUT, 'film_meta.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %d frames %.1f s' % (NF, time.time() - T0))
