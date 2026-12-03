# Wombat vs dingo: the whole film on the one woodland + burrow set (dusk, night, dawn, and back to dusk for the loop).
#   blender -b --factory-startup --python build_film.py -- OUT_DIR
# Writes OUT_DIR/film.blend (60 fps timeline, 1080x1920; the 30 fps cut renders every 2nd frame) and OUT_DIR/shots.json
# (camera shots, glides, label/bubble times and pixel positions, storyboard frames) for render_vp.py / post_film.py.
# Timing comes from the locked VO (audio/words_locked.json, take 4, 89.5 s). Every move uses the motion library (planted feet).
# Story (cuts marked CUT; the rest glides):
#   A  0.0- 9.0  she sprints for her door, the dingo behind (named at 3.2 s, enters after), down the tunnel, braces: "a trap"
#   B  9.6-22.4  CUT back up: the chase in the open (40 vs 60 km/h), she runs home, the joey asleep in her backwards pouch
#   C 23.0-36.8  CUT into the cutaway: how she dug it (claws, as wide as her body), clods fly back past the joey
#   D 37.4-76.0  CUT: the siege. Dingo comes in, she plugs the tunnel with her rump; bites skid off (cartilage plate,
#                thick skin, tiny tail); it pushes its nose over her back; the twerk, the shove-up, the squash; it wrenches free
#                and lies down outside
#   E 76.6-86.1  night: she sleeps in her chamber (two weeks to digest), the dingo waits, gets hungry, leaves at dawn
#   F 86.7-89.5  CUT: the opening again, a few seconds earlier, so the last frame runs into the first (loop)
import bpy, bmesh, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, SRC)
import chars                                     # puts library, rigs and motion on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time()
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
import common, sky, motion
import set as S
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines

FPS = 60; DUR = 89.6
def F(t): return int(round(t * FPS)) + 1
NF = F(DUR)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
lamp = bpy.data.lights.new('sun', 'SUN'); lamp.energy = 3.5; lamp.angle = math.radians(8)
lo = bpy.data.objects.new('sun', lamp); lo.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(lo)
sky.build('world')
W = S.build(); G = W['ground']; YC = W['YC']; FY = W['FY']
import look; look.pebbles(W)                     # look pass: pebbles on the ground (before the time-of-day tint is keyed)
import burrow                                    # aadi 2026-12-03: no split screen while outside; the burrow like the photo (mossy mound)
OUTSIDE = [(0.0, 4.95), (9.4, 22.7), (86.6, DUR + 1)]   # the cut face is covered (solid ground) while the story is outside
burrow.front_slab(W, F, OUTSIDE, sink_at=4.95)           # she is in the tunnel by 4.9 s: the ground in front sinks away, the cutaway opens
burrow.mound(W, F, OUTSIDE)
BR = 0.80                                        # where she braces in the tunnel (body centre x)
ROOMX = 3.2                                      # where she digs / sleeps
def g(x, y=None): return G(x, YC if y is None else y)

# time of day
for st_, t in (('dusk', 0.0), ('dusk', 75.95), ('night', 76.45), ('night', 83.2), ('dawn', 83.4), ('dawn', 86.5), ('dusk', 86.7)):
    S.set_time(st_, frame=F(t), W=W)

# ------------------------------------------------------------------------------------------------ cast
wom = chars.wombat('wombat'); din = chars.dingo('dingo'); joy = chars.joey('joey')
MOOD = {}
def mood(rig, m, t):
    f = F(t); prev = MOOD.get(rig.name)
    if prev and prev != m: set_expression(rig, prev, frame=max(1, f - 6))
    set_expression(rig, m, frame=f); MOOD[rig.name] = m

def jump(rig, pos, head, t):
    """teleport at a CUT: the rig and its IK feet re-placed at frame F(t) (the frame before keeps the old pose)"""
    f = F(t); M = motion.info(rig)
    for k in [k for k in motion._IKPREV if k[0] == rig.name]: motion._IKPREV.pop(k)
    rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
    R = Euler((0, 0, head)).to_matrix()
    for ln, rest in M['legs'].items():
        w = Vector(pos) + R @ (Vector(rest) * M['s']); w.z = G(w.x, w.y) + rest[2] * M['s'] + 0.004 + M.get('clear', 0.0)
        M['ikobj'][ln].location = w; M['ikobj'][ln].keyframe_insert('location', frame=f)
    rig.location = pos; rig.rotation_euler = (0, 0, head); rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)

BEATS = []; CUTS = [9.4, 22.7, 37.1, 86.6]
def run(rig, seq):
    for act, t0, t1, kw in seq:
        if act == 'JUMP': jump(rig, kw['pos'], kw['head'], t0); continue
        f0, f1 = F(t0), F(t1) - 1
        apply(rig, act, (f0, f1), ground=G, **kw)
        BEATS.append(dict(actor=rig.name, action=act, f0=f0, f1=f1, subject=False, target=list(kw['target']) if kw.get('target') else None, camera='cam'))

clods = []
for i in range(12):
    c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.026 + 0.008 * (i % 3),) * 3, common.toon('clod', '#a8693f'), subdivisions=1)
    common.outline(c_, 0.003); c_['kind'] = 'fx'; clods.append(c_)

