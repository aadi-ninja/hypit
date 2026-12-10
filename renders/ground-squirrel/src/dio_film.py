# Ground squirrel vs rattlesnake, ANIMATIC v4: rebuilt like the beaver + prairie dog outliers (aadi 10 Dec 3:19 AM IST).
#   blender -b --factory-startup --python dio_film.py -- OUT [res=540] [samples=4] [fps=24] [frames=a-b] [stills=1] [dry=1]
# One cutaway diorama (gsdio.py): surface + burrow in the same frame, one continuous camera (prairie P/FOLLOW poses,
# 30 mm, push + orbit drift in every beat, glides peaking on each clause's first word), every verb acted on its word,
# the burrow grows step by step as she digs, the snake is always doing something, the family reacts.
# Writes OUT/frames/f_#####.png and OUT/meta/f_#####.json (beat, labels/bubbles/rulers on screen, cues, subject boxes).
import bpy, sys, os, math, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]
OPT = dict(a.split('=') for a in argv[1:] if '=' in a)
RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 4)); FPS = int(OPT.get('fps', 24))
os.makedirs(OUT + '/frames', exist_ok=True); os.makedirs(OUT + '/meta', exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import gsdio, common, sky, toon2, squirrel, snake, rigs
sc = bpy.context.scene; sc.render.fps = FPS
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6; sc.eevee.taa_render_samples = SAMPLES
sc.render.resolution_x = RES; sc.render.resolution_y = RES * 16 // 9; sc.render.image_settings.file_format = 'PNG'
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(45), math.radians(15), math.radians(-35)); sc.collection.objects.link(so)
sky.build('world')
T0 = time.time()
H = gsdio.build(fast=OPT.get('fast') == '1'); print('SET built %.1f s' % (time.time() - T0), flush=True)
FY = gsdio.FY; Y = gsdio.Y_IN; SQ = 0.30; PUP = 0.165; SNS = float(OPT.get('sns', 1.3))
def V(*a): return Vector(a)
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def seg(T, t0, t1): return max(0.0, min(1.0, (T - t0) / max(1e-6, t1 - t0)))

# ---------------- cast ----------------
cast = bpy.data.collections.new('cast'); sc.collection.children.link(cast)
def L_sq(name):
    s = squirrel.load(name, cast); rigs.sq_setup(s); return s
hero = L_sq('hero'); pups = [L_sq('pup%d' % i) for i in range(3)]; nbs = [L_sq('nb%d' % i) for i in range(3)]
sn = snake.load('sn', cast, clip='06_Coiled_Rest'); rigs.sn_setup(sn)
SNL = sn['s_rest'][-1] * SNS                                # snake length (m)
def add_heat(sq):
    m = sq['tail'].data.materials[0]; nt = m.node_tree; em = [n for n in nt.nodes if n.type == 'EMISSION'][0]
    src = em.inputs[0].links[0].from_socket
    v = nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 0.0
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(v.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6])
    mx.inputs[7].default_value = (1.0, 0.16, 0.02, 1); nt.links.new(mx.outputs[2], em.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; nt.links.new(v.outputs[0], st.inputs[0]); st.inputs[1].default_value = 0.8; st.inputs[2].default_value = 1.0
    nt.links.new(st.outputs[0], em.inputs[1]); return v
HEAT = add_heat(hero)
# shed skin: a pale copy of the snake body in a lazy S (dragged in, chewed to pieces)
def make_skin():
    tr = rigs.Track([V(1.6, 0.4, 0.0), V(0.6, 0.4, 0.0)]); rigs.sn_follow(sn, tr, 0.9, amp=0.05, lam=0.45, scale=SNS * 0.8)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = sn['body'].evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); me.transform(sn['body'].matrix_world); o = bpy.data.objects.new('skin', me); cast.objects.link(o)
    me.materials.clear(); me.materials.append(common.toon('skinmat', '#e4dcc4'))
    for p in me.polygons: p.use_smooth = True
    cen = sum((v.co for v in me.vertices), Vector()) / len(me.vertices); me.transform(Matrix.Translation(-cen)); return o
skin = make_skin()
def pool(name, n, hexcol, r):
    out = []; m = common.toon(name + 'm', hexcol)
    for i in range(n):
        o = common.prim('ico_sphere', '%s%d' % (name, i), (0, 0, 0), (r, r, r), m, subdivisions=1); cast.objects.link(o)
        o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); o.location = (0, 0, -50)   # radius baked in the mesh: scale 0..1 = size
        for c in list(o.users_collection):
            if c != cast: c.objects.unlink(o)
        out.append(o)
    return out
DEB = pool('deb', 30, '#8e5d3a', 0.016)
SCENT = pool('scent', 12, '#b9d77a', 0.055)
VEN = pool('ven', 6, '#9b3fd0', 0.012)
SKINBITS = pool('skinbit', 6, '#e4dcc4', 0.022)
toon2.ink(cast, thickness=max(2, round(3 * RES / 1080)), crease_deg=120, name='ink_cast')
for o in DEB + SCENT + VEN + SKINBITS: o.lineart.usage = 'EXCLUDE'
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 400; cd.lens = 30
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
INK = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers]

# ---------------- paths ----------------
def tun(P, below=0.0):
    return [p for p in gsdio.floor_path(P) if p.z <= below]
def TK(pts, d0=0.0): return rigs.Track(pts, d0)
def surf(x0, x1, y=Y, z=0.0, n=8): return [V(lerp(x0, x1, k / n), y, z) for k in range(n + 1)]
P_HOME = surf(-1.2, 0.0)[:-1] + tun(gsdio.T_HOME) + [V(0.42, Y, gsdio.HOME_FLOOR), V(0.62, Y, gsdio.HOME_FLOOR)]
P_MAIN = tun(gsdio.T_MAIN) + [V(7.45, Y, gsdio.NEST_FLOOR + 0.02), V(7.9, Y, gsdio.NEST_FLOOR + 0.02)]
P_SHORT = tun(gsdio.T_SHORT)
P_BACK = [V(7.6, Y, gsdio.NEST_FLOOR + 0.02)] + tun(gsdio.T_BACK) + surf(8.8, 9.6)
P_JOIN = tun(gsdio.T_JOIN) + [V(-2.95, Y, gsdio.room_floor(gsdio.R_NB, -2.95))]
P_ESCA = tun(gsdio.T_ESC['escA'])
TR_HOME = TK(P_HOME); TR_MAIN = TK(P_MAIN); TR_SHORT = TK(P_SHORT); TR_BACK = TK(P_BACK); TR_JOIN = TK(P_JOIN); TR_ESCA = TK(P_ESCA)
def s_at_x(tr, x):
    best = (9, 0.0)
    for k in range(400):
        d = tr.L * k / 399; p, _ = tr.at(d); best = min(best, (abs(p.x - x), d))
    return best[1]
S_DOOR_MAIN = s_at_x(TR_MAIN, 0.0); S_SHORT_IN = s_at_x(TR_MAIN, 1.9); S_WALL = s_at_x(TR_MAIN, gsdio.WALL[0] - 0.1)
S_NEST = s_at_x(TR_MAIN, 7.3); S_ESC_JOIN = s_at_x(TR_MAIN, 5.22)
MZ = 0.42                                                         # mound height
MOUND_TOP = V(gsdio.MOUND_X, Y + 0.04, MZ - 0.02)
COIL = V(0.62, Y + 0.16, 0.0)                                     # coiled beside the front door (right side)
GRASS_COIL = V(1.0, Y + 0.22, 0.0)                                 # ambush spot in the tall grass

# ---------------- per-frame book-keeping ----------------
SH = {}; SHOWN = set(); DEB_ON = []
def show(objs):
    for o in objs: SHOWN.add(o.name)
def S(s, kind, t, pos, heading, scale=SQ, **kw):
    rigs.squirrel_at(s, kind, t, pos, heading, scale, **kw); show(squirrel.objects(s))
def S_track(s, kind, t, tr, d, scale=SQ, back=False, **kw):
    """squirrel on a path at arc distance d, facing along it (back=True: facing back along it)"""
    p, tg = tr.at(d); dx = -tg if back else tg
    hd = 0.0 if dx.x >= 0 else math.pi
    if abs(dx.x) < 0.25 and abs(dx.z) > 0.5: hd = 0.0 if (tg.x >= 0) != back else math.pi
    pitch = math.atan2(-dx.z, max(0.2, abs(dx.x)))
    S(s, kind, t, p, hd, scale, pitch=pitch, **kw)
