# Texas horned lizard vs hawk, v005 (aadi's v004 notes 2026-12-03 + the coordinator's v005 shot list), on the LOOK B set and the r4 hawk.
#   blender -b --factory-startup --python build_v005.py -- OUT_DIR    -> OUT_DIR/film.blend, film_meta.json, anchors.json, sfx_events.json, stills.json
# Same VO, timeline and one gliding camera as v004 (build_film.py); what changed, by aadi's note number:
#  1 open close on the perched hawk's fierce face; on "lizard" the lens rises over its head (over-the-shoulder POV down at her) -> post draws the target lock
#  2 a 1 s flash-forward tease (her puffed, horns at the lens) spliced in post from the 'cam_tease' pass
#  3 a cartoon human hand beside her for size; arrows + one-word labels (FLAT ROUND BODY / HORNS / SPIKES) tracked in post from anchors.json
#  4 low angle up to the big sun (post adds the glow and rays); the ant lick is a side 3/4 close-up and each flick takes an ant
#  5 the camo zoom: push in from above until her pattern melts into the dirt, her outline fades away, then she blinks
#  6 the swoop banks and glides through space; after the miss it lands right by the bush and looks around ON SCREEN while she freezes
#  7 swallow: the hawk takes her head into its open beak; only its head + beak turn to glass; she gulps, puffs, the beak can't close, it spits her out
#  8 the blood cutaway: only HER HEAD turns to glass, the lens 10 cm from it (head >= 1/3 of the frame), skull, eye sockets, veins, pinch, bursts; steady
#  9 the jet: she faces the way the hawk flies, the hawk looks down at her, a tapering stream reaches its face in 8 frames; clip check vs the body
# 10 the carry is real flight: a wide banking loop over the set at walking-bird speed, then a low pass over the grass where it lets go
# 11 nasty: squeezed eyes, tongue out, hard head shakes flinging red drops (post adds green stink lines)
import bpy, sys, os, math, json, time
os.environ['LOOK_B'] = '1'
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
for o in [liz] + list(liz.children_recursive): o['kind'] = o.get('kind', 'char')
look_b.apply(roots=('hawk_root',), cool=(0.88, 0.92, 1.08), inner=0.9, smooth_skip=('_talon', '_claw', '_beak'))   # as the env r1 stills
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
for f_, s_ in ((1, 0.0), (F(6.05), 0.0), (F(6.30), 1.10), (F(6.45), 1.0), (F(8.55), 1.0), (F(8.80), 0.0)):
    HAND.scale = (1.25 * s_ + 1e-4,) * 3; HAND.keyframe_insert('scale', frame=f_)   # her rig is ~16 cm nose to tail: a big hand so 'smaller than your hand' reads
EVENTS += [(6.08, 'pop')]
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
H1 = Vector((-0.66, -0.24, 0.195))                                    # note 6: lands right by the bush after the miss
HL = Vector((-0.92, -0.02, 0.195)); HP = Vector((1.24, -0.07, 0.195)); HP2 = Vector((1.12, -0.08, 0.195))
KEYS = [(0.0, BR), (21.0, BR), (21.6, BR + Vector((0.45, -0.45, 0.45))), (22.64, Vector((-0.45, 0.30, 1.45))),
        (23.40, Vector((0.15, -0.15, 1.35))), (24.10, Vector((-0.20, -0.55, 1.05))), (25.10, Vector((-0.74, -0.16, 0.30))),
        (25.55, Vector((-0.86, -0.06, 0.22))), (26.05, Vector((-0.60, 0.25, 0.55))), (26.60, Vector((-0.30, 0.05, 0.62))),
        (27.05, Vector((-0.42, -0.30, 0.40))), (27.45, Vector((-0.60, -0.26, 0.24))), (27.75, H1), (30.70, H1),
        (30.95, H1.lerp(HL, 0.5) + Vector((0, 0, 0.16))), (31.25, HL), (34.30, HL), (34.70, HL + Vector((0.25, -0.05, 0.45))), (35.30, Vector((0.10, 0.25, 1.80))),
        (36.10, Vector((0.85, 0.55, 2.00))), (37.40, Vector((1.35, 0.40, 1.70))), (38.60, Vector((1.65, -0.20, 1.60))),
        (39.80, Vector((1.20, -0.60, 1.50))), (41.00, Vector((0.60, -0.30, 1.40))), (42.20, Vector((0.95, 0.30, 1.20))),
        (43.10, Vector((1.55, 0.20, 0.60))), (43.60, Vector((1.38, -0.04, 0.26))), (43.95, HP), (44.10, HP), (44.70, HP2), (52.40, HP2)]
