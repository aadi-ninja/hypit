# Porcupine vs leopard: the whole film on the one savanna set (sunset into night), one camera that glides, never cuts.
#   blender -b --factory-startup --python build_film.py -- OUT_DIR
# Writes OUT_DIR/film.blend (60 fps timeline, 1080x1920; the 30 fps cut renders every 2nd frame) and OUT_DIR/shots.json
# (camera holds + glides for motion blur, label times and pixel positions, storyboard frames) for render_vp.py / post_film.py.
# Timing comes from the locked VO (vo/words_locked.json, 89.95 s). Every move uses the motion library (planted feet).
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, SRC)
import chars                                     # puts library, rigs and motion on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time()
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import common, sky, motion
import set as S
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines

FPS = 60; DUR = 90.4
def F(t): return int(round(t * FPS)) + 1
NF = F(DUR)

# ------------------------------------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
lamp = bpy.data.lights.new('sun', 'SUN'); lamp.energy = 3.5; lamp.angle = math.radians(8)
lo = bpy.data.objects.new('sun', lamp); lo.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(lo)
sky.build('world')
W = S.build(); G = W['ground']; DX, DY = W['DIG']
P = Vector((DX - 0.3, DY, 0.0))                  # where she digs and stands her ground (her body centre)
def ring(r, a): return (P.x + r * math.cos(a), P.y + r * math.sin(a), 0.0)

# time of day: sunset until the sky tilt; the night comes in over one second while the camera looks at the sky (G4 r1: never in one frame)
T_DUSK, T_NIGHT = 43.4, 44.4

# ------------------------------------------------------------------------------------------------ cast
por = chars.porcupine('porcupine'); set_rest(por, (-0.6, 0.9, 0.0), -0.3)
L0 = Vector((2.9, 1.8, 0.0)); leo = chars.leopard('leopard'); set_rest(leo, tuple(L0), math.atan2(P.y - L0.y, P.x - L0.x))
S.set_time('dusk', frame=1, W=W); S.set_time('dusk', frame=F(T_DUSK), W=W); S.set_time('night', frame=F(T_NIGHT), W=W)   # after the cast: their materials get the night tint too
MOOD = {}
def mood(rig, m, t):
    f = F(t); prev = MOOD.get(rig.name)
    if prev and prev != m: set_expression(rig, prev, frame=max(1, f - 6))     # hold the old mood until just before the switch
    set_expression(rig, m, frame=f); MOOD[rig.name] = m
def quills(k, t):
    chars.set_quills(por, k, frame=F(t))

BEATS = []
def run(rig, seq):
    for act, t0, t1, kw in seq:
        f0, f1 = F(t0), F(t1) - 1
        apply(rig, act, (f0, f1), ground=G, **kw)
        BEATS.append(dict(actor=rig.name, action=act, f0=f0, f1=f1, subject=False, target=list(kw['target']) if kw.get('target') else None, camera='cam'))

clods = []                                        # dirt clods flung back while she digs
for i in range(12):
    c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.028 + 0.008 * (i % 3),) * 3, common.toon('clod', '#9c5a37'), subdivisions=1)
    common.outline(c_, 0.003); c_['kind'] = 'fx'; clods.append(c_)
A_END = 2.5                                       # the leopard circles from her right (angle 0) round to her face side (2.5 rad)
RC = 2.2                                          # circling radius (it then runs in to 1.8 m on "runs at her")
# every action is timed to the word that names it (G4 r1): turns 14.82, smack 17.56, limps 38.30, teeth 40.68, lifts 53.14,
# runs 65.06, raises 66.32, shakes 74.52, pounces 81.27, charges backwards 82.65-83.05, into its face 84.23-84.75, staggers 85.45
POR = [('idle_breathe', 0.0, 6.0, {}),
       ('walk', 6.0, 11.6, dict(path=[(DX - 0.38, DY, 0.0)])),               # slow short little legs: a waddle out into the open
       ('dig_forward', 11.6, 13.6, dict(path=[tuple(P)], particles=clods)),
       ('idle_breathe', 13.6, 14.6, {}),
       ('turn_in_place', 14.6, 15.7, dict(angle=math.pi)),                    # "turns her back": rump to the charging leopard
       ('idle_breathe', 15.7, 52.9, {}),
       ('sniff', 52.9, 56.3, {}),                                             # "lifts her nose and smells it"
       ('turn_in_place', 56.5, 64.2, dict(angle=A_END)),                      # keeps her back to it as it circles
       ('idle_breathe', 64.2, 74.2, {}),
       ('rattle', 74.2, 80.6, {}),                                            # shakes the rattle quills, stamps
       ('idle_breathe', 80.6, 82.55, {}),
       ('trot', 82.55, 83.45, dict(path=[ring(0.50, A_END)], backward=True)), # charges backwards, quills first, into its face
       ('idle_breathe', 83.45, DUR + 0.1, {})]
