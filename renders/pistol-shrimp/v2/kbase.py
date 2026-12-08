"""Shared scene + cast + FX helpers for the KEY gate stills (kshots.py) and the motion test (kmotion.py).
Metres. The burrow door is at the origin, the cutaway is the plane y=0 (camera on -y), the tunnel runs at y=TY."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import toon2, reef, cast
import oldcast as OC
import rig
from lib3 import toon
import pslib as P

EEL_R = 1.2                     # eel body radius (cm): 1.55 on the board read too fat for the 2.5 cm door
TY = 0.013                       # tunnel centre plane (cut face at y=0, back wall at 0.026)
EEL_DAY = [(0.75, 1.0), (0.55, 0.75), (0.35, 0.72), (0.25, 0.5), (0.1, 0.38)]
FAR = Vector((6, 6, -6))
S = {}                           # scene state

def setup(scene, res, samples):
    S['scene'] = scene; S['res'] = res
    toon2.render_setup(res=(res, res * 16 // 9), samples=samples); sc = bpy.context.scene
    reef.water_world(); reef.sun()
    cut = scene.startswith('cut')
    S['setc'] = setc = reef.build(cut=cut)
    castc = bpy.data.collections.new('cast'); sc.collection.children.link(castc); S['castc'] = castc
    fxc = bpy.data.collections.new('fx'); sc.collection.children.link(fxc); S['fxc'] = fxc
    sc.frame_set(1)
    g = globals()
    g['sr'], g['sa'], g['sm'] = OC.load_shrimp('shrimp', castc)
    g['gr'], g['ga'], g['gm'] = OC.load_goby('goby', castc)
    new_eel(EEL_DAY if not cut else [(0.9, 0.3), (0.7, 0.32)])
    S['eel_default'] = True
    if scene == 'day': clear_path(EEL_DAY)
    S['rocks'] = [o for o in setc.objects if o.name.startswith(('rubble', 'shell'))]
    if scene == 'cutnight': reef.night()
    cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.002; cd.clip_end = 60
    g['cam'] = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    S['fx'] = []; S['hidden'] = []
    if cut:
        dr = bpy.data.objects.get('door')
        if dr: dr.hide_render = True
    S['m0'] = {o.name: o.matrix_world.copy() for o in (sr, gr)}

def finish_scene():
    toon2.ink(S['setc'], thickness=max(1, round(2 * S['res'] / 1080)), crease_deg=120, name='ink_set')
    toon2.ink(S['castc'], thickness=max(2, round(3 * S['res'] / 1080)), crease_deg=None, name='ink_cast')
    reef.water_fade(start=1.2, depth=12.0, amount=1.0)
    if S['scene'] == 'cutnight': reef.night_grade()

# ------------------------------------------------------------------ bookkeeping
def _track(o, ink=False):
    for c in list(o.users_collection): c.objects.unlink(o)
    (S['castc'] if ink else S['fxc']).objects.link(o); S['fx'].append(o); return o

def reset():
    for o in S['fx']:
        if o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
    S['fx'] = []
    for o in S['hidden']: o.hide_render = False
    S['hidden'] = []
    for o in (sr, gr): o.matrix_world = S['m0'][o.name]; o.scale = (0.01,) * 3
    rig.shrimp_pose(sa, claw=0, legs=0, ant=(0, 0), arm=(0, 0), sarm=(0, 0), tail=0, bigvis=True, leftbig=False, smallscale=1.0, clawL=0, armL=(0, 0))
    sa['bigarmL'].scale = (1, 1, 1)
    rig.goby_bend(ga, 0)
    if not S.get('eel_default'): new_eel(EEL_DAY if S['scene'] == 'day' else [(0.9, 0.3), (0.7, 0.32)]); S['eel_default'] = True
    er.location = Vector((0, 0, 0))
    bpy.context.view_layer.update()

def hide(*groups):
    for g in groups:
        for o in g:
            if o.name in bpy.data.objects and not o.hide_render: o.hide_render = True; S['hidden'].append(o)
    for root, g in ((sr, sm), (gr, gm), (er, em)):
        if any(g is x for x in groups): root.location = FAR
    bpy.context.view_layer.update()

def clear_path(pts, r=0.05):
    seg = [Vector(pts[i]).lerp(Vector(pts[i + 1]), t / 10) for i in range(len(pts) - 1) for t in range(11)]
    for o in list(S['setc'].objects):
        if o.name.startswith(('rubble', 'shell')) and min((Vector(o.location[:2]) - q).length for q in seg) < r:
            bpy.data.objects.remove(o, do_unlink=True)

def clear_around(meshes, r):
    """hide every pebble/shell within r of the cast's footprint (look-board minor: tail fan resting on a pebble)"""
    lo, hi = cast.bbox(meshes)
    for o in S['rocks']:
        if o.name not in bpy.data.objects: continue
        p = o.location; dx = max(lo.x - p.x, 0, p.x - hi.x); dy = max(lo.y - p.y, 0, p.y - hi.y)
        if math.hypot(dx, dy) < r + max(o.dimensions[:2]) / 2 and not o.hide_render: o.hide_render = True; S['hidden'].append(o)

