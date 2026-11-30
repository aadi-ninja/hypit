# Prairie dogs vs coyotes, Gate 5: the 30 s sample (VO 0.0 -> 30.6 s, "...That's the nursery."), fully animated at 60 fps.
#   blender -b --factory-startup --python build_film.py -- OUT_DIR       -> OUT_DIR/film.blend + OUT_DIR/cues.json
# One continuous camera glide through the approved Gate 4 beat cameras. Every move is animated (no pops):
#   B1 0.0  digs the door + oval home room, pups snuggled          B2 6.2  coyote creeps up through the tall grass
#   B3 12.15 climbs out, bites the stems down ring by ring          B4 17.4 LOOKOUT LAWN: sits up, sees the coyote far away
#   B5 19.0 coyote walks to the door; she dives back in; camera dives below the pups; red eyes peek; family shakes
#   B6 22.0 she digs 3 m down (shaft grows ahead of her, 0-3 m scale); the pups slide down after her
#   B7 29.2 NURSERY
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FULL = '--full' in argv; argv = [a for a in argv if not a.startswith('--')]          # --full: the whole film (113.6 s), else the 30.6 s sample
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
SET.LAWN_STEPS[:] = [0.001, 0.35, 0.7, 1.0, 1.3, 1.6]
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

# ---------------------------------------------------------------- set states over time
def st(t, **kw): SET.state(H, F(t), **kw)
base = dict(ring=True, crater=0.0, dome=0.0)
st(0.0, soil='shallow', grass='lawn0', **base)
LAWN_T = [14.0, 15.2, 16.3, 16.9, 17.3]                  # each bite clears the next ring of tall stems
for i, t in enumerate(LAWN_T): st(t, soil='shallow', grass='lawn%d' % (i + 1), **base)
DIG_T0, DIG_T1 = 22.2, 27.4                                # her trip down the deep tunnel (dig steps keyed below, ahead of her nose)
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
for o in REDEYES: common.vis(o, 1, False); common.vis(o, F(20.55), True)

Y_IN = FY + 0.12                                           # depth of the characters inside the cut tunnels (seen through the face)
def tunnel_floor(x, zc): return (x, Y_IN, zc - 0.13)        # root position on the floor of a 0.15-radius tunnel
Y_P = Y_IN + 0.06                                          # pups sit a little deeper in, facing the camera
HOMEF = lambda x, y: SET.room_floor(SET.R_HOME, x, y); NURF = lambda x, y: SET.room_floor(SET.R_NURSERY, x, y)
PUPS_HOME = [(0.55, -PI / 2), (0.74, -PI / 2 + 0.25), (0.93, -PI / 2 - 0.2)]   # (x, heading) side by side on the home-room floor
for i, (x, h) in enumerate(PUPS_HOME): set_rest(CAST['pup%d' % i], (x, Y_P, HOMEF(x, Y_P)), h)

# --- mum
m = CAST['mum']; set_rest(m, (0.20, Y_IN, HOMEF(0.20, Y_IN)), PI)
if FULL: exec(open(os.path.join(HERE, 'film_intro.py')).read())     # bru3D opening: mum, then the pups, drop onto the grass and pop down the hole
else: apply(m, 'dig_forward', (F(0.0), F(6.2)), ground=HOMEF, target=(0.0, Y_IN, HF), particles=None)
set_expression(m, 'determined', frame=1)
apply(m, 'idle_breathe', (F(6.2) + 1, F(12.2)), ground=HOMEF); set_expression(m, 'calm', frame=F(6.2))
# climb out: in-place walk, then carried up the door tunnel onto the surface
UP = [(0.20, Y_IN, HF), (0.10, Y_IN, HF + 0.01), tunnel_floor(0.03, -0.26), tunnel_floor(0.0, -0.06), (0.02, Y_IN + 0.06, 0.02), (0.12, FY + 0.34, 0.0)]
f0, f1 = F(12.2) + 1, F(13.2); apply(m, 'walk', (f0, f1), ground=const(HF), path=[(0.20 + 0.9, Y_IN, HF)]); repath(m, f0, f1, UP)
set_expression(m, 'determined', frame=F(12.2))
BITES = [((0.45, 0.02), (13.2, 13.6, 14.4)), ((0.98, 0.22), (14.4, 14.8, 15.6)), ((1.22, 0.78), (15.6, 16.0, 16.6)), ((0.72, 1.12), (16.6, 16.9, 17.3))]
for (bx, by), (ta, tb, tc) in BITES:
    apply(m, 'walk', (F(ta) + 1, F(tb)), ground=SURF, path=[(bx, by, 0.0)])
    apply(m, 'bite_grass', (F(tb) + 1, F(tc)), ground=SURF)
