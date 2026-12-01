# Prairie dogs vs coyotes: the whole film (113.6 s) at 60 fps, round 2 (aadi's 18 fixes).
#   blender -b --factory-startup --python build_film.py -- OUT_DIR       -> OUT_DIR/film.blend + OUT_DIR/cues.json
# 0-30.6 s here, 30.6-113.6 s in film_full.py, the beaver-style camera (one shot per narration line) in film_cam.py.
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FULL = True; argv = [a for a in argv if not a.startswith('--')]          # --full: the whole film (113.6 s), else the 30.6 s sample
OUT = argv[0] if argv else 'D:/renders/prairie-dogs/gate5'; os.makedirs(OUT, exist_ok=True)
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
import set as SET
from film_util import repath, key_cam, smooth_keys, sm
FPS = 60; END_T = 113.6 if FULL else 30.6; NF = int(round(END_T * FPS)) + 1
def F(t): return int(round(t * FPS)) + 1
NS = F(30.6)                               # end of the sample part (the full film carries on from here in film_full.py)
FY = SET.FY; HF = SET.HOME_FLOOR; NF_ = SET.NURSERY_FLOOR; PI = math.pi
SET.LAWN_STEPS[:] = [0.001, 0.42, 0.62, 0.85, 1.05, 1.25]
SET.HOME_STEPS[:] = [(0.3, 0), (0.6, 0), (1.0, 0), (1.0, 0.3), (1.0, 0.55), (1.0, 0.8), (1.0, 1.0)]
SET.DIG_STEPS[:] = [0.12, 0.26, 0.4, 0.54, 0.68, 0.82, 0.94]
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(45), math.radians(15), math.radians(-35)); sc.collection.objects.link(so)
sky.build('world'); sc['front_y'] = FY
if FULL: SET.VENT_STEPS[:] = [0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 0.95]
H = SET.build(); print('SET built %.1f s' % (time.time() - T0), flush=True)
SURF = SET.height_fn(0.0, 0.0)            # no crater yet in this part of the film (only the little dirt ring)
const = lambda z: (lambda x, y: z)

# ---------------------------------------------------------------- round 2 (aadi's 18 fixes): every narrated action is shown on its line
# 0.0 mum lands, 0.4 pups land, 0.75 she digs the door shaft + the room (soil opens ahead of her nose), 2.9 pops out of her new
# front door, 4.4 the pups run down into the room, 6.2 she sits up at the door (grass taller than her), 8.7 coyote stalks in through
# the grass (hidden till its line), 12.2 she climbs up (camera follows), bites the lawn in rings ON the chomps, 15.0 coyote seen far
# away, 17.4 sentinel AT the door (on the dirt ring), 19.0 coyote's paw fishes down the hole while they back away, 22.0 the 3 m dig
# in bursts with dirt flying, white depth line growing with her, 25.9 straw, 29.2 nursery.
import random
const = lambda z: (lambda x, y: z)
def ring_h(x, y):                                           # the little dirt ring round the door (so she stands ON it, never floats)
    d = math.hypot(x, y - FY); R, rim, Hh = 0.26, 0.12, 0.05
    if d >= R: return 0.0
    return Hh * (math.sin(((R - d) / (R - rim)) * math.pi / 2) ** 0.7) if d >= rim else Hh
SURF = ring_h
def st(t, **kw): SET.state(H, F(t), **kw)
base = dict(ring=True, crater=0.0, dome=0.0)
HOME_T = [0.80, 1.05, 1.32, 1.62, 1.82, 2.12, 2.47]
st(0.0, soil='none', grass='lawn0', ring=False, crater=0.0, dome=0.0)
for i, t in enumerate(HOME_T): st(t, soil='home%d' % i, grass='lawn0', ring=t > 0.9, crater=0.0, dome=0.0)
CHOMPS = [13.15, 13.6, 14.05, 14.5, 14.95]                # each big bite clears the next ring of tall stems, ON the chomp
for i, t in enumerate(CHOMPS): st(t, soil='home6', grass='lawn%d' % (i + 1), **base)
for o in bpy.data.objects:
    if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'

