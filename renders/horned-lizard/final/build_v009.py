# Texas horned lizard vs hawk, v008 = v007 + glitch fixes (aadi: 'weird cuts'): no wingbeats through the lens in the lock (2.9-3.9 s),
#   the size hand's outline at a constant thickness (no blob at 7.4 / 9.05 s), the landing approach rerouted behind her (30.6 s),
#   the carry lens pulled back (56.2 s), and every rotation_euler curve unwrapped (no 360-degree flip on a 60 fps in-between frame, 44.28 s).
# Texas horned lizard vs hawk, v007 (aadi's v006 notes, 4 points), built on v006. Rendered at 60 fps by time remap (every 60 fps frame is a real in-between).
#  v007-1 fewer SFX (only meaningful ones; post lines up each sample's hit with its event)
#  v007-2 'darts under a bush, flattens, freezes': the lens is close on HER
#  v007-3 hawk speech bubbles (post): 'wtf dude' on the hit, 'smells like ass' on 'nasty and unpleasant' (hface anchor from 65.9 s, smoothed)
#  v007-4 no frozen stretches: the puff (she kicks and swings in its beak, it bobs and tosses, the lens arcs) and the carry (wingbeats in the glide,
#         her legs struggle, the lens follows the flier loosely so it bobs in frame and arcs round)
#   blender -b --factory-startup --python build_v007.py -- OUT_DIR    -> OUT_DIR/film.blend, film_meta.json, anchors.json, sfx_events.json
#  1 open: the hawk FLIES in the sky (circling over her); the lens pushes in on its face, then cranes over and round BEHIND its back (looking down at her) for the lock
#  2 "much harder to eat": a thought bubble (post) shows the chomp-OUCH-spit moment (tease pass, solid hawk); its eyes bulge in 3D
#  3 no cuts, no flash: every beat glides into the next (>= 0.6 s), slow pushes + side drift; the opening dive is one continuous move
#  4 the hand pops on "smaller"; every beat drifts (no still frames); arrow anchors are smoothed
#  5 hawk scale 0.8; R5 legs (yellow shank attached, flat toes when standing)
#  6 ONE swoop, ONE landing: after the miss it circles in the air and lands once, on "The hawk lands"
#  7 the puff stays side on; post draws throat vs body width brackets + a red X; the spit waits until "throat" ends (52.05 s)
#  8 the veins: pure glide, heavy smoothing; the jet happens IN THE AIR (talons), a STRAIGHT stream; it lets go on "lets go of her"
import bpy, sys, os, math, json, time
os.environ['LOOK_B'] = '1'; os.environ['HAWK_R5'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); PI = math.pi; FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion, anim, look_b, rigbase
motion.FPS = FPS
from motion import apply, set_rest
from rigbase import set_expression
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
import set as S
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-30)); sc.collection.objects.link(so)
sky.build('world')
W = S.build(); G = W['ground']; AX, AY = W['ANTS']; BX, BY = W['BUSH']; GX, GY = W['GRASS_HIDE']; SUNP = Vector(W['SUN'])
bx, by, bz = W['branch']; BR = Vector((bx, by, bz + chars.PERCH_H))
print('SET built %.1f s' % (time.time() - T0), flush=True)
VO_END = 79.5; NF = round(VO_END * FPS) + 1
_RIP = common.toon('ripple', '#e9f6fd', emit=True); _PX, _PY, _PW, _PD = W['PUDDLE']
for k, (ox, oy, ph) in enumerate(((-0.10, 0.03, 0.0), (0.08, -0.05, 0.9), (0.02, 0.07, 1.7))):
    rg = common.prim('torus', 'puddle_ripple', (_PX + ox, _PY + oy, 0.0122), (1, 1, 1), _RIP, major_radius=1.0, minor_radius=0.012, major_segments=40, minor_segments=4); rg['kind'] = 'water'
    for f in range(1, NF + 1, 6):
        u = (((f - 1) / FPS + ph) % 2.6) / 2.6; r = 0.012 + 0.11 * u
        rg.scale = (r, r * _PD / _PW, max(0.02, 1.0 - u) * 0.5); rg.keyframe_insert('scale', frame=f)
def F(t): return int(round(t * FPS)) + 1
EVENTS = [(0.05, 'screech')]
liz = chars.lizard('lizard'); hk = chars.hawk('hawk')
HS = 0.8; HZ = 0.195 * HS                                          # note 5: a smaller hawk
for o in [liz] + list(liz.children_recursive): o['kind'] = o.get('kind', 'char')
look_b.apply(roots=('hawk_root',), cool=(0.88, 0.92, 1.08), inner=0.9, smooth_skip=('_talon', '_claw', '_beak'))   # as the env r1 stills
hk.scale = tuple(v * HS for v in hk.scale)
import bird; P = bird.parts(hk); JAW = bpy.data.objects['hawk_jaw']
def jaw(f, a): JAW.rotation_euler[1] = a; JAW.keyframe_insert('rotation_euler', index=1, frame=f)
jaw(1, 0.0)

# ---------------------------------------------------------------- LIZARD (part 1)
L0 = (-0.62, -0.30, 0.0); TRAIL = (-0.80, -0.10, 0.0)
set_rest(liz, L0, 2.37)
def run(plan):
    for t0, t1, act, kw in plan: apply(liz, act, (F(t0), F(t1) - 1), ground=G, **kw)
run([(0.0, 15.60, 'idle_breathe', dict(target=(-0.9, 0.0, 0.0))),
     (15.60, 17.25, 'walk', dict(path=[(-0.70, -0.20, 0.0), TRAIL])),
     (17.25, 25.50, 'idle_breathe', dict(target=(-0.80, 0.10, 0.0))),
     (25.50, 26.90, 'trot', dict(path=[(BX + 0.12, BY - 0.40, 0.0), (BX + 0.03, BY - 0.26, 0.0)])),
     (26.90, 35.00, 'idle_breathe', {})])
EVENTS += [(15.7, 'scurry'), (25.55, 'scurry')]
TG = next(o for o in liz.children_recursive if '_tongue' in o.name)
# v005 fix: the tongue sat at her root (inside her belly) since v001 -- seat it in her mouth, along the head, tipped a little down
bpy.context.view_layer.update(); _hb = liz.pose.bones['head']; _m = liz.matrix_world @ _hb.matrix
TG.matrix_world = Matrix.Translation(_m @ Vector((0, _hb.length * 0.92, -0.004 / liz.scale.x))) @ (_m.to_3x3().normalized() @ Matrix.Rotation(PI / 2, 3, 'Z') @ Matrix.Rotation(0.15, 3, 'Y')).to_4x4()
TG.scale = (0.05, 1.0, 1.0)
ANT_ME = bpy.data.meshes.get('ant_b')
LICKS = []
for k in range(5):                                             # each flick: out 2 f, held 5 f, back in 2 f
    t = 17.45 + k * 0.62; f = F(t); chars.lizard_tongue(liz, f, 0.0); chars.lizard_tongue(liz, f + 2, 1.5); chars.lizard_tongue(liz, f + 7, 1.5); chars.lizard_tongue(liz, f + 9, 0.0)
    LICKS.append(f)
set_expression(liz, 'calm', frame=1); set_expression(liz, 'scared', frame=F(2.3)); set_expression(liz, 'calm', frame=F(6.0))
set_expression(liz, 'happy', frame=F(17.3)); set_expression(liz, 'calm', frame=F(19.0))
for tb in (21.45, 21.95):                                      # note 5: a blink once she has melted into the dirt
    set_expression(liz, 'calm', frame=F(tb) - 1); set_expression(liz, 'sleepy', frame=F(tb) + 2); set_expression(liz, 'calm', frame=F(tb) + 5)
set_expression(liz, 'scared', frame=F(24.6))
chars.set_flat(liz, 0.0, frame=F(27.05)); chars.set_flat(liz, 1.0, frame=F(27.5)); chars.set_flat(liz, 1.0, frame=F(34.6)); chars.set_flat(liz, 0.0, frame=F(35.0))
chars.set_puff(liz, 0.0, frame=1)
# note 3: a simple cartoon human hand flat on the sand beside her, for size (adult hand ~19 cm; she is ~10 cm)
SKIN = common.toon('hand_skin', '#f4c9a3'); NAIL = common.toon('hand_nail', '#fbe3d3')
hp = [('ell', (0.0, 0.0, 0.0), (0.050, 0.044, 0.014))]
for i, (fy, L) in enumerate(((-0.031, 0.060), (-0.011, 0.075), (0.010, 0.080), (0.030, 0.068))):
    hp.append(('cap', (0.035, fy, 0.004), (0.035 + L, fy * 1.25, 0.0), 0.0095))
hp.append(('cap', (-0.010, -0.040, 0.002), (0.040, -0.082, 0.0), 0.011))
HAND = rigbase.blob_mesh('size_hand', hp, 0.003, sc.collection); HAND.data.materials.clear(); HAND.data.materials.append(SKIN); common.outline(HAND, 0.0022)
for p_ in HAND.data.polygons: p_.use_smooth = True
HAND['kind'] = 'fx'
HL0 = Vector((L0[0] + 0.155, L0[1] + 0.02, 0.012)); HAND.location = HL0; HAND.rotation_euler = (0, 0, PI / 2 + 0.15)
for f_, s_ in ((1, 0.0), (F(7.40), 0.0), (F(7.62), 1.10), (F(7.76), 1.0), (F(8.85), 1.0), (F(9.10), 0.0)):   # note 4: on "smaller" (7.46)
    HAND.scale = (1.25 * s_ + 1e-4,) * 3; HAND.keyframe_insert('scale', frame=f_)   # her rig is ~16 cm nose to tail: a big hand so 'smaller than your hand' reads