D0 = -9.4; V0 = 2.05                                 # opening run: x at t = 0 and speed (m/s) toward the door
WOM = [('JUMP', 0.0, 0, dict(pos=(D0, YC, 0.0), head=0.0)),
       ('gallop', 0.0, 4.1, dict(path=[(D0 + V0 * 4.1, YC, 0.0)], flow=True)),
       ('trot', 4.1, 6.6, dict(path=[(0.2, YC, 0.0), (BR, YC, 0.0)], follow_slope=True, flow=True)),     # straight down the ramp
       ('brace', 6.6, 9.4, {}),
       # B: the chase in the open (flashback)
       ('JUMP', 9.4, 0, dict(pos=(-17.0, YC, 0.0), head=0.0)),
       ('gallop', 9.4, 19.4, dict(path=[(-6.4, YC, 0.0)], flow=True)),
       ('gallop', 19.4, 22.7, dict(path=[(-1.6, YC, 0.0)], flow=True)),
       # C: digging her tunnel (the chamber face), the pouch
       ('JUMP', 22.7, 0, dict(pos=(ROOMX - 0.15, YC, W['ROOM_FLOOR']), head=0.0)),
       ('dig_forward', 22.7, 37.1, dict(path=[(ROOMX + 0.05, YC, 0.0)], particles=clods, stroke=1.9)),
       # D: the siege
       ('JUMP', 37.1, 0, dict(pos=(BR + 0.2, YC, 0.0), head=0.0)),
       ('brace', 37.1, 41.0, {}),
       ('walk', 41.0, 43.0, dict(path=[(BR, YC, 0.0)], backward=True, follow_slope=True)),            # backs up: rump into the gap
       ('brace', 43.0, 64.5, {}),
       ('twerk', 64.5, 67.45, dict(hz=2.6)),
       ('shove_up', 67.45, 70.3, dict(rise=0.12, snap=0.06)),
       ('brace', 70.3, 76.4, {}),
       # E: she goes to bed
       ('walk', 76.4, 79.6, dict(path=[(2.0, YC, 0.0), (ROOMX, YC, 0.0)], follow_slope=True)),
       ('sleep', 79.6, 86.6, dict(drop=0.07)),
       # F: the loop: the opening run, 2.9 s earlier
       ('JUMP', 86.6, 0, dict(pos=(D0 - V0 * 2.95, YC, 0.0), head=0.0)),
       ('gallop', 86.6, DUR + 0.1, dict(path=[(D0 + V0 * 0.05, YC, 0.0)], flow=True))]
run(wom, WOM)
for c_ in clods: common.vis(c_, 1, False); common.vis(c_, F(22.8), True); common.vis(c_, F(37.0), False)

DOOR = (-0.85, YC)                                   # the dingo stands here at the mouth, facing in
DSTAND = (-0.45, YC); DNEAR = (-0.3, YC); TL = 0.5  # siege: the dingo walks down the OPEN door ramp (x -0.35..0.4 has no roof), she plugs where the roof starts (x 0.4)
DIN = [('JUMP', 0.0, 0, dict(pos=(D0 - 6.5, YC + 0.25, 0.0), head=0.0)),
       ('gallop', 0.0, 5.4, dict(path=[(-1.8, YC + 0.15, 0.0)], flow=True)),
       ('trot', 5.4, 6.4, dict(path=[DOOR + (0.0,)])),
       ('poke_head', 6.4, 9.4, dict(target=(BR, YC, -0.3), tilt=0.9)),
       ('JUMP', 9.4, 0, dict(pos=(-19.4, YC + 0.25, 0.0), head=0.0)),
       ('gallop', 9.4, 19.4, dict(path=[(-7.5, YC + 0.25, 0.0)], flow=True)),
       ('gallop', 19.4, 22.7, dict(path=[(-4.4, YC + 0.25, 0.0)], flow=True)),
       ('JUMP', 37.1, 0, dict(pos=(-2.6, YC + 0.1, 0.0), head=0.0)),
       ('trot', 37.1, 38.4, dict(path=[DOOR + (0.0,)])),
       ('walk', 38.4, 39.0, dict(path=[DSTAND + (0.0,)], follow_slope=True, tilt=TL)),                # down the open door ramp
       ('poke_head', 39.0, 44.6, dict(target=(BR, YC, -0.3), tilt=0.42, lower=0.14, pitch_add=dict(neck=30, head=12))),   # head down at her rump plate
       ('bite', 44.6, 55.6, dict(target=(BR, YC, -0.3), hz=0.75, tilt=0.42, lower=0.14, pitch_add=dict(neck=30, head=12))),  # lunges at her rump plate
       ('walk', 55.6, 56.6, dict(path=[DNEAR + (0.0,)], follow_slope=True, tilt=TL)),                                  # one step closer to the door
       ('poke_head', 56.6, 67.5, dict(target=(BR + 0.5, YC, -0.2), tilt=0.42, lower=0.12, pitch_add=dict(neck=10, head=-6))),   # nose in over her back
       ('poke_head', 67.5, 70.6, dict(target=(BR + 0.5, YC, -0.2), tilt=0.42, lower=0.12, pitch_add=dict(neck=4, head=-26))),  # pinned under the roof
       ('wrench', 70.6, 72.4, dict(target=(BR, YC, -0.3), tilt=TL, pitch_add=dict(neck=10))),
       ('walk', 72.4, 73.4, dict(path=[(-0.95, YC + 0.1, 0.0)], backward=True, follow_slope=True)),        # backs out
       ('lie_down', 73.4, 84.0, dict(target=DOOR + (0.2,))),                                         # lies down facing her door, to wait
       ('walk', 84.0, 86.6, dict(path=[(-2.8, YC + 1.0, 0.0), (-5.4, YC + 1.3, 0.0)])),
       ('JUMP', 86.6, 0, dict(pos=(D0 - 6.5 - 2.61 * 2.95, YC + 0.25, 0.0), head=0.0)),
       ('gallop', 86.6, DUR + 0.1, dict(path=[(D0 - 6.5 + 2.61 * 0.05, YC + 0.25, 0.0)], flow=True))]
run(din, DIN)
for rig, ms in ((wom, [('scared', 0), ('determined', 6.6), ('scared', 9.4), ('calm', 20.5), ('happy', 22.7), ('determined', 37.1),
                       ('calm', 46.0), ('determined', 61.4), ('happy', 64.5), ('determined', 67.4), ('happy', 72.0), ('sleepy', 79.0), ('scared', 86.6)]),
                (din, [('determined', 0), ('determined', 37.1), ('happy', 44.3), ('scared', 45.7), ('determined', 49.0), ('scared', 67.5), ('sleepy', 75.6), ('scared', 82.0), ('determined', 86.6)])):
    for m, t in ms: mood(rig, m, t)

# the joey: rides INSIDE her body with only its sleepy head out of the backwards pouch (between her hind legs);
# rigidly parented to her (its IK feet ride along), shown only on the pouch beats
joy.parent = wom; joy.matrix_parent_inverse = Matrix.Identity(4)
s_ = joy.scale[0] / wom.scale[0]; joy.scale = (s_,) * 3; joy.location = (-0.25, 0.0, 0.02)   # head out of the backwards pouch, below her rump (critic g5 r1: it was hidden inside her); joy.rotation_euler = (0, 0, math.pi)
MJ = motion.info(joy)
for ln, t_ in MJ['ikobj'].items():
    wm = t_.matrix_world.copy(); t_.parent = joy; t_.matrix_parent_inverse = Matrix.Identity(4)
    t_.location = Vector(MJ['legs'][ln]); t_.animation_data_clear() if t_.animation_data else None