PLAN = None                                                      # snake_head(T): run snake_act in plan mode (no posing)
def SN(tr, d, amp=0.035, lam=0.4, lift=0.0, up=0.0):
    if PLAN is not None: PLAN.append(tr.at(d)[0]); return
    rigs.sn_follow(sn, tr, d, amp=amp, lam=lam, scale=SNS, lift=lift); rigs.rattle(sn, up); show(snake.objects(sn))
def SN_clip(clip, t, pos, heading, speed=1.0, up=0.85):
    if PLAN is not None: PLAN.append(Vector(pos)); return
    f = sc.frame_current; rigs.sn_clip(sn, clip, f - int(t * FPS * speed), 1.0)
    snake.place(sn, pos, heading, SNS); rigs.rattle(sn, up); show(snake.objects(sn))
def debris(origin, direction, t, rate=1.8, spread=0.45, speed=1.0, n=14, g=-3.2, life=0.45, offset=0):
    origin = Vector(origin); direction = Vector(direction).normalized(); rr = random.Random(7)
    side = direction.cross(V(0, 0, 1)); side = side.normalized() if side.length > 1e-4 else V(0, 1, 0)
    for i in range(n):
        o = DEB[(offset + i) % len(DEB)]; ph = (t * rate + i / n) % 1.0; tau = ph * life
        v = direction * speed * rr.uniform(0.7, 1.2) + V(0, 0, rr.uniform(0.5, 1.2)) + side * rr.uniform(-spread, spread)
        o.location = origin + v * tau + V(0, 0, 0.5 * g * tau * tau); s = 1.0 - ph ** 3; o.scale = (s, s, s); DEB_ON.append(o.name)
def label(text, pos, t_in=0.0, kind='label'):
    SH.setdefault("labels", []).append((text, pos if isinstance(pos, str) else Vector(pos), t_in, kind))
def bubble(text, pos, t_in=0.0): label(text, pos, t_in, 'bubble')
def cue(name): SH.setdefault('cues', []).append(name)

# ---------------- the story: world state by time ----------------
DIG_MAIN = [8.45, 8.85, 9.25, 9.65, 10.05, 10.45]           # 6 dig bursts down the main tunnel (one per placement + SFX)
def soil_state(T):
    if T < 0.35: return 'none'
    if T < 0.8: return 'home0'
    if T < 1.25: return 'home1'
    if T < 1.7: return 'home2'
    if T < DIG_MAIN[0]: return 'home'
    for i in range(5, -1, -1):
        if T >= DIG_MAIN[i]: break
    if T < 11.7: return 'dig%d' % i
    if T < 20.9: return 'deep'
    if T < 21.25: return 'short0'
    if T < 21.6: return 'short1'
    if T < 30.0: return 'short'
    if T < 30.5: return 'back0'
    if T < 31.0: return 'back1'
    if T < 83.1: return 'back'
    if T < 83.6: return 'esc0'
    if T < 98.4: return 'esc'
    if T < 98.9: return 'join0'
    if T < 99.4: return 'join1'
    return 'join'
MOUND_STEPS = [43.75, 44.35, 44.95, 45.5, 46.05]             # each placement visibly grows the mound
def world(T):
    loop = T >= 130.2
    soil = soil_state(T) if not loop else 'none'
    m = 0.0
    for i, t0 in enumerate(MOUND_STEPS):
        if T >= t0: m = 0.2 + 0.8 * (i + ease((T - t0) / 0.25)) / len(MOUND_STEPS)
    if loop: m = 0.0
    wall = 0.0 if T < 23.2 else (ease((T - 23.2) / 0.3) * 0.5 + 0.5 * ease((T - 24.0) / 0.4) if T < 27.8 else max(0.0, 1 - (T - 27.8) / 0.5))
    plug = 0.0 if T < 123.8 or loop else ease((T - 123.8) / 0.9)
    esc = 0
    for n, t0 in ((5, 84.56), (10, 84.8), (20, 85.24)):
        if T >= t0 and not loop: esc = n
    gsdio.state(soil, mound=m, plug=plug, wall=wall, esc=esc, nest=T >= 11.9 and not loop,
                ruler=9.3 <= T < 10.45, lenbar=10.45 <= T < 11.8)
    # sky: day, a dusk for the snake's hopeless moment, back to day for the win
    k = 0.0
    if 106.6 <= T < 121.8: k = ease((T - 106.6) / 1.6)
    elif 121.8 <= T < 124.5: k = 1 - ease((T - 121.8) / 1.6)
    if k > 0: sky.set_state('day', to='dusk', k=0.75 * k)
    else: sky.set_state('day')
    sun.energy = 3.5 * (1 - 0.35 * k)
    HEAT.outputs[0].default_value = 0.0 if T < 51.3 or T > 56.5 else ease((T - 51.3) / 0.6) * (1 - ease((T - 56.0) / 0.5))

# ---------------- actors (each a function of global time T) ----------------
def dig_front(T):
    """distance along the main tunnel the hero has dug to: each dig burst opens the next stretch of soil and she
    scurries into it over 0.3 s (no jumps), then digs on at the new front"""
    K = (0.15, 0.3, 0.45, 0.6, 0.75, 0.9); k = 0.0
    for i, t0 in enumerate(DIG_MAIN):
        if T >= t0: k = (K[i - 1] if i else 0.12) + (K[i] - (K[i - 1] if i else 0.12)) * ease((T - t0) / 0.3)
    if T >= 11.7: k = 0.9 + 0.1 * ease((T - 11.7) / 0.3)
    return k
