# Pistol shrimp film, gate: key frames. One still per beat, locked to the VO time it shows.
#   blender -b --factory-startup --python keyframes.py -- OUT_DIR [--res 1080] [--samples 32] [shot ...]
# Writes OUT_DIR/raw/<shot>.png and OUT_DIR/raw/<shot>.json (VO time, night flag, overlay anchors in pixels).
# post_keys.py then adds the bru3D captions (68% height, problem words red), labels and signs, and the contact sheet.
# Camera rules (lessons): subject 1/3-1/2 of the frame width, high 3/4 by default, push in only on explaining lines,
# nothing between camera and action, captions own the band around 68% (subjects kept above ~62%).
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'look'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d):
    if k in argv: i = argv.index(k); v = argv[i + 1]; del argv[i:i + 2]; return v
    return d
RES = int(opt('--res', '540')); SAMPLES = int(opt('--samples', '16'))
OUT = argv[0]; ONLY = argv[1:]
RAW = os.path.join(OUT, 'raw'); os.makedirs(RAW, exist_ok=True)
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import importlib, lib3
    lib3.MATS.clear()
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
    sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
    sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9
    import pslib; pslib.ink_mat('#121214')
    return sc

def cam(loc, target, lens=35, roll=0.0, shift=-0.05):
    sc = bpy.context.scene
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.clip_start = 0.08; c.clip_end = 8000; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.shift_y = shift
    o = bpy.data.objects.new('cam', c); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); o.rotation_euler.rotate_axis('Z', math.radians(roll))
    sc.camera = o; return o

def mw(o):
    bpy.context.view_layer.update(); return o.matrix_world

def px(p):
    bpy.context.view_layer.update(); sc = bpy.context.scene; v = world_to_camera_view(sc, sc.camera, Vector(p))
    return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)]       # anchors in 1080x1920 space

# ------------------------------------------------------------------ small props / FX
import rig, world
from pslib import tube, fan, ball, rgb
import pslib as P
from lib3 import toon, outline

def sand_spray(origin, direction, n=26, spread=1.2, dist=4.0, seed=1, size=0.16):
    rnd = random.Random(seed); m = toon('spray', '#ead09a'); D = Vector(direction).normalized()
    for i in range(n):
        t = rnd.uniform(0.15, 1.0); side = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 1))) * spread * t
        p = Vector(origin) + D * dist * t + side + Vector((0, 0, 1.6 * math.sin(math.pi * t)))
        ball('spray%d' % i, tuple(p), size * rnd.uniform(0.5, 1.3), m, ink=0.02, seg=12)
    # a soft puff cloud behind the grains
    cm = P.blended(bpy.data.materials.new('puff')); cm.use_nodes = True; nt = cm.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb('#f3dfb2'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.22; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o_.inputs[0]); cm['_fog'] = 1
    for k in range(0):
        ball('puff%d' % k, tuple(Vector(origin) + D * dist * (0.35 + 0.2 * k) + Vector((0, 0, 0.8 + 0.3 * k))), 0.9 + 0.35 * k, cm, seg=20)

def particles(center, n=40, r=2.5, col='#f6eed8', seed=3, size=0.07):
    rnd = random.Random(seed); m = toon('part' + col, col, emit=True)
    for i in range(n):
        p = Vector(center) + Vector((rnd.uniform(-r, r), rnd.uniform(-r, r), rnd.uniform(0, r * 0.8)))
        ball('pt%d' % i, tuple(p), size * rnd.uniform(0.6, 1.4), m, seg=8)

