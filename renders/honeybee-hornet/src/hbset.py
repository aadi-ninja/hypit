# Japanese honeybee set: ONE cutaway diorama like the beaver / trapdoor sets.
# A big old broadleaf trunk (grey-brown ridged bark, moss round the knothole, aadi ref 14) in a Japanese forest.
# The front half is cut away (pale sapwood face, dark rotten cavity), showing the hollow (refs 03-05):
#   knothole door low on the left side (z ~28), the cavity rises far above it, and the combs hang from its ceiling:
#   capped honey at the top, a pollen band, capped brood (tan) + open cells with white larvae in the middle, empty cells
#   at the bottom edge (refs 07-08). Scale: 1 unit = 1 cm. Ground z 0. Camera looks from -y.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (R + '/library', R + '/beaver-v3/src', R + '/trapdoor-spider/src', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import common, trees, sky
from lib3 import toon, outline, srgb, MATS
import tdset
from hbchars import gloss_toon

WIN = 23.0                      # half-width of the cutaway window
TR = 40.0                       # trunk radius
CAV = dict(z0=17.0, z1=130.0, r=17.0, yc=3.0)
DOOR = dict(z=28.0, ang=170.0, ry=2.3, rz=3.3)   # knothole on the -x side
COMB = dict(yc=6.5, top=127.0, W=27.0, H=52.0, d=0.48, depth=0.55)
BARK = '#6e5d4c'; BARK_DK = '#4d4034'; SAP = '#dcb886'; ROT = '#4a2f1e'; MOSS = ['#4a8a34', '#5a9c3e', '#3d7a2e']
H = {}

def _bm_obj(name, bm, mats, smooth=True, coll=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o

def trunk_solid():
    """ridged bark cylinder with a root flare (closed), z -5 .. 520"""
    bm = bmesh.new(); nu = 128; zs = [-5, 0, 3, 7, 12, 18, 26] + [30 + 10 * i for i in range(50)]
    rings = []
    for z in zs:
        flare = 1.0 + 0.35 * math.exp(-max(z, 0) / 9.0)
        ring = []
        for k in range(nu):
            a = 2 * math.pi * k / nu
            rid = 0.9 * abs(math.sin(a * 21 + 0.6 * noise.noise(Vector((math.cos(a), math.sin(a), z * 0.02)))))
            n = noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * 0.015)))
            r = TR * flare + rid + 1.2 * n
            if z < 26: r += 4.5 * max(0, math.sin(a * 4 + 0.8)) ** 3 * math.exp(-max(z, 0) / 8)   # root buttresses
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(nu): bm.faces.new((rings[i][k], rings[i][(k + 1) % nu], rings[i + 1][(k + 1) % nu], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    return _bm_obj('trunk', bm, [toon('bark', BARK)])

def cavity_solid():
    bm = bmesh.new(); nu = 48; nv = 40; z0, z1, r0, yc = CAV['z0'], CAV['z1'], CAV['r'], CAV['yc']
    tip0 = bm.verts.new((0, yc, z0)); tip1 = bm.verts.new((0, yc, z1)); rings = []
    for i in range(1, nv):
        t = i / nv; z = z0 + (z1 - z0) * t
        endk = min(1.0, (z - z0) / 9.0, (z1 - z) / 13.0); env = math.sqrt(max(0.0, 1 - (1 - endk) ** 2))
        ring = []
        for k in range(nu):
            a = 2 * math.pi * k / nu
            r = r0 * env * (1 + 0.08 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, z * 0.05))))
            ring.append(bm.verts.new((r * math.cos(a) * 1.05, yc + r * math.sin(a), z)))
        rings.append(ring)
    for k in range(nu):
        bm.faces.new((tip0, rings[0][(k + 1) % nu], rings[0][k])); bm.faces.new((tip1, rings[-1][k], rings[-1][(k + 1) % nu]))
    for i in range(len(rings) - 1):
        for k in range(nu): bm.faces.new((rings[i][k], rings[i][(k + 1) % nu], rings[i + 1][(k + 1) % nu], rings[i + 1][k]))
    return _bm_obj('cavity', bm, [toon('rot', ROT)])

def door_pos(out=0.0):
    a = math.radians(DOOR['ang']); return Vector(((TR + out) * math.cos(a), (TR + out) * math.sin(a), DOOR['z']))
def door_shape(a):
    """unit outline of the knothole (cos, sin) made natural with DOOR['irr']: tall pear (wider at the top, ref 14) + lumps"""
    k = DOOR.get('irr', 0.0); c, s_ = math.cos(a), math.sin(a)
    w = 1 + k * (0.16 * s_ + 0.07 * math.sin(3 * a + 0.8) + 0.05 * math.cos(5 * a + 0.3))
    return c * w, s_ * (1 + k * 0.05 * math.sin(2 * a + 1.1))