def hero_act(T):
    t = T
    if T < 1.75:                                                   # opening: digs the first hole straight down at the door
        d = lerp(1.15, TR_HOME.L * 0.55, ease(T / 1.7)); S_track(hero, 'dig', t, TR_HOME, d); p = TR_HOME.at(d)[0]
        debris(p + V(-0.05, 0, 0.08), V(-1, 0, 0.6), t, offset=0); return
    if T < 4.7:                                                    # into the new room, turns to the pups
        d = lerp(TR_HOME.L * 0.55, TR_HOME.L - 0.05, ease((T - 1.75) / 1.0))
        if T < 2.9: S_track(hero, 'walk', t, TR_HOME, d)
        else: S(hero, 'stand', t, TR_HOME.at(TR_HOME.L - 0.05)[0], math.pi * 0.85, look=0.3)
        return
    if T < 8.1:                                                    # snake comes in: she backs into the room's end, alert
        S(hero, 'alert', t, TR_HOME.at(TR_HOME.L)[0] + V(0.03, 0, 0), math.pi, look=0.2 * math.sin(T * 3)); return
    if T < 11.9:                                                   # digs the long tunnel in bursts, pups behind her
        if T < 8.45:
            d = lerp(TR_MAIN.L * 0.08, TR_MAIN.L * 0.12, seg(T, 8.1, 8.45)); S_track(hero, 'run', t, TR_MAIN, d); return
        d = TR_MAIN.L * dig_front(T) - 0.18; d = max(d, TR_MAIN.L * 0.12)
        S_track(hero, 'dig', t, TR_MAIN, d); p, tg = TR_MAIN.at(d); debris(p + tg * 0.12 + V(0, 0, 0.05), -tg + V(0, 0, 0.3), t); return
    if T < 13.6:                                                   # in the pups' room
        S(hero, 'stand', t, V(7.75, Y, gsdio.room_floor(gsdio.R_NEST, 7.75)), math.pi, look=0.2); return
    if T < 20.6:                                                   # she slipped back to the little home room near the door to guard
        S(hero, 'alert', t, TR_HOME.at(TR_HOME.L)[0], math.pi, look=-0.3 + 0.15 * math.sin(T)); return
    if T < 21.7:                                                   # digs the shortcut behind the snake
        d0 = S_SHORT_IN
        if T < 20.95: d = lerp(TR_HOME.L, TR_HOME.L, 0); S_track(hero, 'run', t, TR_MAIN, lerp(S_DOOR_MAIN + 0.6, d0, seg(T, 20.6, 20.95))); return
        k = seg(T, 20.95, 21.7) * 0.66; d = TR_SHORT.L * k; S_track(hero, 'dig', t, TR_SHORT, max(0.05, d - 0.12))
        p, tg = TR_SHORT.at(d); debris(p + V(0, 0, 0.05), -tg + V(0, 0, 0.3), t); return
    if T < 23.1:                                                   # races ahead of him through it
        d = lerp(TR_SHORT.L * 0.55, TR_SHORT.L, ease(seg(T, 21.7, 22.75)))
        if T < 22.75: S_track(hero, 'run', t, TR_SHORT, d)
        else: S_track(hero, 'run', t, TR_MAIN, lerp(s_at_x(TR_MAIN, 4.75), S_WALL + 0.16, seg(T, 22.75, 23.1)), back=True)
        return
    if T < 25.3:                                                   # packs the wall across his path (facing him)
        S_track(hero, 'pack', t, TR_MAIN, S_WALL + 0.2, back=True)
        p, _ = TR_MAIN.at(S_WALL + 0.06); debris(p + V(0, 0, 0.06), V(-1, 0, -0.2), t, rate=1.2, speed=0.4, n=6, life=0.25); return
    if T < 29.45:                                                  # runs to the pups, waits in the nest
        if T < 26.4: S_track(hero, 'run', t, TR_MAIN, lerp(S_WALL + 0.2, S_NEST, ease(seg(T, 25.3, 26.4)))); return
        S(hero, 'alert', t, V(7.6, Y, gsdio.room_floor(gsdio.R_NEST, 7.6)), math.pi, look=0.25 * math.sin(T * 2)); return
    if T < 31.2:                                                   # digs the back tunnel out of the pups' room
        k = seg(T, 29.6, 31.0); d = lerp(0.1, TR_BACK.L - 0.9, k); S_track(hero, 'dig', t, TR_BACK, d)
        p, tg = TR_BACK.at(d); debris(p + V(0, 0, 0.05), -tg + V(0, 0, 0.3), t); return
    if T < 37.0:                                                   # leads the pups out, sits in the sun by the back door
        d = lerp(TR_BACK.L - 0.9, TR_BACK.L - 0.35, ease(seg(T, 31.2, 32.0)))
        if T < 32.0: S_track(hero, 'run', t, TR_BACK, d)
        else: S(hero, 'alert', t, TR_BACK.at(TR_BACK.L - 0.35)[0], -math.pi / 2, look=0.4 * math.sin(T * 1.3))
        return
    if T < 41.6: return                                            # (inside, unseen)
    if T < 43.4:                                                   # peeks out of the front door, sees him, ducks
        up = ease(seg(T, 41.7, 42.1)) * (1 - ease(seg(T, 42.9, 43.3)))
        S(hero, 'peek', t, V(0.0, Y, -0.22 + 0.2 * up), -math.pi / 2, look=0.8); return
    if T < 46.9:                                                   # carries dirt out and kicks it onto the mound, step by step
        i = max([0] + [j for j, t0 in enumerate(MOUND_STEPS) if T >= t0 - 0.3])
        u = (T - (MOUND_STEPS[i] - 0.3)) / 0.6
        x = lerp(-0.25, gsdio.MOUND_X + 0.42, ease(min(1, u * 1.6)))
        if T < MOUND_STEPS[0] - 0.3: S(hero, 'walk', t, V(lerp(0, -0.25, seg(T, 43.4, 43.45)), Y, 0.0), math.pi); return
        S(hero, 'dig' if u > 0.55 else 'run', t, V(x, Y, 0.0), 0.0 if u > 0.55 else math.pi)
        if u > 0.55: debris(V(x - 0.08, Y, 0.05), V(-1, 0, 0.5), t, rate=2.0, speed=0.8, n=10)
        return
    if T < 48.8:                                                   # climbs the mound and stands on top
        k = ease(seg(T, 46.95, 47.8)); p = V(gsdio.MOUND_X + 0.42, Y, 0.0).lerp(MOUND_TOP, k)
        S(hero, 'run' if k < 1 else 'alert', t, p, math.pi if k < 1 else -0.4, pitch=-0.5 * (1 - k) * (k > 0)); return
    if T < 50.2: S(hero, 'alert', t, MOUND_TOP, -0.25, look=-0.5); return
    if T < 57.7: S(hero, 'flag', t, MOUND_TOP, -0.25, look=-0.4); return
    if T < 60.9: S(hero, 'alert', t, MOUND_TOP, -0.5, look=0.3 * math.sin(T)); return
    if T < 66.0:                                                   # goes out eating in the grass on the left
        if T < 61.8: S(hero, 'run', t, MOUND_TOP.lerp(V(-2.0, Y + 0.25, 0.0), ease(seg(T, 60.9, 61.8))), math.pi); return
        S(hero, 'chew', t, V(-2.0, Y + 0.25, 0.0), -math.pi / 2); return
    if T < 66.9:                                                   # rushes home
        S(hero, 'run', t, V(lerp(-2.0, -1.3, seg(T, 66.0, 66.9)), Y + 0.1, 0.0), 0.0); return
    if T < 69.6:                                                   # drags the old shed skin into the burrow
        if T < 68.8: x = lerp(-1.6, -0.05, ease(seg(T, 67.0, 68.8))); S(hero, 'walk', t, V(x, Y, 0.0), 0.0)
        else: S_track(hero, 'walk', t, TR_HOME, lerp(TR_HOME.L * 0.38, TR_HOME.L - 0.05, ease(seg(T, 68.8, 69.6))))
        return
    if T < 70.5: S(hero, 'chew', t, TR_HOME.at(TR_HOME.L - 0.05)[0], -math.pi / 2); return
    if T < 76.4: S(hero, 'lick', t, TR_HOME.at(TR_HOME.L - 0.05)[0], -math.pi / 2 + 0.3, side=1 if (T % 1.2) < 0.6 else -1); return
    if T < 82.6: S(hero, 'alert', t, V(0.15, Y, 0.0), -0.2, look=-0.6 + 0.1 * math.sin(T)); return
    if T < 84.5:                                                   # digs escape holes (the near one at x -2.05)
        x = gsdio.DOORS['escC']
        if T < 83.0: S(hero, 'run', t, V(lerp(0.15, x + 0.25, ease(seg(T, 82.6, 83.0))), Y, 0.0), math.pi); return
        S(hero, 'dig', t, V(x + 0.12, Y, lerp(0.0, -0.18, seg(T, 83.0, 84.0))), math.pi, pitch=0.6)
        debris(V(x + 0.2, Y, 0.05), V(1, 0, 0.6), t); return
    if T < 89.3: S(hero, 'alert', t, V(-0.25, Y, 0.0), -0.4, look=0.5 * math.sin(T * 1.5)); return
    if T < 92.9: S(hero, 'screech' if T < 91.0 else 'alert', max(0.0, T - 89.4), V(-0.25, Y, 0.0), -0.2); return
    if T < 98.1:                                                   # down inside, hunted: backs toward the door junction
        d = lerp(S_DOOR_MAIN + 1.4, S_DOOR_MAIN + 0.7, ease(seg(T, 95.5, 97.8))); S_track(hero, 'alert' if T < 95.5 else 'walk', t, TR_MAIN, d); return
    if T < 100.3:                                                  # digs through to the neighbours
        k = seg(T, 98.3, 99.9); d = lerp(0.05, TR_JOIN.L - 0.45, k); S_track(hero, 'dig', t, TR_JOIN, d)
        p, tg = TR_JOIN.at(d); debris(p + V(0, 0, 0.05), -tg + V(0, 0, 0.3), t); return
    if T < 101.2: S_track(hero, 'screech', max(0.0, T - 100.4), TR_JOIN, TR_JOIN.L - 0.45, back=True); return
    if T < 103.6:                                                  # leads the colony back along the join tunnel
        S_track(hero, 'run', t, TR_JOIN, lerp(TR_JOIN.L - 0.45, 0.2, ease(seg(T, 101.2, 103.4))), back=True); return
    if T < 106.6:                                                  # front of the colony: kicks sand, bites
        d = S_DOOR_MAIN + 1.0 + (0.08 if 105.1 < T < 105.4 else 0.0); kind = 'kick' if T < 105.05 else 'run'
        S_track(hero, kind, t, TR_MAIN, d)
        if T < 105.05: p, tg = TR_MAIN.at(d); debris(p + tg * 0.12 + V(0, 0, 0.04), tg + V(0, 0, 0.15), t, speed=1.1, n=12)
        return
    if T < 113.6: return                                           # inside
    if T < 115.1:                                                  # steps out of the front door
        k = ease(seg(T, 113.7, 114.5)); S(hero, 'walk' if k < 1 else 'alert', t, V(lerp(0.0, 0.18, k), Y, lerp(-0.18, 0.0, k)), 0.0, look=-0.3); return
    if T < 117.0: S(hero, 'hurt', max(0.0, T - 115.25), V(0.18, Y, 0.0), 0.0); return
    if T < 119.3: S(hero, 'alert', t, V(0.18, Y, 0.0), 0.0, look=0.1 * math.sin(T * 4)); return
    if T < 120.2: S(hero, 'shake', max(0.0, T - 119.35), V(0.18, Y, 0.0), 0.0); return
    if T < 121.9:
        S(hero, 'kick', t, V(0.22, Y, 0.0), math.pi)
        debris(V(0.3, Y, 0.04), V(1, 0, 0.35), t, speed=1.3, n=14); return
    if T < 123.4: S(hero, 'alert', t, V(0.22, Y, 0.0), 0.0, look=0.3); return
    if T < 125.7:                                                  # packs the front door shut
        S(hero, 'pack', t, V(-0.2, Y, 0.0), 0.0); debris(V(-0.08, Y, 0.04), V(1, 0, -0.3), t, rate=1.2, speed=0.35, n=6, life=0.25); return
    S(hero, 'alert' if T < 129.6 else 'dig', t, V(-0.1, Y, 0.0) if T < 129.6 else TR_HOME.at(1.15)[0], -0.3 if T < 129.6 else 0.0, look=0.3 * math.sin(T)); return

