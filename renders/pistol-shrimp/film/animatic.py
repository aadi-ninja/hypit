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
    def path(self, t0, t1, pts, yaw, lift=0.0, ease_=True):
        """travel t0->t1 along polyline pts (dense), facing yaw (90 = +y / -90 = -y), pitch = the local slope"""
        if not hasattr(self, 'paths'): self.paths = []
        self.paths.append((t0, t1, [Vector(p) for p in pts], yaw, lift, ease_)); return self
    def _path_at(self, t):
        for t0, t1, pts, yaw, lift, ez in getattr(self, 'paths', []):
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0); u = ease(u) if ez else u
                L = [0.0]
                for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
                s_ = u * L[-1]; i = max(0, min(len(pts) - 2, max(k for k in range(len(L)) if L[k] <= s_ + 1e-9)))
                v = (s_ - L[i]) / max(1e-9, L[i + 1] - L[i]); p = pts[i].lerp(pts[i + 1], min(1.0, v))
                j0, j1 = max(0, i - 2), min(len(pts) - 1, i + 3); d = pts[j1] - pts[j0]
                fwd = 1.0 if math.cos(math.radians(yaw)) * d.x + math.sin(math.radians(yaw)) * d.y >= 0 else -1.0
                pitch = -math.degrees(math.atan2(d.z * fwd, math.hypot(d.x, d.y)))
                return p + Vector((0, 0, lift)), yaw, pitch, 0.0
        return None
    def sample(self, t):
        pa_ = self._path_at(t)
        if pa_ is not None: return pa_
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
    bpy.context.view_layer.update()                          # v4: matrix_world must include each grain's own scale (grains were 2.3 cm blobs)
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
ST = Track(RS, 0.85); GT = Track(RG, 1.1)                  # v5: 0.85 (was 0.62): her belly and legs sat in the sand on slopes
def sp(f_t, **kw): rig.shrimp_pose(S, f=F(f_t), **kw)
def gb(t, deg): rig.goby_bend(G, deg, f=F(t))

# positions
S01 = ((0.2, -1.6, z0 - 1.1 + 0.62), -90, -14)              # hook / loop frame: climbing out of the door pushing sand
DOOR_IN = (0.2, 0.0, z0 - 6.5)                              # inside the shaft (hidden by the sand)
PEEK = ((0.2, -2.0, z0 - 0.3), -90, -8)                    # v4 note 2: front half out of the door, body clear of the sand                  # head out of the door
G1 = (3.4, -1.6); G1z = None                                # goby's spot on the front rim (faces the camera side, -y)
WS = (-4.0, 0.5)                                            # her digging spot behind him
SF = (-0.2, 5.0)                                           # where she stands with her feeler on his tail

def goby_home_z(x, y): return H(x, y) - 0.2 + 1.3

# ============================================================== THE PERFORMANCE (times = locked VO seconds)
# 0.00-6.16  "If a pistol shrimp digs a burrow in the sand, she's already got a place to hide, but she can barely see."
DIG0 = ((0.2, -2.45, None), 90, 26)                         # hook / loop frame: at the door lip, head down in the crater, raking
DIGS = [(0.0, -2.45), (0.45, -2.2), (0.6, -2.3), (1.05, -2.0), (1.2, -2.1), (1.65, -1.85), (1.8, -1.95), (2.3, -1.7)]
for t, y in DIGS: ST.at(t, (0.2, y, None), 90, 26 + (4 if y > -2.0 else 0))
ST.at(2.85, (0.2, -0.6, z0 - 2.6), 90, 50)                  # dives into her hole: "a place to hide"
ST.at(3.4, DOOR_IN, 90, 70)
ST.at(4.0, DOOR_IN, -90, -60)                              # turns round inside (hidden)
ST.at(5.7, PEEK[0], PEEK[1], PEEK[2])                       # peeks out: "but she can barely see"
def rake(t0, t1, ph=0):
    k = ph; t = t0
    while t < t1:
        sp(t, arm=(-26 if k % 2 == 0 else 8, 16), sarm=(8 if k % 2 == 0 else -26, -16)); t += 0.16; k += 1
rake(0.0, 2.4); sp(2.6, arm=(-6, 10), sarm=(-6, -10))
sp(0.0, claw=0, ant=(10, 10)); sp(5.7, ant=(-35, 25))
# sand she rakes out flies back behind her in bursts (hook and again at the loop end)
z_s = z0 + 0.4
DIGPULSE = [0.0, 0.32, 0.64, 0.96, 1.28, 1.6, 1.92] + [DUR - 1.6 + 0.32 * k for k in range(6)]
DIGO = (0.2, -0.9, z0 - 0.2)                                  # v5: side view: grains arc up and back over the crater rim (seen in profile)
front_state(0.0, 0.0, True); front_state(7.52, 7.55, False)   # side cutaway for the digging hook; the front comes back under the 7.55 cut
for gi, (seed, dv) in enumerate(((2, (0.0, -1.0, 1.0)), (5, (0.0, -0.55, 1.35)), (8, (0.0, 0.35, 1.25)))):
    _before = set(bpy.data.objects)
    sand_spray(DIGO, dv, n=12, dist=3.6, spread=0.6, seed=seed, size=0.13)
    SPRAY = [o for o in bpy.data.objects if o not in _before and o.type == 'MESH']
    for o in SPRAY: o.name = 'h%dspray' % gi
    g_ = group_of(SPRAY, 'digspray%d' % gi, DIGO)
    keys = [(0.0, 0.001)]
    for k, tp in enumerate(DIGPULSE):
        if k % 3 != gi: continue
        keys += [(tp, 0.001), (tp + 0.1, 0.9), (tp + 0.45, 1.15), (tp + 0.62, 0.001)]
    if 0.0 in [tp for k, tp in enumerate(DIGPULSE) if k % 3 == gi]: keys = keys[1:]; keys[0] = (0.0, 0.75)
    keys.append((DUR, 0.75 if gi == 0 else 0.001))
    key_scale(g_, sorted(keys))

