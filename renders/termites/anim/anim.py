# Termite film, gate 4: the full animatic on the locked VO (151.7 s), one continuous camera through every set.
# Built on the approved gate 3 sets/cast (keys/world.py) and the approved motion test (keys/motiontest.py).
#   blender -b --factory-startup --python anim.py -- OUT.blend
# Writes OUT.blend, OUT_overlays.json (captions/labels/signs projected per frame, grades, rain) and OUT_sfx.json.
# Set changes never cut: the camera dives into a dark tunnel hole (frame fully black on the swap frame) or tilts up to an
# open sky (frame only sky on the swap frame). Gate 3 weak spots fixed here: termites framed at 1/3-1/2 of the width,
# the tongue visibly comes in through the hole, the 30 cm mark runs along the tongue, bang lines track the soldiers'
# heads every frame, a giraffe for "taller than a giraffe", the 1-frame flash at the hole pass-through removed.
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); KEYS = os.path.normpath(os.path.join(HERE, '..', 'keys'))
for p in (KEYS, os.path.normpath(os.path.join(HERE, '..', 'src'))):
    if p not in sys.path: sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTB = argv[0] if argv else os.path.join(HERE, 'anim.blend')
RES = (540, 960)
for a in argv[1:]:
    if a.startswith('res='): RES = tuple(int(v) for v in a.split('=')[1].split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True)
import time; T_START = time.time()
import world as Wd
from world import *
from mathutils import Vector, Euler, Matrix
from motion import apply
from bpy_extras.object_utils import world_to_camera_view
import giraffe as GIR

FPS = 30; DUR = 151.7
def F(t): return int(round(t * FPS)) + 1
NF = F(DUR) - 1                      # frame NF+1 would be frame 1 again (loop)
sc, SUN = Wd.scene_setup(8, RES); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, NF
X = SETX
TRIPOD = {'FL': 0.0, 'MR': 0.0, 'HL': 0.0, 'FR': 0.5, 'ML': 0.5, 'HR': 0.5}
rnd = random.Random(42)

# ------------------------------------------------------------------ animation helpers (from the approved motion test)
def bug_apply(rig, action, t0, t1, **kw):
    keep = dict(motion.PHASES); motion.PHASES['walk'] = TRIPOD; motion.PHASES['trot'] = TRIPOD
    try: apply(rig, action, (F(t0), F(t1) - 1), **kw)
    finally: motion.PHASES.clear(); motion.PHASES.update(keep)
def keyrest(rig, t):
    f = F(t); M = motion.info(rig)
    rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
    for pb in rig.pose.bones: pb.keyframe_insert('rotation_euler', frame=f)
    for o in M['ikobj'].values(): o.keyframe_insert('location', frame=f)
def keybone(rig, bone, t, deg, yaw=None):
    M = motion.info(rig); pb = rig.pose.bones[bone]
    pb.rotation_euler.x = math.radians(deg) * M['pitch'].get(bone, 1) + M['ikbend'].get(bone, 0.0)
    if yaw is not None: pb.rotation_euler.z = math.radians(yaw)
    pb.keyframe_insert('rotation_euler', frame=F(t))
def keyfoot(rig, leg, t, p):
    o = motion.info(rig)['ikobj'][leg]; o.location = Vector(p); o.keyframe_insert('location', frame=F(t))
def rest_feet(rig, t, pos=None, head=None):
    """key every IK foot at its rest spot under the body (for a body placed by hand)"""
    M = motion.info(rig); pos = Vector(pos if pos is not None else rig.location); head = rig.rotation_euler.z if head is None else head
    R = Euler((0, 0, head)).to_matrix()
    for ln, rest in M['legs'].items():
        p = pos + R @ (Vector(rest) * M['s']); p.z = pos.z + rest[2] * M['s'] if pos.z > 0.01 else 0.0 + rest[2] * M['s']
        M['ikobj'][ln].location = p; M['ikobj'][ln].keyframe_insert('location', frame=F(t))
def place(rig, t, pos, head):
    rig.location = Vector(pos); rig.rotation_euler = (0, 0, head)
    rig.keyframe_insert('location', frame=F(t)); rig.keyframe_insert('rotation_euler', frame=F(t))
    rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
def expr(rig, name, t): set_expression(rig, name, frame=F(t))
def fam(rig): return [rig] + list(rig.children_recursive)
def show(objs, t0, t1=None):
    for o in objs:
        common.vis(o, 1, False); common.vis(o, F(t0), True)
        if t1 is not None: common.vis(o, F(t1), False)
def pop(o, t, s1, t_in=0.15, s0=0.0):
    """scale an object in from s0 to its size s1 at t"""
    o.scale = (s0,) * 3 if not isinstance(s0, tuple) else s0; o.keyframe_insert('scale', frame=max(1, F(t) - 1) if F(t) > 1 else 1)
    o.scale = s1; o.keyframe_insert('scale', frame=F(t + t_in))
def BLACK():
    if 'portal_black' in bpy.data.materials: return bpy.data.materials['portal_black']
    m = bpy.data.materials.new('portal_black'); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); e.inputs[1].default_value = 0.0
    m.node_tree.links.new(e.outputs[0], o.inputs[0]); m.use_backface_culling = False; return m
def hole(name, c, normal, r, col, rx=None):
    """a pitch-black tunnel mouth (the camera dives into these between sets)"""
    o = disc(name, c, r, '#000000', col, normal=normal, rx=rx, n=48); o.data.materials[0] = BLACK(); return o
def black_tube(name, a, b, r, col):
    """a black tunnel (open at a, closed at b)"""
    d = (Vector(b) - Vector(a)); L = d.length
    o = common.prim('cylinder', name, tuple((Vector(a) + Vector(b)) / 2), (r, r, L / 2), BLACK(), vertices=48, col=col)
    o.rotation_euler = d.normalized().to_track_quat('Z', 'Y').to_euler()
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(o.data); kill = [f for f in bm.faces if len(f.verts) > 4 and f.calc_center_median().z < 0]
    _bm.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free(); o['kind'] = 'set'; return o

def parent_keep(o, piv):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = piv
    o.matrix_parent_inverse = (Matrix.Translation(piv.location) @ Matrix.Diagonal((*piv.scale, 1.0))).inverted(); o.matrix_world = mw
SFX = []
def sfx(name, t, gain=0.6): SFX.append(dict(sfx=name, time=round(t, 3), gain=gain))
SIGNS = []        # 2D overlays: kind, t0, t1, anchors (world points / bones), text ...
def sign(kind, t0, t1, **kw): d = dict(kind=kind, t0=t0, t1=t1); d.update(kw); SIGNS.append(d); return d
GRADE = []        # post colour grades: (t0, t1, kind, fade)
RAIN = []

# ================================================================ build every set
print('T', round(__import__('time').time() - T_START, 1), 'build every set', flush=True)
CO, MO = build_outside(name='outside')
AV = cast.aardvark('aardvark', col=CO)
GF = GIR.giraffe('giraffe', col=CO)
CC = build_cut()
CF, FW = build_farm()
CR, Q, RW = build_royal()
CSu = build_surf()
CW, BX, BHZ, BHR = build_wall()
AV2 = cast.aardvark('aardvark2', col=CC)
look.pass2(bodies=('aardvark_body', 'aardvark2_body', 'giraffe_body'))
SETS = dict(outside=CO, cut=CC, farm=CF, royal=CR, surf=CSu, wall=CW)

# ================================================================ SEGMENTS: which set is on screen (swap frames are black or sky only)
print('T', round(__import__('time').time() - T_START, 1), 'SEGMENTS: which set is on screen (swap fram', flush=True)
SW = dict(surf_farm=4.40, farm_wall=23.93, wall_out=38.20, out_wall=44.87, wall_out2=55.67, out_cut=62.57, cut_out=80.57,
          out_royal=98.73, royal_cut=113.73, cut_royal=130.47, royal_cut2=139.57, cut_surf=146.10)
SEG = [(0.0, SW['surf_farm'], 'surf'), (SW['surf_farm'], SW['farm_wall'], 'farm'), (SW['farm_wall'], SW['wall_out'], 'wall'),
       (SW['wall_out'], SW['out_wall'], 'outside'), (SW['out_wall'], SW['wall_out2'], 'wall'), (SW['wall_out2'], SW['out_cut'], 'outside'),
       (SW['out_cut'], SW['cut_out'], 'cut'), (SW['cut_out'], SW['out_royal'], 'outside'), (SW['out_royal'], SW['royal_cut'], 'royal'),
       (SW['royal_cut'], SW['cut_royal'], 'cut'), (SW['cut_royal'], SW['royal_cut2'], 'royal'), (SW['royal_cut2'], SW['cut_surf'], 'cut'),
       (SW['cut_surf'], DUR + 1, 'surf')]
def set_at(t):
    for a, b, s in SEG:
        if a <= t < b: return s
    return 'surf'

# ================================================================ camera
print('T', round(__import__('time').time() - T_START, 1), 'camera', flush=True)
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.004; cd.clip_end = 160; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
CAMK = []        # (t, loc, tgt, lens, roll_up)
def CK(t, loc, tgt, lens=30, up=None): CAMK.append((t, Vector(loc), Vector(tgt), lens, up))
CAPY = 0.42
def FR(t, subj, S, az, el, lens=30):
    """subject at mid-width, 42% height (above the caption band), S units filling about half the width"""
    subj = Vector(subj); d = S * lens / 10.1
    loc = subj + Vector((math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el)))) * d
    drop = d * (0.5 - CAPY) * 36.0 / lens
    CK(t, loc, subj - Vector((0, 0, drop / max(0.3, math.cos(math.radians(el))))), lens)
def DIVE(t_in, c, normal, r):
    """push into a black hole: the frame is fully black from t_in on (camera at 0.45 r in front, looking straight in)"""
    n = Vector(normal).normalized(); CK(t_in, Vector(c) + n * r * 0.45, Vector(c) - n, 30)
def EMERGE(t_out, c, normal, r):
    n = Vector(normal).normalized(); CK(t_out, Vector(c) + n * r * 0.45, Vector(c) - n, 30)
def SKY(t, loc):
    CK(t, loc, Vector(loc) + Vector((0, 0.02, 10)), 30)

# ================================================================ A. SURF 0.0-4.4: the new queen digs a tiny hole (= the film's last frame)
print('T', round(__import__('time').time() - T_START, 1), 'A. SURF 0.0-4.4: the new queen digs a tiny ', flush=True)
Xs = X['surf']; NQ = queen_dig(CSu, Xs, 0.0)
HOLE_S = Vector((Xs + 0.62, 0.0, 0.0))
qh = bpy.data.objects['qhole']; qh.data.materials[0] = BLACK()           # the hole is pitch black (camera dives into it)
black_tube('surf_tube', HOLE_S + Vector((0, 0, 0.002)), HOLE_S - Vector((0, 0, 0.36)), 0.31, CSu)
def dig_pose(rig, t, k):
    """one dig stroke phase k (0..1): head down and forward, front feet scrape at the hole rim"""
    a = math.sin(2 * math.pi * k)
    keybone(rig, 'chest', t, 8 + 6 * a); keybone(rig, 'head', t, 28 + 10 * a); keybone(rig, 'jaw', t, 10 + 8 * max(0, a))
    for ln, sy in (('FL', 0.17), ('FR', -0.17)):
        ph = k + (0.5 if ln == 'FR' else 0.0)
        keyfoot(rig, ln, t, (Xs + 0.42 + 0.08 * math.cos(2 * math.pi * ph), sy, 0.01 + 0.04 * max(0.0, math.sin(2 * math.pi * ph))))
def dig_cycle(rig, t0, t1, tref):
    t = t0
    while t <= t1 + 1e-6:
        k = ((t - tref) / 0.5) % 1.0; dig_pose(rig, t, k); t += 0.125
place(NQ, 0.0, (Xs, 0.0, 0.0), 0.0); rest_feet(NQ, 0.0, (Xs, 0, 0), 0.0)
dig_cycle(NQ, 0.0, 2.9, 0.0)
expr(NQ, 'determined', 0.0)
# "she's already got a home": she steps into her hole's rim and settles (happy); the camera goes down the hole past her
keyrest(NQ, 3.0); expr(NQ, 'happy', 3.1)
for bn in ('chest', 'head', 'jaw'): keybone(NQ, bn, 3.3, 0)
bug_apply(NQ, 'walk', 3.0, 3.9, path=[(Xs - 0.35, 0.45, 0.0)])
bug_apply(NQ, 'idle_breathe', 3.9, 4.5)
crumbfly = []
for k in range(0):          # (v003b) flicked crumbs crossed the lens; removed                     # crumbs flicked out of the hole while she digs
    c = common.prim('ico_sphere', 'sflick%d' % k, (0, 0, -5), (0.03,) * 3, common.toon('flickm', '#a85f36'), subdivisions=2, col=CSu); common.outline(c, 0.004); crumbfly.append(c)
    for t0 in (0.3 + 0.45 * k, 149.7 + 0.3 * (k % 3) - DUR * 0):
        p0 = HOLE_S + Vector((0, 0, 0.05)); v = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0.8, 1.2)))
        c.location = (0, 0, -5); c.keyframe_insert('location', frame=max(1, F(t0) - 1))
        for q in range(7):
            dt = q * 0.05; p = p0 + v * dt + Vector((0, 0, -4.9 * dt * dt)); p.z = max(0.02, p.z); c.location = p; c.keyframe_insert('location', frame=F(t0 + dt))
        c.location = (0, 0, -5); c.keyframe_insert('location', frame=F(t0 + 0.4))
sfx('dig.mp3', 0.15, 0.5); sfx('dig.mp3', 1.3, 0.4)
sign('measure', 1.0, 2.9, text='1 cm', a=(Xs - 0.75, -0.6, 0.02), b=(Xs + 0.83, -0.6, 0.02))
sign('tick', 3.1, 4.2, at=(Xs - 0.3, 0.45, 0.9))
P0 = dict(subj=(Xs + 0.3, 0.0, 0.12), S=1.15, az=-50, el=22, lens=35)
FR(0.0, **P0)
FR(1.2, (Xs + 0.42, 0.0, 0.08), 0.95, -62, 26, 35)              # pushes in on "tiny hole"
FR(2.8, (Xs + 0.5, 0.0, 0.06), 0.9, -76, 34, 35)
FR(3.7, (Xs + 0.4, 0.2, 0.06), 1.0, -95, 50, 33)                # she settles on the rim: "home"
CK(4.05, HOLE_S + Vector((0, -0.05, 0.6)), HOLE_S, 30)          # straight down the hole
DIVE(SW['surf_farm'] - 1 / FPS, HOLE_S + Vector((0, 0, 0.004)), (0, 0, 1), 0.31)
sfx('whoosh.mp3', 4.1, 0.5)

# ================================================================ B. FARM 4.4-23.9 (termite units)
print('T', round(__import__('time').time() - T_START, 1), 'B. FARM 4.4-23.9 (termite units)', flush=True)
Xf = X['farm']
import bmesh
def punch(col, c, d, r):
    """delete set faces inside the cylinder (c, d, r) so a black tunnel shows through (no geometry across the tunnel)"""
    bpy.context.view_layer.update(); d = Vector(d).normalized(); c = Vector(c)
    for o in [o for o in col.all_objects if o.type == 'MESH' and o.get('kind') == 'set']:
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; kill = []
        for fa in bm.faces:
            p = mw @ fa.calc_center_median() - c; u = p.dot(d)
            if -0.5 < u < 3.0 and (p - d * u).length < r: kill.append(fa)
        if kill: bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data)
        bm.free()