GRIP_T = 53.9; REL_T = 73.45
def ctrl(t):
    if t < 21.0:                                                # perched, fierce: scanning, then locked on her from "lizard" (1.5 s)
        yaw = 0.22 * math.sin(t * 1.4) if t < 1.3 else (0.30 * math.sin(t * 0.9) if t > 6.0 else 0.0)
        return dict(amp=0.0, spread=0.0, legs=1.0, grip=0.7, fan=0.3, heading=2 * PI + H0, look=(yaw, 0.12 if t < 1.3 else (0.45 if t < 6.0 else 0.2)))
    if t < 21.6: return dict(amp=0.9, rate=3.6, spread=1.0, legs=max(0.0, 1.0 - (t - 21.0) / 0.4), fan=0.6)
    if t < 24.1: return dict(amp=0.3 if t < 22.4 else 0.0, rate=2.8, spread=1.0, fan=0.5, look=(0.0, 0.5))      # glide
    if t < 25.6: return dict(amp=0.0, spread=0.7, legs=min(2.0, (t - 24.1) / 0.6 * 2.0), grip=0.0, fan=0.9, pitch=0.2, look=(0.0, 0.4))
    if t < 26.4: return dict(amp=0.9, rate=4.0, spread=1.0, legs=max(0.0, 2.0 - (t - 25.6) * 2.5), fan=0.8)
    if t < 27.3: return dict(amp=0.1, rate=2.6, spread=1.0, fan=0.6, look=(0.0, 0.5))                           # banking glide round the bush
    if t < 27.75: return dict(amp=0.7, rate=4.0, spread=1.0, legs=1.6, grip=0.2, fan=1.0, pitch=-0.45)
    if t < 30.7:                                                # stands by the bush, looks around (she is frozen 0.6 m away)
        k = min(1.0, (t - 27.75) / 0.35)
        return dict(amp=0.0, spread=1.0 - k, legs=1.6 - 0.6 * k, pitch=-0.45 * (1 - k), grip=0.5, heading=2.75, look=(0.85 * math.sin((t - 28.1) * 1.6), 0.25), fan=0.4)
    if t < 31.25: return dict(amp=0.6, rate=4.0, spread=1.0, legs=1.5, grip=0.2, fan=0.9, pitch=-0.3, heading=2.6)    # a short hop-flight: "the hawk lands"
    if t < 34.3:
        k = min(1.0, (t - 31.25) / 0.35); kk = min(1.0, (t - 31.25) / 0.25)
        return dict(amp=0.0, spread=1.0 - k, legs=1.5 - 0.5 * kk, pitch=-0.3 * (1 - kk), grip=0.5, heading=2.45, look=(0.75 * math.sin((t - 31.6) * 1.9), 0.3), fan=0.4)
    if t < 35.3: return dict(amp=0.9, rate=3.8, spread=1.0, legs=max(0.0, 1.0 - (t - 34.3) / 0.4), fan=0.6)
    if t < 43.1: return dict(amp=0.12 if t < 36.5 else 0.0, rate=2.6, spread=1.0, fan=0.5, look=(0.0, 0.55))
    if t < 43.95: return dict(amp=0.6 if t > 43.6 else 0.0, rate=4.0, spread=1.0 if t > 43.4 else 0.8, legs=1.6, grip=0.1, fan=1.0, pitch=-0.45 if t > 43.6 else 0.15)
    if t < 44.3: k = (t - 43.95) / 0.35; return dict(amp=0.0, spread=1.0 - k, legs=1.6 - 0.6 * min(1.0, k * 1.4), pitch=-0.45 * (1 - min(1.0, k * 1.4)), grip=0.4, fan=0.6, heading=PI)
    return dict(amp=0.0, spread=0.0, legs=1.0, grip=0.4, heading=PI, fan=0.4)   # 44.3 on: re-keyed by the swallow block
st = fly_b(1, F(52.4), [(F(t), tuple(p)) for t, p in KEYS], lambda f: ctrl((f - 1) / FPS), heading0=2 * PI + H0)
chars.hawk_expression(hk, 'determined', frame=1); chars.hawk_expression(hk, 'determined', frame=F(44.0))
EVENTS += [(21.05, 'wings'), (24.2, 'swoop'), (25.6, 'wings'), (27.5, 'wings'), (27.75, 'land_soft'), (30.72, 'wings'), (31.25, 'land_soft'),
           (34.35, 'wings'), (43.15, 'swoop'), (43.7, 'wings'), (43.95, 'land_soft')]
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
TA, TS, TL, TSP = 44.30, 44.70, 45.25, 50.36                    # approach, snap (beak on her head), lift her up head-first, spit
HOLD = HP2 + Vector((0.03, 0.0, 0.0))
def hold_pose(f, t, wob=0.0, lk=0.12, pb=0.10, loc=None):
    chars.hawk_pose(hk, f, tuple(loc or HOLD), heading=PI, pitch=pb, flap=0.0, amp=0.0, spread=0.0, legs=1.0, grip=0.4, look=(wob, lk), fan=0.4)