def center(meshes):
    lo, hi = cast.bbox(meshes); return (lo + hi) / 2

def to2d(p):
    sc = bpy.context.scene; v = world_to_camera_view(sc, cam, Vector(p)); return (round(v.x, 4), round(1 - v.y, 4))

# ------------------------------------------------------------------ camera
def aim(target, az, el, dist, lens=40):
    a, e = math.radians(az), math.radians(el); t = Vector(target)
    cam.location = t + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * dist
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.data.sensor_fit = 'AUTO'; cam.data.sensor_width = 36

def side(target, dist, lens=40, el=3):
    aim(target, -90, el, dist, lens)

def body(meshes):
    return [o for o in meshes if 'ant' not in o.name]

def corners(meshes):
    lo, hi = cast.bbox(meshes); return [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]

def fit(points, az, el, lens=40, mx=0.92, my=0.66, cy=0.42, shift=(0.0, 0.0)):
    """camera from az/el; distance + aim chosen so every point sits inside mx of the width and my of the height,
    the group centred at screen height cy (0 = top) so subjects stay above the 0.72 caption band"""
    pts = [Vector(p) for p in points]; c = sum(pts, Vector()) / len(pts)
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)]); c = (lo + hi) / 2
    d = max((hi - lo).length, 0.02) * 2.0
    for it in range(12):
        aim(c, az, el, d, lens); bpy.context.view_layer.update()
        uv = [to2d(p) for p in pts]
        xs = [u[0] for u in uv]; ys = [u[1] for u in uv]
        w = max(xs) - min(xs); h = max(ys) - min(ys)
        k = max(w / mx, h / my)
        d *= 0.35 + 0.65 * k
        # shift the aim point so the group centre lands at (0.5 + shift x, cy)
        mxc = (max(xs) + min(xs)) / 2 - 0.5 - shift[0]; myc = (max(ys) + min(ys)) / 2 - cy
        R = cam.matrix_world.to_3x3(); fov_h = 2 * (18 * 9 / 16 / lens) * d; fov_v = 2 * (18 / lens) * d
        c = c + R @ Vector((mxc * fov_h * 0.8, -myc * fov_v * 0.8, 0))
    aim(c, az, el, d, lens)
    return c, d

def blocked(points):
    """True if a set object (coral, rock, grass...) sits between the camera and any point (C05)"""
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; cl = cam.location
    setnames = set(o.name for o in S['setc'].objects)
    for p in points:
        d = Vector(p) - cl; L = d.length
        hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, cl, d.normalized(), distance=L * 0.97)
        if hit and ob and ob.name in setnames and not ob.name.startswith(('sand', 'section', 'tunnel')) and not ob.hide_render: return ob.name
    return None

