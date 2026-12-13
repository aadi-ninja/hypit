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
import gsdio, common, sky, toon2, rigs, gschars, gssnake, gsbake, motion, snake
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
# v5: beaver-system rigs (library rodent rig + motion.apply, baked from the choreography in gsbake) and a clean curve snake
HS_, PS_, NS_ = float(OPT.get('hs', 0.75)), float(OPT.get('ps', 0.36)), float(OPT.get('nbs', 0.62))
def L_sq(name, sc_, pup=False, pal=None):
    r = gschars.squirrel(name, sc_, pup=pup, col=cast, **({'palette': pal} if pal else {}))
    body = [c for c in r.children if c.type == 'MESH' and c.name.endswith('_body')][0]
    return dict(name=name, arm=r, body=body, tail=body, objs=[c for c in r.children_recursive if c.type == 'MESH'], rec=gsbake.Rec())
hero = L_sq('hero', HS_); pups = [L_sq('pup%d' % i, PS_, pup=True) for i in range(3)]
nbs = [L_sq('nb%d' % i, NS_, pal=gschars.NB[i % 3]) for i in range(5)]
for q in [hero] + pups + nbs:
    for o in q['objs']: o.lineart.usage = 'EXCLUDE'
def sq_objs(q): return q['objs']
SNL = float(OPT.get('snl', 2.4))                                  # snake length (m)
# v5c (aadi 11 Dec: the v5 curve snake looked low-poly; bring back the earlier rattlesnake model, keep the v5 moves):
# the v4 rigged rattlesnake (snake.py) follows the same tracks with rigs.sn_follow, scaled to the same length
sn = snake.load('sn', cast, clip='06_Coiled_Rest'); rigs.sn_setup(sn)
SNS = SNL / sn['s_rest'][-1]
# heat (aadi: the tail flag is HOT): an orange glow shell round the tail, keyed on by HEAT
_glm = common.toon('tailglow', '#ff6a1a', emit=True)
TAILGLOW = common.prim('uv_sphere', 'hero_tailglow', (0, 0, 0), (1, 1, 1), _glm, segments=16, ring_count=10); cast.objects.link(TAILGLOW)
for c in list(TAILGLOW.users_collection):
    if c != cast: c.objects.unlink(TAILGLOW)
TAILGLOW.parent = hero['arm']; TAILGLOW.parent_type = 'BONE'; TAILGLOW.parent_bone = 'tail2'; TAILGLOW.lineart.usage = 'EXCLUDE'
_tb = hero['arm'].data.bones['tail2']; TAILGLOW.location = (0, -_tb.length * 0.5, 0); TAILGLOW.scale = (0.075, _tb.length * 0.9, 0.065)
hero['tail'] = TAILGLOW
class _Heat:
    def __init__(self): self.outputs = [self]; self.default_value = 0.0
HEAT = _Heat()
# shed skin: a pale copy of the snake body in a lazy S (dragged in, chewed to pieces)
def make_skin():
    tr = rigs.Track([V(3.0, 0.4, 0.0), V(0.0, 0.4, 0.0)]); rigs.sn_follow(sn, tr, 0.6 + SNL * 0.8, amp=0.05, lam=0.45, scale=SNS * 0.8)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = sn['body'].evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); me.transform(sn['body'].matrix_world); o = bpy.data.objects.new('skin', me); cast.objects.link(o)
    me.materials.clear(); me.materials.append(common.toon('skinmat', '#e4dcc4'))
    for p in me.polygons: p.use_smooth = True
    cen = sum((v.co for v in me.vertices), Vector()) / len(me.vertices); me.transform(Matrix.Translation(-cen)); return o
skin = make_skin()
# v5d: dirt plug filling the door shaft in the cutaway (the surface plug alone left the cut shaft open = 'door never shut')
SPLUG = common.prim('cylinder', 'shaftplug', (0.0, 0.0, 0.0), (1, 1, 1), common.toon('moundsoil2', '#8e5d3a'), vertices=24)
SPLUG.data.transform(Matrix.Diagonal((0.135, 0.135, 0.09, 1.0)) @ Matrix.Translation(V(0, 0, 1.0))); SPLUG.hide_render = True; SPLUG.location = (0.005, gsdio.Y_IN, -0.17); SPLUG['kind'] = 'set'
def pool(name, n, hexcol, r, sub=1):
    out = []; m = common.toon(name + 'm', hexcol)
    for i in range(n):
        o = common.prim('ico_sphere', '%s%d' % (name, i), (0, 0, 0), (r, r, r), m, subdivisions=sub); cast.objects.link(o)
        o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); o.location = (0, 0, -50)   # radius baked in the mesh: scale 0..1 = size
        for c in list(o.users_collection):
            if c != cast: c.objects.unlink(o)
        out.append(o)
    return out
_DA, _DB, _DC = pool('deb', 40, '#8e5d3a', 0.019), pool('debl', 30, '#a8754c', 0.014), pool('debd', 30, '#6b4429', 0.023)   # v4e: fine grains, 3 shades
DEB = [o for trio in zip(_DA, _DB, _DC) for o in trio] + _DA[30:]
SCENT = pool('scent', 26, '#c9e39a', 0.07, sub=3)
VEN = pool('ven', 6, '#9b3fd0', 0.012)
SKINBITS = pool('skinbit', 6, '#e4dcc4', 0.022)
toon2.ink(cast, thickness=max(2, round(3 * RES / 1080)), crease_deg=120, name='ink_cast')
for o in DEB + SCENT + VEN + SKINBITS: o.lineart.usage = 'EXCLUDE'
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 400; cd.lens = 30
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
INK = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers]
# v4e heat vision (aadi: show what his heat pits see): compositor thermal grade, hero warm, tail white-hot, rest cold
def build_thermal():
    vl = bpy.context.view_layer; vl.use_pass_cryptomatte_object = True
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    rl = N('CompositorNodeRLayers'); out = N('CompositorNodeComposite')
    bw = N('CompositorNodeRGBToBW'); Lk(rl.outputs['Image'], bw.inputs[0])
    def ramp(stops):
        r = N('CompositorNodeValToRGB'); el = r.color_ramp.elements
        el[0].position, el[0].color = stops[0]; el[1].position, el[1].color = stops[-1]
        for pos, col in stops[1:-1]: e = el.new(pos); e.color = col
        Lk(bw.outputs[0], r.inputs[0]); return r
    cold = ramp([(0.0, (0.01, 0.01, 0.08, 1)), (0.55, (0.12, 0.03, 0.32, 1)), (1.0, (0.35, 0.08, 0.45, 1))])
    warm = ramp([(0.0, (0.35, 0.05, 0.12, 1)), (0.6, (0.75, 0.16, 0.08, 1)), (1.0, (0.95, 0.4, 0.05, 1))])      # v5c: body only warm red, so the white-hot tail pops
    def crypto(names):
        c = N('CompositorNodeCryptomatteV2'); c.source = 'RENDER'; c.layer_name = 'ViewLayer.CryptoObject'; c.matte_id = ','.join(names)
        Lk(rl.outputs['Image'], c.inputs['Image']); return c
    body = crypto([o.name for o in sq_objs(hero)]); tl = crypto([hero['tail'].name])
    m1 = N('CompositorNodeMixRGB'); Lk(body.outputs['Matte'], m1.inputs[0]); Lk(cold.outputs[0], m1.inputs[1]); Lk(warm.outputs[0], m1.inputs[2])
    m2 = N('CompositorNodeMixRGB'); Lk(tl.outputs['Matte'], m2.inputs[0]); Lk(m1.outputs[0], m2.inputs[1]); m2.inputs[2].default_value = (1.0, 0.97, 0.85, 1)
    el = N('CompositorNodeEllipseMask'); el.mask_width, el.mask_height = 1.15, 1.75; bl = N('CompositorNodeBlur'); bl.filter_type = 'FAST_GAUSS'; bl.use_relative = True; bl.factor_x = bl.factor_y = 0.25
    Lk(el.outputs[0], bl.inputs[0])
    vig = N('CompositorNodeMixRGB'); vig.blend_type = 'MULTIPLY'; vig.inputs[0].default_value = 1.0; Lk(m2.outputs[0], vig.inputs[1]); Lk(bl.outputs[0], vig.inputs[2])
    fin = N('CompositorNodeMixRGB'); fin.name = 'thermal_k'; Lk(rl.outputs['Image'], fin.inputs[1]); Lk(vig.outputs[0], fin.inputs[2])
    Lk(fin.outputs[0], out.inputs[0]); sc.use_nodes = False
    if OPT.get('thermdbg'):
        dbg = {'body': body.outputs['Matte'], 'tail': tl.outputs['Matte'], 'cold': cold.outputs[0], 'vig': bl.outputs[0]}[OPT['thermdbg']]
        Lk(dbg, out.inputs[0])
    return fin
THERMAL = build_thermal()
def thermal(T):
    k = ease(seg(T, 53.5, 53.75)) * (1 - ease(seg(T, 54.7, 54.95)))
    sc.use_nodes = k > 0.001; THERMAL.inputs[0].default_value = k

# ---------------- paths ----------------
def tun(P, below=0.0):
    """v5d (aadi: snake/squirrel entering beside the hole, sunk in the dirt): near-vertical shaft sections follow the shaft
    CENTRE line; the floor offset only applies once the tunnel levels out (below -0.25)"""
    fl = [p for p in gsdio.floor_path(P) if p.z <= below and p.z < -0.25]
    cen = []
    for (x0, z0), (x1, z1) in zip(P[:-1], P[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.03))
        for j in range(n + 1):
            x, z = x0 + (x1 - x0) * j / n, z0 + (z1 - z0) * j / n
            if -0.25 <= z <= below: cen.append(V(x, Y, z))
    if not cen: return [p for p in gsdio.floor_path(P) if p.z <= below]
    # 13 Dec (aadi: back-door dig + pups glitching): keep the points in the ORDER of P (T_BACK runs deep -> surface,
    # so 'cen + fl' put the surface part first and the track jumped surface -> deep -> mid)
    segs = [((x0, z0), (x1, z1)) for (x0, z0), (x1, z1) in zip(P[:-1], P[1:])]; cum = [0.0]
    for (a0, a1) in segs: cum.append(cum[-1] + math.hypot(a1[0] - a0[0], a1[1] - a0[1]))
    def par(p):
        best = (1e9, 0.0)
        for k, ((x0, z0), (x1, z1)) in enumerate(segs):
            dx, dz = x1 - x0, z1 - z0; L2 = dx * dx + dz * dz or 1e-9
            u = max(0.0, min(1.0, ((p.x - x0) * dx + (p.z - z0) * dz) / L2))
            d2 = (p.x - x0 - u * dx) ** 2 + (p.z - z0 - u * dz) ** 2
            if d2 < best[0]: best = (d2, cum[k] + u * math.sqrt(L2))
        return best[1]
    pc = [par(p) for p in cen]; lo, hi = min(pc) - 0.06, max(pc) + 0.06
    fl = [p for p in fl if not (lo <= par(p) <= hi)]                  # 13 Dec: floor points only where the centre line has ended
    return sorted(cen + fl, key=par)
