"""Pistol shrimp, beaver look: MOTION TEST = hook, VO 0.0-20.6 s ("If a pistol shrimp digs..." to "That's the lookout").
ONE continuous camera (outlier rules OUT7-OUT9): one shot per clause, 0.6 s eased glides peaking on the clause's first word,
~12% push-in + small sideways drift inside every shot, near-level cutaway alternated with a high 3/4 overhead.
   blender -b --factory-startup --python motion.py -- OUT [res=540] [samples=8] [frames=a-b] [step=n]
Writes f_XXXX.png + f_XXXX.json (2D label anchors, pov flag) for post_motion.py."""
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector as V
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a)
bpy.ops.wm.read_factory_settings(use_empty=True)
import base as B, psdio as D, lib3, common
from bpy_extras.object_utils import world_to_camera_view

FPS = 30; T_END = 20.6
def F(t): return int(round(1 + t * FPS))
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return sm((t - a) / (b - a))

sc, cam = B.setup(int(OPT.get('res', 540)), int(OPT.get('samples', 8)))
sc.frame_start = 1; sc.frame_end = F(T_END)
D.build(fast=tuple('dig%d' % i for i in range(len(D.STAGE_K))) + ('room0', 'room1', 'room2', 'home'))
C = B.load_cast(); S, G, WS, WG = C['S'], C['G'], C['ws'], C['wg']
rig = B.rig
CS, GS = B.CS, B.GS

# ------------------------------------------------------------------ burrow stages (dig as she goes)
DIG_T = 2.4                                      # tunnel reaches its end; then she scoops out the chamber until 3.2
STAGES = [(DIG_T * i / len(D.STAGE_K), 'dig%d' % i) for i in range(len(D.STAGE_K))] + [(2.45, 'room0'), (2.7, 'room1'), (2.95, 'room2'), (3.2, 'home')]
def dig_k(t):
    """burrow progress (fraction of T_HOME) shown at time t: the current stage, never ahead of it"""
    i = min(len(D.STAGE_K) - 1, int(t / DIG_T * len(D.STAGE_K))) if t < DIG_T else len(D.STAGE_K) - 1
    return D.STAGE_K[i]
for o in D.H['soil'].values(): o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
for i, (t, n) in enumerate(STAGES):
    o = D.H['soil'][n]; o.hide_render = False; o.keyframe_insert('hide_render', frame=F(t))
    if i + 1 < len(STAGES): o.hide_render = True; o.keyframe_insert('hide_render', frame=F(STAGES[i + 1][0]))

# ------------------------------------------------------------------ her path: tunnel floor, door -> chamber
FP = D.floor_path(D.T_HOME)                     # door (top) .. tunnel end
CUM = [0.0]
for a, b in zip(FP[:-1], FP[1:]): CUM.append(CUM[-1] + (b - a).length)
LEN = CUM[-1]
def at(s):
    s = max(0.0, min(LEN, s))
    for i in range(len(FP) - 1):
        if CUM[i + 1] >= s:
            k = (s - CUM[i]) / max(1e-6, CUM[i + 1] - CUM[i]); p = FP[i].lerp(FP[i + 1], k); d = (FP[i + 1] - FP[i]).normalized(); return p, d
    return FP[-1], (FP[-1] - FP[-2]).normalized()
RX = D.R_HOME[0][0]
HEAD = 2.0 * CS                                  # root -> eyes
FRONT = 4.6 * CS                                 # root -> big claw tip (the claw is huge: 0.46 m ahead of her root)
UP = 0.62 * CS                                   # root above the floor
S_DOOR = next(CUM[i] for i in range(len(FP)) if FP[i].z < -0.02) + HEAD + 0.03   # eyes just inside the door, claws out

def place_shrimp(p, d, facing=1, roll=0.0, bob=0.0):
    """root on the floor point p, heading d (x/z), facing +1 = toward d"""
    if facing < 0: d = -d
    yaw = 0.0 if d.x >= 0 else math.pi
    pitch = math.atan2(d.z, abs(d.x))
    WS.location = (p.x, D.Y_IN, p.z + UP + bob)
    WS.rotation_euler = (roll, -pitch, yaw)

