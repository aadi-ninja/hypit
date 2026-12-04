# Wombat vs dingo v2: the whole film (script v4 locked, VO take 2, 152 s) on the locked look (bru3D style, aadi's refs).
# aadi 2026-12-04 5:16 PM notes on the motion test, built in here:
#   - the escape door is the mossy burrow mound (his ref 14), not the cutaway ramp;
#   - she blocks the entrance itself: head-first in, she stops with her rump filling the mouth (not deep in the tunnel);
#   - no merging: dingo distances come from a probe (bite from 1.2 m, head-over-back from 1.0 m) and a per-frame
#     body-overlap check (BVH) runs over the siege and prints every frame where the bodies intersect.
# One continuous camera (beaver-style glides, push-ins only on explaining lines, sky tilt at the time jump).
#   blender -b --factory-startup --python build.py -- OUT_DIR
# Writes OUT_DIR/film.blend (30 fps, 1080x1920) and OUT_DIR/shots.json (labels/signs for post_film.py).
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); LOOK = os.path.normpath(os.path.join(HERE, '..', 'look_v2')); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (LOOK, SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))): sys.path.insert(0, p)
import chars
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase, motion
import set as S, world
from lib3 import key_outlines
from motion import apply
from rigbase import set_expression
FPS = 30; DUR = 152.4
def F(t): return int(round(t * FPS)) + 1
NF = F(DUR)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 12; sc.frame_start, sc.frame_end = 1, NF
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)

IN0, IN1 = 15.4, 43.3                                            # cutaway window (digging): the front ground sinks at IN0, is back at IN1
Wd = world.build(F=F, outside=[(0.0, IN0), (IN1, DUR + 1)], sink_at=IN0); W = Wd['W']; G = W['ground']; YC, FY = Wd['YC'], Wd['FY']
BX, BY, HZ, MOUTH = Wd['BX'], Wd['BY'], Wd['HZ'], Wd['MOUTH']
ROOMX = 3.2
for o in bpy.data.objects:
    if o.name.startswith('turf_lid'): common.vis(o, 1, False); common.vis(o, F(IN0), True); common.vis(o, F(IN1), False)

# time of day: midday -> (sky tilt at 43.0-43.9) night -> waiting days time-lapse -> day for the ending
TODK = [('day', 0.0), ('day', 43.3), ('night', 43.35), ('night', 125.3), ('dawn', 126.2), ('day', 127.4), ('dusk', 128.6), ('night', 129.8),
        ('dawn', 131.0), ('day', 132.4)]
for st, t in TODK:
    S.set_time(st, frame=F(t), W=W)
    if st == 'day': sky.set_state('outback', frame=F(t))

# ---- cast
wom = chars.wombat('wombat', palette=world.WP); din = chars.dingo('dingo')
pj = chars.joey('pouchjoey', palette=['#8f8274', '#b0a392', '#4b4038', '#26211f', '#80725f'])
look.pass2(bodies=('wombat_body', 'dingo_body', 'pouchjoey_body'))
WS = wom.scale[0]
pj.parent = wom; pj.location = (-0.26 / WS, 0, 0.035 / WS); pj.rotation_euler = (0, 0, math.pi); pj.scale = (0.24 / WS,) * 3
set_expression(pj, 'happy', frame=1)
lip = common.prim('uv_sphere', 'pouch_lip', (0, 0, 0), (1, 1, 1), common.toon('pouchlip', '#4b4038'), segments=24, ring_count=12)
lip.parent = wom; lip.location = (-0.29 / WS, 0, 0.095 / WS); lip.scale = (0.02 / WS, 0.085 / WS, 0.06 / WS); common.outline(lip, 0.002)
for o in [pj] + list(pj.children_recursive) + [lip]: common.vis(o, 1, False); common.vis(o, F(6.9), True); common.vis(o, F(IN1), False)
plate = common.prim('uv_sphere', 'cartilage_plate', (0, 0, 0), (1, 1, 1), common.toon('plate', '#ff9a3c', emit=True), segments=32, ring_count=16)
plate.parent = wom; plate.location = (-0.27, 0, 0.19); plate.scale = (0.035, 0.135, 0.115)
XR0, XR1 = 96.0, 103.2
common.vis(plate, 1, False); common.vis(plate, F(XR0), True); common.vis(plate, F(XR1), False)
for o in [din] + list(din.children_recursive): common.vis(o, 1, False); common.vis(o, F(55.4), True); common.vis(o, F(146.6), False)
clods = []
for i in range(14):
    c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.026 + 0.008 * (i % 3),) * 3, common.toon('clod', '#b8673f'), subdivisions=1)
    common.outline(c_, 0.003); c_['kind'] = 'fx'; clods.append(c_)