def TK(pts, d0=0.0): return rigs.Track(pts, d0)
def surf(x0, x1, y=Y, z=0.0, n=8): return [V(lerp(x0, x1, k / n), y, z) for k in range(n + 1)]
P_HOME = surf(-1.2, 0.0)[:-1] + tun(gsdio.T_HOME) + [V(0.52, Y, gsdio.HOME_FLOOR), V(0.68, Y, gsdio.HOME_FLOOR)]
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
def _s_j():
    for k in range(400):
        d = TR_MAIN.L * k / 399
        if TR_MAIN.at(d)[0].z <= -0.27: return d
    return 0.5
S_J = _s_j()
def _deep(x0):
    pre = [V(x0, Y, gsdio.HOME_FLOOR + 0.01), V(0.42, Y, gsdio.HOME_FLOOR + 0.01)] + [p for p in reversed(tun(gsdio.T_HOME)) if p.z < -0.27] + [TR_MAIN.at(S_J)[0]]
    n = int((TR_MAIN.L - S_J) / 0.05)
    return TK(pre + [TR_MAIN.at(S_J + 0.05 * (k + 1))[0] for k in range(n)]), TK(pre).L
TR_DEEP, LJ = _deep(0.68)
def deep_d(T):
    """13 Dec (aadi: 'dig deeper' was chaos): her distance on TR_DEEP: walks out of the room to the tunnel front, then digs"""
    dm = lambda T_: max(TR_MAIN.L * 0.12, TR_MAIN.L * dig_front(T_) - 0.18) - S_J
    if T < 8.85: return (LJ + dm(8.85)) * ease(seg(T, 8.15, 8.85))
    return LJ + dm(T)
S_NEST = s_at_x(TR_MAIN, 7.3); S_ESC_JOIN = s_at_x(TR_MAIN, 5.22)
SH_T = [20.65, 20.9, 21.15, 21.4, 21.65, 21.9]                   # shortcut stages (short0-4, then 'short')
TR_SH = TK([V(1.12, Y, gsdio.HOME_FLOOR)] + tun(gsdio.T_SHORT))
def sh_front(T):
    K = [0.0, 0.17, 0.33, 0.5, 0.67, 0.83, 1.0]; k = 0.08
    for i, t0 in enumerate(SH_T):
        if T >= t0: k = K[i] + (K[i + 1] - K[i]) * ease((T - t0) / 0.25)
    return max(0.0, k * TR_SH.L)
def sh_head(T): return TR_SH.at(max(0.05, sh_front(min(T, 21.99)) - 0.16))[0]
EAT = V(-0.5, Y + 0.3, 0.0)                                       # v4e: she eats in the grass beside the door
TR_RESCUE = TK([EAT, V(-0.15, Y, 0.0)] + P_MAIN[:-1] + [V(7.3, Y, gsdio.NEST_FLOOR + 0.02)])
NEST_GUARD = V(7.8, Y, gsdio.room_floor(gsdio.R_NEST, 7.8)); NEST_HERO = V(7.8, Y, gsdio.room_floor(gsdio.R_NEST, 7.8))
NEST_PUPS = [7.22, 7.36, 7.50]
SKIN_AT = V(0.45, Y + 0.25, 0.0)                                   # v5c: the old shed skin lies in the grass beside the front door
HOME_SPOT = V(0.82, Y, gsdio.HOME_FLOOR + 0.01)                      # middle of the home room
SKIN_NEST = V(7.82, Y, gsdio.room_floor(gsdio.R_NEST, 7.82))       # v5d (aadi): she takes the skin DOWN to the pups in the nest
TR_SKIN = TK([SKIN_AT - V(0.12, 0, 0), V(-0.15, Y, 0.0), V(0.0, Y, 0.0)] + P_MAIN[1:-2] + [V(7.45, Y, gsdio.NEST_FLOOR + 0.02), SKIN_NEST])
D_SKIN = s_at_x(TR_BACK, 9.25)
def drag_d(T): return lerp(0.0, TR_SKIN.L, ease(seg(T, 67.95, 69.7)))
def esc_route(T):
    """(pos, heading, kind, hole index, dig progress): hole 0 dug slowly, the other 19 in a fast run across the field"""
    S_ = [V(x, y, 0.0) for x, y in gsdio.ESC_SPOTS]
    def stand(i, prev):
        d = S_[i] - prev; d.z = 0; d = d.normalized() if d.length > 1e-4 else V(1, 0, 0)
        return S_[i] - d * 0.13, math.atan2(d.y, d.x)
    start = V(0.15, Y - 0.12, 0.0)
    if T < ESC_T[0]:
        p, h = stand(0, start); k = ease(seg(T, 82.6, ESC_T[0])); return start.lerp(p, k), h, 'run', 0, 0.0
    for i in range(20):
        t0 = ESC_T[i]; t1 = ESC_T[i] + ESC_DIG[i]; tn = ESC_T[i + 1] if i + 1 < 20 else 99
        p, h = stand(i, S_[i - 1] if i else start)
        if T < t1: return p, h, 'dig', i, seg(T, t0, t1)
        if T < tn and i + 1 < 20:
            q, h2 = stand(i + 1, S_[i]); k = ease(seg(T, t1, tn)); return p.lerp(q, k), h2, 'run', i, 1.0
    p, h = stand(19, S_[18]); return p, h, 'alert', 19, 1.0
ESC_T = [82.95] + [83.55 + 0.25 * j for j in range(19)]; ESC_DIG = [0.55] + [0.16] * 19      # v5d (aadi): every hole visibly dug on the spot
def esc_count(T):
    n = 0.0
    for i in range(20):
        n += seg(T, ESC_T[i], ESC_T[i] + ESC_DIG[i])
    return n
D_OPEN = 1.0 
OPEN_T = [0.3 + 0.2 * i for i in range(len(gsdio.HOME_K))]           # one dig burst per shaft stage, 0.3-1.5 s
def _front_d(k):
    c = gsdio.cut_path(gsdio.T_HOME, k)[-1]; F = V(c[0], Y, c[1])
    return min((d_ * 0.01 for d_ in range(int(TR_HOME.L * 100))), key=lambda d_: (TR_HOME.at(d_)[0] - F).length)
OPEN_D = [max(D_OPEN, _front_d(k) - 0.2) for k in gsdio.HOME_K]
                                                     # frame 1 / loop: she digs on the surface right at the door
MZ = 0.42                                                         # mound height
MOUND_TOP = V(gsdio.MOUND_X, Y + 0.04, MZ - 0.02)
COIL = V(0.62, Y + 0.16, 0.0)
BITES = [104.45, 105.0]                                          # the colony's bites land (kick_bite)                                     # coiled beside the front door (right side)
GRASS_COIL = V(1.0, Y + 0.22, 0.0)                                 # ambush spot in the tall grass

# ---------------- per-frame book-keeping ----------------
SH = {}; SHOWN = set(); DEB_ON = []
def show(objs):
    for o in objs: SHOWN.add(o.name)
def S(s, kind, t, pos, heading, scale=SQ, **kw):
    if RECORD: s['rec'].put(RECORD[0], kind, pos, heading, kw.pop('pitch', 0.0), **kw); return
    show(sq_objs(s))
def S_track(s, kind, t, tr, d, scale=SQ, back=False, **kw):
    """squirrel on a path at arc distance d, facing along it (back=True: facing back along it)"""
    p, tg = tr.at(d); dx = -tg if back else tg
    hd = 0.0 if dx.x >= 0 else math.pi
    if abs(dx.x) < 0.25 and abs(dx.z) > 0.5: hd = _LASTHD.get(id(s), hd)      # 13 Dec: in a vertical shaft keep the heading she had (no flips)
    _LASTHD[id(s)] = hd
    pitch = max(-0.85, min(0.85, math.atan2(-dx.z, max(0.2, abs(dx.x)))))      # and never more than ~50 deg nose-down/up (no somersaults)
    S(s, kind, t, p, hd, scale, pitch=pitch, **kw)
_LASTHD = {}
RECORD = None                                                    # [frame] while recording the choreography for the bake
PLAN = None                                                      # snake_head(T): run snake_act in plan mode (no posing)
_SMTR = {}
JAW_AX = (float(OPT.get('jawx', -0.6)), 0.0, 0.0)          # v5d: smaller gape, the big one stretched his face
def _smooth_tr(tr):
    """v5c (aadi: snake sliding into the hole is jerky): Chaikin-rounded copy of a snake track, so the body bends through
    corners (door mouths, tunnel bends) instead of kinking; ends kept, so arc distances barely change"""
    k = id(tr)
    if k not in _SMTR:
        P0 = [Vector(p) for p in tr.p]; P = [P0[0]]
        for a_, b_ in zip(P0[:-1], P0[1:]):                      # v5d (aadi: body cut through the mud beside the door): densify first,
            n_ = max(1, int((b_ - a_).length / 0.05 + 0.999))      # so the rounding stays inside the hole mouth (<~0.04) instead of
            P += [a_.lerp(b_, (j + 1) / n_) for j in range(n_)]    # cutting the surface->shaft corner through solid soil
        for _ in range(3):
            if len(P) < 3: break
            Q = [P[0]]
            for a_, b_ in zip(P[:-1], P[1:]): Q += [a_.lerp(b_, 0.25), a_.lerp(b_, 0.75)]
            Q.append(P[-1]); P = Q
        _SMTR[k] = rigs.Track(P, tr.d0)
    return _SMTR[k]
def SN(tr, d, amp=0.035, lam=0.62, lift=0.0, up=0.0, so=False):
    tr = _smooth_tr(tr)
    if PLAN is not None: PLAN.append(tr.at(d)[0]); return
    if RECORD: return
    rigs.sn_follow(sn, tr, d, amp=amp, lam=lam, scale=SNS, lift=lift, surf_boost=3.6, surf_only=so); rigs.rattle(sn, up); show(snake.objects(sn))
    if 114.95 <= sc.frame_current / FPS - 1.0 / FPS < 117.0: SHOWN.discard(sn['tongue'].name)   # lookbook v5e: no tongue line across her during the bite
    jb = sn['arm'].pose.bones.get('jaw_95')
    if jb is not None:                                             # v5d: jaw opens for the strike (wide gape, fangs show)
        Tn = sc.frame_current / FPS - 1.0 / FPS; g = ease(seg(Tn, 115.0, 115.2)) * (1 - ease(seg(Tn, 116.75, 117.0)))
        jb.rotation_mode = 'XYZ'; jb.rotation_euler = (JAW_AX[0] * g, JAW_AX[1] * g, JAW_AX[2] * g)
        if g > 0.3: DEB_ON.extend(o.name for o in sn.get('fangs', []))
def SN_clip(clip, t, pos, heading, speed=1.0, up=0.85):
    if PLAN is not None: PLAN.append(Vector(pos)); return
    f = sc.frame_current; rigs.sn_clip(sn, clip, f - int(t * FPS * speed), 1.0)
    raise RuntimeError('SN_clip retired in v5')
def debris(origin, direction, t, rate=1.8, spread=0.45, speed=1.0, n=14, g=-3.2, life=0.45, offset=0):
    origin = Vector(origin); direction = Vector(direction).normalized(); rr = random.Random(7)
    side = direction.cross(V(0, 0, 1)); side = side.normalized() if side.length > 1e-4 else V(0, 1, 0)
    for i in range(n):
        o = DEB[(offset + i) % len(DEB)]; ph = (t * rate + i / n) % 1.0; tau = ph * life
        v = direction * speed * rr.uniform(0.7, 1.2) + V(0, 0, rr.uniform(0.5, 1.2)) + side * rr.uniform(-spread, spread)
        o.location = origin + v * tau + V(0, 0, 0.5 * g * tau * tau); s = 1.0 - ph ** 3; o.scale = (s, s, s); DEB_ON.append(o.name)
