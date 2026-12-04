# Archer fish vs dragonfly: the whole film as ONE animated scene at 30 fps, locked to the VO (take B, 78.68 s).
#   blender -b --factory-startup --python build_film.py -- OUT_DIR
# Writes OUT_DIR/film.blend, OUT_DIR/film_meta.json (shots, cuts, fps), OUT_DIR/anchors.json (2D points per frame for the
# post graphics), OUT_DIR/sfx_events.json. Storyboard (Gate 4) = one frame per shot of this file; Gate 5 = every frame.
# Same characters and set as Gate 3 (src/chars.py, src/set.py); the hunt follows the Gate 3 motion test, re-timed to the VO.
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
BEAVER = os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))
for p in (SRC, BEAVER):
    if p not in sys.path: sys.path.insert(0, p)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
FPS = 30; VO_END = 78.68; N = int(round(VO_END * FPS)) + 1
T0 = time.time(); PI = math.pi
from mathutils import Vector, Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c

bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, set as S
from common import toon, prim, outline
from lib3 import key_outlines
import lib3; lib3.ink_mat('#0b0b0d')                                # v9 (aadi: wants black outlines)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
sky.build('world'); sky.set_state('day')
W = S.build(); S.animate(W['ripples'], range(1, N + 1), fps=FPS)
# v7 (aadi): the tide visibly rises on "the tide floods the forest": the creek starts 7.5 cm low and climbs the roots and pencil roots
TIDE = [(0.0, -0.17), (3.85, -0.17), (5.6, 0.0)]   # v8: ~10% of the frame height in the tide shot (critic r3)
for o in bpy.data.objects:
    if o.get('kind') == 'water' or o.name == 'ripples':
        z0 = o.location.z
        for t, dz in TIDE: o.location.z = z0 + dz; o.keyframe_insert('location', index=2, frame=int(round(t * FPS)) + 1)
# v9 (aadi #4): no separate tide sheet (it read as a second water coming up from below); the one creek surface rises.
LEVEL = W['level']; FRONT = W['front_y']
# v8 (look quality, PETOPIA): hand-drawn detail INSIDE shapes, as patterns multiplied into the cel colour, plus a dark navy ink
def _pattern(m, kind):
    nt = m.node_tree; N = nt.nodes; Lk = nt.links; em = next((n for n in N if n.type == 'EMISSION'), None)
    if em is None or not em.inputs[0].links: return
    src = em.inputs[0].links[0].from_socket; tc = N.new('ShaderNodeTexCoord')
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
    if kind == 'leaf':      # leaf clusters: scalloped dark edges between rounded cells + a lighter cell centre
        t = N.new('ShaderNodeTexVoronoi'); t.feature = 'DISTANCE_TO_EDGE'; t.inputs['Scale'].default_value = 26
        Lk.new(tc.outputs['Object'], t.inputs['Vector']); Lk.new(t.outputs['Distance'], rp.inputs[0])
        e[0].position, e[1].position = 0.03, 0.09; e[0].color = (0.42, 0.55, 0.38, 1); e[1].color = (1.0, 1.0, 1.0, 1)
    elif kind == 'bark':    # bark grain: stretched wavy lines
        t = N.new('ShaderNodeTexWave'); t.wave_type = 'BANDS'; t.bands_direction = 'Z'; t.inputs['Scale'].default_value = 9; t.inputs['Distortion'].default_value = 6
        Lk.new(tc.outputs['Object'], t.inputs['Vector']); Lk.new(t.outputs['Fac'], rp.inputs[0])
        e[0].position, e[1].position = 0.08, 0.2; e[0].color = (0.55, 0.36, 0.24, 1)   # v9: warm dark grain, not grey; e[1].color = (1, 1, 1, 1)
    elif kind == 'scale':   # fish scale rows: fine cell edges, a shade darker
        t = N.new('ShaderNodeTexVoronoi'); t.feature = 'DISTANCE_TO_EDGE'; t.inputs['Scale'].default_value = 140
        Lk.new(tc.outputs['Object'], t.inputs['Vector']); Lk.new(t.outputs['Distance'], rp.inputs[0])
        e[0].position, e[1].position = 0.03, 0.07; e[0].color = (0.84, 0.88, 0.9, 1); e[1].color = (1, 1, 1, 1)
    else:                   # mud and sand: speckles and small pebble flecks
        t = N.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value = 55; t.inputs['Randomness'].default_value = 1.0
        Lk.new(tc.outputs['Generated'] if kind == 'gen' else tc.outputs['Object'], t.inputs['Vector']); Lk.new(t.outputs['Distance'], rp.inputs[0])
        e[0].position, e[1].position = 0.06, 0.1; e[0].color = (0.74, 0.68, 0.62, 1); e[1].color = (1, 1, 1, 1)
    Lk.new(src, mul.inputs[6]); Lk.new(rp.outputs[0], mul.inputs[7]); Lk.new(mul.outputs[2], em.inputs[0])
for m in bpy.data.materials:
    if not m.use_nodes: continue
    if m.name.startswith('leaf'): _pattern(m, 'leaf')
    elif m.name.startswith('bark'): pass                              # v9 (aadi, v9 notes #1): plain rich chocolate wood, no grain bands
    elif m.name.startswith('mudbands'): _pattern(m, 'mud')
    elif m.name.startswith('zone_fish'): _pattern(m, 'scale')
    elif m.name == 'ink':
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs[0].default_value = (0.004, 0.004, 0.005, 1)   # v9 notes #1: black edge line (was navy)
RT = Vector(W['REED_TIP']) + Vector((0, 0, 0.0048));   # v9 notes #5: thorax resting on the tip, legs gripping round it (was +0.012, floating)
PR = Vector(W['PERCH']) + Vector((0, 0, 0.009))
fish = chars.archer_fish('fish'); fly = chars.dragonfly('fly')
print('SET + CAST %.1f s' % (time.time() - T0), flush=True)
def F(t): return int(round(t * FPS)) + 1
def T(f): return (f - 1) / FPS

# ------------------------------------------------------------------------------------------------ interpolation
def herm(keys, x, idx):
    """cubic Hermite through (x, value...) keys with finite-difference tangents; holds stay holds"""
    xs = [k[0] for k in keys]
    def val(j): v = keys[j][idx]; return Vector(v) if isinstance(v, (tuple, Vector)) else v
    if x <= xs[0]: return val(0)
    if x >= xs[-1]: return val(len(xs) - 1)
    i = max(j for j in range(len(xs)) if xs[j] <= x); i = min(i, len(xs) - 2)
    def tan(j):
        a, b = max(0, j - 1), min(len(xs) - 1, j + 1)
        if val(a) == val(j) or val(b) == val(j): return val(j) * 0.0
        return (val(b) - val(a)) / (xs[b] - xs[a])
    x0, x1 = xs[i], xs[i + 1]; u = (x - x0) / (x1 - x0); d = x1 - x0
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return val(i) * h00 + tan(i) * (h10 * d) + val(i + 1) * h01 + tan(i + 1) * (h11 * d)

# ------------------------------------------------------------------------------------------------ the fish (seconds, rig origin, pitch)
FISH_KEYS = [
    (0.0, (-0.88, 0.44, -0.215), 0.75), (3.2, (-0.86, 0.45, -0.215), 0.75), (4.0, (-0.84, 0.45, -0.25), 0.0), (5.7, (-0.82, 0.45, -0.25), 0.0),   # v9 (aadi #1): at the surface, sniping (montage), then settles
    (8.3, (-0.10, 0.25, -0.20), 0.0),                                                        # slips in under the leaves
    (9.3, (0.00, 0.25, -0.18), 0.25), (11.4, (0.05, 0.24, -0.18), 0.25),                    # looks up at what rests above
    (14.5, (0.45, 0.16, -0.22), 0.1), (25.0, (0.64, 0.05, -0.24), 0.1), (26.1, (0.68, 0.10, -0.22), 0.9),   # edges in front
] + [  # r3: the leap is ONE parabolic arc of the body centre (2x slow motion), pitched along the velocity, left of the reeds
    (26.5 + k / 15, (0.70 + 0.05 * (k / 30), 0.10 + 0.03 * (k / 30), -0.20 + 1.60 * (k / 30) * (1 - k / 30)), math.atan2(1.60 * (1 - 2 * k / 30), 0.06)) for k in range(0, 31, 3)   # v6: near-vertical, up beside the reed tip
] + [
    (29.0, (0.62, 0.05, -0.26), -0.15), (31.3, (0.60, 0.50, -0.28), 0.0), (33.9, (0.66, 0.52, -0.28), 0.0),
    (35.0, (0.00, 0.62, -0.28), 0.0), (36.3, (-0.40, 0.48, -0.24), 0.0), (37.3, (-0.10, 0.32, -0.20), 0.05),
    (38.8, (0.06, 0.30, -0.15), 0.10),                                                       # slides in right beneath the twig, no ripple
    (40.6, (0.10, 0.30, -0.12), 0.70), (42.6, (0.111, 0.30, -0.105), 1.35),                # tilts up: mouth tip at the surface
    (54.1, (0.111, 0.30, -0.105), 1.35), (54.6, (0.104, 0.30, -0.108), 1.22), (55.6, (0.113, 0.30, -0.104), 1.33),              # shifts her aim
    (60.2, (0.113, 0.30, -0.104), 1.33), (60.5, (0.105, 0.30, -0.109), 1.33),              # recoil
    (67.6, (0.11, 0.30, -0.107), 1.25),                                                       # v9 (aadi #13): the fall is fast now, so she moves at once
    (68.5, (0.21, 0.31, -0.095), 0.55), (69.0, (0.245, 0.31, -0.105), 0.60),               # reads the fall, waits with her mouth just under where it lands
    (74.9, (0.245, 0.31, -0.105), 0.60), (75.15, (0.255, 0.31, -0.062), 0.62),             # gulp: rises to take it
    (75.8, (0.20, 0.33, -0.12), 0.10), (77.0, (-0.45, 0.42, -0.20), 0.0), (78.05, (-1.00, 0.47, -0.22), 0.3),   # v9 (aadi #14): swims back to her spot,
    (VO_END, (-0.88, 0.44, -0.215), 0.75)]                                                    # turning to face out exactly as in the first frame