for c_ in clods: common.vis(c_, 1, False); common.vis(c_, F(17.2), True); common.vis(c_, F(38.9), False)

def jump(rig, pos, head, t):
    f = F(t); M = motion.info(rig)
    for k in [k for k in motion._IKPREV if k[0] == rig.name]: motion._IKPREV.pop(k)
    rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
    R = Euler((0, 0, head)).to_matrix()
    for ln, rest in M['legs'].items():
        w = Vector(pos) + R @ (Vector(rest) * M['s']); w.z = G(w.x, w.y) + rest[2] * M['s'] + 0.004 + M.get('clear', 0.0)
        M['ikobj'][ln].location = w; M['ikobj'][ln].keyframe_insert('location', frame=f)
    rig.location = pos; rig.rotation_euler = (0, 0, head); rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
def run(rig, seq):
    for a, t0, t1, kw in seq:
        if a == 'JUMP': jump(rig, kw['pos'], kw['head'], t0); continue
        apply(rig, a, (F(t0), F(t1) - 1), ground=G, **kw)

H = math.pi / 2
PLUG = (BX, BY, 0.0)                                             # her origin when plugged: rump flush with the mouth (y = BY - MOUTH)
RUMP = (BX, BY - MOUTH + 0.02, 0.22)                             # the bite target: the rump plate surface
BITE = (BX, BY - 1.28, 0.0)
SNIFF = (BX, BY - 1.42, 0.0)                                      # poke_head reaches farther than a bite                                       # probe: bites from here never intersect her
OVER = (BX, BY - 1.15, 0.0)                                       # probe: head-over-back from here never intersects her
WAIT = (BX + 0.15, BY - 1.85, 0.0)
CH = [(-9.5, YC + 0.6, 0.0), (-12.5, YC + 0.3, 0.0), (-15.6, YC + 0.5, 0.0), (-15.6, BY - 1.3, 0.0), (BX, BY - 1.6, 0.0)]   # the chase line to the mossy door
WOM = [('JUMP', 0.0, 0, dict(pos=PLUG, head=H)),                                                     # hook = the last frame (seamless loop): her butt in the mossy door
       ('brace', 0.0, 6.9, {}),
       ('JUMP', 6.9, 0, dict(pos=(-2.6, YC - 0.1, 0.0), head=0.0)),                                  # (sky tilt) midday, out in the open
       ('idle_breathe', 6.9, 14.6, {}),                                                               # midday heat
       ('walk', 14.6, 16.9, dict(path=[(-1.0, YC, 0.0), (0.25, YC, 0.0)], follow_slope=True)),        # to her digging spot, down the ramp
       ('dig_forward', 16.9, 38.9, dict(path=[(ROOMX + 0.05, YC, 0.0)], particles=clods, stroke=1.9)),   # digs the burrow to the chamber
       ('idle_breathe', 38.9, 43.3, {}),
       ('JUMP', 43.3, 0, dict(pos=(-5.0, YC + 0.8, 0.0), head=0.4)),                                  # (sky tilt) night: out grazing
       ('bite_grass', 43.3, 52.7, {}),
       ('walk', 52.7, 55.0, dict(path=[(-7.2, YC + 0.9, 0.0)])),                                      # wanders farther from home
       ('bite_grass', 55.0, 60.1, {}),
       ('gallop', 60.1, 70.0, dict(path=CH, flow=True)),                                              # 40 km/h, runs for the nearest door
       ('trot', 70.0, 72.0, dict(path=[(BX, BY - 1.0, 0.0), PLUG])),                                  # head-first into the mossy hole, stops at the mouth
       ('brace', 72.0, 112.4, {}),                                                                    # the butt gate: rump fills the entrance
       ('twerk', 112.4, 114.6, dict(hz=2.6)),
       ('shove_up', 114.6, 116.0, dict(rise=0.08, snap=0.05)),
       ('brace', 116.0, DUR + 0.1, {})]
