# Japanese honeybee vs giant hornet: ANIMATIC (gate 6). One continuous camera on the locked VO (130.82 s).
#   blender -b --python animatic.py -- OUT [res=540] [samples=4] [fps=30] [start=0] [end=99999] [step=1] [times=1.0,7.5] [check=1]
# Frames -> OUT/frames/f_%05d.jpg (frame n = time n/fps). Captions + red labels are drawn in the frame (camera-space text).
# Everything is a function of time t (no keyframes): build once, then set the state and render each frame.
import bpy, bmesh, sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a)
RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 4)); FPS = int(OPT.get('fps', 30)); STEP = int(OPT.get('step', 1))
bpy.ops.wm.read_factory_settings(use_empty=True)
import hbchars, hbset
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
from lib3 import scene_setup, camera, toon, outline, srgb
import common, sky

T_END = 130.82
NF = int(round(T_END * FPS))
sc = scene_setup(res=(RES, RES * 16 // 9), samples=SAMPLES)
sc.render.fps = FPS
sc.eevee.shadow_pool_size = '512'
bpy.data.objects['sun'].rotation_euler = (math.radians(55), 0, math.radians(35))
cam, tgt = camera((0, 0, 0), (0, 0, 0), lens=35); cam.data.clip_end = 20000; cam.data.clip_start = 0.05
cam.data.sensor_fit = 'AUTO'
PX = 3.0 * RES / 1080
rr = random.Random(11)

# ------------------------------------------------------------------ helpers
def ss(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def ramp(t, a, b): return ss((t - a) / (b - a)) if b > a else float(t >= a)
def lin(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def V(*a): return Vector(a[0] if len(a) == 1 else a)

def basis(fwd, up):
    y = Vector(fwd).normalized(); u = Vector(up).normalized()
    x = y.cross(u)
    if x.length < 1e-5: x = y.cross(Vector((0.3, 0.2, 1)))
    x.normalize(); z = x.cross(y).normalized()
    return Matrix((x, y, z)).transposed()
def quat(fwd, up): return basis(fwd, up).to_quaternion()
def mat(pos, q, s=1.0):
    m = q.to_matrix().to_4x4()
    if not isinstance(s, (int, float)): m = m @ Matrix.Diagonal((*s, 1))
    elif s != 1.0: m = m @ Matrix.Scale(s, 4)
    m.translation = pos; return m

def hermite(t, K):
    """K = [(t, Vector)], Catmull-Rom tangents (time aware), clamped outside"""
    if t <= K[0][0]: return K[0][1].copy()
    if t >= K[-1][0]: return K[-1][1].copy()
    for i in range(len(K) - 1):
        if K[i][0] <= t <= K[i + 1][0]: break
    t0, p0 = K[i]; t1, p1 = K[i + 1]; h = t1 - t0
    def tang(j):
        if j == 0 or j == len(K) - 1: return (K[min(j + 1, len(K) - 1)][1] - K[max(j - 1, 0)][1]) / max(1e-6, K[min(j + 1, len(K) - 1)][0] - K[max(j - 1, 0)][0]) * 0.0
        return (K[j + 1][1] - K[j - 1][1]) / (K[j + 1][0] - K[j - 1][0])
    m0 = tang(i) * h; m1 = tang(i + 1) * h; s = (t - t0) / h
    h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s; h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
    return p0 * h00 + m0 * h10 + p1 * h01 + m1 * h11

def herm2(s, p0, p1, m0, m1):
    h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s; h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
    return p0 * h00 + m0 * h10 + p1 * h01 + m1 * h11

# ------------------------------------------------------------------ set + cast
hbset.WIN = 23.0; hbset.DOOR['ang'] = 200.0; hbset.DOOR.update(ry=3.4, rz=6.2, irr=1.0)   # v5: big natural knothole (aadi ref 14)
         # v3: door on the FRONT-LEFT bark (seen from outside); cut window only over the hollow
H = hbset.build()
def _top(o):
    while o.parent: o = o.parent
    return o
_kill = {}
for o in bpy.data.objects:   # no ferns between the camera and the door / tree
    tp = _top(o)
    if tp.name.startswith('fern') and tp.matrix_world.translation.y < 20 and abs(tp.matrix_world.translation.x) < 160:
        for c_ in [tp] + list(tp.children_recursive): _kill[c_.name] = 1
for n_ in _kill: bpy.data.objects.remove(bpy.data.objects[n_])
# intact trunk for every outside shot (aadi v2: no cutaway at the start; the cut only when we look inside)
_t = hbset.trunk_solid(); _t.name = 'trunk_full'; _cv = hbset.cavity_solid(); _dr = hbset.door_solid()
hbset.boolean(_t, _cv); hbset.boolean(_t, _dr); outline(_t, 0.5); TRUNK_FULL = _t
HEARTW = bpy.data.objects.get('heartwood')
if HEARTW: HEARTW.location.y = -0.25
# cut face = split log: vertical wood grain instead of a flat tan slab
def _grain(nt):
    N = nt.nodes; tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 0.09; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 1.5
    r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.elements[0].position = 0.25; cr.elements[0].color = (*srgb('#c99f6a'), 1)
    cr.elements[1].position = 0.8; cr.elements[1].color = (*srgb('#e2c08e'), 1)
    nt.links.new(tc.outputs['Object'], wv.inputs[0]); nt.links.new(wv.outputs[1], r.inputs[0]); return r.outputs[0]
GRAIN = common.toon_base('sapgrain', _grain)
for i_, m_ in enumerate(H['trunk'].data.materials):
    if m_ and m_.name.startswith('sap'): H['trunk'].data.materials[i_] = GRAIN
# the hornets' own tree: a separate trunk nearby with an open rotten hollow, paper nest inside (aadi v2: not underground)
T2 = Vector((150, 70, 0)); R2 = 26.0; O2 = Vector((-0.5, -0.87, 0)).normalized(); Z2 = 72.0
_tr0 = hbset.TR; hbset.TR = R2; t2 = hbset.trunk_solid(); hbset.TR = _tr0; t2.name = 'trunk2'
t2.data.transform(Matrix.Translation(T2))
hol = common.prim('ico_sphere', 'hol2', T2 + O2 * (R2 * 0.5) + Vector((0, 0, Z2)), (15, 15, 22), toon('rot', '#4a2f1e'), subdivisions=3)
hbset.boolean(t2, hol); outline(t2, 0.5)
NEST_N = O2; NEST_C = T2 + O2 * (R2 * 0.5 - 7.5) + Vector((0, 0, Z2)); NEST_HOLE = T2 + O2 * (R2 + 6) + Vector((0, 0, Z2))
for _g in (hbset.trees.build('deciduous', loc=(0, 0, 0), height=560, radius=170, leaf='#5aa84a', trunk='#6e5d4c', seed=77),
           hbset.trees.build('deciduous', loc=tuple(T2), height=540, radius=130, leaf='#4f9e45', trunk='#6e5d4c', seed=78)):
    for _c in list(_g.children_recursive):   # keep only the leaves: its stick trunk would fill our hollows
        if not _c.name.startswith('leaf'): bpy.data.objects.remove(_c)
for (x, y) in ((-300, 280), (-470, 210), (-170, 420)):
    hbset.trees.build('deciduous', loc=(x, y, 0), height=520, radius=200, leaf='#5fae4c', trunk='#7a6a5a', seed=int(abs(x)))
def paper_comb(c, n, R, d=1.9):
    """hornet nest tier: grey-brown paper hex cells opening along n, white grubs in most cells"""
    u = n.cross(Vector((0, 0, 1))).normalized(); v = u.cross(n).normalized(); bm = bmesh.new(); cells = []
    ro = d / math.sqrt(3); ri = ro - 0.14; dep = 1.6
    for j in range(-12, 13):
        for i in range(-12, 13):
            x = i * d + (d / 2 if j % 2 else 0); y = j * d * 0.866
            if x * x + y * y > R * R: continue
            cc = c + u * x + v * y; cells.append(cc)
            hx = [(math.cos(math.radians(30 + 60 * k)), math.sin(math.radians(30 + 60 * k))) for k in range(6)]
            O = [bm.verts.new(cc + u * (ro * a) + v * (ro * b)) for a, b in hx]; I = [bm.verts.new(cc + u * (ri * a) + v * (ri * b)) for a, b in hx]
            Bk = [bm.verts.new(cc + u * (ri * a) + v * (ri * b) - n * dep) for a, b in hx]
            for k in range(6):
                f = bm.faces.new((O[k], O[(k + 1) % 6], I[(k + 1) % 6], I[k])); f.material_index = 0
                f = bm.faces.new((I[k], I[(k + 1) % 6], Bk[(k + 1) % 6], Bk[k])); f.material_index = 1
            f = bm.faces.new(list(reversed(Bk))); f.material_index = 1
    me = bpy.data.meshes.new('nestcomb'); bm.to_mesh(me); bm.free()
    for mm in (toon('paper', '#a8987f'), toon('paper_in', '#5d4f40')): me.materials.append(mm)
    o = bpy.data.objects.new('nestcomb', me); sc.collection.objects.link(o); outline(o, 0.06)
    back = common.prim('cylinder', 'nestback', c - n * (dep + 0.3), (R + 0.8, R + 0.8, 0.35), toon('paper', '#a8987f'), vertices=40)
    back.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler(); outline(back, 0.06)
    stalk = common.prim('cylinder', 'stalk', c - n * 2 + Vector((0, 0, 6)), (0.9, 0.9, 7), toon('paper', '#a8987f'), vertices=12); outline(stalk, 0.05)
    return cells
NEST_CELLS = paper_comb(NEST_C, NEST_N, 9.5)
grub = hbchars.larva('grub', size=1.45); grub.location = (0, 0, -999); grub.hide_render = True
GRUBS = []
rgg = random.Random(21)
for cc in NEST_CELLS:
    if rgg.random() < 0.3: continue
    o = bpy.data.objects.new('grubi', grub.data); sc.collection.objects.link(o); o.location = cc - NEST_N * 0.35
    o.rotation_euler = (Vector((0, 0, 1)).rotation_difference(NEST_N).to_matrix().to_4x4() @ Matrix.Rotation(rgg.uniform(0, 6.28), 4, 'Z')).to_euler()
    o.modifiers.new('ink', 'SOLIDIFY'); o.modifiers['ink'].thickness = 0.03; o.modifiers['ink'].offset = 1.0; o.modifiers['ink'].use_flip_normals = True; o.modifiers['ink'].material_offset = 1
    GRUBS.append(o)
NEST_U = NEST_N.cross(Vector((0, 0, 1))).normalized()
FEED_GRUB = min(NEST_CELLS, key=lambda p: (p - (NEST_C - NEST_U * 2.5)).length)
FEED = NEST_C - NEST_U * 6.0 + NEST_N * 0.1
trunk = H['trunk']; TR, D_, C = hbset.TR, hbset.DOOR, hbset.COMB
CAV = hbset.CAV

def make_bee(cname, fly=False, ball=False, heat=False):
    S = dict(hbchars.BEE_S); P = dict(hbchars.BEE_P)
    if fly: S['fold'] = 78
    if ball: S['fold'] = 5; S['fw'] = (0.55, 0.15); S['hw'] = (0.38, 0.1); P['wing'] = '#8d979c'
    if heat: P.update(abd_dark='#8a2f12', abd_light='#ffb04a', thorax='#d0641e', fuzz='#ffc070', head='#8a3414', leg='#7a2e12', wing='#ffc8a0')
    r = hbchars._insect(cname, S, P); hbchars.bake(r); return hbchars.as_collection(r, cname)
make_bee('BEE'); make_bee('BEEF', fly=True); make_bee('BEEB', ball=True); make_bee('BEEH', heat=True); make_bee('BEEBH', ball=True, heat=True)
_GM = {}
def ghost_mat(m, alpha):
    if m is None: return m
    key = (m.name, alpha)
    if key in _GM: return _GM[key]
    g = m.copy(); g.name = m.name + '_ghost'; nt = g.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); lk = out.inputs['Surface'].links
    if lk:
        src = lk[0].from_socket; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = 1.0 - alpha; nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    g.blend_method = 'BLEND'
    try: g.surface_render_method = 'BLENDED'
    except Exception: pass
    g.use_backface_culling = True; _GM[key] = g; return g
def ghost_collection(src, dst, alpha=0.28):
    c = bpy.data.collections.new(dst); mp = {}
    for o in src.objects:
        n_ = o.copy()
        if o.data is not None:
            n_.data = o.data.copy()
            for i_, m_ in enumerate(n_.data.materials): n_.data.materials[i_] = ghost_mat(m_, alpha)
        c.objects.link(n_); mp[o] = n_
    for o, n_ in mp.items():
        if o.parent in mp: n_.parent = mp[o.parent]
    return c
for _c in ('BEEB', 'BEEBH'): ghost_collection(bpy.data.collections[_c], _c + 'G', 0.22)
S = dict(hbchars.HORNET_S); S['fold'] = 80
r = hbchars._insect('HORNETF', S, dict(hbchars.HORNET_P)); hbchars.bake(r); hbchars.as_collection(r, 'HORNETF')

def rig(cname, S, P):
    """hero insect: parts parented to pivot empties (head, abdomen, 4 wings) = a simple FK rig"""
    root = hbchars._insect(cname, S, P); parts = [bpy.data.objects[n] for n in root['parts']]
    k = S['L']; zc = S['zc']; P_ = lambda x, y, z: Vector((x * k, y * k, z * k)); piv = {}
    def pv(name, loc):
        e = bpy.data.objects.new(cname + '_p' + name, None); sc.collection.objects.link(e); e.parent = root; e.location = loc; piv[name] = e
    pv('abd', P_(0, S['abd'][0], zc + S['abd_tilt'][0])); pv('head', P_(0, S['th'][1] + 0.02, zc))
    order = [(-1, 0.0), (-1, -0.06), (1, 0.0), (1, -0.06)]
    for i, (sx, oy) in enumerate(order): pv('w%d' % i, P_(sx * 0.04, S['th'][1] * 0.35 + S['th'][0] * 0.65 + oy, zc + S['th_r'] * 0.85))
    bpy.context.view_layer.update()
    wings = [p for p in parts if '_wing' in p.name]
    headk = ('_head', '_eye', '_oc', '_clyp', '_mand', '_scape', '_flag')
    for p in parts:
        p['own_ink'] = 1
        e = None
        if '_wing' in p.name: e = piv['w%d' % wings.index(p)]
        elif '_abd' in p.name: e = piv['abd']
        elif any(h in p.name for h in headk): e = piv['head']
        if e:
            mw = p.matrix_world.copy(); p.parent = e; p.matrix_world = mw
    return root, piv

HH, HHP = rig('HH', S, dict(hbchars.HORNET_P))                          # hero hornet (spread wings, folds on landing)
HB1, HB1P = rig('HBa', dict(hbchars.BEE_S), dict(hbchars.BEE_P))         # wax bee
HB2, HB2P = rig('HBb', dict(hbchars.BEE_S), dict(hbchars.BEE_P))         # guard that loses her head
HH_MATS = {}
for o in bpy.data.objects:
    if o.name.startswith('HH_') and o.type == 'MESH':
        for m in o.data.materials:
            if m and m.name != 'ink' and m.name not in HH_MATS:
                n = next((x for x in m.node_tree.nodes if x.type == 'RGB'), None)
                if n: HH_MATS[m.name] = (n, tuple(n.outputs[0].default_value))

def inst(cname, name):
    e = hbchars.instance(cname, Matrix.Identity(4), name); e.hide_render = True; return e

# ------------------------------------------------------------------ geometry anchors
def door_pos(out=0.0): return hbset.door_pos(out)
D = door_pos(0.6); dn = Vector((D.x, D.y, 0)).normalized(); dt = Vector((0, 0, 1)).cross(dn)
p0 = door_pos(9); p1 = Vector((0, CAV['yc'], D_['z'] + 1.5)); DAX = (p1 - p0).normalized()
def in_cav(p): return (p.x / (CAV['r'] * 1.05)) ** 2 + ((p.y - CAV['yc']) / CAV['r']) ** 2 < 1.0
s_ = 1.0
while in_cav(p1 + (p0 - p1).normalized() * s_) and s_ < 40: s_ += 0.1
MOUTH = p1 + (p0 - p1).normalized() * s_
B = MOUTH + DAX * 5.2                                                    # heat ball centre: inside the hollow at the tunnel's inner mouth
def ray(o, d, maxd=1e4):
    hit, loc, nrm, _ = trunk.ray_cast(Vector(o), Vector(d).normalized(), distance=maxd)
    return (loc, nrm) if hit else (None, None)
def barkpt(u, z):
    a = math.radians(D_['ang']) + u / (TR + 0.6)
    o = Vector((70 * math.cos(a), 70 * math.sin(a), z)); loc, n = ray(o, -Vector((math.cos(a), math.sin(a), 0)))
    if loc is None: loc = Vector((TR * math.cos(a), TR * math.sin(a), z)); n = Vector((math.cos(a), math.sin(a), 0))
    if n.dot(Vector((math.cos(a), math.sin(a), 0))) < 0: n = -n
    return loc, n
FLOOR, _n = ray(B, (0, 0, -1)); FLOOR = FLOOR if FLOOR is not None else B - Vector((0, 0, 9))
UL = 11.5
L_LAND, N_LAND = barkpt(UL, 28.5)                                       # v3: right beside the door, clear of the guard ring
M_MARK, N_MARK = barkpt(UL, 25.6)                                       # where her belly touches the bark
T_MARK = barkpt(6.0, 30.0)[0] + barkpt(6.0, 30.0)[1] * 2.0
# v5 (aadi ref 14): a natural knothole: swollen bark lip rolling into the hole (thick at the bottom) + moss down one side
def door_rim():
    bm = bmesh.new(); NK, NV = 56, 10; ryo, rzo = D_['ry'] * 1.25, D_['rz'] * 1.2; rings_ = []
    up = Vector((0, 0, 1)); noi = random.Random(31)
    lump = [noi.uniform(-1, 1) for _ in range(7)]
    for k in range(NK):
        a = 2 * math.pi * k / NK; cu, sv = hbset.door_shape(a)
        loc, n = barkpt(ryo * cu * 1.06, D_['z'] + rzo * sv * 1.04)
        tu = up.cross(n).normalized(); rd = (tu * cu + up * sv).normalized()
        rad = 0.75 + 0.95 * max(0.0, -sv) ** 1.6 + 0.18 * sum(lump[i] * math.sin((i + 2) * a + i) for i in range(7)) / 3
        c = loc + n * (rad * 0.15)
        rings_.append([bm.verts.new(c + rd * (math.cos(b) * rad * 1.25) + n * (math.sin(b) * rad)) for b in [2 * math.pi * j / NV for j in range(NV)]])
    for k in range(NK):
        r0_, r1_ = rings_[k], rings_[(k + 1) % NK]
        for j in range(NV): bm.faces.new((r0_[j], r1_[j], r1_[(j + 1) % NV], r0_[(j + 1) % NV]))
    me = bpy.data.meshes.new('door_rim'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('door_rim', me); sc.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    bm_ = next((m for m in trunk.data.materials if m and m.name.startswith('bark')), None)
    o.data.materials.append(bm_ if bm_ else toon('bark2', '#7d7064')); outline(o, 0.3); return o
DOOR_RIM = door_rim()
for i_, (u_, dz_, sz_) in enumerate([(-6.2, 2.5, 2.4), (-6.6, -2.5, 2.2), (-5.0, 8.0, 2.6), (-1.0, 10.0, 2.2), (-8.5, 6.0, 2.8), (-7.5, -7.5, 2.0), (2.5, 9.5, 1.8)]):
    l_, n_ = barkpt(u_, D_['z'] + dz_); hbset.moss(l_, n_, sz_, seed=70 + i_)
yr = C['yc'] - C['depth']; BZ = C['top'] - C['H'] * 0.52
print('ANCHORS door', tuple(round(x, 1) for x in D), 'mouth', tuple(round(x, 1) for x in MOUTH), 'B', tuple(round(x, 1) for x in B),
      'floor', tuple(round(x, 1) for x in FLOOR), 'land', tuple(round(x, 1) for x in L_LAND), flush=True)

# ------------------------------------------------------------------ comb: split cells into bands (built top-down), sheet grows from the top
cells, sheet, opens = H['comb']; NB = 10
import bmesh
def split_bands(o, nb, top, Hh):
    out = []
    for b in range(nb):
        bm = bmesh.new(); bm.from_mesh(o.data); z0 = top - Hh * (b + 1) / nb - 0.01; z1 = top - Hh * b / nb + (5 if b == 0 else -0.01)
        kill = [f for f in bm.faces if not (z0 < f.calc_center_median().z <= z1)]
        bmesh.ops.delete(bm, geom=kill, context='FACES'); me = bpy.data.meshes.new('band%d' % b); bm.to_mesh(me); bm.free()
        for m in o.data.materials: me.materials.append(m)
        ob = bpy.data.objects.new('band%d' % b, me); sc.collection.objects.link(ob); out.append(ob)
    bpy.data.objects.remove(o); return out
BANDS = split_bands(cells, NB, C['top'], C['H'] + 1)
sheet.data.transform(Matrix.Translation((0, 0, -(C['top'] + 0.6)))); sheet.location.z = C['top'] + 0.6
back = [o for o in bpy.data.objects if o.name.startswith('comb_back')]
LARVAE = [o for o in bpy.data.objects if o.name.startswith('lv')]
lv = hbchars.larva('larva', size=0.40); lv.location = (0, -999, 0); lv.hide_render = True
for p in opens:
    o = bpy.data.objects.new('lv', lv.data); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (math.radians(90), 0, rr.uniform(0, 6.28))
    m = o.modifiers.new('ink', 'SOLIDIFY'); m.thickness = 0.01; m.offset = 1.0; m.use_flip_normals = True; m.material_offset = 1
    LARVAE.append(o)
def band_of(z): return min(NB - 1, max(0, int((C['top'] - z) / ((C['H'] + 1) / NB))))
LARVA_C = min(opens, key=lambda p: (p.x + 1) ** 2 + (p.z - 101) ** 2) if opens else Vector((0, yr, 100))
MATN = {}
for nm in ('honey', 'cap_honey'):
    m = bpy.data.materials.get(nm)
    if m:
        n = next((x for x in m.node_tree.nodes if x.type == 'RGB'), None)
        if n: MATN[nm] = (n, Vector(n.outputs[0].default_value[:3]))
EMPTY = Vector(srgb('#c49a4c'))

# ------------------------------------------------------------------ props: meatball, wax flakes, glows, scent mark, scale bar
meat = common.prim('ico_sphere', 'meatball', (0, 0, -999), (0.48, 0.42, 0.42), toon('meat', '#6b3a22'), subdivisions=3); outline(meat, 0.03); meat['own_ink'] = 1
flakes = []
for (x, y) in ((-0.1, -0.30), (0.1, -0.30), (-0.1, -0.47), (0.1, -0.47)):
    f = common.prim('ico_sphere', 'flake', (x, y, 0.12), (0.075, 0.06, 0.012), toon('waxflake', '#fbf6e6', emit=True), subdivisions=2)
    mw = f.matrix_world.copy(); f.parent = HB1P['abd']; f.matrix_parent_inverse = HB1P['abd'].matrix_world.inverted(); flakes.append(f)
def glow_mat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(col), 1); em.inputs[1].default_value = 1.6
    tc = N.new('ShaderNodeTexCoord'); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    a = N.new('ShaderNodeValue'); a.name = 'A'; a.outputs[0].default_value = 0.0
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    Lk.new(tc.outputs['Object'], gr.inputs[0]); Lk.new(gr.outputs[1], mu.inputs[0]); Lk.new(a.outputs[0], mu.inputs[1])
    Lk.new(mu.outputs[0], ms.inputs[0]); Lk.new(tr.outputs[0], ms.inputs[1]); Lk.new(em.outputs[0], ms.inputs[2]); Lk.new(ms.outputs[0], out.inputs[0])
    m.blend_method = 'BLEND'
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    m.use_backface_culling = False; return m
def disc(name, mat_, r):
    o = common.prim('cylinder', name, (0, 0, -999), (r, r, 0.001), mat_, vertices=48); o.visible_shadow = False; o['r'] = r; return o
HEATG = disc('GLOW_heat', glow_mat('GLOW_heat', '#ff8a2a'), 9.0)
BALLG = disc('GLOW_ball', glow_mat('GLOW_ball', '#ff6a1a'), 8.0)
_ld = bpy.data.lights.new('BALL_L', 'POINT'); _ld.color = srgb('#ffb070'); _ld.energy = 6.0; _ld.shadow_soft_size = 0.3
BALL_L = bpy.data.objects.new('BALL_L', _ld); sc.collection.objects.link(BALL_L); BALL_L.hide_render = True
_ld.use_shadow = False; BALL_L.location = B + Vector((0, -1.0, 1.7))
MARKG = disc('GLOW_mark', glow_mat('GLOW_mark', '#d9ff3a'), 1.8)
def bar_obj():
    objs = [common.box('sbar', 0, 4.0, -0.07, 0.07, -0.05, 0.05, [toon('sbar', '#ffffff', emit=True)]),
            common.box('sbar', -0.06, 0.06, -0.3, 0.3, -0.05, 0.05, [toon('sbar', '#ffffff', emit=True)]),
            common.box('sbar', 3.94, 4.06, -0.3, 0.3, -0.05, 0.05, [toon('sbar', '#ffffff', emit=True)])]
    g = common.group('scalebar'); [setattr(o, 'parent', g) for o in objs]
    for o in objs: outline(o, 0.03); o['own_ink'] = 1; o.visible_shadow = False
    return g, objs
SBAR, SBAR_O = bar_obj()
# scent mark (aadi v2): white smear grows on the bark while she rubs, then smell lines drift off it
SMEAR = common.prim('ico_sphere', 'smear', (0, 0, -999), (1, 1, 1), toon('smear', '#f7f5ec', emit=True), subdivisions=3); SMEAR.visible_shadow = False
def fade_mat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(col), 1); em.inputs[1].default_value = 1.4
    a = N.new('ShaderNodeValue'); a.name = 'A'; tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    Lk.new(a.outputs[0], ms.inputs[0]); Lk.new(tr.outputs[0], ms.inputs[1]); Lk.new(em.outputs[0], ms.inputs[2]); Lk.new(ms.outputs[0], out.inputs[0])
    m.blend_method = 'BLEND'
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
SMELL = []
for i_ in range(4):
    cu = bpy.data.curves.new('smell%d' % i_, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.07; cu.bevel_resolution = 2
    sp_ = cu.splines.new('POLY'); sp_.points.add(13); cu.materials.append(fade_mat('SMELLm%d' % i_, '#f2ffe6'))
    o_ = bpy.data.objects.new('smell%d' % i_, cu); sc.collection.objects.link(o_); o_.visible_shadow = False; o_.hide_render = True; SMELL.append(o_)
def smell_at(t, a):
    tg_ = Vector((0, 0, 1)).cross(N_MARK).normalized()
    for i_, o_ in enumerate(SMELL):
        o_.hide_render = a < 0.01
        if o_.hide_render: continue
        o_.active_material.node_tree.nodes['A'].outputs[0].default_value = a * 0.55
        base = M_MARK + N_MARK * 0.6 + tg_ * (i_ - 1.5) * 1.1
        for k, p_ in enumerate(o_.data.splines[0].points):
            u = k / 13.0; ph = 2 * math.pi * (u * 1.3 - t * 0.9) + i_ * 1.7
            q_ = base + N_MARK * (u * 5.0) + Vector((0, 0, u * 3.5)) + tg_ * (0.5 * u + 0.15) * math.sin(ph)
            p_.co = (q_.x, q_.y, q_.z, 1)
# bees plugging the door (aadi v2: block the hole itself, then step aside for the first hornet)
SIDE_D = DAX.cross(Vector((0, 0, 1))).normalized(); PLUG = []; PLUG_P = []
for dep in (0.2, 1.4):   # a packed wall of bees filling the knothole
    for iy in range(-5, 6):
        for iz in range(-8, 9):
            u_, v_ = iy * 0.95 + (0.45 if iz % 2 else 0), iz * 0.9
            if (u_ / 4.0) ** 2 + (v_ / 7.0) ** 2 > 1: continue
            PLUG_P.append(door_pos(0) + DAX * dep + SIDE_D * u_ + Vector((0, 0, v_)))
PLUG = [inst('BEE', 'plug') for _ in PLUG_P]
# the queen with her babies (aadi v2: close-up on "the queen's babies")
QB = inst('BEE', 'queen'); QATT = [inst('BEE', 'qatt') for _ in range(7)]
Q_L, Q_N = ray(Vector((0, 4, 112)), Vector((0, 0, 1)), 40); Q_N = Q_N if Q_N.z < 0 else -Q_N; Q_P = Q_L + Q_N * 0.25
Q_ATT = []
for a in [k * 0.9 + 0.3 for k in range(7)]:
    l_, n_ = ray(Vector((2.8 * math.cos(a), 4 + 2.8 * math.sin(a), 112)), Vector((0, 0, 1)), 40)
    Q_ATT.append((l_ + (n_ if n_.z < 0 else -n_) * 0.2) if l_ is not None else Q_P)

# ------------------------------------------------------------------ crowds
def ceil_pts(n, seed):
    rg = random.Random(seed); out = []
    while len(out) < n:
        x = rg.uniform(-11, 11); y = rg.uniform(0.8, 12.0)
        loc, nrm = ray((x, y, 112), (0, 0, 1), 40)
        if loc is not None and loc.z > 118: out.append((loc, nrm if nrm.z < 0 else -nrm))
    return out
def comb_pts(n, seed, region='all'):
    rg = random.Random(seed); out = []
    while len(out) < n:
        if region == 'brood': x = rg.gauss(-0.5, 5.5); z = rg.gauss(BZ, 7.0)
        elif region == 'heat': x = rg.gauss(-1.5, 3.4); z = rg.gauss(BZ + 2, 4.2)
        elif region == 'top': x = rg.uniform(-11, 11); z = rg.uniform(C['top'] - 12, C['top'] - 2)
        else: x = rg.uniform(-12, 12); z = rg.uniform(C['top'] - C['H'] + 7, C['top'] - 2)
        if abs(x) > 12.3 or z > C['top'] - 1.5 or z < C['top'] - C['H'] + 5: continue
        out.append(Vector((x, yr - 0.02, z)))
    return out
CN = Vector((0, -1, 0))

# swarm (hook + ending loop)
NS = 240
SW = [inst('BEEF', 'sw') for _ in range(NS)]
SW_O = [Vector((rr.gauss(0, 0.5), rr.gauss(0, 0.5), rr.gauss(0, 0.35))) for _ in range(NS)]
SW_K = [(rr.randint(20, 60), rr.randint(20, 60), rr.randint(20, 60), rr.uniform(0, 6.28), rr.uniform(0, 6.28), rr.uniform(0, 6.28)) for _ in range(NS)]
SW_ORDER = sorted(range(NS), key=lambda i: -SW_O[i].dot(dn))            # bees nearest the door go in first
SW_RANK = {i: r_ for r_, i in enumerate(SW_ORDER)}
S0 = Vector((-430, 140, 130)); P1 = D + dn * 7 + Vector((0, 0, 1.5)); T_IN = 3.4
V_IN = (P1 - S0) / T_IN
def cloud_hook(t):
    k = min(1.0, t / T_IN); k = k - 0.25 * (k ** 3 - k ** 2) * 0 if False else k
    # linear at t=0 (matches the loop end), eased at the door
    e = k if k < 0.6 else 0.6 + (1 - (1 - (k - 0.6) / 0.4) ** 2) * 0.4
    return S0 + (P1 - S0) * e, 16.0 + (4.5 - 16.0) * ss(k)
T_OUT = 127.0
def cloud_end(t):
    s = (t - T_OUT) / (T_END - T_OUT)
    m0 = (dn * 55 + Vector((0, 0, 40))) ; m1 = V_IN * (T_END - T_OUT)
    return herm2(s, P1, S0, m0, m1), 4.5 + (16.0 - 4.5) * ss(s)
def sw_jit(i, t):
    a, b, c, pa, pb, pc = SW_K[i]; w = 2 * math.pi / T_END
    return Vector((math.sin(w * a * t + pa), math.sin(w * b * t + pb), 0.7 * math.sin(w * c * t + pc))) * 1.4
def sw_pos(i, t):
    rank = SW_RANK[i]
    if t < 8:
        te = 1.5 + 2.6 * rank / NS
        Cc, R = cloud_hook(min(t, te)); pc = Cc + SW_O[i] * R + sw_jit(i, min(t, te))
        if t <= te: return pc, True
        k = (t - te) / 0.45
        if k >= 1: return None, False
        return pc.lerp(D - DAX * -3.0 + Vector((0, 0, -1.2)), ss(k)), True
    if t >= T_OUT - 0.1:
        tx = T_OUT + 2.3 * rank / NS
        if t < tx: return None, False
        Cc, R = cloud_end(t); pc = Cc + SW_O[i] * R + sw_jit(i, t)
        k = (t - tx) / 0.7
        if k >= 1: return pc, True
        return (D + DAX * 2.0 + Vector((0, 0, -1.2))).lerp(pc, ss(k)), True
    return None, False

# comb bees: ceiling cluster -> comb; 90 heaters
NCB = 230; CB = [inst('BEE', 'cb') for _ in range(NCB)]
CB_CEIL = ceil_pts(NCB, 2); CB_COMB = comb_pts(90, 3, 'brood') + comb_pts(NCB - 90, 4, 'all'); CB_HEAT = comb_pts(90, 5, 'heat')
CB_SPIN = [rr.uniform(0, 6.28) for _ in range(NCB)]
NH = 200; HT = [inst('BEE', 'hatch') for _ in range(NH)]; HT_P = comb_pts(NH, 6, 'all'); HT_SPIN = [rr.uniform(0, 6.28) for _ in range(NH)]
# pantry fliers
NP = 40; PF = [inst('BEEF', 'pf') for _ in range(NP)]
PF_T = [38.6 + 2.2 * i / 20 if i < 20 else 39.3 + 2.0 * (i - 20) / 20 for i in range(NP)]
PF_A = comb_pts(20, 7, 'all') + comb_pts(20, 8, 'top')
# v5 (aadi): "So they fly out all day": foragers pour OUT of the front door into the forest (a few come back in)
NFO = 44; FO = [inst('BEEF', 'fo') for _ in range(NFO)]
FO_T = [37.9 + 2.9 * i / NFO for i in range(NFO)]
FO_E = [(dn * rr.uniform(0.7, 1.0) + dt * rr.uniform(-0.9, 0.9) + Vector((0, 0, rr.uniform(-0.1, 0.6)))).normalized() * rr.uniform(35, 60) for _ in range(NFO)]
# door traffic (+ the bee the scout snatches)
NDT = 10; DTB = [inst('BEEF', 'dt') for _ in range(NDT)]
DT_O = [D + dn * rr.uniform(9, 20) + dt * rr.uniform(-12, 9) + Vector((0, 0, rr.uniform(-3, 11))) for _ in range(NDT)]
DT_PH = [rr.uniform(0, 1) for _ in range(NDT)]
VICT = inst('BEEF', 'victim')
# guards on the bark round the door: ring (shimmer line) + carpet (the thousand)
def ring_uz(n, r0, r1, seed, avoid=None, umax=99):
    rg = random.Random(seed); out = []
    while len(out) < n:
        a = rg.uniform(0, 6.283); r = math.sqrt(rg.uniform(r0 * r0, r1 * r1)); u = r * math.cos(a) * 1.35; z = D_['z'] + r * math.sin(a) * 1.9
        if u > umax: continue
        if avoid and (u - avoid[0]) ** 2 + (z - avoid[1]) ** 2 < avoid[2] ** 2: continue
        out.append((u, z, a))
    return out
NRG = 56; RG = [inst('BEE', 'ring') for _ in range(NRG)]; RG_UZ = sorted(ring_uz(NRG, 4.5, 6.0, 9, avoid=(UL, 28.5, 4.2)), key=lambda x: x[2])
NCP = 300; CP = [inst('BEE', 'carpet') for _ in range(NCP)]; CP_UZ = ring_uz(NCP, 5.8, 12.0, 10, avoid=(UL, 28.5, 4.5), umax=6.5)
def guard_frame(u, z, a_out=None):
    loc, n = barkpt(u, z); up = Vector((0, 0, 1)); tang_u = up.cross(n).normalized()   # +u direction on the bark
    radial = (tang_u * u + Vector((0, 0, 1)) * (z - D_['z']))
    if radial.length < 1e-3: radial = Vector((0, 0, 1))
    return loc, n, radial.normalized()
RG_F = [guard_frame(u, z) for (u, z, a) in RG_UZ]; CP_F = [guard_frame(u, z) for (u, z, a) in CP_UZ]
def stepped(uz):
    u, z = uz[0], uz[1]; dz = z - D_['z']; r = math.hypot(u, dz)
    if r > 14: return None
    k = (r + 4.0) / max(r, 1e-3); return guard_frame(u * k, D_['z'] + dz * k)
RG_S = [stepped(x) for x in RG_UZ]; CP_S = [stepped(x) for x in CP_UZ]
ATTACK = sorted(range(NRG), key=lambda j: (RG_UZ[j][0] - UL) ** 2 + (RG_UZ[j][1] - 28.5) ** 2)[:12]
ATK_OFF = [Vector((rr.uniform(-0.9, 0.9), rr.uniform(-1.6, 1.2), rr.uniform(0.6, 1.0))) for _ in range(12)]
ATK_DIR = [Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.5, 1))).normalized() for _ in range(12)]
# ball bees: wait on the hollow wall round the inner mouth, then pile on
NBB = 940; BB = [inst('BEE', 'ballb') for _ in range(NBB)]
BB_W = []
rg = random.Random(12)
while len(BB_W) < NBB:
    d = Vector((rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(-1, 1)))
    if d.length < 0.2: continue
    loc, nrm = ray(B, d, 13)
    if loc is None or loc.y < 1.0 or (loc - MOUTH).length < 3.0: continue
    if nrm.dot(B - loc) < 0: nrm = -nrm
    BB_W.append((loc, nrm))
