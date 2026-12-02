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

# time of day: sunset until the sky tilt, night from mid-tilt (camera looks at the sky while it changes)
T_NIGHT = 44.1

# ------------------------------------------------------------------------------------------------ cast
por = chars.porcupine('porcupine'); set_rest(por, (-2.4, 1.2, 0.0), -0.25)
leo = chars.leopard('leopard'); L0 = Vector((5.6, 2.2, 0.0)); set_rest(leo, tuple(L0), math.atan2(P.y - L0.y, P.x - L0.x))
S.set_time('dusk', frame=1, W=W); S.set_time('dusk', frame=F(T_NIGHT) - 1, W=W); S.set_time('night', frame=F(T_NIGHT), W=W)   # after the cast: their materials get the night tint too
MOOD = {}
def mood(rig, m, t):
    f = F(t); prev = MOOD.get(rig.name)
    if prev and prev != m: set_expression(rig, prev, frame=max(1, f - 6))     # hold the old mood until just before the switch
    set_expression(rig, m, frame=f); MOOD[rig.name] = m
QV = {}
def quills(k, t):
    chars.set_quills(por, k, frame=F(t))

BEATS = []
def run(rig, seq, focus):
    for act, t0, t1, kw in seq:
        f0, f1 = F(t0), F(t1) - 1
        apply(rig, act, (f0, f1), ground=G, **kw)
        BEATS.append(dict(actor=rig.name, action=act, f0=f0, f1=f1, subject=False, target=list(kw['target']) if kw.get('target') else None, camera='cam'))

# dirt clods flung back while she digs
clods = []
for i in range(12):
    c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.028 + 0.008 * (i % 3),) * 3, common.toon('clod', '#9c5a37'), subdivisions=1)
    common.outline(c_, 0.003); c_['kind'] = 'fx'; clods.append(c_)
A_END = 2.5                                      # the leopard circles from her right (angle 0) round to her face side (2.5 rad)
POR = [('idle_breathe', 0.0, 5.5, {}),
       ('walk', 5.5, 11.6, dict(path=[(-1.2, 0.6, 0.0), (DX - 0.38, DY, 0.0)])),
       ('dig_forward', 11.6, 12.9, dict(path=[tuple(P)], particles=clods)),
       ('turn_in_place', 12.9, 14.4, dict(angle=math.pi)),                    # rump to the charging leopard
       ('idle_breathe', 14.4, 56.5, {}),
       ('turn_in_place', 56.5, 64.2, dict(angle=A_END)),                      # keeps her back to it as it circles
       ('idle_breathe', 64.2, 74.2, {}),
       ('rattle', 74.2, 81.0, {}),
       ('trot', 81.0, 81.6, dict(path=[ring(0.25, A_END)], backward=True)),   # charges backwards, quills first
       ('idle_breathe', 81.6, DUR + 0.1, {})]
run(por, POR, 'por')
for c_ in clods: common.vis(c_, 1, False); common.vis(c_, F(11.6), True); common.vis(c_, F(12.9), False)
LEO = [('crouch_lash', 0.0, 12.9, dict(target=tuple(P), crouch=0.05)),     # hidden in the tall grass, watching her
       ('gallop', 12.9, 14.6, dict(path=[ring(1.9, 0.03)])),
       ('trot', 14.6, 15.4, dict(path=[ring(1.55, 0.0)])),
       ('stalk', 15.4, 16.6, dict(path=[ring(1.25, 0.0)])),
       ('hop', 16.6, 17.3, dict(path=[ring(1.1, 0.0)], height=0.08)),        # the swat at her rump
       ('trot', 17.3, 18.2, dict(path=[ring(1.75, 0.0)], backward=True)),    # recoils, a paw full of quills
       ('idle_breathe', 18.2, 29.5, {}),
       ('lick', 29.5, 37.8, dict(feet_add={'FL': (0.10, 0.0, 0.12)})),       # paw up, pulling quills with its teeth
       ('walk', 37.8, 42.3, dict(path=[(P.x + 2.6, 1.2, 0.0), (7.0, 2.0, 0.0)])),
       ('idle_breathe', 42.3, 43.0, {}),
       ('walk', 43.0, 45.8, dict(path=[ring(2.6, 0.12)])),
       ('stalk', 45.8, 47.6, dict(path=[ring(1.9, 0.0)])),
       ('crouch_lash', 47.6, 56.5, dict(target=tuple(P), crouch=0.05)),
       ('stalk', 56.5, 64.2, dict(path=[ring(1.9, A_END * k / 10) for k in range(1, 11)])),   # circles round to her face
       ('idle_breathe', 64.2, 64.5, dict(target=tuple(P))),
       ('trot', 64.5, 65.8, dict(path=[ring(1.35, A_END)])),
       ('crouch_lash', 65.8, 80.7, dict(target=tuple(P), crouch=0.05)),
       ('hop', 80.7, 81.4, dict(path=[ring(1.2, A_END)], height=0.12)),      # pounces
       ('idle_breathe', 81.4, 81.8, {}),
       ('trot', 81.8, 82.6, dict(path=[ring(2.1, A_END)], backward=True)),   # face full of quills: springs back
       ('idle_breathe', 82.6, 85.3, {}),
       ('walk', 85.3, DUR + 0.1, dict(path=[(-1.6, 3.9, 0.0)]))]              # staggers off into the grass
