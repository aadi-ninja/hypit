# Trapdoor spider vs spider wasp: ANIMATIC (gate 7). One continuous camera on the locked VO (104.21 s), beaver camera rules.
#   blender -b --python animatic.py -- OUT [res=540] [samples=4] [fps=30] [start=0] [end=99999] [step=1] [times=1.0,7.5] [check=1]
# Frames -> OUT/frames/f_%05d.jpg (frame n = time n/fps). Captions + labels are drawn in post by overlay.py from OUT/overlay.json.
# Everything is a function of time t (no keyframes): build once, then set the state and render each frame.
# Scale: 1 unit = 10 cm. Shaft axis x 0, y YC, 20 cm deep; cut face at y FY (camera in front of it for the cutaway).
import bpy, bmesh, sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a)
RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 4)); FPS = int(OPT.get('fps', 30)); STEP = int(OPT.get('step', 1))
bpy.ops.wm.read_factory_settings(use_empty=True)
import tdset, tdchars, td_rig, common, sky, tdenv
import td_cast2 as C2
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
from lib3 import scene_setup, camera, toon, outline, srgb

T_END = 104.21
NF = int(round(T_END * FPS))
sc = scene_setup(res=(RES, RES * 16 // 9), samples=SAMPLES)
sc.render.fps = FPS
sc.eevee.shadow_pool_size = '1024'
sky.build('world', state='day'); sky.STATES['day'] = ('#d6efe6', '#a9dcfb', 0.0)
sky.STATES['night'] = ('#34507f', '#1c2b55', 0.0); sky.STATES['rain'] = ('#a9b6bf', '#8a9cab', 0.0)
SUN = bpy.data.objects['sun']; SUN.rotation_euler = (math.radians(50), 0, math.radians(-30)); SUN.data.energy = 3.5
cam, tgt = camera((0, -2, 0.5), (0, 0, 0), lens=30); cam.data.clip_end = 400; cam.data.clip_start = 0.01; cam.data.sensor_fit = 'AUTO'
LENS = 30.0
PX = 3.0 * RES / 1080
rr = random.Random(11)

# ------------------------------------------------------------------ helpers
def ss(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def ramp(t, a, b): return ss((t - a) / (b - a)) if b > a else float(t >= a)
def V(*a): return Vector(a[0] if len(a) == 1 else a)
def basis(fwd, up):
    y = Vector(fwd).normalized(); u = Vector(up).normalized(); x = y.cross(u)
    if x.length < 1e-5: x = y.cross(Vector((0.3, 0.2, 1)))
    x.normalize(); z = x.cross(y).normalized(); return Matrix((x, y, z)).transposed()
def quat(fwd, up): return basis(fwd, up).to_quaternion()
def mat(pos, q, s=1.0):
    m = q.to_matrix().to_4x4()
    if not isinstance(s, (int, float)): m = m @ Matrix.Diagonal((*s, 1))
    elif s != 1.0: m = m @ Matrix.Scale(s, 4)
    m.translation = pos; return m
def hermite(t, K):
    if t <= K[0][0]: return K[0][1].copy()
    if t >= K[-1][0]: return K[-1][1].copy()
    for i in range(len(K) - 1):
        if K[i][0] <= t <= K[i + 1][0]: break
    t0, p0 = K[i]; t1, p1 = K[i + 1]; h = t1 - t0
    def tang(j):
        if j == 0 or j == len(K) - 1: return Vector((0, 0, 0))
        return (K[j + 1][1] - K[j - 1][1]) / (K[j + 1][0] - K[j - 1][0])
    m0 = tang(i) * h; m1 = tang(i + 1) * h; s = (t - t0) / h
    return p0 * (2 * s ** 3 - 3 * s ** 2 + 1) + m0 * (s ** 3 - 2 * s ** 2 + s) + p1 * (-2 * s ** 3 + 3 * s ** 2) + m1 * (s ** 3 - s ** 2)
def keyed(K): return lambda t: hermite(max(K[0][0], min(K[-1][0], t)), K)
def keyval(t, K):
    """piecewise smooth scalar keys [(t, v)]"""
    if t <= K[0][0]: return K[0][1]
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t <= b: return va + (vb - va) * ss((t - a) / (b - a)) if b > a else vb
    return K[-1][1]

# ------------------------------------------------------------------ set
H = tdset.build()
YC, FY, TR, DEPTH = tdset.YC, tdset.FY, tdset.TR, tdset.DEPTH
SOIL = H['soil_bare']; SOIL.hide_render = False; H['soil_silk'].hide_render = True       # bare clay walls; the silk lining grows on top
tdenv.recolor(); tdenv.dress(FY, YC); tdenv.carpet(FY, YC, tdset.X0, tdset.X1); tdenv.backdrop()   # v3: no flat green walls                       # many greens, red maple, flowers, tufts, mushrooms, leaves (aadi v1)
WOVEN = tdenv.silk_soft()                                   # final v3: soft pearly silk instead of the woven grid (aadi)
H['soil_silk'].data.materials[1] = WOVEN
LID_PIV, LID = H['lid']
LID.data.materials[2] = WOVEN
HINGE_RIM, HINGE_TOP = tdenv.hinge_left(H, YC, WOVEN)      # lid hinged on its LEFT edge, opens to the left (aadi v1)
# moon + stars high over the woods, where the camera tilts to for time/weather changes (OUT10, N1212-A6)
MOONG = H['moon']; MOONG.location = (1.5, 14.0, 15.0); MOONG.scale = (2.6,) * 3
STARS = sky.build('stars', loc=(1.5, 15.0, 15.5), size=0.35, n=60, seed=3); STARS.rotation_euler = (math.radians(-40), 0, 0)
for c in STARS.children: c.hide_render = True
SKYPT = Vector((1.5, 14.0, 15.0))
SUNG = sky.build('sun', loc=tuple(SKYPT), size=0.5); SUNG.scale = (2.6,) * 3
SUNHALO = None                                 # halo dropped: it sat off-centre behind the disc
SUNRAYS = []
for _k in range(12):
    _a = 2 * math.pi * _k / 12
    _r = common.prim('cube', 'sun_ray', (2.25 * math.cos(_a), 0.3, 2.25 * math.sin(_a)), (0.18, 0.05, 0.55), toon('sunray', '#ffd23f', emit=True)); _r.rotation_euler = (0, -_a + math.pi / 2, 0); _r.parent = SUNG; outline(_r, 0.04); SUNRAYS.append(_r)
def _hk(t, K):
    v = K[0][1]
    for a, b, va, vb in K[1:]:
        if t >= b: v = vb
        elif t > a: v = va + (vb - va) * ss((t - a) / (b - a))
    return v
SUN_K = [(0, 1.0), (24.6, 25.1, 1.0, 0.0), (43.2, 43.75, 0.0, 1.0), (58.95, 59.35, 1.0, 0.0), (64.9, 65.45, 0.0, 1.0)]
MOON_K = [(0, 0.0), (25.0, 25.6, 0.0, 1.0), (42.8, 43.25, 1.0, 0.0), (59.3, 59.8, 0.0, 1.0), (64.5, 64.95, 1.0, 0.0)]
def celestial(t):
    """final v4 (aadi): the sun sinks as the moon rises, the moon sinks as the sun rises, in every sky turn"""
    sh, mh = _hk(t, SUN_K), _hk(t, MOON_K)
    SUNG.location = SKYPT + Vector((1.2 * (1 - sh), 0.4, -9.0 * (1 - sh)))
    MOONG.location = SKYPT + Vector((-1.2 * (1 - mh), 0.0, -9.0 * (1 - mh)))
    for c in SUNG.children_recursive: c.hide_render = sh < 0.02
    for c in MOONG.children: c.hide_render = mh < 0.02
bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()
def floor_at(x, y, z0=-1.85):
    hit, loc, n, i, o, m = sc.ray_cast(DG, Vector((x, y, z0)), Vector((0, 0, -1)), distance=1.0)
    return loc.z if hit else -2.13
FLZ = floor_at(0.0, YC + 0.04)
CH = Vector((0.0, YC + 0.02, FLZ + 0.08))                          # chamber look point
print('ANCHORS floor', round(FLZ, 3), flush=True)
SOILC = toon('fillsoil', '#7a4a2b'); SILKM = toon('silk', tdset.SILK); SILKG = toon('silkglow', '#f4f0e4', emit=True)

def bisect_keep(o, y=FY + 0.003):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_basis)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0), plane_no=(0, 1, 0), clear_inner=True)
    edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    if edges and o.get('cap', 1): bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bm.transform(o.matrix_basis.inverted()); bm.to_mesh(o.data); bm.free()

# dig fill: loose soil in the shaft that drops as she digs (cut at the face like the soil)
FILL = common.prim('cylinder', 'fill', (0, YC, -1.0), (TR * 0.985, TR * 0.985, 1.0), SOILC, vertices=32); bisect_keep(FILL)
FILL.data.materials[0] = SOIL.data.materials[0]            # undug soil = the same strata as the cut face
FILL.data.transform(Matrix.Translation((0, 0, 1.0))); FILL.location = (0, YC, -DEPTH - 0.1)   # origin at the bottom, grows up
# final v4 (aadi: the hole looks already dug in frame 1): unbroken grass over the spot until she has scratched through it
GCAP = common.prim('cylinder', 'gcap', (0, YC, 0.0062), (TR * 1.32, TR * 1.32, 0.0022), bpy.data.materials['grass_var'], vertices=40); bisect_keep(GCAP)
DPATCH = common.prim('cylinder', 'dpatch', (0, YC, 0.0088), (TR, TR, 0.0012), toon('loose2', '#6b4228'), vertices=32); bisect_keep(DPATCH)
CFILL = common.prim('uv_sphere', 'cfill', (0, YC, -DEPTH + 0.05), (0.36, 0.3, 0.24), SOILC, segments=24, ring_count=12); bisect_keep(CFILL)
CFILL.data.materials[0] = SOIL.data.materials[0]
FT_K = [(0.0, 0.0), (0.7, -0.02), (0.95, -0.25), (2.3, -1.9)]
DIG = (0.95, 2.3); NSTROKE = 7
def dig_k(t):
    """0..1 progress down the shaft in bursts: she rakes (holds), then drops into the loosened soil"""
    u = max(0.0, min(1.0, (t - DIG[0]) / (DIG[1] - DIG[0]))) * NSTROKE
    return (u - 0.35 / (2 * math.pi) * math.sin(2 * math.pi * u)) / NSTROKE   # speed 0.65..1.35, never stops
def dig_ft(t):
    if DIG[0] < t < DIG[1]: return -0.25 + (-1.9 + 0.25) * dig_k(t)
    return keyval(t, FT_K)
# loose dirt heap at the dig face + clods she flicks back up the shaft past her body
DFACE = common.prim('uv_sphere', 'digface', (0, YC, -9), (TR * 0.93, TR * 0.93, 0.05), toon('loose', '#5e3a22'), segments=20, ring_count=10); DFACE.hide_render = True
_rd = random.Random(5); DCL = []
for i in range(NSTROKE * 5):
    sz = _rd.uniform(0.011, 0.02)
    o = common.prim('ico_sphere', 'clod', (0, 0, -9), (sz, sz * 0.9, sz * 0.8), toon('clod%d' % (i % 3), ['#8b5a36', '#6e4429', '#9c6a43'][i % 3]), subdivisions=1)
    o['own_ink'] = 0; o.hide_render = True
    a = _rd.uniform(0, 2 * math.pi)
    DCL.append((o, i // 5, V(0.11 * math.cos(a), 0.11 * math.sin(a), 0), _rd.uniform(2.2, 3.0), _rd.uniform(0.0, 0.08)))      # top of the undug soil = just under her head as she digs
# silk lining: a sleeve inside the shaft that grows up from the bottom as she climbs (38-40 s)
def sleeve():
    bm = bmesh.new(); seg = 40; r = TR * 0.86
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * j / seg), YC + r * math.sin(2 * math.pi * j / seg), z)) for j in range(seg)] for z in (0.0, 1.0)]
    for j in range(seg): bm.faces.new((rings[0][j], rings[0][(j + 1) % seg], rings[1][(j + 1) % seg], rings[1][j]))
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, FY + 0.004, 0), plane_no=(0, 1, 0), clear_inner=True)
    me = bpy.data.meshes.new('sleeve'); bm.to_mesh(me); bm.free(); me.materials.append(WOVEN)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('sleeve', me); sc.collection.objects.link(o); o.location = (0, 0, -DEPTH + 0.12); return o