set_expression(joy, 'sleepy', frame=1)
for o in [joy] + list(joy.children_recursive):
    if o.type in ('MESH', 'ARMATURE'):
        common.vis(o, 1, False)
        for a_, b_ in ((19.5, 22.7), (31.6, 37.1)): common.vis(o, F(a_), True); common.vis(o, F(b_), False)

# the squash: the dingo's head flattens against the roof (comedy: cheeks puff, no injury), dust falls from the roof
hb = din.pose.bones['head']; hb.rotation_mode = hb.rotation_mode
for t, sv in ((67.55, (1, 1, 1)), (67.75, (1.28, 1.0, 0.55)), (69.9, (1.25, 1.0, 0.6)), (70.2, (1, 1, 1))):
    hb.scale = sv; hb.keyframe_insert('scale', frame=F(t))
dust = []
for i in range(10):
    d_ = common.prim('ico_sphere', 'dust', (0, 0, -5), (0.014 + 0.006 * (i % 3),) * 3, common.toon('dust', '#c99556'), subdivisions=1); d_['kind'] = 'fx'; dust.append(d_)
for i, d_ in enumerate(dust):
    x0 = BR + 0.25 + 0.05 * (i - 5); y0 = YC + 0.06 * math.sin(i * 2.1); z0 = W['tunnel_floor'](x0) + 2 * S.R - 0.04
    common.vis(d_, 1, False); common.vis(d_, F(67.6), True); common.vis(d_, F(70.4), False)
    for k in range(0, 41, 4):
        tt = 67.6 + k * 0.06 + 0.05 * (i % 4); d_.location = (x0, y0, z0 - 0.5 * 4.0 * (k * 0.06) ** 2 * 0.5); d_.keyframe_insert('location', frame=F(tt))

import look                                       # look-quality pass (PETOPIA reference, lessons-look-quality.md): fur strokes, soil speckle
look.apply(soils=('soilbands_0.00', 'wood_floor', 'spoil', 'spoil_l', 'turf', 'under', 'burrow', 'moss')); look.pass2()

# X-RAY (Zack D dissect, aadi 2026-12-03 "like how zack d does like disecting and showing whats happening inside" /
# "only in places needed"; study: /mnt/project-files/wombat/refs_study.md). On these lines her body turns to see-through
# blue glass (bright rim, clear middle) and the hidden part inside glows on its word: the joey in the pouch (orange),
# the cartilage plate in her rump (orange; on "skin" the whole shell rim turns warm and thickens), the gut (green).
XR_JOEY = [(20.45, 21.95), (31.9, 35.4)]                  # "her pup asleep in her pouch" (ends before the 22.7 s sky tilt) / "pouch opens backwards"
XR_PLATE = [(48.1, 53.3)]                                 # "a plate of hard cartilage, wrapped in skin so thick"
XR_GUT = [(77.5, 81.5)]                                   # "her gut takes up to two weeks to digest a single meal"
XR = XR_JOEY + XR_PLATE + XR_GUT
def ramp_keys(sock, wins, on, off, ramp=0.3):
    sock.default_value = off; sock.keyframe_insert('default_value', frame=1)
    for a_, b_ in wins:
        for t_, v_ in ((a_ - ramp, off), (a_, on), (b_, on), (b_ + ramp, off)):
            sock.default_value = v_; sock.keyframe_insert('default_value', frame=F(t_))
def glassify(mat, wins):
    nt = mat.node_tree; N = nt.nodes; L_ = nt.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs[0].links[0].from_socket
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (0.78, 0.9, 1.0, 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.3
    pw = N.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = 3.2
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.32, 0.74, 1.0, 1)
    L_.new(lw.outputs['Facing'], pw.inputs[0]); L_.new(pw.outputs[0], em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader'); L_.new(tr.outputs[0], ad.inputs[0]); L_.new(em.outputs[0], ad.inputs[1])
    mx = N.new('ShaderNodeMixShader'); L_.new(src, mx.inputs[1]); L_.new(ad.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], out.inputs[0])
    ramp_keys(mx.inputs[0], wins, 1.0, 0.0)
    return em, lw
