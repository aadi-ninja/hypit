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
import lib3; lib3.SHADE.update(soft=False, bands3=True, mul=0.45, dark=0.9)   # v5: Lockopia 3 hard tinted bands
import cast, field, sky, look, common, motion, stage, home
from lib3 import key_outlines
from rigbase import set_expression
from motion import apply
from stage import pose_rigid, jump_to, bone_pitch, SlideSnake, glass, pouch_organs, hide_except
from mathutils import Vector, Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view
V = Vector
FPS = 30; DUR = 121.6
_WP = json.load(open(os.path.join(HERE, 'audio', 'vo_warp.json'))); _WK = []
if OPT.get('vo') == 'fin':                  # FIN (aadi on v020: "Too fast, adjust to 2 mins"): the locked natural read (vo_v4_locked, 121.5 s), no trim, no tempo
    _WP = dict(tempo=1.0, knots=[[0.0, 0.0], [DUR, DUR]])
for o_, n_ in _WP['knots']:                 # checker v017 (1-frame pops): a trimmed pause is a jump in old time; per-frame animation
    if _WK and abs(n_ - _WK[-1][1]) < 1e-9: _WK[-1] = ((_WK[-1][0] + o_) / 2, n_)   # (the man's arm) popped there. Knot at the
    else: _WK.append((o_, n_))                                                         # pause middle -> continuous, monotonic map
def warp(t):
    """v5 (RULEBOOK 2026-12-08: VO >= 210 wpm): every time in this file is on the OLD 194 wpm VO; the film plays on the trimmed,
    1.035x take 2 (216 wpm). F() maps an old time to the new frame, so every key, cut and label follows the new voice."""
    for (o0, n0), (o1, n1) in zip(_WK, _WK[1:]):
        if t <= o1: return n1 if o1 - o0 < 1e-9 else n0 + (n1 - n0) * (t - o0) / (o1 - o0)
    return _WK[-1][1] + (t - _WK[-1][0]) / _WP['tempo']
def unwarp(tn):
    for (o0, n0), (o1, n1) in zip(_WK, _WK[1:]):
        if tn <= n1: return o1 if n1 - n0 < 1e-9 else o0 + (o1 - o0) * (tn - n0) / (n1 - n0)
    return _WK[-1][0] + (tn - _WK[-1][1]) * _WP['tempo']
def F(t): return int(round(warp(t) * FPS)) + 1
def TF(f): return unwarp((f - 1) / FPS)                                 # frame -> old (script) time
NF = F(DUR) - 1
WINDOWS = dict(surface=[(0.0, 51.0), (99.7, 106.35), (115.6, DUR)], cutaway=[(51.0, 89.45), (106.35, 115.6)], dawn=[(89.45, 99.7)])
WIN = WINDOWS[PART]
HOUSE_OFF = 8.2    # v004: hidden at 5.6 s it popped out mid-glide; now it goes only once the 7.0 s shot looks away
DIPS = [(50.66, 0.3), (89.45, 0.17), (99.7, 0.17), (106.35, 0.17), (115.6, 0.17)]   # black dips (post), centre/half
def inwin(t): return any(a <= t < b for a, b in WIN)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 4; sc.frame_start, sc.frame_end = 1, NF
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-30)); sc.collection.objects.link(so)
sky.STATES['field'] = ('#d6efff', '#5aa2e0', 0.0); sky.STATES['colddawn'] = ('#ffd7b8', '#6f9bd6', -0.15)
sky.build('world'); sky.set_state('colddawn' if PART == 'dawn' else 'field')
G = field.G
ham = cast.hamster('hamster'); # aadi after v5 ('weird lines appearing on the hamster'): no painted fur strokes; under the hard toon bands they turned into white stripes
look.pass2(bodies=('hamster_body',))
HKIDS = [ham] + list(ham.children_recursive)
def A(rig, action, t0, t1, **kw):
    if rig is ham and action in ('walk', 'trot'): kw.setdefault('scurry', True); kw.setdefault('stride_mul', 0.8)   # v5 note 4: real small-rodent gait
    return apply(rig, action, (F(t0), F(t1) - 1), ground=kw.pop('ground', G), **kw)
def arc_turn(t0, t1, angle, r=0.07, action='walk', n=6):
    """v5 note 6 (aadi: 'spinning and walking'): no turning on the spot. She walks a short curve that ends facing the new way."""
    sc.frame_set(F(t0)); p0 = ham.matrix_world.translation.copy(); h0 = ham.matrix_world.to_euler().z; sg = 1 if angle > 0 else -1
    c = p0 + V((-math.sin(h0), math.cos(h0), 0)) * r * sg; pts = []
    for k in range(1, n + 1):
        a_ = h0 - sg * math.pi / 2 + angle * k / n; pts.append((c.x + r * math.cos(a_), c.y + r * math.sin(a_), 0.0))
    A(ham, action, t0, t1, path=pts)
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
def serpentine(route, amp, wl):
    """insert S-wave points between the route's points on flat ground stretches (>= 0.25 m, z ~ 0). Returns (new route, map from
    original index to new index). Original points stay on the route (keys and cameras keep working); the wave fades in and out
    at each original point so the head path is smooth."""
    P = [V(p) for p in route]; out = [P[0]]; imap = [0]
    for a, b in zip(P[:-1], P[1:]):
        d = b - a; L = d.length
        if L >= 0.25 and abs(a.z) < 0.01 and abs(b.z) < 0.01:
            n = max(4, int(L / (wl / 8))); side = V((-d.y, d.x, 0.0)).normalized(); waves = max(1, round(L / wl))
            for k in range(1, n):
                u = k / n; env = math.sin(math.pi * u) ** 0.5
                out.append(a.lerp(b, u) + side * amp * env * math.sin(2 * math.pi * waves * u))
        out.append(b); imap.append(len(out) - 1)
    return out, imap
class Snake:
    """SlideSnake + a time -> head-position table (keys linear), so the camera and labels know where the head is"""
    def __init__(self, name, route, tail_extra=2.2, twist='Z_UP', amp=0.055, wl=0.42):
        route, self.imap = serpentine(route, amp, wl)                     # v5 (aadi: "snakes go zigzag"): S-wave path, the body follows it
        self.sn = SlideSnake(cast, name, route, tail_extra=tail_extra, twist=twist); self.route = [V(p) for p in route]; self.keys = []
        self.parts, self.tongue, self.body = self.sn.parts, self.sn.tongue, self.sn.body; self.lifts = []
    def rear(self, i, keys, share=((-2, 0.1), (-1, 0.35), (0, 0.85), (1, 1.3), (2, 1.0))):
        i = self.imap[i]
        """v4 (aadi: 'make the animation of the snake upright'): lift route point i (and its neighbours by share) to raise the head
        off the ground along a slope (never vertical: the Z_UP twist rolls the head on its side there). keys: [(t, h metres)]"""
        pts = self.sn.curve.data.splines[0].points; n = len(self.route)
        for di, k_ in share:
            j = n - 1 - (i + di)
            if not 0 <= j < len(pts): continue
            x, y, z, w = pts[j].co; base = z
            for t, h in keys:
                pts[j].co = (x, y, base + h * k_, w); pts[j].keyframe_insert('co', frame=F(t))
            pts[j].co = (x, y, base, w)
        self.lifts.append(keys)
    def lift(self, t):
        h = 0.0
        for K_ in self.lifts:
            for (a, ha), (b, hb) in zip(K_, K_[1:]):
                if a <= t <= b: u = (t - a) / max(b - a, 1e-6); u = u * u * (3 - 2 * u); h += 0.8 * (ha + (hb - ha) * u)
        return h
    def at_i(self, i): return plen(self.route[:self.imap[i] + 1])         # route distance of ORIGINAL route point i
    def d_i(self, i): return plen(self.route[self.imap[i]:])                # distance from original point i to the route end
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
    def head(self, t, dz=0.02): return along(self.route, self.s(t)) + V((0, 0, dz + self.lift(t)))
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
K = []                         # (t, loc, tgt, lens, shift, subj): subj(t) -> subject position (the hold drifts with it)
def sph(az, el): az, el = math.radians(az), math.radians(el); return V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
def orbit(t, tgt, az, el, d, lens=32, shift=-0.13, floor=True, subj=None, hold=True):
    if not inwin(t - 0.02) and not inwin(t + 0.02) and abs(t - DUR) > 1e-3: return
    tgt = V(tgt); loc = tgt + sph(az, el) * d
    if floor and PART != 'cutaway': loc.z = max(loc.z, G(loc.x, loc.y) + 0.035)
    if PART != 'cutaway': loc = clear_cam(tgt, loc)
    K.append((t, loc, tgt, lens, shift, subj if hold else False))
SOLID = ('limestone', 'deadbranch', 'deadtwig', 'treelimb', 'treeleaf', 'wall', 'door', 'step', 'roof', 'moundearth', 'door2')
def clear_cam(tgt, loc):
    """v3 (v3 stills: chase cams ended up inside the big boulders): pull the camera in front of the first solid prop between
    the subject and the lens (grass and stubble are ignored; they are cleared from sightlines later)"""
    dg = bpy.context.evaluated_depsgraph_get(); dv = loc - tgt; L = dv.length
    if L < 1e-4: return loc
    dv.normalize(); o = tgt.copy(); went = 0.0
    for _ in range(12):
        hit, p, n, i, ob, m = sc.ray_cast(dg, o, dv, distance=L - went)
        if not hit: return loc
        if ob.name.startswith(SOLID): return tgt + dv * max(0.12, (p - tgt).length - 0.06)
        went += (p - o).length + 0.002; o = p + dv * 0.002
    return loc
def view_ok(loc, tgt, pts, lens=30, near=0.45):
    """v3: no prop between the lens and her body (aadi: branch across her at 39 s) and no prop filling the frame edge right
    in front of the lens (the cut branch end that read as a brown box at 100.2 s)"""
    dg = bpy.context.evaluated_depsgraph_get(); loc = V(loc)
    for p_ in pts:
        dv = V(p_) - loc; L = dv.length
        if L < 1e-4: continue
        hit, hp, n, i, ob, m = sc.ray_cast(dg, loc, dv.normalized(), distance=L - 0.02)
        if hit and ob.name.startswith(SOLID): return False
    fwd = (V(tgt) - loc).normalized(); rt = fwd.cross(V((0, 0, 1))).normalized(); up = rt.cross(fwd)
    hh = 18.0 / lens; hw = hh * 9 / 16                                   # portrait: the 36 mm sensor spans the height
    for a in (-0.85, -0.4, 0.0, 0.4, 0.85):
        for b in (-0.85, -0.4, 0.0, 0.4, 0.85):
            d_ = (fwd + rt * hw * a + up * hh * b).normalized()
            hit, hp, n, i, ob, m = sc.ray_cast(dg, loc, d_, distance=near)
            if hit and ob.name.startswith(SOLID): return False
    return True
def orbit_clear(t, tgt, cands, lens=30, pts=None, **kw):
    """orbit() with the first candidate (az, el, d) whose view is clear (falls back to the last one)"""
    sc.frame_set(F(t)); pts = pts or [hhead(t), hpt(t), hbone(t, 'hips', 'head')]; tgt = V(tgt)
    for az, el, d in cands:
        loc = tgt + sph(az, el) * d
        if PART != 'cutaway': loc.z = max(loc.z, G(loc.x, loc.y) + 0.035)
        if view_ok(loc, tgt, pts, lens): break
    orbit(t, tgt, az, el, d, lens, **kw)
def proj(loc, tgt, p, lens, shift=-0.13):
    """(x, y_from_top, depth) of world point p for a camera at loc looking at tgt (portrait, sensor fit = height)"""
    q = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y'); v = q.to_matrix().inverted() @ (V(p) - V(loc))
    if v.z > -1e-4: return (9, 9, 0)
    hh = 18.0 / lens; hw = hh * 9 / 16
    return (0.5 + (v.x / -v.z) / (2 * hw), 0.5 - (v.y / -v.z) / (2 * hh) + shift, -v.z)
def best_two(ts, fa, fb, lens, dazs=range(-75, 76, 15), sep=0.0, els=(6, 12, 18, 26)):
    """checker T03/C11: a two-shot that keeps BOTH heads in frame and above the captions (y < 0.62) at every t; biggest A wins.
    returns (lerp, az(t) function, el, d)"""
    best = None
    for lp in (0.2, 0.3, 0.45):
        for daz in dazs:
            for el in els:
                for d in (0.5, 0.7, 0.9, 1.2, 1.6, 2.0, 2.5):
                    sz = 0.0; ok = True
                    for t in ts:
                        a, b = fa(t), fb(t); tgt = a.lerp(b, lp); az = math.degrees(math.atan2(a.y - b.y, a.x - b.x)) + daz
                        loc = tgt + sph(az, el) * d; loc.z = max(loc.z, G(loc.x, loc.y) + 0.035)
                        pa, pb = proj(loc, tgt, a, lens), proj(loc, tgt, b, lens)
                        if not (0.15 < pa[0] < 0.85 and 0.25 < pa[1] < 0.6 and 0.12 < pb[0] < 0.88 and 0.12 < pb[1] < 0.6): ok = False; break
                        if sep and math.hypot(pa[0] - pb[0], (pa[1] - pb[1]) * 16 / 9) < sep: ok = False; break   # v009: the snake hid right behind her
                        sz += 1.0 / max(pa[2], 0.05)
                    if ok and (best is None or sz > best[0]): best = (sz, lp, daz, el, d)
    if best is None: print('BEST_TWO none', ts, flush=True); best = (0, 0.3, 0, 8, 1.2)
    _, lp, daz, el, d = best; print('BEST_TWO', ts, best, flush=True)
    return lp, (lambda t: math.degrees(math.atan2(fa(t).y - fb(t).y, fa(t).x - fb(t).x)) + daz), el, d