SLEEVE = sleeve()
SLEEVE_TOP = -0.04
# silk ring round the rim (13-15 s) + pale scraped ring (64-73 s)
RIMSILK = common.prim('torus', 'rimsilk', (0, YC, 0.004), (1, 1, 1), SILKM, major_radius=TR + 0.02, minor_radius=0.008, major_segments=48, minor_segments=8)
outline(RIMSILK, 0.003)
SCRAPE = common.prim('torus', 'scrape', (0, YC, 0.0), (1, 1, 0.06), toon('scrape', '#d2ae80'), major_radius=0.29, minor_radius=0.07, major_segments=48, minor_segments=8); bisect_keep(SCRAPE)
# depth ruler on the face: keep, but only for cutaway shots (it is on the face)
# lid: rebuilt when its shape changes (flat wafer -> bevelled cork)
PROF_FLAT = [(0.0, 0.05), (0.2, 0.05), (0.215, 0.04), (0.217, 0.02), (0.215, 0.0), (0.2, -0.012), (0.0, -0.018)]
PROF_CORK = [(0.0, 0.05), (0.16, 0.05), (0.225, 0.04), (0.235, 0.01), (0.2, -0.03), (0.17, -0.06), (0.0, -0.065)]
_LIDK = [None]
LIDMATS = list(LID.data.materials)
def lid_shape(k):
    k = round(k, 3)
    if _LIDK[0] == k: return
    _LIDK[0] = k; bm = bmesh.new(); seg = 40; rings = []
    from mathutils import noise
    for (r0, z0), (r1, z1) in zip(PROF_FLAT, PROF_CORK):
        r = r0 + (r1 - r0) * k; z = z0 + (z1 - z0) * k
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * j / seg) * (1 + 0.03 * noise.noise(Vector((j * 0.4, r * 9, 1))) if r else 1), r * math.sin(2 * math.pi * j / seg), z)) for j in range(seg)])
    for A, B in zip(rings[:-1], rings[1:]):
        for j in range(seg): bm.faces.new((A[j], B[j], B[(j + 1) % seg], A[(j + 1) % seg]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, FY - YC + 0.004, 0), plane_no=(0, 1, 0), clear_inner=True)
    edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    if edges: bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = LID.data; bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True; z = p.center.z
        p.material_index = 0 if z > 0.03 else (2 if z < -0.011 - 0.044 * k else 1)
        if abs(p.normal.y + 1) < 0.05: p.material_index = 1
lid_shape(0.0)
LIDMOSS = [o for o in LID.children if o.name.startswith('lidmoss')]
LCRUMB = []
rgc = random.Random(4)
for i in range(22):
    a = rgc.uniform(0, 2 * math.pi); r = rgc.uniform(0.02, 0.21)
    if r * math.sin(a) < -0.06: a = -a
    c = common.prim('ico_sphere', 'lidcrumb', (r * math.cos(a), r * math.sin(a), 0.045), (0.03, 0.026, 0.014), toon('crumb%d' % (i % 3), ['#7d5a3c', '#8a6a48', '#4f9e3f'][i % 3]), subdivisions=2)
    c.parent = LID; c.hide_render = True; LCRUMB.append(c)
# egg sac in the nursery (4.4 s -> hatches 54 s)
SAC_P = Vector((-0.13, YC + 0.05, floor_at(-0.13, YC + 0.05) + 0.07))
# dug pellets thrown out of the hole (0-3.7 s) -> rest round the rim -> pulled into the lid (13-15 s)
NPEL = 70; PEL = []
for i in range(NPEL):
    s_ = rr.uniform(0.012, 0.022); o = common.prim('ico_sphere', 'pellet', (0, 0, -9), (s_, s_ * 0.9, s_ * 0.8), toon('pel%d' % (i % 3), ['#8b5a36', '#9c6a43', '#7a4a2b'][i % 3]), subdivisions=1)
    o['own_ink'] = 0; PEL.append(o)
PEL_T = sorted(rr.uniform(0.05, 2.3) for _ in range(NPEL))
PEL_V = []
for i in range(NPEL):
    a = rr.uniform(0.15, math.pi - 0.15) if rr.random() < 0.75 else rr.uniform(-0.5, 0.5) + (0 if rr.random() < 0.5 else math.pi)
    sp_ = rr.uniform(1.1, 1.9); PEL_V.append(Vector((math.cos(a) * sp_, math.sin(a) * sp_ * 0.8, rr.uniform(1.6, 2.6))))
G_PEL = 20.0
def pellet_pos(i, t):
    t0 = PEL_T[i]
    if t < t0: return None
    v = PEL_V[i]; p0 = Vector((rr.uniform(-0.04, 0.04) if False else 0.03 * math.sin(i), YC + 0.03 * math.cos(i * 1.7), max(-0.02, keyval(t0, FT_K) * 0.3) + 0.02))
    tf = 2 * v.z / G_PEL; dt = min(t - t0, tf)
    p = p0 + Vector((v.x * dt, v.y * dt, v.z * dt - 0.5 * G_PEL * dt * dt))
    if p.y < FY + 0.03: p.y = FY + 0.03 + (FY + 0.03 - p.y) * 0.3
    if dt >= tf: p.z = 0.012
    return p

# ------------------------------------------------------------------ cast
SP = C2.spider('SP', length=0.30)                         # rebuilt from aadi refs 01-03: one connected, detailed body
WA = td_rig.wasp_rig('WA', length=0.30); C2.wasp_ik(WA)          # v3: IK stepping legs, big spines, angry red eyes
BT1 = C2.beetle('BT1', length=0.16); BT2 = C2.beetle('BT2', length=0.16)   # emerald ground beetle (never reads as a spider)
BABYC = bpy.data.collections.new('BABY')
BL = 0.05                                                   # spiderling length: 1/6 of mum (3 mm label)
babyr = C2.spider('baby', length=BL, ink=0.001, col=BABYC)
C2.pose_spider(babyr, Matrix.Identity(4), [d['rest'] for d in babyr['legs']])
HB = C2.spider('HB', length=BL, ink=0.001)             # the hero spiderling that walks off and digs (loops into frame 1)
SACD = C2.egg_sac('sac', SAC_P, (0.075, 0.065, 0.06), BABYC, n=22)
def inst(name):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = BABYC; sc.collection.objects.link(e); e.hide_render = True; return e
# ghost danger props (9.8-12.8 s): the wasp egg glued on her belly, then the grub
def ghost(name, col, alpha=0.75):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(col), 1)
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); a = N.new('ShaderNodeValue'); a.name = 'A'; a.outputs[0].default_value = alpha
    Lk.new(a.outputs[0], ms.inputs[0]); Lk.new(tr.outputs[0], ms.inputs[1]); Lk.new(em.outputs[0], ms.inputs[2]); Lk.new(ms.outputs[0], out.inputs[0])
    m.blend_method = 'BLEND'
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
EGG = common.prim('uv_sphere', 'wegg', (0, 0, 0), (0.012, 0.026, 0.01), toon('wegg', '#fbf7ea', emit=True), segments=16, ring_count=8); outline(EGG, 0.002)
EGG.parent = SP['abd']; EGG.matrix_parent_inverse = Matrix.Identity(4); EGG.location = SP['abd_top'] - V(0, 0, 0.004); EGG.hide_render = True; EGG['own_ink'] = 1
GR = C2.grub('GR', length=0.12)
# scale bar ("too small to hunt": 3 mm)
SBAR = common.prim('cube', 'sbar', (0, 0, -9), (0.015, 0.0012, 0.0012), toon('sbar', '#ffffff', emit=True)); outline(SBAR, 0.0008)
# rain: falling streaks + run-off droplets + drips inside the shaft
NR = 240; RAIN = []; rmesh = None
for i in range(NR):
    if rmesh is None:
        o = common.prim('cylinder', 'rain', (0, 0, -9), (0.0035, 0.0035, 0.07), toon('rainm', '#d8e6f2', emit=True), vertices=6); rmesh = o.data
    else:
        o = bpy.data.objects.new('rain', rmesh); sc.collection.objects.link(o); o.scale = (0.0035, 0.0035, 0.07)
    o.rotation_euler = (0.18, 0, 0); o.visible_shadow = False; RAIN.append(o)
RAIN_B = [Vector((rr.uniform(-2.6, 2.6), rr.uniform(FY + 0.05, 3.2), rr.uniform(0, 2.4))) for _ in range(NR)]
WATER = toon('water', '#7fb9e6'); NDR = 60; DROP = []
for i in range(NDR):
    o = common.prim('uv_sphere', 'drop', (0, 0, -9), (0.03, 0.045, 0.012), WATER, segments=12, ring_count=6); o.visible_shadow = False; DROP.append(o)
DROP_X = [rr.uniform(-0.25, 0.25) for _ in range(NDR)]; DROP_PH = [rr.random() for _ in range(NDR)]
NDP = 10; DRIP = [common.prim('uv_sphere', 'drip', (0, 0, -9), (0.012, 0.012, 0.02), WATER, segments=10, ring_count=6) for _ in range(NDP)]
# crumbs falling off the bare walls (35.8-38 s)
NCR = 120; CRUMB = []
for i in range(NCR):
    s_ = rr.uniform(0.014, 0.03) if i < 14 or i % 4 == 0 else rr.uniform(0.011, 0.018); o = common.prim('ico_sphere', 'wallcrumb', (0, 0, -9), (s_, s_, s_ * 0.8), toon('wcr%d' % (i % 2), ['#6b4128', '#5a3722'][i % 2]), subdivisions=1); CRUMB.append(o)
CR_P = []
for i in range(NCR):
    a = rr.uniform(0.2, math.pi - 0.2)
    if i < 14: tk = rr.uniform(33.8, 35.6); CR_P.append((Vector((TR * 0.95 * math.cos(a), YC + TR * 0.95 * math.sin(a), -0.48 - 0.72 * (tk - 32.3) / 3.3 + rr.uniform(0.0, 0.25))), tk))
    else: CR_P.append((Vector((TR * 0.95 * math.cos(a), YC + TR * 0.95 * math.sin(a), rr.uniform(-1.6, -0.3))), rr.uniform(35.85, 36.9)))
