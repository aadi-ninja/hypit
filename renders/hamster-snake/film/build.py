# Hamster vs whip snake: full-film ANIMATIC build (gate 4, 2026-12-07), locked script + locked VO (121.5 s), approved look
# (key frames + motion test v1). One timeline in seconds for the whole film; three set builds share it, each animating and
# rendering only its own windows. Between builds the camera follows her INTO the dark burrow door (or up the shaft) and the
# post pass dips through black there, so there is never a plain scene cut.
#   blender -b --factory-startup --python build.py -- OUT_DIR part=surface|cutaway|dawn [quick]
# Writes OUT_DIR/<part>.blend + OUT_DIR/shots_<part>.json (windows, labels with pixel tracks, dips) for post_film.py.
# Weak spots from the key-frames gate handled here: no surface->burrow hard cut (dive into the door + dip), snake framed big in
# the chase (camera beside / behind its head), milder dive squash over more frames, the camera rises above the fallen branch
# while she runs under it, the snake's mouth line no longer curls up into a grin (cast.py).
import bpy, bmesh, sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..')); SRC = os.path.join(ROOT, 'src')
for p in (SRC, os.path.normpath(os.path.join(ROOT, '..', 'library', 'motion')), os.path.normpath(os.path.join(ROOT, '..', 'wombat', 'src')),
          os.path.normpath(os.path.join(ROOT, '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); PART = OPT.get('part', 'surface'); QUICK = 'quick' in argv
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, field, sky, look, common, motion, stage, home
from lib3 import key_outlines
from rigbase import set_expression
from motion import apply
from stage import pose_rigid, jump_to, bone_pitch, SlideSnake, glass, pouch_organs, hide_except
from mathutils import Vector, Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view
V = Vector
FPS = 30; DUR = 121.6
def F(t): return int(round(t * FPS)) + 1
NF = F(DUR) - 1
WINDOWS = dict(surface=[(0.0, 51.0), (99.7, 106.35), (115.6, DUR)], cutaway=[(51.0, 89.45), (106.35, 115.6)], dawn=[(89.45, 99.7)])
WIN = WINDOWS[PART]
DIPS = [(50.85, 0.17), (89.45, 0.17), (99.7, 0.17), (106.35, 0.17), (115.6, 0.17)]   # black dips (post), centre/half
def inwin(t): return any(a <= t < b for a, b in WIN)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 4; sc.frame_start, sc.frame_end = 1, NF
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-30)); sc.collection.objects.link(so)
sky.STATES['field'] = ('#d6efff', '#5aa2e0', 0.0); sky.STATES['colddawn'] = ('#ffd7b8', '#6f9bd6', -0.15)
sky.build('world'); sky.set_state('colddawn' if PART == 'dawn' else 'field')
G = field.G
ham = cast.hamster('hamster'); look.fur(bpy.data.materials['zone_hamster_body'], along=40, across=130, dark=(0.8, 0.78, 0.82), light=(1.12, 1.1, 1.06))
look.pass2(bodies=('hamster_body',))
HKIDS = [ham] + list(ham.children_recursive)
def A(rig, action, t0, t1, **kw): return apply(rig, action, (F(t0), F(t1) - 1), ground=kw.pop('ground', G), **kw)
def expr(name, t): set_expression(ham, name, frame=F(t))
def pouch(v, t): cast.set_pouch(ham, v, frame=F(t))
def vis(objs, ranges):
    hide_except([o for o in objs if not o.name.endswith('_tongue')], ranges, F)
def snake_vis(sn, ranges):
    vis(sn.parts, ranges)
    if sn.tongue: sn.tongue.hide_render = True; sn.tongue.keyframe_insert('hide_render', frame=1)
def flick(sn, t, n=2, gap=10):
    for k in range(n):
        a = F(t) + k * gap
        sn.tongue.hide_render = False; sn.tongue.keyframe_insert('hide_render', frame=a)
        sn.tongue.hide_render = True; sn.tongue.keyframe_insert('hide_render', frame=a + 5)

# ---- route geometry for camera targets (polyline approximation of the snake's curve)
def plen(P): return sum((V(b) - V(a)).length for a, b in zip(P[:-1], P[1:]))
def along(P, s):
    P = [V(p) for p in P]; s = max(0.0, s)
    for a, b in zip(P[:-1], P[1:]):
        L = (b - a).length
        if s <= L: return a.lerp(b, s / max(L, 1e-6))
        s -= L
    return P[-1].copy()
class Snake:
    """SlideSnake + a time -> head-position table (keys linear), so the camera and labels know where the head is"""
    def __init__(self, name, route, tail_extra=2.2, twist='Z_UP'):
        self.sn = SlideSnake(cast, name, route, tail_extra=tail_extra, twist=twist); self.route = [V(p) for p in route]; self.keys = []
        self.parts, self.tongue, self.body = self.sn.parts, self.sn.tongue, self.sn.body
    def at_i(self, i): return plen(self.route[:i + 1])                    # route distance of route point i
    def key(self, t, s):
        self.sn.head_at(s, F(t)); self.keys.append((t, s))
    def key_d(self, t, d):                                                # d = distance back from the route END
        self.sn.head_d(d, F(t)); self.keys.append((t, plen(self.route) - d))
    def s(self, t):
        K = sorted(self.keys)
        if t <= K[0][0]: return K[0][1]
        for (a, sa), (b, sb) in zip(K, K[1:]):
            if t <= b: return sa + (sb - sa) * (t - a) / max(b - a, 1e-6)
        return K[-1][1]
    def head(self, t, dz=0.02): return along(self.route, self.s(t)) + V((0, 0, dz))
    def tail(self, t): return along(self.route, max(0.0, self.s(t) - 1.95)) if self.s(t) > 1.95 else self.route[0] + (self.route[0] - self.route[1]).normalized() * (1.95 - self.s(t))
    def heading(self, t):
        a = along(self.route, self.s(t) - 0.08); b = along(self.route, self.s(t)); return math.atan2(b.y - a.y, b.x - a.x)
    def linear(self): self.sn.linear()

def coil_path(cx, cy, head_dir=0.0, turns=2.3, z=0.0, outer=None):
    """head-first path of a resting coiled snake (same as the approved K10/K11 key frames). outer: angle (rad) where the outermost
    loop ends; the head then points outward from there (head_dir ignored), so it never lies on top of its own loops."""
    R0, grow = 0.04, 0.078; amax = turns * 2 * math.pi; sp = []; a = 0.0
    ph = 0.0 if outer is None else outer - amax
    if outer is not None: head_dir = outer + 0.35
    while a < amax:
        r = R0 + grow * a / (2 * math.pi); sp.append((cx + r * math.cos(a + ph), cy + r * math.sin(a + ph), z)); a += 0.22
    sp.reverse(); hx, hy = math.cos(head_dir), math.sin(head_dir)
    head = [(sp[0][0] + hx * 0.2, sp[0][1] + hy * 0.2, z + 0.012), (sp[0][0] + hx * 0.1, sp[0][1] + hy * 0.1, z + 0.008)]
    return head + sp

# ---- camera key list
K = []                         # (t, loc, tgt, lens, shift)
def sph(az, el): az, el = math.radians(az), math.radians(el); return V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
def orbit(t, tgt, az, el, d, lens=32, shift=-0.13, floor=True):
    if not inwin(t - 0.02) and not inwin(t + 0.02) and abs(t - DUR) > 1e-3: return
    tgt = V(tgt); loc = tgt + sph(az, el) * d
    if floor and PART != 'cutaway': loc.z = max(loc.z, G(loc.x, loc.y) + 0.035)
    K.append((t, loc, tgt, lens, shift))
def hpt(t, dz=0.03):
    sc.frame_set(F(t)); pb = ham.pose.bones['chest']; return ham.matrix_world @ ((pb.head + pb.tail) / 2) + V((0, 0, dz))
def hhead(t, dz=0.0):
    sc.frame_set(F(t)); pb = ham.pose.bones['head']; return ham.matrix_world @ pb.tail + V((0, 0, dz))
def hbone(t, b, end='tail'):
    sc.frame_set(F(t)); pb = ham.pose.bones[b]; return ham.matrix_world @ (pb.tail if end == 'tail' else pb.head)
def hhd(t): sc.frame_set(F(t)); return math.degrees(ham.matrix_world.to_euler().z)
LABELS = []
def lab(kind, t, dur, fn, **kw):
    if inwin(t): LABELS.append(dict(kind=kind, t=t, dur=dur, fn=fn, **kw))
def fixed(kind, t, dur, xy, **kw):
    if inwin(t): LABELS.append(dict(kind=kind, t=t, dur=dur, xy=list(xy), **kw))
SNAKES = []; CLEAR_PATHS = []   # (polyline, radius) where stubble/grass gets cleared (nothing pokes through the animals)

# ======================================================================================================== SURFACE (day)
if PART == 'surface':
    W = field.build_surface()
    BOWL = V((2.32, 1.62, 0.0))                                                   # (v1 field bowl spot: the "no food bowl" cross)
    # v2 hook + ending (aadi notes 1 and 8): the house at the field edge, the man, her cage with the blue bowl and her wheel
    HS = home.house(); CG = home.cage(); FZ = CG['floor_z']; CB = CG['bowl']; S0 = V((CB.x + 0.085, CB.y, FZ))
    MAN = home.Man((3.62, 1.5, 0.0), math.pi)
    home.spin_wheel(CG['wheel'], 1, F(DUR), 9)
    # crow on a fence post above her gathering spot (note 2: "anything hungry can see her")
    CRP = (1.86, 1.76); CR = home.crow(CRP, math.degrees(math.atan2(1.45 - CRP[1], 2.22 - CRP[0])))
    # grains scattered where she gathers (north-east field, where the snake comes out of the margin grass)
    gm = common.toon('grain2', '#e7c27a'); rnd = random.Random(3)
    for i in range(70):
        x, y = rnd.uniform(2.0, 2.5), rnd.uniform(1.3, 1.75)
        if (V((x, y, 0)) - BOWL).length < 0.07: continue
        common.prim('uv_sphere', 'grain', (x, y, G(x, y) + 0.002), (0.0035, 0.002, 0.002), gm, rot=(0, 0, rnd.uniform(0, 3)), segments=8, ring_count=5)
    # ------------------------------------------------ her: hook -> gathering -> the snake -> the run -> the dive
    # ---- the hook: she eats from her blue bowl in the cage; the man scoops her up and throws her out of the door
    cage_g = lambda x, y: FZ
    jump_to(ham, tuple(S0), math.pi, 1, ground=cage_g); pouch(0.0, 0.0); expr('happy', 0.0)
    A(ham, 'bite_grass', 0.0, 1.1, head=math.pi, ground=cage_g)
    M0 = MAN.spine_matrix(0.0, 0.0); REST = tuple(M0 @ V((0.0, -0.27, -0.1)))
    vis([MAN.ua, MAN.fa] + list(MAN.hand.children), [(0.42, 3.2), (115.5, 119.6)])          # arm only while it acts (not in the loop frame)
    LIFT0 = 1.12; REL = 2.05; LAND = 2.7
    HAND = [(0.0, REST), (0.45, REST), (0.85, (S0.x + 0.03, S0.y - 0.12, FZ + 0.16)), (LIFT0, (S0.x + 0.01, S0.y - 0.02, FZ + 0.004)),
            (1.6, (3.52, 1.72, 1.12)), (1.86, (3.6, 1.72, 0.98)), (REL, (3.24, 1.66, 1.22)), (2.35, (3.16, 1.64, 1.42)), (3.0, REST), (3.6, REST)]
    SPN = [(0.0, (0.0, 0.0)), (0.45, (0.0, 0.0)), (0.9, (0.55, -0.75)), (LIFT0, (0.62, -0.8)), (1.6, (0.15, -0.15)), (1.86, (0.1, 0.05)),
           (REL, (0.32, 0.0)), (2.35, (0.22, 0.0)), (3.0, (0.0, 0.0))]
    PALM = [(0.0, (math.pi,)), (0.6, (math.pi / 2,)), (1.4, (math.pi / 2,)), (1.8, (math.pi,))]
    hand_track = {}
    for f in range(1, F(3.7)):
        t = (f - 1) / FPS; pit, yaw = home.smooth_path(SPN, t); H = home.smooth_path(HAND, t)
        hand_track[f] = MAN.key(f, pit, yaw, H, palm_dir=home.smooth_path(PALM, t)[0])
    # she rides on his palm from the scoop to the release, then flies out of the door and lands in the field
    LP = V((2.38, 1.56, 0.0)); LP.z = G(LP.x, LP.y)
    for f in range(F(LIFT0), F(REL) + 1):
        H, u = hand_track[f]; pose_rigid(ham, f, tuple(H + V((0, 0, 0.022))), head=math.atan2(u.y, u.x) + math.pi * 0.0)
    P5 = hand_track[F(REL)][0] + V((0, 0, 0.022)); expr('scared', REL - 0.1)
    for f in range(F(REL) + 1, F(LAND) + 1):
        u = ((f - 1) / FPS - REL) / (LAND - REL); p = P5.lerp(LP, u); p.z = P5.z + (LP.z - P5.z) * u + 0.55 * 4 * u * (1 - u)
        pose_rigid(ham, f, tuple(p), head=math.pi, pitch=-2 * math.pi * 0.85 * u)          # tumbles once in the air
    pose_rigid(ham, F(LAND) + 1, tuple(LP), head=math.pi, squash=0.8)
    pose_rigid(ham, F(LAND + 0.15), tuple(LP), head=math.pi, squash=0.92)
    jump_to(ham, tuple(LP), math.pi, F(2.9))
    A(ham, 'shiver', 2.9, 3.7, head=math.pi); expr('scared', 3.0)
    A(ham, 'turn_in_place', 3.7, 4.5, angle=math.pi)                         # looks back at the shut door
    A(ham, 'idle_breathe', 4.5, 7.0); expr('scared', 5.5)
    HD = home.door; HD(HS['pivot'], 1, 100); HD(HS['pivot'], F(3.15), 100); HD(HS['pivot'], F(3.5), 0); HD(HS['pivot'], F(115.0), 0); HD(HS['pivot'], F(115.5), 100)
    A(ham, 'walk', 7.0, 8.6, path=[(2.25, 1.5, 0.0), (2.22, 1.45, 0.0)]); expr('calm', 7.2)
    A(ham, 'bite_grass', 8.6, 10.3, head=-math.pi / 2)                         # sniffing the seeds out in the open
    A(ham, 'walk', 10.3, 11.0, path=[(2.3, 1.45, 0.0)])                      # turns side-on (east) for the 15 cm bar
    A(ham, 'idle_breathe', 11.0, 13.3, head=0.0)
    expr('determined', 13.4)
    A(ham, 'bite_grass', 13.3, 17.4, head=0.0)                                 # picks seeds up, stuffs them in, never eats
    pouch(0.0, 15.5); pouch(1.0, 17.6)
    A(ham, 'idle_breathe', 17.4, 20.3, head=0.0); expr('happy', 17.6)
    po = pouch_organs(ham); vis(po, [(17.3, 20.35)]); glass(ham, [(F(17.3), F(20.35) - 1)])
    A(ham, 'walk', 20.3, 22.6, path=[(2.3, 1.36, 0.0)]); expr('determined', 20.4)        # rushes them home
    A(ham, 'idle_breathe', 22.6, 23.0)
    A(ham, 'walk', 23.0, 26.4, path=[(2.28, 1.3, 0.0)])
    A(ham, 'idle_breathe', 26.4, 27.4)
    A(ham, 'turn_in_place', 27.4, 28.2, angle=math.pi / 2); expr('scared', 27.9)      # turns side-on: the snake is behind her
    A(ham, 'idle_breathe', 28.2, 31.6)
    A(ham, 'shiver', 31.6, 35.5)
    RUN = [(2.05, 0.95, 0.0), (1.6, 0.78, 0.0), (1.25, 0.6, 0.0), (0.9, 0.35, 0.0), (0.6, 0.2, 0.0), (0.45, 0.14, 0.0)]
    expr('determined', 35.6)
    A(ham, 'gallop', 35.55, 39.25, path=RUN)                                   # between the rocks, under the branch
    A(ham, 'turn_in_place', 39.25, 40.3, angle=-2.3)                           # looks back for the snake
    A(ham, 'idle_breathe', 40.3, 48.2); expr('scared', 46.5)
    A(ham, 'trot', 48.2, 49.7, path=[(0.25, 0.08, 0.0), (0.07, 0.025, 0.0)]); expr('determined', 48.3)
    # the dive: nose down into the 5 cm door, a mild squeeze over 5 frames (key frames gate: the old squash snapped)
    sc.frame_set(F(49.7)); hd = ham.matrix_world.to_euler().z
    pose_rigid(ham, F(49.75), (0.05, 0.018, 0.0), head=hd, pitch=math.radians(20))
    pose_rigid(ham, F(49.95), (0.025, 0.01, -0.01), head=hd, pitch=math.radians(60), squash=0.93)
    pose_rigid(ham, F(50.15), (0.004, 0.002, -0.08), head=hd, pitch=math.radians(86), squash=0.88)
    pose_rigid(ham, F(50.4), (0.0, 0.0, -0.26), head=hd, pitch=math.radians(88), squash=0.88)
    # ------------------------------------------------ H: one morning comes up hot -> the chase home -> the drop
    jump_to(ham, (-1.0, -0.3, 0.0), 0.35, F(99.7)); pouch(1.0, 99.7); expr('happy', 99.7)
    A(ham, 'bite_grass', 99.7, 102.3, head=0.35)
    expr('scared', 102.3); A(ham, 'idle_breathe', 102.3, 103.55, head=0.35)
    expr('determined', 103.7)
    A(ham, 'gallop', 103.55, 105.6, path=[(-0.6, -0.12, 0.0), (-0.3, -0.03, 0.0), (-0.06, 0.0, 0.0)])
    sc.frame_set(F(105.6)); hd2 = ham.matrix_world.to_euler().z
    pose_rigid(ham, F(105.65), (-0.03, 0.0, 0.0), head=hd2, pitch=math.radians(25))
    pose_rigid(ham, F(105.82), (-0.01, 0.0, -0.02), head=hd2, pitch=math.radians(65), squash=0.93)
    pose_rigid(ham, F(106.0), (0.0, 0.0, -0.1), head=hd2, pitch=math.radians(86), squash=0.88)
    pose_rigid(ham, F(106.25), (0.0, 0.0, -0.28), head=hd2, pitch=math.radians(88), squash=0.88)
    # ------------------------------------------------ the end (note 8): back home in her cage, the man pours seeds into her bowl
    jump_to(ham, tuple(S0), math.pi, F(115.6), ground=cage_g); pouch(0.0, 115.6); expr('happy', 115.6)
    A(ham, 'idle_breathe', 115.6, 117.6, head=math.pi, ground=cage_g, pitch_add={'head': -18})       # looks up at the scoop
    A(ham, 'bite_grass', 117.6, DUR + 0.1, head=math.pi, ground=cage_g)
    SCM = common.toon('scoop', '#f2f2f2'); scoop = common.prim('cylinder', 'scoop', (0.1, 0.0, 0.035), (0.022, 0.022, 0.02), SCM, vertices=20)
    scoop.parent = MAN.hand; common.outline(scoop, 0.002)
    vis([scoop] + [o for o in MAN.hand.children if o.name.startswith('scoopseed')], [(115.5, 118.6)])
    POUR = (CB.x + 0.0, CB.y - 0.1, FZ + 0.2)
    HAND2 = [(115.5, POUR), (116.2, POUR), (117.2, POUR), (117.9, (3.5, 1.7, 1.15)), (118.7, REST), (DUR, REST)]
    SPN2 = [(115.5, (0.45, -0.7)), (117.2, (0.45, -0.7)), (118.7, (0.0, 0.0)), (DUR, (0.0, 0.0))]
    TILT = [(115.5, (0.0,)), (116.2, (0.0,)), (116.6, (1.7,)), (117.1, (1.7,)), (117.5, (0.0,)), (DUR, (0.0,))]
    for f in range(F(115.5), NF + 1):
        t = (f - 1) / FPS; pit, yaw = home.smooth_path(SPN2, t)
        MAN.key(f, pit, yaw, home.smooth_path(HAND2, t), palm_dir=math.pi / 2, tilt=home.smooth_path(TILT, t)[0])
    # seeds fall from the tipped scoop into the bowl (real gravity, each lands where it then lies in the bowl)
    sm2 = [common.toon('pourseed' + c, c) for c in ('#e7c27a', '#d8a85a', '#efd9a0')]
    for i, bs in enumerate(CG['seeds'][:36]):
        t0 = 116.45 + 0.018 * i; t1 = t0 + 0.32; o = common.prim('uv_sphere', 'pourseed', (0, 0, 0), (0.0045, 0.0028, 0.0028), sm2[i % 3], rot=(i, i * 0.7, i * 1.3), segments=8, ring_count=5)
        start = V(POUR) + V((0.0, 0.035, -0.02)) + V((0.006 * math.sin(i * 1.3), 0.006 * math.cos(i * 2.1), 0.0)); end = bs.location.copy()
        for k in range(5):
            u = k / 4; p = start.lerp(end, u); p.z = start.z + (end.z - start.z) * u * u; o.location = p; o.keyframe_insert('location', frame=F(t0 + (t1 - t0) * u))
        vis([o], [(t0, t1 + 0.04)]); vis([bs], [(0.0, 12.0), (t1 + 0.033, DUR + 1)])
    vis(CG['seeds'][36:], [(0.0, 12.0), (117.25, DUR + 1)])
    vis(HKIDS, [(0.0, 50.42), (99.7, 106.27), (115.6, DUR + 1)])
    HOMEOBJS = [o for o in bpy.data.objects if o.get('kind') == 'home' and o not in CG['seeds']] + [HS['pivot'], CG['wheel']]
    for o in HOMEOBJS + [o for o in MAN.all if o not in (MAN.ua, MAN.fa) and o not in MAN.hand.children]:
        if o.type == 'MESH' or o.children: vis([o], [(0.0, 5.6), (115.5, DUR + 1)])
    # ------------------------------------------------ the snake (chase): out of the margin grass, after her, round the rocks
    RA = [(1.82, 4.2, 0.0), (1.86, 3.7, 0.0), (1.9, 3.25, 0.03), (1.98, 2.9, 0.035), (2.08, 2.4, 0.0), (2.15, 1.95, 0.0), (2.2, 1.65, 0.0),
          (2.1, 1.2, 0.0), (1.75, 0.95, 0.0), (1.35, 0.6, 0.0), (1.07, 0.46, 0.0), (1.0, 0.58, 0.0), (1.05, 0.76, 0.0), (0.82, 0.9, 0.0),
          (0.45, 0.88, 0.0), (0.25, 0.72, 0.0), (0.12, 0.4, 0.0), (0.08, 0.13, 0.0), (0.05, 0.06, 0.015)]
    SA = Snake('snakeA', RA); SNAKES.append(SA)
    for t, i in ((0.0, 0), (26.0, 0), (26.6, 1), (27.2, 2), (28.4, 4), (29.5, 5), (35.3, 6), (36.4, 7), (37.4, 8), (38.5, 9), (39.6, 10),
                 (42.2, 10), (42.9, 12), (43.6, 13), (44.6, 14), (46.3, 14), (48.0, 15), (49.2, 16), (50.5, 17), (51.0, 18)):
        SA.key(t, SA.at_i(i) - (0.04 if (t, i) == (46.3, 14) else 0.0))
    SA.linear(); snake_vis(SA, [(26.0, 51.1)])
    for t in (27.2, 33.9, 41.2, 46.6, 50.3): flick(SA, t)
    # snake H: it slides in from the west, wide awake, and chases her home on her heels
    RH = [(-2.6, -1.2, 0.0), (-2.1, -0.9, 0.0), (-1.6, -0.62, 0.0), (-1.3, -0.45, 0.0), (-0.98, -0.3, 0.0), (-0.6, -0.12, 0.0), (-0.3, -0.03, 0.0), (-0.07, 0.0, 0.015)]
    SH = Snake('snakeH', RH); SNAKES.append(SH)
    for t, s_ in ((99.7, 0.0), (101.2, 0.15), (102.5, SH.at_i(2) - 0.06), (103.5, SH.at_i(3)), (105.75, SH.at_i(6) + 0.08), (106.4, SH.at_i(7))):
        SH.key(t, s_)
    SH.linear(); snake_vis(SH, [(101.0, 106.5)]); flick(SH, 102.6); flick(SH, 105.0, n=1)
    CLEAR_PATHS += [(RA, 0.06), (RH, 0.06), (RUN, 0.07)]
    # ------------------------------------------------ camera (one continuous camera per window; glides between keys)
    # the crow: watches her from the post (head down, cocks it), then flies off before the snake comes
    cr, chd = CR['root'], CR['head']
    for t, pit, roll in ((0.0, 0.0, 0.0), (8.4, 0.0, 0.0), (8.8, 0.6, 0.0), (9.5, 0.65, 0.35), (10.1, 0.6, -0.2), (11.0, 0.55, 0.0), (12.3, 0.3, 0.0)):
        chd.rotation_euler = (roll, pit, 0.0); chd.keyframe_insert('rotation_euler', frame=F(t))
    c0 = V(cr.location); fly = V((1.1, 1.3, 1.0))
    cr.keyframe_insert('location', frame=F(12.35)); cr.keyframe_insert('rotation_euler', frame=F(12.35))
    cr.rotation_euler = (0, math.radians(-15), math.atan2(fly.y, fly.x)); cr.keyframe_insert('rotation_euler', frame=F(12.6))
    for k in range(1, 6):
        u = k / 5; cr.location = c0 + fly * (u ** 1.4); cr.keyframe_insert('location', frame=F(12.35 + 1.0 * u))
    for f in range(F(12.35), F(13.5)):
        a_ = math.radians(65) * math.sin((f - F(12.35)) * 2 * math.pi / 5)
        for s_, w in zip((-1, 1), CR['wings']): w.rotation_euler = (s_ * a_, 0, 0); w.keyframe_insert('rotation_euler', frame=f)
    vis([o for o in CR['objs'] if o not in CR['post']], [(0.0, 13.4)])
    # ------------------------------------------------ camera (one continuous camera per window; glides between keys)
    CAMIN = V((3.4, 1.86, 1.2))
    def look(t, loc, tgt, lens=32):
        if inwin(t): K.append((t, V(loc), V(tgt), lens, -0.13))
    look(0.0, CAMIN, hpt(0.0), 34)                                             # in her cage at home, eating from her bowl
    look(0.8, CAMIN + V((-0.03, -0.05, 0.08)), hpt(0.8).lerp(V((3.62, 1.8, 0.95)), 0.2), 32)
    look(1.45, V((3.12, 1.97, 1.2)), V((3.55, 1.8, 1.05)), 30)                 # the man lifts her out of the cage
    look(1.95, V((2.78, 1.2, 1.05)), V((3.32, 1.66, 1.18)), 28)                # ...and throws her out of his house
    for t in (2.2, 2.45, 2.7):
        look(t, hpt(t) + V((-0.25, -1.05, 0.12)), hpt(t).lerp(V((3.3, 1.6, 1.0)), 0.15), 28)
    orbit(3.1, hpt(3.1), 200, 12, 0.7, 30)                                    # she lands; the door slams behind her
    orbit(4.4, hpt(4.4).lerp(V((3.3, 1.6, 0.6)), 0.3), 198, 20, 1.45, 28)        # "could be her last": tiny, shut out, in the big field
    orbit(5.7, hpt(5.7), -100, 26, 0.7, 30)                                    # "no food bowl"
    orbit(7.1, hpt(7.1), -45, 33, 0.75, 30)
    ch_ = V(CRP + (0.99,)); hp9 = hpt(9.4); dv = (ch_ - hp9); dv.z = 0; dv.normalize(); sd = V((-dv.y, dv.x, 0.0))
    for t, back, el_, side in ((8.7, 0.62, 21, 0.06), (10.4, 0.55, 23, -0.05)):   # low behind her, looking up: the crow on its post watching her
        lc = hp9 - dv * back + sd * side + V((0, 0, 0.07)); look(t, lc, lc + (dv * math.cos(math.radians(el_)) + V((0, 0, math.sin(math.radians(el_))))), 26)
    orbit(11.1, hpt(11.1), -90, 6, 0.45, 36)                                   # side view, 15 cm bar
    orbit(12.9, hpt(12.9), -88, 7, 0.4, 36)
    orbit(13.6, hpt(13.6), -45, 18, 0.45, 32)
    orbit(15.4, hpt(15.4), -25, 18, 0.42, 34)                                   # stuffing the pouches, face close
    orbit(17.3, hhead(17.3).lerp(hpt(17.3), 0.5), 35, 34, 0.4, 36)                # x-ray: the long sacs along her cheeks and neck
    orbit(19.6, hhead(19.6).lerp(hpt(19.6), 0.5), -15, 30, 0.38, 36)
    orbit(20.7, hpt(20.7), -110, 14, 0.5, 32)                                  # rushing home
    orbit(22.5, hpt(22.5), -95, 12, 0.48, 32)
    orbit(24.6, hpt(24.6), -90, 10, 0.56, 30)
    hp_ = hpt(26.3); orbit(26.3, hp_.lerp(V((1.9, 3.3, 0.03)), 0.3), math.degrees(math.atan2(hp_.y - 3.3, hp_.x - 1.9)), 10, 1.45, 30)  # the snake slides out of the grass behind her
    sp_ = SA.head(28.1); hp_ = hpt(28.1); orbit(28.1, hp_.lerp(sp_, 0.4), math.degrees(math.atan2(hp_.y - sp_.y, hp_.x - sp_.x)) + 8, 12, 1.1, 30)
    sp_ = SA.head(29.9); hp_ = hpt(29.9)
    orbit(29.9, hp_.lerp(sp_, 0.45), math.degrees(math.atan2(hp_.y - sp_.y, hp_.x - sp_.x)) + 12, 26, 0.68, 30)   # over her shoulder: the snake big   # big head over her
    orbit(31.6, hpt(31.6).lerp(SA.tail(31.6), 0.3), -92, 58, 2.4, 28)          # the whole 2 m snake vs her
    orbit(33.4, hpt(33.4).lerp(SA.tail(33.4), 0.3), -95, 55, 2.3, 28)
    sp_ = SA.head(34.2); orbit(34.2, sp_, math.degrees(SA.heading(34.2)) + 70, 12, 0.42, 30)   # "hunts by chasing": its face, creeping on
    orbit(35.45, hpt(35.45), hhd(35.45) + 15, 10, 0.3, 34)                    # her face: runs
    for t in (36.0, 36.6, 37.2, 37.8):                                       # chase from the front: her face big, the snake behind her
        orbit(t, hpt(t).lerp(SA.head(t), 0.18), hhd(t) + 16, 13, 0.62, 30)
    for t in (38.3, 38.8, 39.25):                                            # low in front as she ducks under the branch (it stays above her)
        orbit(t, hpt(t), hhd(t) + 8, 4, 0.48, 32)
    orbit(39.8, V((1.0, 0.45, 0.03)), -62, 36, 0.9, 30)                        # the gaps too small for the snake
    orbit(41.3, V((1.04, 0.46, 0.03)), -40, 30, 0.6, 32)
    orbit(42.5, V((0.75, 0.65, 0.0)), -100, 60, 2.0, 28)                       # the long way around (from above)
    orbit(44.1, V((0.72, 0.62, 0.0)), -110, 62, 2.1, 28)
    orbit(44.9, V((0.65, 0.3, 0.02)), -120, 50, 1.2, 30)                       # ESCAPE ROUTE
    sp_ = SA.head(46.3); hp_ = hpt(46.3)
    orbit(46.3, sp_.lerp(hp_, 0.3), math.degrees(math.atan2(sp_.y - hp_.y, sp_.x - hp_.x)) + 10, 18, 0.5, 30)   # it saw where she went
    sp_ = SA.head(48.0); hp_ = hpt(48.0)
    orbit(48.0, sp_.lerp(hp_, 0.35), math.degrees(math.atan2(sp_.y - hp_.y, sp_.x - hp_.x)) + 15, 22, 0.6, 30)
    orbit(48.6, hpt(48.6), hhd(48.6) + 30, 15, 0.45, 32)                      # follows her home
    orbit(49.7, V((0.02, 0.01, 0.02)), -120, 50, 0.38, 32)
    orbit(50.45, V((0.0, 0.0, -0.02)), -120, 82, 0.12, 32, floor=False)        # follows her down into the door (dark)
    orbit(50.85, V((0.0, 0.0, -0.06)), -120, 89, 0.03, 32, floor=False)
    # H
    K.append((99.7, V((-1.15, -1.05, 0.12)), V((-1.0, 3.0, 2.0)), 26, -0.13))      # the hot sky (big sun in post)
    K.append((100.5, V((-1.15, -1.05, 0.14)), V((-1.0, 3.0, 1.6)), 26, -0.13))
    orbit(101.3, hpt(101.3), hhd(101.3) + 40, 22, 0.55, 30)
    sp_ = SH.head(102.2); orbit(102.2, sp_, math.degrees(SH.heading(102.2)) + 35, 9, 0.3, 30)   # wide awake: its face, big
    orbit(103.2, SH.head(103.2).lerp(hpt(103.2), 0.6), 70, 14, 0.7, 30)
    for t in (103.9, 104.6, 105.25):                                         # chase from the front: her face, the snake on her heels
        orbit(t, hpt(t).lerp(SH.head(t), 0.3), hhd(t) - 30, 16, 0.62, 30)
    orbit(105.65, hpt(105.65), hhd(105.65) - 40, 45, 0.42, 32)
    orbit(106.05, V((0.0, 0.0, -0.02)), -60, 82, 0.12, 32, floor=False)
    orbit(106.35, V((0.0, 0.0, -0.06)), -60, 89, 0.03, 32, floor=False)
    # end
    look(115.6, V((3.52, 2.42, 1.22)), hpt(115.6).lerp(V(POUR), 0.45), 30)       # back home: his hand pours seeds into her bowl
    look(117.6, V((3.55, 2.36, 1.12)), hpt(117.6).lerp(V(POUR), 0.2), 32)
    look(119.2, V((3.55, 2.33, 1.1)), hpt(119.2), 32)
    look(120.9, K[0][1].copy(), K[0][2].copy(), 34)                             # glides back into the first frame (loop)
    K.append((DUR, K[0][1].copy(), K[0][2].copy(), K[0][3], K[0][4]))          # last frame = first frame
    # ------------------------------------------------ labels (post)
    lab('poof', LAND, 0.45, lambda t: LP + V((0, 0, 0.03)))
    lab('cross', 5.75, 1.1, lambda t: hhead(t) + V((0, 0, -0.02)) + (hhead(t) - hpt(t)).normalized() * 0.06)
    lab('danger', 9.1, 1.4, lambda t: hpt(t, 0.02))
    lab('bar', 11.3, 1.9, lambda t: hhead(t), p2=lambda t: hbone(t, 'tail2'), text='15 cm')
    lab('sign', 21.44, 1.4, lambda t: hhead(t, 0.06), text='cheek pouch')
    lab('danger', 27.1, 1.3, lambda t: SA.head(t, 0.03))
    lab('bar', 30.3, 2.9, lambda t: SA.head(t, 0.0), p2=lambda t: SA.tail(t), text='2 m', col='red')
    lab('bar', 31.8, 1.6, lambda t: hhead(t), p2=lambda t: hbone(t, 'tail2'), text='15 cm')
    lab('speed', 35.8, 3.4, lambda t: hpt(t))
    lab('cross', 40.5, 1.5, lambda t: V((0.95, 0.42, 0.06)))
    lab('sign', 44.84, 1.4, lambda t: V((0.88, 0.36, 0.15)), text='escape route')
    lab('danger', 46.6, 1.1, lambda t: SA.head(t, 0.03))
    lab('sun', 99.7, 2.1, lambda t: V((-1.0, 3.0, 2.0)))
    lab('heat', 100.4, 1.6, lambda t: hpt(t, -0.03))
    lab('thermo', 100.7, 1.5, lambda t: hpt(t, 0.05), text='hot', col='red')
    lab('danger', 102.3, 1.1, lambda t: SH.head(t, 0.03))
    lab('speed', 103.6, 2.0, lambda t: hpt(t))

# ======================================================================================================== DAWN (early shift)
elif PART == 'dawn':
    W = field.build_surface(dawn=True)
    sun.color = (1.0, 0.86, 0.75); sun.energy = 2.6; so.rotation_euler = (math.radians(74), 0, math.radians(-60))
    for m in bpy.data.materials:                     # cold-morning grade on the set (and the cold snake); hamster untinted so she pops
        if m.name.startswith(('zone_hamster', 'hamster', 'ink', 'pouch')): continue
        nt = m.node_tree
        if not nt: continue
        em = [n for n in nt.nodes if n.type == 'EMISSION']
        if not em or not em[0].inputs[0].is_linked: continue
        src = em[0].inputs[0].links[0].from_socket; nt.links.remove(em[0].inputs[0].links[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = (0.72, 0.82, 1.0, 1); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], em[0].inputs[0])
    look.speckle(bpy.data.materials['fieldsoil'], scale=260.0, dark=(1.0, 1.0, 1.0), light=(1.4, 1.5, 1.7))
    CC = (-0.44, 0.47); CP = coil_path(CC[0], CC[1], outer=math.atan2(-0.47, 0.44))      # v2: coiled a little farther back from her hole
    cb, cc = cast.snake('snakeD', CP); coil = [cb] + [bpy.data.objects[n] for n in cb['parts']]; ctg = bpy.data.objects['snakeD_tongue']
    ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=1)
    for t in (92.6, 95.3):                                                     # slow, cold tongue flicks
        ctg.hide_render = False; ctg.keyframe_insert('hide_render', frame=F(t)); ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=F(t) + 9)
    CH = V(CP[0]) + V((0, 0, 0.02))
    CLEAR_PATHS += [(CP, 0.06)]
    # she comes up out of the door into the frost, slips past the coil to the seeds, fills her pouches, slips back home
    pouch(0.0, 89.45); expr('determined', 89.45)
    # v2: her body stays centred in the 5 cm hole while she climbs out (v1 pivoted at her feet, so half of her was in the soil)
    def upc(z, pitch_deg, hd=-2.8):
        off = 0.0375 * math.sin(math.radians(-pitch_deg)); return (off * math.cos(hd), off * math.sin(hd), z)
    pose_rigid(ham, F(89.45), upc(-0.15, -84), head=-2.8, pitch=math.radians(-84))
    pose_rigid(ham, F(89.75), upc(-0.06, -80), head=-2.8, pitch=math.radians(-80))
    pose_rigid(ham, F(89.92), upc(-0.012, -45), head=-2.8, pitch=math.radians(-45))
    pose_rigid(ham, F(90.0), (-0.03, -0.01, 0.0), head=-2.8, pitch=math.radians(-10))
    jump_to(ham, (-0.04, -0.012, 0.0), -2.8, F(90.05))
    OUTP = [(-0.35, -0.12, 0.0), (-0.65, -0.24, 0.0), (-0.88, -0.33, 0.0)]
    A(ham, 'trot', 90.05, 91.8, path=OUTP)
    A(ham, 'bite_grass', 91.8, 96.3, head=-2.8); pouch(0.0, 92.2); pouch(1.0, 95.6)
    A(ham, 'trot', 96.3, 98.2, path=[(-0.6, -0.2, 0.0), (-0.3, -0.07, 0.0), (0.06, 0.02, 0.0)]); expr('happy', 98.4)
    A(ham, 'idle_breathe', 98.2, 99.25)
    sc.frame_set(F(99.25)); hd = ham.matrix_world.to_euler().z
    pose_rigid(ham, F(99.3), (0.04, 0.012, 0.0), head=hd, pitch=math.radians(25))
    pose_rigid(ham, F(99.45), (0.015, 0.004, -0.02), head=hd, pitch=math.radians(65), squash=0.93)
    pose_rigid(ham, F(99.6), (0.0, 0.0, -0.12), head=hd, pitch=math.radians(86), squash=0.88)
    vis(HKIDS, [(89.4, 99.62)])
    CLEAR_PATHS += [(OUTP, 0.07)]
    orbit(89.45, V((0.0, 0.0, 0.03)), -100, 28, 0.32, 32)
    orbit(90.3, hpt(90.3), -110, 18, 0.5, 32)
    orbit(91.1, hpt(91.5).lerp(CH, 0.3), -85, 38, 1.2, 28)                     # still cold: the stiff coil by her door
    orbit(92.4, CH, math.degrees(math.atan2(-0.33, 0.3)) + 10, 18, 0.42, 30)
    orbit(94.2, CH, math.degrees(math.atan2(-0.33, 0.3)) + 25, 10, 0.27, 32)                                          # it can barely move
    orbit(95.8, hpt(95.8), -60, 16, 0.45, 32)
    for t in (96.6, 97.0, 97.4, 97.8):                                       # she slips past it (coil in front, tracking her)
        orbit(t, hpt(t).lerp(CH, 0.3), 100 + (t - 96.6) * 10, 24, 0.85, 30)
    orbit(98.4, hpt(98.4), -100, 16, 0.38, 32)                                 # EARLY SHIFT
    orbit(99.25, V((0.0, 0.0, 0.02)), -100, 58, 0.3, 32)
    orbit(99.7, V((0.0, 0.0, -0.06)), -100, 89, 0.03, 32, floor=False)
    lab('thermo', 91.0, 2.8, lambda t: CH + V((0, 0, 0.04)), text='cold', col='blue')
    fixed('sun', 92.5, 1.6, (840, 300))
    lab('slow', 94.6, 1.5, lambda t: CH + V((0, 0, 0.05)))
    lab('sign', 98.54, 1.0, lambda t: hhead(t, 0.06), text='early shift')