def shrimp_state(t):
    """returns (pos, dir, facing, pose dict)"""
    dig = math.sin(t * 2 * math.pi * 3.2)
    if t < DIG_T:                                 # digging down the tunnel: claw tips stay inside the dug slot (cap = 0.6 R past its end)
        p, d = at(dig_k(t) * LEN + 0.55 * D.TR - FRONT)
        return p, d, 1, dict(arm=(20 + 22 * dig, 8), sarm=(20 - 22 * dig, -8), legs=t * 9, ant='fold', claw=8), 0.006 * abs(dig)
    if t < 3.2:                                   # scoops the chamber out ahead of her, still at the tunnel end
        p, d = at(LEN + 0.55 * D.TR - FRONT)
        return p, d, 1, dict(arm=(20 + 26 * dig, 14), sarm=(20 - 26 * dig, -14), legs=t * 9, ant='fold', claw=8), 0.006 * abs(dig)
    if t < 4.4:                                   # walks into the chamber, settles in the middle
        k = seg(t, 3.2, 4.2); x = lerp(at(LEN + 0.55 * D.TR - FRONT)[0].x, RX - 0.25, k)
        p = V((x, D.Y_IN, D.room_floor(D.R_HOME, x, 0.0))); return p, V((1, 0, 0)), 1, dict(arm=(10, 6), sarm=(10, -6), legs=t * 7 * (1 - k), ant=(20 * math.sin(t * 5), 8), claw=5), 0.0
    if t < 5.5:                                   # "she can barely see": feelers sweep, claws feel the air
        x = RX - 0.25; p = V((x, D.Y_IN, D.room_floor(D.R_HOME, x, 0.0)))
        return p, V((1, 0, 0)), 1, dict(arm=(18 + 8 * math.sin(t * 6), 10), sarm=(14, -6), legs=0, ant=(35 * math.sin(t * 4.2), 12 * math.sin(t * 3)), claw=20), 0.0
    if t < 6.1:                                   # turns round in the chamber (roomy) to face the tunnel
        x = RX - 0.25 + 0.2 * seg(t, 5.5, 6.1); p = V((x, D.Y_IN, D.room_floor(D.R_HOME, x, 0.0)))
        return p, V((1, 0, 0)), ('turn', seg(t, 5.5, 6.1)), dict(arm=(10, 6), sarm=(10, -6), legs=t * 8, ant=(10, 6), claw=5), 0.0
    # walks up the tunnel to the door, then waits in the doorway with her head out
    k = seg(t, 6.1, 7.6); s = lerp(LEN, S_DOOR, k); p, d = at(s)
    walking = 6.1 <= t <= 7.6
    out = dict(arm=(14, 8), sarm=(12, -6), legs=t * 8 if walking else 0, ant='fold' if t < 7.4 else (18 * math.sin(t * 3.5), 10), claw=5)
    if 14.9 <= t < 15.8:                          # shoves a claw-load of sand out of the door, past the goby
        u = seg(t, 14.9, 15.35) - seg(t, 15.35, 15.8); out.update(arm=(10 + 40 * u, 4), sarm=(10 + 40 * u, -4)); s = S_DOOR - 0.06 * u
        p, d = at(s)
    return p, d, -1, out, 0.0

def pose_shrimp(t):
    p, d, facing, P, bob = shrimp_state(t)
    if isinstance(facing, tuple):                 # turning round: yaw 0 -> pi through facing AWAY (deep chamber), never at the face
        u = facing[1]; place_shrimp(p, V((1, 0, 0)), 1, bob=bob)
        WS.location.y = D.Y_IN + 0.3 * math.sin(u * math.pi); WS.rotation_euler = (0, 0, math.pi * u)
    else:
        place_shrimp(p, d, facing, bob=bob)
    if 7.8 <= t < 9.9: WS.location = (0.0, D.Y_IN, -5.0)     # her POV: keep her own feelers out of the shot
    ant = P['ant']
    rig.shrimp_pose(S, claw=P['claw'], arm=P['arm'], sarm=P['sarm'], legs=P['legs'], ant=None if ant == 'fold' else ant, leftbig=False)
    for a in S['ant']:                            # in the slot the long feelers sweep up and back over her (never into the walls)
        sgn = 1 if a.name.endswith('ant1') else -1
        if ant == 'fold': a.rotation_euler = (0, math.radians(-165), 0)
        elif a is S['ant'][0]: a.rotation_euler = (0, 0, 0)

