# Ground squirrel ANIMATIC: golf-course-edge set + growing side-view cutaway, Lockopia hard cuts every ~1.6 s.
#   blender -b --factory-startup --python animatic.py -- OUT [res=540] [samples=2] [fps=24] [frames=a-b] [stills=1]
# Writes OUT/frames/f_#####.png, OUT/meta/f_#####.json (shot id, red-label screen positions, probe data).
import bpy, sys, os, math, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]
OPT = dict(a.split('=') for a in argv[1:] if '=' in a)
RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 2)); FPS = int(OPT.get('fps', 24))
os.makedirs(OUT + '/frames', exist_ok=True); os.makedirs(OUT + '/meta', exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
import toon2, squirrel, snake, gsset, parkset, rigs
sc = bpy.context.scene; sc.render.fps = FPS
toon2.render_setup(res=(RES, RES * 16 // 9), samples=SAMPLES, sky_col=(0.55, 0.74, 0.93), ambient=0.3)
SUN_E = 4.2
sun = toon2.hard_sun(rot=(math.radians(52), 0, math.radians(-100)), energy=SUN_E, color=(1.0, 0.95, 0.86))
sc.eevee.shadow_pool_size = '1024'; sun.data.shadow_maximum_resolution = 0.0004
setc = bpy.data.collections.new('set'); sc.collection.children.link(setc)
cast = bpy.data.collections.new('cast'); sc.collection.children.link(cast)
G = parkset.G; CX = parkset.CX; SQ = 0.19; PUP = 0.105; ZS = 0.022

# ---------------- set ----------------
gsset.KEEP_CLEAR[:] = [(-0.9, -1.2, 0.45), (-1.3, -1.9, 0.4)]
parkset.ground(setc); parkset.fence(setc); props = parkset.cart_path_props(setc); parkset.buildings(setc); parkset.treeline(setc)
parkset.fairway_tufts(setc); parkset.rough_tufts(setc); parkset.field_rows(setc); gsset.rocks(setc, inner=2.0)
gsset.oak(setc, (-1.7, 4.4), h=4.6, R=3.0, seed=2); gsset.oak(setc, (-6.5, -6.0), h=4.2, R=2.8, seed=5)
gsset.oak(setc, (CX - 1.0, 4.0), h=4.4, R=2.8, seed=8)
door = gsset.hole(setc, (0.0, 0.0), r=0.075, heading=0.0, name='door')
door_plug = gsset.mound(setc, pos=(0.0, 0.0), r=0.11, h=0.05, seed=9, name='doorplug')
mound = gsset.mound(setc, pos=(0.42, 0.34), r=0.36, h=0.26, seed=3)
mound_base_scale = mound.scale.copy()
gsset.clods(setc, (0.0, 0.0), 0.28, n=25, seed=9)
def hole_objs(name): return [bpy.data.objects[name], bpy.data.objects[name + '_rim']]
backx = gsset.hole(setc, (-0.95, 1.15), r=0.07, heading=2.0, name='backexit')
rnd = random.Random(17); ESC = []
for i in range(20):
    for _ in range(200):
        a = rnd.uniform(0, 6.283); d = rnd.uniform(0.8, 3.4); x, y = math.cos(a) * d, math.sin(a) * d
        if x < parkset.FENCE_X + 0.5 or x > 3.6: continue
        if math.hypot(x - 0.42, y - 0.34) < 0.6 or math.hypot(x + 0.95, y - 1.15) < 0.4: continue
        if all(math.hypot(x - e[0], y - e[1]) > 0.55 for e in ESC): break
    gsset.hole(setc, (x, y), r=0.066, heading=a, name='esc%d' % i); ESC.append((x, y))
ESC.sort(key=lambda p: math.hypot(*p))
# cutaway
parkset.soil_block(setc, CX - 5.0, CX + 13.0, depth=9.0)
T = {}
T['main'] = parkset.ribbon(setc, 't_main', [(CX, 0.07), (CX + 0.3, -0.2), (CX + 0.6, -0.48), (CX + 0.95, -0.82), (CX + 1.4, -0.93), (CX + 4.35, -0.93)], 0.12, y=-0.004)
T['short'] = parkset.ribbon(setc, 't_short', [(CX + 0.45, -0.34), (CX + 0.95, -0.52), (CX + 1.9, -0.6), (CX + 2.45, -0.66), (CX + 2.75, -0.88)], 0.11, y=-0.0055, rim_off=(0.18, 0.18))
T['back'] = parkset.ribbon(setc, 't_back', [(CX + 4.95, -0.8), (CX + 5.3, -0.5), (CX + 5.6, -0.17), (CX + 5.72, 0.07)], 0.11, y=-0.0055, rim_off=(0.2, 0.0))
T['esc1'] = parkset.ribbon(setc, 't_esc1', [(CX + 1.95, -0.88), (CX + 2.0, -0.45), (CX + 2.1, 0.07)], 0.1, y=-0.0056, rim_off=(0.15, 0.0))
T['esc2'] = parkset.ribbon(setc, 't_esc2', [(CX + 3.7, -0.88), (CX + 3.62, -0.45), (CX + 3.5, 0.07)], 0.1, y=-0.0057, rim_off=(0.15, 0.0))
T['nb'] = parkset.ribbon(setc, 't_nb', [(CX + 8.3, 0.07), (CX + 8.0, -0.3), (CX + 7.6, -0.7), (CX + 7.25, -0.8)], 0.12, y=-0.0045)
T['join'] = parkset.ribbon(setc, 't_join', [(CX + 5.05, -0.98), (CX + 5.9, -1.03), (CX + 6.6, -0.92), (CX + 6.95, -0.82)], 0.11, y=-0.0058, rim_off=(0.2, 0.2))
NEST = Vector((CX + 4.8, -0.04, -0.9)); NBC = Vector((CX + 6.95, -0.04, -0.8))
nest = parkset.chamber(setc, 'nest', (CX + 4.8, -0.9), 0.5, 0.28)
nbch = parkset.chamber(setc, 'nbch', (CX + 6.95, -0.8), 0.4, 0.25)
bm_ = __import__('bmesh').new(); import bmesh
g = bmesh.ops.create_uvsphere(bm_, u_segments=24, v_segments=10, radius=1.0)
for v in bm_.verts: v.co = Vector((v.co.x * 0.33, v.co.y * 0.08, min(v.co.z, 0.0) * 0.1)) + Vector((NEST.x, -0.03, NEST.z - 0.16))
nestbowl = parkset.obj(setc, bm_, 'nestbowl', gsset.flat_mat('nestgrass', gsset.COL['nest']), smooth=True)
# dirt wall + door plug in the cutaway
def blob(name, c, rx, rz, seed):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); rr = random.Random(seed)
    for v in bm.verts:
        k = 1 + 0.15 * (rr.random() - 0.5); v.co = Vector((v.co.x * rx * k, v.co.y * 0.07, v.co.z * rz * k))
    o = parkset.obj(setc, bm, name, gsset.dirt_mat(), smooth=True); o.location = c; return o
wall = blob('dirtwall', Vector((CX + 3.05, -0.05, -0.93)), 0.1, 0.13, 1)
cplug = blob('cutplug', Vector((CX + 0.12, -0.05, -0.02)), 0.13, 0.1, 2)
cutmarks = {}
for nm, x in (('cm_door', 0.0), ('cm_back', 5.72), ('cm_esc1', 2.1), ('cm_esc2', 3.5), ('cm_nb', 8.3)):
    cutmarks[nm] = parkset.surface_hole_marker(setc, CX + x, nm)

# ---------------- cast ----------------
def L_sq(name, pose='base'):
    s = squirrel.load(name, cast, pose=pose); rigs.sq_setup(s); return s
hero = L_sq('hero'); pups = [L_sq('pup%d' % i) for i in range(3)]; nbs = [L_sq('nb%d' % i) for i in range(3)]
ALLSQ = [hero] + pups + nbs
sn = snake.load('sn', cast, clip='06_Coiled_Rest'); rigs.sn_setup(sn)
# heat on the hero tail: mix the toon colour toward glowing orange by 'heat'
def add_heat(sq):
    m = sq['tail'].data.materials[0]; nt = m.node_tree; em = [n for n in nt.nodes if n.type == 'EMISSION'][0]
    src = em.inputs[0].links[0].from_socket
    v = nt.nodes.new('ShaderNodeValue'); v.name = 'heat'; v.outputs[0].default_value = 0.0
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(v.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6])
    mx.inputs[7].default_value = (1.0, 0.16, 0.02, 1); nt.links.new(mx.outputs[2], em.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; nt.links.new(v.outputs[0], st.inputs[0]); st.inputs[1].default_value = 0.6; st.inputs[2].default_value = 1.0
    nt.links.new(st.outputs[0], em.inputs[1]); return v
HEAT = add_heat(hero)
def body_warm(sq):
    m = sq['body'].data.materials[0]; em = [n for n in m.node_tree.nodes if n.type == 'EMISSION'][0]
    v = m.node_tree.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 1.0; m.node_tree.links.new(v.outputs[0], em.inputs[1]); return v
WARM = body_warm(hero)
# shed skin: a pale ghost copy of the snake body in a lazy S, chewed into pieces later
def make_skin():
    tr = rigs.Track([(1.6, -1.2, ZS * 0.6), (0.6, -1.5, ZS * 0.6)])
    rigs.sn_follow(sn, tr, 0.9, amp=0.06, lam=0.5); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = sn['body'].evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev)
    me.transform(sn['body'].matrix_world); o = bpy.data.objects.new('skin', me); cast.objects.link(o)
    me.materials.clear(); me.materials.append(gsset.flat_mat('skinmat', (0.86, 0.82, 0.70)))
    for p in me.polygons: p.use_smooth = True
    cen = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    me.transform(Matrix.Translation(-cen)); o.location = cen; return o
skin = make_skin()
# dirt debris + sand + venom + scent puffs (small pools)
def pool(name, n, col, r=0.012):
    out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        o = parkset.obj(cast, bm, '%s%d' % (name, i), gsset.flat_mat(name + 'm%d' % i if False else name + 'm', col) if i == 0 else bpy.data.materials[name + 'm'])
        out.append(o)
    return out
DEB = pool('deb', 26, (0.62, 0.45, 0.29), 0.011)
VEN = pool('ven', 4, (0.55, 0.25, 0.62), 0.008)
SCENT = pool('scent', 10, (0.72, 0.78, 0.55), 0.03)
for o in setc.objects:
    if o.name in ('roughtufts', 'fairtufts', 'fieldrows', 'cuttufts', 'treeline', 'treetrunks', 'houses', 'roofs', 'barn', 'barnroof'): o.visible_shadow = False
toon2.ink(cast, thickness=max(2, round(3 * RES / 1080)), crease_deg=120, name='ink_cast')
toon2.ink(setc, thickness=max(2, round(3 * RES / 1080)), crease_deg=140, name='ink_set')
for o in DEB + VEN + SCENT: o.lineart.usage = 'EXCLUDE'
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 600; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
WORLD_BG = [n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND']

# ---------------- helpers ----------------
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def V(*a): return Vector(a)
def gp(x, y, dz=0.0): return Vector((x, y, G(x, y) + dz))
SH = {}   # current shot info
def C(l0, t0, l1=None, t1=None, lens=35, lens1=None):
    u = ease(SH['u']); l1 = l1 or l0; t1 = t1 or t0
    l = Vector(l0).lerp(Vector(l1), u); t = Vector(t0).lerp(Vector(t1), u)
    cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens + ((lens1 or lens) - lens) * u
    SH['pose'] = restyle(l.copy(), t.copy(), cd.lens)
def push(l0, t0, lens=35, k=0.12, rise=0.0, side=0.0):
    """Lockopia small eased push-in: move the camera k of the way toward the target (+ optional rise/drift)"""
    l0 = Vector(l0); t0 = Vector(t0); d = t0 - l0; s = d.cross(Vector((0, 0, 1))).normalized() if d.length else Vector()
    C(l0, t0, l0 + Vector((0, 0, rise)) + s * side, t0, lens)   # push-in now comes from restyle() (OUT8, 12% every beat)
# ---- v3 outlier camera (RULEBOOK OUT7-OUT9, beaver + prairie dog teardown 9 Dec): 30 mm lens, two home angles,
# every beat pushes in ~12% and drifts ~3.5% sideways (alternating), the framed width of each beat is kept.
OVER = {'pile', 'tall_mound', 'escape_dig', 'count'}   # building on the surface: high 3/4
KEEP = {'heat', 'thermal', 'ruined', 'stand_top', 'loop', 'open', 'for_good'}      # snake's-eye / looking-up beats and the loop pair stay as built
def restyle(l, t, lens):
    k = SH.get('k'); u = SH.get('u', 0.0)
    if k is None: return (l, t, lens)
    name = SHOTS[k][1]; d = l - t; dist = max(1e-3, d.length)
    if name in KEEP: return (l, t, lens)
    w = dist * 30.0 / lens                                    # framed width proxy (same width at 30 mm)
    yaw = math.atan2(d.x, -d.y); el = math.asin(max(-1, min(1, d.z / dist)))
    if t.x > 30: el = math.radians(6)                         # cutaway: near-level straight-on (-6 deg tilt)
    elif name in OVER: el = math.radians(47)                  # surface building: high three-quarter overhead
    elif not name.startswith('map'): el = max(math.radians(8), min(math.radians(30), el))
    ue = ease(max(0.0, min(1.0, u)))
    if name == 'chirp': el = math.radians(28); w *= 2.2
    if name == 'for_good': el = math.radians(32)                       # low side-on sat in the grass blades                 # the raised tail must not fill the frame
    dd = 1.2 * w * (1 - 0.12 * ue)                            # OUT8 push-in; 1.2x so the hero fills a third to half of the width at 30 mm
    side = Vector((math.cos(yaw), math.sin(yaw), 0.0))        # screen-right, horizontal
    t2 = t + side * (0.035 * w * 0.675 * (1 if k % 2 else -1) * (ue - 0.5) * 2)   # OUT8 drift, alternating
    dirv = Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el)))
    return (t2 + dirv * dd, t2, 30.0)