# ======================================================================================================== CUTAWAY (burrow)
else:
    C = field.build_cutaway(); FY = C['face_y']; YT = FY + 0.1
    for o in bpy.data.objects:
        if o.name.startswith('stubble') and o.type == 'MESH': o['_lid'] = True
    plug = [o for o in bpy.data.objects if o.get('kind') == 'plug']; pl = [o for o in plug if o.name == 'plug'][0]; crumbs = [o for o in plug if o is not pl]
    top = -0.10; full_h = 0.07; zb = top - full_h
    def plug_h(t, h):
        hh = max(h, 0.001); pl.scale.z = hh / full_h; pl.location.z = zb + hh / 2
        pl.keyframe_insert('scale', frame=F(t)); pl.keyframe_insert('location', frame=F(t))
    plug_h(51.0, 0.0); plug_h(58.3, 0.0)
    for t, h in ((58.35, 0.004), (59.1, 0.025), (59.9, 0.048), (60.75, 0.07), (87.5, 0.07), (88.0, 0.04), (88.5, 0.0), (106.3, 0.0),
                 (106.95, 0.004), (107.3, 0.03), (107.65, 0.055), (107.95, 0.07)):
        plug_h(t, h)
    vis([pl], [(58.32, 88.52), (106.93, 116)]); vis(crumbs, [(60.75, 87.6), (107.95, 116)])
    # the pantry pile: grows a little as she empties her cheeks, then shrinks day by day (top seeds go first)
    seeds = [o for o in bpy.data.objects if o.name.startswith('seed') and o.type == 'MESH' and not o.name.startswith('seedfall')]
    seeds.sort(key=lambda o: -(o.location.z + 0.25 * abs(o.location.x + 0.57))); rnd = random.Random(5)
    # v2 (aadi note 6): the pile shrinks in three clear steps, one per day tag, down to a small heap
    STEPS = [(83.05, 0.0, 0.34), (83.95, 0.34, 0.62), (84.8, 0.62, 0.84)]
    for i, o in enumerate(seeds):
        u = i / len(seeds); tt = None
        for t_, a_, b_ in STEPS:
            if a_ <= u < b_: tt = t_
        vis([o], [(0.0, tt), (106.3, 116)] if tt else [(0.0, 116)])
    # ------------------------------------------------ her
    SHAFT = lambda z: (-0.03, YT, z)
    pouch(1.0, 51.0); expr('determined', 51.0)
    pose_rigid(ham, F(51.0), SHAFT(-0.05), pitch=math.radians(88), squash=0.88)
    pose_rigid(ham, F(51.5), SHAFT(-0.24), pitch=math.radians(88), squash=0.9)
    pose_rigid(ham, F(51.8), (0.037, YT, -0.29), pitch=math.radians(-80), squash=0.95)
    pose_rigid(ham, F(52.0), (0.037, YT, -0.29), pitch=math.radians(-80))
    expr('scared', 55.7)
    for t in (53.0, 55.5, 58.2): pose_rigid(ham, F(t), (0.037, YT, -0.29), pitch=math.radians(-80)); bone_pitch(ham, F(t), {'head': -25})
    expr('determined', 58.3)
    for i, t in enumerate([58.4 + 0.33 * k for k in range(8)]):              # pushes earth up: the plug grows above her paws
        up = (i % 2 == 0); ext = 0.13 if up else 0.07
        pose_rigid(ham, F(t), (0.037, YT, -0.29 + (0.008 if up else 0.0)), pitch=math.radians(-80), feet_off={'FL': (0.03, 0, ext), 'FR': (0.03, 0, ext)})
        bone_pitch(ham, F(t), {'head': -25})
    pose_rigid(ham, F(61.0), (0.037, YT, -0.29), pitch=math.radians(-80), feet_off={'FL': (0.03, 0, 0.11), 'FR': (0.03, 0, 0.11)}); bone_pitch(ham, F(61.0), {'head': -25})
    pose_rigid(ham, F(62.6), (0.037, YT, -0.29), pitch=math.radians(-80)); expr('happy', 62.6)
    pose_rigid(ham, F(62.9), (0.0, YT, -0.345), pitch=math.radians(10))
    TZ = lambda x: -0.384 + (-0.418 + 0.384) * max(0.0, min(1.0, (-0.11 - x) / 0.29))
    tg = lambda x, y: TZ(x)
    jump_to(ham, (-0.06, YT, TZ(-0.06)), math.pi, F(63.0), ground=tg)
    A(ham, 'walk', 63.0, 63.9, path=[(-0.4, YT, TZ(-0.4))], ground=tg)
    # v2 (aadi note 4): she sits up and presses both front paws along her cheeks from back to front (seen from the front),
    # and the seeds pour out of her mouth and FALL onto the pile (v1 left them hanging in the air)
    PX = -0.4; PZ = TZ(PX)
    def sitpaw(f, k):
        """k: 0 = paws at the back of the cheeks, 1 = paws at the mouth corners"""
        th = math.radians(-48); hd = math.pi; R = Euler((0, th, hd)).to_matrix(); Mi = R.inverted()
        lift = PZ - (R @ (V((-0.13, 0.11, 0.015)) * 0.25)).z
        fx = 0.15 + 0.07 * k
        feet = {'FL': (fx - 0.125, 0.17 - 0.066, 0.125 - 0.015), 'FR': (fx - 0.125, -(0.17 - 0.066), 0.125 - 0.015)}
        for ln, rest in (('HL', (-0.13, 0.11, 0.015)), ('HR', (-0.13, -0.11, 0.015))):        # hind feet flat on the floor
            w = R @ (V(rest) * 0.25); w.z = PZ + 0.004 - lift; feet[ln] = tuple((Mi @ w) / 0.25 - V(rest))
        pose_rigid(ham, f, (PX, YT, lift), head=hd, pitch=th, feet_off=feet); bone_pitch(ham, f, {'head': -10})
    sitpaw(F(63.95), 0.0)
    for i, t in enumerate([64.3 + 0.32 * k for k in range(13)]): sitpaw(F(t), 1.0 if i % 2 == 0 else 0.0)
    sitpaw(F(68.6), 0.0)
    jump_to(ham, (PX, YT, PZ), math.pi, F(69.0), ground=tg)
    pouch(1.0, 64.3); pouch(0.0, 68.2)
    A(ham, 'idle_breathe', 69.0, 74.5, ground=tg)
    expr('happy', 70.5); expr('calm', 72.3)
    PILE = lambda x: -0.416 + 0.068 * max(0.0, 1 - ((x + 0.57) / 0.1) ** 2)
    smf = [common.toon('seedfall' + c, c) for c in ('#e7c27a', '#d8a85a', '#efd9a0')]
    for i in range(34):
        t0 = 64.4 + i * 0.11
        sc.frame_set(F(t0)); pbh = ham.pose.bones['head']; mouth = ham.matrix_world @ pbh.tail + V((0, 0, -0.012))
        ex = -0.5 - 0.06 * ((i * 7) % 10) / 10; ey = YT - 0.05 + 0.1 * ((i * 3) % 10) / 10; ez = PILE(ex) + 0.002
        o = common.prim('uv_sphere', 'seedfall', tuple(mouth), (0.0045, 0.0028, 0.0028), smf[i % 3], rot=(i, i * 0.7, i * 1.3), segments=8, ring_count=5)
        fall = math.sqrt(max(0.004, 2 * max(0.0, mouth.z - ez) / 9.8)) * 1.4                  # cartoon gravity (a bit slower)
        for k in range(6):
            u = k / 5; p = mouth.lerp(V((ex, ey, ez)), u); p.z = mouth.z + (ez - mouth.z) * u * u; o.location = p
            o.keyframe_insert('location', frame=F(t0 + fall * u))
        vis([o], [(t0, 83.05), (106.3, 116)])
    # next morning: eating at the pile, the pile shrinks, then out past the snake
    jump_to(ham, (-0.43, YT, TZ(-0.43)), math.pi, F(74.55), ground=tg); pouch(0.0, 74.55); expr('happy', 74.6)
    A(ham, 'bite_grass', 74.55, 82.6, ground=tg, head=math.pi)
    expr('calm', 82.8); A(ham, 'idle_breathe', 82.6, 85.6, ground=tg)
    expr('determined', 85.8)
    A(ham, 'walk', 85.6, 86.9, path=[(-0.08, YT, TZ(-0.08))], ground=tg)
    pose_rigid(ham, F(87.0), (0.037, YT, -0.29), pitch=math.radians(-80))
    for i, t in enumerate([87.3 + 0.3 * k for k in range(4)]):              # digs the plug open
        up = (i % 2 == 0); ext = 0.13 if up else 0.08
        pose_rigid(ham, F(t), (0.037, YT, -0.29), pitch=math.radians(-80), feet_off={'FL': (0.03, 0, ext), 'FR': (0.03, 0, ext)}); bone_pitch(ham, F(t), {'head': -25})
    pose_rigid(ham, F(88.6), (0.0375, YT, -0.24), pitch=math.radians(-88), squash=0.95)     # v2: centred in the shaft, not in the wall
    pose_rigid(ham, F(89.4), (0.0375, YT, -0.07), pitch=math.radians(-88), squash=0.95)
    # C_B: she drops in just in time, plugs the door fast; the snake's head hits the dirt
    pouch(1.0, 106.3); expr('determined', 106.3)
    pose_rigid(ham, F(106.3), SHAFT(-0.04), pitch=math.radians(88), squash=0.88)
    pose_rigid(ham, F(106.65), SHAFT(-0.24), pitch=math.radians(88), squash=0.9)
    pose_rigid(ham, F(106.85), (0.037, YT, -0.29), pitch=math.radians(-80), squash=0.95)
    for i, t in enumerate([106.95 + 0.18 * k for k in range(6)]):
        up = (i % 2 == 0); ext = 0.13 if up else 0.07
        pose_rigid(ham, F(t), (0.037, YT, -0.29 + (0.008 if up else 0.0)), pitch=math.radians(-80), feet_off={'FL': (0.03, 0, ext), 'FR': (0.03, 0, ext)})
        bone_pitch(ham, F(t), {'head': -25})
    pose_rigid(ham, F(108.2), (0.037, YT, -0.29), pitch=math.radians(-80), feet_off={'FL': (0.03, 0, 0.11), 'FR': (0.03, 0, 0.11)})
    pose_rigid(ham, F(108.7), (0.0, YT, -0.345), pitch=math.radians(10))
    jump_to(ham, (-0.11, YT, TZ(-0.11)), 0.0, F(108.8), ground=tg)
    A(ham, 'idle_breathe', 108.8, 116.0, ground=tg, pitch_add={'head': -22})
    expr('scared', 109.3); expr('happy', 111.8)
    vis(HKIDS, [(51.0, 89.45), (106.3, 116)])
    # ------------------------------------------------ the snake on the lid: at the door, its head dips in, waits at the rim
    # v2 (aadi note 5, "two heads"): the old route bent straight down into the shaft and the curve's MINIMUM twist rolled the head
    # on its side (eyes stacked like two heads). Now the head rests flat at the rim, and it dips into the shaft on a slope (Z_UP).
    RC = [(0.5, 1.7, 0.0), (0.45, 1.3, 0.0), (0.5, 0.9, 0.0), (0.38, 0.55, 0.0), (0.25, 0.25, 0.0), (0.12, YT + 0.03, 0.012), (0.06, YT, 0.012),
          (0.03, YT, -0.03), (0.012, YT, -0.065), (0.0, YT, -0.098)]
    SC = Snake('snakeC', RC); SNAKES.append(SC)
    Lc = plen(RC); d_rim = plen(RC[5:]); d_door = plen(RC[6:])
    for t, d_ in ((51.0, plen(RC[3:]) + 0.05), (52.9, d_rim), (54.1, d_door), (55.8, d_door), (56.7, 0.075), (57.5, 0.07), (58.4, d_door + 0.01),
                  (72.0, d_door), (75.0, d_door),
                  (106.3, d_rim), (108.3, d_rim), (109.2, 0.12), (110.25, 0.008), (110.34, 0.0), (110.5, 0.02), (110.7, 0.004), (111.6, 0.03), (112.6, d_rim - 0.02)):
        SC.key_d(t, d_)
    SC.linear(); snake_vis(SC, [(51.0, 74.95), (106.3, 112.95)])
    for t in (53.3, 56.0, 61.9, 72.6, 107.6, 111.0): flick(SC, t)
    # after it gives up it turns away from the door and slides off into the grass (same body, swapped while the camera is on her)
    R3 = RC[:6] + [(0.02, 0.1, 0.0), (-0.15, 0.32, 0.0), (-0.3, 0.7, 0.0), (-0.3, 1.1, 0.0), (-0.4, 1.6, 0.0), (-0.45, 2.3, 0.0)]
    S3 = Snake('snakeC3', R3); SNAKES.append(S3)
    S3.key(112.95, S3.at_i(5) + 0.02); S3.key(114.6, S3.at_i(9)); S3.key(116.0, S3.at_i(10) + 0.2); S3.linear(); snake_vis(S3, [(112.95, 116)])
    flick(S3, 114.9, n=1)
    # next morning: coiled beside her door (K10), v2: a little farther back from the hole (aadi note 7)
    CC2 = V((0.55, YT + 0.15, 0.0)); CP = coil_path(CC2.x, CC2.y, outer=math.atan2(YT - CC2.y, 0.0 - CC2.x)); cb, cc = cast.snake('snakeK10', CP)
    coil = [cb] + [bpy.data.objects[n] for n in cb['parts']]
    vis(coil, [(75.0, 89.45)]); ctg = bpy.data.objects['snakeK10_tongue']; ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=1)
    for t in (77.3, 81.9, 88.4): ctg.hide_render = False; ctg.keyframe_insert('hide_render', frame=F(t)); ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=F(t) + 5)
    CH = V(CP[0]) + V((0, 0, 0.02))
    CLEAR_PATHS += [(RC[:6], 0.06), (R3, 0.06), (CP, 0.06)]
    # v2 (aadi note 5): no black frame. Night to morning like the beaver film: the camera tilts up into the sky, the sun sets,
    # the moon and stars come out, the sun comes back up, and the camera tilts back down onto the coiled snake (swapped at night)
    NA, NB = 74.45, 75.75                                                      # night -> day ramp ~0.7 s (v2 laptop scan: 0.13 s read as a flash)
    for t_, st, to, k_ in ((NA, 'field', None, None), (74.68, 'field', 'dusk', 1.0), (74.86, 'night', None, None), (75.05, 'night', None, None),
                           (75.25, 'night', 'dawn', 0.5), (75.45, 'night', 'dawn', 1.0), (NB, 'field', None, None)):
        if to: sky.set_state(st, frame=F(t_), to=to, k=k_)
        else: sky.set_state(st, frame=F(t_))
    sky.set_state('field', frame=1)
    sunG = sky.build('sun', loc=sky.skypos(-10, 40, base=(0, 0, 0)), size=1.2); moonG = sky.build('moon', loc=sky.skypos(10, 4, base=(0, 0, 0)), size=1.0)
    starG = sky.build('stars', loc=(0, 52, 26), size=1.0, n=70)
    def sky_key(o, t_, az, el): o.location = sky.skypos(az, el, base=(0, 0, 0)); o.keyframe_insert('location', frame=F(t_))
    for t_, el in ((NA, 34), (74.8, -6), (75.25, -6), (NB, 34)): sky_key(sunG, t_, -10, el)
    for t_, el in ((74.7, -6), (74.9, 30), (75.08, 30), (75.45, -6)): sky_key(moonG, t_, 12, el)
    for t_, k_ in ((NA, 0.001), (74.78, 0.001), (74.88, 1.0), (75.12, 1.0), (75.45, 0.001)):
        starG.scale = (k_,) * 3; starG.keyframe_insert('scale', frame=F(t_))
    for g_ in (sunG, moonG, starG): vis([g_] + list(g_.children_recursive), [(74.3, 75.95)])
    # ------------------------------------------------ camera (in front of the cut face)
    def oc(t, tgt, az, el, d, lens=32): orbit(t, tgt, az, el, d, lens)
    oc(51.0, (0.0, YT, -0.12), -90, 5, 0.4)
    oc(51.8, (0.02, YT, -0.26), -88, 4, 0.48)
    oc(52.9, (0.1, YT, -0.12), -95, 8, 0.95)
    oc(54.3, (0.0, YT, -0.22), -90, 3, 0.78)
    oc(55.6, (0.03, YT, -0.12), -100, 12, 0.7)
    oc(57.7, (0.02, YT, -0.23), -90, 4, 0.62)
    oc(60.0, (0.02, YT, -0.2), -92, 4, 0.58)
    oc(61.6, (0.02, YT, -0.19), -90, 6, 0.52)
    oc(62.7, (-0.1, YT, -0.3), -95, 6, 0.7)
    oc(64.0, (-0.44, YT, -0.345), -138, 10, 0.42)                              # from the front: both paws pressing her cheeks
    oc(66.4, (-0.46, YT, -0.35), -146, 12, 0.4)                                # ...and the seeds pour out onto the pile
    oc(68.6, (-0.5, YT, -0.36), -100, 6, 0.55)
    oc(70.4, (-0.2, YT, -0.25), -90, 8, 1.15)
    DOOR = V((0.06, YT + 0.01, 0.015))
    oc(72.2, DOOR, -100, 14, 0.5)                                               # it works out where she lives: head at her door
    oc(74.0, DOOR, -96, 16, 0.42)
    L0 = DOOR + sph(-96, 16) * 0.42
    K.append((74.3, L0, DOOR, 32, -0.13))
    K.append((74.62, L0 + V((0, -0.04, 0.03)), L0 + V((0.0, 1.0, 0.8)), 30, -0.13))   # tilt up ~45 deg into the sky: night falls
    K.append((75.75, L0 + V((0, -0.05, 0.04)), L0 + V((0.0, 1.0, 0.82)), 30, -0.13))  # ...and the sun comes back up
    CM = DOOR.lerp(CC2, 0.5)
    oc(76.25, CM, -98, 18, 1.15, 30)                                           # morning: the snake coiled beside her door
    oc(78.0, CM.lerp(CH, 0.4), -94, 16, 0.85, 30)
    oc(79.0, (-0.43, YT, -0.37), -85, 5, 0.42)
    oc(81.3, (-0.1, YT, -0.2), -90, 14, 1.15)
    oc(82.9, (-0.53, YT, -0.375), -82, 12, 0.42)                                # the pile, close: it gets smaller every day
    oc(85.3, (-0.53, YT, -0.38), -86, 10, 0.4)
    oc(86.6, (0.2, YT, -0.1), -92, 8, 1.15)                                    # her below, the snake above, same frame
    oc(88.0, (0.12, YT, -0.14), -90, 7, 0.85)
    oc(89.25, (0.05, YT, -0.02), -95, 15, 0.45)
    oc(106.35, (0.0, YT, -0.12), -90, 5, 0.42)
    oc(107.0, (0.02, YT, -0.21), -92, 5, 0.6)
    oc(108.4, (0.02, YT, -0.1), -95, 8, 0.6)
    oc(110.1, (0.0, YT, -0.11), -90, 4, 0.36)
    oc(111.5, (0.0, YT, -0.12), -90, 4, 0.33)
    oc(112.3, (-0.12, YT, -0.34), -85, 4, 0.32)
    oc(113.1, (-0.12, YT, -0.34), -88, 4, 0.34)
    oc(114.0, (-0.05, 0.45, 0.0), -95, 22, 1.35)
    oc(115.0, (-0.15, 0.85, 0.05), -95, 20, 1.45)
    oc(115.6, (-0.2, 1.0, 0.05), -95, 22, 1.4)
    lab('arrowdown', 54.3, 1.6, lambda t: V((0.0, FY, -0.2)), text='drop shaft')
    lab('danger', 55.9, 1.5, lambda t: SC.head(t, 0.03))
    lab('sign', 61.6, 1.2, lambda t: V((0.0, FY, -0.12)), text='plug')
    lab('sign', 69.14, 1.3, lambda t: V((-0.57, FY, -0.36)), text='pantry')
    lab('tick', 70.9, 1.1, lambda t: hpt(t, 0.04))
    lab('pin', 72.9, 1.3, lambda t: V((0.0, YT, 0.07)), text='home')
    fixed('tag', 75.6, 1.6, (70, 150), text='next morning')
    fixed('tag', 83.05, 0.9, (70, 150), text='day 2'); fixed('tag', 83.95, 0.85, (70, 150), text='day 3'); fixed('tag', 84.8, 0.9, (70, 150), text='day 4')
    lab('danger', 88.4, 1.0, lambda t: CH)
    lab('bubble', 110.34, 0.7, lambda t: V((0.0, FY, -0.09)), text='BONK!')
    lab('cross', 110.6, 1.0, lambda t: V((0.0, FY + 0.1, -0.07)))
    lab('growl', 114.84, 0.8, lambda t: S3.head(t, 0.0))