P = {f: herm(FISH_KEYS, T(f), 1) for f in range(1, N + 2)}; PT = {f: herm(FISH_KEYS, T(f), 2) for f in range(1, N + 2)}
HD = {}; hd = 0.0
for f in range(1, N + 1):
    v = P[f + 1] - P[f]; sp = math.hypot(v.x, v.y) * FPS
    if sp > 0.06:
        want = math.atan2(v.y, v.x)
        while want - hd > PI: want -= 2 * PI
        while want - hd < -PI: want += 2 * PI
        hd += (want - hd) * 0.25
    if 38.0 < T(f) < 75.8: hd = math.atan2(math.sin(hd), math.cos(hd)) * 0.85   # wrap first (never spin a turn back), then toward +x
    if T(f) > 78.2: hd = math.atan2(math.sin(hd), math.cos(hd)) * 0.75   # v9: ends facing +x like frame 1 (the loop)
    HD[f] = hd
def fish_rot(f): return Euler((0, -PT[f], HD[f])).to_matrix()
def fish_pt(f, local): return P[f] + fish_rot(f) @ Vector(local)
L = 0.20
MOUTH = (0.52 * L, 0, 0.0); EYE = (0.32 * L, -0.048 * L, 0.06 * L); GILL = (0.15 * L, -0.074 * L, 0.03 * L)
def amp_fn(t):
    if 26.5 <= t <= 28.5: return 0.25                             # in the air
    if 41.0 <= t <= 60.2: return 0.15                             # aiming, still: no ripple
    if 60.2 < t <= 70.0: return 0.3                               # slow motion
    return 1.0
chars.fish_path(fish, range(1, N + 1), lambda t: (P[F(t)], HD[F(t)], PT[F(t)]), fps=FPS, amp_fn=amp_fn)
for t, m in ((0, 'calm'), (1.3, 'determined'), (5.7, 'calm'), (11.4, 'determined'), (27.8, 'surprised'), (31.3, 'determined'), (75.5, 'happy')):
    chars.set_mood(fish, m, frame=F(t))
for t, k, v in ((27.2, 'm_open', 0.0), (27.45, 'm_open', 1.0), (27.75, 'm_open', 0.0),
                (55.0, 'm_gill', 0.0), (55.6, 'm_gill', 1.0), (57.58, 'm_gill', 1.0), (57.65, 'm_gill', 0.0),   # SNAP: open on the cut, slam a beat in (v5)
                (58.45, 'm_gill', 0.0), (58.8, 'm_gill', 1.0), (59.12, 'm_gill', 1.0), (59.2, 'm_gill', 0.0),   # flare again, slam on "slam"
                (60.1, 'm_open', 0.0), (60.25, 'm_open', 0.3), (61.5, 'm_open', 0.3), (62.2, 'm_open', 0.0),
                (73.8, 'm_open', 0.0), (74.1, 'm_open', 1.0), (75.2, 'm_open', 1.0), (75.38, 'm_open', 0.0)):   # open BEFORE the prey lands
    chars.set_key(fish, k, v, frame=F(t))

# ------------------------------------------------------------------------------------------------ the dragonfly
# v9 (aadi #7-#9): real dragonfly flight - it HOVERS (wings a blur, body steady with a small fast bob) and then DARTS in a straight
# 0.15-0.25 s burst to the next spot, often sideways or backwards without turning; it lands on the reed tip and really sits; it
# leaves the reed before she breaks the surface ("It's gone before she breaks the surface"), as she starts to rise.
HOV = [  # (arrive time, position, how it gets there: 'dart' | 'back' | 'land')
    (11.05, (0.70, 0.12, 0.32), 'dart'), (12.05, (0.88, 0.20, 0.40), 'dart'), (13.05, (0.62, 0.10, 0.36), 'dart'), (14.15, (0.80, 0.16, 0.30), 'dart'),
    (18.88, (0.55, 0.06, 0.42), 'dart'), (19.60, (0.95, 0.25, 0.30), 'dart'), (20.40, (0.70, 0.10, 0.50), 'dart'), (21.20, (0.78, 0.15, 0.36), 'dart'),
    (22.10, (1.02, 0.15, 0.40), 'back'), (22.85, (0.83, 0.15, 0.24), 'dart'), (23.60, RT, 'land'),
    (26.78, (0.96, 0.18, 0.44), 'back'), (27.05, (1.06, 0.26, 0.62), 'dart'), (28.40, (0.76, 0.24, 0.62), 'dart'), (29.20, (0.55, 0.30, 0.75), 'dart'),
    (30.30, (0.30, 0.40, 0.80), 'dart'), (31.30, (0.55, 0.45, 0.70), 'dart'), (32.90, (PR.x + 0.06, PR.y, PR.z + 0.10), 'dart'), (35.30, PR, 'land')]
DUR = {'dart': 0.18, 'back': 0.22, 'land': 0.55}
TAKEOFF = {23.60: 26.56}                                             # leaves the reed at 26.56 (she breaks the surface at ~26.78)
def fpath(t):
    """(position, mode) of the dragonfly at time t: perch | hover | dart | back"""
    prev = (0.0, RT, 'perch')
    for (ta, pa, how) in HOV:
        t0 = ta - DUR[how]
        if t < t0: break
        if t < ta:                                                   # moving to pa
            pv = Vector(prev[1]); u = (t - t0) / (ta - t0)
            if how == 'land': w = 1 - (1 - u) ** 2; pos = pv.lerp(Vector(pa), w) + Vector((0, 0, 0.02 * math.sin(u * PI)))
            else: w = 1 - (1 - u) ** 4; pos = pv.lerp(Vector(pa), w)
            return pos, ('back' if how == 'back' else 'dart')
        prev = (ta, pa, how)
    ta, pa, how = prev
    if how in ('land', 'perch'):
        tk = TAKEOFF.get(ta, None)
        if tk is None or t < tk: return Vector(pa), 'perch'
    w_ = 2 * PI; bob = Vector((0.0025 * math.sin(w_ * 5.1 * t), 0.0018 * math.sin(w_ * 3.3 * t + 1), 0.0035 * math.sin(w_ * 4.2 * t + 2)))
    drift = Vector((0.004 * math.sin(t * 1.3), 0.003 * math.sin(t * 0.9), 0.0))
    return Vector(pa) + bob + drift, 'hover'
FLY_KEYS = [(0.0, RT, 'perch')] + [(ta, Vector(pa), h) for ta, pa, h in HOV]   # (kept for code that reads the key times)
HIT, SPLASH_T, GULP_T = 67.48, 74.80, 75.15   # v10 (aadi): a SLOW-MO fall that fills the lines, then she gulps it as it lands (no wait)   # v9 (aadi #13): a 1.6 s fall (was 6.8 s); then it struggles on the surface, wings wet
ph = 0.0; fhd = PI; FLYPOS = {}
for f in range(1, F(HIT) + 1):
    t = T(f); p, mode = fpath(t); p2, _ = fpath(t + 0.12); v = p2 - p
    if mode == 'back': fhd = fhd                                      # backwards: keeps facing the way it was
    elif mode == 'dart' and math.hypot(v.x, v.y) > 0.01:
        want = math.atan2(v.y, v.x)
        while want - fhd > PI: want -= 2 * PI
        while want - fhd < -PI: want += 2 * PI
        if abs(want - fhd) < 2.2: fhd += (want - fhd) * 0.45            # big direction changes happen sideways, without turning (real)
    elif mode in ('perch', 'hover'):
        while fhd - PI > PI: fhd -= 2 * PI
        while fhd - PI < -PI: fhd += 2 * PI
        fhd += (PI - fhd) * (0.3 if mode == 'perch' else 0.08)
    pitch = -0.35 if mode == 'back' else (0.12 if mode == 'dart' else 0.0)
    fly.location = p; fly.rotation_euler = (0.0, pitch, fhd); FLYPOS[f] = p.copy()
    fly.keyframe_insert('location', frame=f); fly.keyframe_insert('rotation_euler', frame=f)
    if mode != 'perch': ph += 2.6; chars.fly_pose(fly, f, flap=ph, ab_lift=0.1 if mode == 'hover' else 0.0)
    elif f % 2 == 1:
        k = f % 48; chars.fly_pose(fly, f, flap=(1.2 + 0.9 * math.sin(k * 1.1)) if k < 6 else None, ab_lift=0.05 * math.sin(f * 0.13))
def mouth_eval(f):
    """the snout tip as rendered (gape tubes, evaluated at frame f): r3, the swallowed fly had landed on the forehead"""
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in fish.children_recursive:
        if o.name.startswith('fish_gape'):
            ev = o.evaluated_get(dg); me = ev.to_mesh(); pts += [ev.matrix_world @ v.co for v in list(me.vertices)[:6]]; ev.to_mesh_clear()
    return sum(pts, Vector()) / len(pts)