for f in range(F(TA), F(52.4) + 1):
    t = (f - 1) / FPS
    if t < TS: u = common.sm((t - TA) / (TS - TA)); swallow_pose(f, HP2.lerp(LSW, u), KSW * u)
    elif t < TL:                                                # lifts her off the sand, head-first in its beak
        u = common.sm((t - TS) / (TL - TS)); hold_pose(f, t, lk=KSW + (0.12 - KSW) * u, pb=PBS + (0.10 - PBS) * u, loc=LSW.lerp(HOLD, u))
    elif t < TSP:                                               # gulping at her: head tosses up to work her down, then wedged
        toss = max(0.0, math.sin((t - TL) * 4.2)) ** 2
        hold_pose(f, t, wob=0.06 * math.sin((t - TL) * 7.0) * (1.0 if t > 46.2 else 0.5), lk=0.12 - 0.30 * toss * (1.0 if t < 47.6 else 0.6))
    else:                                                       # spit: head flicks forward-down, then it stands cocking its head (too wide)
        u = common.sm((t - TSP) / 0.30); k = min(1.0, (t - TSP - 0.3) / 1.2) if t > TSP + 0.3 else 0.0
        hold_pose(f, t, wob=0.45 * math.sin((t - TSP - 0.4) * 2.4) * k, lk=0.12 + 0.35 * u * (1 - k) + 0.3 * k, pb=0.10 + 0.2 * u * (1 - k))
for t_, a_ in ((TA, 0.0), (44.58, 0.70), (TS, 0.55), (46.2, 0.55), (47.6, 0.95), (48.2, 0.86), (48.6, 0.97), (49.2, 0.86), (49.6, 0.98), (TSP, 0.95), (TSP + 0.10, 1.20), (TSP + 0.6, 0.0)):
    jaw(F(t_), a_)
jaw(F(TA) - 1, 0.0)
# her: on the sand until the snap, then hanging head-first from the beak (snout in its gape), puffing; spat out, she drops
M0_ = motion.info(liz)
def key_liz_full(f, loc, rot, droop=0.012):
    liz.location = loc; liz.rotation_euler = rot; liz.keyframe_insert('location', frame=f); liz.keyframe_insert('rotation_euler', frame=f)
    R = Euler(rot).to_matrix()
    for ln, rest in M0_['legs'].items():
        ik = M0_['ikobj'][ln]; ik.location = Vector(loc) + R @ (Vector(rest) * M0_['s']) + Vector((0, 0, -droop)); ik.keyframe_insert('location', frame=f)
sc.frame_set(F(TS)); G0 = Vector(liz.location); H0L = liz.rotation_euler.z
SNOUT = Vector(liz.data.bones['head'].tail_local) * liz.scale.x
ELEV = 1.20
def attach(f, el):
    sc.frame_set(f); tgt = JAW.matrix_world @ Vector((0.004, 0.0, 0.003)); rot = (0.0, -el, H0L)
    return tgt - Euler(rot).to_matrix() @ SNOUT, rot
for f in range(F(TS), F(TSP) + 1):
    t = (f - 1) / FPS; u = common.sm((t - TS) / 0.35); el = ELEV * u + 0.06 * math.sin(t * 5.0) * u
    la, ra = attach(f, el); key_liz_full(f, G0.lerp(la, u), (0.0, -el, H0L), droop=0.004 + 0.02 * u)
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
EVENTS += [(44.6, 'snap'), (TSP, 'spit'), (45.3, 'wings')]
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
GH_HK = ghost_mats(HKHEAD, F(44.45), F(50.95), rim=(0.55, 0.85, 1.0))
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
REL = Vector((GX - 0.30, GY - 0.10, 0.36))                       # lets go low over the grass edge
# note 9 (r2): a hawk eats on the ground. It flies her round the set, lands on open sand pinning her under its feet and bends
# down to tear at her -- its face right above her head, in front of its breast -- and THAT is when the jet hits it.
# Then it flies off with her, shaking its head, and lets her go low over the grass ("lets go of her ... she drops to the sand").
LANDJ = Vector((0.55, 0.35, 0.22)); TLJ, TOJ = 63.0, 69.75          # open sand west of the puddle (a creosote stood on the r1 spot)
CARRY = [(GRIP_T, GP), (GRIP_T + 1.2, GP + Vector((0.10, 0.05, 0.35))), (56.6, Vector((1.55, 0.75, 0.95))), (58.8, Vector((1.05, 1.55, 1.15))),
         (61.0, Vector((1.40, 0.55, 0.95))), (62.2, Vector((1.00, 0.45, 0.50))), (TLJ, LANDJ), (TOJ, LANDJ),
         (70.5, Vector((0.95, 0.20, 0.50))), (71.6, Vector((1.45, 0.00, 0.55))), (72.6, Vector((1.75, -0.05, 0.45))), (REL_T, REL)]
