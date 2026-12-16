# Wombat film v2, step 3: ~15 s motion test of the hardest moves, on the locked look (bru3D style).
#   A 0-4.6 s   the chase at night: both gallop, she dives down her door ramp into the tunnel (front ground sinks, cutaway opens)
#   B 4.6-9.8   the butt gate + iron butt: she backs up and plugs the tunnel with her rump; the dingo bites it; x-ray: her body
#               turns to blue glass and the cartilage plate glows (Zack D style), teeth skid off
#   C 9.8-15.4  the twerk: its head comes in over her back, she wiggles, then shoves up and squashes it against the roof;
#               it wrenches free and backs out
# One continuous camera (no cuts), 9:16.
#   blender -b --factory-startup --python motiontest.py -- OUT_BLEND
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, HERE); sys.path.insert(0, SRC); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src')))
import chars
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTB = argv[0] if argv else os.path.join(HERE, 'motiontest.blend')

bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase, motion
import set as S, world
from lib3 import key_outlines
from motion import apply
from rigbase import set_expression
FPS = 30; DUR = 15.4
def F(t): return int(round(t * FPS)) + 1
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 8; sc.frame_start, sc.frame_end = 1, F(DUR)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)

INSIDE = 3.9                                                     # she is down the ramp: the front ground sinks, the cutaway opens
Wd = world.build(F=F, outside=[(0.0, INSIDE)], sink_at=INSIDE); W = Wd['W']; G = W['ground']; YC, FY = Wd['YC'], Wd['FY']
S.set_time('night', frame=1, W=W)
BR = 0.80; DOOR = (-0.85, YC); DSTAND = (-0.45, YC); DNEAR = (0.05, YC); TL = 0.5
for o in bpy.data.objects:                                       # the cut-face turf strip only once we are inside
    if o.name.startswith('turf_lid'): common.vis(o, 1, False); common.vis(o, F(INSIDE), True)

wom = chars.wombat('wombat', palette=world.WP); din = chars.dingo('dingo')
look.pass2(bodies=('wombat_body', 'dingo_body'))
plate = common.prim('uv_sphere', 'cartilage_plate', (0, 0, 0), (1, 1, 1), common.toon('plate', '#ff9a3c', emit=True), segments=32, ring_count=16)
plate.parent = wom; plate.location = (-0.27, 0, 0.19); plate.scale = (0.035, 0.135, 0.115)
XR0, XR1 = 6.9, 9.3                                              # x-ray window (on the "plate of hard cartilage" line)
common.vis(plate, 1, False); common.vis(plate, F(XR0), True); common.vis(plate, F(XR1), False)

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
    for a, t0, t1, kw in seq: apply(rig, a, (F(t0), F(t1) - 1), ground=G, **kw)

# she runs 40 km/h-ish (scaled to the set), the dingo faster: it closes the gap but she reaches the door first
jump(wom, (-7.6, YC, 0.0), 0.0, 0.0)
run(wom, [('gallop', 0.0, 2.9, dict(path=[(-1.2, YC, 0.0)], flow=True)),
          ('trot', 2.9, 4.0, dict(path=[(0.2, YC, 0.0), (BR + 0.25, YC, 0.0)], follow_slope=True, flow=True)),
          ('brace', 4.0, 4.6, {}),
          ('walk', 4.6, 5.2, dict(path=[(BR, YC, 0.0)], backward=True, follow_slope=True)),       # backs up: rump into the gap
          ('brace', 5.2, 11.6, {}),
          ('twerk', 11.6, 13.0, dict(hz=2.6)),
          ('shove_up', 13.0, 14.2, dict(rise=0.12, snap=0.06)),
          ('brace', 14.2, DUR + 0.1, {})])
