# Mountain goats, Gate 4 storyboard: one rendered frame per beat on the approved Gate 3 set (commit 0d1f43c1).
#   blender -b --factory-startup --python build_story.py -- OUT_DIR      -> OUT_DIR/storyboard.blend + OUT_DIR/shots.json
# Beat b (1..25) is posed over frames 100b+1..100b+60 and rendered at 100b+60 (camera keyed constant per beat).
# The film camera is ONE continuous glide through the per-beat camera keys ('glide' in shots.json).
# shots.json also carries 2D anchors (1080x1920 px) for every arrow/label target named in beats.md.
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC)
import chars                                                  # puts library, rigs and motion on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); PI = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
import set as S
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
sky.build('world')
W = S.build(); G = W['ground']; face = W['face']; R = W['route']; wy = W['walk_y']; MZ = W['meadow_z']
print('SET built %.1f s' % (time.time() - T0), flush=True)
mum = chars.ibex('mum'); kid = chars.ibex('kid', kid=True); cat = chars.snow_leopard('leopard')
CAST = dict(mum=mum, kid=kid, leopard=cat)
for r in CAST.values(): set_rest(r, (0, -40, -80), 0)
ST = (0.0, 0.13)                                               # mum's narrow hoof stance on the thin lips (as Gate 3)

def P(i, x, dy=0.0):
    sg = R[i]; return (x, wy(sg, x) + dy, S._interp(sg['path'], x))
def M(x, y): return (x, y, MZ(x, y))
NUR = len(R) - 1                                               # the nursery is the last segment
def lip_edge(i, x):                                            # outer edge of a route lip at x
    sg = R[i]; z = S._interp(sg['path'], x); return (x, face(x, z) + 0.06 - sg['w'], z)