def shake(t):                                                   # starts once the jet has landed, so the face holds still for it
    if t < 66.75: return 0.0
    k = min(1.0, (t - 66.75) / 0.3); return k * (0.55 * math.sin((t - 64.6) * 17.0) if t < 69.7 else 0.48 * math.sin((t - 64.6) * 15.0) if t < 73.3 else 0.2 * math.sin((t - 64.6) * 12.0))
def ctrl_c(f):
    t = (f - 1) / FPS
    glide = 57.6 < t < 62.0                                      # cutaway: long glide (steady)
    if 62.0 <= t < TLJ: return dict(amp=0.7, rate=4.0, spread=1.0, legs=1.3, grip=1.0, fan=1.0, pitch=-0.45, look=(0.0, 0.5))   # flares to land
    if TLJ <= t < TOJ: return dict(amp=0.0, spread=0.0, legs=1.0, grip=1.0, fan=0.5, look=(shake(t), 0.6))   # re-keyed below
    return dict(amp=0.25 if glide else 0.85, rate=3.6 if glide else 4.0, spread=1.0, legs=1.7 - 0.4 * min(1.0, (t - GRIP_T) / 1.0) if t < TLJ else 1.4,
                grip=1.0, look=(shake(t), 0.75 if t < TLJ else 0.30), fan=0.9, pitch=-0.25)
st2 = fly_b(fg + 1, fr, [(F(t), tuple(p)) for t, p in CARRY], ctrl_c, state=dict(phase=phase, heading=PI, roll=0.0), bank=0.45)
HDJ = hk.animation_data.action.fcurves.find('rotation_euler', index=2).evaluate(F(TLJ) - 1)
for f in range(F(TLJ), F(TOJ) + 1):                             # on the ground, standing on her: folds, bends down to her head, gets the jet
    t = (f - 1) / FPS; kf = common.sm((t - TLJ) / 0.35); w = common.sm((t - 63.2) / 0.45) * (1 - common.sm((t - 67.3) / 0.5))
    chars.hawk_pose(hk, f, tuple(LANDJ), heading=HDJ, pitch=-0.45 * (1 - kf) + 0.45 * w, flap=0.0, amp=0.0, spread=1.0 - kf, legs=1.3 - 0.3 * kf, grip=1.0,
                    look=(shake(t) * (1 - 0.5 * w), 0.35 + 1.0 * w), fan=0.5)
EVENTS += [(62.3, 'wings'), (TLJ, 'land_soft'), (TOJ, 'wings')]
chars.hawk_expression(hk, 'determined', frame=fg); chars.hawk_expression(hk, 'scared', frame=F(64.35)); chars.hawk_expression(hk, 'sleepy', frame=F(67.6))
EVENTS += [(55.0, 'wings'), (61.2, 'wings'), (66.8, 'shake'), (69.9, 'shake'), (71.2, 'shake')]
M_ = motion.info(liz)
def key_liz(f, loc, hd, dz_feet=-0.004):
    liz.location = loc; liz.rotation_euler = (0.0, 0.0, hd); liz.keyframe_insert('location', frame=f); liz.keyframe_insert('rotation_euler', frame=f)
    R = Euler((0, 0, hd)).to_matrix()
    for ln, rest in M_['legs'].items():
        ik = M_['ikobj'][ln]; ik.location = Vector(loc) + R @ (Vector(rest) * M_['s']) + Vector((0, 0, dz_feet)); ik.keyframe_insert('location', frame=f)