def door_solid():
    """knothole tunnel from outside (back-left of the trunk) into the hollow; oval, slightly rising inward"""
    bm = bmesh.new(); nu = 40; rings = []
    p0 = door_pos(9); p1 = Vector((0, CAV['yc'], DOOR['z'] + 1.5)); d = (p1 - p0).normalized(); s = d.cross(Vector((0, 0, 1))).normalized()
    for i in range(9):
        t = i / 8; c = p0 + (p1 - p0) * t
        ry, rz = DOOR['ry'] * (1.25 - 0.25 * t), DOOR['rz'] * (1.2 - 0.2 * t)
        rings.append([bm.verts.new(c + s * (ry * door_shape(a)[0]) + Vector((0, 0, rz * door_shape(a)[1]))) for a in [2 * math.pi * k / nu for k in range(nu)]])
    for i in range(len(rings) - 1):
        for k in range(nu): bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][(k + 1) % nu], rings[i][(k + 1) % nu]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    return _bm_obj('door', bm, [toon('rot', ROT)])

def boolean(o, cutter, op='DIFFERENCE'):
    m = o.modifiers.new('b', 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'
    try: m.material_mode = 'TRANSFER'
    except Exception: pass
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier='b'); o.select_set(False)
    cutter.hide_render = True; cutter.hide_viewport = True

def cutbox():
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * 2 * WIN, (v.co.y - 0.5) * 200, v.co.z * 1400 + 200))   # front window over the hollow only: bark stays round on both sides
    return _bm_obj('cutbox', bm, [toon('sap', SAP)], smooth=False)

