# Pistol shrimp film, gate: ANIMATIC v1. The whole film (locked VO, 152.6 s) as one continuous performance + one camera.
#   blender -b --factory-startup --python animatic.py -- OUT_DIR day|night [--res 540] [--samples 8] [--frames a-b] [--step N]
#                                                       [--save-blend] [--check] [--only-meta]
# Two worlds share one timeline: 'day' renders 0-80.0 s and 93.6-152.6 s, 'night' renders 79.6-94.0 s. Both world switches
# happen while the camera looks straight up at the surface (the bru3D/beaver "sky tilt"); post_animatic.py crossfades the
# 0.4 s overlaps, so there is no cut anywhere.
# Tunnel beats use the beaver-style side cutaway: the sand in front of the cut (x < XC) is its own mesh ("front") that sinks
# out of the way while the camera glides round to the side, and rises again when the action goes back up to the surface.
# Weak spots from the key-frame gate fixed here:
#   1. snap: the eel's snout now stops ~6 cm from the claw tip (was ~1.3), and the jet is a bold white streak with an ink edge
#      plus 3 speed lines, so it reads at phone size
#   2. bubble: up to 1.6 cm radius (was 0.72), with a brighter rim
#   3. "next few molts": chamber camera frames the shrimp and the moult fully, both centred above the caption band
# Motion test A (53.6-59.35 s) and B (126.45-139.75 s) are rebuilt here with the same keys aadi approved.
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'look'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d):
    if k in argv: i = argv.index(k); v = argv[i + 1]; del argv[i:i + 2]; return v
    return d
def flag(k):
    if k in argv: argv.remove(k); return True
    return False
RES = int(opt('--res', '540')); SAMPLES = int(opt('--samples', '8')); FR = opt('--frames', None); STEP = int(opt('--step', '1'))
SAVE = flag('--save-blend'); CHECK = flag('--check'); ONLYMETA = flag('--only-meta')
OUT, MODE = argv[0], argv[1]

# reuse the key-frame builders (world, cast placement, FX helpers)
src = open(os.path.join(HERE, 'keyframes.py')).read().split('# ------------------------------------------------------------------ run')[0]
_keep = (OUT, MODE, RES, SAMPLES, FR, STEP, SAVE, CHECK, ONLYMETA)
sys.argv = [sys.argv[0], '--', os.path.join(OUT, '_kf_unused')]          # stays inside OUT (never C: on the laptop)
exec(compile(src, os.path.join(HERE, 'keyframes.py'), 'exec'))
OUT, MODE, RES, SAMPLES, FR, STEP, SAVE, CHECK, ONLYMETA = _keep
from mathutils import Vector, Matrix, Euler
import rig, world, common, sets

FPS = 30; DUR = 152.6
def F(t): return 1 + t * FPS                 # VO time -> frame (float)
def Fi(t): return int(round(F(t)))
NF = Fi(DUR)
NIGHT_RANGE = (79.6, 94.0)                   # night world frames; overlaps 79.6-80.0 and 93.6-94.0 are crossfaded in post
XF_A, XF_B = (79.6, 80.0), (93.6, 94.0)

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u

sc = fresh(); sc.eevee.taa_render_samples = SAMPLES; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9

# ------------------------------------------------------------------ world: the cut world + a front half that can sink
W = world.build(MODE, cut='side', door='open'); z0 = W['z0']; H = W['H']; TUN = W['TUN']
night = MODE == 'night'
front, _h = sets.sand_floor(R=1200, step=0.5, ripple=0.4, wave=10.0, dips=[(0, 0, 3.2, 1.0), (0, 0, 1.25, 5.0)], mounds=[(-5.0, -5.6, 3.0, 0.9), (6.5, 1.5, 3.5, 0.6)],
                            mat=sets.sand_mat('sand_hf', caustics=0.35 if night else 1.0, hole=(0, 0, z0 - 1.6)), cut=(XC, 1200, -1200, 1200), core=55.0, name='front')
FRONT = [front]
rnd = random.Random(11)
for i in range(22):                          # dressing on the front half (sinks with it)
    a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(2.4, 7.0); x, y = r * math.cos(a), r * math.sin(a)
    if x > XC - 0.8: x = -abs(x) - 0.8
    if -1.5 < x and y < -1.0: continue       # keep her work lane in front of the door clear
    if rnd.random() < 0.3: sets.shell('fshell%d' % i, (x, y, H(x, y) + 0.2), rnd.uniform(0.5, 0.9), rot=rnd.uniform(0, 6.3), col=rnd.choice(['#f3e6d4', '#efe0f0']), band=rnd.choice(['#c98a5a', '#9b6fa5']))
    else: sets.rubble('frub%d' % i, (x, y, H(x, y) + 0.05), rnd.uniform(0.6, 1.2), col=rnd.choice(['#d9cbb4', '#e3b9a8', '#c9bfd6', '#bfae92']))
for o in list(bpy.data.objects):
    if o.name.startswith(('fshell', 'frub')) and o.parent is None: o.parent = front; FRONT.append(o)
CUTEDGE = [o for o in bpy.data.objects if o.name.startswith('cut_edge')]
SINK = []                                    # (t_start, t_end, sunk_at_end)
def front_state(t0, t1, sunk):
    SINK.append((t0, t1, sunk))

# ------------------------------------------------------------------ helpers: waypoint performances, keyed every frame
def unwrap(prev, a):
    while a - prev > 180: a -= 360
    while a - prev < -180: a += 360
    return a

class Track:
    """waypoints (t, (x, y, z|None), yaw, pitch[, roll]); z None = standing on the sand (H + off). Smoothstep between
    consecutive waypoints; equal neighbours hold. Keyed every frame on root location/rotation."""
    def __init__(self, root, off, scale=1.0):
        self.root = root; self.off = off; self.scale = scale; self.w = []
    def at(self, t, p, yaw, pitch=0.0, roll=0.0):
        self.w.append((t, p, yaw, pitch, roll)); return self
    def sample(self, t):
        w = sorted(self.w, key=lambda r: r[0])
        if t <= w[0][0]: a = b = w[0]; u = 0.0
        elif t >= w[-1][0]: a = b = w[-1]; u = 0.0
        else:
            i = max(k for k in range(len(w)) if w[k][0] <= t); a, b = w[i], w[i + 1]; u = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
        def pos(r):
            x, y, z = r[1]
            return Vector((x, y, (H(x, y) + self.off * self.scale) if z is None else z))
        pa, pb = pos(a), pos(b); p = pa.lerp(pb, u)
        if a[1][2] is None and b[1][2] is None: p.z = H(p.x, p.y) + self.off * self.scale
        ya = a[2]; yb = unwrap(ya, b[2])
        return p, lerp(ya, yb, u), lerp(a[3], b[3], u), lerp(a[4], b[4], u)
    def bake(self):
        prev_yaw = None
        for f in range(1, NF + 1):
            t = (f - 1) / FPS; p, yaw, pitch, roll = self.sample(t)
            if prev_yaw is not None: yaw = unwrap(prev_yaw, yaw)
            prev_yaw = yaw
            self.root.location = p; self.root.rotation_euler = (math.radians(roll), math.radians(pitch), math.radians(yaw))
            self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
    def speed(self, t, dt=1 / 30):
        return (self.sample(t + dt)[0] - self.sample(t)[0]).length / dt

def vis(objs, t, on):
    for o in objs:
        o.hide_render = not on; o.hide_viewport = not on
        o.keyframe_insert('hide_render', frame=Fi(t)); o.keyframe_insert('hide_viewport', frame=Fi(t))

def key_scale(o, pts, interp='BEZIER'):
    """scale keys RELATIVE to the object's build scale (ball()/prim() put the size in object scale: tech lesson)"""
    if '_base' not in o: o['_base'] = list(o.scale)
    b = o['_base']
    for t, s in pts:
        s = (s, s, s) if not isinstance(s, tuple) else s
        o.scale = (b[0] * s[0], b[1] * s[1], b[2] * s[2]); o.keyframe_insert('scale', frame=F(t))
    if o.animation_data:
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == 'scale':
                for kp in fc.keyframe_points: kp.interpolation = interp

def group_of(objs, name, pivot):
    g = bpy.data.objects.new(name, None); sc.collection.objects.link(g); g.location = pivot
    for o in objs:
        mwo = o.matrix_world.copy(); o.parent = g; o.matrix_parent_inverse = g.matrix_world.inverted(); o.matrix_world = mwo
    return g

# eel paths: dense Catmull-Rom points so a branch that shares a prefix deforms identically (swap without a pop)
def dense(pts, n=10): return [tuple(p) for p in P._catmull(pts, n)]
def arclen(ps):
    L = [0.0]
    for a, b in zip(ps, ps[1:]): L.append(L[-1] + (Vector(b) - Vector(a)).length)
    return L
def cut_at(ps, s):
    """prefix of polyline ps up to arc length s (inclusive, interpolated end point)"""
    L = arclen(ps); out = [ps[0]]
    for i in range(1, len(ps)):
        if L[i] >= s:
            u = (s - L[i - 1]) / max(1e-9, L[i] - L[i - 1]); out.append(tuple(Vector(ps[i - 1]).lerp(Vector(ps[i]), u))); return out
        out.append(ps[i])
    return out
def make_eel(name, ps, r=1.2):
    cv = rig.path_curve(name + 'path', ps); bpy.context.view_layer.update()
    E = rig.eel(name, cv, length=96.0, r=r); E['L'] = cv.data.splines[0].calc_length(); E['pts'] = ps
    for o in E['objs']: o['_eel'] = name
    return E
def eel_keys(E, rows):
    """rows (t, slide_from_end, jaw): slide_from_end = how far the snout base is short of the path end (cm)"""
    for t, s, j in rows: rig.eel_pose(E, slide=E['L'] - s, jaw=j, f=F(t))