def spray(pos, fwd, t, n=26, k=1.0, offset=0, pile=True):
    """v4f dig (aadi: tunnel dig not good): chunky clods scraped from the face by the front paws shoot back low under
    her belly and out between the hind legs, crumbs drop off the face in front of her nose, and the loose dirt she
    throws back piles up behind her"""
    fwd = Vector(fwd); fwd.z = 0 if abs(fwd.z) < 0.6 else fwd.z; fwd = fwd.normalized() if fwd.length > 1e-4 else V(1, 0, 0)
    pos = Vector(pos)
    debris(pos + fwd * 0.1 + V(0, 0, 0.03), -fwd * 1.0 + V(0, 0, 0.28), t, rate=2.4, spread=0.22, speed=1.15 * k, n=n, g=-4.0, life=0.5, offset=offset)
    for j in range(4):                                             # crumbs breaking off the face ahead of her nose
        o = DEB[(offset + n + j) % len(DEB)]; ph = (t * 1.7 + j / 4) % 1.0
        o.location = pos + fwd * (0.19 + 0.02 * j) + V(0, 0.01 * j, 0.12 - 0.16 * ph * ph); s_ = 1.2 * (1 - ph ** 4); o.scale = (s_, s_, s_); DEB_ON.append(o.name)
    if pile and abs(fwd.z) < 0.6:                                  # the growing heap of loose dirt behind her
        for j in range(8):
            o = DEB[(offset + n + 4 + j) % len(DEB)]; a_ = j * 2.4
            o.location = pos - fwd * (0.33 + 0.05 * math.cos(a_)) + V(0, 0.03 * math.sin(a_), 0.012 + 0.012 * (j % 3)); o.scale = (1.9, 1.9, 1.3); DEB_ON.append(o.name)
def label(text, pos, t_in=0.0, kind='label'):
    SH.setdefault("labels", []).append((text, pos if isinstance(pos, str) else Vector(pos), t_in, kind))
def bubble(text, pos, t_in=0.0): label(text, pos, t_in, 'bubble')
def cue(name): SH.setdefault('cues', []).append(name)

# ---------------- the story: world state by time ----------------
DIG_MAIN = [8.45, 8.85, 9.25, 9.65, 10.05, 10.45]           # 6 dig bursts down the main tunnel (one per placement + SFX)
def soil_state(T):
    if T < OPEN_T[0]: return 'none'
    if T < 1.75: return 'home%d' % max(i for i, t0 in enumerate(OPEN_T) if T >= t0)
    if T < DIG_MAIN[0]: return 'home'
    for i in range(5, -1, -1):
        if T >= DIG_MAIN[i]: break
    if T < 11.7: return 'dig%d' % i
    if T < SH_T[0]: return 'deep'
    for i in range(5, -1, -1):
        if T >= SH_T[i]: break
    if T < 30.0: return 'short%d' % i if i < 5 else 'short'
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
    loop = T >= 131.1
    soil = soil_state(T) if not loop else 'none'
    m = 0.0
    for i, t0 in enumerate(MOUND_STEPS):
        if T >= t0: m = 0.2 + 0.8 * (i + ease((T - t0) / 0.25)) / len(MOUND_STEPS)
    if loop: m = 0.0
    wall = 0.0 if T < 23.3 else (ease(seg(T, 23.3, 25.2)) if T < 27.75 else 0.0)
    plug = 0.0 if T < 123.9 or loop else ease(seg(T, 123.9, 125.3))
    esc = 0.0 if loop else esc_count(T)
    SPLUG.hide_render = plug < 0.02; SPLUG.scale = (1.0, 1.0, max(plug, 0.02))          # v5d: the cut shaft fills from the bottom up
    gsdio.state(soil, mound=m, plug=plug, wall=wall, esc=esc, nest=T >= 11.9 and not loop,
                ruler=9.3 <= T < 10.45, lenbar=10.45 <= T < 11.8)
    Wl = gsdio.H['wall']; Wl.location = (gsdio.WALL[0], gsdio.Y_IN, gsdio.WALL[1]); Wl.rotation_euler = (0, 0, 0)
    if 27.75 <= T < 28.35 and not loop:                             # v5c: his head bursts the wall: it tips over, breaks up and crumbles away (no squash)
        k = seg(T, 27.75, 28.35); Wl.hide_render = False; sz = 1.0 - ease(k) * 0.95
        Wl.scale = (sz, sz, sz); Wl.location = (gsdio.WALL[0] + 0.12 * ease(k), gsdio.Y_IN, gsdio.WALL[1] - 0.09 * ease(k)); Wl.rotation_euler = (0, -1.1 * ease(k), 0)
        debris(V(gsdio.WALL[0] + 0.04, Y, gsdio.WALL[1]), V(1, 0, 0.25), T - 27.75, rate=1.6, speed=0.7, n=14, life=0.45)
    # v5c (aadi: colour must stay constant): one fixed daylight grade for the whole film, no dusk
    sky.set_state('day'); sun.energy = 3.5
    HEAT.outputs[0].default_value = 0.0 if T < 50.7 or T > 56.5 else ease((T - 50.7) / 0.8) * (1 - ease((T - 56.0) / 0.5))

# ---------------- actors (each a function of global time T) ----------------
def dig_front(T):
    """distance along the main tunnel the hero has dug to: each dig burst opens the next stretch of soil and she
    scurries into it over 0.3 s (no jumps), then digs on at the new front"""
    K = (0.15, 0.3, 0.45, 0.6, 0.75, 0.9); k = 0.0
    for i, t0 in enumerate(DIG_MAIN):
        if T >= t0: k = (K[i - 1] if i else 0.12) + (K[i] - (K[i - 1] if i else 0.12)) * ease((T - t0) / 0.3)
    if T >= 11.7: k = 0.9 + 0.1 * ease((T - 11.7) / 0.3)
    return k
def open_d(T):
    """v5 (aadi: the hole only gets bigger as she digs): her body follows the shaft's dig front down, burst by burst"""
    d = D_OPEN
    for i, t0 in enumerate(OPEN_T):
        if T >= t0: d = lerp(OPEN_D[i - 1] if i else D_OPEN, OPEN_D[i], ease((T - t0) / 0.18))
    return d