# ------------------------------------------------------------------ comb
def comb(name, yc, top, W, H, d, depth, seed=0, content=True, larva_mesh=None):
    """hex-cell comb hanging from the ceiling, facing -y. Returns (comb_obj, list of open brood cell centres)"""
    rr = random.Random(seed)
    M = [toon('wax', '#f1d98e'), toon('cap_honey', '#f7e9b0'), gloss_toon('honey', '#d98c22', hi='#fff2c0', hi_k=0.55, cut=0.7, eye=True),
         toon('cap_brood', '#b9843f'), toon('cell_empty', '#b98f42'), toon('pollen_o', '#e6a21e'), toon('pollen_r', '#cf5f2a'),
         toon('pollen_y', '#d9c43a'), toon('wax_edge', '#f3dfa0')]
    ro = d / math.sqrt(3); ri = ro - 0.045
    def inside(x, z):                 # U-shaped comb outline, z measured down from the top
        dz = top - z
        if dz < 0 or dz > H: return False
        hw = W / 2; rnd = H - hw
        if dz <= rnd: return abs(x) <= hw * (1 - 0.06 * (dz / rnd))
        return (x / (hw * 0.94)) ** 2 + ((dz - rnd) / hw) ** 2 <= 1
    bm = bmesh.new(); opens = []
    yr = yc - depth
    hx = [(math.cos(math.radians(90 + 60 * k)), math.sin(math.radians(90 + 60 * k))) for k in range(6)]
    nrow = int(H / (d * 0.866)) + 2; ncol = int(W / d) + 2
    bz = top - H * 0.52
    for j in range(nrow):
        z = top - 0.3 - j * d * 0.866
        for i in range(-ncol // 2, ncol // 2 + 1):
            x = i * d + (d / 2 if j % 2 else 0)
            if not inside(x, z) or not inside(x, z + ro) or not inside(x, z - ro): continue
            dz = (top - z) / H
            # what is in the cell
            eb = (x / (W * 0.40)) ** 2 + ((z - bz) / (H * 0.30)) ** 2
            j_n = 0.04 * noise.noise(Vector((x * 0.3, z * 0.3, seed)))
            if dz < 0.24 + j_n: kind = 'honey_cap' if (dz < 0.19 + j_n or rr.random() < 0.5) else 'honey'
            elif eb < 1.0 + j_n * 4:
                q = rr.random(); kind = 'brood' if q < 0.83 else ('larva' if q < 0.95 else 'empty')
            elif dz < 0.36 + j_n and rr.random() < 0.55: kind = rr.choice(['pol_o', 'pol_o', 'pol_r', 'pol_y'])
            elif dz < 0.30: kind = 'honey'
            else: kind = 'empty' if rr.random() < 0.85 else rr.choice(['pol_o', 'pol_y'])
            if not content: kind = 'empty'
            outer = [bm.verts.new((x + ro * c, yr, z + ro * s)) for c, s in hx]
            inner = [bm.verts.new((x + ri * c, yr, z + ri * s)) for c, s in hx]
            cd = {'honey_cap': 0.03, 'brood': 0.0, 'honey': 0.22, 'larva': 0.32, 'empty': 0.42, 'pol_o': 0.30, 'pol_r': 0.30, 'pol_y': 0.30}[kind]
            dome = {'brood': -0.06, 'honey_cap': 0.0}.get(kind, 0.0)
            back = [bm.verts.new((x + ri * c, yr + cd, z + ri * s)) for c, s in hx]
            for k in range(6):
                f = bm.faces.new((outer[k], outer[(k + 1) % 6], inner[(k + 1) % 6], inner[k])); f.material_index = 0
                if cd > 0.001:
                    f = bm.faces.new((inner[k], inner[(k + 1) % 6], back[(k + 1) % 6], back[k])); f.material_index = 0
            mi = {'honey_cap': 1, 'honey': 2, 'brood': 3, 'larva': 4, 'empty': 4, 'pol_o': 5, 'pol_r': 6, 'pol_y': 7}[kind]
            if dome:
                c = bm.verts.new((x, yr + cd + dome, z))
                for k in range(6):
                    f = bm.faces.new((back[k], back[(k + 1) % 6], c)); f.material_index = mi
            else:
                f = bm.faces.new(back); f.material_index = mi
            if kind == 'larva': opens.append(Vector((x, yr + cd - 0.02, z)))
    cells = _bm_obj(name + '_cells', bm, M, smooth=False)
    # wax sheet behind the cells (+ a thin margin round the edge) with the ink outline
    bm = bmesh.new(); pts = []
    hw = W / 2 + 0.35; rnd = H - W / 2
    for k in range(13): pts.append((-hw + 2 * hw * k / 12, top + 0.6))
    for k in range(25):
        a = math.pi * k / 24; pts.append((hw * 0.94 * math.cos(a), top - rnd - (hw) * math.sin(a) - 0.2))
    pts = pts[:13] + [(hw * (1 - 0.06), top - rnd)] + pts[13:] + [(-hw * (1 - 0.06), top - rnd)]
    pts = [(hw, top + 0.6), (hw * 0.94, top - rnd)] + [(hw * 0.94 * math.cos(math.pi * k / 24), top - rnd - (W / 2 + 0.35) * math.sin(math.pi * k / 24)) for k in range(1, 24)] + \
          [(-hw * 0.94, top - rnd), (-hw, top + 0.6)]
    front = [bm.verts.new((x, yc - 0.05, z)) for x, z in pts]; backv = [bm.verts.new((x, yc + depth, z)) for x, z in pts]
    bm.faces.new(front); bm.faces.new(list(reversed(backv)))
    n = len(pts)
    for k in range(n): bm.faces.new((front[k], backv[k], backv[(k + 1) % n], front[(k + 1) % n]))
    sheet = _bm_obj(name + '_sheet', bm, [M[8]], smooth=False); outline(sheet, 0.08)
    # attachment: wax foot along the ceiling
    return cells, sheet, opens

def moss(loc, normal, size, seed=0):
    rr = random.Random(seed); n = Vector(normal).normalized(); objs = []
    for i in range(36):
        off = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1.4, 1.4))) * size * 0.8; off -= n * off.dot(n)
        s = size * rr.uniform(0.08, 0.16)
        o = common.prim('ico_sphere', 'moss', Vector(loc) + off - n * 0.3, (s, s, s * 0.22), toon('moss%d' % (i % 3), MOSS[i % 3]), subdivisions=3)
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler(); common.disp(o, s * 0.3, s * 0.3); outline(o, 0.12); o['inkk'] = 0.5; objs.append(o)
    return objs

def heartwood_band(w=2.6):
    """dark heartwood ring round the hollow on the cut face (rotten wood edge), as a thin decal at y -0.06"""
    z0, z1, r0, yc = CAV['z0'], CAV['z1'], CAV['r'], CAV['yc']; inner = []; outer = []
    zs = [z0 + (z1 - z0) * i / 80 for i in range(81)]
    for z in zs:
        endk = min(1.0, (z - z0) / 9.0, (z1 - z) / 13.0); env = math.sqrt(max(0.0, 1 - (1 - endk) ** 2))
        r = r0 * env; hx = math.sqrt(max(0.0, r * r - yc * yc)) * 1.05
        inner.append((hx, z)); outer.append((hx + w, z))
    bm = bmesh.new()
    for sx in (-1, 1):
        I = [bm.verts.new((sx * x, -0.07, z)) for x, z in inner]; O = [bm.verts.new((sx * x, -0.07, z)) for x, z in outer]
        for i in range(len(I) - 1): bm.faces.new((I[i], I[i + 1], O[i + 1], O[i]))
    for z, sgn in ((z0 - w * 0.6, 0), (z1 + w, 1)):
        pass
    o = _bm_obj('heartwood', bm, [toon('heart', '#9b6a3e')], smooth=False)
    # caps above and below the hollow
    return o