# a cast entry: (start (x,y,z), heading, action, kwargs, expression)
BEATS = [
 dict(t=0.00, cast=dict(mum=(M(-1.4, -0.5), PI * 0.85, 'idle_breathe', dict(target=M(-3.0, 0.3)), 'scared'),
                        leopard=(M(-4.4, 0.9), -0.3, 'gallop', dict(path=[M(-3.0, 0.3)]), 'determined')),
      cam=((-2.3, -4.8, 0.55), (-2.4, 0.8, 0.55), 24), fit=['mum', 'leopard']),
 dict(t=1.70, cast=dict(mum=(M(-1.6, 0.9), 0.6, 'gallop', dict(path=[M(-0.6, 1.9)]), 'scared'),
                        leopard=(M(-5.9, -0.3), 0.4, 'gallop', dict(path=[M(-3.4, 1.0)]), 'determined')),
      cam=((-1.9, -4.9, 1.4), (-2.0, 1.6, 0.3), 20), fit=['mum', 'leopard']),
 dict(t=4.66, cast=dict(mum=(P(0, 0.6), 0.0, 'trot', dict(path=[P(0, 1.0)], head=0.0, follow_slope=True, stance=ST), 'determined')),
      cam=((0.95, 0.75, 0.62), (0.8, 2.75, 0.3), 35), fit=['mum'], anchors=dict(lip_edge=lip_edge(0, 0.95))),
 dict(t=7.24, cast=dict(mum=(P(1, 2.7), 0.0, 'idle_breathe', dict(stance=ST), 'determined')),
      cam=((3.5, -27.0, 4.0), (3.5, 3.0, -9.0), 20), fit=['mum'], anchors=dict(cliff_top=(3.5, face(3.5, 11.0), 11.0), cliff_bottom=(3.5, face(3.5, S.FLOOR), S.FLOOR), mum_head='mum_head')),
 dict(t=10.14, cast=dict(leopard=(M(-0.25, 0.75), 0.25, 'crouch_lash', dict(target=P(2, 4.2)), 'determined'),
                         mum=(P(2, 4.2), PI, 'idle_breathe', dict(stance=ST, target=M(-0.25, 0.75)), 'calm'),
                         kid=(P(NUR, 11.4, 0.05), PI, 'idle_breathe', {}, 'scared')),
      cam=((-1.7, -0.9, 0.95), (4.6, 2.6, 2.0), 24), fit=['leopard', 'mum', 'kid']),
 dict(t=12.18, cast=dict(mum=(P(1, 2.95), 0.0, 'hop', dict(path=[P(2, 4.1)], height=0.42, head=0.0, stance=ST), 'determined')), hop=0.8,
      cam=((4.05, 0.95, 1.55), (4.05, 2.75, 1.45), 32), fit=['mum']),
 dict(t=16.36, cast=dict(mum=(P(1, 2.7), 0.0, 'idle_breathe', dict(stance=ST), 'calm')), macro='hoof_front',
      anchors=dict(hoof_split='hoof_split', hard_rim='hoof_rim')),
 dict(t=20.16, cast=dict(mum=(P(1, 2.7), 0.0, 'idle_breathe', dict(stance=ST, feet_add={'FR': (-0.04, 0.0, 0.11)}), 'calm')), macro='hoof_low',
      anchors=dict(pad='hoof_pad')),
 dict(t=23.72, cast=dict(mum=(P(1, 2.7), 0.0, 'idle_breathe', dict(stance=ST), 'calm')), macro='hoof_front_in',
      anchors=dict(hoof_split='hoof_split', hard_rim='hoof_rim')),
 dict(t=25.40, cast=dict(mum=(P(3, 6.3), PI, 'walk', dict(path=[P(3, 5.95)], head=PI, follow_slope=True, stance=(0.13, 0.0)), 'determined')), chips=True,
      cam=((6.1, 0.55, 2.35), (6.1, 2.75, 2.15), 32), fit=['mum']),
 dict(t=28.16, cast=dict(mum=(P(3, 6.3), PI, 'walk', dict(path=[P(3, 5.95)], head=PI, follow_slope=True, stance=(0.13, 0.0)), 'determined')), chips=True, macro='dewclaw',
      anchors=dict(dewclaws='dewclaws')),
 dict(t=33.78, cast=dict(mum=(P(3, 6.3), PI, 'walk', dict(path=[P(3, 5.95)], head=PI, follow_slope=True, stance=(0.13, 0.0)), 'determined')), chips=True, macro='dewclaw',
      anchors=dict(dewclaws='dewclaws')),
 dict(t=35.22, cast=dict(mum=(P(4, 7.85), 0.0, 'idle_breathe', dict(stance=ST), 'scared')), pebble=True,
      cam=((7.45, 2.05, 5.3), (7.95, 2.65, 1.2), 26), fit=['mum']),
 dict(t=37.98, cast=dict(mum=(P(4, 7.85), 0.0, 'idle_breathe', dict(stance=ST), 'calm')), macro='eye', anchors=dict(eye='eye', mum_head='mum_head')),
 dict(t=42.48, cast=dict(mum=(P(4, 7.85), 0.0, 'bite_grass', dict(stance=ST), 'calm')), level_pupils=True, macro='head',
      anchors=dict(pupils='pupils', eye='eye')),
 dict(t=44.88, cast=dict(mum=(P(2, 4.25), 0.0, 'idle_breathe', dict(stance=ST, target=P(3, 6.4)), 'calm')),
      cam=((2.55, 1.2, 2.95), (6.8, 2.7, 2.1), 24), fit=['mum'],
      anchors=dict(foothold_1=P(3, 5.55), foothold_2=P(3, 6.2), foothold_3=P(4, 7.6), foothold_4=P(NUR, 9.6))),
 dict(t=47.92, cast=dict(mum=(P(4, 7.85), 0.0, 'idle_breathe', dict(stance=ST), 'calm')), macro='head', anchors=dict(eye='eye')),
 dict(t=49.76, cast=dict(mum=(P(NUR, 9.8), 0.0, 'walk', dict(path=[P(NUR, 10.3)], stance=ST), 'happy'),
                         kid=(P(NUR, 12.1, 0.05), PI, 'walk', dict(path=[P(NUR, 11.65, 0.05)]), 'happy')),
      cam=((11.0, 0.65, 4.55), (11.0, 2.75, 4.05), 28), fit=['mum', 'kid'], anchors=dict(nursery=P(NUR, 11.0))),
 dict(t=54.72, cast=dict(leopard=(M(-3.0, 0.4), PI * 0.9, 'stalk', dict(path=[M(-3.5, 0.3)]), 'determined'),
                         mum=(P(NUR, 10.3), PI, 'idle_breathe', dict(stance=ST), 'calm')),
      cam=((10.6, 1.4, 5.2), (-3.4, 0.4, -0.2), 30), fit=['leopard'],
      anchors=dict(meadow_n=M(-3.4, 3.0), meadow_s=M(-3.4, -2.6), meadow_w=M(-6.6, 0.4), meadow_e=M(-0.6, -0.6), leopard='leopard_head')),
 dict(t=58.86, cast=dict(mum=(P(2, 4.45), 0.0, 'hop', dict(path=[P(3, 5.55)], height=0.42, head=0.0, stance=ST), 'determined'),
                         leopard=(M(-0.25, 0.75), 0.25, 'crouch_lash', dict(target=P(2, 4.4)), 'determined'),
                         kid=(P(NUR, 11.6, 0.05), PI, 'idle_breathe', {}, 'scared')), hop=0.5,
      cam=((5.2, -13.5, 1.6), (5.2, 2.5, 1.9), 24), fit=['mum', 'leopard', 'kid'], anchors=dict(cliff_face=(5.2, face(5.2, 1.2), 1.2))),
 dict(t=64.26, cast=dict(mum=(P(3, 5.75), 0.0, 'idle_breathe', dict(stance=ST), 'determined'),
                         leopard=(M(-0.25, 0.75), 0.25, 'crouch_lash', dict(target=P(3, 5.75)), 'determined'),
                         kid=(P(NUR, 11.6, 0.05), PI, 'idle_breathe', {}, 'calm')),
      cam=((5.6, -13.8, 1.75), (5.4, 2.5, 1.95), 24), fit=['mum', 'leopard', 'kid'], anchors=dict(cliff_face=(5.2, face(5.2, 1.2), 1.2))),
 dict(t=66.10, cast=dict(kid=(P(NUR, 11.65, 0.05), PI + 0.35, 'idle_breathe', {}, 'scared')),
      cam=((11.25, 1.55, 4.0), (11.6, 2.75, 3.98), 34), fit=['kid']),
 dict(t=68.20, cast=dict(mum=(P(NUR, 10.3), 0.0, 'idle_breathe', dict(stance=ST), 'calm'), kid=(P(NUR, 11.65, 0.05), PI, 'idle_breathe', {}, 'happy'),
                         leopard=(M(-0.25, 0.75), 0.4, 'crouch_lash', dict(target=P(NUR, 10.8)), 'determined')),
      cam=((5.6, -9.5, 9.8), (5.2, 2.2, 1.6), 24), fit=['mum', 'kid', 'leopard'], anchors=dict(nursery=P(NUR, 11.0))),
 dict(t=72.96, cast=dict(mum=(P(NUR, 10.3), 0.0, 'idle_breathe', dict(stance=ST), 'calm'), kid=(P(NUR, 11.65, 0.05), PI, 'idle_breathe', {}, 'happy'),
                         leopard=(M(-0.25, 0.75), 0.4, 'crouch_lash', dict(target=P(NUR, 10.8)), 'determined')),
      cam=((5.7, -9.7, 9.9), (5.25, 2.2, 1.65), 24), fit=['mum', 'kid', 'leopard'], anchors=dict(nursery=P(NUR, 11.0))),
 dict(t=74.72, cast=dict(kid=(P(4, 8.35, 0.05), PI, 'walk', dict(path=[P(4, 8.05, 0.05)], head=PI), 'determined'),
                         mum=(P(NUR, 9.9), PI, 'idle_breathe', dict(stance=(0.13, 0.0)), 'calm'),
                         leopard=(M(-0.6, 0.2), 0.3, 'idle_breathe', {}, 'determined')),
      cam=((1.6, -7.4, 2.4), (3.0, 2.0, 1.0), 22), fit=['kid', 'mum', 'leopard']),
]
VO_END = 76.8
for i, b in enumerate(BEATS): b['n'] = i + 1; b['end'] = BEATS[i + 1]['t'] if i + 1 < len(BEATS) else VO_END