def fit_clear(points, az, el, lens=40, **kw):
    """fit(), turning the camera round in 12 deg steps until nothing in the set blocks the subjects"""
    for daz in (0, 12, -12, 24, -24, 36, -36, 50, -50, 70, -70):
        c, d = fit(points, az + daz, el, lens, **kw)
        if not blocked(points): return c, d, az + daz
    return c, d, az

def heading(root, local=(1, 0, 0)):
    bpy.context.view_layer.update(); v = root.matrix_world.to_3x3() @ Vector(local); return math.degrees(math.atan2(v.y, v.x))

# ------------------------------------------------------------------ shrimp
def place_shrimp(xy, yaw, step=0.0, feel=0.0, cock=0.0, clear=0.0, z=None):
    sr.rotation_euler = (0, 0, math.radians(yaw))
    OC.shrimp_pose(sa, cock=cock, step=step, feel=feel)
    bpy.context.view_layer.update()
    cast.settle(sr, sm, xy, reef.G(*xy) if z is None else z)
    if clear: clear_around(sm, clear)

def shrimp_head():
    bpy.context.view_layer.update(); return sr.matrix_world @ (sa['root'].matrix_local @ Vector((2.0, 0, 0.12)))

def _claw_meshes(left=False):
    arm = sa['bigarmL' if left else 'bigarm']
    return [o for o in arm.children_recursive if o.type == 'MESH' and not o.hide_render]

def claw_pos(left=False):
    return center(_claw_meshes(left))