def dome_z(cx, cy, R, H, x, y): return H * math.sqrt(max(0.0, 1 - ((x - cx) / R) ** 2 - ((y - cy) / (R * 0.75)) ** 2))
FIN = Vector((Xf - 6.0, -1.0, 0.0)); FIN.z = dome_z(Xf, 0.5, 11.0, 5.5, FIN.x, FIN.y) * 0.97 - 0.05
punch(CF, FIN, (0, 0, 1), 0.7); hole('farm_in', FIN, (0, 0, -1), 0.7, CF); black_tube('farm_in_t', FIN, FIN + Vector((0, 0, 1.5)), 0.7, CF)
FOUT = Vector((Xf + 2.0, -0.8, 0.0)); FOUT.z = dome_z(Xf, 0.5, 11.0, 5.5, FOUT.x, FOUT.y) * 0.97 - 0.05
punch(CF, FOUT, (0, 0, 1), 0.7); hole('farm_out', FOUT, (0, 0, -1), 0.7, CF); black_tube('farm_out_t', FOUT, FOUT + Vector((0, 0, 1.5)), 0.7, CF)
# eggs that hatch into blind nymphs (4.6-5.8)
EGG = []; BAB = []
for k, (x, y) in enumerate(((-6.6, -1.6), (-6.0, -1.9), (-5.4, -1.5), (-6.2, -1.1))):
    e = common.prim('uv_sphere', 'fegg%d' % k, (Xf + x, y, 0.12), (0.2, 0.13, 0.13), common.toon('eggm', '#f6f0dd'), segments=24, ring_count=12, col=CF)
    common.outline(e, 0.008); EGG.append(e)
    e.scale = (0.2, 0.13, 0.13); e.keyframe_insert('scale', frame=1); e.keyframe_insert('scale', frame=F(4.6 + 0.25 * k))
    e.scale = (0.26, 0.17, 0.17); e.keyframe_insert('scale', frame=F(4.68 + 0.25 * k)); e.scale = (0, 0, 0); e.keyframe_insert('scale', frame=F(4.75 + 0.25 * k))
    sfx('pop.mp3', 4.7 + 0.25 * k, 0.35)
    b = cast.termite('worker', 'fb%d' % k, col=CF); b.scale = (0.75,) * 3; BAB.append(b)
    place(b, 1.0, (Xf + x, y, 0.0), math.radians(200 + 35 * k)); rest_feet(b, 1.0)
    show(fam(b), 4.72 + 0.25 * k, None)
    expr(b, 'scared', 4.7)
    bug_apply(b, 'idle_breathe', 4.75 + 0.25 * k, 6.2)
# they walk to the dry grass (the only food) and can't eat it
straws = []
for k in range(9):
    x = Xf - 8.2 + rnd.uniform(-0.9, 0.9); y = rnd.uniform(-1.2, 0.4); a = rnd.uniform(0, math.pi); L = rnd.uniform(1.6, 2.4)
    p0 = Vector((x, y, 0.09 + 0.15 * (k % 3))); d = Vector((math.cos(a), math.sin(a), 0.02)) * L
    straws.append(straw('fstraw%d' % k, [p0, p0 + d * 0.5, p0 + d], CF, r=0.085, colhex=GC[k % 4]))
for k, b in enumerate(BAB):
    tgt = (Xf - 7.4 + 0.45 * k, -1.65 + 0.2 * (k % 2), 0.0)
    bug_apply(b, 'walk', 6.2, 7.6, path=[tgt]); bug_apply(b, 'idle_breathe', 7.6, 8.3)
    expr(b, 'sleepy', 7.4)
b0 = BAB[1]                                   # one nymph bites a stem, chews and spits it out (can't digest it)
keyrest(b0, 8.3)
for q in range(8): keybone(b0, 'jaw', 8.4 + q * 0.12, 18 if q % 2 else 0); keybone(b0, 'head', 8.4 + q * 0.12, 16)
keybone(b0, 'head', 9.5, 0); keybone(b0, 'head', 9.7, -12); keybone(b0, 'head', 10.6, -4)
expr(b0, 'scared', 9.6); sfx('gnaw.mp3', 8.45, 0.5)
for b in BAB: bug_apply(b, 'idle_breathe', 8.3 if b is not b0 else 10.7, 12.0)
sign('cross', 6.9, 8.1, at=(Xf - 7.6, -0.6, 1.4))
sign('cross', 9.8, 10.7, at=(Xf - 6.9, -1.6, 0.9))
sign('hunger', 6.5, 8.1, at=(Xf - 6.4, -1.8, 0.9))
# "So they chew it into soft combs": workers carry straw to the comb, the comb grows; fungus nodules sprout; they eat
for o in [o for o in CF.objects if o.name.startswith('mcomb') and o.parent is None]:
    s1 = o.scale.copy(); o.scale = s1 * 0.35; o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(11.0))
    o.scale = s1; o.keyframe_insert('scale', frame=F(13.3))
CAR = []
for k, w in enumerate(FW):
    st = common.prim('cylinder', 'fcarry%d' % k, (0, 0, 0), (0.07, 0.07, 0.42), bpy.data.materials.get('fstraw0_m') or common.toon('carrym', '#d8b866'), vertices=12, col=CF)
    common.outline(st, 0.006); attach(st, w, 'jaw', bone_tail(w, 'jaw') + Vector((0, 0, 0.02))); st.rotation_euler = (0, math.radians(90), 0); CAR.append(st)
    p_from = Vector((Xf - 4.0 - 0.5 * k, -1.8 + 0.3 * k, 0.0)); place(w, 1.0, p_from, 0.0); rest_feet(w, 1.0)
    show(fam(w), 10.7, None); show([st], 10.7, 13.0 + 0.2 * k)
    bug_apply(w, 'walk', 10.8, 12.8 + 0.2 * k, path=[(Xf - 1.6 + 0.65 * k, -0.6 - 0.15 * k, 0.0)])
    keyrest(w, 12.9 + 0.2 * k)
    for q in range(6): keybone(w, 'head', 13.0 + 0.2 * k + q * 0.14, 22 if q % 2 else 6); keybone(w, 'jaw', 13.0 + 0.2 * k + q * 0.14, 16 if q % 2 else 0)
    bug_apply(w, 'idle_breathe', 14.0 + 0.2 * k, 15.2)
    expr(w, 'determined', 10.7)
sfx('gnaw.mp3', 11.0, 0.45); sfx('gnaw.mp3', 13.0, 0.4)
FUN = []
for k in range(26):
    a = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(0.2, 1.2); R = 1.1
    p = Vector((Xf + R * math.cos(a) * math.cos(e), 1.4 + 0.8 * R * math.sin(a) * math.cos(e), 0.75 + 0.85 * math.sin(e)))
    if p.y > 2.2: continue
    f = common.prim('uv_sphere', 'fnod%d' % k, tuple(p), (0.14,) * 3, common.toon('fungusm', '#f4efe2'), segments=16, ring_count=8, col=CF)
    common.outline(f, 0.006); FUN.append(f); pop(f, 13.9 + 0.05 * k, (0.14, 0.14, 0.12))
sfx('bubbles.mp3', 14.0, 0.45)
EAT = FW[1]                                   # a worker nibbles the fungus: happy
for q in range(8): keybone(EAT, 'jaw', 15.3 + q * 0.12, 16 if q % 2 else 0)
bug_apply(EAT, 'idle_breathe', 16.3, 19.0)
for w in FW: expr(w, 'happy', 15.4)
sign('tick', 15.4, 16.4, at=(Xf - 0.3, 0.2, 2.6))
sign('label', 16.5, 17.9, text='FUNGUS FARM', at=(Xf + 0.2, 1.4, 2.8)); sfx('chime.mp3', 16.52, 0.55)
for b in BAB: expr(b, 'happy', 17.9); bug_apply(b, 'walk', 12.0, 14.0, path=[(Xf - 2.4 - 0.5 * BAB.index(b), -1.6, 0.0)]); bug_apply(b, 'idle_breathe', 14.0, 19.0)
# "millions": the crowd fills the farm; the air turns stale (green haze + stink lines)
crowd_r = []
for k in range(14):
    x = rnd.uniform(-5.0, 6.0); y = rnd.uniform(-3.6, -1.0)
    w = cast.termite('worker', 'fc%d' % k, col=CF); place(w, 1.0, (Xf + x, y, 0.0), rnd.uniform(0, 6.28)); rest_feet(w, 1.0)
    show(fam(w), 19.3 + 0.08 * k, None); crowd_r.append(w); bug_apply(w, 'idle_breathe', 19.3, 23.9); expr(w, 'calm', 19.3); expr(w, 'scared', 21.3 + 0.03 * k)
dots = crowd('fdots', Xf - 9, Xf + 9, 0.3, 4.6, 900, CF, seed=3, y=2.6, r=0.11)
dots.location.y = 0; show([dots], 19.6, None)
HZ_ = bpy.data.materials.new('haze'); HZ_.use_nodes = True; N_ = HZ_.node_tree.nodes; L_ = HZ_.node_tree.links
for n in list(N_): N_.remove(n)
o_ = N_.new('ShaderNodeOutputMaterial'); em = N_.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.62, 0.78, 0.25, 1); em.inputs[1].default_value = 1.0
tr = N_.new('ShaderNodeBsdfTransparent'); mx = N_.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.72
L_.new(em.outputs[0], mx.inputs[1]); L_.new(tr.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], o_.inputs[0]); HZ_.surface_render_method = 'BLENDED'
for k in range(12):
    c = (Xf + rnd.uniform(-5, 6), rnd.uniform(-1.0, 2.0), rnd.uniform(1.4, 3.6)); r = rnd.uniform(0.5, 1.0)
    p = common.prim('uv_sphere', 'fpuff%d' % k, c, (r, r * 0.8, r * 0.6), HZ_, segments=24, ring_count=12, col=CF); common.disp(p, 0.25, 0.6)
    pop(p, 21.1 + 0.07 * k, (r, r * 0.8, r * 0.6), t_in=0.5)
sign('counter', 19.2, 21.0, at=(Xf + 0.4, 0.0, 4.4), values=[(19.2, 10), (20.7, 1000000)], suffix='+')
sign('stink', 21.2, 23.0, at=(Xf - 0.6, -1.6, 1.8))
sfx('kits.mp3', 4.9, 0.3); sfx('pop.mp3', 19.4, 0.3); sfx('pop.mp3', 19.8, 0.3)
# camera B
EMERGE(SW['surf_farm'], FIN, (0, 0, -1), 0.7)
CK(4.75, FIN + Vector((0.2, -0.6, -2.4)), Vector((Xf - 6.0, -1.6, 0.15)), 30)   # down out of the tunnel onto the eggs
FR(5.4, (Xf - 6.0, -1.6, 0.18), 0.8, -86, 28, 32)            # "hatch blind": the nymphs' shut eyes
FR(6.4, (Xf - 6.6, -1.5, 0.2), 1.0, -70, 26, 30)              # they walk to the grass
FR(8.0, (Xf - 7.2, -1.5, 0.22), 1.1, -58, 24, 30)             # "dry grass"
FR(9.6, (Xf - 6.95, -1.55, 0.18), 0.72, -74, 18, 33)            # chews and spits: can't digest
FR(10.9, (Xf - 3.4, -1.4, 0.25), 1.5, -88, 24, 30)             # workers carry straw to the comb
FR(12.6, (Xf - 0.9, -0.7, 0.45), 1.6, -70, 22, 30)
FR(13.9, (Xf - 0.2, 0.6, 0.9), 2.4, -84, 18, 30)              # fungus sprouts on the comb
FR(15.4, (Xf - 0.5, 0.0, 0.6), 1.3, -66, 20, 32)             # a worker eats it
FR(16.6, (Xf + 0.1, 1.0, 1.0), 2.3, -80, 24, 32)              # FUNGUS FARM
FR(18.0, (Xf - 0.6, -0.6, 0.7), 3.0, -94, 26, 28)             # "with all that food"
FR(19.4, (Xf + 0.4, -1.4, 0.8), 5.0, -88, 30, 24)             # millions: pull back
FR(21.2, (Xf + 0.2, -1.0, 1.4), 6.2, -96, 34, 22)             # stale air
FR(22.7, (Xf + 1.0, -1.2, 1.8), 5.0, -90, 40, 24)
CK(23.4, FOUT + Vector((0.3, -1.6, -2.6)), FOUT + Vector((0, 0, 1)), 28)     # "So they build up": up the tunnel
DIVE(SW['farm_wall'] - 1 / FPS, FOUT, (0, 0, -1), 0.7)
sfx('whoosh.mp3', 23.5, 0.5)

# ================================================================ C. WALL 23.9-38.2: the mud brick
print('T', round(__import__('time').time() - T_START, 1), 'C. WALL 23.9-38.2: the mud brick', flush=True)
Xw = X['wall']
WIN = Vector((Xw - 2.2, -1.7, 0.003)); hole('wall_in', WIN, (0, 0, 1), 0.5, CW); black_tube('wall_in_t', WIN, WIN - Vector((0, 0, 0.36)), 0.5, CW)
WOUT = Vector((Xw - 0.6, 0.8, 0.0)); WOUT.z = dome_z(Xw + 10, 3.0, 16.0, 7.0, WOUT.x, WOUT.y) * 0.97 - 0.05
punch(CW, WOUT, (0, 0, 1), 0.8); hole('wall_out', WOUT, (0, 0, -1), 0.8, CW); black_tube('wall_out_t', WOUT, WOUT + Vector((0, 0, 1.5)), 0.8, CW)
PILE = Vector((Xw - 1.35, -0.75, 0.0))
pile = lumps('wpile', [((PILE.x + rnd.uniform(-0.25, 0.25), PILE.y + 0.25 + rnd.uniform(-0.1, 0.15), rnd.uniform(0.02, 0.1)), (rnd.uniform(0.05, 0.09),) * 3) for _ in range(22)], '#9a4a28', CW, ink=0.006)
BW = cast.termite('worker', 'bw', col=CW); place(BW, 1.0, (PILE.x, PILE.y - 0.35, 0.0), math.radians(90)); rest_feet(BW, 1.0)
expr(BW, 'determined', 23.9)
BRK = common.prim('uv_sphere', 'brick', (0, 0, 0), (0.075, 0.07, 0.06), common.toon('brickm', '#7c3a1c'), segments=16, ring_count=10, col=CW); common.outline(BRK, 0.006)
attach(BRK, BW, 'jaw', bone_tail(BW, 'jaw') + Vector((0.0, 0.03, 0.0)))
BRK.scale = (0.0, 0.0, 0.0); BRK.keyframe_insert('scale', frame=1); BRK.keyframe_insert('scale', frame=F(24.5))
for k, (t, s) in enumerate(((25.2, 0.35), (26.3, 0.6), (27.0, 0.85), (28.2, 1.0))):
    BRK.scale = (0.075 * s, 0.07 * s, 0.06 * s); BRK.keyframe_insert('scale', frame=F(t))
# soil, spit and poop each go into the ball
for k, (t, colhex, nm) in enumerate(((24.6, '#9a4a28', 'soil'), (26.15, '#9fd3ff', 'spit'), (26.6, '#3b2414', 'poop'))):
    o = common.prim('uv_sphere', 'ing_' + nm, (0, 0, -5), (0.045, 0.045, 0.04), common.toon('ingm_' + nm, colhex), segments=12, ring_count=8, col=CW); common.outline(o, 0.005)
    sc.frame_set(F(t + 0.35)); jt = bone_tail(BW, 'jaw')
    a = (jt + Vector((0.06 if nm == 'spit' else -0.06, 0.03, 0.03))) if nm != 'soil' else Vector((PILE.x, PILE.y + 0.2, 0.08))   # v004: in from the sides, seen face on
    o.location = (0, 0, -5); o.keyframe_insert('location', frame=F(t) - 1); o.location = a; o.keyframe_insert('location', frame=F(t))
    o.location = jt; o.keyframe_insert('location', frame=F(t + 0.35)); o.location = (0, 0, -5); o.keyframe_insert('location', frame=F(t + 0.38))
    sfx('mud.mp3' if nm != 'spit' else 'leak.mp3', t + 0.33, 0.35)