_m = mouth_eval(F(SPLASH_T)); SPL = Vector((_m.x, _m.y, LEVEL))   # it splashes down right on her open mouth
MEV = {f: mouth_eval(f) for f in range(F(75.0), F(GULP_T) + 6)}
for f in range(F(HIT), F(GULP_T) + 6):                            # knocked off: tumbles down (slow motion), floats, pulled into the mouth
    t = T(f); u = min(1.0, (t - HIT) / (SPLASH_T - HIT)); uz = 0.35 * u + 0.65 * u * u; z = PR.z + (LEVEL + 0.004 - PR.z) * uz   # slow-mo: drifts as well as drops
    loc = Vector((PR.x + (SPL.x - PR.x) * u, PR.y + (SPL.y - PR.y) * u, z)); sc_ = 1.0
    if t > 75.0:
        a = min(1.0, (t - 75.0) / 0.12); loc = loc.lerp(MEV[f] + Vector((0, 0, -0.004)), a); sc_ = 1 - 0.3 * a
        b = max(0.0, min(1.0, (t - 75.12) / 0.1))                   # then on into the head, shrinking
        if b > 0: sc_ = 0.7 * (1 - b)                                   # v9 (critic r4 M1): vanishes inside the gape, never slides up onto the snout
    fly.location = loc; fly.scale = (sc_,) * 3
    fly.rotation_euler = (u * 7.5, u * 2.2, PI + u * 2.5) if u < 1 else (0.2 + 0.08 * math.sin(f * 0.7), 0.1, PI + 1.2 + 0.12 * math.sin(f * 0.23))   # v9: struggles on the surface
    FLYPOS[f] = Vector(fly.location); fly.keyframe_insert('location', frame=f); fly.keyframe_insert('rotation_euler', frame=f); fly.keyframe_insert('scale', frame=f)
    chars.fly_pose(fly, f, flap=(f - F(HIT)) * 0.18 if u < 1 else ((f % 24) * 1.1 if (f % 48) < 24 and t < 74.8 else None))   # wet wings: weak bursts of flapping
fly.scale = (1, 1, 1); fly.keyframe_insert('scale', frame=F(HIT) - 1)
# v9 (aadi #12): some of the jet's water stays stuck on the dragonfly's wings and body as it falls and floats
_sr = _r.Random(21) if '_r' in dir() else __import__('random').Random(21)
for i in range(8):
    lp = Vector((_sr.uniform(-0.035, 0.012), _sr.uniform(-0.03, 0.03), _sr.uniform(0.002, 0.008)))
    wd = prim('uv_sphere', 'wet_drop', tuple(lp), (_sr.uniform(0.0022, 0.0040),) * 3, toon('jet', '#dff6ff', emit=True), segments=10, ring_count=6); wd['kind'] = 'fx'; outline(wd, 0.0008)
    wd.parent = fly; common.vis(wd, 1, False); common.vis(wd, F(HIT), True); common.vis(wd, F(75.24), False)
for t, m in ((0, 'calm'), (26.3, 'surprised'), (35.4, 'calm'), (HIT, 'surprised')): chars.set_mood(fly, m, frame=F(t))
for o in [fly] + list(fly.children_recursive):
    if o.name.startswith('wet_drop'): continue                        # v9 notes #4: keep their own keys (hidden until the hit)
    common.vis(o, 1, True); common.vis(o, F(75.24), False)   # swallowed: hidden while the mouth is still open (v5)
def fly_head(f):
    p = FLYPOS.get(f, FLYPOS[max(FLYPOS)]); return p + Vector((-0.2 * 0.042, 0, 0.004))

# ------------------------------------------------------------------------------------------------ the jet (slow motion 60.24 -> 67.48)
SHOT = 60.24
m0 = mouth_eval(F(SHOT)); tgt = PR + Vector((0, 0, 0.01)); D = tgt - m0; JL = D.length; dj = D.normalized()
WM = toon('jet', '#dff6ff', emit=True)
jet = prim('cylinder', 'jet', (0, 0, 0), (1, 1, 1), WM, vertices=12); jet['kind'] = 'fx'; outline(jet, 0.002)
for v in jet.data.vertices:
    v.co.z = (v.co.z + 1) / 2; k_ = 0.45 + 0.9 * v.co.z; v.co.x *= k_; v.co.y *= k_          # thin tail, fat head (r2)
jet.rotation_euler = dj.to_track_quat('Z', 'Y').to_euler()
blob = prim('uv_sphere', 'jet_blob', (0, 0, 0), (1, 1, 1), WM, segments=14, ring_count=8); blob['kind'] = 'fx'; outline(blob, 0.002)
blob.rotation_euler = jet.rotation_euler
for o in (jet, blob): common.vis(o, 1, False); common.vis(o, F(SHOT), True); common.vis(o, F(HIT) + 1, False)
JET = [(SHOT, 0.0, 0.03, 0.004), (62.3, 0.0, 0.30, 0.005), (63.3, 0.04, 0.48, 0.005), (65.3, 0.50, 0.80, 0.006), (66.7, 0.86, 0.96, 0.007), (HIT, 0.985, 1.0, 0.007)]
for t, tail, tip, r in JET:
    f = F(t); jet.location = m0 + dj * (tail * JL); jet.scale = (0.0045, 0.0045, max(0.004, (tip - tail) * JL))
    blob.location = m0 + dj * (tip * JL); blob.scale = (r, r, r * 1.3)
    for o in (jet, blob): o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
import random as _r; _rnd = _r.Random(3)
for i in range(10):                                                  # the blob bursts into spray on the dragonfly (r2)
    a = _rnd.uniform(0, 2 * PI); el = _rnd.uniform(-0.2, 1.0); spd = _rnd.uniform(0.35, 0.8)
    v0 = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * 0.6, math.sin(el))) * spd + dj * 0.35
    dr = prim('uv_sphere', 'spray_drop', tuple(tgt), (_rnd.uniform(0.0025, 0.0045),) * 3, WM, segments=8, ring_count=5); dr['kind'] = 'fx'; outline(dr, 0.0012)
    common.vis(dr, 1, False); common.vis(dr, F(HIT), True); common.vis(dr, F(HIT) + 40, False)
    for k in range(0, 40, 2):                                       # slow motion: 1/3 speed
        tt = k / FPS / 3; dr.location = tgt + v0 * tt + Vector((0, 0, -0.5 * 9.81 * tt * tt)); dr.keyframe_insert('location', frame=F(HIT) + k)
def jet_tail(f):
    t = T(f)
    if not (SHOT <= t <= HIT): return None
    tl = herm([(k[0], k[1]) for k in JET], t, 1); return m0 + dj * (tl * JL)
def jet_cam(f):
    """v9 (aadi #12): the camera rides alongside the jet so the whole of it, tail to head, stays in frame until it hits the dragonfly"""
    t = min(max(T(f), SHOT), HIT - 0.01); g = F(t); a_ = jet_tail(g); b_ = jet_tip(g)
    if a_ is None or b_ is None: a_ = b_ = m0
    mid = (a_ + b_) / 2; ln = (b_ - a_).length; sv = dj.cross(Vector((0, 0, 1))).normalized()
    if sv.y > 0: sv = -sv
    dist = max(0.26, 1.5 * ln + 0.12); return (mid + sv * dist + Vector((0, 0, 0.02)), mid, 30)
def jet_tip(f):
    t = T(f)
    if not (SHOT <= t <= HIT): return None
    tip = herm([(k[0], k[2]) for k in JET], t, 1); return m0 + dj * (tip * JL)

# ------------------------------------------------------------------------------------------------ splashes and spray
SFX = []
def drops(name, f0, c, size, n, up, rm):
    for i in range(n):
        a = 2 * PI * i / n + 0.3; v0 = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, up)) * (size * 3.2)
        dr = prim('uv_sphere', name + '_drop', tuple(c), (size * 0.09,) * 3, rm, segments=8, ring_count=5); dr['kind'] = 'fx'; outline(dr, 0.0015)
        common.vis(dr, 1, False); common.vis(dr, f0, True); end = f0 + 2
        for k in range(0, 24):
            tt = k / FPS; z = c.z + v0.z * tt - 0.5 * 9.81 * tt * tt
            if z < LEVEL and k > 1: break
            dr.location = (c.x + v0.x * tt, c.y + v0.y * tt, z); dr.keyframe_insert('location', frame=f0 + k); end = f0 + k + 1
        common.vis(dr, end, False)
def splash(name, t, x, y, size, n=7, up=0.9, sfx='splash'):
    f0 = F(t); rm = toon('splash', '#eefcff', emit=True)
    thin = name == 'fall'                                            # v9 (v009c f2090): seen near edge-on the fat white ring merged into a solid disc
    ring = prim('torus', name + '_ring', (x, y, LEVEL + 0.004), (1, 1, 1), toon('ripple_thin', '#c4e6da') if thin else rm, major_radius=1.0,
                minor_radius=0.035 if thin else 0.12, major_segments=40 if thin else 28, minor_segments=6)
    ring['kind'] = 'fx'
    if not thin: outline(ring, 0.002)
    common.vis(ring, 1, False); common.vis(ring, f0, True); common.vis(ring, f0 + 26, False)
    for k_, s_ in ((0, 0.15), (6, 0.7), (17, 1.15), (25, 1.4)):
        ring.scale = (size * s_, size * s_, size * s_ * (0.15 if thin else 0.5)); ring.keyframe_insert('scale', frame=f0 + k_)
    for k_, dz in ((17, 0.004), (25, -0.012)):                       # v9 (critic r4 M8): the ring spreads and sinks away over 8 frames, no 1-frame pop
        ring.location.z = LEVEL + dz; ring.keyframe_insert('location', frame=f0 + k_)
    if name == 'gulp': common.vis(ring, f0, False)                   # v9 (critic r4 M1): no edge-on ring bar on the gulp, droplets only
    drops(name, f0, Vector((x, y, LEVEL)), size, n, up, rm); SFX.append(dict(t=t, type=sfx))
