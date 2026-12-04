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
from mathutils import Vector, Matrix, Quaternion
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
T_DUSK, T_NIGHT = 43.4, 44.1   # v008 (v007 stills: two captions over pure sky): a snappier tilt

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

# ------------------------------------------------------------------------------------------------ camera v005: close, always drifting, push-ins only on explaining words
# aadi 2026-12-03 ("camera work is too ass"); built from the frame-by-frame study of bru3D TZrML7oGRI4 and Zack D 9k_UeVDf-0Y
# (doc "Porcupine vs leopard: camera plan v005"). Per-frame keys like the beaver camera (beaver-v3/src/film_anim.py: pose pairs,
# eased glides with an arc lift), but every shot is framed by WIDTH IN METRES around tracked bones, so the animals fill the frame.
cd = bpy.data.cameras.new('cam'); cd.clip_end = 1000; cd.lens = 32; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
def at(rig, bone, t, up=0.0):
    sc.frame_set(F(t)); pb = rig.pose.bones[bone]; v = rig.matrix_world @ ((pb.head + pb.tail) / 2); return Vector((v.x, v.y, v.z + up))
WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio', 'words_locked.json')))
def WT(word, after=0.0):
    return [w['s'] for w in WORDS if w['w'].strip('.,!?').lower() == word and w['s'] >= after][0]
# --- bone tracks sampled every 3 frames, smoothed over 0.5 s (walk bob must not shake the camera)
TR = {}; STEP = 3; SF = list(range(1, NF + 1, STEP)) + [NF]
NAMES = [(por, 'hips'), (por, 'head'), (por, 'chest'), (por, 'tail2'), (por, 'fhL'), (leo, 'hips'), (leo, 'head'), (leo, 'fpL'), (leo, 'chest'), (leo, 'tail3')]
raw = {k: [] for k in NAMES}
for f in SF:
    sc.frame_set(f)
    for r, b in NAMES:
        pb = r.pose.bones[b]; raw[(r, b)].append(r.matrix_world @ ((pb.head + pb.tail) / 2))
for k, v in raw.items():
    n = len(v); hw = max(1, int(0.25 * FPS / STEP)); TR[k] = []
    for i in range(n):
        a, b = max(0, i - hw), min(n, i + hw + 1); TR[k].append(sum(v[a:b], Vector()) / (b - a))
def P_(rig, bone, t, up=0.0):
    f = F(max(0.0, min(DUR, t))); x = (f - 1) / STEP; i = min(len(SF) - 2, int(x)); u = x - i
    v = TR[(rig, bone)][i].lerp(TR[(rig, bone)][i + 1], min(1.0, u)); return v + Vector((0, 0, up))
def fwd(rig, t):                                   # facing on the ground plane, from the smoothed hips -> head (or chest) track
    d = P_(rig, 'head', t) - P_(rig, 'hips', t); d.z = 0; return math.degrees(math.atan2(d.y, d.x))
VFOV = lambda L: 2 * math.atan(18.0 / L)          # sensor 36 mm fits the long (vertical) side
HFOV = lambda L: 2 * math.atan(math.tan(VFOV(L) / 2) * 1080 / 1920)
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def subj(spec, t):
    ps = [P_(r, b, t, up) * w for (r, b, up, w) in spec]; return sum(ps, Vector()) / sum(s[3] for s in spec)
def two_w(t, k=1.15, m=0.6):                       # a two-shot just wide enough for both whole bodies, edge to edge
    pts = two_pts(t); return max(Vector((a.x - b.x, a.y - b.y)).length for a in pts for b in pts) * k + m
def two_pts(t): return [P_(por, 'hips', t), P_(por, 'head', t), P_(leo, 'head', t), P_(leo, 'hips', t), P_(leo, 'tail3', t)]
def two_c(t):                                      # centre of the extremes (not the mean: the leopard has 3 points to her 2)
    pts = two_pts(t); lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2 + Vector((0, 0, 0.05))