run(wom, WOM)
DIN = [('JUMP', 55.4, 0, dict(pos=(-1.5, YC + 0.5, 0.0), head=math.pi)),
       ('stalk', 55.4, 59.8, dict(path=[(-4.6, YC + 0.6, 0.0)])),
       ('gallop', 59.8, 71.0, dict(path=[(-7.2, YC + 0.5, 0.0), (-9.5, YC + 0.1, 0.0), (-12.5, YC - 0.2, 0.0), (-16.3, YC - 0.1, 0.0), (-16.3, BY - 1.6, 0.0), (BX - 0.6, BY - 2.5, 0.0)], flow=True)),   # an outer line behind her: never runs through her   # 60 km/h, gains on her
       ('trot', 71.0, 72.4, dict(path=[(BX, BY - 1.9, 0.0)])),
       ('idle_breathe', 72.4, 76.0, {}),                                                              # "now you'd think she's safe"
       ('walk', 76.0, 77.6, dict(path=[SNIFF])),                                                       # follows her to the door
       ('poke_head', 77.6, 90.0, dict(target=RUMP, lower=0.06)),                                     # sniffs the plug: can't get past
       ('walk', 90.0, 90.3, dict(path=[BITE])),
       ('bite', 90.3, 103.6, dict(target=RUMP, hz=0.75, lower=0.06)),                                # bites the rump plate; teeth skid off
       ('walk', 103.6, 106.0, dict(path=[OVER])),
       ('poke_head', 106.0, 114.6, dict(target=(BX, BY + 0.1, 0.52), lower=0.0, pitch_add=dict(neck=-20, head=-10))),   # head in over her back
       ('poke_head', 114.6, 119.4, dict(target=(BX, BY + 0.1, 0.52), lower=0.0, pitch_add=dict(neck=-14, head=-26))),   # squashed against the roof
       ('wrench', 119.4, 121.2, dict(target=RUMP, pitch_add=dict(neck=10))),
       ('walk', 121.2, 122.6, dict(path=[WAIT], backward=True)),
       ('lie_down', 122.6, 143.6, dict(target=(BX, BY - 0.5, 0.0))),                                  # waits outside for her to starve
       ('walk', 143.6, 146.6, dict(path=[(BX - 1.8, BY - 2.3, 0.0), (BX - 3.6, BY - 2.6, 0.0)]))]       # hungry first, leaves
run(din, DIN)
for rig, ms in ((wom, [('happy', 0), ('sleepy', 7.0), ('scared', 10.5), ('determined', 14.7), ('happy', 31.7), ('sleepy', 39.0), ('happy', 43.4),
                       ('calm', 55.0), ('scared', 59.9), ('determined', 72.0), ('calm', 77.0), ('determined', 90.3), ('happy', 103.6),
                       ('determined', 111.4), ('happy', 112.4), ('determined', 114.6), ('happy', 119.4), ('calm', 125.4), ('happy', 143.7)]),
                (din, [('determined', 55.4), ('happy', 72.4), ('determined', 76.0), ('happy', 105.2), ('scared', 114.7), ('sleepy', 122.6),
                       ('scared', 138.6), ('sleepy', 143.6)])):
    for m, t in ms: set_expression(rig, m, frame=F(t))