ga = math.pi * (3 - math.sqrt(5)); BB_S = []
for shell, (rad, n) in enumerate(((4.4, 560), (3.6, 380))):
    for i in range(n):
        yv = 1 - 2 * (i + 0.5) / n; rxy = math.sqrt(1 - yv * yv); th = ga * i
        nr = Vector((rxy * math.cos(th), rxy * math.sin(th), yv)); BB_S.append((Vector((nr.x * rad * 1.08, nr.y * rad, nr.z * rad * 0.95)), nr))
BB_T = [100.2 + 2.2 * rg.random() ** 0.8 for _ in range(NBB)]
BB_HT = [109.6 + 2.6 * rg.random() for _ in range(NBB)]
BB_SPIN = [rg.uniform(0, 6.28) for _ in range(NBB)]
# hornet raiding party
NG = 29; GH = [inst('HORNETF', 'gh') for _ in range(NG)]
GH_O = [Vector((rr.gauss(0, 14), rr.gauss(0, 16), rr.gauss(0, 9))) for _ in range(NG)]; GH_LAG = [rr.uniform(0, 1.2) for _ in range(NG)]
HOLE_IN = NEST_C + NEST_N * 4.0
G_HOV = D + dn * 40 + dt * 12 + Vector((0, 0, 8))
GK = [(80.0, HOLE_IN), (81.2, NEST_HOLE + NEST_N * 14 + Vector((0, 0, 6))), (84.5, Vector((40, -110, 70))), (89.0, Vector((-70, -90, 55))), (95.5, G_HOV),
      (122.4, G_HOV + Vector((0, 0, 2))), (123.8, Vector((40, -110, 60))), (125.4, NEST_HOLE + NEST_N * 8), (125.9, HOLE_IN)]