# ---------------------------------------------------------------- cast
CAST = {'mum': chars.prairie_dog('mum'), 'coyote': chars.coyote('coyote')}
for i in range(3): CAST['pup%d' % i] = chars.prairie_dog('pup%d' % i, pup=True)
RED = common.toon('coyote_red_eye', '#ff2a1a', emit=True); REDEYES = []
bpy.context.view_layer.update()
for o in list(CAST['coyote'].children_recursive):
    if o.name.startswith('coyote_eye') and o.type == 'MESH':
        r_ = common.prim('uv_sphere', 'coyote_redeye', o.matrix_world.translation, (max(o.dimensions) * 0.56,) * 3, RED, segments=16, ring_count=10)
        bpy.context.view_layer.update(); r_.parent = o; r_.matrix_parent_inverse = o.matrix_world.inverted(); r_['kind'] = 'char'; REDEYES.append(r_)
for o in REDEYES: common.vis(o, 1, False); common.vis(o, F(19.9), True); common.vis(o, F(26.0), False)
Y_IN = FY + 0.12
def tunnel_floor(x, zc): return (x, Y_IN, zc - 0.13)
tf = tunnel_floor
Y_P = Y_IN + 0.06
HOMEF = lambda x, y: SET.room_floor(SET.R_HOME, x, y); NURF = lambda x, y: SET.room_floor(SET.R_NURSERY, x, y)
PUPS_HOME = [(0.55, -PI / 2), (0.74, -PI / 2 + 0.25), (0.93, -PI / 2 - 0.2)]
from film_util import fc_val, root_matrix, polyline
def lift(rig, f0, f1, dz):
    """add a fall offset dz(k) to the rig AND its IK feet (keys already baked by apply)"""
    M = json.loads(rig['rigmeta']); objs = [rig] + [bpy.data.objects[n] for n in M['ik'].values()]
    for f in range(f0, f1 + 1):
        k = (f - f0) / max(f1 - f0, 1); h = dz(k)
        for o in objs:
            o.location = (fc_val(o, 'location', 0, f, o.location[0]), fc_val(o, 'location', 1, f, o.location[1]), fc_val(o, 'location', 2, f, o.location[2]) + h)
            o.keyframe_insert('location', frame=f)
def drop(rig, t0, t1, h=1.0):
    lift(rig, F(t0), F(t1), lambda k: h * (1 - k * k)); lift(rig, F(t1) + 1, F(t1) + 6, lambda k: -0.025 * math.sin(math.pi * k))
def show(rig, t, on=True):
    for o in [rig] + list(rig.children_recursive):
        if o.name.startswith('coyote_redeye'): continue
        common.vis(o, F(t), on)
DIRT = common.toon('clodsoil', '#8a5530')
def puff(x, y, t, n=7, r=0.16):
    rr = random.Random(int(t * 100))
    for i in range(n):
        a = 2 * math.pi * i / n + rr.uniform(-0.3, 0.3); d = r * rr.uniform(0.6, 1.0)
        b = common.prim('ico_sphere', 'landbit', (x, y, 0.02), (0.014,) * 3, DIRT, subdivisions=1); b['kind'] = 'fx'; common.outline(b, 0.002)
        for k in range(7):
            u = k / 6; b.location = (x + math.cos(a) * d * u, y + math.sin(a) * d * 0.5 * u, 0.02 + 0.12 * math.sin(math.pi * u)); b.keyframe_insert('location', frame=F(t) + k * 3)
        common.vis(b, 1, False); common.vis(b, F(t), True); common.vis(b, F(t) + 19, False)
CLODS = []
for i in range(9):
    b = common.prim('ico_sphere', 'digclod', (0, 30, 0), (0.016,) * 3, DIRT, subdivisions=1); b['kind'] = 'fx'; common.outline(b, 0.002); common.vis(b, 1, False); CLODS.append(b)