# x-ray (Zack D): blue glass body, glowing cartilage plate, on "under her fur is a plate of hard cartilage"
o = bpy.data.objects['wombat_body']; m = o.data.materials[0]; nt = m.node_tree; N = nt.nodes; L = nt.links
outn = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; m.surface_render_method = 'BLENDED'; src = outn.inputs[0].links[0].from_socket
tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeEmission'); gl.inputs[0].default_value = (0.45, 0.62, 0.95, 1)
add = N.new('ShaderNodeMixShader'); L.new(src, add.inputs[1]); L.new(gl.outputs[0], add.inputs[2])
mx = N.new('ShaderNodeMixShader'); L.new(add.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], outn.inputs[0])
for t, a, b in ((0, 0, 0), (XR0 - 0.15, 0, 0), (XR0 + 0.25, 0.55, 0.62), (XR1 - 0.25, 0.55, 0.62), (XR1 + 0.1, 0, 0)):
    add.inputs[0].default_value = a; mx.inputs[0].default_value = b
    add.inputs[0].keyframe_insert('default_value', frame=F(t)); mx.inputs[0].keyframe_insert('default_value', frame=F(t))
print('ANIMATED %.0f s' % (time.time() - T0), flush=True)

# ---- no merging: body-overlap check over the siege (every 3rd frame), printed for the report
def bvh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return t
wb, db = bpy.data.objects['wombat_body'], bpy.data.objects['dingo_body']
BAD = []
for f in range(F(55.4), F(146.6), 3):
    sc.frame_set(f); n = len(bvh(wb).overlap(bvh(db)))
    if n: BAD.append((f, n))
print('OVERLAP frames:', len(BAD), BAD, flush=True)
if 'check' in argv: sys.exit(0)

# ---- one continuous camera
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
def mid(rig, t):
    sc.frame_set(F(t)); p = rig.pose.bones['hips']; q = rig.pose.bones['chest']
    return (rig.matrix_world @ p.head + rig.matrix_world @ q.tail) / 2
V = Vector
K = []                                                           # (t, loc, target, lens)
def rel(t, rig, off, toff=(0, 0, 0), lens=28): c = mid(rig, t); K.append((t, c + V(off), c + V(toff), lens))
def ab(t, loc, tgt, lens=28): K.append((t, V(loc), V(tgt), lens))
ab(0.0, (BX + 0.12, BY - 1.15, 0.24), (BX, BY - MOUTH, 0.24), 32)          # hook: SAME as the last key (the loop is seamless)
ab(4.6, (BX + 0.06, BY - 0.98, 0.24), (BX, BY - MOUTH, 0.24), 34)           # push in on "a really good butt"
ab(6.3, (BX + 0.06, BY - 0.98, 0.3), (BX, BY + 2.0, 4.0), 30)               # sky tilt (story jump to midday in the open)
c = mid(wom, 7.6); ab(7.0, (c.x + 0.5, c.y - 2.6, 1.6), (c.x, c.y + 2.5, 3.5), 24)
rel(7.8, wom, (0.5, -2.6, 1.15), (0.0, 0.4, 0.3), 24)                       # midday: the sun baking the ground
rel(10.5, wom, (0.95, -0.72, 0.08), (0.15, 0, 0.1), 30)                     # can't sweat: her face
rel(13.8, wom, (0.9, -1.4, 0.3), (0.1, 0, 0.05), 28)
c = mid(wom, 16.0); ab(16.0, (c.x + 0.2, FY - 2.1, 0.15), (c.x + 0.2, YC, -0.15), 26)   # into the cutaway as she goes in
for t in (18.0, 20.0):
    c = mid(wom, t); ab(t, (c.x + 0.35, FY - 1.25, c.z + 0.05), (c.x + 0.35, YC, c.z - 0.05), 30)   # claws through clay and roots