# ------------------------------------------------------------------ goby: swims in, settles on the door rim, watches
DOORPOS = V((-0.42, D.Y_IN, 0.0))
def goby_state(t):
    """(pos, yaw, pitch, bend deg)"""
    if t < 12.6: return None
    if t < 14.6:                                  # swims in from the left over the seagrass, glides down to the door
        k = seg(t, 12.6, 14.6); a = V((-2.6, D.FY + 0.7, 0.75)); b = DOORPOS
        p = a.lerp(b, k) + V((0, 0, 0.12 * math.sin(k * math.pi)))
        return p, 0.0, -0.25 * (1 - abs(1 - 2 * k)), 16 * math.sin(t * 2 * math.pi * 2.2) * (1 - k * 0.7)
    if t < 15.8: return DOORPOS, math.radians(180), 0.0, 4 * math.sin(t * 6) + (10 if 15.1 < t < 15.6 else 0)   # turned to face out, sand hits his tail: flinch
    if t < 17.2:                                  # sharp eyes: glances one way, then the other
        u = seg(t, 15.9, 16.3) - seg(t, 16.6, 17.0); return DOORPOS, math.radians(180), 0.0, 14 * u - 6 * seg(t, 16.6, 17.1)
    look = 12 * math.sin((t - 17.2) * 1.6)        # watching the reef all day: slow head turns following passing fish
    return DOORPOS, math.radians(180), 0.0, look

def pose_goby(t):
    st = goby_state(t)
    if st is None:
        WG.location = (-6, D.FY + 0.7, 0.8); rig.goby_bend(G, 0); return
    p, yaw, pitch, bend = st
    WG.location = (p.x, p.y, p.z + 1.33 * GS); WG.rotation_euler = (0, pitch, yaw); rig.goby_bend(G, bend)

# ------------------------------------------------------------------ "anything hungry": a big dark shadow slides over the sand to her door
SH = common.prim('uv_sphere', 'hungry_shadow', (0, 0, 0.012), (0.9, 0.38, 0.01), bpy.data.materials.new('shadowmat'), segments=24, ring_count=8)
m = SH.data.materials[0]; m.use_nodes = True; N = m.node_tree.nodes
for x in list(N): N.remove(x)
o_ = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.02, 0.06, 0.08, 1)
mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.42
m.node_tree.links.new(tr.outputs[0], mx.inputs[1]); m.node_tree.links.new(em.outputs[0], mx.inputs[2]); m.node_tree.links.new(mx.outputs[0], o_.inputs[0])
m.blend_method = 'BLEND'; m.surface_render_method = 'BLENDED'; SH.visible_shadow = False
def pose_shadow(t):
    k = seg(t, 9.9, 12.3); k2 = seg(t, 12.4, 13.6)
    SH.location = V((-3.4, D.FY + 1.6, 0.03)).lerp(V((-0.55, D.FY + 0.35, 0.03)), k).lerp(V((-3.6, D.FY + 2.6, 0.03)), k2)
    SH.rotation_euler = (0, 0, math.radians(-22 + 40 * k2))
    SH.hide_render = not (9.9 <= t < 13.6)

# ------------------------------------------------------------------ small reef fish passing behind (the goby watches them)
FISH = []
for i, (col, y, z, t0, sp) in enumerate([('#4aa3ff', D.FY + 1.6, 0.55, 17.0, 0.9), ('#ff8a3d', D.FY + 2.2, 0.8, 17.6, 0.7), ('#4aa3ff', D.FY + 1.9, 0.4, 18.3, 1.0)]):
    f = common.prim('uv_sphere', 'reeffish', (0, 0, 0), (0.09, 0.035, 0.05), lib3.toon('fish' + col, col), segments=16, ring_count=8); lib3.outline(f, 0.004)
    tl = common.prim('cone', 'reeffish_tail', (-0.1, 0, 0), (0.04, 0.012, 0.035), lib3.toon('fish' + col, col), rot=(0, math.pi / 2, 0), vertices=8); tl.parent = f
    FISH.append((f, y, z, t0, sp))
def pose_fish(t):
    for f, y, z, t0, sp in FISH:
        x = -2.4 + (t - t0) * sp; f.location = (x, y, z + 0.03 * math.sin(t * 3 + y)); f.rotation_euler = (0, 0, 0.12 * math.sin(t * 9))
        f.hide_render = not (t0 <= t <= t0 + 5.0)
        for c in f.children: c.hide_render = f.hide_render