# ---------------------------------------------------------------- props: a falling pebble (13), sliding chips (10-12)
pebble = common.prim('ico_sphere', 'pebble', (0, -40, -80), (0.035, 0.03, 0.028), common.toon('pebble', '#a58c78'), subdivisions=1)
common.outline(pebble, 0.004); pebble['kind'] = 'fx'
CHIPS = [common.prim('ico_sphere', 'chip', (0, -40, -80), (0.018, 0.015, 0.012), common.toon('pebble', '#a58c78'), subdivisions=1) for _ in range(5)]
for c in CHIPS: common.outline(c, 0.003); c['kind'] = 'fx'

def bone_w(rig, b, at='head'): return rig.matrix_world @ getattr(rig.pose.bones[b], at)
def nearest_cam(objs, cl): return min(objs, key=lambda o: (o.matrix_world.translation - Vector(cl)).length)

def macro_cam(kind):
    """close cameras computed from the posed rig (camera on the open side, -y)"""
    if kind.startswith('hoof'):
        h = bone_w(mum, 'fpR', 'head'); c = h + Vector((0.025, 0.0, -0.03))
        if kind == 'hoof_front': return (c + Vector((0.26, -0.26, 0.06)), c, 45)
        if kind == 'hoof_front_in': return (c + Vector((0.2, -0.2, 0.05)), c, 45)
        if kind == 'hoof_low': return (c + Vector((0.34, -0.42, -0.04)), c + Vector((0, 0, 0.06)), 42)
    if kind == 'dewclaw':
        d = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw')]
        d = nearest_cam(d, (mum.location.x, mum.location.y - 2, mum.location.z)); c = d.matrix_world @ Vector(d.data.vertices[0].co)
        return (c + Vector((0.32, -0.28, 0.08)), c, 45)
    if kind == 'eye':
        e = min((o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_eye')), key=lambda v: v.y)
        return (e + Vector((0.12, -0.36, 0.04)), e, 45)
    if kind == 'head':
        hp = bone_w(mum, 'head', 'tail') * 0.5 + bone_w(mum, 'head', 'head') * 0.5
        return (hp + Vector((0.12, -0.95, 0.1)), hp, 40)

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.lens = 30; cam.data.clip_end = 1000; sc.camera = cam
def key_cam(f, loc, tgt, lens):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)

PUPILS = [o for o in mum.children_recursive if o.name.startswith('mum_pupil')]
for o in PUPILS: o.keyframe_insert('location', frame=1); o.keyframe_insert('rotation_euler', frame=1)
BASIS = {o.name: o.matrix_basis.copy() for o in PUPILS}
RF = []; BEATS_CHK = []
for i, b in enumerate(BEATS):
    f0, F = 100 * (i + 1) + 1, 100 * (i + 1) + 60; RF.append(F)
    for nm, rig in CAST.items():
        on = nm in b['cast']
        for o in [rig] + list(rig.children_recursive): common.vis(o, f0, on)
        if not on: continue
        p0, hd, act, kw, ex = b['cast'][nm]; kw = dict(kw)
        set_rest(rig, p0, hd)
        if act == 'hop':                                            # render frame F lands at fraction `hop` of the jump
            k = b.get('hop', 0.5); n = 57; a0 = F - int(k * (n - 1)); fr = (a0, a0 + n - 1)
        else: fr = (f0, F)
        apply(rig, act, fr, ground=G, **kw); set_expression(rig, ex, frame=f0)
        BEATS_CHK.append(dict(actor=rig.name, action=act, f0=f0 + 30, f1=F, subject=nm in b.get('fit', []), camera=None))
    for o in [pebble] + CHIPS: common.vis(o, f0, False)
    sc.frame_set(F)
    if b.get('pebble'):
        h = bone_w(mum, 'fpR', 'head'); pebble.location = (h.x + 0.12, h.y - 0.22, h.z - 1.1); pebble.keyframe_insert('location', frame=f0); common.vis(pebble, f0, True)
    if b.get('chips'):
        h = bone_w(mum, 'hpR', 'head')
        for k_, c in enumerate(CHIPS):
            c.location = (h.x + 0.1 + 0.12 * k_, h.y - 0.08 - 0.02 * k_, S._interp(R[3]['path'], h.x + 0.1 + 0.12 * k_) - 0.05 * k_ + 0.03)
            c.keyframe_insert('location', frame=f0); common.vis(c, f0, True)
    if 'macro' in b: cl, ct, lens = macro_cam(b['macro'])
    else: cl, ct, lens = b['cam']
    b['cam_used'] = (list(cl), list(ct), lens); key_cam(f0, cl, ct, lens)
    for o in PUPILS:                                                # back to the rig pose, then (beat 15) counter-rotate to stay level
        o.matrix_basis = BASIS[o.name]; o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0)
    if b.get('level_pupils'):
        sc.frame_set(F); hb = mum.pose.bones['head']; bone = mum.data.bones['head']; Mw = mum.matrix_world.to_3x3()
        v = (mum.matrix_world @ hb.tail) - (mum.matrix_world @ hb.head); v0 = Mw @ (bone.tail_local - bone.head_local)
        L = (Mw @ Vector((0, 1, 0))).normalized(); pv = (v - L * v.dot(L)).normalized(); p0 = (v0 - L * v0.dot(L)).normalized()
        ang = math.atan2(p0.cross(pv).dot(L), p0.dot(pv)); b['head_pitch_deg'] = round(math.degrees(ang), 1)
        for o in PUPILS:
            c = o.matrix_world.translation.copy(); Rm = Matrix.Rotation(-ang, 4, L)
            o.matrix_world = Matrix.Translation(c) @ Rm @ Matrix.Translation(-c) @ o.matrix_world
            o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0)
    print('BEAT', i + 1, '%.1f s' % (time.time() - T0), flush=True)