GH_E = [81.6 + 1.8 * j / NG for j in range(NG)]

# ------------------------------------------------------------------ hero hornet pose track
FL = Vector((0, 0, 1))
HS = D + dn * 11 + dt * 2 + Vector((0, 0, 4)); HS_F = (-dn * 0.55 + dt * 0.8).normalized()   # v3: faces the camera side, so we see her face
LIP = D + dn * 1.0 + Vector((0, 0, -4.6))
HB_O = B + DAX * 0.4 - Vector((0, 0, 0.9))   # v5: her body centre sits on the ball centre
NU = NEST_U
HHK = [  # t, pos, fwd, up, fold(0 spread .. 1 folded), flap
    # v3: she wanders through the forest with a bee in her jaws, then flies home to her own tree and feeds it to a grub
    (7.0, V(-60, -200, 125), V(-1, 0.3, -0.1), FL, 0, 1), (7.8, V(-140, -170, 112), V(-0.3, 1, -0.1), FL, 0, 1),
    (8.6, V(-90, -120, 104), V(1, 0.3, 0), FL, 0, 1), (9.3, V(-10, -120, 100), V(1, 0.4, 0), FL, 0, 1),
    (9.7, V(40, -90, 98), V(1, 0.15, 0), FL, 0, 1), (10.7, V(42, -89, 98.4), V(1, 0.15, 0), FL, 0, 1),
    (11.4, NEST_HOLE + NEST_N * 6 + V(0, 0, 3), -NEST_N, FL, 0, 1), (11.75, HOLE_IN, -NEST_N, FL, 0.4, 1),
    (12.1, FEED, -NU, NEST_N, 1, 0), (13.7, FEED, -NU, NEST_N, 1, 0),
    ('hide', 13.8, 46.2),
    (46.3, HOLE_IN, NEST_N, FL, 0, 1), (46.6, NEST_HOLE + NEST_N * 8 + V(0, 0, 4), NEST_N, FL, 0, 1), (47.3, V(-20, -105, 48), V(-1, 0.3, 0), FL, 0, 1),
    (48.0, HS, HS_F, FL, 0, 1), (49.2, HS + V(0, 0, 0.2), HS_F, FL, 0, 1),
    (49.45, HS + dt * 1.6 - dn * 1.2, HS_F, FL, 0, 1), (50.3, HS + dn * 3 - dt * 0.5, HS_F, FL, 0, 1), (59.3, HS + dn * 4 - dt * 0.5, HS_F, FL, 0, 1),
    (60.9, D + dn * 40 + dt * 25 + V(0, 0, 18), dt, FL, 0, 1),
    (61.2, D + dn * 40 + dt * 25 + V(0, 0, 18), -dt, FL, 0, 1), (62.8, L_LAND + N_LAND * 9 + V(0, 0, 1), -N_LAND + V(0, 0, 0.3), FL, 0, 1),
    (63.7, L_LAND + N_LAND * 3, FL - N_LAND * 0.4, N_LAND + FL * 0.6, 0, 1), (64.3, L_LAND, FL, N_LAND, 0, 1), (64.9, L_LAND, FL, N_LAND, 1, 0),
    (76.8, L_LAND, FL, N_LAND, 1, 0), (77.15, L_LAND + N_LAND * 0.4, FL, N_LAND, 0, 1), (77.6, L_LAND + N_LAND * 9 + V(0, 0, 3), dt + N_LAND, FL, 0, 1),
    (78.4, V(40, -100, 60), V(1, 0.3, 0), FL, 0, 1), (79.2, NEST_HOLE + NEST_N * 4, -NEST_N, FL, 0, 1), (79.6, HOLE_IN, -NEST_N, FL, 0, 1),
    ('hide', 79.65, 79.99),
    ('group', 80.0, 95.5),
    (95.5, D + dn * 18 + dt * 3 + V(0, 0, 3), DAX, FL, 0, 1), (96.9, D + dn * 3.4 + V(0, 0, -1.4), DAX, FL, 0, 1),
    (97.1, LIP, DAX, FL, 0.5, 0), (98.9, LIP, DAX, FL, 1, 0), (100.4, HB_O, DAX, FL, 1, 0),
    (120.8, HB_O, DAX, FL, 1, 0), (121.8, FLOOR + V(0, 0, 2.0), DAX, V(0.25, 0, -1), 1, 0),
    ('hide', 126.0, 999),
]
def g_center(t):
    return hermite(max(GK[0][0], min(GK[-1][0], t)), GK)