def rimglow(mat, col, wins, strength=2.5):                # the part glows from its edges (Zack D: orange brain halves, green awake half)
    nt = mat.node_tree; N = nt.nodes; L_ = nt.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs[0].links[0].from_socket
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.45
    pw = N.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1)
    L_.new(lw.outputs['Facing'], pw.inputs[0]); L_.new(pw.outputs[0], em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader'); L_.new(src, ad.inputs[0]); L_.new(em.outputs[0], ad.inputs[1]); L_.new(ad.outputs[0], out.inputs[0])
    ramp_keys(pw.inputs[1], wins, strength, 0.0, ramp=0.25)
wbody = bpy.data.objects['wombat_body']
# the glass body is a second copy of her mesh (same skin + armature) with a BLENDED material, shown only in the x-ray
# windows while the opaque body hides (blended glass is clean; dithered glass on the real body was grainy)
glass = wbody.copy(); sc.collection.objects.link(glass); glass.name = 'wombat_glass'
glass.modifiers.remove(glass.modifiers['ink'])
gm = bpy.data.materials.new('xr_glass'); gm.use_nodes = True; gm.surface_render_method = 'BLENDED'; gm.use_backface_culling = True
N_ = gm.node_tree.nodes; L_ = gm.node_tree.links
for x_ in list(N_): N_.remove(x_)
out_ = N_.new('ShaderNodeOutputMaterial'); tr = N_.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (0.86, 0.95, 1.0, 1)
g_lw = N_.new('ShaderNodeLayerWeight'); g_lw.inputs[0].default_value = 0.3
pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 2.6
g_em = N_.new('ShaderNodeEmission'); g_em.inputs[0].default_value = (0.32, 0.74, 1.0, 1)
L_.new(g_lw.outputs['Facing'], pw.inputs[0]); L_.new(pw.outputs[0], mu.inputs[0]); L_.new(mu.outputs[0], g_em.inputs['Strength'])
ad = N_.new('ShaderNodeAddShader'); L_.new(tr.outputs[0], ad.inputs[0]); L_.new(g_em.outputs[0], ad.inputs[1]); L_.new(ad.outputs[0], out_.inputs[0])
for sl in glass.material_slots: sl.link = 'OBJECT'; sl.material = gm
for t_, c_, b_ in ((1.0, (0.32, 0.74, 1.0), 0.3), (50.55, (0.32, 0.74, 1.0), 0.3), (50.8, (1.0, 0.56, 0.22), 0.6),   # "skin so thick": the shell rim turns warm and thick
                   (52.4, (1.0, 0.56, 0.22), 0.6), (52.7, (0.32, 0.74, 1.0), 0.3)):
    g_em.inputs[0].default_value = (*c_, 1); g_em.inputs[0].keyframe_insert('default_value', frame=F(t_))
    g_lw.inputs[0].default_value = b_; g_lw.inputs[0].keyframe_insert('default_value', frame=F(t_))
common.vis(glass, 1, False); common.vis(wbody, 1, True)
for a_, b_ in XR:
    common.vis(glass, F(a_), True); common.vis(wbody, F(a_), False); common.vis(glass, F(b_), False); common.vis(wbody, F(b_), True)
rimglow(bpy.data.objects['joey_body'].data.materials[0], (1.0, 0.55, 0.18), XR_JOEY, 3.0)
# hidden parts, bone-parented to her hips (placed in armature space from the body mesh bounds at rest)
rel = wom.matrix_world.inverted() @ wbody.matrix_world
BB = [rel @ Vector(c_) for c_ in wbody.bound_box]
bx0, bx1 = min(v.x for v in BB), max(v.x for v in BB); by_ = (max(v.y for v in BB) - min(v.y for v in BB)) / 2
bz0, bz1 = min(v.z for v in BB), max(v.z for v in BB); LX = bx1 - bx0; HZ = (bz1 - bz0) / 2
def bone_attach(o, bone, arm_loc):
    b = wom.data.bones[bone]; sc_ = o.scale.copy()
    o.parent = wom; o.parent_type = 'BONE'; o.parent_bone = bone
    o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    o.location = arm_loc; o.scale = sc_
zc_ = bz0 + HZ * 1.15
plate = common.prim('uv_sphere', 'xray_plate', (0, 0, 0), (0.05 * LX, by_ * 0.72, HZ * 0.62), common.toon('xr_plate', '#f08a3c'), segments=24, ring_count=12)
plate.data.materials[0] = None; plate.data.materials[0] = common.toon('xr_plate', '#f08a3c')
rimglow(plate.data.materials[0], (1.0, 0.5, 0.15), XR_PLATE, 3.5)
bone_attach(plate, 'hips', Vector((bx0 + 0.1 * LX, 0, zc_)))
gc_ = bpy.data.curves.new('xray_gut', 'CURVE'); gc_.dimensions = '3D'; gc_.bevel_depth = HZ * 0.11; gc_.bevel_resolution = 3
sp_ = gc_.splines.new('POLY'); P_ = []
for k in range(41):                                       # a folded tube coiled through her belly
    u = k / 40; x = bx0 + LX * (0.3 + 0.32 * u); P_.append((x, by_ * 0.5 * math.sin(u * math.pi * 5), bz0 + HZ * (0.75 + 0.22 * math.cos(u * math.pi * 3))))
sp_.points.add(len(P_) - 1)
for k, p_ in enumerate(P_): sp_.points[k].co = (*p_, 1)
gut = bpy.data.objects.new('xray_gut', gc_); sc.collection.objects.link(gut); gc_.materials.append(common.toon('xr_gut', '#58c94a'))
rimglow(gc_.materials[0], (0.45, 1.0, 0.3), XR_GUT, 3.0)
bone_attach(gut, 'hips', Vector((0, 0, 0)))
for o_, wins in ((plate, XR_PLATE), (gut, XR_GUT)):
    common.vis(o_, 1, False)
    for a_, b_ in wins: common.vis(o_, F(a_ - 0.1), True); common.vis(o_, F(b_ + 0.3), False)

# ---- aadi 2026-12-03 gags ----
# the cheeky butt (aadi's pig reference): a cheek crease line on her rump, there for the whole siege
cv = bpy.data.curves.new('butt_crease', 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = 0.0045; cv.bevel_resolution = 2
spc = cv.splines.new('BEZIER'); spc.bezier_points.add(2)
for k, (px_, pz_) in enumerate(((0.012, 0.42), (0.0, 0.12), (0.03, -0.18))):
    bp = spc.bezier_points[k]; bp.co = (bx0 + px_ * LX - 0.003, 0.0, bz0 + HZ * (1.0 + pz_)); bp.handle_left_type = bp.handle_right_type = 'AUTO'
crease = bpy.data.objects.new('butt_crease', cv); sc.collection.objects.link(crease); cv.materials.append(common.toon('crease', '#2b2230', emit=True))
bone_attach(crease, 'hips', Vector((0, 0, 0)))
common.vis(crease, 1, False); common.vis(crease, F(37.1), True); common.vis(crease, F(76.4), False)
# the drool: a glossy drop hanging from the corner of the dingo's mouth, growing while it stares, happy, at her butt
drop = common.prim('uv_sphere', 'drool', (0, 0, 0), (0.008, 0.008, 0.016), common.toon('drool', '#d8f1ff', emit=True), segments=16, ring_count=8)
common.outline(drop, 0.0015)
jb = din.data.bones['jaw']; drop.parent = din; drop.parent_type = 'BONE'; drop.parent_bone = 'jaw'
drop.matrix_parent_inverse = (jb.matrix_local @ Matrix.Translation((0, jb.length, 0))).inverted()
drop.location = jb.matrix_local @ Vector((0, jb.length * 0.7, 0)) + Vector((0, 0.016, -0.008))   # at the lip corner (was floating off the cheek)
for t_, sz in ((44.3, 0.2), (44.9, 0.8), (45.4, 1.3), (45.65, 1.5)):
    drop.scale = (0.02 * sz ** 0.5, 0.02 * sz ** 0.5, 0.042 * sz); drop.keyframe_insert('scale', frame=F(t_))   # big enough to read at phone size
common.vis(drop, 1, False); common.vis(drop, F(44.3), True); common.vis(drop, F(45.7), False)
# the cut-face turf strip ran across the top of the low drool close-up like a beam: hide it for that push only
for o_ in [o_ for o_ in bpy.data.objects if o_.name.startswith('turf_lid')]:
    common.vis(o_, 1, True)
    for a_, b_ in OUTSIDE + [(44.85, 45.6)]:                  # also hidden outside: it poked through the front ground slab as a thin line
        common.vis(o_, max(1, F(a_)), False); common.vis(o_, F(b_), True)
# the twerk from behind the dingo: every bounce of her rump knocks its head from wall to wall (adds a yaw on top of its pose)
for bn, amp in (('head', 22.0), ('neck', 9.0)):
    fc = [c_ for c_ in din.animation_data.action.fcurves if c_.data_path == 'pose.bones["%s"].rotation_euler' % bn and c_.array_index == 2]
    if not fc: continue
    fc = fc[0]
    for fr in range(F(64.6), F(67.45) + 1, 2):
        t_ = (fr - 1) / FPS; v0 = fc.evaluate(fr); env = min(1.0, (t_ - 64.6) / 0.3, (67.45 - t_) / 0.3)
        fc.keyframe_points.insert(fr, v0 + math.radians(amp) * env * math.sin(2 * math.pi * 2.6 * (t_ - 64.6)), options={'REPLACE'})
# stars circling the dingo's head after it wrenches free (cartoon daze)
spin = bpy.data.objects.new('daze', None); sc.collection.objects.link(spin)
cl_ = spin.constraints.new('COPY_LOCATION'); cl_.target = din; cl_.subtarget = 'head'; cl_.use_offset = True
spin.location = (0, 0, 0.21)
def star_mesh(name, r1=0.048, r0=0.02, th=0.01):
    bm_ = bmesh.new(); top = []; bot = []
    for k in range(10):
        a_ = math.pi / 2 + k * math.pi / 5; r_ = r1 if k % 2 == 0 else r0
        top.append(bm_.verts.new((r_ * math.cos(a_), 0, r_ * math.sin(a_) )))
    for k in range(10): bot.append(bm_.verts.new(top[k].co + Vector((0, th, 0))))
    bm_.faces.new(top); bm_.faces.new(list(reversed(bot)))
    for k in range(10): bm_.faces.new((top[k], top[(k + 1) % 10], bot[(k + 1) % 10], bot[k]))
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free(); return me_
SM = common.toon('daze_star', '#ffd23c', emit=True)
for k in range(4):
    me_ = star_mesh('daze_star'); me_.materials.append(SM); st = bpy.data.objects.new('daze_star', me_); sc.collection.objects.link(st)
    common.outline(st, 0.003); st.parent = spin; a_ = k * math.pi / 2; st.location = (0.15 * math.cos(a_), 0.15 * math.sin(a_), 0.02 * (k % 2))
    st.rotation_euler = (0, 0, a_ + math.pi / 2)
for t_, ang in ((72.2, 0.0), (76.0, 3.8 * 2 * math.pi)):
    spin.rotation_euler = (0, 0, ang); spin.keyframe_insert('rotation_euler', index=2, frame=F(t_))
for fc in spin.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for o_ in [spin] + list(spin.children):
    common.vis(o_, 1, False); common.vis(o_, F(72.2), True); common.vis(o_, F(76.0), False)
import bmesh

if os.environ.get('FILM_STAGE'):                      # staging probe: save the posed cast without the camera / post data
    print('DOOR', W.get('DOOR'), 'floor', [(x, round(W['tunnel_floor'](x), 3)) for x in (-0.6, -0.45, -0.3, -0.15, 0.0, 0.15, 0.3, 0.5)])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'stage.blend')); print('STAGE SAVED', flush=True); raise SystemExit