CR_SRC = [Vector((TR * 0.95 * math.cos(a), YC + TR * 0.95 * math.sin(a), z)) for a, z in [(rr.uniform(0.3, math.pi - 0.3), rr.uniform(-1.5, -0.35)) for _ in range(8)]]
# runoff streams (aadi v2: water like the beaver film): ribbons lying on the ground with flowing white streaks, a front that advances
def water_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); uv = N.new('ShaderNodeUVMap'); sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(uv.outputs[0], sep.inputs[0])
    T = N.new('ShaderNodeValue'); T.name = 'T'; F = N.new('ShaderNodeValue'); F.name = 'F'
    def mth(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, float): n.inputs[k].default_value = v
            else: Lk.new(v, n.inputs[k])
        return n.outputs[0]
    cmb = N.new('ShaderNodeCombineXYZ')
    Lk.new(mth('SUBTRACT', mth('MULTIPLY', sep.outputs[0], 60.0), mth('MULTIPLY', T.outputs[0], 7.0)), cmb.inputs[0])
    Lk.new(mth('MULTIPLY', sep.outputs[1], 4.0), cmb.inputs[1])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 1.0; Lk.new(cmb.outputs[0], nz.inputs['Vector'])
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 0.6; Lk.new(cmb.outputs[0], nz2.inputs['Vector'])
    lines = mth('GREATER_THAN', nz.outputs[0], 0.64)                       # broken flow lines drifting downstream
    ed = mth('ABSOLUTE', mth('SUBTRACT', sep.outputs[1], 0.5), 0.0)
    bank = mth('GREATER_THAN', ed, mth('ADD', mth('MULTIPLY', nz2.outputs[0], 0.12), 0.3))   # light shallow banks
    foam = mth('GREATER_THAN', ed, mth('ADD', mth('MULTIPLY', nz2.outputs[0], 0.08), 0.41))  # foam rim
    head = mth('LESS_THAN', mth('SUBTRACT', F.outputs[0], sep.outputs[0]), 0.03)              # foam at the advancing front
    c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; c1.inputs[6].default_value = (*srgb('#1f78c8'), 1); c1.inputs[7].default_value = (*srgb('#5fb6ee'), 1)
    Lk.new(bank, c1.inputs['Factor'])
    c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; c2.inputs[7].default_value = (*srgb('#9fdcff'), 1)
    Lk.new(c1.outputs[2], c2.inputs[6]); Lk.new(mth('MULTIPLY', lines, 0.85), c2.inputs['Factor'])
    col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'; col.inputs[7].default_value = (*srgb('#f4fbff'), 1)
    Lk.new(c2.outputs[2], col.inputs[6]); Lk.new(mth('MAXIMUM', foam, head), col.inputs['Factor'])
    em = N.new('ShaderNodeEmission'); Lk.new(col.outputs[2], em.inputs[0])
    vis = mth('LESS_THAN', sep.outputs[0], F.outputs[0])
    alpha = mth('MULTIPLY', vis, 0.94)
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    Lk.new(alpha, ms.inputs[0]); Lk.new(tr.outputs[0], ms.inputs[1]); Lk.new(em.outputs[0], ms.inputs[2]); Lk.new(ms.outputs[0], out.inputs[0])
    m.blend_method = 'BLEND'
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    m.use_backface_culling = False; return m
def ribbon(name, pts, w, mat):
    from mathutils import geometry
    P = [pts[0]]
    for a, b, c, d in zip([pts[0]] + pts[:-2], pts[:-1], pts[1:], pts[2:] + [pts[-1]]):
        for k in range(1, 9):
            t_ = k / 8; P.append(0.5 * ((2 * b) + (-a + c) * t_ + (2 * a - 5 * b + 4 * c - d) * t_ * t_ + (-a + 3 * b - 3 * c + d) * t_ ** 3))
    Ls = [0.0]
    for a, b in zip(P[:-1], P[1:]): Ls.append(Ls[-1] + (b - a).length)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); rows = []
    for i, c in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); sd = d.cross(Vector((0, 0, 1))).normalized()
        ww = w * (0.75 + 0.25 * math.sin(i * 0.7))
        rows.append((bm.verts.new(c + sd * ww), bm.verts.new(c - sd * ww), Ls[i] / Ls[-1]))
    for (a0, a1, u0), (b0, b1, u1) in zip(rows[:-1], rows[1:]):
        f = bm.faces.new((a0, a1, b1, b0))
        for lp, uvv in zip(f.loops, ((u0, 0), (u0, 1), (u1, 1), (u1, 0))): lp[uvl].uv = uvv
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.visible_shadow = False; o.hide_render = True; return o
WMA, WMB = water_mat('runoffA'), water_mat('runoffB')
STRA, STRB = [], []
rws = random.Random(23)
for j, x0 in enumerate((-1.3, -0.55, 0.15, 0.9, 1.6)):
    pts = [Vector((x0 + rws.uniform(-0.2, 0.2), 3.6 - k * 0.55, 0.006)) for k in range(6)]
    end = Vector((x0 * 0.12, YC + 0.22, 0.006))
    a = pts[:4] + [pts[3].lerp(end, 0.5) + Vector((rws.uniform(-0.12, 0.12), 0, 0)), end]
    STRA.append(ribbon('runoffA', a, 0.05, WMA))
    side = -1 if x0 < 0.15 else 1
    b = pts[:4] + [pts[3].lerp(end, 0.5), Vector((x0 * 0.1, YC + 0.12, 0.062)), Vector((x0 * 0.1 + side * 0.08, YC - 0.05, 0.06)),
                   Vector((side * (0.32 + 0.05 * j), FY + 0.06, 0.006)), Vector((side * (0.36 + 0.05 * j), FY + 0.006, 0.006)), Vector((side * (0.37 + 0.05 * j), FY - 0.004, -0.2))]
    STRB.append(ribbon('runoffB', b, 0.044, WMB))
# mud ball she carries onto the lid (camouflage) + the dirt-spray wipe that joins the last frame to the first (loop)
MUD = common.prim('uv_sphere', 'mudball', (0, 0, -9), (0.03, 0.026, 0.024), toon('mud', '#6b4128'), segments=14, ring_count=7); outline(MUD, 0.002); MUD['own_ink'] = 1
rwp = random.Random(77); WIPE = []
for i in range(46):
    o = common.prim('ico_sphere', 'wipe', (0, 0, -9), (1, 0.85, 0.8), toon('wipe%d' % (i % 3), ['#7a4a2b', '#8b5a36', '#5e3a22'][i % 3]), subdivisions=2)
    o.visible_shadow = False; o.hide_render = True
    WIPE.append((o, rwp.uniform(-1.1, 1.1), rwp.uniform(-1.0, 0.7), rwp.uniform(0.0, 0.42), rwp.uniform(0.055, 0.1), rwp.uniform(0.25, 0.5)))

# ------------------------------------------------------------------ spider track
XW = 0.04
GRIPZ = -0.21                             # fangs just touch the lid's underside (lid bottom z -0.074)
QS = (V(-1, 0, 0), V(0, 0, 1))          # standing, facing -x (profile to the cutaway camera)
QD = (V(0, 0, -1), V(0, -1, 0))         # head down in the shaft, feet on the back wall (dorsal view for the cutaway)
QU = (V(0, 0, 1), V(0, -1, 0))          # head up in the shaft, feet on the back wall (lunges out toward +x, the lid's free edge)
QL = (V(1, 0, 0.25), V(-0.25, 0, 1))    # lunging out of the door (lid hinged on the left -> gap on the right)
QF = (V(0, -1, 0), V(0, 0, 1))          # standing, facing the camera
def QT(a): return (V(math.sin(a), -math.cos(a), 0), V(0, 0, 1))   # walking clockwise round the rim (tangent at angle a)
def ARC(a, r=0.255): return V(r * math.cos(a), YC + r * math.sin(a), 0.0)
P0 = V(0.0, YC, 0.0)                    # frame 1: she starts digging right where the door will be
ENT = V(0.02, YC + 0.0, 0.0)            # mouth of the open hole
def QH(d): return (d, V(0, 0, 1))
M1 = V(-0.42, YC - 0.02, 0.0)           # loose soil she scoops for the camouflage
LIDW = V(-0.43, YC + 0.27, 0.0)         # behind the lid lying open on the left, while she builds it
QM = (V(-0.5, 0, -0.85), V(-0.85, 0, 0.5))
y2 = YC + 0.165
def PD(z): return V(-XW, y2, z)
def PU(z): return V(XW, y2, z)
LUNGE = V(0.27, YC + 0.04, -0.01)
PCH = V(0.06, YC + 0.03, FLZ)
TOP = -0.26
SPK = [
    (0.0, P0, QS), (0.7, P0, QS), (0.95, PD(-0.12), QD), (2.3, PD(-1.76), QD), (2.8, PCH, QS), (5.9, PCH, QS),
    (6.3, PU(FLZ + 0.16), QU), (7.7, PU(-0.3), QU), (8.3, PU(-0.3), QU), (8.9, PD(-0.62), QD), (12.6, PD(-0.62), QD), (13.05, PU(-0.2), QU),
    (13.5, ARC(math.radians(200)), QT(math.radians(200))), (14.0, ARC(math.radians(150)), QT(math.radians(150))), (14.6, ARC(math.radians(90)), QT(math.radians(90))),
    (15.15, ARC(math.radians(35)), QT(math.radians(35))), (15.6, LIDW + V(0.45, 0.02, 0), QS), (16.0, LIDW, QF), (17.55, LIDW, QF),
    (17.95, V(-0.08, YC + 0.12, 0.0), QS), (18.3, PU(TOP), QU),
    (26.2, PU(TOP), QU), (26.8, PU(-0.17), QU), (27.6, PU(-0.12), QU), (30.62, PU(-0.12), QU),
    (30.85, LUNGE, QL), (30.95, LUNGE, QL), (31.35, PU(-0.30), QU),
    (31.6, PU(-0.42), QU), (32.3, PD(-0.48), QD), (35.6, PD(-1.2), QD), (37.6, PD(-1.74), QD), (38.15, PU(FLZ + 0.16), QU),
    (40.2, PU(-0.45), QU), (41.2, PU(-0.45), QU), (42.6, PU(TOP), QU), (47.1, PU(TOP), QU), (47.5, PU(-0.22), QU), (50.9, PU(-0.22), QU), (51.3, PU(TOP), QU),
    (52.9, PU(TOP), QU), (53.3, PD(-0.42), QD), (54.2, PD(FLZ + 0.34), QD), (58.4, PD(FLZ + 0.34), QD),   # perched just above her babies
    (58.8, PU(FLZ + 0.16), QU), (59.95, PU(-0.14), QU), (60.38, PU(-0.12), QU),
    (60.55, LUNGE, QL), (60.62, LUNGE, QL), (61.0, PU(-0.30), QU),
    (61.2, PU(-0.42), QU), (61.6, PD(-0.48), QD), (62.6, PD(-1.74), QD), (63.0, PCH, QS), (63.4, PCH, QS),
    (63.8, PU(FLZ + 0.16), QU), (65.3, PU(TOP), QU), (70.0, PU(TOP), QU), (70.35, PU(-0.12), QU),
    # camouflage (aadi v2): she comes out, scoops mud beside the door, carries it onto the lid and pats it down, then slips back in
    (70.6, V(0.32, YC + 0.03, 0.0), QH(V(1, 0, 0))), (70.75, V(0.3, YC + 0.07, 0.012), QH(V(0, 1, 0))), (70.9, V(0.24, YC + 0.05, 0.012), QH(V(-1, 0, 0))),
    (71.25, M1, QH(V(-1, 0, 0))), (71.5, M1, QH(V(-1, 0, 0))), (71.62, M1, QH(V(0, 1, 0))), (71.75, M1 + V(0.02, 0, 0), QH(V(1, 0, 0))),
    (72.05, V(-0.03, YC, 0.012), QH(V(1, 0, 0))), (72.95, V(0.12, YC + 0.02, 0.012), QH(V(1, 0, 0))), (73.2, V(0.29, YC + 0.03, 0.0), QL),
    (73.42, PU(-0.12), QU), (73.62, PU(TOP), QU),
    (86.5, PU(TOP), QU), (86.9, PU(GRIPZ), QU), (99.2, PU(GRIPZ), QU), (99.6, PU(GRIPZ + 0.03), QU),   # fangs right up on the lid's underside
]
HEL = (38.15, 41.2)
def helix(t):
    """silk lining (aadi v2): she zig-zags across the whole wall while climbing, spinnerets dabbing"""
    def P(tt):
        u = max(0.0, min(1.0, (tt - HEL[0]) / (HEL[1] - HEL[0])))
        z = (FLZ + 0.16) + (-0.45 - (FLZ + 0.16)) * ss(u)
        th = math.radians(90 + 62 * math.sin(u * 2 * math.pi * 2.5)); r = 0.155
        return V(r * math.cos(th), YC + r * math.sin(th), z), th
    p, th = P(t); p2, _ = P(t + 0.03); p1, _ = P(t - 0.03)
    up = V(-math.cos(th), -math.sin(th), 0); v = p2 - p1; v = v - up * v.dot(up)
    fw = v.normalized() if v.length > 1e-5 else V(0, 0, 1)
    return p, quat(fw, up), v.length / 0.06
def sp_pose(t):
    if HEL[0] < t < HEL[1]: return helix(t)
    if DIG[0] < t < DIG[1]:                                            # head-down at the dig face, dropping a stroke at a time
        z = -0.12 + (-1.76 + 0.12) * dig_k(t); z2 = -0.12 + (-1.76 + 0.12) * dig_k(t + 0.02)
        return PD(z), quat(*QD), abs(z2 - z) / 0.02 * 0.3
    ks = SPK
    if t >= ks[-1][0]: a = b = ks[-1]; s = 0.0
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t <= b[0]: break
        s = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 1.0
    i = ks.index(a); K = [(k[0], k[1]) for k in ks[max(0, i - 1):i + 3]]
    p = hermite(t, K) if (a[1] - b[1]).length > 1e-4 else a[1].copy()
    q = quat(*a[2]).slerp(quat(*b[2]), ss(s))
    moving = (a[1] - b[1]).length / max(0.05, b[0] - a[0]) if a is not b else 0.0
    return p, q, moving