def fit_shot(tgt, pts, azs, els, ds, lens, box=(0.08, 0.92, 0.06, 0.64), score=None):
    """FIN framing fixes: search (az, el, d) around tgt so every world point in pts (list of (point, box or None)) sits inside
    its box (x0, x1, y0, y1 from the top) of the portrait frame; the biggest view (score, default smallest d) wins."""
    best = None
    for az in azs:
        for el in els:
            for d in ds:
                loc = V(tgt) + sph(az, el) * d; loc.z = max(loc.z, G(loc.x, loc.y) + 0.035); ok = True
                if PART != 'cutaway' and (clear_cam(V(tgt), loc) - loc).length > 1e-4: continue    # a tree/rock would pull the lens in: skip
                for p, bx in pts:
                    x0, x1, y0, y1 = bx or box; q = proj(loc, tgt, p, lens)
                    if not (x0 < q[0] < x1 and y0 < q[1] < y1): ok = False; break
                if ok:
                    s_ = score(loc) if score else -d
                    if best is None or s_ > best[0]: best = (s_, az, el, d)
    print('FIT_SHOT', best, flush=True)
    return best
def lookat(t, loc, tgt, lens=32, subj=None, hold=True):
    if inwin(t): K.append((t, V(loc), V(tgt), lens, -0.13, subj if hold else False))
def hpt(t, dz=0.03):
    sc.frame_set(F(t)); pb = ham.pose.bones['chest']; return ham.matrix_world @ ((pb.head + pb.tail) / 2) + V((0, 0, dz))
def hhead(t, dz=0.0):
    sc.frame_set(F(t)); pb = ham.pose.bones['head']; return ham.matrix_world @ pb.tail + V((0, 0, dz))
def hbone(t, b, end='tail'):
    sc.frame_set(F(t)); pb = ham.pose.bones[b]; return ham.matrix_world @ (pb.tail if end == 'tail' else pb.head)
def hhd(t): sc.frame_set(F(t)); return math.degrees(ham.matrix_world.to_euler().z)
HAMS = lambda t: hpt(t)                                                  # camera subject: her chest
def sitpose(f, x, y, fz, pitch_deg, hd, front=None, head_deg=0.0):
    """v3: sitting / rearing up with BOTH hind feet flat on the floor at height fz (nothing hangs in the air).
    front: {'FL': (x, y, z), 'FR': ...} wanted front-paw positions in rig rest space (4x units) or None (paws follow the body)"""
    th = math.radians(pitch_deg); R = Euler((0, th, hd)).to_matrix(); Mi = R.inverted(); s0 = 0.25
    HREST = {'HL': (-0.13, 0.11, 0.015), 'HR': (-0.13, -0.11, 0.015)}; FREST = {'FL': (0.125, 0.066, 0.015), 'FR': (0.125, -0.066, 0.015)}
    lift = fz - (R @ (V(HREST['HL']) * s0)).z
    feet = {}
    for ln, rest in HREST.items():
        w = R @ (V(rest) * s0); w.z = fz + 0.003 - lift; feet[ln] = tuple((Mi @ w) / s0 - V(rest))
    for ln, rest in FREST.items():
        if front and ln in front: feet[ln] = tuple(V(front[ln]) - V(rest))
    pose_rigid(ham, f, (x, y, lift), head=hd, pitch=th, feet_off=feet)
    if head_deg: bone_pitch(ham, f, {'head': head_deg})
DUSTM = None
def dust(t0, t1, every=0.06, size=0.007, life=0.45, ground=None):
    """v3 (aadi: "the speeding animation is like trash... we are building a 3D film... the air moves in the opposite direction"):
    real 3D dust puffs kicked up behind her hind feet as she runs; each one stays where it was kicked up, swells and fades, so
    the trail streams out BEHIND her (opposite to her run)"""
    global DUSTM
    DUSTM = DUSTM or [common.toon('dustpuff%d' % k, c) for k, c in enumerate(('#e8d2ac', '#dcc49a', '#f0e0c0'))]
    gz = ground or G; t = t0; k = 0
    while t < t1:
        sc.frame_set(F(t)); M = ham.matrix_world; back = M @ V((-0.15, 0.0, 0.0)); fwd = (M @ V((0.2, 0, 0)) - back); fwd.z = 0
        if fwd.length > 1e-5: fwd.normalize()
        for side in (-1, 1):
            p = back + V((0, 0, 0)) + V((-fwd.y, fwd.x, 0)) * side * 0.02; p.z = gz(p.x, p.y) + 0.006
            o = common.prim('ico_sphere', 'dust', tuple(p), (size,) * 3, DUSTM[(k + side) % 3], subdivisions=2)   # no ink: ink width keyed on a ~0 scale = black blob
            drift = -fwd * 0.05 + V((0, 0, 0.025)) + V((-fwd.y, fwd.x, 0)) * side * 0.015
            for u, sc_ in ((0.0, 0.25), (0.25, 1.0), (0.7, 1.15), (1.0, 0.01)):
                o.location = p + drift * u; o.scale = (size * sc_ * (1 + 0.3 * u),) * 3
                o.keyframe_insert('location', frame=F(t + life * u)); o.keyframe_insert('scale', frame=F(t + life * u))
            vis([o], [(t, t + life)])
        t += every; k += 1
def land_puff(t, p, n=9, size=0.009, life=0.5):
    """checker v011: a landing kicks up a low ring of soft sand-coloured 3D puffs AROUND her feet (never over her face)"""
    global DUSTM
    DUSTM = DUSTM or [common.toon('dustpuff%d' % k, c) for k, c in enumerate(('#e8d2ac', '#dcc49a', '#f0e0c0'))]
    p = V(p)
    for k in range(n):
        a = 2 * math.pi * k / n + 0.3; d = V((math.cos(a), math.sin(a), 0.0)); q = p + d * 0.035; q.z = G(q.x, q.y) + 0.004
        o = common.prim('ico_sphere', 'dust', tuple(q), (size,) * 3, DUSTM[k % 3], subdivisions=2)
        for u, sc_ in ((0.0, 0.3), (0.3, 1.0), (0.75, 0.9), (1.0, 0.01)):
            o.location = q + d * 0.05 * u + V((0, 0, 0.008 * u)); o.scale = (size * sc_ * (1 + 0.4 * u),) * 3
            o.keyframe_insert('location', frame=F(t + life * u)); o.keyframe_insert('scale', frame=F(t + life * u))
        vis([o], [(t, t + life)])
LABELS = []
def sun3d(name, az, el, size, t0, t1, R=58.0, el0=None):
    """sky sun disc + 12 turning rays, in the sky dome direction (az from +y, el), shown t0..t1; returns its position"""
    g = sky.build('sun', loc=sky.skypos(az, el, R=R, base=(0, 0, 0)), size=size); c = V(g.location)
    if el0 is not None:                                                  # v5: rising sun (from el0 up to el over t0..t1)
        c0 = V(sky.skypos(az, el0, R=R, base=(0, 0, 0)))
        for t_, p_ in ((t0, c0), (t1, c)):
            g.location = p_; g.keyframe_insert('location', frame=F(t_))
        for fc in g.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    d = -c.normalized(); u = d.cross(V((0, 0, 1))).normalized(); w = u.cross(d)
    piv = bpy.data.objects.new(name + '_rays', None); sc.collection.objects.link(piv); piv.location = c
    if el0 is not None: piv.parent = g; piv.location = (0, 0, 0)            # rays ride with the rising disc
    piv.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    rm = common.toon(name + 'ray', '#ffc828', emit=True)
    for k in range(12):
        a = k * math.pi / 6; r0 = 2.6 * size * 1.35
        o = common.prim('cube', name + '_ray', (r0 * 1.25 * math.cos(a), r0 * 1.25 * math.sin(a), 0.0), (0.55 * size, 0.18 * size, 0.05), rm, rot=(0, 0, a))
        common.outline(o, 0.1 * size); o.parent = piv
    for t_, k_ in ((t0, 0.0), (t1, 1.0)):
        e = d.to_track_quat('Z', 'Y').to_euler(); e.rotate_axis('Z', 1.2 * k_ * (t1 - t0) / 2.0)
        piv.rotation_euler = e; piv.keyframe_insert('rotation_euler', frame=F(t_))
    for fc in piv.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    objs = [g] + list(g.children_recursive) + [piv] + list(piv.children)
    for o_ in objs:
        if hasattr(o_, 'visible_shadow'): o_.visible_shadow = False
    vis([o for o in objs if o.type == 'MESH'], [(t0, t1)]); return c

def lab(kind, t, dur, fn, **kw):
    if inwin(t): LABELS.append(dict(kind=kind, t=t, dur=dur, fn=fn, **kw))
def fixed(kind, t, dur, xy, **kw):
    if inwin(t): LABELS.append(dict(kind=kind, t=t, dur=dur, xy=list(xy), **kw))
SNAKES = []; CLEAR_PATHS = []   # (polyline, radius) where stubble/grass gets cleared (nothing pokes through the animals)