def claw_tip(left=False):
    """front end of the claw (along the shrimp's heading)"""
    bpy.context.view_layer.update(); fwd = (sr.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    lo, hi = cast.bbox(_claw_meshes(left)); c = (lo + hi) / 2
    return c + fwd * (max((hi - lo).x, (hi - lo).y, (hi - lo).z) * 0.45)

def antenna_to(target):
    a = sa['ant'][1]; a.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    base = a.matrix_world.translation.copy(); tip = a.matrix_world @ Vector((4.6, -2.2, -0.12))
    q = (tip - base).rotation_difference(Vector(target) - base)
    par = a.parent.matrix_world.to_quaternion(); a.rotation_euler = (par.inverted() @ q @ par).to_euler()
    bpy.context.view_layer.update()

# tunnel path in (x, z), door -> chamber, resampled by arc length
def _path():
    pts = [Vector((x, TY, z)) for x, z in reef.TUNNEL_PATH]
    L = [0.0]
    for i in range(1, len(pts)): L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    return pts, L
def path_pt(s):
    pts, L = _path(); d = s * L[-1]
    for i in range(1, len(pts)):
        if d <= L[i] or i == len(pts) - 1:
            u = (d - L[i - 1]) / max(L[i] - L[i - 1], 1e-9); return pts[i - 1].lerp(pts[i], min(max(u, 0), 1))
def path_up(s):
    """unit direction toward the door at s"""
    a = path_pt(max(0, s - 0.03)); b = path_pt(min(1, s + 0.03)); return (a - b).normalized()

def _orient(root, fwd_local, d, flip_y=False):
    """rotate root so local fwd axis points along world d (d in the x-z plane), local z stays toward -y-ish up side"""
    ang = math.atan2(d.z, d.x)
    R = Matrix.Rotation(-ang, 4, 'Y')
    if fwd_local == '-x': R = R @ Matrix.Rotation(math.pi, 4, 'Z')
    loc = root.matrix_world.translation.copy()
    root.matrix_world = Matrix.Translation(loc) @ R @ Matrix.Diagonal((0.01, 0.01, 0.01, 1))
    bpy.context.view_layer.update()

def _centre_on(root, meshes, p, body_only=None):
    bpy.context.view_layer.update(); c = center(body_only or meshes)
    root.location += Vector(p) - c; bpy.context.view_layer.update()

def tunnel_shrimp(s, step=0.0, dig=False, big=True, newclaw=0.0, cockL=0.0, scale=0.8, down=False):
    """shrimp inside the cutaway tunnel at path param s, head toward the door (or the chamber if down)"""
    d = path_up(s) if not down else -path_up(s)
    OC.shrimp_pose(sa, cock=0.0, step=step, feel=0.3)
    rig.shrimp_pose(sa, bigvis=big)
    if newclaw > 0:
        rig.shrimp_pose(sa, leftbig=True, clawL=95 * cockL)
        sa['bigarmL'].scale = (newclaw,) * 3
    if dig: rig.shrimp_pose(sa, arm=(-25, 0), sarm=(-25, 0))
    _orient(sr, '+x', d)
    sr.scale = (0.01 * scale,) * 3; bpy.context.view_layer.update()
    body = [o for o in sm if 'body' in o.name or 'tail' in o.name or 'hood' in o.name] or sm
    _centre_on(sr, sm, path_pt(s), body)

def goby_in_tunnel(s, facing_up=True, scale=0.62, bend=0.0):
    d = path_up(s) if facing_up else -path_up(s)
    _orient(gr, '+x', d); gr.scale = (0.01 * scale,) * 3
    rig.goby_bend(ga, bend); bpy.context.view_layer.update()
    _centre_on(gr, gm, path_pt(s))

# ------------------------------------------------------------------ goby (surface)
def place_goby(xy, yaw, z=None, bend=0.0):
    gr.rotation_euler = (0, 0, math.radians(yaw)); rig.goby_bend(ga, bend); bpy.context.view_layer.update()
    cast.settle(gr, gm, xy, reef.G(*xy) if z is None else z)

def goby_tail():
    bpy.context.view_layer.update(); return gr.matrix_world @ Vector((-4.4, 0, 0.0))

# ------------------------------------------------------------------ eel
def new_eel(pts, lift=0.012, z=None, extra=0.0):
    """pts: [(x, y)] or [(x, y, z)] tail -> head (metres). Rebuilds the eel on that path."""
    g = globals()
    if 'er' in g and g['er'] is not None:
        for o in [er] + list(er.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
    P3 = [(p[0] * 100, p[1] * 100, (p[2] if len(p) == 3 else reef.G(p[0], p[1]) + lift) * 100) for p in pts]
    castc = S['castc']; before = set(bpy.data.objects)
    cu = rig.path_curve('eel_path', P3); E = rig.eel('eel', cu, length=80.0, r=EEL_R)
    w = OC._world('eel', castc); E['root'].parent = w; cu.parent = w
    OC._adopt(before, castc)
    bpy.context.view_layer.update(); L = cu.data.splines[0].calc_length()
    rig.eel_pose(E, slide=L - 4.6 - extra)
    g['er'], g['ea'], g['em'] = w, E, OC._meshes(E['objs']); S['eel_default'] = False
    bpy.context.view_layer.update()

def eel_head():
    return OC.eel_head(ea)

def snout(ahead=0.022):
    h, hd = OC.eel_head(ea); return h + hd * ahead, hd

def eel_jaw(v):
    rig.eel_pose(ea, jaw=v)

def eel_to_door(jaw=1.0):
    m = reef.mound(0, 0)
    new_eel([(0.62, 0.55), (0.42, 0.36), (0.25, 0.22), (0.12, 0.1), (0.05, 0.035, reef.G(0.05, 0.035) + 0.012), (0.012, 0.008, m + 0.006)])
    eel_jaw(jaw)

def eel_bite(target, jaw=0.15):
    t = Vector(target)
    new_eel([(-0.5, -0.55), (-0.32, -0.36), (-0.18, -0.2), (-0.07, -0.08), (t.x - 0.028, t.y - 0.022, t.z + 0.004), (t.x + 0.006, t.y + 0.004, t.z + 0.002)])
    eel_jaw(jaw)

def eel_in_shaft(depth=0.03, jaw=0.5):
    """cutaway: body on the sand to the right of the door, head straight down the door shaft"""
    m = reef.mound(0, 0)
    new_eel([(0.75, TY, reef.G(0.75, TY) + 0.014), (0.45, TY, reef.G(0.45, TY) + 0.014), (0.2, TY, reef.G(0.2, TY) + 0.016), (0.07, TY, reef.G(0.07, TY) + 0.02),
             (0.02, TY, m + 0.02), (0.0, TY, m - 0.004), (0.0, TY, -depth)])
    eel_jaw(jaw)

# ------------------------------------------------------------------ FX
def _mat_sand():
    return reef._flat_mat('grain', (0.93, 0.83, 0.62), shadow_tint=(0.72, 0.6, 0.5), cuts=(0.25, 0.55), sat=1.0, hue=0.5)

def _grain(p, r, mat, ink=False):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=p); o = bpy.context.object; o.name = 'grain'
    o.data.materials.append(mat); o.rotation_euler = (random.random() * 6, random.random() * 6, 0); return _track(o, ink)

def puffs(c, n=14, r=0.03, seed=3):
    rnd = random.Random(seed); m = _mat_sand()
    for i in range(n):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0.3, 1.0) * r
        _grain(Vector(c) + Vector((math.cos(a) * d, math.sin(a) * d, rnd.uniform(0.0, 0.8) * r)), rnd.uniform(0.0015, 0.003), m)