print('STAGED %s %.0f s' % (PART, time.time() - T0), flush=True)
# ======================================================================================================== camera rig
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.004; cd.clip_end = 300; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
prev_e = None
for t, loc, tgt, lens, shift in sorted(K, key=lambda k: k[0]):
    q = (tgt - loc).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', prev_e) if prev_e is not None else q.to_euler('XYZ')
    if prev_e is None and e.y > 1.5: e = q.to_euler('XYZ', Euler((1.2, 0.0, e.z)))
    prev_e = e.copy(); cam.location = loc; cam.rotation_euler = e; cd.lens = lens; cd.shift_y = shift
    for p in ('location', 'rotation_euler'): cam.keyframe_insert(p, frame=F(t))
    cd.keyframe_insert('lens', frame=F(t)); cd.keyframe_insert('shift_y', frame=F(t))
for fc in cam.animation_data.action.fcurves:                     # no flips between keys
    if fc.data_path == 'rotation_euler':
        prev = None
        for kp in fc.keyframe_points:
            if prev is not None:
                while kp.co[1] - prev > math.pi: kp.co[1] -= 2 * math.pi
                while kp.co[1] - prev < -math.pi: kp.co[1] += 2 * math.pi
            prev = kp.co[1]
RUNS = dict(surface=[(35.9, 38.4), (103.8, 105.3)], dawn=[], cutaway=[]).get(PART, [])
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points:
        t = (kp.co[0] - 1) / FPS
        if any(a <= t <= b for a, b in RUNS): kp.interpolation = 'LINEAR'