def sp_extra(t):
    dig = ramp(t, -1, 0.0) * (1 - ramp(t, 2.25, 2.6))
    dig = max(dig, ramp(t, 71.2, 71.3) * (1 - ramp(t, 71.45, 71.55)))           # scoops mud
    dig = max(dig, 0.85 * ramp(t, 72.0, 72.1) * (1 - ramp(t, 72.9, 73.0)))      # pats it over the lid
    dig = max(dig, ramp(t, 16.0, 16.2) * (1 - ramp(t, 17.4, 17.6)) * 0.8)        # pats the new lid into shape
    fu = 0.0
    fu = max(fu, ramp(t, 18.2, 18.4) * (1 - ramp(t, 19.3, 19.8)))                 # grabs the lid to pull it shut
    fu = max(fu, ramp(t, 26.2, 26.6) * (1 - ramp(t, 31.4, 31.7)) * 0.7)           # props the lid / peeks
    fu = max(fu, ramp(t, 30.62, 30.75) * (1 - ramp(t, 30.95, 31.1)))              # strike
    fu = max(fu, ramp(t, 47.1, 47.5) * (1 - ramp(t, 50.9, 51.3)))                 # cuts the edge / plugs
    fu = max(fu, ramp(t, 59.9, 60.2) * (1 - ramp(t, 60.7, 60.9)))
    fu = max(fu, ramp(t, 86.5, 86.9))
    spread = ramp(t, 89.2, 89.8)
    starve = ramp(t, 24.0, 24.6) * (1 - ramp(t, 31.5, 32.5))
    abd_s = 1.0 - 0.14 * starve
    abd_p = 0.06 * math.sin(t * 9) * starve
    if 38.3 <= t <= 41.0: abd_p += 0.18 * math.sin(t * 12)                       # spinnerets dab silk on the wall
    if 13.4 <= t <= 15.6: abd_p += 0.22 * math.sin(t * 10)                       # spinnerets dab silk round the rim
    if 91.0 <= t <= 94.6: abd_p += 0.03 * math.sin(t * 23)                        # straining
    if 9.7 <= t <= 12.5: abd_p += 0.04 * math.sin(t * 31)                         # paralysed twitch
    if 54.6 <= t <= 58.4 or 4.35 <= t <= 6.2: abd_p += 0.02 * math.sin(t * 4)
    par = ramp(t, 9.7, 10.1) * (1 - ramp(t, 12.3, 12.7))                        # stung: legs curl in
    return dict(dig=dig, front_up=fu, spread=spread, abd_s=abd_s, abd_p=abd_p, par=par)
def sp_head(t, off=0.17):
    p, q, _ = sp_pose(t); return p + q @ V(0, off, 0.04)
def sp_c(t): p, q, _ = sp_pose(t); return p + q @ V(0, 0.0, 0.05)

# ------------------------------------------------------------------ wasp track: t, pos, fwd, fold, flap, walk, tap, pry, droop
FL = V(0, 0, 1)
WRIM = V(0.43, YC + 0.06, 0.0)
WQ_IN = quat(V(0, 0, 1), V(0, -1, 0))   # in the shaft: head up, feet on the back wall
def _wasp_tail():
    bpy.context.view_layer.update(); Ri = WA['root'].matrix_world.inverted(); b = WA['body']; best = None
    for v in b.data.vertices:
        w = Ri @ (b.matrix_world @ v.co)
        if best is None or w.y < best.y: best = w
    return best
WTAIL = _wasp_tail()
ABD_IN = PD(-0.62) + quat(*QD) @ SP['abd_top']
WON = ABD_IN - WQ_IN @ WTAIL + V(0, -0.006, 0)              # tail tip on her abdomen, down in her tunnel (aadi v2)
WTOP = WON + V(0, 0, 0.34); WLAND = V(0.0, YC + 0.27, 0.0); WQ_G = quat(V(0, -1, 0), FL)
def wasp_in(t):
    """8.85-10.95: lands behind the hole, turns and backs down the tunnel, tail onto her abdomen, then climbs out"""
    def L(a, b, k): return a.lerp(b, ss(k))
    if t < 9.25: k = (t - 8.85) / 0.4; return L(WLAND, WTOP, k), WQ_G.slerp(WQ_IN, ss(k))
    if t < 9.75: return L(WTOP, WON, (t - 9.25) / 0.5), WQ_IN
    if t < 10.45: return WON + V(0, 0, 0.004 * abs(math.sin(t * 14))), WQ_IN
    if t < 10.8: return L(WON, WTOP, (t - 10.45) / 0.35), WQ_IN
    k = (t - 10.8) / 0.15; return L(WTOP, WLAND + V(0, -0.05, 0.05), k), WQ_IN.slerp(WQ_G, ss(k))
WAK = [
    (5.5, V(2.95, 2.13, 1.37), V(-1, -0.6, -0.3), 0, 1, 0, 0, 0, 0), (6.0, V(2.4, 1.8, 1.2), V(-1, -0.6, -0.3), 0, 1, 0, 0, 0, 0), (7.0, V(1.3, 0.9, 0.75), V(-1, -0.7, -0.4), 0, 1, 0, 0, 0, 0),
    (7.9, V(0.95, 0.15, 0.42), V(-0.6, -1, -0.3), 0, 1, 0, 0, 0, 0), (8.5, WLAND + V(0.1, 0.05, 0.16), V(-0.6, -1, -0.2), 0, 1, 0, 0, 0, 0),
    (8.85, WLAND, V(0, -1, 0), 1, 0, 0, 1, 0, 0), (10.95, WLAND + V(0, -0.05, 0.05), V(0, -1, 0), 1, 0, 0, 0, 0, 0),
    (11.15, WLAND + V(0, -0.02, 0.14), V(-0.3, -0.6, 0.3), 0, 1, 0, 0, 0, 0), (11.8, V(-0.6, 1.2, 0.8), V(-1, 1, 0.4), 0, 1, 0, 0, 0, 0),
    (12.4, V(-1.8, 2.6, 1.6), V(-1, 1, 0.3), 0, 1, 0, 0, 0, 0),
    ('hide', 12.45, 66.35),
    (66.4, V(3.0, 1.9, 1.3), V(-1, -0.5, -0.3), 0, 1, 0, 0, 0, 0), (67.0, V(2.3, 1.2, 1.0), V(-1, -0.6, -0.3), 0, 1, 0, 0, 0, 0), (68.2, V(1.45, 0.0, 0.45), V(-1, -0.6, -0.3), 0, 1, 0, 0, 0, 0),
    (69.0, V(0.9, YC + 0.12, 0.13), V(-1, -0.15, 0), 0, 1, 0, 0, 0, 0), (69.5, V(0.88, YC + 0.12, 0.0), V(-1, -0.15, 0), 1, 0, 0, 0, 0, 0),
    (70.1, V(0.88, YC + 0.12, 0.0), V(1, 0.3, 0), 1, 0, 1.0, 1, 0, 0), (73.3, V(0.86, YC + 0.12, 0.0), V(-1, -0.1, 0), 1, 0, 0, 1, 0, 0),
    (74.0, V(0.45, YC + 0.08, 0.0), V(-1, -0.1, 0), 1, 0, 1.3, 1, 0, 0), (75.4, V(-0.72, YC + 0.06, 0.0), V(-1, 0, 0), 1, 0, 1.3, 1, 0, 0),
    (75.9, V(-0.76, YC + 0.14, 0.0), V(-1, 0.2, 0), 1, 0, 0, 1, 0, 0), (76.2, V(-0.8, YC + 0.16, 0.08), V(-1, 0.3, 0.3), 0, 1, 0, 0, 0, 0),
    (77.0, V(-1.15, 0.25, 0.65), V(-0.4, 1, 0.3), 0, 1, 0, 0, 0, 0), (77.8, V(-0.75, 0.85, 0.3), V(0.5, -1, -0.3), 0, 1, 0, 0, 0, 0), (78.1, V(-0.55, 0.72, 0.1), V(0.6, -1, -0.1), 0, 1, 0, 0, 0, 0),
    (78.4, V(-0.52, 0.7, 0.0), V(0.6, -1, 0), 1, 0, 0, 1, 0, 0), (79.5, V(-0.52, 0.7, 0.0), V(0.6, -1, 0), 1, 0, 0, 1, 0, 0), (81.3, V(-0.05, 0.12, 0.0), V(0.62, -0.78, 0), 1, 0, 0.9, 1, 0, 0),
    (83.0, WRIM, V(-1, -0.05, 0), 1, 0, 0.9, 1, 0, 0), (84.3, WRIM, V(-1, 0, -0.25), 1, 0, 0, 1, 0, 0), (84.8, WRIM, V(-1, 0, -0.3), 1, 0, 0, 0.3, 1, 0),
    (96.3, WRIM, V(-1, 0, -0.3), 1, 0, 0, 0.3, 1, 0), (96.9, WRIM + V(0.06, 0, 0), V(-1, 0.1, -0.1), 1, 0, 0, 0, 0, 1), (98.0, WRIM + V(0.08, 0, 0), V(-1, 0.2, 0), 1, 0, 0, 0, 0, 1),
    (98.35, WRIM + V(0.1, 0, 0.06), V(0.6, 0.6, 0.4), 0, 1, 0, 0, 0, 0), (99.3, V(1.4, 1.6, 1.3), V(0.6, 1, 0.4), 0, 1, 0, 0, 0, 0),
    ('hide', 99.35, 999),
]
WAKS = [k for k in WAK if k[0] != 'hide']
def wa_state(t):
    for k in WAK:
        if k[0] == 'hide' and k[1] <= t <= k[2]: return None
    if t < WAKS[0][0]: return None
    if 8.85 <= t < 10.95:
        p, q = wasp_in(t); return dict(p=p, q=q, fold=1.0, flap=0, walk=1, tap=0.6, pry=0.0, droop=0.0)
    for a, b in zip(WAKS, WAKS[1:]):
        if a[0] <= t <= b[0]: break
    else: a = b = WAKS[-1]
    s = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 1.0
    i = WAKS.index(a); K = [(k[0], k[1]) for k in WAKS[max(0, i - 1):i + 3]]
    p = hermite(t, K) if (a[1] - b[1]).length > 1e-4 else a[1].copy()
    lid_h = 0.05 if (abs(p.x) < 0.24 and abs(p.y - YC) < 0.24 and p.z < 0.06 and a[3] > 0.5 and t > 15.0) else 0.0
    p = p + V(0, 0, lid_h * ss(1 - max(0, (math.hypot(p.x, p.y - YC) - 0.18) / 0.06)))
    fa = a[2].normalized(); fb = b[2].normalized()
    fw = fa.lerp(fb, ss(s)).normalized()
    up = FL
    if fw.z < -0.2: up = (FL + V(fw.x, fw.y, 0) * 0.35).normalized()
    f = lambda j: a[j] + (b[j] - a[j]) * ss(s)
    fold, flap = f(3), (a[4] if s < 0.5 else b[4]) if (a[4] != b[4]) else a[4]
    if flap: p = p + V(0, 0, 0.012 * math.sin(t * 9))
    return dict(p=p, q=quat(fw, up), fold=fold, flap=flap, walk=a[5], tap=f(6), pry=f(7), droop=f(8))
_WPH = []
_d = 0.0; _prev = None
for _f in range(int(6.0 * 120), int(100.0 * 120)):
    _s = wa_state(_f / 120)
    if _s and _s['flap'] == 0 and _prev is not None: _d += (_s['p'] - _prev).length
    _prev = _s['p'] if _s else None; _WPH.append(_d)
WSTRIDE = 0.11
def wphase(t):
    i = int((t - 6.0) * 120); i = max(0, min(len(_WPH) - 1, i)); return _WPH[i] / WSTRIDE
def wa_c(t, off=(0, 0.02, 0.05)):
    s = wa_state(t)
    return (mat(s['p'], s['q']) @ V(off)) if s else V(0.6, YC, 0.05)
def wa_head(t): return wa_c(t, (0, 0.13, 0.06))

# ------------------------------------------------------------------ beetles
def bt_walk(t, t0, t1, a, b):
    k = max(0.0, min(1.0, (t - t0) / (t1 - t0))); p = a.lerp(b, k); f = (b - a).normalized()
    return mat(p, quat(f, FL))