jump(din, (-10.2, YC + 0.2, 0.0), 0.0, 0.0)
run(din, [('gallop', 0.0, 3.6, dict(path=[(-1.6, YC + 0.1, 0.0)], flow=True)),
          ('trot', 3.6, 4.4, dict(path=[DOOR + (0.0,)])),
          ('walk', 4.4, 5.1, dict(path=[DSTAND + (0.0,)], follow_slope=True, tilt=TL)),
          ('poke_head', 5.1, 6.0, dict(target=(BR, YC, -0.3), tilt=0.42, lower=0.14, pitch_add=dict(neck=30, head=12))),
          ('bite', 6.0, 9.4, dict(target=(BR, YC, -0.3), hz=0.75, tilt=0.42, lower=0.14, pitch_add=dict(neck=30, head=12))),
          ('walk', 9.4, 9.9, dict(path=[DNEAR + (0.0,)], follow_slope=True, tilt=TL)),
          ('poke_head', 9.9, 13.1, dict(target=(BR + 0.5, YC, -0.2), tilt=0.42, lower=0.12, pitch_add=dict(neck=10, head=-6))),
          ('poke_head', 13.1, 14.3, dict(target=(BR + 0.5, YC, -0.2), tilt=0.42, lower=0.12, pitch_add=dict(neck=4, head=-26))),
          ('wrench', 14.3, DUR + 0.1, dict(target=(BR, YC, -0.3), tilt=TL, pitch_add=dict(neck=10)))])
for rig, ms in ((wom, [('scared', 0), ('determined', 4.6), ('calm', 7.2), ('determined', 10.4), ('happy', 11.6), ('determined', 13.0), ('happy', 14.4)]),
                (din, [('determined', 0), ('scared', 13.2)])):
    for m, t in ms: set_expression(rig, m, frame=F(t))

# x-ray: blue glass body + glowing plate, eased in and out
o = bpy.data.objects['wombat_body']; m = o.data.materials[0]; nt = m.node_tree; N = nt.nodes; L = nt.links
outn = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; m.surface_render_method = 'BLENDED'; src = outn.inputs[0].links[0].from_socket
tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeEmission'); gl.inputs[0].default_value = (0.45, 0.62, 0.95, 1)
add = N.new('ShaderNodeMixShader'); L.new(src, add.inputs[1]); L.new(gl.outputs[0], add.inputs[2])
mx = N.new('ShaderNodeMixShader'); L.new(add.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], outn.inputs[0])
for t, a, b in ((0, 0, 0), (XR0 - 0.15, 0, 0), (XR0 + 0.2, 0.55, 0.62), (XR1 - 0.2, 0.55, 0.62), (XR1 + 0.15, 0, 0)):
    add.inputs[0].default_value = a; mx.inputs[0].default_value = b
    add.inputs[0].keyframe_insert('default_value', frame=F(t)); mx.inputs[0].keyframe_insert('default_value', frame=F(t))

# ---- one continuous camera: tracks the chase side-on, follows her down the ramp, pushes in on the rump for the x-ray,
#      eases back for the twerk (beaver-style glide, push-ins only on explaining lines)
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
def mid(rig, f):
    sc.frame_set(f); p = rig.pose.bones['hips']; q = rig.pose.bones['chest']
    return (rig.matrix_world @ p.head + rig.matrix_world @ q.tail) / 2
SHOTS = []
for t in [x * 0.25 for x in range(0, 16)]:                       # A: track the gap between them
    f = F(t); a = mid(wom, f); b = mid(din, f); c = (a + b) / 2
    SHOTS.append((t, c + Vector((0.35, -2.3, 0.3)), c + Vector((0.35, 0.0, 0.05)), 26))
SHOTS += [(4.6, Vector((0.1, FY - 2.1, 0.05)), Vector((0.1, YC, -0.2)), 26),           # into the cutaway: ramp + her plug
          (6.2, Vector((0.25, FY - 1.6, -0.05)), Vector((0.3, YC, -0.25)), 28),
          (7.0, Vector((0.45, FY - 1.05, -0.12)), Vector((0.42, YC, -0.27)), 32),       # push in on "a plate of hard cartilage"
          (9.2, Vector((0.5, FY - 1.0, -0.12)), Vector((0.45, YC, -0.27)), 32),
          (10.2, Vector((0.4, FY - 1.6, 0.0)), Vector((0.4, YC, -0.15)), 28),          # back out for the twerk
          (12.4, Vector((0.45, FY - 1.25, -0.02)), Vector((0.45, YC, -0.12)), 30),
          (14.0, Vector((0.48, FY - 1.2, -0.02)), Vector((0.48, YC, -0.12)), 30),        # in a little on the squash
          (DUR, Vector((0.6, FY - 1.7, 0.02)), Vector((0.5, YC, -0.2)), 28)]
for t, loc, tgt, lens in SHOTS:
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t)); cd.keyframe_insert('lens', frame=F(t))
key_outlines(range(1, F(DUR) + 1, 2), px=3.0)
bpy.ops.wm.save_as_mainfile(filepath=OUTB); print('MOTION BUILT', OUTB, flush=True)