def small_fish(loc, rot=0.0, scale=1.0, belly_up=False):
    """a passing reef fish (blue-silver damsel shape), ~5 cm"""
    g = bpy.data.objects.new('fish', None); bpy.context.scene.collection.objects.link(g)
    B = toon('fishbody', '#7fb6e6'); objs = []
    objs.append(tube('fish_b', [(-2.0, 0, 0), (-1.2, 0, 0.05), (0, 0, 0.1), (1.3, 0, 0.05), (1.9, 0, -0.05)], [(0.15, 0.3), (0.35, 0.8), (0.45, 1.0), (0.38, 0.75), (0.1, 0.15)], B, ring=24, ink=0.04))
    objs.append(fan('fish_t', [(-1.9, 0, 0.25), (-2.0, 0, 0), (-1.9, 0, -0.25)], [(-2.9, 0, 0.9), (-2.6, 0, 0), (-2.9, 0, -0.9)], toon('fishfin', '#4c86c8'), thick=0.03, ink=0.02))
    objs.append(fan('fish_d', [(0.8, 0, 0.95), (-0.2, 0, 1.05), (-1.2, 0, 0.75)], [(0.6, 0, 1.4), (-0.4, 0, 1.55), (-1.6, 0, 1.0)], toon('fishfin', '#4c86c8'), thick=0.03, ink=0.02))
    for s in (1, -1):
        for o in P.eye('fish_e%d' % s, (1.15, 0.33 * s, 0.25), 0.2, look=(0.6, s, 0), iris='#f2f2f2' if not belly_up else None, ink=0.02): objs.append(o)
    for o in objs: o.parent = g
    g.location = loc; g.rotation_euler = (math.pi * 0.85 if belly_up else 0, 0, rot); g.scale = (scale,) * 3
    return g

def bubble(center, r, jet_from=None):
    """cavitation bubble: clear sphere with a bright rim + white jet streaks from the claw"""
    m = bpy.data.materials.new('bubble'); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.45
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb('#f4fdff'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    f = P._math(nt, 'ADD', P._math(nt, 'POWER', lw.outputs['Facing'], 1.2), 0.12)
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o_.inputs[0]); P.blended(m); m['_fog'] = 1
    b = ball('bubble', center, r, m, seg=40); outline(b, 0.05)
    ball('bubble_glint', tuple(Vector(center) + Vector((-0.3, -0.3, 0.45)) * r), r * 0.18, toon('glint', '#ffffff', emit=True), seg=12)
    if jet_from:
        J = toon('jet', '#e9fbff', emit=True); a = Vector(jet_from); c = Vector(center); d = (c - a)
        for k in range(5):
            off = Vector((0, (k - 2) * 0.12, ((k * 37) % 5 - 2) * 0.08))
            tube('jet%d' % k, [tuple(a + off * 0.3), tuple(a + d * 0.5 + off), tuple(c - d.normalized() * r * 0.7 + off * 1.4)], [0.05, 0.09, 0.03], J, ring=8, subsurf=0)
    return b

def flash_ring(center, r, normal=(0, -1, 0)):
    o = P.ball('flash', center, (r, r, r), toon('flash', '#ffffff', emit=True), seg=24)
    return o

# ------------------------------------------------------------------ cast placement helpers
def put_shrimp(W, x, y, yaw, scale=1.0, z=None, pitch=0.0, roll=0.0):
    zz = (W['H'](x, y) if z is None else z) + 0.62 * scale
    return rig.shrimp('shrimp', loc=(x, y, zz), rot=(math.radians(roll), math.radians(pitch), math.radians(yaw)), scale=scale)

def put_goby(W, x, y, yaw, scale=1.0, z=None, pitch=0.0, dorsal=1.0, roll=0.0):
    zz = (W['H'](x, y) if z is None else z) + 1.3 * scale
    return rig.goby('goby', loc=(x, y, zz), rot=(math.radians(roll), math.radians(pitch), math.radians(yaw)), scale=scale, dorsal_up=dorsal)

def put_eel(W, pts, head_at=None, jaw=0.0, r=1.2):
    """pts: path tail -> head in world; the snout base lands at the end of the path"""
    cv = rig.path_curve('eelpath', pts)
    bpy.context.view_layer.update()
    L = cv.data.splines[0].calc_length()
    E = rig.eel('eel', cv, length=96.0, r=r)
    rig.eel_pose(E, slide=L - 0.0, jaw=jaw)
    return E