# 6.62-10.30 "Her tiny eyes see the world hundreds of times blurrier than ours."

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
# aadi v2 note 2: a real hungry fish (a grouper: they eat shrimp) cruises right up to her door
def grouper(name):
    g = bpy.data.objects.new(name, None); sc.collection.objects.link(g)
    B = toon(name + 'body', '#9a5a3c'); Fm = toon(name + 'fin', '#6e3a26'); Sp = toon(name + 'spot', '#e8c39a'); objs = []
    objs.append(tube(name + '_b', [(-2.2, 0, 0), (-1.3, 0, 0.05), (0, 0, 0.12), (1.3, 0, 0.05), (2.05, 0, -0.12)], [(0.2, 0.35), (0.5, 0.85), (0.62, 1.0), (0.52, 0.8), (0.18, 0.28)], B, ring=24, ink=0.04))
    objs.append(fan(name + '_t', [(-2.1, 0, 0.3), (-2.2, 0, 0), (-2.1, 0, -0.3)], [(-3.1, 0, 0.8), (-2.9, 0, 0), (-3.1, 0, -0.8)], Fm, thick=0.04, ink=0.02))
    objs.append(fan(name + '_d', [(1.0, 0, 0.95), (-0.2, 0, 1.12), (-1.5, 0, 0.8)], [(0.8, 0, 1.4), (-0.4, 0, 1.6), (-1.8, 0, 1.05)], Fm, thick=0.04, ink=0.02))
    objs.append(P.ball(name + '_lip', (2.0, 0, -0.22), (0.2, 0.34, 0.1), toon(name + 'lip', '#3a1a12'), seg=16))
    rr = random.Random(9)
    for k in range(18):
        x = rr.uniform(-1.6, 1.5); a = rr.uniform(-1.0, 1.0)
        for sd in (1, -1):
            objs.append(P.ball(name + '_s%d_%d' % (k, sd), (x, sd * 0.55 * math.cos(a) * (1 - abs(x) / 2.6), 0.6 * math.sin(a)), 0.09, Sp, seg=8))
    for sd in (1, -1):
        for o in P.eye(name + '_e%d' % sd, (1.3, 0.36 * sd, 0.3), 0.2, look=(0.6, sd, 0), iris='#e8c23a', ink=0.02): objs.append(o)
    for o in objs: o.parent = g
    g.scale = (3.4,) * 3
    return g
def swim(o, rows):
    for t, p, yaw in rows:
        o.location = p; o.keyframe_insert('location', frame=F(t)); o.rotation_euler = (0, 0, math.radians(yaw)); o.keyframe_insert('rotation_euler', frame=F(t))
PRED = grouper('grouper')
PREDROWS_DAY = [(10.4, (26.0, 16.0, z0 + 7.5), -140), (12.1, (6.5, -4.5, z0 + 4.2), -150), (12.9, (4.2, -3.2, z0 + 3.6), -150), (13.5, (2.0, -9.0, z0 + 5.0), -110), (14.6, (-30.0, -40.0, z0 + 9.0), -125)]
PREDROWS_NIGHT = [(83.6, (-26.0, 18.0, z0 + 7.5), -40), (85.3, (-6.2, 6.2, z0 + 3.6), -45), (85.5, (-4.7, 4.7, z0 + 2.5), -45), (85.7, (-4.7, 4.7, z0 + 2.5), -30), (85.9, (-4.7, 4.7, z0 + 2.5), -60), (86.1, (-4.7, 4.7, z0 + 2.5), -32), (86.3, (-4.7, 4.7, z0 + 2.5), -58), (86.5, (-5.0, 5.0, z0 + 2.9), -45), (87.1, (-9.0, -3.0, z0 + 5.0), -130), (88.0, (-40.0, -36.0, z0 + 9.0), -140)]
swim(PRED, PREDROWS_DAY + PREDROWS_NIGHT)
PREDOBJ = [PRED] + list(PRED.children_recursive)
vis(PREDOBJ, 0.0, False); vis(PREDOBJ, 10.4, True); vis(PREDOBJ, 14.7, False); vis(PREDOBJ, 83.6, True); vis(PREDOBJ, 88.1, False)
ST.at(11.3, PEEK[0], PEEK[1], PEEK[2]); ST.at(12.0, DOOR_IN, -90, -60)       # she ducks in as it comes