mf = fish_pt(F(26.78), MOUTH); splash('leap', 26.78, mf.x, mf.y, 0.08)   # v9 (critic r4 M6): on the frame the head breaks the surface
splash('dive', 28.23, P[F(28.23)].x, P[F(28.23)].y, 0.07)
splash('fall', SPLASH_T, SPL.x, SPL.y, 0.04, n=6, up=0.6)
splash('gulp', GULP_T, SPL.x, SPL.y, 0.035, n=5, up=0.5, sfx='gulp')
drops('impact', F(HIT), PR + Vector((0, 0, 0.012)), 0.03, 8, 0.4, toon('splash', '#eefcff', emit=True))
# ------------------------------------------------------------------------------------------------ v9 (aadi #1): "the deadliest sniper" montage
# On "the deadliest sniper is a fish" she knocks three different prey off the roots and leaves above the low-tide water, one shot each
# on "deadliest", "sniper" and "is a", before the reveal on "fish". Real prey: a spider, a grasshopper, a beetle.
LOW = LEVEL + TIDE[0][1]
MPREY = [(chars.spider('m_spider'), (-0.68, 0.40, LOW + 0.16), 1.55, 'root'), (chars.grasshopper('m_hopper'), (-0.64, 0.53, LOW + 0.22), 2.15, 'leaf'),
         (chars.beetle('m_beetle'), (-0.60, 0.37, LOW + 0.28), 2.75, 'twig')]
PERCHM = toon('m_leaf', '#3aa63c'); BKM = toon('bark', '#5a3521')
for k, (g, pp, th, kind) in enumerate(MPREY):
    pp = Vector(pp)
    if kind == 'leaf':
        lf = prim('uv_sphere', 'm_perchleaf', tuple(pp + Vector((0.01, 0, -0.004))), (0.05, 0.022, 0.003), PERCHM, segments=16, ring_count=6); outline(lf, 0.0012)
    else:
        if kind == 'root':                                               # v9 (film_g f47/65): the root ran diagonally across the frame and
            a0 = pp + Vector((-0.03, 0.16, 0.09)); a1 = pp + Vector((0.01, -0.03, -0.014))   # the jet; now it comes from behind, end-on
        else: a0 = pp + Vector((-0.12, 0.02, 0.02)); a1 = pp + Vector((0.10, -0.01, 0.0))
        mp_ = S.tube('m_perch', S.bez(a0, (a0 + a1) / 2 + Vector((0, 0, 0.01)), a1, 10), 0.012 if kind == 'root' else 0.005, 0.010 if kind == 'root' else 0.004, BKM, sc.collection, ring=10, ink=0.002)
        common.vis(mp_, 1, True); common.vis(mp_, F(3.9), False)        # montage prop only: gone before the tide shot
    g.scale = (2.0, 2.0, 2.0)                                        # v9 notes #2: the prey were barely visible
    g.location = pp; g.rotation_euler = (0, 0, math.radians(200 + 25 * k)); g.keyframe_insert('location', frame=1); g.keyframe_insert('rotation_euler', frame=1)
    fh = F(th); m_ = fish_pt(fh - 4, MOUTH); D_ = pp - m_
    j = prim('cylinder', 'm_jet', (0, 0, 0), (1, 1, 1), WM, vertices=10); j['kind'] = 'fx'; outline(j, 0.0015)
    for v in j.data.vertices:
        v.co.z = (v.co.z + 1) / 2; kk = 0.45 + 0.9 * v.co.z; v.co.x *= kk; v.co.y *= kk
    j.rotation_euler = D_.normalized().to_track_quat('Z', 'Y').to_euler(); common.vis(j, 1, False); common.vis(j, fh - 4, True); common.vis(j, fh + 3, False)
    for df, tail, tip in ((-4, 0.0, 0.05), (-2, 0.0, 0.55), (0, 0.25, 1.0), (2, 0.85, 1.0)):
        j.location = m_ + D_ * tail; j.scale = (0.004, 0.004, max(0.003, (tip - tail) * D_.length)); j.keyframe_insert('location', frame=fh + df); j.keyframe_insert('scale', frame=fh + df)
    for i_ in range(0, 12):                                           # knocked off: tumbles into the water (real speed: ~0.25 s)
        tt = i_ / FPS; g.location = pp + D_.normalized() * 0.03 * i_ / 11 + Vector((0.02 * tt, 0, 0.6 * tt - 0.5 * 9.81 * tt * tt))
        g.location.z = max(g.location.z, LOW + 0.002); g.rotation_euler = (2.5 * tt * 4, 1.2 * tt * 4, math.radians(200 + 25 * k))
        g.keyframe_insert('location', frame=fh + i_); g.keyframe_insert('rotation_euler', frame=fh + i_)
    for o in [g] + list(g.children_recursive): common.vis(o, 1, True); common.vis(o, fh + 30, False)
    rg = prim('torus', 'm_ring', (pp.x + 0.02, pp.y, LOW + 0.004), (1, 1, 1), toon('splash', '#eefcff', emit=True), major_radius=1.0, minor_radius=0.12, major_segments=24, minor_segments=6)
    rg['kind'] = 'fx'; outline(rg, 0.0015); fz = fh + 8; common.vis(rg, 1, False); common.vis(rg, fz, True); common.vis(rg, fz + 18, False)
    for k_, s_ in ((0, 0.01), (6, 0.03), (17, 0.05)): rg.scale = (s_, s_, s_ * 0.5); rg.keyframe_insert('scale', frame=fz + k_)
    SFX.append(dict(t=th - 0.12, type='jet')); SFX.append(dict(t=th - 0.14, type='snap')); SFX.append(dict(t=T(fz), type='splash'))   # v9 notes #2: snap on every shot
# v9 (aadi #5): "slips in under the leaves" - a low mangrove bough hangs its leaves just over the water on her path, and fallen leaves
# float on the surface; she glides in beneath them (seen from below, through Snell's window).
LVM = [toon('leaf#34a13a', '#34a13a'), toon('leaf#1f7e33', '#1f7e33'), toon('leaf#62c447', '#62c447')]
b0 = Vector((-1.05, 0.62, LEVEL + 0.45)); b1 = Vector((-0.10, 0.30, LEVEL + 0.10))
S.tube('low_bough', S.bez(b0, b0.lerp(b1, 0.5) + Vector((0, 0, 0.06)), b1, 14), 0.016, 0.005, toon('bark', '#5a3521'), sc.collection, ring=10, ink=0.003)
_lr = _r.Random(9)
for u in [0.30 + 0.07 * k for k in range(11)]:
    q = b0.lerp(b1, u) + Vector((0, 0, 0.06 * (1 - u)))
    for j in range(4):                                                  # hanging leaf sprays: each leaf a thick ellipse, tilted down
        lp = q + Vector((_lr.uniform(-0.04, 0.04), _lr.uniform(-0.05, 0.05), _lr.uniform(-0.05, 0.0)))
        lf = prim('uv_sphere', 'low_leaf', tuple(lp), (0.030, 0.012, 0.0025), _lr.choice(LVM), segments=12, ring_count=6, rot=(_lr.uniform(-0.6, 0.6), _lr.uniform(0.3, 0.9), _lr.uniform(0, 6.28))); outline(lf, 0.0008)
FLT = toon('floatleaf', '#7e9a3c'); FLT2 = toon('floatleaf2', '#a08a3a')
for j in range(26):                                                     # fallen leaves floating on the surface (they ride the tide)
    x = _lr.uniform(-0.9, 0.2); y = _lr.uniform(0.0, 0.7)
    fl = prim('uv_sphere', 'float_leaf', (x, y, LEVEL + 0.002), (0.026, 0.011, 0.0018), _lr.choice((FLT, FLT2)), segments=12, ring_count=5, rot=(0, 0, _lr.uniform(0, 6.28))); outline(fl, 0.0008)
    for t, dz in TIDE: fl.location.z = LEVEL + 0.002 + dz; fl.keyframe_insert('location', index=2, frame=F(t))
    common.vis(fl, 1, True); common.vis(fl, F(43.8), False); common.vis(fl, F(51.3), True)   # v9 (v9 film f1400): not across her eye in the cutaway
# v9 (aadi #6): "anything that crawls or rests above her" - a caterpillar crawls along a root and a moth rests on a leaf right above her
r0 = Vector((-0.20, 0.34, LEVEL + 0.06)); r1 = Vector((0.30, 0.36, LEVEL + 0.26))
S.tube('crawl_root', S.bez(r0, r0.lerp(r1, 0.5) + Vector((0, 0, 0.05)), r1, 14), 0.013, 0.010, toon('bark', '#5a3521'), sc.collection, ring=10, ink=0.003)
cg, csegs = chars.caterpillar('cat'); RP = S.bez(r0, r0.lerp(r1, 0.5) + Vector((0, 0, 0.05)), r1, 60)
def _rp(u):
    u = max(0.0, min(0.999, u)); i = int(u * 59); w = u * 59 - i; return RP[i].lerp(RP[i + 1], w)
for f in range(F(7.6), F(11.4) + 1, 2):                                 # inchworm crawl: a hump travels head to tail, body creeps along
    t = T(f); base = 0.25 + 0.10 * (t - 7.6) / 3.8
    for i, sg in enumerate(csegs):
        u = base - i * 0.022; hump = max(0.0, math.sin((t * 5.0 - i * 0.7))) * 0.011   # v9 notes #2: 1.8x bigger
        sg.location = _rp(u) + Vector((0, 0, 0.012 + 0.0081 + hump)); sg.keyframe_insert('location', frame=f)