def aim_antenna(S, target):
    """swing her right feeler (pivot at its base) so its tip lands on target"""
    from mathutils import Quaternion
    a = S['ant'][1]; a.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    base = a.matrix_world.translation.copy()
    tip_local = Vector((4.6, -2.2, -0.12))          # tip relative to the pivot (mesh coords)
    tip = a.matrix_world @ tip_local
    q = (tip - base).rotation_difference(Vector(target) - base)
    par = a.parent.matrix_world.to_quaternion()
    ql = par.inverted() @ q @ par
    a.rotation_euler = ql.to_euler()

def snout_pos(E, extra=4.4):
    """world point just behind the snout tip (eel snout extends ~4.6 cm past its path position along the end tangent)"""
    sp = E['curve'].data.splines[0]; L = sp.calc_length(); bp = sp.bezier_points[-1]
    tan = (bp.handle_right - bp.co).normalized(); mwc = E['curve'].matrix_world
    return mwc @ (bp.co + tan * (E['root'].location.x + extra - L))

SHOTS = {}
def shot(key, t, mode='day', cut=False, door='open', night_grade=False):
    def deco(fn):
        SHOTS[key] = dict(fn=fn, t=t, mode=mode, cut=cut, door=door, night=night_grade); return fn
    return deco

def rim(W, x, y): return W['H'](x, y)
XC = world.XC
def tun_at(W, i, lift=0.0):
    """point on the tunnel floor at control point i"""
    p = W['TUN'][i]; return Vector((XC, p[1], p[2] - 1.25 + lift))

# Door at (0,0); tunnel runs +y under the sand. 'z0' = sand level at the door.
# Front cameras sit at -y looking +y; side-cutaway cameras sit at -x looking +x at the cut face.
# ------------------------------------------------------------------ the beats
@shot('01_digs', 1.2)
def s01(W):           # "If a pistol shrimp digs a burrow in the sand": she climbs out of her door pushing a load of sand (also the loop frame)
    z0 = W['z0']; S = put_shrimp(W, 0.2, -1.6, -90, z=z0 - 1.1, pitch=-14)
    rig.shrimp_pose(S, claw=0, arm=(-2, 14), sarm=(-4, -14), legs=0.8, ant=(10, 10))
    sand_spray((0.2, -7.0, z0 + 0.3), (0.0, -1, 0.6), n=20, dist=3.0, seed=2)
    cam((-6.5, -19.0, z0 + 10.0), (0.0, -3.4, z0 - 0.4), lens=40)
    return dict(labels=[])

@shot('02_eyes', 8.6)
def s02(W):           # "hundreds of times blurrier than ours": push in on her eyes under the clear hood + what she sees
    z0 = W['z0']; S = put_shrimp(W, -1.0, -2.4, -95)
    rig.shrimp_pose(S, claw=0, legs=0.2, ant=(-35, 25))
    eye = mw(S['root']) @ Vector((2.0, 0, 0.15))
    cam(tuple(eye + Vector((2.0, -7.5, 3.4))), tuple(eye + Vector((-0.3, 0.8, -0.9))), lens=45)
    return dict(labels=[dict(kind='blurview', xy=px(eye), text='what she sees', src='03_lookout')])

@shot('03_lookout', 21.9)
def s03(W):           # "That's the lookout": goby on the door rim, head up, facing out; she works behind him
    z0 = W['z0']; G = put_goby(W, 0.2, -2.3, -90, pitch=-10, z=rim(W, 0.2, -2.3) - 0.2)
    S = put_shrimp(W, -4.2, 0.6, -40); rig.shrimp_pose(S, claw=0, arm=(-6, 5), legs=1.4)
    eye = mw(G['root']) @ Vector((3.45, 0, 0.76))
    cam((5.5, -21.0, z0 + 9.5), (-0.6, -1.5, z0 + 1.2), lens=40)
    return dict(labels=[dict(kind='sign', xy=px(eye + Vector((0, 0, 3.0))), text='lookout')])