run(por, POR)
for c_ in clods: common.vis(c_, 1, False); common.vis(c_, F(11.6), True); common.vis(c_, F(13.6), False)
UP = {'FL': (0.08, 0.0, 0.14)}                   # the stung paw held up off the ground
LEO = [('crouch_lash', 0.0, 13.0, dict(target=tuple(P), crouch=0.05)),     # crouched in the grass, watching her
       ('gallop', 13.0, 14.3, dict(path=[ring(1.6, 0.05)])),
       ('trot', 14.3, 15.0, dict(path=[ring(1.4, 0.0)])),
       ('stalk', 15.0, 16.9, dict(path=[ring(1.18, 0.0)])),               # G4 r2: stops a paw's reach short (its head stayed out of her quills)
       ('idle_breathe', 16.9, 17.3, dict(target=tuple(P), feet_add={'FL': (0.08, 0.0, 0.24)})),   # paw raised
       ('swipe', 17.3, 17.65, dict(target=tuple(P), feet_add={'FL': (0.5, 0.0, 0.12)})),   # the smack: paw shot forward onto her rump, head pulled up and back (cats keep the face out of a swipe)
       ('trot', 17.65, 18.4, dict(path=[ring(1.6, 0.0)], backward=True, feet_add=UP)),           # recoils, a paw full of quills
       ('idle_breathe', 18.4, 37.9, dict(target=tuple(P), feet_add=UP)),
       ('walk', 37.9, 39.2, dict(path=[(2.9, -0.25, 0.0)], feet_add={'FL': (0.06, 0.0, 0.12)})),  # limps on three legs, toward the camera (G4 r2: the bite was hidden)
       ('lick', 39.2, 41.0, dict(feet_add={'FL': (0.28, 0.0, 0.22)}, pitch_add={'neck': 6})),       # bites the spikes out of the paw
       ('walk', 41.0, 42.8, dict(path=[(4.8, 1.2, 0.0)], blend=50, pitch_add={'tail3': 15, 'tail4': 30})),   # slow blend: the head comes up from the paw without a pop (check: 5.7 cm)
       ('idle_breathe', 42.8, 43.0, {}),
       ('walk', 43.0, 45.4, dict(path=[ring(RC + 0.6, 0.12)])),
       ('stalk', 45.4, 47.6, dict(path=[ring(RC, 0.0)])),                    # creeps back
       ('crouch_lash', 47.6, 56.5, dict(target=tuple(P), crouch=0.05)),
       ('stalk', 56.5, 64.2, dict(path=[ring(RC, A_END * k / 12) for k in range(1, 13)])),   # circles round to her face
       ('trot', 64.2, 65.8, dict(path=[ring(1.9, A_END)])),                  # runs at her
       ('crouch_lash', 65.8, 81.0, dict(target=tuple(P), crouch=0.05)),
       ('hop', 81.0, 81.8, dict(path=[ring(1.55, A_END)], height=0.15)),   # G4 r2: lands just short of her, no overlap      # pounces anyway
       ('idle_breathe', 81.8, 83.4, dict(target=tuple(P))),
       ('trot', 83.4, 84.3, dict(path=[ring(2.2, A_END)], backward=True)),   # a face full of quills: springs back
       ('shiver', 84.3, 85.3, {}),
       ('walk', 85.3, 87.0, dict(path=[(-0.5, 2.1, 0.0)], pitch_add={'neck': 10, 'head': 8, 'chest': 3}, feet_add={'FL': (0.0, 0.0, 0.05)})),   # staggers: slow (0.5 m/s), head hung low, favouring the hurt paw (G4 r3: was a brisk 1.3 m/s walk)
       ('trot', 87.0, 89.2, dict(path=[(1.4, 2.6, 0.0), (2.6, 2.3, 0.0), tuple(L0)])),   # then slinks back to its start mark, curling round to face her (the loop)
       ('crouch_lash', 89.2, DUR + 0.1, dict(target=tuple(P), crouch=0.05))]   # and crouches where it began: the loop