for q in range(18):                     # rolling: head bobs and front feet knead
    t = 24.3 + q * 0.22; keybone(BW, 'head', t, 24 if q % 2 else 8); keybone(BW, 'chest', t, 8 if q % 2 else 2)
# v004 (aadi): the front feet knead the ball under the jaws, left/right in turn
_M = motion.info(BW); _R = Euler((0, 0, math.radians(90))).to_matrix(); _P = Vector((PILE.x, PILE.y - 0.35, 0.0))
for q in range(19):
    t = 24.3 + q * 0.22
    for ln in ('FL', 'FR'):
        rp = _P + _R @ (Vector(_M['legs'][ln]) * _M['s']); rp.z = _M['legs'][ln][2] * _M['s']
        up = (q + (ln == 'FR')) % 2 == 1 and q < 18
        keyfoot(BW, ln, t, rp + (_R @ Vector((0.05, 0, 0.045)) if up else Vector((0, 0, 0))))
sign('tag', 28.1, 29.5, text='1 mm', bone=(BW, 'jaw'), off=(0, 0, 0.16))
keyrest(BW, 28.6)
WALLPT = Vector((Xw - 0.02, 0.06, 0.0))
bug_apply(BW, 'walk', 29.6, 31.2, path=[tuple(WALLPT)], head=math.radians(90))
keyrest(BW, 31.3)
expr(BW, 'scared', 31.4); expr(BW, 'determined', 32.3)
sign('cross', 31.45, 32.25, bone=(BW, 'head'), off=(0, 0, 0.22), small=True)
# rear up, feelers tap the top edge, press the brick on
for t, ch, hd in ((32.3, 0, 0), (32.8, -30, 8), (35.0, -30, 8), (35.4, -34, 22), (35.9, -30, 6), (36.6, -10, 0)):
    keybone(BW, 'chest', t, ch); keybone(BW, 'head', t, hd)
for ln, d in (('FL', (0.07, 0.33, 0.2)), ('FR', (-0.07, 0.33, 0.16))):
    keyfoot(BW, ln, 32.4, WALLPT + Vector((d[0], 0.1, 0.0)))
    keyfoot(BW, ln, 32.8, WALLPT + Vector(d)); keyfoot(BW, ln, 35.9, WALLPT + Vector(d)); keyfoot(BW, ln, 36.5, WALLPT + Vector((d[0], 0.12, 0.0)))
for q in range(12):
    t = 32.8 + q * 0.18
    for an, sg in (('antL', 1), ('antR', -1)):
        pb = BW.pose.bones[an]; pb.rotation_euler.x = math.radians(20 if (q + (sg > 0)) % 2 else -12); pb.keyframe_insert('rotation_euler', frame=F(t))
sc.frame_set(F(35.3)); jt = bone_tail(BW, 'jaw')
PLACED = common.prim('uv_sphere', 'brick_placed', (Xw - 0.02, 0.42, 0.33), (0.075, 0.07, 0.06), bpy.data.materials['brickm'], segments=16, ring_count=10, col=CW); common.outline(PLACED, 0.006)
show([PLACED], 35.4, None); show([BRK], 1, 35.4); sfx('mud.mp3', 35.4, 0.55)
bug_apply(BW, 'idle_breathe', 36.6, 38.3)
others = []
for k, (x, y, hd) in enumerate(((-0.9, 0.08, 90), (0.75, 0.1, 95), (1.5, 0.05, 85))):
    w = cast.termite('worker', 'bwo%d' % k, col=CW); place(w, 1.0, (Xw + x, y, 0.0), math.radians(hd)); rest_feet(w, 1.0); expr(w, 'determined', 1.0); others.append(w)
    show(fam(w), 29.0, None)                       # v004: off screen while the brick is made close up
    b2 = common.prim('uv_sphere', 'obrick%d' % k, (0, 0, 0), (0.07, 0.065, 0.055), bpy.data.materials['brickm'], segments=16, ring_count=10, col=CW)
    common.outline(b2, 0.006); attach(b2, w, 'jaw', bone_tail(w, 'jaw'))
    for q in range(5):
        t = 30.0 + k * 0.4 + q * 1.4; keybone(w, 'chest', t, 0); keybone(w, 'chest', t + 0.5, -26); keybone(w, 'head', t + 0.5, 10); keybone(w, 'chest', t + 1.0, 0)
sign('label', 36.5, 37.9, text='MUD BRICK', at=(Xw - 0.1, 0.5, 1.2)); sfx('chime.mp3', 36.52, 0.55)
EMERGE(SW['farm_wall'], WIN, (0, 0, 1), 0.5)
CK(24.3, WIN + Vector((0.15, -0.6, 0.55)), PILE + Vector((0.0, -0.2, 0.08)), 32)
# v004 (aadi): swing round to the FRONT and hold close on the face while it rolls soil, spit and poop into the brick
FR(24.95, (PILE.x, PILE.y - 0.14, 0.1), 0.6, -5, 26, 35)
FR(25.6, (PILE.x, PILE.y - 0.14, 0.1), 0.42, 70, 36, 35)             # rolling the ball: soil, spit, poop (face on, from above the pile)
FR(26.7, (PILE.x, PILE.y - 0.14, 0.1), 0.38, 86, 32, 35)
FR(27.6, (PILE.x, PILE.y - 0.12, 0.11), 0.36, 100, 30, 35)           # "one millimeter wide": the brick in its jaws
FR(29.8, (PILE.x + 0.4, PILE.y + 0.3, 0.14), 0.9, -40, 20, 33)       # carries it in its jaws
FR(31.0, (Xw - 0.05, -0.05, 0.16), 0.7, -30, 16, 35)
FR(31.9, (Xw - 0.02, 0.02, 0.24), 0.45, -14, 10, 35)                 # "it can't see": on the shut eyes
FR(33.4, (Xw - 0.02, 0.2, 0.26), 0.6, -40, 18, 35)                   # feelers on the top edge
FR(35.2, (Xw - 0.02, 0.3, 0.28), 0.55, -24, 14, 35)                  # presses the brick on
FR(36.7, (Xw + 0.2, 0.25, 0.3), 1.6, -60, 24, 30)                    # MUD BRICK: the wall with its builders
CK(37.5, WOUT + Vector((0.4, -2.0, -3.4)), WOUT + Vector((0, 0, 1)), 28)
DIVE(SW['wall_out'] - 1 / FPS, WOUT, (0, 0, -1), 0.8)
sfx('whoosh.mp3', 37.7, 0.5)

# ================================================================ D. OUTSIDE 38.2-44.9: the aardvark (motion test, VO 38.4-44.8)
print('T', round(__import__('time').time() - T_START, 1), 'D. OUTSIDE 38.2-44.9: the aardvark (motion ', flush=True)
T0 = 38.4
cols = mound._cols(5.5, 3); th = math.radians(-35)
r_at = lambda z, a=th: mound._rfull(a, z, 5.5, cols, 1.0, 3)
n = Vector((math.cos(th), math.sin(th), 0)); tv = Vector((-n.y, n.x, 0))
PHI = math.radians(58); HEAD = math.atan2(-n.y, -n.x) - PHI
fwd = Vector((math.cos(HEAD), math.sin(HEAD), 0))
STAND = n * (r_at(0.4) + 0.6)
start = STAND - fwd * 3.6 + n * 1.2
def wall_point(p, z):
    a = math.atan2(p.y, p.x); r = mound._rfull(a, max(z, 0.02), 5.5, cols, 1.0, 3)
    return Vector((r * math.cos(a), r * math.sin(a), z))
place(AV, 1.0, start, HEAD); rest_feet(AV, 1.0, start, HEAD)
expr(AV, 'determined', 1.0)
apply(AV, 'walk', (F(T0 + 0.0), F(T0 + 2.6) - 1), path=[tuple(STAND - fwd * 1.2), tuple(STAND)])
apply(AV, 'idle_breathe', (F(T0 + 2.6), F(T0 + 2.85) - 1))
keyrest(AV, T0 + 2.85)
sc.frame_set(F(T0 + 2.85)); R_ = Euler((0, 0, AV.rotation_euler.z)).to_matrix(); M_ = motion.info(AV)
GASH0 = None; deb = []
# v004 (aadi): fierce, fast rips: 6 slashes, left/right in turn, 2-frame wind-up -> strike -> rip down, body lunges each time,
# clods burst out and 3 claw grooves are left on the wall per slash
NSL = 6; SL0 = T0 + 2.95; SLD = 0.3
GROOVE = common.toon('groovem', '#4a1a0c')
for i in range(NSL):
    leg = 'FL' if i % 2 == 0 else 'FR'; t = SL0 + i * SLD
    rest = AV.matrix_world.translation + R_ @ (Vector(M_['legs'][leg]) * AV.scale[0]); rest.z = 0.03
    sh = AV.matrix_world.translation + R_ @ (Vector((0.25, 0.12 if leg == 'FL' else -0.12, 0.44)) * AV.scale[0])
    def reach(z):
        w = wall_point(sh, z); v = w - sh
        return sh + v.normalized() * 0.4 if v.length > 0.4 else w
    hi, lo = reach(0.5), reach(0.1)
    wind = sh + Vector((0, 0, 0.3)) + (sh - hi).normalized() * 0.12
    keyfoot(AV, leg, t, tuple(rest)); keyfoot(AV, leg, t + 0.08, tuple(wind))
    keyfoot(AV, leg, t + 0.12, tuple(hi)); keyfoot(AV, leg, t + 0.19, tuple(lo)); keyfoot(AV, leg, t + 0.28, tuple(rest))
    if GASH0 is None: GASH0 = wall_point(sh, 0.3)
    keybone(AV, 'chest', t, -6); keybone(AV, 'chest', t + 0.12, -18); keybone(AV, 'chest', t + 0.22, -8)
    keybone(AV, 'head', t, 4); keybone(AV, 'head', t + 0.12, 12); keybone(AV, 'head', t + 0.22, 6)
    sfx('sticks.mp3', t + 0.12, 0.6)
    sign('bang', t + 0.12, t + 0.3, at=tuple(hi + (sh - hi).normalized() * 0.08), small=True)
    # three claw grooves raked down the wall
    for g in (-1, 0, 1):
        pts = []
        for z in (0.5, 0.38, 0.26, 0.14):
            p = wall_point(sh + tv * (0.05 * g + 0.05 * (i - 2.5) * 0.4), z); pts.append(p + Vector((p.x, p.y, 0)).normalized() * 0.012)
        gr = tube('groove%d_%d' % (i, g + 1), pts, 0.016, 0.01, '#4a1a0c', CO, sides=6, steps=2)
        show([gr], t + 0.17, None)
    for j in range(7):
        c = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.03 + 0.012 * (j % 3),) * 3, common.toon('clodm', '#b8552c'), subdivisions=2, col=CO)
        common.outline(c, 0.004); deb.append(c)
        v = (sh - hi).normalized() * rnd.uniform(1.6, 2.6) + tv * rnd.uniform(-1.0, 1.0) + Vector((0, 0, rnd.uniform(1.6, 2.8)))
        p0 = hi + (sh - hi).normalized() * 0.05; t1 = t + 0.13
        c.location = (0, 0, -5); c.keyframe_insert('location', frame=F(t1) - 1)
        for q in range(9):
            dt = q * 0.06; p = p0 + v * dt + Vector((0, 0, -4.9 * dt * dt)); p.z = max(0.02, p.z); c.location = p; c.keyframe_insert('location', frame=F(t1 + dt))
for bn, dg in (('neck', -4),):
    keybone(AV, bn, T0 + 2.85, 0); keybone(AV, bn, T0 + 3.1, dg); keybone(AV, bn, T0 + 4.9, dg)
for bn in ('chest', 'head'): keybone(AV, bn, T0 + 4.9, -8 if bn == 'chest' else 8)
expr(AV, 'determined', T0 + 2.9)
for bn, dg in (('chest', -4), ('neck', 14), ('head', 16)): keybone(AV, bn, T0 + 5.4, dg); keybone(AV, bn, T0 + 6.4, dg)
for bn, yw in (('neck', 32), ('head', 22)):
    pb = AV.pose.bones[bn]; pb.rotation_euler.z = 0; pb.keyframe_insert('rotation_euler', index=2, frame=F(T0 + 4.9))
    pb.rotation_euler.z = math.radians(yw); pb.keyframe_insert('rotation_euler', index=2, frame=F(T0 + 5.6))
sc.frame_set(F(T0 + 5.9)); nose = AV.matrix_world @ AV.pose.bones['head'].tail
GASH = wall_point(nose, max(0.12, nose.z)); GN = Vector((GASH.x, GASH.y, 0)).normalized()
gash = hole('gash', tuple(GASH + GN * 0.012), tuple(GN), 0.17, CO, rx=0.2)
gash.scale = (0.2, 0.2, 1); gash.keyframe_insert('scale', frame=1); gash.keyframe_insert('scale', frame=F(SL0 + 0.1))
for i in range(NSL):                       # the hole tears open a bit more with every slash
    k_ = 0.2 + 0.8 * (i + 1) / NSL; gash.scale = (k_, k_, 1); gash.keyframe_insert('scale', frame=F(SL0 + i * SLD + 0.2))
    if i + 1 < NSL: gash.keyframe_insert('scale', frame=F(SL0 + (i + 1) * SLD + 0.1))
expr(AV, 'happy', T0 + 5.6)
for o in list(CO.objects):
    if '_gr' in o.name and o.type == 'MESH':
        if min((o.matrix_world @ v.co - GASH).length for v in list(o.data.vertices)[::3]) < 0.45: bpy.data.objects.remove(o)
# vent hole high on the tower (the camera comes out of it on "One day")
thv = math.radians(-70); VENT = wall_point(Vector((math.cos(thv), math.sin(thv), 0)), 2.1); VN = Vector((VENT.x, VENT.y, 0)).normalized()
hole('vent', tuple(VENT + VN * 0.012), tuple(VN), 0.16, CO, rx=0.13)
def avmid(t):
    sc.frame_set(F(t)); return AV.matrix_world @ AV.pose.bones['chest'].head
def safe(p, clear=0.45):
    p = Vector(p); a = math.atan2(p.y, p.x); r = mound._rfull(a, max(0.05, p.z), 5.5, cols, 1.0, 3) + clear
    q = Vector((p.x, p.y, 0))
    if q.length < r: q = q.normalized() * r
    return Vector((q.x, q.y, p.z))
right = fwd.cross(Vector((0, 0, 1)))
EMERGE(SW['wall_out'], VENT + VN * 0.012, VN, 0.15)
CK(38.55, VENT + VN * 1.4 + Vector((0, 0, 0.2)), VENT + VN * 3.0 - Vector((0, 0, 1.2)), 28)           # out of the vent: the savanna below
c = avmid(T0 + 0.4); CK(39.4, safe(c + fwd * 3.2 + right * 2.6 + Vector((0, 0, 1.4))), c + Vector((0, 0, 0.1)), 30)   # "an aardvark": wide on it walking up
for t in (1.6, 2.4):
    c = avmid(T0 + t); CK(T0 + t, safe(c + fwd * 1.9 + right * 1.6 + Vector((0, 0, 0.5))), c + fwd * 0.3 - Vector((0, 0, 0.12)), 30)
