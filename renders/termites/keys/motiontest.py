# Termite film, gate 3: motion test of the hardest moves, on the real VO (film 38.4-56.4 s), one continuous camera.
#   A  0.0-6.4  outside: the aardvark walks up, rips the wall with its front claws (debris flies), snout in, tongue in;
#               the camera pushes in on the claws, then follows the tongue into the dark gash
#   B  6.4-13.9 inside (termite scale): the tongue slides in through the breach, workers flee; soldiers bang their heads
#               (alarm), charge the hole and bite; the tongue pulls back out
#   C 13.9-18.0 workers walk in with mud bricks in their jaws, rear up, feel the rim with their feelers and press the
#               bricks on: the hole closes from the bottom up
#   blender -b --factory-startup --python motiontest.py -- OUT.blend
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTB = argv[0] if argv else os.path.join(HERE, 'motiontest.blend')
bpy.ops.wm.read_factory_settings(use_empty=True)
import world as Wd
from world import *
from mathutils import Vector, Euler
from motion import apply
FPS = 30; T0 = 38.4; DUR = 18.0
def F(t): return int(round(t * FPS)) + 1
sc, SUN = Wd.scene_setup(8, (1080, 1920)); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, F(DUR)
TRIPOD = {'FL': 0.0, 'MR': 0.0, 'HL': 0.0, 'FR': 0.5, 'ML': 0.5, 'HR': 0.5}
def bug_apply(rig, action, t0, t1, **kw):
    """insect locomotion: alternating tripod gait (front+hind of one side with the middle of the other)"""
    keep = dict(motion.PHASES); motion.PHASES['walk'] = TRIPOD; motion.PHASES['trot'] = TRIPOD
    try: apply(rig, action, (F(t0), F(t1) - 1), **kw)
    finally: motion.PHASES.clear(); motion.PHASES.update(keep)
def keyrest(rig, t):
    """hold the rig's current pose/feet at t (so later actions blend from here)"""
    f = F(t); M = motion.info(rig)
    rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
    for pb in rig.pose.bones: pb.keyframe_insert('rotation_euler', frame=f)
    for o in M['ikobj'].values(): o.keyframe_insert('location', frame=f)
def keybone(rig, bone, t, deg):
    M = motion.info(rig); pb = rig.pose.bones[bone]
    pb.rotation_euler.x = math.radians(deg) * M['pitch'].get(bone, 1) + M['ikbend'].get(bone, 0.0); pb.keyframe_insert('rotation_euler', frame=F(t))
def keyfoot(rig, leg, t, p):
    o = motion.info(rig)['ikobj'][leg]; o.location = Vector(p); o.keyframe_insert('location', frame=F(t))
def vis_window(objs, t0, t1):
    for o in objs:
        common.vis(o, 1, False); common.vis(o, F(t0), True)
        if t1 is not None: common.vis(o, F(t1), False)

# ================================================================ A: outside (metres)
CO, MO = build_outside(name='outside')
AV = cast.aardvark('aardvark', col=CO); look.pass2(bodies=('aardvark_body',))
cols = mound._cols(5.5, 3); th = math.radians(-35)
r_at = lambda z, a=th: mound._rfull(a, z, 5.5, cols, 1.0, 3)
n = Vector((math.cos(th), math.sin(th), 0)); tv = Vector((-n.y, n.x, 0))
# she stands at an angle to the wall (body ~60 deg off the wall normal): her long snout runs along the wall and her near
# front foot can reach it (straight on, the snout would hit the wall long before the claws do)
PHI = math.radians(58)
HEAD = math.atan2(-n.y, -n.x) - PHI                     # facing the wall, turned so the wall is on her LEFT (near foot = FL)
fwd = Vector((math.cos(HEAD), math.sin(HEAD), 0))
D = 0.6
STAND = n * (r_at(0.4) + D)
start = STAND - fwd * 3.6 + n * 1.2
set_rest(AV, tuple(start), HEAD)
apply(AV, 'walk', (F(0.0), F(2.6) - 1), path=[tuple(STAND - fwd * 1.2), tuple(STAND)])
apply(AV, 'idle_breathe', (F(2.6), F(2.85) - 1))
keyrest(AV, 2.85)
def wall_point(p, z):
    """the wall surface point at height z on the line from the mound axis through p"""
    a = math.atan2(p.y, p.x); r = mound._rfull(a, max(z, 0.02), 5.5, cols, 1.0, 3)
    return Vector((r * math.cos(a), r * math.sin(a), z))