apply(m, 'walk', (F(17.3) + 1, F(17.9)), ground=SURF, path=[(0.16, FY + 0.32, 0.0)])
apply(m, 'stand_sentinel', (F(17.9) + 1, F(19.25)), ground=SURF, head=2.2); set_expression(m, 'calm', frame=F(17.4)); set_expression(m, 'scared', frame=F(19.0))
# dive back in (reverse of the climb), then shake with the pups
DOWN = [(0.16, FY + 0.32, 0.0), (0.03, Y_IN + 0.05, 0.02), tunnel_floor(0.0, -0.06), tunnel_floor(0.03, -0.26), (0.10, Y_IN, HF + 0.01), (0.16, Y_IN, HF)]
f0, f1 = F(19.25) + 1, F(20.1); apply(m, 'trot', (f0, f1), ground=const(0.0), path=[(0.16 + 1.0, FY + 0.32, 0.0)]); repath(m, f0, f1, DOWN, head=PI)   # head first down the hole, backs into the room facing the door
apply(m, 'shiver', (F(20.1) + 1, F(22.2)), ground=HOMEF)
# dig down 3 m: carried along the deep tunnel floor, paws churning (dig_forward in place)
DEEP = [(0.16, Y_IN, HF), (0.10, Y_IN, HF + 0.01)] + [tunnel_floor(x, z) for x, z in [(0.0, -0.36), (-0.06, -0.50), (-0.24, -1.05), (-0.14, -1.70), (0.12, -1.94), (0.30, -2.02)]]
f0, f1 = F(22.2) + 1, F(DIG_T1); apply(m, 'dig_forward', (f0, f1), ground=const(HF)); repath(m, f0, f1, DEEP, ease=False, via=1, pitch_max=1.45)
set_expression(m, 'determined', frame=F(22.0))
# dig steps: each new stretch of tunnel opens just ahead of her nose (her trip is linear in time)
from film_util import polyline
_P, _L, _T = polyline(DEEP); L0 = sum(_L[:3]); Lc = sum(math.dist(a, b) for a, b in zip(SET.T_DEEP[:-1], SET.T_DEEP[1:]))
def t_at(s): return DIG_T0 + (DIG_T1 - DIG_T0) * max(0.0, min(1.0, s / _T))
NOSE = 0.30
for i, k in enumerate(SET.DIG_STEPS):
    t_ = DIG_T0 + 0.4 if i == 0 else t_at(L0 + SET.DIG_STEPS[i - 1] * Lc - NOSE)
    st(t_, soil='dig%d' % i, grass='lawn5', ruler=True, straw=False, **base)
st(t_at(L0 + SET.DIG_STEPS[-1] * Lc - NOSE), soil='deep_home', grass='lawn5', ruler=True, straw=False, **base)
st(28.3, soil='deep_home', grass='lawn5', ruler=True, straw=True, **base)
# in the nursery: dig to the far wall, then turn round (through the back of the room) to face the pups
f0, f1 = F(DIG_T1) + 1, F(28.3); apply(m, 'dig_forward', (f0, f1), ground=NURF); repath(m, f0, f1, [DEEP[-1], (0.70, Y_IN, NURF(0.7, Y_IN)), (1.16, Y_IN, NURF(1.16, Y_IN))])
f0, f1 = F(28.3) + 1, F(28.9); apply(m, 'idle_breathe', (f0, f1), ground=NURF); repath(m, f0, f1, [None, (1.12, Y_IN, NURF(1.12, Y_IN))], via=1, blend=36, head=PI, turn_cap=0.12)
apply(m, 'idle_breathe', (F(28.9) + 1, NS), ground=NURF); set_expression(m, 'happy', frame=F(29.0))