def held(t, kick=1.0):
    p, q, _ = sp_pose(t); M = mat(p, q) @ Matrix.Translation((0, 0.2, 0.07)) @ Matrix.Rotation(math.pi, 4, 'Y')   # in her fangs, belly up
    if kick: M = M @ Matrix.Rotation(0.3 * kick * math.sin(t * 19), 4, 'Y') @ Matrix.Rotation(0.18 * kick * math.sin(t * 13), 4, 'X')
    return M
HUSK1 = mat(V(0.11, YC + 0.06, floor_at(0.11, YC + 0.06) + 0.035), quat(V(1, 0.3, 0), V(0, 0, -1)))
HUSK2 = mat(V(-0.02, YC + 0.06, floor_at(-0.02, YC + 0.06) + 0.035), quat(V(0.3, 1, 0), V(0, 0, -1)))
def _wk(t0, t1, a, b): return lambda tt: bt_walk(tt, t0, t1, a, b)
BT1_W = [(21.9, 24.3, _wk(21.9, 24.3, V(-1.1, YC + 0.38, 0), V(1.2, YC + 0.38, 0))), (28.6, 30.85, _wk(28.6, 30.4, V(1.15, YC + 0.05, 0), V(0.40, YC + 0.05, 0)))]
BT2_W = [(59.4, 60.6, _wk(59.4, 60.4, V(0.75, YC + 0.06, 0), V(0.40, YC + 0.05, 0)))]
def bt1_S(t):
    for a, b, w in BT1_W:
        if a <= t < b: return w(t), 'walk', w
    if 30.85 <= t < 37.7: return held(t, 1.0 if t < 36.0 else 0.4), 'kick', 1.0 if t < 36.0 else 0.35
    if 37.7 <= t < 53.9: return HUSK1, 'dead', None
    return None, None, None
def bt2_S(t):
    for a, b, w in BT2_W:
        if a <= t < b: return w(t), 'walk', w
    if 60.6 <= t < 62.7: return held(t, 0.8), 'kick', 0.8
    if 62.7 <= t < 64.6: return HUSK2, 'dead', None
    return None, None, None
def bt1_M(t): return bt1_S(t)[0]
def bt2_M(t): return bt2_S(t)[0]

# ------------------------------------------------------------------ spiderlings
NB = 170; BABY = [inst('baby') for _ in range(NB)]
rgb_ = random.Random(8); BSPOT = []
while len(BSPOT) < NB:
    x = rgb_.uniform(-0.27, 0.27); y = rgb_.uniform(FY + 0.03, YC + 0.18)
    if (x / 0.3) ** 2 + ((y - YC) / 0.27) ** 2 > 1 or abs(x - 0.06) < 0.1 and abs(y - (YC + 0.03)) < 0.08: continue
    z = floor_at(x, y)
    if z < FLZ - 0.08 or z > FLZ + 0.12: continue
    BSPOT.append((V(x, y, z), rgb_.uniform(0, 6.28)))
B_T = [54.15 + 2.1 * (k / NB) ** 1.3 if k < 60 else 56.4 + 0.9 * (k - 60) / (NB - 60) for k in range(NB)]
NOUT = 40
HERO = min(range(NOUT, NB), key=lambda k: BSPOT[k][0].y + 0.3 * abs(BSPOT[k][0].x))
B_OUT = []
for k in range(NOUT):
    a = rgb_.uniform(0.3, 2.5); r = rgb_.uniform(0.8, 1.8)                 # fan out uphill, clear of the loop framing
    e = V(r * math.cos(a), YC + max(0.05, r * math.sin(a)) * 0.9, 0.0)
    B_OUT.append((99.8 + 1.6 * k / NOUT, e))
S2 = V(-1.25, FY + 0.025, 0.0)        # same place relative to the cut face as mum in frame 1, at 1/4 scale
B_OUT[0] = (99.85, S2)
def baby_M(k, t):
    """-> matrix or None"""
    if k < NOUT and t >= B_OUT[k][0] - 0.6 and t >= 99.0:
        t0, e = B_OUT[k]
        a = V(0.07 * math.cos(k), YC + 0.05 * math.sin(k), -0.55); m = V(0.07 * math.cos(k), YC + 0.04, 0.005)
        if t < t0: s = (t - (t0 - 0.6)) / 0.6; p = a.lerp(m, s); f = V(0, 0, 1); up = V(0, -1, 0)
        else:
            dur = (e - m).length / 0.32 if k else (S2 - m).length / 0.45
            s = min(1.0, (t - t0) / dur); p = m.lerp(e, s); f = (e - m).normalized(); up = FL
            p = p + V(0, 0, 0.002 * abs(math.sin(t * 30)))
            if k == 0 and s >= 1.0: return mat(p, quat(*QS))          # she starts digging her own hole, posed like mum in frame 1
        return mat(p, quat(f, up))
    if t < B_T[k] or t > 99.6: return None
    pos, spin = BSPOT[k]
    sk = ss((t - B_T[k]) / 0.5); p = SAC_P.lerp(pos, sk)
    if 62.7 <= t <= 64.6:
        hp = HUSK2.translation; d = hp - pos
        p = p + d * (0.55 * ramp(t, 62.8 + 0.004 * k, 63.6 + 0.004 * k)) if d.length < 0.3 else p
    jit = V(0.004 * math.sin(t * 13 + k), 0.004 * math.cos(t * 11 + k), 0.0025 * abs(math.sin(t * 9 + k))) if t > 58.2 else V(0, 0, 0)
    return mat(p + jit, quat(V(math.cos(spin + 0.3 * math.sin(t + k)), math.sin(spin + 0.3 * math.sin(t + k)), 0), FL))

# ------------------------------------------------------------------ state curves
def lid_open(t):
    K = [(15.2, 165), (18.3, 165), (19.1, 0), (26.3, 0), (27.2, 22), (30.6, 22), (30.7, 62), (31.25, 62), (31.45, 0), (49.45, 0), (49.75, 11), (49.95, 11), (50.1, 0),
         (60.15, 0), (60.35, 52), (60.92, 52), (61.08, 0), (70.0, 0), (70.3, 28), (70.55, 28), (70.75, 0), (73.0, 0), (73.15, 28), (73.4, 28), (73.6, 0), (84.9, 0), (85.9, 6), (86.5, 6), (87.2, 0),
         (99.3, 0), (99.8, 78)]
    a = keyval(t, K)
    if 91.0 <= t <= 94.5: a += 2.2 * abs(math.sin(2 * math.pi * 2.2 * t)) * (1 - ramp(t, 94.0, 94.5))
    return a
def lid_scale(t): return 0.0 if t < 15.25 else 0.25 + 0.75 * ramp(t, 15.3, 16.7)
def night_k(t): return max(ramp(t, 24.6, 25.4) * (1 - ramp(t, 42.9, 43.6)), ramp(t, 58.9, 59.5) * (1 - ramp(t, 64.6, 65.2)))
def rain_k(t): return ramp(t, 42.9, 43.6) * (1 - ramp(t, 53.6, 54.8))
NT = []
skip = ('OV_', 'sbar', 'wegg', 'rainm', 'sun', 'moon', 'crater')
for m in bpy.data.materials:
    if not m.use_nodes or m.name.startswith(skip) or m.name == 'ink': continue
    for n in list(m.node_tree.nodes):
        if n.type != 'EMISSION': continue
        inp = n.inputs[0]
        if inp.is_linked:
            src = inp.links[0].from_socket; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0; m.node_tree.links.new(src, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], inp)
            NT.append(('mix', mx.inputs[7], None, m.name.startswith('silk_soft')))
        else: NT.append(('def', inp, tuple(inp.default_value), m.name.startswith('silk_soft')))
def set_weather(t):
    kn, kr = night_k(t), rain_k(t)
    tint = Vector((1, 1, 1)).lerp(Vector((0.74, 0.8, 0.88)), kr).lerp(Vector((0.36, 0.46, 0.86)), kn)
    for kind, sock, d0, silk in NT:
        tn = Vector((1, 1, 1)).lerp(tint, 0.45) if silk else tint
        if kind == 'mix': sock.default_value = (tn.x, tn.y, tn.z, 1)
        else: sock.default_value = (d0[0] * tn.x, d0[1] * tn.y, d0[2] * tn.z, d0[3])
    hD, zD, _ = sky.mix_states('day', 'rain', kr); hN = srgb(sky.STATES['night'][0]); zN = srgb(sky.STATES['night'][1])
    hh = Vector(hD).lerp(Vector(hN), kn); zz = Vector(zD).lerp(Vector(zN), kn)
    h, z = sky._world(); h.outputs[0].default_value = (*hh, 1); z.outputs[0].default_value = (*zz, 1)
    SUN.data.energy = 3.5 * (1 - 0.55 * kn - 0.35 * kr)
    celestial(t)
    for c in STARS.children: c.hide_render = kn < 0.5
    for g in H.get('clouds', []):
        for c in g.children: c.hide_render = kn > 0.5

# ------------------------------------------------------------------ captions + labels
W = json.load(open(os.path.normpath(os.path.join(HERE, '..', 'vo', 'td_vo_locked_words.json'))))
W = W['words'] if isinstance(W, dict) else W
RED = {'wasp', 'eats', 'alive', 'starving', 'crumbling', 'rain', 'pours', 'hungry', 'scrapes', 'hooks', 'egg', 'grub'}
def chunks():
    out = []; cur = []
    for i, w in enumerate(W):
        word = w['word']; clean = word.strip('.,…').replace('…', '')
        cur.append((clean, w)); txt = ' '.join(c[0] for c in cur)
        nxt = W[i + 1]['word'].strip('.,…') if i + 1 < len(W) else ''
        if word[-1] in ',.…' or word.endswith('...') or len(txt + ' ' + nxt) > 15 or len(cur) >= 3: out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for j, ch in enumerate(out):
        t0 = ch[0][1]['start'] - 0.04; t1e = ch[-1][1]['end']
        t1 = out[j + 1][0][1]['start'] - 0.04 if j + 1 < len(out) else T_END
        if t1 - t1e > 0.45: t1 = t1e + 0.3
        res.append((t0, t1, [(c[0].upper(), round(c[1]['start'], 3), c[0].lower().strip("'") in RED) for c in ch]))
    return res
CAPS = chunks()
LIDC = V(0, YC, 0.03)
LABELS = [
    (2.6, 3.8, 'FRONT DOOR', lambda t: V(0, YC + 0.05, 0.0)),
    (4.3, 4.95, 'SAFE ROOM', lambda t: CH + V(0.12, 0, 0.06)),
    (1.5, 2.35, '20 CM DEEP', lambda t: sp_c(t)),
    (9.8, 10.8, 'WASP EGG', lambda t: EGG.matrix_world.translation),
    (11.1, 12.5, 'WASP GRUB', lambda t: GR['segs'][3].matrix_world.translation),
    (17.0, 18.0, 'HINGE', lambda t: V(-0.26, YC - 0.02, 0.02)),
    (19.56, 20.6, 'TRAPDOOR', lambda t: LIDC),
    (32.34, 33.5, 'AMBUSH', lambda t: sp_head(t)),
    (41.38, 42.6, 'SILK LINING', lambda t: V(-0.12, YC + 0.12, -1.1)),
    (52.86, 53.9, 'CORK LID', lambda t: LIDC),
    (57.4, 58.3, '3 MM', lambda t: BABY[HERO].matrix_world.translation),
    (63.18, 64.3, 'NURSERY', lambda t: CH),
    (75.6, 76.7, 'CAMOUFLAGE', lambda t: LIDC),
    (92.0, 93.8, '38x HER WEIGHT', lambda t: sp_c(t)),
    (94.78, 95.9, 'DEATH GRIP', lambda t: sp_head(t)),
]

# ------------------------------------------------------------------ camera (beaver camera: one shot per clause, 0.6 s glide peaking on the word, 12% push + side drift)
def ydir(yaw, pit):
    y, p = math.radians(yaw), math.radians(pit); return Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
SP_T = lambda t: sp_c(t)
SPH = lambda t: sp_head(t)
WA_VR = [(5.5, 12.44), (66.4, 99.34)]
def wa_clamp(t):
    best = None
    for a, b in WA_VR:
        c = min(max(t, a), b)
        if best is None or abs(c - t) < abs(best - t): best = c
    return best