# ------------------------------------------------------------------ sand grains: kicked back up the tunnel while she digs, shoved out at 14.9
rnd = random.Random(3); GR = []
SANDM = [lib3.toon('grain_a', '#c9a26b'), lib3.toon('grain_b', '#e0c08a'), lib3.toon('grain_c', '#b8915d')]
def grain(): g = common.prim('ico_sphere', 'grain', (0, -5, 0), (0.011,) * 3, rnd.choice(SANDM), subdivisions=1); g.hide_render = True; return g
EMIT = []
for i in range(46):
    t0 = rnd.uniform(0.0, 3.1); EMIT.append(('dig', t0, grain(), rnd.uniform(0.18, 0.38), rnd.uniform(0.03, 0.07), rnd.uniform(-0.03, 0.03)))
for i in range(26):
    t0 = rnd.uniform(14.95, 15.45); EMIT.append(('out', t0, grain(), rnd.uniform(0.25, 0.6), rnd.uniform(0.08, 0.2), rnd.uniform(-0.05, 0.08)))
def grain_key(f, t):
    for kind, t0, g, dist, h, dy in EMIT:
        dur = 0.45; u = (t - t0) / dur; vis = 0 <= u <= 1
        if vis:
            if kind == 'dig':
                e = (dig_k(t0) if t0 < DIG_T else 1.0) * LEN; p, d = at(max(0.0, e - 0.05)); a = p + V((0, 0, 0.02))
                q, _ = at(max(0.0, e - FRONT - dist))
                pos = a.lerp(q, u) + V((0, dy, h * 4 * u * (1 - u) + 0.015))
            else:
                a = V((-0.05, D.Y_IN - 0.08, 0.03)); pos = a + V((-dist * u, dy, h * 4 * u * (1 - u) - 0.03 * u))
            g.location = pos
        g.hide_render = not vis; g.keyframe_insert('hide_render', frame=f)
        if vis: g.keyframe_insert('location', frame=f)

# ------------------------------------------------------------------ camera shots, one per clause (t = clause's first word)
def shrimp_head():
    bpy.context.view_layer.update()
    eyes = [o for o in S['objs'] if o.name.endswith('_ball')]
    return sum((o.matrix_world.translation for o in eyes), V()) / len(eyes)
def shrimp_mid(): bpy.context.view_layer.update(); return WS.matrix_world.translation.copy()
def goby_head():
    bpy.context.view_layer.update(); return WG.matrix_world @ V((3.0, 0, 0.6))
DOOR = V((0.0, D.FY, 0.0))
# (t, target fn, az, el, dist, lens)  az 0 = straight at the cut face, el = degrees looking down
SHOTS = [
    (0.0,   lambda: shrimp_mid() + V((0.02, 0, 0.05)), -8, 6, 1.25, 30),          # If a pistol shrimp digs a burrow in the sand
    (2.67,  lambda: V((0.75, D.FY, -0.3)), 4, 8, 2.0, 30),                       # she's already got a place to hide (door + tunnel + chamber)
    (4.50,  lambda: shrimp_mid() + V((0.12, 0, 0.03)), -10, 5, 1.3, 30),                              # but she can barely see
    (6.07,  lambda: shrimp_mid() + V((0, 0, 0.03)), -14, 6, 1.15, 30),            # her tiny eyes (follows her up the tunnel)
    (7.59,  lambda: V((-0.9, D.FY + 1.8, 0.5)), 30, -8, 1.85, 30),                # ... the world hundreds of times blurrier (her POV out of the door)
    (10.02, lambda: V((-0.35, D.FY + 0.25, 0.0)), 22, 47, 2.6, 30),                # anything hungry could slide right up to her door (high 3/4)
    (12.71, lambda: (goby_head() if goby_state(T['t']) else DOOR) * 0.6 + DOOR * 0.4, -18, 12, 1.9, 30),   # so she lets a goby fish move in
    (14.89, lambda: V((-0.15, D.FY, 0.04)), -6, 10, 1.05, 30),                     # he doesn't dig
    (15.81, lambda: goby_head(), 30, 6, 0.6, 30),                                  # but he has sharp eyes
    (17.25, lambda: V((-0.35, D.FY + 0.3, 0.15)), 10, 18, 1.7, 30),                # and he sits at the door all day, watching
    (19.71, lambda: goby_head() + V((0.05, 0, -0.03)), 0, 9, 0.85, 30),            # That's the lookout.
]
T = {'t': 0.0}
GL = 0.3                                          # half glide (0.6 s total, fastest on the first word)
def shot_params(i, t):
    s = SHOTS[i]; t0 = s[0]; t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T_END
    u = max(0.0, min(1.0, (t - t0) / max(0.1, t1 - t0)))
    tgt = s[1](); side = 1 if i % 2 == 0 else -1
    return dict(tgt=V(tgt), az=s[2] + side * 2.2 * (u - 0.5), el=s[3], dist=s[4] * (1.06 - 0.12 * sm(u)), lens=s[5])