@shot('04_feeler', 30.2)
def s04(W):           # "she rests one feeler on his tail"
    z0 = W['z0']; G = put_goby(W, 1.4, -2.6, -90, pitch=-8, z=rim(W, 1.4, -2.6) - 0.2)
    S = put_shrimp(W, -2.6, -4.6, -10); rig.shrimp_pose(S, claw=0, legs=0.0)
    tail = mw(G['root']) @ Vector((-4.3, 0, 0.6))
    aim_antenna(S, tail)
    cam((-8.0, -27.0, z0 + 14.0), (-0.4, -2.8, z0 + 0.2), lens=40)
    return dict(labels=[dict(kind='ring', xy=px(tail), col='green')])

@shot('05_thrash', 35.0)
def s05(W):           # "A hard thrash means get inside": goby whips into a C, she turns for the door
    z0 = W['z0']; G = put_goby(W, 1.6, -3.0, -90, pitch=-4, z=rim(W, 1.6, -3.0) - 0.2); rig.goby_bend(G, -40)
    S = put_shrimp(W, -2.6, -2.6, 40); rig.shrimp_pose(S, claw=0, legs=2.2, ant=(18, 12))
    p = mw(G['root']) @ Vector((-3.0, 0, 0.5))
    cam((-2.0, -12.0, z0 + 24.0), (0.0, -2.6, z0 + 0.2), lens=40)
    return dict(labels=[dict(kind='danger', xy=px(p))])

@shot('06_buried', 40.6, door='buried')
def s06(W):           # "by morning, the door is buried"
    z0 = W['z0']; S = put_shrimp(W, -2.8, -2.2, -40); rig.shrimp_pose(S, claw=0, legs=0.4, ant=(10, 20))
    G = put_goby(W, 3.0, -2.4, -130, pitch=-4)
    cam((-1.0, -19.0, z0 + 11.0), (0.0, -1.2, z0 + 0.3), lens=40)
    return dict(labels=[dict(kind='cross', xy=px((0.2, 0.0, rim(W, 0, 0) + 0.8)))])

@shot('07_bulldoze', 46.2)
def s07(W):           # "bulldozes it out... tunnel just 2.5 cm wide": claws as a blade, pile in front, measure across the door
    z0 = W['z0']; S = put_shrimp(W, -0.6, -4.0, -95, pitch=8); rig.shrimp_pose(S, claw=0, arm=(-10, 18), sarm=(-12, -18), legs=1.0)
    P.ball('pile', (-0.4, -9.0, rim(W, -0.4, -9.0) - 0.2), (1.6, 1.1, 0.8), toon('pile', '#e6cc95'), ink=0.02)
    sand_spray((-0.4, -8.6, z0 + 0.3), (0, -1, 0.3), n=14, dist=2.2, seed=4)
    a = (-1.25, 0.0, rim(W, -1.25, 0) + 0.15); b = (1.25, 0.0, rim(W, 1.25, 0) + 0.15)
    cam((8.0, -17.0, z0 + 12.0), (-0.4, -4.6, z0 - 0.4), lens=38)
    return dict(labels=[dict(kind='measure', xy=px(a), xy2=px(b), text='2.5 cm')])

@shot('08_eel_comes', 52.2)
def s08(W):           # "a snake eel glides toward her": S-curve over the sand toward the door; goby on watch, she digs
    z0 = W['z0']; H = W['H']
    pts = [(110, -30, 0), (96, -12, 0), (80, -26, 0), (64, -10, 0), (48, -24, 0), (34, -10, 0), (22, -18, 0), (13, -11, 0)]
    pts = [(x, y, H(x, y) + 1.1) for x, y, _ in pts]
    E = put_eel(W, pts)
    G = put_goby(W, 0.6, -2.4, -45, pitch=-8, z=rim(W, 0.6, -2.4) - 0.2)
    S = put_shrimp(W, -2.8, -1.6, -60); rig.shrimp_pose(S, claw=0, arm=(-6, 10), legs=0.9)
    cam((-10.0, 13.0, z0 + 12.0), (14.0, -14.0, z0 - 2.0), lens=30)
    return dict(labels=[])