run(leo, LEO)
for rig, ms in ((por, [('calm', 0), ('happy', 11.6), ('scared', 14.6), ('determined', 16.0), ('calm', 22.0), ('scared', 53.0), ('determined', 56.5), ('happy', 86.0)]),
                (leo, [('determined', 0), ('scared', 17.65), ('determined', 42.8), ('scared', 83.4)])):
    for m, t in ms: mood(rig, m, t)
for k, t in ((0.0, 0.0), (0.0, 14.4), (0.45, 15.2), (0.6, 16.9), (0.35, 19.5), (0.35, 66.2), (1.0, 68.4), (1.0, 86.0), (0.35, 88.5)): quills(k, t)

QM = common.toon('quill', '#efe9dc'); QB = common.toon('quill_band', '#2a211b')
def baked(kind, name, loc, scale, mat, **kw):
    o = common.prim(kind, name, loc, scale, mat, **kw); o.data.transform(Matrix.Diagonal(tuple(o.scale)).to_4x4()); o.scale = (1, 1, 1); return o
def stuck(bone, n, t_on, offs, place, seed, size=1.0):
    """n quills (0.12 m, banded) stuck in a bone of the leopard, shown from t_on, each hidden at offs[i]"""
    import random; r = random.Random(seed); out = []
    for i in range(n):
        q = baked('cone', 'stuck_quill', (0, 0, 0), (0.005 * size, 0.005 * size, 0.06 * size), QM, vertices=8)
        b = baked('cylinder', 'stuck_quill_band', (0, 0, -0.012), (0.0048, 0.0048, 0.02), QB, vertices=8); b.parent = q; common.outline(q, 0.0014)
        q.parent = leo; q.parent_type = 'BONE'; q.parent_bone = bone; q.matrix_parent_inverse = Matrix.Identity(4)
        q.location = place(i, r); q.rotation_euler = (math.radians(-90 + r.uniform(-30, 30)), math.radians(r.uniform(-30, 30)), 0.0)
        for o in (q, b):
            o['kind'] = 'fx'; common.vis(o, 1, False); common.vis(o, F(t_on), True)
            if offs[i] is not None: common.vis(o, F(offs[i]), False)
        out.append(q)
    return out
# the paw: 8 quills from the smack, kept in through "buries itself deep in the paw", bitten out on "pulling the spikes out"
stuck('fpL', 8, 17.6, [39.6] * 3 + [40.0] * 3 + [40.5] * 2, lambda i, r: (r.uniform(-0.025, 0.025), -0.045 + r.uniform(-0.02, 0.02), r.uniform(0.0, 0.03)), 3)
# the face: quills driven into the muzzle by her backwards charge, still in as it staggers off
stuck('head', 7, 83.4, [None] * 7, lambda i, r: (r.uniform(-0.035, 0.035), -0.03 + r.uniform(-0.015, 0.01), r.uniform(-0.03, 0.02)), 5, size=1.35)   # G4 r2: on the front of the muzzle, 0.16 m, half out
for i in range(5):                                # quills left lying on the ground where it struck (they came out of her skin)
    a_ = 0.4 + 0.5 * i; q = baked('cone', 'loose_quill', (P.x + 0.5 + 0.08 * i, P.y - 0.18 + 0.09 * i, 0.012), (0.005, 0.005, 0.06), QM, vertices=8)
    q.rotation_euler = (math.pi / 2, 0, a_); common.outline(q, 0.0014); q['kind'] = 'fx'
    common.vis(q, 1, False); common.vis(q, F(17.7), True)

# ------------------------------------------------------------------------------------------------ camera: moving holds (arcs + height) and glides
cd = bpy.data.cameras.new('cam'); cd.clip_end = 1000; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
def at(rig, bone, t, up=0.0):
    sc.frame_set(F(t)); pb = rig.pose.bones[bone]; v = rig.matrix_world @ ((pb.head + pb.tail) / 2); return Vector((v.x, v.y, v.z + up))