SHOWN = set()
def vis(objs, on=True):
    for o in objs:
        if on: SHOWN.add(o.name)
        else: SHOWN.discard(o.name)
def sqobjs(s): return squirrel.objects(s)
def S(s, kind, t, pos, heading, scale=SQ, **kw):
    rigs.squirrel_at(s, kind, t, pos, heading, scale, **kw); vis(sqobjs(s))
def snake_on(track, d, amp=0.03, lam=0.34, lift=0.0, up=0.0, side_axis=None):
    rigs.sn_follow(sn, track, d, amp=amp, lam=lam, lift=lift, side_axis=side_axis); rigs.rattle(sn, up); vis(snake.objects(sn))
def snake_clip(clip, t, pos, heading, speed=1.0, at=0, up=0.85):
    f = sc.frame_current; rigs.sn_clip(sn, clip, f - int(t * FPS * speed) - at, 1.0)
    snake.place(sn, pos, heading); rigs.rattle(sn, up); vis(snake.objects(sn))
def tpath(name, s, floor=True, y=-0.07):
    """point on a tunnel centre line (arc length s), lowered to its floor; + tangent"""
    tun = T[name]; acc = tun['acc']; P = tun['pts']; s = max(0, min(acc[-1] - 1e-4, s))
    i = max(0, min(len(acc) - 2, next((k for k in range(len(acc) - 1) if acc[k + 1] > s), len(acc) - 2)))
    a, b = P[i], P[i + 1]; tg = (b - a).normalized(); p = a.lerp(b, (s - acc[i]) / max(1e-6, acc[i + 1] - acc[i]))
    nrm = Vector((-tg.z, 0, tg.x))
    if nrm.z < 0: nrm = -nrm
    q = p - nrm * (tun['R'] * 0.92 if floor else 0); q.y = y; return q, tg
def in_tunnel(s_, kind, t, name, sdist, forward=True, scale=SQ, **kw):
    p, tg = tpath(name, sdist); d = tg if forward else -tg
    heading = math.atan2(d.y, d.x) if abs(d.x) + abs(d.y) > 1e-3 else 0.0
    heading = 0.0 if d.x >= 0 else math.pi
    pitch = math.atan2(-d.z, abs(d.x)) if True else 0
    S(s_, kind, t, p, heading, scale, pitch=pitch, **kw)
_TT = {}
def tun_track(name, s0=0.0, s1=None, y=-0.06, dz=0.035, lead=None, tail=None):
    key = (name, s0, s1, lead, tail)
    if key in _TT: return _TT[key]
    tun = T[name]; s1 = s1 if s1 is not None else tun['acc'][-1]
    pts = [tpath(name, s0 + (s1 - s0) * k / 40, floor=True, y=y)[0] + Vector((0, 0, dz)) for k in range(41)]
    d0 = 0.0
    if lead:
        pts = [Vector((CX + lead[0], y, dz)), Vector((CX + lead[1], y, dz))] + pts
        d0 = (pts[1] - pts[0]).length + (pts[2] - pts[1]).length
    if tail: pts += [Vector((CX + x, y, z + dz)) for x, z in tail]     # carry on past the tunnel end into a chamber
    _TT[key] = rigs.Track(pts, d0); return _TT[key]
def prog(name, v): T[name]['mat'].node_tree.nodes['prog'].outputs[0].default_value = v
def full(name): return T[name]['length']
def grow(name, t0, t1, Tg):
    prog(name, full(name) * ease((Tg - t0) / (t1 - t0)) if Tg < t1 else 1000.0)
DEB_ON = []
def debris(origin, direction, t, rate=1.6, spread=0.5, speed=0.9, n=14, g=-3.2, life=0.45, offset=0):
    """dirt flung out of a dig: ballistic arcs leaving the paws, up and away (never piling on the animal)"""
    origin = Vector(origin); direction = Vector(direction).normalized(); rr = random.Random(7)
    side = direction.cross(Vector((0, 0, 1))).normalized()
    for i in range(n):
        o = DEB[(offset + i) % len(DEB)]; ph = (t * rate + i / n) % 1.0; tau = ph * life
        v = direction * speed * rr.uniform(0.7, 1.2) + Vector((0, 0, rr.uniform(0.6, 1.3))) + side * rr.uniform(-spread, spread)
        o.location = origin + v * tau + Vector((0, 0, 0.5 * g * tau * tau)); s = 1.0 - ph ** 3
        o.scale = (s, s, s); DEB_ON.append(o.name)
def labels(*items):
    SH['labels'] = list(items)
def hide_cast():
    pass

# ---------------- world state by story time ----------------
def state(Tg):
    """the burrow grows with the story: tunnels, nest, mound, back exit, escape holes, neighbours' link, plug"""
    prog('main', 0.78 if Tg < 8.3 else (0.78 + (full('main') - 0.78) * ease((Tg - 8.3) / 4.4) if Tg < 12.7 else 1000))
    prog('short', 0 if Tg < 20.6 else (full('short') * ease((Tg - 20.6) / 1.3) if Tg < 21.9 else 1000))
    prog('back', 0 if Tg < 29.5 else (full('back') * ease((Tg - 29.5) / 1.6) if Tg < 31.1 else 1000))
    for k, t0 in (('esc1', 83.0), ('esc2', 83.6)): prog(k, 0 if Tg < t0 else (full(k) * ease((Tg - t0) / 0.9) if Tg < t0 + 0.9 else 1000))
    prog('nb', 1000)
    prog('join', 0 if Tg < 98.0 else (full('join') * ease((Tg - 98.0) / 1.9) if Tg < 99.9 else 1000))
    ns = 0.0 if Tg < 11.4 else ease((Tg - 11.4) / 0.9); nest.scale = (ns,) * 3; nestbowl.hide_render = ns < 0.5
    w = 0.0 if Tg < 23.4 else (ease((Tg - 23.4) / 1.4) if Tg < 27.9 else 0.0); wall.scale = (w, 1, w); wall.hide_render = w < 0.01
    cp = 0.0 if Tg < 123.8 else ease((Tg - 123.8) / 0.8); cplug.scale = (cp, 1, cp); cplug.hide_render = cp < 0.01
    door_plug.scale = (cp, cp, cp); door_plug.hide_render = cp < 0.01
    m = 0.18 if Tg < 43.5 else (0.18 + 0.82 * ease((Tg - 43.5) / 2.2) if Tg < 45.7 else 1.0)
    mound.scale = (m ** 0.7, m ** 0.7, m * 1.35)
    for o in hole_objs('backexit') + [cutmarks['cm_back']]: o.hide_render = Tg < 31.0
    for i in range(20):
        t0 = 84.4 + (0.2 * i if i < 5 else (1.0 + 0.04 * (i - 5)) if i < 10 else 1.4 + 0.05 * (i - 10))
        for o in hole_objs('esc%d' % i):
            o.hide_render = Tg < t0
            s = ease((Tg - t0) / 0.15) if Tg < t0 + 0.15 else 1.0; o.scale = (s, s, s)
    for k, t0 in (('cm_esc1', 83.9), ('cm_esc2', 84.5)): cutmarks[k].hide_render = Tg < t0
    HEAT.outputs[0].default_value = 0.0; WARM.outputs[0].default_value = 1.0
    sun.data.energy = SUN_E
    for b in WORLD_BG: b.inputs[0].default_value = (0.55, 0.74, 0.93, 1)
    props['flag'].rotation_euler = (0, 0, 0.12 * math.sin(Tg * 3.1)); props['flag'].scale = (1, 1, 1)