def hawk_hd(f): return hk.animation_data.action.fcurves.find('rotation_euler', index=2).evaluate(f)
key_liz(fg - 1, liz_at, liz_hd, 0.0)
for f in range(fg, fr + 1):                                     # note 9: it turns her in its talons to face the way it flies (her eyes under its face)
    t = (f - 1) / FPS; a = ankles(f); hd = hawk_hd(f)
    u = common.sm((t - (GRIP_T + 0.3)) / 1.4); rel = (liz_hd - PI) * (1 - u)        # at the grab she faces it (PI apart); then aligned
    wl = common.sm((t - (TLJ - 0.2)) / 0.4) * (1 - common.sm((t - TOJ) / 0.3))   # pinned on the sand: her head out in front of its breast (talons on her hips)
    a = a + Vector((math.cos(hd), math.sin(hd), 0.0)) * 0.22 * wl
    key_liz(f, (a.x, a.y, max(G(a.x, a.y), a.z - 0.030)), hd + rel, dz_feet=-0.004 - 0.008 * min(1.0, (t - GRIP_T) / 0.6))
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
def to_head(o):
    mw = o.matrix_world.copy(); o.parent = liz; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_world = mw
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
def hk_face(f):
    sc.frame_set(f); return P['neck'].matrix_world @ Vector((0.075, 0.0, 0.030))
def eye_src(f):
    sc.frame_set(f); face_ = hk_face(f)
    return min((e.matrix_world.translation for e in EYES), key=lambda p: (p - face_).length) if EYES else liz.matrix_world.translation
J0, J1 = 63.95, 66.4
HKBODY = [o for o in hk.children_recursive if o.type == 'MESH' and o not in set(P['neck'].children_recursive) and not o.hide_render]
def jet_pts(f, bl, n=12):
    """the stream's centre line at frame f: eye -> face, bowed by bl (a vector in the hawk's own frame)"""
    a = eye_src(f); b = hk_face(f); ab = b - a; aw = hk.matrix_world.to_3x3().normalized() @ Vector(bl)
    aw -= ab.normalized() * aw.dot(ab.normalized())
    return [a.lerp(b, k / n) + aw * 4 * (k / n) * (1 - k / n) for k in range(n + 1)]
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
# pick the bow (in the hawk's frame) that keeps the whole jet clear of its body
SAMPLES = list(range(F(J0), F(J1) + 9, 6)); BEST = None
for bl in [(m * dx, 0.0, m * dz) for m in (0.02, 0.04, 0.06) for dx, dz in ((1, 0), (0.7, -0.7), (0.7, 0.7), (0, -1))]:
    tot = 0; mn = 9.0
    for f in SAMPLES:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); h_, w_ = clip_score(f, bl, dg); tot += h_; mn = min(mn, w_)
    key_ = (tot, -mn, abs(bl[0]) + abs(bl[2]))
    if BEST is None or key_ < BEST[0]: BEST = (key_, bl)
BOW = BEST[1]; print('jet bow %s: sampled hits %d, min clearance %.4f' % (BOW, BEST[0][0], -BEST[0][1]), flush=True)
import random as _rj; JR = _rj.Random(5)
def jet(name, f0, f1, n, r0, r1, tf):
    M = common.toon('blood', '#b3121b')
    for i in range(n):
        d = common.prim('uv_sphere', name, (0, 0, -5), (r0, r0, r0), M, segments=10, ring_count=6); d['kind'] = 'fx'
        common.vis(d, 1, False); t0 = f0 + (f1 - f0) * i / n; jv = Vector((JR.uniform(-1, 1), JR.uniform(-1, 1), JR.uniform(-1, 1))); rk = JR.uniform(0.7, 1.3)
        for k in range(tf + 1):
            f = int(round(t0)) + k; u = k / tf; pts = jet_pts(f, BOW, n=tf)
            dv = pts[min(k + 1, tf)] - pts[max(k - 1, 0)]; br = common.sm((u - 0.45) / 0.55)          # thin stream at the lid, breaking into a spray near the face
            p = pts[k] + (jv - dv.normalized() * jv.dot(dv.normalized())) * 0.009 * br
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
# the hawk flies off and back to its branch (the film loops on the perched hawk)
END = [(REL_T, REL), (74.2, REL + Vector((0.20, 0.25, 0.45))), (75.5, Vector((1.20, 0.90, 1.40))), (77.0, Vector((0.10, 1.40, 1.75))),
       (78.3, Vector((-1.30, 1.25, 1.75))), (79.0, BR + Vector((0.45, -0.10, 0.20))), (VO_END, BR)]
def ctrl2(f):
    t = (f - 1) / FPS
    if t < 74.2: return dict(amp=0.9, rate=4.2, spread=1.0, legs=1.0, grip=0.0, fan=0.9, look=(shake(t), 0.3), pitch=-0.3)
    if t < 78.6: return dict(amp=0.6 if t < 76.0 else 0.2, rate=3.6, spread=1.0, legs=0.0, fan=0.6)
    if t < 79.2: k = (t - 78.6) / 0.6; return dict(amp=0.6, rate=4.0, spread=1.0, legs=1.6 * k, grip=0.0, fan=0.6 + 0.4 * k, pitch=-0.45 * k)
    k = min(1.0, (t - 79.2) / 0.25); return dict(amp=0.0, spread=1.0 - k, legs=1.6 - 0.6 * k, grip=0.7 * k, fan=0.5, pitch=-0.45 * (1 - k), heading=2 * PI + H0)