def sand_spray(at_door=True, n=60, seed=5):
    """dug sand flies OUT of the door, up and to the sides (rulebook: never piles on her body)"""
    rnd = random.Random(seed); m = _mat_sand(); top = reef.mound(0, 0) + 0.004
    for i in range(n):
        side = rnd.choice((-1, 1)) * (1 if rnd.random() < 0.8 else -1); u = rnd.random()
        x = side * (0.006 + 0.05 * u); z = top + 0.05 * math.sin(math.pi * min(1, 0.25 + u)) * rnd.uniform(0.5, 1.0)
        _grain((x, rnd.uniform(0.004, 0.024), z), rnd.uniform(0.0012, 0.0026), m)

def width_marker(s):
    p = path_pt(s); d = path_up(s); n = Vector((-d.z, 0, d.x)) * 0.0125
    m = toon('marker', '#ffffff', emit=True)
    a = p - n + Vector((0, -0.012, 0)); b = p + n + Vector((0, -0.012, 0))
    _track(P.tube('marker', [tuple(a), tuple(b)], [0.0007, 0.0007], m, ring=8, subsurf=0))
    for q in (a, b): _track(P.ball('marker_end', tuple(q), 0.0016, m, seg=12))

def fish(p, yaw=0.0, stunned=False):
    g = bpy.data.objects.new('fish', None); bpy.context.scene.collection.objects.link(g); _track(g)
    B = toon('fishbody', '#7fb6e6'); FN = toon('fishfin', '#4c86c8'); objs = []
    objs.append(P.tube('fish_b', [(-2.0, 0, 0), (-1.2, 0, 0.05), (0, 0, 0.1), (1.3, 0, 0.05), (1.9, 0, -0.05)], [(0.15, 0.3), (0.35, 0.8), (0.45, 1.0), (0.38, 0.75), (0.1, 0.15)], B, ring=24))
    objs.append(P.fan('fish_t', [(-1.9, 0, 0.25), (-2.0, 0, 0), (-1.9, 0, -0.25)], [(-2.9, 0, 0.9), (-2.6, 0, 0), (-2.9, 0, -0.9)], FN, thick=0.03))
    objs.append(P.fan('fish_d', [(0.8, 0, 0.95), (-0.2, 0, 1.05), (-1.2, 0, 0.75)], [(0.6, 0, 1.4), (-0.4, 0, 1.55), (-1.6, 0, 1.0)], FN, thick=0.03))
    for s in (1, -1):
        objs += P.eye('fish_e%d' % s, (1.15, 0.33 * s, 0.25), 0.2, look=(0.6, s, 0), iris=None if stunned else '#f2f2f2')
    for o in objs: o.parent = g; _track(o, ink=True)
    g.location = p; g.rotation_euler = (math.radians(150) if stunned else 0, 0, math.radians(yaw)); g.scale = (0.0055,) * 3   # ~2.7 cm prey fish (pistol shrimp stun small fish)
    bpy.context.view_layer.update(); return g