# ======================================================================================================== SURFACE (day)
if PART == 'surface':
    W = field.build_surface()
    # hook + ending (v2 notes 1 and 8): the house at the field edge, the man, her cage with the blue bowl and her wheel
    HS = home.house(); CG = home.cage(); FZ = CG['floor_z']; CB = CG['bowl']; S0 = V((CB.x + 0.085, CB.y, FZ))
    MAN = home.Man((3.62, 1.5, 0.0), math.pi)
    home.spin_wheel(CG['wheel'], 1, F(DUR), 9)
    # v3: the crow sits on a low branch of a field tree above her gathering spot (aadi: "on a tree, not on a random pole")
    GAT = V((2.52, 1.62, 0.0))                                                        # where she gathers seeds
    CRP = (1.98, 1.86); CR = home.crow(CRP, math.degrees(math.atan2(GAT.y - CRP[1], GAT.x - CRP[0])), post_h=0.85, tree_xy=(1.5, 2.25))
    gm = common.toon('grain2', '#e7c27a'); rnd = random.Random(3)
    for i in range(90):                                                               # seeds lying out in the open
        x, y = rnd.uniform(2.18, 2.75), rnd.uniform(1.22, 1.85)
        common.prim('uv_sphere', 'grain', (x, y, G(x, y) + 0.002), (0.0035, 0.002, 0.002), gm, rot=(0, 0, rnd.uniform(0, 3)), segments=8, ring_count=5)
    # ------------------------------------------------ the hook: she eats from her blue bowl in the cage; the man scoops her up and throws her out
    cage_g = lambda x, y: FZ
    jump_to(ham, tuple(S0), math.pi, 1, ground=cage_g); pouch(0.0, 0.0); expr('happy', 0.0)
    A(ham, 'bite_grass', 0.0, 1.1, head=math.pi, ground=cage_g)
    M0 = MAN.spine_matrix(0.0, 0.0); REST = tuple(M0 @ V((0.0, -0.27, -0.1)))
    vis([MAN.ua, MAN.fa] + list(MAN.hand.children), [(0.42, 3.2), (115.5, 119.6)])
    LIFT0 = 1.12; REL = 2.05; LAND = 2.7
    HAND = [(0.0, REST), (0.45, REST), (0.68, (S0.x + 0.04, S0.y - 0.15, FZ + 0.15)), (0.9, (S0.x + 0.025, S0.y - 0.1, FZ + 0.02)), (LIFT0, (S0.x + 0.01, S0.y - 0.02, FZ + 0.004)),
            (1.6, (3.52, 1.72, 1.12)), (1.86, (3.6, 1.72, 0.98)), (REL, (3.24, 1.66, 1.22)), (2.35, (3.16, 1.64, 1.42)), (3.0, REST), (3.6, REST)]
    SPN = [(0.0, (0.0, 0.0)), (0.45, (0.0, 0.0)), (0.9, (0.55, -0.75)), (LIFT0, (0.62, -0.8)), (1.6, (0.15, -0.15)), (1.86, (0.1, 0.05)),
           (REL, (0.32, 0.0)), (2.35, (0.22, 0.0)), (3.0, (0.0, 0.0))]
    PALM = [(0.0, (math.pi,)), (0.6, (math.pi / 2,)), (1.4, (math.pi / 2,)), (1.8, (math.pi,))]
    hand_track = {}
    for f in range(1, F(3.7)):
        t = TF(f); pit, yaw = home.smooth_path(SPN, t); H = home.smooth_path(HAND, t)
        hand_track[f] = MAN.key(f, pit, yaw, H, palm_dir=home.smooth_path(PALM, t)[0])
    # v4 notes 1/11: a real grip: open flat to slide under her, fingers curl up round her sides as he lifts, open wide on the throw
    for t_, c_ in ((0.0, 0.2), (0.6, 0.2), (0.95, 0.02), (LIFT0, 0.05), (1.35, 0.5), (1.86, 0.5), (REL - 0.06, 0.45), (REL + 0.08, 0.0), (2.6, 0.0), (3.1, 0.25),
                   (115.5, 0.55), (118.6, 0.55), (119.0, 0.25)):
        home.set_curl(MAN.hmesh, c_, F(t_))
    LP = V((2.42, 1.58, 0.0)); LP.z = G(LP.x, LP.y)
    for f in range(F(LIFT0), F(REL) + 1):
        H, u = hand_track[f]; pose_rigid(ham, f, tuple(H + V((0, 0, 0.022))), head=math.atan2(u.y, u.x))
    P5 = hand_track[F(REL)][0] + V((0, 0, 0.022)); expr('scared', REL - 0.1)
    for f in range(F(REL) + 1, F(LAND) + 1):
        u = (TF(f) - REL) / (LAND - REL); p = P5.lerp(LP, u); p.z = P5.z + (LP.z - P5.z) * u + 0.55 * 4 * u * (1 - u)
        pose_rigid(ham, f, tuple(p), head=math.pi, pitch=-2 * math.pi * 0.85 * u)
    pose_rigid(ham, F(LAND) + 1, tuple(LP), head=math.pi, squash=0.8)
    pose_rigid(ham, F(LAND + 0.15), tuple(LP), head=math.pi, squash=0.92)
    jump_to(ham, tuple(LP), math.pi, F(2.9))
    A(ham, 'shiver', 2.9, 3.6, head=math.pi); expr('scared', 3.0)
    A(ham, 'idle_breathe', 3.6, 6.9);   # v5 note 6: no turn on the spot after the landing
    expr('scared', 4.5)
    HD = home.door; HD(HS['pivot'], 1, 100); HD(HS['pivot'], F(3.15), 100); HD(HS['pivot'], F(3.5), 0); HD(HS['pivot'], F(115.0), 0); HD(HS['pivot'], F(115.5), 100)
    # "could be her last": a crow's shadow sweeps over her (aadi: no visual for "her last")
    shm = common.toon('birdshadow', '#9a7a58')
    bsh = common.prim('uv_sphere', 'birdshadow', (0, 0, 0), (0.09, 0.035, 0.002), shm, segments=16, ring_count=6)
    for s_ in (-1, 1):
        w_ = common.prim('uv_sphere', 'birdshadow_w', (0.0, 0.1 * s_, 0.0), (0.04, 0.12, 0.0015), shm, rot=(0, 0, -0.35 * s_), segments=12, ring_count=5); w_.parent = bsh
    for t, p in ((3.7, LP + V((-0.9, 0.5, 0.004))), (4.15, LP + V((0.0, 0.0, 0.004))), (4.6, LP + V((0.9, -0.5, 0.004)))):
        bsh.location = p; bsh.rotation_euler = (0, 0, math.atan2(-0.5, 0.9)); bsh.keyframe_insert('location', frame=F(t)); bsh.keyframe_insert('rotation_euler', frame=F(t))
    vis([bsh] + list(bsh.children), [(3.7, 4.62)])
    # "there's no food bowl": her blue bowl pops up beside her, gets a red cross, and is gone
    gb_m = common.toon('ghostbowl', '#3f8fe0'); gb_i = common.toon('ghostbowlin', '#2b6fc0')
    GBP = LP + V((-0.02, -0.11, 0.0)); gb = common.prim('cylinder', 'ghostbowl', tuple(GBP), (0.045, 0.045, 0.012), gb_m, vertices=40); common.outline(gb, 0.0015)
    gbi = common.prim('cylinder', 'ghostbowlin', (0, 0, 0.75), (0.85, 0.85, 0.3), gb_i, vertices=32); gbi.parent = gb
    for t, k_ in ((5.8, 0.01), (6.0, 1.1), (6.1, 1.0), (6.85, 1.0), (7.05, 0.01)):
        gb.scale = (0.045 * k_, 0.045 * k_, 0.012 * k_); gb.location = GBP + V((0, 0, 0.012 * k_)); gb.keyframe_insert('scale', frame=F(t)); gb.keyframe_insert('location', frame=F(t))
    vis([gb, gbi], [(5.8, 7.05)])
    # ------------------------------------------------ out in the open: she gathers seeds (moving and picking at the same time)
    A(ham, 'trot', 6.9, 7.6, path=[(2.48, 1.62, 0.0), (GAT.x, GAT.y, 0.0)]); expr('calm', 7.0)
    A(ham, 'bite_grass', 7.6, 10.6, head=math.radians(160))                    # sniffs the seeds; the crow watches from its branch
    A(ham, 'walk', 10.6, 11.1, path=[(2.49, 1.6, 0.0)])
    A(ham, 'idle_breathe', 11.1, 13.2, head=0.0)                               # side-on for the 15 cm bar
    expr('determined', 13.3)
    FW = [V((2.49, 1.6, 0)), V((2.45, 1.55, 0)), V((2.41, 1.5, 0)), V((2.37, 1.45, 0)), V((2.33, 1.4, 0)), V((2.3, 1.36, 0)), V((2.27, 1.32, 0))]
    t = 13.3 + 6 * 1.03
    # FIN (aadi on v020: "the hamster's walk cycle is bad when it stuffs seeds into its mouth"): the 0.35 s walk clips between
    # bite_grass holds started and stopped the legs 6 times (stride never settled, feet re-planted). Now ONE continuous forage walk
    # along the same seed line: her speed swells and dips 6 times, legs always stepping with the distance, head dipping to pick a
    # seed at each slow point; the pouches fill a sixth per pick.
    A(ham, 'walk', 13.3, t, path=[tuple(p) for p in FW[1:]], pulses=6, pulse_amp=0.75)
    for k in range(6):
        tp = 13.3 + (t - 13.3) * (k + 1) / 6.0; pouch(k / 6.0, tp - 0.45); pouch((k + 1) / 6.0, tp)
    A(ham, 'idle_breathe', t, 19.7); expr('happy', 17.9)                     # t = 19.48: cheeks full, side-on for the shoulder reach
    # v5 (aadi: "pouch... only show it on close-up and in invisible, and see its filling"): x-ray ONLY on the two close-ups
    # (15.3-19.6 s): her body turns to glass, the sacs show, and the seeds pop into the sacs one by one from the mouth back to
    # the shoulders as she stuffs them in
    XR = (15.35, 19.6); po = pouch_organs(ham); sacs = [o for o in po if not o.name.startswith('pouchorganseed')]
    seeds_ = sorted([o for o in po if o.name.startswith('pouchorganseed')], key=lambda o: -o.location.x)
    vis(sacs, [XR]); glass(ham, [(F(XR[0]), F(XR[1]) - 1)], head_only=0.64)
    for k, o in enumerate(seeds_):
        tk = 13.65 + (19.3 - 13.65) * (k + 1) / len(seeds_)
        vis([o], [(max(XR[0], tk), XR[1])])
    expr('determined', 19.75)
    A(ham, 'trot', 19.7, 21.1, path=[(2.2, 1.24, 0.0), (2.16, 1.16, 0.0)])     # rushes them home
    A(ham, 'idle_breathe', 21.1, 22.85); expr('happy', 21.3)
    A(ham, 'walk', 22.85, 26.2, path=[(2.13, 1.08, 0.0), (2.09, 1.0, 0.0), (2.06, 0.95, 0.0)])   # on her way home, natural walk, legs seen
    A(ham, 'idle_breathe', 26.2, 27.4)
    arc_turn(27.4, 28.4, math.radians(120)); expr('scared', 27.8)     # turns: the snake is coming
    A(ham, 'idle_breathe', 28.4, 31.6)
    A(ham, 'shiver', 31.6, 35.45)
    RUN = [tuple(p) + (0.0,) for p in field.RUNP[:7]]
    expr('determined', 35.5)
    A(ham, 'gallop', 35.45, 39.25, path=RUN)                                   # between the big rocks, under the branch
    dust(35.6, 39.25)
    arc_turn(39.25, 40.3, -2.3, r=0.06)                           # looks back for the snake
    A(ham, 'idle_breathe', 40.3, 48.2); expr('scared', 46.5)
    A(ham, 'trot', 48.2, 49.62, path=[(0.25, 0.08, 0.0), (0.07, 0.022, 0.0)]); expr('determined', 48.3)
    # the dive (v3: "the entry is too vertical... levitating"): nose first into the round door, sliding DOWN the sloping entry
    sc.frame_set(F(49.62)); hd = ham.matrix_world.to_euler().z
    for t_, p_, pit_, sq_ in ((49.68, (0.045, 0.014, G(0.045, 0.014) + 0.004), 18, 1.0), (49.86, (0.012, 0.004, -0.018), 40, 0.94),
                              (50.04, (-0.03, 0.0, -0.05), 46, 0.9), (50.22, (-0.065, 0.0, -0.085), 48, 0.9), (50.4, (-0.1, 0.0, -0.12), 50, 0.9)):
        pose_rigid(ham, F(t_), p_, head=hd, pitch=math.radians(pit_), squash=sq_)
    # ------------------------------------------------ H: one morning comes up hot -> the chase home -> the drop
    HG = V((0.66, -0.46, 0.0))
    jump_to(ham, tuple(HG), math.radians(200), F(99.7)); pouch(0.6, 99.7); expr('happy', 99.7)
    A(ham, 'bite_grass', 99.7, 102.2, head=math.radians(200)); pouch(1.0, 101.8)
    expr('scared', 102.25); arc_turn(102.2, 102.9, math.radians(-60), r=0.05)
    expr('determined', 103.2)
    HP = [(0.47, -0.31, 0.0), (0.27, -0.16, 0.0), (0.12, -0.05, 0.0), (0.07, -0.02, 0.0)]
    A(ham, 'gallop', 102.9, 105.55, path=HP); dust(103.0, 105.5)
    sc.frame_set(F(105.55)); hd2 = ham.matrix_world.to_euler().z
    for t_, p_, pit_, sq_ in ((105.62, (0.045, 0.014, G(0.045, 0.014) + 0.004), 18, 1.0), (105.78, (0.012, 0.004, -0.018), 40, 0.94),
                              (105.94, (-0.03, 0.0, -0.05), 46, 0.9), (106.1, (-0.065, 0.0, -0.085), 48, 0.9), (106.26, (-0.1, 0.0, -0.12), 50, 0.9)):
        pose_rigid(ham, F(t_), p_, head=hd2, pitch=math.radians(pit_), squash=sq_)
    # ------------------------------------------------ the end: back home in her cage, the man pours seeds into her bowl
    jump_to(ham, tuple(S0), math.pi, F(115.6), ground=cage_g); pouch(0.0, 115.6); expr('happy', 115.6)
    A(ham, 'idle_breathe', 115.6, 117.6, head=math.pi, ground=cage_g, pitch_add={'head': -18})
    A(ham, 'bite_grass', 117.6, DUR + 0.1, head=math.pi, ground=cage_g)
    SCM = common.toon('scoop', '#f2f2f2'); scoop = common.prim('cylinder', 'scoop', (0.065, 0.0, 0.03), (0.021, 0.021, 0.02), SCM, vertices=20)
    scoop.parent = MAN.hand; common.outline(scoop, 0.002)
    vis([scoop], [(115.5, 118.6)])
    POUR = (CB.x + 0.0, CB.y - 0.1, FZ + 0.2)
    HAND2 = [(115.5, POUR), (116.2, POUR), (117.2, POUR), (117.9, (3.5, 1.7, 1.15)), (118.7, REST), (DUR, REST)]
    SPN2 = [(115.5, (0.45, -0.7)), (117.2, (0.45, -0.7)), (118.7, (0.0, 0.0)), (DUR, (0.0, 0.0))]
    TILT = [(115.5, (0.0,)), (116.2, (0.0,)), (116.6, (1.7,)), (117.1, (1.7,)), (117.5, (0.0,)), (DUR, (0.0,))]
    for f in range(F(115.5), NF + 1):
        t = TF(f); pit, yaw = home.smooth_path(SPN2, t)
        MAN.key(f, pit, yaw, home.smooth_path(HAND2, t), palm_dir=math.pi / 2, tilt=home.smooth_path(TILT, t)[0])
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
    HOUSE_HIDE = []
    for o in HOMEOBJS + [o for o in MAN.all if o not in (MAN.ua, MAN.fa) and o not in MAN.hand.children]:
        if o.type == 'MESH' or o.children: vis([o], [(0.0, HOUSE_OFF), (115.5, DUR + 1)]); HOUSE_HIDE.append(o)
    # ------------------------------------------------ the snake: out of the margin grass straight at her, stopped by the rock slot, round the north side
    RA = [(1.82, 4.2, 0.0), (1.86, 3.7, 0.0), (1.92, 3.2, 0.03), (2.0, 2.6, 0.0), (2.08, 1.95, 0.0), (2.12, 1.55, 0.0), (2.1, 1.2, 0.0),
          (1.75, 0.95, 0.0), (1.48, 0.74, 0.0), (1.38, 0.67, 0.0)]
    # v5 (aadi note 8, option 3): it follows her INTO the zigzag rock passage, its long body jams at the dogleg, it backs out
    # and goes the long way around. Two snakes on the same first 10 route points swap invisibly at 42.25 s (same body shape).
    RJ = RA + [(1.25, 0.6, 0.0), (1.15, 0.49, 0.0), (1.08, 0.44, 0.0)]
    RL = RA + [(1.47, 0.86, 0.0), (1.36, 1.04, 0.0), (1.1, 1.1, 0.0), (0.75, 1.03, 0.0), (0.45, 0.86, 0.0), (0.25, 0.62, 0.0), (0.14, 0.38, 0.0),
               (0.08, 0.16, 0.0), (0.05, 0.06, 0.0)]
    SAJ = Snake('snakeA', RJ); SAL = Snake('snakeA2', RL); SNAKES.extend([SAJ, SAL]); SWAP = 42.25
    for t, i, ds in ((0.0, 0, 0), (26.0, 0, 0), (26.7, 1, 0), (27.5, 2, 0), (28.6, 3, 0), (29.9, 4, 0), (35.3, 5, 0), (36.4, 6, 0), (37.4, 7, 0),
                     (38.6, 8, 0), (39.2, 9, 0), (39.75, 10, 0), (40.1, 11, 0), (40.35, 12, -0.03),
                     (40.55, 12, -0.07), (40.75, 12, -0.035), (40.95, 12, -0.08), (41.15, 12, -0.04), (41.4, 12, -0.09), (41.6, 12, -0.05),
                     (41.75, 11, 0), (42.0, 10, -0.04), (SWAP, 9, 0), (SWAP + 1.0, 9, 0)):
        SAJ.key(t, SAJ.at_i(i) + ds)                                   # head jabs at the dogleg, stuck, then reverses out
    SAJ.linear(); snake_vis(SAJ, [(26.0, SWAP)])
    for t, i in ((0.0, 9), (SWAP, 9), (42.9, 10), (43.5, 11), (44.5, 12), (46.3, 13), (48.0, 14), (49.2, 15), (50.0, 16), (50.6, 17), (51.0, 18)):
        SAL.key(t, SAL.at_i(i))
    SAL.linear(); snake_vis(SAL, [(SWAP, 51.1)])
    class SnakeSeq:                                                    # cameras/labels: one snake A, whichever is on screen
        def __init__(self, a, b, t): self.a, self.b, self.t = a, b, t; self.route = a.route
        def _s(self, t): return self.a if t < self.t else self.b
        def head(self, t, dz=0.02): return self._s(t).head(t, dz)
        def tail(self, t): return self._s(t).tail(t)
        def heading(self, t): return self._s(t).heading(t)
    SA = SnakeSeq(SAJ, SAL, SWAP)
    for t in (27.4, 33.9, 39.9, 40.6, 41.2): flick(SAJ, t)
    for t in (46.6, 50.3): flick(SAL, t)
    # snake H: in plain view from the start, sliding in from the east across the open ground, then on her heels
    RH = [(3.0, -1.5, 0.0), (2.5, -1.25, 0.0), (2.0, -1.0, 0.0), (1.55, -0.8, 0.0), (1.15, -0.62, 0.0), (0.85, -0.47, 0.0), (0.55, -0.33, 0.0),
          (0.3, -0.18, 0.0), (0.13, -0.06, 0.0), (0.07, -0.02, 0.0)]
    SH = Snake('snakeH', RH); SNAKES.append(SH)
    for t, i in ((99.7, 0), (100.9, 1), (101.9, 2), (102.6, 3), (103.4, 4), (104.2, 5), (104.9, 6), (105.6, 7), (106.0, 8), (106.4, 9)):
        SH.key(t, SH.at_i(i) + (0.05 if i == 9 else 0.0))
    SH.linear(); snake_vis(SH, [(99.7, 106.5)]); flick(SH, 102.0); flick(SH, 104.6, n=1)
    CLEAR_PATHS += [(SAJ.route, 0.05), (SAL.route, 0.05), (SH.route, 0.05), (RUN, 0.07), ([tuple(p) for p in FW], 0.07), (HP, 0.07)]
    # the crow: watches her from its branch (head down, cocks it), then flies off before the snake comes
    cr, chd = CR['root'], CR['head']
    for t, pit, roll in ((0.0, 0.0, 0.0), (8.8, 0.0, 0.0), (9.1, 0.6, 0.0), (9.7, 0.65, 0.35), (10.2, 0.6, -0.2), (11.0, 0.55, 0.0), (12.3, 0.3, 0.0)):
        chd.rotation_euler = (roll, pit, 0.0); chd.keyframe_insert('rotation_euler', frame=F(t))
    c0 = V(cr.location); fly = V((-1.1, 1.3, 1.0))
    cr.keyframe_insert('location', frame=F(12.35)); cr.keyframe_insert('rotation_euler', frame=F(12.35))
    cr.rotation_euler = (0, math.radians(-15), math.atan2(fly.y, fly.x)); cr.keyframe_insert('rotation_euler', frame=F(12.6))
    for k in range(1, 6):
        u = k / 5; cr.location = c0 + fly * (u ** 1.4); cr.keyframe_insert('location', frame=F(12.35 + 1.0 * u))
    for f in range(F(12.35), F(13.5)):
        a_ = math.radians(65) * math.sin((f - F(12.35)) * 2 * math.pi / 5)
        for s_, w in zip((-1, 1), CR['wings']): w.rotation_euler = (s_ * a_, 0, 0); w.keyframe_insert('rotation_euler', frame=f)
    vis([o for o in CR['objs'] if o not in CR['post']], [(0.0, 13.4)])
    CRH = lambda t: CR['head'].matrix_world.translation.copy()
    # ------------------------------------------------ camera: one shot per line, held, short glides (beaver grammar); lens per shot size
    CAMIN = V((3.4, 1.86, 1.2))
    lookat(0.0, CAMIN, hpt(0.0), 34)                                             # in her cage at home, eating from her bowl
    lookat(0.8, CAMIN + V((-0.03, -0.05, 0.08)), hpt(0.8).lerp(V((3.62, 1.8, 0.95)), 0.2), 32, hold=False)
    lookat(1.45, V((3.12, 1.97, 1.2)), V((3.55, 1.8, 1.05)), 30, hold=False)     # the man lifts her out of the cage
    lookat(1.95, V((2.78, 1.2, 1.05)), V((3.32, 1.66, 1.18)), 26, hold=False)    # ...and throws her out of his house
    for t in (2.2, 2.45, 2.7):
        lookat(t, hpt(t) + V((-0.25, -1.05, 0.12)), hpt(t).lerp(V((3.3, 1.6, 1.0)), 0.15), 26, hold=False)
    orbit(3.1, hpt(3.1), 200, 12, 0.62, 32, hold=False)                       # "every trip out for food": she lands, door slams
    orbit(3.75, hpt(3.75), 215, 38, 0.75, 30, subj=HAMS)                       # "could be her last": a bird's shadow over her
    orbit(5.0, hpt(5.0).lerp(V((3.3, 1.6, 0.6)), 0.25), 196, 22, 1.6, 22)      # "out here": tiny and alone in the big field
    orbit(5.9, hpt(5.9).lerp(GBP, 0.4), -110, 24, 0.5, 34)                     # "no food bowl": her bowl, crossed out
    orbit(7.0, hpt(7.3), hhd(7.3) + 35, 18, 0.55, 28, subj=HAMS)                        # "every seed is out in the open": low, wide, seeds all round
    hp9 = hpt(9.4); ch_ = V(CRP + (0.95,)); dv = (ch_ - hp9); dv.z = 0; dv.normalize(); sd = V((-dv.y, dv.x, 0.0))
    for t, back, el_, side in ((8.92, 1.0, 10, 0.06), (10.45, 0.9, 11, -0.04)):   # checker T03: her at ~0.6 H, crow at the top   # low behind her, looking up at the crow on its branch
        lc = hp9 - dv * back + sd * side + V((0, 0, 0.12)); lc.x = min(lc.x, 3.16)   # v019: the camera sat inside the house wall (x 3.30-3.42) = 1.5 s brown frame
        lookat(t, lc, lc + (dv * math.cos(math.radians(el_)) + V((0, 0, math.sin(math.radians(el_))))), 26)   # checker T03: she sat under the captions; camera higher
    orbit(11.05, hpt(11.05), -90, 6, 0.45, 38)                                 # side view, 15 cm bar
    orbit(13.35, hpt(13.6), hhd(13.6) + 55, 16, 0.5, 34, subj=HAMS)                      # "she doesn't stop to eat": steps and picks
    orbit(15.3, hhead(15.6).lerp(hpt(15.6), 0.75), hhd(15.6) + 25, 12, 0.5, 38, subj=lambda t: hhead(t).lerp(hpt(t), 0.75))        # stuffs the seeds in: her face, cheeks swelling
    orbit(17.5, hhead(17.8).lerp(hpt(17.8), 0.6), hhd(17.8) + 85, 10, 0.38, 42, subj=lambda t: hhead(t).lerp(hpt(t), 0.6))   # side: the bags run back to her shoulders
    orbit(19.7, hpt(20.2), hhd(20.2) + 55, 14, 0.55, 32, subj=HAMS)                      # rushes them home
    orbit(21.25, hhead(21.5), hhd(21.5) + 20, 14, 0.36, 40, subj=lambda t: hhead(t))       # CHEEK POUCH: the full face
    orbit(22.9, hpt(23.4), hhd(23.4) + 70, 8, 0.42, 34, subj=HAMS)                        # on her way home: low side-front, legs stepping
    orbit(24.6, hpt(25.0), hhd(25.0) + 40, 7, 0.42, 36, subj=HAMS)
    # checker (v007): the snake must read as SLIDING OUT OF THE GRASS, big, low; then her with it behind her, above the captions
    sp_ = SA.head(27.25); orbit(26.3, sp_ + V((0, 0, 0.01)), math.degrees(SA.heading(27.25)) + 80, 16, 1.05, 28, hold=False)
    orbit(27.3, SA.head(27.3) + V((0, 0, 0.01)), math.degrees(SA.heading(27.3)) + 70, 16, 1.0, 28, hold=False)   # in FRONT of it: it slides out of the grass at us
    lp_, az_, el_, d_ = best_two([28.3, 29.0, 29.6], lambda t: hhead(t), lambda t: SA.head(t), 28)   # then her, the snake coming behind her
    orbit(28.2, hhead(28.2).lerp(SA.head(28.2), lp_), az_(28.2), el_, d_, 28, subj=lambda t: hhead(t).lerp(SA.head(t), lp_))
    sp_ = SA.head(29.8); hp_ = hpt(29.8)
    orbit(29.8, hp_.lerp(sp_, 0.4), math.degrees(math.atan2(hp_.y - sp_.y, hp_.x - sp_.x)) + 25, 34, 1.25, 28, subj=lambda t: hpt(t).lerp(SA.head(t), 0.4))
    # FIN (carried from ANI: the snake read as a thin squiggle at 0:28): steeper (the 2 m body no longer foreshortened into a
    # squiggle), closer and centred nearer the snake, so its body is big and its head and eye read; she stays in at the bottom
    SB_ = lambda t, x: along(SAJ.route, max(0.0, SAJ.s(t) - x)) + V((0, 0, 0.02))   # body points behind the head (SAJ until the 42.25 s swap)
    T31 = (31.65, 32.2, 32.8); tg31 = hpt(31.6).lerp(SA.head(31.6), 0.5).lerp(SB_(31.6, 0.9), 0.3)
    P31 = [(hpt(t), (0.12, 0.88, 0.2, 0.64)) for t in T31] + [(SA.head(t) + V((0, 0, 0.02)), (0.1, 0.9, 0.08, 0.64)) for t in T31] + \
          [(SB_(t, x), (0.02, 0.98, 0.02, 0.7)) for t in T31 for x in (0.6, 1.2, 1.8)]
    def sc31(loc):
        a, b = proj(loc, tg31, SA.head(32.6), 26), proj(loc, tg31, SB_(32.6, 1.8), 26)
        return math.hypot(a[0] - b[0], (a[1] - b[1]) * 16 / 9)
    f31 = fit_shot(tg31, P31, range(-150, -29, 8), (24, 30, 38, 46, 54, 62, 70), (0.9, 1.05, 1.2, 1.35, 1.5, 1.7, 1.9, 2.2), 26, score=sc31)
    if f31: orbit(31.6, tg31, f31[1], f31[2], f31[3], 26)
    else: orbit(31.6, hpt(31.6).lerp(SA.head(31.6), 0.55), -92, 30, 1.3, 26)
    sp_ = SA.head(33.9); orbit(33.9, sp_, math.degrees(SA.heading(33.9)) + 60, 10, 0.32, 45, subj=lambda t: SA.head(t))   # "hunts by chasing": its face
    orbit(35.4, hpt(35.4), hhd(35.4) + 15, 10, 0.3, 40, hold=False)           # her face: runs
    for t in (36.0, 36.6, 37.2, 37.8):                                       # chase from the front: her face big, the snake behind her
        orbit(t, hpt(t).lerp(SA.head(t), 0.18), hhd(t) + 16, 24, 0.6, 30)
    for t in (38.3, 38.8, 39.25):                                            # low in front as she ducks under the branch
        orbit_clear(t, hpt(t), [(hhd(t) + a_, e_, d_) for e_, d_ in ((5, 0.5), (8, 0.32), (30, 0.4), (45, 0.45)) for a_ in (8, 30, -25, 55)], 30)
    JP_ = [SAJ.head(t_) for t_ in (39.7, 40.2, 40.8, 41.4)] + [V((1.3, 0.63, 0.03))]
    orbit_clear(39.7, V((1.22, 0.55, 0.2)), [(a_, e_, 0.75) for e_ in (78, 86) for a_ in (-56, -100, 124, -20, 170)], 26, pts=JP_, hold=False)   # v5 note 8: it follows her into the zigzag passage (from above)
    orbit_clear(40.75, SAJ.head(40.75), [(math.degrees(SAJ.heading(40.75)) + a_, e_, 0.55) for e_ in (55, 66, 78) for a_ in (60, -60, 100, -100, 180)], 34,
                pts=[SAJ.head(40.75), SAJ.head(40.75, 0.04)], hold=False)   # its head jabs at the dogleg, body jammed behind
    orbit(41.6, V((1.05, 0.47, 0.0)), -70, 62, 1.35, 24)                       # the whole jammed body in the passage, her out the far side
    orbit(42.6, V((0.95, 0.75, 0.0)), -95, 62, 2.1, 22)                        # the long way around (from above)
    orbit(44.8, V((0.9, 0.35, 0.05)), -125, 40, 0.95, 28)                      # ESCAPE ROUTE
    sp_ = SA.head(46.3); hp_ = hpt(46.3)
    orbit(46.3, sp_.lerp(hp_, 0.3), math.degrees(math.atan2(sp_.y - hp_.y, sp_.x - hp_.x)) + 10, 16, 0.5, 34)   # it saw where she went
    sp_ = SA.head(48.0); hp_ = hpt(48.0)
    orbit(48.0, sp_.lerp(hp_, 0.5), math.degrees(math.atan2(sp_.y - hp_.y, sp_.x - hp_.x)) + 25, 26, 0.75, 28)
    orbit(49.0, hpt(49.0), hhd(49.0) - 160, 22, 0.42, 32, hold=False)          # follows her to the door
    orbit(49.7, V((0.03, 0.01, 0.01)), hhd(49.0) - 175, 30, 0.34, 32, hold=False)
    orbit(50.25, V((-0.04, 0.0, -0.03)), 10, 40, 0.16, 32, floor=False, hold=False)    # after her, down the sloping door (dark)
    orbit(50.85, V((-0.08, 0.0, -0.09)), 10, 45, 0.05, 32, floor=False, hold=False)
    # H: hot morning (v3: no sky tilt; the sun burns in the sky behind her, the snake is in view from the start)
    # v4 note 17 ("for one morning after the transition start from showing sun"): open on the hot sun, tilt down to her
    hp_ = hpt(100.9); SUNH = sun3d('sunH', 90 - 220, 22, 1.5, 99.6, 106.5)
    LCs = hp_ + sph(40, 12) * 0.62
    lookat(99.7, LCs + V((0, 0, -0.02)), SUNH, 30, hold=False)
    lookat(100.15, LCs, SUNH, 30, hold=False)
    orbit(100.85, hp_, 40, 12, 0.62, 30, subj=HAMS)                                # ...down to her in the glare
    # v4 notes 7/9 (1:40-2:00 not smooth): v3's two-shot at 101.3 lost both of them (empty field); now auto-framed on both heads
    SIDE = list(range(-65, -24, 10)) + list(range(25, 66, 10))                    # v009: never straight in line (she hid the snake)
    # checker v010: the far snake read as a stick; now the snake itself, side-on, sliding in (her shot came just before)
    SMID = lambda t: along(SH.route, max(0.0, SH.s(t) - 0.25)) + V((0, 0, 0.02))
    orbit_clear(101.35, SMID(101.7), [(math.degrees(SH.heading(101.7)) + a_, e_, 0.75) for e_ in (14, 22) for a_ in (90, -90, 70, -70, 110, -110)], 30,
                pts=[SH.head(101.7), SMID(101.7)], subj=SMID)
    sp_ = SH.head(102.3); orbit_clear(102.3, sp_, [(math.degrees(SH.heading(102.3)) + a_, e_, 0.36) for e_ in (10, 18) for a_ in (40, -40, 60, -60, 25, -25)], 40,
                                       pts=[SH.head(102.3), SH.head(102.9), SH.head(103.3)], subj=lambda t: SH.head(t))   # wide awake: its face (checker: no straws in front)
    CL_ = K[-1][1]; CLEAR_PATHS += [([tuple(CL_), tuple(SH.head(t_))], 0.06) for t_ in (102.3, 102.7, 103.1)]   # checker v010: no stalks between lens and face
    # chase from the front with ONE framing for the whole run (v3 re-picked each key: the snake fell out at the left edge)
    CT = [103.3, 103.75, 104.2, 104.6]
    lpC, azC, elC, dC = best_two(CT, lambda t: hhead(t), lambda t: SH.head(t), 30, dazs=SIDE, sep=0.3)
    for t in CT: orbit(t, hhead(t).lerp(SH.head(t), lpC), azC(t), elC, dC, 30)
    orbit(105.05, hpt(105.05), hhd(105.05) - 100, 55, 0.7, 32, hold=False)      # v010: rises up and away before she reaches the camera
    orbit(105.65, hpt(105.55), hhd(105.55) - 110, 60, 0.6, 32, hold=False)      # rises OVER her (v3 swung through her body at 105.1)
    orbit(106.05, V((-0.04, 0.0, -0.03)), 10, 40, 0.16, 32, floor=False, hold=False)
    orbit(106.35, V((-0.08, 0.0, -0.09)), 10, 45, 0.05, 32, floor=False, hold=False)
    # end
    lookat(115.6, V((3.52, 2.42, 1.22)), hpt(115.6).lerp(V(POUR), 0.45), 30)
    lookat(117.6, V((3.55, 2.36, 1.12)), hpt(117.6).lerp(V(POUR), 0.2), 34)
    # v4 notes 7/9: v3 swung low past the cage corner (119.5-120 s); now one slow, high arc into the opening frame (the loop)
    L1, L2 = V((3.55, 2.33, 1.1)), K[0][1].copy()
    lookat(118.9, L1, hpt(118.9), 34, hold=False)
    lookat(119.75, L1.lerp(L2, 0.5) + V((0, 0, 0.07)), hpt(119.75).lerp(K[0][2], 0.5), 34, hold=False)
    lookat(120.6, L2, K[0][2].copy(), 34, hold=False)
    K.append((DUR, K[0][1].copy(), K[0][2].copy(), K[0][3], K[0][4], False))
    # ------------------------------------------------ labels (post)
    land_puff(LAND, LP)                                                          # checker v011: 3D sand puff, not flat white discs over her
    lab('danger', 3.9, 1.0, lambda t: hhead(t, 0.06))
    lab('cross', 6.1, 0.9, lambda t: GBP + V((0, 0, 0.02)))
    lab('danger', 9.0, 1.4, lambda t: CRH(t) + V((0, 0, 0.055)))
    lab('bar', 11.3, 1.9, lambda t: hhead(t), p2=lambda t: hbone(t, 'tail2'), text='15 cm')
    lab('bar', 18.0, 1.6, lambda t: hbone(t, 'jaw'), p2=lambda t: hbone(t, 'chest', 'head'), text='to shoulders')
    lab('sign', 21.44, 1.4, lambda t: hhead(t, 0.06), text='cheek pouch')
    lab('danger', 27.3, 1.3, lambda t: SA.head(t, 0.05))
    lab('bar', 30.3, 2.9, lambda t: SA.head(t, 0.0), p2=lambda t: SA.tail(t), text='2 m', col='red')
    lab('bar', 31.8, 1.6, lambda t: hhead(t), p2=lambda t: hbone(t, 'tail2'), text='15 cm')
    lab('cross', 40.4, 1.4, lambda t: SA.head(t, 0.05))
    lab('sign', 44.84, 1.4, lambda t: V((0.9, 0.35, 0.16)), text='escape route')
    lab('danger', 46.6, 1.1, lambda t: SA.head(t, 0.05))
    lab('heat', 100.8, 1.2, lambda t: hpt(t, -0.03))
    lab('thermo', 100.95, 1.1, lambda t: hhead(t, 0.07), text='hot', col='red')
    lab('danger', 102.1, 1.1, lambda t: SH.head(t, 0.05))