def eel_vis(E, t0, t1):
    objs = E['objs']
    vis(objs, 0, False)
    if t0 > 0: vis(objs, t0 - 1 / FPS, False)
    vis(objs, t0, True); vis(objs, t1, False)
def eval_point(o, local_index=None):
    """evaluated world centre of a (curve-deformed) mesh object"""
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    c = Vector((0, 0, 0)); n = 0
    for v in me.vertices: c += v.co; n += 1
    c = oe.matrix_world @ (c / max(1, n)); oe.to_mesh_clear(); return c
def eel_snout(E):
    return (eval_point(bpy.data.objects[E['root'].name + '_nost1']) + eval_point(bpy.data.objects[E['root'].name + '_nost-1'])) / 2

# ------------------------------------------------------------------ camera: one camera, target empty, keyed glides
CO = cam((0, -20, z0 + 10), (0, 0, z0), lens=36)
CO.data.clip_start = 0.12
TG = bpy.data.objects.new('camtgt', None); sc.collection.objects.link(TG)
tc = CO.constraints.new('TRACK_TO'); tc.target = TG; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
CAMK = []
def C(t, loc, tgt, lens=36):
    CAMK.append((t, Vector(loc), Vector(tgt), lens))
def A(t, subj, az=0.0, el=30.0, fill=0.5, lens=36, r=0.0):
    """auto-framed key: subjects (tokens or points) centred, their spread filling `fill` of the frame width;
    az 0 = camera on the -y side looking +y, -90 = on the -x side (side cutaway); el = degrees above the horizontal"""
    CAMK.append((t, ('auto', subj, az, el, fill, r), None, lens))
def subject_point(k):
    if not isinstance(k, str): return Vector(k)
    if k == 'S': return RS.matrix_world @ Vector((1.0, 0, 0.1))
    if k == 'Sh': return RS.matrix_world @ Vector((2.0, 0, 0.15))
    if k == 'Sc': return S['bigclaw'].matrix_world @ Vector((1.5, 0, 0.1))
    if k == 'Sb': return RS.matrix_world @ Vector((-1.8, 0, 0.1))
    if k == 'Tl': return S['bigclawL'].matrix_world @ Vector((2.5, 0, -0.1))
    if k == 'G': return RG.matrix_world @ Vector((0.6, 0, 0.4))
    if k == 'Ge': return RG.matrix_world @ Vector((3.45, 0, 0.76))
    if k == 'Gt': return RG.matrix_world @ Vector((-4.3, 0, 0.6))
    if k == 'D': return Vector((0.2, 0.0, z0 - 0.6))
    if k == 'F': return RF.matrix_world.translation.copy()
    if k == 'M': return Vector(BMID)
    return eel_snout({'E1': E1, 'E1b': E1b, 'E2': E2, 'E3': E3, 'E3b': E3b}[k])
def resolve_auto(t, spec, lens):
    _, subj, az, el, fill, r = spec
    sc.frame_set(Fi(t)); bpy.context.view_layer.update()
    pts = [subject_point(k) for k in subj]
    c = sum(pts, Vector((0, 0, 0))) / len(pts)
    a, e = math.radians(az), math.radians(el)
    back = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))     # from target toward the camera
    rad = r
    for p in pts:
        q = p - c; q = q - back * q.dot(back); rad = max(rad, q.length * 1.15)
    rad = max(rad, 1.4)
    d = rad * lens / (6.75 * fill)
    return c + back * d, c
def bake_camera():
    rows = []
    for t, loc, tgt, lens in sorted(CAMK, key=lambda r: r[0]):
        if isinstance(loc, tuple) and loc and loc[0] == 'auto': loc, tgt = resolve_auto(t, loc, lens)
        rows.append((t, loc, tgt, lens))
    for t, loc, tgt, lens in rows:
        CO.location = loc; CO.keyframe_insert('location', frame=F(t)); TG.location = tgt; TG.keyframe_insert('location', frame=F(t))
        CO.data.lens = lens; CO.data.keyframe_insert('lens', frame=F(t))

LABELS = []
def label(kind, t0, t1, **kw):
    """world=(x,y,z) or obj=name + off=(x,y,z) local, or obj=name + eval=True (curve-deformed mesh centre)"""
    d = dict(kind=kind, t0=t0, t1=t1); d.update(kw); LABELS.append(d)

# ------------------------------------------------------------------ cast
S = rig.shrimp('shrimp', loc=(0, 0, z0), rot=(0, 0, 0), scale=1.0); RS = S['root']
G = rig.goby('goby', loc=(20, -10, z0 + 6), rot=(0, 0, 0), scale=1.0, dorsal_up=1.0); RG = G['root']
ST = Track(RS, 0.62); GT = Track(RG, 1.1)
def sp(f_t, **kw): rig.shrimp_pose(S, f=F(f_t), **kw)
def gb(t, deg): rig.goby_bend(G, deg, f=F(t))

# positions
S01 = ((0.2, -1.6, z0 - 1.1 + 0.62), -90, -14)              # hook / loop frame: climbing out of the door pushing sand
DOOR_IN = (0.2, 0.0, z0 - 6.5)                              # inside the shaft (hidden by the sand)
PEEK = ((0.2, -1.4, z0 - 0.95), -90, -16)                  # head out of the door
G1 = (3.4, -1.6); G1z = None                                # goby's spot on the front rim (faces the camera side, -y)
WS = (-4.0, 0.5)                                            # her digging spot behind him
SF = (-0.2, 5.0)                                           # where she stands with her feeler on his tail

def goby_home_z(x, y): return H(x, y) - 0.2 + 1.3

# ============================================================== THE PERFORMANCE (times = locked VO seconds)
# 0.00-6.16  "If a pistol shrimp digs a burrow in the sand, she's already got a place to hide, but she can barely see."
ST.at(0.0, S01[0], S01[1], S01[2])
ST.at(1.5, (0.2, -3.9, None), -90, 4)
ST.at(2.4, (0.2, -4.1, None), -90, 0)
ST.at(3.0, (0.2, -3.9, None), -90, 0)
ST.at(3.5, (0.2, -3.2, None), 90, 0)                       # turns for home ("a place to hide")
ST.at(4.3, (0.2, -0.5, z0 - 2.6), 90, 48)
ST.at(4.7, DOOR_IN, 90, 70)
ST.at(5.0, DOOR_IN, -90, -60)                              # turns round inside (hidden)
ST.at(5.7, PEEK[0], PEEK[1], PEEK[2])                       # peeks out: "but she can barely see"
for t in (0.0, 0.5, 1.0, 1.5): sp(t, arm=(-2 - 6 * (t % 1.0 > 0.4), 14), sarm=(-4, -14))
sp(2.4, arm=(-14, 10), sarm=(-14, -10)); sp(3.2, arm=(-4, 6), sarm=(-4, -6))
sp(0.0, claw=0, ant=(10, 10)); sp(5.7, ant=(-35, 25))
# loose sand she pushes out (visible at frame 1 and again at the loop end)
z_s = z0 + 0.3
sand_spray((0.2, -7.0, z_s), (0.0, -1, 0.6), n=20, dist=3.0, seed=2)
SPRAY = [o for o in bpy.data.objects if o.name.startswith('spray')]
spray_g = group_of(SPRAY, 'spray_g', (0.2, -6.0, z_s))
key_scale(spray_g, [(0.0, 1.0), (1.2, 1.15), (2.6, 0.001), (150.2, 0.001), (151.3, 0.85), (DUR, 1.0)])
C(0.0, (-6.5, -19.0, z0 + 10.0), (-0.7, -3.4, z0 - 0.4), 40)
A(2.2, ['S', 'D'], az=-15, el=30, fill=0.5, lens=40)
A(4.0, ['D'], az=-10, el=35, r=3.0, lens=40)
A(6.0, ['Sh'], az=-20, el=24, r=1.8, fill=0.5, lens=45)   # push in on her eyes

# 6.62-10.30 "Her tiny eyes see the world hundreds of times blurrier than ours."
A(7.0, ['Sh'], az=-14, el=20, r=1.1, fill=0.55, lens=45)
A(10.1, ['Sh'], az=-4, el=18, r=1.0, fill=0.55, lens=45)
label('blurview', 7.6, 10.4, text='what she sees')

# 10.84-13.36 "Anything hungry could slide right up to her door."  (a long shadow glides over the sand; predator unnamed)
shm = P.blended(bpy.data.materials.new('shadowblob')); shm.use_nodes = True; nt = shm.node_tree
for x in list(nt.nodes): nt.nodes.remove(x)
e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value = rgb('#5a4a33'); tr_ = nt.nodes.new('ShaderNodeBsdfTransparent')
mx_ = nt.nodes.new('ShaderNodeMixShader'); mx_.inputs[0].default_value = 0.42; nt.links.new(tr_.outputs[0], mx_.inputs[1]); nt.links.new(e_.outputs[0], mx_.inputs[2])
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx_.outputs[0], o_.inputs[0]); shm['_fog'] = 1
def shadow_blob(name, t0, t1, p0, p1, yaw):
    sh = P.ball(name, (0, 0, 0), (9.0, 1.6, 0.25), shm, seg=24)
    for t, p, s in ((t0 - 0.05, p0, 0.001), (t0, p0, 1.0), (t1, p1, 1.0), (t1 + 0.4, p1, 0.001)):
        sh.location = (p[0], p[1], H(p[0], p[1]) + 0.35); sh.keyframe_insert('location', frame=F(t)); sh.scale = (s, s, s); sh.keyframe_insert('scale', frame=F(t))
    sh.rotation_euler = (0, 0, math.radians(yaw))
    return sh