fly_b(fr + 1, NF, [(F(t), tuple(p)) for t, p in END], ctrl2, state=dict(phase=st2['phase'], heading=st2['heading'], roll=st2['roll']))
EVENTS += [(73.5, 'wings'), (79.0, 'wings'), (79.25, 'land_soft')]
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
for f in list(range(1, F(5.0))):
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
    if s == 'Hd': return avg(HEADP, f, 8)
    if s == 'FACE': return avg(FACEP, f, 6)
    if s == 'G': return avg(GAPE, f, 6)
    if s == 'J': return avg(JETM, f, 6)
    if s == 'MO': return avg(MOUTH, f, 5)
    if s == 'L': return smooth('L', f, 6) + Vector((0, 0, 0.012))
    if s == 'H': return smooth('H', f, 3)
    if s == 'M': return (smooth('L', f, 6) + smooth('H', f, 4)) / 2
    return Vector(s)
def hawkframe(v): return HFWD * v[0] + HSIDE * v[1] + Vector((0, 0, v[2]))
# (t0, subject, camera offset, aim offset, lens, push from->to, local, glide s). local='HF': offsets in the perched hawk's frame
BEATS = [(0.00, 'FACE', (0.30, 0.14, 0.0), (0, 0, 0.022), 45, (1.00, 0.80), 'HF', 0.0),       # 1 close on its fierce face
         (1.45, 'OTS', None, None, 70, (1.00, 0.92), 'HF', 0.75),                            # 1 "lizard": up over its head, POV down at her (post: target lock)
         (4.95, 'L', (0.26, -0.40, 0.14), (0, 0, 0.02), 32, (1.00, 0.85), False, 0.0),       # (after the tease) than she looks
         (5.96, 'L', (0.08, -0.36, 0.30), (0.075, 0.02, 0.0), 30, (1.00, 0.92), False, 0.5),  # 3 smaller than your hand (hand beside her)
         (8.82, 'L', (0.04, -0.10, 0.46), (0, 0, 0.00), 35, (1.00, 0.88), False, 0.8),       # 3 flat, round body (arrow)
         (10.56, 'L', (0.30, -0.12, 0.10), (0.05, 0, 0.012), 40, (1.00, 0.60), True, 0.5),   # 3 horns (arrow)
         (12.56, 'L', (-0.26, -0.22, 0.16), (0, 0, 0.01), 38, (1.00, 0.70), True, 0.5),      # 3 spikes (arrow)
         (14.76, 'SUN', None, None, 20, (1.00, 0.92), False, 0.6),   # 4 low angle up to the hot sun
         (17.30, 'MO', (0.05, -0.16, 0.06), (-0.02, 0, 0.0), 40, (1.00, 0.92), True, 0.3),  # 4 the ant lick, side 3/4
         (18.82, 'L', (0.00, -0.10, 0.34), (0.02, 0, 0.0), 35, (1.00, 0.42), False, 0.5),    # 5 zoom in until she melts into the dirt
         (22.64, 'M', (0.20, -2.30, 0.30), (0, 0, 0.0), 24, (1.00, 0.85), False, 0.6),       # 6 the swoop
         (25.50, 'M', (0.10, -1.45, 0.40), (0, 0, 0.0), 26, (1.00, 0.92), False, 0.5),       # 6 she darts under the bush; it banks round
         (27.04, 'M', (0.05, -1.10, 0.28), (0, 0, 0.0), 28, (1.00, 0.92), False, 0.5),       # 6 it lands by the bush; she flattens
         (29.30, 'CAMO', None, None, 40, (1.00, 0.92), False, 0.5),   # camouflage (label); the hawk behind her
         (30.96, 'M', (0.25, -1.30, 0.45), (0, 0, 0.0), 30, (1.00, 0.90), False, 0.5),       # the hawk lands, looks around
         (32.90, 'H', (0.85, -0.75, 0.35), (-0.30, 0.25, -0.10), 30, (1.00, 0.90), False, 0.5),
         (34.30, 'H', (0.40, -1.70, -0.10), (0, 0, 0.25), 26, (1.00, 1.00), False, 0.5),
         (35.06, (1.00, 0.05, 0.0), (0.20, -1.55, 0.75), (0, 0, 0.0), 26, (1.00, 0.90), False, 0.9),
         (37.04, 'M', (0.30, -2.50, 0.30), (0, 0, 0.0), 24, (1.00, 0.92), False, 0.6),
         (39.84, 'L', (0.00, -0.12, 0.40), (0, 0, 0.0), 35, (0.90, 1.55), False, 0.6),
         (43.08, 'M', (0.10, -1.00, 0.25), (0, 0, 0.0), 30, (1.00, 0.90), False, 0.5),       # it drops down
         (44.40, 'G', (0.02, -0.30, 0.05), (0, 0, 0.0), 38, (1.00, 0.85), False, 0.4),       # 7 her head in its glass beak
         (45.92, 'L', (-0.32, -0.24, 0.10), (0.02, 0, 0.03), 34, (1.00, 0.80), False, 0.6),  # 7 the lens moves to her gulping, puffing
         (49.76, 'M', (0.15, -1.05, 0.14), (0, 0, 0.02), 30, (1.00, 0.90), False, 0.5),      # 7 too wide: spat out
         (52.38, 'M', (0.30, -1.60, 0.30), (0, 0, 0.0), 28, (1.00, 0.92), False, 0.5),       # grabs her in its talons
         (55.06, 'L', (0.20, -0.65, 0.05), (0, 0, 0.04), 32, (1.00, 0.85), True, 0.5),       # 10 carried off (real flight)
         (57.70, 'Hd', (0.05, -0.095, 0.035), (0.0, 0, -0.002), 50, (1.00, 0.95), True, 0.5),   # 8 her glass head, close (orbit)
         (60.12, 'Hd', (0.085, -0.055, 0.030), (0.0, 0, -0.002), 50, (0.95, 0.90), True, 1.4),
         (63.62, 'J', (0.30, -0.28, 0.02), (0, 0, 0.0), 32, (1.00, 0.90), True, 0.4),   # from in front and below: the wings can't block it         # 9 the jet, side on
         (66.28, 'H', (0.55, -0.30, 0.12), (0.10, 0, -0.03), 35, (1.00, 0.88), True, 0.5),
         (67.72, 'H', (0.45, 0.45, 0.05), (0.10, 0, -0.05), 35, (1.00, 0.90), True, 0.6),
         (69.72, 'H', (0.42, -0.36, 0.10), (0.12, 0, 0.08), 34, (1.00, 0.88), True, 0.5),     # 11 nasty: face, tongue, flung drops
         (73.70, 'L', (0.10, -0.45, 0.16), (0, 0, 0.0), 35, (1.00, 0.90), False, 0.4),
         (75.10, 'L', (0.22, -0.60, 0.20), (0, 0, 0.0), 32, (1.00, 0.92), False, 0.4),
         (76.16, 'L', (0.05, -0.40, 0.18), (0, 0, 0.0), 35, (1.00, 0.90), False, 0.4),
         (77.34, 'H', (1.10, -0.60, 0.20), (0, 0, 0.0), 30, (1.00, 0.92), False, 1.1)]   # it flies home to its branch