# ======================================================================================================== DAWN (early shift)
elif PART == 'dawn':
    W = field.build_surface(dawn=True)
    sun.color = (1.0, 0.86, 0.75); sun.energy = 2.6; so.rotation_euler = (math.radians(74), 0, math.radians(-60))
    for m in bpy.data.materials:                     # cold-morning grade on the set (and the cold snake); hamster untinted so she pops
        if m.name.startswith(('zone_hamster', 'hamster', 'ink', 'pouch', 'dustpuff')): continue
        nt = m.node_tree
        if not nt: continue
        em = [n for n in nt.nodes if n.type == 'EMISSION']
        if not em or not em[0].inputs[0].is_linked: continue
        src = em[0].inputs[0].links[0].from_socket; nt.links.remove(em[0].inputs[0].links[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = (0.72, 0.82, 1.0, 1); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], em[0].inputs[0])
    look.speckle(bpy.data.materials['fieldsoil'], scale=260.0, dark=(1.0, 1.0, 1.0), light=(1.4, 1.5, 1.7))
    # v3: the snake lies coiled by her MAIN door (0.5 m off, aadi: "too close to the hole"); she comes up her SECOND door to the
    # west (aadi note 20), so she never has to squeeze past its head; the seeds are north, past the coil
    CC = (0.6, 0.34); CP = coil_path(CC[0], CC[1], outer=math.atan2(-0.34, -0.6))
    cb, cc = cast.snake('snakeD', CP); coil = [cb] + [bpy.data.objects[n] for n in cb['parts']]; ctg = bpy.data.objects['snakeD_tongue']
    ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=1)
    for t in (90.6, 93.3, 94.5, 95.9, 97.1, 98.4):                             # slow, cold tongue flicks (v5: all morning)
        ctg.hide_render = False; ctg.keyframe_insert('hide_render', frame=F(t)); ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=F(t) + 9)
    CH0 = V(CP[0]) + V((0, 0, 0.03))                                           # its head
    HDD = math.atan2(CP[0][1] - CP[1][1], CP[0][0] - CP[1][0])                   # where its head points
    LIFT = [(92.3, 0.0), (93.0, 0.06), (93.9, 0.075), (94.6, 0.065), (95.3, 0.01)]
    pts_ = cc.data.splines[0].points
    def LIFTH(t):
        for (a, ha), (b, hb) in zip(LIFT, LIFT[1:]):
            if a <= t <= b: u = (t - a) / (b - a); return ha + (hb - ha) * u * u * (3 - 2 * u)
        return 0.0
    DSW = V((-math.sin(math.atan2(CP[0][1] - CP[1][1], CP[0][0] - CP[1][0])), math.cos(math.atan2(CP[0][1] - CP[1][1], CP[0][0] - CP[1][0])), 0.0))
    for j_, k_ in ((0, 1.0), (1, 0.75), (2, 0.3), (3, 0.12)):                   # v4 note 16: lifts its head toward the sun, then sags
        x_, y_, z_, w_ = pts_[j_].co                                             # v5 note 3 (aadi: 'the snake is freezing'): it breathes
        t_ = 89.4                                                                # and its head sways slowly the whole morning
        while t_ <= 99.8:
            br = 0.006 * math.sin(2 * math.pi * t_ / 1.9); sw = 0.012 * math.sin(2 * math.pi * t_ / 3.1 + 0.7) * k_
            pts_[j_].co = (x_ + DSW.x * sw, y_ + DSW.y * sw, z_ + (LIFTH(t_) + br) * k_, w_); pts_[j_].keyframe_insert('co', frame=F(t_)); t_ += 0.2
        pts_[j_].co = (x_, y_, z_, w_)
    def CHL(t):
        h = 0.0
        for (a, ha), (b, hb) in zip(LIFT, LIFT[1:]):
            if a <= t <= b: u = (t - a) / (b - a); h = ha + (hb - ha) * u * u * (3 - 2 * u)
        return CH0 + V((0, 0, 0.85 * h))
    CH = CH0
    SS_ = -1; VW = math.degrees(HDD) + SS_ * 75 + 180                            # checker v011: camera 3/4 front-side, sun ahead-up of its face
    SUND = sun3d('sunD', 90 - (VW + SS_ * 9), 9, 1.3, 89.4, 99.8, el0=5.5)   # v5 note 3: rises the whole morning            # low, pale, just over the hills in front of its face
    gm = common.toon('grain3', '#e7c27a'); rnd = random.Random(7)
    SEED = V((0.12, 1.02, 0.0))
    for i in range(60):
        x, y = SEED.x + rnd.uniform(-0.18, 0.18), SEED.y + rnd.uniform(-0.15, 0.15)
        common.prim('uv_sphere', 'grain', (x, y, G(x, y) + 0.002), (0.0035, 0.002, 0.002), gm, rot=(0, 0, rnd.uniform(0, 3)), segments=8, ring_count=5)
    E2 = V(field.EXIT2 + (0.0,))
    pouch(0.0, 89.45); expr('determined', 89.45)
    # up out of the second door (it comes up from the east), body kept on the tunnel axis, then out onto the frost
    for t_, p_, pit_ in ((89.45, (E2.x + 0.07, 0.0, -0.13), -60), (89.7, (E2.x + 0.035, 0.0, -0.07), -58), (89.9, (E2.x + 0.01, 0.0, -0.025), -38),
                         (90.02, (E2.x - 0.02, 0.0, G(E2.x, 0) + 0.0), -12)):
        pose_rigid(ham, F(t_), p_, head=math.pi, pitch=math.radians(pit_), squash=0.92)
    jump_to(ham, (E2.x - 0.03, 0.0, 0.0), math.pi, F(90.08))
    OUTP = [(E2.x - 0.08, 0.035, 0.0), (E2.x - 0.09, 0.11, 0.0), (E2.x - 0.04, 0.19, 0.0), (-0.75, 0.3, 0.0),   # v5 note 6: curves round, no spin
            (-0.45, 0.62, 0.0), (-0.12, 0.88, 0.0), (SEED.x - 0.05, SEED.y - 0.04, 0.0)]
    A(ham, 'trot', 90.08, 92.4, path=OUTP)
    A(ham, 'bite_grass', 92.4, 96.3, head=0.3); pouch(0.0, 92.8); pouch(1.0, 96.0)
    BACK = [(-0.12, 0.86, 0.0), (-0.45, 0.6, 0.0), (-0.75, 0.28, 0.0), (E2.x + 0.04, 0.02, 0.0)]
    A(ham, 'gallop', 96.3, 98.5, path=BACK, flow=True); expr('happy', 98.6)      # v4 (aadi: 'running is like sliding'): a real bounding run
    A(ham, 'idle_breathe', 98.5, 99.1)
    sc.frame_set(F(99.1)); hd = ham.matrix_world.to_euler().z
    for t_, p_, pit_, sq_ in ((99.18, (E2.x + 0.02, 0.0, G(E2.x, 0) + 0.004), 20, 1.0), (99.34, (E2.x + 0.0, 0.0, -0.03), 45, 0.93),
                              (99.5, (E2.x + 0.03, 0.0, -0.08), 60, 0.9), (99.62, (E2.x + 0.06, 0.0, -0.12), 62, 0.9)):
        pose_rigid(ham, F(t_), p_, head=hd, pitch=math.radians(pit_), squash=sq_)
    vis(HKIDS, [(89.4, 99.64)])
    CLEAR_PATHS += [(CP, 0.06), (OUTP, 0.07), (BACK, 0.07), ([(E2.x, 0, 0), (E2.x - 0.1, 0.0, 0)], 0.08)]
    CHF = lambda t: CH
    orbit(89.45, E2 + V((0.0, 0.0, 0.02)), -110, 30, 0.34, 34, hold=False)
    # FIN (carried from ANI: her face at the left edge at 1:21): a held view searched so her head and body stay inside the frame
    # (above the captions) for the whole trot 90.2-91.15 s, from her front-side so her face reads; biggest view that fits
    # (the hold lasts to ~90.6 s, then a 0.6 s glide to the 91.2 wide: so the view sits on the wide's side (az ~ -95) and the glide
    # is mostly a pull-back that keeps her in)
    T90 = [90.2 + 0.08 * k for k in range(9)]; dv_ = hpt(90.85) - hpt(90.2); h90 = math.degrees(math.atan2(dv_.y, dv_.x))
    tg90 = sum((hpt(t) for t in T90), V((0, 0, 0))) / len(T90)
    f90 = fit_shot(tg90, [(hhead(t), (0.16, 0.84, 0.22, 0.6)) for t in T90] + [(hpt(t), (0.12, 0.88, 0.2, 0.62)) for t in T90] + [(hbone(t, 'hips', 'head'), (0.08, 0.92, 0.15, 0.64)) for t in T90],
                   range(-145, -44, 10), (10, 16, 22, 28), (0.55, 0.65, 0.75, 0.85, 0.95, 1.1, 1.3), 30,
                   score=lambda loc: -(loc - tg90).length - 0.004 * abs(math.degrees(math.atan2(loc.y - tg90.y, loc.x - tg90.x)) + 95)
                         - (0.0 if math.cos(math.atan2(loc.y - tg90.y, loc.x - tg90.x) - math.radians(h90)) > 0.2 else 0.5))   # her face toward us
    if f90: orbit(90.2, tg90, f90[1], f90[2], f90[3], 30)
    else: orbit(90.2, hpt(90.2).lerp(hhead(90.2), 0.4), hhd(90.2) + 70, 16, 0.65, 30, subj=HAMS)
    orbit(91.2, hpt(91.4).lerp(CH, 0.35), -95, 30, 1.7, 24, subj=lambda t: hpt(t).lerp(CH, 0.35))   # still cold: frost, her, the coil by the main door
    # v4 note 16: behind its head, the low sun ahead of it; it lifts its head toward the warmth... then sags back, too cold
    DH = V((math.cos(HDD), math.sin(HDD), 0.0))
    # checker v010: the head sat under the captions; now its head at ~0.5 H with the low sun above it
    orbit(91.95, CH0 - DH * 0.03 + V((0, 0, 0.075)), math.degrees(HDD) + SS_ * 75, 6, 0.46, 30, hold=False)
    orbit(93.75, CH0 - DH * 0.03 + V((0, 0, 0.085)), math.degrees(HDD) + SS_ * 75, 6, 0.42, 30, hold=False)
    orbit_clear(94.15, CH0 - DH * 0.05 + V((0, 0, 0.055)), [(math.degrees(HDD) + a_, e_, 0.34) for e_ in (10, 18) for a_ in (-85, -100, -70, 95, 70)], 36, pts=[CHL(94.4), CH0 + V((0, 0, 0.03))], subj=CHL)                # "it can barely move": its face from the side (zzz)
    # v5 note 3 (aadi: 'camera too fast') + checker v014: two calm held shots. 1) "she slips past it": the WHOLE coil, head
    # included, on the right, her running past on the left; 2) "and back home": her door, she runs into it
    RP_ = [hpt(t_) for t_ in (96.4, 96.8, 97.2)]
    MID_ = V((CC[0], CC[1], 0.03)).lerp(RP_[1], 0.5)
    for o_ in [o for o in bpy.data.objects if o.name.startswith(('deadbranch', 'deadtwig'))]:     # checker v014: the fallen branch lay across the coil
        if o_.type == 'MESH' and (V(o_.matrix_world @ (sum((v.co for v in o_.data.vertices), V()) / max(1, len(o_.data.vertices)))) - V((CC[0], CC[1], 0.05))).length < 1.3: o_.hide_render = True; o_.hide_viewport = True
    dv_ = V((CC[0], CC[1], 0.0)) - RP_[1]; dv_.z = 0; dv_.normalize()
    sd_ = V((dv_.y, -dv_.x, 0.0))                                               # sideways: the rock pile drops out on the right
    LC_ = V((CC[0] - 0.05, CC[1] - 0.8, 0.0)); LC_.z = G(LC_.x, LC_.y) + 0.55          # from the south: the rock pile stays out of the lens line
    lookat(96.4, LC_, V((CC[0], CC[1], 0.0)).lerp(RP_[1], 0.45), 24, hold=False)   # continuous: glides on to her door          # behind the coil: its whole body + head low, her running past beyond it
    orbit_clear(97.45, E2.lerp(hpt(97.9), 0.5) + V((0, 0, 0.03)), [(hhd(97.9) + a_, e_, 0.75) for e_ in (20, 30) for a_ in (80, -80, 110, -110)], 28,
                pts=[hpt(97.6), hpt(98.2), E2 + V((0, 0, 0.02))], hold=False)   # checker v010: tracks her run (was half out of frame)   # side-on so her legs read as she runs   # checker C03: she fills a third of the frame   # she slips past it, coil in the foreground
    orbit(98.3, hpt(98.3), 20, 14, 0.42, 36, subj=HAMS)                        # EARLY SHIFT
    orbit(99.15, E2 + V((0.0, 0.0, 0.01)), -40, 40, 0.45, 32, hold=False)
    orbit(99.7, E2 + V((0.04, 0.0, -0.06)), -40, 60, 0.05, 32, floor=False, hold=False)
    lab('thermo', 92.15, 1.8, lambda t: CHL(t) + V((0, 0, 0.05)), text='cold', col='blue')   # checker: ON its head, not by the sun
    lab('slow', 94.4, 1.5, lambda t: CHL(t) + V((0, 0, 0.05)))
    lab('sign', 98.54, 1.0, lambda t: hhead(t, 0.06), text='early shift')