# ------------------------------------------------------------------------------------------------ camera: shots (holds with a slow push, or tracking)
cd = bpy.data.cameras.new('cam'); cd.clip_end = 1000; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
def at(rig, bone, t, up=0.0):
    sc.frame_set(F(t)); pb = rig.pose.bones[bone]; v = rig.matrix_world @ ((pb.head + pb.tail) / 2); return Vector((v.x, v.y, v.z + up))
TF = W['tunnel_floor']
# (t0, t1, loc, target, lens, focus, track): track = rig followed in x (loc/target are offsets from its smoothed x)
SHOTS = [
    (0.0, 3.3, (0.9, FY - 2.4, 0.7), (0.45, YC, 0.2), 24, ['wombat'], 'wombat'),                         # A: the sprint for the door (side-on)
    (3.3, 4.6, (1.7, FY - 2.0, 0.8), (-1.0, YC, 0.2), 24, ['wombat', 'dingo'], 'wombat'),                # looking back: the dingo right behind
    (5.0, 9.4, (-0.1, FY - 2.9, 0.15), (-0.2, YC, -0.2), 24, ['wombat', 'dingo'], None),     # the cutaway: she's in, it's at the door
    (9.4, 15.4, (0.9, FY - 2.9, 0.8), (0.4, 0.0, 0.2), 24, ['wombat'], 'wombat'),                           # B: 40 km/h
    (15.4, 19.4, (1.7, FY - 2.0, 0.8), (-1.0, YC, 0.2), 24, ['wombat', 'dingo'], 'wombat'),             # the dingo closes in, 60 km/h
    (19.4, 22.7, (-0.3, FY - 1.15, 0.2), (-0.3, YC, 0.12), 30, ['wombat', 'joey'], 'wombat'),             # low behind: the joey asleep in the pouch
    (22.7, 31.4, (ROOMX - 0.15, FY - 1.85, -0.35), (ROOMX - 0.05, YC, -0.62), 26, ['wombat'], None),       # C: digging the tunnel
    (31.6, 37.1, (ROOMX - 0.5, FY - 1.35, -0.52), (ROOMX - 0.25, YC, -0.68), 28, ['wombat', 'joey'], None),  # the backwards pouch, clods fly past
    (37.1, 44.4, (0.1, FY - 3.0, 0.15), (0.0, YC, -0.22), 24, ['wombat', 'dingo'], None),     # D: it comes in, she plugs the hole
    (44.4, 55.5, (0.0, FY - 2.3, -0.1), (0.0, YC, -0.3), 24, ['wombat', 'dingo'], None),   # the bites skid off
    (55.5, 64.4, (0.25, FY - 2.4, -0.05), (0.25, YC, -0.28), 24, ['wombat', 'dingo'], None),      # nose over her back
    (64.4, 70.5, (0.35, FY - 2.1, -0.12), (0.35, YC, -0.3), 24, ['wombat', 'dingo'], None),           # twerk, shove, squash
    (70.5, 76.4, (-0.5, FY - 2.9, 0.55), (-0.6, YC, -0.1), 24, ['dingo', 'wombat'], None),               # it wrenches free, lies down to wait
    (76.4, 79.8, (0.1, FY - 2.2, -0.2), (0.1, YC, -0.6), 24, ['wombat'], 'wombat'),                        # E: she goes to bed: two weeks to digest
    (79.8, 83.3, (-1.3, FY - 2.3, 0.45), (-1.5, YC + 0.5, 0.05), 26, ['dingo'], None),                  # it waits outside                 # E: she sleeps, it waits (night)
    (83.3, 86.6, (-2.6, FY - 3.2, 0.8), (-2.9, YC + 0.6, 0.1), 24, ['dingo'], None),                       # dawn: it leaves
    (86.6, DUR, (0.9, FY - 2.4, 0.7), (0.45, YC, 0.2), 24, ['wombat'], 'wombat')]                         # F: = shot 1 (the loop)