for sg in csegs: sg.scale = tuple(1.8 * v for v in sg.scale)   # v10d (aadi: green screen 0:06-0:11): prim scale IS the size; (1.8,1.8,1.8) made 1.8 m green balls that filled the sky
for o in [cg] + csegs: common.vis(o, 1, False); common.vis(o, F(7.6), True); common.vis(o, F(11.45), False)
LF2 = prim('uv_sphere', 'rest_leaf', (0.18, 0.40, LEVEL + 0.24), (0.045, 0.020, 0.003), LVM[0], segments=14, ring_count=6, rot=(0.15, 0, 0.4)); outline(LF2, 0.0009)
S.tube('rest_twig', S.bez(Vector((0.30, 0.36, LEVEL + 0.26)), Vector((0.24, 0.38, LEVEL + 0.25)), Vector((0.19, 0.40, LEVEL + 0.24)), 6), 0.004, 0.002, toon('bark', '#5a3521'), sc.collection, ring=8, ink=0.0015)
mg = chars.moth('moth'); mg.location = (0.18, 0.40, LEVEL + 0.245); mg.rotation_euler = (0.15, 0, 2.6); mg.scale = (1.8, 1.8, 1.8)
# v9 notes #3 (aadi): a spider hanging on its silk from the root right above her, slowly letting itself down
hs = chars.spider('hang_spider', L=0.045); hs.rotation_euler = (0, math.radians(90), 0)   # head down
HA = _rp(0.62) + Vector((0, 0, -0.012))
silk = prim('cylinder', 'silk', tuple(HA), (0.0007, 0.0007, 1.0), toon('silk', '#e8eef0', emit=True), vertices=6); silk['kind'] = 'fx'
for v in silk.data.vertices: v.co.z = (v.co.z - 1) / 2                 # hangs DOWN from its origin (0..-1)
for f in range(F(7.4), F(11.6) + 1, 2):
    t = T(f); drop = 0.05 + 0.06 * common.sm((t - 7.6) / 3.6) + 0.004 * math.sin(t * 2.3)
    sw = 0.006 * math.sin(t * 1.4); hs.location = HA + Vector((sw, 0, -drop)); hs.keyframe_insert('location', frame=f)
    hs.rotation_euler = (0.25 * math.sin(t * 0.9), math.radians(90), 0.4 * math.sin(t * 0.6)); hs.keyframe_insert('rotation_euler', frame=f)
    silk.scale = (0.0007, 0.0007, drop);   # v10 (check still f300): (1,1,drop) made a 1 m white silk tube that filled the sky
    silk.rotation_euler = (0, -math.atan2(sw, drop), 0); silk.keyframe_insert('scale', frame=f); silk.keyframe_insert('rotation_euler', frame=f)
for o in [hs, silk] + list(hs.children_recursive): common.vis(o, 1, False); common.vis(o, F(7.4), True); common.vis(o, F(11.6), False)
for o in [bpy.data.objects.get(n_) for n_ in ('crawl_root', 'rest_twig', 'rest_leaf')] + [mg] + list(mg.children_recursive):   # v9 (v009e f2012):
    if o is not None: common.vis(o, 1, True); common.vis(o, F(11.6), False)   # the crawl root crossed the hit later; these go once their shot is over
for o in [mg] + list(mg.children_recursive): common.vis(o, 1, False); common.vis(o, F(7.6), True); common.vis(o, F(11.45), False)
MCAM = [(1.28, Vector(MPREY[0][1])), (1.85, Vector(MPREY[1][1])), (2.45, Vector(MPREY[2][1]))]
def mont_cam(f, u):
    """one camera through the montage: it slides along the roots from prey to prey (each lands just before its hit), then tilts down to her on "fish" """
    t = T(f); tg = MCAM[0][1]
    for (ta, pa), (tb, pb) in zip(MCAM, MCAM[1:]):
        if t >= ta: tg = pa.lerp(pb, ease((t - ta) / 0.35))
    if t >= 2.45: tg = MCAM[2][1]
    fe = eye(f); k = ease((t - 2.95) / 0.5); tgt = tg.lerp(fe + Vector((0.03, 0, 0.04)), 0.30 + 0.70 * k)   # v9 (film_g f65): shooter and target both in frame
    loc = tgt + Vector((0.10, -0.52, 0.08)).lerp(Vector((0.06, -0.30, 0.16)), k)
    return (loc, tgt, 32 + 6 * k)
SFX += [dict(t=SHOT, type='jet'), dict(t=SHOT - 0.02, type='snap'), dict(t=HIT, type='impact'), dict(t=57.45, type='snap'), dict(t=18.5, type='dart'), dict(t=21.8, type='dart'),
        dict(t=27.22, type='dart'), dict(t=36.6, type='bubbles'), dict(t=70.0, type='dart')]

# ------------------------------------------------------------------------------------------------ v7: the tongue + groove cutaway (aadi: Zack D style)
# On "Then she presses her tongue..." the fish turns to clear blue glass in 0.2 s (body shape kept by a bright rim); inside, solid and
# lit: the roof groove and the tongue. The tongue rises into the groove ("presses"), the pair glows cyan as one narrow tube ("tube"),
# then water pulses run down it and out of the mouth ("barrel of a gun"). Colour does the explaining. Glass back to fish at the cut.
CUT_ON, CUT_OFF = 44.15, 51.05
def _glassify(m, ink=False):
    m = m.copy(); nt = m.node_tree; N = nt.nodes; Lk = nt.links
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket if out.inputs[0].links else None
    tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.92, 0.97, 1.0, 1)
    tint = N.new('ShaderNodeEmission'); tint.inputs[0].default_value = (0.05, 0.12, 0.32, 1); fill = N.new('ShaderNodeMixShader'); fill.inputs[0].default_value = 0.45
    Lk.new(tr.outputs[0], fill.inputs[1]); Lk.new(tint.outputs[0], fill.inputs[2])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    rim = N.new('ShaderNodeMapRange'); rim.inputs[3].default_value = 0.12; rim.inputs[4].default_value = 0.85
    Lk.new(lw.outputs['Facing'], rim.inputs[0])
    gl = N.new('ShaderNodeMixShader'); Lk.new(rim.outputs[0], gl.inputs[0]); Lk.new(fill.outputs[0], gl.inputs[1]); Lk.new(em.outputs[0], gl.inputs[2])   # navy-tinted glass, white rim
    amt = N.new('ShaderNodeValue'); amt.name = 'glass_amt'; amt.outputs[0].default_value = 0.0
    mx = N.new('ShaderNodeMixShader'); Lk.new(amt.outputs[0], mx.inputs[0])
    if src is not None: Lk.new(src, mx.inputs[1])
    Lk.new((tr.outputs[0] if ink else gl.outputs[0]), mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs[0])
    m.surface_render_method = 'DITHERED'   # opaque pipeline when solid: no blended sort issues for the rest of the film
    for t, v in ((CUT_ON - 0.01, 0.0), (CUT_ON + 0.2, 1.0), (CUT_OFF - 0.2, 1.0), (CUT_OFF, 0.0)):
        amt.outputs[0].default_value = v; amt.outputs[0].keyframe_insert('default_value', frame=F(t))
    return m
GLASS_SKIP = ('_eye', '_pupil', '_ring', '_hl', '_brow')
_gcache = {}
for o in [fish] + list(fish.children_recursive):
    if o.type != 'MESH' or any(k in o.name for k in GLASS_SKIP): continue
    for sl in o.material_slots:
        m0_ = sl.material
        if m0_ is None: continue
        if m0_.name not in _gcache: _gcache[m0_.name] = _glassify(m0_, ink=m0_.name.startswith('ink'))   # ink hull fades too (it showed dark through the glass)
        sl.link = 'OBJECT'; sl.material = _gcache[m0_.name]
fc = F(46.0)                                                       # she is still here (42.6 -> 54.1): place the insides in world space
def fw(x, y, z): return fish_pt(fc, (x * L, y * L, z * L))
def _lofted(name, xs, rad, zc, mat, ring=12):
    pts = [fw(x, 0, zc) for x in xs]; o = chars._tube(name, pts, rad * L, mat, sc.collection, ring=ring); o['kind'] = 'fx'; return o
groove = _lofted('cut_groove', [0.28 + 0.235 * k / 8 for k in range(9)], 0.022, 0.016, toon('cut_groove', '#7a2236'))
outline(groove, 0.0012)
tongue = prim('uv_sphere', 'cut_tongue', tuple(fw(0.34, 0, -0.035)), (0.075 * L, 0.026 * L, 0.013 * L), toon('cut_tongue', '#ec8a97'), segments=24, ring_count=12)
tongue['kind'] = 'fx'; outline(tongue, 0.0012); tongue.rotation_euler = fish_rot(fc).to_euler()
# v9 (critic r4 B3: the tongue poked out through the head at 44.1-44.9): shorter, narrower and further back, starting at -0.045 so the
# whole tongue stays inside the throat line (bottom of the head at x 0.415 L is -0.063 L) and still rises 0.04 L into the groove
for t, z, sq in ((44.15, -0.045, 1.0), (44.7, -0.045, 1.0), (45.15, -0.006, 0.75), (51.0, -0.006, 0.75)):   # "presses": a rise into the groove, squashing flat
    tongue.location = fw(0.34, 0, z); tongue.scale = (0.075 * L, 0.026 * L / sq, 0.013 * L * sq); tongue.keyframe_insert('location', frame=F(t)); tongue.keyframe_insert('scale', frame=F(t))
tube = _lofted('cut_tube', [0.27 + 0.25 * k / 8 for k in range(9)], 0.017, -0.004, toon('cut_tube', '#5ff2ff', emit=True))
pulses = []
for i in range(4):                                                 # "barrel of a gun": slugs of water fired down the tube and out
    pp = prim('uv_sphere', 'cut_pulse', tuple(fw(0.27, 0, 0.004)), (0.05 * L, 0.026 * L, 0.026 * L), toon('cut_pulse', '#ffffff', emit=True), segments=12, ring_count=8)
    pp['kind'] = 'fx'; pp.rotation_euler = fish_rot(fc).to_euler(); t0 = 49.6 + 0.38 * i
    for t, x in ((t0, 0.27), (t0 + 0.34, 0.62)):
        pp.location = fw(x, 0, 0.004); pp.keyframe_insert('location', frame=F(t))
    common.vis(pp, 1, False); common.vis(pp, F(t0), True); common.vis(pp, F(t0 + 0.34) + 1, False); pulses.append(pp)