# ======================================================================================================== CUTAWAY (burrow)
else:
    C = field.build_cutaway(); FY = C['face_y']; YT = C['yc']; FLZ = C['floor_z']
    for o in bpy.data.objects:
        if o.name.startswith('stubble') and o.type == 'MESH': o['_lid'] = True
    tg = lambda x, y: (FLZ(x, YT, -0.36) or -0.41)
    CZ = (0.15 + cast.DZ) * 0.25                                            # her body centre height above her feet (level)
    def axis_pose(t, c, pitch_deg, hd, sq=0.92, feet=None):
        """key her so her BODY CENTRE is on a tunnel axis point c (v2 note 7: never half inside the wall)"""
        R = Euler((0, math.radians(pitch_deg), hd)).to_matrix(); root = V(c) - R @ V((0, 0, CZ * sq))
        pose_rigid(ham, F(t), tuple(root), head=hd, pitch=math.radians(pitch_deg), squash=sq, feet_off=feet)
    def sitw(t, x, pitch_deg, hd, paws_w=None, head_deg=0.0):
        """sitpose with front paws at WORLD points (converted to rig rest space)"""
        fz = tg(x, YT); front = None
        if paws_w:
            th = math.radians(pitch_deg); R = Euler((0, th, hd)).to_matrix(); Mi = R.inverted()
            lift = fz - (R @ (V((-0.13, 0.11, 0.015)) * 0.25)).z; root = V((x, YT, lift))
            front = {k: tuple(Mi @ (V(w) - root) / 0.25) for k, w in paws_w.items()}
        sitpose(F(t), x, YT, fz, pitch_deg, hd, front=front, head_deg=head_deg)
    plug = [o for o in bpy.data.objects if o.get('kind') == 'plug']; pl = [o for o in plug if o.name == 'plug'][0]; crumbs = [o for o in plug if o is not pl]
    PL_TOP, PL_H = -0.258, 0.07;   # v4: the wad sits at the very bottom of the shaft where her paws reach it
    PL_B = PL_TOP - PL_H; PL_S = pl.scale.z if pl.scale.z else 1.0
    def plug_h(t, h):
        hh = max(h, 0.001); pl.scale.z = hh / PL_H; pl.location.z = PL_B + hh / 2
        pl.keyframe_insert('scale', frame=F(t)); pl.keyframe_insert('location', frame=F(t))
    plug_h(51.0, 0.0); plug_h(58.3, 0.0)
    for t, h in ((58.35, 0.006), (59.1, 0.026), (59.9, 0.048), (60.75, 0.07), (87.0, 0.07), (106.3, 0.07), (106.32, 0.0),
                 (106.95, 0.006), (107.3, 0.03), (107.65, 0.055), (107.95, 0.07)):
        plug_h(t, h)
    vis([pl], [(58.32, 116)]); vis(crumbs, [(60.75, 116)])
    # pantry pile: top seeds go first, day by day (v2 note 6), in three clear steps
    seeds = [o for o in bpy.data.objects if o.name.startswith('seed') and o.type == 'MESH' and not o.name.startswith('seedfall')]
    seeds.sort(key=lambda o: -o.get('hz', 0.0))
    STEPS = [(83.05, 0.0, 0.32), (83.95, 0.32, 0.58), (84.8, 0.58, 0.8)]
    for i, o in enumerate(seeds):
        u = i / len(seeds); tt = None
        for t_, a_, b_ in STEPS:
            if a_ <= u < b_: tt = t_
        vis([o], [(0.0, tt), (106.3, 116)] if tt else [(0.0, 116)])
    # ------------------------------------------------ her: down the sloping entry, straight down the shaft, lands on her feet
    def drop(t0, settle=True):
        for dt, c, pit, sq in ((0.0, (0.035, YT, 0.005), 45, 0.9), (0.14, (0.0, YT, -0.04), 58, 0.9), (0.28, (-0.035, YT, -0.1), 86, 0.9),
                               (0.46, (-0.035, YT, -0.28), 88, 0.9)):
            axis_pose(t0 + dt, c, pit, math.pi, sq)
        fz = tg(-0.03, YT)
        pose_rigid(ham, F(t0 + 0.58), (-0.02, YT, fz), head=0.0, pitch=0.0, squash=0.84)     # lands, squashes, turns to face the door
        if not settle: return                                              # v004: the C_B shove keys fought these (1-frame snap at 107.13 s)
        pose_rigid(ham, F(t0 + 0.72), (-0.02, YT, fz), head=0.0, pitch=0.0, squash=1.0)
        jump_to(ham, (-0.02, YT, fz), 0.0, F(t0 + 0.75), ground=tg)
    pouch(1.0, 51.0); expr('determined', 51.0); drop(51.0)
    A(ham, 'idle_breathe', 51.8, 57.6, ground=tg, pitch_add={'head': -30}); expr('scared', 55.7)
    # the plug (v2: "standing vertically... levitating"): she REARS UP with both hind feet on the floor of the landing and shoves
    # earth up into the shaft with her front paws, stroke after stroke; the earth wad grows above her paws
    expr('determined', 57.8)
    def shove(t, up):
        # v4 (aadi: "While pushing dirt the animation of the hamster hand is not properly animated"): BOTH front paws reach up
        # beside her face to the underside of the earth wad and push it up, one stroke after the other (world targets)
        pd = -55 if up else -48                                             # v4: each stroke she heaves up into the wad (head + paws) and drops back
        fz = tg(-0.05, YT); th = math.radians(pd); R = Euler((0, th, 0.0)).to_matrix(); Mi = R.inverted()
        lift = fz - (R @ (V((-0.13, 0.11, 0.015)) * 0.25)).z; root = V((-0.062, YT, lift))
        hi, lo = PL_B - 0.001, PL_B - 0.02
        W = {'FL': V((-0.03, YT + 0.024, hi if up else lo)), 'FR': V((-0.03, YT - 0.024, hi if up else lo))}   # both paws push together
        front = {k: tuple(Mi @ (w - root) / 0.25) for k, w in W.items()}
        sitpose(F(t), -0.062, YT, fz, pd, 0.0, front=front, head_deg=30 if up else 8)
    for i, t in enumerate([57.75] + [58.4 + 0.3 * k for k in range(9)]): shove(t, i % 2 == 1)
    shove(61.4, True)
    expr('happy', 62.0)
    jump_to(ham, (-0.06, YT, tg(-0.06, YT)), math.pi, F(62.6), ground=tg)
    A(ham, 'walk', 62.65, 63.85, path=[(-0.2, YT, 0.0), (-0.36, YT, 0.0)], ground=tg)
    # "safe inside, she presses her cheeks with her paws": sits up a little (not bolt upright), big full cheeks, paws stroking
    # them from the back toward her mouth; the seeds spill from her mouth straight down onto the front of the pile
    PX = -0.37
    def press(t, k):
        # paws on the outside of the full cheeks (rig rest space), back (k=0) -> front (k=1)
        fx = 0.15 + 0.08 * k
        fz = tg(PX, YT)
        sitpose(F(t), PX, YT, fz, -28, math.pi, front={'FL': (fx, 0.155, 0.16), 'FR': (fx, -0.155, 0.16)}, head_deg=-6)
    press(63.95, 0.0)
    for i, t in enumerate([64.3 + 0.32 * k for k in range(13)]): press(t, 1.0 if i % 2 == 0 else 0.0)
    press(68.6, 0.0)
    jump_to(ham, (PX, YT, tg(PX, YT)), math.pi, F(69.0), ground=tg)
    pouch(1.0, 64.3); pouch(0.0, 68.2)
    A(ham, 'idle_breathe', 69.0, 74.5, ground=tg)
    expr('happy', 70.5); expr('calm', 72.3)
    smf = [common.toon('seedfall' + c, c) for c in ('#e7c27a', '#d8a85a', '#efd9a0')]
    rf = random.Random(4)
    for i in range(34):
        t0 = 64.4 + i * 0.11
        sc.frame_set(F(t0)); pbh = ham.pose.bones['head']; mouth = ham.matrix_world @ pbh.tail + V((0, 0, -0.012))
        ex = -0.44 - rf.uniform(0, 0.05); ey = YT + rf.uniform(-0.03, 0.035); f0 = FLZ(ex, ey) or -0.42
        ez = f0 + 0.0028 + 0.06 * max(0.0, 1 - ((ex + 0.56) / 0.13) ** 2 - ((ey - YT - 0.01) / 0.08) ** 2) * 0.9
        o = common.prim('uv_sphere', 'seedfall', tuple(mouth), (0.0045, 0.0028, 0.0028), smf[i % 3], rot=(i, i * 0.7, i * 1.3), segments=8, ring_count=5)
        fall = math.sqrt(max(0.004, 2 * max(0.0, mouth.z - ez) / 9.8)) * 1.4
        for k in range(6):
            u = k / 5; p = mouth.lerp(V((ex, ey, ez)), u); p.z = mouth.z + (ez - mouth.z) * u * u; o.location = p
            o.keyframe_insert('location', frame=F(t0 + fall * u))
        vis([o], [(t0, 83.05), (106.3, 116)])
    # next morning: eating at the pile, the pile shrinks, then out through her SECOND door (v3 note 20)
    jump_to(ham, (-0.4, YT, tg(-0.4, YT)), math.pi, F(74.55), ground=tg); pouch(0.0, 74.55); expr('happy', 74.6)
    A(ham, 'bite_grass', 74.55, 82.6, ground=tg, head=math.pi)
    expr('calm', 82.8); A(ham, 'idle_breathe', 82.6, 85.6, ground=tg)
    expr('determined', 85.8)
    A(ham, 'walk', 85.6, 86.7, path=[(-0.5, YT + 0.04, 0.0), (-0.64, YT, 0.0)], ground=tg)
    EX = [V((-0.66, YT, -0.38)), V((-0.8, YT, -0.3)), V((-0.9, YT, -0.18)), V((-0.96, YT, -0.07)), V((-0.98, YT, 0.03))]
    L_ = plen(EX); n_ = 16
    for k in range(n_ + 1):
        u = k / n_; t = 86.75 + (89.4 - 86.75) * u; c = along(EX, L_ * u); a_ = along(EX, max(0, L_ * u - 0.03)); b_ = along(EX, min(L_, L_ * u + 0.03))
        pit = -math.degrees(math.atan2(b_.z - a_.z, abs(b_.x - a_.x) + 1e-6))
        st = 0.03 if k % 2 else -0.01
        axis_pose(t, c + V((0, 0, -0.008)), pit, math.pi, 0.94, feet={'FL': (st, 0, 0), 'FR': (-st, 0, 0), 'HL': (-st, 0, 0), 'HR': (st, 0, 0)})
    # C_B: she drops in just in time, plugs the door fast; the snake's head hits the earth
    pouch(1.0, 106.3); expr('determined', 106.3); drop(106.3, settle=False)
    for i, t in enumerate([107.02 + 0.17 * k for k in range(7)]): shove(t, i % 2 == 1)
    jump_to(ham, (-0.06, YT, tg(-0.06, YT)), 0.0, F(108.35), ground=tg)
    A(ham, 'idle_breathe', 108.4, 116.0, ground=tg, pitch_add={'head': -24})
    expr('scared', 109.3); expr('happy', 111.8)
    vis(HKIDS, [(51.0, 89.45), (106.3, 116)])
    # ------------------------------------------------ the snake on the lid: to her door, head down the sloping entry
    RC = [(0.5, 1.7, 0.0), (0.45, 1.3, 0.0), (0.5, 0.9, 0.0), (0.38, 0.55, 0.0), (0.25, 0.25, 0.0), (0.15, YT + 0.06, 0.004), (0.085, YT, 0.002),
          (0.045, YT, -0.018), (0.008, YT, -0.048), (-0.022, YT, -0.088), (-0.033, YT, -0.15), (-0.035, YT, -0.246)]
    SC = Snake('snakeC', RC); SNAKES.append(SC)
    dI = lambda i: SC.d_i(i)
    for t, d_ in ((51.0, dI(3) + 0.05), (52.9, dI(5)), (54.1, dI(6)), (55.8, dI(6)), (56.7, dI(8)), (57.5, dI(8) + 0.005), (58.4, dI(6) + 0.01),
                  (72.0, dI(6)), (75.0, dI(6)),
                  (106.3, dI(5)), (108.3, dI(5)), (109.2, dI(8)), (110.25, 0.008), (110.34, 0.0), (110.5, 0.02), (110.7, 0.004), (111.6, dI(8)), (112.6, dI(5) - 0.02)):
        SC.key_d(t, d_)
    SC.linear(); snake_vis(SC, [(51.0, 74.95), (106.3, 112.95)])
    for t in (53.3, 56.0, 72.45, 73.05, 73.5, 107.6, 111.0): flick(SC, t)
    SC.rear(6, [(71.9, 0.0), (72.35, 0.045), (72.9, 0.05), (73.55, 0.045), (74.0, 0.0)])     # v4 note 15: head up, tasting the air
    R3 = RC[:6] + [(0.1, YT + 0.28, 0.0), (0.0, 0.45, 0.0), (-0.15, 0.8, 0.0), (-0.2, 1.2, 0.0), (-0.3, 1.7, 0.0), (-0.35, 2.3, 0.0)]
    S3 = Snake('snakeC3', R3); SNAKES.append(S3)
    S3.key(112.95, S3.at_i(5) + 0.02); S3.key(114.6, S3.at_i(9)); S3.key(116.0, S3.at_i(10) + 0.2); S3.linear(); snake_vis(S3, [(112.95, 116)])
    flick(S3, 114.9, n=1)
    # next morning: coiled on the lid half a metre from her door
    CC2 = V((0.48, YT + 0.3, 0.0)); CP = coil_path(CC2.x, CC2.y, outer=math.atan2(YT - CC2.y, 0.05 - CC2.x)); cb, cc = cast.snake('snakeK10', CP)
    coil = [cb] + [bpy.data.objects[n] for n in cb['parts']]
    vis(coil, [(75.0, 89.45)]); ctg = bpy.data.objects['snakeK10_tongue']; ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=1)
    for t in (77.3, 81.9, 88.4): ctg.hide_render = False; ctg.keyframe_insert('hide_render', frame=F(t)); ctg.hide_render = True; ctg.keyframe_insert('hide_render', frame=F(t) + 5)
    CH = V(CP[0]) + V((0, 0, 0.02))
    CLEAR_PATHS += [(SC.route[:SC.imap[6] + 1], 0.05), (S3.route, 0.05), (CP, 0.06)]
    # v3 (aadi: "sun up and down, moon up and down, another sun... it's like 3 days passing"): ONE night. It gets dark while she
    # is safe inside (dusk 70 s, night by 72 s, stars and the moon over the field); on "the next morning" the camera tilts up,
    # the moon sets and the sun comes up once, and the camera comes back down on the coiled snake
    sky.STATES['night'] = ('#2c4272', '#18244a', -1.6)
    for t_, st, to, k_ in ((69.9, 'field', None, None), (71.0, 'field', 'dusk', 1.0), (72.0, 'night', None, None), (74.85, 'night', None, None),
                           (75.3, 'night', 'dawn', 0.7), (75.65, 'night', 'dawn', 1.0), (76.1, 'field', None, None)):
        if to: sky.set_state(st, frame=F(t_), to=to, k=k_)
        else: sky.set_state(st, frame=F(t_))
    sky.set_state('field', frame=1)
    # v005: the toon soil flipped to its shadow band in one frame (70.6 s) as the world light dimmed: the world now LIGHTS the set
    # with the fixed day colour and only the visible background changes (camera rays); night = exposure + sky colour
    wnt = sc.world.node_tree; WN = wnt.nodes; bg0 = WN['Background']; wout = WN['World Output']
    lp = WN.new('ShaderNodeLightPath'); bgL = WN.new('ShaderNodeBackground'); ms = WN.new('ShaderNodeMixShader')
    hc, zc, _ = sky.mix_states('field', 'field', 0.0); bgL.inputs[0].default_value = (*[(a + b) / 2 for a, b in zip(hc, zc)], 1); bgL.inputs[1].default_value = 1.0
    wnt.links.new(lp.outputs['Is Camera Ray'], ms.inputs[0]); wnt.links.new(bgL.outputs[0], ms.inputs[1]); wnt.links.new(bg0.outputs[0], ms.inputs[2])
    wnt.links.new(ms.outputs[0], wout.inputs[0])
    # v005: dimming the sun lamp pushed the cel-shaded soil across its toon threshold in ONE frame (70.6 s); the lamp now keeps its
    # strength and the night comes from the exposure + sky colour only
    for t_, en, col_ in ((1.0, 3.6, (1, 1, 1)), (69.9, 3.6, (1, 1, 1)), (72.0, 3.6, (0.86, 0.9, 1.0)), (74.85, 3.6, (0.86, 0.9, 1.0)), (76.1, 3.6, (1, 1, 1))):
        sun.energy = en; sun.color = col_; sun.keyframe_insert('energy', frame=F(t_)); sun.keyframe_insert('color', frame=F(t_))
    sunG = sky.build('sun', loc=sky.skypos(-16, -10, base=(0, 0, 0)), size=1.2); moonG = sky.build('moon', loc=sky.skypos(14, 28, base=(0, 0, 0)), size=1.0)
    starG = sky.build('stars', loc=(0, 52, 26), size=1.0, n=70)
    def sky_key(o, t_, az, el): o.location = sky.skypos(az, el, base=(0, 0, 0)); o.keyframe_insert('location', frame=F(t_))
    for t_, el in ((70.0, -10), (74.85, -10), (75.85, 24)): sky_key(sunG, t_, -16, el)
    for t_, el in ((70.0, 28), (74.7, 26), (75.4, -8)): sky_key(moonG, t_, 14, el)
    for t_, k_ in ((70.0, 0.001), (71.6, 0.001), (72.2, 1.0), (74.85, 1.0), (75.35, 0.001)):
        starG.scale = (k_,) * 3; starG.keyframe_insert('scale', frame=F(t_))
    for g_ in (sunG, moonG, starG):                                        # v005: the 2 m moon disc shadowed the whole set from the sun lamp
        for o_ in [g_] + list(g_.children_recursive):                    # (one-frame darkening at 70.6 s once its shadow map updated)
            if hasattr(o_, 'visible_shadow'): o_.visible_shadow = False
    for g_ in (moonG, starG): vis([g_] + list(g_.children_recursive), [(70.5, 75.5)])
    vis([sunG] + list(sunG.children_recursive), [(74.3, 76.4)])
    # ------------------------------------------------ camera (in front of the cut face)
    def oc(t, tgt, az, el, d, lens=32, **kw): orbit(t, tgt, az, el, d, lens, **kw)
    DOOR = V((0.06, YT + 0.01, 0.015))
    # aadi FIN v024: in the night surface shots (snake stuck at her plugged door, 72-75 s) the cut face read as a bare wall:
    # a field apron (same soil + stubble) in front of the face, shown only while the camera is up on the surface
    _apr = field._ground(sc.collection, x0=-6, x1=6, y0=FY - 4.0, y1=FY + 0.001)
    _aps = field._stubble(sc.collection, -2.5, 2.5, FY - 2.5, FY - 0.02, seed=41, clear=[(0.05, FY - 0.1, 0.1), (0.02, FY - 0.42, 0.15)])
    _aps.name = 'apronstubble'
    vis([_apr, _aps], [(71.8, 75.0)])                                  # cross-faded with the plain cut in post (71.82-72.08, 74.82-75.0)
    oc(51.0, (0.0, YT, -0.08), -90, 6, 0.45, 32, hold=False)
    oc(51.6, (-0.03, YT, -0.3), -90, 4, 0.5, 32, hold=False)
    oc(52.2, (-0.03, YT, -0.2), -92, 6, 0.85, 28)                               # "which goes straight down": the whole shaft
    oc(54.25, (-0.03, YT, -0.2), -90, 4, 0.72, 30)                              # DROP SHAFT
    oc(55.6, (0.0, YT, -0.08), -100, 12, 0.6, 30)                              # the snake at the top, she at the bottom
    oc(57.7, (-0.045, YT, -0.32), -95, 10, 0.4, 32)                               # she shoves earth up into the shaft
    oc(60.2, (-0.045, YT, -0.31), -100, 12, 0.38, 34)
    oc(61.5, (-0.035, YT, -0.27), -90, 5, 0.45, 36)                             # PLUG
    oc(62.7, (-0.2, YT, -0.37), -95, 6, 0.6, 30, subj=HAMS)
    sc.frame_set(F(64.5)); hh_ = hhead(64.5)
    oc(63.95, hh_ + V((0.02, 0, -0.01)), -140, 8, 0.3, 42)                     # from the front: paws on her big cheeks
    oc(66.2, hh_.lerp(V((-0.47, YT, -0.4)), 0.35), -118, 14, 0.46, 34)            # ...the seeds spill out onto the pile
    oc(68.7, (-0.5, YT, -0.38), -95, 10, 0.6, 30)                              # PANTRY
    oc(70.4, (-0.2, YT, -0.2), -90, 8, 1.25, 24)                               # "now she has everything": the whole home, dusk falls
    oc(72.1, SC.head(72.6) + V((0.06, 0, 0.07)), -98, 6, 0.42, 32)              # v4 note 15: close on the snake 'thinking' (bubble above it)
    oc(74.0, DOOR, -96, 16, 0.42, 34, hold=False)
    L0 = DOOR + sph(-96, 16) * 0.42                                            # aadi after v5: continuous camera again (v4 tilt restored)
    # checker v017: a 0.6 s tilt up to the night sky (moon sets), then a 0.6 s glide down onto the coil before "the snake" (75.42)
    K.append((74.62, L0 + V((0, -0.04, 0.03)), L0 + V((0.0, 1.0, 0.62)), 26, -0.13, False))
    K.append((74.82, L0 + V((0, -0.045, 0.035)), L0 + V((0.0, 1.0, 0.63)), 26, -0.13, False))
    CM = DOOR.lerp(CC2, 0.5)
    oc(75.38, CM, -98, 18, 1.15, 28)                                           # morning: the snake coiled beside her door
    oc(78.1, CM.lerp(CH, 0.4), -94, 16, 0.8, 32)
    oc(79.0, (-0.42, YT, -0.38), -85, 6, 0.42, 36, subj=HAMS)                  # she stays below, eating
    oc(81.3, (0.0, YT, -0.12), -90, 10, 2.0, 22)                               # her below, the snake above, same frame
    oc(82.9, (-0.5, YT, -0.38), -95, 12, 0.5, 34)                            # the pile, close: smaller every day
    oc(85.3, (-0.5, YT, -0.38), -92, 10, 0.48, 34, hold=False)
    oc(85.9, (-0.62, YT, -0.32), -95, 10, 0.9, 28, subj=HAMS)                  # out the back way, the second door
    oc(87.4, (-0.86, YT, -0.22), -80, 8, 0.62, 30, subj=HAMS)
    oc(88.6, (-0.95, YT, -0.06), -85, 12, 0.42, 34, hold=False)
    oc(89.25, (-0.975, YT, 0.03), -90, 30, 0.2, 34, hold=False)
    oc(106.35, (0.0, YT, -0.08), -90, 6, 0.45, 32, hold=False)
    oc(106.9, (-0.03, YT, -0.3), -90, 4, 0.5, 32, hold=False)
    oc(107.5, (-0.045, YT, -0.32), -95, 10, 0.42, 32)
    oc(108.4, (-0.03, YT, -0.24), -95, 8, 0.8, 32)                              # the snake shoves its head in...
    oc(110.0, (-0.035, YT, -0.27), -90, 4, 0.55, 34)                            # ...BONK on the wall of earth, her safe below (whole, not cropped)
    oc(111.6, (-0.035, YT, -0.3), -92, 5, 0.5, 34)
    oc(112.4, (-0.05, YT, -0.36), -85, 6, 0.42, 36)                            # she's safe below
    oc(114.0, (-0.05, 0.45, 0.0), -95, 22, 1.35, 26)                           # it slides away, still hungry
    oc(115.0, (-0.15, 0.85, 0.05), -95, 20, 1.45, 26, hold=False)
    oc(115.6, (-0.2, 1.0, 0.05), -95, 22, 1.4, 26, hold=False)
    lab('arrowdown', 54.3, 1.6, lambda t: V((-0.035, FY, -0.2)), text='drop shaft')
    lab('danger', 55.9, 1.5, lambda t: SC.head(t, 0.05))
    lab('sign', 61.6, 1.2, lambda t: V((-0.035, FY, -0.265)), text='plug')
    lab('sign', 69.14, 1.3, lambda t: V((-0.56, FY, -0.36)), text='pantry')
    lab('tick', 70.9, 1.1, lambda t: hhead(t, 0.05))
    lab('think', 72.2, 1.3, lambda t: SC.head(t, 0.02))                         # v4 note 15: a thought bubble, her + '?'
    lab('pin', 73.5, 1.0, lambda t: V((0.05, YT, 0.07)), text='home')
    fixed('tag', 75.6, 1.6, (70, 150), text='next morning')
    fixed('tag', 83.05, 0.9, (70, 150), text='day 2'); fixed('tag', 83.95, 0.85, (70, 150), text='day 3'); fixed('tag', 84.8, 0.9, (70, 150), text='day 4')
    lab('bubble', 110.34, 0.7, lambda t: V((-0.035, FY, -0.2)), text='BONK!')
    lab('cross', 110.6, 1.0, lambda t: SC.head(t, 0.04))
    lab('growl', 114.84, 0.8, lambda t: S3.head(t, 0.03))