EVENTS += [(7.43, 'pop')]
print('lizard part 1 %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- LIZARD (part 2: "one day", the pale sand)
P1 = (0.30, -0.22, 0.0); P2 = (0.98, -0.08, 0.0)
set_rest(liz, P1, 0.2)
apply(liz, 'walk', (F(35.0), F(41.2) - 1), ground=G, path=[(0.62, -0.17, 0.0), P2])
apply(liz, 'idle_breathe', (F(41.2), F(53.9) - 1), ground=G, target=(1.4, -0.08, 0.0))
set_expression(liz, 'calm', frame=F(35.0)); set_expression(liz, 'scared', frame=F(42.2)); set_expression(liz, 'determined', frame=F(46.1))
chars.set_puff(liz, 0.0, frame=F(46.2)); chars.set_puff(liz, 1.0, frame=F(47.6))
EVENTS += [(46.35, 'gulp'), (47.3, 'puff')]

# ---------------------------------------------------------------- HAWK flight (with banking)
def fly_b(f0, f1, keys, ctrl, heading0=0.0, state=None, bank=0.55):
    """anim.fly + roll into turns (note 6/10: it must bank and glide through space, not flap in place)"""
    st = state or dict(phase=0.0, heading=heading0, roll=0.0)
    hd = st['heading']; ph = st['phase']; rl = st.get('roll', 0.0)
    for f in range(f0, f1 + 1):
        c = dict(amp=0.0, rate=3.2, spread=1.0, legs=0.0, grip=0.0, look=(0.0, 0.0), fan=0.5, pitch=0.0)
        c.update(ctrl(f) or {})
        p = anim.catmull(keys, f); v = (anim.catmull(keys, f + 1) - anim.catmull(keys, f - 1)) * 0.5 * FPS
        tb = (f - 1) / FPS; vk = 1 - common.sm((tb - 57.2) / 0.5) * (1 - common.sm((tb - 63.4) / 0.5))
        p = p + Vector((0, 0, 0.014 * c['amp'] * vk * math.sin(2 * PI * ph - 0.6)))          # v007-4: it rises on each downstroke (flight never looks pasted)
        want = c['heading'] if 'heading' in c else (math.atan2(v.y, v.x) if v.xy.length > 0.15 else hd)
        dh = (want - hd + PI) % (2 * PI) - PI; step = max(-0.12, min(0.12, dh * 0.25)); hd += step
        tgt = 0.0 if ('heading' in c or v.xy.length < 0.4) else max(-0.75, min(0.75, -step * FPS * bank * 0.25))
        rl += (tgt - rl) * 0.15
        pit = (-math.atan2(v.z, max(v.xy.length, 0.3)) * 0.8 if v.length > 0.3 else 0.0) + c['pitch']
        ph += c['rate'] / FPS
        chars.hawk_pose(hk, f, tuple(p), heading=hd, pitch=pit, flap=ph, amp=c['amp'], spread=c['spread'], legs=c['legs'], grip=c['grip'], look=c['look'], fan=c['fan'],
                        roll=rl + c.get('roll', 0.0))
    st.update(phase=ph, heading=hd, roll=rl); return st
dirL = (Vector(L0) - BR).xy.normalized(); H0 = math.atan2(dirL.y, dirL.x)
# note 1/6: it never sits on the tree. It circles high over her from frame 1 (flying), dives once at 23 s, misses, circles in the air, lands ONCE on "The hawk lands".
OC = Vector((-0.70, -0.18, 0.0)); ORAD, OZ, OW = 0.95, 1.55, 0.55
OTH0 = -PI / 2 - OW * 23.0                                           # at 23.0 s it is due south of her, heading east, into the dive
def orbit_p(t): th = OTH0 + OW * t; return Vector((OC.x + ORAD * math.cos(th), OC.y + ORAD * math.sin(th), OZ + 0.07 * math.sin(0.4 * t)))
TA5 = 5.5; _h5 = OTH0 + OW * TA5 + PI / 2; H5 = Vector((math.cos(_h5), math.sin(_h5), 0.0))
S0 = orbit_p(TA5) - H5 * 2.4 + Vector((0, 0, 0.12))                 # 0-5.5 s: a straight glide in, tangent into the circle (she is ahead-left of it)
def fly_p(t): return S0.lerp(orbit_p(TA5), t / TA5) if t < TA5 else orbit_p(t)
def her_xy(t): return Vector(L0[:2]) if t < 16.0 else Vector(TRAIL[:2])
HL = Vector((-0.92, -0.02, HZ)); HP = Vector((1.24, -0.07, HZ)); HP2 = Vector((1.12, -0.08, HZ))
KEYS = [(t_ / 2.0, fly_p(t_ / 2.0)) for t_ in range(0, 47)] + [
        (23.8, Vector((-0.15, -0.92, 1.30))), (24.5, Vector((-0.10, -0.38, 0.85))), (25.10, Vector((-0.66, -0.16, 0.30))),
        (25.55, Vector((-0.86, -0.06, 0.22))), (26.05, Vector((-0.60, 0.25, 0.55))), (26.70, Vector((-0.25, 0.10, 0.75))),
        (27.6, Vector((-0.15, -0.50, 0.90))), (28.6, Vector((-0.75, -0.88, 1.05))), (29.6, Vector((-1.60, -0.20, 1.05))),
        (30.35, Vector((-1.50, 0.38, 0.72))), (30.85, Vector((-1.15, 0.22, 0.40))), (31.20, HL), (34.50, HL),   # v008: comes in BEHIND her (clear of the lens); v009: the (34.50, HL) hold key is back (v008 lost it -> it floated up)
        (34.90, HL + Vector((0.25, -0.05, 0.45))), (35.40, Vector((0.10, 0.25, 1.80))),
        (36.10, Vector((0.85, 0.55, 2.00))), (37.40, Vector((1.35, 0.40, 1.70))), (38.60, Vector((1.65, -0.20, 1.60))),
        (39.80, Vector((1.20, -0.60, 1.50))), (41.00, Vector((0.60, -0.30, 1.40))), (42.20, Vector((0.95, 0.30, 1.20))),
        (43.10, Vector((1.55, 0.20, 0.60))), (43.60, Vector((1.38, -0.04, 0.26 * HS + 0.05))), (43.95, HP), (44.10, HP), (44.70, HP2), (52.40, HP2)]
GRIP_T = 53.9; REL_T = 73.30
def wrap(a): return (a + PI) % (2 * PI) - PI
def ctrl(t):
    if t < 23.0:                                                # circling: soaring glide with a few wingbeats, head turned down to her
        p = fly_p(t); hd = OTH0 + OW * t + PI / 2 if t >= TA5 else _h5; dv = her_xy(t) - p.xy
        yaw = max(-1.1, min(1.1, wrap(math.atan2(dv.y, dv.x) - hd)))
        burst = 0.55 if t >= TA5 and 3.0 <= (t % 5.5) < 4.3 else 0.06   # v008: no beats in the lock (the lens sits over its back)              # glides through the opening crane (wings still), beats after
        return dict(amp=burst, rate=3.0, spread=1.0, legs=0.0, fan=0.55, look=(yaw * (0.35 if t < 0.9 else 1.0), 0.55), roll=-0.22)
    if t < 24.5: return dict(amp=0.0, spread=0.85, fan=0.5, look=(0.0, 0.6))                                    # the dive (glide)
    if t < 25.6: return dict(amp=0.0, spread=0.7, legs=min(2.0, (t - 24.5) / 0.6 * 2.0), grip=0.0, fan=0.9, pitch=0.2, look=(0.0, 0.4))
    if t < 26.4: return dict(amp=0.9, rate=4.0, spread=1.0, legs=max(0.0, 2.0 - (t - 25.6) * 2.5), fan=0.8)   # missed: climbs away
    if t < 30.6: return dict(amp=0.35 if (t % 2.4) < 0.8 else 0.05, rate=3.4, spread=1.0, fan=0.6, look=(0.6 * math.sin(t * 1.3), 0.6))   # circles, searching
    if t < 31.2: return dict(amp=0.7, rate=4.0, spread=1.0, legs=1.6, grip=0.2, fan=1.0, pitch=-0.45)                         # flares: "The hawk lands" (ONE landing)
    if t < 34.5:
        k = min(1.0, (t - 31.2) / 0.35); kk = min(1.0, (t - 31.2) / 0.25)
        return dict(amp=0.0, spread=1.0 - k, legs=1.6 - 0.6 * kk, pitch=-0.45 * (1 - kk), grip=0.08, heading=2.45, look=(0.75 * math.sin((t - 31.6) * 1.9), 0.3), fan=0.4)
    if t < 35.3: return dict(amp=0.9, rate=3.8, spread=1.0, legs=max(0.0, 1.0 - (t - 34.5) / 0.4), fan=0.6)
    if t < 43.1: return dict(amp=0.12 if t < 36.5 else 0.0, rate=2.6, spread=1.0, fan=0.5, look=(0.0, 0.55))
    if t < 43.95: return dict(amp=0.6 if t > 43.6 else 0.0, rate=4.0, spread=1.0 if t > 43.4 else 0.8, legs=1.6, grip=0.1, fan=1.0, pitch=-0.45 if t > 43.6 else 0.15)
    if t < 44.3: k = (t - 43.95) / 0.35; return dict(amp=0.0, spread=1.0 - k, legs=1.6 - 0.6 * min(1.0, k * 1.4), pitch=-0.45 * (1 - min(1.0, k * 1.4)), grip=0.08, fan=0.6, heading=PI)
    return dict(amp=0.0, spread=0.0, legs=1.0, grip=0.08, heading=PI, fan=0.4)   # 44.3 on: re-keyed by the swallow block
st = fly_b(1, F(52.4), [(F(t), tuple(p)) for t, p in KEYS], lambda f: ctrl((f - 1) / FPS), heading0=_h5)
# v009 (aadi: "the hawk is levitating" 31.2-34.7 s): plant both feet on the terrain every frame of the landed stretch
def _ank_clear(f):
    sc.frame_set(f); al, ar = P['ankL'].matrix_world.translation, P['ankR'].matrix_world.translation
    return min(al.z - G(al.x, al.y), ar.z - G(ar.x, ar.y))
_fp0 = F(31.45); sc.frame_set(_fp0); _rel0 = min(P['ankL'].matrix_world.translation.z, P['ankR'].matrix_world.translation.z) - hk.matrix_world.translation.z
CLEAR = HZ + _rel0                                               # ankle height above flat ground when the root stands at HZ
_pl = []
for f in range(F(31.30), F(34.50) + 1):
    d = _ank_clear(f) - CLEAR
    hk.location.z -= d; hk.keyframe_insert('location', index=2, frame=f); _pl.append(round(d, 4))
print('FOOTPLANT %d frames, ankle clearance %.4f, corrections min %.4f max %.4f, after: %s' % (len(_pl), CLEAR, min(_pl), max(_pl),
      [round(_ank_clear(f) - CLEAR, 4) for f in range(F(31.30), F(34.50) + 1, 15)]), flush=True)
chars.hawk_expression(hk, 'determined', frame=1); chars.hawk_expression(hk, 'determined', frame=F(44.0))
EVENTS += [(4.0, 'wings'), (9.6, 'wings'), (23.0, 'swoop'), (25.6, 'wings'), (28.8, 'wings'), (30.65, 'wings'), (31.2, 'land_soft'),
           (34.55, 'wings'), (43.15, 'swoop'), (43.7, 'wings'), (43.95, 'land_soft')]
print('hawk part 1 %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- note 7: the swallow (head into the beak, glass head, puff, spit)
def gape_w(): return JAW.matrix_world @ Vector((0.014, 0.0, 0.002))
def head_w(f):
    sc.frame_set(f); return (liz.matrix_world @ liz.pose.bones['head'].matrix @ Vector((0, liz.pose.bones['head'].length * 0.55, 0)))
fs_ = F(45.0); HT = head_w(fs_)
PB = [0.0]
def swallow_pose(f, loc, k, jw=0.0, wob=0.0, pb=None):
    pb = PB[0] if pb is None else pb
    chars.hawk_pose(hk, f, tuple(loc), heading=PI, pitch=pb * min(1.0, k / max(KSW_[0], 1e-3)), flap=0.0, amp=0.0, spread=0.0, legs=1.0, grip=0.4, look=(wob, k), fan=0.4)
KSW_ = [1.0]
# solve (body lean, neck bend): the gape must come down onto her head; then slide the hawk so the gape sits on it
best = None
for pb10 in range(2, 11):
    for k10 in range(4, 21, 2):
        pb, k = pb10 / 10, k10 / 10; KSW_[0] = k; swallow_pose(fs_, HP2, k, pb=pb); sc.frame_set(fs_); g = gape_w()
        loc = Vector((HP2.x + HT.x - g.x, HP2.y + HT.y - g.y, HP2.z))
        e = abs(g.z - HT.z) + 0.3 * max(0.0, (HP2 - loc).length - 0.12)
        if best is None or e < best[0]: best = (e, pb, k, loc)
_, PBS, KSW, LSW = best; PB[0] = PBS; KSW_[0] = KSW
swallow_pose(fs_, LSW, KSW); sc.frame_set(fs_); KS = ((gape_w() - HT).length, KSW)
print('swallow solve: lean %.2f neck %.2f  hawk at %s  gape-head error %.4f m' % (PBS, KSW, tuple(round(x, 3) for x in LSW), KS[0]), flush=True)
TA, TS, TL, TSP = 44.30, 44.70, 45.25, 52.05   # note 7: the spit waits until "throat" has been said (ends 52.00)                    # approach, snap (beak on her head), lift her up head-first, spit
HOLD = HP2 + Vector((0.03, 0.0, 0.0))
def hold_pose(f, t, wob=0.0, lk=0.12, pb=0.10, loc=None):
    l_ = Vector(loc or HOLD); live = common.sm((t - TL) / 0.4) * (1 - common.sm((t - 52.3) / 0.4))   # v007-4: it bobs and sways while it struggles with her
    l_ = l_ + Vector((0.004 * math.sin(t * 4.4), 0.0, 0.005 * math.sin(t * 8.2))) * live
    chars.hawk_pose(hk, f, tuple(l_), heading=PI + 0.07 * math.sin(t * 1.9) * live, pitch=pb + 0.05 * math.sin(t * 4.1) * live, flap=0.0, amp=0.0, spread=0.0,
                    legs=1.0, grip=0.4, look=(wob, lk), fan=0.4 + 0.3 * math.sin(t * 6.0) * live)
for f in range(F(TA), F(52.4) + 1):
    t = (f - 1) / FPS
    if t < TS: u = common.sm((t - TA) / (TS - TA)); swallow_pose(f, HP2.lerp(LSW, u), KSW * u)
    elif t < TL:                                                # lifts her off the sand, head-first in its beak
        u = common.sm((t - TS) / (TL - TS)); hold_pose(f, t, lk=KSW + (0.12 - KSW) * u, pb=PBS + (0.10 - PBS) * u, loc=LSW.lerp(HOLD, u))
    elif t < TSP:                                               # gulping at her: head tosses up to work her down, then wedged
        toss = max(0.0, math.sin((t - TL) * 4.2)) ** 2
        rc = math.sin(PI * min(1.0, max(0.0, (t - 51.80) / 0.30)))           # the chomp hurts: it jerks its head back
        hold_pose(f, t, wob=0.10 * math.sin((t - TL) * 7.0) * (1.0 if t > 46.2 else 0.5) * (1 - rc), lk=0.12 - 0.30 * toss * (1 - rc) - 0.35 * rc, pb=0.10 - 0.15 * rc)
    else:                                                       # spit: head flicks forward-down, then it stands cocking its head (too wide)
        u = common.sm((t - TSP) / 0.30); k = min(1.0, (t - TSP - 0.3) / 1.2) if t > TSP + 0.3 else 0.0
        hold_pose(f, t, wob=0.45 * math.sin((t - TSP - 0.4) * 2.4) * k, lk=0.12 + 0.35 * u * (1 - k) + 0.3 * k, pb=0.10 + 0.2 * u * (1 - k))
for t_, a_ in ((TA, 0.0), (44.58, 0.70), (TS, 0.55), (46.2, 0.55), (47.6, 0.95), (48.2, 0.86), (48.6, 0.97), (49.2, 0.86), (49.6, 0.98), (50.2, 0.86), (50.6, 0.97), (51.2, 0.88),
             (51.55, 0.98), (51.80, 0.74), (TSP - 0.05, 1.02), (TSP + 0.10, 1.25), (TSP + 0.6, 0.0)):   # 51.8: it CHOMPS on her spikes -> OUCH -> spits
    jaw(F(t_), a_)
jaw(F(TA) - 1, 0.0)
# her: on the sand until the snap, then hanging head-first from the beak (snout in its gape), puffing; spat out, she drops
M0_ = motion.info(liz)
def kick(ln, t, amp):                                            # v007-4: her legs paddle (each leg its own phase)
    ph = {0: 0.0, 1: 2.1, 2: 4.2, 3: 1.0}.get(sorted(M0_['legs']).index(ln) if ln in M0_['legs'] else 0, 0.0)
    return Vector((0.5 * math.sin(t * 11.0 + ph), 0.35 * math.cos(t * 9.0 + ph), math.sin(t * 11.0 + ph))) * amp
def key_liz_full(f, loc, rot, droop=0.012, kk=0.0):
    liz.location = loc; liz.rotation_euler = rot; liz.keyframe_insert('location', frame=f); liz.keyframe_insert('rotation_euler', frame=f)
    R = Euler(rot).to_matrix(); t_ = (f - 1) / FPS
    for ln, rest in M0_['legs'].items():
        ik = M0_['ikobj'][ln]; ik.location = Vector(loc) + R @ (Vector(rest) * M0_['s'] + kick(ln, t_, kk)) + Vector((0, 0, -droop)); ik.keyframe_insert('location', frame=f)
sc.frame_set(F(TS)); G0 = Vector(liz.location); H0L = liz.rotation_euler.z
SNOUT = Vector(liz.data.bones['head'].tail_local) * liz.scale.x
ELEV = 1.20
def attach(f, el, yw=0.0, rl=0.0):
    sc.frame_set(f); tgt = JAW.matrix_world @ Vector((0.004, 0.0, 0.003)); rot = (rl, -el, H0L + yw)
    return tgt - Euler(rot).to_matrix() @ SNOUT, rot
for f in range(F(TS), F(TSP) + 1):                              # v007-4: she swings and twists from its beak and kicks (never hangs still)
    t = (f - 1) / FPS; u = common.sm((t - TS) / 0.35); el = ELEV * u + 0.09 * math.sin(t * 5.0) * u
    yw = (0.16 * math.sin(t * 3.3) + 0.05 * math.sin(t * 8.1)) * u; rl = 0.12 * math.sin(t * 2.6 + 0.8) * u
    la, ra = attach(f, el, yw, rl); key_liz_full(f, G0.lerp(la, u), (rl, -el, H0L + yw), droop=0.004 + 0.02 * u, kk=0.010 * u)
la, ra = attach(F(TSP), ELEV); v0 = Vector((-0.55, 0.0, 0.35)); fl_ = None
for k in range(1, 40):                                         # spat out: flies a little, falls, lands flat on the sand
    f = F(TSP) + k; tt = k / FPS; p_ = la + v0 * tt + Vector((0, 0, -4.9 * tt * tt)); el = ELEV * max(0.0, 1.0 - tt / 0.30)
    gz = G(p_.x, p_.y)
    if p_.z <= gz and tt > 0.1: fl_ = f; break
    key_liz_full(f, (p_.x, p_.y, max(p_.z, gz)), (0.0, -el, H0L), droop=0.02)
fl_ = fl_ or F(TSP) + 15; LANDS = Vector((p_.x, p_.y, G(p_.x, p_.y)))
for f in range(fl_, F(GRIP_T)):
    key_liz_full(f, LANDS, (0.0, 0.0, H0L), droop=0.0)
EVENTS += [((fl_ - 1) / FPS, 'thud')]
print('swallow: lifted head-first, spat out, lands at %s' % (tuple(round(x, 3) for x in LANDS),), flush=True)
chars.hawk_expression(hk, 'scared', frame=F(47.6)); chars.hawk_expression(hk, 'determined', frame=F(52.4))
EVENTS += [(44.6, 'snap'), (51.80, 'snap'), (51.84, 'ouch'), (TSP, 'spit'), (45.3, 'wings')]
for e_ in [o for o in P['neck'].children if o.name.startswith('hawk_eye')]:        # note 2: the cactus bite -- its eyes bulge
    s0 = tuple(e_.scale)
    for f_, k_ in ((1, 1.0), (F(51.78), 1.0), (F(51.90), 1.45), (F(52.45), 1.35), (F(52.85), 1.0)):
        e_.scale = tuple(v * k_ for v in s0); e_.keyframe_insert('scale', frame=f_)
    e_.scale = s0
# glass head + beak (note 7: only the head and beak; the body stays as it is)
def ghost_mats(objs, f_in, f_out, mask_fn=None, rim=(0.45, 0.80, 1.0), amt=0.92, tag='ghost'):
    """copy each object's materials into see-through versions; mix keyed f_in..f_out. mask_fn(obj) -> None (whole object) or attribute name"""
    mixes = []
    for o in objs:
        for ms in o.material_slots:
            m = ms.material
            if not m or m.name.startswith(tag + '_'): continue
            m2 = m.copy(); m2.name = tag + '_' + o.name + '_' + m.name; ms.material = m2
            try: m2.surface_render_method = 'DITHERED'
            except Exception: pass
            nt = m2.node_tree; N = nt.nodes; Lk = nt.links; out = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
            if not out or not out.inputs['Surface'].links: continue
            src = out.inputs['Surface'].links[0].from_socket; tr = N.new('ShaderNodeBsdfTransparent')
            if m.name == 'ink' or m.name.startswith('ink'): glass = tr.outputs[0]                       # the ink hull just vanishes
            else:
                lw_ = N.new('ShaderNodeLayerWeight'); lw_.inputs[0].default_value = 0.35
                em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = rim + (1,); em.inputs[1].default_value = 1.6
                rm = N.new('ShaderNodeMixShader'); Lk.new(lw_.outputs['Facing'], rm.inputs[0]); Lk.new(tr.outputs[0], rm.inputs[1]); Lk.new(em.outputs[0], rm.inputs[2]); glass = rm.outputs[0]
            mx = N.new('ShaderNodeMixShader'); Lk.new(src, mx.inputs[1]); Lk.new(glass, mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs['Surface'])
            val = N.new('ShaderNodeValue'); val.name = tag
            an = mask_fn(o) if mask_fn else None
            if an:
                at = N.new('ShaderNodeAttribute'); at.attribute_name = an; mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
                Lk.new(val.outputs[0], mul.inputs[0]); Lk.new(at.outputs['Fac'], mul.inputs[1]); Lk.new(mul.outputs[0], mx.inputs[0])
            else: Lk.new(val.outputs[0], mx.inputs[0])
            mixes.append(val)
    for val in mixes:
        for f_, v in ((1, 0.0), (f_in, 0.0), (f_in + 12, amt), (f_out - 10, amt), (f_out, 0.0)):
            val.outputs[0].default_value = v; val.outputs[0].keyframe_insert('default_value', frame=f_)
    return mixes
HKHEAD = [o for o in P['neck'].children_recursive if o.type == 'MESH' and not any(s_ in o.name for s_ in ('_eye', '_pupil', '_hl'))]
GH_HK = ghost_mats(HKHEAD, F(44.45), F(TSP + 0.6), rim=(0.55, 0.85, 1.0))
print('hawk glass head: %d objects, %d materials' % (len(HKHEAD), len(GH_HK)), flush=True)

# ---------------------------------------------------------------- note 10: the grab, then a real carrying flight
def ankles(f):
    sc.frame_set(f); return (P['ankL'].matrix_world.translation + P['ankR'].matrix_world.translation) / 2
def hover_pose(f, loc, hd, legs, grip, amp=0.85, look=(0.0, 0.6), pitch=-0.55, ph=None, roll=0.0):
    chars.hawk_pose(hk, f, tuple(loc), heading=hd, pitch=pitch, flap=ph, amp=amp, spread=1.0, legs=legs, grip=grip, look=look, fan=0.9, roll=roll)
liz_at = LANDS.copy(); liz_hd = H0L
phase = st['phase']; f0 = F(52.4); fg = F(GRIP_T); fr = F(REL_T)
UP = Vector((HP2.x - 0.05, HP2.y, 0.42)); OVER = Vector((liz_at.x + 0.01, liz_at.y, 0.0))
for f in range(f0, fg + 1):
    u = (f - f0) / (fg - f0); phase += 4.2 / FPS
    pos = HP2.lerp(UP, min(1.0, math.sqrt(max(u, 0.0) / 0.6))) if u < 0.6 else UP.lerp(Vector((OVER.x, OVER.y, 0.30)), (u - 0.6) / 0.4)
    hover_pose(f, pos, PI, legs=1.0 + min(1.0, u * 1.4), grip=0.0, amp=0.2 + 0.7 * min(1.0, u * 1.3), look=(0.0, 0.7), pitch=-0.4 - 0.2 * u, ph=phase)
hover_pose(fg, (OVER.x, OVER.y, 0.30), PI, legs=1.7, grip=1.0, ph=phase)
for _ in range(3):
    a = ankles(fg); pos = Vector((OVER.x, OVER.y, 0.30)) + Vector((liz_at.x - a.x, liz_at.y - a.y, (liz_at.z + 0.055) - a.z))
    OVER = Vector((pos.x, pos.y, 0.0)); hover_pose(fg, pos, PI, legs=1.7, grip=1.0, ph=phase)
GP = pos.copy()
EVENTS += [(GRIP_T, 'grab'), (52.45, 'wings')]
REL = Vector((GX - 0.30, GY - 0.10, 0.50))                       # lets go over the grass edge
# note 8 (v006): NO landing in the carry. It flies her round the set in one slow loop; on the jet it is still in the air,
# legs swung forward, head bent down to her; her stream goes STRAIGHT up into its face; it lets go of her on "lets go of her".
CARRY = [(GRIP_T, GP), (GRIP_T + 1.2, GP + Vector((0.10, 0.05, 0.35))), (56.6, Vector((1.50, 0.70, 0.95))), (58.8, Vector((1.15, 1.25, 1.05))),
         (61.0, Vector((0.70, 1.40, 1.05))), (63.0, Vector((0.32, 1.15, 0.95))), (65.0, Vector((0.22, 0.70, 0.90))), (67.0, Vector((0.45, 0.28, 0.85))),
         (69.0, Vector((1.00, 0.10, 0.80))), (71.0, Vector((1.50, 0.22, 0.72))), (72.6, Vector((1.80, 0.10, 0.58))), (REL_T, REL)]
J0, J1 = 63.95, 66.4
def jw(t): return common.sm((t - (J0 - 0.6)) / 0.45) * (1 - common.sm((t - (J1 + 0.5)) / 0.5))
JP = dict(legs=1.7, pitch=1.2, wl=0.0)   # v009: wl 0 -- she stays in its talons through the jet (aadi: legs not gripping her)
def shake(t):                                                   # starts once the jet has landed, so the face holds still for it
    if t < 66.9: return 0.0
    k = min(1.0, (t - 66.9) / 0.3); return k * (0.50 * math.sin((t - 64.6) * 15.0) if t < 69.7 else 0.42 * math.sin((t - 64.6) * 13.0) if t < 73.3 else 0.2 * math.sin((t - 64.6) * 12.0))
def ctrl_c(f):
    t = (f - 1) / FPS; w = jw(t)
    glide = 57.3 < t < 63.7                                      # the veins: a long steady glide (note 8: keep it steady)
    lg = 1.7 - 0.4 * min(1.0, (t - GRIP_T) / 1.0)
    return dict(amp=(0.45 if glide else 0.85) * (1 - 0.45 * w), rate=3.4 if glide else 4.0, spread=1.0, legs=lg + (JP['legs'] - lg) * w,
                grip=1.0, look=(shake(t) * (1 - w), 0.75 * (1 - w) + JP['pitch'] * w), fan=0.9, pitch=-0.25 * (1 - w))
def hawk_hd(f): return hk.animation_data.action.fcurves.find('rotation_euler', index=2).evaluate(f)
M_ = motion.info(liz)
def key_liz(f, loc, hd, dz_feet=-0.004, kk=0.0):
    liz.location = loc; liz.rotation_euler = (0.0, 0.0, hd); liz.keyframe_insert('location', frame=f); liz.keyframe_insert('rotation_euler', frame=f)
    R = Euler((0, 0, hd)).to_matrix(); t_ = (f - 1) / FPS
    for ln, rest in M_['legs'].items():
        ik = M_['ikobj'][ln]; ik.location = Vector(loc) + R @ (Vector(rest) * M_['s'] + (kick(ln, t_, kk) if kk else Vector())) + Vector((0, 0, dz_feet)); ik.keyframe_insert('location', frame=f)
def key_carry(frames):
    for f in frames:                                            # it turns her in its talons to face the way it flies (her eyes under its face)
        t = (f - 1) / FPS; a = ankles(f); hd = hawk_hd(f)
        u = common.sm((t - (GRIP_T + 0.3)) / 1.4); rel = (liz_hd - PI) * (1 - u)        # at the grab she faces it (PI apart); then aligned
        a = a + Vector((math.cos(hd), math.sin(hd), 0.0)) * JP['wl'] * jw(t)
        vk = 1 - common.sm((t - 57.2) / 0.5) * (1 - common.sm((t - 63.4) / 0.5))   # the veins close-up stays steady (v005 note 8): no twist there
        wg = (0.10 * math.sin(t * 3.1) + 0.04 * math.sin(t * 7.7)) * vk     # v007-4: she twists and kicks in its talons
        key_liz(f, (a.x, a.y, max(G(a.x, a.y), a.z - 0.030)), hd + rel + wg * min(1.0, (t - GRIP_T) / 0.6), dz_feet=-0.004 - 0.008 * min(1.0, (t - GRIP_T) / 0.6), kk=0.008 * min(1.0, (t - GRIP_T) / 0.6))
def do_carry(frames=None):
    s2 = fly_b(fg + 1, fr, [(F(t), tuple(p)) for t, p in CARRY], ctrl_c, state=dict(phase=phase, heading=PI, roll=0.0), bank=0.45)
    key_carry(frames if frames is not None else range(fg, fr + 1)); return s2
key_liz(fg - 1, liz_at, liz_hd, 0.0)
EYES = [o for o in liz.children_recursive if o.type == 'MESH' and o.name.startswith('lizard_eye')] or \
       [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('lizard_eye')]
def hk_face(f):
    sc.frame_set(f); return P['neck'].matrix_world @ Vector((0.075, 0.0, 0.030))
def eye_src(f):
    sc.frame_set(f); face_ = hk_face(f)
    return min((e.matrix_world.translation for e in EYES), key=lambda p: (p - face_).length) if EYES else liz.matrix_world.translation
HKBODY = [o for o in hk.children_recursive if o.type == 'MESH' and o not in set(P['neck'].children_recursive) and not o.hide_render]
def jet_pts(f, bl=(0, 0, 0), n=12):                             # note 8: STRAIGHT -- eye to face, no bow
    a = eye_src(f); b = hk_face(f); return [a.lerp(b, k / n) for k in range(n + 1)]
def clip_score(f, bl, dg):
    pts = jet_pts(f, bl); hits = 0; worst = 9.0
    for o in HKBODY:
        if (o.matrix_world.translation - pts[6]).length > 0.6: continue
        try: bvh = BVHTree.FromObject(o, dg)
        except Exception: continue
        mi = o.matrix_world.inverted()
        for k in range(1, 11):
            h_ = bvh.find_nearest(mi @ pts[k])
            if h_[0] is not None: worst = min(worst, (o.matrix_world @ h_[0] - pts[k]).length)
        for k in range(11):                                     # a segment passing THROUGH the body = clip (the last one ends on the face)
            q0, q1 = mi @ pts[k], mi @ pts[k + 1]; dv = q1 - q0
            if dv.length > 1e-6 and bvh.ray_cast(q0, dv.normalized(), dv.length)[0] is not None: hits += 1
    return hits, worst
# pick the jet pose (legs forward, head bend, her offset) that keeps the straight stream clear of its body
SAMPLES = list(range(F(J0), F(J1) + 9, 8)); BEST = None
for lg_ in (1.4, 1.7, 2.0):
    for pj_ in (0.9, 1.2, 1.5):
        for wl_ in (0.0,):                                       # v009: she stays IN its talons (aadi: legs not gripping her) -- no forward offset
            JP.update(legs=lg_, pitch=pj_, wl=wl_); do_carry(SAMPLES); tot = 0; mn = 9.0; ln = 0.0
            for f in SAMPLES:
                sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); h_, w_ = clip_score(f, None, dg); tot += h_; mn = min(mn, w_); ln = max(ln, (hk_face(f) - eye_src(f)).length)
            key_ = (tot, -min(mn, 0.03), ln)
            if BEST is None or key_ < BEST[0]: BEST = (key_, dict(JP))
JP.update(BEST[1]); print('jet pose %s: sampled hits %d, min clearance %.4f, longest stream %.3f m' % (JP, BEST[0][0], -BEST[0][1], BEST[0][2]), flush=True)
st2 = do_carry()
chars.hawk_expression(hk, 'determined', frame=fg); chars.hawk_expression(hk, 'scared', frame=F(64.35)); chars.hawk_expression(hk, 'sleepy', frame=F(67.6))
EVENTS += [(55.0, 'wings'), (61.2, 'wings'), (66.95, 'shake'), (69.9, 'shake'), (71.2, 'shake')]
chars.set_puff(liz, 1.0, frame=F(56.0)); chars.set_puff(liz, 0.55, frame=F(58.5))
set_expression(liz, 'determined', frame=fg); set_expression(liz, 'sleepy', frame=F(57.8)); set_expression(liz, 'determined', frame=F(63.5))
EYES = [o for o in liz.children_recursive if o.type == 'MESH' and o.name.startswith('lizard_eye')] or \
       [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('lizard_eye')]
RED = common.toon('eye_blood', '#c4161c')
for e in EYES:
    r_ = max(e.dimensions) / max(max(e.matrix_world.to_scale()), 1e-6) * 0.62
    ring = common.prim('torus', 'lizard_eyeblood', (0, 0, 0), (1, 1, 1), RED, major_radius=r_, minor_radius=r_ * 0.28, major_segments=20, minor_segments=6); ring['kind'] = 'fx'
    ring.parent = e; ring.location = (0, 0, 0); ring.rotation_euler = (PI / 2, 0, 0)
    for f, s_ in ((1, 0.0), (F(60.9), 0.0), (F(62.6), 1.0), (F(73.0), 1.0), (F(73.6), 0.0)):
        ring.scale = (s_ + 1e-4,) * 3; ring.keyframe_insert('scale', frame=f)
print('carry %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- note 8: the cutaway, HER HEAD ONLY
T_IN, T_OUT = 57.75, 63.35
BODY = next(o for o in liz.children if o.name.endswith('_body'))
ca = BODY.data.color_attributes.new('headmask', 'FLOAT_COLOR', 'POINT')
for v in BODY.data.vertices:
    x = v.co.x; k = common.sm((x - 0.172) / 0.030); ca.data[v.index].color = (k, k, k, 1.0)
zone_ = BODY.data.color_attributes.get('zone')
if zone_:
    BODY.data.color_attributes.active_color = zone_
    BODY.data.color_attributes.render_color_index = list(BODY.data.color_attributes).index(zone_)
def lz_mask(o): return 'headmask' if o == BODY else None
LZHEAD = [BODY] + [o for o in liz.children_recursive if o.type == 'MESH' and o != BODY and not o.name.startswith('lizard_eye') and
                   ((o.parent_type == 'BONE' and o.parent_bone in ('head', 'jaw')) or any(s_ in o.name for s_ in ('_lid', '_brow', '_mouth', '_nost')))
                   and 'tongue' not in o.name and 'pupil' not in o.name and '_hl' not in o.name]
GH_LZ = ghost_mats(LZHEAD, F(T_IN), F(T_OUT), mask_fn=lz_mask)
for o in LZHEAD[1:]:                                            # the head parts' own ink hulls go with them
    if 'ink' in o.modifiers:
        md = o.modifiers['ink']
        for f_, on in ((1, True), (F(T_IN + 0.25), True), (F(T_IN + 0.3), False), (F(T_OUT - 0.3), False), (F(T_OUT - 0.25), True)):
            md.show_render = on; md.show_viewport = on; md.keyframe_insert('show_render', frame=f_); md.keyframe_insert('show_viewport', frame=f_)
print('lizard glass head: %d objects (%s...)' % (len(LZHEAD), ', '.join(o.name for o in LZHEAD[:6])), flush=True)
fc_ = F(60.0); sc.frame_set(fc_)
HB = liz.pose.bones['head']; HW = liz.matrix_world @ HB.matrix
_ep = [e.matrix_world.translation.copy() for e in EYES]
eyes_w = list(max(((p_, q_) for p_ in _ep for q_ in _ep), key=lambda pq: (pq[0] - pq[1]).length)) if len(_ep) >= 2 else []
VEIN = common.toon('cut_vein', '#b0182a', emit=True); SINUS = common.toon('cut_sinus', '#ff2a3a', emit=True); BAND = common.toon('cut_band', '#f2a0b0', emit=True)
BONE = common.toon('cut_skull', '#f3ead2'); SOCK = common.toon('cut_socket', '#6b2a2a'); CAP = common.toon('cut_capillary', '#ff5a5a', emit=True)
def tube_w(name, pts, r, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p_ in enumerate(pts): sp.points[i].co = (p_.x, p_.y, p_.z, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(mat); o['kind'] = 'fx'; return o
def to_head(o):                                                  # v009: explicit bone-parent inverse (v008 read a stale matrix: the skull became a 2 m cream ball in the veins shot)
    bpy.context.view_layer.update(); mw = o.matrix_world.copy()
    ps = liz.matrix_world @ HB.matrix @ Matrix.Translation((0.0, HB.length, 0.0))   # bone-parent space = the head bone's tail, at fc_
    o.parent = liz; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = ps.inverted(); o.matrix_basis = mw
CUT = []; EARLY = []                                           # EARLY parts leave at 60.8 s so the burst reads clean
if len(eyes_w) == 2:
    ec = (eyes_w[0] + eyes_w[1]) / 2; er = max((eyes_w[0] - eyes_w[1]).length * 0.18, 0.002)
    neck = HW.translation.copy(); fwd = (ec - neck); fwd.z = 0; fwd.normalize(); up = Vector((0, 0, 1)); sd = fwd.cross(up).normalized()
    # skull: a bone dome under the skin, behind and below the eyes, with the eye sockets
    sk = common.prim('uv_sphere', 'cut_skull', tuple(ec - fwd * er * 0.9 - up * er * 0.9), (1, 1, 1), BONE, segments=32, ring_count=16)
    sk.rotation_euler = fwd.to_track_quat('X', 'Z').to_euler(); sk.scale = (er * 2.6, er * 2.0, er * 1.05); sk['kind'] = 'fx'; CUT.append(sk); EARLY.append(sk)
    for e in eyes_w:
        side = (e - ec).normalized()
        so_ = common.prim('torus', 'cut_socket', tuple(e - side * er * 0.25), (1, 1, 1), SOCK, major_radius=er * 1.05, minor_radius=er * 0.22, major_segments=28, minor_segments=8)
        so_.rotation_euler = side.to_track_quat('Z', 'Y').to_euler(); so_['kind'] = 'fx'; CUT.append(so_); EARLY.append(so_)
        n0 = neck - fwd * er * 2.5 + side * er * 2.1 - up * er * 0.2; m0 = neck.lerp(e, 0.5) + side * er * 1.5 + up * er * 0.1; e0 = e - fwd * er * 1.2 + side * er * 0.3
        CUT.append(tube_w('cut_vein', [n0, m0, e0], er * 0.24, VEIN))
        for k in range(3):
            b0 = neck.lerp(e, 0.3 + 0.2 * k) + side * er * 1.4; CUT.append(tube_w('cut_vein', [b0, b0 + up * er * 0.9 + side * er * 0.4 + fwd * er * 0.3 * (k - 1)], er * 0.10, VEIN)); EARLY.append(CUT[-1])
        ring = common.prim('torus', 'cut_sinus', tuple(e), (1, 1, 1), SINUS, major_radius=er * 1.25, minor_radius=er * 0.22, major_segments=24, minor_segments=8)
        ring.rotation_euler = side.to_track_quat('Z', 'Y').to_euler(); ring['kind'] = 'fx'; CUT.append(ring)
        for f_, sv in ((1, 1.0), (F(60.4), 1.0), (F(61.3), 1.55), (F(62.2), 1.80)):
            ring.scale = (sv, sv, sv); ring.keyframe_insert('scale', frame=f_)
        band = common.prim('torus', 'cut_band', tuple(n0.lerp(m0, 0.45)), (1, 1, 1), BAND, major_radius=er * 0.48, minor_radius=er * 0.16, major_segments=16, minor_segments=6)
        band.rotation_euler = (m0 - n0).to_track_quat('Z', 'Y').to_euler(); band['kind'] = 'fx'; CUT.append(band); EARLY.append(band)
        for f_, sv in ((1, 1.0), (F(58.05), 1.0), (F(58.6), 0.40), (F(63.4), 0.40)):      # "squeezes the veins shut": the band pinches the vein
            band.scale = (sv, sv, 1.0); band.keyframe_insert('scale', frame=f_)
        ax_ = side.cross(up).normalized()
        for j in range(8):                                      # tiny vessels round the eye, then they burst
            a_ = j * PI / 4; dirv = ax_ * math.cos(a_) + up * math.sin(a_)
            c0 = e + dirv * er * 1.25 + side * er * 0.2; c1 = e + dirv * er * 1.9 + side * er * 0.25 + dirv.cross(side) * er * 0.25
            cp = tube_w('cut_capillary', [c0, c1], er * 0.06, CAP); CUT.append(cp)
            d_ = common.prim('uv_sphere', 'cut_burst', tuple(c1), (1, 1, 1), SINUS, segments=12, ring_count=8); d_['kind'] = 'fx'
            t0_ = 61.12 + 0.11 * j
            for f_, sv in ((1, 0.0), (F(t0_), 0.0), (F(t0_ + 0.12), 1.5), (F(t0_ + 0.3), 1.0)):
                d_.scale = (er * 0.45 * sv + 1e-5,) * 3; d_.keyframe_insert('scale', frame=f_)
            CUT.append(d_)
    for o in CUT:
        to_head(o); common.vis(o, 1, False); common.vis(o, F(T_IN + 0.3), True); common.vis(o, F(60.8) if o in EARLY else F(T_OUT - 0.25), False)
EVENTS += [(58.1, 'squeeze'), (61.15, 'pops')]
print('cutaway: %d parts' % len(CUT), flush=True)

# ---------------------------------------------------------------- note 9: the jet, checked against the hawk's body every frame
BOW = (0.0, 0.0, 0.0)
import random as _rj; JR = _rj.Random(5)
def jet(name, f0, f1, n, r0, r1, tf):
    M = common.toon('blood', '#b3121b')
    for i in range(n):
        d = common.prim('uv_sphere', name, (0, 0, -5), (r0, r0, r0), M, segments=10, ring_count=6); d['kind'] = 'fx'
        common.vis(d, 1, False); t0 = f0 + (f1 - f0) * i / n; jv = Vector((JR.uniform(-1, 1), JR.uniform(-1, 1), JR.uniform(-1, 1))); rk = JR.uniform(0.7, 1.3)
        for k in range(tf + 1):
            f = int(round(t0)) + k; u = k / tf; pts = jet_pts(f, BOW, n=tf)
            dv = pts[min(k + 1, tf)] - pts[max(k - 1, 0)]; br = common.sm((u - 0.45) / 0.55)          # thin stream at the lid, breaking into a spray near the face
            p = pts[k] + (jv - dv.normalized() * jv.dot(dv.normalized())) * 0.004 * br
            r = (r0 + (r1 - r0) * u) * (1.0 + (rk - 1.0) * br)
            d.location = p; d.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler(); d.scale = (r, r, r * (7.0 - 6.0 * br))
            d.keyframe_insert('location', frame=f); d.keyframe_insert('scale', frame=f); d.keyframe_insert('rotation_euler', frame=f)
        common.vis(d, int(round(t0)), True); common.vis(d, int(round(t0)) + tf + 1, False)
jet('blood', F(J0), F(J1), n=300, r0=0.0030, r1=0.0042, tf=8)
CLIP = []
for f in range(F(J0), F(J1) + 9):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); h_, worst = clip_score(f, BOW, dg)
    if h_: worst = -1.0
    CLIP.append((f, round(worst, 4)))
bad = [c for c in CLIP if c[1] < 0.008]
print('JET CLIP CHECK: %d frames, min clearance %.4f m, frames under 8 mm: %s' % (len(CLIP), min(c[1] for c in CLIP), bad[:20]), flush=True)
EVENTS += [(J0 - 0.05, 'squirt'), (J0 + 8 / FPS, 'splat')]
SPL = common.toon('blood_splat', '#b3121b')
for i, (x, y, z, r) in enumerate(((0.085, 0.020, 0.040, 0.010), (0.080, -0.022, 0.044, 0.009), (0.105, 0.004, 0.030, 0.008), (0.070, 0.030, 0.020, 0.008),
                                  (0.072, -0.030, 0.024, 0.007), (0.095, -0.010, 0.050, 0.006), (0.060, 0.000, 0.058, 0.009))):
    r *= 1.7; d = common.prim('uv_sphere', 'blood_splat', (x, y, z), (r, r, r * 0.45), SPL, segments=10, ring_count=6, col=sc.collection); d['kind'] = 'fx'
    d.parent = P['neck']; d.location = (x, y, z)
    common.vis(d, 1, False); common.vis(d, F(J0 + 0.3 + 0.08 * i), True); common.vis(d, F(76.0), False)
# note 11: disgust -- eyes squeezed (sleepy lids), beak open with a pink tongue out, head shakes fling red drops
TONG = common.prim('uv_sphere', 'hawk_tongue', (0.0, 0.0, 0.0), (1, 1, 1), common.toon('hawk_tongue', '#f06d8e'), segments=16, ring_count=8)
TONG.parent = JAW; TONG.location = (0.034, 0.0, 0.0); TONG.rotation_euler = (0, 0.55, 0); TONG['kind'] = 'char'; common.outline(TONG, 0.0012)
for f_, s_ in ((1, 0.0), (F(69.6), 0.0), (F(69.85), 1.0), (F(73.2), 1.0), (F(73.45), 0.0)):   # a fat pink tongue hanging out past the beak tip
    TONG.scale = (0.030 * s_ + 1e-5, 0.009 * max(s_, 0.01), 0.004 * max(s_, 0.01)); TONG.keyframe_insert('scale', frame=f_)
for e_ in [o for o in P['neck'].children if o.name.startswith('hawk_eye')]:        # eyes squeezed nearly shut (disgust)
    z0 = e_.scale.z
    for f_, k_ in ((1, 1.0), (F(67.5), 1.0), (F(67.7), 0.28), (F(73.3), 0.28), (F(73.6), 1.0)):
        e_.scale.z = z0 * k_; e_.keyframe_insert('scale', index=2, frame=f_)
    e_.scale.z = z0
for t_, a_ in ((69.55, 0.0), (69.8, 0.55), (73.2, 0.55), (73.45, 0.0)): jaw(F(t_), a_)
chars.hawk_expression(hk, 'sleepy', frame=F(69.6)); chars.hawk_expression(hk, 'calm', frame=F(77.0))
FLING = common.toon('blood_fling', '#c0141c'); import random; rnd = random.Random(11)
for i in range(30):                                            # each head-shake extreme throws a drop off sideways
    t0_ = 64.7 + i * 0.28 if i < 10 else 69.75 + (i - 10) * 0.17; f0_ = F(t0_)
    if t0_ > 73.3: break
    d = common.prim('uv_sphere', 'blood_fling', (0, 0, -5), (1, 1, 1), FLING, segments=10, ring_count=6); d['kind'] = 'fx'
    sc.frame_set(f0_); p0 = P['neck'].matrix_world @ Vector((0.07, 0.0, 0.03)); R_ = P['neck'].matrix_world.to_3x3().normalized()
    sgn = 1 if math.cos((t0_ - 64.6) * 15.0) > 0 else -1
    v0 = R_ @ Vector((0.25, sgn * rnd.uniform(0.9, 1.4), rnd.uniform(0.3, 0.8))); rr = rnd.uniform(0.004, 0.007)
    common.vis(d, 1, False); common.vis(d, f0_, True); common.vis(d, f0_ + 14, False)
    for k in range(15):
        tt = k / FPS; d.location = p0 + v0 * tt + Vector((0, 0, -4.9 * tt * tt)); d.scale = (rr, rr, rr * (1.6 if k < 6 else 1.0))
        d.keyframe_insert('location', frame=f0_ + k); d.keyframe_insert('scale', frame=f0_ + k)
# release: she drops ~0.3 m to the grass edge, deflates, scurries into the grass and freezes
sc.frame_set(fr); a_rel = Vector(liz.location); hd_rel = liz.rotation_euler.z; z0 = a_rel.z; g = 9.8; fl = None
for f in range(fr + 1, F(76.0)):
    t = (f - fr) / FPS; z = z0 - 0.5 * g * t * t; gz = G(a_rel.x, a_rel.y)
    if z <= gz: fl = f; break
    key_liz(f, (a_rel.x, a_rel.y, z), hd_rel, dz_feet=-0.012)
fl = fl or fr + 8; LAND = Vector((a_rel.x, a_rel.y, G(a_rel.x, a_rel.y)))
EVENTS += [((fl - 1) / FPS, 'thud')]
set_rest(liz, tuple(LAND), hd_rel)
apply(liz, 'idle_breathe', (fl, F(75.1) - 1), ground=G, target=(GX, GY, 0.0))
apply(liz, 'trot', (F(75.1), F(76.15) - 1), ground=G, path=[(GX - 0.18, GY - 0.06, 0.0), (GX - 0.02, GY, 0.0)])
apply(liz, 'idle_breathe', (F(76.15), NF), ground=G)
EVENTS += [(75.15, 'scurry')]
chars.set_puff(liz, 0.55, frame=fl); chars.set_puff(liz, 0.0, frame=fl + 10)
set_expression(liz, 'scared', frame=fl); set_expression(liz, 'determined', frame=F(75.1)); set_expression(liz, 'calm', frame=F(77.0))
chars.set_flat(liz, 0.0, frame=F(76.2)); chars.set_flat(liz, 1.0, frame=F(76.6))
# the hawk flies off, up and away into the sky (no tree)
END = [(REL_T, REL), (74.2, REL + Vector((0.20, 0.25, 0.45))), (75.5, Vector((1.40, 0.90, 1.30))), (77.0, Vector((0.80, 1.90, 1.90))),
       (78.3, Vector((-0.20, 2.60, 2.40))), (VO_END, Vector((-1.20, 3.20, 2.90)))]
def ctrl2(f):
    t = (f - 1) / FPS
    if t < 74.2: return dict(amp=0.9, rate=4.2, spread=1.0, legs=1.0 - 0.8 * min(1.0, (t - REL_T) / 0.5), grip=0.0, fan=0.9, look=(shake(t), 0.3), pitch=-0.3)
    return dict(amp=0.6 if t < 76.0 else 0.35, rate=3.6, spread=1.0, legs=0.0, fan=0.6)
fly_b(fr + 1, NF, [(F(t), tuple(p)) for t, p in END], ctrl2, state=dict(phase=st2['phase'], heading=st2['heading'], roll=st2['roll']))
EVENTS += [(73.5, 'wings'), (75.6, 'wings')]

S.make_ants(f1=NF + 2)
# note 4: each flick takes an ant (an extra ant waits on the trail at the tongue tip, rides the tongue in, and is gone)
def tip_w(f):
    sc.frame_set(f); return TG.matrix_world @ Vector((0.080, 0.0, -0.007))
if ANT_ME is None: ANT_ME = bpy.data.meshes.get('ant_b')
for k, f in enumerate(LICKS):
    a = bpy.data.objects.new('ant_victim', ANT_ME); sc.collection.objects.link(a); a['kind'] = 'fx'
    a0 = next((o for o in bpy.data.objects if o.name.startswith('ant') and 'ink' in o.modifiers), None)
    if a0:
        m0 = a0.modifiers['ink']; md = a.modifiers.new('ink', 'SOLIDIFY'); md.thickness = m0.thickness; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False; md.material_offset = m0.material_offset
    tip = tip_w(f + 4); mouth = tip_w(f + 9) if False else (liz.matrix_world @ liz.pose.bones['head'].matrix @ Vector((0, liz.pose.bones['head'].length, 0)))
    gz = G(tip.x, tip.y); hd_ = 1.2 * k
    a.location = (tip.x, tip.y, gz); a.rotation_euler = (0, 0, hd_); a.keyframe_insert('location', frame=1); a.keyframe_insert('location', frame=f + 4)
    a.location = tip_w(f + 7); a.keyframe_insert('location', frame=f + 7); a.location = mouth; a.keyframe_insert('location', frame=f + 9)
    a.keyframe_insert('rotation_euler', frame=1)
    common.vis(a, 1, False); common.vis(a, F(16.8), True); common.vis(a, f + 9, False)
print('performances %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- the camera
def fc_vec(obj, path, f, n=3):
    ad = obj.animation_data; out = []
    for i in range(n):
        fc = ad.action.fcurves.find(path, index=i); out.append(fc.evaluate(f) if fc else getattr(obj, path)[i])
    return Vector(out)
POS = {}; HD = {}
for f in range(1, NF + 1):
    POS[('L', f)] = fc_vec(liz, 'location', f); HD[('L', f)] = fc_vec(liz, 'rotation_euler', f).z
    POS[('H', f)] = fc_vec(hk, 'location', f); HD[('H', f)] = fc_vec(hk, 'rotation_euler', f).z
def smooth(key, f, r):
    if r <= 0: return POS[(key, f)]
    fs = [min(NF, max(1, f + d)) for d in range(-r, r + 1)]; return sum((POS[(key, x)] for x in fs), Vector()) / len(fs)
def smooth_hd(key, f, r=10):
    fs = [min(NF, max(1, f + d)) for d in range(-r, r + 1)]; return math.atan2(sum(math.sin(HD[(key, x)]) for x in fs), sum(math.cos(HD[(key, x)]) for x in fs))
HEADP = {}; FACEP = {}; GAPE = {}; JETM = {}; MOUTH = {}
for f in range(F(17.0), F(19.2)):
    sc.frame_set(f); hb_ = liz.pose.bones['head']; MOUTH[f] = liz.matrix_world @ hb_.matrix @ Vector((0, hb_.length, -0.004 / liz.scale.x))
for f in list(range(F(57.0), F(64.0) + 1)):
    sc.frame_set(f); HEADP[f] = (liz.matrix_world @ liz.pose.bones['head'].matrix).translation.copy()
for f in list(range(1, F(6.6))):
    sc.frame_set(f); FACEP[f] = P['neck'].matrix_world @ Vector((0.05, 0.0, 0.03))
for f in range(F(44.0), F(46.5)):
    sc.frame_set(f); GAPE[f] = gape_w()
for f in range(F(63.0), F(67.8)):
    JETM[f] = (eye_src(f) + hk_face(f)) / 2
def avg(D, f, r):
    ks = sorted(D); fs = [min(max(f + d, ks[0]), ks[-1]) for d in range(-r, r + 1)]; return sum((D[x] for x in fs), Vector()) / len(fs)
SUND = (SUNP - Vector(L0)).normalized()
HFWD = Vector((math.cos(H0), math.sin(H0), 0.0)); HSIDE = Vector((-HFWD.y, HFWD.x, 0.0))
def subj(s, f):
    if s == 'Hd': return avg(HEADP, f, 20)                      # note 8: steady (heavier smoothing than v005)
    if s == 'FACE': return avg(FACEP, f, 6)
    if s == 'G': return avg(GAPE, f, 6)
    if s == 'J': return avg(JETM, f, 6)
    if s == 'MO': return avg(MOUTH, f, 5)
    if s == 'L': return smooth('L', f, 6) + Vector((0, 0, 0.012))
    if s == 'H': return smooth('H', f, 3)
    if s == 'M': return (smooth('L', f, 6) + smooth('H', f, 4)) / 2
    return Vector(s)
def hawkframe(v): return HFWD * v[0] + HSIDE * v[1] + Vector((0, 0, v[2]))
# (t0, subject, camera offset, aim offset, lens, push from->to, local, glide s). NO glide is shorter than 0.6 s (note 3: no cuts anywhere)
BEATS = [(0.00, 'OPEN', None, None, 45, (1.00, 1.00), False, 0.0),                           # 1 its face in flight, then the crane round behind its back
         (4.10, 'L', (0.26, -0.40, 0.14), (0, 0, 0.02), 32, (1.00, 0.88), False, 1.58),       # the dive down to her, one move: "than she looks"
         (5.96, 'L', (0.08, -0.36, 0.30), (0.075, 0.02, 0.0), 30, (1.00, 0.90), False, 0.8),  # 4 smaller than your hand (hand pops on "smaller")
         (8.82, 'L', (0.04, -0.10, 0.46), (0, 0, 0.00), 35, (1.00, 0.88), False, 0.9),       # flat, round body (arrow)
         (10.56, 'L', (0.30, -0.12, 0.10), (0.05, 0, 0.012), 40, (1.00, 0.76), True, 0.8),   # horns (arrow)
         (12.56, 'L', (-0.26, -0.22, 0.16), (0, 0, 0.01), 38, (1.00, 0.80), True, 0.9),      # spikes (arrow)
         (14.76, 'SUN', None, None, 20, (1.00, 0.92), False, 1.6),                           # low angle up to the hot sun
         (17.30, 'MO', (0.05, -0.16, 0.06), (-0.02, 0, 0.0), 40, (1.00, 0.92), True, 1.25),  # the ant lick, side 3/4
         (18.82, 'L', (0.00, -0.10, 0.34), (0.02, 0, 0.0), 35, (1.00, 0.45), False, 0.8),    # zoom in until she melts into the dirt
         (22.64, 'M', (0.20, -2.30, 0.30), (0, 0, 0.0), 24, (1.00, 0.88), False, 1.5),       # 6 the swoop
         (25.50, 'L', (0.20, -0.48, 0.32), (0, 0, 0.0), 32, (1.00, 0.88), False, 1.25),      # v007-2 she darts under the bush: the lens follows HER, close
         (27.04, 'L', (0.17, -0.30, 0.30), (0, 0, 0.0), 35, (1.00, 0.85), False, 0.9),       # v007-2 she flattens + freezes: push in on her (high: over the grass tuft)
         (29.30, 'L', (0.05, -0.42, 0.24), (0, 0.10, 0.10), 34, (1.00, 0.92), False, 0.9),   # camouflage (label); it circles beyond
         (30.96, 'M', (0.25, -1.30, 0.45), (0, 0, 0.0), 30, (1.00, 0.92), False, 0.9),       # 6 "The hawk lands" -- the one landing
         (32.90, 'H', (0.85, -0.75, 0.35), (-0.30, 0.25, -0.10), 30, (1.00, 0.92), False, 0.9),
         (34.30, 'H', (0.40, -1.70, -0.10), (0, 0, 0.25), 26, (1.00, 1.00), False, 0.8),
         (35.06, (1.00, 0.05, 0.0), (0.20, -1.55, 0.75), (0, 0, 0.0), 26, (1.00, 0.92), False, 1.65),
         (37.04, 'M', (0.30, -2.50, 0.30), (0, 0, 0.0), 24, (1.00, 0.94), False, 0.9),
         (39.84, 'L', (0.00, -0.20, 0.42), (0, 0, 0.0), 35, (0.90, 1.35), False, 2.0),
         (43.08, 'M', (0.10, -1.00, 0.25), (0, 0, 0.0), 30, (1.00, 0.92), False, 0.9),       # it drops down
         (44.40, 'G', (0.02, -0.30, 0.05), (0, 0, 0.0), 38, (1.00, 0.88), False, 0.7),       # 7 her head in its glass beak (side)
         (45.92, 'L', (-0.03, -0.36, 0.06), (0.0, 0, 0.03), 34, (1.00, 0.86), False, 0.8),   # 7 she puffs: SAME side view (aadi's screenshot)
         (50.36, 'L', (0.02, -0.46, 0.07), (0.0, 0, 0.04), 32, (1.00, 0.95), False, 0.7),    # 7 too wide: beak + her both in, side on
         (52.38, 'M', (0.30, -1.60, 0.30), (0, 0, 0.0), 28, (1.00, 0.94), False, 0.9),       # grabs her in its talons
         (55.06, 'L', (0.28, -0.92, 0.08), (0, 0, 0.04), 32, (1.00, 0.88), True, 0.9),       # carried off (real flight)
         (57.70, 'Hd', (0.05, -0.095, 0.035), (0.0, 0, -0.002), 50, (1.00, 0.96), True, 1.0),   # 8 her glass head, close, steady
         (60.12, 'Hd', (0.085, -0.055, 0.030), (0.0, 0, -0.002), 50, (0.96, 0.92), True, 1.4),
         (63.62, 'J', (0.28, -0.26, -0.12), (0, 0, 0.02), 32, (1.00, 0.92), True, 1.0),       # 8 the straight jet, side on, in the air
         (66.28, 'H', (0.55, -0.30, -0.06), (0.10, 0, -0.03), 35, (1.00, 0.90), True, 0.8),
         (67.72, 'H', (0.50, -0.42, -0.06), (0.10, 0, -0.05), 35, (1.00, 0.92), True, 0.9),
         (69.72, 'H', (0.42, -0.36, 0.10), (0.12, 0, 0.08), 34, (1.00, 0.90), True, 0.8),     # nasty: face, tongue, flung drops
         (73.40, 'L', (0.10, -0.55, 0.20), (0, 0, 0.0), 35, (1.00, 0.92), False, 0.8),      # she drops to the sand
         (75.10, 'L', (0.22, -0.60, 0.20), (0, 0, 0.0), 32, (1.00, 0.94), False, 0.8),
         (76.16, 'L', (0.05, -0.40, 0.18), (0, 0, 0.0), 35, (1.00, 0.92), False, 0.8),
         (77.34, 'END', None, None, 28, (1.00, 0.94), False, 1.1)]   # frozen in the grass; the hawk small in the sky, flying away
NOLOWER = set()
def frame_of(b, f):
    t0, s, off, aim, lens, push, local, _ = BEATS[b]; t1 = BEATS[b + 1][0] if b + 1 < len(BEATS) else VO_END
    u = max(0.0, min(1.0, ((f - 1) / FPS - t0) / max(1e-3, t1 - t0))); k = push[0] + (push[1] - push[0]) * (u * u * (3 - 2 * u))
    if s == 'OPEN':                                             # note 1: push in on its face as it flies, then crane over and round BEHIND its back
        t = (f - 1) / FPS; hc = avg(FACEP, f, 4); hd = smooth_hd('H', f, 8); fw = Vector((math.cos(hd), math.sin(hd), 0)); sd = Vector((-fw.y, fw.x, 0))
        lz = smooth('L', f, 6) + Vector((0, 0, 0.01)); dv = (lz - hc); dv.z = 0; dv.normalize()
        d0 = 0.46 - 0.15 * common.sm(t / 1.0); front = fw * d0 + sd * d0 * 0.30 + Vector((0, 0, -0.02))
        sdv = Vector((-dv.y, dv.x, 0)); sdv = sdv if sdv.dot(fw) > 0 else -sdv        # the side AWAY from its body (body trails behind the head)
        back = -dv * 0.30 + sdv * 0.05 + Vector((0, 0, 0.36));   # portrait OTS: its head low in frame, her above it u = common.sm((t - 0.7) / 2.0)
        a0 = math.atan2(front.y, front.x); a1 = math.atan2(back.y, back.x); aa = a0 + wrap(a1 - a0) * u
        r = (front.xy.length + (back.xy.length - front.xy.length) * u) * (1 - 0.85 * math.sin(PI * u)); z = front.z + (back.z - front.z) * u + 0.30 * math.sin(PI * u)   # up and OVER its head, not through a wing
        loc = hc + Vector((r * math.cos(aa), r * math.sin(aa), z)); aim = hc.lerp(lz, 0.50 * common.sm((t - 1.4) / 1.4))
        return loc, aim, 45 - 9 * u
    if s == 'END':                                              # her in the grass; the lens looks past her up to the hawk leaving
        lz = smooth('L', f, 6); hp = smooth('H', f, 10); d2 = (hp - lz); d2.z = 0; d2.normalize()
        loc = lz - d2 * 0.40 * k + Vector((0, 0, 0.30)); aim = loc + d2 + Vector((0, 0, 0.09)); return loc, aim, 18   # wide: her below, the hawk up in the sky
    if s == 'OTS':                                              # behind and above its head, looking down past the beak at her
        hc = sum((FACEP[min(x, max(FACEP))] for x in (1, 5, 10)), Vector()) / 3
        lz = smooth('L', f, 6) + Vector((0, 0, 0.01)); dv = (lz - hc); dv.z = 0; dv.normalize(); sdv = Vector((-dv.y, dv.x, 0))
        loc = hc - dv * 0.12 * k + Vector((0, 0, 0.16 * k)); return loc, lz, lens      # camtest ots_0: its crown in the foreground, her past it
    if s == 'SUN':                                              # note 4: lens low behind her, on the line to the sun, tilted 12 deg up
        lz = smooth('L', f, 6); d2 = SUND.copy(); d2.z = 0; d2.normalize()
        loc = lz - d2 * 0.32 * k + Vector((0, 0, 0.028)); aim = loc + d2 * math.cos(0.21) + Vector((0, 0, math.sin(0.21))); return loc, aim, lens
    if s == 'CAMO':                                             # from behind the standing hawk: it looks right at her and can't see her
        lz = smooth('L', f, 6); hp = smooth('H', f, 3); d2 = (hp - lz); d2.z = 0; d2.normalize(); sd2 = Vector((-d2.y, d2.x, 0))
        loc = hp + d2 * 0.25 * k + sd2 * 0.15 + Vector((0, 0, 0.50)); return loc, lz + Vector((0, 0, 0.01)), lens   # camtest camo_0
    if s == 'FACE' and f > F(70): c = POS[('H', NF)] + Vector((0.05, 0, 0.13))
    else: c = subj(s, f)
    o = Vector(off) * k; a = Vector(aim)
    if local == 'HF': o = hawkframe(o); a = hawkframe(a)
    elif local:
        key = 'L' if s in ('L', 'Hd', 'MO') else 'H'; R = Euler((0, 0, smooth_hd(key, f, 30 if s == 'Hd' else 12))).to_matrix(); o = R @ o; a = R @ a
    if s not in ('FACE',):                                      # note 3/4: every beat drifts sideways a little (no still frames)
        t_ = (f - 1) / FPS; amp_ = 0.30 if 45.9 <= t0 < 52.0 else 0.26 if 55.0 <= t0 < 73.4 else 0.09   # v007-4: a real arc on the puff + the carry
        dr = amp_ * (u * u * (3 - 2 * u) - 0.5) * (1 if b % 2 else -1); Rz = Matrix.Rotation(dr, 3, 'Z'); o = Rz @ o
        if 55.0 <= t0 < 73.4 and s in ('H', 'J', 'L'):          # v007-4: the lens rides loosely -- the flier rises and falls in frame with its wingbeats
            if s in ('H', 'L'): c = smooth(s, f, 14) + (Vector((0, 0, 0.012)) if s == 'L' else Vector())
            c = c + Vector((0, 0, 0.010 * math.sin(t_ * 1.3)))
    return c + o, c + a, lens
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.clip_start = 0.005; cam.data.clip_end = 3000
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0
BT = [b[0] for b in BEATS]
def cam_at(f):
    t = (f - 1) / FPS; b = max(i for i, t0 in enumerate(BT) if t0 <= t + 1e-6); L1, A1, l1 = frame_of(b, f)
    g = BEATS[b][7]
    if b > 0: g = min(max(g, 0.6), 0.85 * ((BT[b + 1] if b + 1 < len(BT) else VO_END) - BT[b]))
    if b > 0 and g > 0 and t < BT[b] + g:
        L0_, A0_, l0 = frame_of(b - 1, f); u = (t - BT[b]) / g; s_ = u * u * (3 - 2 * u)
        lift = 0.12 * math.sin(PI * s_) * max(0.2, (L1 - L0_).length)
        Lg = L0_.lerp(L1, s_) + Vector((0, 0, lift)); d0 = A0_ - L0_; d1 = A1 - L1      # turn the VIEW DIRECTION (slerp), never lerp the aim point
        dg = d0.normalized().slerp(d1.normalized(), s_, d0.normalized()) if d0.normalized().dot(d1.normalized()) > -0.999 else d1.normalized()
        Ap = A0_.lerp(A1, s_)
        As = Lg + dg.normalized() * (d0.length + (d1.length - d0.length) * s_)
        wv = common.sm((d0.normalized().dot(d1.normalized()) - 0.5) / 0.4)   # similar views: lerp the aim point (subject stays in frame); very different: slerp (even turn)
        return Lg, As.lerp(Ap, wv), l0 + (l1 - l0) * s_
    return L1, A1, l1
HMESH = [o for o in hk.children_recursive if o.type == 'MESH' and not o.hide_render]
def clear_d(t):
    if t < 4.1: return 0.0                                       # the opening crane is placed by hand (wings still)                                     # the over-the-shoulder POV keeps its crown in the foreground on purpose                         # the perched face close-up / over its shoulder (wings folded)
    if 43.0 < t < 57.0 or 63.4 < t < 73.5 or 27.3 < t < 31.0: return 0.32
    return 0.70
RAW = {f: cam_at(f) for f in range(1, NF + 1)}; HPTS = {}
for f in range(1, NF + 1, 2):
    if min((RAW[g][0] - POS[('H', g)]).length for g in (f, min(NF, f + 1))) < 1.5:
        sc.frame_set(f); pts = []
        for o in HMESH:
            mw = o.matrix_world; bb = [mw @ Vector(c) for c in o.bound_box]; pts += bb + [sum(bb, Vector()) / 8]
        HPTS[f] = pts; HPTS[min(NF, f + 1)] = pts
def clear_hawk(f, loc):
    cd = clear_d((f - 1) / FPS)
    for _ in range(4):
        if not HPTS.get(f): return loc
        p = min(HPTS[f], key=lambda q: (q - loc).length); d = (loc - p).length
        if d >= cd: return loc
        n = (loc - p).normalized() if d > 1e-6 else (loc - POS[('H', f)]).normalized(); loc = p + n * cd
    return loc
PUSHED = {f: clear_hawk(f, RAW[f][0].copy()) for f in range(1, NF + 1)}
DEL = {f: (PUSHED[f] - RAW[f][0]) * (0.0 if 57.4 < (f - 1) / FPS < 63.5 else 1.0) for f in PUSHED}
MX_ = {f: max(DEL[min(NF, max(1, f + d))].length for d in range(-8, 9)) for f in DEL}
DEL = {f: (DEL[f].normalized() * MX_[f]) if DEL[f].length > 1e-6 else Vector() for f in DEL}
for _ in range(2):
    DEL = {f: sum((DEL[min(NF, max(1, f + d))] for d in range(-10, 11)), Vector()) / 21 for f in DEL}
def _lowx(t): return 0.0 if (57.4 < t < 63.6 or 14.76 < t < 18.8 or t < 4.4 or 66.28 < t < 73.4 or 29.3 < t < 30.96 or t > 77.3) else 1.0
LOWW = {f: sum(_lowx((min(NF, max(1, f + d)) - 1) / FPS) for d in range(-18, 19)) / 37 for f in range(1, NF + 1)}
for f in range(1, NF + 1):
    loc, aim, lens = RAW[f]; loc = RAW[f][0] + DEL[f]; t = (f - 1) / FPS
    aim = aim - Vector((0, 0, (loc - aim).length * (18.0 / lens) * 0.20 * LOWW[f]))   # eased in/out (v005 switched it per frame: a visible jump)
    gz = G(loc.x, max(loc.y, S.FRONT_Y + 0.01))
    loc.z = max(loc.z, gz + 0.012 if 14.7 < t < 17.6 else gz + 0.03, RAW[f][0].z - 0.03)
    anim.key_cam(cam, f, tuple(loc), tuple(aim), lens)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for fc in cam.data.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for idx in range(3):
    rz = cam.animation_data.action.fcurves.find('rotation_euler', index=idx); prev = None
    for kp in rz.keyframe_points:
        if prev is not None:
            while kp.co[1] - prev > PI: kp.co[1] -= 2 * PI
            while kp.co[1] - prev < -PI: kp.co[1] += 2 * PI
        prev = kp.co[1]
sc.camera = cam; sc.frame_start, sc.frame_end = 1, NF
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
# camera speed report (note 3: slow unless it must be fast)
SPD = []
for f in range(2, NF + 1):
    l0, a0, _ = RAW[f - 1]; l1, a1, _ = RAW[f]; d0 = (a0 - l0).normalized(); d1 = (a1 - l1).normalized()
    SPD.append(((l1 + DEL[f] - l0 - DEL[f - 1]).length * FPS, math.degrees(d0.angle(d1, 0.0)) * FPS, (f - 1) / FPS))
for nm_, ix in (('move m/s', 0), ('turn deg/s', 1)):
    pk = sorted(SPD, key=lambda x: -x[ix])[:12]; print('CAM PEAK %s: %s' % (nm_, ', '.join('%.2f@%.2fs' % (x[ix], x[2]) for x in pk)), flush=True)
# note 2: the tease pass for the thought bubble (rendered on its own with the glass OFF: a solid hawk chomping her, OUCH, spit)
TZ0 = F(51.45); TZN = 33
ct = bpy.data.objects.new('cam_tease', bpy.data.cameras.new('cam_tease')); sc.collection.objects.link(ct); ct.data.clip_start = 0.005; ct.data.clip_end = 3000
ct.data.sensor_fit = 'VERTICAL'; ct.data.sensor_height = 36.0
TG_ = {}
for f in range(TZ0 - 8, TZ0 + TZN + 9):
    sc.frame_set(f); TG_[f] = (gape_w() + liz.matrix_world.translation) / 2
for k in range(TZN + 1):
    f = TZ0 + k; c_ = avg(TG_, f, 8)
    anim.key_cam(ct, f, tuple(c_ + Vector((0.03, -0.34, 0.03))), tuple(c_ + Vector((0, 0, -0.005))), 36)
print('camera %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- anchors (2D overlays), sfx, meta, outlines
from bpy_extras.object_utils import world_to_camera_view as w2c
CB = []
for i, b in enumerate(BEATS):
    t0 = b[0]; t1 = BEATS[i + 1][0] if i + 1 < len(BEATS) else VO_END; f0_, f1_ = F(t0 + b[7]), F(t1) - 1
    actors = {'MO': [liz.name], 'SUN': [liz.name], 'CAMO': [liz.name, hk.name], 'L': [liz.name], 'Hd': [liz.name], 'G': [liz.name, hk.name], 'J': [liz.name, hk.name], 'H': [hk.name], 'FACE': [hk.name], 'OTS': [liz.name], 'M': [liz.name, hk.name]}.get(b[1] if isinstance(b[1], str) else '', [liz.name])
    for a_ in actors: CB.append(dict(actor=a_, action='beat%02d' % (i + 1), f0=f0_, f1=max(f0_, f1_), subject=True, target=None, camera='cam'))
sc['beats'] = json.dumps(CB)
HORN = next((o for o in liz.children_recursive if '_horn_occ' in o.name), None)
def _under(o, p):
    while o is not None:
        if o == p: return True
        o = o.parent
    return False
BEAKUP = next((o for o in P['neck'].children_recursive if o.type == 'MESH' and 'beak' in o.name and not _under(o, JAW)), None)
BEAKTIP = Vector(max((v.co for v in BEAKUP.data.vertices), key=lambda c: c.x)) if BEAKUP else None
print('upper beak:', BEAKUP.name if BEAKUP else None, flush=True)
SPN = sorted([o for o in liz.children_recursive if '_spine' in o.name], key=lambda o: o.name)
AN = {}
def put(f, key, wp):
    p = w2c(sc, cam, wp)
    if p.z > 0: AN.setdefault(str(f), {})[key] = [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)]
WIN = [(1.6, 3.9, 'lizard'), (3.3, 5.2, 'hhead'), (50.2, 52.1, 'gape'), (8.7, 10.4, 'body'), (10.45, 12.5, 'horns'), (12.45, 14.6, 'spikes'), (14.6, 17.4, 'sun'), (29.25, 31.0, 'lizard'), (65.9, 73.5, 'hface')]
for t0, t1, key in WIN:
    for f in range(F(t0), F(t1) + 1):
        sc.frame_set(f)
        if key == 'lizard': wp = liz.matrix_world.translation + Vector((0, 0, 0.012))
        elif key == 'body': wp = liz.matrix_world.translation + Vector((0, 0, 0.022))
        elif key == 'horns': wp = HORN.matrix_world @ Vector((0, 0, 0)) if HORN else liz.matrix_world.translation
        elif key == 'spikes': wp = sum((o.matrix_world.translation for o in SPN[:40]), Vector()) / max(1, len(SPN[:40])) + Vector((0, 0, 0.01))
        elif key == 'sun': wp = SUNP
        elif key == 'hhead': wp = P['neck'].matrix_world @ Vector((0.03, 0.0, 0.06))
        elif key == 'gape':                                     # note 7: the beak opening vs her puffed body, for the 'too wide' brackets
            put(f, 'gt', BEAKUP.matrix_world @ BEAKTIP if BEAKUP else P['neck'].matrix_world @ Vector((0.10, 0, 0.03))); put(f, 'gb', gape_w())
            dg_ = bpy.context.evaluated_depsgraph_get(); be_ = BODY.evaluated_get(dg_); pts_ = []
            for c_ in be_.bound_box:
                q_ = w2c(sc, cam, BODY.matrix_world @ Vector(c_)); pts_.append((q_.x * 1080, (1 - q_.y) * 1920))
            cy_ = sum(p_[1] for p_ in pts_) / 8; AN.setdefault(str(f), {})['wl'] = [round(min(p_[0] for p_ in pts_), 1), round(cy_, 1)]
            AN[str(f)]['wr'] = [round(max(p_[0] for p_ in pts_), 1), round(cy_, 1)]; continue
        else: wp = P['neck'].matrix_world @ Vector((0.03, 0.0, 0.05))
        put(f, key, wp)
        if key == 'horns' and HORN:                             # the horn tip too (the arrow points at the tip)
            put(f, 'horntip', HORN.matrix_world @ Vector(max((v.co for v in HORN.data.vertices), key=lambda c: c.z)))
for key in ('lizard', 'body', 'horns', 'horntip', 'spikes', 'hhead', 'gt', 'gb', 'wl', 'wr', 'hface'):   # note 4: steady arrows (moving average, +-6 frames)
    fr_ = sorted(int(k) for k in AN if key in AN[k]); raw_ = {k: AN[str(k)][key] for k in fr_}
    for k in fr_:
        nb = [raw_[j] for j in range(k - 6, k + 7) if j in raw_]
        AN[str(k)][key] = [round(sum(v[0] for v in nb) / len(nb), 1), round(sum(v[1] for v in nb) / len(nb), 1)]
json.dump(AN, open(os.path.join(OUT, 'anchors.json'), 'w'))
KEEP = {'screech', 'swoop', 'land_soft', 'gulp', 'puff', 'ouch', 'spit', 'grab', 'squeeze', 'pops', 'squirt', 'splat'}
EV7 = []
for t, k in sorted(EVENTS):                                      # v007-1: no wing whooshes, one scurry per dart, one shake, one land, the drop thud
    if k in KEEP and not (k == 'land_soft' and t > 40) and not (k == 'swoop' and any(abs(t - x) < 0.5 for x, _ in EV7)): EV7.append((t, k))
    elif k == 'scurry' and min(abs(t - 25.55), abs(t - 75.15)) < 0.05: EV7.append((t, k))
    elif k == 'shake' and not any(k2 == 'shake' for _, k2 in EV7): EV7.append((t, k))
    elif k == 'thud' and t > 70: EV7.append((t, k))
    elif k == 'snap' and t < 45: EV7.append((t, k))
print('SFX v007: %d of %d events kept' % (len(EV7), len(EVENTS)), flush=True)
json.dump([dict(t=round(t, 3), type=k) for t, k in EV7], open(os.path.join(OUT, 'sfx_events.json'), 'w'), indent=0)
json.dump(dict(vo_end=VO_END, fps=FPS, nf=NF, fps_out=60, f60=[2, 2 * NF + 1], tease60=dict(f0=2 * TZ0, n=2 * TZN, at=3.72, ouch=round(51.80 - 51.45 + 3.72, 3)), tease=dict(f0=TZ0, n=TZN, at=3.72, ouch=round(51.80 - 51.45 + 3.72, 3)), jet_clip=CLIP,
               beats=[dict(n=i + 1, t=b[0], frame=F(b[0] + max(b[7], 0.0) + 0.5 * ((BEATS[i + 1][0] if i + 1 < len(BEATS) else VO_END) - b[0] - b[7])))
                      for i, b in enumerate(BEATS)]), open(os.path.join(OUT, 'film_meta.json'), 'w'), indent=1)
LZ = set(liz.children_recursive) | {liz}
OUTF = list(range(1, NF + 1, 6)) + [NF] + list(range(F(57.0), F(64.0), 2)) + list(range(F(17.2), F(21.0), 2)) + list(range(F(44.2), F(46.5), 2)) + list(range(1, F(6.0), 2)) + list(range(F(50.0), F(52.6), 2))
OUTF = sorted(set(OUTF))
anim.key_outlines(OUTF, px=3.6, only={o for o in sc.objects if o not in LZ})
anim.key_outlines(OUTF, px=2.2, only=LZ)
# note 5: her outline fades away as she melts into the dirt (19.9-20.7 s), back at 22.1-22.5 s
def fadek(t):
    if t < 19.9 or t > 22.5: return 1.0
    if t < 20.7: return 1.0 - common.sm((t - 19.9) / 0.8)
    if t < 22.1: return 0.0
    return common.sm((t - 22.1) / 0.4)
for o in LZ:
    if o.type != 'MESH' or 'ink' not in o.modifiers or not o.animation_data or not o.animation_data.action: continue
    fc = o.animation_data.action.fcurves.find('modifiers["ink"].thickness')
    if not fc: continue
    vals = [(f, fc.evaluate(f)) for f in range(F(19.7), F(22.7) + 1)]
    for f, v in vals: fc.keyframe_points.insert(f, v)
    for kp in fc.keyframe_points:                              # scale EVERY key in the window (the outline keys sit on odd frames too)
        if F(19.7) <= kp.co[0] <= F(22.7):
            k_ = fadek((kp.co[0] - 1) / FPS) + 1e-4; kp.co[1] *= k_; kp.handle_left[1] *= k_; kp.handle_right[1] *= k_
    fc.update()
sc.frame_set(1)
# v008: the size hand's outline at a constant thickness (its keyed thickness ballooned as it scaled to/from 0)
_h = bpy.data.objects.get('size_hand')
if _h and _h.animation_data and _h.animation_data.action:
    for c_ in list(_h.animation_data.action.fcurves):
        if c_.data_path == 'modifiers["ink"].thickness': _h.animation_data.action.fcurves.remove(c_)
    _h.modifiers['ink'].thickness = 0.0008
# v008: unwrap every rotation_euler curve (a -pi -> +pi jump between two keys spins the object on the 60 fps in-between frame)
UNW = []
for act in bpy.data.actions:
    for c_ in act.fcurves:
        if not c_.data_path.endswith('rotation_euler') or len(c_.keyframe_points) < 2: continue
        kps = sorted(c_.keyframe_points, key=lambda k: k.co[0]); off = 0.0; prev = kps[0].co[1]; n_ = 0
        for kp in kps[1:]:
            v = kp.co[1] + off
            while v - prev > PI: off -= 2 * PI; v -= 2 * PI; n_ += 1
            while v - prev < -PI: off += 2 * PI; v += 2 * PI; n_ += 1
            d_ = v - kp.co[1]
            if d_: kp.co[1] = v; kp.handle_left[1] += d_; kp.handle_right[1] += d_
            prev = v
        if n_: c_.update(); UNW.append((act.name, c_.data_path, c_.array_index, n_))
print('UNWRAP %d curves: %s' % (len(UNW), UNW[:20]), flush=True)
# v008: keep-out report -- frames where a hawk wing (wrist) comes within 0.35 m of the lens
KO = []
for f in range(1, NF + 1):
    sc.frame_set(f); c_ = cam.matrix_world.translation
    dmin = min((P[k].matrix_world.translation - c_).length for k in ('wrL', 'wrR', 'shL', 'shR'))
    if dmin < 0.35: KO.append((round((f - 1) / FPS, 2), round(dmin, 3)))
print('KEEPOUT %d frames < 0.35 m: %s' % (len(KO), KO[:80]), flush=True)
# v008: per-frame camera clip_start -- at a fixed 0.005 m the flat ground layers (0.2-0.4 mm apart) z-fought in the high shots
sys.path.insert(0, HERE); import clip_fix; clip_fix.apply(sc, cam, NF, log=lambda m: print(m, flush=True))
sc.frame_set(1)
sc.render.fps = 60; sc.render.frame_map_old = 1; sc.render.frame_map_new = 2; sc.frame_start, sc.frame_end = 2, 2 * NF + 1   # 60 fps by time remap
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %.1f s  frames %d' % (time.time() - T0, NF), flush=True)