def hero_act(T):
    t = T
    if T < 1.75:                                                   # opening: digs the door shaft down, the hole growing ahead of her nose
        d = open_d(T); S_track(hero, 'dig', t, TR_HOME, d); p, tg = TR_HOME.at(d)
        spray(p, tg, t); return
    if T < 4.7:                                                    # into the new room, turns to the pups
        d = lerp(OPEN_D[-1], TR_HOME.L - 0.05, ease((T - 1.75) / 1.0))
        if T < 2.9: S_track(hero, 'walk', t, TR_HOME, d)
        else: S(hero, 'stand', t, TR_HOME.at(TR_HOME.L)[0], lerp(0.0, math.pi - 0.55, ease(seg(T, 2.95, 3.9))), look=0.3 * seg(T, 3.9, 4.3))   # 13 Dec: one slow turn
        return
    if T < 8.1:                                                    # snake comes in: she backs into the room's end, alert
        S(hero, 'alert', t, TR_HOME.at(TR_HOME.L)[0], math.pi - 0.55, look=0.0); return     # v5d: 3/4 to camera so her face reads (pi+0.55 faced the wall)
    if T < 11.9:                                                   # digs the long tunnel in bursts, pups behind her
        d = deep_d(T)
        if T < 8.85: S_track(hero, 'walk' if T > 8.15 else 'alert', t, TR_DEEP, d); return
        S_track(hero, 'dig', t, TR_DEEP, d); p, tg = TR_DEEP.at(d); spray(p, tg, t); return
    if T < 13.6:                                                   # in the pups' room
        S(hero, 'stand', t, V(7.3, Y, gsdio.room_floor(gsdio.R_NEST, 7.3)), 0.0, look=0.2); return
    if T < 20.65:                                                  # she slipped back to the little home room near the door to guard
        if T < 20.0: return                                        # v5d (aadi: 'another squirrel' sat in the old room at "dark crawl"): unseen till the shortcut
        S(hero, 'alert', t, TR_HOME.at(TR_HOME.L)[0], math.pi if T < 20.2 else 0.0, look=-0.3 + 0.15 * math.sin(T)); return
    if T < 22.0:                                                   # v4e: digs the shortcut out of the home room's far wall (followable)
        d = max(0.05, sh_front(T) - 0.16); S_track(hero, 'dig', t, TR_SH, d)
        p, tg = TR_SH.at(d); spray(p, tg, t); return
    if T < 23.1:                                                   # races ahead of him out of the shortcut into the main tunnel
        if T < 22.55: S_track(hero, 'run', t, TR_SH, lerp(TR_SH.L - 0.32, TR_SH.L, ease(seg(T, 22.0, 22.55))))
        else: S_track(hero, 'run', t, TR_MAIN, lerp(s_at_x(TR_MAIN, 4.72), S_WALL + 0.5, ease(seg(T, 22.55, 23.05))), back=True)
        return
    if T < 25.5:                                                   # packs the wall across his path (facing him)
        S_track(hero, 'pack', t, TR_MAIN, S_WALL + 0.5, back=True)
        p, _ = TR_MAIN.at(S_WALL + 0.06); debris(p + V(0, 0, 0.06), V(-1, 0, -0.2), t, rate=1.2, speed=0.4, n=6, life=0.25); return
    if T < 29.45:                                                  # runs to the pups, waits in the nest
        if T < 27.0: S_track(hero, 'run', t, TR_MAIN, lerp(S_WALL + 0.5, S_NEST, ease(seg(T, 25.5, 27.0)))); return
        S(hero, 'alert', t, V(7.3, Y, gsdio.room_floor(gsdio.R_NEST, 7.3)), math.pi, look=0.25 * math.sin(T * 2)); return
    if T < 31.2:                                                   # digs the back tunnel out of the pups' room
        k = seg(T, 29.6, 31.0); d = lerp(0.1, TR_BACK.L - 0.9, k); S_track(hero, 'dig', t, TR_BACK, d)
        p, tg = TR_BACK.at(d); spray(p, tg, t); return
    if T < 37.0:                                                   # leads the pups out, sits in the sun by the back door
        d = lerp(TR_BACK.L - 0.9, TR_BACK.L - 0.7, ease(seg(T, 31.2, 32.0)))
        if T < 32.0: S_track(hero, 'run', t, TR_BACK, d)
        else: S(hero, 'alert', t, TR_BACK.at(TR_BACK.L - 0.7)[0], -math.pi / 2 - 0.3, look=0.4 * math.sin(T * 1.3))
        return
    if T < 41.6: return                                            # (inside, unseen)
    if 43.15 <= T < 43.6:                                          # 13 Dec (aadi: no elevator): walks up out of the door and onto the grass
        S_track(hero, 'walk', t, TR_PEEKOUT, TR_PEEKOUT.L * ease(seg(T, 43.15, 43.6))); return
    if T < 43.15:                                                  # peeks out of the front door, sees him, ducks
        up = ease(seg(T, 41.7, 42.1)) * (1 - ease(seg(T, 42.85, 43.1)))
        S(hero, 'peek', t, V(0.0, Y, -0.22 + 0.2 * up), -math.pi / 2, look=0.8); return
    if T < 46.9:                                                   # carries dirt out and kicks it onto the mound, step by step
        i = max([0] + [j for j, t0 in enumerate(MOUND_STEPS) if T >= t0 - 0.3])
        u = (T - (MOUND_STEPS[i] - 0.3)) / 0.6 if i else (T - 43.6) / 0.45
        x = lerp(-0.25, gsdio.MOUND_X + 0.42, ease(min(1, u * 1.6)))
        S(hero, 'dig' if u > 0.55 else 'run', t, V(x, Y, 0.0), 0.0 if u > 0.55 else math.pi)
        if u > 0.55: spray(V(x, Y, 0.0), V(1, 0, 0), t, n=22)
        return
    if T < 48.8:                                                   # climbs the mound and stands on top
        k = ease(seg(T, 46.95, 47.8)); p = V(gsdio.MOUND_X + 0.42, Y, 0.0).lerp(MOUND_TOP, k)
        S(hero, 'run' if k < 1 else 'watch', t, p, math.pi if k < 1 else -0.25, pitch=-0.5 * (1 - k) * (k > 0)); return
    if T < 50.2: S(hero, 'watch', t, MOUND_TOP, -0.25, look=-0.5); return
    if T < 57.7: S(hero, 'flag', t, MOUND_TOP, -0.25, look=-0.4); return
    if T < 60.9: S(hero, 'alert', t, MOUND_TOP, -0.5, look=0.3 * math.sin(T)); return
    if T < 63.65:                                                  # goes out eating in the grass by the door
        if T < 61.8: S(hero, 'run', t, MOUND_TOP.lerp(EAT, ease(seg(T, 60.9, 61.8))), 0.0, pitch=0.3 * (1 - seg(T, 60.9, 61.4))); return
        S(hero, 'stand' if T < 63.3 else 'alert', t, EAT, -math.pi / 2 + 0.3, look=0.6 if T > 63.3 else 0.0); return
    # v5c (aadi): she is NOT with the snake. She sits by the front door, finds the old shed skin there, carries it in
    if T < 66.95: S(hero, 'alert', t, EAT, -math.pi / 2 + 0.3, look=0.3 * math.sin(T * 1.5)); return
    if T < 69.75:
        if T < 67.6: S(hero, 'run', t, EAT.lerp(SKIN_AT - V(0.12, 0, 0), ease(seg(T, 66.95, 67.6))), 0.0); return
        if T < 67.95: S(hero, 'stand', t, SKIN_AT - V(0.12, 0, 0), 0.0, pitch=0.35); return
        S_track(hero, 'run', t, TR_SKIN, drag_d(T)); return
    if T < 70.5: S(hero, 'stand', t, SKIN_NEST, math.pi - 0.3, pitch=0.25, look=0.12 * math.sin(T * 16)); return     # v5d: chews it in the nest on all fours (no bunched paws)
    if T < 76.4: S(hero, 'lick', t, SKIN_NEST, math.pi + 0.2, side=1 if (T % 1.6) < 0.8 else -1); return
    if T < 78.9: return                                            # (leads the pups up through the tunnels, unseen)
    if T < 82.6:                                                   # pops out of the front door first, then sits by the pups
        k = ease(seg(T, 78.9, 79.4)); S(hero, 'run' if k < 1 else 'alert', t, V(0.0, Y, -0.22).lerp(V(0.15, Y - 0.12, 0.0), k), 0.0, look=-0.6 + 0.1 * math.sin(T), pitch=-0.8 * (1 - k)); return
    if T < 88.4:                                                   # v4e: digs the 20 escape holes ONE BY ONE across the field
        pos, hd, kind, i, k = esc_route(T); S(hero, kind, t, pos, hd)
        if kind == 'dig': spray(pos + V(math.cos(hd), math.sin(hd), 0) * 0.1, V(math.cos(hd), math.sin(hd), 0), t, n=18, offset=i * 7)
        return
    if T < 89.3:                                                   # runs back to her pups by the door
        a = V(*gsdio.ESC_SPOTS[-1], 0.0) + V(0.12, 0, 0); k = ease(seg(T, 88.4, 89.2))
        S(hero, 'run' if k < 1 else 'alert', t, a.lerp(V(-0.25, Y, 0.0), k), math.atan2(Y - a.y, -0.25 - a.x) if k < 1 else -0.4, look=0.5 * math.sin(T * 1.5)); return
    if T < 92.9: S(hero, 'screech' if T < 91.0 else 'alert', max(0.0, T - 89.4), V(-0.25, Y, 0.0), -0.2); return
    if T < 98.1:                                                   # down inside, hunted: backs toward the door junction
        d = lerp(S_DOOR_MAIN + 1.4, S_DOOR_MAIN + 0.7, ease(seg(T, 95.5, 97.8))); S_track(hero, 'alert' if T < 95.5 else 'walk', t, TR_MAIN, d); return
    if T < 100.3:                                                  # digs through to the neighbours
        k = seg(T, 98.3, 99.9); d = lerp(0.05, TR_JOIN.L - 0.8, k); S_track(hero, 'dig', t, TR_JOIN, d)
        p, tg = TR_JOIN.at(d); spray(p, tg, t); return
    if T < 101.2: S_track(hero, 'screech', max(0.0, T - 100.4), TR_JOIN, TR_JOIN.L - 0.8, back=True); return
    if T < 103.6:                                                  # leads the colony back along the join tunnel
        S_track(hero, 'run', t, TR_COL, lerp(s_at_x(TR_COL, TR_JOIN.at(TR_JOIN.L - 0.8)[0].x), s_at_x(TR_COL, SN_FIGHT.x - 0.27), ease(seg(T, 101.2, 103.3)))); return
    if T < 106.6:                                                  # v4e: front of the colony: kicks sand, then BITES his face twice
        d = FIGHT_D
        for tb in BITES: d += 0.13 * math.sin(math.pi * seg(T, tb, tb + 0.42))              # lunge in, teeth on his snout, back
        bi = [tb for tb in BITES if tb <= T < tb + 0.48]
        kind = 'bite' if bi else ('kick' if T < BITES[0] else 'alert')
        S_track(hero, kind, (T - bi[0]) if bi else t, TR_MAIN, d)
        if kind == 'kick': p, tg = TR_MAIN.at(d); debris(p + tg * 0.12 + V(0, 0, 0.04), tg + V(0, 0, 0.15), t, speed=1.1, n=16)
        return
    if T < 112.95: return                                          # inside
    # v5c2: one continuous stretch, always facing LEFT (away from his coil on the right): no 180-degree flips, no jumps
    OUT = V(-0.04, Y, 0.0); PK = V(-0.24, Y, 0.0)
    if T < 115.1:                                                  # v5d (aadi: no pop-up): she WALKS up the door shaft from the home room and out
        if T < 114.6: S_track(hero, 'walk', t, TR_STEP, TR_STEP.L * ease(seg(T, 112.95, 114.6))); return
        S(hero, 'stand', t, OUT, math.pi, look=0.4 * math.sin((T - 114.6) * 6)); return
    # the SNAKE bites: his fangs land in her flank from behind; v5d: she stays on all fours (no bunched paws), flinches on contact
    if T < 119.3:
        fl = math.sin(math.pi * seg(T, 115.28, 115.7))
        S(hero, 'stand', t, OUT, math.pi, pitch=-0.35 * fl, look=0.25 * math.sin(T * 7) if T < 116.7 else 0.1 * math.sin(T * 4)); return
    if T < 121.9:                                                  # kicks sand back into his eyes with her hind feet
        S(hero, 'kick', t, OUT, math.pi); debris(OUT + V(0.12, 0, 0.04), V(1, 0, 0.35), t, speed=1.3, n=14); return
    if T < 123.4: S(hero, 'alert', t, OUT, math.pi, look=-0.3); return
    if T < 125.7:                                                  # v5d (aadi: 'door shut' had no logic): she TURNS to face the door
        k = ease(seg(T, 123.4, 123.85))                            # (through facing the camera, no flip) and shoves dirt INTO it with
        S(hero, 'run' if k < 1 else 'pack', t, OUT.lerp(PK, k), math.pi + math.pi * k)   # her forepaws until the hole is a flat plug
        if k >= 1 and T < 125.3: debris(PK + V(0.1, 0, 0.04), V(1, 0, -0.55), t, rate=2.6, speed=0.6, n=18, life=0.4)
        return
    if T < 129.5: S(hero, 'alert', t, PK, -0.35, look=0.3 * math.sin(T)); return
    if T < 129.8: S(hero, 'run', t, PK.lerp(TR_HOME.at(D_OPEN - 0.12)[0], ease(seg(T, 129.5, 129.8))), 0.0); return
    loop_dig(T); return
TR_PEEKOUT = TK([V(0.0, Y, -0.22), V(0.005, Y, -0.1), V(-0.03, Y, -0.01), V(-0.1, Y, 0.0), V(-0.25, Y, 0.0)])
TR_STEP = TK([V(0.58, Y, gsdio.HOME_FLOOR + 0.01)] + list(reversed(tun(gsdio.T_HOME))) + [V(0.0, Y, 0.0), V(-0.04, Y, 0.0)])
def loop_dig(T):
    """v4e loop: from 129.8 she digs at the very spot (and dig phase) of frame 1, so the cycle runs on unbroken"""
    t = T - (NF - 1) / FPS; S_track(hero, 'dig', t, TR_HOME, D_OPEN - 0.12 * (1 - seg(T, 129.8, END)))   # 13 Dec: creeps forward as she digs (dig in place froze), lands on frame 1's spot
    if T > 129.9: p, tg = TR_HOME.at(D_OPEN); spray(p, tg, t)

# snake tracks
_IN_A = surf(2.6, 0.30, z=0.02, n=14) + [V(0.22, Y, 0.015), V(0.14, Y, -0.01), V(0.08, Y, -0.05), V(0.04, Y, -0.11), V(0.025, Y, -0.17)]   # 13 Dec (aadi: redo the entry fresh)
TR_IN = TK(_IN_A + [V(0.03, Y, -0.25), V(0.09, Y, -0.32), V(0.2, Y, -0.385), V(0.34, Y, -0.45), V(0.52, Y, gsdio.HOME_FLOOR + 0.02)], 0.0)          # 4.8-7.7: in after her
D_IN_HOLE = TK(_IN_A[:-3]).L                                       # head at the hole mouth (x ~0.1)
TR_OUT_L = TK([V(0.5, Y, gsdio.HOME_FLOOR + 0.01)] + list(reversed(tun(gsdio.T_HOME))) + surf(0.0, -2.6, y=Y + 0.25, n=10))
TR_CRAWL = TK(surf(-2.8, -0.05, y=Y, n=10) + P_MAIN[1:])                          # back in through the front door, along the tunnel
S_CRAWL_DOOR = s_at_x(TR_CRAWL, 0.0)
def crawl_d(T):
    """head distance along TR_CRAWL: in at 13.7, 'one foot at a time' through the dip, stopped by the wall, through it, into the nest"""
    a = S_CRAWL_DOOR - 0.3; door = S_CRAWL_DOOR; dip = s_at_x(TR_CRAWL, 2.5); wall = s_at_x(TR_CRAWL, gsdio.WALL[0] - 0.12); nest = s_at_x(TR_CRAWL, 7.45)
    if T < 13.7: return a
    v = (dip - a) / 6.9; d206 = min(a + v * 4.0 + 2 * v * 2.9, wall - 0.45)          # 13 Dec (aadi: keep the tension): 2x speed from 17.7
    if T < 17.7: return a + v * (T - 13.7)
    if T < 20.6: return min(a + v * 4.0 + 2 * v * (T - 17.7), d206)
    if T < 25.6: return lerp(d206, wall, ease(seg(T, 20.6, 25.6)) * 0.98)
    if T < 27.75: return wall + 0.015 * math.sin(T * 9)
    if T < 32.9: return lerp(wall, nest, ease(seg(T, 27.75, 32.9)))
    return nest + 0.08 * math.sin((T - 32.9) * 2.5)