def cam_at(t):
    T['t'] = t
    i = max(k for k, s in enumerate(SHOTS) if s[0] - GL <= t or k == 0)
    P = shot_params(i, max(t, SHOTS[i][0]))
    if i > 0 and t < SHOTS[i][0] + GL:            # glide from the previous shot's state at this moment
        Q = shot_params(i - 1, t); k = sm((t - (SHOTS[i][0] - GL)) / (2 * GL))
        az = lerp(Q['az'], P['az'], k); el = lerp(Q['el'], P['el'], k); dist = lerp(Q['dist'], P['dist'], k) * (1 + 0.12 * math.sin(k * math.pi))
        tgt = Q['tgt'].lerp(P['tgt'], k); lens = lerp(Q['lens'], P['lens'], k); B.aim(cam, tgt, az, el, dist, lens); return i, k
    B.aim(cam, P['tgt'], P['az'], P['el'], P['dist'], P['lens']); return i, 1.0

# ------------------------------------------------------------------ bake everything per frame
f1 = F(T_END); SUN = bpy.data.objects['sun']; prev = None
for f in range(1, f1 + 1):
    t = (f - 1) / FPS; sc.frame_set(f)
    pose_shrimp(t); pose_goby(t); pose_shadow(t); pose_fish(t)
    for o in [WS, WG, SH] + [x[0] for x in FISH]:
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    SH.keyframe_insert('hide_render', frame=f)
    for x in FISH:
        x[0].keyframe_insert('hide_render', frame=f)
        for c in x[0].children: c.keyframe_insert('hide_render', frame=f)
    for k in ('dactyl', 'bigarm', 'smallarm', 'dactyl2'): S[k].keyframe_insert('rotation_euler', frame=f)
    for a in S['ant']: a.keyframe_insert('rotation_euler', frame=f)
    for l in S['legs']: l.keyframe_insert('rotation_euler', frame=f)
    for mm in G['bend']: mm.keyframe_insert('angle', frame=f)
    grain_key(f, t)
    # "all day": the sun swings across while he watches (shadows move)
    SUN.rotation_euler = (math.radians(38 + 14 * seg(t, 17.3, 19.6)), math.radians(-12), math.radians(-25 + 70 * seg(t, 17.3, 19.6))); SUN.keyframe_insert('rotation_euler', frame=f)
    bpy.context.view_layer.update()
    cam_at(t)
    if prev is not None: r = cam.rotation_euler.copy(); r.make_compatible(prev); cam.rotation_euler = r
    prev = cam.rotation_euler.copy()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path == 'hide_render':
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
lib3.key_outlines(range(1, f1 + 1, 3), px=2.4)

# ------------------------------------------------------------------ render
LABELS = [(6.07, 7.55, 'TINY EYES', shrimp_head), (19.71, T_END, 'THE LOOKOUT', goby_head), (13.9, 14.85, 'GOBY', goby_head)]
POV = (7.59, 10.0)
fr = OPT.get('frames'); step = int(OPT.get('step', 1))
a, b = (map(int, fr.split('-')) if fr else (1, f1))
LIST = [int(x) for x in OPT['list'].split(',')] if 'list' in OPT else None
if OPT.get('blend'): bpy.ops.wm.save_as_mainfile(filepath=OPT['blend'])
for f in (LIST or range(a, min(b, f1) + 1, step)):
    p = os.path.join(OUT, 'f_%04d.png' % f)
    if os.path.exists(p) and 'force' not in OPT: continue
    sc.frame_set(f); bpy.context.view_layer.update(); t = (f - 1) / FPS
    labs = []
    for t0, t1, text, fn in LABELS:
        if t0 <= t < t1:
            c = world_to_camera_view(sc, cam, fn()); labs.append((text, (round(c.x, 4), round(1 - c.y, 4)), round(t - t0, 3)))
    sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    json.dump(dict(f=f, t=round(t, 3), labels=labs, pov=POV[0] <= t < POV[1]), open(p[:-4] + '.json', 'w'))
    print('FRAME', f, flush=True)