PUPS_HOME = [0.36, 0.52, 0.68]
def pup_act(i, T):
    p_ = pups[i]; t = T + i * 0.37
    if T < 1.9: return
    if T < 2.9:                                                    # pups run in from the grass, down into the room
        d = lerp(0.0, TR_HOME.L - 0.2 - 0.14 * i, ease(seg(T, 1.9 + 0.12 * i, 2.9))); S_track(p_, 'run', t, TR_HOME, d, scale=PUP); return
    room = lambda x: V(x, Y, gsdio.HOME_FLOOR + 0.01)
    if T < 8.4:
        kind = 'stand' if T < 4.9 else 'alert'
        S(p_, kind, t, room(PUPS_HOME[i] + (0.08 if T > 6.5 else 0.0)), math.pi if T > 5 else -math.pi / 2 + 0.4 * i, scale=PUP); return
    if T < 12.3:                                                   # follow her down the new tunnel
        d = max(0.2, TR_MAIN.L * dig_front(T) - 0.5 - 0.22 * i) if T < 11.7 else lerp(TR_MAIN.L * 0.9 - 0.5 - 0.22 * i, S_NEST + 0.1 - 0.2 * i, seg(T, 11.7, 12.3))
        S_track(p_, 'run', t, TR_MAIN, d, scale=PUP); return
    nx = [7.5, 7.68, 7.86][i]; nest = V(nx, Y, gsdio.room_floor(gsdio.R_NEST, nx))
    if T < 31.4: S(p_, 'alert' if T > 25.0 else 'stand', t, nest, -math.pi / 2 + 0.5 * (i - 1), scale=PUP); return
    if T < 33.0:                                                   # out the back tunnel behind her
        d = lerp(0.2, TR_BACK.L - 0.75 - 0.18 * i, ease(seg(T, 31.4 + 0.15 * i, 33.0))); S_track(p_, 'run', t, TR_BACK, d, scale=PUP); return
    if T < 37.2: S(p_, 'stand', t, TR_BACK.at(TR_BACK.L - 0.75 - 0.18 * i)[0] + V(0, 0.08 * i, 0), -math.pi / 2 + 0.6 * (i - 1), scale=PUP); return
    if T < 62.0: return
    room2 = room(PUPS_HOME[i])
    if T < 67.0: S(p_, 'alert', t, room2, math.pi * 0.9, scale=PUP); return    # in the home room, the snake coming down
    if T < 72.0: S(p_, 'stand', t, room2, -math.pi / 2 + 0.3 * (i - 1), scale=PUP); return
    if T < 76.4: S(p_, 'lick', t, room2, -math.pi / 2 + 0.3 * (i - 1), side=1 if ((T + 0.3 * i) % 1.2) < 0.6 else -1, scale=PUP); return
    sun_spot = V(0.45 + 0.22 * i, Y + 0.08 * i, 0.0)
    if T < 78.9: return
    if T < 90.95: S(p_, 'stand' if T < 89.4 else 'alert', t, sun_spot, -math.pi / 2 + 0.5 * (i - 1), scale=PUP); return
    if T < 92.0:                                                   # every pup vanishes: jumps into the nearest hole
        k = ease(seg(T, 91.0 + 0.1 * i, 91.6 + 0.1 * i)); tgt = [V(0.0, Y, -0.25), V(0.0, Y, -0.25), V(gsdio.DOORS['escC'], Y, -0.25)][i] if i < 2 else V(-0.25, Y, -0.25)
        p = sun_spot.lerp(tgt, k) + V(0, 0, 0.18 * math.sin(math.pi * k)); S(p_, 'run', t, p, math.pi, scale=PUP, pitch=0.6 * k)
        if k >= 1: p_['body'].hide_render = True
        return
    if T < 125.8: return
    if T < 130.2:                                                 # all safe in the nest at the end
        nx = [7.5, 7.68, 7.86][i]; S(p_, 'stand', t, V(nx, Y, gsdio.room_floor(gsdio.R_NEST, nx)), -math.pi / 2 + 0.5 * (i - 1), scale=PUP)
NB_X = [-2.75, -2.95, -3.15]
def nb_act(i, T):
    s_ = nbs[i]; t = T + 0.5 * i
    if 99.0 <= T < 101.25:
        S(s_, 'alert', t, V(NB_X[i], Y, gsdio.room_floor(gsdio.R_NB, NB_X[i])), math.pi * (0.1 if T > 100.6 else 1.0), scale=SQ * 0.95); return
    if 101.25 <= T < 106.6:                                        # the whole colony comes running underground
        d = lerp(TR_JOIN.L - 0.3 - 0.3 * i, 0.05, ease(seg(T, 101.3 + 0.15 * i, 103.5 + 0.15 * i)))
        if T < 103.5 + 0.15 * i: S_track(s_, 'run', t, TR_JOIN, d, scale=SQ * 0.95, back=True); return
        dd = S_DOOR_MAIN + 0.72 - 0.28 * i; kind = 'kick' if T < 105.05 else 'run'
        S_track(s_, kind, t, TR_MAIN, dd + (0.08 if 105.1 < T < 105.4 else 0.0), scale=SQ * 0.95); return
    if 125.8 <= T < 130.2:
        S(s_, 'stand', t, V(NB_X[i], Y, gsdio.room_floor(gsdio.R_NB, NB_X[i])), -math.pi / 2, scale=SQ * 0.95)

# snake tracks
TR_IN = TK(surf(2.6, 0.06, n=12) + tun(gsdio.T_HOME) + [V(0.42, Y, gsdio.HOME_FLOOR + 0.01)], 0.0)          # 4.8-7.7: in after her
TR_OUT_L = TK([V(0.3, Y, gsdio.HOME_FLOOR + 0.01)] + list(reversed(tun(gsdio.T_HOME))) + surf(0.0, -2.6, y=Y + 0.25, n=10))
TR_CRAWL = TK(surf(-2.8, -0.05, y=Y, n=10) + P_MAIN[1:])                          # back in through the front door, along the tunnel
S_CRAWL_DOOR = s_at_x(TR_CRAWL, 0.0)
def crawl_d(T):
    """head distance along TR_CRAWL: in at 13.7, 'one foot at a time' through the dip, stopped by the wall, through it, into the nest"""
    a = S_CRAWL_DOOR - 0.3; door = S_CRAWL_DOOR; dip = s_at_x(TR_CRAWL, 2.5); wall = s_at_x(TR_CRAWL, gsdio.WALL[0] - 0.12); nest = s_at_x(TR_CRAWL, 7.45)
    if T < 13.7: return a
    if T < 20.6: return lerp(a, dip, (T - 13.7) / 6.9)
    if T < 25.6: return lerp(dip, wall, ease(seg(T, 20.6, 25.6)) * 0.98)
    if T < 27.75: return wall + 0.015 * math.sin(T * 9)
    if T < 32.9: return lerp(wall, nest, ease(seg(T, 27.75, 32.9)))
    return nest + 0.08 * math.sin((T - 32.9) * 2.5)