def dirt(rig, t0, t1, up=False):
    """dirt clods flung back past her belly while she digs (keyed from her FINAL root motion, so they follow her down the tunnels)"""
    f0, f1 = F(t0), F(t1)
    for o in CLODS: common.vis(o, f0, True); common.vis(o, f1 + 1, False)
    for f in range(f0, f1 + 1, 2):
        Mx = root_matrix(rig, f); t = f / FPS
        for i, o in enumerate(CLODS):
            ph = (t * 2.4 + i / len(CLODS)) % 1.0
            loc = Vector((0.16 - 0.42 * ph, 0.05 * math.sin(i * 2.3), 0.05 + 0.16 * math.sin(math.pi * ph))) if not up else Vector((0.2 + 0.04 * math.sin(i * 2.1), 0.04 * math.cos(i * 1.7), 0.25 - 0.25 * ph * ph))
            o.location = Mx @ loc; o.keyframe_insert('location', frame=f)
def go(rig, t0, t1, pts, act='walk', **kw):                   # in-place gait carried along a 3D path (tunnels, shafts)
    f0, f1 = F(t0) + 1, F(t1); p0 = json.loads(rig['_state'])['pos']
    apply(rig, act, (f0, f1), ground=const(p0[2]), path=[(p0[0] + 0.9, p0[1], p0[2])]); repath(rig, f0, f1, pts, **kw)
def hold(rig, t0, t1, act, ground, **kw): apply(rig, act, (F(t0) + 1, F(t1)), ground=ground, **kw)
DOORSPOT = (-0.17, FY + 0.11, ring_h(-0.17, FY + 0.11))       # sitting up ON the dirt ring, right beside the hole
INTO = [(0.0, Y_IN + 0.04, 0.02), tf(0.0, -0.06), tf(0.03, -0.26), (0.10, Y_IN, HF + 0.01)]          # surface -> home room
OUTOF = INTO[::-1] + [(-0.05, Y_IN, 0.02), DOORSPOT]

# --- mum: lands, digs the shaft + room, pops out, guards, bites the lawn, dives, digs 3 m down
m = CAST['mum']; set_rest(m, (-0.42, Y_IN, 0.0), 0.0); set_expression(m, 'happy', frame=1)
hold(m, 0.0, 0.45, 'idle_breathe', SURF); drop(m, 0.0, 0.28); puff(-0.42, Y_IN, 0.28)
apply(m, 'walk', (F(0.45) + 1, F(0.75)), ground=SURF, path=[(-0.13, Y_IN, 0.0)]); set_expression(m, 'determined', frame=F(0.5))
go(m, 0.75, 1.65, [None, (0.0, Y_IN, -0.02)] + INTO[1:] + [(0.22, Y_IN, HOMEF(0.22, Y_IN))], act='dig_forward', ease=False, pitch_max=1.45, surge=3)
go(m, 1.65, 2.8, [None, (0.80, Y_IN, HOMEF(0.80, Y_IN))], act='dig_forward', ease=False, surge=3)
dirt(m, 0.75, 2.8)
go(m, 2.8, 3.55, [None, (0.55, Y_IN + 0.04, HOMEF(0.55, Y_IN))] + OUTOF, act='trot', via=1, turn_cap=0.16); set_expression(m, 'happy', frame=F(2.9))
hold(m, 3.55, 6.2, 'stand_sentinel', SURF, head=-PI / 2 + 0.7)
hold(m, 6.2, 7.5, 'stand_sentinel', SURF, head=PI * 0.75); set_expression(m, 'scared', frame=F(6.3))
hold(m, 7.5, 8.9, 'stand_sentinel', SURF, head=0.4)
go(m, 8.9, 9.55, [None] + INTO + [(0.30, Y_IN, HOMEF(0.30, Y_IN))], act='trot', via=1, turn_cap=0.16); set_expression(m, 'calm', frame=F(9.6))
hold(m, 9.55, 12.2, 'idle_breathe', HOMEF)
go(m, 12.2, 12.85, [None, (0.22, Y_IN + 0.04, HOMEF(0.22, Y_IN))] + INTO[::-1] + [(0.12, FY + 0.30, 0.0)], act='trot', via=1, turn_cap=0.16)
set_expression(m, 'determined', frame=F(12.3))
LC = SET.LAWN_C; BITE = [(0.30, 40), (0.38, 80), (0.60, 115), (0.82, 145), (1.03, 170)]   # round 3: quick, then back to the door
for i, ((r, a), tc) in enumerate(zip(BITE, CHOMPS)):
    a = math.radians(a); bx, by = LC[0] + r * math.cos(a), LC[1] + r * math.sin(a)
    apply(m, 'trot', (F(CHOMPS[i - 1] + 0.05 if i else 12.85) + 1, F(tc - 0.15)), ground=SURF, path=[(bx, by, 0.0)])
    apply(m, 'bite_grass', (F(tc - 0.15) + 1, F(tc + 0.05)), ground=SURF, head=a, chomps=[tc])