paw_ = at(leo, 'fpL', 33.0); face_ = at(por, 'head', 50.0); crest_ = at(por, 'head', 70.0, 0.08); leoh_ = at(leo, 'head', 70.0)
tail_ = at(por, 'hips', 77.0); leo77 = at(leo, 'head', 77.0)
cr_t = crest_.lerp(leoh_, 0.3); ra_t = tail_.lerp(leo77, 0.35)
HOLDS = [  # (t0, t1, loc, target, lens, focus, orbit deg, rise m)
    (0.0, 5.6, (0.8, -3.6, 1.9), (1.0, 1.3, 0.2), 23, ['porcupine', 'leopard'], 6, -0.15),   # G4 r3: tighter hook (wides were 12-18% of the width)
    (6.2, 9.8, (-0.6, -2.6, 1.2), (-0.2, 0.8, 0.15), 28, ['porcupine'], 12, 0.1),
    (10.4, 12.6, (0.9, -1.9, 0.9), (0.6, 0.4, 0.15), 32, ['porcupine'], -12, 0.1),
    (13.1, 16.0, (1.4, -3.2, 1.6), (1.5, 0.9, 0.15), 26, ['porcupine', 'leopard'], 8, -0.1),
    (16.6, 21.6, (1.25, -2.9, 1.2), (1.25, 0.35, 0.2), 26, ['porcupine', 'leopard'], 10, 0.15),
    (22.4, 29.0, (1.35, -2.1, 0.8), (1.35, 0.35, 0.25), 26, ['porcupine', 'leopard'], 12, 0.1),
    (29.7, 37.4, tuple(paw_ + Vector((-0.15, -1.6, 0.5))), tuple(paw_ + Vector((0, 0, 0.12))), 35, ['leopard'], 12, 0.05),
    (38.0, 42.0, (3.6, -2.4, 1.0), (2.8, -0.1, 0.25), 30, ['leopard'], -10, 0.15),
    (42.9, 44.6, (3.0, -3.0, 1.6), (3.0, 12.0, 14.0), 24, [], 0, 0.0),       # sky tilt: sunset to night over 1 s, no ground in frame
    (45.0, 46.6, (2.6, -3.0, 1.5), (2.8, 0.8, 0.1), 28, ['leopard'], 8, -0.1),
    (48.0, 52.5, tuple(face_ + Vector((-0.75, -1.75, 0.35))), tuple(face_), 45, ['porcupine'], 12, 0.05),
    (52.9, 56.2, (-0.6, -2.0, 0.8), (1.2, 0.4, 0.2), 24, ['porcupine', 'leopard'], 6, 0.1),
    (56.8, 65.9, (0.8, -2.9, 2.6), (0.85, 0.85, 0.05), 23, ['porcupine', 'leopard'], 26, -0.4),   # high three-quarter: the circling reads
    (66.5, 74.0, tuple(crest_ + Vector((0.9, -2.0, 0.5))), tuple(cr_t), 35, ['porcupine', 'leopard'], 12, 0.1),
    (74.6, 80.4, (-1.0, -1.5, 0.8), tuple(ra_t), 24, ['porcupine', 'leopard'], 10, 0.1),       # low rear three-quarter on the rattle
    (80.9, 85.2, (-1.9, -2.2, 1.1), (-0.1, 0.9, 0.25), 22, ['porcupine', 'leopard'], 8, -0.1),  # side-on two-shot along the attack line
    (85.8, DUR, (0.8, -3.6, 1.9), (1.0, 1.3, 0.2), 23, ['leopard'], 6, -0.15)]   # loop: the keys run k-1 -> 0, so the last frame IS frame 1's camera                   # back to the opening framing (loop)
def fix_gaps(H):
    """G4 r2: glides >= 1.2 s, >= 1.6 s for moves over 1.5 m (were 0.4-0.9 s whips); arcs at about 5 deg/s"""
    H = [list(h) for h in H]
    for i in range(1, len(H)):
        d = (Vector(H[i - 1][2]) - Vector(H[i][2])).length; need = max(1.2, d / 1.5)   # G4 r3: a speed cap too (1.6 s still whipped 3.6 m)
        gap = H[i][0] - H[i - 1][1]
        if gap < need:
            ex = (need - gap) / 2; H[i - 1][1] -= ex; H[i][0] += ex
    for h in H:
        if h[6]: h[6] = math.copysign(min(20.0, 5.0 * (h[1] - h[0])), h[6])   # G4 r3: 40 deg arcs hid the leopard behind her crest
    return [tuple(h) for h in H]