TR_CREEP_OUT = TK(surf(0.02, 0.02, n=1) + surf(0.02, 2.4, y=Y + 0.2, n=10))
TR_SMELL = TK(surf(2.6, 0.06, y=Y + 0.1, n=12) + tun(gsdio.T_HOME) + [V(0.3, Y, gsdio.HOME_FLOOR + 0.01)])
TR_SMELL_OUT = TK([V(0.3, Y, gsdio.HOME_FLOOR + 0.01)] + list(reversed(tun(gsdio.T_HOME))) + surf(0.0, 3.0, y=Y + 0.25, n=10))
TR_WATCH = TK(surf(3.0, 1.0, y=Y + 0.25, n=10))
TR_HOLE = TK(surf(7.5, 5.22, y=Y, n=10) + P_ESCA[1:] + list(reversed([p for p in P_MAIN if 1.0 < p.x < 5.2])))
S_HOLE_DOOR = s_at_x(TR_HOLE, 5.22)
TR_LEAVE = TK(surf(0.7, 0.7, n=1) + surf(0.7, 3.4, y=Y + 0.3, n=10))
def snake_act(T):
    t = T
    if T < 4.8: return
    if T < 7.9:                                                    # slides right in after her
        d = lerp(SNL * 0.6, TR_IN.L - 0.08, ease(seg(T, 4.8, 7.6))); SN(TR_IN, d, lift=0.04 if T < 6.2 else 0.0); return
    if T < 8.9:                                                    # backs out (she's gone deeper) and slips off into the grass
        SN(TR_OUT_L, lerp(SNL * 0.7, TR_OUT_L.L, ease(seg(T, 7.9, 8.9)))); return
    if T < 13.6: return
    if T < 35.2:
        d = crawl_d(T); lift = 0.05 if 26.5 < T < 27.7 else (0.03 if T > 32.9 else 0.0)
        SN(TR_CRAWL, d, amp=0.02 if 20.6 < T < 25.6 else 0.035, lift=lift); return
    if T < 37.0: return                                            # (backs out unseen)
    if T < 40.0:                                                   # comes back out of the front door, stops coming in
        d = lerp(SNL * 0.3, SNL + 0.5, ease(seg(T, 37.1, 38.9))); SN(TR_CREEP_OUT, d, lift=0.06); return
    if T < 56.9:
        pos = COIL if T < 43.3 else GRASS_COIL                     # coils beside the door; moves off to the grass while she builds
        if 43.3 <= T < 43.5: return
        SN_clip('06_Coiled_Rest', T - 40.0, pos, math.radians(200), up=0.85 if T < 54.9 else 0.5); return
    if T < 58.3: SN(TR_LEAVE, lerp(SNL * 0.6, TR_LEAVE.L + 0.6, ease(seg(T, 56.95, 58.3))) , amp=0.04); return
    if T < 60.85: return
    if T < 66.3:                                                   # follows the pups' smell down the hole
        d = lerp(SNL * 0.75, TR_SMELL.L - 0.25, ease(seg(T, 60.9, 64.6))); SN(TR_SMELL, d, lift=0.03); return
    if T < 67.2: SN(TR_SMELL_OUT, lerp(SNL * 0.3, TR_SMELL_OUT.L, ease(seg(T, 66.3, 67.2)))); return
    if T < 76.4: return
    if T < 82.6:                                                   # watches from the grass, then creeps closer
        d = lerp(SNL * 0.7, SNL * 0.7 + 0.25, seg(T, 76.4, 80.6)) if T < 80.6 else lerp(SNL * 0.7 + 0.25, TR_WATCH.L - 0.1, ease(seg(T, 80.6, 82.4)))
        SN(TR_WATCH, d, amp=0.03, lift=0.05 if T < 80.6 else 0.02); return
    if T < 92.9:
        if 89.4 < T < 91.6:                                        # lunges as the pups vanish
            SN(TR_WATCH, TR_WATCH.L - 0.1 + 0.35 * ease(seg(T, 90.95, 91.35)), lift=0.08); return
        SN(TR_WATCH, TR_WATCH.L - 0.1 + (0.35 if T > 91.6 else 0.0), amp=0.03, lift=0.04); return
    if T < 98.0:                                                   # slides into one of the new holes, hunts from the inside
        d = lerp(SNL * 0.5, S_HOLE_DOOR + 0.2, ease(seg(T, 92.95, 95.4))) if T < 95.4 else lerp(S_HOLE_DOOR + 0.2, TR_HOLE.L - 0.5, ease(seg(T, 95.4, 98.0)))
        SN(TR_HOLE, d, lift=0.03); return
    if T < 107.2:
        d = TR_HOLE.L - 0.5 + (0.12 * math.sin(T * 2) if T < 103.6 else 0.0)
        if T > 105.85: d = lerp(TR_HOLE.L - 0.5, S_HOLE_DOOR - 0.5, ease(seg(T, 105.85, 107.2)))   # backs out
        SN(TR_HOLE, d, lift=0.05 if 103.6 < T < 105.8 else 0.0); return
    if T < 109.9:                                                  # hopeless: lies flat outside the hole
        SN_clip('01_Idle', T - 107.2, V(5.0, Y + 0.25, 0.0), math.radians(160), up=0.2); return
    if T < 112.4:                                                  # tries one last thing: slides back toward the door
        SN(TK(surf(5.0, 0.75, y=Y + 0.18, n=12)), lerp(SNL * 0.6, 4.2, ease(seg(T, 109.9, 112.3))), amp=0.035); return
    if T < 115.1: SN_clip('06_Coiled_Rest', T - 112.4, COIL, math.radians(200)); return
    if T < 119.3: SN_clip('02_Strike', T - 115.1, COIL + V(0.06, 0, 0), math.radians(180), up=0.4); return
    if T < 121.9: SN_clip('01_Idle', T - 119.3, COIL + V(0.1, 0, 0), math.radians(180), up=0.3); return
    if T < 124.0: SN(TR_LEAVE, lerp(SNL * 0.5, TR_LEAVE.L + 2.0, ease(seg(T, 121.95, 124.0))), amp=0.045); return

def props_act(T):
    """skin, scent puffs, venom, bits"""
    if 61.3 <= T < 64.6:                                          # the pups' smell drifting out of the door: green scent puffs
        for i, o in enumerate(SCENT):
            u = ((T - 61.3) * 0.35 + i / len(SCENT)) % 1.0; x = lerp(0.05, 3.0, u)
            o.location = V(x, Y + 0.1, 0.05 + 0.06 * math.sin(i * 2.1 + T * 3)); s = 0.6 + 0.5 * math.sin(math.pi * u); o.scale = (s, s, s); DEB_ON.append(o.name)
    if 73.2 <= T < 76.4:                                          # whole home smells like snake: pale puffs filling the rooms and tunnels
        for i, o in enumerate(SCENT):
            tr, k = (TR_MAIN, i / len(SCENT)) if i < 8 else (TR_HOME, (i - 8) / 4)
            p, _ = tr.at(tr.L * k * (0.95 if tr is TR_MAIN else 0.9)); o.location = p + V(0, 0, 0.08 + 0.03 * math.sin(T * 2 + i))
            s = ease(seg(T, 73.2 + 0.08 * i, 73.8 + 0.08 * i)) * 1.1; o.scale = (s, s, s); DEB_ON.append(o.name)
    if 63.3 <= T < 69.7:                                          # the shed skin: lies in the grass, then dragged in her mouth
        hp = hero.get('root_pos')
        if T < 67.0: skin.location = V(-1.7, Y + 0.2, 0.03); skin.rotation_euler = (0, 0, 0.3); skin.scale = (0.9, 0.9, 0.9)
        else:
            if T < 68.8: x = lerp(-1.6, -0.05, ease(seg(T, 67.0, 68.8))); skin.location = V(x + 0.05 - 0.25, Y + 0.05, 0.03)
            else: p, _ = TR_HOME.at(lerp(TR_HOME.L * 0.38, TR_HOME.L - 0.05, ease(seg(T, 68.8, 69.6)))); skin.location = p + V(-0.3, 0.03, 0.03)
            skin.rotation_euler = (0, 0, 0); skin.scale = (0.9, 0.7, 0.7)
        DEB_ON.append(skin.name)
    if 69.6 <= T < 70.6:                                          # chewed to pieces
        base = TR_HOME.at(TR_HOME.L - 0.05)[0]
        for i, o in enumerate(SKINBITS):
            o.location = base + V(-0.2 + 0.07 * i, 0.03, 0.02 + 0.03 * abs(math.sin(T * 8 + i))); o.scale = (1, 0.6, 0.4); DEB_ON.append(o.name)
    if 27.75 <= T < 28.6:                                         # head bursts through the packed wall: dirt sprays forward
        debris(crawl_head(27.9) + V(0.05, 0.02, 0.03), V(1, 0, 0.4), T - 27.75, rate=1.4, spread=0.35, speed=0.9, n=16, life=0.5)
    if 117.1 <= T < 119.4:                                        # venom broken down in her blood: purple drops fade away
        for i, o in enumerate(VEN):
            k = seg(T, 117.4 + 0.12 * i, 118.9); o.location = V(0.12 + 0.05 * (i % 3), Y - 0.02, 0.12 + 0.04 * (i // 3) + 0.05 * k)
            s = 1.6 * (1 - k); o.scale = (s, s, s); DEB_ON.append(o.name)

# labels / bubbles (spoken-word timed; post draws them: yellow tags with pointer lines, white speech bubbles)
def overlays(T):
    def L(t0, t1, text, pos, kind='label'):
        if t0 <= T < t1: label(text, pos, T - t0, kind)
    L(1.9, 3.1, 'PUPS', V(0.55, Y, gsdio.HOME_FLOOR + 0.12))
    L(3.9, 4.7, 'HOME', V(0.5, Y, -0.2))
    L(5.4, 7.7, 'RATTLESNAKE', 'snake_head')
    L(12.1, 13.5, "PUPS' ROOM", V(7.65, Y, -0.75))
    L(21.3, 22.6, 'SHORTCUT', V(3.0, Y, -0.55))
    L(23.6, 25.4, 'DIRT WALL', V(gsdio.WALL[0], Y, gsdio.WALL[1] + 0.2))
    L(26.6, 27.6, 'LOOSE DIRT', V(gsdio.WALL[0], Y, gsdio.WALL[1] + 0.2))
    L(30.6, 32.3, 'BACK DOOR', V(8.8, Y, 0.12))
    L(34.4, 35.3, 'EMPTY', V(7.65, Y, -0.78))
    L(41.2, 42.9, 'FRONT DOOR', V(0.0, Y, 0.12))
    L(45.6, 47.0, 'LOOKOUT MOUND', V(gsdio.MOUND_X, Y, MZ + 0.08))
    L(52.6, 53.6, 'HEAT PITS', 'snake_head')
    L(53.5, 55.0, 'HOT TAIL', 'hero_tail')
    L(64.4, 66.4, 'TOO SMALL', V(0.52, Y, gsdio.HOME_FLOOR + 0.14))
    L(67.6, 69.2, 'SHED SKIN', 'skin')
    L(73.6, 75.6, 'SMELLS LIKE SNAKE', V(0.5, Y, -0.18))
    L(83.2, 84.4, 'ESCAPE HOLE', V(gsdio.DOORS['escC'], Y, 0.12))
    L(84.56, 84.8, '5', V(1.0, 0.8, 0.1), 'count'); L(84.8, 85.24, '10', V(1.0, 0.8, 0.1), 'count'); L(85.24, 86.4, '20', V(1.0, 0.8, 0.1), 'count')
    L(89.8, 91.0, 'CHIRP!', 'hero_head', 'bubble')
    L(94.7, 96.2, 'NEW HOLE', V(5.2, Y, 0.12))
    L(98.6, 100.2, 'NEIGHBOURS', V(-2.95, Y, -0.6))
    L(100.5, 101.6, 'SCREAM!', 'hero_head', 'bubble')
    L(101.7, 103.6, 'COLONY', V(-1.5, Y, -0.6))
    L(108.4, 109.9, '...', 'snake_head', 'bubble')
    L(115.6, 117.0, 'FANGS', 'snake_head')
    L(117.3, 119.2, 'VENOM-PROOF BLOOD', 'hero_head')
    L(120.3, 121.6, 'SAND!', 'snake_head', 'bubble')
    L(124.0, 125.6, 'DOOR SHUT', V(0.0, Y, 0.14))

# ---------------- camera: prairie / beaver style poses ----------------
VW = 0.675
def _dir(yaw, el):
    y, e = math.radians(yaw), math.radians(el); return Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))