apply(m, 'trot', (F(15.0) + 1, F(15.55)), ground=SURF, path=[(-0.45, FY + 0.3, 0.0), DOORSPOT])
COY_FAR = (-2.3, 2.9)
hold(m, 15.55, 18.9, 'stand_sentinel', SURF, head=2.2); set_expression(m, 'calm', frame=F(17.4)); set_expression(m, 'scared', frame=F(18.6))
go(m, 18.9, 19.5, [None] + INTO + [(0.30, Y_IN, HOMEF(0.30, Y_IN))], act='trot', via=1, turn_cap=0.16)
apply(m, 'walk', (F(19.5) + 1, F(20.4)), ground=HOMEF, path=[(0.46, Y_IN, 0.0)], head=PI)      # turns to face the door, backing away from it
hold(m, 20.4, 22.0, 'shiver', HOMEF, head=PI)
DEEP = [(0.10, Y_IN, HF + 0.01)] + [tf(x, z) for x, z in [(0.0, -0.36), (-0.06, -0.50), (-0.24, -1.05), (-0.14, -1.70), (0.12, -1.94), (0.30, -2.02)]]
DIG_T0, DIG_T1 = 22.0, 25.6
go(m, DIG_T0, DIG_T1, [None] + DEEP, act='dig_forward', ease=False, via=1, pitch_max=1.45, surge=8, turn_cap=0.12); set_expression(m, 'determined', frame=F(22.0))
dirt(m, DIG_T0 + 0.2, DIG_T1)
# soil opens just ahead of her nose: find the frame her (burst) progress passes each step
_P, _L, _T = polyline([tuple(root_matrix(m, F(DIG_T0)).translation)] + DEEP); L0 = sum(_L[:2]); Lc = sum(math.dist(a, b) for a, b in zip(SET.T_DEEP[:-1], SET.T_DEEP[1:]))
PROG = []; acc = 0.0; prev = root_matrix(m, F(DIG_T0)).translation.copy()
for f in range(F(DIG_T0), F(DIG_T1) + 1):
    p = root_matrix(m, f).translation; acc += (p - prev).length; prev = p.copy(); PROG.append((f, acc, -p.z))
def t_when(s_): return next(((f - 1) / FPS for f, a, _ in PROG if a >= s_), DIG_T1)
def depth_at(t): return max([d for f, a, d in PROG if (f - 1) / FPS <= t] or [0.0])
NOSE = 0.30; DT = []
for i, k in enumerate(SET.DIG_STEPS):
    DT.append(DIG_T0 + 0.25 if i == 0 else t_when(L0 + SET.DIG_STEPS[i - 1] * Lc - NOSE))
DT.append(t_when(L0 + SET.DIG_STEPS[-1] * Lc - NOSE))
for i, t_ in enumerate(DT):
    st(t_, soil='dig%d' % i if i < len(SET.DIG_STEPS) else 'deep_home', grass='lawn5', ruler=True, straw=False, ruler_depth=depth_at(t_) + 0.1, **base)