c = avmid(T0 + 2.85); P = GASH0; mid_ = (c + P) / 2
CK(T0 + 3.0, safe(P + fwd * 2.3 + n * 2.0 + Vector((0, 0, 0.6))), mid_ - Vector((0, 0, 0.2)), 30)
CK(T0 + 4.6, safe(P + fwd * 1.8 + n * 1.6 + Vector((0, 0, 0.5))), mid_ + (P - mid_) * 0.35 - Vector((0, 0, 0.16)), 32)
CK(T0 + 5.6, safe(GASH + GN * 0.95 + fwd * 0.75 + Vector((0, 0, 0.25)), 0.3), GASH + GN * 0.1 - Vector((0, 0, 0.03)), 34)
CK(T0 + 6.15, GASH + GN * 0.3 + (fwd - n * fwd.dot(n)).normalized() * 0.12, GASH - GN * 0.4, 34)
DIVE(SW['out_wall'] - 1 / FPS, GASH + GN * 0.012, GN, 0.17)
sign('danger', 41.3, 42.9, at=tuple(GASH0 + GN * 0.1 + Vector((0, 0, 0.55))))
sfx('growl.mp3', 38.5, 0.4); sfx('whoosh.mp3', 44.55, 0.45)

# ================================================================ E. WALL breach 44.9-55.7 (termite units): tongue, soldiers, plug
print('T', round(__import__('time').time() - T_START, 1), 'E. WALL breach 44.9-55.7 (termite units): t', flush=True)
bpy.data.objects['wout'].data.materials[0] = BLACK()
HIDE.add(bpy.data.objects['wout']); bpy.data.objects['wout'].hide_render = True
tube_t = black_tube('breach_t', Vector((BX, 2.4, BHZ)), Vector((BX, 9.5, BHZ)), BHR * 1.02, CW)
TS = 44.85                                 # tongue clock (the motion test's 6.4 s)
TPATH = [(BX + 0.0, 8.8, BHZ + 0.05), (BX + 0.0, 5.2, BHZ + 0.05), (BX + 0.0, 2.0, BHZ - 0.1), (BX - 0.3, 0.9, 0.45), (BX - 0.9, 0.1, 0.24),
         (BX - 1.7, -0.7, 0.22), (BX - 2.4, -0.8, 0.22), (BX - 3.1, -1.25, 0.24), (BX - 3.8, -1.1, 0.24)]
L = 13.0
TG, TP = slide_tongue('tongue', TPATH, L, CW, r=0.2)
plen = sum((Vector(a) - Vector(b)).length for a, b in zip(TPATH[:-1], TPATH[1:]))
def tongue_at(t, out): TG.location = (-L + out, 0, 0); TG.keyframe_insert('location', frame=F(t))
TOUT = plen - 0.4
tongue_at(1.0, 0.0); tongue_at(TS - 0.1, 0.0); tongue_at(44.87, 4.0); tongue_at(45.25, 6.8); tongue_at(TS + 1.2, TOUT * 0.92); tongue_at(TS + 1.6, TOUT); tongue_at(51.3, TOUT); tongue_at(51.55, TOUT - 0.35); tongue_at(53.0, 0.0)
for fc in TG.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
sfx('leak.mp3', TS + 0.1, 0.45)
# the 30 cm mark runs along the tongue (from the hole to the tip), drawn per frame from these two points
TIP = Vector(TPATH[-1]); HOLEP = Vector((BX, 1.6, BHZ))
sign('measure', 45.4, 46.4, text='30 cm', a=tuple(HOLEP + Vector((0, 0, 0.55))), b=tuple(TIP + Vector((0, 0, 0.55))))
# 3 workers stuck on the tongue (the "mouthful") ride out with it
STUCK = []
for k, uu in enumerate((0.55, 0.7, 0.85)):
    w = cast.termite('worker', 'stk%d' % k, col=CW); STUCK.append(w)
    i = int(uu * (len(TPATH) - 1)); p = Vector(TPATH[min(i, len(TPATH) - 2)]).lerp(Vector(TPATH[min(i + 1, len(TPATH) - 1)]), 0.5)
    place(w, 1.0, p + Vector((0, 0, 0.2)), rnd.uniform(0, 6)); rest_feet(w, 1.0); expr(w, 'scared', 1.0)
    show(fam(w), 49.9, 52.9)
    for t, dy in ((51.3, 0.0), (52.9, 6.0)):
        q = p + Vector((0, 0, 0.2)) if dy == 0 else Vector((BX, 4.5, BHZ + 0.3))
        w.location = q; w.keyframe_insert('location', frame=F(t))
FLEE = []
for k, (x, y, hd, to) in enumerate(((-1.4, -0.3, 200, (-4.6, 0.4)), (-2.2, -0.9, 230, (-5.6, -1.9)), (-0.6, -1.4, 250, (-1.6, -4.0)))):
    w = cast.termite('worker', 'fw2%d' % k, col=CW); place(w, 1.0, (BX + x, y, 0.0), math.radians(hd)); rest_feet(w, 1.0); FLEE.append(w)
    bug_apply(w, 'idle_breathe', 44.9, 45.6); bug_apply(w, 'trot', 45.6, 47.8, path=[(BX + to[0], to[1], 0.0)])
    expr(w, 'calm', 44.9); expr(w, 'scared', 45.5)
SOL = []
SDEF = [((-3.0, -2.2, 50), (BX - 2.4, -1.25)), ((-3.6, -1.1, 20), (BX - 3.3, -1.55)), ((-2.1, -2.8, 80), (BX - 1.6, -0.95)), ((-4.3, -2.3, 35), (BX - 3.9, -1.7))]
for k, ((x, y, hd), tgt) in enumerate(SDEF):
    s = cast.termite('soldier', 'ms%d' % k, col=CW); place(s, 1.0, (BX + x, y, 0.0), math.radians(hd)); rest_feet(s, 1.0); SOL.append(s)
    bug_apply(s, 'idle_breathe', 44.9, 46.45); keyrest(s, 46.45)
    for q in range(int(2.2 * 12)):
        t = 46.45 + q / 12.0; keybone(s, 'head', t, 22 if (q + k) % 2 else -4); keybone(s, 'chest', t, 6 if (q + k) % 2 else 0)
    keyrest(s, 48.75)
    tp = Vector((tgt[0], tgt[1], 0)); here = s.location.copy(); d = (tp - here); stop = here + d * (1 - 0.32 / max(d.length, 1e-3))
    bug_apply(s, 'trot', 48.85, 50.1, path=[tuple(stop)], head=math.atan2(d.y, d.x))
    keyrest(s, 50.1)
    for t, j in ((50.1, -20), (50.2, 10), (51.3, 10), (51.6, -10), (52.0, 0)): keybone(s, 'jaw', t, j)
    bug_apply(s, 'idle_breathe', 52.0, 55.8)
    expr(s, 'determined', 1.0)
    sign('bang', 46.5, 48.7, bone=(s, 'head'), off=(0, 0, 0.18), small=True)
for t in (46.5, 47.2, 47.9): sfx('hoof_clatter.mp3', t, 0.35)
sfx('snarl.mp3', 50.15, 0.4)
sign('label', 51.1, 52.4, text='SOLDIER SQUAD', at=(BX - 2.2, -1.6, 2.0)); sfx('chime.mp3', 51.12, 0.55)
pell = []
for row in range(13):
    z = 0.07 + row * 0.15; half = math.sqrt(max(0.0, BHR ** 2 - (z - BHZ) ** 2))
    for i in range(int(2 * half / 0.15) + 1):
        x = BX - half + 0.07 + i * 0.15 + (0.075 if row % 2 else 0)
        if abs(x - BX) > half - 0.02: continue
        pell.append(((x, 1.62 + rnd.uniform(-0.02, 0.02), z), row))
PM = common.toon('plugm', '#7c3a1c')
t_fill0, t_fill1 = 53.4, 55.45
for k, (p, row) in enumerate(pell):
    o = common.prim('uv_sphere', 'plug%d' % k, p, (0.11, 0.1, 0.1), PM, segments=12, ring_count=8, col=CW); common.outline(o, 0.008)
    tt = t_fill0 + (t_fill1 - t_fill0) * (row + rnd.random() * 0.8) / 13.0
    if row >= 11: tt = 55.75 + 0.05 * row      # the very top closes just after the camera has gone through
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(tt)); o.scale = (0.11, 0.1, 0.1); o.keyframe_insert('scale', frame=F(tt + 0.12))
for t in (53.5, 54.3, 55.0): sfx('mud.mp3', t, 0.45)
BWS = []
for k, (x0, y0, xs) in enumerate(((-3.0, -2.6, -0.55), (-3.6, -1.9, 0.05), (-2.6, -3.3, 0.6))):
    w = cast.termite('worker', 'bwp%d' % k, col=CW); place(w, 1.0, (BX + x0, y0, 0.0), math.radians(40)); rest_feet(w, 1.0); BWS.append(w)
    br = common.prim('uv_sphere', 'cbrick%d' % k, (0, 0, 0), (0.075, 0.07, 0.06), PM, segments=16, ring_count=10, col=CW); common.outline(br, 0.006)
    attach(br, w, 'jaw', bone_tail(w, 'jaw'))
    bug_apply(w, 'idle_breathe', 44.9, 52.3)
    tgt = Vector((BX + xs, 1.3, 0.0)); bug_apply(w, 'walk', 52.3, 53.4 + 0.25 * k, path=[tuple(tgt)])
    keyrest(w, 53.4 + 0.25 * k); t = 53.4 + 0.25 * k
    for dt, ch, hd_ in ((0.0, 0, 0), (0.3, -26, -6), (0.6, -26, 6), (0.9, -10, 0), (1.2, -26, -6), (1.5, -26, 6), (1.8, -10, 0)):
        keybone(w, 'chest', t + dt, ch); keybone(w, 'head', t + dt, hd_)
    expr(w, 'determined', 1.0); show([br], 1.0, t + 0.6)
# camera E: out of the tunnel behind the tongue, close on the soldiers, the plug
CK(SW['out_wall'], Vector((BX + 0.55, 9.2, BHZ + 0.45)), Vector((BX, 0.0, BHZ - 0.1)), 30)
CK(45.25, Vector((BX + 0.55, 4.6, BHZ + 0.5)), Vector((BX - 0.4, 0.4, 0.5)), 30)            # the tongue comes in through the hole
CK(45.55, Vector((BX + 0.2, 1.0, 1.05)), Vector((BX - 1.2, -0.6, 0.35)), 30)
CK(45.9, Vector((BX + 1.4, -1.3, 1.3)), Vector((BX - 1.6, -0.2, 0.25)), 28)               # 30 cm along it, workers flee
FR(46.9, (BX - 3.1, -2.0, 0.25), 1.55, -95, 22, 30)                                         # soldiers bang their heads
FR(48.3, (BX - 2.8, -1.9, 0.25), 1.35, -120, 20, 32)
FR(49.6, (BX - 2.4, -1.4, 0.25), 1.9, -70, 24, 30)                                          # charge + bite with giant jaws
FR(50.6, (BX - 2.2, -1.2, 0.3), 1.4, -85, 18, 32)
FR(51.6, (BX - 1.8, -0.9, 0.5), 2.6, -80, 26, 28)                                           # SOLDIER SQUAD, the tongue pulls out
FR(52.6, (BX - 0.6, 0.4, 0.5), 2.4, -60, 22, 28)                                            # workers bring mud
FR(54.0, (BX - 0.1, 1.2, 0.7), 1.9, -90, 14, 30)                                            # the hole fills from the bottom
CK(55.1, Vector((BX - 0.05, 0.4, 1.75)), Vector((BX, 2.0, 1.75)), 30)                       # the last gap at the top
CK(55.45, Vector((BX, 1.35, 1.72)), Vector((BX, 3.0, 1.72)), 30)
gapd = hole('gap_black', Vector((BX, 4.0, BHZ)), (0, -1, 0), 1.15, CW); show([gapd], 53.0, None)
DIVE(SW['wall_out2'] - 1 / FPS, Vector((BX, 4.0, BHZ + 0.4)), (0, -1, 0), 1.0)

# ================================================================ F. OUTSIDE 55.7-62.6: the anteater leaves "for now"; hot day, cold night
print('T', round(__import__('time').time() - T_START, 1), 'F. OUTSIDE 55.7-62.6: the anteater leaves "', flush=True)
keyrest(AV, 55.7)
for bn in ('chest', 'neck', 'head'):
    pb = AV.pose.bones[bn]; pb.rotation_euler.z = 0; keybone(AV, bn, 56.1, 0, yaw=0)
expr(AV, 'calm', 55.9)
for q in range(6): keybone(AV, 'jaw', 56.2 + q * 0.15, 8 if q % 2 else 0)              # chewing its mouthful
sfx('gnaw.mp3', 56.2, 0.4)
AWAY = STAND + n * 1.8 - fwd * 1.6
apply(AV, 'turn_in_place', (F(56.1), F(56.9) - 1), angle=math.radians(150))
apply(AV, 'walk', (F(56.9), F(59.5) - 1), path=[tuple(AWAY), tuple(AWAY + (AWAY - STAND).normalized() * 3.0)])
keyrest(AV, 57.9)
for bn, yw in (('neck', 0), ('head', 0)): pb = AV.pose.bones[bn]; pb.rotation_euler.z = 0; pb.keyframe_insert('rotation_euler', index=2, frame=F(57.85))
for bn, yw in (('neck', -45), ('head', -30)):
    pb = AV.pose.bones[bn]; pb.rotation_euler.z = math.radians(yw); pb.keyframe_insert('rotation_euler', index=2, frame=F(58.1)); pb.keyframe_insert('rotation_euler', index=2, frame=F(58.6))
    pb.rotation_euler.z = 0; pb.keyframe_insert('rotation_euler', index=2, frame=F(58.95))
expr(AV, 'determined', 58.0)
# v004 (aadi): it doesn't vanish: it breaks into a trot and runs off, out of the wide shot, before it is hidden
_d = (AWAY - STAND).normalized(); _cv = Vector((-7.5, 10.5, 0)).normalized(); _side = Vector((_cv.y, -_cv.x, 0))
if _side.dot(_d) < 0: _side = -_side
RUN0 = AWAY + _d * 3.0
apply(AV, 'trot', (F(59.5), F(61.4) - 1), path=[tuple(RUN0 + _side * 3.5), tuple(RUN0 + _side * 9.0 + _d * 2.0)])
for o in fam(AV): common.vis(o, 1, True); common.vis(o, F(61.45), False)
sign('danger', 58.0, 58.7, bone=(AV, 'head'), off=(0, 0, 0.45)); sfx('growl.mp3', 58.0, 0.45)
EMERGE(SW['wall_out2'], GASH + GN * 0.012, GN, 0.17)
CK(56.0, safe(GASH + GN * 1.6 + Vector((0, 0, 0.5)), 0.3), GASH + GN * 0.6 - Vector((0, 0, 0.1)), 30)
c = STAND + n * 1.2; CK(57.6, safe(c + n * 2.4 + tv * 1.6 + Vector((0, 0, 0.9))), c + Vector((0, 0, 0.45)), 30)    # walking off, looks back "for now"
CK(58.7, safe(c + n * 2.6 + tv * 1.2 + Vector((0, 0, 1.0))), STAND + n * 0.8 + Vector((0, 0, 0.6)), 30)
CK(59.9, Vector((7.5, -10.5, 2.0)), Vector((0, 0, 2.6)), 28)                                # "out in the open": the whole tower in the sun
CK(61.3, Vector((5.0, -11.5, 2.4)), Vector((0, 0, 2.8)), 28)
SKY(62.4, (4.0, -11.8, 2.6))
sign('thermo', 59.9, 61.15, at=(1.6, 0, 3.6), text='HOT', hot=True)
sign('thermo', 61.3, 62.45, at=(1.6, 0, 3.6), text='COLD', hot=False)
GRADE.append((61.1, 62.1, 'night', 1.0))          # v004: a slow 1 s fade into night (and out again across the sky tilt)
sfx('whoosh.mp3', 62.3, 0.4)