for ob in [cam, cam.data, pebble] + CHIPS + PUPILS:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.frame_start, sc.frame_end = 101, RF[-1]
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16

# ---------------------------------------------------------------- auto-fit: dolly back until every named head sits in the safe frame
def head(nm): r = CAST[nm]; return r.matrix_world @ r.pose.bones['head'].tail
def fits(ps):
    for p in ps:
        c = w2c(sc, cam, p)
        if not (0.07 < c.x < 0.93 and 0.27 < c.y < 0.93 and c.z > 0): return False
    return True
for i, b in enumerate(BEATS):
    if not b.get('fit'): continue
    sc.frame_set(RF[i]); ps = [head(nm) for nm in b['fit']]
    if fits(ps): continue
    cl, ct, lens = [Vector(b['cam_used'][0]), Vector(b['cam_used'][1]), b['cam_used'][2]]; cen = sum(ps, Vector()) / len(ps)
    for k in range(1, 30):
        t = ct.lerp(cen, min(1.0, k * 0.1)); d = (cl - ct) * (1 + 0.07 * k); loc = t + d
        cam.location = loc; cam.rotation_euler = (t - loc).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
        if fits(ps): break
    b['cam_used'] = (list(loc), list(t), lens); key_cam(100 * (i + 1) + 1, loc, t, lens)
    print('FIT beat', i + 1, 'dolly x%.2f' % (1 + 0.07 * k), 'ok' if fits(ps) else 'STILL OUT', flush=True)