print('STAGED %s %.0f s' % (PART, time.time() - T0), flush=True)
# ======================================================================================================== camera rig
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.004; cd.clip_end = 300; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
# v3 camera grammar from the approved beaver / wombat / prairie dog cameras (film_anim.py cpose/GLIDES): each key is a SHOT that
# arrives on time and then HOLDS on its subject with a slow ~8 % push-in (following the subject if it moves), and the move to
# the next shot is a short eased glide (0.35-0.8 s) instead of the camera drifting the whole time between keys (aadi on v2:
# "the camera is still thinking even before the complete line arrives"). Keys < 0.9 s apart (chase tracking) are left as they are.
KS = sorted(K, key=lambda k: k[0]); K2 = []
for i, (t, loc, tgt, lens, shift, subj) in enumerate(KS):
    K2.append((t, loc, tgt, lens, shift, subj is False))   # flag: a no-hold key glides/tracks on purpose (no cut after it)
    if i + 1 < len(KS) and subj is not False:
        t2 = KS[i + 1][0]; gap = t2 - t
        if gap < 0.9: continue
        g = min(1.2, max(0.6, 0.45 * gap)); th = t2 - g     # aadi after v5 (continuous like beaver): slower glides, no whips
        if not any(a_ <= th < b_ for a_, b_ in WIN) or not any(a_ <= t < b_ for a_, b_ in WIN): continue
        sm = (lambda x: (subj(x - 0.25) + subj(x) + subj(x + 0.25)) / 3) if subj else None     # smoothed: no bob from her steps
        s0 = sm(t) if subj else None
        n_ = max(1, int((th - t) / 0.7))                                  # v3: the hold keeps her in frame while she walks (16.0 s crop)
        for k in range(1, n_ + 1):
            tk = t + (th - t) * k / n_; sh = (sm(tk) - s0) if subj else V((0, 0, 0))
            K2.append((tk, loc + (tgt - loc) * 0.08 * k / n_ + sh, tgt + sh, lens, shift, False))