ab(22.2, (1.3, FY - 4.0, 0.05), (1.3, YC, -0.45), 24)                       # "that's the burrow": the whole tunnel
c = mid(wom, 24.2); ab(24.2, (c.x - 0.6, FY - 1.4, c.z + 0.1), (c.x - 0.25, YC, c.z), 28)   # dirt flies backwards
c = mid(wom, 27.6); ab(27.6, (c.x - 0.72, FY - 0.95, c.z), (c.x - 0.38, YC, c.z - 0.08), 34)   # the jellybean baby in her pouch
c = mid(wom, 31.8); ab(31.8, (c.x - 0.6, FY - 1.3, c.z + 0.06), (c.x - 0.3, YC, c.z - 0.04), 30)   # pouch opens backwards
c = mid(wom, 36.8); ab(36.8, (c.x - 0.5, FY - 1.6, c.z + 0.1), (c.x - 0.2, YC, c.z), 28)
c = mid(wom, 39.2); ab(39.2, (c.x, FY - 1.7, c.z + 0.12), (c.x, YC, c.z), 28)   # starving in the chamber
ab(42.9, (c.x, FY - 1.7, c.z + 0.2), (c.x, YC + 3.0, c.z + 4.0), 24)             # sky tilt: the sun goes down
c = mid(wom, 44.0); ab(43.75, (c.x + 0.4, c.y - 1.8, 1.4), (c.x + 0.4, c.y + 3.0, 4.0), 24)
rel(44.6, wom, (0.85, -1.6, 0.25), (0.0, 0, 0.0), 26)                       # out to graze at night
rel(47.6, wom, (0.75, -0.62, 0.04), (0.3, 0, -0.06), 32)                    # nibbling the grass to the roots
rel(51.3, wom, (0.6, -1.5, 0.3), (0.0, 0, 0.0), 28)                         # "the midnight snack"
rel(53.4, wom, (0.8, -2.8, 0.7), (0.4, 0.2, 0.0), 24)                       # wandering farther from home
for t in (56.0, 58.0, 59.8):
    a, b = mid(wom, t), mid(din, t); c = (a + b) / 2; K.append((t, c + V((0.0, -3.3, 0.6)), c + V((0, 0.2, 0.05)), 24))   # the dingo finds her
for t in [60.6 + 0.6 * i for i in range(16)]:                    # the chase: track the gap side-on
    a, b = mid(wom, t), mid(din, t); c = (a + b) / 2; K.append((t, c + V((0.0, -3.0, 0.45)), c + V((0, 0, 0.05)), 24))
ab(70.4, (BX + 1.1, BY - 3.5, 0.85), (BX, BY - 0.7, 0.25), 26)              # the nearest door: the mossy mound
ab(74.0, (BX + 0.9, BY - 3.3, 0.75), (BX, BY - 0.8, 0.25), 26)              # "the escape plan"
ab(76.0, (BX + 1.6, BY - 2.7, 0.55), (BX, BY - 1.1, 0.3), 26)               # until the dingo follows her
ab(80.2, (BX + 1.75, BY - 0.8, 0.4), (BX, BY - 0.8, 0.25), 28)              # side: she plugs the mouth
ab(84.2, (BX + 0.45, BY - 1.95, 0.32), (BX, BY - MOUTH, 0.25), 32)          # front: rump fills the hole exactly
ab(88.6, (BX + 0.6, BY - 2.3, 0.4), (BX, BY - 0.6, 0.25), 30)               # "the butt gate"
ab(90.4, (BX + 1.35, BY - 1.7, 0.45), (BX, BY - 0.85, 0.25), 28)            # it bites
ab(95.4, (BX + 0.62, BY - 1.3, 0.34), (BX, BY - MOUTH, 0.22), 34)           # x-ray push in: the cartilage plate
ab(103.4, (BX + 0.85, BY - 1.6, 0.4), (BX, BY - 0.6, 0.24), 30)             # "the iron butt"
ab(105.4, (BX + 1.6, BY - 1.0, 0.5), (BX, BY - 0.6, 0.35), 28)              # its head comes in over her back
ab(111.4, (BX + 0.95, BY - 0.95, 0.5), (BX, BY - 0.45, 0.42), 32)           # big mistake
ab(116.2, (BX + 0.9, BY - 0.9, 0.5), (BX, BY - 0.45, 0.44), 32)             # the squash
ab(118.0, (BX + 1.2, BY - 1.4, 0.5), (BX, BY - 0.7, 0.35), 28)              # "the twerk"
ab(119.6, (BX + 1.4, BY - 2.0, 0.5), (BX, BY - 1.25, 0.3), 26)              # wrenches free
ab(122.0, (BX + 1.3, BY - 3.1, 0.7), (BX, BY - 1.3, 0.2), 26)               # lies down to wait
ab(125.4, (BX - 0.9, BY - 3.2, 0.75), (BX, BY - 1.2, 0.2), 26)              # days go by (time-lapse)
ab(133.0, (BX + 0.9, BY - 2.8, 0.5), (BX, BY - 1.2, 0.22), 26)
ab(138.6, (BX + 0.75, BY - 2.3, 0.36), (BX, BY - 1.1, 0.22), 28)            # hungry dingo, she barely needs water
ab(143.6, (BX + 0.4, BY - 3.7, 0.85), (BX - 1.1, BY - 1.7, 0.2), 24)        # the dingo leaves
ab(146.4, (BX + 0.3, BY - 1.75, 0.3), (BX, BY - MOUTH, 0.25), 30)           # "it's a butt"
ab(DUR, (BX + 0.12, BY - 1.15, 0.24), (BX, BY - MOUTH, 0.24), 32)
for t, loc, tgt, lens in sorted(K, key=lambda k: k[0]):
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t)); cd.keyframe_insert('lens', frame=F(t))
for fc in cam.animation_data.action.fcurves:                     # no flips between keys
    if fc.data_path == 'rotation_euler':
        prev = None
        for kp in fc.keyframe_points:
            if prev is not None:
                while kp.co[1] - prev > math.pi: kp.co[1] -= 2 * math.pi
                while kp.co[1] - prev < -math.pi: kp.co[1] += 2 * math.pi
            prev = kp.co[1]