def P(xc, zc, w, yaw=0.0, elev=12.0, yaw2=None, elev2=None, w2=None, tgt2=None, yc=None):
    """orbit pose round a target on the cut face (yc defaults to the face): yaw 0 = straight at the cut face; every beat
    pushes in (w2 = 0.88 w) and drifts round (yaw2 = yaw +-6) unless told otherwise"""
    t1 = Vector((xc, Y if yc is None else yc, zc)); t2 = Vector(tgt2) if tgt2 else t1
    def pose(u):
        k = ease(u); yaw2_ = yaw + 6 if yaw2 is None else yaw2; el2 = elev if elev2 is None else elev2; ww2 = w * 0.88 if w2 is None else w2
        tg = t1.lerp(t2, k); d = (w + (ww2 - w) * k) / VW
        return (tg + _dir(yaw + (yaw2_ - yaw) * k, elev + (el2 - elev) * k) * d, tg, 30.0)
    return pose
def FOL(fn, w, yaw=0.0, elev=12.0, yaw2=None, elev2=None, w2=None, off=(0, 0, 0.06), smooth=0.35, lockz=None):
    """the camera rides with a point fn(T) (smoothed over +-smooth s)"""
    def pose(u):
        T = SH['T0'] + u * (SH['T1'] - SH['T0']); acc = Vector()
        for j in range(5): acc += fn(T + smooth * (j / 2 - 1))
        tg = acc / 5 + Vector(off)
        if lockz is not None: tg.z = lockz
        k = ease(u); yaw2_ = yaw + 6 if yaw2 is None else yaw2; el2 = elev if elev2 is None else elev2; ww2 = w * 0.9 if w2 is None else w2
        d = (w + (ww2 - w) * k) / VW
        return (tg + _dir(yaw + (yaw2_ - yaw) * k, elev + (el2 - elev) * k) * d, tg, 30.0)
    return pose
def crawl_head(T): return TR_CRAWL.at(crawl_d(T))[0]
def snake_head(T):
    global PLAN
    PLAN = []; snake_act(T); r = PLAN; PLAN = None
    return r[0] if r else V(0.5, Y, 0.0)