def hh_state(t):
    """-> visible, matrix, fold, flap"""
    for k in HHK:
        if k[0] == 'hide' and k[1] <= t <= k[2]: return False, None, 0, 0
    if t < HHK[0][0]: return False, None, 0, 0
    if 80.0 <= t < 95.5:
        g = g_center(t); gv = g_center(t + 0.05) - g
        lead = g + ((G_HOV - g).normalized() * 14 * ramp(t, 80.0, 81.5) if (G_HOV - g).length > 1 else Vector())
        bl = ramp(t, 93.5, 95.5); p = lead.lerp(HHK_pos(95.5), bl) if bl > 0 else lead
        f = gv.normalized() if gv.length > 1e-3 else -dn
        return True, mat(p + Vector((0, 0, 0.3 * math.sin(t * 8))), quat(f, FL)), 0, 1
    ks = [k for k in HHK if k[0] != 'hide' and k[0] != 'group']
    seg = None
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]: seg = (a, b); break
    if seg is None: a = b = ks[-1]; s = 0
    else: a, b = seg; s = (t - a[0]) / (b[0] - a[0])
    # position: Catmull-Rom over the whole key list (smooth flight), quats slerped
    i = ks.index(a); K = [(k[0], k[1]) for k in ks[max(0, i - 1):i + 3]]
    p = hermite(t, K) if (a[1] - b[1]).length > 1e-4 else a[1].copy()   # v5: a hold stays put (the spline drifted her out of the ball)
    q = quat(a[2], a[3]).slerp(quat(b[2], b[3]), ss(s))
    fold = a[4] + (b[4] - a[4]) * ss(s); flap = a[5] if s < 0.5 else b[5]
    if flap: p = p + Vector((0, 0, 0.25 * math.sin(t * 7.3)))
    return True, mat(p, q), fold, flap
def HHK_pos(t):
    for k in HHK:
        if k[0] == t: return k[1]
def hh_extra(t):
    """abd pitch/yaw, head pitch/yaw, forward lunge, cooked"""
    ap = ay = hp = hy = lunge = 0.0
    if 65.4 <= t <= 67.6:
        w = ramp(t, 65.4, 65.8) * (1 - ramp(t, 67.2, 67.6)); ap = math.radians(22) * w; ay = math.radians(11) * w * math.sin(2 * math.pi * 3.2 * t)
    if 50.8 <= t <= 53.5 or 12.1 <= t <= 13.2: hp = math.radians(16) * math.sin(2 * math.pi * 4.5 * t)
    if 74.55 <= t <= 75.0: lunge = 0.9 * math.sin(math.pi * (t - 74.55) / 0.45)
    if 102.7 <= t <= 121.0:
        w = ramp(t, 102.7, 103.3) * (1.0 - 0.55 * ramp(t, 116.0, 121.0))
        ap = math.radians(16) * w * math.sin(2 * math.pi * 3.1 * t)                       # abdomen pumping / writhing
        ay = math.radians(10) * w * math.sin(2 * math.pi * 1.7 * t + 1.0)
        hy = math.radians(14) * w * math.sin(2 * math.pi * 2.3 * t)
        bite = max(0.0, math.sin(2 * math.pi * 1.6 * t)) ** 6                              # snapping bites at the bees
        hp = math.radians(30) * w * bite - math.radians(6) * w
    if 70.9 <= t <= 74.0: hy = math.radians(10) * math.sin(2 * math.pi * 3 * t)
    cooked = ramp(t, 121.0, 122.2)
    return ap, ay, hp, hy, lunge, cooked
HH_PIV0 = {k: v.matrix_basis.copy() for k, v in HHP.items()}
def set_rig(root, piv, P0, M, fold, flap, t, ap=0, ay=0, hp=0, hy=0):
    root.matrix_world = M
    piv['abd'].matrix_basis = Matrix.Translation(P0['abd'].translation) @ Matrix.Rotation(ay, 4, 'Z') @ Matrix.Rotation(ap, 4, 'X')
    piv['head'].matrix_basis = Matrix.Translation(P0['head'].translation) @ Matrix.Rotation(hy, 4, 'Z') @ Matrix.Rotation(-hp, 4, 'X')
    for i in range(4):
        sx = -1 if i < 2 else 1
        fl = math.radians(38) * math.sin(2 * math.pi * 13.0 * t + (0.4 if i % 2 else 0)) * flap
        rz = -sx * math.radians(74) * fold
        piv['w%d' % i].matrix_basis = Matrix.Translation(P0['w%d' % i].translation) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(-sx * fl, 4, 'Y')
def hide_rig(root, on):
    for o in [root] + list(root.children_recursive): o.hide_render = not on
HB1_P0 = {k: v.matrix_basis.copy() for k, v in HB1P.items()}; HB2_P0 = {k: v.matrix_basis.copy() for k, v in HB2P.items()}

# ------------------------------------------------------------------ night tint: multiply every scene material's colour
NT = []
skip = ('GLOW_', 'OV_', 'txt', 'sbar', 'waxflake')
for m in bpy.data.materials:
    if not m.use_nodes or m.name.startswith(skip): continue
    for n in list(m.node_tree.nodes):
        if n.type != 'EMISSION': continue
        inp = n.inputs[0]
        if inp.is_linked:
            src = inp.links[0].from_socket; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0; m.node_tree.links.new(src, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], inp)
            NT.append(('mix', mx.inputs[7], None))
        else: NT.append(('def', inp, tuple(inp.default_value)))
sky.STATES['night'] = ('#34507f', '#1c2b55', 0.0)
# moon for the night beat (aadi v2: the tree hid the night change): camera looks up past the trees at it
NCAM = Vector((150, -700, 30)); _AZ = Vector((-150, 700, 0)).normalized()
NDIR = (_AZ * math.cos(math.radians(70)) + Vector((0, 0, math.sin(math.radians(70))))).normalized()
NVIEW = (_AZ * math.cos(math.radians(52)) + Vector((0, 0, math.sin(math.radians(52))))).normalized()
MOON = sky.build('moon', loc=tuple(NCAM + NDIR * 3000), size=55)
MOON.rotation_euler = Vector((0, -1, 0)).rotation_difference(-NDIR).to_euler()
STARS = sky.build('stars', loc=tuple(NCAM + NDIR * 3300), size=60, n=70, seed=3)
STARS.rotation_euler = MOON.rotation_euler.copy()
NIGHT_OBJ = [MOON, STARS] + list(MOON.children_recursive) + list(STARS.children_recursive)
def set_night(k):
    tint = Vector((1, 1, 1)).lerp(Vector((0.36, 0.46, 0.86)), k)
    for kind, sock, d0 in NT:
        if kind == 'mix': sock.default_value = (tint.x, tint.y, tint.z, 1)
        else: sock.default_value = (d0[0] * tint.x, d0[1] * tint.y, d0[2] * tint.z, d0[3])
    sky.set_state('day', to='night', k=k)