TR_WATCH = TK([V(5.2, Y + 1.6, 0.0), V(4.2, Y + 1.2, 0.0), V(3.0, Y + 0.8, 0.0), V(2.0, Y + 0.45, 0.0), V(1.0, Y + 0.25, 0.0)])   # v5d: starts far off in the tall grass
TR_HOLE = TK(surf(7.5, 5.22, y=Y, n=10) + P_ESCA[1:] + list(reversed([p for p in P_MAIN if 1.0 < p.x < 5.2])))
S_HOLE_DOOR = s_at_x(TR_HOLE, 5.22)
SN_FIGHT = TR_HOLE.at(TR_HOLE.L - 0.5)[0]                         # where his head sits while the colony fights him
FIGHT_D = s_at_x(TR_MAIN, SN_FIGHT.x - 0.27)
# v4e (aadi: no pops between snake animations): every snake move is ONE continuous follow on a track. Coils are spiral
# stretches of the track (the body winds into them behind the head), strikes/leaves are branches off the coil centre.
def spiral(c, r0=0.4, r1=0.16, L=1.0, a0=0.0, dz=0.06, ccw=1):          # v5: loose enough that the turns never merge into a blob
    n = max(1.2, L / (2 * math.pi * (r0 + r1) / 2)); N = int(n * 28); out = []
    for k in range(N + 1):
        u = k / N; th = a0 + ccw * 2 * math.pi * n * u; r = r0 + (r1 - r0) * u
        out.append(V(c.x + r * math.cos(th), c.y + r * math.sin(th), c.z + dz * n * u))
    return out
def d_near(tr, x, lo=0.0, hi=None):
    hi = tr.L if hi is None else hi; best = (9, lo)
    for k in range(400):
        d = lo + (hi - lo) * k / 399; best = min(best, (abs(tr.at(d)[0].x - x), d))
    return best[1]
# v5d (aadi: coil like the FIRST animatic): tight neat flat coil, neck rising from the centre, head raised and FACING THE FRONT DOOR
_DD = V(0.0 - GRASS_COIL.x, Y - GRASS_COIL.y, 0.0).normalized()
_SP = spiral(GRASS_COIL, r0=0.24, r1=0.085, L=SNL * 0.72, a0=math.pi, dz=0.012)
_AMB = list(reversed(tun(gsdio.T_HOME))) + surf(0.06, 0.7, y=Y + 0.1, n=6) + _SP + [
    _SP[-1] + V(0, 0, 0.05), GRASS_COIL + _DD * 0.03 + V(0, 0, 0.12), GRASS_COIL + _DD * 0.10 + V(0, 0, 0.19), GRASS_COIL + _DD * 0.18 + V(0, 0, 0.2)]   # lookbook v5e: head held UP, aimed at the door
D_AMB_C = TK(_AMB).L
_C1 = _AMB[-1]
TR_AMB = TK(_AMB + [_C1 + _DD * 0.15 + V(0, 0, -0.06), V(0.5, Y + 0.75, 0.0), V(0.9, Y + 1.8, 0.0), V(1.5, Y + 3.0, 0.0)])   # leaves into the tall grass behind
_LAST = surf(7.5, 5.22, y=Y, n=10) + surf(5.0, 1.25, y=Y + 0.16, n=12) + spiral(COIL, L=SNL * 0.8, a0=0.0)
D_LAST_C = TK(_LAST).L; _C2 = _LAST[-1]
TR_LAST = TK(_LAST + [_C2 + V(-0.07, -0.03, 0.06), V(0.2, Y + 0.01, 0.08)])     # v5c2: fangs stop AT her rump (she sits at x -0.04 facing left)
D_STRIKE = TR_LAST.L
_STRK = {}
def strike_track():
    """coil -> her rump: the last point is her tail root this frame (pulled 3 cm back so the fangs touch, not sink in)"""
    bpy.context.view_layer.update(); arm = hero['arm']; pb = arm.pose.bones.get('hips') or arm.pose.bones.get('tail')
    p = arm.matrix_world @ pb.head; p = Vector((p.x + 0.085, Y - 0.04, p.z + 0.05))   # lookbook v5e: head OUTSIDE her rump, only the fangs touch     # v5d: her flank on the CAMERA side, so the fangs read
    key = (round(p.x, 3), round(p.z, 3))
    if key not in _STRK: _STRK[key] = TK(_LAST + [_C2 + V(-0.07, -0.06, 0.07), p + V(0.07, 0.0, 0.07), p])   # last stretch straight along -x: the head points INTO her rump
    return _STRK[key]
TR_LV = TK(_LAST + [_C2 + V(0.12, 0.03, 0.04), V(1.6, Y + 0.3, 0.0), V(3.6, Y + 0.3, 0.0)])
# follows the pups' smell round to the BACK door and down into the pups' room (aadi: through a different outside door)
TR_SCENT = TK([V(7.75, Y, gsdio.room_floor(gsdio.R_NEST, 7.75) + 0.05)] + P_BACK[1:-9] + surf(8.8, 6.2, y=Y, z=0.06, n=10))
TR_SMELL2 = TK(surf(5.6, 8.8, y=Y, n=12) + list(reversed(P_BACK[:-9])))
D_BD = 3.2; D_NEST_HEAD = d_near(TR_SMELL2, 7.98, D_BD + 0.3)
TR_LEAVE = TK(surf(0.7, 0.7, n=1) + surf(0.7, 3.4, y=Y + 0.3, n=10))
def snake_act(T):
    t = T
    if T < 4.8: return
    if T < 7.75:                                                   # slides right in after her
        # 13 Dec (aadi: entry late + glitchy): head reaches the hole mouth ON "slides" (6.26), then pours steadily down the shaft centre
        v = (D_IN_HOLE - SNL * 0.6) / (6.26 - 4.8)                 # ONE steady speed: head at the hole mouth on "slides" (6.26)
        d = min(SNL * 0.6 + v * (T - 4.8), TR_IN.L - 0.1)
        SN(TR_IN, d, amp=0.032, lam=1.05, lift=0.0, so=True); return           # 14 Dec (aadi): S-slither on the ground, straight down the shaft
    if T < 8.6:                                                    # backs out (she's gone deeper) and slips off into the grass
        SN(TR_OUT_L, lerp(SNL * 0.7, TR_OUT_L.L, ease(seg(T, 7.75, 8.55))), amp=0.032, lam=1.05, so=True); return
    if T < 13.6: return
    if T < 35.2:
        d = crawl_d(T); lift = 0.05 if 26.5 < T < 27.7 else (0.03 if T > 32.9 else 0.0)
        SN(TR_CRAWL, d, amp=0.02 if 20.6 < T < 25.6 else 0.035, lift=lift); return
    if T < 37.0: return                                            # (backs out unseen)
    if T < 56.9:                                                   # comes up out of the front door and winds into a coil in the grass
        d = lerp(1.0, D_AMB_C, ease(seg(T, 37.1, 40.0))) + (0.006 * math.sin(T * 1.7) if T > 40.0 else 0.0)
        SN(TR_AMB, d, amp=0.03 if T < 40.0 else 0.0, lift=0.03 if T < 40 else 0.03 + 0.006 * math.sin(T * 1.3), up=0.85 if T < 54.9 else 0.5); return
    if T < 58.4:                                                   # slides away: the coil unwinds behind the head (no clip pop)
        SN(TR_AMB, lerp(D_AMB_C, TR_AMB.L + 0.3, ease(seg(T, 56.95, 58.4))), amp=0.035, lift=0.02); return
    if T < 60.85: return
    if T < 69.3:                                                   # round to the back door, down to the pups; she drives him out
        if T < 64.6: d = lerp(SNL * 0.75, D_NEST_HEAD - 0.25, ease(seg(T, 60.9, 64.6)))
        elif T < 65.9: d = lerp(D_NEST_HEAD - 0.25, D_NEST_HEAD, ease(seg(T, 64.6, 65.6)))
        elif T < 67.0: d = lerp(D_NEST_HEAD, D_BD - 0.1, ease(seg(T, 65.9, 67.0)))
        else: d = lerp(D_BD - 0.1, D_BD - 1.4, ease(seg(T, 67.0, 69.2)))
        SN(TR_SMELL2, d, lift=0.05 if 64.6 < T < 65.9 else 0.02, up=0.8 if T > 65.9 else 0.0); return
    if T < 76.4: return
    if T < 82.6:                                                   # watches from the grass, then creeps closer
        d = lerp(SNL * 0.7, TR_WATCH.L - 0.1, seg(T, 76.4, 82.4) * 0.35 + 0.65 * ease(seg(T, 76.4, 82.4)))   # v5d: one slow steady creep from far away, low in the grass
        SN(TR_WATCH, d, amp=0.025, lift=0.0); return
    if T < 92.9:
        if 89.4 < T < 91.6:                                        # lunges as the pups vanish
            SN(TR_WATCH, TR_WATCH.L - 0.1 + 0.35 * ease(seg(T, 90.95, 91.35)), lift=0.08); return
        SN(TR_WATCH, TR_WATCH.L - 0.1 + (0.35 if T > 91.6 else 0.0), amp=0.03, lift=0.04); return
    if T < 98.0:                                                   # slides into one of the new holes, hunts from the inside
        d = lerp(SNL * 0.5, S_HOLE_DOOR + 0.2, ease(seg(T, 92.95, 95.4))) if T < 95.4 else lerp(S_HOLE_DOOR + 0.2, TR_HOLE.L - 0.5, ease(seg(T, 95.4, 98.0)))
        SN(TR_HOLE, d, lift=0.03); return
    if T < 107.2:
        d = TR_HOLE.L - 0.5 + (0.12 * math.sin(T * 2) * (1 - seg(T, 102.8, 103.6)) if T < 103.6 else 0.0)
        for tb in BITES: d -= 0.09 * math.sin(math.pi * seg(T, tb + 0.08, tb + 0.4))        # recoils from each bite
        if T > 105.85: d = lerp(TR_HOLE.L - 0.5, S_HOLE_DOOR - 0.5, ease(seg(T, 105.85, 107.2)))   # backs out
        SN(TR_HOLE, d, lift=0.05 if 103.6 < T < 105.8 else 0.0); return
    if T < 109.3:                                                  # hopeless: lies flat outside the hole (same track, no pop)
        SN(TR_LAST, S_HOLE_DOOR - 0.5 + 0.01 * math.sin(T * 1.2), amp=0.035, lift=-0.0); return
    if T < 115.1:                                                  # tries one last thing: slides back to the front door and coils
        d = lerp(S_HOLE_DOOR - 0.5, D_LAST_C, ease(seg(T, 109.3, 112.4))) + (0.005 * math.sin(T * 1.7) if T > 112.4 else 0.0)
        SN(TR_LAST, d, amp=0.035 if T < 112.4 else 0.0, lift=0.02 if T < 112.4 else 0.05, up=0.85 if T > 112.4 else 0.0); return
    if T < 121.95:                                                 # strike: head shoots out of the coil, fangs in, pulls back
        if 115.05 <= T < 117.0:                                    # v5d (aadi, 10th time): jaws OPEN, fangs IN her flank, held through "...right into you"
            tr = strike_track()
            if T < 115.3: d = lerp(D_LAST_C, tr.L, ease(seg(T, 115.05, 115.3)))
            elif T < 116.7: d = tr.L
            else: d = lerp(tr.L, D_LAST_C, ease(seg(T, 116.7, 117.0)))
            SN(tr, d, amp=0.0, lift=0.0, up=0.6); return
        d = D_LAST_C
        if T > 120.25: d -= 0.06 * math.sin(math.pi * seg(T, 120.25, 120.9))                  # sand in his eyes: flinches
        SN(TR_LAST, d, amp=0.0, lift=0.05, up=0.6); return
    if T < 124.0:                                                  # slides away for good: unwinds out of the coil to the right
        SN(TR_LV, lerp(D_LAST_C, TR_LV.L + 2.0, ease(seg(T, 121.95, 124.0))), amp=0.04, lift=0.02); return