# --- pups: snuggled, sleepy, then wake and shake, then slide down the shaft after her into the new nursery
SLIDE_T = [(27.9, 28.9), (28.15, 29.15), (28.4, 29.4)]; NUR_X = [(0.78, -PI / 2 + 0.2), (0.57, -PI / 2), (0.36, -PI / 2 - 0.25)]   # first in goes furthest
for i, (x, h) in enumerate(PUPS_HOME):
    p = CAST['pup%d' % i]
    if not FULL: apply(p, 'idle_breathe', (1, F(6.2)), ground=HOMEF)
    set_expression(p, 'happy', frame=1)
    apply(p, 'sleep', (F(6.2) + 1, F(19.4)), ground=HOMEF); set_expression(p, 'sleepy', frame=F(6.2))
    apply(p, 'shiver', (F(19.4) + 1, F(23.0)), ground=HOMEF); set_expression(p, 'scared', frame=F(19.4))
    ta, tb = SLIDE_T[i]
    apply(p, 'idle_breathe', (F(23.0) + 1, F(ta)), ground=HOMEF); set_expression(p, 'calm', frame=F(24.0))
    path = [None, (x - 0.05, Y_IN, HF), (0.10, Y_IN, HF + 0.01)] + DEEP[2:] + [(NUR_X[i][0] - 0.05, Y_IN, NURF(NUR_X[i][0] - 0.05, Y_IN)), (NUR_X[i][0], Y_P, NURF(NUR_X[i][0], Y_P))]
    f0, f1 = F(ta) + 1, F(tb); apply(p, 'idle_breathe', (f0, f1), ground=HOMEF); repath(p, f0, f1, path); set_expression(p, 'happy', frame=f0)
    apply(p, 'idle_breathe', (f1 + 1, NS), ground=NURF, head=NUR_X[i][1])

# --- coyote: creeps up through the tall grass, slinks off, comes back, walks to the door, shoves its head over the hole
c = CAST['coyote']; set_rest(c, (-2.4, 1.7, 0.0), -0.6); CG = SET.height_fn(0.0, 0.0)
apply(c, 'walk', (F(6.2), F(11.9)), ground=CG, path=[(-1.75, 1.25, 0.0), (-1.05, 0.85, 0.0)]); set_expression(c, 'determined', frame=1)
apply(c, 'idle_breathe', (F(11.9) + 1, F(12.6)), ground=CG)
apply(c, 'walk', (F(12.6) + 1, F(17.6)), ground=CG, path=[(-1.25, 1.5, 0.0), (-1.7, 2.6, 0.0)])
apply(c, 'walk', (F(17.6) + 1, F(19.0)), ground=CG, path=[(-1.45, 2.3, 0.0)])
apply(c, 'trot', (F(19.0) + 1, F(20.45)), ground=CG, path=[(-1.75, 0.45, 0.0), (-1.3, 0.05, 0.0), (-0.45, FY + 0.30, 0.0)])   # side-on at the door, behind the cut face
apply(c, 'poke_head', (F(20.45) + 1, F(24.0) if FULL else NF), ground=CG, target=(0.0, FY + 0.20, 0.0))
for o in [c] + list(c.children_recursive):                  # off stage until it creeps in, and after it leaves the shot (deep dig)
    common.vis(o, 1, False); common.vis(o, F(6.2), True)
if FULL: exec(open(os.path.join(HERE, 'film_full.py')).read())      # 30.6 s -> 113.6 s