# ---------------- shots ----------------
# each: (start_s, name, function(t_local, Tg)) ; the shot ends where the next starts. Cuts land ~0.2 s before the word.
DOOR = V(0, 0, 0); CUT = lambda x, z: V(CX + x, -0.06, z)
trk_in = rigs.Track([gp(-2.2, -2.4, ZS), gp(-1.4, -1.6, ZS), gp(-0.7, -0.8, ZS), gp(-0.22, -0.22, ZS), V(0.0, 0.0, ZS - 0.02), V(0.12, 0.12, -0.3), V(0.3, 0.3, -1.2)])
trk_out = rigs.Track([gp(0.35, -0.35, ZS), gp(1.2, -1.4, ZS), gp(2.0, -2.8, ZS), gp(2.6, -4.6, ZS), gp(3.0, -7, ZS)])
trk_away = rigs.Track([gp(-0.4, -0.5, ZS), gp(-1.2, -1.4, ZS), gp(-2.0, -2.6, ZS), gp(-2.6, -4.0, ZS)])
trk_creep = rigs.Track([gp(-2.0, -2.8, ZS), gp(-1.6, -2.0, ZS), gp(-1.1, -1.5, ZS), gp(-0.7, -1.1, ZS), gp(-0.5, -0.8, ZS)])
E5 = ESC[5]
trk_esc = rigs.Track([gp(E5[0] - 1.4, E5[1] - 1.0, ZS), gp(E5[0] - 0.6, E5[1] - 0.45, ZS), gp(E5[0] - 0.15, E5[1] - 0.1, ZS), V(E5[0], E5[1], G(*E5) - 0.02), V(E5[0] + 0.1, E5[1] + 0.07, G(*E5) - 0.35), V(E5[0] + 0.3, E5[1] + 0.2, -1.5)])
COIL = gp(-0.42, -0.36, 0.0)    # where he coils beside the front door
HERO_D = gp(0.16, -0.14)         # hero at the door mouth
MAP_L = V(2.9, -4.7, 4.0); MAP_T = V(0.1, 0.3, 0.0)

OPEN_L = gp(-0.3, -0.88, 0.17); OPEN_T = gp(0.1, -0.15, 0.1)
def sh_open(t, Tg, loop=False):
    # loop frame: hero digging the very first hole, low 3/4 view (the last shot pushes back into exactly this)
    S(hero, 'dig', Tg, gp(0.18, -0.16), math.radians(135)); debris(gp(0.32, -0.32, 0.04), V(0.7, -0.6, 0), Tg)
    if loop:
        W = OPEN_L + (OPEN_L - OPEN_T) * 1.3 + V(0, 0, 0.5); C(W, OPEN_T, OPEN_L, OPEN_T, lens=38)
    else:
        push(OPEN_L, OPEN_T, lens=38, k=0.1)
def sh_cut_dig(t, Tg):
    in_tunnel(hero, 'dig', Tg, 'main', 0.55); debris(CUT(0.35, -0.22), V(-0.8, 0, 0.6), Tg, speed=0.6)
    push(CUT(0.4, -0.25) + V(0, -1.35, 0.05), CUT(0.4, -0.25), lens=35, k=0.12)
    labels(('HOLE', CUT(0.1, -0.05), 0.4))
def sh_cut_pups(t, Tg):
    in_tunnel(hero, 'stand', Tg, 'main', 0.3, forward=False)
    for i, p in enumerate(pups): in_tunnel(p, 'stand', Tg + i, 'main', 0.56 + 0.1 * i, forward=bool(i % 2), scale=PUP)
    push(CUT(0.5, -0.38) + V(0.05, -1.5, 0.05), CUT(0.5, -0.38), lens=34, k=0.15)
    labels(('PUPS', CUT(0.62, -0.27), 0.25))
def sh_map(t, Tg, extra=None):
    S(hero, 'alert', Tg, HERO_D, math.radians(-70))
    C(MAP_L, MAP_T, MAP_L + V(-0.5, 0.9, -0.7), MAP_T, lens=26)
    if extra: extra(t, Tg)
def sh_map_home(t, Tg):
    sh_map(t, Tg); labels(('HOME', V(0.0, 0.0, 0.25), 0.3))
def sh_snake_intro(t, Tg):
    d = 1.2 + 0.6 * t; snake_on(trk_in, d, amp=0.035)   # continuous with snake_in (no teleport at 6.0)
    h = trk_in.at(d)[0]
    push(h + V(0.17, -0.2, 0.06), h + V(-0.06, 0.02, 0.02), lens=45, k=0.12)
    labels(('RATTLESNAKE', h + V(0.05, 0, 0.12), 0.6))
def sh_snake_in(t, Tg):
    d = 2.04 + 0.98 * t; snake_on(trk_in, d, amp=0.03); h = trk_in.at(d)[0]
    push(h + V(0.45, -0.5, 0.16), h + V(-0.12, 0.05, 0.02), lens=34, k=0.06)
def sh_dig_deeper(t, Tg):
    s = 0.78 + (full('main') - 0.78) * ease((Tg - 8.3) / 4.4)
    in_tunnel(hero, 'dig', Tg, 'main', max(0.6, s - 0.2)); p, _ = tpath('main', max(0.6, s - 0.2))
    debris(p + V(-0.05, 0, 0.08), V(-1, 0, 0.5), Tg, speed=0.7)
    C(p + V(0.15, -1.25, 0.12), p + V(0.15, 0, 0), p + V(0.25, -1.1, 0.1), p + V(0.2, 0, 0), lens=32)
def sh_3ft(t, Tg):
    sh_dig_deeper(t, Tg); p, _ = tpath('main', 1.05)
    sd = 0.78 + (full('main') - 0.78) * ease((Tg - 8.3) / 4.4); ph, _ = tpath('main', max(0.6, sd - 0.2)); tg = (ph + CUT(0.75, -0.45)) * 0.5
    C(tg + V(0, -2.0, 0.08), tg, tg + V(0.05, -1.8, 0.08), tg, lens=30)
    labels(('3 FEET', CUT(1.05, -0.45), 0.25))
def sh_30ft(t, Tg):
    s = 0.78 + (full('main') - 0.78) * ease((Tg - 8.3) / 4.4)
    in_tunnel(hero, 'dig', Tg, 'main', s - 0.2); p, _ = tpath('main', s - 0.2); debris(p + V(-0.05, 0, 0.08), V(-1, 0, 0.5), Tg, speed=0.7)
    C(CUT(2.0, -0.6) + V(0, -4.6, 0.2), CUT(2.0, -0.6), CUT(2.4, -0.6) + V(0, -4.3, 0.2), CUT(2.4, -0.6), lens=26)
    labels(('30 FEET', CUT(2.4, -0.68), 0.3))
def sh_nest(t, Tg):
    in_tunnel(hero, 'pack', Tg, 'main', full('main') - 0.25)
    for i, p in enumerate(pups):
        S(p, 'walk' if t < 0.9 else 'stand', Tg + i, NEST + V(-0.6 + 0.4 * min(1, t / 0.9) + 0.13 * i, -0.02 * i, -0.1), 0.0 if i != 1 else 0.0, PUP)
    push(NEST + V(-0.2, -1.4, 0.15), NEST + V(-0.15, 0, -0.02), lens=34, k=0.12)
    labels(('NEST', NEST + V(0, 0, 0.18), 0.4))
def pups_in_nest(Tg, kind='stand'):
    for i, p in enumerate(pups): S(p, kind, Tg + i * 0.7, NEST + V(-0.22 + 0.22 * i, -0.025 * (i % 2), -0.16), [0.3, math.pi - 0.2, 0.1][i], PUP)
SN_T = lambda: tun_track('main', 0.0, full('main'), lead=(-1.4, -0.15), tail=((4.6, -1.05), (4.95, -1.07), (5.2, -1.05)))
def sh_long_crawl(t, Tg):
    snake_on(SN_T(), 0.35 + 0.18 * t, amp=0.012, side_axis=V(0, 1, 0)); pups_in_nest(Tg)
    C(CUT(2.6, -0.5) + V(0, -6.1, 0.15), CUT(2.6, -0.5), CUT(2.55, -0.5) + V(0, -5.8, 0.15), CUT(2.55, -0.5), lens=26)
def sh_dark_crawl(t, Tg):
    d = 0.75 + 0.15 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0)); h = SN_T().at(d)[0]
    push(h + V(0.25, -0.75, 0.04), h + V(0.05, 0, -0.01), lens=40, k=0.15)
def sh_doesnt_care(t, Tg):
    d = 0.95 + 0.12 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0), lift=0.015 * math.sin(t * 5)); h = SN_T().at(d)[0]
    push(h + V(0.0, -0.55, 0.06), h + V(-0.05, 0, 0), lens=45, k=0.12)
def sh_keeps_sliding(t, Tg):
    d = 1.15 + 0.2 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0)); h = SN_T().at(d)[0]
    C(h + V(-0.4, -1.2, 0.1), h + V(-0.4, 0, 0), h + V(-0.2, -1.2, 0.1), h + V(-0.2, 0, 0), lens=30)
def sh_one_foot(t, Tg):
    d = 1.45 + 0.12 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0)); h = SN_T().at(d)[0]
    push(h + V(-0.25, -0.6, 0.05), h + V(-0.25, 0, -0.02), lens=42, k=0.12)
    labels(('1 FOOT', h + V(-0.15, 0, 0.12), 0.5))