prev_e = None
for t, loc, tgt, lens, shift, _ in sorted(K2, key=lambda k: k[0]):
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
        t = TF(kp.co[0])
        if any(a <= t <= b for a, b in RUNS): kp.interpolation = 'LINEAR'
# dips into the door: the camera jumps between windows only inside a black dip (keys at window edges are CONSTANT across the gap)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    pts = fc.keyframe_points
    for a, b in zip(list(pts)[:-1], list(pts)[1:]):
        ta, tb = TF(a.co[0]), TF(b.co[0])
        if not any(x <= ta + 0.05 and tb - 0.05 <= y for x, y in WIN) and tb - ta > 0.3: a.interpolation = 'CONSTANT'
# v5 Lockopia (RULEBOOK 2026-12-08: hard cuts every ~1.5-2 s replace glides): a big camera change between two keys less than
# 0.9 s apart is a HARD CUT (the earlier key holds, CONSTANT), never a fast whip-glide (factory_check flagged those as snaps)
CUTS = []; CAM_CUTS = False   # aadi 2026-12-08 after v5: camera back to CONTINUOUS (no hard cuts), like beaver / prairie dog
KK = sorted(K2, key=lambda k: k[0]) if CAM_CUTS else []
for (t, loc, tgt, lens, sh, glide), (t2, loc2, tgt2, lens2, sh2, _) in zip(KK, KK[1:]):
    if glide or t2 - t > 0.9 or not any(a_ <= t < b_ for a_, b_ in WIN) or any(abs(t2 - c) < 0.35 for c, h in DIPS): continue
    d1, d2 = (tgt - loc), (tgt2 - loc2); ang = math.degrees(d1.angle(d2)) if d1.length > 1e-6 and d2.length > 1e-6 else 0.0
    if (loc2 - loc).length > 0.3 * max(d1.length, 0.05) or ang > 25 or abs(lens2 - lens) > 6: CUTS.append(t)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points:
        if any(int(kp.co[0]) == F(t) for t in CUTS): kp.interpolation = 'CONSTANT'