PUPS_HOME = [1.0, 1.11, 1.22]                                     # v5d: right of the shaft, so mum can walk up it past them
COPY_X = [0.26, 0.16, 0.76]                                        # v5c2: where the pups lick beside her in the home room
def pup_act(i, T):
    p_ = pups[i]; t = T + i * 0.37
    room = lambda x: V(x, Y, gsdio.HOME_FLOOR + 0.01)
    if T < 2.2 + 0.5 * i: return
    if T < 4.6 + 0.3 * i:                                         # 13 Dec (aadi: pups zipped past her): trot in one after another, behind her
        tr = TR_PUPIN0[i]; d = tr.L * seg(T, 2.2 + 0.5 * i, 4.6 + 0.3 * i) ** 0.9; S_track(p_, 'walk', t, tr, d, scale=PUP); return
    if T < 8.1:
        kind = 'stand' if T < 4.9 else 'alert'
        S(p_, kind, t, room(PUPS_HOME[i]), -math.pi / 2 - (0.5 if T > 5 else -0.3) + 0.25 * (i - 1), look=0.4 if T > 5 else 0.0, scale=PUP); return
    if T < 12.3:                                                   # 13 Dec: follow her out of the room and down the new tunnel, in a line
        tr, lj = TR_DEEPP[i]
        d = max(0.0, deep_d(T) + (lj - LJ) - 0.42 - 0.24 * i) if T < 11.7 else lerp(deep_d(11.7) + (lj - LJ) - 0.42 - 0.24 * i, lj + S_NEST + 0.1 - 0.2 * i - S_J, seg(T, 11.7, 12.3))
        if d <= 0.0: S(p_, 'alert', t, room(PUPS_HOME[i]), -math.pi / 2 - 0.5 + 0.25 * (i - 1), scale=PUP); return
        S_track(p_, 'run', t, tr, d, scale=PUP); return
    nx = [7.7, 7.85, 8.0][i]; nest = V(nx, Y, gsdio.room_floor(gsdio.R_NEST, nx))
    if T < 31.4: S(p_, 'alert' if T > 25.0 else 'stand', t, nest, -math.pi / 2 + 0.5 * (i - 1), scale=PUP); return
    if T < 33.0:                                                   # out the back tunnel behind her
        d = lerp(0.2, TR_BACK.L - 0.12 - 0.17 * i, ease(seg(T, 31.4 + 0.15 * i, 33.0))); S_track(p_, 'run', t, TR_BACK, d, scale=PUP); return
    if T < 37.2: S(p_, 'stand', t, TR_BACK.at(TR_BACK.L - 0.12 - 0.17 * i)[0], -math.pi / 2 + 0.25 * (i - 1), scale=PUP); return
    if T < 62.0: return
    nx = NEST_PUPS[i]; nest = V(nx, Y, gsdio.room_floor(gsdio.R_NEST, nx))
    if T < 76.4:                                                   # v4e: in the pups' room when the snake comes down the back tunnel
        if T < 64.6: S(p_, 'stand', t, nest, -math.pi / 2 + 0.3 * (i - 1), scale=PUP); return
        if T < 66.9:                                               # cower against the far wall, facing him
            S(p_, 'alert', t, nest + V(-0.05 * ease(seg(T, 64.6, 65.0)), 0, 0), 0.0, look=0.15 * math.sin(T * 6 + i), scale=PUP); return
        if T < 72.0:                                               # v5d (aadi): mum brings the skin to THEM; they watch her chew
            S(p_, 'stand', t, nest, 0.15 * (i - 1), look=0.2 * math.sin(T * 2 + i), scale=PUP); return
        S(p_, 'lick', t, nest, [-math.pi / 2 + 0.6, -math.pi / 2 + 0.3, -math.pi / 2 - 0.5][i], side=1 if ((T + 0.3 * i) % 1.6) < 0.8 else -1, scale=PUP); return
    sun_spot = V(0.45 + 0.22 * i, Y + 0.15 + 0.08 * i, 0.0)   # lookbook v5e: behind mum (she sits at x 0.15 on Y), never through her
    if T < 78.9: return
    if T < 90.95:                                                  # pop up out of the front door behind her, then sit in the sun
        k = ease(seg(T, 79.25 + 0.18 * i, 79.85 + 0.18 * i))   # lookbook v5e: after mum is clear of the door
        if k <= 0: return
        if k < 1: S(p_, 'run', t, V(0.0, Y, -0.2).lerp(V(0.02, Y + 0.02, 0.0), min(1, k * 2)).lerp(sun_spot, max(0, k * 2 - 1)), 0.0, pitch=-0.8 * max(0, 1 - k * 2), scale=PUP); return
        S(p_, 'stand' if T < 89.4 else 'alert', t, sun_spot, -math.pi / 2 + 0.5 * (i - 1), scale=PUP); return
    if T < 131.1:                                                  # v4e: every pup dives into the door and runs down to the home room
        tr = TR_PUPIN[i]; k = ease(seg(T, 91.0 + 0.12 * i, 92.3 + 0.12 * i))
        if k < 1: S_track(p_, 'run', t, tr, k * tr.L, scale=PUP); return
        S(p_, 'alert' if 93.0 < T < 106.6 else 'stand', t, tr.at(tr.L)[0], -math.pi / 2 - 0.4 + 0.2 * (i - 1), scale=PUP); return
TR_UPHOME = [TK([V(NEST_PUPS[i], Y, gsdio.room_floor(gsdio.R_NEST, NEST_PUPS[i]))] + [p for p in reversed(P_MAIN) if 0.3 <= p.x < 7.2] + [V(0.42, Y, gsdio.HOME_FLOOR + 0.01), V(COPY_X[i], Y, gsdio.HOME_FLOOR + 0.01)]) for i in range(3)]
TR_PUPIN0 = [TK(surf(-0.8, -0.02, n=6) + [p for p in tun(gsdio.T_HOME) if p.z < -0.005] + [V(0.45, Y + 0.07, gsdio.HOME_FLOOR + 0.01), V(PUPS_HOME[i] - 0.06, Y + 0.07, gsdio.HOME_FLOOR + 0.01), V(PUPS_HOME[i], Y, gsdio.HOME_FLOOR + 0.01)]) for i in range(3)]
TR_DEEPP = [_deep(PUPS_HOME[i]) for i in range(3)]
TR_PUPIN = [TK([V(0.45 + 0.22 * i, Y + 0.15 + 0.08 * i, 0.0), V(0.05, Y + 0.1, 0.0)] + tun(gsdio.T_HOME) + [V(PUPS_HOME[i], Y, gsdio.HOME_FLOOR + 0.01)]) for i in range(3)]
# v4e neighbours (aadi: show their tunnels + what they do, countable swarm, nobody in the walls): 5 squirrels on ONE
# floor track from their door tunnel, through their room and the new join tunnel into the main tunnel behind her
NBN = 5
TR_COL = TK(tun(gsdio.T_NBDOOR) + [V(-2.95, Y, gsdio.room_floor(gsdio.R_NB, -2.95))] + list(reversed(tun(gsdio.T_JOIN))) + [p for p in P_MAIN if 0.34 < p.x < 1.6])
D_NBROOM = s_at_x(TR_COL, -2.95)
# v5c (aadi: too cramped, more than one join): family A (nb0-2) in the roomy upper room, family B (nb3-4) in the deep room;
# B comes up the second, deep join tunnel at the same time
TR_COL2 = TK([V(-2.2, Y, gsdio.room_floor(gsdio.R_NB2, -2.2))] + tun(gsdio.T_JOIN2) + [p for p in P_MAIN if 0.9 < p.x < 1.6])
X_A = [-2.6, -3.0, -3.42]                                          # v5c2: family A spread across their room floor
TR_A = [TK([V(x, Y, gsdio.room_floor(gsdio.R_NB, x)), V(-2.55, Y, gsdio.room_floor(gsdio.R_NB, -2.55))] + list(reversed(tun(gsdio.T_JOIN))) + [p for p in P_MAIN if 0.34 < p.x < 1.6]) for x in X_A]
D_NB0 = [0.0, 0.0, 0.0, 0.05, 0.6]
_FB = s_at_x(TR_COL2, 0.55)
D_NB1 = [s_at_x(TR_A[i], SN_FIGHT.x - 0.27) - 0.45 * (i + 1) for i in range(3)] + [_FB, _FB - 0.5]
def nb_tr(i): return TR_A[i] if i < 3 else TR_COL2
def nb_d(i, T):
    return lerp(D_NB0[i], D_NB1[i], ease(seg(T, 101.3 + 0.12 * i, 103.4 + 0.12 * i)))
def nb_head(T): return nb_tr(2).at(nb_d(2, T))[0]
def nb_act(i, T):
    s_ = nbs[i]; t = T + 0.5 * i; sc_ = SQ * 0.95
    if 97.9 <= T < 101.25:                                         # at home in their room: eating, grooming, then they hear her
        kind = ['chew', 'lick', 'stand', 'chew', 'stand'][i] if T < 100.5 else 'alert'
        S_track(s_, kind, t, nb_tr(i), D_NB0[i], scale=sc_, side=1, look=0.3 * math.sin(T + i)); return
    if 101.25 <= T < 106.6:                                        # the whole colony comes running underground
        d = nb_d(i, T); moving = 101.3 + 0.12 * i < T < 103.4 + 0.12 * i
        if not moving and T > 103.4:
            d += 0.06 * math.sin(math.pi * seg(T, BITES[0] + 0.1 * i, BITES[0] + 0.1 * i + 0.4))
            kind = 'kick' if T < 105.4 else 'alert'
        else: kind = 'run' if moving else 'alert'
        S_track(s_, kind, t, nb_tr(i), d, scale=sc_); return
    if 125.8 <= T < 131.1:
        S_track(s_, 'stand', t, nb_tr(i), D_NB0[i], scale=sc_)