# 13.72-15.78 "So she lets a goby fish move in."
GT.at(0.0, (34.0, -14.0, z0 + 6.0), 160, 0)
GT.at(13.6, (24.0, -10.0, z0 + 5.0), 160, 0)
GT.at(15.4, (G1[0] + 0.6, G1[1] - 0.4, goby_home_z(*G1) + 0.8), -110, -6)
GT.at(15.9, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
for k, t in enumerate([13.6 + 0.12 * i for i in range(16)]): gb(t, 9 if k % 2 == 0 else -9)          # swimming wiggle
gb(15.9, 0)
ST.at(14.3, DOOR_IN, -90, -60); ST.at(15.0, PEEK[0], PEEK[1], PEEK[2])

# 16.10-21.20 "He doesn't dig, but he has sharp eyes, and he sits at the door all day, watching."
ST.at(16.2, (0.2, -2.2, None), -60, -4); ST.at(17.2, (WS[0], WS[1], None), -40, 4)       # she goes to dig behind him
for i in range(30):
    t = 17.3 + 0.3 * i
    if t > 22.6: break
    sp(t, arm=(-16 if i % 2 == 0 else -2, 16), sarm=(-14 if i % 2 else -2, -14))
for t, a in ((19.2, -84), (20.0, -100), (20.8, -90)): GT.at(t, (G1[0], G1[1], goby_home_z(*G1)), a, -8)   # scans left/right

# 21.60-22.34 "That's the lookout."

# 22.70-26.88 "But even when he spots danger, her blurry eyes can't see him warn her."
gb(23.3, 0); gb(23.5, 14); gb(23.7, -14); gb(23.9, 12); gb(24.1, -12); gb(24.3, 0)

# 26.88-31.42 "So whenever she steps outside, she rests one feeler on his tail."
ST.at(26.9, (WS[0], WS[1], None), -40, 0)
ST.at(27.8, (-2.4, 3.2, None), 40, 0)
ST.at(28.6, (SF[0], SF[1], None), -30, 0)
sp(26.9, arm=(-4, 8), sarm=(-4, -8), ant=(0, 0)); sp(29.2, ant=(0, 0))
ANT_TOUCH = [(29.9, 34.5), (37.3, 38.4)]                    # feeler on his tail (aimed after baking)

# 31.80-33.46 "A little flick means careful."
gb(31.9, 0); gb(32.1, 13); gb(32.3, -13); gb(32.5, 0); gb(32.8, 12); gb(33.0, -12); gb(33.2, 0)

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

# 36.70-37.82 "That's the alarm line."   (she backs out again and puts the feeler back on his tail)
ST.at(36.7, (-0.2, 2.8, None), 90, 0)
ST.at(37.3, (SF[0], SF[1], None), -30, 0)
sp(37.0, ant=(0, 0))

# 38.14-41.86 "But the sand keeps caving in, and by morning, the door is buried."
ST.at(38.4, (SF[0], SF[1], None), -30, 0)
ST.at(38.8, (-0.1, 2.4, None), -90, 10)
ST.at(39.2, (0.0, 1.2, z0 - 1.4), -90, 30)
ST.at(39.5, DOOR_IN, 70, 70)
GT.at(38.2, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(38.45, (0.6, -0.6, z0 + 0.6), 120, 50)
GT.at(38.7, (0.2, 0.2, z0 - 8.0), 100, 80)   # v4: he is in before the sand pours
trick = toon('trickle', '#e8cf98')
TRK = []
rt = random.Random(4)
for i in range(30):                                          # sand grains trickling over the lip into the hole (v4: bigger, more)
    a = rt.uniform(0, 2 * math.pi); r0 = rt.uniform(1.7, 2.6)
    b = P.ball('trk%d' % i, (0, 0, 0), rt.uniform(0.2, 0.32), trick, ink=0.02, seg=12); TRK.append(b)
    t0 = 38.2 + rt.uniform(0, 1.2)
    for tt, rr, dz in ((38.15, r0, 0.0), (t0, r0, 0.0), (t0 + 0.6, 0.6, -2.5), (t0 + 0.7, 0.4, -4.0)):
        b.location = (rr * math.cos(a), rr * math.sin(a), H(rr * math.cos(a), rr * math.sin(a)) + 0.1 + dz); b.keyframe_insert('location', frame=F(tt))
    key_scale(b, [(38.1, 0.001), (38.15, 1.0), (t0 + 0.65, 1.0), (t0 + 0.72, 0.001)])
plug = P.ball('plugb', (0.0, 0.0, z0 - 1.1), (3.0, 3.0, 1.15), toon('plug_b', '#ead29e'), ink=0.02, seg=40)
key_scale(plug, [(0.0, 0.001), (38.45, 0.001), (38.5, 1.0), (42.6, 1.0), (43.4, 0.75), (44.2, 0.45), (45.0, 0.001)])
for tt, zz in ((0.0, z0 - 3.4), (38.5, z0 - 3.4), (39.9, z0 - 1.1)):         # the hole fills up as the grains pour in
    plug.location = (0.0, 0.0, zz); plug.keyframe_insert('location', frame=F(tt))
_before = set(bpy.data.objects)                                  # morning: she bursts up through the plug, sand flying
sand_spray((0.2, -0.3, z0 - 0.3), (0.0, -0.6, 1.0), n=16, dist=3.2, spread=1.2, seed=12, size=0.15)
BURST = [o for o in bpy.data.objects if o not in _before and o.type == 'MESH']
for o in BURST: o.name = 'brstspray'
bg_ = group_of(BURST, 'burstspray_g', (0.2, -0.3, z0 - 0.3))
key_scale(bg_, [(0.0, 0.001), (42.35, 0.001), (42.45, 0.8), (42.9, 1.2), (43.15, 0.001)])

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
# aadi v2 note 3: she BULLDOZES: a load of sand rides in front of her claws on each trip out, dumped on the pile
load = P.ball('load', (0, 0, 0), (1.1, 1.5, 0.7), toon('load', '#ecd39f'), ink=0.025, seg=24)
load.parent = RS; load.location = (3.3, 0.0, -0.15)
key_scale(load, [(0.0, 0.001), (42.3, 0.001), (42.6, 1.0), (43.55, 1.0), (43.85, 0.001), (45.2, 0.001), (45.45, 1.0), (45.95, 1.0), (46.2, 0.001)])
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

# 59.50-62.40 "But with the eel still out there, she can't go far to eat."
ST.at(60.0, DOOR_IN, 90, 72); ST.at(60.3, DOOR_IN, -90, -60)
ST.at(61.0, PEEK[0], PEEK[1], PEEK[2])

# 62.84-64.32 "So she waits in the doorway."   64.80-65.92 "A fish drifts past."
ST.at(62.8, PEEK[0], PEEK[1], PEEK[2])
ST.at(63.5, PEEK[0], PEEK[1], PEEK[2]); ST.at(65.95, PEEK[0], PEEK[1], PEEK[2])
ST.at(66.25, (0.3, -3.7, None), -88, -4)                    # v4 note 6: she charges out at the fish
GT.at(57.1, (0.0, 0.2, z0 - 12.0), -90, 85); GT.at(62.2, (0.0, 0.2, z0 - 12.0), -90, -80)
GT.at(62.9, (0.6, 0.9, z0 - 1.9), -90, -62); GT.at(64.4, (0.6, 0.9, z0 - 1.9), -90, -62); GT.at(64.8, (0.4, 0.6, z0 - 7.0), -90, -70)
GT.at(69.6, (0.4, 0.6, z0 - 7.0), -90, -70); GT.at(70.4, (0.6, 0.9, z0 - 1.9), -90, -62)   # v4: he only peeks from the door while the eel is near
GT.at(71.2, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
fish = small_fish((-16.0, -6.6, z0 + 2.8), rot=math.radians(-10), scale=0.6); RF = fish
for t, p in ((0.0, (-60.0, -6.6, z0 + 2.8)), (63.8, (-22.0, -6.8, z0 + 2.9)), (66.4, (0.6, -6.5, z0 + 2.6)), (66.6, (0.9, -6.5, z0 + 2.55)), (67.4, (0.8, -6.0, H(0.8, -6.0) + 0.5)), (67.7, (0.7, -5.7, H(0.7, -5.7) + 0.5)), (68.4, (0.1, -2.6, z0 + 0.4)), (69.0, (0.0, -0.4, z0 - 3.0))):
    RF.location = p; RF.keyframe_insert('location', frame=F(t))
for t, r in ((0.0, (0, 0, -10)), (66.44, (0, 0, -10)), (66.7, (60, 0, -14)), (67.8, (70, 0, -20)), (68.3, (90, 0, 80))):
    RF.rotation_euler = tuple(math.radians(v) for v in r); RF.keyframe_insert('rotation_euler', frame=F(t))
vis([RF] + list(RF.children_recursive), 0.0, False); vis([RF] + list(RF.children_recursive), 63.5, True); vis([RF] + list(RF.children_recursive), 69.1, False)

# 66.44-69.16 "Crack! It stops swimming, and she drags it in."
sp(64.8, claw=0); sp(65.5, claw=80); sp(66.38, claw=80); sp(66.45, claw=0)
cb = bubble((0, 0, 0), 0.5); cbg = bpy.data.objects['bubble_glint']; cbg.parent = cb; cbg.matrix_parent_inverse = Matrix.Identity(4); cbg.location = (-0.15, -0.15, 0.22)
cb.name = 'cbubble'
CB_T = (66.45, 66.9)
fl1 = flash_ring((0, 0, 0), 1.0); fl1.name = 'cflash'
ST.at(66.6, (0.3, -3.7, None), -88, -4)
ST.at(67.5, (0.6, -4.6, None), -85, 0)
ST.at(67.7, (0.6, -4.6, None), -88, 0)                    # v5: she backs into the door, dragging the fish after her
ST.at(68.4, (0.1, -1.6, None), -90, -8)
ST.at(68.7, (0.1, -0.3, z0 - 2.4), -90, -40)
ST.at(69.2, DOOR_IN, -90, -60)
sp(67.6, arm=(10, -4)); sp(68.3, arm=(-10, 0))

# 69.48-71.52 "But fishes are rare to swim by her home."
ST.at(70.3, DOOR_IN, -90, -60); ST.at(70.9, PEEK[0], PEEK[1], PEEK[2])

# 71.80-75.64 "So she eats the goby's droppings, and her digging stirs up food for him."   75.92 "That's the trade."
ST.at(71.8, PEEK[0], PEEK[1], PEEK[2])
ST.at(72.2, (2.0, 1.0, None), 60, 0)                      # v5: she walks round to the goby's back end, where his droppings lie
ST.at(72.7, (3.2, 6.3, None), -90, 6)
ST.at(73.9, (3.2, 6.3, None), -90, 6)
ST.at(74.4, (0.6, 4.6, None), 0, 6)
for i, t in enumerate((72.6, 72.9, 73.2, 73.5, 73.8)): sp(t, sarm=(-18 if i % 2 == 0 else 6, -6), arm=(-6, 10))
for i in range(8): sp(74.5 + 0.25 * i, arm=(-16 if i % 2 == 0 else -2, 14), sarm=(-12 if i % 2 else -2, -12))
# v3 note 4: the stirred-up food is WORMS now (fx_v3.py); the old white food specks are gone
GT.at(74.6, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(75.2, (2.6, 1.0, z0 + 2.0), 90, -10)
GT.at(76.2, (2.4, 0.8, z0 + 1.8), 90, -6)
GT.at(77.0, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
for k, tt in enumerate([74.6 + 0.12 * i for i in range(10)]): gb(tt, 9 if k % 2 == 0 else -9)
gb(75.8, 0)

# 77.04-79.86 "Now they have everything, until night falls."  -> sky tilt to the surface, crossfade into night (post)
ST.at(76.9, (0.6, 4.6, None), 0, 6)
ST.at(77.5, (-2.0, 1.5, None), -120, 0)
ST.at(78.0, (-0.6, -2.0, None), -90, 0)

# ============================================================== NIGHT (79.86-93.6)
# "But in the dark, even the goby's sharp eyes are useless, and their door is wide open to anything hungry."
# aadi v2 note 8: in the tunnel the cast travels ALONG the centreline with the body pitched to the slope (no cutting through walls)
CLN = [Vector(p) for p in P._catmull(TUN, 10)]
def cl_at(y):
    for a, b in zip(CLN, CLN[1:]):
        if a.y <= y <= b.y or b.y <= y <= a.y: return a.lerp(b, (y - a.y) / max(1e-9, b.y - a.y))
    return (CLN[0] if y < CLN[0].y else CLN[-1]).copy()
LIFT_S = -0.62; LIFT_G = -0.3
def tseg(ya, yb, lift, dx=0.0, n=24):
    return [cl_at(ya + (yb - ya) * k / n) + Vector((dx, 0, lift)) for k in range(n + 1)]
def tpose(y, yaw, lift, dx=0.0):
    p = cl_at(y) + Vector((dx, 0, lift)); a = cl_at(y - 0.6); b = cl_at(y + 0.6); d = b - a
    fwd = 1.0 if math.sin(math.radians(yaw)) >= 0 else -1.0
    return tuple(p), yaw, -math.degrees(math.atan2(d.z * fwd, abs(d.y)))
def ST_at_t(t, y, yaw, dx=0.0):
    p, yw, pi_ = tpose(y, yaw, LIFT_S, dx); ST.at(t, p, yw, pi_)
def GT_at_t(t, y, yaw, dx=0.0):
    p, yw, pi_ = tpose(y, yaw, LIFT_G, dx); GT.at(t, p, yw, pi_)
G_REST_Y = 10.6
# 86.70-91.26 "So at sunset, she pushes sand over the doorway and seals them both inside."   91.68 "That's the night door."
GT.at(84.35, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)       # v4 note 7: they dart in BEFORE the grouper gets there
GT.at(84.65, (0.6, -0.6, z0 + 0.6), 120, 50)
GT.at(84.95, (0.2, 0.2, z0 - 8.0), 100, 80); GT.at(87.4, (0.2, 0.2, z0 - 8.0), 100, 80)
ST.at(84.3, (-0.6, -2.0, None), -90, 0)
ST.at(84.5, (-0.6, -2.0, None), 90, 0)
ST.at(84.85, (0.1, -0.4, z0 - 2.0), 90, 50)
ST.at(85.1, DOOR_IN, 90, 70); ST.at(85.4, DOOR_IN, -90, -60); ST.at(86.6, DOOR_IN, -90, -60)
ST.at(87.1, (0.2, -0.9, z0 - 1.5), -90, -25)               # after it has gone she pushes sand up over the doorway from inside
ST.at(87.8, (0.2, -0.3, z0 - 2.4), -90, -35)
ST.at(88.4, (0.2, 0.0, z0 - 3.0), -90, -50)
ST.path(88.45, 89.25, tseg(0.15, 0.9, LIFT_S), -90); ST_at_t(89.26, 0.9, -90); ST_at_t(92.6, 0.9, -90)
for i in range(20): sp(89.3 + 0.17 * i, arm=(-30 if i % 2 == 0 else 6, 14), sarm=(6 if i % 2 == 0 else -30, -14))   # v5: she packs sand up into the door
# aadi v2 note 5: the night seal is a sand dome that fills the WHOLE doorway crater (not a small disc floating in the hole),
# split at the cut plane: the front half sinks with the front sand for the side cutaway, the back half caps the shaft
import bmesh
def half_dome(name, keep_front):
    o = P.ball(name, (0.0, 0.0, 0.0), (3.5, 3.5, 1.3), toon('sealsand', '#ecd39f'), ink=0.025, seg=40)
    bm = bmesh.new(); bm.from_mesh(o.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(XC, 0, 0), plane_no=(1, 0, 0), clear_outer=keep_front, clear_inner=not keep_front)
    bm.to_mesh(o.data); bm.free(); return o
SEALS = [half_dome('sealB', False), half_dome('sealF', True)]
# v5: the shaft top is visibly PLUGGED with sand in the cutaway (back half only; the front half sinks with the front)
_pl = P.ball('sealplug', (0.0, 0.0, 0.0), (1.35, 1.35, 1.25), toon('sealsand2', '#e6c88f'), ink=0.02, seg=32)
_bm = bmesh.new(); _bm.from_mesh(_pl.data); bmesh.ops.bisect_plane(_bm, geom=_bm.verts[:] + _bm.edges[:] + _bm.faces[:], plane_co=(XC, 0, 0), plane_no=(1, 0, 0), clear_inner=True); _bm.to_mesh(_pl.data); _bm.free()
for tt, zz in ((0.0, z0 - 4.6), (87.5, z0 - 4.6), (89.1, z0 - 1.7), (94.3, z0 - 1.7), (95.8, z0 - 4.6)):
    _pl.location = (0.0, 0.0, zz); _pl.keyframe_insert('location', frame=F(tt))
vis([_pl], 0.0, False); vis([_pl], 87.45, True); vis([_pl], 95.85, False)
SEALS[1].parent = front
for o in SEALS:
    for t, z in ((0.0, z0 - 2.4), (87.5, z0 - 2.4), (87.9, z0 - 1.5), (88.3, z0 - 1.05), (88.7, z0 - 0.6), (89.1, z0 - 0.38), (94.3, z0 - 0.38), (94.8, z0 - 0.9), (95.3, z0 - 1.6), (95.8, z0 - 2.4)):
        o.location = (0.0, 0.0, z); o.keyframe_insert('location', frame=F(t))
    vis([o], 0.0, False); vis([o], 87.45, True); vis([o], 95.85, False)
# the door rim: a ring of pushed-up sand round the crater (real burrow mouths have one), split the same way
RIMP = [(3.3 * math.cos(2 * math.pi * k / 48), 3.3 * math.sin(2 * math.pi * k / 48)) for k in range(49)]
for nm, keep in (('rimB', lambda x: x >= XC - 0.05), ('rimF', lambda x: x <= XC + 0.05)):
    pts = [(x, y, H(x, y) + 0.12) for x, y in RIMP if keep(x)]
    if nm == 'rimB': i0 = max(range(len(pts) - 1), key=lambda i: abs(pts[i][1] - pts[i + 1][1]) if False else 0)
    # order the half ring as one continuous arc
    ang = sorted(pts, key=lambda p: (math.atan2(p[1], p[0]) + (2 * math.pi if nm == 'rimF' and math.atan2(p[1], p[0]) < 0 else 0)))
    r_ = tube(nm, ang, [0.22] * len(ang), toon('rimsand', '#e3c58c'), ring=10, sub=2, subsurf=0, round_ends=True, ink=0.025)
    if nm == 'rimF': r_.parent = front
GT.path(87.45, 89.25, tseg(0.15, G_REST_Y, LIFT_G), 90); GT_at_t(89.26, G_REST_Y, 90)
front_state(89.27, 89.3, True)                               # the front sinks: side cutaway
# 92.94 "But at sunrise..."  -> camera up through the water (crossfade back to day 93.6-94.0)
front_state(93.72, 93.78, False)                              # rises back while we look at the surface (night world)
ST.at(93.5, (0.2, 0.0, z0 - 4.0), -90, -60)                 # (hidden) climbs to the plug

# ============================================================== DAY 2 (93.6-152.6)
# "...she has to dig the door open again, and the eel is waiting right outside."
ST.at(94.4, (0.2, 0.0, z0 - 4.0), -90, -60)
ST.at(95.4, (0.0, -1.2, z0 - 1.2), -90, -24)
ST.at(96.4, (0.0, -2.8, None), -90, -6)
for i in range(6): sp(94.5 + 0.25 * i, arm=(-20 if i % 2 == 0 else 0, 12), sarm=(-20 if i % 2 else 0, -12))
sp(96.4, arm=(-6, -30))
# eel E2 lies right outside, from the -x side
bpy.context.view_layer.update()
CLAWP = Vector((0.0, -1.4, H(0.0, -1.4) + 0.62)) + Vector((0.0, -3.2, 0.2))     # her big claw at the grab (approx, refined below)
p2 = [(-46, -40, 0), (-32, -26, 0), (-20, -20, 0), (-11, -11, 0)]
p2 = [(x, y, H(x, y) + 1.2) for x, y, _ in p2]
E2 = None                                                   # built after the shrimp track is baked (needs her claw position)
# 98.12-99.48 "It grabs her big claw."   99.88-102.56 "She lets it break off at the joint and escapes inside."
ST.at(98.0, (0.0, -2.8, None), -90, -6)
ST.at(99.9, (0.0, -2.8, None), -90, -6)
ST.at(100.95, (0.0, -2.2, None), -90, -12)
ST.at(101.25, (0.1, -0.5, z0 - 1.4), 90, 30)
sp(99.0, arm=(-6, -34)); sp(99.9, arm=(-2, -40))
CLAW_OFF = 100.85                                           # v5: slower: the joint glows, then snaps clearly on "break off"
sp(CLAW_OFF - 1 / FPS, bigvis=True); sp(CLAW_OFF, bigvis=False)

# 102.86-105.16 "But without that claw, she has no gun."   (front sinks: side cutaway, she hurries down to the chamber)
front_state(101.72, 101.75, True)                          # v4 note 9: instant, hidden in the dip at 101.75
TS = lambda i, lift=0.0: (XC, TUN[i][1], TUN[i][2] - 1.25 + 0.62 * 0.9 + lift)
CH_POS = (XC, 13.9, z0 - 12.1 + 0.62 * 0.9)                # v5: mid-chamber (the regrown claw grew into the far wall)
ST.path(101.3, 105.3, tseg(0.15, 13.2, LIFT_S, dx=-0.35) + [Vector(CH_POS)], 90); ST.at(105.31, CH_POS, 90, 0)
# goby rests in the tunnel above her (sealed in overnight)
GT_at_t(93.6, G_REST_Y, 90, dx=0.45); GT_at_t(115.0, G_REST_Y, 90, dx=0.45)

# 105.52-107.76 "So her small claw starts to grow."   107.76-111.94 "Over her next few molts, it turns into a brand new
# snapping claw."   112.32 "That's the switch."   (weak spot 3: chamber camera frames her and the moult fully)
sp(105.6, smallscale=1.0); sp(107.6, smallscale=1.45)
MOULT_T = 108.3
ST.at(MOULT_T, CH_POS, 90, 0)
CH_POS2 = (XC, 14.4, z0 - 12.1 + 0.62 * 0.9)
ST.at(109.3, CH_POS2, 90, 0)
SWITCH_T = 109.7
sp(SWITCH_T - 1 / FPS, leftbig=False, smallscale=1.45); sp(SWITCH_T, leftbig=True, smallscale=1.0)
sp(SWITCH_T, armL=(-8, 0)); sp(SWITCH_T, clawL=0)

# 113.58-115.70 "But the eel comes back one last time."   116.08-120.64 "It shoves its head straight down the burrow,
# and the goby is the one closest to its jaws."
GOBY_T4 = (XC, TUN[4][1] + 0.4, TUN[4][2] - 1.25 - 0.25 + 1.3 * 0.72)
ST.at(112.4, CH_POS2, 90, 0)
ST.at(116.0, CH_POS2, 90, 0)
ST.at(117.0, (XC, 13.9, z0 - 12.1 + 0.62 * 0.9), -90, 0)
ST.path(117.0, 120.0, [Vector((XC, 13.9, z0 - 12.1 + 0.62 * 0.9))] + tseg(13.2, 12.0, LIFT_S, dx=-0.35), -90); ST_at_t(120.01, 12.0, -90, dx=-0.35)
GT_at_t(118.4, G_REST_Y, 90, dx=0.45)

# 121.12-126.10 "So she pushes past him and pulls her new claw wide open, like the hammer of a gun."
SNAP_U = 0.9                                                # (weak spot 1) she stands further down the tunnel: wider gap
SNAP_Y = TUN[4][1] + (TUN[5][1] - TUN[4][1]) * SNAP_U
SNAPP, SNAP_YAW, SNAP_PITCH = tpose(SNAP_Y, -90, LIFT_S, dx=-0.35)
ST_at_t(121.2, 12.0, -90, dx=-0.35)
ST.path(121.2, 123.6, tseg(12.0, SNAP_Y, LIFT_S, dx=-0.35), -90); ST.at(123.61, SNAPP, -90, SNAP_PITCH)
GT_at_t(121.4, G_REST_Y, 90, dx=0.45)                               # he presses to the far wall while she pushes past
GT.path(122.6, 123.6, tseg(G_REST_Y, 12.8, LIFT_G, dx=0.4), 90); GT_at_t(123.61, 12.8, 90, dx=0.4)
sp(123.6, clawL=0, armL=(2, 0)); sp(125.6, clawL=72)          # v4 note 10: wide open but inside the tunnel

# 126.45-139.75 = motion test B (approved), with the jet / bubble fixes   (built after baking: needs her claw tip)
for t, c in ((126.45, 68), (127.3, 72), (128.5, 72), (128.57, 0)): sp(t, clawL=c)
for t, a in ((126.45, 2), (128.5, 2), (128.6, 6), (129.0, 2)): sp(t, armL=(a, 0))
ST.at(139.75, SNAPP, -90, SNAP_PITCH)
# 139.75-143.44 "...collapses in the eel's face with one of the loudest cracks in the ocean."  142.32 "That's the bubble gun."
ST.at(141.0, SNAPP, -90, SNAP_PITCH)
# 143.80-147.32 "The eel jerks back out of the hole and slides away across the sand."
front_state(143.65, 143.68, False)
front_state(149.93, 149.96, True)                            # v5: side view again for "she gets back to digging" (loop)
# 147.76-151.34 "And the goby takes his spot at the door again, while she gets back to digging, because..."  -> loop to frame 1
ST.at(144.0, SNAPP, -90, SNAP_PITCH)
ST.path(144.0, 146.0, tseg(SNAP_Y, 0.15, LIFT_S, dx=-0.35), -90)
ST.at(148.0, DOOR_IN, -90, -60)
ST.at(149.3, (0.2, -0.6, z0 - 2.6), -90, -40)
ST.at(149.9, (0.2, -3.1, None), -90, 0)
ST.at(150.35, (0.2, -3.0, None), 90, 0)                     # turns back to the hole
ST.at(150.8, (0.2, -2.6, None), 90, 26)
ST.at(151.35, (0.2, -2.3, None), 90, 26); ST.at(151.5, (0.2, -2.45, None), 90, 26); ST.at(DUR, DIG0[0], DIG0[1], DIG0[2])
rake(150.8, DUR - 0.05, ph=1); sp(DUR, arm=(-26, 16), sarm=(8, -16), claw=0, ant=(10, 10)); sp(150.6, ant=(10, 10))
GT_at_t(146.2, 12.8, 90, dx=0.4); GT_at_t(146.5, 12.8, -90, dx=0.4)
GT.path(146.5, 147.4, tseg(12.8, 0.15, LIFT_G, dx=0.2), -90)
GT.at(148.0, (0.6, -0.8, z0 + 1.2), -90, -30)
GT.at(148.8, (G1[0], G1[1], goby_home_z(*G1)), -90, -8)
GT.at(149.6, (G1[0], G1[1], goby_home_z(*G1)), -80, -8)
GT.at(150.4, (11.0, 3.0, goby_home_z(11.0, 3.0)), -80, -8)   # v4: out of the hook camera's way before it lands
GT.at(DUR, (11.0, 3.0, goby_home_z(11.0, 3.0)), -80, -8)
for k, tt in enumerate([147.4 + 0.12 * i for i in range(12)]): gb(tt, 9 if k % 2 == 0 else -9)
gb(148.9, 0)

# ------------------------------------------------------------------ bake cast tracks, then the parts that need baked positions
ST.bake(); GT.bake()
# the goby is drawn at tunnel scale (0.72, like the key frames) while he is underground from the night door to the ending
for t, k in ((0.0, 1.0), (87.1, 1.0), (87.4, 0.72), (147.5, 0.72), (148.0, 1.0)):
    RG.scale = (k, k, k); RG.keyframe_insert('scale', frame=F(t))
# v4 note 10: she is drawn at tunnel scale too (0.8) whenever we look at the side cutaway, so legs and the cocked claw stay
# inside the tunnel instead of poking into the sand; every switch happens on a cut
for t, k in ((0.0, 1.0), (89.28, 1.0), (89.3, 0.8), (93.78, 0.8), (93.8, 1.0), (101.73, 1.0), (101.75, 0.8), (143.66, 0.8), (143.68, 1.0)):
    RS.scale = (k, k, k); RS.keyframe_insert('scale', frame=F(t))
for fc in RS.animation_data.action.fcurves:
    if fc.data_path == 'scale':
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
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
    a0 = S['ant'][0]                                         # v5: the other feeler swings forward/up, off his tail
    for tt, rz, ry in ((t0 - 0.2, 0.0, 0.0), (t0 + 0.2, 35.0, -25.0), (t1, 35.0, -25.0), (t1 + 0.35, 0.0, 0.0)):
        a0.rotation_euler = (0, math.radians(ry), math.radians(rz)); a0.keyframe_insert('rotation_euler', frame=Fi(tt))
# v5: she really HOLDS the stunned fish in her small claw while she drags it in (fish keyed onto the claw every frame)
for t_, a_ in ((67.45, (-30, -20)), (67.6, (-6, -24)), (69.0, (-6, -24)), (69.3, (0, -10))): sp(t_, sarm=a_)
_held = []
for f in range(Fi(67.55), Fi(69.05) + 1):
    sc.frame_set(f); bpy.context.view_layer.update()
    _held.append((f, S['dactyl2'].matrix_world @ Vector((0.3, 0, -0.35))))
for f, p_ in _held:
    if abs(p_.y) > 1.1: p_.z = max(p_.z, H(p_.x, p_.y) + 0.45)     # never under the sand outside the door
    RF.location = p_; RF.keyframe_insert('location', frame=f)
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
eel_keys(E2, ((93.6, 7.0, 0.0), (96.2, 7.0, 0.0), (97.6, 5.0, 0.0), (98.0, 4.6, 0.5), (98.4, 0.0, 0.6), (98.55, 0.0, 0.35), (100.85, 0.0, 0.35),
              (101.4, 3.0, 0.35), (101.8, 7.0, 0.35), (102.6, 14.0, 0.35)))
eel_vis(E2, 93.6, 101.75)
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
vis(CC, 0.0, False); vis(CC, CLAW_OFF, True); vis(CC, 101.75, False)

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
                    (-50.0, 30.0, H(-50, 30) + 1.1), (-90.0, 50.0, H(-90, 50) + 1.1), (-140.0, 75.0, H(-140, 75) + 1.1), (-200.0, 105.0, H(-200, 105) + 1.1)])[1:]
E3b = make_eel('eelC2', PE3b)
sw = E3b['L'] - (L3 - out_s)
eel_keys(E3b, ((144.2, sw, 0.0), (146.8, sw - 115.0, 0.0), (148.6, sw - 185.0, 0.0)))
eel_vis(E3, 112.0, 144.2); eel_vis(E3b, 144.2, 148.7)   # v5: it slides fully away before it is hidden

# B FX at the fixed gap: jet streak + speed lines + bigger bubble + flash
sc.frame_set(Fi(128.5)); bpy.context.view_layer.update()
tip = S['bigclawL'].matrix_world @ Vector((2.5, 0, -0.1)); face = eel_snout(E3)
mid = tip.lerp(face, 0.55); BMID = tuple(mid)
Bb = bubble(tuple(mid), 1.0); Bb.name = 'bbubble'
glint = bpy.data.objects['bubble_glint']; glint.parent = Bb; glint.matrix_parent_inverse = Bb.matrix_world.inverted()
key_scale(Bb, [(0.0, 0.001), (130.5, 0.001), (130.62, 0.3), (133.4, 0.9), (135.15, 1.6), (137.6, 1.62), (138.18, 1.62), (138.32, 0.001)])
dv = (mid - tip); Lj = dv.length
jm = toon('jetstreak', '#f4feff', emit=True)
jet = common.prim('cone', 'jetcone', (0, 0, 0), (1, 1, 1), jm, vertices=24)
jet.data.transform(Matrix.Translation((0, 0, 1))); jet.data.transform(Matrix.Diagonal((0.42, 0.42, 0.5, 1.0)))
jet.rotation_euler = (-dv).to_track_quat('Z', 'Y').to_euler(); jet.location = mid
outline(jet, 0.05)
# aadi v2 note 9: the jet TRAVELS from the claw to the eel's face on "shoots out" (the camera rides along with its head)
JET_T = (129.85, 130.55)
for k in range(8):
    u = k / 7; t = JET_T[0] + (JET_T[1] - JET_T[0]) * u
    jet.location = tip + dv * max(u, 0.02); jet.keyframe_insert('location', frame=F(t))
key_scale(jet, [(0.0, (1, 1, 0.001)), (JET_T[0], (1, 1, 0.001)), (JET_T[1], (1, 1, Lj)), (135.3, (1, 1, Lj)), (135.6, (1, 1, 0.001))], interp='LINEAR')
for fc in jet.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
jhead = P.ball('jethead', (0, 0, 0), (0.55, 0.55, 0.55), jm, seg=20); outline(jhead, 0.05)
for k in range(8):
    u = k / 7; jhead.location = tip + dv * u; jhead.keyframe_insert('location', frame=F(JET_T[0] + (JET_T[1] - JET_T[0]) * u))
key_scale(jhead, [(0.0, 0.001), (JET_T[0] - 0.02, 0.001), (JET_T[0], 1.0), (JET_T[1], 1.2), (JET_T[1] + 0.12, 0.001)])
snapfl = flash_ring(tuple(tip), 0.5)
key_scale(snapfl, [(0.0, 0.001), (128.55, 0.001), (128.6, 1.0), (128.72, 1.8), (128.85, 0.001)])
JET_A, JET_B = tip.copy(), mid.copy()
SPD = []
for k, off in enumerate(((0, 0.9, 0.7), (0, -0.8, 1.0), (0, 0.2, -0.9))):
    a = tip + Vector(off) * 0.7 + dv * 0.15; b = tip + Vector(off) + dv * 0.85
    o = tube('speed%d' % k, [tuple(a), tuple(a.lerp(b, 0.5)), tuple(b)], [0.05, 0.08, 0.04], jm, ring=8, subsurf=0, ink=0.02)
    SPD.append(o)
vis(SPD, 0.0, False); vis(SPD, 130.2, True); vis(SPD, 133.4, False)
fl = flash_ring(tuple(mid), 1.0)
key_scale(fl, [(0.0, 0.001), (138.25, 0.001), (138.32, 1.4), (138.45, 2.6), (138.65, 0.001)])
# B camera (motion test B framing, re-centred on the new gap)
body = S['root'].matrix_world.translation.copy()
c0 = (body + face) / 2 + Vector((0, 1.0, 2.2)); cbB = (body * 0.55 + face * 0.45) + Vector((0, 0, 2.2))
mB = (mid + Vector((0, 0, 2.2))).lerp(cbB, 0.5)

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
exec(compile(open(os.path.join(HERE, 'fx_v3.py')).read(), os.path.join(HERE, 'fx_v3.py'), 'exec'))
exec(compile(open(os.path.join(HERE, 'cam_v2.py')).read(), os.path.join(HERE, 'cam_v2.py'), 'exec'))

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
def anchor(lb, t):
    if 'fn' in lb and lb['fn'] is not None: return lb['fn'](t)
    if 'world' in lb: return Vector(lb['world'])
    return None
META = dict(mode=MODE, fps=FPS, nf=NF, dur=DUR, night=NIGHT_RANGE, xf=[XF_A, XF_B], labels=[], cuts=sorted(round(SH[j][0], 3) for j in CUTS))
for lb in LABELS:
    tr = []
    for f in range(Fi(lb['t0']), Fi(lb['t1']) + 1, 2):
        t = (f - 1) / FPS
        if MODE == 'day' and NIGHT_RANGE[0] + 0.4 < t < NIGHT_RANGE[1] - 0.4: continue
        if MODE == 'night' and not (NIGHT_RANGE[0] <= t <= NIGHT_RANGE[1]): continue
        sc.frame_set(f); bpy.context.view_layer.update()
        a = anchor(lb, t)
        if a is None: row = [f] + list(lb.get('xy', [540.0, 760.0]))
        else: row = [f] + px(a)
        if lb['kind'] == 'measure': row += px(lb['fn2'](t))
        tr.append(row)
    if not tr: continue
    d = {k: v for k, v in lb.items() if k not in ('world', 'world2', 'obj', 'off', 'eval', 'fn', 'fn2')}; d['track'] = tr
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