GASH = None
deb = []; rnd = random.Random(3)
sc.frame_set(F(2.85)); R = Euler((0, 0, AV.rotation_euler.z)).to_matrix(); M_ = motion.info(AV)
for i in range(4):
    leg = 'FL' if i != 2 else 'FR'; t = 2.95 + i * 0.5
    rest = AV.matrix_world.translation + R @ (Vector(M_['legs'][leg]) * AV.scale[0]); rest.z = 0.03
    sh = AV.matrix_world.translation + R @ (Vector((0.25, 0.12 if leg == 'FL' else -0.12, 0.44)) * AV.scale[0])
    def reach(z):
        w = wall_point(sh, z); w = w + (sh - w).normalized() * 0.03 * 0 ; v = w - sh
        if v.length > 0.4: w = sh + v.normalized() * 0.4
        return w
    hi, lo = reach(0.42), reach(0.12)
    keyfoot(AV, leg, t, tuple(rest))
    keyfoot(AV, leg, t + 0.16, tuple(sh + (hi - sh) * 0.6 + Vector((0, 0, 0.12))))
    keyfoot(AV, leg, t + 0.24, tuple(hi))
    keyfoot(AV, leg, t + 0.4, tuple(lo))
    keyfoot(AV, leg, t + 0.5, tuple(rest))
    if GASH is None: GASH = wall_point(sh, 0.3); GASH0 = GASH.copy()
    for j in range(5):                                       # clods fly out of the wall on each strike
        c = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.03 + 0.01 * (j % 3),) * 3, common.toon('clodm', '#b8552c'), subdivisions=2, col=CO)
        common.outline(c, 0.004); deb.append(c)
        v = (sh - hi).normalized() * rnd.uniform(1.0, 1.8) + tv * rnd.uniform(-0.8, 0.8) + Vector((0, 0, rnd.uniform(1.4, 2.4)))
        p0 = hi + (sh - hi).normalized() * 0.05; t1 = t + 0.24
        c.location = (0, 0, -5); c.keyframe_insert('location', frame=F(t1) - 1)
        for q in range(0, 9):
            dt = q * 0.06; p = p0 + v * dt + Vector((0, 0, -4.9 * dt * dt))
            if p.z < 0.02: p.z = 0.02
            c.location = p; c.keyframe_insert('location', frame=F(t1 + dt))
for bn, dg in (('chest', -10), ('neck', -4), ('head', 8)):
    keybone(AV, bn, 2.85, 0); keybone(AV, bn, 3.1, dg); keybone(AV, bn, 4.9, dg)
# snout to the gash: the neck turns toward the wall and dips; the gash is where the claws dug
sc.frame_set(F(4.9))
for bn, dg in (('chest', -4), ('neck', 14), ('head', 16)): keybone(AV, bn, 5.4, dg); keybone(AV, bn, 6.4, dg)
for bn, yw in (('neck', 0), ('head', 0)):
    pb = AV.pose.bones[bn]; pb.rotation_euler.z = 0; pb.keyframe_insert('rotation_euler', index=2, frame=F(4.9))
    pb.rotation_euler.z = math.radians(32 if bn == 'neck' else 22); pb.keyframe_insert('rotation_euler', index=2, frame=F(5.6))
sc.frame_set(F(5.9)); nose = AV.matrix_world @ AV.pose.bones['head'].tail
GASH = wall_point(nose, max(0.12, nose.z)); GN = Vector((GASH.x, GASH.y, 0)).normalized()
gash = disc('gash', tuple(GASH + GN * 0.01), 0.17, '#2a120a', CO, normal=tuple(GN), rx=0.2)
gash.scale = (0.2, 0.2, 1); gash.keyframe_insert('scale', frame=F(2.9)); gash.scale = (1, 1, 1); gash.keyframe_insert('scale', frame=F(4.8))
set_expression(AV, 'determined', frame=F(0)); set_expression(AV, 'happy', frame=F(5.6))
for o in list(CO.objects):                                # no groove ink line across the gash
    if '_gr' in o.name and o.type == 'MESH':
        if min((o.matrix_world @ v.co - GASH).length for v in list(o.data.vertices)[::3]) < 0.45: bpy.data.objects.remove(o)