print('HARD CUTS %d' % len(CUTS), [round(t, 2) for t in CUTS], flush=True)
print('CAMERA KEYS %d (+holds %d)' % (len(K), len(K2) - len(K)), flush=True)
if PART == 'surface':   # checker v018 (house wall vanished in frame at 7.5 s): hide the house on the first frame it is out of view
    from bpy_extras.object_utils import world_to_camera_view as _w2c
    hm_ = [o for o in HOUSE_HIDE if o.type == 'MESH']; f_off = None; run_ = 0
    for f in range(F(6.9), F(30.0)):
        sc.frame_set(f); seen = False
        for o in hm_:
            pv = [_w2c(sc, cam, o.matrix_world @ V(c)) for c in o.bound_box]   # box overlap, not corner test (v019: a wall straddling the frame has no corner inside it)
            fr_ = [v for v in pv if v.z > 0]
            if fr_ and (len(fr_) < 8 or (min(v.x for v in fr_) < 1.05 and max(v.x for v in fr_) > -0.05 and min(v.y for v in fr_) < 1.05 and max(v.y for v in fr_) > -0.05)): seen = True
            if seen: break
        run_ = 0 if seen else run_ + 1
        if run_ >= 3: f_off = f - 2; break
    if f_off:
        for o in HOUSE_HIDE:
            for fc in (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []):
                if fc.data_path == 'hide_render':
                    for kp in fc.keyframe_points:
                        if int(kp.co[0]) == F(HOUSE_OFF): kp.co[0] = f_off; kp.handle_left[0] = kp.handle_right[0] = f_off
        print('HOUSE OFF at frame', f_off, flush=True)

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
            t = TF(f); P += [s_.head(t, 0.0), s_.head(t, 0.04)] + [along(s_.route, s_.s(t) - k * 0.1) + V((0, 0, 0.03)) for k in (1, 2, 3)]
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
key_outlines(frames_in_win(12 if QUICK else 6), px=3.2)   # v5 Lockopia: heavier ink
print('INK %.0f s' % (time.time() - T0), flush=True)

# ======================================================================================================== framing report (self-check)
REP = []
for f in frames_in_win(3):
    sc.frame_set(f); t = TF(f); cl = cam.matrix_world.translation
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
            tr.append([round(warp(t), 3)] + q); t += 0.1
        d['track'] = tr; d['xy'] = tr[0][1:]
    d['dur'] = round(warp(lb['t'] + lb['dur']) - warp(lb['t']), 3); d['t'] = round(warp(lb['t']), 3)     # v5: post works in new (film) time
    OUTL.append(d)
json.dump(dict(fps=FPS, nf=NF, part=PART, windows=[(warp(a), warp(b)) for a, b in WIN], dips=[(warp(c), h / _WP['tempo']) for c, h in DIPS], labels=OUTL), open(os.path.join(OUT, 'shots_%s.json' % PART), 'w'), indent=1)
sc.frame_set(F(WIN[0][0]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '%s.blend' % PART)); print('BUILT %s %.0f s' % (PART, time.time() - T0), flush=True)