def sh_shortcut(t, Tg):
    s = full('short') * ease((Tg - 20.6) / 1.3)
    in_tunnel(hero, 'dig', Tg, 'short', max(0.15, s - 0.2)); p, _ = tpath('short', max(0.15, s - 0.2))
    debris(p + V(-0.05, 0, 0.08), V(-1, 0, 0.6), Tg, speed=0.7)
    snake_on(SN_T(), 1.6 + 0.1 * t, amp=0.012, side_axis=V(0, 1, 0))
    C(CUT(1.6, -0.6) + V(0, -3.1, 0.15), CUT(1.6, -0.62), CUT(1.75, -0.6) + V(0, -2.9, 0.15), CUT(1.75, -0.62), lens=28)
    labels(('SHORTCUT', CUT(1.6, -0.48), 0.3))
def sh_race(t, Tg):
    s = 0.9 + 1.2 * t; in_tunnel(hero, 'run', Tg, 'short', s); p, _ = tpath('short', s)
    snake_on(SN_T(), 1.72 + 0.1 * t, amp=0.012, side_axis=V(0, 1, 0))
    C(p + V(-0.1, -1.0, 0.05), p + V(0.1, 0, 0), p + V(0.05, -0.95, 0.05), p + V(0.15, 0, 0), lens=30)
def sh_pack(t, Tg):
    hx = CX + 3.2
    S(hero, 'pack', Tg, V(hx, -0.07, -1.04), math.pi, SQ)
    snake_on(SN_T(), 3.0 + 0.15 * t, amp=0.012, side_axis=V(0, 1, 0))
    push(CUT(3.08, -0.9) + V(0.05, -0.8, 0.06), CUT(3.05, -0.9), lens=36, k=0.15)
    labels(('DIRT WALL', CUT(3.05, -0.72), 0.5))
def sh_wall_wide(t, Tg):
    S(hero, 'pack', Tg, V(CX + 3.2, -0.07, -1.04), math.pi, SQ)
    d = 3.3 + 0.25 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0))
    C(CUT(2.7, -0.85) + V(0, -1.9, 0.1), CUT(2.7, -0.85), CUT(2.8, -0.85) + V(0, -1.7, 0.1), CUT(2.8, -0.85), lens=30)
def sh_loose(t, Tg):
    S(hero, 'stand', Tg, V(CX + 3.25, -0.07, -1.04), math.pi, SQ)
    d = 3.78 + 0.04 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0))
    debris(CUT(3.0, -0.8), V(0, 0, -1), Tg, rate=0.9, spread=0.15, speed=0.05, n=6, g=-0.6, life=0.6)
    push(CUT(3.02, -0.9) + V(0, -0.6, 0.05), CUT(3.02, -0.9), lens=45, k=0.12)
    labels(('LOOSE DIRT', CUT(3.05, -0.74), 0.4))
def sh_push_through(t, Tg):
    d = 3.82 + 0.4 * ease(t / 1.2); snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0)); h = SN_T().at(d)[0]
    S(hero, 'run', Tg, V(CX + 3.35 + 0.35 * t, -0.07, -1.04), 0.0, SQ)
    if t > 0.4: debris(CUT(3.08, -0.86), V(1, 0, 0.3), Tg, rate=1.2, speed=0.6, n=12)
    push(CUT(3.05, -0.9) + V(0.05, -0.9, 0.06), CUT(3.05, -0.9), lens=36, k=0.12)
def sh_back_tunnel(t, Tg):
    s = full('back') * ease((Tg - 29.5) / 1.6); in_tunnel(hero, 'dig', Tg, 'back', max(0.1, s - 0.18)); p, _ = tpath('back', max(0.1, s - 0.18))
    debris(p + V(-0.03, 0, -0.02), V(-0.5, 0, -0.3), Tg, speed=0.5); pups_in_nest(Tg)
    C(CUT(5.1, -0.45) + V(0, -2.2, 0.0), CUT(5.1, -0.45), CUT(5.2, -0.42) + V(0, -2.0, 0.0), CUT(5.2, -0.42), lens=30)
    labels(('BACK DOOR', CUT(5.45, -0.1), 0.5))
def sh_pups_out(t, Tg):
    for i, p in enumerate(pups): in_tunnel(p, 'run', Tg + i * 0.3, 'back', 0.15 + 0.7 * t - 0.16 * i, scale=PUP)
    in_tunnel(hero, 'stand', Tg, 'back', 0.05, forward=False)
    C(CUT(5.35, -0.4) + V(0, -1.5, 0.05), CUT(5.35, -0.4), CUT(5.45, -0.32) + V(0, -1.4, 0.05), CUT(5.45, -0.32), lens=32)
def sh_breaks_in(t, Tg):
    d = 4.3 + 0.65 * ease(t / 1.1); snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0), lift=0.02 * ease(t))
    debris(CUT(4.3, -0.86), V(1, 0, 0.4), Tg, rate=1.0, speed=0.4, n=8)
    hh = SN_T().at(4.3)[0]; tg = (hh + NEST + V(-0.2, 0, 0)) * 0.5
    push(tg + V(0, -1.45, 0.1), tg, lens=32, k=0.1)
def sh_empty(t, Tg):
    d = 5.1 + 0.08 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0), lift=0.03 + 0.01 * math.sin(t * 4))
    push(NEST + V(0.05, -0.85, 0.05), NEST + V(0.0, 0, -0.03), lens=40, k=0.18)
    labels(('EMPTY', NEST + V(0.1, 0, 0.15), 0.25))
BX = (-0.95, 1.15)
def sh_pups_sun(t, Tg):
    for i, p in enumerate(pups): S(p, 'stand' if i != 1 else 'alert', Tg + i, gp(BX[0] + 0.25 * math.cos(i * 2.1 + 0.5), BX[1] + 0.25 * math.sin(i * 2.1 + 0.5) - 0.1), -1.2 + i, PUP)
    S(hero, 'alert', Tg, gp(BX[0] + 0.12, BX[1] - 0.25), -1.0)
    push(gp(BX[0] + 0.6, BX[1] - 1.0, 0.22), gp(BX[0], BX[1], 0.05), lens=34, k=0.12)
def sh_map_smarter(t, Tg):
    snake_on(trk_creep, 1.0 + 0.4 * t, amp=0.035)
    C(MAP_L + V(-1.2, 0.3, -0.6), MAP_T + V(-1.0, -1.1, 0), MAP_L + V(-1.7, 1.0, -1.2), MAP_T + V(-1.0, -1.1, 0), lens=26)
def sh_stops(t, Tg):
    snake_on(trk_creep, trk_creep.L + 0.06 * t, amp=0.035, lift=0.04 + 0.02 * math.sin(t * 3))
    h = trk_creep.at(trk_creep.L)[0]; push(h + V(0.45, -0.3, 0.12), h + V(0, 0.05, 0.02), lens=38, k=0.12)
def sh_coils(t, Tg):
    snake_clip('06_Coiled_Rest', t, COIL, math.radians(30), at=-80 + 0, up=0.85)
    push(COIL + V(0.15, -0.6, 0.22), COIL + V(0.05, 0.05, 0.03), lens=32, k=0.12)
    labels(('FRONT DOOR', V(0.0, 0.0, 0.14), 0.3))
def sh_waits(t, Tg):
    snake_clip('06_Coiled_Rest', t + 1.6, COIL, math.radians(30), at=-80, up=0.85)
    S(hero, 'peek', Tg, V(0.02, 0.02, -0.12), math.radians(-60), pitch=-0.3)
    # from the yard side: the coiled snake in front, the squirrel peeking behind it (same side as the next beat, so the glide is short)
    push(gp(-0.62, -1.15, 0.16), gp(-0.16, -0.14, 0.06), lens=30, k=0.1)
def sh_pile(t, Tg):
    snake_clip('06_Coiled_Rest', t + 3.3, COIL, math.radians(30), at=-80, up=0.85)   # still coiled by the door
    S(hero, 'pack', Tg, gp(0.12, 0.05), math.radians(35)); debris(gp(0.25, 0.18, 0.05), V(0.6, 0.6, 0.2), Tg, speed=0.6)
    push(gp(-0.45, -0.75, 0.3), gp(0.25, 0.18, 0.08), lens=32, k=0.12)
def sh_tall_mound(t, Tg):
    S(hero, 'walk', Tg, gp(0.08 + 0.18 * t, 0.0 + 0.15 * t), math.radians(40))
    push(gp(1.3, -0.75, 0.25), gp(0.3, 0.2, 0.12), lens=34, k=0.1, rise=0.05)
    labels(('MOUND', V(0.42, 0.34, 0.5), 0.3))
MTOP = V(0.42, 0.34, 0.33)
def sh_stand_top(t, Tg):
    S(hero, 'alert', Tg, MTOP, math.radians(-120), look=0.2 * math.sin(t))
    push(MTOP + V(0.55, -0.6, 0.05), MTOP + V(0, 0, 0.12), lens=36, k=0.12, rise=0.04)
def sh_spot(t, Tg):
    S(hero, 'alert', Tg, MTOP, math.radians(-130), look=0.1)
    snake_on(trk_creep, 2.0 + 0.08 * t, amp=0.035)
    C(MTOP + V(0.25, 0.5, 0.12), V(-1.1, -1.4, 0.0), MTOP + V(0.22, 0.45, 0.11), V(-1.0, -1.3, 0.0), lens=30)
def sh_wave(t, Tg):
    S(hero, 'flag', Tg, MTOP, math.radians(-130))
    push(MTOP + V(0.75, -0.55, 0.12), MTOP + V(0, 0, 0.17), lens=34, k=0.1)
def sh_heat(t, Tg):
    S(hero, 'flag', Tg, MTOP, math.radians(-130)); HEAT.outputs[0].default_value = ease(t / 0.6)
    push(MTOP + V(0.8, -0.35, 0.15), MTOP + V(0.05, 0.1, 0.2), lens=34, k=0.12)
    labels(('HEAT', MTOP + V(0.1, 0.15, 0.42), 0.3))
def sh_pits(t, Tg):
    snake_on(trk_creep, 2.05, amp=0.035, lift=0.05); h = trk_creep.at(2.05)[0] + V(0, 0, 0.05)
    push(h + V(0.24, -0.18, 0.06), h + V(0, 0, 0), lens=50, k=0.15)   # side-on, so the turn into the snake's view is 90 deg
    labels(('HEAT PITS', h + V(0.02, 0, 0.07), 0.3))