PH, PHd, PC, PT = (por, 'hips', 0.05, 1), (por, 'head', 0.03, 1), (por, 'chest', 0.12, 1), (por, 'tail2', 0.05, 1)
LH, LHd, LP = (leo, 'hips', 0.0, 1), (leo, 'head', 0.0, 1), (leo, 'fpL', 0.03, 1)
# shot: (t0, t1, subject, width m (start, end) or 'two', azimuth deg (camera seen from target; -90 = south) or ('rel', rig, offset), elevation deg, roll deg, focus)
SHOTS = [
    (0.0, 3.0, [PH, LHd, LH], (3.9, 2.8), -82, 26, 0, ['porcupine', 'leopard']),          # hook: the scene, pushing in toward her (bru3D's opening push)
    (3.0, 11.6, [PH, PHd], (1.35, 1.2), -62, 27, 3, ['porcupine']),                    # she fills ~60% of the width
    (11.6, 14.0, [PHd, PH], (1.05, 0.95), -100, 48, -4, ['porcupine']),               # high, looking down on the dig
    (14.0, 17.0, [PH, LHd, LH], 'two', -96, 33, 0, ['porcupine', 'leopard']),              # the charge: both in frame, edge to edge
    (17.0, 22.0, [PH, LHd, LH], 'two', -80, 35, 3, ['porcupine', 'leopard']),              # the smack
    (22.0, 27.6, [PC, PHd], (1.45, 1.25), ('rel', por, 65), 30, -3, ['porcupine']),   # v008: front three-quarter (v007 at 26.6 s still from behind)   # v005 board: from behind it lost her face; side-on now                      # her back: the quills
    (27.6, 37.2, [LP, LHd], (1.35, 1.1), ('rel', leo, -75), 22, 2, ['leopard']),   # v005 board: the paw-only crop lost its head            # macro on the paw
    (37.2, 42.4, [LHd, LP], (1.7, 1.45), -72, 20, 0, ['leopard']),                     # limps toward camera, bites the quills out
    (43.2, 44.3, 'SKY', None, 0, 0, 0, []),   # v008: ~1 s of pure sky (v007 held it 1.7 s, 'for dark leopards' over an empty frame)                                           # sky tilt: sunset -> night (kept, ~1 s each way)
    (44.9, 47.8, [LHd, LH], (2.2, 1.8), ('rel', leo, 170), 9, 0, ['leopard']),          # low, behind it in the grass (Zack D's low lens)
    (47.8, 56.4, [PHd], (0.95, 0.85), ('rel', por, 35), 18, 2, ['porcupine']),          # her face: eyes, nose
    (56.4, 66.0, [PH, LHd, LH], 'two_wide', ('orbit', -95, 18), 28, 0, ['porcupine', 'leopard']),   # high over both: the circling reads
    (66.0, 74.6, [PH, LHd, LH], 'two', -100, 20, -2, ['porcupine', 'leopard']),            # runs at her; she raises the crest
    (74.6, 81.0, [PT, PH], (1.7, 1.45), ('rel', por, 140), 17, 3, ['porcupine']),   # v005 board: straight from behind read as a quill wall; rear three-quarter, the leopard in view     # her tail: the rattle, then the stamping feet
    (81.0, 85.2, [PH, LHd, LH], 'two_side', 0, 14, 0, ['porcupine', 'leopard']),          # side-on along the attack line
    (85.2, 89.7, [LH], (2.3, 2.8), -80, 20, 0, ['leopard']),                           # follows it off, easing out
]
# explaining push-ins: (word, after, subject, factor, hold until) - land on the word, start 0.5 s before, ease out over 0.8 s
PUSH = [('legs', 7.0, [(por, 'fhL', 0.0, 1), PH], 1.9, 9.0),
        ('paw', 18.5, [LP, PH], 1.4, 19.9),
        ('quills', 21.0, [PC], 1.8, 22.0),
        ('pull', 26.0, [PC], 1.5, 27.5),
        ('needle', 30.0, [LP], 1.7, 33.2),
        ('teeth', 40.0, [LHd, LP], 1.7, 41.3),
        ('tiny', 48.8, [(por, 'head', 0.06, 1)], 2.2, 50.6),
        ('nose', 53.0, [(por, 'head', 0.02, 1)], 1.7, 55.9),
        ('face', 58.0, [PHd], 1.3, 59.5),
        ('crest', 73.4, [(por, 'head', 0.2, 1)], 2.0, 74.3),
        ('tail', 74.9, [PT], 1.6, 78.4),
        ('face', 84.0, [LHd], 1.8, 85.6)]
PUSH = [(WT(w, a), s, k, h) for (w, a, s, k, h) in PUSH]
def width(sh, t):
    t0, t1, sp, W = sh[0], sh[1], sh[2], sh[3]; k = (t - t0) / max(1e-6, t1 - t0)
    if W == 'two': return two_w(t) * (1 - 0.1 * k)
    if W == 'two_side': return two_w(t, 1.1, 0.6) * (1 - 0.1 * k)
    if W == 'two_wide': return two_w(t, 1.0, 0.5) * (1 - 0.08 * k)
    return W[0] + (W[1] - W[0]) * k                 # every shot drifts in (or out) a little: never locked off