# ================================================================ G. CUT 62.6-80.6 (metres): 30 degrees, pores, breathing
print('T', round(__import__('time').time() - T_START, 1), 'G. CUT 62.6-80.6 (metres): 30 degrees, pore', flush=True)
Xc = X['cut']
CUTMOUND = [o for o in CC.all_objects if o.type == 'MESH' and (o.name.startswith(('mound_cut', 'chimney', 'chan', 'gallery', 'royal_cell', 'cellar', 'comb')))]
pivot = bpy.data.objects.new('cut_pivot', None); CC.objects.link(pivot); pivot.location = (Xc, 0, 0)
for o in CUTMOUND:
    if o.parent is None: parent_keep(o, pivot)
def arrow3(name, pts, colhex, r=0.06):
    P = [Vector(p) + Vector((Xc, 0, 0)) for p in pts]
    a = tube(name, P, r, r, colhex, CC, sides=12, steps=6, ink=0.012, emit=True)
    d = (P[-1] - P[-2]).normalized(); h = common.prim('cone', name + '_h', tuple(P[-1] + d * 0.12), (r * 2.4, r * 2.4, 0.16), common.toon(name + '_hm', colhex, emit=True), vertices=24, col=CC)
    h.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); common.outline(h, 0.012); return [a, h]
HOT = arrow3('hot', [(0.05, -0.06, 1.2), (0.05, -0.06, 2.4), (0.06, -0.06, 3.6), (0.05, -0.06, 4.6)], '#ff8a3a', 0.08)
COOL = []
for i, (z, sx) in enumerate(((1.7, 1), (2.3, -1), (2.9, 1), (3.5, -1))):
    COOL += arrow3('cool%d' % i, [(sx * 0.62, -0.06, z - 0.45), (sx * 0.38, -0.06, z - 0.22), (sx * 0.1, -0.06, z - 0.05)], '#5ab4ff', 0.045)
show(HOT, 68.9, 80.0); show(COOL, 70.9, 80.0)
for k, t in enumerate((72.6, 73.5, 74.4)):      # v004 "like a giant lung": three slow deep breaths (in: swell, out: sink)
    pivot.scale = (1, 1, 1); pivot.keyframe_insert('scale', frame=F(t)); pivot.scale = (1.08, 1.08, 1.04); pivot.keyframe_insert('scale', frame=F(t + 0.42))
    pivot.scale = (1, 1, 1); pivot.keyframe_insert('scale', frame=F(t + 0.88))
    sfx('whoosh.mp3', t + 0.05, 0.3)
pivot.keyframe_insert('scale', frame=F(144.0)); pivot.scale = (1.06, 1.06, 1.12); pivot.keyframe_insert('scale', frame=F(145.3))   # the tower keeps growing
# tiny holes in the thick walls (pores) pop in on "full of tiny holes"
pores = []
for k in range(70):
    z = rnd.uniform(0.6, 4.4); s_ = 1 if k % 2 else -1
    rr = mound._rfull(0.0 if s_ > 0 else math.pi, z, 5.5, mound._cols(5.5, 3), 1.0, 3)
    if rr <= 0.3: continue
    x = s_ * (rr - rnd.uniform(0.12, 0.42)); p = common.prim('uv_sphere', 'pore%d' % k, (Xc + x, -0.02, z), (0.06, 0.01, 0.06), common.toon('porem', '#2a120a'), segments=10, ring_count=6, col=CC)
    pores.append(p); tp_ = 67.3 + 0.012 * k; p.scale = (0, 0, 0); p.keyframe_insert('scale', frame=1); p.keyframe_insert('scale', frame=F(tp_))
    p.scale = (0.085, 0.012, 0.085); p.keyframe_insert('scale', frame=F(tp_ + 0.1)); p.scale = (0.06, 0.01, 0.06); p.keyframe_insert('scale', frame=F(tp_ + 0.2))   # pop with a little overshoot
for k in range(0, 70, 9): sfx('pop.mp3', 67.3 + 0.012 * k * 9, 0.2)
# v004: air you can see: warm puffs rise up the chimney and out of the top by day, cool air seeps in through the walls at night
AIR = []
def air_dot(name, colhex, t0, t1, path, period, phase):
    o = common.prim('uv_sphere', name, (0, 0, -50), (0.07, 0.02, 0.07), common.toon(name[:4] + 'm', colhex, emit=True), segments=10, ring_count=6, col=CC)
    common.outline(o, 0.008); AIR.append(o); P_ = [Vector(p) + Vector((Xc, 0, 0)) for p in path]
    segl = [(b - a).length for a, b in zip(P_[:-1], P_[1:])]; tot = sum(segl)
    def at(u):
        d = u * tot
        for a, b, l in zip(P_[:-1], P_[1:], segl):
            if d <= l: return a.lerp(b, d / max(l, 1e-6))
            d -= l
        return P_[-1]
    n = int((t1 - t0) / 0.1)
    for q in range(n + 1):
        t = t0 + q * 0.1; u = ((t - t0) / period + phase) % 1.0
        o.location = at(u); o.keyframe_insert('location', frame=F(t))
        sc_ = math.sin(math.pi * u) ** 0.5; o.scale = (0.07 * sc_, 0.02, 0.07 * sc_); o.keyframe_insert('scale', frame=F(t))
    show([o], t0, t1)
for k in range(16):
    xo = 0.08 * math.sin(k * 1.9)
    air_dot('hair%d' % k, '#ff9a4a', 69.0, 80.3, [(0.05 + xo, -0.07, 0.8), (0.05 - xo, -0.07, 2.6), (0.05 + xo, -0.07, 4.6), (0.4 * math.sin(k * 2.7), -0.07, 6.2)], 1.6, k / 16)
for k in range(16):
    sx = 1 if k % 2 else -1; z0 = 1.0 + 1.6 * ((k * 0.37) % 1.0)
    air_dot('cair%d' % k, '#6cc2ff', 70.9, 80.3, [(sx * 2.2, -0.07, z0 + 0.3), (sx * 1.2, -0.07, z0), (sx * 0.45, -0.07, z0 - 0.3), (sx * 0.3, -0.07, 0.55)], 1.8, k / 16)
for o in pores + HOT + COOL: parent_keep(o, pivot)
BUSY = []
for k in range(26):
    o = common.prim('uv_sphere', 'busy%d' % k, (0, 0, -50), (0.045, 0.01, 0.022), common.toon('busym', '#f1e3bf'), segments=10, ring_count=6, col=CC); common.outline(o, 0.006); BUSY.append(o)
    loop = k < 16; ph = k / 16 if loop else (k - 16) / 10
    for q in range(int((146.1 - 62.5) / 0.2) + 1):
        t = 62.5 + q * 0.2
        if loop:
            a = 2 * math.pi * (t / 7.0 + ph) * (1 if k % 2 else -1); p = Vector((Xc + 0.78 * math.cos(a), -0.075, 0.7 + 0.36 * math.sin(a))); dx = -math.sin(a) * (1 if k % 2 else -1); dz = math.cos(a) * (1 if k % 2 else -1)
        else:
            u = (t / 6.0 + ph) % 2.0; u = u if u < 1 else 2 - u; p = Vector((Xc + 0.05 + 0.03 * (k % 2), -0.075, 1.0 + 3.2 * u)); dx, dz = 0, 1
        o.location = p; o.rotation_euler = (0, -math.atan2(dz, dx), 0); o.keyframe_insert('location', frame=F(t)); o.keyframe_insert('rotation_euler', frame=F(t))
    show([o], 62.5, 141.9); show([o], 144.3, None)        # off for the queen close-up
sign('measure', 65.8, 68.4, text='thick', a=(Xc + 1.05, -0.05, 2.0), b=(Xc + 1.65, -0.05, 2.0))
sign('thermo', 62.75, 65.1, at=(Xc - 0.62, -0.05, 0.55), text='30°', hot=True)
sign('tick', 63.6, 65.1, at=(Xc + 0.62, -0.05, 1.0))
sign('thermo', 75.2, 77.2, at=(Xc - 0.62, -0.05, 0.55), text='30°', hot=True)
sign('tick', 75.6, 77.2, at=(Xc + 0.62, -0.05, 1.0))
sign('sun', 68.8, 70.7, at=(Xc + 2.2, -0.5, 6.0))
GRADE.append((70.9, 71.8, 'night', 0.7))
sign('label', 77.4, 78.8, text='BREATHING TOWER', at=(Xc, 0, 5.9)); sfx('chime.mp3', 77.42, 0.55)
sign('tick', 79.0, 80.3, at=(Xc, 0, 6.3))
for t in (72.1, 73.9, 74.45): sfx('whoosh.mp3', t, 0.25)
SKY(SW['out_cut'], (Xc + 1.5, -11.0, 2.4))
CK(63.1, Vector((Xc + 0.9, -4.6, 1.5)), Vector((Xc + 0.1, 0, 0.8)), 30)                   # down onto the fungus galleries: 30 degrees (workers tending it)
CK(64.6, Vector((Xc + 0.3, -3.8, 1.3)), Vector((Xc - 0.1, 0, 0.8)), 30)
CK(66.0, Vector((Xc + 0.4, -10.6, 2.7)), Vector((Xc + 0.2, 0, 2.55)), 28)                  # v004: the WHOLE tower in frame: thick walls
CK(68.0, Vector((Xc + 0.9, -9.0, 2.7)), Vector((Xc + 0.3, 0, 2.5)), 28)                    # full of tiny holes (they pop in)
CK(69.6, Vector((Xc + 1.6, -8.6, 3.4)), Vector((Xc, 0, 2.9)), 30)                        # sun heats by day: hot air rises
CK(71.4, Vector((Xc - 1.4, -8.4, 3.0)), Vector((Xc, 0, 2.8)), 30)                        # night cools: cool air in
CK(73.0, Vector((Xc - 0.4, -9.4, 2.6)), Vector((Xc, 0, 2.6)), 28)                        # breathes like a giant lung
CK(75.4, Vector((Xc + 0.5, -4.6, 1.2)), Vector((Xc, 0, 0.8)), 30)                        # the farm stays at 30
CK(77.6, Vector((Xc + 0.2, -10.4, 3.2)), Vector((Xc, 0, 3.0)), 28)                       # BREATHING TOWER
CK(79.6, Vector((Xc - 1.2, -12.4, 2.6)), Vector((Xc, 0, 2.8)), 28)                       # now they have everything
SKY(SW['cut_out'] - 1 / FPS, (Xc - 1.4, -12.6, 2.6))   # the frame BEFORE the swap (same frame = the outside key wins and the camera slides 300 m)
GRADE.append((80.75, 86.6, 'storm', 0.6)); RAIN.append((81.0, 86.3))

# ================================================================ H. OUTSIDE 80.6-98.7: storm, rebuild, years, giraffe, skyscrapers
print('T', round(__import__('time').time() - T_START, 1), 'H. OUTSIDE 80.6-98.7: storm, rebuild, years', flush=True)
mound.CHUNK = (math.radians(-60), 1.6, 4.3, 0.55)
before = set(CO.all_objects)
MS = mound.spire('storm_mound', H=5.5, seed=3, col=CO)
mound.CHUNK = None
STORM_M = [o for o in CO.all_objects if o not in before]
INTACT = [o for o in CO.all_objects if o.name.startswith('outside_mound') and o.type == 'MESH']
show(STORM_M, 82.7, 87.9)
for o in INTACT: common.vis(o, 1, True); common.vis(o, F(82.7), False); common.vis(o, F(87.9), True)
thc = math.radians(-60)
chunk_pts = []
for k in range(90):
    z = rnd.uniform(1.65, 4.2); a = thc + rnd.uniform(-0.42, 0.42); rr = mound._rfull(a, z, 5.5, cols, 1.0, 3)
    chunk_pts.append(((rr * math.cos(a) - 0.15 * math.cos(a), rr * math.sin(a) - 0.15 * math.sin(a), z), (0.25, 0.25, 0.28)))
CHK = lumps('chunk', chunk_pts, '#b8552c', CO, ink=0.01)
cpiv = bpy.data.objects.new('chunk_piv', None); CO.objects.link(cpiv); cpiv.location = (2.0 * math.cos(thc), 2.0 * math.sin(thc), 1.6)
parent_keep(CHK, cpiv)
show([CHK], 82.7, 84.4)
cpiv.keyframe_insert('location', frame=F(82.7)); cpiv.keyframe_insert('rotation_euler', frame=F(82.7)); cpiv.keyframe_insert('scale', frame=F(82.7))
cpiv.location = (3.4 * math.cos(thc), 3.4 * math.sin(thc), 0.2); cpiv.rotation_euler = (0.5 * math.sin(thc), -0.5 * math.cos(thc), 0); cpiv.scale = (1.2, 1.2, 0.35)
cpiv.keyframe_insert('location', frame=F(84.2)); cpiv.keyframe_insert('rotation_euler', frame=F(84.2)); cpiv.keyframe_insert('scale', frame=F(84.2))
mud = []
for k in range(60):
    d = rnd.uniform(2.2, 4.2); a = thc + rnd.uniform(-0.6, 0.6); mud.append(((d * math.cos(a), d * math.sin(a), 0.02), (rnd.uniform(0.2, 0.45), rnd.uniform(0.15, 0.3), 0.05)))
MUD = lumps('mudslide', mud, '#7a3a1e', CO, ink=0.006); show([MUD], 84.0, 98.8)
sfx('tree_fall.mp3', 82.75, 0.5); sfx('mud.mp3', 84.0, 0.5)
# rebuild: fresh wet bricks fill the scar, then the tower grows (scaled from its base) for years
patch = []
for k, (p, r_) in enumerate(chunk_pts[::2]):
    o = common.prim('uv_sphere', 'rebrick%d' % k, p, (0.24, 0.24, 0.26), common.toon('wetbrick', '#8f3f22'), segments=12, ring_count=8, col=CO); common.outline(o, 0.01)
    patch.append(o); pop(o, 86.9 + 1.0 * k / 45.0, (0.24, 0.24, 0.26)); common.vis(o, F(87.95), False)
for t in (87.0, 87.5): sfx('mud.mp3', t, 0.4)
mp = bpy.data.objects.new('mound_piv', None); CO.objects.link(mp)
for o in INTACT + [bpy.data.objects['outside_apron']]:
    if o.parent is None: parent_keep(o, mp)
mp.keyframe_insert('scale', frame=F(88.1))
for t, s in ((89.0, (1.12, 1.12, 1.18)), (90.2, (1.22, 1.22, 1.34)), (91.6, (1.28, 1.28, 1.45))):
    mp.scale = s; mp.keyframe_insert('scale', frame=F(t))