WA_T = lambda t: wa_c(wa_clamp(t), (0, 0.17, 0.1))      # final v3: visual centre of the wasp (root is at its tail)
def follow(fn, lag=0.2): return lambda t: (fn(t - lag) + fn(t) + fn(t + lag)) / 3
SPF = follow(SP_T); WAF = follow(WA_T); WAC = follow(WA_T, 0.05)
def WAS(t):   # final v3: wasp centre smoothed over +-0.4 s (gaussian) so the camera glides instead of jerking
    acc = Vector(); ws = 0.0
    for j in range(-4, 5):
        w = math.exp(-0.5 * (j / 2.0) ** 2); acc += WA_T(t + 0.1 * j) * w; ws += w
    return acc / ws
B1T = lambda t: (bt1_M(t) or Matrix.Translation((0, YC, 0))).translation + V(0, 0, 0.03)
B0T = lambda t: (baby_M(0, t) or Matrix.Translation(S2)).translation + V(0, 0, 0.05 * BL / 0.30)
def WFL(t):
    s_ = wa_state(t)
    if not s_: return LIDC
    return sum((d['segs'][1].matrix_world.translation for d in WA['ik'] if d['k'] == 0), Vector()) / 2
D0 = 1.05; YAW0, PIT0 = -38, 16
def ABDT(t): p, q, _ = sp_pose(t); return p + q @ SP['abd_top']
SH = [  # t (clause's first word), target (vector or fn), yaw deg | direction Vector | 'path', pitch deg, distance
    (0.0, SPF, YAW0, PIT0, D0),                      # If a spider digs a hole in a hillside (she digs on the surface, dirt flies)
    (0.7, lambda t: V(0.1, YC, max(dig_ft(t - 0.25) - 0.08, -1.75)), 0, 4, 1.05),   # (cutaway: follow her down the 20 cm, ruler beside her)
    (2.44, V(0, YC + 0.02, 0.0), -16, 52, 1.05),     # she's already got a front door
    (4.04, CH, 0, 5, 1.15),                          # and a safe place for her babies
    (5.0, lambda t: SAC_P, -8, 10, 0.3),             # (push into the see-through sac: the babies inside)
    (6.12, WAS, -52, 10, 0.95),                   # but a spider wasp hunts this hillside (predator alone, close)
    (8.48, V(0.0, YC + 0.08, -0.12), 0, 14, 1.0),   # and if it finds her (lands at her door and backs down her tunnel)
    (9.64, lambda t: ABDT(t) + V(0, 0, 0.07), 0, 4, 0.6),   # it lays an egg on her (tail on her abdomen)
    (10.94, lambda t: ABDT(t), 0, 6, 0.36),          # and its grub eats her alive
    (13.34, V(0, YC, 0.02), -18, 42, 0.95),          # So she spins silk into the soil (walks the rim)
    (15.28, V(-0.4, YC, 0.05), -8, 24, 0.85),        # and builds a thick,
    (16.20, V(-0.42, YC, 0.04), -30, 36, 0.62),      # round lid,
    (17.00, V(-0.24, YC, 0.02), 6, 16, 0.6),         # hinged on one side, (the silk hinge on the left)
    (18.02, V(0, YC, -0.1), 0, 4, 0.9),              # and pulls it shut from below.
    (19.56, V(0, YC, -0.3), 0, 14, 1.65),            # That's the trapdoor.
    (20.80, V(0, YC, -0.16), 0, 2, 0.75),            # But behind a shut door,
    (22.08, B1T, -26, 12, 0.95),                     # she can't see food walking past,
    (24.06, lambda t: sp_head(t) + V(0, 0, -0.02), 10, 0, 0.5),   # and she's starving.
    (24.50, 'sky', 'sky', 0, 0),                     # So at night (slow tilt up to the moon and back: night falls)
    (26.50, V(0.05, YC + 0.05, 0.04), 30, 14, 0.9),  # ...she props the lid open,
    (27.70, V(0.14, YC + 0.0, 0.03), 44, 4, 0.5),    # just enough to peek out,
    (28.94, lambda t: B1T(t).lerp(V(0.2, YC, 0.02), 0.5), 32, 10, 1.15),   # and when a beetle steps too close,
    (30.58, V(0.2, YC + 0.02, 0.02), 36, 12, 0.9),   # she drags it down in a blink.
    (32.34, V(0, YC, -0.38), 0, 4, 1.15),            # That's the ambush.
    (33.72, lambda t: B1T(t), 8, 3, 0.48),           # But every beetle kicks on the way down, (close on the kicking legs)
    (35.84, V(0, YC, -1.15), 0, 3, 1.85),            # and the dirt walls start crumbling into the hole.
    (38.24, lambda t: sp_c(t) + V(0, 0, 0.05), 0, 3, 0.85),   # So she coats the whole tunnel in silk, (zig-zag over every wall)
    (40.40, V(-0.08, YC + 0.05, -0.5), 18, 2, 0.6),  # like wallpaper.
    (41.38, V(0, YC, -1.0), 0, 2, 2.3),              # That's the silk lining.
    (42.50, 'sky', 'sky', 0, 0),                     # But in winter (tilt up: grey rain clouds)
    (44.20, V(0, 1.2, 0.35), -22, 28, 3.3),          # rain pours down the hillside,
    (45.68, V(0, YC, -0.04), 0, 8, 0.85),            # straight at her door. (cutaway: it drips in)
    (47.04, V(-0.1, YC, -0.05), 0, 5, 0.6),          # So she cuts the lid's edge at a slant,
    (49.34, V(0, YC, 0.0), 6, 8, 0.75),              # so it plugs the hole like a cork,
    (51.14, V(0, YC + 0.05, 0.03), -34, 22, 0.95),   # and the rain runs right over.
    (52.86, V(0, YC, 0.0), -14, 24, 1.3),            # That's the cork lid.
    (53.76, CH + V(0, 0, 0.1), 0, 4, 1.05),          # But now her babies have hatched at the bottom, (mum just above them)
    (56.54, CH + V(0, 0, 0.06), -12, 12, 0.8),       # hundreds of them,
    (57.32, lambda t: BSPOT[HERO][0] + V(0, 0, 0.01), 4, 8, 0.32),   # too small to hunt,
    (58.38, CH + V(0, 0, 0.08), 8, 4, 0.82),        # and all hungry.
    (58.80, 'sky', 'sky', 0, 0),                     # So she hunts every night (tilt up: night)
    (60.30, V(0.22, YC + 0.02, 0.02), 34, 12, 0.9),  # ...the strike
    (61.06, lambda t: sp_c(t), 0, 2, 1.05),          # and carries food down to them all winter.
    (63.18, CH, 0, 4, 1.1),                          # That's the nursery.
    (64.00, 'sky', 'sky', 0, 0),                     # But all that hunting (tilt up: day)
    (65.80, V(0, YC + 0.04, 0.02), -18, 55, 0.8),    # ...scrapes the door's edge clean,
    (67.16, WAS, 10, 12, 1.0),                   # and a spider wasp flying over
    (68.60, lambda t: WAS(t).lerp(LIDC, 0.15), 72, 30, 1.45),   # v5: pitch 16->30 so the empty sky past the world edge stays out of frame (aadi: void)   # lands right beside it.
    (70.20, V(-0.06, YC, 0.03), -14, 30, 1.05),      # So she pats loose soil over the lid, (out, scoop, carry)
    (72.40, V(0.03, YC, 0.02), -22, 40, 0.72),       # until it looks like the ground,
    (73.74, lambda t: WAS(t).lerp(LIDC, 0.08), -36, 14, 1.05),   # and the wasp walks right over it.
    (75.60, V(0, YC + 0.02, 0.0), -18, 22, 1.3),     # That's the camouflage.
    (77.08, WAS, -22, 14, 1.05),                   # But a spider wasp doesn't need to see the door.
    (79.54, WAS, -30, 14, 1.0),   # It comes back on foot,
    (81.16, lambda t: WAS(t) + (wa_head(t) - wa_c(t)) * 0.5, -50, 8, 0.55),   # tapping the dirt with its antennae, (side on, orange antennae)
    (82.96, lambda t: WAS(t).lerp(V(0.22, YC, 0.02), 0.1), -12, 16, 0.95),   # finds the edge of the lid,
    (84.30, lambda t: WFL(t), 12, 12, 0.32),          # and hooks its spiny legs under it. (close on the spines)
    (86.52, lambda t: sp_head(t, 0.13) + V(0, 0.02, -0.03), 'pos', 0, lambda t: V(-0.15, YC + 0.0, sp_head(t, 0.13).z - 0.09)),   # (inside the tunnel, looking up)   # So she grabs the underside with her fangs, (close)
    (89.14, lambda t: sp_c(t), 0, 3, 0.62),          # braces her legs on the silk walls,
    (90.96, lambda t: sp_c(t) + V(0, 0, 0.1), 0, 5, 1.0),   # and holds it shut with a force thirty-eight times her own weight. (strain + shake)
    (94.78, V(-0.08, YC, -0.08), -10, 8, 1.45),      # That's the death grip.
    (96.22, WAS, -30, 10, 0.9),         # The wasp grows tired then gives up,
    (98.00, WAS, -30, 14, 1.3),   # and flies away.
    (98.60, 'sky', 'sky', 0, 0),                     # Next spring (tilt up: spring sky)
    (99.90, V(0, YC + 0.05, 0.0), -24, 36, 1.0),     # her spiderlings climb out,
    (101.24, V(-0.3, YC + 0.35, 0.0), -22, 44, 1.8), # walk off across the dirt,
    (102.34, B0T, YAW0, PIT0, D0 * (BL / 0.30) / 0.88),     # and find out for themselves that... (lands on frame 1's framing)
]
SIDE = [(-1) ** i for i in range(len(SH))]
def shot_pose(i, t):
    t0, tg, yaw, pit, d = SH[i]; t1 = SH[i + 1][0] if i + 1 < len(SH) else T_END
    if yaw == 'pos':
        tgv = tg(t) if callable(tg) else tg; return (d(t) if callable(d) else d), tgv
    k = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    tgv = tg(t) if callable(tg) else tg
    dr = d * (1 - 0.12 * k)
    if yaw == 'wface':   # predator face: in front of the wasp, a little to its side and above
        fw = Vector()
        for dt_ in (-0.3, -0.15, 0.0, 0.15, 0.3):                      # smoothed heading: no snaps
            s_ = wa_state(wa_clamp(t + dt_)); fw += (s_['q'] @ V(0, 1, 0)) if s_ else V(-1, 0, 0)
        fw.z *= 0.5; fw = fw.normalized()
        dirv = (fw * 0.8 + V(0, -0.55, 0.25)).normalized(); off = dirv * dr; sd = V(0, 0, 1).cross(dirv).normalized()
    else:
        y, p = math.radians(yaw), math.radians(pit)
        off = ydir(yaw, pit) * dr; sd = Vector((math.cos(y), math.sin(y), 0))
    side = sd * (d * 0.035 * (k - 0.5) * SIDE[i]) if (0 < i < len(SH) - 1 and yaw != 'wface') else Vector()
    return tgv + off + side, tgv + side * 0.5
GL = 0.3
def sky_arc(i, t):
    """one smooth move from the last shot to the next, tilting up to the sky and back down while the light changes (aadi v1)"""
    t0, t1 = SH[i][0], SH[i + 1][0]
    c0, g0 = shot_pose(i - 1, t0); c1, g1 = shot_pose(i + 1, t1)
    u0 = max(0.0, min(1.0, (t - t0) / (t1 - t0))); u = ss(u0)
    bell = ss(min(1.0, u0 / 0.38)) * ss(min(1.0, (1 - u0) / 0.38))          # rise, hold on the moon/sky, settle
    c = c0.lerp(c1, u) + V(0, 0, 0.35 * bell)
    if c.y > FY + 0.01: c.z = max(c.z, 0.08 + 0.3 * bell)
    d = (g0 - c0).normalized().lerp((g1 - c1).normalized(), u).normalized()
    ds = (SKYPT - c).normalized()
    d = d.lerp(ds, bell).normalized()
    return c, c + d * 1.0