for fc in list(cam.animation_data.action.fcurves) + list(cam.data.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
key_outlines(RF, px=3.6)

# ---------------------------------------------------------------- shots.json: beat frames, cameras, glide, 2D anchors, framing warnings
WPX, HPX = 1080, 1920
def px(p):
    c = w2c(sc, cam, Vector(p)); return [round(c.x * WPX), round((1 - c.y) * HPX)], c
def anchor(spec):
    if isinstance(spec, (tuple, list)): return [px(spec)[0]]
    if spec == 'mum_head': hb = mum.pose.bones['head']; return [px(mum.matrix_world @ ((hb.head + hb.tail) / 2))[0]]
    if spec == 'leopard_head': return [px(head('leopard'))[0]]
    if spec.startswith('hoof'):
        h = bone_w(mum, 'fpR', 'head'); c = h + Vector((0.025, 0.0, -0.03))
        off = {'hoof_split': (0.045, 0.0, -0.02), 'hoof_rim': (0.02, -0.02, -0.03), 'hoof_pad': (-0.005, 0.0, -0.045)}[spec]
        return [px(c + Vector(off))[0]]
    if spec == 'dewclaws':
        return [px(o.matrix_world @ Vector(o.data.vertices[k].co))[0] for o in mum.children_recursive if o.name.startswith('mum_dewclaw') for k in (0,)][:2]
    if spec == 'eye': return [px(min((o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_eye')), key=lambda v: v.y))[0]]
    if spec == 'pupils': return [px(o.matrix_world.translation)[0] for o in PUPILS]
    return []
shots = []
for i, b in enumerate(BEATS):
    sc.frame_set(RF[i]); rec = dict(n=b['n'], t=b['t'], end=b['end'], frame=RF[i], camera=dict(loc=[round(v, 3) for v in b['cam_used'][0]],
               target=[round(v, 3) for v in b['cam_used'][1]], lens=b['cam_used'][2]), anchors={}, warn=[])
    for nm, spec in b.get('anchors', {}).items(): rec['anchors'][nm] = anchor(spec)
    if 'head_pitch_deg' in b: rec['head_pitch_deg'] = b['head_pitch_deg']
    for nm in b['cast']:
        if nm not in b.get('fit', []): continue
        xy, c = px(head(nm))
        if not (0.02 < c.x < 0.98 and 0.02 < c.y < 0.98 and c.z > 0): rec['warn'].append('%s head out of frame' % nm)
        elif c.y < 0.25: rec['warn'].append('%s head in the caption band' % nm)
    shots.append(rec)
glide = [dict(t=s_['t'], frame=s_['frame'], loc=s_['camera']['loc'], target=s_['camera']['target'], lens=s_['camera']['lens']) for s_ in shots]
json.dump(dict(fps=60, vo_end=VO_END, beats=shots, glide=glide, note='one continuous camera glide: interpolate loc/target/lens through glide keys at t (ease in-out)'),
          open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)
for s_ in shots:
    if s_['warn']: print('WARN beat', s_['n'], s_['warn'])
sc['render_frames'] = json.dumps(RF); sc['beats'] = json.dumps(BEATS_CHK)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'storyboard.blend'))
print('STORY BUILD DONE %d beats %.1f s' % (len(BEATS), time.time() - T0))