def sh_thermal(t, Tg):
    S(hero, 'flag', Tg, MTOP, math.radians(-130)); HEAT.outputs[0].default_value = 1.0; WARM.outputs[0].default_value = 1.6
    sun.data.energy = 0.35
    for b in WORLD_BG: b.inputs[0].default_value = (0.0, 0.0, 0.0, 1)
    SH['fx'] = 'thermal'
    h = trk_creep.at(2.05)[0]
    push(h + V(0.0, 0.0, 0.1), MTOP + V(0, 0, 0.15), lens=40, k=0.2)
def sh_ruined(t, Tg):
    d = 2.05 - 0.2 * ease(t / 0.6); snake_on(trk_creep, d, amp=0.035, lift=0.05 * (1 - ease(t / 0.6))); h = trk_creep.at(d)[0]
    push(h + V(0.3, -0.22, 0.08), h + V(0, 0, 0.02), lens=42, k=0.1)
def sh_slides_away(t, Tg):
    d = 0.2 + 0.7 * t; snake_on(trk_away, d, amp=0.035)
    S(hero, 'alert', Tg, MTOP, math.radians(-130))
    h = trk_away.at(d)[0]; t_ = trk_away.at(d)[1]; side = t_.cross(V(0, 0, 1)).normalized()
    push(h + t_ * 0.35 + side * 0.4 + V(0, 0, 0.16), h + V(0, 0, 0.02), lens=34, k=0.05)
def sh_mound_watch(t, Tg):
    S(hero, 'alert', Tg, MTOP, math.radians(-110), look=0.3 * math.sin(t * 1.2))
    push(gp(1.8, -1.4, 0.7), MTOP, lens=30, k=0.1)
def sh_gives_up(t, Tg):
    sh_map(t, Tg); S(hero, 'alert', Tg, MTOP, math.radians(-110)); snake_on(trk_away, 1.4 + 0.5 * t, amp=0.035)
    labels(('MOUND', V(0.42, 0.34, 0.55), 0.3))
FEED = gp(2.4, -1.4)
def sh_follows_smell(t, Tg):
    d = 1.6 + 0.4 * t; snake_on(trk_in, d, amp=0.03, lift=0.02 * math.sin(t * 6)); h = trk_in.at(d)[0]
    push(h + V(0.4, -0.35, 0.12), h + V(0.05, 0.05, 0.0), lens=40, k=0.12)
def sh_down_hole(t, Tg):
    d = 0.45 + 0.35 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0))
    h = SN_T().at(0.45 + 0.35 * 0.8)[0]          # frame the head's path, not the empty tunnel below it
    push(h + V(-0.05, -1.05, 0.08), h + V(0.0, 0, -0.02), lens=34, k=0.12)
def sh_eating(t, Tg):
    # on the ground right above the cutaway, so the snake below and the squirrel above share one frame (no trip out of the hole)
    S(hero, 'chew', Tg, gp(CX - 0.6, 0.12), math.radians(-60))
    d = 0.85 + 0.3 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0))
    push(CUT(-0.2, -0.12) + V(0, -1.9, 0.12), CUT(-0.2, -0.12), lens=30, k=0.1)
def sh_too_small(t, Tg):
    pups_in_nest(Tg, 'stand'); d = 4.85 + 0.06 * t; snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0), lift=0.02)
    push(NEST + V(-0.25, -0.95, 0.05), NEST + V(-0.2, 0, -0.04), lens=36, k=0.15)
    labels(('PUPS', NEST + V(0.0, 0, 0.12), 0.4))
SKIN0 = skin.location.copy()
def sh_drag_skin(t, Tg):
    # dragged along the ground above the cutaway to the burrow mouth, then straight down the tunnel (skin_in)
    p = gp(CX - 1.15 + 0.55 * t, 0.12); S(hero, 'walk', Tg, p, 0.0)
    skin.location = p + V(-0.6, -0.03, 0.02); skin.rotation_euler = (0, 0, 0); vis([skin])
    push(p + V(-0.4, -1.6, 0.12), p + V(-0.4, 0, -0.03), lens=32, k=0.1)
    labels(('SNAKE SKIN', p + V(-0.45, 0, 0.12), 0.4))
def sh_skin_in(t, Tg):
    s = full('main') - 1.2 + 1.05 * min(1.0, t / 1.0); in_tunnel(hero, 'walk', Tg, 'main', s); p, tg = tpath('main', s)
    skin.location = p + V(-0.42, -0.02, 0.03); skin.rotation_euler = (0, 0, 0); skin.scale = (1, 0.4, 0.6); vis([skin])
    pups_in_nest(Tg)
    C(p + V(0.05, -1.4, 0.15), p + V(0.05, 0, 0), p + V(0.25, -1.3, 0.12), p + V(0.25, 0, 0), lens=30)
def sh_chew(t, Tg):
    in_tunnel(hero, 'chew', Tg, 'main', full('main') - 0.15, forward=True)
    p, _ = tpath('main', full('main') - 0.15); skin.location = p + V(-0.3, -0.02, 0.02); skin.scale = (0.6, 0.4, 0.5); vis([skin])
    push(p + V(0.15, -0.7, 0.1), p + V(0.05, 0, 0.08), lens=40, k=0.15)
def sh_lick(t, Tg):
    S(hero, 'lick', Tg, NEST + V(-0.05, -0.03, -0.16), 0.0)
    pups_in_nest(Tg)
    push(NEST + V(0.1, -0.8, 0.08), NEST + V(0.0, 0, -0.04), lens=40, k=0.15)
def sh_copy(t, Tg):
    for i, p in enumerate(pups): S(p, 'lick', Tg + i * 0.4, NEST + V(-0.18 + 0.17 * i, -0.02, -0.16), [0.2, math.pi - 0.2, 0.0][i], PUP, side=(-1) ** i)
    push(NEST + V(0.0, -0.75, 0.05), NEST + V(0.0, 0, -0.06), lens=40, k=0.15)
def scent(center, t, n=10, spread=0.5, rise=0.25):
    rr = random.Random(5)
    for i in range(n):
        o = SCENT[i]; ph = (t * 0.6 + i / n) % 1.0
        o.location = Vector(center) + V(rr.uniform(-spread, spread), -0.08, rise * ph + rr.uniform(-0.05, 0.05)); s = math.sin(ph * math.pi) * 1.1
        o.scale = (s, 0.4, s); DEB_ON.append(o.name)
def sh_smells(t, Tg):
    S(hero, 'stand', Tg, NEST + V(-0.32, -0.03, -0.16), 0.0); pups_in_nest(Tg)
    scent(CUT(2.6, -0.75), Tg, spread=2.0, rise=0.3)
    C(CUT(2.6, -0.55) + V(0, -4.4, 0.2), CUT(2.6, -0.55), CUT(2.6, -0.55) + V(0, -4.0, 0.2), CUT(2.6, -0.55), lens=26)
    labels(('SNAKE SMELL', CUT(2.6, -0.32), 0.4))
def sh_not_lunch(t, Tg):
    d = 1.3 - 0.25 * ease((t - 0.3) / 0.6); snake_on(SN_T(), d, amp=0.012, side_axis=V(0, 1, 0), lift=0.03 * ease(t / 0.3))
    scent(CUT(1.6, -0.82), Tg, n=4, spread=0.25, rise=0.15); h = SN_T().at(d)[0]
    push(h + V(0.1, -0.7, 0.05), h + V(0.05, 0, 0), lens=40, k=0.12)
def sh_watches(t, Tg):
    snake_on(trk_creep, 1.0, amp=0.035, lift=0.04 + 0.01 * math.sin(t * 2)); h = trk_creep.at(1.0)[0]
    push(h + V(0.32, -0.3, 0.08), h + V(0, 0, 0.03), lens=42, k=0.1)
def pups_outside(Tg):
    for i, p in enumerate(pups): S(p, 'stand' if i != 2 else 'chew', Tg + i, gp(-0.25 + 0.2 * i, -0.3 - 0.12 * (i % 2)), -1.6 + 0.5 * i, PUP)
def sh_pups_sit(t, Tg):
    pups_outside(Tg)
    push(gp(0.2, -1.1, 0.16), gp(-0.05, -0.32, 0.04), lens=36, k=0.12)
def sh_creeps(t, Tg):
    pups_outside(Tg); d = 0.8 + 0.5 * t; snake_on(trk_creep, d, amp=0.035)
    h = trk_creep.at(d)[0]
    C(h + V(-0.3, -0.5, 0.06), gp(-0.1, -0.35, 0.03), h + V(-0.15, -0.35, 0.06), gp(-0.1, -0.35, 0.03), lens=30)
def sh_escape_dig(t, Tg):
    e = ESC[0]; hp = gp(e[0] - 0.14, e[1] - 0.1); S(hero, 'dig', Tg, hp, math.atan2(0.1, 0.14))
    debris(gp(e[0] - 0.24, e[1] - 0.17, 0.04), V(-0.7, -0.5, 0), Tg)
    push(hp + V(0.25, -0.6, 0.16), hp + V(0.05, 0.02, 0.05), lens=34, k=0.12)
    labels(('ESCAPE HOLES', gp(e[0], e[1], 0.22), 0.3))
def sh_count(t, Tg):
    # overhead map, but the squirrel keeps digging at the first escape hole (no jump from the last beat)
    e = ESC[0]; hp = gp(e[0] - 0.14, e[1] - 0.1); S(hero, 'dig', Tg, hp, math.atan2(0.1, 0.14))
    debris(gp(e[0] - 0.24, e[1] - 0.17, 0.04), V(-0.7, -0.5, 0), Tg)
    C(hp + V(0.9, -1.4, 1.5), hp + V(0.35, 0.3, 0), hp + V(0.75, -1.2, 1.3), hp + V(0.35, 0.3, 0), lens=30); n = 5 if Tg < 84.8 else (10 if Tg < 85.2 else 20)
    SH['labels'] = [(str(n), hp + V(0.35, 0.3, 0.25), 0.0)]