HOLDS = fix_gaps(HOLDS)
prev_e = None
def key(f, loc, tgt, lens):
    global prev_e
    cam.location = loc; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y')
    e = q.to_euler('XYZ', prev_e) if prev_e else q.to_euler('XYZ'); cam.rotation_euler = e; prev_e = e.copy()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.lens = lens; cd.keyframe_insert('lens', frame=f)
def orbit(loc, tgt, deg, rise, k):
    v = loc - tgt; a = math.radians(deg) * k; R = Matrix.Rotation(a, 3, 'Z'); v = R @ v
    return tgt + v * (1 - 0.06 * k) + Vector((0, 0, rise * k))      # arc round the subject, a small push-in and a height change
GLIDES = []
for i, (t0, t1, loc, tgt, lens, foc, deg, rise) in enumerate(HOLDS):
    loc, tgt = Vector(loc), Vector(tgt); n = max(2, int((t1 - t0) / 1.5) + 1)
    for j in range(n + 1):
        k = j / n; kk = k - 1.0 if i == len(HOLDS) - 1 else k     # last hold arrives at frame 1's exact key and keeps moving the same way (loop seam)
        key(F(t0 + (t1 - t0) * k), orbit(loc, tgt, deg, rise, kk), tgt, lens * (1 + 0.04 * kk))
    if i:
        p1 = HOLDS[i - 1][1]; GLIDES.append(((p1 + t0) / 2, (t0 - p1) / 2, (Vector(HOLDS[i - 1][2]) - loc).length))
fc = cam.animation_data.action.fcurves
for c in fc:                                      # inside a hold the keys run at an even speed; glides keep their ease
    for kp in c.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
sc.frame_start, sc.frame_end = 1, NF
for bt in BEATS:                                  # framing check: the subject of each beat must be in the shot that films it
    mid = (bt['f0'] + bt['f1']) / 2 / FPS
    h = [hh for hh in HOLDS if hh[0] <= mid <= hh[1]]
    bt['subject'] = bool(h) and bt['actor'] in h[0][5]
sc['beats'] = json.dumps(BEATS)

# ------------------------------------------------------------------------------------------------ labels (pixel positions for post) and storyboard frames
def px(v, t):
    sc.frame_set(F(t)); c = world_to_camera_view(sc, cam, Vector(v)); return [round(c.x * 1080), round((1 - c.y) * 1920)]
def track(rig, bone, up, t0, dur):                # G4 r3: per-frame anchors, so the arrow stays on the part while the camera moves
    return [[round(t0 + 0.1 * j, 2)] + px(at(rig, bone, t0 + 0.1 * j, up), t0 + 0.1 * j) for j in range(int(dur / 0.1) + 2)]
LABELS = [dict(t=20.6, dur=3.2, text='QUILLS', xy=px(at(por, 'chest', 20.9, 0.14), 20.9), track=track(por, 'chest', 0.14, 20.6, 3.2)),
          dict(t=73.2, dur=1.25, text='CREST', xy=px(at(por, 'head', 73.5, 0.22), 73.5), track=track(por, 'head', 0.22, 73.2, 1.25))]   # the raised crest, not the face
BOARD = [0.5, 5.6, 8.0, 11.9, 13.4, 14.9, 17.6, 19.1, 21.3, 26.6, 31.9, 36.5, 38.4, 39.8, 43.3, 44.1, 46.0, 48.6, 53.7, 57.5, 60.0, 62.6, 65.1, 68.0, 71.0,
         73.5, 75.5, 78.8, 81.3, 83.4, 84.5, 86.5, 90.3]   # one still at every action (G4 r1)
json.dump(dict(fps=FPS, nf=NF, glides=[list(g) for g in GLIDES], labels=LABELS, board=[F(t) for t in BOARD], night=T_NIGHT,
               holds=[dict(t0=h[0], t1=h[1], focus=h[5]) for h in HOLDS]), open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)

key_outlines(range(1, NF + 1, 6), px=3.6)
sc.frame_set(1)
p = os.path.join(OUT, 'film.blend'); bpy.ops.wm.save_as_mainfile(filepath=p)
print('SAVED', p, 'frames', NF, '%.1f s' % (time.time() - T0)); print('FILM BUILD DONE', flush=True)