# ------------------------------------------------------------------ overlay: captions + red labels (camera space)
FONT = bpy.data.fonts.load(os.path.normpath(os.path.join(HERE, '..', 'assets', 'Poppins-ExtraBold.ttf')))
def ovmat(name, col):
    return toon('OV_' + name, col, emit=True)
OVW, OVK, OVR = ovmat('white', '#ffffff'), ovmat('black', '#141010'), ovmat('red', '#e8241c')
def mk_text(name, mats, offset=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.font = FONT; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1.0; cu.offset = offset
    for m in mats: cu.materials.append(m)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.parent = cam; o.visible_shadow = False; o.hide_render = True; return o
CAP = mk_text('OV_cap', [OVW, OVR]); CAPK = mk_text('OV_capk', [OVK], offset=0.075)
LAB = mk_text('OV_lab', [OVR]); LABK = mk_text('OV_labk', [OVW], offset=0.09)
def arrow_mesh():
    bm = bmesh.new(); pts = [(0, 0.06), (0.72, 0.06), (0.72, 0.17), (1.0, 0.0), (0.72, -0.17), (0.72, -0.06), (0, -0.06)]
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]; bm.faces.new(vs); me = bpy.data.meshes.new('arrow'); bm.to_mesh(me); bm.free(); return me
ARR = bpy.data.objects.new('OV_arrow', arrow_mesh()); ARR.data.materials.append(OVR); sc.collection.objects.link(ARR); ARR.parent = cam; ARR.visible_shadow = False
ARRK = bpy.data.objects.new('OV_arrowk', arrow_mesh()); ARRK.data.materials.append(OVW); sc.collection.objects.link(ARRK); ARRK.parent = cam; ARRK.visible_shadow = False
for o in (ARR, ARRK): o.hide_render = True

W = json.load(open(os.path.normpath(os.path.join(HERE, '..', 'vo', 'hb_vo_locked_words.json'))))['words']
RED = {'hornet', 'hornets', 'cold', 'target', 'snatches', 'meatball', 'dinner', 'bites', 'head', 'wipe', 'alive', 'cooks', 'cooked', 'smell'}
def chunks():
    out = []; cur = []
    for i, w in enumerate(W):
        word = w['word']; clean = word.strip('.,…').replace('…', '')
        cur.append((clean, w))
        txt = ' '.join(c[0] for c in cur)
        nxt = W[i + 1]['word'].strip('.,…') if i + 1 < len(W) else ''
        brk = word[-1] in ',.…' or word.endswith('...') or len(txt + ' ' + nxt) > 15 or len(cur) >= 3
        if brk: out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for j, ch in enumerate(out):
        t0 = ch[0][1]['start'] - 0.04; t1e = ch[-1][1]['end']
        t1 = out[j + 1][0][1]['start'] - 0.04 if j + 1 < len(out) else T_END
        if t1 - t1e > 0.45: t1 = t1e + 0.3
        res.append((t0, t1, [(c[0].upper(), round(c[1]['start'], 3), c[0].lower().strip("'") in RED) for c in ch]))
    return res
CAPS = chunks()
LABELS = [  # t0, t1, text, world point fn (None = top of screen, no arrow)
    (9.7, 10.8, '4 CM', lambda t: hh_world(t, Vector((0, 0.6, 0.4)))),
    (5.1, 6.0, 'QUEEN', lambda t: Q_P),
    (12.4, 13.6, 'HORNET GRUBS', lambda t: FEED_GRUB),
    (14.0, 15.2, 'DOOR', lambda t: MOUTH - DAX * 3),
    (15.5, 17.0, 'DEEP INSIDE', lambda t: Vector((0, 6, 118))),
    (67.4, 68.9, 'SCENT MARK', lambda t: M_MARK),
    (22.3, 23.7, 'COMB', lambda t: Vector((6, yr, 104))),
    (26.6, 27.9, '35°C', lambda t: LARVA_C),
    (33.0, 34.3, 'HEATER', lambda t: Vector((-1.5, yr - 0.5, BZ + 4))),
    (42.6, 43.9, 'PANTRY', lambda t: Vector((3, yr, C['top'] - 5))),
    (58.2, 59.6, 'SHIMMER', lambda t: D + dn * 0.8 + Vector((0, 0, 6.5))),
    (82.2, 83.6, '30 HORNETS', lambda t: g_center(t)),
    (86.1, 87.5, '30,000 BEES', None), (88.1, 89.3, '3 HOURS', None),
    (112.1, 113.6, '46°C', lambda t: B + (B - cam_at(t)[0]).normalized() * 3.6 + Vector((0, 0, 1.0))),
    (114.3, 115.8, 'HORNET 46°C', lambda t: hh_world(t, Vector((0, 2.2, 1.0)))),
    (116.2, 117.7, 'BEE 48°C', lambda t: B + PERP * 3.6),
    (118.0, 119.5, 'HEAT BALL', lambda t: B + Vector((0, -2.2, 0.5))),
]
def hh_world(t, local):
    vis, M, _, _ = hh_state(t)
    return (M @ local) if vis else B