def sh_jump(t, Tg):
    e = ESC[2]; p0 = gp(e[0] - 0.4, e[1] - 0.15); k = ease((t - 1.9) / 0.5)   # the dive lands on 'from a hole'
    if t < 1.9: S(pups[0], 'stand', Tg, p0, 0.3, PUP)
    else:
        p = p0.lerp(gp(e[0], e[1], -0.25 * max(0, k - 0.7) / 0.3), k) + V(0, 0, 0.08 * math.sin(k * math.pi))
        S(pups[0], 'run', Tg, p, math.atan2(0.15, 0.4), PUP)
    mid = p0.lerp(gp(e[0], e[1]), 0.4)
    push(mid + V(0.05, -0.85, 0.5), mid + V(0, 0, 0.02), lens=34, k=0.1)   # high enough to clear the grass blades
def sh_chirp(t, Tg):
    S(hero, 'screech' if t > 0.7 else 'alert', Tg, MTOP, math.radians(-110), look=0.0)
    push(MTOP + V(0.25, -0.45, 0.14), MTOP + V(0, 0, 0.16), lens=46, k=0.12)
    labels(('CHIRP', MTOP + V(0.05, 0, 0.32), 0.85))
def sh_vanish(t, Tg):
    for i, p in enumerate(pups):
        e = ESC[i + 1] if i else (0.0, 0.0); t0 = 0.35 + 0.15 * i; k = ease((t - t0) / 0.25)
        S(p, 'alert' if t < t0 else 'run', Tg + i, gp(e[0] - 0.05, e[1] - 0.05, -0.28 * k), 0.4 * i, PUP)
    S(hero, 'screech', Tg, MTOP, math.radians(-110), look=0.0)
    push(gp(0.7, -1.5, 0.55), gp(0.15, 0.0, 0.03), lens=30, k=0.08)
def sh_creative(t, Tg):
    d = trk_esc.at(0)[0]; snake_on(trk_esc, 1.0 + 0.2 * t, amp=0.035, lift=0.03); h = trk_esc.at(1.0 + 0.2 * t)[0]
    push(h + V(0.35, -0.35, 0.12), h + V(0.0, 0.05, 0.03), lens=40, k=0.12)
def sh_into_new(t, Tg):
    snake_on(trk_esc, 1.35 + 0.6 * t, amp=0.035); e = ESC[5]
    push(gp(e[0] + 0.5, e[1] - 0.8, 0.35), gp(e[0] - 0.15, e[1], 0.0), lens=32, k=0.1)
ESC_T = lambda: tun_track('esc1', full('esc1'), 0.0, lead=(2.9, 2.25))
def sh_hunts(t, Tg):
    d = 0.45 + 0.35 * t; snake_on(ESC_T(), d, amp=0.01, side_axis=V(0, 1, 0))
    in_tunnel(hero, 'alert', Tg, 'main', 3.3, forward=False)
    C(CUT(2.6, -0.55) + V(0, -2.4, 0.1), CUT(2.6, -0.55), CUT(2.5, -0.55) + V(0, -2.2, 0.1), CUT(2.5, -0.55), lens=30)
def sh_join(t, Tg):
    s = full('join') * ease((Tg - 98.0) / 1.9); in_tunnel(hero, 'dig', Tg, 'join', max(0.12, s - 0.2)); p, _ = tpath('join', max(0.12, s - 0.2))
    debris(p + V(-0.05, 0, 0.06), V(-1, 0, 0.6), Tg, speed=0.6)
    for i, nb in enumerate(nbs[:1]): S(nb, 'stand', Tg, NBC + V(0.05, -0.02, -0.11), math.pi, SQ)
    C(CUT(6.0, -0.75) + V(0, -2.6, 0.1), CUT(6.0, -0.75), CUT(6.1, -0.75) + V(0, -2.4, 0.1), CUT(6.1, -0.75), lens=28)
    labels(('NEIGHBOURS', CUT(7.4, -0.4), 0.5))
def sh_scream(t, Tg):
    in_tunnel(hero, 'screech', Tg, 'join', 0.5, forward=False); p, _ = tpath('join', 0.5)
    push(p + V(-0.1, -0.95, 0.05), p + V(0, 0, 0.07), lens=40, k=0.12)
def sh_colony(t, Tg):
    for i, s_ in enumerate([hero] + nbs):
        nm = 'join' if i < 2 else 'nb'
        if nm == 'join': in_tunnel(s_, 'run', Tg + i * 0.2, 'join', full('join') - 0.25 - 0.9 * t - 0.25 * i, forward=False)
        else: in_tunnel(s_, 'run', Tg + i * 0.2, 'nb', 0.2 + 0.6 * t + 0.25 * (i - 2))
    C(CUT(6.0, -0.75) + V(0, -2.6, 0.1), CUT(6.0, -0.75), CUT(5.8, -0.75) + V(0, -2.4, 0.1), CUT(5.8, -0.75), lens=28)
ET = lambda: tun_track('main', 2.0, full('main'))
def sh_kick_tunnel(t, Tg):
    d = 1.2; snake_on(ET(), d, amp=0.01, side_axis=V(0, 1, 0), lift=0.02); h = ET().at(d)[0]
    for i, s_ in enumerate([hero] + nbs[:2]):
        in_tunnel(s_, 'kick', Tg + i * 0.13, 'main', 3.3 + 0.32 + 0.22 * i, forward=False)
    debris(h + V(0.2, 0, 0.05), V(-1, 0, 0.3), Tg, rate=2.2, speed=1.0, n=16, spread=0.1)
    push(h + V(0.35, -1.0, 0.08), h + V(0.3, 0, 0.02), lens=34, k=0.12)
def sh_backs_out(t, Tg):
    d = 1.2 - 1.2 * ease(t / 1.4); snake_on(ET(), d, amp=0.01, side_axis=V(0, 1, 0)); h = ET().at(d)[0]
    for i, s_ in enumerate([hero] + nbs[:2]):
        in_tunnel(s_, 'run' if t > 0.4 else 'kick', Tg + i * 0.13, 'main', 3.62 + 0.22 * i - 1.0 * ease(t / 1.4), forward=False)
    C(CUT(3.3, -0.8) + V(0, -2.0, 0.1), CUT(3.3, -0.8), CUT(3.0, -0.8) + V(0, -1.9, 0.1), CUT(3.0, -0.8), lens=30)
HOPE = gp(-1.5, -2.3, ZS)
trk_hope = rigs.Track([gp(-2.8, -3.6, ZS), gp(-2.2, -3.1, ZS), gp(-1.7, -2.6, ZS), gp(-1.3, -2.0, ZS)])
def sh_hopeless(t, Tg):
    snake_on(trk_hope, 1.0 + 0.05 * t, amp=0.04, lam=0.4); h = trk_hope.at(1.05)[0]
    C(h + V(0.6, -0.4, 0.25), h + V(0, 0, 0.02), h + V(0.5, -0.3, 0.18), h + V(0, 0, 0.02), lens=36)
def sh_last_thing(t, Tg):
    snake_on(trk_hope, 1.1 + 0.05 * t, amp=0.04, lam=0.4, lift=0.06 * ease(t / 0.8)); rigs.rattle(sn, 0.85); h = trk_hope.at(1.15)[0]
    push(h + V(0.3, 0.12, 0.1), h + V(0, 0, 0.05), lens=44, k=0.15)
def sh_map_last(t, Tg):
    S(hero, 'stand', Tg, V(0.05, 0.05, -0.2), 0.0)
    snake_on(trk_hope, 1.18 + 0.3 * t, amp=0.04, lam=0.4)   # same snake, same place as last_thing (no teleport)
    tg = trk_hope.at(1.4)[0]   # portrait frame is narrow: hold on the snake, the burrow sits behind him
    C(tg + V(1.4, -1.5, 1.6), tg, tg + V(1.1, -1.2, 1.2), tg, lens=30)
def sh_wait_door(t, Tg):
    snake_clip('06_Coiled_Rest', t + 2.0, COIL, math.radians(30), at=-80, up=0.85)
    push(gp(-0.3, -1.25, 0.22), gp(-0.25, -0.2, 0.05), lens=34, k=0.12)
def sh_step_out(t, Tg):
    snake_clip('06_Coiled_Rest', t + 3.2, COIL, math.radians(30), at=-80, up=0.85)
    z = -0.15 + 0.15 * ease(t / 0.8); S(hero, 'walk' if t < 0.8 else 'stand', Tg, V(0.02 + 0.12 * ease(t / 0.8), -0.03, z), math.radians(-60))
    push(gp(0.55, -0.8, 0.14), gp(0.0, -0.05, 0.06), lens=36, k=0.12)
HPOS = V(0.2, -0.06, 0.0); HFL = V(0.155, -0.105, 0.06)     # hero position and its flank facing the snake
trk_strike = rigs.Track([COIL + V(-0.35, -0.15, ZS), COIL + V(-0.2, 0.05, ZS), COIL + V(-0.05, -0.08, ZS), COIL + V(0.1, 0.0, ZS + 0.03), HFL])
D_HIT = trk_strike.L - 0.035; D0 = D_HIT - 0.3
def sh_strike(t, Tg):
    k = ease((t - 0.35) / 0.15); back = ease((t - 0.75) / 0.4)
    d = D0 + (D_HIT - D0) * k - 0.25 * back
    snake_on(trk_strike, d, amp=0.05, lam=0.22, lift=0.06 * (1 - k) + 0.02); rigs.rattle(sn, 0.85)
    S(hero, 'hurt' if t > 0.5 else 'stand', max(0, t - 0.5), V(0.2, -0.06, 0.0), math.radians(-60))
    push(gp(0.3, -1.05, 0.2), gp(0.06, -0.14, 0.06), lens=32, k=0.1)   # centred between the strike and the squirrel
    labels(('FANGS', V(0.15, -0.08, 0.2), 0.55))
def sh_venom(t, Tg):
    S(hero, 'stand', Tg, V(0.2, -0.06, 0.0), math.radians(-60))
    a = hero['arm']; bpy.context.view_layer.update(); spot = a.matrix_world @ a.pose.bones['DEF-spine.008'].head + V(0.0, -0.03, 0.0)
    for i, o in enumerate(VEN):
        s = max(0.0, 1 - ease((t - 0.4 - 0.25 * i) / 0.5)); o.location = spot + V(0.012 * (i - 1.5), -0.03, 0.01 * (i % 2)); o.scale = (s, s, s)
        if s > 0.01: DEB_ON.append(o.name)
    push(spot + V(0.22, -0.32, 0.08), spot, lens=50, k=0.12)
    labels(('VENOM', spot + V(0.0, -0.02, 0.08), 0.3), ('BLOOD', spot + V(-0.06, 0, -0.06), 0.9))