# ================================================================ B/C: inside the wall (termite units)
CW, BX, BHZ, BHR = build_wall()
Xw = SETX['wall']
TPATH = [(BX + 0.0, 5.2, BHZ + 0.1), (BX + 0.0, 2.0, BHZ - 0.1), (BX - 0.3, 0.9, 0.45), (BX - 0.9, 0.1, 0.24), (BX - 1.7, -0.7, 0.22), (BX - 2.4, -0.8, 0.22), (BX - 3.1, -1.25, 0.24), (BX - 3.8, -1.1, 0.24)]
L = 9.0
TG, TP = slide_tongue('tongue', TPATH, L, CW, r=0.2)
plen = sum((Vector(a) - Vector(b)).length for a, b in zip(TPATH[:-1], TPATH[1:]))
def tongue_at(t, out):   # out: how far the tip has come along the path (0 = tip at the outside card)
    TG.location = (-L + out, 0, 0); TG.keyframe_insert('location', frame=F(t))
TOUT = 3.25 + plen - 3.25 - 0.4
tongue_at(6.2, 0.0); tongue_at(7.6, TOUT * 0.92); tongue_at(8.2, TOUT); tongue_at(12.0, TOUT); tongue_at(12.25, TOUT - 0.35); tongue_at(13.6, 0.0)
for fc in TG.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
# workers near the hole flee when the tongue comes in
FLEE = []
for k, (x, y, hd, to) in enumerate(((-1.4, -0.3, 200, (-4.6, 0.4)), (-2.2, -0.9, 230, (-5.6, -1.9)), (-0.6, -1.4, 250, (-1.6, -4.0)))):
    w = cast.termite('worker', 'fw%d' % k, col=CW); set_rest(w, (BX + x, y, 0.0), math.radians(hd)); FLEE.append(w)
    bug_apply(w, 'idle_breathe', 0.0, 7.0); bug_apply(w, 'trot', 7.0, 9.4, path=[(BX + to[0], to[1], 0.0)])
    set_expression(w, 'calm', frame=1); set_expression(w, 'scared', frame=F(7.0))
# soldiers: bang heads (alarm) 8.1-10.5, charge 10.6-11.9, bite and hold 11.9-12.3, back off as it retracts
SOL = []
SDEF = [((-3.9, -2.6, 50), (BX - 2.4, -1.25)), ((-4.8, -1.4, 20), (BX - 3.3, -1.55)), ((-2.6, -3.3, 80), (BX - 1.6, -0.95)), ((-5.6, -2.8, 35), (BX - 3.9, -1.7))]
for k, ((x, y, hd), tgt) in enumerate(SDEF):
    s = cast.termite('soldier', 'ms%d' % k, col=CW); set_rest(s, (BX + x, y, 0.0), math.radians(hd)); SOL.append(s)
    bug_apply(s, 'idle_breathe', 0.0, 8.1)
    keyrest(s, 8.1)
    for q in range(int(2.4 * 12)):                     # head-banging: fast nods (~6 per second), slight phase per soldier
        t = 8.1 + q / 12.0; keybone(s, 'head', t, 22 if (q + k) % 2 else -4); keybone(s, 'chest', t, 6 if (q + k) % 2 else 0)
    keyrest(s, 10.55)
    tp = Vector((tgt[0], tgt[1], 0)); here = s.location.copy(); d = (tp - here); stop = here + d * (1 - 0.32 / max(d.length, 1e-3))
    bug_apply(s, 'trot', 10.6, 11.9, path=[tuple(stop)], head=math.atan2(d.y, d.x))
    keyrest(s, 11.9)
    for q, (t, j) in enumerate(((11.9, -20), (12.0, 10), (12.3, 10), (12.6, -10), (13.0, 0))): keybone(s, 'jaw', t, j)
    bug_apply(s, 'idle_breathe', 13.0, DUR + 0.1)
    set_expression(s, 'determined', frame=1)
# C: workers bring bricks and press them into the hole; pellets fill the hole from the bottom up
BW = []
pell = []; rnd = random.Random(11)
for row in range(13):
    z = 0.07 + row * 0.15
    half = math.sqrt(max(0.0, BHR ** 2 - (z - BHZ) ** 2))
    for i in range(int(2 * half / 0.15) + 1):
        x = BX - half + 0.07 + i * 0.15 + (0.075 if row % 2 else 0)
        if abs(x - BX) > half - 0.02: continue
        pell.append(((x, 1.62 + rnd.uniform(-0.02, 0.02), z), row))
PM = common.toon('plugm', '#7c3a1c')
plug = []
for k, (p, row) in enumerate(pell):
    o = common.prim('uv_sphere', 'plug%d' % k, p, (0.11, 0.1, 0.1), PM, segments=12, ring_count=8, col=CW); common.outline(o, 0.008); plug.append((o, row))