_GB = {}
def glide_bad(i):
    """hard cut instead of a glide when the glide line would pass through the soil"""
    if i not in _GB:
        t = SH[i][0]; c0, _ = shot_pose(i - 1, t); c1, _ = shot_pose(i, t)
        _GB[i] = any(cam_bad(c0.lerp(c1, k / 8)) for k in range(1, 8)) or any(c0.lerp(c1, k / 8).y > FY + 0.01 and c0.lerp(c1, k / 8).z < 0.0 and abs(c0.lerp(c1, k / 8).x) < 3.2 for k in range(1, 8))
    return _GB[i]
def gl_of(i):
    if i <= 0 or 'sky' in (SH[i][2], SH[i - 1][2]): return GL
    base = 0.9 if (SH[i][2] == 'wface' or glide_bad(i)) else GL
    if SH[i][0] in WT or SH[i - 1][0] in WT:        # final v3: slower glides into and out of the wasp shots, never overlapping a neighbour
        gp = SH[i][0] - SH[i - 1][0]; gn = (SH[i + 1][0] - SH[i][0]) if i + 1 < len(SH) else 9.0
        base = max(base, min(0.75, 0.45 * gp, 0.45 * gn))
    return base
WT = {6.12, 67.16, 68.60, 73.74, 77.08, 79.54, 81.16, 82.96, 96.22, 98.00}
def cam_at(t):
    i = 0
    while i + 1 < len(SH) and SH[i + 1][0] - (0.0 if 'sky' in (SH[i + 1][2], SH[i][2]) else gl_of(i + 1)) <= t: i += 1
    if SH[i][2] == 'sky': c, g = sky_arc(i, t); return c, g, LENS
    c, g = shot_pose(i, t)
    if 91.0 <= t <= 94.5:                                                  # strain: the camera shakes with her pull
        sh = V(0.004 * math.sin(t * 41), 0.0, 0.004 * math.sin(t * 33 + 1)); c = c + sh; g = g + sh * 0.5
    G = gl_of(i); WL = 13.0                                               # wide lens for the inside-the-tunnel shot
    lens = WL if SH[i][2] == 'pos' else LENS
    if i > 0 and SH[i - 1][2] != 'sky' and t < SH[i][0] + G:
        sl = ss((t - (SH[i][0] - G)) / (2 * G))
        lens = (WL if SH[i - 1][2] == 'pos' else LENS) * (1 - sl) + lens * sl
        s = ss((t - (SH[i][0] - G)) / (2 * G)); c0, g0 = shot_pose(i - 1, t)
        if SH[i][1] is WAS and glide_bad(i):          # final v3 crane: pull straight back from the sac, rise past the cut face, tilt up to the wasp gently
            u = (t - (SH[i][0] - G)) / (2 * G); u = max(0.0, min(1.0, u)); us = ss(u)
            B1 = Vector((c0.x, FY - 2.0, c0.z)); B2 = Vector((c.x * 0.5, FY - 2.0, 0.3))
            c = (1 - us) ** 3 * c0 + 3 * (1 - us) ** 2 * us * B1 + 3 * (1 - us) * us * us * B2 + us ** 3 * c
            k = ss(max(0.0, min(1.0, (u - 0.2) / 0.7))); M = Vector((0.0, FY + 0.25, 0.05))
            return c, (1 - k) ** 2 * g0 + 2 * (1 - k) * k * M + k * k * g, lens
        if 'sky' not in (SH[i][2], SH[i - 1][2]) and glide_bad(i):                # swing out in front of the cut face and over, never through soil
            W = (c0 + c) * 0.5; W.y = min(W.y, c0.y, c.y, FY - 1.6); W.z = max(W.z, c0.z, c.z, 0.35)
            c = (1 - s) ** 2 * c0 + 2 * (1 - s) * s * W + s * s * c
            s = ss(max(0.0, (s - 0.3) / 0.7))                                # keep looking at the subject while pulling out, then pan
        else:
            arc = 0.12 * (c - c0).length * math.sin(math.pi * s)
            c = c0.lerp(c, s) + Vector((0, 0, arc))
        g = g0.lerp(g, s)
    return c, g, lens
def underground_view(p, g): return p.y < FY - 0.02 and g.z < -0.03
# ------------------------------------------------------------------ per-frame state
SAC_R = tuple(SACD['shell'].scale); SAC_B0 = [o.location.copy() for o in SACD['babies']]
def shaft_proj(F):
    d = V(F.x, F.y - YC, 0.0)
    if -2.03 < F.z < -0.05 and d.length > 1e-4: dd = d.normalized() * 0.185; return V(dd.x, YC + dd.y, F.z)
    return F
def MUMW(tt): p, q, _ = sp_pose(tt); return mat(p, q)
def WAW(tt):
    s_ = wa_state(tt)
    return mat(s_['p'], s_['q']) if s_ else None
def pose_wasp_feet(t, M, s_):
    ik = WA['ik']
    if s_['flap']: feet = [M @ (d['rest'] * 0.55 + V(0, 0, 0.035)) for d in ik]
    else:
        Wf = lambda tt: WAW(tt) or M
        feet = C2.gait_feet(ik, Wf, t, P=0.34, duty=0.55, lift=0.03, offsets=WA['offs'], idle=0.18)
        for i, d in enumerate(ik):
            if s_['pry'] > 0 and d['k'] == 0: feet[i] = feet[i].lerp(M @ V(d['rest'].x * 0.45, d['rest'].y + 0.06, -0.015), s_['pry'])
            if s_['droop'] > 0: feet[i] = feet[i].lerp(M @ V(d['rest'].x * 1.15, d['rest'].y, 0), s_['droop'] * 0.5)
    up = (M.to_3x3() @ V(0, 0, 1)).normalized()
    C2.pose_legs(ik, M, feet, up, shaft_proj)
def pose_mum(t, Mw, ex):
    s = SP['s']
    feet = C2.gait_feet(SP['legs'], MUMW, t, P=0.3, duty=0.6, lift=0.035, offsets=C2.SP_OFFS, idle=0.2)
    for i, d in enumerate(SP['legs']):
        r = d['rest']; k = d['k']; sd = d['side']; F = feet[i]
        if ex['spread'] > 0: F = F.lerp(Mw @ V(r.x * 1.25, r.y * 1.15, r.z), ex['spread'])
        if ex['dig'] > 0 and k <= 1:                                   # front legs rake the soil
            ph = t * 14 + (0 if sd > 0 else math.pi) + k * 1.3
            F = F.lerp(Mw @ V(r.x * 0.6, r.y * (0.85 + 0.3 * math.sin(ph)), 0.02 * s + 0.025 * s * max(0.0, math.sin(ph))), ex['dig'])
        if ex['front_up'] > 0 and k <= 1:                              # front legs up: grab / strike / hold
            tgt = V(r.x * 0.7, r.y * 1.1, 0.13 * s) if k == 0 else V(r.x * 0.9, r.y, 0.07 * s)
            F = F.lerp(Mw @ tgt, ex['front_up'] * (1.0 if k == 0 else 0.5))
        if ex['par'] > 0: F = F.lerp(Mw @ V(r.x * 0.35, r.y * 0.35, 0.05 * s), ex['par'])   # stung: legs curl in
        if t >= 86.6 and k <= 1:                                       # death grip: front legs hooked on the lid's underside
            F = F.lerp(V(sd * (0.07 + 0.05 * k), YC + 0.06 + 0.04 * k, -0.1), ramp(t, 86.6, 87.0))
        feet[i] = F
    abd_s = ex['abd_s'] * (1 + 0.02 * math.sin(t * 3.0))             # breathing
    C2.pose_spider(SP, Mw, feet, abd_s=abd_s, abd_p=ex['abd_p'], fang=max(ex['front_up'], 0.6 * ex['dig']), proj=shaft_proj)
def HBW(tt):
    t0 = max(99.0, B_OUT[0][0] - 0.6); M = baby_M(0, max(tt, t0)); return M if M is not None else baby_M(0, t0 + 0.01)
def pose_hero(t, M):
    feet = C2.gait_feet(HB['legs'], HBW, t, P=0.16, duty=0.6, lift=0.01, offsets=C2.SP_OFFS, idle=0.2)
    if t > B_OUT[0][0] + (S2 - V(0.07, YC + 0.04, 0.005)).length / 0.45:   # arrived: digs like mum in frame 1
        for i, d in enumerate(HB['legs']):
            r = d['rest']; k = d['k']; sd = d['side']
            if k <= 1:
                ph = t * 14 + (0 if sd > 0 else math.pi) + k * 1.3
                feet[i] = M @ V(r.x * 0.6, r.y * (0.85 + 0.3 * math.sin(ph)), 0.02 * HB['s'] + 0.025 * HB['s'] * max(0.0, math.sin(ph)))
    C2.pose_spider(HB, M, feet, fang=0.6)
def setm(o, M, on=True):
    o.hide_render = not on
    if on: o.matrix_world = M