for o in (groove, tongue): common.vis(o, 1, False); common.vis(o, F(CUT_ON), True); common.vis(o, F(CUT_OFF), False)
common.vis(tube, 1, False); common.vis(tube, F(48.6), True); common.vis(tube, F(CUT_OFF), False)    # "narrow tube"
# v9 (aadi #11): a more detailed, defined inside of the mouth in the glass view - four red gill arches with pale rakers behind the
# mouth, cross ridges along the roof groove, the dark throat opening, and a body of water held in the mouth that empties as she fires
INS = []
GA = toon('cut_gill', '#c8424c'); GR_ = toon('cut_raker', '#f3d9cf'); RD = toon('cut_ridge', '#a03a4a'); TH = toon('cut_throat', '#3a0f18', emit=True)
for k in range(4):
    x0 = 0.205 - 0.03 * k
    pts = [fw(x0 - 0.035 * math.sin(a_ * PI), 0, -0.075 + 0.15 * a_) for a_ in [i_ / 10 for i_ in range(11)]]
    o = chars._tube('cut_arch', pts, 0.0065 * L, GA, sc.collection, ring=8); outline(o, 0.0008); INS.append(o)
    for j in range(1, 10, 2):
        q = pts[j]; o2 = chars._tube('cut_rake', [q, q + (fw(0.05, 0, 0) - fw(0, 0, 0)).normalized() * 0.012 * L * 6], 0.0022 * L, GR_, sc.collection, ring=5); INS.append(o2)
for k in range(7):
    xr = 0.30 + 0.03 * k
    o = chars._tube('cut_ridge', [fw(xr, -0.018, 0.021), fw(xr + 0.006, 0, 0.026), fw(xr, 0.018, 0.021)], 0.0028 * L, RD, sc.collection, ring=6); INS.append(o)
thr = prim('uv_sphere', 'cut_throat', tuple(fw(0.235, 0, -0.01)), (0.022 * L, 0.02 * L, 0.035 * L), TH, segments=14, ring_count=8); thr.rotation_euler = fish_rot(fc).to_euler(); INS.append(thr)
WMOUTH = S._wmat('cut_water', '#8fe8ff', 0.45)
wb = prim('uv_sphere', 'cut_mouthwater', tuple(fw(0.33, 0, -0.012)), (0.08 * L, 0.03 * L, 0.025 * L), WMOUTH, segments=16, ring_count=10); wb.rotation_euler = fish_rot(fc).to_euler(); INS.append(wb)
for t, sx in ((44.15, 1.0), (49.55, 1.0), (50.9, 0.25)):
    wb.scale = (0.08 * L * sx, 0.03 * L * (0.5 + 0.5 * sx), 0.025 * L * (0.5 + 0.5 * sx)); wb.keyframe_insert('scale', frame=F(t))
for o in INS: o['kind'] = 'fx'; common.vis(o, 1, False); common.vis(o, F(CUT_ON), True); common.vis(o, F(CUT_OFF), False)
# ------------------------------------------------------------------------------------------------ shots (cut every 1-3 s, each spoken action on its line)
def mouth(f): return fish_pt(f, MOUTH)
def eye(f): return fish_pt(f, EYE)
def fpos(f): return P[f]
def lerp3(a, b, u): return Vector(a).lerp(Vector(b), u)
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
FIRST = ((0.40, -2.15, 0.72), (-0.05, 0.60, 0.25), 24)   # v9: aimed a little left so she is clearly in the first and last frame (the loop)
GY = None                                                          # v9 (aadi #2): no glass cut face; underwater cameras are in the water
def cut_cam(f):
    """v7 cutaway camera: fast push (0.45 s, lands just before "tongue"), then a slow drift around the head until "gun" """
    t = T(f); k = ease((t - 44.05) / 0.5); h = 0.30 + (0.125 - 0.30) * k - 0.02 * ease((t - 44.6) / 6.5)
    r = glass(fish_pt(f, (0.40 * L, 0, -0.01 * L)), h, dx=-0.09 + 0.20 * ease((t - 44.6) / 6.5), dz=0.004 + 0.05 * math.sin(min(1.0, max(0.0, (t - 44.6) / 6.5)) * PI))   # drifts across the head: a slow orbit
    lo = Vector(r[0]); tg = Vector(r[1]); zc = LEVEL - 0.03                # v9 notes #6: always UNDER the water, still sliding
    if lo.z > zc: d_ = lo.z - zc; lo.z = zc; tg.z -= d_ * 0.6
    return (lo, tg, r[2])
def glass(p, height, dx=0.0, dz=0.0, tz=0.0):
    """underwater close-up through the cut face: frame `height` metres tall around p (long lens from outside the glass)"""
    p = Vector(p); loc = Vector((p.x + dx, p.y - 0.42, p.z + dz)); d = (p - loc).length; return (loc, p + Vector((0, 0, tz)), 36.0 * d / height)
SHOTS = [  # (t0, name, camera fn(f, u) -> (loc, target, lens)), u = 0..1 through the shot
 (0.00, 'mangroves wide', lambda f, u: (lerp3(FIRST[0], (0.35, -1.95, 0.62), u), FIRST[1], 24)),
 (1.28, 'the sniper is a fish', lambda f, u: mont_cam(f, u)),   # v9 (aadi #1): the sniping montage, one moving camera
 (3.77, 'tide floods the forest', lambda f, u: (lerp3((-0.62, -0.36, 0.20), (-0.66, -0.31, 0.19), u), (-0.92, 0.70, -0.10), 30)),   # v9 (v009e f143): off the bank edge wedge
 (5.73, 'slips in under the leaves', lambda f, u: (fpos(f) + Vector((0.14, -0.42, -0.10)), fpos(f) + Vector((0.02, 0, 0.12)), 22)),   # v9 (aadi #5): from below, the leaves over her through Snell's window
 (8.31, 'anything above her', lambda f, u: (lerp3((0.13, -0.16, 0.015), (0.09, -0.10, 0.015), u), (0.05, 0.30, -0.02), 20)),   # v10 (check still f300: from -0.55 it saw the empty channel end and a white sky): close and tilted up, the hanging spider, caterpillar and moth against the canopy, her just below   # v9 (aadi #6): over-under, her below, the caterpillar crawling and the moth resting above   # v9 (critic r4 M3): over-under split, the canopy above her in shot instead of the flat underside
 (11.39, 'she spots', lambda f, u: glass(eye(f), 0.16, dx=0.04)),
 (12.40, 'a dragonfly', lambda f, u: follow_fly(f, (0.05, -0.34, -0.02), (0, 0, -0.01), 40)),   # v9 (v009e f380/418: it framed the empty reed while the fly hovered above)
 (15.43, 'its eyes', lambda f, u: (fly_head(f) + lerp3((-0.06, -0.075, 0.02), (-0.045, -0.06, 0.016), u), fly_head(f), 50)),
 (18.35, 'dart off any direction', lambda f, u: None),
 (21.81, 'even backwards', lambda f, u: None),
 (22.95, 'sitting on a reed', lambda f, u: (RT + lerp3((-0.04, -0.40, -0.03), (-0.03, -0.33, -0.03), u), RT + Vector((-0.02, 0, -0.05)), 35)),   # v9 (critic r4 B1): closer, the fly big on its reed
 (26.16, 'she jumps', lambda f, u: ((0.73, -0.55, 0.10), (0.74, 0.12, 0.08), 28)),   # v9 (critic r4 B1): leap path moved under the reed tip (y 0.10-0.13), closer camera
 (28.55, 'too slow', lambda f, u: ((0.72, -0.80, 0.10), (0.72, 0.0, 0.0), 34)),
 (29.25, 'gone before she breaks the surface', lambda f, u: follow_fly(f, (0.03, -0.48, -0.12), (0, 0, -0.06), 30)),   # v9 (v009e f909: empty frame): the fly up top, the water below
 (31.35, 'real weapon', lambda f, u: glass(eye(f) + Vector((-0.04, 0, -0.01)), 0.28 - 0.08 * u, dx=0.06)),
 (33.91, 'settles on a branch', lambda f, u: (PR + lerp3((0.15, -0.32, 0.05), (0.11, -0.26, 0.04), u), PR + Vector((0, 0, 0.005)), 40)),
 (36.59, 'slides in without a ripple', lambda f, u: ((fpos(f).x + 0.05, -0.95, 0.02), (fpos(f).x, 0.30, -0.05), 30)),   # v9: closer, she reads bigger
 (38.81, 'tilts her body up', lambda f, u: ((0.16, -1.00, -0.03), (0.15, 0.30, -0.04), 36)),
 (41.30, 'tip of her mouth', lambda f, u: (lerp3((0.22, -0.75, 0.0), (0.21, -0.70, 0.0), u), (0.19, 0.30, 0.0), 40 + 22 * ease((T(f) - 41.25) / 0.3))),
 (43.90, 'tongue against a groove', lambda f, u: cut_cam(f)),
 (47.66, 'barrel of a gun', lambda f, u: cut_cam(f)),       # v7: one continuous move, no cut
 (51.26, 'light bends', lambda f, u: ((0.20, -1.20, 0.02), (0.22, 0.30, 0.26), 30)),
 (54.08, 'shifts her aim', lambda f, u: ((0.18, -1.00, 0.18), (0.20, 0.30, 0.28), 40)),
 (57.45, 'snap', lambda f, u: glass(fish_pt(f, GILL), 0.24 - 0.06 * ease((T(f) - 57.4) / 0.2) - 0.03 * ease((T(f) - 59.05) / 0.15), dx=0.01)),   # punch in on Snap and on slam
 (60.24, 'water blasts out', lambda f, u: jet_cam(f)),
 (63.00, 'the jet stretches', lambda f, u: jet_cam(f)),
 (65.88, 'one heavy blob', lambda f, u: jet_cam(f)),
 (68.24, 'the dragonfly tumbles', lambda f, u: None),
 (70.04, 'read its fall', lambda f, u: ((0.18, -1.0, 0.12), (0.22, 0.30, 0.22), 30)),
 (72.58, 'waiting where it splashes', lambda f, u: (FLYPOS[f].lerp(SPL, 0.5) + Vector((0.03, -0.90, 0.0)), FLYPOS[f].lerp(SPL, 0.5), 34)),   # v10: the falling fly above, her waiting below, both in frame
 (75.00, 'gulps', lambda f, u: ((SPL.x + 0.02, SPL.y - 0.95, 0.01), (SPL.x - 0.02, SPL.y, -0.01), 70)),
 (76.13, 'never stood a chance', lambda f, u: None)]