# dips into the door: the camera jumps between windows only inside a black dip (keys at window edges are CONSTANT across the gap)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    pts = fc.keyframe_points
    for a, b in zip(list(pts)[:-1], list(pts)[1:]):
        ta, tb = (a.co[0] - 1) / FPS, (b.co[0] - 1) / FPS
        if not any(x <= ta + 0.05 and tb - 0.05 <= y for x, y in WIN) and tb - ta > 0.3: a.interpolation = 'CONSTANT'
print('CAMERA KEYS %d' % len(K), flush=True)

# ======================================================================================================== nothing pokes through / blocks
def frames_in_win(step):
    out = []
    for a, b in WIN: out += list(range(F(a), min(F(b), NF + 1), step))
    return out
stub = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('stubble', 'drygrass', 'wheat'))]
tufts = [o for o in bpy.data.objects if o.name.startswith(('thistle', 'tuft', 'drygrass', 'pebble', 'grain', 'clod')) and o.dimensions.x < 0.4]
# 1) along the paths (her feet and the snake's body): no stalks through the animals
hp_samples = []
for f in frames_in_win(4):
    sc.frame_set(f)
    if not ham.hide_render and ham.matrix_world.translation.z > -0.05: hp_samples.append(ham.matrix_world.translation.copy())
segs = []
for P, r in CLEAR_PATHS:
    Q = [V(p) for p in P]; segs += [(a, b, r) for a, b in zip(Q[:-1], Q[1:])]