# ONE continuous camera, ported from the approved beaver camera (beaver-v3/src/film_anim.py): a moving shot for every
# narration line (~2 s), each pushing in with a sideways drift, 0.42 s glides with a lift arc between lines, and a quick
# tilt up to the sky (and back down) wherever the story jumps (rig teleports) or the time of day changes. No cuts.
# Each line orbits to a new angle/height and frames its subjects at ~45% of the frame width, following them as they move.
RIGS = {'wombat': wom, 'dingo': din}
WL = json.load(open(os.path.join(HERE, 'audio', 'words_locked.json')))
PH = []; t0_ = None
for x in WL:
    if t0_ is None: t0_ = x['s']
    if x['w'][-1] in '.?!,;:': PH.append(t0_); t0_ = None
SKYT = sorted(CUTS + [76.2, 83.3])                       # story jumps + dusk->night + night->dawn
SKYW = 0.65                                              # tilt up 0.4 s, hold 0.5 s on the sky, tilt down 0.4 s (beaver holds 0.5-0.9 s; critic g5 r1)
starts = [0.0]
for ph in PH:
    if any(starts[-1] < c <= ph for c in SKYT): starts.append(min(c for c in SKYT if starts[-1] < c <= ph)); continue
    if ph - starts[-1] >= 1.4 and DUR - ph >= 1.2: starts.append(ph)
for c in SKYT:
    if c not in starts: starts.append(c)
starts = sorted(set(round(x, 3) for x in starts)); SUB = [(t, starts[i + 1] if i + 1 < len(starts) else DUR) for i, t in enumerate(starts)]
def focus_at(t):
    h = [hh for hh in SHOTS if hh[0] <= t < hh[1]] or [SHOTS[-1]]
    return [('wombat' if f == 'joey' else f) for f in h[0][5]]
# per-frame body centres, smoothed with a centred window inside each story segment (no lag, no smear across a teleport)
SEG = [0.0] + CUTS + [DUR + 1]
RAW = {k: {} for k in RIGS}
for fr in range(1, NF + 1, 2):
    sc.frame_set(fr)
    for k, rig in RIGS.items(): RAW[k][fr] = rig.matrix_world.translation.copy()
def raw(k, fr):
    a_ = fr if fr % 2 else fr - 1; b_ = min(a_ + 2, max(RAW[k])); v0 = RAW[k][a_]; v1 = RAW[k].get(b_, v0)
    return v0.lerp(v1, 0.5) if fr % 2 == 0 else v0.copy()
def seg_of(t): return max(i for i, c in enumerate(SEG) if c <= t + 1e-6)
SMW = 24                                                 # +-0.4 s
CEN = {}
def cen(k, fr):
    if (k, fr) in CEN: return CEN[(k, fr)]
    sg = seg_of((fr - 1) / FPS); acc = Vector(); n = 0
    for d in range(-SMW, SMW + 1, 4):
        f2 = min(max(1, fr + d), NF)
        if seg_of((f2 - 1) / FPS) != sg: continue
        acc += raw(k, f2); n += 1
    v = acc / max(n, 1); CEN[(k, fr)] = v; return v
HT = {'wombat': 0.2, 'dingo': 0.33}                      # body-centre height above the root
ANG = [(-22, 38), (20, 16), (-4, 55), (32, 28), (6, 12), (-30, 44), (14, 24), (-12, 62)]  # (orbit, height): high 3/4 and near top-down mixed in (critic g5 r1)
OVR = {}                                                  # per-line angle overrides by start time
for t in starts:
    if 2.0 < t < 4.6 or 15.0 < t < 19.0: OVR[t] = (68, 18)   # ahead of her, looking back down the line at the dingo behind
POSE = []
for i, (ta, tb) in enumerate(SUB):
    foc = focus_at((ta + tb) / 2); fm = F((ta + tb) / 2)
    pts = [cen(k, fm) for k in foc]
    az, el = OVR.get(ta, ANG[i % len(ANG)])
    perp = lambda ps: (max(p.x for p in ps) - min(p.x for p in ps)) * abs(math.cos(math.radians(az)))   # width across the view
    if len(pts) > 1 and perp(pts) > 2.5: foc = foc[:1]; pts = pts[:1]
    under = sum(p.z for p in pts) / len(pts) < -0.12
    if under: el = (4, 18, 28, 10)[i % 4]; az = (-24, 18, -8, 26)[i % 4]     # inside the cutaway: in front of the cut face, some from above
    frac = (0.42, 0.36, 0.5)[i % 3]                                            # hero (~0.75 m) at 36-50% of the width, varied line to line
    dist = max(1.3, min(5.0, max(0.75 / (frac * 0.675), (perp(pts) + 0.75) / (0.9 * 0.675))))
    d = Vector((math.sin(math.radians(az)), -math.cos(math.radians(az)), math.tan(math.radians(el)))).normalized() * dist
    POSE.append(dict(foc=foc, d=d, dist=dist, side=(1 if i % 2 else -1)))