run(leo, LEO, 'leo')
for rig, ms in ((por, [('calm', 0), ('happy', 11.6), ('scared', 13.0), ('determined', 15.0), ('calm', 22.0), ('scared', 52.9), ('determined', 56.5), ('happy', 85.6)]),
                (leo, [('determined', 0), ('scared', 17.3), ('sleepy', 29.5), ('scared', 37.8), ('determined', 42.7), ('scared', 81.5)])):
    for m, t in ms: mood(rig, m, t)
# quills: lying while she digs, half-raised once threatened, the full crest for the reveal and the rattle
for k, t in ((0.0, 0.0), (0.0, 13.0), (0.4, 14.0), (0.6, 16.6), (0.35, 19.5), (0.35, 66.2), (1.0, 68.5), (1.0, 85.3), (0.35, 88.0)): quills(k, t)

# quills stuck in the leopard's left front paw after the swat (it pulls them out one by one while it licks)
QM = common.toon('quill', '#efe9dc'); QB = common.toon('quill_band', '#2a211b')
def baked(kind, name, loc, scale, mat, **kw):
    o = common.prim(kind, name, loc, scale, mat, **kw); o.data.transform(Matrix.Diagonal(tuple(o.scale)).to_4x4()); o.scale = (1, 1, 1); return o
paw = []
for i in range(5):
    q = baked('cone', 'paw_quill', (0, 0, 0), (0.0045, 0.0045, 0.065), QM, vertices=8)
    b = baked('cylinder', 'paw_quill_band', (0, 0, -0.01), (0.0042, 0.0042, 0.022), QB, vertices=8)
    b.parent = q; common.outline(q, 0.0012)
    q.parent = leo; q.parent_type = 'BONE'; q.parent_bone = 'fpL'; q.matrix_parent_inverse = Matrix.Identity(4)
    q.location = (0.012 * (i - 2), -0.03 + 0.01 * (i % 2), 0.05)              # bone-tail space: on top of the paw, near the toes
    q.rotation_euler = (math.radians(-60 + 12 * (i % 3)), math.radians(-25 + 12 * i), 0.0)
    for o in (q, b): o['kind'] = 'fx'
    off = 30.4 + 1.5 * i if i < 4 else 39.0
    for o in (q, b): common.vis(o, 1, False); common.vis(o, F(17.1), True); common.vis(o, F(off), False)
    paw.append(q)
for i in range(4):                                # a few quills left lying on the ground where it struck
    a_ = 0.4 + 0.5 * i; q = baked('cone', 'loose_quill', (P.x + 0.55 + 0.08 * i, P.y - 0.15 + 0.1 * i, 0.012), (0.0045, 0.0045, 0.065), QM, vertices=8)
    q.rotation_euler = (math.pi / 2, 0, a_); common.outline(q, 0.0012); q['kind'] = 'fx'
    common.vis(q, 1, False); common.vis(q, F(17.2), True)

# ------------------------------------------------------------------------------------------------ camera: holds + glides
cd = bpy.data.cameras.new('cam'); cd.clip_end = 1000; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
def at(rig, bone, t, up=0.0):
    sc.frame_set(F(t)); pb = rig.pose.bones[bone]; v = rig.matrix_world @ ((pb.head + pb.tail) / 2); return Vector((v.x, v.y, v.z + up))