NOLOWER = set()
def frame_of(b, f):
    t0, s, off, aim, lens, push, local, _ = BEATS[b]; t1 = BEATS[b + 1][0] if b + 1 < len(BEATS) else VO_END
    u = max(0.0, min(1.0, ((f - 1) / FPS - t0) / max(1e-3, t1 - t0))); k = push[0] + (push[1] - push[0]) * (u * u * (3 - 2 * u))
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
        key = 'L' if s in ('L', 'Hd', 'MO') else 'H'; R = Euler((0, 0, smooth_hd(key, f, 14 if s == 'Hd' else 10))).to_matrix(); o = R @ o; a = R @ a
    return c + o, c + a, lens
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.clip_start = 0.005; cam.data.clip_end = 3000
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0
BT = [b[0] for b in BEATS]
def cam_at(f):
    t = (f - 1) / FPS; b = max(i for i, t0 in enumerate(BT) if t0 <= t + 1e-6); L1, A1, l1 = frame_of(b, f)
    g = BEATS[b][7]
    if b > 0 and g > 0 and t < BT[b] + g:
        L0_, A0_, l0 = frame_of(b - 1, f); u = (t - BT[b]) / g; s_ = u * u * (3 - 2 * u)
        lift = 0.12 * math.sin(PI * s_) * max(0.2, (L1 - L0_).length)
        return L0_.lerp(L1, s_) + Vector((0, 0, lift)), A0_.lerp(A1, s_), l0 + (l1 - l0) * s_
    return L1, A1, l1