def bubble_mat():
    m = bpy.data.materials.new('bubble'); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.45
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = P.rgb('#f4fdff'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    f = P._math(nt, 'ADD', P._math(nt, 'POWER', lw.outputs['Facing'], 1.2), 0.12)
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o_.inputs[0]); P.blended(m); return m

def jet(a, b, r_bub=0.008, streaks=5):
    """water jet from the claw (tapering white streaks) + the cavitation bubble at its end"""
    a, b = Vector(a), Vector(b); d = b - a; J = toon('jet', '#e9fbff', emit=True)
    nrm = d.cross(Vector((0, 0, 1))).normalized() if abs(d.normalized().z) < 0.9 else Vector((1, 0, 0))
    up = nrm.cross(d).normalized()
    out = []
    for k in range(streaks):
        off = nrm * (k - streaks // 2) * 0.0012 + up * (((k * 37) % 5) - 2) * 0.0008
        out.append(_track(P.tube('jet%d' % k, [tuple(a + off * 0.3), tuple(a + d * 0.5 + off), tuple(b - d.normalized() * r_bub * 0.7 + off * 1.4)], [0.0005, 0.0009, 0.0003], J, ring=8, subsurf=0)))
    bb = _track(P.ball('bubble', tuple(b), r_bub, bubble_mat(), seg=40)); bb.lineart.usage = 'EXCLUDE'
    out.append(bb)
    out.append(_track(P.ball('bubble_glint', tuple(b + Vector((-0.3, -0.3, 0.45)) * r_bub), r_bub * 0.18, toon('glint', '#ffffff', emit=True), seg=12)))
    return out

def pellets(p, n=3, seed=2):
    m = toon('dropping', '#4a2e1a'); rnd = random.Random(seed); out = []
    for i in range(n):
        q = Vector(p) + Vector((rnd.uniform(-0.008, 0.008), rnd.uniform(-0.008, 0.008), 0)); q.z = reef.G(q.x, q.y) + 0.0015
        o = P.ball('dropping%d' % i, tuple(q), (0.0035, 0.002, 0.0018), m, seg=16); o.rotation_euler = (0, 0, math.radians(40 * i))
        out.append(_track(o, ink=True))
    return out

def night_plug(fill=1.0):
    """packed-sand plug in the door shaft + a grit dome over the doorway"""
    m = reef.mound(0, 0); mat = cast._toon_mat('sealplug', (0.70, 0.55, 0.38), shadow=(0.55, 0.52, 0.72), spots=(60, 0.22, (0.90, 0.82, 0.70)))
    h = 0.03 * fill; z0 = m + 0.004 - h
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0124, depth=h, location=(0, TY, z0 + h / 2)); c = bpy.context.object; c.name = 'plug'
    c.data.materials.append(mat); _track(c, ink=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.02, location=(0, TY, m - 0.006)); d = bpy.context.object; d.name = 'plugdome'
    d.scale = (1.1, 0.7, 0.45); d.location.z = m - 0.004; bpy.ops.object.shade_smooth(); d.data.materials.append(mat); _track(d, ink=True)
    rnd = random.Random(5)
    for i in range(18):
        a = i * 2.39996; r = 0.017 * math.sqrt((i + 0.5) / 18); x, y = math.cos(a) * r, TY + math.sin(a) * r
        zz = m - 0.004 + 0.009 * math.sqrt(max(0, 1 - (r / 0.02) ** 2))
        pb = reef.rock((x, y, zz), rnd.uniform(0.0022, 0.004), 300 + i, [(0.86, 0.78, 0.66), (0.95, 0.90, 0.84), (0.74, 0.62, 0.50)][i % 3]); _track(pb, ink=True)
    door = bpy.data.objects.get('door')
    if door and not door.hide_render: door.hide_render = True; S['hidden'].append(door)