def props_act(T):
    """skin, scent puffs, venom, bits"""
    if 60.9 <= T < 64.6:                                          # v5d (aadi: smell too much + only above ground): 12 small faint puffs
        for i, o in enumerate(SCENT[:12]):                         # rise from the pups' nest up the back tunnel, out the door, to him
            u = ((T - 60.9) * 0.28 + i / 12) % 1.0; p, _ = TR_SCENT.at(TR_SCENT.L * u)
            o.location = p + V(0, 0.02, 0.07 + 0.025 * math.sin(i * 2.1 + T * 3)); s = 0.28 + 0.22 * math.sin(math.pi * u); o.scale = (s, s, s); DEB_ON.append(o.name)
    if 73.2 <= T < 76.4:                                          # whole home smells like snake: pale puffs filling the rooms and tunnels
        for i, o in enumerate(SCENT):                              # v5c: puffs in EVERY tunnel and room (home, main, shortcut, back, nest)
            trs = [(TR_MAIN, 10), (TR_HOME, 5), (TR_SHORT, 5), (TR_BACK, 6)]; j = i
            for tr, n in trs:
                if j < n: break
                j -= n
            p, _ = tr.at(tr.L * (j + 0.5) / n); o.location = p + V(0, 0, 0.08 + 0.03 * math.sin(T * 2 + i))
            s = ease(seg(T, 73.2 + 0.05 * i, 73.8 + 0.05 * i)) * 1.25; o.scale = (s, s, s); DEB_ON.append(o.name)
    if 60.9 <= T < 70.5:                                          # v4e: the old shed skin lies by the back door; she drags it down to the pups
        if T < 67.95: skin.location = SKIN_AT + V(0.1, 0, 0.03); skin.rotation_euler = (0, 0, 0.2); skin.scale = (0.55, 0.55, 0.55)
        else:
            p, tg = TR_SKIN.at(max(0.0, drag_d(T) - 0.14)); skin.location = p - tg * 0.08 + V(0, 0.01, 0.04)
            skin.rotation_euler = (0, -math.atan2(tg.z, tg.x), math.atan2(tg.y, tg.x)); skin.scale = (0.5, 0.45, 0.45)
        DEB_ON.append(skin.name)
    if 70.5 <= T < 72.6:                                          # v5d: chewed to pieces on the nest floor in front of her (bigger, camera side)
        base = SKIN_NEST + V(-0.17, -0.05, 0)
        for i, o in enumerate(SKINBITS):
            o.location = base + V(-0.1 + 0.05 * i, 0.0, 0.015 + 0.01 * abs(math.sin(T * 8 + i))); o.scale = (1.6, 1.0, 0.6); DEB_ON.append(o.name)
    if 27.75 <= T < 28.6:                                         # head bursts through the packed wall: dirt sprays forward
        debris(crawl_head(27.9) + V(0.05, 0.02, 0.03), V(1, 0, 0.4), T - 27.75, rate=1.4, spread=0.35, speed=0.9, n=16, life=0.5)

# labels / bubbles (spoken-word timed; post draws them: yellow tags with pointer lines, white speech bubbles)
def overlays(T):
    def L(t0, t1, text, pos, kind='label'):
        if t0 <= T < t1: label(text, pos, T - t0, kind)
    L(1.9, 3.1, 'PUPS', V(1.0, Y, gsdio.HOME_FLOOR + 0.12))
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
    L(52.6, 53.5, 'HEAT PITS', 'snake_head')
    L(53.65, 54.2, 'HEAT VISION', 'hero_head')
    L(54.0, 55.0, 'HOT TAIL', 'hero_tail')
    L(64.4, 66.4, 'TOO SMALL', V(7.42, Y, gsdio.NEST_FLOOR + 0.16))
    L(67.6, 69.2, 'SHED SKIN', 'skin')
    L(73.6, 75.6, 'SMELLS LIKE SNAKE', V(3.6, Y, -0.6))
    L(83.1, 84.3, 'ESCAPE HOLE', V(gsdio.ESC_SPOTS[0][0], gsdio.ESC_SPOTS[0][1], 0.1))
    L(84.56, 88.6, str(max(1, int(esc_count(T) + 1e-6))), V(1.0, 0.8, 0.1), 'count')      # v5d: live count of holes actually dug
    L(89.8, 91.0, 'CHIRP!', 'hero_head', 'bubble')
    L(94.7, 96.2, 'NEW HOLE', V(5.2, Y, 0.12))
    L(99.0, 100.4, 'NEIGHBOURS', V(-2.95, Y, -0.62))
    L(100.5, 101.6, 'SCREAM!', 'hero_head', 'bubble')
    L(101.7, 103.6, 'COLONY', V(-1.5, Y, -0.6))
    L(108.4, 109.9, '...', 'snake_head', 'bubble')
    L(115.6, 117.0, 'FANGS', 'snake_head')
    L(117.15, 119.3, 'VENOM-PROOF BLOOD', 'hero_head'); L(117.15, 119.3, '', 'hero_head', 'xray')
    L(120.3, 121.6, 'SAND!', 'snake_head', 'bubble')
    L(124.6, 126.0, 'DOOR SHUT', V(0.0, Y, 0.02))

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
HOME_C = V(0.82, Y, -0.32)
def join_head(T): return TR_JOIN.at(lerp(0.05, TR_JOIN.L - 0.45, seg(T, 98.3, 99.9)))[0]
def hb_pos(T):
    if T < 67.95: return EAT.lerp(SKIN_AT, ease(seg(T, 66.95, 67.6)))
    return TR_SKIN.at(drag_d(T))[0]
def HEATPOV(lens0, lens1):
    """v4e (aadi): his heat pits' view: from the coiled snake's head, the tail on the mound glows (thermal grade in frame())"""
    def pose(u):
        eye = TR_AMB.at(D_AMB_C)[0] + V(-0.05, -0.02, 0.1); tgt = MOUND_TOP + V(0.05, 0, 0.12)
        return (eye, tgt, lens0 + (lens1 - lens0) * ease(u))
    return pose