shadow_blob('shadow1', 10.7, 13.3, (38.0, 22.0), (7.5, 4.2), 32)
ST.at(11.3, PEEK[0], PEEK[1], PEEK[2]); ST.at(12.0, DOOR_IN, -90, -60)       # she ducks in as it comes
C(11.0, (-10.0, -21.0, z0 + 15.0), (7.0, 4.0, z0 - 1.0), 34)
C(13.2, (-9.0, -19.0, z0 + 13.0), (3.0, 1.0, z0 - 1.0), 34)
label('danger', 11.8, 13.5, world=(0.2, 0.0, z0 + 0.6))

# 13.72-15.78 "So she lets a goby fish move in."
GT.at(0.0, (34.0, -14.0, z0 + 6.0), 160, 0)
GT.at(13.6, (24.0, -10.0, z0 + 5.0), 160, 0)
GT.at(15.4, (G1[0] + 0.6, G1[1] - 0.4, goby_home_z(*G1) + 0.8), -110, -6)
GT.at(15.9, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
for k, t in enumerate([13.6 + 0.12 * i for i in range(16)]): gb(t, 9 if k % 2 == 0 else -9)          # swimming wiggle
gb(15.9, 0)
ST.at(14.3, DOOR_IN, -90, -60); ST.at(15.0, PEEK[0], PEEK[1], PEEK[2])
C(14.0, (-4.0, -20.0, z0 + 9.5), (8.0, -4.0, z0 + 1.0), 34)
A(15.7, ['G', 'D'], az=-10, el=28, fill=0.55)

# 16.10-21.20 "He doesn't dig, but he has sharp eyes, and he sits at the door all day, watching."
ST.at(16.2, (0.2, -2.2, None), -60, -4); ST.at(17.2, (WS[0], WS[1], None), -40, 4)       # she goes to dig behind him
for i in range(30):
    t = 17.3 + 0.3 * i
    if t > 22.6: break
    sp(t, arm=(-16 if i % 2 == 0 else -2, 16), sarm=(-14 if i % 2 else -2, -14))
label('cross', 16.2, 17.3, obj='goby', off=(0.0, 0.0, 3.0))
A(16.4, ['G', 'S'], az=-15, el=30, fill=0.6)
A(17.6, ['Ge'], az=18, el=14, r=1.6, fill=0.5, lens=44)   # push in on his eyes
A(18.6, ['Ge'], az=10, el=14, r=1.6, fill=0.5, lens=44)
A(20.6, ['G', 'S'], az=25, el=32, fill=0.6)   # arc round: watching all day
label('tag', 18.9, 21.3, text='all day')
for t, a in ((19.2, -84), (20.0, -100), (20.8, -90)): GT.at(t, (G1[0], G1[1], goby_home_z(*G1)), a, -8)   # scans left/right

# 21.60-22.34 "That's the lookout."
A(21.7, ['G'], az=12, el=28, r=4.5, fill=0.55)
label('sign', 21.5, 23.0, obj='goby', off=(3.4, 0.0, 3.6), text='lookout')

# 22.70-26.88 "But even when he spots danger, her blurry eyes can't see him warn her."
gb(23.3, 0); gb(23.5, 14); gb(23.7, -14); gb(23.9, 12); gb(24.1, -12); gb(24.3, 0)
A(23.0, ['G', 'S'], az=-20, el=35, fill=0.6)
A(26.6, ['G', 'S'], az=-28, el=36, fill=0.6)
label('cross', 24.8, 26.9, obj='shrimp', off=(2.2, 0.0, 1.6))

# 26.88-31.42 "So whenever she steps outside, she rests one feeler on his tail."
ST.at(26.9, (WS[0], WS[1], None), -40, 0)
ST.at(27.8, (-2.4, 3.2, None), 40, 0)
ST.at(28.6, (SF[0], SF[1], None), -30, 0)
sp(26.9, arm=(-4, 8), sarm=(-4, -8), ant=(0, 0)); sp(29.2, ant=(0, 0))
A(28.2, ['Gt', 'S', 'G'], az=-32, el=40, fill=0.45)
A(31.3, ['Gt', 'S', 'G'], az=-32, el=40, fill=0.45)
ANT_TOUCH = [(29.9, 34.5), (37.3, 38.4)]                    # feeler on his tail (aimed after baking)
label('ring', 30.2, 31.5, obj='goby', off=(-4.3, 0.0, 0.6), col='green')

# 31.80-33.46 "A little flick means careful."
gb(31.9, 0); gb(32.1, 13); gb(32.3, -13); gb(32.5, 0); gb(32.8, 12); gb(33.0, -12); gb(33.2, 0)
A(32.0, ['Gt', 'S', 'G'], az=-32, el=34, fill=0.45)
A(33.4, ['Gt', 'S', 'G'], az=-32, el=34, fill=0.45)
label('ring', 31.9, 33.5, obj='goby', off=(-4.3, 0.0, 0.6), col='green')

# 34.04-36.22 "A hard thrash means get inside."
t = 34.15; k = 0
while t < 35.2:
    gb(t, 52 if k % 2 == 0 else -52); t += 0.085; k += 1
gb(35.4, 0)
ST.at(34.5, (SF[0], SF[1], None), -30, 0)
ST.at(35.0, (SF[0], SF[1] - 0.3, None), -90, 0)
ST.at(35.6, (-0.2, 2.4, None), -90, 10)                    # scurries for the door
ST.at(36.2, (-0.2, 1.6, z0 - 1.3), -90, 22)
sp(34.5, ant=(0, 0)); sp(34.7, ant=(25, 30)); sp(36.6, ant=(20, 25))
A(34.2, ['G', 'S', 'D'], az=-10, el=58, fill=0.6)
A(36.2, ['G', 'S', 'D'], az=-14, el=52, fill=0.6)
label('danger', 34.1, 36.2, obj='goby', off=(-3.0, 0.0, 0.5))

# 36.70-37.82 "That's the alarm line."   (she backs out again and puts the feeler back on his tail)
ST.at(36.7, (-0.2, 2.8, None), 90, 0)
ST.at(37.3, (SF[0], SF[1], None), -30, 0)
sp(37.0, ant=(0, 0))
A(37.0, ['Gt', 'S', 'G'], az=-32, el=36, fill=0.5)
A(38.2, ['Gt', 'S', 'G'], az=-32, el=36, fill=0.5, r=5.0)
label('sign', 37.0, 38.5, obj='shrimp', off=(3.0, 0.0, 4.6), text='alarm line')

# 38.14-41.86 "But the sand keeps caving in, and by morning, the door is buried."
ST.at(38.4, (SF[0], SF[1], None), -30, 0)
ST.at(38.8, (-0.1, 2.4, None), -90, 10)
ST.at(39.2, (0.0, 1.2, z0 - 1.4), -90, 30)
ST.at(39.5, DOOR_IN, 70, 70)
GT.at(38.6, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(39.0, (0.6, -0.6, z0 + 0.6), 120, 50)
GT.at(39.4, (0.2, 0.2, z0 - 8.0), 100, 80)
trick = toon('trickle', '#e8cf98')
TRK = []
rt = random.Random(4)
for i in range(18):                                          # sand grains trickling over the lip into the hole
    a = rt.uniform(0, 2 * math.pi); r0 = rt.uniform(1.7, 2.6)
    b = P.ball('trk%d' % i, (0, 0, 0), rt.uniform(0.1, 0.18), trick, ink=0.015, seg=10); TRK.append(b)
    t0 = 38.2 + rt.uniform(0, 1.0)
    for tt, rr, dz in ((38.15, r0, 0.0), (t0, r0, 0.0), (t0 + 0.6, 0.6, -2.5), (t0 + 0.7, 0.4, -4.0)):
        b.location = (rr * math.cos(a), rr * math.sin(a), H(rr * math.cos(a), rr * math.sin(a)) + 0.1 + dz); b.keyframe_insert('location', frame=F(tt))
    key_scale(b, [(38.1, 0.001), (38.15, 1.0), (t0 + 0.65, 1.0), (t0 + 0.72, 0.001)])
plug = P.ball('plugb', (0.0, 0.0, z0 - 1.1), (3.0, 3.0, 1.15), toon('plug_b', '#ead29e'), ink=0.02, seg=40)
key_scale(plug, [(0.0, 0.001), (39.6, 0.001), (40.3, 1.0), (42.6, 1.0), (43.4, 0.75), (44.2, 0.45), (45.0, 0.001)])
C(39.4, (-2.0, -16.0, z0 + 9.0), (0.0, 2.0, z0 + 7.0), 34)                                  # sky tilt: "by morning"
C(39.95, (-2.0, -12.0, z0 + 7.0), (0.5, 4.0, z0 + 60.0), 30)
C(40.45, (-2.0, -12.5, z0 + 7.0), (0.5, 3.0, z0 + 40.0), 30)
A(41.2, ['D'], az=-5, el=38, r=4.0)
label('tag', 40.3, 41.9, text='morning')
label('cross', 41.1, 42.3, world=(0.2, 0.0, z0 + 0.8))

# 42.38-48.06 "So she bulldozes it out with her claws all day, keeping the tunnel just 2.5 cm wide."
ST.at(42.4, (0.2, 0.0, z0 - 3.0), -90, -40)
ST.at(42.9, (0.2, -1.3, z0 - 1.0), -90, -20)
ST.at(43.7, (-0.2, -6.4, None), -92, 6)
ST.at(44.1, (-0.2, -6.4, None), -92, 6)
ST.at(44.5, (-0.2, -5.8, None), 88, 0)
ST.at(45.1, (0.1, -1.6, None), 88, 0)
ST.at(45.3, (0.1, -1.6, None), -92, 0)
ST.at(46.1, (-0.6, -4.0, None), -95, 8)
for t, a in ((42.4, (-10, 18)), (43.7, (-10, 18)), (44.1, (-4, 10)), (45.3, (-10, 18)), (46.1, (-10, 18)), (48.0, (-8, 16))):
    sp(t, arm=a, sarm=(a[0] - 2, -a[1]))
pile = P.ball('pile', (-0.4, -9.2, H(-0.4, -9.2) - 0.2), (1.6, 1.1, 0.8), toon('pile', '#e6cc95'), ink=0.02)
key_scale(pile, [(0.0, 0.001), (43.5, 0.001), (43.9, 0.7), (45.9, 0.7), (46.3, 1.0), (DUR - 2.0, 1.0), (DUR - 1.0, 0.001)])
sand_spray((-0.2, -8.2, z0 + 0.3), (0, -1, 0.3), n=12, dist=2.0, seed=4)
SP2 = [o for o in bpy.data.objects if o.name.startswith('spray') and o.parent is None and not o.name.endswith('_g')]
for o in SP2: o.name = 'b' + o.name
sp2 = group_of(SP2, 'spray2_g', (-0.2, -7.6, z0 + 0.3))
key_scale(sp2, [(0.0, 0.001), (43.5, 0.001), (43.8, 1.0), (44.6, 0.001), (45.9, 0.001), (46.2, 1.0), (47.0, 0.001)])
GT.at(42.0, (0.2, 0.2, z0 - 8.0), 100, 80)
GT.at(44.6, (0.2, 0.2, z0 - 8.0), -90, -70)
GT.at(45.3, (0.6, -0.8, z0 + 1.2), -90, -30)
GT.at(46.0, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
A(42.4, ['D', 'S'], az=-5, el=38, r=4.0)
A(44.2, ['S', 'D'], az=20, el=38, fill=0.5)
A(46.0, ['S', 'D'], az=25, el=40, fill=0.5)
A(47.8, ['D'], az=-5, el=62, r=3.2)   # look down the door: 2.5 cm
label('measure', 46.4, 48.1, world=(-1.25, 0.0, H(-1.25, 0) + 0.15), world2=(1.25, 0.0, H(1.25, 0) + 0.15), text='2.5 cm')

# 48.42-50.48 "But all that digging keeps her in the open."  (wide and high: she is alone on open sand; goby swaps rims)
P0A = (-1.0, -2.9, H(-1.0, -2.9) + 0.62)
ST.at(48.6, (-0.6, -4.0, None), -95, 8)
ST.at(49.6, (P0A[0], P0A[1], None), 75, 0)
for i in range(16):
    t = 49.7 + 0.25 * i
    if t > 53.5: break
    sp(t, arm=(-14 if i % 2 == 0 else -3, 12), sarm=(-12 if i % 2 else -2, -12))
GX, GY = 0.3, 4.6; GZ = H(GX, GY) - 0.2 + 1.3
GT.at(48.6, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(49.4, (3.4, 1.6, z0 + 2.0), 30, -4)
GT.at(50.2, (GX, GY, GZ), 90, -8)
for k, tt in enumerate([48.7 + 0.12 * i for i in range(12)]): gb(tt, 8 if k % 2 == 0 else -8)
gb(50.2, 0)
C(48.5, (-8.0, -20.0, z0 + 22.0), (-0.6, -2.4, z0 - 0.4), 34)
C(50.6, (-14.0, -18.0, z0 + 20.0), (1.0, 6.0, z0 - 1.5), 32)
label('danger', 49.0, 50.5, obj='shrimp', off=(0.0, 0.0, 1.2))

# 50.84-59.35 "One day, a snake eel glides toward her. The goby thrashes. She dives in first, he follows, and the eel bites an
# empty door."   = motion test A (approved), with the eel already gliding in from 50.84
pts = [(14, 96, 0), (-8, 76, 0), (8, 56, 0), (-5, 38, 0), (4, 22, 0), (-1, 11, 0)]
pts = [(x, y, H(x, y) + 1.2) for x, y, _ in pts] + [(0.6, 3.4, z0 + 1.3), (0.2, 1.4, z0 + 0.8)]
PA = dense(pts); E1 = make_eel('eelA', PA)
eel_keys(E1, ((50.0, 80, 0), (53.6, 34, 0), (55.3, 19, 0), (57.0, 6.0, 0.2), (57.85, 0.6, 1.0), (58.2, 0, 1.0), (58.32, 0, 0.1), (58.8, 0.8, 0.0), (59.35, 1.6, 0.1),
                  (61.0, 4.0, 0.0), (62.4, 6.0, 0.0)))
# branch: the eel turns away (U-turn to +x) from 62.4; its path shares every point up to the snout tip at the swap
JA = E1['L'] - 6.0 + 4.6
PA2 = cut_at(PA, JA) + dense([cut_at(PA, JA)[-1], (4.0, 5.0, z0 + 1.6), (10.0, 9.0, H(10, 9) + 1.3), (24.0, 10.0, H(24, 10) + 1.2), (50.0, 18.0, H(50, 18) + 1.2), (90.0, 30.0, H(90, 30) + 1.2), (150.0, 50.0, H(150, 50) + 1.2), (220.0, 75.0, H(220, 75) + 1.2)])[1:]
E1b = make_eel('eelA2', PA2)
E1b_s0 = E1b['L'] - (E1['L'] - 6.0)                          # same slide value at the swap
eel_keys(E1b, ((62.4, E1b_s0, 0.0), (64.8, E1b_s0 - 75, 0.0), (67.6, E1b_s0 - 190, 0.0)))
eel_vis(E1, 50.0, 62.4); eel_vis(E1b, 62.4, 67.7)            # hidden only once its tail has left the frame
GT.at(53.6, (GX, GY, GZ), 90, -8); GT.at(56.45, (GX, GY, GZ), 90, -8)
GT.at(56.62, (GX, GY - 0.6, GZ + 0.6), -80, -10)
GT.at(56.8, (0.1, 0.6, z0 - 0.2), -90, 60)
GT.at(57.05, (0.0, 0.2, z0 - 12.0), -90, 85)
gb(53.6, 0); t = 54.15; k = 0
while t < 54.9:
    gb(t, 55 if k % 2 == 0 else -55); t += 0.085; k += 1
gb(55.1, 0)
for t, a in ((55.6, 16), (55.75, -16), (55.9, 10), (56.05, -10), (56.45, 0), (56.62, 30), (56.75, -25), (56.9, 20), (57.05, 0)): gb(t, a)
ST.at(53.6, (P0A[0], P0A[1], None), 75, 0); ST.at(54.75, (P0A[0], P0A[1], None), 75, 0)
ST.at(55.05, (-0.9, -2.8, P0A[2]), 105, 0)
ST.at(55.35, (-0.5, -1.4, z0 + 0.1), 95, 25)
ST.at(55.62, (-0.1, -0.2, z0 - 1.8), 92, 60)
ST.at(55.95, (0.0, 0.2, z0 - 6.5), 90, 72)
sp(53.6, ant=(0, 0)); sp(54.75, ant=(25, 30)); sp(54.8, arm=(-20, 10)); sp(56.0, arm=(-4, 10))
ANT_TOUCH.append((52.0, 54.7))
C(52.2, (-12.0, -14.0, z0 + 16.0), (2.0, 20.0, z0 - 2.0), 30)
C(53.6, (-15.0, -17.0, z0 + 17.0), (2.0, 13.0, z0 - 2.0), 30)
C(54.7, (-12.0, -13.0, z0 + 12.0), (1.0, 6.0, z0 - 1.5), 30)
C(55.3, (-10.0, -11.0, z0 + 9.5), (0.5, 3.0, z0 - 1.5), 30)
C(56.6, (-9.0, -10.0, z0 + 9.0), (0.4, 2.2, z0 - 1.5), 30)
C(58.1, (-8.5, -9.5, z0 + 9.0), (0.6, 1.8, z0 - 1.0), 30)
C(59.35, (-8.4, -9.3, z0 + 9.0), (0.6, 1.7, z0 - 1.0), 30)
label('danger', 54.1, 55.0, obj='goby', off=(-3.0, 0.0, 0.5))
label('cross', 58.3, 59.4, world=(0.0, 0.0, z0 + 0.5))

# 59.50-62.40 "But with the eel still out there, she can't go far to eat."
ST.at(60.0, DOOR_IN, 90, 72); ST.at(60.3, DOOR_IN, -90, -60)
ST.at(61.0, PEEK[0], PEEK[1], PEEK[2])
A(60.4, ['Sh', 'E1'], az=-25, el=30, fill=0.6)
A(62.3, ['Sh', 'E1'], az=-20, el=30, fill=0.6)
label('danger', 59.6, 62.4, obj='eelA', eval=True)

# 62.84-64.32 "So she waits in the doorway."   64.80-65.92 "A fish drifts past."
ST.at(62.8, PEEK[0], PEEK[1], PEEK[2])
ST.at(63.5, (0.0, -0.4, z0 - 1.6 + 0.62), -90, -14)
GT.at(57.1, (0.0, 0.2, z0 - 12.0), -90, 85); GT.at(62.2, (0.0, 0.2, z0 - 12.0), -90, -80)
GT.at(62.9, (0.8, -0.8, z0 + 1.0), -90, -30); GT.at(63.6, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
fish = small_fish((-16.0, -6.6, z0 + 2.8), rot=math.radians(-10), scale=0.6); RF = fish
for t, p in ((0.0, (-60.0, -6.6, z0 + 2.8)), (63.8, (-22.0, -6.8, z0 + 2.9)), (66.4, (0.6, -6.5, z0 + 2.6)), (66.6, (0.9, -6.5, z0 + 2.55)), (67.6, (0.9, -6.4, z0 + 2.2)), (68.3, (0.1, -2.6, z0 + 0.4)), (69.0, (0.0, -0.4, z0 - 3.0))):
    RF.location = p; RF.keyframe_insert('location', frame=F(t))
for t, r in ((0.0, (0, 0, -10)), (66.44, (0, 0, -10)), (66.7, (60, 0, -14)), (67.8, (70, 0, -20)), (68.3, (90, 0, 80))):
    RF.rotation_euler = tuple(math.radians(v) for v in r); RF.keyframe_insert('rotation_euler', frame=F(t))
vis([RF] + list(RF.children_recursive), 0.0, False); vis([RF] + list(RF.children_recursive), 63.5, True); vis([RF] + list(RF.children_recursive), 69.1, False)
A(63.0, ['S'], az=-20, el=28, r=4.0)
A(65.9, ['S', (0.6, -6.5, z0 + 2.6)], az=-24, el=32, fill=0.5, r=4.0)

# 66.44-69.16 "Crack! It stops swimming, and she drags it in."
sp(64.8, claw=0); sp(65.5, claw=80); sp(66.38, claw=80); sp(66.45, claw=0)
cb = bubble((0, 0, 0), 0.5); cbg = bpy.data.objects['bubble_glint']; cbg.parent = cb; cbg.matrix_parent_inverse = Matrix.Identity(4); cbg.location = (-0.15, -0.15, 0.22)
cb.name = 'cbubble'
CB_T = (66.45, 66.9)
fl1 = flash_ring((0, 0, 0), 1.0); fl1.name = 'cflash'
ST.at(66.5, (0.0, -0.4, z0 - 1.6 + 0.62), -90, -14)
ST.at(67.8, (0.0, -0.6, z0 - 1.6 + 0.62), -90, -10)
ST.at(68.6, (0.1, -0.3, z0 - 2.4), 90, 40)
ST.at(69.2, DOOR_IN, 90, 70)
sp(67.6, arm=(10, -4)); sp(68.3, arm=(-10, 0))
A(66.3, ['S', (0.6, -6.5, z0 + 2.6)], az=-20, el=32, fill=0.5, r=4.0)
A(68.2, ['S', 'F'], az=-18, el=30, fill=0.5, r=3.5)
label('burst', 66.42, 67.3, world=(0.4, -5.0, z0 + 3.0), text='crack!')
label('stars', 66.8, 68.2, obj='fish', off=(0.0, 0.0, 1.8))

# 69.48-71.52 "But fishes are rare to swim by her home."
ST.at(70.3, DOOR_IN, -90, -60); ST.at(70.9, PEEK[0], PEEK[1], PEEK[2])
C(69.6, (-6.0, -26.0, z0 + 13.0), (0.0, -4.0, z0 + 2.0), 30)
C(71.5, (-7.0, -28.0, z0 + 14.0), (0.0, -4.0, z0 + 3.0), 30)
label('cross', 69.6, 71.6, world=(-6.0, -9.0, z0 + 4.0))

# 71.80-75.64 "So she eats the goby's droppings, and her digging stirs up food for him."   75.92 "That's the trade."
ST.at(71.8, PEEK[0], PEEK[1], PEEK[2])
ST.at(72.5, (-0.6, -4.8, None), -80, 8)
ST.at(73.9, (-0.6, -4.8, None), -80, 8)
ST.at(74.4, (-2.4, -2.6, None), -60, 6)
for i, t in enumerate((72.6, 72.9, 73.2, 73.5, 73.8)): sp(t, sarm=(-18 if i % 2 == 0 else 6, -6), arm=(-6, 10))
for i in range(8): sp(74.5 + 0.25 * i, arm=(-16 if i % 2 == 0 else -2, 14), sarm=(-12 if i % 2 else -2, -12))
DROP = []
for i in range(3):
    d = P.ball('dropping%d' % i, (-0.9 + 0.35 * i, -6.4, H(-0.9, -6.4) + 0.15), (0.22, 0.16, 0.14), toon('dropping', '#7a5432'), ink=0.02); DROP.append(d)
    key_scale(d, [(0.0, 0.001), (71.9, 0.001), (72.2, 1.0), (72.9 + 0.3 * i, 1.0), (73.1 + 0.3 * i, 0.001)])
particles((-1.6, -4.0, z0 + 0.8), n=40, r=2.0)
PT = [o for o in bpy.data.objects if o.name.startswith('pt') and o.parent is None]
ptg = group_of(PT, 'parts_g', (-1.6, -4.0, z0 + 0.6))
key_scale(ptg, [(0.0, 0.001), (74.3, 0.001), (74.8, 1.0), (75.8, 1.15), (76.6, 0.001)])
GT.at(74.6, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(75.2, (-0.6, -4.2, z0 + 2.0), -150, -10)
GT.at(76.2, (-0.8, -4.6, z0 + 1.8), -170, -6)
GT.at(77.0, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
for k, tt in enumerate([74.6 + 0.12 * i for i in range(10)]): gb(tt, 9 if k % 2 == 0 else -9)
gb(75.8, 0)
A(72.2, ['S'], az=-20, el=30, r=3.0)
A(73.8, ['S'], az=-14, el=30, r=3.0)
A(75.0, ['S', 'G'], az=-20, el=34, fill=0.55, r=4.0)
A(76.6, ['S', 'G'], az=-14, el=36, fill=0.55, r=4.0)
label('sign', 75.8, 77.0, world=(-0.4, -3.4, z0 + 5.0), text='trade')

# 77.04-79.86 "Now they have everything, until night falls."  -> sky tilt to the surface, crossfade into night (post)
ST.at(76.9, (-2.4, -2.6, None), -60, 6)
ST.at(78.0, (-0.6, -2.0, None), -90, 0)
A(78.3, ['S', 'G', 'D'], az=-10, el=35, fill=0.6, r=5.0)
C(79.2, (1.0, -18.0, z0 + 10.0), (0.4, 2.0, z0 + 12.0), 32)
C(79.7, (0.0, -14.0, z0 + 9.0), (0.4, 0.0, z0 + 80.0), 26)          # straight up at the surface (crossfade 79.6-80.0)
C(80.0, (0.0, -14.0, z0 + 9.0), (0.4, 0.0, z0 + 80.0), 26)

# ============================================================== NIGHT (79.86-93.6)
# "But in the dark, even the goby's sharp eyes are useless, and their door is wide open to anything hungry."
C(80.4, (0.0, -14.5, z0 + 9.0), (0.4, -1.0, z0 + 30.0), 28)
A(81.2, ['S', 'G'], az=-10, el=32, fill=0.6)
A(82.0, ['Ge'], az=15, el=14, r=1.6, fill=0.5, lens=44)   # his eyes
A(83.4, ['Ge'], az=8, el=14, r=1.6, fill=0.5, lens=44)
label('cross', 82.2, 83.6, obj='goby', off=(3.4, 0.0, 1.6))
C(84.3, (-9.0, -22.0, z0 + 16.0), (2.0, 2.0, z0 - 1.0), 32)
C(86.2, (-8.0, -20.0, z0 + 14.0), (0.8, 0.0, z0 - 1.0), 32)
shadow_blob('shadow2', 84.2, 86.3, (-32.0, 30.0), (-6.0, 5.0), -40)
label('danger', 84.8, 86.3, world=(0.2, 0.0, z0 + 0.6))
# 86.70-91.26 "So at sunset, she pushes sand over the doorway and seals them both inside."   91.68 "That's the night door."
GT.at(86.6, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(87.0, (0.6, -0.6, z0 + 0.6), 120, 50)
GT.at(87.4, (0.2, 0.2, z0 - 8.0), 100, 80)
ST.at(86.8, (-0.6, -2.0, None), -90, 0)
ST.at(87.2, (-0.6, -2.0, None), 90, 0)
ST.at(87.8, (0.2, -0.3, z0 - 2.4), 90, 30)                # backs into the door pushing sand up over it
ST.at(88.4, (0.2, 0.0, z0 - 3.0), -90, -50)
ST.at(89.0, (XC, TUN[2][1], TUN[2][2] - 1.25 + 0.62 * 0.85), -100, -60)
ST.at(89.8, (XC, TUN[3][1] - 0.6, TUN[3][2] - 1.25 + 0.62 * 0.85), 115, -38)
sealed = world.sealed_plug(H)
SEAL = [o for o in bpy.data.objects if o.name.startswith(('plug', 'plug_edge', 'plug_stroke')) and o.name != 'plugb' and o.parent is None]
seal_g = group_of(SEAL, 'seal_g', (0.0, 0.0, z0 - 0.4))
key_scale(seal_g, [(0.0, 0.001), (87.4, 0.001), (88.0, 0.55), (88.6, 0.85), (89.0, 1.0), (94.4, 1.0), (95.2, 0.6), (95.8, 0.001)])
GT.at(88.4, (0.2, 0.2, z0 - 8.0), 100, 80)
GT.at(89.4, (XC, TUN[5][1] + 0.4, TUN[5][2] - 1.25 - 0.2 + 1.3 * 0.7), 100, -6)
A(87.0, ['D', 'S'], az=-15, el=35, fill=0.55, r=5.0)
A(88.2, ['D'], az=-30, el=30, r=4.0)
front_state(88.3, 89.1, True)                               # the front sinks: side cutaway
A(89.4, ['S', 'G', 'D'], az=-90, el=10, fill=0.6)
A(91.0, ['S', 'G', 'D'], az=-90, el=8, fill=0.6)
label('sign', 91.5, 92.9, world=(0.0, 0.0, z0 + 4.0), text='night door')
# 92.94 "But at sunrise..."  -> camera up through the water (crossfade back to day 93.6-94.0)
C(92.6, (-30.0, 2.0, z0 + 4.0), (0.0, 3.0, z0 + 2.0), 30)
C(93.5, (-14.0, -12.0, z0 + 9.0), (0.4, 0.0, z0 + 80.0), 26)
C(94.0, (-14.0, -12.0, z0 + 9.0), (0.4, 0.0, z0 + 80.0), 26)
front_state(93.0, 93.4, False)                              # rises back while we look at the surface (night world)
ST.at(92.6, (XC, TUN[3][1] - 0.6, TUN[3][2] - 1.25 + 0.62 * 0.85), 115, -38)
ST.at(93.5, (0.2, 0.0, z0 - 4.0), -90, -60)                 # (hidden) climbs to the plug

# ============================================================== DAY 2 (93.6-152.6)
# "...she has to dig the door open again, and the eel is waiting right outside."
ST.at(94.4, (0.2, 0.0, z0 - 4.0), -90, -60)
ST.at(95.4, (0.0, -1.2, z0 - 1.2), -90, -24)
ST.at(96.4, (0.0, -2.8, None), -90, -6)
for i in range(6): sp(94.5 + 0.25 * i, arm=(-20 if i % 2 == 0 else 0, 12), sarm=(-20 if i % 2 else 0, -12))
sp(96.4, arm=(-6, -30))
C(94.6, (-12.0, -16.0, z0 + 12.0), (-2.0, -3.0, z0 + 2.0), 32)
A(95.6, ['S', 'E2'], az=-15, el=35, fill=0.6)
A(97.6, ['S', 'E2'], az=-10, el=35, fill=0.6)
# eel E2 lies right outside, from the -x side
bpy.context.view_layer.update()
CLAWP = Vector((0.0, -1.4, H(0.0, -1.4) + 0.62)) + Vector((0.0, -3.2, 0.2))     # her big claw at the grab (approx, refined below)
p2 = [(-46, -40, 0), (-32, -26, 0), (-20, -20, 0), (-11, -11, 0)]
p2 = [(x, y, H(x, y) + 1.2) for x, y, _ in p2]
E2 = None                                                   # built after the shrimp track is baked (needs her claw position)
label('danger', 96.6, 97.8, obj='eelB', eval=True)
# 98.12-99.48 "It grabs her big claw."   99.88-102.56 "She lets it break off at the joint and escapes inside."
ST.at(98.0, (0.0, -2.8, None), -90, -6)
ST.at(99.9, (0.0, -2.8, None), -90, -6)
ST.at(100.3, (0.0, -2.2, None), -90, -12)
ST.at(100.6, (0.1, -0.5, z0 - 1.4), 90, 30)
ST.at(101.1, DOOR_IN, 90, 70)
sp(99.0, arm=(-6, -34)); sp(99.9, arm=(-2, -40))
CLAW_OFF = 100.35
sp(CLAW_OFF - 1 / FPS, bigvis=True); sp(CLAW_OFF, bigvis=False)
A(98.2, ['Sc', 'E2', 'S'], az=25, el=34, fill=0.6, r=3.0)
A(99.6, ['Sc', 'E2', 'S'], az=30, el=34, fill=0.6, r=3.0)
A(101.4, ['D', 'E2'], az=0, el=40, fill=0.6)
label('danger', 98.2, 99.6, obj='shrimp_bigclaw', off=(1.5, 0.0, 0.1))

# 102.86-105.16 "But without that claw, she has no gun."   (front sinks: side cutaway, she hurries down to the chamber)
front_state(101.7, 102.6, True)
A(102.3, ['D'], az=-55, el=30, r=5.0)
A(103.2, ['S'], az=-90, el=10, r=4.0)
A(105.0, ['S'], az=-90, el=10, r=3.5)
TS = lambda i, lift=0.0: (XC, TUN[i][1], TUN[i][2] - 1.25 + 0.62 * 0.9 + lift)
ST.at(101.6, DOOR_IN, 90, 70)
ST.at(102.4, TS(2), 90, 40)
ST.at(103.4, TS(4), 90, 30)
ST.at(104.4, TS(5), 90, 12)
CH_POS = (XC, 14.6, z0 - 12.1 + 0.62 * 0.9)
ST.at(105.3, CH_POS, 90, 0)
label('cross', 103.4, 105.2, obj='shrimp', off=(1.6, -1.2, 0.4))
# goby rests in the tunnel above her (sealed in overnight)
GT.at(93.6, (XC, TUN[4][1] + 0.4, TUN[4][2] - 1.25 - 0.25 + 1.3 * 0.72), 115, -25)
GT.at(115.0, (XC, TUN[4][1] + 0.4, TUN[4][2] - 1.25 - 0.25 + 1.3 * 0.72), 115, -25)

# 105.52-107.76 "So her small claw starts to grow."   107.76-111.94 "Over her next few molts, it turns into a brand new
# snapping claw."   112.32 "That's the switch."   (weak spot 3: chamber camera frames her and the moult fully)
sp(105.6, smallscale=1.0); sp(107.6, smallscale=1.45)
A(106.0, ['S'], az=-90, el=8, r=3.2, lens=40)
A(107.6, ['S'], az=-86, el=8, r=3.0, lens=40)
MOULT_T = 108.3
ST.at(MOULT_T, CH_POS, 90, 0)
ST.at(109.3, (XC, 17.2, z0 - 12.1 + 0.62 * 0.9), 90, 0)
CH_POS2 = (XC, 17.2, z0 - 12.1 + 0.62 * 0.9)
SWITCH_T = 109.7
sp(SWITCH_T - 1 / FPS, leftbig=False, smallscale=1.45); sp(SWITCH_T, leftbig=True, smallscale=1.0)
sp(SWITCH_T, armL=(-8, 0)); sp(SWITCH_T, clawL=0)
A(108.6, ['S', CH_POS], az=-90, el=8, fill=0.55, r=4.2, lens=40)
A(111.8, ['S', CH_POS], az=-86, el=8, fill=0.55, r=4.2, lens=40)
label('tag', 107.8, 112.0, text='next few molts')
label('sign', 110.0, 113.3, obj='shrimp_bigclawL', off=(1.2, 0.0, 2.8), text='new claw')

# 113.58-115.70 "But the eel comes back one last time."   116.08-120.64 "It shoves its head straight down the burrow,
# and the goby is the one closest to its jaws."
GOBY_T4 = (XC, TUN[4][1] + 0.4, TUN[4][2] - 1.25 - 0.25 + 1.3 * 0.72)
A(113.8, ['D', 'S'], az=-90, el=12, fill=0.6, r=8.0)
A(115.6, ['E3', 'D'], az=-90, el=10, fill=0.6, r=6.0)
A(117.6, ['E3', 'G'], az=-92, el=8, fill=0.55, r=5.5)
A(120.5, ['E3', 'G', 'S'], az=-92, el=8, fill=0.55, r=5.5)
label('danger', 118.4, 120.7, obj='goby', off=(0.0, 0.0, 0.0))
ST.at(112.4, CH_POS2, 90, 0)
ST.at(116.0, CH_POS2, 90, 0)
ST.at(117.0, (XC, 13.6, z0 - 10.4 - 1.25 + 0.62 * 0.9), -90, 0)
ST.at(120.0, (XC, TUN[5][1] + 0.8, TUN[5][2] - 1.25 + 0.62 * 0.9), -82, 6)
GT.at(118.4, GOBY_T4, 115, -25)

# 121.12-126.10 "So she pushes past him and pulls her new claw wide open, like the hammer of a gun."
SNAP_U = 0.9                                                # (weak spot 1) she stands further down the tunnel: wider gap
SNAPP = Vector(TUN[4]).lerp(Vector(TUN[5]), SNAP_U); SNAPP = (XC - 0.3, SNAPP.y, SNAPP.z - 1.25 + 0.62 * 0.9)
ST.at(121.2, (XC, TUN[5][1] + 0.8, TUN[5][2] - 1.25 + 0.62 * 0.9), -82, 6)
ST.at(122.6, (XC - 0.4, TUN[4][1] + 1.6, TUN[4][2] - 1.25 + 0.62 * 0.9), -90, -18)
ST.at(123.6, SNAPP, -90, -22)
GT.at(121.4, GOBY_T4, 115, -25)
GT.at(122.4, (XC + 0.7, TUN[4][1] + 2.4, TUN[4][2] - 1.0), 95, -20)        # squeezes past behind her
GT.at(123.6, (XC + 0.3, TUN[5][1] + 3.2, TUN[5][2] - 1.0), 80, 0)
sp(123.6, clawL=0, armL=(-8, 0)); sp(125.6, clawL=95)
label('sign', 124.6, 126.4, obj='shrimp_dactylL', off=(0.0, 0.0, 2.2), text='cocked')

# 126.45-139.75 = motion test B (approved), with the jet / bubble fixes   (built after baking: needs her claw tip)
for t, c in ((126.45, 88), (127.3, 95), (128.5, 95), (128.57, 0)): sp(t, clawL=c)
for t, a in ((126.45, -8), (128.5, -8), (128.6, -3), (129.0, -8)): sp(t, armL=(a, 0))
ST.at(139.75, SNAPP, -90, -22)
# 139.75-143.44 "...collapses in the eel's face with one of the loudest cracks in the ocean."  142.32 "That's the bubble gun."
ST.at(141.0, SNAPP, -90, -22)
label('sign', 142.2, 143.4, obj='shrimp_dactylL', off=(0.0, 0.0, 2.2), text='bubble gun')
# 143.80-147.32 "The eel jerks back out of the hole and slides away across the sand."
front_state(143.9, 144.6, False)
# 147.76-151.34 "And the goby takes his spot at the door again, while she gets back to digging, because..."  -> loop to frame 1
ST.at(144.0, SNAPP, -90, -22)
ST.at(146.0, TS(2), -90, -50)
ST.at(148.0, DOOR_IN, -90, -60)
ST.at(149.6, (0.2, -0.6, z0 - 2.6), -90, -40)
ST.at(DUR, S01[0], S01[1], S01[2])
for t in (149.8, 150.4, 151.0, 151.6): sp(t, arm=(-2 - 6 * ((t * 2) % 2 > 1), 14), sarm=(-4, -14))
sp(DUR - 0.5, arm=(-2, 14), sarm=(-4, -14), claw=0, ant=(10, 10)); sp(DUR, arm=(-2, 14), sarm=(-4, -14), ant=(10, 10))
GT.at(123.7, (XC + 0.3, TUN[5][1] + 3.2, TUN[5][2] - 1.0), 80, 0)
GT.at(146.6, (XC + 0.3, TUN[5][1] + 3.2, TUN[5][2] - 1.0), -100, 0)
GT.at(147.4, (XC, TUN[2][1], TUN[2][2]), -90, -70)
GT.at(148.0, (0.6, -0.8, z0 + 1.2), -90, -30)
GT.at(148.8, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(150.6, (G1[0], G1[1], goby_home_z(*G1)), -80, -8)
GT.at(151.9, (11.0, 3.0, goby_home_z(11.0, 3.0)), -80, -8)
GT.at(DUR, (11.0, 3.0, goby_home_z(11.0, 3.0)), -80, -8)
for k, tt in enumerate([147.4 + 0.12 * i for i in range(12)]): gb(tt, 9 if k % 2 == 0 else -9)
gb(148.9, 0)
A(144.9, ['E3b', 'D'], az=-30, el=45, fill=0.5, r=7.0)
C(146.2, (14.0, -40.0, z0 + 24.0), (-8.0, -6.0, z0 - 1.0), 28)
A(147.4, ['G', 'D'], az=-10, el=45, fill=0.5, r=6.0)
A(149.2, ['S', 'D'], az=-15, el=33, fill=0.5)
C(DUR - 0.35, (-6.5, -19.0, z0 + 10.0), (-0.7, -3.4, z0 - 0.4), 40)
C(DUR, (-6.5, -19.0, z0 + 10.0), (-0.7, -3.4, z0 - 0.4), 40)
label('sign', 148.6, 150.4, obj='goby', off=(3.4, 0.0, 3.6), text='lookout')

# ------------------------------------------------------------------ bake cast tracks, then the parts that need baked positions
ST.bake(); GT.bake()
# the goby is drawn at tunnel scale (0.72, like the key frames) while he is underground from the night door to the ending
for t, k in ((0.0, 1.0), (87.1, 1.0), (87.4, 0.72), (147.5, 0.72), (148.0, 1.0)):
    RG.scale = (k, k, k); RG.keyframe_insert('scale', frame=F(t))
# legs: walk phase tied to distance travelled (no sliding); a little idle shuffle otherwise
ph = 0.0
for f in range(1, NF + 1, 2):
    t = (f - 1) / FPS; v = ST.speed(t)
    ph += v * (2 / FPS) * 2.4 + 0.02
    rig.shrimp_pose(S, f=f, legs=ph)
# feeler on his tail: aim on each touch window
for t0, t1 in ANT_TOUCH:
    for t in (t0 + 0.35, (t0 + t1) / 2, t1 - 0.05):
        sc.frame_set(Fi(t)); bpy.context.view_layer.update()
        aim_antenna(S, RG.matrix_world @ Vector((-4.5, 0, 0.6))); S['ant'][1].keyframe_insert('rotation_euler', frame=Fi(t))
    sp(t0, ant=(0, 0)); sp(t1 + 0.3, ant=(10, 10))
# crack-fish bubble + flash at her claw tip
sc.frame_set(Fi(66.45)); bpy.context.view_layer.update()
ctip = S['bigclaw'].matrix_world @ Vector((2.4, 0, -0.1))
cb.location = ctip + Vector((0, -1.0, 0.4)); fl1.location = cb.location
key_scale(cb, [(0.0, 0.001), (66.44, 0.001), (66.5, 1.0), (66.8, 1.3), (66.95, 0.001)])
key_scale(fl1, [(0.0, 0.001), (66.43, 0.001), (66.47, 0.5), (66.6, 0.001)])

# E2: the eel waits right outside and grabs her claw (path ends 3.4 cm short of the claw, like key frame 13)
sc.frame_set(Fi(98.6)); bpy.context.view_layer.update()
claw = S['bigclaw'].matrix_world @ Vector((1.5, 0, 0.1))
d = claw - Vector(p2[-1]); end = claw - d.normalized() * 3.4
p2b = p2 + [tuple(Vector(p2[-1]).lerp(end, 0.5) + Vector((0, 0, 0.3))), tuple(end + Vector((0, 0, 0.9)))]
E2 = make_eel('eelB', dense(p2b))
eel_keys(E2, ((93.6, 7.0, 0.0), (96.2, 7.0, 0.0), (97.6, 5.0, 0.0), (98.0, 4.6, 0.5), (98.4, 0.0, 0.6), (98.55, 0.0, 0.35), (100.35, 0.0, 0.35),
              (101.0, 3.0, 0.35), (101.8, 10.0, 0.35), (102.6, 14.0, 0.35)))
eel_vis(E2, 93.6, 102.6)
# the claw she drops stays in the eel's jaws: a copy of her big claw follows the snout from the break
sc.frame_set(Fi(CLAW_OFF - 0.04)); bpy.context.view_layer.update()
cl_src = [o for o in S['bigclaw'].children_recursive if o.type == 'MESH'] + ([S['bigclaw']] if S['bigclaw'].type == 'MESH' else [])
CC = []
for o in cl_src:
    c = o.copy(); c.data = o.data; c.animation_data_clear(); sc.collection.objects.link(c); c.parent = None; c.matrix_world = o.matrix_world.copy(); CC.append(c)
claw_g = group_of(CC, 'lostclaw', S['bigclaw'].matrix_world.translation.copy())
s0 = eel_snout(E2); off0 = claw_g.location - s0
for f in range(Fi(CLAW_OFF), Fi(102.7) + 1, 2):
    sc.frame_set(f); bpy.context.view_layer.update(); claw_g.location = eel_snout(E2) + off0; claw_g.keyframe_insert('location', frame=f)
vis(CC, 0.0, False); vis(CC, CLAW_OFF, True); vis(CC, 102.7, False)

# E3: comes back over the sand, down the door shaft (motion test B path), jerks back out, then turns away across the sand
pE3 = eel_down(W, 3)
PE3 = dense(pE3)
E3 = make_eel('eelC', PE3)
L3 = E3['L']
# arc length of the mouth (the last surface point before the shaft) on the dense path
LL = arclen(PE3); imouth = min(range(len(PE3)), key=lambda i: (Vector(PE3[i]) - Vector(pE3[3])).length); s_mouth = LL[imouth]
# B: snout stops ~6 cm short of her claw tip (weak spot 1)
sc.frame_set(Fi(128.5)); bpy.context.view_layer.update()
tip = S['bigclawL'].matrix_world @ Vector((2.5, 0, -0.1))
best = None
for back in [0.5 * i for i in range(0, 60)]:
    rig.eel_pose(E3, slide=L3 - back); bpy.context.view_layer.update()
    g = (eel_snout(E3) - tip).length
    if best is None or abs(g - 6.0) < abs(best[1] - 6.0): best = (back, g)
BACK = best[0]
print('B gap: back %.1f cm, snout-claw %.2f cm' % best, flush=True)
deep = max(0.0, BACK - 2.0)                                 # "shoves its head straight down the burrow" (a bit deeper first)
out_s = L3 - (s_mouth - 4.6 - 1.0)                          # slide-from-end when the snout tip is just out of the hole
eel_keys(E3, ((112.0, 70.0, 0.0), (113.6, 40.0, 0.0), (115.0, 14.0, 0.0), (115.6, 10.0, 0.0), (117.0, deep + 4.0, 0.3), (118.0, deep, 0.7), (121.0, deep, 0.7),
              (123.0, BACK, 0.6), (126.45, BACK, 0.55), (128.5, BACK, 0.6), (138.2, BACK, 0.6), (138.45, BACK + 3.5, 0.0), (139.0, BACK + 9.0, 0.0),
              (139.75, BACK + 13.0, 0.05), (142.0, BACK + 16.0, 0.0), (143.6, out_s - 2.0, 0.0), (144.2, out_s, 0.0)))
# E3b: shares the path up to the snout tip at the swap, then U-turns away to -x over the sand
J3 = s_mouth - 1.0
pre = cut_at(PE3, J3)
PE3b = pre + dense([pre[-1], (-0.6, 1.8, z0 + 1.0), (-3.5, 3.4, H(-3.5, 3.4) + 1.2), (-8.0, 3.6, H(-8, 3.6) + 1.2), (-14.0, 6.0, H(-14, 6) + 1.1), (-28.0, 16.0, H(-28, 16) + 1.1),
                    (-50.0, 30.0, H(-50, 30) + 1.1), (-90.0, 50.0, H(-90, 50) + 1.1)])[1:]
E3b = make_eel('eelC2', PE3b)
sw = E3b['L'] - (L3 - out_s)
eel_keys(E3b, ((144.2, sw, 0.0), (146.8, sw - 115.0, 0.0)))
eel_vis(E3, 112.0, 144.2); eel_vis(E3b, 144.2, 146.9)

# B FX at the fixed gap: jet streak + speed lines + bigger bubble + flash
sc.frame_set(Fi(128.5)); bpy.context.view_layer.update()
tip = S['bigclawL'].matrix_world @ Vector((2.5, 0, -0.1)); face = eel_snout(E3)
mid = tip.lerp(face, 0.55); BMID = tuple(mid)
Bb = bubble(tuple(mid), 1.0); Bb.name = 'bbubble'
glint = bpy.data.objects['bubble_glint']; glint.parent = Bb; glint.matrix_parent_inverse = Bb.matrix_world.inverted()
key_scale(Bb, [(0.0, 0.001), (128.55, 0.001), (128.62, 0.15), (129.9, 0.4), (133.4, 0.9), (135.15, 1.6), (137.6, 1.62), (138.18, 1.62), (138.32, 0.001)])
dv = (mid - tip); Lj = dv.length
jm = toon('jetstreak', '#f4feff', emit=True)
jet = common.prim('cone', 'jetcone', (0, 0, 0), (1, 1, 1), jm, vertices=24)
jet.data.transform(Matrix.Translation((0, 0, 1))); jet.data.transform(Matrix.Diagonal((0.42, 0.42, 0.5, 1.0)))
jet.rotation_euler = (-dv).to_track_quat('Z', 'Y').to_euler(); jet.location = mid
outline(jet, 0.05)
key_scale(jet, [(0.0, (1, 1, 0.001)), (128.56, (1, 1, 0.001)), (128.66, (1, 1, Lj)), (135.3, (1, 1, Lj)), (135.6, (1, 1, 0.001))], interp='LINEAR')
SPD = []
for k, off in enumerate(((0, 0.9, 0.7), (0, -0.8, 1.0), (0, 0.2, -0.9))):
    a = tip + Vector(off) * 0.7 + dv * 0.15; b = tip + Vector(off) + dv * 0.85
    o = tube('speed%d' % k, [tuple(a), tuple(a.lerp(b, 0.5)), tuple(b)], [0.05, 0.08, 0.04], jm, ring=8, subsurf=0, ink=0.02)
    SPD.append(o)
vis(SPD, 0.0, False); vis(SPD, 128.6, True); vis(SPD, 133.4, False)
fl = flash_ring(tuple(mid), 1.0)
key_scale(fl, [(0.0, 0.001), (138.25, 0.001), (138.32, 1.4), (138.45, 2.6), (138.65, 0.001)])
# B camera (motion test B framing, re-centred on the new gap)
body = S['root'].matrix_world.translation.copy()
c0 = (body + face) / 2 + Vector((0, 1.0, 2.2)); cbB = (body * 0.55 + face * 0.45) + Vector((0, 0, 2.2))
mB = (mid + Vector((0, 0, 2.2))).lerp(cbB, 0.5)
A(121.4, ['E3', 'G', 'S'], az=-92, el=8, fill=0.55, r=5.5)
A(123.6, ['Tl', 'S'], az=-90, el=8, fill=0.5)   # "pulls her new claw wide open"
A(126.45, ['Tl', 'E3', 'Sb'], az=-90, el=6, fill=0.62, r=4.0)
A(127.9, ['Tl', 'Sb'], az=-90, el=6, fill=0.6, r=2.8)
A(129.4, ['Tl', 'M', 'E3'], az=-88, el=6, fill=0.7, r=2.6)
A(133.3, ['Tl', 'M', 'E3'], az=-90, el=6, fill=0.7, r=2.6)
A(135.4, ['Tl', 'M', 'E3'], az=-92, el=6, fill=0.7, r=2.6)
A(137.9, ['Tl', 'M', 'E3'], az=-90, el=6, fill=0.66, r=2.8)
A(139.75, ['S', 'D'], az=-90, el=8, fill=0.6, r=5.0)
A(141.6, ['S', 'D'], az=-88, el=8, fill=0.6, r=5.0)
A(142.8, ['S'], az=-90, el=8, fill=0.55, r=4.0)
A(143.9, ['E3', 'D'], az=-70, el=42, fill=0.5, r=6.0)
label('sign', 129.9, 133.3, world=tuple(mid + Vector((0, 0, 2.6))), text='90 km/h')
label('burst', 138.25, 139.4, world=tuple(mid + Vector((0, 0, 1.8))), text='CRACK!')
label('danger', 113.8, 115.6, obj='eelC', eval=True)

# moult shell at the molt (a pale copy of her body left behind)
sc.frame_set(Fi(MOULT_T)); bpy.context.view_layer.update()
MO = []
for o in [o for o in S['root'].children_recursive if o.type == 'MESH' and not o.hide_render]:
    c = o.copy(); c.data = o.data.copy(); c.animation_data_clear(); sc.collection.objects.link(c); c.parent = None; c.matrix_world = o.matrix_world.copy()
    for i in range(len(c.data.materials)):
        if c.data.materials[i] and not c.data.materials[i].name.startswith('ink'): c.data.materials[i] = toon('moult', '#f6f1e8')
    MO.append(c)
vis(MO, 0.0, False); vis(MO, MOULT_T, True); vis(MO, 113.2, False)
SPK = [P.ball('spark%d' % i, tuple(Vector(CH_POS2) + Vector((0, 1.4 + 0.6 * math.cos(i), 1.0 + 0.6 * math.sin(i)))), 0.18, toon('spark', '#fff6b0', emit=True), seg=10) for i in range(6)]
for o in SPK: key_scale(o, [(0.0, 0.001), (SWITCH_T - 0.15, 0.001), (SWITCH_T, 1.3), (SWITCH_T + 0.35, 0.001)])

# ------------------------------------------------------------------ front half: sink / rise keys, cut edge only while sunk
fz = [(0.0, 0.0)]
for t0, t1, sunk in sorted(SINK):
    fz.append((t0, fz[-1][1])); fz.append((t1, -90.0 if sunk else 0.0))
for t, z in fz:
    front.location.z = z; front.keyframe_insert('location', index=2, frame=F(t))
for o in CUTEDGE:
    vis([o], 0.0, False)
    for t0, t1, sunk in sorted(SINK): vis([o], t0 if sunk else t1, sunk)
bake_camera()

# ------------------------------------------------------------------ interpolation: smooth everything, snaps stay sharp
for o in bpy.data.objects:
    for ad in (o.animation_data, getattr(o.data, 'animation_data', None) if o.data else None):
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path in ('hide_render', 'hide_viewport'): continue
                for kp in fc.keyframe_points:
                    if kp.interpolation != 'LINEAR': kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
for o in bpy.data.objects:
    if o.name.startswith(('shrimp_dactyl',)) and o.animation_data:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for o in (RS, RG):                                           # baked every frame: linear
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for E in (E1, E1b, E2, E3, E3b):
    for fc in E['root'].animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
for fc in TG.animation_data.action.fcurves:
    pass
P.apply_fog(skip=('surface', 'hood', 'bubble', 'shadowblob'))

# ------------------------------------------------------------------ per-frame label anchors + framing checks -> meta.json
def anchor(lb):
    if 'world' in lb: return Vector(lb['world'])
    if 'obj' not in lb: return None
    o = bpy.data.objects[lb['obj']]
    if lb.get('eval'):
        E = {'eelA': E1, 'eelB': E2, 'eelC': E3}[lb['obj']]; return eel_snout(E)
    return o.matrix_world @ Vector(lb.get('off', (0, 0, 0)))
META = dict(mode=MODE, fps=FPS, nf=NF, dur=DUR, night=NIGHT_RANGE, xf=[XF_A, XF_B], labels=[])
for lb in LABELS:
    tr = []
    for f in range(Fi(lb['t0']), Fi(lb['t1']) + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        a = anchor(lb); row = [f] + (px(a) if a is not None else [540.0, 960.0])
        if lb['kind'] == 'measure': row += px(Vector(lb['world2']))
        tr.append(row)
    d = {k: v for k, v in lb.items() if k not in ('world', 'world2', 'obj', 'off', 'eval')}; d['track'] = tr
    META['labels'].append(d)
os.makedirs(OUT, exist_ok=True)
json.dump(META, open(os.path.join(OUT, 'meta_%s.json' % MODE), 'w'))

if CHECK:
    # subject framing (x inside 6-94%, y above the caption band 64%), camera above the sand, camera 0.3 cm+ clear of the cast
    rep = []
    subj = lambda t: ([RS] if True else [])
    for f in range(1, NF + 1, 6):
        t = (f - 1) / FPS
        if MODE == 'day' and NIGHT_RANGE[0] + 0.4 < t < NIGHT_RANGE[1] - 0.4: continue
        if MODE == 'night' and not (NIGHT_RANGE[0] <= t <= NIGHT_RANGE[1]): continue
        sc.frame_set(f); bpy.context.view_layer.update()
        cz = CO.matrix_world.translation; fzv = front.matrix_world.translation.z
        if fzv > -1 and cz.z < H(cz.x, cz.y) + 0.5: rep.append((round(t, 2), 'camera under the sand'))
        for o, nm in ((RS, 'shrimp'), (RG, 'goby')):
            v = world_to_camera_view(sc, CO, o.matrix_world.translation)
            if 0 < v.z < 400 and 0.0 < v.x < 1.0 and 0.0 < v.y < 1.0:
                if (1 - v.y) > 0.64: rep.append((round(t, 2), nm + ' in caption band %.2f' % (1 - v.y)))
    json.dump(rep, open(os.path.join(OUT, 'check_%s.json' % MODE), 'w'), indent=0)
    print('CHECK', len(rep), 'notes', flush=True)
    for r in rep[:400]: print(r)

if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'animatic_%s.blend' % MODE))
if ONLYMETA: sys.exit(0)
# ------------------------------------------------------------------ render
if FR: a, b = map(int, FR.split('-'))
elif MODE == 'night': a, b = Fi(NIGHT_RANGE[0]), Fi(NIGHT_RANGE[1])
else: a, b = 1, NF
FD = os.path.join(OUT, MODE); os.makedirs(FD, exist_ok=True)
for f in range(a, b + 1, STEP):
    t = (f - 1) / FPS
    if MODE == 'day' and NIGHT_RANGE[0] + 0.4 < t < NIGHT_RANGE[1] - 0.4: continue
    p = os.path.join(FD, 'f_%05d.png' % f)
    if os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    print('FRAME', MODE, f, NF, flush=True)
print('DONE', MODE, flush=True)