def sh_shake(t, Tg):
    S(hero, 'shake', t, V(0.2, -0.06, 0.0), math.radians(-60))
    push(gp(0.75, -0.55, 0.12), gp(0.18, -0.05, 0.08), lens=38, k=0.1)
def sh_kick_eyes(t, Tg):
    S(hero, 'kick', Tg, V(0.22, -0.05, 0.0), math.radians(-140))
    hd = trk_strike.at(D0)[0]; snake_on(trk_strike, D0 - 0.2 * ease((t - 0.6) / 0.6), amp=0.05, lam=0.22, lift=0.05)
    debris(V(0.12, -0.12, 0.05), (hd - V(0.12, -0.12, 0.05)) * 3, Tg, rate=2.4, speed=1.6, n=18, spread=0.15, g=-6.0, life=0.3)
    mid = (hd + V(0.22, -0.05, 0.03)) * 0.5
    push(mid + V(0.55, -0.6, 0.14), mid + V(0, 0, 0.02), lens=32, k=0.1)
    labels(('EYES', hd + V(0.0, 0, 0.12), 0.9))
def sh_for_good(t, Tg):
    snake_on(trk_out, 0.6 + 1.0 * t, amp=0.035)
    S(hero, 'alert', Tg, V(0.2, -0.06, 0.0), math.radians(-60))
    h = trk_out.at(0.6 + 1.0 * t)[0]; C(h + V(0.45, 0.35, 0.4), h, h + V(0.4, 0.3, 0.36), h + V(0.05, -0.05, 0), lens=30)   # side-on, same side as kick_eyes (no whip)
def sh_pack_door(t, Tg):
    S(hero, 'pack', Tg, CUT(0.32, -0.27) + V(0, -0.01, -0.06), math.pi, pitch=-0.6)
    debris(CUT(0.15, -0.1), V(-0.3, 0, 0.8), Tg, speed=0.3, n=8)
    push(CUT(0.2, -0.15) + V(0.05, -0.9, 0.05), CUT(0.2, -0.15), lens=36, k=0.15)
    labels(('DOOR', CUT(0.12, 0.12), 0.4))
def sh_network(t, Tg):
    pups_in_nest(Tg); S(hero, 'stand', Tg, NEST + V(-0.35, -0.03, -0.16), 0.0)
    C(CUT(1.8, -0.55) + V(0, -3.0, 0.4), CUT(1.8, -0.6), CUT(6.2, -0.55) + V(0, -3.0, 0.4), CUT(6.2, -0.6), lens=24)
    labels(('BURROW', CUT(3.9, -0.05), 0.4))
def sh_map_end(t, Tg):
    sh_map(t, Tg)
def sh_loop(t, Tg):
    # the film's first frame: same camera and pose so the loop is invisible
    SH['loopframe'] = True
    sh_open(t * 0 + SH['u'] * 0 + 0.0 if False else t, Tg)

SHOTS = [
    (0.0, 'open', sh_open), (1.1, 'cut_dig', sh_cut_dig), (2.25, 'cut_pups', sh_cut_pups), (3.1, 'map_home', sh_map_home),
    (4.6, 'snake_intro', sh_snake_intro), (6.0, 'snake_in', sh_snake_in), (7.9, 'dig_deeper', sh_dig_deeper), (9.25, '3ft', sh_3ft),
    (10.3, '30ft', sh_30ft), (11.45, 'nest', sh_nest), (13.4, 'long_crawl', sh_long_crawl), (14.8, 'dark_crawl', sh_dark_crawl),
    (16.3, 'doesnt_care', sh_doesnt_care), (17.5, 'keeps_sliding', sh_keeps_sliding), (19.0, 'one_foot', sh_one_foot),
    (20.45, 'shortcut', sh_shortcut), (21.9, 'race', sh_race), (23.0, 'pack', sh_pack), (24.4, 'wall_wide', sh_wall_wide),
    (25.6, 'loose', sh_loose), (27.25, 'push_through', sh_push_through), (29.3, 'back_tunnel', sh_back_tunnel),
    (31.0, 'pups_out', sh_pups_out), (32.6, 'breaks_in', sh_breaks_in), (34.2, 'empty', sh_empty), (35.1, 'pups_sun', sh_pups_sun),
    (36.9, 'map_smarter', sh_map_smarter), (38.5, 'stops', sh_stops), (39.85, 'coils', sh_coils), (41.5, 'waits', sh_waits),
    (43.2, 'pile', sh_pile), (45.3, 'tall_mound', sh_tall_mound), (46.9, 'stand_top', sh_stand_top), (48.7, 'spot', sh_spot),
    (50.1, 'wave', sh_wave), (51.1, 'heat', sh_heat), (52.35, 'pits', sh_pits), (53.3, 'thermal', sh_thermal), (55.4, 'ruined', sh_ruined),
    (56.6, 'slides_away', sh_slides_away), (57.55, 'mound_watch', sh_mound_watch), (58.9, 'gives_up', sh_gives_up),
    (60.8, 'follows_smell', sh_follows_smell), (62.2, 'down_hole', sh_down_hole), (63.25, 'eating', sh_eating),
    (64.2, 'too_small', sh_too_small), (66.8, 'drag_skin', sh_drag_skin), (68.6, 'skin_in', sh_skin_in), (69.6, 'chew', sh_chew),
    (70.3, 'lick', sh_lick), (71.8, 'copy', sh_copy), (73.0, 'smells', sh_smells), (75.4, 'not_lunch', sh_not_lunch),
    (76.3, 'watches', sh_watches), (78.8, 'pups_sit', sh_pups_sit), (80.5, 'creeps', sh_creeps), (82.4, 'escape_dig', sh_escape_dig),
    (84.4, 'count', sh_count), (86.3, 'jump', sh_jump), (89.1, 'chirp', sh_chirp), (90.8, 'vanish', sh_vanish),
    (92.7, 'creative', sh_creative), (94.4, 'into_new', sh_into_new), (96.1, 'hunts', sh_hunts), (97.8, 'join', sh_join),
    (100.2, 'scream', sh_scream), (101.2, 'colony', sh_colony), (103.5, 'kick_tunnel', sh_kick_tunnel), (105.3, 'backs_out', sh_backs_out),
    (106.5, 'hopeless', sh_hopeless), (109.0, 'last_thing', sh_last_thing), (110.6, 'map_last', sh_map_last), (112.3, 'wait_door', sh_wait_door),
    (113.5, 'step_out', sh_step_out), (114.9, 'strike', sh_strike), (116.9, 'venom', sh_venom), (119.1, 'shake', sh_shake),
    (120.0, 'kick_eyes', sh_kick_eyes), (121.6, 'for_good', sh_for_good), (123.2, 'pack_door', sh_pack_door), (125.6, 'network', sh_network),
    (127.1, 'map_end', sh_map_end), (129.25, 'loop', sh_loop),
]
END = 131.2
NF = int(math.ceil(END * FPS))
def shot_at(Tg):
    k = max(i for i, s in enumerate(SHOTS) if s[0] <= Tg + 1e-6)
    s0 = SHOTS[k][0]; s1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else END
    return k, s0, s1

ALLCAST = [o for o in cast.objects if o.type == 'MESH']
# ---------------- ONE CONTINUOUS CAMERA (aadi 8 Dec, C02: no hard cuts, like the beaver / prairie dog films) ----------------
# Every beat keeps its framing + eased push, but beats are joined by moves instead of cuts:
#  - same place (yard/overhead, or along the cutaway): a smooth glide with a small lift arc from the last beat's end framing
#  - surface <-> cutaway: the camera follows the animal into the hole (pushes into the dark burrow mouth / tunnel),
#    and comes out of the dark tunnel on the other side (a 'through the hole' move with a short planned dip in post)
DIVE = 0.4
def call_shot(k, t, Tg):
    SH['k'] = k
    if SHOTS[k][1] == 'loop':
        last = (NF - 1) / FPS; Tl = Tg - last + 2.5; state(0.0); SH['u'] = t / max(1e-3, last - SHOTS[k][0]); sh_open(Tl, Tl, loop=True)
    else:
        SHOTS[k][2](t, Tg)
def span(k):
    s0 = SHOTS[k][0]; s1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else END
    if SHOTS[k][1] == 'loop': s1 = (NF - 1) / FPS
    return s0, s1
_POSE = {}
def pose_of(k, u):
    """the beat's own camera (location, target, lens) at progress u, without leaving anything behind"""
    key = (k, round(u, 4))
    if key in _POSE: return _POSE[key]
    s0, s1 = span(k); keep = dict(SH); SH['u'] = u; SH['labels'] = []
    call_shot(k, u * (s1 - s0), s0 + u * (s1 - s0)); p = SH['pose']
    SH.clear(); SH.update(keep); SHOWN.clear(); DEB_ON.clear(); skin.scale = (1, 1, 1)
    _POSE[key] = p; return p
def place(k):
    l, t, _ = pose_of(k, 0.5); return 'cut' if t.x > 30 else 'top'
HOLES = [Vector((0.0, 0.0)), Vector(BX)]
def dive_pose(k, p):
    """push most of the way in on the beat's subject (never into it); the planned dip in post finishes the move to dark"""
    l, t, lens = p; return (t + (l - t) * 0.42, t.copy(), lens)
def blend(a, b, u, arc=0.0):
    u = max(0.0, min(1.0, u)); u = u * u * u * (u * (u * 6 - 15) + 10)        # smootherstep: no jolt at either end
    l = a[0].lerp(b[0], u) + Vector((0, 0, arc * math.sin(math.pi * u))); t = a[1].lerp(b[1], u)
    return (l, t, a[2] + (b[2] - a[2]) * u)
def set_cam(p):
    l, t, lens = p; cam.location = l; cam.rotation_euler = (t - l).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