st(DIG_T0, soil='home6', grass='lawn5', ruler=True, straw=False, ruler_depth=0.05, **base)
SET.ruler_grow(H, F(DIG_T0), 0.001)
for f in range(F(DIG_T0), F(DIG_T1) + 1, 6): SET.ruler_grow(H, f, max(0.001, min(-NF_, depth_at((f - 1) / FPS) + 0.12)))
SET.ruler_grow(H, F(DIG_T1) + 12, -NF_)
st(28.5, soil='deep_home', grass='lawn5', ruler=True, straw=True, **base)
# into the nursery, line it with straw (patting it into place), turn to face the pups
go(m, DIG_T1, 26.3, [None, (0.68, Y_IN, NURF(0.68, Y_IN))], act='dig_forward', surge=2)
hold(m, 26.3, 28.3, 'nose_tamp', NURF, target=(0.62, FY + 0.12, NF_)); set_expression(m, 'happy', frame=F(26.4))
STRAW = sorted(H['straw'], key=lambda o: o.matrix_world.translation.x)
for k, t in enumerate((26.5, 27.2, 27.9)):
    for o in STRAW[k * len(STRAW) // 3:(k + 1) * len(STRAW) // 3]: common.vis(o, F(t), True)
go(m, 28.3, 28.9, [None, (1.12, Y_IN, NURF(1.12, Y_IN))], act='idle_breathe', via=1, blend=36, head=PI, turn_cap=0.12)
apply(m, 'idle_breathe', (F(28.9) + 1, NS), ground=NURF)

# --- pups: land beside the door, run down into the room, sleep, back away from the paw, slide down to the nursery
SLIDE_T = [(27.9, 28.9), (28.15, 29.15), (28.4, 29.4)]; NUR_X = [(0.78, -PI / 2 + 0.2), (0.57, -PI / 2), (0.36, -PI / 2 - 0.25)]
BACK_X = [0.70, 0.88, 1.04]
for i, (hx, hh) in enumerate(PUPS_HOME):
    p = CAST['pup%d' % i]; lx = 0.45 + 0.2 * i; tl = 0.40 + 0.12 * i
    set_rest(p, (lx, Y_IN + 0.02, 0.0), PI); show(p, 0.0, False); show(p, tl - 0.22)
    ta = 4.4 + 0.3 * i
    hold(p, 0.0, ta, 'idle_breathe', SURF); drop(p, tl - 0.22, tl, h=0.8); puff(lx, Y_IN + 0.02, tl, n=4, r=0.09)
    set_expression(p, 'happy', frame=1)
    go(p, ta, ta + 0.95, [None] + INTO + [(hx - 0.06, Y_IN, HOMEF(hx - 0.06, Y_IN)), (hx, Y_P, HOMEF(hx, Y_P))], act='trot', via=1)
    hold(p, ta + 0.95, 6.2, 'idle_breathe', HOMEF, head=hh)
    hold(p, 6.2, 19.4, 'sleep', HOMEF); set_expression(p, 'sleepy', frame=F(6.2))
    apply(p, 'walk', (F(19.4) + 1, F(20.3)), ground=HOMEF, path=[(BACK_X[i], Y_P, 0.0)], head=PI); set_expression(p, 'scared', frame=F(19.4))
    hold(p, 20.3, 23.5, 'shiver', HOMEF, head=PI)
    ta, tb = SLIDE_T[i]
    hold(p, 23.5, ta, 'idle_breathe', HOMEF); set_expression(p, 'calm', frame=F(24.0))
    path = [None, (BACK_X[i] - 0.05, Y_IN, HF), (0.10, Y_IN, HF + 0.01)] + DEEP[1:] + [(NUR_X[i][0] - 0.05, Y_IN, NURF(NUR_X[i][0] - 0.05, Y_IN)), (NUR_X[i][0], Y_P, NURF(NUR_X[i][0], Y_P))]
    go(p, ta, tb, path, act='idle_breathe', via=1); set_expression(p, 'happy', frame=F(ta) + 1)
    apply(p, 'idle_breathe', (F(tb) + 1, NS), ground=NURF, head=NUR_X[i][1])

# --- coyote: off stage till its line, stalks in low through the tall grass, slinks off; seen far away; trots to the door, paw down the hole
c = CAST['coyote']; CG = SET.height_fn(0.0, 0.0); COY_DOOR = (-0.40, FY + 0.13, 0.0)
set_rest(c, (-2.2, 1.25, 0.0), -0.4); set_expression(c, 'determined', frame=1)
show(c, 0.0, False); show(c, 8.75)                          # off stage until "...and a coyote"
apply(c, 'stalk', (F(8.75), F(11.4)), ground=CG, path=[(-1.6, 0.75, 0.0), (-0.72, FY + 0.42, 0.0)])
hold(c, 11.4, 11.8, 'idle_breathe', CG, head=-0.2)
apply(c, 'stalk', (F(11.8) + 1, F(12.9)), ground=CG, path=[(-1.5, 0.45, 0.0), (-2.6, 1.1, 0.0)]); show(c, 12.9, False)
set_rest(c, (COY_FAR[0], COY_FAR[1], 0.0), -0.9); show(c, 14.9)
apply(c, 'walk', (F(14.9) + 1, F(17.4)), ground=CG, path=[(-1.75, 2.3, 0.0)])
apply(c, 'trot', (F(17.4) + 1, F(19.65)), ground=CG, path=[(-1.25, 1.1, 0.0), (-0.85, 0.0, 0.0), COY_DOOR])
apply(c, 'paw_reach', (F(19.65) + 1, F(24.0)), ground=CG, head=0.0, depth=0.30); set_expression(c, 'determined', frame=F(19.7))
apply(c, 'poke_head', (F(24.0) + 1, F(25.9)), ground=CG, target=(0.0, FY + 0.15, -0.1), ramp=0.25)
apply(c, 'walk', (F(25.9) + 1, F(27.8)), ground=CG, path=[(-1.2, 0.2, 0.0), (-2.8, 1.5, 0.0)]); show(c, 27.8, False)
if FULL: exec(open(os.path.join(HERE, 'film_full.py')).read())      # 30.6 s -> 113.6 s
exec(open(os.path.join(HERE, 'film_cam.py')).read())                # beaver-style camera: one shot per narration line
# ---------------------------------------------------------------- cues for the 2D post pass (labels follow their anchor), beats for check_all
LABELS = [('LOOKOUT LAWN', 17.4, 19.0, (0.35, 0.10, 0.02)), ('NURSERY', 29.2, 30.6, (0.62, FY, NF_ + 0.15))] + FULL_LABELS
cues = dict(fps=FPS, end=END_T, labels=[], glides=[(b - g, b + g, round(d, 2)) for b, g, d in GL])
for name, ta, tb, a in LABELS:
    xy = {}
    for f in range(F(ta), min(F(tb), NF) + 1, 2):
        sc.frame_set(f); c_ = w2c(sc, cam, Vector(a() if callable(a) else a)); xy[f] = [round(c_.x * 1080), round((1 - c_.y) * 1920)]
    cues['labels'].append(dict(text=name, t0=ta, t1=tb, xy=xy))
if FULL: cues.update(FULL_CUES())
json.dump(cues, open(os.path.join(OUT, 'cues.json'), 'w'))
beats = [dict(actor='mum', action='dig_forward', f0=F(0.8), f1=F(2.8), subject='mum', target=None, camera=None),
         dict(actor='coyote', action='stalk', f0=F(8.8), f1=F(11.4), subject='coyote', target=None, camera=None),
         dict(actor='mum', action='bite_grass', f0=F(13.0), f1=F(16.9), subject='mum', target=None, camera=None),
         dict(actor='coyote', action='paw_reach', f0=F(19.7), f1=F(23.9), subject='coyote', target=None, camera=None),
         dict(actor='mum', action='dig_forward', f0=F(22.0), f1=F(25.6), subject='mum', target=None, camera=None),
         dict(actor='mum', action='idle_breathe', f0=F(29.3), f1=F(30.6), subject='pup1', target=None, camera=None)]
sc['beats'] = json.dumps(beats)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %d frames %.1f s' % (NF, time.time() - T0))