def dig_head(T): return TR_MAIN.at(max(TR_MAIN.L * 0.12, TR_MAIN.L * dig_front(T) - 0.18))[0]
HOME_C = V(0.4, Y, -0.32)
# (start, name, pose): one beat per clause; glides land on each clause's first word
BEATS = [
    (0.0, 'open', P(0.05, 0.05, 0.95, yaw=-8, elev=38, yaw2=-14, elev2=14, w2=1.0, tgt2=(0.15, Y, -0.12))),
    (1.15, 'dug_hole', P(0.25, -0.22, 1.25, yaw=-14, elev=10, yaw2=-6, elev2=8)),
    (3.26, 'home', P(0.35, -0.25, 1.15, yaw=12, elev=8, yaw2=18, elev2=10)),
    (4.78, 'rattlesnake', P(1.2, -0.05, 2.0, yaw=-10, elev=14, yaw2=-4, elev2=10, w2=1.6, tgt2=(0.45, Y, -0.2))),
    (6.26, 'slides_in', P(0.3, -0.3, 1.35, yaw=8, elev=8, yaw2=2, elev2=6)),
    (8.14, 'dig_deeper', FOL(dig_head, 1.5, yaw=-8, elev=8, yaw2=2, elev2=6, off=(0.1, 0, 0.12))),
    (9.44, 'three_ft', P(1.6, -0.45, 2.5, yaw=-6, elev=8, yaw2=-12, elev2=10)),
    (10.2, 'thirty_ft', P(4.2, -0.6, 4.9, yaw=0, elev=10, yaw2=4, elev2=12, w2=4.6)),
    (11.62, 'pups_room', P(7.5, -0.85, 1.4, yaw=-12, elev=10, yaw2=-18, elev2=12)),
    (13.64, 'long_crawl', P(1.1, -0.45, 3.0, yaw=8, elev=14, yaw2=2, elev2=10, w2=2.8, tgt2=(1.5, Y, -0.55))),
    (16.48, 'doesnt_care', FOL(crawl_head, 0.46, yaw=-14, elev=16, yaw2=-8, elev2=14, w2=0.4, off=(0.0, 0, 0.07), smooth=0.2)),
    (19.18, 'one_foot', FOL(crawl_head, 1.0, yaw=14, elev=6, yaw2=8, elev2=8, off=(0.05, 0, 0.08))),
    (20.6, 'shortcut', P(2.6, -0.85, 1.8, yaw=-6, elev=10, yaw2=0, elev2=8, tgt2=(3.6, Y, -0.85))),
    (23.04, 'pack', P(4.0, -1.1, 1.2, yaw=10, elev=8, yaw2=4, elev2=6)),
    (25.8, 'loose', P(3.85, -1.15, 1.1, yaw=-14, elev=8, yaw2=-8, elev2=6)),
    (27.38, 'pushes', FOL(crawl_head, 0.5, yaw=10, elev=15, yaw2=14, elev2=14, w2=0.42, off=(0.04, 0, 0.08), smooth=0.2)),
    (29.44, 'back_tunnel', P(8.0, -0.55, 1.9, yaw=-8, elev=10, yaw2=-2, elev2=8)),
    (32.76, 'breaks_in', P(7.3, -0.92, 1.4, yaw=10, elev=8, yaw2=4, elev2=6)),
    (35.26, 'outside', P(8.55, 0.12, 1.3, yaw=-20, elev=16, yaw2=-28, elev2=20)),
    (37.14, 'smarter', P(0.35, 0.08, 1.4, yaw=18, elev=12, yaw2=10, elev2=10)),
    (40.02, 'coils', P(0.35, 0.05, 1.25, yaw=-16, elev=18, yaw2=-24, elev2=22)),
    (43.42, 'pile', P(-0.6, 0.12, 1.8, yaw=10, elev=30, yaw2=2, elev2=26)),
    (47.06, 'stand_top', P(-0.95, 0.3, 1.6, yaw=-6, elev=10, yaw2=-12, elev2=12)),
    (48.88, 'spot', P(-0.1, 0.2, 2.9, yaw=-4, elev=20, yaw2=4, elev2=18, yc=Y + 0.1)),
    (50.22, 'wave', P(gsdio.MOUND_X, MZ + 0.18, 0.9, yaw=-18, elev=6, yaw2=-26, elev2=8)),
    (52.54, 'heat_pits', P(1.0, 0.08, 0.75, yaw=-22, elev=24, yaw2=-30, elev2=20, yc=GRASS_COIL.y)),
    (53.54, 'glowing', P(gsdio.MOUND_X, MZ + 0.15, 0.8, yaw=-30, elev=4, yaw2=-22, elev2=6)),
    (54.92, 'ruined', P(1.0, 0.1, 1.1, yaw=-12, elev=16, yaw2=-4, elev2=14, yc=GRASS_COIL.y)),
    (56.8, 'slides_away', FOL(snake_head, 1.4, yaw=6, elev=16, yaw2=12, elev2=14, off=(-0.2, 0, 0.05))),
    (57.7, 'because_mound', P(-0.7, 0.25, 1.9, yaw=-14, elev=12, yaw2=-20, elev2=14)),
    (60.96, 'follows_smell', FOL(snake_head, 1.5, yaw=10, elev=20, yaw2=4, elev2=14, off=(-0.15, 0, 0.05))),
    (63.16, 'eating', P(-1.6, 0.15, 1.6, yaw=-20, elev=12, yaw2=-12, elev2=10)),
    (64.4, 'too_small', P(0.42, -0.3, 1.05, yaw=8, elev=8, yaw2=14, elev2=6)),
    (66.96, 'drag_skin', P(-0.9, 0.05, 1.8, yaw=-10, elev=14, yaw2=-2, elev2=10, tgt2=(-0.2, Y, -0.1))),
    (69.76, 'chew', P(0.32, -0.32, 0.9, yaw=12, elev=8, yaw2=6, elev2=6)),
    (72.02, 'copy', P(0.45, -0.33, 1.05, yaw=-10, elev=8, yaw2=-16, elev2=10)),
    (73.24, 'smells', P(1.4, -0.45, 2.6, yaw=6, elev=10, yaw2=0, elev2=8)),
    (76.46, 'watches', FOL(snake_head, 1.0, yaw=-20, elev=12, yaw2=-26, elev2=12, off=(0.15, 0, 0.06))),
    (78.98, 'pups_sun', P(0.65, 0.08, 1.05, yaw=10, elev=16, yaw2=16, elev2=14)),
    (80.62, 'creeps', P(1.15, 0.1, 1.6, yaw=-8, elev=22, yaw2=-14, elev2=18, yc=Y + 0.15)),
    (82.64, 'escape_dig', P(-1.8, 0.0, 1.3, yaw=12, elev=16, yaw2=6, elev2=12)),
    (84.56, 'count', P(1.6, 0.0, 4.6, yaw=0, elev=44, yaw2=6, elev2=47, yc=0.9)),
    (86.54, 'jump', P(0.6, 0.08, 1.1, yaw=-10, elev=24, yaw2=-4, elev2=20)),
    (89.32, 'chirp', P(0.3, 0.15, 1.7, yaw=10, elev=12, yaw2=4, elev2=10)),
    (90.96, 'vanish', P(0.6, 0.0, 2.6, yaw=-6, elev=10, yaw2=0, elev2=8, tgt2=(0.5, Y, -0.15))),
    (92.94, 'creative', P(5.6, 0.1, 1.6, yaw=-12, elev=14, yaw2=-6, elev2=12)),
    (94.62, 'into_hole', P(5.1, -0.4, 1.7, yaw=8, elev=8, yaw2=2, elev2=6)),
    (96.48, 'hunts', P(1.9, -0.8, 2.6, yaw=-8, elev=8, yaw2=-2, elev2=8)),
    (97.96, 'join', P(-1.2, -0.7, 2.4, yaw=8, elev=8, yaw2=2, elev2=8)),
    (100.44, 'scream', P(-2.4, -0.75, 1.3, yaw=-12, elev=8, yaw2=-6, elev2=6)),
    (101.24, 'colony', P(-1.0, -0.75, 2.6, yaw=6, elev=8, yaw2=0, elev2=8)),
    (103.7, 'kick_bite', P(1.15, -0.85, 1.5, yaw=-10, elev=8, yaw2=-4, elev2=6)),
    (105.46, 'backs_out', FOL(snake_head, 1.6, yaw=8, elev=8, yaw2=4, elev2=10, off=(0.0, 0, 0.05), smooth=0.15)),
    (106.7, 'hopeless', P(5.0, 0.12, 1.3, yaw=-16, elev=12, yaw2=-24, elev2=14, yc=Y + 0.25)),
    (109.2, 'last_thing', P(3.0, 0.15, 3.2, yaw=8, elev=14, yaw2=2, elev2=12)),
    (112.5, 'waits_door', P(0.45, 0.08, 1.3, yaw=-12, elev=12, yaw2=-18, elev2=10)),
    (113.62, 'step_out', P(0.35, 0.05, 1.05, yaw=14, elev=8, yaw2=8, elev2=6)),
    (115.12, 'strike', P(0.4, 0.08, 0.9, yaw=-20, elev=6, yaw2=-26, elev2=8)),
    (117.08, 'venom', P(0.2, 0.12, 0.75, yaw=8, elev=8, yaw2=2, elev2=6)),
    (119.3, 'shake', P(0.35, 0.08, 1.1, yaw=-8, elev=8, yaw2=-14, elev2=10)),
    (121.82, 'for_good', FOL(snake_head, 1.5, yaw=8, elev=14, yaw2=2, elev2=12, off=(-0.25, 0, 0.05))),
    (123.44, 'pack_door', P(-0.1, 0.05, 1.1, yaw=-12, elev=20, yaw2=-6, elev2=16)),
    (125.8, 'network', P(6.2, -0.6, 4.8, yaw=0, elev=10, yaw2=4, elev2=14, w2=4.6, tgt2=(0.6, Y, -0.35))),
    (129.44, 'loop', P(0.05, 0.05, 0.95, yaw=-8, elev=38)),
]
END = 131.2
NF = int(math.ceil(END * FPS))
def span(k):
    s0 = BEATS[k][0]; s1 = BEATS[k + 1][0] if k + 1 < len(BEATS) else (NF - 1) / FPS
    return s0, s1
def beat_at(T): return max(i for i, b in enumerate(BEATS) if b[0] <= T + 1e-6)
def pose_of(k, u):
    s0, s1 = span(k); keep = dict(SH); SH['T0'], SH['T1'] = s0, s1
    p = BEATS[k][2](u); SH.clear(); SH.update(keep); return p
_WJ = os.path.join(HERE, '..', 'assets', 'vo', 'gs_vo_locked_words.json')
WORDS = json.load(open(_WJ))['words'] if os.path.exists(_WJ) else []
def blend(a, b, u, arc=0.0):
    u = max(0.0, min(1.0, u)); u = u * u * u * (u * (u * 6 - 15) + 10)
    return (a[0].lerp(b[0], u) + V(0, 0, arc * math.sin(math.pi * u)), a[1].lerp(b[1], u), a[2] + (b[2] - a[2]) * u)
_BW = {}
def bw(k):
    """OUT7: 0.5-0.8 s eased glide whose fastest point lands on the clause's first word"""
    if k in _BW: return _BW[k]
    b = BEATS[k][0]; p0, p1 = span(k - 1); n0, n1 = span(k)
    starts = [w['start'] for w in WORDS if w['start'] >= b - 0.05]; w0 = min(starts) if starts else b
    A = pose_of(k - 1, 1.0); B = pose_of(k, 0.0)
    fa = (A[1] - A[0]).normalized(); fb = (B[1] - B[0]).normalized()
    L = 0.5 + max(0.0, min(0.35, 0.08 * (A[0] - B[0]).length + 0.25 * fa.angle(fb, 0.0)))
    g0, g1 = w0 - L / 2, w0 + L / 2
    lo = max(p0 + 0.15, b - 0.45 * (p1 - p0)); hi = min(n1 - 0.15, b + 0.45 * (n1 - n0))
    if g0 < lo: g1 += lo - g0; g0 = lo
    if g1 > hi: g0 -= g1 - hi; g1 = hi
    _BW[k] = (g0, g1); return _BW[k]