hd_q = at(por, 'chest', 25.0, 0.05); paw_ = at(leo, 'fpL', 33.0); face_ = at(por, 'head', 52.0); crest_ = at(por, 'head', 70.0, 0.06)
HOLDS = [  # (t0, t1, loc, target, lens, focus)
    (0.0, 5.4, (0.0, -6.2, 3.1), (0.3, 1.4, -0.2), 24, ['porcupine']),
    (6.4, 10.6, (-1.6, -3.4, 1.7), (-0.9, 0.9, 0.1), 26, ['porcupine']),
    (11.4, 12.4, (0.3, -3.2, 1.5), (0.6, 0.8, 0.1), 26, ['porcupine']),
    (13.2, 21.6, (1.6, -4.4, 2.2), (1.8, 0.9, 0.0), 24, ['porcupine', 'leopard']),
    (22.6, 29.2, tuple(hd_q + Vector((0.35, -1.75, 0.45))), tuple(hd_q), 45, ['porcupine']),
    (30.2, 37.4, tuple(paw_ + Vector((0.2, -1.7, 0.35))), tuple(paw_ + Vector((0, 0, 0.05))), 45, ['leopard']),
    (38.6, 42.6, (3.2, -4.6, 2.2), (4.2, 1.2, 0.1), 24, ['leopard']),
    (43.4, 44.8, (3.0, -4.6, 2.4), (3.0, 12.0, 9.0), 24, []),                # sky tilt: the sun sets, the moon and stars come out
    (45.8, 47.6, (2.4, -4.8, 2.3), (2.6, 1.0, 0.0), 24, ['leopard']),
    (48.8, 56.2, tuple(face_ + Vector((-0.75, -1.75, 0.35))), tuple(face_), 45, ['porcupine']),
    (57.0, 64.2, (0.6, -4.4, 2.6), (0.6, 0.9, -0.1), 24, ['porcupine', 'leopard']),
    (65.4, 73.9, tuple(crest_ + Vector((0.65, -1.75, 0.55))), tuple(crest_), 40, ['porcupine']),
    (74.6, 85.0, (0.2, -3.0, 1.4), (0.2, 0.8, 0.15), 26, ['porcupine', 'leopard']),
    (86.0, DUR, (0.0, -5.8, 2.9), (-0.2, 1.6, -0.1), 24, ['leopard'])]
prev_e = None
def key(f, loc, tgt, lens):
    global prev_e
    cam.location = loc; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y')
    e = q.to_euler('XYZ', prev_e) if prev_e else q.to_euler('XYZ'); cam.rotation_euler = e; prev_e = e.copy()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.lens = lens; cd.keyframe_insert('lens', frame=f)
GLIDES = []
for i, (t0, t1, loc, tgt, lens, foc) in enumerate(HOLDS):
    loc, tgt = Vector(loc), Vector(tgt); push = (tgt - loc) * 0.05          # slow push-in with a little drift inside each beat
    key(F(t0), loc, tgt, lens); key(F(t1), loc + push + Vector((0.03, 0, 0.01)), tgt + Vector((0.03, 0, 0)), lens * 1.03)
    if i:
        p1 = HOLDS[i - 1][1]; GLIDES.append(((p1 + t0) / 2, (t0 - p1) / 2, (Vector(HOLDS[i - 1][2]) - loc).length))
sc.frame_start, sc.frame_end = 1, NF
for bt in BEATS:                                  # framing check: the subject of each beat must be in the shot that films it
    mid = (bt['f0'] + bt['f1']) / 2 / FPS
    h = [hh for hh in HOLDS if hh[0] <= mid <= hh[1]]
    bt['subject'] = bool(h) and bt['actor'] in h[0][5]
sc['beats'] = json.dumps(BEATS)

# ------------------------------------------------------------------------------------------------ labels (pixel positions for post)
def px(v, t):
    sc.frame_set(F(t)); c = world_to_camera_view(sc, cam, Vector(v)); return [round(c.x * 1080), round((1 - c.y) * 1920)]
LABELS = [dict(t=20.6, dur=3.2, text='QUILLS', xy=px(at(por, 'chest', 20.9, 0.12), 20.9)),
          dict(t=73.2, dur=3.0, text='CREST', xy=px(at(por, 'head', 73.5, 0.12), 73.5))]
BOARD = [0.5, 3.0, 8.0, 12.2, 13.8, 16.9, 17.8, 20.9, 25.0, 33.0, 40.0, 44.1, 46.8, 52.0, 60.0, 65.2, 68.0, 73.5, 78.0, 81.2, 82.2, 88.0]   # storyboard frames
json.dump(dict(fps=FPS, nf=NF, glides=[list(g) for g in GLIDES], labels=LABELS, board=[F(t) for t in BOARD], night=T_NIGHT,
               holds=[dict(t0=h[0], t1=h[1], focus=h[5]) for h in HOLDS]), open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)

key_outlines(range(1, NF + 1, 6), px=3.6)
sc.frame_set(1)
p = os.path.join(OUT, 'film.blend'); bpy.ops.wm.save_as_mainfile(filepath=p)
print('SAVED', p, 'frames', NF, '%.1f s' % (time.time() - T0)); print('FILM BUILD DONE', flush=True)