HMESH = [o for o in hk.children_recursive if o.type == 'MESH' and not o.hide_render]
def clear_d(t):
    if t < 1.4: return 0.22
    if t < 4.95: return 0.06                                     # the over-the-shoulder POV keeps its crown in the foreground on purpose                         # the perched face close-up / over its shoulder (wings folded)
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
for f in range(1, NF + 1):
    loc, aim, lens = RAW[f]; loc = RAW[f][0] + DEL[f]; t = (f - 1) / FPS
    if not (57.4 < t < 63.6 or 14.76 < t < 18.8 or t < 4.95 or 66.28 < t < 73.7 or 29.3 < t < 30.96): aim = aim - Vector((0, 0, (loc - aim).length * (18.0 / lens) * 0.20))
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
# note 2: the tease pass (rendered on its own with the hawk hidden; post splices it in at 3.85-4.85 s)
TZ0 = F(51.3); TZN = 30
ct = bpy.data.objects.new('cam_tease', bpy.data.cameras.new('cam_tease')); sc.collection.objects.link(ct); ct.data.clip_start = 0.005; ct.data.clip_end = 3000
ct.data.sensor_fit = 'VERTICAL'; ct.data.sensor_height = 36.0
for k in range(TZN + 1):
    f = TZ0 + k; sc.frame_set(f); hp_ = liz.matrix_world @ liz.pose.bones['head'].matrix @ Vector((0, liz.pose.bones['head'].length, 0))
    hd_ = HD[('L', f)]; fw = Vector((math.cos(hd_), math.sin(hd_), 0)); u = k / TZN
    loc = hp_ + fw * (0.115 - 0.035 * common.sm(u)) + Vector((0, 0, 0.003)) + Vector((-fw.y, fw.x, 0)) * 0.015   # low and close: she fills the frame, horns at the lens
    anim.key_cam(ct, f, tuple(loc), tuple(hp_ - fw * 0.05 + Vector((0, 0, 0.022))), 30)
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
SPN = sorted([o for o in liz.children_recursive if '_spine' in o.name], key=lambda o: o.name)
AN = {}
def put(f, key, wp):
    p = w2c(sc, cam, wp)
    if p.z > 0: AN.setdefault(str(f), {})[key] = [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)]
WIN = [(1.3, 3.9, 'lizard'), (8.7, 10.4, 'body'), (10.45, 12.5, 'horns'), (12.45, 14.6, 'spikes'), (14.6, 17.4, 'sun'), (29.25, 31.0, 'lizard'), (69.6, 73.5, 'hface')]
for t0, t1, key in WIN:
    for f in range(F(t0), F(t1) + 1):
        sc.frame_set(f)
        if key == 'lizard': wp = liz.matrix_world.translation + Vector((0, 0, 0.012))
        elif key == 'body': wp = liz.matrix_world.translation + Vector((0, 0, 0.022))
        elif key == 'horns': wp = HORN.matrix_world @ Vector((0, 0, 0)) if HORN else liz.matrix_world.translation
        elif key == 'spikes': wp = sum((o.matrix_world.translation for o in SPN[:40]), Vector()) / max(1, len(SPN[:40])) + Vector((0, 0, 0.01))
        elif key == 'sun': wp = SUNP
        else: wp = P['neck'].matrix_world @ Vector((0.03, 0.0, 0.05))
        put(f, key, wp)
        if key == 'horns' and HORN:                             # the horn tip too (the arrow points at the tip)
            put(f, 'horntip', HORN.matrix_world @ Vector(max((v.co for v in HORN.data.vertices), key=lambda c: c.z)))
json.dump(AN, open(os.path.join(OUT, 'anchors.json'), 'w'))
json.dump([dict(t=round(t, 3), type=k) for t, k in sorted(EVENTS)], open(os.path.join(OUT, 'sfx_events.json'), 'w'), indent=0)
json.dump(dict(vo_end=VO_END, fps=FPS, nf=NF, tease=dict(f0=TZ0, n=TZN, at=3.85), jet_clip=CLIP,
               beats=[dict(n=i + 1, t=b[0], frame=F(b[0] + max(b[7], 0.0) + 0.5 * ((BEATS[i + 1][0] if i + 1 < len(BEATS) else VO_END) - b[0] - b[7])))
                      for i, b in enumerate(BEATS)]), open(os.path.join(OUT, 'film_meta.json'), 'w'), indent=1)
LZ = set(liz.children_recursive) | {liz}
OUTF = list(range(1, NF + 1, 6)) + [NF] + list(range(F(57.0), F(64.0), 2)) + list(range(F(17.2), F(21.0), 2)) + list(range(F(44.2), F(46.5), 2))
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
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %.1f s  frames %d' % (time.time() - T0, NF), flush=True)