INKS = None
def update(t):
    global INKS
    sc.frame_current = int(round(t * FPS))
    set_weather(t)
    # dig
    ft = dig_ft(t)
    FILL.hide_render = t > 2.45; FILL.scale.z = max(0.005, (ft - (-DEPTH - 0.1)) / 2)
    FILL.scale.x = FILL.scale.y = TR * (1.03 if t < 0.9 else 0.985)            # no dark seam line down the face before she digs
    GCAP.hide_render = t >= 0.9; dk = ss((t - 0.05) / 0.8)                      # grass intact, then a growing patch of scratched dirt
    DPATCH.hide_render = t >= 0.9 or dk < 0.02
    DPATCH.scale.x = DPATCH.scale.y = TR * (0.25 + 0.75 * dk)
    DFACE.hide_render = not (0.9 < t < 2.4)
    if not DFACE.hide_render: DFACE.location = (0, YC, ft + 0.005); DFACE.scale.z = 0.05 * (0.6 + 0.4 * math.sin(t * 14) ** 2)
    for (o, k, off, vz, dl) in DCL:
        t0 = DIG[0] + (k + 0.2) * (DIG[1] - DIG[0]) / NSTROKE + dl; dt = t - t0
        on = 0.0 <= dt < 0.55 and t < 2.45; o.hide_render = not on
        if on:
            z0 = dig_ft(t0) + 0.04; z = z0 + vz * dt - 4.5 * dt * dt
            o.location = (off.x * (1 + 2 * dt), YC + off.y * (1 + 2 * dt), min(z, -0.03))
    CFILL.hide_render = t > 2.4
    # pellets
    for i, o in enumerate(PEL):
        p = pellet_pos(i, t)
        if p is None or t > 15.4: o.hide_render = True; continue
        if t > 13.4:
            k = ramp(t, 13.4 + 0.02 * (i % 30), 14.6 + 0.02 * (i % 30)); rim = V(0, YC, 0.01) + (p - V(0, YC, 0)).normalized() * 0.21
            rim.z = 0.01; p = p.lerp(rim, k); o.scale = (o.scale.x,) * 3 if False else o.scale
            if k > 0.98: o.hide_render = True; continue
        o.hide_render = False; o.location = p
    rk = ramp(t, 13.5, 15.0); RIMSILK.hide_render = True;   # final v5 (aadi: weird ring around the door) -> no white rim torus
    _rk_unused = t < 13.5; RIMSILK.scale = (0.9 + 0.1 * rk, 0.9 + 0.1 * rk, max(0.02, rk))
    # lid
    ls = lid_scale(t); LID.hide_render = ls <= 0.0
    for o in LIDMOSS: o.hide_render = ls <= 0.0 or (64.7 <= t <= 72.6)
    if ls > 0: LID.scale = (ls, ls, ls)
    lid_shape(ramp(t, 47.4, 49.0))
    LID_PIV.rotation_euler = (0, math.radians(-lid_open(t)), 0)          # hinge on the left edge, opens to the left
    for o in (HINGE_RIM, HINGE_TOP): o.hide_render = ls <= 0.0
    sk = ramp(t, 64.8, 65.9) * (1 - ramp(t, 70.7, 73.2))
    SCRAPE.hide_render = sk < 0.02; SCRAPE.scale = (0.8 + 0.2 * sk, 0.8 + 0.2 * sk, 0.06 * sk)
    for j, c in enumerate(LCRUMB): c.hide_render = t < 72.05 + 0.9 * j / len(LCRUMB)
    # sleeve (silk lining)
    lined = t >= 40.9; SOIL.hide_render = lined; H['soil_silk'].hide_render = not lined
    if t < 38.3 or lined: SLEEVE.hide_render = True
    else:
        top = min(SLEEVE_TOP, sp_pose(min(t, 40.3))[0].z - 0.08)
        if t >= 40.3: top = top + (SLEEVE_TOP - top) * ss((t - 40.3) / 0.6)     # final v4: grows smoothly to the rim, no pop
        SLEEVE.hide_render = False; SLEEVE.scale.z = max(0.01, top - (-DEPTH + 0.12))
    # egg sac: see-through, spiderlings visible inside (aadi v1)
    g = ramp(t, 4.4, 4.9); on = g > 0.02 and t < 54.3
    for o in (SACD['shell'], SACD['net']):
        o.hide_render = not on
        if on: o.scale = tuple(x * g for x in SAC_R)
    for j, (o, b0) in enumerate(zip(SACD['babies'], SAC_B0)):
        o.hide_render = not on
        if on:
            o.location = SAC_P + (b0 - SAC_P) * g + (V(0.002 * math.sin(t * 7 + j), 0.002 * math.cos(t * 6 + j), 0) if t > 50 else V(0, 0, 0))
            o.scale = (1.05 * g,) * 3
    # spider (IK legs, always moving)
    p, q, mv = sp_pose(t); ex = sp_extra(t); Mw = mat(p, q)
    if ex['dig'] > 0 and t < 3.0: Mw = Mw @ Matrix.Rotation(0.09 * ex['dig'] * math.sin(t * 14), 4, 'X') @ Matrix.Rotation(0.05 * ex['dig'] * math.sin(t * 7), 4, 'Z')   # body rocks with each scoop
    if 91.0 <= t <= 94.5: Mw = Matrix.Translation((0, 0, -0.016 * abs(math.sin(2 * math.pi * 2.2 * t)))) @ Mw   # heaves down against the wasp
    pose_mum(t, Mw, ex)
    EGG.hide_render = not (9.75 <= t < 11.0)
    MUD.hide_render = not (71.45 <= t < 72.1)
    if not MUD.hide_render: MUD.location = sp_head(t, 0.15) + V(0, 0, -0.01)
    gon = 11.0 <= t <= 12.85; C2.hide_list(GR['objs'], gon)
    if gon:
        Ma = SP['abd'].matrix_world @ Matrix.Translation(SP['abd_top'] + V(0, 0.012, -0.004))
        C2.pose_grub(GR, Ma, t, grow=0.35 + 0.65 * ramp(t, 11.0, 12.3), chew=1.0)
    # wasp
    s_ = wa_state(t); td_rig.hide(WA, s_ is not None)
    if s_:
        tug = 0.0
        M = mat(s_['p'], s_['q'])
        if 91.0 <= t <= 94.5: M = M @ Matrix.Translation((0, -0.012 * abs(math.sin(2 * math.pi * 2.2 * t)), 0))
        td_rig.pose_wasp(WA, M, t=t, walk=0, fold=s_['fold'], flap=s_['flap'], tuck=float(s_['flap']), tap=s_['tap'], pry=s_['pry'], droop=s_['droop'])
        pose_wasp_feet(t, M, s_)
    C2.hide_wasp_legs(WA, s_ is not None)
    # beetles (walk with a tripod gait, kick upside down in her fangs)
    for B, fn in ((BT1, bt1_S), (BT2, bt2_S)):
        M, mode, w = fn(t); C2.hide_beetle(B, M is not None)
        if M is None: continue
        if mode == 'walk': feet = C2.gait_feet(B['legs'], w, t, P=0.22, duty=0.55, lift=0.02, offsets=C2.BT_OFFS, idle=0.1)
        elif mode == 'kick': feet = C2.kick_feet(B, M, t, amp=w)
        else: feet = C2.kick_feet(B, M, 0.3, amp=0.0)
        C2.pose_beetle(B, M, feet)
    # spiderlings
    for k, o in enumerate(BABY):
        M = baby_M(k, t)
        if k == 0:
            o.hide_render = True; C2.hide_spider(HB, M is not None)
            if M is not None: pose_hero(t, M)
            continue
        setm(o, M, M is not None)
    # scale bar under baby 0 (too small to hunt)
    sb = False                                   # final v4: the white scale bar flashed across the lens in the glides (aadi: white flashes)
    SBAR.hide_render = not sb
    if sb:
        kk = ss((t - 57.3) / 0.2) * (1 - ss((t - 58.2) / 0.2)); bp = BABY[HERO].matrix_world.translation
        SBAR.matrix_world = Matrix.Translation(bp + V(0, -0.05, 0.003)) @ Matrix.Diagonal((max(0.01, kk), 1, 1, 1)) @ Matrix.Scale(1, 4)
    # rain
    kr = rain_k(t); cp_ = cam_at(t)[0]
    for i, o in enumerate(RAIN):
        if kr < 0.05 or i > NR * kr: o.hide_render = True; continue
        b = RAIN_B[i]; z = (b.z - 9.0 * t) % 2.4
        o.hide_render = False; o.location = (b.x, b.y + 0.18 * z, z)
    a_on = 44.0 <= t <= 47.4; b_on = 51.0 <= t <= 53.9
    for o in STRA: o.hide_render = not a_on
    for o in STRB: o.hide_render = not b_on
    for m_, t0_, on_ in ((WMA, 44.0, a_on), (WMB, 51.0, b_on)):
        if on_: m_.node_tree.nodes['T'].outputs[0].default_value = t; m_.node_tree.nodes['F'].outputs[0].default_value = 1.15 * ramp(t, t0_, t0_ + 1.5)
    for i, o in enumerate(DROP):
        on = False
        if False:
            u = ((t - 44.0) / 2.6 + DROP_PH[i]) % 1.0; x0 = DROP_X[i]
            if t < 47.3: path = [V(x0 * 1.6, 2.6, 0.62), V(x0 * 1.2, 1.4, 0.2), V(x0 * 0.7, 0.4, 0.015), V(x0 * 0.4, YC + 0.12, 0.012)]
            else: path = [V(x0 * 1.6, 2.6, 0.62), V(x0 * 1.2, 1.4, 0.2), V(x0 * 0.7, 0.4, 0.015), V(x0 * 0.3, YC + 0.1, 0.06), V(x0 * 1.4 + (0.3 if x0 > 0 else -0.3), FY + 0.05, 0.012)]
            seg = u * (len(path) - 1); j = min(int(seg), len(path) - 2); f = seg - j
            pp = path[j].lerp(path[j + 1], f); on = True
            o.location = pp; o.rotation_euler = (0, 0, math.atan2(-(path[j + 1] - path[j]).x, (path[j + 1] - path[j]).y))
        o.hide_render = not on
    for i, o in enumerate(DRIP):
        on = 45.9 <= t <= 47.4
        if on:
            ph = ((t - 45.9) * 1.6 + i / NDP) % 1.0; x = -0.15 + 0.3 * (i % 5) / 4
            o.location = (x * 0.8, YC + 0.06, -0.06 - 0.9 * ph * ph)
        o.hide_render = not on
    for i, o in enumerate(CRUMB):
        p0, t0 = CR_P[i]
        if t < t0 or t > 41.0: o.hide_render = True; continue
        dt = t - t0
        if i >= 14 and i % 4 != 0 and t < 38.4:                       # sand streams: grains keep pouring from a few wall spots
            src = CR_SRC[i % len(CR_SRC)]; dt = (t - t0) % 0.7 + 0.02 * (i % 5); p0 = src
        z = max(FLZ + 0.02, p0.z - 3.0 * dt * dt); xy = V(p0.x, p0.y, 0).lerp(V(0, YC, 0), min(1.0, dt * 1.2) * 0.4)
        o.hide_render = False; o.location = (xy.x, xy.y, z)
    # camera + ink
    p, tg, ln = cam_at(t); cam.location = p; tgt.location = tg; cam.data.lens = ln
    ug = underground_view(p, tg)
    sky_now = any(SH[j][2] == 'sky' and SH[j][0] <= t < SH[j + 1][0] for j in range(len(SH) - 1))
    for o in H['ruler']: o.hide_render = not ug or sky_now or t > 2.45     # ruler only while she digs (aadi v2)
    # loop wipe: the baby's dirt spray fills the frame at the end, the same spray clears off mum in frame 1
    kw = 0.0                                                           # aadi v4: no dust over the loop point
    bpy.context.view_layer.update(); CM = cam.matrix_world.copy(); dsub = (tg - p).length
    for (o, sx, sy, th, dn, sz) in WIPE:
        on = kw > th; o.hide_render = not on
        if on:
            k = ss(min(1.0, (kw - th) / 0.12)); d = dsub + (dn - dsub) * k
            o.location = CM @ V(sx * 0.3375 * d, sy * 0.6 * d, -d); o.scale = (sz * 0.12 * d,) * 3
    bpy.context.view_layer.update()
    if INKS is None: INKS = td_rig.ink_list()
    td_rig.ink_px(cam, PX, INKS)

# ------------------------------------------------------------------ overlay + wasp-visibility files
def write_overlay():
    caps = [{'t0': a, 't1': b, 'words': ws} for (a, b, ws) in CAPS]
    labs = {}
    for (a, b, txt, fn) in LABELS:
        for f in range(int(math.floor(a * FPS)), int(math.ceil(b * FPS)) + 1):
            t = f / FPS
            if not (a <= t < b): continue
            k = ss((t - a) / 0.12) * (1 - ss((t - (b - 0.15)) / 0.15)); ent = {'text': txt, 'k': round(k, 3)}
            if fn is not None:
                update(t)
                c = world_to_camera_view(sc, cam, fn(t))
                if c.z > 0: ent['pu'] = round(c.x, 4); ent['pv'] = round(1 - c.y, 4)
            labs[str(f)] = ent
    json.dump({'fps': FPS, 'nf': NF, 'captions': caps, 'labels': labs}, open(os.path.join(OUT, 'overlay.json'), 'w'))
def write_wvis():
    Z = Vector((0, 0, 1)); tv = (cam.data.sensor_width / 2) / LENS; th = tv * 9 / 16; out = []
    for f in range(NF + 1):
        t = f / FPS; s_ = wa_state(t); v = 0
        if s_:
            p, g, _ = cam_at(t); fwd = (g - p).normalized(); rt = fwd.cross(Z).normalized(); up = rt.cross(fwd); d = s_['p'] - p; z = d.dot(fwd)
            if z > 0.02 and abs(d.dot(rt) / z) < th * 1.05 and abs(d.dot(up) / z) < tv * 1.05: v = 1
        out.append(v)
    json.dump({'fps': FPS, 'vis': out}, open(os.path.join(OUT, 'wasp_vis.json'), 'w')); print('WVIS on-screen seconds', round(sum(out) / FPS, 1), flush=True)
def cam_bad(p):
    if math.hypot(p.x, p.y - YC) < TR * 0.88 and -DEPTH < p.z < -0.08: return None     # inside the open shaft
    if p.y > FY + 0.01 and p.z < 0.02 and abs(p.x) < 3.2: return 'ground'
    return None
bad = []
for f in range(0, NF + 1, 3):
    p, _, _ = cam_at(f / FPS); w = cam_bad(p)
    if w: bad.append((round(f / FPS, 2), w, tuple(round(x, 2) for x in p)))
print('CAMCHECK', len(bad), bad[:30], flush=True)
if not OPT.get('noov'):
    write_overlay(); print('OVERLAY written', flush=True)
    write_wvis()
if OPT.get('dbg'): exec(open(OPT['dbg']).read())
if OPT.get('check'): sys.exit(0)

# ------------------------------------------------------------------ render
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
if 'times' in OPT: frames = [int(round(float(x) * FPS)) for x in OPT['times'].split(',')]
else: frames = list(range(int(OPT.get('start', 0)), min(NF, int(OPT.get('end', NF))), STEP))
import time
t0_ = time.time()
for n, f in enumerate(frames):
    fp = os.path.join(OUT, 'frames', 'f_%05d.jpg' % f)
    if os.path.exists(fp) and 'times' not in OPT and os.path.getsize(fp) > 1000: continue
    update(f / FPS); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
    if n % 10 == 0: print('FRAME', f, n + 1, len(frames), round((time.time() - t0_) / (n + 1), 2), 's/f', flush=True)
print('DONE', len(frames), flush=True)