# (start, name, pose): one beat per clause; glides land on each clause's first word
BEATS = [
    (0.0, 'open', P(0.05, 0.05, 0.95, yaw=-8, elev=38, yaw2=-14, elev2=14, w2=1.0, tgt2=(0.15, Y, -0.12))),
    (1.15, 'dug_hole', P(0.25, -0.22, 1.25, yaw=-14, elev=10, yaw2=-6, elev2=8)),
    (3.26, 'home', P(0.68, -0.3, 1.45, yaw=12, elev=8, yaw2=18, elev2=10)),
    (4.78, 'rattlesnake', FOL(snake_head, 2.5, yaw=-4, elev=76, yaw2=-2, elev2=62, w2=2.2, off=(0.85, 0.1, 0.0), smooth=0.3)),
    (6.26, 'slides_in', P(0.5, -0.22, 1.55, yaw=8, elev=8, yaw2=2, elev2=6)),
    (8.14, 'dig_deeper', FOL(dig_head, 1.5, yaw=-8, elev=8, yaw2=2, elev2=6, off=(0.1, 0, 0.12))),
    (9.44, 'three_ft', P(1.6, -0.45, 2.5, yaw=-6, elev=8, yaw2=-12, elev2=10)),
    (10.2, 'thirty_ft', P(4.2, -0.6, 4.9, yaw=0, elev=10, yaw2=4, elev2=12, w2=4.6)),
    (11.62, 'pups_room', P(7.5, -0.85, 1.4, yaw=-12, elev=10, yaw2=-18, elev2=12)),
    (13.64, 'long_crawl', P(1.1, -0.45, 3.0, yaw=8, elev=14, yaw2=2, elev2=10, w2=2.8, tgt2=(1.5, Y, -0.55))),
    (16.48, 'doesnt_care', FOL(crawl_head, 0.46, yaw=-14, elev=16, yaw2=-8, elev2=14, w2=0.4, off=(0.0, 0, 0.07), smooth=0.2)),
    (19.18, 'one_foot', FOL(crawl_head, 1.0, yaw=14, elev=6, yaw2=8, elev2=8, off=(0.05, 0, 0.08))),
    (20.6, 'shortcut', FOL(sh_head, 1.35, yaw=-6, elev=10, yaw2=0, elev2=8, off=(0.2, 0, 0.06), smooth=0.25)),
    (23.04, 'pack', P(4.0, -1.1, 1.2, yaw=10, elev=8, yaw2=4, elev2=6)),
    (25.8, 'loose', P(3.85, -1.15, 1.1, yaw=-14, elev=8, yaw2=-8, elev2=6)),
    (27.38, 'pushes', P(gsdio.WALL[0] - 0.05, gsdio.WALL[1] + 0.02, 0.75, yaw=8, elev=10, yaw2=12, elev2=10, w2=0.68)),      # v5c: steady side view of the wall bursting (the follow cam dived into the soil)
    (29.44, 'back_tunnel', P(8.0, -0.55, 1.9, yaw=-8, elev=10, yaw2=-2, elev2=8)),
    (32.76, 'breaks_in', P(7.3, -0.92, 1.4, yaw=10, elev=8, yaw2=4, elev2=6)),
    (35.26, 'outside', P(9.15, 0.1, 1.05, yaw=-10, elev=20, yaw2=-16, elev2=22, yc=Y)),
    (37.14, 'smarter', P(0.35, 0.08, 1.4, yaw=18, elev=12, yaw2=10, elev2=10)),
    (40.02, 'coils', P(0.58, 0.05, 1.25, yaw=-10, elev=26, yaw2=-16, elev2=30, yc=Y + 0.14)),     # v5d (aadi: coil cut off at the edge): coil + door both in frame, from above the grass
    (43.42, 'pile', P(-0.6, 0.12, 1.8, yaw=10, elev=30, yaw2=2, elev2=26)),
    (47.06, 'stand_top', P(-0.95, 0.3, 1.6, yaw=-6, elev=10, yaw2=-12, elev2=12)),
    (48.88, 'spot', P(-0.1, 0.2, 2.9, yaw=-4, elev=20, yaw2=4, elev2=18, yc=Y + 0.1)),
    (50.22, 'wave', P(-0.42, 0.12, 1.8, yaw=-44, elev=16, yaw2=-45, elev2=17, w2=1.8, yc=Y + 0.2)),    # v5d: looking past her tail along the line to his raised head   # v5d: pulls out so his raised head, aimed at her, is in frame
    (52.54, 'heat_pits', FOL(snake_head, 0.3, yaw=-70, elev=6, yaw2=-62, elev2=5, w2=0.24, off=(0.0, 0, 0.03), smooth=0.15)),
    (53.54, 'glowing', HEATPOV(58.0, 80.0)),
    (54.92, 'ruined', P(1.0, 0.1, 1.1, yaw=-12, elev=16, yaw2=-4, elev2=14, yc=GRASS_COIL.y)),
    (56.8, 'slides_away', FOL(snake_head, 1.4, yaw=6, elev=16, yaw2=12, elev2=14, off=(-0.2, 0, 0.05))),
    (57.7, 'because_mound', P(-0.7, 0.25, 1.9, yaw=-14, elev=12, yaw2=-20, elev2=14)),
    (60.96, 'follows_smell', FOL(snake_head, 1.5, yaw=10, elev=20, yaw2=4, elev2=14, off=(-0.15, 0, 0.05))),
    (63.16, 'eating', P(-0.25, 0.02, 1.35, yaw=-12, elev=14, yaw2=-6, elev2=12, yc=Y + 0.12)),
    (64.4, 'too_small', P(7.62, -0.98, 1.35, yaw=8, elev=8, yaw2=14, elev2=6)),
    (66.96, 'drag_skin', FOL(hb_pos, 1.4, yaw=-10, elev=12, yaw2=-4, elev2=10, off=(0.0, 0, 0.06), smooth=0.25)),
    (69.76, 'chew', P(7.7, -0.9, 0.8, yaw=10, elev=8, yaw2=4, elev2=6)),            # v5d: in the nest with the pups
    (72.02, 'copy', P(7.55, -0.9, 1.05, yaw=-8, elev=8, yaw2=-14, elev2=10)),     # v5d: the pups lick beside her in the nest
    (73.24, 'smells', P(7.3, -0.65, 1.8, yaw=-4, elev=10, yaw2=4, elev2=10, w2=1.8, tgt2=(0.5, Y, -0.45))),      # v5c (aadi): pulls out to the WHOLE home, every tunnel + the surface
    (76.46, 'watches', FOL(snake_head, 1.7, yaw=-10, elev=50, yaw2=-14, elev2=46, off=(0.1, 0, 0.02))),     # v5d: from above, so no grass blade fills the frame
    (78.98, 'pups_sun', P(0.65, 0.08, 1.05, yaw=10, elev=16, yaw2=16, elev2=14)),
    (80.62, 'creeps', P(1.15, 0.1, 1.6, yaw=-8, elev=22, yaw2=-14, elev2=18, yc=Y + 0.15)),
    (82.64, 'escape_dig', P(0.05, 0.05, 1.5, yaw=8, elev=34, yaw2=2, elev2=30, yc=0.3)),
    (84.56, 'count', P(1.15, 0.0, 3.6, yaw=0, elev=50, yaw2=5, elev2=52, yc=1.25)),
    (86.54, 'jump', P(0.6, 0.08, 1.1, yaw=-10, elev=24, yaw2=-4, elev2=20)),
    (89.32, 'chirp', P(0.3, 0.15, 1.7, yaw=10, elev=12, yaw2=4, elev2=10)),
    (90.96, 'vanish', P(0.5, -0.05, 2.0, yaw=-6, elev=10, yaw2=0, elev2=8, w2=1.6, tgt2=(0.4, Y, -0.3))),
    (92.94, 'creative', P(5.6, 0.1, 1.6, yaw=-12, elev=14, yaw2=-6, elev2=12)),
    (94.62, 'into_hole', P(5.1, -0.4, 1.7, yaw=8, elev=8, yaw2=2, elev2=6)),
    (96.48, 'hunts', P(1.9, -0.8, 2.6, yaw=-8, elev=8, yaw2=-2, elev2=8)),
    (97.96, 'join', FOL(join_head, 2.2, yaw=6, elev=8, yaw2=0, elev2=8, w2=2.0, off=(-0.95, 0, 0.05), smooth=0.3)),
    (100.44, 'scream', P(-2.35, -1.2, 2.2, yaw=-10, elev=8, yaw2=-4, elev2=6)),
    (101.24, 'colony', FOL(nb_head, 1.45, yaw=8, elev=12, yaw2=2, elev2=10, w2=1.35, off=(0.12, 0, 0.06), smooth=0.3)),
    (103.7, 'kick_bite', P(SN_FIGHT.x - 0.6, SN_FIGHT.z + 0.1, 1.95, yaw=-10, elev=12, yaw2=-4, elev2=6, w2=1.5, tgt2=(SN_FIGHT.x - 0.5, Y, SN_FIGHT.z + 0.1))),
    (105.46, 'backs_out', FOL(snake_head, 1.6, yaw=8, elev=8, yaw2=4, elev2=10, off=(0.0, 0, 0.05), smooth=0.15)),
    (106.7, 'hopeless', P(5.9, 0.08, 1.4, yaw=-16, elev=12, yaw2=-24, elev2=14, yc=Y + 0.08)),
    (109.2, 'last_thing', P(3.0, 0.15, 3.2, yaw=8, elev=14, yaw2=2, elev2=12)),
    (112.5, 'waits_door', P(0.45, 0.08, 1.3, yaw=-12, elev=12, yaw2=-18, elev2=10)),
    (113.62, 'step_out', P(-0.02, 0.08, 1.3, yaw=14, elev=8, yaw2=8, elev2=6)),
    (115.12, 'strike', P(-0.06, 0.08, 0.88, yaw=-20, elev=6, yaw2=-24, elev2=8, w2=0.82)),      # v5d: pushed in, the bite fills the frame
    (117.08, 'venom', P(-0.1, 0.24, 1.05, yaw=8, elev=8, yaw2=2, elev2=6)),
    (119.3, 'shake', P(-0.02, 0.08, 1.2, yaw=-8, elev=8, yaw2=-14, elev2=10)),
    (121.82, 'for_good', FOL(snake_head, 1.5, yaw=8, elev=14, yaw2=2, elev2=12, off=(-0.25, 0, 0.05))),
    (123.44, 'pack_door', P(-0.26, 0.04, 1.15, yaw=-12, elev=20, yaw2=-6, elev2=16)),
    (125.8, 'network', P(6.2, -0.6, 4.8, yaw=0, elev=10, yaw2=4, elev2=14, w2=4.6, tgt2=(0.6, Y, -0.35))),
    # 13 Dec (aadi: the loop showed): ONE slow glide, no cut, from the finished home down to frame 1's exact camera on her dig spot
    (128.4, 'loop', P(0.6, -0.35, 4.6, yaw=4, elev=14, yaw2=-8, elev2=58, w2=0.42, tgt2=(-0.12, Y, 0.0))),   # dives into the front door; post dips to burrow-dark (loop seam)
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
    LOOP = False and T >= 131.1                                               # loop seam: swapped once the camera is in close over the door
    world(T if not LOOP else 131.15)
    if LOOP:
        loop_dig(T)                                                 # last frame == frame 1 (dig cycle at t 0)
    else:
        hero_act(T); snake_act(T); props_act(T); overlays(T)
        for i in range(3): pup_act(i, T)
        for i in range(len(nbs)): nb_act(i, T)
    if HEAT.default_value > 0.02 and hero['body'].name in SHOWN:
        g = 0.9 + 0.45 * HEAT.default_value; TAILGLOW.scale = (0.07 * g, TAILGLOW.scale[1], 0.06 * g); show([TAILGLOW])
    for o in ALLCAST: o.hide_render = not (o.name in SHOWN or o.name in DEB_ON)
    if OPT.get('posdbg'):
        print('DEB', len(DEB_ON), [tuple(round(c,2) for c in bpy.data.objects[n].location) for n in DEB_ON[:3]], [bpy.data.objects[n].hide_render for n in DEB_ON[:3]], flush=True)
        for nm, q in [('hero', hero)] + [('pup%d' % i, x) for i, x in enumerate(pups)] + [('nb%d' % i, x) for i, x in enumerate(nbs)]:
            if not q['body'].hide_render: print('POS', T, nm, tuple(round(c, 2) for c in q['arm'].location), flush=True)
    XF = None                                                       # 13 Dec: no crossfade at the loop (aadi: flash + glitch)      # 13 Dec: the world swap (story -> frame-1 world) now happens only once the glide has landed close on her, where only the ground at her feet changes
    cur, glide = camera(T); thermal(T)
    cam.location = cur[0]; cam.rotation_euler = (cur[1] - cur[0]).to_track_quat('-Z', 'Y').to_euler(); cd.lens = cur[2]
    ink_width()
    bpy.context.view_layer.update()
    if 67.95 <= T < 70.5 and RECORD is None:                     # v5d (aadi: skin levitated round her): its front end IN her mouth, trailing back
        try:
            arm = hero['arm']; hb = arm.pose.bones['head']; mouth = arm.matrix_world @ hb.tail
            if T < 69.75: _, tg = TR_SKIN.at(drag_d(T)); fw = tg.normalized()
            else: fw = V(0.45, 0.0, 0.89).normalized()                    # chewing: the skin hangs DOWN from her mouth to the nest floor
            skin.scale = (0.5, 0.45, 0.45); bpy.context.view_layer.update(); half = skin.dimensions.x * 0.5
            skin.location = mouth - fw * half * 0.9 + V(0, 0, -0.025)
            skin.rotation_euler = (0, -math.atan2(fw.z, math.hypot(fw.x, fw.y)), math.atan2(fw.y, fw.x)); bpy.context.view_layer.update()
        except Exception as e: print('skin-mouth', e, flush=True)
    meta = dict(f=f, T=round(T, 3), shot=k, name=BEATS[k][1], labels=[], cues=SH.get('cues', []), glide=glide)
    anchors = {}
    def head_of(sq): return sq['arm'].matrix_world @ sq['arm'].pose.bones['head'].tail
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
    for nm, objs in [('hero', sq_objs(hero)), ('snake', [sn['head'], sn['body']])] + [('pup%d' % i, sq_objs(p)) for i, p in enumerate(pups)]:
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
    if XF is not None: meta['xfade'] = round(XF, 3)
    if write:
        sc.render.filepath = os.path.join(OUT, 'frames', 'f_%05d.png' % f); bpy.ops.render.render(write_still=True)
        if XF is not None:                                          # the same frame in the frame-1 world (no burrow, mound, holes)
            world(131.15); keep = set(o.name for o in sq_objs(hero)) | set(DEB_ON)
            for o in ALLCAST: o.hide_render = o.name not in keep
            sc.render.filepath = os.path.join(OUT, 'frames', 'f_%05d_b.png' % f); bpy.ops.render.render(write_still=True)
    json.dump(meta, open(os.path.join(OUT, 'meta', 'f_%05d.json' % f), 'w'))
    return meta

def record_and_bake(fmax):
    """v5: run the choreography once per frame (recording only), then bake it onto the rigs with motion.apply"""
    global RECORD
    t0 = time.time()
    for f in range(1, fmax + 1):
        T = min((f - 1) / FPS, (NF - 1) / FPS); RECORD = [f]; SH.clear(); DEB_ON.clear()
        if T >= 131.1: loop_dig(T)
        else:
            hero_act(T)
            for i in range(3): pup_act(i, T)
            for i in range(len(nbs)): nb_act(i, T)
    RECORD = None; SH.clear(); DEB_ON.clear()
    for i, q in enumerate([hero] + pups + nbs): gsbake.bake(q['arm'], q['rec'], FPS, fmax, lane=i)
    print('BAKED %d frames %.1f s' % (fmax, time.time() - t0), flush=True)
if 'stills' in OPT: FMAX = NF
elif 'times' in OPT: FMAX = min(NF, int(max(float(x) for x in OPT['times'].split(',')) * FPS) + 2)
else: FMAX = min(NF, int(OPT.get('frames', '1-%d' % NF).split('-')[1]))
record_and_bake(FMAX)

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
    if OPT.get('dry') != '1':                                      # 13 Dec (aadi: white flashes): the first render of a fresh copy is pale;
        _o = OUT; OUT = os.path.join(_o, '_warmup'); os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True); os.makedirs(os.path.join(OUT, 'meta'), exist_ok=True)
        frame(a); OUT = _o; print('WARMUP done', flush=True)      # render one throwaway frame before any frame that is kept
    for f in range(a, b + 1, step):
        if OPT.get('resume') == '1' and os.path.exists(os.path.join(OUT, 'frames', 'f_%05d.png' % f)) and os.path.exists(os.path.join(OUT, 'meta', 'f_%05d.json' % f)): continue   # a crash can leave a png without meta
        t0 = time.time(); m = frame(f, write=OPT.get('dry') != '1'); print('FRAME', f, m['name'], round(time.time() - t0, 2), flush=True)
if OPT.get('save') == '1': bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