sign('timetag', 89.2, 91.7, text='years', values=[(89.2, 1), (91.6, 5)])
sign('tick', 85.2, 86.8, at=(2.2 * math.cos(thc), 2.2 * math.sin(thc), 3.2))
sign('danger', 82.0, 84.6, at=(2.2 * math.cos(thc), 2.2 * math.sin(thc), 3.6))
# the giraffe walks up beside the tower
GP0 = Vector((10.0, -1.0, 0.0)); GP1 = Vector((4.4, 0.6, 0.0))
place(GF, 1.0, GP0, math.atan2(GP1.y - GP0.y, GP1.x - GP0.x) ); rest_feet(GF, 1.0, GP0)
apply(GF, 'walk', (F(90.3), F(92.4) - 1), path=[tuple(GP1)])
apply(GF, 'idle_breathe', (F(92.4), F(98.8)))
show(fam(GF), 89.5, 98.8); expr(GF, 'happy', 92.5)
for t in (90.6, 91.2, 91.8): sfx('hoof_land.mp3', t, 0.3)
sign('measure', 92.0, 93.2, text='giraffe', a=(6.0, 0.6, 0.0), b=(6.0, 0.6, 5.0), vertical=True)
sign('measure', 92.0, 93.2, text='tower', a=(-1.8, -1.6, 0.0), b=(-1.8, -1.6, 7.9), vertical=True, left=True)
sign('skyline', 93.4, 98.1)
EMERGE_T = None
CK(SW['cut_out'], Vector((-2.0, -12.0, 2.6)), Vector((-2.0, -11.98, 12.6)), 30)
CK(81.4, Vector((-3.5, -11.0, 2.4)), Vector((0, 0, 3.4)), 28)                           # the storm hits the tower
CK(83.2, Vector((4.6, -8.6, 2.6)), Vector((1.3, -2.0, 2.2)), 28)                        # a big chunk washes away
CK(85.4, Vector((4.4, -5.6, 2.8)), Vector((1.1, -1.9, 2.6)), 30)                        # wet soil = best bricks
CK(87.3, Vector((5.0, -6.4, 3.2)), Vector((1.0, -1.7, 2.8)), 30)                        # they rebuild it
CK(88.6, Vector((6.0, -11.0, 3.0)), Vector((0, 0, 3.4)), 28)                            # bigger than before
CK(90.4, Vector((7.5, -14.5, 3.4)), Vector((1.5, 0, 3.8)), 28)                          # it keeps growing, years
CK(92.2, Vector((7.0, -15.5, 3.4)), Vector((1.8, -1.0, 3.6)), 28)                       # taller than a giraffe
CK(93.6, Vector((5.6, -15.0, 3.2)), Vector((1.4, -1.0, 4.4)), 28)
CK(95.6, Vector((4.6, -14.6, 3.0)), Vector((1.0, 0.0, 6.5)), 28)                        # if termites were our size...
CK(97.6, Vector((3.8, -13.0, 2.4)), Vector((0.6, 0.0, 5.0)), 28)
thb = math.radians(-100); BASEH = wall_point(Vector((math.cos(thb), math.sin(thb), 0)), 0.32); BN = Vector((BASEH.x, BASEH.y, 0)).normalized()
hole('basehole', tuple(BASEH + BN * 0.15), tuple(BN), 0.2, CO, rx=0.16)
CK(98.25, BASEH + BN * 1.4 + Vector((0, 0, 0.3)), BASEH, 30)                            # a bigger tower needs more workers: in we go
DIVE(SW['out_royal'] - 1 / FPS, BASEH + BN * 0.15, BN, 0.16)
sfx('whoosh.mp3', 98.3, 0.45)

# ================================================================ I. ROYAL 98.7-113.7: the queen swells, lays, can't walk, is sealed in, fed
print('T', round(__import__('time').time() - T_START, 1), 'I. ROYAL 98.7-113.7: the queen swells, lays', flush=True)
Xr = X['royal']
VAULT = [bpy.data.objects[n] for n in ('rvault', 'rrim', 'rpellets')]
vp = bpy.data.objects.new('vault_piv', None); CR.objects.link(vp); vp.location = (Xr, 0.6, 0)
for o in VAULT: parent_keep(o, vp)
# v004 (aadi): nothing in front of the swelling queen: the chamber walls are flat on the floor until "sealed in", then rise
vp.scale = (1.0, 1.0, 0.3); vp.keyframe_insert('scale', frame=1); vp.keyframe_insert('scale', frame=F(107.5)); vp.scale = (1, 1, 1); vp.keyframe_insert('scale', frame=F(109.7))
show(VAULT, 107.45, None)
for t in (107.6, 108.3, 109.0): sfx('mud.mp3', t, 0.45)
RIN = Vector((Xr - 4.6, -1.6, 0.003)); hole('royal_in', RIN, (0, 0, 1), 0.55, CR); black_tube('royal_in_t', RIN, RIN - Vector((0, 0, 0.36)), 0.55, CR)
# the queen's abdomen grows (shape key 'small': squeezed toward the front, keyed 1 -> 0)
QAB = [o for o in Q.children_recursive if o.name.startswith(('rq_abdomen', 'rq_plate'))]
for o in QAB:
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    kb = o.shape_key_add(name='small'); fr = Vector((0.07, 0, 0.172))
    for v, kv in zip(o.data.vertices, kb.data): kv.co = fr + Vector(((v.co.x - fr.x) * 0.42, (v.co.y - fr.y) * 0.62, (v.co.z - fr.z) * 0.62))
    kb.value = 1.0; kb.keyframe_insert('value', frame=1); kb.keyframe_insert('value', frame=F(100.5)); kb.value = 0.0; kb.keyframe_insert('value', frame=F(102.6))