# word timings: the camera only travels in the gaps between spoken words, so the animal a line names stays in frame
_WJ = os.path.join(HERE, '..', 'assets', 'vo', 'gs_vo_locked_words.json')
WORDS = json.load(open(_WJ))['words'] if os.path.exists(_WJ) else []
def boundary_window(k):
    """(g0, g1) around the start of beat k (OUT7): a 0.5-0.7 s eased glide whose fastest point (the middle of the
    smootherstep) lands on the first word of the new clause. Dives through the burrow hole stay 1.2 s round b."""
    b = SHOTS[k][0]
    p0, p1 = span(k - 1); n0, n1 = span(k)
    lo = max(p0 + 0.2, b - 0.45 * (p1 - p0)); hi = min(n1 - 0.2, b + 0.45 * (n1 - n0))
    if place(k - 1) != place(k):
        g0, g1 = (b - 0.3, b + 0.3) if b < 5.0 else (b - 0.6, b + 0.6)   # hook: quick swish through the hole
    else:
        starts = [w['start'] for w in WORDS if w['start'] >= b - 0.05]
        w0 = min(starts) if starts else b
        A = pose_of(k - 1, 1.0); B = pose_of(k, 0.0)
        fa = (A[1] - A[0]).normalized(); fb = (B[1] - B[0]).normalized()
        L = 0.5 + max(0.0, min(0.3, 0.1 * (A[0] - B[0]).length + 0.25 * fa.angle(fb, 0.0)))   # big turns get up to 0.8 s
        g0, g1 = w0 - L / 2, w0 + L / 2
    if g0 < lo: g1 += lo - g0; g0 = lo
    if g1 > hi: g0 -= g1 - hi; g1 = hi
    g0 = max(g0, p0 + 0.1)
    return g0, g1
_BW = {}
def bw(k):
    if k not in _BW: _BW[k] = boundary_window(k)
    return _BW[k]
def pose_at(k, Tg):
    s0, s1 = span(k); return pose_of(k, max(0.0, min(1.0, (Tg - s0) / max(1e-3, s1 - s0))))
def continuous_cam(k, t):
    """called after the beat posed its actors and its own camera (SH['pose']); returns the planned dip amount 0..1.
    Each beat holds its own framing (with its eased push) while its words are spoken; the move to the next framing
    happens in the gap between lines, spanning the beat boundary."""
    s0, s1 = span(k); own = SH['pose']; Tg = s0 + t; cur = own; dip = 0.0
    for kb in (k, k + 1):                      # the boundary into this beat, and the one out of it
        if kb < 1 or kb >= len(SHOTS): continue
        g0, g1 = bw(kb); b = SHOTS[kb][0]
        if kb == k and b <= Tg < g0: cur = pose_at(kb - 1, g0); continue      # glide starts after the beat change: hold the old framing
        if kb == k + 1 and g1 <= Tg < b: cur = pose_at(kb, g1); continue      # glide ended before the beat change: hold the new framing
        if not (g0 <= Tg < g1): continue
        u = (Tg - g0) / (g1 - g0); b = SHOTS[kb][0]
        if place(kb - 1) == place(kb):         # glide between framings on the same side of the ground
            A = pose_at(kb - 1, g0); B = pose_at(kb, g1)
            dist = (A[0] - B[0]).length
            cur = blend(A, B, u, arc=0.12 * dist)   # OUT7: glides arc up 12% of the travel
        elif Tg < b:                           # pushing into the hole at the end of the old beat
            pl = 0.0 if b < 5.0 else 0.15; pk = 0.8 if b < 5.0 else 1.0     # hook dives never go fully black
            A = pose_at(kb - 1, g0); v = min(1.0, (Tg - g0) / max(1e-3, b - pl - g0))   # dark plateau pl s each side of b
            cur = blend(A, dive_pose(kb - 1, A), v); dip = pk * v ** 3
        else:                                  # coming out of the dark at the start of the new beat
            pl = 0.0 if b < 5.0 else 0.15; pk = 0.8 if b < 5.0 else 1.0
            B = pose_at(kb, g1); v = max(0.0, (Tg - b - pl) / max(1e-3, g1 - b - pl))
            cur = blend(dive_pose(kb, B), B, v); dip = pk * (1 - v) ** 3
    set_cam(cur); SH['cam_t'] = cur[1]; return dip

def frame(f, write=True):
    Tg = (f - 1) / FPS; k, s0, s1 = shot_at(Tg); name = SHOTS[k][1]; t = Tg - s0
    SH.clear(); SH.update(u=t / max(1e-3, s1 - s0), labels=[], name=name, k=k); SHOWN.clear(); DEB_ON.clear()
    skin.scale = (1, 1, 1)
    sc.frame_set(f)
    # cache every framing the camera layer needs BEFORE this beat poses the cast (pose_of runs other beats' code)
    for kk in (k - 1, k, k + 1):
        if 0 <= kk < len(SHOTS): place(kk)
    for kb in (k, k + 1):
        if 1 <= kb < len(SHOTS):
            g0, g1 = bw(kb); pose_at(kb - 1, g0); pose_at(kb, g1)
    SH['u'] = t / max(1e-3, span(k)[1] - s0)
    # the loop beat replays the opening (state 0, dig cycle repeats every 0.625 s) so the last frame = frame 1
    if name != 'loop': state(Tg)
    call_shot(k, t, Tg)
    dip = continuous_cam(k, t)
    for o in ALLCAST:
        on = o.name in SHOWN or o.name in DEB_ON
        o.hide_render = not on
    # skin only when a shot asked for it
    bpy.context.view_layer.update()
    meta = dict(f=f, T=round(Tg, 3), shot=k, name=name, fx=SH.get('fx'), labels=[], dip=round(dip, 3))
    for txt, pos, t_in in SH.get('labels', []):
        if t < t_in and name != 'count': continue
        co = world_to_camera_view(sc, cam, Vector(pos))
        meta['labels'].append(dict(text=txt, x=round(co.x, 4), y=round(co.y, 4), z=round(co.z, 3), age=round(t - t_in, 3)))
    # probe: camera above ground (surface shots), hero/snake on screen
    meta['cam'] = [round(c, 3) for c in cam.location]
    meta['tgt'] = [round(c, 3) for c in SH.get('cam_t', cam.location)]; meta['lens'] = round(cd.lens, 2)
    meta['cam_ground'] = round(cam.location.z - G(cam.location.x, cam.location.y), 3) if abs(cam.location.x - CX) > 15 else None
    subj = []
    actors = [('hero', sqobjs(hero)), ('snake', snake.objects(sn))] + [('pup%d' % i, sqobjs(p)) for i, p in enumerate(pups)]
    for nm, objs in actors:
        objs = [o for o in objs if o.type == 'MESH' and not o.hide_render]
        if not objs: continue
        pts = []
        if nm == 'snake':          # sampled deformed vertices of head + body (the bound box ignores the path-following pose)
            dg = bpy.context.evaluated_depsgraph_get()
            for o in (sn['head'], sn['body']):
                oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world; vs = me.vertices
                step = max(1, len(vs) // 150)
                pts += [world_to_camera_view(sc, cam, mw @ vs[i].co) for i in range(0, len(vs), step)]
                oe.to_mesh_clear()
        else:
            dg = bpy.context.evaluated_depsgraph_get()
            for o in objs:
                oe = o.evaluated_get(dg)
                pts += [world_to_camera_view(sc, cam, oe.matrix_world @ Vector(c)) for c in oe.bound_box]
        pts = [p for p in pts if p.z > 0]
        if nm == 'snake' and pts:   # what the viewer actually sees of the snake: points inside the frame
            inn = [p for p in pts if 0 <= p.x <= 1 and 0 <= p.y <= 1]
            if inn: subj.append(dict(n='snake_vis', share=round(len(inn) / len(pts), 3), x0=round(min(p.x for p in inn), 3), x1=round(max(p.x for p in inn), 3), y0=round(min(p.y for p in inn), 3), y1=round(max(p.y for p in inn), 3)))
        if not pts: subj.append(dict(n=nm, x0=9, x1=9, y0=9, y1=9)); continue
        subj.append(dict(n=nm, x0=round(min(p.x for p in pts), 3), x1=round(max(p.x for p in pts), 3), y0=round(min(p.y for p in pts), 3), y1=round(max(p.y for p in pts), 3)))
    meta['subj'] = subj
    if write:
        sc.render.filepath = os.path.join(OUT, 'frames', 'f_%05d.png' % f)
        bpy.ops.render.render(write_still=True)
    json.dump(meta, open(os.path.join(OUT, 'meta', 'f_%05d.json' % f), 'w'))
    return meta

if __name__ == '__main__' or True:
    if 'debugcut' in OPT:
        state(200.0); SHOWN.clear()
        for o in ALLCAST: o.hide_render = True
        cd.type = 'ORTHO'; cd.ortho_scale = 10.0; cam.location = (CX + 4.0, -5, -0.4); cam.rotation_euler = (math.pi / 2, 0, 0)
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        sc.render.filepath = OUT + '/debugcut.png'; bpy.ops.render.render(write_still=True)
        for k, tun in T.items(): print('TUN', k, [(round(p.x - CX, 2), round(p.z, 2)) for p in tun['pts'][::8]], round(tun['length'], 2))
    elif 'stills' in OPT:
        # one still per shot (middle frame) for the shot sheet / quick check
        only = OPT.get('only'); only = set(only.split(',')) if only else None
        for k, (s0, name, fn) in enumerate(SHOTS):
            if only and name not in only: continue
            s1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else END
            f = int(((s0 + s1) / 2) * FPS) + 1; t0 = time.time(); frame(f); print('STILL', k, name, f, round(time.time() - t0, 1), flush=True)
    else:
        a, b = [int(x) for x in OPT.get('frames', '1-%d' % NF).split('-')]
        step = int(OPT.get('step', 1))
        flist = set(range(a, b + 1, step))
        if OPT.get('twos') == '1':   # animatic on twos: odd frames + the first frame of every shot (cuts stay exact)
            flist = set(f for f in range(a, b + 1) if f % 2 == 1)
            for s0, _, _ in SHOTS:
                f0 = int(math.ceil(s0 * FPS - 1e-6)) + 1
                if a <= f0 <= b: flist.add(f0)
            flist.add(NF) if a <= NF <= b else None
        for f in sorted(flist):
            if os.path.exists(os.path.join(OUT, 'frames', 'f_%05d.png' % f)) and OPT.get('resume') == '1': continue
            t0 = time.time(); m = frame(f, write=OPT.get('dry') != '1'); print('FRAME', f, m['name'], round(time.time() - t0, 2), flush=True)
    if OPT.get('save') == '1': bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'animatic.blend'))