def pose(i, t):
    sh = SHOTS[i]; t0, t1, sp, W, az, el, roll = sh[:7]
    if sp == 'SKY': return Vector((3.0, -3.0, 1.6)) + Vector((0, 0, 0.05 * (t - t0))), Vector((3.0, 12.0, 14.0)), 0.0
    tg = two_c(t) if (isinstance(W, str) or i == 0) else subj(sp, t); w = width(sh, t); k = (t - t0) / max(1e-6, t1 - t0)
    if i == 0: tg = tg.lerp(P_(por, 'hips', t, 0.05), 0.25 + 0.35 * k)     # the hook leans toward her and pushes in on her
    for (tw, ps, fac, hold) in PUSH:                # push-ins (only on explaining words)
        if t0 - 0.6 <= tw <= t1 + 0.6:
            u = sm((t - (tw - 0.5)) / 0.55) * (1 - sm((t - hold) / 0.8))
            if u > 0: tg = tg.lerp(subj(ps, t), u); w = w / (1 + (fac - 1) * u)
    if isinstance(az, tuple):
        if az[0] == 'rel': a = fwd(az[1], t) + az[2]
        else: a = az[1] + az[2] * k                  # slow orbit
    elif W == 'two_side':
        d = P_(leo, 'head', t) - P_(por, 'hips', t); a = math.degrees(math.atan2(d.y, d.x)) - 90
        if math.sin(math.radians(a)) > 0: a += 180  # the south side, so the backdrop is behind them
    else: a = az + 6 * (k - 0.5)                    # a few degrees of drift
    a = a + 4 * math.sin(0.35 * t)                  # never locked off
    dist = w / 2 / math.tan(HFOV(cd.lens) / 2); e = math.radians(el); ar = math.radians(a)
    loc = tg + Vector((math.cos(ar) * math.cos(e), math.sin(ar) * math.cos(e), math.sin(e))) * dist
    loc.z = max(loc.z, 0.12)                        # never under the grass
    return loc, tg, roll
GLIDE = 0.55                                         # half-length of a glide between shots (beaver: 0.42; eased, with an arc lift)
END0 = pose(0, 0.0)
prev_e = None; GLIDES = []
for i in range(1, len(SHOTS)):
    b = (SHOTS[i - 1][1] + SHOTS[i][0]) / 2; g = max(GLIDE, (SHOTS[i][0] - SHOTS[i - 1][1]) / 2)
    GLIDES.append((b, g, (pose(i - 1, b)[0] - pose(i, b)[0]).length))
def cam_at(t):
    for j, (b, g, dist) in enumerate(GLIDES):
        if b - g <= t <= b + g:
            w = sm((t - (b - g)) / (2 * g)); ca, ta, ra = pose(j, t); cb, tb, rb = pose(j + 1, t)
            return ca.lerp(cb, w) + Vector((0, 0, 1)) * 0.1 * dist * math.sin(math.pi * w), ta.lerp(tb, w), ra + (rb - ra) * w
    if t >= DUR - 0.6:                               # loop: the last 0.6 s glides onto frame 1's exact camera
        w = sm((t - (DUR - 0.6)) / 0.6); ca, ta, ra = pose(len(SHOTS) - 1, t)
        return ca.lerp(END0[0], w), ta.lerp(END0[1], w), ra + (END0[2] - ra) * w
    j = max(j for j, s in enumerate(SHOTS) if s[0] <= t + 1e-6) if t >= SHOTS[0][0] else 0
    return pose(j, t)
for f in range(1, NF + 1):
    t = (f - 1) / FPS; loc, tg, roll = cam_at(t)
    cam.location = loc; q = (tg - loc).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll))
    e = q.to_euler('XYZ', prev_e) if prev_e else q.to_euler('XYZ'); cam.rotation_euler = e; prev_e = e.copy()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
cd.keyframe_insert('lens', frame=1)
sc.frame_start, sc.frame_end = 1, NF
HOLDS = [(s[0], s[1], None, None, None, s[7]) for s in SHOTS]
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

if os.environ.get('LOOK') == '1':                 # look B (aadi 2026-12-03, PETOPIA ref): painted coat, strokes, cool shadows, tinted ink, pebbles
    import look_pl; look_pl.apply(W)
key_outlines(range(1, NF + 1, 6), px=3.6)
sc.frame_set(1)
p = os.path.join(OUT, 'film.blend'); bpy.ops.wm.save_as_mainfile(filepath=p)
print('SAVED', p, 'frames', NF, '%.1f s' % (time.time() - T0)); print('FILM BUILD DONE', flush=True)