expr(Q, 'calm', 1.0); expr(Q, 'happy', 102.6); expr(Q, 'scared', 105.5); expr(Q, 'happy', 110.6)
sign('measure', 101.6, 103.0, text='14 cm', a=(Xr - 2.4, -0.4, 0.05), b=(Xr + 2.2, -0.4, 0.05))
sc.frame_set(F(103.0)); QTIP = Q.matrix_world @ Vector((0.07 - 2 * 0.95, 0, 0.172))
eggs = []
for k in range(22):
    t = 103.25 + k * 0.08; tgt = Vector((Xr - 3.4 - 0.18 * (k % 6), -1.0 - 0.2 * (k // 6), 0.08))
    e = common.prim('uv_sphere', 'qegg%d' % k, (0, 0, -5), (0.09, 0.06, 0.06), bpy.data.materials.get('eggm') or common.toon('eggm', '#f6f0dd'), segments=10, ring_count=6, col=CR)
    common.outline(e, 0.006); eggs.append(e)
    e.location = (0, 0, -5); e.keyframe_insert('location', frame=F(t) - 1); e.location = QTIP; e.keyframe_insert('location', frame=F(t))
    e.location = tgt; e.keyframe_insert('location', frame=F(t + 0.35))
    if k % 4 == 0: sfx('pop.mp3', t, 0.25)
sign('counter', 103.2, 105.3, at=(Xr - 3.6, -1.2, 1.4), values=[(103.2, 100), (105.0, 20000)], suffix=' a day')
sc.frame_set(F(105.3)); MQ = motion.info(Q); RQ = Euler((0, 0, Q.rotation_euler.z)).to_matrix()
for ln, rest in MQ['legs'].items():
    p0 = Q.location + RQ @ (Vector(rest) * MQ['s'])
    for q in range(10):
        t = 105.4 + q * 0.18; ph = (q + (1 if ln[1] == 'R' else 0)) % 2
        keyfoot(Q, ln, t, p0 + RQ @ Vector((0.18 if ph else -0.08, 0, 0.12 if ph else 0.0)))
    keyfoot(Q, ln, 107.3, p0)
sign('cross', 105.5, 107.3, at=(Xr + 2.7, 1.2, 1.4))
for k, w in enumerate(RW):
    place(w, 1.0, w.location.copy(), w.rotation_euler.z); rest_feet(w, 1.0)
    bug_apply(w, 'idle_breathe', 98.7, 107.0); expr(w, 'determined', 107.0)
    to = Vector((Xr + 6.0 * math.cos(math.radians(30 + 28 * k)), 0.6 + 4.4 * math.sin(math.radians(30 + 28 * k)), 0.0))
    bug_apply(w, 'walk', 107.0, 107.9, path=[tuple(to)])
    keyrest(w, 108.0)
    for q in range(4): t = 108.0 + q * 0.4; keybone(w, 'chest', t, 0); keybone(w, 'chest', t + 0.2, -26)
    bug_apply(w, 'idle_breathe', 109.7, 113.8)
FEEDER = cast.termite('worker', 'feeder', col=CR); place(FEEDER, 1.0, (Xr + 4.6, -0.8, 0.0), math.radians(160)); rest_feet(FEEDER, 1.0); expr(FEEDER, 'happy', 1.0)
food = common.prim('uv_sphere', 'qfood', (0, 0, 0), (0.08, 0.07, 0.06), common.toon('foodm', '#d9c79a'), segments=12, ring_count=8, col=CR); common.outline(food, 0.005)
attach(food, FEEDER, 'jaw', bone_tail(FEEDER, 'jaw'))
show(fam(FEEDER) + [food], 109.6, 113.8)
sc.frame_set(F(110.0)); qhead = Q.matrix_world @ Q.pose.bones['head'].tail
bug_apply(FEEDER, 'walk', 109.7, 111.0, path=[tuple(Vector((qhead.x + 0.55, qhead.y - 0.25, 0.0)))])
keyrest(FEEDER, 111.0); keybone(FEEDER, 'chest', 111.3, -18); keybone(FEEDER, 'head', 111.3, 10); show([food], 109.6, 111.5)
for q in range(6): keybone(Q, 'jaw', 111.4 + q * 0.13, 14 if q % 2 else 0)
sfx('gnaw.mp3', 111.4, 0.35)
sign('label', 112.3, 113.7, text='ROYAL CHAMBER', at=(Xr, 0.6, 4.4)); sfx('chime.mp3', 112.32, 0.55)
RVENT = Vector((Xr - 1.0, 2.2, 0.0)); RVENT.z = 3.6 * math.sqrt(max(0.0, 1 - ((RVENT.x - Xr) / 6.8) ** 2 - ((RVENT.y - 0.6) / (6.8 * 0.78)) ** 2)) * 0.95 - 0.1
punch(CR, RVENT, (0, 0, 1), 0.45); rv = hole('royal_vent', RVENT, (0, 0, -1), 0.45, CR); black_tube('royal_vent_t', RVENT, RVENT + Vector((0, 0, 1.2)), 0.45, CR)
show([rv, bpy.data.objects['royal_vent_t']], 109.7, None)
EMERGE(SW['out_royal'], RIN, (0, 0, 1), 0.55)
CK(99.2, RIN + Vector((0.3, -1.6, 1.0)), Vector((Xr - 2.6, 0.2, 0.3)), 30)               # up out of the tunnel: workers everywhere
CK(100.3, Vector((Xr + 1.0, -4.0, 2.0)), Vector((Xr + 1.0, 1.4, 0.15)), 28)                                        # v004: the queen swells, whole body in frame
CK(101.4, Vector((Xr + 0.6, -4.6, 2.1)), Vector((Xr + 0.6, 1.3, 0.15)), 28)
CK(102.4, Vector((Xr + 0.2, -5.4, 2.3)), Vector((Xr + 0.2, 1.2, 0.15)), 28)                                        # 14 cm (the measure under her)
FR(103.4, (Xr - 2.4, -0.4, 0.4), 2.2, -60, 22, 28)                                        # eggs pour out
FR(104.9, (Xr - 2.8, -0.8, 0.3), 1.9, -80, 26, 30)
FR(105.8, (Xr + 1.6, 1.0, 0.45), 2.6, -100, 18, 28)                                       # too big to even walk
FR(107.4, (Xr, 0.6, 1.0), 8.0, -90, 30, 24)                                               # sealed in thick clay walls
FR(109.4, (Xr, 0.4, 1.3), 8.6, -84, 34, 22)
FR(110.6, (Xr + 2.4, 0.6, 0.5), 2.0, -75, 20, 30)                                         # fed right there
FR(112.3, (Xr + 0.4, 0.4, 1.4), 7.0, -92, 28, 24)                                         # ROYAL CHAMBER
CK(113.15, RVENT + Vector((0.2, -1.4, -2.2)), RVENT + Vector((0, 0, 1)), 28)
DIVE(SW['royal_cut'] - 1 / FPS, RVENT, (0, 0, -1), 0.45)
sfx('whoosh.mp3', 113.2, 0.45)

# ================================================================ J. CUT 113.7-130.5: drought, wells, the anteater digs toward the queen
print('T', round(__import__('time').time() - T_START, 1), 'J. CUT 113.7-130.5: drought, wells, the ant', flush=True)
RC = Vector((Xc - 0.1, -0.014, 0.18))
rcd = hole('rc_black', RC + Vector((0.06, 0, 0)), (0, -1, 0), 0.13, CC, rx=0.3)
# v004 (aadi): the queen in the cutaway is the real queen termite (head, legs, swollen striped body), not an egg shape
CQ = cast.termite('queen', 'cq', col=CC); CQS = 0.24; CQH = math.radians(197)          # head turned a little toward the camera: face, eyes and legs read
CQP = (Xc + 0.03, -0.24, 0.12); place(CQ, 1.0, CQP, CQH); CQ.scale = (CQS,) * 3; rest_feet(CQ, 1.0, CQP, CQH)
bug_apply(CQ, 'idle_breathe', 62.5, 146.1); expr(CQ, 'calm', 1.0); expr(CQ, 'scared', 129.0); expr(CQ, 'happy', 142.6)
rnd2 = random.Random(12); cracks = []
for k in range(12):
    x0 = rnd2.uniform(-7, 7); pts = [Vector((Xc + x0, 0.3, 0.004))]
    for j in range(6): pts.append(pts[-1] + Vector((rnd2.uniform(-0.5, 0.5), rnd2.uniform(0.2, 0.7), 0)))
    cr = tube('crack%d' % k, pts, 0.035, 0.012, '#5a3220', CC, sides=6, steps=3); cracks.append(cr); pop(cr, 114.0 + 0.12 * k, (1, 1, 1), t_in=0.4)
sfx('ice_crackle.mp3', 114.0, 0.45); sfx('pebble_fall.mp3', 114.8, 0.35)
sign('sun', 113.9, 116.1, at=(Xc + 2.2, -0.5, 4.8))
sign('cross', 116.4, 118.8, at=(Xc - 0.6, -0.05, 0.9))
sign('cross', 116.9, 118.8, at=(Xc + 0.65, -0.05, 0.9))
WELLS = [o for o in CC.all_objects if o.name.startswith('well') and not o.name.startswith('wellwater') and o.type == 'MESH']
for o in [o for o in CC.all_objects if o.name.startswith('wellwater')]: HIDE.add(o)
for o in WELLS:
    top = max((o.matrix_world @ v.co for v in o.data.vertices), key=lambda v: v.z)
    o.data.transform(Matrix.Translation(-(top - o.matrix_world.translation))); o.location = o.location + (top - o.matrix_world.translation)
    o.scale = (1, 1, 0.001); o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(119.3)); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(122.4))
sfx('dig.mp3', 119.4, 0.45); sfx('dig.mp3', 120.6, 0.4)
WT = [(-0.4, -1.3), (0.35, 1.1), (0.0, 0.2)]
def well_tip(i, u):
    x0, x1 = WT[i]; return Vector((Xc + x0 + (x1 - x0) * u + 0.18 * math.sin(u * 9 + i), -0.085, -0.6 - 3.5 * u))
DIGGERS = []
for i in range(3):
    for j in range(2):
        w = cast.termite('worker', 'wd%d_%d' % (i, j), col=CC); DIGGERS.append(w); M_w = motion.info(w)
        w.scale = (0.32,) * 3; expr(w, 'determined', 1.0)
        bpy.context.view_layer.update()
        for o in M_w['ikobj'].values():
            mw = o.matrix_world.copy(); o.parent = w; o.matrix_parent_inverse = w.matrix_world.inverted(); o.matrix_world = mw
        for q in range(int(3.3 / 0.1) + 1):
            t = 119.2 + q * 0.1; u = max(0.0, min(1.0, (t - 119.3) / 3.1)); u = u * u * (3 - 2 * u)
            tip = well_tip(i, u); nxt = well_tip(i, min(1.0, u + 0.02)); d = (nxt - tip)
            ang = math.atan2(-d.z, d.x if abs(d.x) > 1e-4 else 1e-4)
            w.location = tip - d.normalized() * (0.06 + 0.13 * j) + Vector((0.025 * (1 if j else -1), 0, 0.0)); w.rotation_euler = (math.radians(90), ang, 0)
            w.keyframe_insert('location', frame=F(t)); w.keyframe_insert('rotation_euler', frame=F(t))
            keybone(w, 'head', t, 26 if (q + j) % 2 else 4); keybone(w, 'jaw', t, 18 if (q + j) % 2 else 0)
        show(fam(w), 119.2, 125.4)
sign('tag', 119.6, 121.0, text='diggers', at=tuple(well_tip(2, 0.12) + Vector((0.35, 0, 0.25))))
DROPS = []
for i, (x0, x1) in enumerate(((-0.4, -1.3), (0.35, 1.1), (0.0, 0.2))):
    for j in range(6):
        d = common.prim('uv_sphere', 'drop%d_%d' % (i, j), (0, 0, -50), (0.05, 0.02, 0.065), common.toon('dropm', '#59b2ff'), segments=12, ring_count=8, col=CC); common.outline(d, 0.006); DROPS.append(d)
        for q in range(18):
            t = 122.4 + q * 0.17; u = 1 - ((q * 0.17 + j / 6 * 1.0) % 1.0)
            x = (x0 + (x1 - x0) * u + 0.18 * math.sin(u * 9 + i)); z = -0.6 - 3.5 * u
            d.location = (Xc + x, -0.03, z); d.keyframe_insert('location', frame=F(t))
        show([d], 122.4, 125.4)
sfx('splash.mp3', 122.5, 0.35)
sign('measure', 120.2, 124.3, text='tens of meters', a=(Xc + 1.9, -0.05, -0.1), b=(Xc + 1.9, -0.05, -4.1), vertical=True)
sign('label', 124.4, 125.3, text='WELL', at=(Xc - 1.4, 0, -1.0)); sfx('chime.mp3', 124.42, 0.55)
# the anteater comes back, digs in on the surface; its tunnel grows on the cut face toward the queen
DIG = Vector((Xc - 3.3, 0.9, 0.0))
AV2_0 = DIG + Vector((-4.0, 0.3, 0)); place(AV2, 1.0, AV2_0, 0.0); rest_feet(AV2, 1.0, AV2_0, 0.0); expr(AV2, 'determined', 1.0)
apply(AV2, 'walk', (F(125.4), F(127.1) - 1), path=[tuple(DIG - Vector((0.95, 0, 0)))])
keyrest(AV2, 127.15)
# v004 (aadi): a real dig: nose down, big alternating claw strokes raking the soil back between its legs, sinking in as it goes
DPOOL = []
for k in range(10):
    c = common.prim('ico_sphere', 'dpool%d' % k, (0, 0, -5), (0.05 + 0.015 * (k % 3),) * 3, common.toon('dirtm', '#b8693c'), subdivisions=2, col=CC); common.outline(c, 0.005); DPOOL.append(c)
    show([c], 127.25, 128.8)
apply(AV2, 'dig_forward', (F(127.2), F(128.75) - 1), path=[tuple(DIG - Vector((0.62, 0, 0)))], hz=2.6, stroke=2.6, tilt=0.35, lower=0.05, particles=DPOOL)
expr(AV2, 'determined', 127.2)
digh = hole('digh', DIG + Vector((0.0, 0, 0.003)), (0, 0, 1), 0.35, CC, rx=0.45); pop(digh, 127.3, (1, 1, 1), t_in=1.2)
dirt = []
for k in range(14):
    c = common.prim('ico_sphere', 'dirt%d' % k, (0, 0, -5), (0.05,) * 3, common.toon('dirtm', '#b8693c'), subdivisions=2, col=CC); common.outline(c, 0.005); dirt.append(c)
    t0 = 127.3 + 0.1 * k; v = Vector((-rnd.uniform(1.0, 2.0), rnd.uniform(-0.8, 0.8), rnd.uniform(1.5, 2.5))); p0 = DIG + Vector((0, 0, 0.1))
    c.location = (0, 0, -5); c.keyframe_insert('location', frame=F(t0) - 1)
    for q in range(8):
        dt = q * 0.06; p = p0 + v * dt + Vector((0, 0, -4.9 * dt * dt)); p.z = max(0.03, p.z); c.location = p; c.keyframe_insert('location', frame=F(t0 + dt))
    c.location = (0, 0, -5); c.keyframe_insert('location', frame=F(t0 + 0.55))
sfx('dig.mp3', 127.3, 0.55); sfx('dig.mp3', 128.1, 0.5)
# its body goes down into the hole (hidden by the soil), then comes back up on "gives up"
sc.frame_set(F(128.8))
AV2.keyframe_insert('location', frame=F(128.75)); AV2.location = DIG + Vector((-0.2, 0, -1.4)); AV2.keyframe_insert('location', frame=F(129.3))
for o in fam(AV2): common.vis(o, 1, True); common.vis(o, F(129.3), False); common.vis(o, F(SW['royal_cut2']), True)
TUN = [(Xc - 3.3, -0.02), (Xc - 2.8, -0.55), (Xc - 2.0, -0.85), (Xc - 1.2, -0.55), (Xc - 0.65, -0.05), (Xc - 0.42, 0.12)]
from mound import toon as _toon
tun = []
IN_ = bpy.data.materials.get('mound_in') or common.toon('mound_in', '#4a2214')
for k in range(len(TUN) - 1):
    a_, b_ = Vector((TUN[k][0], -0.012, TUN[k][1])), Vector((TUN[k + 1][0], -0.012, TUN[k + 1][1]))
    o = tube('aatun%d' % k, [a_, (a_ + b_) / 2, b_], 0.16, 0.16, '#2a120a', CC, sides=10, steps=2); o.scale = (1, 0.15, 1); tun.append(o)
    show([o], 128.6 + 0.35 * k, None)
CLAW = [common.prim('cone', 'tclaw%d' % k, (0, 0, -9), (0.03, 0.03, 0.12), common.toon('tclawm', '#ddd0b6'), vertices=12, col=CC) for k in range(3)]
for k, cl in enumerate(CLAW):
    common.outline(cl, 0.004); show([cl], 128.6, 130.6)
    for j in range(len(TUN)):
        t = 128.6 + 0.35 * j; p = Vector((TUN[j][0], -0.06, TUN[j][1])); d_ = Vector((TUN[min(j + 1, len(TUN) - 1)][0] - TUN[max(j - 1, 0)][0], 0, TUN[min(j + 1, len(TUN) - 1)][1] - TUN[max(j - 1, 0)][1])).normalized()
        cl.location = p + d_ * 0.12 + Vector((-d_.z, 0, d_.x)) * (k - 1) * 0.06; cl.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler()
        cl.keyframe_insert('location', frame=F(t)); cl.keyframe_insert('rotation_euler', frame=F(t))
sign('danger', 129.0, 130.4, at=(Xc + 0.1, -0.05, 0.62))
sfx('growl.mp3', 125.5, 0.45)
EMERGE(SW['royal_cut'], RC + Vector((0.06, 0, 0)), (0, -1, 0), 0.13)
CK(114.1, Vector((Xc + 0.3, -3.6, 1.6)), Vector((Xc, 0, 0.5)), 30)
CK(115.4, Vector((Xc + 1.8, -9.8, 3.6)), Vector((Xc, 1.6, 0.4)), 30)                     # dry season cracks the ground
CK(117.2, Vector((Xc - 0.2, -4.2, 1.3)), Vector((Xc, 0, 0.8)), 30)                       # no water for bricks or the farm
CK(119.3, Vector((Xc + 0.14, -1.3, -0.55)), Vector((Xc + 0.14, 0, -0.72)), 30)            # v004: close on the workers digging the well
CK(120.3, Vector((Xc - 0.05, -1.5, -1.35)), Vector((Xc - 0.1, 0, -1.52)), 30)              # following them down
CK(121.4, Vector((Xc + 0.4, -9.4, -2.2)), Vector((Xc + 0.1, 0, -2.2)), 28)               # tens of metres
CK(123.2, Vector((Xc - 0.4, -8.8, -1.4)), Vector((Xc, 0, -1.6)), 28)                     # carry water back up
CK(124.6, Vector((Xc - 0.8, -7.4, -0.6)), Vector((Xc - 0.6, 0, -0.9)), 30)               # WELL
CK(125.9, Vector((Xc - 3.4, -7.4, 1.8)), Vector((Xc - 3.6, 0.8, 0.4)), 30)               # the anteater comes back
CK(127.6, Vector((Xc - 3.4, -3.6, 1.1)), Vector((Xc - 3.9, 0.8, 0.25)), 30)               # v004: closer, side-on: digs deep
CK(129.2, Vector((Xc - 1.2, -4.4, 0.6)), Vector((Xc - 1.4, 0, -0.3)), 30)                # straight toward the queen
CK(129.95, Vector((Xc - 0.04, -0.75, 0.2)), RC + Vector((0.06, 0, 0)), 30)
DIVE(SW['cut_royal'] - 1 / FPS, RC + Vector((0.06, 0, 0)), (0, -1, 0), 0.13)
sfx('whoosh.mp3', 130.1, 0.45)

# ================================================================ K. ROYAL 130.5-139.6: soldiers into the hole, tunnels sealed, claws can't break in
print('T', round(__import__('time').time() - T_START, 1), 'K. ROYAL 130.5-139.6: soldiers into the hol', flush=True)
def vault_pt(a, z):
    """point on the inner vault wall at angle a (from +x, through the back), height z"""
    R = 6.8; u = math.sqrt(max(0.0, 1 - (z / 3.6) ** 2)) * 0.95
    return Vector((Xr + R * u * math.cos(a), 0.6 + R * 0.78 * u * math.sin(a), z))
TMOUTH = []
for k, a in enumerate((math.radians(40), math.radians(90), math.radians(140))):
    p = vault_pt(a, 0.55); nrm = (Vector((Xr, 0.6, 0.55)) - p).normalized()
    h = hole('tmouth%d' % k, p + nrm * 0.15, tuple(nrm), 0.5, CR, rx=0.42); TMOUTH.append((p + nrm * 0.15, nrm)); show([h], 109.7, None)
# the soldiers run into the middle tunnel (where the anteater is digging)
SOL2 = []
for k in range(5):
    s = cast.termite('soldier', 'rs%d' % k, col=CR); p0 = Vector((Xr - 2.0 + 1.0 * k, -1.4 - 0.3 * (k % 2), 0.0)); place(s, 1.0, p0, math.radians(80)); rest_feet(s, 1.0); SOL2.append(s)
    show(fam(s), SW['cut_royal'], 132.4 + 0.15 * k); expr(s, 'determined', 1.0)
    tgt = TMOUTH[1][0] - TMOUTH[1][1] * 0.6; tgt.z = 0.0
    bug_apply(s, 'trot', 130.6 + 0.1 * k, 132.3 + 0.15 * k, path=[tuple(tgt + Vector((0.3 * (k - 2), 0, 0)))])
for t in (130.7, 131.3): sfx('hoof_clatter.mp3', t, 0.3)
# every tunnel sealed with pellets
for k, (p, nrm) in enumerate(TMOUTH):
    side = nrm.cross(Vector((0, 0, 1))).normalized()
    for i in range(26):
        u = (i % 6 - 2.5) * 0.15; v = (i // 6) * 0.17 - 0.38
        o = common.prim('uv_sphere', 'tplug%d_%d' % (k, i), tuple(p + nrm * 0.06 + side * u + Vector((0, 0, v))), (0.12, 0.12, 0.1), PM, segments=10, ring_count=6, col=CR)
        common.outline(o, 0.008); tt = 132.8 + 0.8 * k + 0.6 * (i // 6) / 4
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(tt)); o.scale = (0.12, 0.12, 0.1); o.keyframe_insert('scale', frame=F(tt + 0.12))
for t in (132.9, 133.7, 134.5): sfx('mud.mp3', t, 0.45)
SEALW = []
for k, (p, nrm) in enumerate(TMOUTH):
    w = cast.termite('worker', 'sw%d' % k, col=CR); q0 = p + nrm * 1.6; q0.z = 0; place(w, 1.0, q0, math.atan2(-nrm.y, -nrm.x)); rest_feet(w, 1.0); SEALW.append(w)
    show(fam(w), SW['cut_royal'], None); expr(w, 'determined', 1.0)
    bug_apply(w, 'walk', 132.4, 132.8 + 0.8 * k, path=[tuple(Vector((p.x, p.y, 0)) + nrm * 0.75)])
    keyrest(w, 132.9 + 0.8 * k)
    for q in range(4): t = 132.9 + 0.8 * k + q * 0.2; keybone(w, 'chest', t, -26 if q % 2 else 0)
    bug_apply(w, 'idle_breathe', 133.9 + 0.8 * k, 139.6)
# claws hit the vault from above and back: cracks, crumbs, but no way in
CL = common.toon('bigclaw', '#ddd0b6'); claws = []
for k in range(4):
    base = Vector((Xr - 1.5 + k * 0.85, 3.3 + 0.15 * math.sin(k * 1.7), 3.05)); dirv = Vector((0.08 * (k - 1.5), -0.55, -1.0)).normalized()
    c = common.prim('cone', 'bigclaw%d' % k, tuple(base + dirv * 0.6), (0.36, 0.36, 1.25), CL, vertices=24, col=CR); c.rotation_euler = (-dirv).to_track_quat('Z', 'Y').to_euler()
    common.outline(c, 0.03); claws.append(c); show([c], 135.4, 139.7)
    for j, (t, back) in enumerate(((135.4, 1.6), (135.65, 0.0), (136.4, 1.0), (136.62, 0.0), (137.5, 1.0), (137.72, 0.0), (139.0, 0.2), (139.5, 2.4))):
        c.location = base + dirv * 0.6 - dirv * back; c.keyframe_insert('location', frame=F(t))
for t in (135.65, 136.62, 137.72): sfx('hoof_land.mp3', t, 0.55); sfx('pebble_fall.mp3', t + 0.1, 0.35)
rnd3 = random.Random(5); vcr = []
for k in range(7):
    p0 = Vector((Xr - 1.7 + rnd3.uniform(0, 3.2), 3.6 + rnd3.uniform(-0.4, 0.4), 3.05)); pts = [p0]
    for j in range(4): pts.append(pts[-1] + Vector((rnd3.uniform(-0.5, 0.5), rnd3.uniform(-0.4, 0.4), -0.02)))
    o = tube('vcrack%d' % k, pts, 0.05, 0.02, '#4a1c0c', CR, sides=6, steps=3); vcr.append(o); show([o], 135.7 + 0.3 * (k % 3), None)
crumbs = []
for k in range(18):
    c = common.prim('ico_sphere', 'vcrumb%d' % k, (0, 0, -9), (rnd3.uniform(0.07, 0.14),) * 3, bpy.data.materials['rvault'], subdivisions=2, col=CR); common.outline(c, 0.008)
    t0 = (135.7, 136.65, 137.75)[k % 3]; p0 = Vector((Xr + rnd3.uniform(-1.8, 1.8), rnd3.uniform(2.6, 3.6), 3.0))
    c.location = (0, 0, -9); c.keyframe_insert('location', frame=F(t0) - 1)
    for q in range(10):
        dt = q * 0.05; p = p0 + Vector((0, -0.5 * dt, -4.9 * dt * dt)); p.z = max(0.07, p.z); c.location = p; c.keyframe_insert('location', frame=F(t0 + dt))
expr(Q, 'scared', 135.5); expr(Q, 'happy', 138.4)
sign('tick', 137.9, 139.5, at=(Xr - 0.4, 3.0, 4.6))
sign('cross', 138.2, 139.5, at=(Xr + 1.2, 2.6, 4.2))
EMERGE(SW['cut_royal'], TMOUTH[0][0], TMOUTH[0][1], 0.42)
CK(130.95, TMOUTH[0][0] + TMOUTH[0][1] * 2.2 + Vector((0, 0, 0.6)), Vector((Xr + 0.4, 0.2, 0.3)), 30)
FR(131.6, (Xr - 0.2, 0.6, 0.4), 3.6, -96, 22, 28)                                          # soldiers throw themselves into the hole
FR(133.2, (Xr + 0.6, 2.6, 0.5), 3.4, -100, 18, 28)                                         # workers seal every tunnel
FR(134.8, (Xr - 1.2, 2.4, 0.5), 3.2, -70, 18, 28)
CK(136.2, Vector((Xr - 0.2, -3.2, 3.2)), Vector((Xr - 0.3, 2.8, 2.6)), 28)                                                 # claws hit the rock-hard walls
CK(138.0, Vector((Xr + 0.6, -2.6, 2.9)), Vector((Xr - 0.3, 2.8, 2.5)), 28)                                           # can't break in
CK(139.2, RVENT + Vector((0.1, -1.1, -2.0)), RVENT + Vector((0, 0, 1)), 28)
DIVE(SW['royal_cut2'] - 1 / FPS, RVENT, (0, 0, -1), 0.45)

# ================================================================ L. CUT 139.6-146.1: gives up, walks away; morning; queen safe; tower grows
print('T', round(__import__('time').time() - T_START, 1), 'L. CUT 139.6-146.1: gives up, walks away; m', flush=True)
expr(AV2, 'sleepy', SW['royal_cut2'])
AV2.location = DIG + Vector((-0.2, 0, -1.4)); AV2.keyframe_insert('location', frame=F(SW['royal_cut2']))
AV2.location = DIG + Vector((-0.6, 0, 0.0)); AV2.keyframe_insert('location', frame=F(140.3))
AV2.rotation_euler = (0, 0, 0.0); AV2.keyframe_insert('rotation_euler', frame=F(140.3))
AV2['_state'] = json.dumps(dict(pos=list(DIG + Vector((-0.6, 0, 0.0))), head=0.0, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
rest_feet(AV2, 140.3, DIG + Vector((-0.6, 0, 0.0)), 0.0)
for bn in ('chest', 'head'): keybone(AV2, bn, 140.3, 0)
apply(AV2, 'turn_in_place', (F(140.35), F(140.9) - 1), angle=math.radians(170))
apply(AV2, 'walk', (F(140.9), F(142.6) - 1), path=[tuple(DIG + Vector((-4.2, 0.4, 0.0)))])
sfx('growl.mp3', 140.0, 0.25)
GRADE.append((139.6, 142.15, 'night', 0.3)); GRADE.append((142.15, 143.2, 'dawn', 0.4))
sign('timetag', 142.05, 143.4, text='morning')
sign('tick', 142.85, 143.9, at=(Xc + 0.2, -0.05, 0.55))
sign('timetag', 144.0, 145.4, text='years', values=[(144.0, 1), (145.3, 10)])
CK(SW['royal_cut2'], Vector((Xc - 2.4, -6.6, 1.6)), Vector((Xc - 3.4, 0.8, 0.4)), 30)
CK(141.0, Vector((Xc - 4.2, -7.4, 1.8)), Vector((Xc - 4.6, 0.8, 0.4)), 30)              # gives up and walks away
CK(142.5, Vector((Xc - 0.35, -0.95, 0.32)), Vector((Xc + 0.12, 0, 0.02)), 30)             # v004b: the real queen from the front-left (face, eyes, legs)               # by morning: the queen is safe
CK(143.6, Vector((Xc - 0.22, -0.85, 0.3)), Vector((Xc + 0.14, 0, 0.02)), 32)
CK(144.6, Vector((Xc - 0.4, -11.6, 3.0)), Vector((Xc, 0, 3.2)), 28)                     # the tower keeps growing
CK(145.5, Vector((Xc - 0.6, -12.6, 2.6)), Vector((Xc - 3.0, 4.0, 6.0)), 28)             # far away...
SKY(SW['cut_surf'] - 1 / FPS, (Xc - 0.6, -12.8, 2.6))
sfx('whoosh.mp3', 145.8, 0.4)

# ================================================================ M. SURF 146.1-151.7: a new queen lands, snaps off her wings, starts digging (-> frame 1)
print('T', round(__import__('time').time() - T_START, 1), 'M. SURF 146.1-151.7: a new queen lands, sna', flush=True)
NQW = [o for o in NQ.children_recursive if '_wing' in o.name]
for o in NQW: HIDE.discard(o); o.hide_render = o.hide_viewport = False; common.vis(o, 1, False); common.vis(o, F(146.0), True); common.vis(o, F(148.45), False)
SHED = [bpy.data.objects['shedwing%d' % k] for k in range(4)]
for k, o in enumerate(SHED):
    common.vis(o, 1, True); common.vis(o, F(146.0), False); common.vis(o, F(148.45), True)
    g = o.location.copy(); o.keyframe_insert('location', frame=1); o.keyframe_insert('location', frame=F(145.9)); o.keyframe_insert('location', frame=F(148.95)); o.keyframe_insert('rotation_euler', frame=F(148.95))
    o.location = Vector((Xs - 0.25 - 0.1 * k, 0.12 * (1 if k < 2 else -1), 0.28)); o.keyframe_insert('location', frame=F(148.45))
    r0 = o.rotation_euler.copy(); o.keyframe_insert('rotation_euler', frame=1); o.keyframe_insert('rotation_euler', frame=F(145.9)); o.rotation_euler = (r0.x + 0.4, r0.y, r0.z + 0.6); o.keyframe_insert('rotation_euler', frame=F(148.45)); o.rotation_euler = r0
    o.location = g
for o in [bpy.data.objects['qhole'], bpy.data.objects['qcrumbs']]:
    o.keyframe_insert('scale', frame=F(146.0)); s1 = o.scale.copy(); o.scale = s1 * 0.05; o.keyframe_insert('scale', frame=F(146.05)); o.keyframe_insert('scale', frame=F(149.5))
    o.scale = s1; o.keyframe_insert('scale', frame=F(151.2))
qt = bpy.data.objects['surf_tube']; common.vis(qt, F(146.0), False)
# flight in: body follows an arc down from the sky, wings buzzing, feet tucked; lands at the dig spot facing the hole
keyrest(NQ, 145.9)
LAND = Vector((Xs, 0.0, 0.0)); sky0 = LAND + Vector((-2.6, -1.8, 3.2))
for q in range(0, 13):
    u = q / 12.0; t = 146.25 + u * 1.5; p = sky0.lerp(LAND, 1 - (1 - u) ** 2); p.z = (1 - u) ** 1.6 * sky0.z
    NQ.location = p; NQ.rotation_euler = (0, 0, 0.0); NQ.keyframe_insert('location', frame=F(t)); NQ.keyframe_insert('rotation_euler', frame=F(t))
    M = motion.info(NQ)
    for ln, rest in M['legs'].items():
        fp = p + Vector(rest) * M['s'] + Vector((0, 0, 0.04 if u < 0.95 else 0.0)); fp.z = max(fp.z, rest[2] * M['s'] if u >= 0.98 else fp.z)
        M['ikobj'][ln].location = fp; M['ikobj'][ln].keyframe_insert('location', frame=F(t))
for k, o in enumerate(NQW):
    for q in range(int(1.6 * 15)):
        t = 146.2 + q / 15; o.rotation_euler = (math.radians(10 if q % 2 else -10) * (1 if k % 2 else -1), o.rotation_euler.y, o.rotation_euler.z); o.keyframe_insert('rotation_euler', index=0, frame=F(t))
    o.rotation_euler.x = 0; o.keyframe_insert('rotation_euler', index=0, frame=F(147.85))
sfx('whoosh.mp3', 146.6, 0.35); sfx('hoof_land.mp3', 147.75, 0.3)
rest_feet(NQ, 147.85, LAND, 0.0); expr(NQ, 'happy', 147.8)
for t, ch in ((148.2, 0), (148.35, -14), (148.6, 6), (148.9, 0)): keybone(NQ, 'chest', t, ch)       # the shrug that snaps the wings off
sfx('sticks.mp3', 148.4, 0.35)
expr(NQ, 'determined', 149.3)
dig_cycle(NQ, 149.5, DUR, DUR)
sfx('dig.mp3', 149.6, 0.5); sfx('dig.mp3', 150.8, 0.4)
SKY(SW['cut_surf'], (Xs - 1.2, -6.0, 1.4))
CK(146.9, Vector((Xs - 1.4, -4.6, 1.5)), Vector((Xs - 1.4, 0.0, 1.5)), 30)                # "a new queen lands"
FR(147.9, (Xs - 0.1, 0.0, 0.16), 1.3, -70, 18, 33)
FR(148.8, (Xs - 0.6, 0.1, 0.12), 1.4, -40, 20, 33)                                         # snaps off her wings
FR(150.2, (Xs + 0.2, 0.0, 0.12), 1.2, -46, 21, 35)                                         # starts digging
FR(DUR, **P0)                                                                             # = frame 1

# ================================================================ camera keys -> fcurves
print('T', round(__import__('time').time() - T_START, 1), 'camera keys -> fcurves', flush=True)
CAMK.sort(key=lambda k: k[0])
_fs = [F(k[0]) for k in CAMK]
assert len(_fs) == len(set(_fs)), 'two camera keys on one frame: %s' % sorted(f for f in _fs if _fs.count(f) > 1)
prev = None
for t, loc, tgt, lens, up in CAMK:
    q = (tgt - loc).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', prev) if prev else q.to_euler('XYZ'); prev = e
    cam.location = loc; cam.rotation_euler = e; cd.lens = lens
    f = F(t)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
SWF = [F(v) for v in SW.values()]
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points:
        if int(round(kp.co.x)) + 1 in SWF: kp.interpolation = 'CONSTANT'          # swap pairs: hold, then jump on the black/sky frame
# ================================================================ set visibility + sky per segment
print('T', round(__import__('time').time() - T_START, 1), 'set visibility + sky per segment', flush=True)
SKYS = dict(surf='savanna', outside='savanna', cut='savanna', farm='tunnel', wall='tunnel', royal='tunnel')
allset = {nm: [o for o in C.all_objects] for nm, C in SETS.items()}
BOUND = [F(a) for a, b, s_ in SEG]
def seg_on(nm, f):
    t = (f - 1 + 0.5) / FPS; return set_at(t) == nm
for nm, objs in allset.items():
    for o in objs:
        if o in HIDE: continue
        own = None
        if o.animation_data and o.animation_data.action:
            fcs = [fc for fc in o.animation_data.action.fcurves if fc.data_path == 'hide_render']
            if fcs: own = fcs[0]
        frames = set(BOUND) | {1}
        if own: frames |= {int(round(kp.co.x)) for kp in own.keyframe_points}
        states = []
        for f in sorted(frames):
            hidden_own = (own.evaluate(f) > 0.5) if own else False
            states.append((f, (not hidden_own) and seg_on(nm, f)))
        if own:
            act = o.animation_data.action
            for fc in [fc for fc in act.fcurves if fc.data_path in ('hide_render', 'hide_viewport')]: act.fcurves.remove(fc)
        last = None
        for f, on in states:
            if on != last: common.vis(o, max(1, f), on); last = on
for o in HIDE: o.hide_render = o.hide_viewport = True
w_ = sc.world.node_tree
for a, b, s in SEG:
    sky.set_state(SKYS[s], frame=F(a))
for fc in (w_.animation_data.action.fcurves if w_.animation_data and w_.animation_data.action else []):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
def sky_ramp(a, b, f0, f1):
    for f in range(f0, f1 + 1, 3): sky.set_state(a, to=b, k=(f - f0) / max(1, f1 - f0), frame=f)
    for fc in list(w_.animation_data.action.fcurves) + (list(sc.animation_data.action.fcurves) if sc.animation_data and sc.animation_data.action else []):
        for kp in fc.keyframe_points:
            if f0 <= kp.co.x <= f1: kp.interpolation = 'LINEAR'
sky_ramp('savanna', 'storm', F(80.6), F(81.5)); sky_ramp('storm', 'savanna', F(86.0), F(87.0))
look.pass2(bodies=tuple(o.name for o in bpy.data.objects if o.name.endswith('_body')))
SUN.data.energy = 3.6
# v004: the sun really goes down for "cold at night" (the post grade adds the blue), and comes back on the sky-only tilt
for t, e in ((1 / FPS, 3.6), (60.3, 3.6), (61.5, 1.4), (62.5, 1.4), (62.6, 3.6)):
    SUN.data.energy = e; SUN.data.keyframe_insert('energy', frame=max(1, F(t)))
SUN.data.energy = 3.6
# ================================================================ ink width per frame (only the set on screen)
print('T', round(__import__('time').time() - T_START, 1), 'ink width per frame (only the set on screen', flush=True)
from lib3 import key_outlines
for a, b, s in SEG:
    only = set(o for o in SETS[s].all_objects)
    fr = list(range(F(a), min(F(b), NF + 1), 3)) + [min(F(b), NF + 1) - 1]
    key_outlines(fr, px=2.6 * RES[0] / 900, only=only)
def ink_step_guard():
    # ink width is keyed every 3 frames from the camera distance; when a prop teleports (parked at z=-5 -> next to the lens)
    # the width jumps 50x between keys and the in-between frames get a giant ink hull over the lens. Hold such keys (CONSTANT).
    n = 0
    for o in bpy.data.objects:
        ad = o.animation_data
        if not (ad and ad.action): continue
        for fc in ad.action.fcurves:
            if not fc.data_path.endswith('.thickness'): continue
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            jumps = []
            for a, b in zip(kps, kps[1:]):
                lo, hi = sorted((abs(a.co.y), abs(b.co.y)))
                if hi > 2.0 * max(lo, 1e-6): jumps.append((a.co.x, a.co.y, b.co.x, b.co.y))
            # every in-between frame gets the SMALLER width (the prop is either parked out of shot or about to be close)
            for ax, ay, bx, by in jumps:
                small = ay if abs(ay) < abs(by) else by
                for x in range(int(round(ax)) + 1, int(round(bx))): fc.keyframe_points.insert(x, small, options={'FAST'})
                n += 1
            if jumps:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
                fc.update()
    print('INK GUARD held', n, 'keys', flush=True)
ink_step_guard()
# ================================================================ overlays: project every sign per frame
print('T', round(__import__('time').time() - T_START, 1), 'overlays: project every sign per frame', flush=True)
def anchor(sg, key, f):
    if 'bone' in sg and key == 'at':
        rig, bn = sg['bone']; p = rig.matrix_world @ rig.pose.bones[bn].tail + Vector(sg.get('off', (0, 0, 0)))
        return p
    return Vector(sg[key]) if key in sg else None
def proj(p):
    v = world_to_camera_view(sc, cam, p); return [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
OVF = {}
for i, sg in enumerate(SIGNS):
    sg['frames'] = {}
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    act = [sg for sg in SIGNS if sg['t0'] - 0.01 <= t <= sg['t1']]
    if not act: continue
    sc.frame_set(f)
    for sg in act:
        d = {}
        for key in ('at', 'a', 'b'):
            p = anchor(sg, key, f)
            if p is not None: d[key] = proj(p)
        sg['frames'][f] = d
# camera black / sky check data for the glitch scan
out = dict(fps=FPS, nf=NF, dur=DUR, signs=[{k: v for k, v in sg.items() if k != 'bone'} for sg in SIGNS], grade=GRADE, rain=RAIN,
           swaps={k: F(v) for k, v in SW.items()}, segs=SEG)
json.dump(out, open(os.path.splitext(OUTB)[0] + '_overlays.json', 'w'), default=lambda o: list(o))
json.dump(dict(cues=sorted(SFX, key=lambda c: c['time'])), open(os.path.splitext(OUTB)[0] + '_sfx.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUTB); print('ANIM BUILT', OUTB, NF, flush=True)