ADS = [sc.world.node_tree.animation_data] + [mm.node_tree.animation_data for mm in bpy.data.materials if mm.node_tree and mm.name != m.name]
ADS += [l.animation_data for l in bpy.data.lights] + [ob.animation_data for ob in bpy.data.objects if ob.type == 'LIGHT']
for ad in ADS:                                                   # time of day holds, then switches (hidden by the sky tilt / time-lapse)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
key_outlines(range(1, NF + 1, 2), px=3.0)
print('CAMERA + INK %.0f s' % (time.time() - T0), flush=True)

# ---- labels and signs for post (screen positions from the camera)
def px(p, t):
    sc.frame_set(F(t)); v = world_to_camera_view(sc, cam, V(p)); return [round(v.x * 1080), round((1 - v.y) * 1920)]
def wpt(t, dz=0.25): c = mid(wom, t); return (c.x, c.y, c.z + dz)
def dpt(t, dz=0.3): c = mid(din, t); return (c.x, c.y, c.z + dz)
LABELS = []
for txt, t in (('the burrow', 22.2), ('the backwards pouch', 37.18), ('the midnight snack', 51.34), ('the escape plan', 74.12),
               ('the butt gate', 88.74), ('the iron butt', 103.6), ('the twerk', 117.96)):
    LABELS.append(dict(kind='sign', text=txt, t=t, dur=1.5, xy=px(wpt(t), t)))
LABELS += [dict(kind='sign', text='60 km/h', col='red', t=59.8, dur=2.2, xy=px(dpt(59.9), 59.9)),
           dict(kind='sign', text='40 km/h', t=62.2, dur=2.4, xy=px(wpt(62.4), 62.4)),
           dict(kind='danger', t=57.4, dur=2.2, xy=px(dpt(57.5), 57.5)),
           dict(kind='bubble', text='CHOMP!', t=91.0, dur=0.9, xy=px(RUMP, 91.0)),
           dict(kind='bubble', text='SKRRT!', t=99.6, dur=0.9, xy=px(RUMP, 99.6)),
           dict(kind='bubble', text='BONK!', t=115.0, dur=1.0, xy=px((BX, BY - 0.3, 0.55), 115.0)),
           dict(kind='bar', text='2 weeks', fill=(128.6, 131.8), t=128.4, dur=4.2, xy=[540, 420])]
LABELS += [dict(kind='sign', text='>> day %d' % d_, t=t, dur=1.1, xy=[300, 260]) for d_, t in ((2, 126.4), (3, 129.0), (4, 131.4))]
json.dump(dict(fps=FPS, nf=NF, labels=LABELS, board=[1], overlap=BAD), open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend')); print('FILM BUILT %.0f s' % (time.time() - T0), flush=True)