# ---------------------------------------------------------------- camera: one continuous glide (hold each beat camera, glide ~0.5 s each side of a cut point)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
def fit(loc, tgt, k): l, t = Vector(loc), Vector(tgt); return tuple(t + (l - t) * k), tgt
CAMS = [  # (t_arrive, t_leave, loc, target, lens)   closer framing (aadi): the animals fill a third to half of the width
    (0.0, 5.7, (0.58, -2.48, 0.42), (0.50, -0.55, -0.42), 32),                    # the den: mum digging, pups beside her
    (6.7, 11.65, (-0.29, -2.74, 1.12), (-0.45, 0.20, -0.10), 30),                 # coyote creeping in the grass + the den
    (12.65, 16.9, (0.81, -1.65, 0.93), (0.80, 0.45, 0.00), 30),                   # biting the lawn
    (17.9, 19.6, (0.15, -2.00, 0.95), (0.10, 0.20, 0.20), 32),                    # lookout: sitting up at the door
    (20.9, 21.6, (0.50, -2.55, 0.05), (0.45, -0.60, -0.18), 32),                  # red eyes at the hole, mum + pups shaking below
    (22.6, 28.6, (0.27, -3.38, -0.60), (0.22, -0.60, -0.95), 32),                 # 3 m dig with the scale bar
    (29.3, 30.3 if FULL else END_T, (0.86, -2.42, -1.65), (0.80, -0.60, -2.12), 32)]                # the nursery
if FULL: CAMS[0:1] = INTRO_CAMS; CAMS += FULL_CAMS
for i, (ta, tl, loc, tgt, lens) in enumerate(CAMS):
    key_cam(cam, F(ta), loc, tgt, lens); key_cam(cam, F(tl), tuple(Vector(tgt) + (Vector(loc) - Vector(tgt)) * 0.97), tgt, lens)   # slow push-in while holding
smooth_keys(cam)
for o in [H['sun']] + list(H['sun'].children_recursive):     # sun off once the camera goes low / underground (no yellow blob behind the coyote)
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in [k for k in fc.keyframe_points if F(20.3) <= k.co.x < F(46.0)][::-1]: fc.keyframe_points.remove(kp)
    common.vis(o, F(20.3), False)
    if FULL: common.vis(o, F(46.0), True)                    # sunshine again after the storm
sc.frame_start, sc.frame_end = 1, NF
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
key_outlines(range(1, NF + 1, 6), px=3.6)

# ---------------------------------------------------------------- cues for the 2D post pass (labels follow their anchor), beats for check_all
LABELS = [('LOOKOUT LAWN', 17.4, 19.0, (0.6, 0.5, 0.02)), ('NURSERY', 29.2, 30.6, (0.62, FY, NF_ + 0.15))]
if FULL: LABELS += FULL_LABELS
cues = dict(fps=FPS, end=END_T, labels=[], glides=[(CAMS[i][1], CAMS[i + 1][0]) for i in range(len(CAMS) - 1)])
for name, ta, tb, a in LABELS:
    xy = {}
    for f in range(F(ta), min(F(tb), NF) + 1, 2):
        sc.frame_set(f); c_ = w2c(sc, cam, Vector(a() if callable(a) else a)); xy[f] = [round(c_.x * 1080), round((1 - c_.y) * 1920)]
    cues['labels'].append(dict(text=name, t0=ta, t1=tb, xy=xy))
if FULL: cues.update(FULL_CUES())
json.dump(cues, open(os.path.join(OUT, 'cues.json'), 'w'))
beats = [dict(actor='mum', action='dig_forward', f0=F(0.0), f1=F(6.2), subject='mum', target=[0.0, Y_IN, HF], camera=None),
         dict(actor='coyote', action='walk', f0=F(6.7), f1=F(11.6), subject='coyote', target=None, camera=None),
         dict(actor='mum', action='bite_grass', f0=F(13.6), f1=F(17.3), subject='mum', target=None, camera=None),
         dict(actor='coyote', action='poke_head', f0=F(20.9), f1=F(21.6), subject='coyote', target=None, camera=None),
         dict(actor='mum', action='dig_forward', f0=F(22.6), f1=F(27.4), subject='mum', target=None, camera=None),
         dict(actor='mum', action='idle_breathe', f0=F(29.3), f1=NF, subject='pup1', target=None, camera=None)]
sc['beats'] = json.dumps(beats)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %d frames %.1f s' % (NF, time.time() - T0))