@shot('09_empty_door', 58.6)
def s09(W):           # "the eel bites an empty door": jaws open on the hole, nobody there
    z0 = W['z0']; H = W['H']
    pts = [(48, -26, 0), (34, -18, 0), (22, -14, 0), (12, -8, 0), (6, -3.5, 0)]
    pts = [(x, y, H(x, y) + 1.2) for x, y, _ in pts] + [(2.8, -1.2, z0 + 1.2)]
    E = put_eel(W, pts, jaw=1.0)
    cam((-6.0, -20.0, z0 + 11.0), (2.4, -2.0, z0 - 0.4), lens=34)
    return dict(labels=[dict(kind='cross', xy=px((0.0, 0.0, z0 + 0.5)))])

@shot('10_crack_fish', 66.7)
def s10(W):           # "Crack! It stops swimming": she sits in the doorway, claw just snapped, the fish is stunned
    z0 = W['z0']; S = put_shrimp(W, 0.0, 0.0, -90, z=z0 - 1.6, pitch=-14); rig.shrimp_pose(S, claw=0, arm=(14, -6), legs=0.0)
    tip = mw(S['bigclaw']) @ Vector((2.4, 0, -0.1))
    small_fish((0.8, -6.5, z0 + 2.6), rot=math.radians(-10), belly_up=False)
    bpy.data.objects['fish'].rotation_euler = (math.radians(60), 0, math.radians(-10))
    bubble(tuple(tip + Vector((0, -1.0, 0.4))), 0.35)
    cam((8.0, -20.0, z0 + 9.0), (0.4, -3.4, z0 + 0.4), lens=36)
    return dict(labels=[dict(kind='stars', xy=px((0.8, -6.5, z0 + 4.4))), dict(kind='burst', xy=px(tuple(tip + Vector((0, -1.0, 1.6)))), text='crack!')])

@shot('11_trade', 74.4)
def s11(W):           # "she eats the goby's droppings, and her digging stirs up food for him"
    z0 = W['z0']; G = put_goby(W, 2.2, -3.4, -150, pitch=-10, z=rim(W, 2.2, -3.4) - 0.1)
    S = put_shrimp(W, -2.4, -2.6, -60, pitch=6); rig.shrimp_pose(S, claw=0, arm=(-8, 10), sarm=(-14, -6), legs=1.1)
    particles((0.0, -6.0, z0 + 0.8), n=45, r=2.0)
    for i in range(3): P.ball('dropping%d' % i, (-0.9 + 0.35 * i, -5.6, rim(W, -0.9, -5.6) + 0.15), (0.22, 0.16, 0.14), toon('dropping', '#7a5432'), ink=0.02)
    cam((-3.0, -21.0, z0 + 9.0), (-0.2, -3.6, z0 + 0.4), lens=40)
    return dict(labels=[dict(kind='sign', xy=px((0.0, -3.0, z0 + 5.0)), text='trade')])

@shot('12_night_door', 90.0, mode='night', cut='side', door='sealed', night_grade=True)
def s12(W):           # "seals them both inside": fresh sand plug on the door, both of them safe in the tunnel below
    z0 = W['z0']
    p = tun_at(W, 3); S = put_shrimp(W, p.x, p.y - 0.6, 115, z=p.z, scale=0.85, pitch=-38)
    rig.shrimp_pose(S, claw=0, arm=(-30, 0), sarm=(-30, 0), legs=0.0)
    q = tun_at(W, 5); G = put_goby(W, q.x, q.y + 0.4, 100, z=q.z - 0.2, scale=0.7, dorsal=0.2, pitch=-6)
    cam((-34.0, 4.0, z0 + 1.0), (0.0, 4.5, z0 - 4.5), lens=32)
    return dict(labels=[dict(kind='sign', xy=px((0, 0, z0 + 4.0)), text='night door')])