if True:                                                 # the loop: the last line ends exactly on the first frame's view
    POSE[-1] = dict(POSE[0]); POSE[-1]['rev'] = True
def sm_(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cpose(i, fr):
    ta, tb = SUB[i]; P_ = POSE[i]; t = (fr - 1) / FPS
    tg = sum((cen(k, fr) + Vector((0, 0, HT[k])) for k in P_['foc']), Vector()) / len(P_['foc'])
    k_ = sm_((t - ta) / max(0.1, tb - ta))
    if P_.get('rev'): k_ = 1 - k_
    d = P_['d']; side = Vector((-d.y, d.x, 0)).normalized() * P_['dist'] * 0.035 * P_['side']
    return tg + d * (1 - 0.12 * k_) + side * k_, tg + side * 0.5 * k_
def sky_pose(i, fr):                                     # beaver skycam: tilt up out of line i-1, hold on the sky, tilt down into line i
    c = SUB[i][0]; t = (fr - 1) / FPS; a0, a1, a2, a3 = c - SKYW, c - SKYW / 3, c + SKYW / 3, c + SKYW
    loc = cpose(i - 1, F(a1))[0].lerp(cpose(i, F(a2))[0], 0.5) + Vector((0, -0.4, 0.6)); skyt = loc + Vector((0.0, 14.0, 9.0))
    if t < a1: w = sm_((t - a0) / (a1 - a0)); c0, t0 = cpose(i - 1, fr); return c0.lerp(loc, w), t0.lerp(skyt, w)
    if t <= a2: return loc + Vector((0, 0, 0.05 * (t - a1))), skyt
    w = sm_((t - a2) / (a3 - a2)); c1, t1 = cpose(i, fr); return loc.lerp(c1, w), skyt.lerp(t1, w)
# EXPLAINING PUSH-INS (Zack D / bru3D, refs_study.md): on the word that names a part, the camera is already on it,
# the part filling about half the width; the push starts ~0.5 s before the word, holds while it is explained, eases out.
# (word time, hold until, rig, bone, up, size in m). Only where a line explains a part or a problem.
PUSH = [(20.88, 21.8, [(joy, 'chest')], 0.0, 0.42, None),          # "her pup asleep in her pouch" (x-ray; out before the 22.7 s sky tilt)
        (25.08, 26.9, [(wom, 'fhL')], 0.0, 0.5, Vector((0.3, -1.0, 0.55))),   # "claws that rip through clay and roots": from the cut face, above the lip, down onto the claws
        (33.12, 34.9, [(joy, 'head')], 0.0, 0.5, None),            # "her pouch even opens backwards" (x-ray)
        # aadi 2026-12-03: before the bite her butt goes cheeky with a shine, then the camera to the dingo's face, happy and drooling
        (43.7, 44.25, [(wom, 'hips')], 0.0, 0.55, Vector((-1.0, -0.9, 0.25))),      # the cheeky butt + shine (from behind her, the dingo's side)
        (44.85, 45.6, [(din, 'head')], 0.0, 0.36, Vector((0.4, -1.0, -0.14))),      # the dingo's face: happy, drooling
        (48.4, 52.6, [(wom, 'hips')], 0.0, 0.62, None),            # "a plate of hard cartilage, wrapped in skin so thick" (x-ray)
        (54.64, 55.5, [(wom, 'tail2')], 0.0, 0.42, Vector((-0.6, -1.0, 0.3))),          # "barely a tail to grab"
        (59.26, 61.3, [(din, 'head')], 0.0, 0.62, None),           # "pushes its nose in, over her back. Big mistake" (danger rings)
        # aadi 2026-12-03: the twerk from BEHIND the dingo: her rump bouncing its head into the burrow walls, then the squash
        (64.75, 70.2, [(din, 'head'), (wom, 'hips')], 0.0, 1.15, Vector((-1.0, -0.85, 0.2))),
        (72.6, 74.6, [(din, 'head')], 0.12, 0.6, Vector((0.5, -1.0, 0.3))),        # stars circling its head after it frees itself
        (77.88, 80.9, [(wom, 'hips')], 0.0, 0.7, None)]            # "her gut takes up to two weeks to digest" (x-ray)
PIN, POUT = 0.5, 0.45
PP = []
for tw, th, pts, up, size, dvo in PUSH:
    d_ = {}
    for fr in range(F(tw - PIN - 0.1), F(th + POUT + 0.1) + 1, 2):
        sc.frame_set(fr); acc = Vector()
        for rig, bone in pts: pb = rig.pose.bones[bone]; acc += rig.matrix_world @ ((pb.head + pb.tail) / 2)
        d_[fr] = acc / len(pts) + Vector((0, 0, up))
    PP.append((tw, th, d_, size / (0.55 * 0.675), dvo))
def push_at(fr, c, tg):                                   # active push windows blend in order (one can hand over to the next)
    t = (fr - 1) / FPS
    for tw, th, d_, dist, dvo in PP:
        if not (tw - PIN <= t <= th + POUT): continue
        w = sm_((t - (tw - PIN)) / PIN) if t < tw else (sm_((th + POUT - t) / POUT) if t > th else 1.0)
        a_ = fr if fr in d_ else fr - 1; a_ = min(max(a_, min(d_)), max(d_)); p = d_[a_]
        dv = dvo.normalized() if dvo else (c - tg).normalized(); cl = p + dv * dist
        c, tg = c.lerp(cl, w), tg.lerp(p, w)
    return c, tg
GL = 0.42; GLIDES = []
for i in range(1, len(SUB)):
    if SUB[i][0] not in SKYT: GLIDES.append((SUB[i][0], GL, 1.0))
GLT = {g_[0] for g_ in GLIDES}
prev_e = None; si = 0
cd.lens = 30
for fr in range(1, NF + 1):
    t = (fr - 1) / FPS
    while si + 1 < len(SUB) and t >= SUB[si + 1][0] - 1e-6: si += 1
    c, tg = cpose(si, fr); done = False
    for j in (si, si + 1):
        if 0 < j < len(SUB) and SUB[j][0] in SKYT and abs(t - SUB[j][0]) <= SKYW: c, tg = sky_pose(j, fr); done = True
    if not done:
        if si + 1 < len(SUB) and SUB[si + 1][0] in GLT and t > SUB[si + 1][0] - GL:
            b_ = SUB[si + 1][0]; w = sm_((t - (b_ - GL)) / (2 * GL)); c2, t2 = cpose(si + 1, fr)
            c = c.lerp(c2, w) + Vector((0, 0, 0.12 * (c - c2).length * math.sin(math.pi * w))); tg = tg.lerp(t2, w)
        if si > 0 and SUB[si][0] in GLT and t < SUB[si][0] + GL:
            b_ = SUB[si][0]; w = sm_((t - (b_ - GL)) / (2 * GL)); c0, t0 = cpose(si - 1, fr)
            c = c0.lerp(c, w) + Vector((0, 0, 0.12 * (c - c0).length * math.sin(math.pi * w))); tg = t0.lerp(tg, w)
    c, tg = push_at(fr, c, tg)
    cam.location = c; q = (tg - c).to_track_quat('-Z', 'Y')
    e = q.to_euler('XYZ', prev_e) if prev_e else q.to_euler('XYZ'); cam.rotation_euler = e; prev_e = e.copy()
    cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_euler', frame=fr)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
print('CAMERA one continuous camera:', len(SUB), 'lines,', len(GLIDES), 'glides, sky tilts at', SKYT, flush=True)
sc.frame_start, sc.frame_end = 1, NF
for bt in BEATS:
    mid = (bt['f0'] + bt['f1']) / 2 / FPS
    h = [hh for hh in SHOTS if hh[0] <= mid <= hh[1]]
    bt['subject'] = bool(h) and bt['actor'] in h[0][5]
sc['beats'] = json.dumps(BEATS)
for o in bpy.data.objects:                           # rig teleports (JUMP) and visibility: step, never blend
    a_ = o.animation_data
    if a_ and a_.action:
        for fc in a_.action.fcurves:
            if fc.data_path in ('hide_render', 'hide_viewport'):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ------------------------------------------------------------------------------------------------ labels and bubbles (pixel positions for post)
def px(v, t):
    sc.frame_set(F(t)); c = world_to_camera_view(sc, cam, Vector(v)); return [round(c.x * 1080), round((1 - c.y) * 1920)]
def lab(t, dur, text, v, kind='label', v2=None):
    return dict(t=t, dur=dur, text=text, xy=px(v, t + 0.2), kind=kind)
def sign(t, dur, text, getv, kind='sign', col=None, getv2=None):    # bru3D sign that rides on its object: pixel track every 0.1 s
    xs = []
    for k in range(int(dur * 10) + 2):
        tt = t + k * 0.1; xs.append([round(tt, 2)] + px(getv(tt), tt) + (px(getv2(tt), tt) if getv2 else []))
    return dict(t=t, dur=dur, text=text, xy=xs[0][1:3], track=xs, kind=kind, col=col)
rump = lambda t: at(wom, 'hips', t) + Vector((-0.3, 0, 0.05))
def tun_top(t): v = at(wom, 'chest', t); return Vector((v.x, v.y, TF(v.x) + 2 * S.R))
def tun_bot(t): v = at(wom, 'chest', t); return Vector((v.x, v.y, TF(v.x)))
# bru3D signs instead of boxed text (refs_study.md): floating numbers, red cross, green tick, danger rings, a filling bar
LABELS = [sign(11.62, 3.0, '40 km/h', lambda t: at(wom, 'chest', t, 0.3), col='yellow'),
          sign(16.66, 2.6, '60 km/h', lambda t: at(din, 'chest', t, 0.35), col='red'),
          sign(28.76, 2.4, '', tun_top, 'measure', getv2=tun_bot),          # "exactly as wide as her body": arrows roof to floor, then a tick
          sign(29.5, 1.6, '', lambda t: at(wom, 'chest', t, 0.32), 'tick'),
          sign(43.75, 0.85, '', lambda t: at(wom, 'hips', t) + Vector((-0.22, -0.05, 0.08)), 'sparkle'),   # the cheeky butt shine (aadi)
          lab(46.2, 1.0, 'BONK!', rump(46.3), 'bubble'), lab(47.3, 1.2, '?!', at(din, 'head', 47.7, 0.15), 'bubble'),
          sign(54.64, 1.0, '', lambda t: at(wom, 'tail2', t, 0.05), 'cross'),   # "barely a tail to grab"
          sign(59.26, 2.2, '', lambda t: at(din, 'head', t, 0.0), 'danger'),    # its nose over her back: red rings + "!"
          lab(65.15, 0.55, 'BONK!', at(din, 'head', 65.3, 0.12), 'bubble'), lab(66.3, 0.55, 'BONK!', at(din, 'head', 66.45, 0.12), 'bubble'),   # head into the walls
          lab(67.7, 1.6, 'SQUISH!', at(din, 'head', 67.9, 0.1), 'bubble'),
          dict(t=79.0, dur=2.6, text='2 weeks', xy=[540, 330], kind='bar', fill=(79.18, 80.06)),   # a duration bar filling on "two weeks"
          lab(81.25, 0.65, 'TICK... TOCK...', at(din, 'head', 81.5, 0.35), 'bubble'),
          lab(81.95, 0.65, 'GRRRMBL', at(din, 'chest', 82.1, 0.0), 'bubble')]
BOARD = [0.3, 2.5, 4.4, 6.0, 8.0, 11.5, 16.0, 20.5, 25.0, 28.6, 33.5, 38.5, 42.5, 46.3, 49.0, 53.8, 58.5, 62.5, 65.5, 68.2, 71.5, 74.0, 77.0, 80.5, 84.5, 87.5, 89.5]
json.dump(dict(fps=FPS, nf=NF, glides=[list(g_) for g_ in GLIDES], labels=LABELS, board=[F(t) for t in BOARD], cuts=CUTS,
               shots=[dict(t0=h[0], t1=h[1], focus=h[5], track=h[6]) for h in SHOTS]), open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)

key_outlines(range(1, NF + 1, 6), px=3.6)
# look.smooth()   # off: the bodies are already dense blob meshes (no facets); subdividing them ran the renderer out of memory
sc.frame_set(1)
p = os.path.join(OUT, 'film.blend'); bpy.ops.wm.save_as_mainfile(filepath=p)
print('SAVED', p, 'frames', NF, '%.1f s' % (time.time() - T0)); print('FILM BUILD DONE', flush=True)