CUTS = [F(s[0]) for s in SHOTS] + [N + 1]
def follow_fly(f, off, look=(0, 0, 0), lens=35):
    # smoothed follow of the dragonfly (positions known per frame, no scene evaluation needed)
    acc = Vector(); wsum = 0.0
    for k in range(-6, 1):
        p = FLYPOS.get(max(1, f + k)); w = 1.0 / (1 + abs(k)); acc += p * w; wsum += w
    c = acc / wsum; return (c + Vector(off), c + Vector(look), lens)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.clip_start = 0.005; cam.data.clip_end = 1000
sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
SHOTREC = []; CAMF = {}
# v8 (aadi: "the camera stays mostly still"; Zack D / Bru3D never lock off): every shot drifts - a slow push-in (about 12% closer
# over the shot, easing out) plus a small orbit around the subject, alternating direction shot to shot. Shots that already move keep theirs.
STEADY_MOVERS = {'water blasts out', 'the jet stretches', 'one heavy blob', 'the sniper is a fish', 'dart off any direction', 'even backwards', 'the dragonfly tumbles', 'never stood a chance', 'tongue against a groove', 'barrel of a gun'}
def breathe(r, u, i):
    loc, tgt, lens = Vector(r[0]), Vector(r[1]), r[2]; k = 1 - (1 - u) ** 2
    a = (0.15 if i % 2 else -0.15) * (k - 0.5); d = loc - tgt
    d = Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z))
    return (tgt + d * (1 - 0.15 * k), tgt, lens)
# v5 (critic: the fish sat under the captions in six beats): in these shots the camera tilts down and/or widens just enough that the
# whole fish (and the dragonfly, when it was in frame) sits between 6% and 68% of the frame height, clear of the caption band at 80%.
FRAME_FISH = {'slips in under the leaves', 'she jumps', 'too slow',
              'slides in without a ripple', 'tilts her body up', 'light bends', 'shifts her aim',
              'read its fall', 'gulps', 'tip of her mouth', 'never stood a chance', 'tide floods the forest'}
# v7: captions now sit at 68% (Bru3D), so subjects stay above 60%. Close-ups keep the eye and mouth clear; bug shots keep the dragonfly clear.
CLOSE = {'she spots', 'real weapon', 'snap', 'tongue against a groove', 'barrel of a gun'}
FLYSHOT = {'a dragonfly', 'gone before she breaks the surface', 'its eyes', 'dart off any direction', 'even backwards', 'sitting on a reed', 'settles on a branch', 'the dragonfly tumbles'}
YMAX = 0.60
FISH_PTS = [(0.52 * L, 0, 0), (-0.62 * L, 0, 0), (0, 0, 0.18 * L), (0, 0, -0.18 * L), (-0.3 * L, 0, 0.14 * L), (-0.3 * L, 0, -0.14 * L), (0.3 * L, 0, -0.12 * L), (0.18 * L, 0.16 * L, -0.10 * L), (0.18 * L, -0.16 * L, -0.10 * L)]   # + pectoral fins (head-on shots)
def proj(loc, tgt, lens, p):
    d = (tgt - loc).normalized(); rt = d.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(d); v = p - loc; z = v.dot(d)
    if z <= 1e-4: return None
    k = lens / 18.0 * (HPX / 2); return (WPX / 2 + v.dot(rt) / z * k, HPX / 2 - v.dot(up) / z * k)
WPX, HPX = 1080, 1920
def autoframe(frames, name):
    fr = list(frames)[::3]; pts = {}
    for f in fr:
        loc, tgt, lens = CAMF[f]; fh = fly_head(f)
        if name in CLOSE:
            pts[f] = [eye(f), mouth(f), fish_pt(f, (0.30 * L, 0, -0.12 * L)), fish_pt(f, (0.15 * L, 0, -0.13 * L))]
            if name in ('the sniper is a fish', 'real weapon'): pts[f] += [fish_pt(f, q) for q in ((0, 0, -0.18 * L), (0.05 * L, 0, -0.21 * L), (-0.2 * L, 0, -0.17 * L), (0.18 * L, 0.16 * L, -0.12 * L), (0.18 * L, -0.16 * L, -0.12 * L))]   # v9 (critic r4 B2): belly + pelvic/pectoral fins clear of the caption too
            continue
        if name in FLYSHOT: pts[f] = [fh]; continue
        ps = [fish_pt(f, q) for q in FISH_PTS]; c = proj(loc, tgt, lens, fh)
        if c and 0 < c[0] < WPX and 0 < c[1] < HPX: ps.append(fh)                # keep the dragonfly in frame if it was
        pts[f] = ps
    def bad(a, s_):
        e = 0.0
        for f in fr:
            loc, tgt, lens = CAMF[f]; dist = (tgt - loc).length; t2 = tgt - Vector((0, 0, a * dist))
            for p in pts[f]:
                c = proj(loc, t2, lens * s_, p)
                if c is None: e += 1000; continue
                e += max(0, c[1] - YMAX * HPX) + max(0, TOPM.get(name, 0.06) * HPX - c[1]) + max(0, c[0] - 0.95 * WPX) + max(0, 0.05 * WPX - c[0])
        return e
    best = None
    for s_ in [1.0 - 0.04 * i for i in range(12)]:
        for a in [0.02 * j for j in range(-5, 26)]:
            e = bad(a, s_); cost = (e, abs(a) + 0.8 * (1 - s_))
            if best is None or cost < best[0]: best = (cost, a, s_)
    (e, _), a, s_ = best
    for f in frames:
        loc, tgt, lens = CAMF[f]; dist = (tgt - loc).length; CAMF[f] = (loc, tgt - Vector((0, 0, a * dist)), lens * s_)
    print('AUTOFRAME %-36s tilt %+.2f lens x%.2f leftover %.0f px' % (name, a, s_, e), flush=True)
def _jt(f):
    j = jet_tip(f); return j if j is not None else mouth(f)