@shot('13_grab_claw', 98.9, door='half')
def s13(W):           # "It grabs her big claw": sunrise, she has dug the door half open, the eel clamps on her claw
    z0 = W['z0']; H = W['H']
    S = put_shrimp(W, 0.0, -1.4, -90, pitch=-10); rig.shrimp_pose(S, claw=0, arm=(-6, -30), legs=1.0)
    claw = mw(S['bigclaw']) @ Vector((1.5, 0, 0.1))
    pts = [(-46, -40, 0), (-32, -26, 0), (-20, -20, 0), (-11, -11, 0)]
    pts = [(x, y, H(x, y) + 1.2) for x, y, _ in pts]
    d = (claw - Vector(pts[-1])); end = claw - d.normalized() * 3.4
    pts.append(tuple(Vector(pts[-1]).lerp(end, 0.5) + Vector((0, 0, 0.3)))); pts.append(tuple(end + Vector((0, 0, 0.9))))
    E = put_eel(W, pts, jaw=0.35)
    cam((12.0, -13.0, z0 + 8.0), (-1.6, -3.6, z0 + 0.2), lens=36)
    return dict(labels=[dict(kind='danger', xy=px(claw))])

@shot('14_switch', 110.0, cut='side')
def s14(W):           # "over her next few molts, it turns into a brand-new snapping claw": in the chamber, old shell beside her
    z0 = W['z0']
    S = put_shrimp(W, XC, 15.4, 90, z=z0 - 12.1, scale=0.9)
    rig.shrimp_pose(S, claw=0, leftbig=True, bigvis=False, legs=0.0)
    p = tun_at(W, 5); M = put_shrimp(W, p.x, p.y - 1.0, 70, z=p.z, scale=0.85, pitch=-12)     # the moult: empty pale shell
    ghost = toon('moult', '#f6f1e8')
    for o in M['objs']:
        if o.type == 'MESH': o.data.materials[0] = ghost
    rig.shrimp_pose(M, bigvis=True, legs=0.6)
    cam((-30.0, 12.6, z0 - 5.0), (0.0, 12.6, z0 - 9.4), lens=36)
    return dict(labels=[dict(kind='tag', text='next few molts'), dict(kind='sign', xy=px(mw(S['bigclawL']) @ Vector((1.2, 0, 2.5))), text='new claw')])

def eel_down(W, depth_i=3, back=0.0):
    """eel path: over the sand from the left-front, down the door shaft, along the tunnel to control point depth_i"""
    H = W['H']; z0 = W['z0']; T = W['TUN']
    pts = [(XC + 0.3, -46, H(XC + 2, -46) + 1.2), (XC + 0.4, -30, H(XC + 2, -30) + 1.2), (XC + 0.4, -14, H(XC + 2, -14) + 1.4), (XC + 0.3, -4.5, z0 + 1.6), (XC + 0.3, -0.6, z0 - 0.2)]
    for i in range(1, depth_i + 1):
        pts.append((XC, T[i][1] - back, T[i][2] + 0.05))
    return pts

@shot('15_eel_in_burrow', 118.6, cut='side')
def s15(W):           # "shoves its head straight down the burrow, and the goby is the one closest to its jaws"
    z0 = W['z0']
    E = put_eel(W, eel_down(W, 3), jaw=0.7)
    p = tun_at(W, 4); G = put_goby(W, p.x, p.y + 0.4, 115, z=p.z - 0.25, scale=0.72, dorsal=0.2, pitch=-25)
    q = tun_at(W, 5); S = put_shrimp(W, q.x, q.y + 0.8, -82, z=q.z, scale=0.88, pitch=6)
    rig.shrimp_pose(S, leftbig=True, bigvis=False, clawL=0, legs=0.0)
    cam((-34.0, 3.0, z0 - 1.0), (0.0, 4.4, z0 - 5.8), lens=38)
    return dict(labels=[dict(kind='danger', xy=px(mw(G['root']).translation))])