def camera(T):
    k = beat_at(T); s0, s1 = span(k); cur = pose_of(k, (T - s0) / max(1e-3, s1 - s0)); glide = 0.0
    for kb in (k, k + 1):
        if kb < 1 or kb >= len(BEATS): continue
        g0, g1 = bw(kb); b = BEATS[kb][0]
        if kb == k and b <= T < g0: cur = pose_of(kb - 1, 1.0) if False else pose_of(kb - 1, (g0 - span(kb - 1)[0]) / max(1e-3, span(kb - 1)[1] - span(kb - 1)[0])); continue
        if kb == k + 1 and g1 <= T < b: cur = pose_of(kb, (g1 - span(kb)[0]) / max(1e-3, span(kb)[1] - span(kb)[0])); continue
        if not (g0 <= T < g1): continue
        a0 = span(kb - 1); a1 = span(kb)
        A = pose_of(kb - 1, (g0 - a0[0]) / max(1e-3, a0[1] - a0[0])); B = pose_of(kb, (g1 - a1[0]) / max(1e-3, a1[1] - a1[0]))
        u = (T - g0) / (g1 - g0); cur = blend(A, B, u, arc=0.12 * (A[0] - B[0]).length)
        glide = round((A[0] - B[0]).length + (A[1] - B[1]).length, 3) if abs(u - 0.5) < 0.5 / ((g1 - g0) * FPS) + 1e-6 else 0.0
    l, t, lens = cur; cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    return cur, glide
def ink_width(px=3.0):
    """keep the set's ink lines ~px wide whatever the camera distance (prairie key_outlines, done per frame)"""
    cw = cam.matrix_world.translation; resx = max(sc.render.resolution_x, sc.render.resolution_y) * 1080 / max(1, RES * 16 // 9) * (RES / 1080)
    resx = max(sc.render.resolution_x, sc.render.resolution_y)
    for o in INK:
        d = (o.matrix_world.translation - cw).length; w = px * (RES / 540.0) * d * cd.sensor_width / cd.lens / resx
        o.modifiers['ink'].thickness = min(w / max(max(o.matrix_world.to_scale()), 1e-6), 0.05)

ALLCAST = [o for o in cast.objects if o.type == 'MESH']
def frame(f, write=True):
    T = (f - 1) / FPS
    if T >= (NF - 1) / FPS - 1e-6: T = (NF - 1) / FPS
    SH.clear(); SHOWN.clear(); DEB_ON.clear()
    sc.frame_set(f)
    k = beat_at(T); s0, s1 = span(k); SH.update(T0=s0, T1=s1)
    LOOP = T >= 130.2                                               # loop seam: swapped once the camera is in close over the door
    world(T if not LOOP else 130.3)
    if LOOP:
        S_track(hero, 'dig', T - (NF - 1) / FPS, TR_HOME, 1.15)     # last frame == frame 1 (dig cycle at t 0)
    else:
        hero_act(T); snake_act(T); props_act(T); overlays(T)
        for i in range(3): pup_act(i, T); nb_act(i, T)
    for o in ALLCAST: o.hide_render = not (o.name in SHOWN or o.name in DEB_ON)
    cur, glide = camera(T)
    if T >= 129.44:                                                 # last beat eases into frame 1's exact framing
        f1 = pose_of(0, 0.0); u = ease(seg(T, 129.44, (NF - 1) / FPS)); cur = blend(cur, f1, u)
        cam.location = cur[0]; cam.rotation_euler = (cur[1] - cur[0]).to_track_quat('-Z', 'Y').to_euler(); cd.lens = cur[2]
    ink_width()
    bpy.context.view_layer.update()
    meta = dict(f=f, T=round(T, 3), shot=k, name=BEATS[k][1], labels=[], cues=SH.get('cues', []), glide=glide)
    anchors = {}
    def head_of(sq): return sq['arm'].matrix_world @ sq['arm'].pose.bones[sq.get('head_bone', 'DEF-head')].head if 'DEF-head' in sq['arm'].pose.bones else sq['body'].matrix_world.translation
    try:
        anchors['hero_head'] = head_of(hero) + V(0, 0, 0.08)
        anchors['hero_tail'] = hero['tail'].matrix_world.translation + V(0, 0, 0.1)
    except Exception: pass
    anchors['snake_head'] = sn['head'].matrix_world.translation + V(0, 0, 0.06)
    anchors['skin'] = skin.matrix_world.translation + V(0, 0, 0.06)
    for txt, pos, age, kind in SH.get('labels', []):
        if isinstance(pos, str): pos = anchors.get(pos, V(0, 0, 0))
        co = world_to_camera_view(sc, cam, Vector(pos))
        meta['labels'].append(dict(text=txt, kind=kind, x=round(co.x, 4), y=round(co.y, 4), z=round(co.z, 3), age=round(age, 3)))
    meta['cam'] = [round(c, 3) for c in cam.location]; meta['tgt'] = [round(c, 3) for c in cur[1]]; meta['lens'] = round(cd.lens, 2)
    subj = []
    dg = bpy.context.evaluated_depsgraph_get()
    for nm, objs in [('hero', squirrel.objects(hero)), ('snake', [sn['head'], sn['body']])] + [('pup%d' % i, squirrel.objects(p)) for i, p in enumerate(pups)]:
        objs = [o for o in objs if o.type == 'MESH' and not o.hide_render]
        if not objs: continue
        pts = []
        for o in objs:
            oe = o.evaluated_get(dg)
            if nm == 'snake':
                me = oe.to_mesh(); vs = me.vertices; st = max(1, len(vs) // 120)
                pts += [world_to_camera_view(sc, cam, oe.matrix_world @ vs[i].co) for i in range(0, len(vs), st)]; oe.to_mesh_clear()
            else: pts += [world_to_camera_view(sc, cam, oe.matrix_world @ Vector(c)) for c in oe.bound_box]
        pts = [p for p in pts if p.z > 0]
        inn = [p for p in pts if 0 <= p.x <= 1 and 0 <= p.y <= 1]
        if nm == 'snake' and inn: subj.append(dict(n='snake_vis', share=round(len(inn) / len(pts), 3), x0=round(min(p.x for p in inn), 3), x1=round(max(p.x for p in inn), 3), y0=round(min(p.y for p in inn), 3), y1=round(max(p.y for p in inn), 3)))
        if not pts: subj.append(dict(n=nm, x0=9, x1=9, y0=9, y1=9)); continue
        subj.append(dict(n=nm, x0=round(min(p.x for p in pts), 3), x1=round(max(p.x for p in pts), 3), y0=round(min(p.y for p in pts), 3), y1=round(max(p.y for p in pts), 3)))
    meta['subj'] = subj
    if write:
        sc.render.filepath = os.path.join(OUT, 'frames', 'f_%05d.png' % f); bpy.ops.render.render(write_still=True)
    json.dump(meta, open(os.path.join(OUT, 'meta', 'f_%05d.json' % f), 'w'))
    return meta

if 'stills' in OPT:
    only = OPT.get('only'); only = set(only.split(',')) if only else None
    for k, (s0, name, _) in enumerate(BEATS):
        if only and name not in only: continue
        s1 = span(k)[1]; f = int(((s0 + s1) / 2) * FPS) + 1; t0 = time.time(); frame(f); print('STILL', k, name, f, round(time.time() - t0, 1), flush=True)
elif 'times' in OPT:
    for T in [float(x) for x in OPT['times'].split(',')]:
        f = int(round(T * FPS)) + 1; t0 = time.time(); frame(f); print('STILL', T, f, round(time.time() - t0, 1), flush=True)
else:
    a, b = [int(x) for x in OPT.get('frames', '1-%d' % NF).split('-')]
    step = int(OPT.get('step', 1))
    for f in range(a, b + 1, step):
        if OPT.get('resume') == '1' and os.path.exists(os.path.join(OUT, 'frames', 'f_%05d.png' % f)): continue
        t0 = time.time(); m = frame(f, write=OPT.get('dry') != '1'); print('FRAME', f, m['name'], round(time.time() - t0, 2), flush=True)
if OPT.get('save') == '1': bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