def build(coll=None):
    sky.build('world', state='day')
    # ground: forest floor with leaf litter, moss and ferns
    g = common.box('floor', -3000, 3000, -1500, 4000, -2, 0.0, [toon('floor', '#6d8a3c')])
    rr = random.Random(5)
    litter = [toon('leafA', '#a8743a'), toon('leafB', '#8b5a2b'), toon('leafC', '#c08a3e'), toon('mossG', '#5e9e40')]
    for i in range(420):
        x = rr.uniform(-200, 200); y = rr.uniform(-170, 260)
        if x * x + y * y < (TR * 1.4) ** 2: continue
        s = rr.uniform(1.8, 3.6)
        o = common.prim('cylinder', 'leaf', (x, y, 0.15), (s, s * 0.55, 0.12), litter[i % 4], vertices=8)
        o.rotation_euler = (0, 0, rr.uniform(0, 6.3))
    for i, (x, y, s) in enumerate([(-85, -35, 34), (80, -45, 30), (-130, 50, 44), (125, 40, 46), (-40, 90, 40), (40, 110, 42),
                                    (-170, 120, 52), (170, 110, 50), (0, 180, 46), (-95, -95, 24), (92, -98, 22)]):
        tdset.fern((x, y, 0), size=s, n=8, seed=i, color=['#3f9a3a', '#4aa442', '#378a34'][i % 3])
    for o in bpy.context.scene.objects:
        if o.name.startswith('fern'): o['inkk'] = 0.3
    # the tree
    t = trunk_solid(); cav = cavity_solid(); dr = door_solid(); cb = cutbox()
    boolean(t, cav); boolean(t, dr); boolean(t, cb)
    outline(t, 0.5); H['trunk'] = t
    heartwood_band()
    # moss round the knothole and up the bark (ref 14)
    for i, (z, a, s) in enumerate([(DOOR['z'] + 5, 182, 4.5), (DOOR['z'] - 5, 178, 4), (DOOR['z'] + 9, 170, 5), (60, 160, 7), (80, 175, 6),
                                    (95, 150, 8), (10, 190, 8), (14, 150, 7), (120, 165, 7), (40, 140, 6)]):
        aa = math.radians(a); n = (math.cos(aa), math.sin(aa), 0)
        if math.sin(aa) < 0.05 or z > 16: continue
        if abs(z - DOOR['z']) < 12: z = DOOR['z'] + (6.5 if z > DOOR['z'] else -6); a = DOOR['ang'] + (a - 180) * 0.5; aa = math.radians(a); n = (math.cos(aa), math.sin(aa), 0)
        moss((TR * 1.02 * math.cos(aa), TR * 1.02 * math.sin(aa) + 0.0, z), n, s, seed=i)
    # combs: a back comb (peeks out at the sides) + the hero comb
    c2 = comb('comb_back', COMB['yc'] + 3.2, COMB['top'] + 1.0, COMB['W'] + 1.6, COMB['H'] + 3, COMB['d'], COMB['depth'], seed=3, content=False)
    c1 = comb('comb', COMB['yc'], COMB['top'], COMB['W'], COMB['H'], COMB['d'], COMB['depth'], seed=1)
    H['comb'] = c1; H['opens'] = c1[2]
    # forest behind: trunks + canopies (Japanese beech/oak woods), all well behind the tree
    rr = random.Random(9)
    for i in range(34):
        x = rr.uniform(-1400, 1400); y = rr.uniform(350, 2400)
        if abs(x) < 120 and y < 900: continue
        h = rr.uniform(380, 650)
        trees.build('deciduous', loc=(x, y, 0), height=h, radius=h * 0.42, leaf=rr.choice(['#5fae4c', '#6dbb52', '#4f9e45']), trunk='#7a6a5a', seed=i)
    for i in range(10):
        x = rr.uniform(-900, 900); y = rr.uniform(300, 700)
        trees.build('bush', loc=(x, y, 0), radius=rr.uniform(60, 110), leaf=rr.choice(['#4f9e45', '#5aa84a']), seed=40 + i)
    return H

def night(on=True):
    sc = bpy.context.scene
    sky.STATES['night'] = ('#34507f', '#1c2b55', 0.0); sky.set_state('night' if on else 'day')
    sc.use_nodes = True; nt = sc.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    rl = nt.nodes.new('CompositorNodeRLayers'); comp = nt.nodes.new('CompositorNodeComposite')
    if on:
        cb = nt.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'OFFSET_POWER_SLOPE'
        cb.slope = (0.55, 0.68, 1.0); cb.offset = (0.0, 0.01, 0.045)
        nt.links.new(rl.outputs[0], cb.inputs[1]); nt.links.new(cb.outputs[0], comp.inputs[0])
    else:
        nt.links.new(rl.outputs[0], comp.inputs[0])