t_fill0, t_fill1 = 15.2, 17.9
for k, (o, row) in enumerate(plug):
    tt = t_fill0 + (t_fill1 - t_fill0) * (row + rnd.random() * 0.8) / 13.0
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(tt))
    o.scale = (0.11, 0.1, 0.1); o.keyframe_insert('scale', frame=F(tt + 0.12))
for k, (x0, y0, xs) in enumerate(((-6.5, -2.4, -0.55), (-7.4, -1.6, 0.05), (-6.0, -3.2, 0.6))):
    w = cast.termite('worker', 'bw%d' % k, col=CW); set_rest(w, (BX + x0, y0, 0.0), math.radians(20)); BW.append(w)
    br = common.prim('uv_sphere', 'cbrick%d' % k, (0, 0, 0), (0.075, 0.07, 0.06), PM, segments=16, ring_count=10, col=CW); common.outline(br, 0.006)
    attach(br, w, 'jaw', bone_tail(w, 'jaw'))
    bug_apply(w, 'idle_breathe', 0.0, 13.6)
    tgt = Vector((BX + xs, 1.3, 0.0)); bug_apply(w, 'walk', 13.6, 15.4 + 0.3 * k, path=[tuple(tgt)])
    keyrest(w, 15.4 + 0.3 * k)
    t = 15.4 + 0.3 * k
    for q, (dt, ch, hd_) in enumerate(((0.0, 0, 0), (0.3, -26, -6), (0.7, -26, 6), (1.0, -10, 0), (1.4, -26, -6), (1.8, -26, 6), (2.2, -10, 0))):
        keybone(w, 'chest', t + dt, ch); keybone(w, 'head', t + dt, hd_)
    for q in range(10):                            # feelers tap the rim
        tt = t + q * 0.2
        for an, sg in (('antL', 1), ('antR', -1)):
            pb = w.pose.bones[an]; pb.rotation_euler.x = math.radians(18 if (q + (sg > 0)) % 2 else -10); pb.keyframe_insert('rotation_euler', frame=F(tt))
    set_expression(w, 'determined', frame=1)
    common.vis(br, 1, True); common.vis(br, F(t + 0.7), False)      # the brick is pressed on (joins the plug)

# ================================================================ camera: one continuous move
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.005; cd.clip_end = 900; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def avmid(t):
    sc.frame_set(F(t)); return (AV.matrix_world @ AV.pose.bones['chest'].head)
def safe(p, clear=0.45):
    """keep a camera point outside the mound (radial push-out)"""
    p = Vector(p); a = math.atan2(p.y, p.x); r = mound._rfull(a, max(0.05, p.z), 5.5, cols, 1.0, 3) + clear
    q = Vector((p.x, p.y, 0))
    if q.length < r: q = q.normalized() * r
    return Vector((q.x, q.y, p.z))
right = fwd.cross(Vector((0, 0, 1)))            # her right side faces away from the wall
SH = []
for t in (0.0, 0.8, 1.6, 2.4):                   # walk-up: three-quarter front, from her right
    c = avmid(t); SH.append((t, safe(c + fwd * 1.9 + right * 1.7 + Vector((0, 0, 0.5))), c + fwd * 0.3 - Vector((0, 0, 0.15)), 30))
c = avmid(2.85); P = GASH0; mid_ = (c + P) / 2
SH += [(3.0, safe(P + fwd * 2.3 + n * 2.0 + Vector((0, 0, 0.6))), mid_ - Vector((0, 0, 0.2)), 30),       # in front of her, beside the wall: face + claws
       (4.8, safe(P + fwd * 1.8 + n * 1.6 + Vector((0, 0, 0.5))), mid_ + (P - mid_) * 0.35 - Vector((0, 0, 0.16)), 32),
       (5.7, safe(GASH + GN * 0.95 + fwd * 0.75 + Vector((0, 0, 0.25)), 0.3), GASH + GN * 0.1 - Vector((0, 0, 0.03)), 34),   # snout into the gash
       (6.35, GASH + GN * 0.06 + (fwd - n * fwd.dot(n)).normalized() * 0.09, GASH - GN * 0.4, 34)]                         # into the dark gash beside the snout