@shot('16_cocked', 124.8, cut='side')
def s16(W):           # "pulls her new claw wide open, like the hammer of a gun"
    z0 = W['z0']
    E = put_eel(W, eel_down(W, 2), jaw=0.6)
    p = tun_at(W, 4).lerp(tun_at(W, 5), 0.4); S = put_shrimp(W, p.x, p.y, -90, z=p.z, scale=0.9, pitch=-22)
    rig.shrimp_pose(S, leftbig=True, bigvis=False, clawL=95, armL=(-8, 0), legs=0.0)
    q = tun_at(W, 5); G = put_goby(W, q.x, q.y + 1.0, 80, z=q.z - 0.2, scale=0.7, dorsal=0.2)
    hinge = mw(S['dactylL']).translation.copy()
    mid = hinge * 0.7 + mw(S['root']).translation * 0.3
    cam(tuple(mid + Vector((-17.0, 0.0, 2.0))), tuple(mid + Vector((0.0, 0.0, 0.3))), lens=32)
    return dict(labels=[dict(kind='sign', xy=px(hinge + Vector((0, 0, 2.2))), text='cocked')])

@shot('17_bubble', 135.2, cut='side')
def s17(W):           # "so fast it tears open a bubble": the jet leaves the claw and the bubble opens at the eel's face
    z0 = W['z0']; T = W['TUN']
    E = put_eel(W, eel_down(W, 2), jaw=0.6)
    p = tun_at(W, 4).lerp(tun_at(W, 5), 0.4); S = put_shrimp(W, p.x, p.y, -90, z=p.z, scale=0.9, pitch=-22)
    rig.shrimp_pose(S, leftbig=True, bigvis=False, clawL=0, armL=(-8, 0), legs=0.0)
    tip = mw(S['bigclawL']) @ Vector((2.5, 0, -0.1))
    face = snout_pos(E)
    bubble(tuple(tip.lerp(face, 0.55)), 0.7, jet_from=tuple(tip))
    hinge = mw(S['dactylL']).translation.copy()
    mid = (hinge + face) / 2
    cam(tuple(mid + Vector((-24.0, 0.0, 2.5))), tuple(mid + Vector((0.0, 0.0, 0.2))), lens=32)
    return dict(labels=[dict(kind='sign', xy=px(face + Vector((0, 0, 2.6))), text='90 km/h')])

@shot('18_eel_leaves', 145.4)
def s18(W):           # "slides away across the sand", goby back on the door (the end loops into 01)
    z0 = W['z0']; H = W['H']
    pts = [(-8, -4, 0), (-20, -14, 0), (-32, -8, 0), (-44, -18, 0), (-56, -12, 0)]
    pts = [(x, y, H(x, y) + 1.1) for x, y, _ in pts]
    E = put_eel(W, pts)
    G = put_goby(W, 0.4, -2.3, -70, pitch=-8, z=rim(W, 0.4, -2.3) - 0.2)
    cam((14.0, -40.0, z0 + 24.0), (-6.0, -5.0, z0 - 1.0), lens=28)
    return dict(labels=[])

# ------------------------------------------------------------------ run
for key in sorted(SHOTS):
    if ONLY and key not in ONLY: continue
    S = SHOTS[key]; fresh()
    W = world.build(S['mode'], cut=S['cut'], door=S['door'])
    meta = S['fn'](W) or {}
    P.apply_fog(skip=('surface', 'hood', 'bubble'))
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(RAW, key + '.png'); bpy.ops.render.render(write_still=True)
    meta.update(t=S['t'], night=S['night'], key=key)
    json.dump(meta, open(os.path.join(RAW, key + '.json'), 'w'))
    print('SHOT', key, flush=True)