PUSHW = {'light bends': (53.36, eye, 2.2), 'read its fall': (70.42, eye, 2.0)}
TOPM = {'shifts her aim': 0.22}                                        # v9 (critic r4 M4): crosshair/fly well below the frame top
for i, (t0, name, fn) in enumerate(SHOTS):
    f0, f1 = CUTS[i], CUTS[i + 1] - 1
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        if name == 'dart off any direction': r = follow_fly(f, (0.02, -0.45, 0.05), (0, 0, -0.01), 34)
        elif name == 'even backwards': r = follow_fly(f, (0.0, -0.30, 0.02), (0, 0, 0), 40)
        elif name == 'the dragonfly tumbles': r = follow_fly(f, (0.02, -0.40, 0.03), (0, 0, 0), 45)
        elif name == 'never stood a chance':                     # glides back to the opening frame: the loop
            a = glass(fpos(f) + Vector((0.05, 0, 0.12)), 0.75, dx=0.10, dz=0.08); k = ease(u)
            r = (a[0].lerp(Vector(FIRST[0]), k), a[1].lerp(Vector(FIRST[1]), k), a[2] + (FIRST[2] - a[2]) * k)
        else: r = fn(f, u)
        if name not in STEADY_MOVERS: r = breathe(r, u, i)
        loc, tgt, lens = Vector(r[0]), Vector(r[1]), r[2]
        CAMF[f] = (loc, tgt, lens)
    if name in FRAME_FISH | CLOSE | FLYSHOT: autoframe(range(f0, f1 + 1), name)
    if name in PUSHW:                                                  # v9 (critic r4 M2): explaining words push in 2x on the subject
        tw, pf, fac = PUSHW[name]
        for f in range(f0, f1 + 1):
            k = (T(f) - (tw - 0.4)) / 0.5
            if k <= 0: continue
            k = ease(min(1.0, k)); loc, tgt, lens = CAMF[f]; p_ = pf(f)
            if p_ is None: continue
            CAMF[f] = (loc, tgt.lerp(p_, 0.85 * k), lens * (1 + (fac - 1) * k))
    SHOTREC.append(dict(n=i + 1, t=t0, name=name, f0=f0, f1=f1, mid=(f0 + f1) // 2))
# v8 (aadi: study the beaver camera - one camera that never stops, fast moves on the beats, then settles): where two neighbouring
# shots are on the same side of the water (both above, or both through the glass), the cut becomes a fast camera move over the
# last 11 frames of the outgoing shot (ease in-out). Only cuts that cross the surface stay hard cuts (post.py smears those as whips).
# v9 (aadi #3: "I want the camera to follow, not transition and start the next scene"): ONE continuous camera. Every shot change
# is a follow move: over 0.8 s around the change point the camera glides from where the outgoing framing is to where the incoming
# one is, while both keep tracking their subjects; it crosses the water surface when it has to (the water is no longer cut).
FOLLOW = 12                                                          # frames each side of the change point
C0 = dict(CAMF)
for k in range(1, len(SHOTREC)):
    a_, b_ = SHOTREC[k - 1], SHOTREC[k]; c = b_['f0']
    if b_['name'] == 'barrel of a gun': continue                      # same cutaway camera on both sides
    lo = max(a_['f0'] + 2, c - FOLLOW); hi = min(b_['f1'] - 2, c + FOLLOW); b_['travel_in'] = True
    for f in range(lo, hi + 1):
        A = C0[min(f, c - 1)]; B = C0[max(f, c)]; w = ease((f - lo) / max(1, hi - lo))
        CAMF[f] = (A[0].lerp(B[0], w), A[1].lerp(B[1], w), A[2] * (B[2] / A[2]) ** w)
# v9 (v009c f1 vs f2360): autoframe/breathe moved the last shot off the opening frame. The last 1.2 s land EXACTLY on frame 1's camera.
_E = SHOTREC[-1]; _a = max(_E['f0'], N - 36); _A = CAMF[_a]; _F1 = CAMF[1]
for f in range(_a, N + 1):
    w = ease((f - _a) / max(1, N - 6 - _a)) if f < N - 6 else 1.0
    CAMF[f] = (_A[0].lerp(_F1[0], w), _A[1].lerp(_F1[1], w), _A[2] + (_F1[2] - _A[2]) * w)
for f in range(1, N + 1):
    loc, tgt, lens = CAMF[f]
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)
for ad in (cam.animation_data, cam.data.animation_data):
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
print('ANIMATION + CAMERAS %.1f s' % (time.time() - T0), flush=True)

# ------------------------------------------------------------------------------------------------ v9: clear line of sight
# The v009c test frames had bank/edge mangrove roots and trunks filling the frame in front of the subject (montage hits, "slips in under
# the leaves", "anything above her"). Ray-cast from the camera to every subject in view, and fill the frame near the lens; any bank/edge
# tree part that blocks is removed for the whole film (no popping). A blocking trunk takes its whole tree with it (no floating canopy).
from mathutils.bvhtree import BVHTree
import numpy as _np
T_LOS = time.time()
_cand = [o for o in sc.objects if o.type == 'MESH' and o.get('kind') == 'set' and '_' in o.name and o.name.split('_')[0][-1:].isdigit() and o.name.split('_')[0].rstrip('0123456789') in ('bank', 'edge')
         or (o.name.startswith('hero_') and o.name.split('_')[1].split('.')[0] in ('root', 'root2', 'aerial'))]   # tree parts only (bank12_root), never the 'bank' ground
_V, _P, _own = [], [], []
for oi, o in enumerate(_cand):
    mw = o.matrix_world; base = len(_V); _V += [mw @ v.co for v in o.data.vertices]
    for pg in o.data.polygons: _P.append([base + i for i in pg.vertices]); _own.append(oi)
_bvh = BVHTree.FromPolygons(_V, _P); del _V, _P
_kill = set()
def _cast(a, b, stop=0.92):
    d = b - a; L_ = d.length
    if L_ < 1e-4: return
    d /= L_; o_ = a.copy(); left = L_ * stop
    for _ in range(10):
        hit = _bvh.ray_cast(o_, d, left)
        if hit[0] is None: return
        _kill.add(_own[hit[2]]); step = (hit[0] - o_).length + 0.004; o_ = hit[0] + d * 0.004; left -= step
        if left <= 0: return
_shot_of = {}
for s_ in SHOTREC:
    for f in range(s_['f0'], s_['f1'] + 1): _shot_of[f] = s_['name']
for f in range(1, N + 1, 2):
    loc, tgt, lens = CAMF[f]; cam.data.lens = lens
    q_ = (tgt - loc).to_track_quat('-Z', 'Y'); cam.matrix_world = Matrix.LocRotScale(loc, q_, Vector((1, 1, 1)))
    subs = [eye(f), fly_head(f), jet_tip(f)]
    nm = _shot_of.get(f, '')
    if nm == 'the sniper is a fish': subs += [Vector(m[1]) for m in MPREY] + [eye(f).lerp(Vector(m[1]), k_ / 4) for m in MPREY for k_ in (1, 2, 3)]
    jt_ = jet_tip(f)
    if jt_ is not None: subs += [mouth(f).lerp(jt_, k_ / 4) for k_ in (1, 2, 3)]
    if nm == 'anything above her': subs += [Vector(mg.location), Vector((0.05, 0.35, LEVEL + 0.16)), HA + Vector((0, 0, -0.09))]
    dsub = []
    for p_ in subs:
        if p_ is None: continue
        c = w2c(sc, cam, p_)
        if not (c.z > 0 and -0.05 < c.x < 1.05 and -0.05 < c.y < 1.05): continue
        dsub.append((p_ - loc).length)
        side = (p_ - loc).cross(Vector((0, 0, 1)))
        side = side.normalized() * 0.03 if side.length > 1e-6 else Vector((0.03, 0, 0))
        for off in (Vector((0, 0, 0)), side, -side, Vector((0, 0, 0.03)), Vector((0, 0, -0.03))): _cast(loc, p_ + off)
    fw_ = q_ @ Vector((0, 0, -1)); rt_ = q_ @ Vector((1, 0, 0)); up_ = q_ @ Vector((0, 1, 0))
    hh = 0.5 * cam.data.sensor_width / lens; hw = hh * WPX / HPX           # portrait: the sensor width spans the 1920 px height
    if dsub:                                                          # the middle of the frame in front of the nearest subject stays open
        reach = min(max(dsub) + 0.10, 1.2)                           # v9 (film_f f47/65): a root just past the prey still crossed its jet
        for gx in (-0.6, -0.3, 0.0, 0.3, 0.6):
            for gy in (-0.7, -0.35, 0.0, 0.35, 0.7):
                dv_ = (fw_ + rt_ * gx * hw + up_ * gy * hh).normalized(); _cast(loc, loc + dv_ * reach, stop=1.0)
    for gx in (-0.8, -0.4, 0.0, 0.4, 0.8):                            # nothing big right in front of the lens
        for gy in (-0.85, -0.5, -0.15, 0.2, 0.55, 0.85):
            _cast(loc, loc + (fw_ + rt_ * gx * hw + up_ * gy * hh) * 0.16, stop=1.0)
_trees = {_cand[i].name.split('_')[0] for i in _kill if _cand[i].name.split('_')[1].split('.')[0] in ('trunk', 'trunkfoot', 'leader')}
_gone = [o for o in _cand if o.name.split('_')[0] in _trees] + [_cand[i] for i in _kill if _cand[i].name.split('_')[0] not in _trees]
print('LINE OF SIGHT: removed %d trees + %d single parts (%d objects) in %.1f s: %s' % (len(_trees), len(_kill), len(_gone), time.time() - T_LOS, sorted(_trees)), flush=True)
for o in _gone: bpy.data.objects.remove(o)
del _bvh

# ------------------------------------------------------------------------------------------------ 2D anchors per frame (for labels)
AN = {}
for f in range(1, N + 1):
    loc, tgt, lens = CAMF[f]; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.matrix_world = Matrix.LocRotScale(loc, cam.rotation_euler.to_quaternion(), Vector((1, 1, 1)))
    pts = dict(fish_eye=eye(f), fish_mouth=mouth(f), fly_head=fly_head(f), surface=Vector((eye(f).x, eye(f).y, LEVEL)))
    jt = jet_tip(f)
    if jt is not None: pts['jet_tip'] = jt
    rec = {}
    for k, p in pts.items():
        c = w2c(sc, cam, p)
        if c.z > 0: rec[k] = [round(c.x * WPX), round((1 - c.y) * HPX)]
    AN[str(f)] = rec
json.dump(AN, open(os.path.join(OUT, 'anchors.json'), 'w'))

# ------------------------------------------------------------------------------------------------ tags for the checks, ink widths, save
sc['front_y'] = FRONT
BEATS = [dict(actor='fish_rig', action=s['name'], f0=s['f0'], f1=s['f1'], subject=True, camera='cam') for s in SHOTREC]
sc['beats'] = json.dumps(BEATS); sc.frame_start, sc.frame_end = 1, N
kf = sorted(set(range(1, N + 1, 2)) | set(CUTS[:-1]) | {c - 1 for c in CUTS[1:]})
# v9: the dense forest has thousands of inked set pieces; keying each per frame took 30+ min. Characters and props are still keyed
# per frame; static set pieces get ONE ink width each, from how near the camera comes to them over the film (bold black lines, aadi).
_ink_dyn = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers and o.get('kind') != 'set']
# v9: take the static set out of the scene evaluation while stepping frames (frame_set re-evaluated the whole forest each frame: 30 min)
_setoff = [o for o in sc.objects if o.get('kind') == 'set' and not o.hide_viewport]
for o in _setoff: o.hide_viewport = True
key_outlines([f for f in kf if 1 <= f <= N], px=3.6, only=_ink_dyn)
for o in _setoff: o.hide_viewport = False
_cams = [(CAMF[f][0], CAMF[f][2]) for f in range(1, N + 1, 10)]; _sw = cam.data.sensor_width; _rx = max(sc.render.resolution_x, sc.render.resolution_y)
for o in sc.objects:
    if o.type != 'MESH' or 'ink' not in o.modifiers or o.get('kind') != 'set': continue
    Wb = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = Vector([min(v[i] for v in Wb) for i in range(3)]); hi = Vector([max(v[i] for v in Wb) for i in range(3)])
    ws = []
    for cw, ln in _cams:
        q = Vector([min(max(cw[i], lo[i]), hi[i]) for i in range(3)]); d = max((q - cw).length, 0.15); ws.append(2.0 * d * _sw / ln / _rx)   # v9 notes #1: a thin black edge only
    ws.sort(); w = ws[len(ws) // 5]                                    # sized for its nearer appearances
    o.modifiers['ink'].thickness = w / max(max(o.matrix_world.to_scale()), 1e-6)
# v9: render cost (each laptop job needed ~7 GB): join the static set into a few meshes now that per-object work is done
if os.environ.get('MERGE_SET', '1') != '0':
    import merge_set; merge_set.merge_static_set(log=lambda *x: print(*x, flush=True))
json.dump(dict(fps=FPS, vo_end=VO_END, frames=N, shots=SHOTREC), open(os.path.join(OUT, 'film_meta.json'), 'w'), indent=1)
json.dump(SFX, open(os.path.join(OUT, 'sfx_events.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %d frames %d shots %.1f s' % (N, len(SHOTS), time.time() - T0))