HB = Vector((BX, 2.0, BHZ))
TCUT = F(6.35) / FPS          # first inside frame = the frame right after the last gash key (no in-between frame: v001 frame 192 was a blank pop)
SH += [(TCUT, HB + Vector((0.0, -0.7, 0.15)), Vector((BX - 1.0, -2.4, 0.05)), 30),                             # out of the hole, inside
       (7.7, Vector((BX + 0.6, -3.2, 1.9)), Vector((BX - 1.4, -0.4, -0.1)), 30),                                # the tongue slides in, workers flee
       (9.6, Vector((BX - 2.7, -4.7, 0.95)), Vector((BX - 4.2, -2.3, -0.1)), 30),                              # soldiers banging heads
       (11.4, Vector((BX - 1.6, -4.1, 1.7)), Vector((BX - 2.8, -1.5, -0.2)), 30),                              # the charge
       (12.4, Vector((BX - 1.7, -3.2, 1.35)), Vector((BX - 2.5, -1.1, -0.15)), 32),                             # the bite
       (13.9, Vector((BX - 1.5, -3.3, 1.2)), Vector((BX - 1.0, 0.6, 0.2)), 28),                                # pull back: tongue gone, workers coming
       (16.0, Vector((BX - 0.4, -1.1, 0.75)), Vector((BX - 0.2, 1.3, -0.05)), 30),                               # bricks pressed on
       (DUR, Vector((BX - 0.3, -1.4, 0.9)), Vector((BX - 0.1, 1.4, 0.3)), 30)]
for t, loc, tgt, lens in SH:
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t)); cd.keyframe_insert('lens', frame=F(t))
def clear_grass(segs, r=0.4):
    import bmesh
    for o in [o for o in CO.objects if o.type == 'MESH' and 'drygrass' in o.data.name]:
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; kill = []
        for fa in bm.faces:
            c_ = mw @ fa.calc_center_median(); p = Vector((c_.x, c_.y))
            for a_, b_ in segs:
                dd = b_ - a_; u = max(0.0, min(1.0, (p - a_).dot(dd) / max(dd.length_squared, 1e-9)))
                if (a_ + dd * u - p).length < r: kill.append(fa); break
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
segs = [(Vector((l.x, l.y)), Vector((l.x, l.y)).lerp(Vector((tg.x, tg.y)), 0.9)) for (t, l, tg, ln) in SH if t < 6.3]
segs += [(Vector((start.x, start.y)), Vector((STAND.x, STAND.y)))]
clear_grass(segs)
# A -> B: hard pair of keys 1 frame apart (6.35 -> 6.4) through the dark hole: constant interpolation there
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        if abs(kp.co.x - F(6.35)) < 0.5: kp.interpolation = 'CONSTANT'
# sets: outside renders only in A, the wall world only in B/C; sky follows
WALLOBJ = list(CW.all_objects); OUTOBJ = list(CO.all_objects)
for o in OUTOBJ:
    common.vis(o, 1, True); common.vis(o, F(TCUT), False)
for o in WALLOBJ:
    common.vis(o, 1, False); common.vis(o, F(TCUT), True)
w_ = sc.world.node_tree
sky.set_state('savanna', frame=1); sky.set_state('savanna', frame=F(6.35)); sky.set_state('tunnel', frame=F(TCUT))
for fc in (w_.animation_data.action.fcurves if w_.animation_data and w_.animation_data.action else []):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
look.pass2(bodies=tuple(o.name for o in bpy.data.objects if o.name.endswith('_body')))
from lib3 import key_outlines
key_outlines(sorted(set(range(1, F(DUR) + 1, 2)) | {F(6.35), F(TCUT)}), px=2.6 * 1080 / 900)   # + both sides of the cut: odd-only keys made frame 192 a giant ink shell (inside sets keyed from 1500 m away)
from bpy_extras.object_utils import world_to_camera_view
A3, B3 = GASH + GN * 0.02 + Vector((0, 0, 0.3)), GASH + GN * 0.02 + Vector((0, 0, 0.3)) + (avmid(5.9) - GASH).normalized() * 0.3
proj = {}
for f in range(F(5.4), F(6.3) + 1):
    sc.frame_set(f); pa = world_to_camera_view(sc, cam, A3); pb_ = world_to_camera_view(sc, cam, B3)
    proj[f] = [[pa.x, 1 - pa.y], [pb_.x, 1 - pb_.y]]
json.dump(dict(T0=T0, DUR=DUR, fps=FPS, measure=dict(text='30 cm', frames=proj),
               signs=[dict(kind='bang', t0=8.5, t1=10.5, xy=[0.3, 0.38]), dict(kind='label', text='SOLDIER SQUAD', t0=12.7, t1=14.0, xy=[0.5, 0.2])]),
          open(os.path.splitext(OUTB)[0] + '_overlays.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUTB); print('MOTION BUILT', OUTB, flush=True)