def cam_place(o, u, v, depth, size, rot=0.0):
    """u,v in 0..1 screen (v from bottom) -> camera-local position at depth"""
    hgt = depth * cam.data.sensor_width / cam.data.lens; wid = hgt * RES / (RES * 16 // 9)
    o.location = ((u - 0.5) * wid, (v - 0.5) * hgt, -depth); o.rotation_euler = (0, 0, rot); o.scale = (size * hgt,) * 3
def set_text(o, txt, red_words=None):
    o.data.body = txt
    if red_words is not None:
        pos = 0
        for w in txt.split(' '):
            mi = 1 if w.strip(",.'") in red_words else 0
            for c in range(len(w)): o.data.body_format[pos + c].material_index = mi
            pos += len(w) + 1
def overlay(t):   # v2: captions/labels are drawn in post by overlay.py (beaver style, 1080x1920)
    for o in (CAP, CAPK, LAB, LABK, ARR, ARRK): o.hide_render = True
def write_overlay():
    caps = []
    for (a, b, ws) in CAPS:
        caps.append({'t0': a, 't1': b, 'words': ws})
    labs = {}
    for (a, b, txt, fn) in LABELS:
        for f in range(int(math.floor(a * FPS)), int(math.ceil(b * FPS)) + 1):
            t = f / FPS
            if not (a <= t < b): continue
            k = ss((t - a) / 0.12) * (1 - ss((t - (b - 0.15)) / 0.15))
            ent = {'text': txt, 'k': round(k, 3)}
            if fn is not None:
                p, tg, ln = cam_at(t); cam.location = p; tgt.location = tg; cam.data.lens = ln
                bpy.context.view_layer.update()
                c = world_to_camera_view(sc, cam, fn(t))
                if c.z > 0: ent['pu'] = round(c.x, 4); ent['pv'] = round(1 - c.y, 4)
            labs[str(f)] = ent
    json.dump({'fps': FPS, 'nf': NF, 'captions': caps, 'labels': labs}, open(os.path.join(OUT, 'overlay.json'), 'w'))

def write_hvis():
    """per-frame 1/0: is a hornet on screen (in frame, in front, not behind a trunk)? sfx.py plays hornet buzz only then (aadi v4)"""
    Z = Vector((0, 0, 1)); tv = (cam.data.sensor_width / 2) / LENS; th = tv * 9 / 16; out = []
    trunks = [bpy.data.objects.get(n) for n in ('trunk2',)]
    for f in range(NF + 1):
        t = f / FPS; p, g, _ = cam_at(t); fwd = (g - p).normalized(); rt = fwd.cross(Z).normalized(); up = rt.cross(fwd); pts = []
        on, M, _, _ = hh_state(t)
        if on: pts.append(M @ Vector((0, -0.4, 0.9)))
        if 80.0 <= t <= 126.5: pts += [g_center(t - GH_LAG[j]) + GH_O[j] * 0.6 for j in range(0, NG, 3) if GH_E[j] <= t]
        occ = [trunk if use_cut(t, p, g) else TRUNK_FULL] + [o for o in trunks if o]
        v = 0
        for q in pts:
            d = q - p; z = d.dot(fwd)
            if z <= 0.05 or d.length > 700: continue
            if abs(d.dot(rt) / z) > th * 1.05 or abs(d.dot(up) / z) > tv * 1.05: continue
            if any(o.ray_cast(o.matrix_world.inverted() @ p, (o.matrix_world.inverted().to_3x3() @ d).normalized(), distance=d.length - 1.0)[0] for o in occ): continue
            v = 1; break
        out.append(v)
    json.dump({'fps': FPS, 'vis': out}, open(os.path.join(OUT, 'hornet_vis.json'), 'w'))
    print('HVIS on-screen seconds', round(sum(out) / FPS, 1), flush=True)
# ------------------------------------------------------------------ camera track
def cylc(a, r, z): a = math.radians(a); return Vector((r * math.cos(a), r * math.sin(a), z))
B_ = B
# Beaver camera (lessons-outliers-beaver-prairie.md section 4): 30 mm, one shot per narration clause, 0.6 s glide peaking on the
# clause's first word (arcing up 12% of the travel), and inside every shot a constant 12% push-in + 3.5% side drift. Never behind the tree.
LENS = 30.0
def hhp(t, local=(0, 0.3, 1.0)):
    vis, M, _, _ = hh_state(t); return (M @ Vector(local)) if vis else B
def follow(fn, lag=0.25):   # smoothed follow target (avg over +-lag)
    return lambda t: (fn(t - lag) + fn(t) + fn(t + lag)) / 3
HHF = follow(hhp)
G_T = lambda t: g_center(t - 0.6)
def SIDEV(p, nk, zk):   # camera direction along the bark (side profile of a bug on the trunk at p)
    n = Vector((p.x, p.y, 0)).normalized(); tg_ = Vector((0, 0, 1)).cross(n).normalized()
    if tg_.y > 0: tg_ = -tg_
    return (tg_ + n * nk + Vector((0, 0, zk))).normalized()
SWC = lambda t: cloud_hook(max(0.0, min(t, T_IN)))[0]
SWE = lambda t: cloud_end(max(T_OUT, min(t, T_END)))[0]
SW_DIR = (-(P1 - S0).normalized() + V(0, 0, 0.1)).normalized()   # behind the swarm, looking where it flies
def keyed(K):
    return lambda t: hermite(max(K[0][0], min(K[-1][0], t)), K)
P1C = keyed([(2.8, D - (P1 - S0).normalized() * 17 + V(0, 0, 5)), (3.3, D - (P1 - S0).normalized() * 6 + V(0, 0, 1.5)), (3.58, D + dn * 1.2),
             (3.82, door_pos(0) + DAX * 7), (4.08, MOUTH + DAX * 2.0), (4.75, MOUTH + DAX * 3.2 + V(0, 0, 1.2))])
def PATH1(t):   # swarm reaches the knothole, camera dives in after the last bees (through the hole, aadi v2)
    return P1C(t), D.lerp(MOUTH + DAX * 10 + V(0, 0, 4), ramp(t, 3.35, 4.0))
P2C = keyed([(99.4, D + dn * 7 + dt * 1.5 + V(0, 0, 1)), (99.7, D + dn * 1.0), (99.95, door_pos(0) + DAX * 7), (100.15, MOUTH + DAX * 0.5)])
def PATH2(t):   # in through the hole right behind the hornet
    return P2C(t), LIP.lerp(B, ramp(t, 99.3, 100.1))
TUN_IN = door_pos(0) + DAX * 13
DEEPT = lambda t: (TUN_IN + V(0, 0, 4)).lerp(V(0, 6, 116), ramp(t, 14.4, 16.8))
P3C = keyed([(13.8, MOUTH - DAX * 3 + V(2, -40, 8)), (14.9, MOUTH + V(8, -46, 18)), (15.9, V(0, -52, 70)), (17.0, V(1, -30, 108))])
P3T = keyed([(13.8, MOUTH - DAX * 3), (14.9, MOUTH + V(4, 2, 10)), (15.9, V(0, 5, 88)), (17.0, V(1, 6, 122))])
def PATH3(t): return P3C(t), P3T(t)
def ydir(yaw, pit):
    y, p = math.radians(yaw), math.radians(pit); return Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
IN_D = ydir(40, 10); PERP = (ydir(25, 0) + V(0, 0, 0.35)).normalized()
P4C = keyed([(107.3, B + IN_D * 13), (107.8, B + IN_D * 6.0), (108.3, B + IN_D * 2.9), (109.8, B + IN_D * 2.7)])
def PATH4(t):   # v5 (aadi): after a short x-ray, the camera pushes through the bees INTO the ball
    return P4C(t), B + DAX * 0.6
NEST_V = (NEST_N + V(0.1, 0, 0.25)).normalized()
SNAP_V = (HS_F + V(0, 0, 0.18)).normalized()
SPOT_V = ((HS - D).normalized() + V(0, 0, 0.3)).normalized()
SH = [  # t (clause's first word), target (vector or fn), yaw deg | direction Vector | 'path', pitch deg, distance
    (0.0, SWC, SW_DIR, 0, 34),                     # If a honeybee swarm (racing through the forest)
    (2.8, PATH1, 'path', 0, 0),                     # moves into a hollow tree, they've already got a front door (in through the hole)
    (4.9, Q_P, 6, -38, 12),                         # and a safe place for the queen's (from below: queen on the bare ceiling)
    (6.1, Q_P - V(0, 0, 12), -10, -10, 34),         # babies (pull back: an empty, safe hollow)
    (7.2, HHF, Vector((-0.25, -1, 0.12)).normalized(), 0, 34),   # but a giant hornet hunts these woods (wandering)
    (9.6, lambda t: hhp(t, (0, -0.4, 0.9)), 8, 3, 16),   # four centimetres long (v5: locked on her body, no lag)
    (10.9, lambda t: HHF(t).lerp(NEST_C, ramp(t, 11.0, 11.9)), NEST_V, 0, 32),   # and she feeds bee babies (her own tree)
    (12.3, FEED_GRUB, NEST_V, 0, 13),               # to her own grubs
    (13.8, PATH3, 'path', 0, 0),                        # So the bees build deep inside the tree, far from the door
    (17.2, V(3, 4.6, 124.8), 8, -4, 9.5),           # They squeeze wax out of their bellies
    (19.0, V(0, 6, 113), -6, -6, 40),               # and chew it into six-sided cells hanging from the ceiling
    (22.3, V(0, 6, 101), 10, 2, 66),                # That's the comb
    (23.6, NCAM + NVIEW * 300, -NVIEW, 0, 300),       # But deep in the tree it's cold at night (up past the trees to the moon)
    (25.6, LARVA_C, -8, 4, 13),                     # and the eggs need 35 degrees
    (28.0, V(-1.5, 6, 101.5), 10, 2, 24),           # So some bees hug the cells
    (29.8, V(-1.5, 6, 101.5), -12, 6, 14),          # and shiver their flight muscles until they glow with heat
    (33.0, V(-1.5, 6, 102), 4, 0, 27),              # That's the heater
    (34.3, LARVA_C, 12, -2, 10),                    # But warm babies grow fast
    (35.8, V(0, 6, 101), -8, 2, 64),                # and soon ten thousand bees need feeding
    (38.6, D + dn * 6 + V(0, 0, 3), -38, 8, 24),     # So they fly out all day (v5: foragers pour out of the door)
    (40.0, V(0, 6, 119), 8, -4, 28),                # and pack nectar into the top of every comb
    (42.6, V(0, 6, 117), -8, 0, 36),                # That's the pantry
    (44.0, D + dn * 3 + V(0, 0, 2), -28, 5, 34),    # But all that buzzing turns the door into a target
    (47.1, lambda t: HHF(t).lerp(D, 0.4), (dt * 0.8 + dn * 0.6 + V(0, 0, 0.2)).normalized(), 0, 30),   # A hornet scout hovers outside (over her shoulder: she spots the door)
    (49.2, HHF, SNAP_V, 0, 14),                     # snatches a bee out of the air (her face)
    (50.8, lambda t: hhp(t, (0, 2.0, 0.6)), SNAP_V, 0, 9),   # and chews her into a meatball
    (52.9, D + V(0, 0, 1), -20, 4, 26),             # So the guards line up at the door
    (54.6, D + V(0, 0, 1.5), -38, 8, 20),           # shake their bodies in a wave
    (56.2, D + V(0, 0, 1.5), -10, 2, 16),           # and hiss all at once
    (58.2, D + V(0, 0, 2), -26, 6, 25),             # That's the shimmer
    (59.3, D + dn * 6 + V(0, 0, 3), -50, 4, 30),    # It means, we see you
    (61.4, HHF, -30, 6, 17),                        # But a giant hornet isn't scared of anything
    (64.2, L_LAND + N_LAND * 1.5 + V(0, 0, 1.5), -25, 4, 15),   # She lands on the bark
    (65.2, L_LAND + N_LAND * 1.0 + V(0, 0, -0.8), SIDEV(L_LAND, 0.35, -0.25), 0, 8),   # and rubs her belly beside the door (side, close)
    (67.2, M_MARK + N_MARK * 2.0 + V(0, 0, 2.5), SIDEV(M_MARK, 1.3, 0.2), 0, 14),     # leaving a smell that marks this tree as dinner
    (70.2, L_LAND + N_LAND * 1.5 + V(0, 0, 1), -30, 6, 22),     # So the guards rush out and sting her
    (72.3, L_LAND + N_LAND * 1.5 + V(0, 0, 1), -10, 3, 12),     # but their stings bounce off her armour
    (74.2, L_LAND + N_LAND * 1.2 + V(0, 0, 3.2), SIDEV(L_LAND, 0.6, 0.15), 0, 8),    # and she bites a guard's head clean off
    (77.0, HHF, Vector((0.2, -1, 0.15)).normalized(), 0, 40),   # Then she flies home
    (78.1, M_MARK + N_MARK * 1.5 + V(0, 0, 2), SIDEV(M_MARK, 1.3, 0.2), 0, 13),      # and the mark stays
    (80.1, NEST_HOLE, NEST_V, 0, 42),               # Soon she comes back
    (81.7, NEST_HOLE + NEST_N * 10 + V(0, 0, 8), NEST_V, 0, 80),   # and this time she brings thirty hornets with her
    (83.4, G_T, 6, 6, 120),                         # Thirty giant hornets can wipe out ...
    (86.1, G_T, -14, 4, 75),                        # ... thirty thousand European honeybees in three hours
    (89.3, D + V(0, 0, 2), -14, 4, 30),             # But these are Japanese honeybees
    (91.5, M_MARK + N_MARK * 2.0 + V(0, 0, 2.5), SIDEV(M_MARK, 1.3, 0.2), 0, 15),     # They smelled that mark too
    (92.9, D + V(0, 0, 1), -22, 4, 30),             # and a thousand guards are already waiting at the door (plugging it)
    (96.0, LIP + V(0, 0, 2), -28, 5, 20),           # So when the first hornet lands
    (97.7, D + V(0, 0, 0.5), -40, 4, 15),           # the guards step back and let her reach inside
    (99.4, PATH2, 'path', 0, 0),                    # (through the hole with her)
    (100.2, B, 16, 4, 22),                          # then five hundred bees jump on her at once
    (102.7, B, -10, 3, 15),                         # and bury her in a ball
    (104.3, B + V(1.0, 0, 0.3), 18, 2, 13),         # But she's still alive in there, biting her way out (short x-ray)
    (107.3, PATH4, 'path', 0, 0),                   # So every bee in the ball turns into a heater (camera goes INSIDE the ball)
    (109.8, B + DAX * 0.6, 58, 10, 2.8),            # They shiver, and the ball heats up to 46 degrees (inside)
    (113.8, B + DAX * 1.6 + V(0, 0, 0.3), 80, 6, 2.5),   # A hornet cooks at 46 degrees (her face, inside)
    (116.0, B + PERP * 3.6, -PERP, 0, 1.6),         # but a bee can take 48 (a ball bee, inside)
    (118.0, B, 4, 4, 17),                           # That's the heat ball (back outside)
    (119.6, B, -10, 5, 20),                         # Minutes later the ball breaks open
    (121.6, FLOOR + V(0, 0, 1.5), 10, 18, 15),      # the hornet is cooked
    (122.5, D + dn * 50 + V(0, 0, 25), -40, 8, 150),   # and the rest of the hornets turn around and fly home
    (125.8, D + dn * 15 + V(0, 0, 18), -35, 6, 90), # Next spring
    (127.3, D + dn * 4 + V(0, 0, 2), -30, 6, 52),   # half the colony swarms out to a new tree
    (128.9, SWE, SW_DIR, 0, 34 / 0.88),             # to find out for themselves that... (lands exactly on frame 1's pose)
]
SIDE = [(-1) ** i for i in range(len(SH))]; SIDE[-1] = -SIDE[0]
def shot_pose(i, t):
    t0, tg, yaw, pit, d = SH[i]; t1 = SH[i + 1][0] if i + 1 < len(SH) else T_END
    k = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    if i == len(SH) - 1: k = max(0.0, min(1.0, (t - t0) / (T_END - t0)))
    tgv = tg(t) if (callable(tg) and yaw != 'path') else (tg if not callable(tg) else None)
    if yaw == 'path':
        c_, g_ = tg(t); return c_, g_
    dr = d * (1 - 0.12 * k)
    if isinstance(yaw, Vector):
        off = yaw * dr; sd = Vector((0, 0, 1)).cross(yaw).normalized()
    else:
        y, p = math.radians(yaw), math.radians(pit)
        off = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dr; sd = Vector((math.cos(y), math.sin(y), 0))
    side = sd * (d * 0.035 * (k - 0.5) * SIDE[i]) if 0 < i < len(SH) - 1 else Vector()
    return tgv + off + side, tgv + side * 0.5
GL = 0.3
OBST = [(Vector((0, 0)), TR + 9), (Vector((T2.x, T2.y)), R2 + 9)]
_DET = {}
def detour(i):
    """a glide between two outside poses must never cut through a trunk: bow the path out round it"""
    if i in _DET: return _DET[i]
    a_ = shot_pose(i - 1, SH[i][0] - GL)[0]; b_ = shot_pose(i, SH[i][0] + GL)[0]; out = Vector()
    for cxy, rad in OBST:
        ra = (a_.xy - cxy).length; rb = (b_.xy - cxy).length
        if ra < rad - 8 or rb < rad - 8: continue        # one end is inside (through the cut window / the hole): leave it
        best = None
        for k in range(21):
            q = a_.lerp(b_, k / 20); r = (q.xy - cxy).length
            if best is None or r < best[0]: best = (r, q, k / 20)
        r, q, sk = best
        if r < rad and 0 < q.z < 560:
            d2 = (q.xy - cxy); d2 = d2.normalized() if d2.length > 1e-3 else Vector((-(b_ - a_).y, (b_ - a_).x)).normalized()
            out += Vector((d2.x, d2.y, 0)) * ((rad - r) / max(0.3, math.sin(math.pi * sk)))
    _DET[i] = out; return out
def cam_at(t):
    i = 0
    while i + 1 < len(SH) and SH[i + 1][0] - GL <= t: i += 1
    if i + 1 < len(SH) and False: pass
    c, g = shot_pose(i, t)
    # glide into shot i (window [t_i - GL, t_i + GL]) from shot i-1
    if i > 0 and t < SH[i][0] + GL:
        s = ss((t - (SH[i][0] - GL)) / (2 * GL)); c0, g0 = shot_pose(i - 1, t)
        c = c0.lerp(c, s) + Vector((0, 0, 1)) * (0.12 * (c - c0).length * math.sin(math.pi * s)) + detour(i) * math.sin(math.pi * s); g = g0.lerp(g, s)
    return c, g, LENS
def use_cut(t, p, tg):
    """cutaway trunk only while we look inside the tree (or the camera is in the tunnel); the intact trunk otherwise"""
    rt = math.hypot(tg.x, tg.y); rp = math.hypot(p.x, p.y)
    return (rt < TR - 3 and 0 < tg.z < 140) or (rp < TR - 1 and 0 < p.z < 140)
# ------------------------------------------------------------------ per-frame state
def setm(o, M, on=True):
    o.hide_render = not on
    if on: o.matrix_world = M
def bee_q(fwd, up): return quat(fwd, up)
def ceil_M(j, t):
    loc, nrm = CB_CEIL[j]; up = nrm if nrm.z < -0.2 else Vector((0, 0, -1))
    f = Vector((math.cos(CB_SPIN[j]), math.sin(CB_SPIN[j]), 0)); return loc, bee_q(f - up * f.dot(up), up)
def comb_M(p, spin): f = Vector((math.cos(spin), 0, math.sin(spin))); return p, bee_q(f, CN)

def update(t):
    sc.frame_current = int(round(t * FPS))
    # night 23.8 -> 25.0, day again 33.8 -> 34.6
    set_night(ramp(t, 23.8, 25.0) * (1 - ramp(t, 33.8, 34.6)))
    # comb build
    R = ramp(t, 19.5, 22.1)
    QW = 4.3 <= t <= 7.4                                                   # queen in the still-empty hollow
    for b, o in enumerate(BANDS): o.hide_render = R <= b / NB
    sheet.hide_render = R <= 0.001; sheet.scale.z = max(0.02, R)
    for o in back: o.hide_render = R < 0.999
    for o in NIGHT_OBJ: o.hide_render = not (23.9 <= t <= 34.2)
    QB.hide_render = not QW
    if QW:
        setm(QB, mat(Q_P, bee_q(Vector((0.3, -1, 0)), Q_N), 1.8) @ Matrix.Translation((0, 0.15 * math.sin(t * 3), 0)))
        for k, o in enumerate(QATT):
            pp = Q_ATT[k] + Vector((0.2 * math.sin(t * 2 + k), 0.2 * math.cos(t * 2.3 + k), 0)); setm(o, mat(pp, bee_q(Q_P - pp, Q_N)))
    else:
        for o in QATT: o.hide_render = True
    # door plug: from the thousand guards until the first hornet lands
    for k, o in enumerate(PLUG):
        if not (91.0 <= t <= 99.2): o.hide_render = True; continue
        kin = ramp(t, 91.0 + 0.03 * k, 91.8 + 0.03 * k); kout = ramp(t, 97.7 + 0.012 * k, 98.5 + 0.012 * k)
        p = (PLUG_P[k] + DAX * 9).lerp(PLUG_P[k], kin)
        p = p.lerp(PLUG_P[k] + DAX * 10 + SIDE_D * (3 if k % 2 else -3), kout)
        if kout > 0.97: o.hide_render = True; continue
        M = mat(p, bee_q(-DAX if kout < 0.5 else DAX, FL))
        if 92.9 <= t <= 97.6: M = M @ Matrix.Translation((0, 0.12 * math.sin(t * 9 + k), 0))
        setm(o, M)
    # scent: white smear grows while she rubs; smell lines when she leaves it and when the bees smell it
    sk = ramp(t, 65.6, 67.4) * (1 - ramp(t, 124.5, 125.5))
    SMEAR.hide_render = sk < 0.02
    if not SMEAR.hide_render:
        SMEAR.matrix_world = mat(M_MARK + N_MARK * 0.05, quat(FL, N_MARK), (0.9 * sk + 0.15, 1.4 * sk + 0.15, 0.12))
    smell_at(t, max(ramp(t, 66.4, 67.2) * (1 - ramp(t, 69.6, 70.2)), ramp(t, 91.4, 91.9) * (1 - ramp(t, 92.8, 93.3))))
    gr = 1.0 + 0.5 * ramp(t, 34.8, 35.8)
    for o in LARVAE:
        if o.name == 'larva': continue
        o.hide_render = R <= band_of(o.location.z) / NB + 0.05
        o.scale = (gr,) * 3
    hk = ramp(t, 40.2, 42.0)
    for nm, (n, c0) in MATN.items():
        c = EMPTY.lerp(c0, hk); n.outputs[0].default_value = (c.x, c.y, c.z, 1)
    # swarm
    for i, o in enumerate(SW):
        p, on = sw_pos(i, t)
        if not on: o.hide_render = True; continue
        p2, on2 = sw_pos(i, t + 0.06); v = (p2 - p) if (on2 and p2 is not None) else -dn
        setm(o, mat(p, bee_q(v if v.length > 1e-3 else -dn, FL)))
    # comb bees
    for j, o in enumerate(CB):
        ap = 1.6 + 3.2 * j / NCB
        if t < ap or t > 128.5: o.hide_render = True; continue
        lc, qc = ceil_M(j, t); pc, qq = comb_M(CB_COMB[j], CB_SPIN[j])
        tw = 19.6 + 2.2 * (j % 23) / 23; k = ramp(t, tw, tw + 0.9)
        p = lc.lerp(pc, k) + (Vector((0, -1.2, 0)) * math.sin(math.pi * k) if 0 < k < 1 else Vector()); q = qc.slerp(qq, k)
        coll = 'BEE'
        if j < 90:
            ph, qh = comb_M(CB_HEAT[j], CB_SPIN[j]); hk2 = ramp(t, 28.0 + 0.012 * j, 29.2 + 0.012 * j) * (1 - ramp(t, 44.0, 45.0))
            p = p.lerp(ph + Vector((0, -0.25 if j % 2 else 0, 0)), hk2)
            if 30.0 <= t <= 34.3:
                fi = int(t * FPS); p = p + Vector(((fi % 2) * 0.05 - 0.025, 0, ((fi + j) % 2) * 0.05 - 0.025))
            if 31.6 + 0.008 * j <= t < 34.3: coll = 'BEEH'
        if o.instance_collection.name != coll: o.instance_collection = bpy.data.collections[coll]
        setm(o, mat(p, q))
    for j, o in enumerate(HT):
        a = 36.2 + 1.4 * j / NH
        if t < a or t > 128.5: o.hide_render = True; continue
        p, q = comb_M(HT_P[j], HT_SPIN[j]); setm(o, mat(p, q, max(0.05, ss((t - a) / 0.25))))
    # pantry fliers
    for i, o in enumerate(PF):
        t0 = PF_T[i]; dur = 1.3
        if i < 20:
            if not (t0 <= t <= t0 + dur): o.hide_render = True; continue
            s = (t - t0) / dur; a_ = PF_A[i]; b_ = MOUTH + DAX * 1.0
            p = herm2(ss(s), a_, b_, Vector((0, -14, 4)), Vector((-8, 0, -10))); v = herm2(ss(min(1, s + 0.03)), a_, b_, Vector((0, -14, 4)), Vector((-8, 0, -10))) - p
            setm(o, mat(p, bee_q(v if v.length > 1e-4 else -FL, FL)))
        else:
            if not (t0 <= t <= 44.6): o.hide_render = True; continue
            s = min(1.0, (t - t0) / 1.4); a_ = MOUTH + DAX * 1.0; b_ = PF_A[i] + Vector((0, -0.05, 0))
            p = herm2(ss(s), a_, b_, Vector((6, -10, 20)), Vector((0, 10, -2)))
            if s < 1:
                v = herm2(ss(min(1, s + 0.03)), a_, b_, Vector((6, -10, 20)), Vector((0, 10, -2))) - p; setm(o, mat(p, bee_q(v if v.length > 1e-4 else FL, FL)))
            else: setm(o, mat(p, bee_q(FL, CN)))
    for i, o in enumerate(FO):
        t0 = FO_T[i]; dur = 2.3; ret_ = i % 5 == 4
        if not (t0 <= t <= t0 + dur) or t > 41.0: o.hide_render = True; continue
        s_ = (t - t0) / dur; s_ = 1 - s_ if ret_ else s_
        a_ = door_pos(0) + DAX * 2.5 + Vector((0, 0, 0.8 * math.sin(i))); m_ = D + dn * 2.0; e_ = D + FO_E[i]
        p = a_.lerp(m_, s_ / 0.25) if s_ < 0.25 else herm2((s_ - 0.25) / 0.75, m_, e_, dn * 8, FO_E[i] * 0.8)
        p = p + Vector((0, 0, 0.6 * math.sin(t * 9 + i)))
        v = (e_ - m_) if s_ >= 0.25 else (m_ - a_)
        setm(o, mat(p, bee_q(-v if ret_ else v, FL)))
    # door traffic + victim
    for k, o in enumerate(DTB):
        if not (44.0 <= t <= 52.5): o.hide_render = True; continue
        ph = ((t - 44.0) / 3.0 + DT_PH[k]) % 1.0
        if ph < 0.06 or ph > 0.94: o.hide_render = True; continue
        p0_ = D - dn * 0.5 + Vector((0, 0, -0.8)); p = p0_.lerp(DT_O[k], math.sin(math.pi * ph)) + Vector((0, 0, 2.0 * math.sin(2 * math.pi * ph)))
        v = (DT_O[k] - p0_) * (1 if ph < 0.5 else -1); setm(o, mat(p, bee_q(v, FL)))
    if 48.6 <= t < 52.3:
        if t < 49.45:
            _, Mh, _, _ = hh_state(49.45); goal = Mh @ Vector((0, 2.4, 0.3)); st = D - dn * 0.3 + Vector((0, 0, -0.8))
            p = st.lerp(goal, ss((t - 48.6) / 0.85)); setm(VICT, mat(p, bee_q(goal - st, FL)))
        else:
            _, Mh, _, _ = hh_state(t); ck = ramp(t, 50.9, 52.2); setm(VICT, Mh @ Matrix.Translation((0, 2.6 - 0.3 * ck, 0.2 + 0.2 * ck)) @ Matrix.Rotation(math.pi + 2.5 * ck, 4, 'Z') @ Matrix.Rotation(0.6 + 3.0 * ck, 4, 'X') @ Matrix.Scale(1 - 0.8 * ck, 4))
    else: VICT.hide_render = True
    # hero hornet
    on, Mh, fold, flap = hh_state(t)
    hide_rig(HH, on)
    if on:
        ap, ay, hp, hy, lunge, cooked = hh_extra(t)
        if lunge: Mh = Mh @ Matrix.Translation((0, lunge, 0))
        if 102.7 <= t <= 121.0:   # writhing inside the ball, wings buzzing weakly
            w_ = (1.0 - 0.55 * ramp(t, 116.0, 121.0)); flap = 0.35 * w_
            pc_ = Matrix.Translation((0, -0.4, 0.9)); Mh = Mh @ pc_ @ Matrix.Rotation(math.radians(5) * w_ * math.sin(t * 13.0), 4, 'Y') @ Matrix.Rotation(math.radians(4) * w_ * math.sin(t * 9.0 + 1), 4, 'X') @ pc_.inverted()
        set_rig(HH, HHP, HH_PIV0, Mh, fold, flap, t, ap, ay, hp, hy)
        for nm, (n, c0) in HH_MATS.items():
            k = 1 - 0.45 * cooked; n.outputs[0].default_value = (c0[0] * k, c0[1] * k * 0.92, c0[2] * k * 0.9, 1)
    meat_on = (7.0 <= t <= 12.9) or (51.2 <= t <= 60.9)
    meat.hide_render = not (meat_on and on)
    if meat_on and on:
        mm_ = Mh @ Matrix.Translation((0, 2.3, 0.42))
        if t > 12.2: mm_ = Matrix.Translation(mm_.translation.lerp(FEED_GRUB - NEST_N * 0.6, ramp(t, 12.2, 12.7)))
        msc = (0.25 + 0.75 * ramp(t, 51.2, 52.3)) if 51 <= t <= 53 else (0.6 if t < 13 else 1.0)
        meat.matrix_world = mm_ @ Matrix.Scale((1 - 0.5 * ramp(t, 12.6, 12.9)) * msc, 4)
    for i_, g_ in enumerate(GRUBS):
        g_.scale = (1.0 + (0.12 * math.sin(t * 6 + i_) if 9 <= t <= 14 else 0),) * 3
    # scale bar under the hornet ("four centimetres")
    sb = 9.6 <= t <= 11.0
    for o in SBAR_O: o.hide_render = not sb
    if sb:
        k = ss((t - 9.6) / 0.2) * (1 - ss((t - 10.8) / 0.2)); _, Mb, _, _ = hh_state(t)
        SBAR.matrix_world = Mb @ Matrix.Translation((0, -2.0, -0.9)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Diagonal((1, max(0.01, k), max(0.01, k), 1))
    # wax bee (hangs in the chain in front of where the comb grows)
    hb1 = 15.0 <= t <= 24.5
    hide_rig(HB1, hb1)
    if hb1:
        hp = math.radians(12) * math.sin(2 * math.pi * 4.2 * t) if 19.2 <= t <= 21.6 else 0.0
        ab = math.radians(6) * math.sin(2 * math.pi * 1.5 * t) if 17.2 <= t <= 18.6 else 0.0
        set_rig(HB1, HB1P, HB1_P0, mat(Vector((3, 4.6, 124.6)), quat(FL, Vector((0, 1, 0)))), 0, 0, t, ab, 0, hp, 0)
        fk = ramp(t, 17.4, 18.1) * (1 - ramp(t, 19.1, 19.4))
        for f in flakes: f.hide_render = fk < 0.02; f.scale = (0.075 * max(0.02, fk), 0.06 * max(0.02, fk), 0.012)
    else:
        for f in flakes: f.hide_render = True
    # guards (ring + carpet)
    on_h, Mh2, _, _ = hh_state(t)
    for j, o in enumerate(RG):
        e = 52.9 + 1.3 * j / NRG; back_t = 122.6 + 2.0 * j / NRG
        if t < e or t > back_t + 0.6: o.hide_render = True; continue
        loc, n, rad = RG_F[j]
        if RG_S[j] is not None and t >= 97.7: loc2, n2, rad2 = RG_S[j]; k = ramp(t, 97.7, 98.6); loc = loc.lerp(loc2, k)
        p_in = D - dn * 1.5 + Vector((0, 0, -0.8)); k_e = ramp(t, e, e + 0.6); p = p_in.lerp(loc, k_e)
        q = bee_q(rad, n); M = mat(p, q)
        if 54.6 <= t <= 56.3:
            w = max(0.0, math.sin(2 * math.pi * (t - 54.6) * 1.7 - RG_UZ[j][2]))
            M = M @ Matrix.Rotation(math.radians(40) * w, 4, 'X')
        if 56.5 <= t <= 57.4: M = M @ Matrix.Rotation(math.radians(28) * math.sin(math.pi * (t - 56.5) / 0.9), 4, 'X')
        if j in ATTACK and 70.2 <= t <= 75.0:
            ai = ATTACK.index(j); ts = 70.2 + 0.05 * ai
            A = (Mh2 @ ATK_OFF[ai]) if on_h else loc
            if t < ts: pass
            elif t < 70.9: p = loc.lerp(A, ss((t - ts) / (70.9 - ts))); M = mat(p, bee_q(A - loc if (A - loc).length > 1e-3 else rad, n))
            elif t < 72.7: M = mat(A + n * 0.08 * math.sin(t * 40 + ai), bee_q(Mh2.to_3x3() @ Vector((0, 1, 0)), n))
            elif t < 73.4:
                k = ss((t - 72.7) / 0.7); M = mat(A + ATK_DIR[ai] * 3.2 * k, bee_q(rad, n)) @ Matrix.Rotation(k * 5, 4, 'Y')
            else:
                k = ss((t - 73.4) / 1.4); Aa = A + ATK_DIR[ai] * 3.2; M = mat(Aa.lerp(loc, k), bee_q(loc - Aa, n))
        if t >= back_t:
            k = ss((t - back_t) / 0.6); M = mat(M.translation.lerp(D - dn * 2 + Vector((0, 0, -0.8)), k), M.to_quaternion())
            if k >= 0.98: o.hide_render = True; continue
        setm(o, M)
    for j, o in enumerate(CP):
        e = 89.5 + 4.8 * j / NCP; back_t = 122.4 + 2.2 * j / NCP
        if t < e or t > back_t + 0.6: o.hide_render = True; continue
        loc, n, rad = CP_F[j]
        if CP_S[j] is not None and t >= 97.7: k = ramp(t, 97.7, 98.6); loc = loc.lerp(CP_S[j][0], k)
        p_in = D - dn * 1.5 + Vector((0, 0, -0.8)); p = p_in.lerp(loc, ramp(t, e, e + 0.8))
        if t >= back_t: p = p.lerp(p_in, ramp(t, back_t, back_t + 0.6))
        if t >= back_t + 0.58: o.hide_render = True; continue
        setm(o, mat(p, bee_q(rad, n)))
    # guard that loses her head
    hb2 = 70.4 <= t <= 77.0
    hide_rig(HB2, hb2)
    if hb2:
        top, ntop = barkpt(9.0, 32.8); M0 = mat(top, quat(-FL, ntop)); st = D - dn * 0.5 + Vector((0, 0, -0.8))
        if t < 71.6: M = mat(st.lerp(top, ss((t - 70.4) / 1.2)), quat(top - st, FL).slerp(quat(-FL, ntop), ss((t - 70.4) / 1.2)))
        elif t < 74.8: M = M0
        else:
            dtt = t - 74.8; M = Matrix.Translation(ntop * 2.0 * dtt + Vector((0, 0, -300 * dtt * dtt))) @ M0 @ Matrix.Rotation(dtt * 7, 4, 'Y')
        set_rig(HB2, HB2P, HB2_P0, M, 0, 0, t)
        if t >= 74.8:
            bpy.context.view_layer.update(); hm = (M0 @ HB2_P0['head']); dtt = t - 74.8
            hpos = (Mh2 @ Vector((0, 2.5, 0.5))) if (on_h and dtt < 0.35) else None
            if hpos is None:
                base = (Mh2 @ Vector((0, 2.5, 0.5))) if on_h else hm.translation; d2 = max(0.0, dtt - 0.35)
                hpos = base + Vector((0, 0, -300 * d2 * d2)) + N_LAND * 1.5 * d2
            HB2P['head'].matrix_world = mat(hpos, hm.to_quaternion() @ Quaternion((1, 0, 0), dtt * 9))
    # ball bees (x-ray: the half facing the camera fades away while she is inside)
    xr = ramp(t, 103.2, 103.6) * (1 - ramp(t, 107.0, 107.4))
    cp_ = cam_at(t)[0]; inball = (cp_ - B).length < 6.0
    for j, o in enumerate(BB):
        if t < 99.0 or t > 124.5: o.hide_render = True; continue
        wl, wn = BB_W[j]; sp_, sn = BB_S[j]; t0 = BB_T[j]
        jit = Vector()
        if 103.7 <= t <= 120.7:
            jit = Vector((math.sin(t * 3.1), math.cos(t * 2.7), math.sin(t * 2.2))) * 0.12
            if 104.3 <= t <= 106.6: jit += Vector((0, 0.2, 0.15)) * math.sin(t * 31)
        ballp = B + jit + sp_; Mb = mat(ballp, bee_q(Vector((0, 0, 1)) - sn * sn.z if abs(sn.z) < 0.95 else Vector((1, 0, 0)), sn))
        Mw = mat(wl, bee_q(Vector((rr.random() if False else math.cos(BB_SPIN[j]), math.sin(BB_SPIN[j]), 0.3)), wn))
        coll = 'BEE'
        if t < t0: M = Mw
        elif t < t0 + 0.6:
            k = ss((t - t0) / 0.6); pp = wl.lerp(ballp, k) + (B - wl).normalized().cross(Vector((0, 0, 1))) * 0.0 + Vector((0, -1.5, 1.5)) * math.sin(math.pi * k)
            M = mat(pp, Mw.to_quaternion().slerp(Mb.to_quaternion(), k)); coll = 'BEEB' if k > 0.6 else 'BEE'
        elif t < 120.7:
            M = Mb; coll = 'BEEB'
            if 107.3 <= t <= 112.8: fi = int(t * FPS); M = Matrix.Translation(Vector((((fi + j) % 2) * 0.06 - 0.03, 0, (fi % 2) * 0.06 - 0.03))) @ M
            if t >= BB_HT[j]: coll = 'BEEBH'
        else:
            k = ss((t - 120.7 - 0.0015 * (j % 200)) / 1.3); out_ = ballp + sn * 5.0
            pp = herm2(k, ballp, wl, sn * 9, Vector((0, 0, -2)))
            M = mat(pp, Mb.to_quaternion().slerp(Mw.to_quaternion(), k)); coll = 'BEEB' if k < 0.5 else 'BEE'
            if t < 121.3 and t >= BB_HT[j]: coll = 'BEEBH'
        if t > 122.6:   # walk back into the tunnel with the outside guards? no: they stay on the wall
            pass
        if (M.translation - cp_).length < 1.15: o.hide_render = True; continue   # camera passing through / inside the ball
        if xr > 0.5 and t0 + 0.6 <= t < 120.7 and coll in ('BEEB', 'BEEBH'):   # see-through ball: she is visible inside
            if j >= 560: o.hide_render = True; continue                            # inner shell off, outer shell ghosted
            coll = coll + 'G'
        if o.instance_collection.name != coll: o.instance_collection = bpy.data.collections[coll]
        setm(o, M)
    # raiding party
    for j, o in enumerate(GH):
        if not (GH_E[j] <= t <= 126.2 + GH_LAG[j] * 0.3): o.hide_render = True; continue
        tl = t - GH_LAG[j]; g = g_center(tl); gv = g_center(tl + 0.05) - g
        emk = ramp(t, GH_E[j], GH_E[j] + 0.7); bk = ramp(t, 125.0 + GH_LAG[j] * 0.3, 125.9 + GH_LAG[j] * 0.3)
        hov = 95.5 <= tl <= 122.4
        f = (-dn + dt * 0.25 * math.sin(j)) if hov else (gv if gv.length > 1e-3 else -dn)
        if 122.4 <= tl <= 123.2: f = (-dn).lerp(gv.normalized() if gv.length > 1e-3 else dn, ss((tl - 122.4) / 0.8))
        p = HOLE_IN.lerp(g + GH_O[j] * 0.6 + Vector((0, 0, 0.5 * math.sin(t * 6 + j))), emk)
        p = p.lerp(HOLE_IN, bk)
        if bk > 0.97: o.hide_render = True; continue
        setm(o, mat(p, quat(f, FL)))
    # glows + mark
    a = ramp(t, 31.2, 32.3) * (1 - ramp(t, 34.0, 34.6)) * (0.65 + 0.06 * math.sin(t * 9))
    HEATG.active_material.node_tree.nodes['A'].outputs[0].default_value = a; HEATG.hide_render = a < 0.005
    HEATG.matrix_world = mat(Vector((-1.5, yr - 0.9, BZ + 2.5)), quat(FL, CN), (9.0, 10.4, 0.001))
    a = ramp(t, 109.8, 112.5) * (1 - ramp(t, 120.7, 121.3)) * (0.55 + 0.06 * math.sin(t * 11))
    BALLG.active_material.node_tree.nodes['A'].outputs[0].default_value = a; BALLG.hide_render = a < 0.005 or (cam_at(t)[0] - B).length < 7.0
    BALL_L.hide_render = not (106.8 <= t <= 118.6); BALL_L.data.energy = 6.0 + 14.0 * ramp(t, 109.8, 112.5)
    cp_ = cam.matrix_world.translation; BALLG.matrix_world = mat(B + (cp_ - B).normalized() * 0.5, quat(FL, (cp_ - B)), (8.5, 8.5, 0.001))
    a = 0.0
    MARKG.active_material.node_tree.nodes['A'].outputs[0].default_value = a; MARKG.hide_render = a < 0.005
    MARKG.matrix_world = mat(M_MARK + N_MARK * 0.3, quat(FL, N_MARK), (2.6, 3.6, 0.001))
    # camera + ink + overlay
    p, tg, ln = cam_at(t); cam.location = p; tgt.location = tg; cam.data.lens = ln
    cut = use_cut(t, p, tg); trunk.hide_render = not cut; TRUNK_FULL.hide_render = cut
    if HEARTW: HEARTW.hide_render = not cut
    bpy.context.view_layer.update()
    hbchars.ink_px(cam, PX, tg)
    overlay(t)

# ------------------------------------------------------------------ camera safety check (never inside wood / under ground)
def cam_bad(p):
    rxy = math.hypot(p.x, p.y)
    if p.z < 1 and p.y > -1: return 'ground'
    if rxy < TR + 3 and p.z > -6 and not (abs(p.x) < hbset.WIN - 1 and p.y < -0.5): return 'wood'
    return None
bad = []
for f in range(0, NF + 1, 3):
    p, _, _ = cam_at(f / FPS); w = cam_bad(p)
    if w: bad.append((round(f / FPS, 2), w, tuple(round(x, 1) for x in p)))
print('CAMCHECK', len(bad), bad[:20], flush=True)
write_overlay(); print('OVERLAY written', flush=True)
write_hvis()
if OPT.get('dbg'):
    for tt in [float(x) for x in OPT['dbg'].split(',')]:
        p_, g_, _ = cam_at(tt); print('DBG', tt, tuple(round(v, 1) for v in p_), tuple(round(v, 1) for v in g_), use_cut(tt, p_, g_), flush=True)
if OPT.get('dbg2'):
    for tt in [float(x) for x in OPT['dbg2'].split(',')]:
        update(tt); bpy.context.view_layer.update(); cp = cam.matrix_world.translation; fw = -(cam.matrix_world.to_3x3() @ Vector((0, 0, 1)))
        on, M, _, _ = hh_state(tt); hc = M @ Vector((0, -0.4, 0.9)) if on else None
        vis = [(round((o.matrix_world.translation - cp).length, 2), round(fw.dot((o.matrix_world.translation - cp).normalized()), 2)) for o in BB if not o.hide_render]
        front = sorted([v for v in vis if v[1] > 0.8])[:6]
        print('DBG2', tt, 'cam', tuple(round(x, 2) for x in cp), 'B', tuple(round(x, 2) for x in B), 'hornet', hc and tuple(round(x, 2) for x in hc), 'hh_on', on,
              'cam-B', round((cp - B).length, 2), 'aim.hornet', hc and round(fw.dot((hc - cp).normalized()), 2), 'nbees', len(vis), 'front', front, flush=True)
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