segs += [(p, p, 0.075) for p in hp_samples]
def near_any(x, y):
    p = V((x, y, 0))
    for a, b, r in segs:
        a2 = V((a.x, a.y, 0)); b2 = V((b.x, b.y, 0)); d = b2 - a2; u = 0.0 if d.length_squared < 1e-9 else max(0.0, min(1.0, (p - a2).dot(d) / d.length_squared))
        if (a2 + d * u - p).length < r: return True
    return False
def kill_verts(o, mask):
    if not mask.any(): return 0
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(mask)[0]], context='VERTS'); bm.to_mesh(o.data); bm.free(); return int(mask.sum())
if PART != 'cutaway' or True:
    for o in stub:
        n = len(o.data.vertices); co = np.empty(n * 3, dtype=np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        mw = np.array(o.matrix_world); W4 = (np.c_[co, np.ones(n)] @ mw.T)[:, :3]
        lo = W4[:, :2].min(0); hi = W4[:, :2].max(0)
        mask = np.zeros(n, dtype=bool)
        for a, b, r in segs:
            a2 = np.array([a.x, a.y]); b2 = np.array([b.x, b.y]); d = b2 - a2; L2 = float(d @ d)
            u = np.zeros(n) if L2 < 1e-9 else np.clip(((W4[:, :2] - a2) @ d) / L2, 0, 1)
            mask |= np.linalg.norm(W4[:, :2] - (a2 + u[:, None] * d), axis=1) < r
        if PART == 'cutaway': mask &= W4[:, 2] > -0.02          # lid stubble only
        kill_verts(o, mask)
    for o in list(tufts):
        if o.name.startswith(('thistle', 'tuft', 'drygrass')) and near_any(o.location.x, o.location.y): bpy.data.objects.remove(o)
# 2) camera sightlines: stalks between the lens and the animals (screen-space, sampled every 6 frames)
def subject_pts(f):
    P = []
    if not ham.hide_render: P += stage.eval_bbox(bpy.data.objects['hamster_body'], f)[0]
    for s_ in SNAKES:
        if not s_.body.hide_render:
            t = (f - 1) / FPS; P += [s_.head(t, 0.0), s_.head(t, 0.04)] + [along(s_.route, s_.s(t) - k * 0.1) + V((0, 0, 0.03)) for k in (1, 2, 3)]
    return P
if PART != 'cutaway':
    stub = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('stubble', 'drygrass', 'wheat'))]
    data = []
    for o in stub:
        n = len(o.data.vertices); co = np.empty(n * 3, dtype=np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        mw = np.array(o.matrix_world); data.append((o, (np.c_[co, np.ones(n)] @ mw.T)[:, :3], np.zeros(n, dtype=bool)))
    for f in frames_in_win(12 if QUICK else 6):
        sc.frame_set(f); P = subject_pts(f)
        if not P: continue
        M = np.array(cam.matrix_world.inverted()); tv = 18.0 / cd.lens; th = tv * 9 / 16; sy = cd.shift_y
        def proj(X):
            Q = np.c_[X, np.ones(len(X))] @ M.T; z = -Q[:, 2]; z = np.where(z < 1e-4, 1e-4, z)
            return Q[:, 0] / z / th, Q[:, 1] / z / tv - 2 * sy * 0, -Q[:, 2]
        px_, py_, pz_ = proj(np.array([list(p) for p in P]))
        x0, x1, y0, y1 = px_.min() - 0.06, px_.max() + 0.06, py_.min() - 0.06, py_.max() + 0.12; zmin = pz_.min()
        for o, Wv, mask in data:
            qx, qy, qz = proj(Wv)
            mask |= ((qx > x0) & (qx < x1) & (qy > y0) & (qy < y1) & (qz > 0) & (qz < zmin + 0.02)) | ((qz > 0) & (qz < 0.18) & (np.abs(qx) < 1.0) & (np.abs(qy) < 1.3))
    for o, Wv, mask in data: kill_verts(o, mask)
print('CLEARED %.0f s' % (time.time() - T0), flush=True)
key_outlines(frames_in_win(12 if QUICK else 6), px=2.6)
print('INK %.0f s' % (time.time() - T0), flush=True)

# ======================================================================================================== framing report (self-check)
REP = []
for f in frames_in_win(3):
    sc.frame_set(f); t = (f - 1) / FPS; cl = cam.matrix_world.translation
    if not ham.hide_render:
        hp = hpt(t); v = world_to_camera_view(sc, cam, hp); dist = (hp - cl).length
        if v.z > 0 and not (0.04 < v.x < 0.96 and 0.3 < v.y < 0.98) and not any(abs(t - c) < 0.6 for c, h in DIPS): REP.append((round(t, 2), 'hamster off-frame/caption band', round(v.x, 2), round(1 - v.y, 2)))
        if dist < 0.12: REP.append((round(t, 2), 'camera %.2f m from hamster' % dist))
    for s_ in SNAKES:
        if s_.body.hide_render: continue
        d_ = (s_.head(t) - cl).length
        if d_ < 0.12: REP.append((round(t, 2), 'camera %.2f m from %s head' % (d_, s_.body.name)))
print('FRAMING REPORT %d flags' % len(REP), flush=True)
for r in REP: print('  FLAG', r)
# ======================================================================================================== post data
def px(p, t):
    sc.frame_set(F(t)); v = world_to_camera_view(sc, cam, V(p)); return [round(v.x * 1080), round((1 - v.y) * 1920), round(v.z, 3)]
OUTL = []
for lb in LABELS:
    d = {k: v for k, v in lb.items() if k not in ('fn', 'p2')}
    if 'fn' in lb:
        tr = []; t = lb['t']
        while t <= lb['t'] + lb['dur'] + 1e-6:
            q = px(lb['fn'](t), t)
            if 'p2' in lb: q += px(lb['p2'](t), t)[:2]
            tr.append([round(t, 2)] + q); t += 0.1
        d['track'] = tr; d['xy'] = tr[0][1:]
    OUTL.append(d)
json.dump(dict(fps=FPS, nf=NF, part=PART, windows=WIN, dips=DIPS, labels=OUTL), open(os.path.join(OUT, 'shots_%s.json' % PART), 'w'), indent=1)
sc.frame_set(F(WIN[0][0]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '%s.blend' % PART)); print('BUILT %s %.0f s' % (PART, time.time() - T0), flush=True)
