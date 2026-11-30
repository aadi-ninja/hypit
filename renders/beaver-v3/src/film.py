# Beaver v3 FINAL: full animated film, 60 fps, built from the gate-4 storyboard with aadi's 8 fixes.
# Build (on the PC):  D:\renders\blender\blender.exe -b -P film.py      -> ../final/film.blend + ../final/shots.json
import bpy, sys, os, math, random, json, bmesh
SRC = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
KIT = os.path.normpath(os.path.join(SRC, '..', 'final')).replace('\\', '/'); os.makedirs(KIT, exist_ok=True)
sys.path.insert(0, SRC)
from lib3 import *
from mathutils import Vector, Matrix, Euler, noise
from bpy_extras.object_utils import world_to_camera_view
FPS = 60
QUICK = '--quick' in sys.argv          # quick build for still checks (fewer frames keyed)

# ---------------- environment (Gate 3 proportions: wide river, low banks) ----------------
envsrc = open(SRC + '/env.py').read().split('def build_set')[0].replace('/tmp/claude-0/v3', SRC)
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(envsrc)
import time; T0 = time.time()
def LOG(*a): print('FILM %6.1fs' % (time.time() - T0), *a, flush=True)
def prim(kind, name, loc, scale, mat, rot=(0, 0, 0), **kw):
    """fast primitive (bmesh, no bpy.ops scene updates): same defaults as bpy.ops.mesh.primitive_*_add"""
    if kind == 'torus':
        getattr(bpy.ops.mesh, 'primitive_torus_add')(location=loc, rotation=rot, **kw)
        o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(mat); return o
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    if kind == 'cylinder': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=kw.get('vertices', 32), radius1=1, radius2=1, depth=2)
    elif kind == 'cone': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=kw.get('vertices', 32), radius1=1, radius2=0, depth=2)
    elif kind == 'ico_sphere': bmesh.ops.create_icosphere(bm, subdivisions=kw.get('subdivisions', 2), radius=1)
    elif kind == 'uv_sphere': bmesh.ops.create_uvsphere(bm, u_segments=kw.get('segments', 32), v_segments=kw.get('ring_count', 16), radius=1)
    elif kind == 'cube': bmesh.ops.create_cube(bm, size=2)
    elif kind == 'plane':
        vs = [bm.verts.new(c) for c in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]; bm.faces.new(vs)
    bm.to_mesh(me); bm.free()
    if kind in ('uv_sphere', 'cylinder', 'cone', 'ico_sphere'):
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale; me.materials.append(mat); return o
X0, X1, Y0, Y1 = -12.0, 12.0, -1.4, 12.0
BANK_X, RB = -0.45, 1.15
TOP, RTOP, BED, BOT = 0.18, 0.08, -1.15, -8.0
L0, L1 = -0.80, -0.36                    # knee-deep stream; pond after the dam (close under the bank top)
YC = Y0 + 0.25
DAMY0, DAMY1 = 0.7, 1.1
PAL.update({'grass': '#9fd16b', 'soil': '#c08b62', 'soil2': '#a5734f', 'clay': '#d8ab7e'})
sc = scene_setup(res=(1080, 1920), samples=16, sky='#cdeeff'); sc.render.fps = FPS
random.seed(7)

def toon_base(name, make_base):
    """same cel shader as lib3.toon (look A, 'hue' mode) but with a computed base colour"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); base = make_base(nt)
    d = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); bw = N.new('ShaderNodeRGBToBW')
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.4
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements; e[0].position = 0.33; e[1].position = 0.35; e[0].color = (0, 0, 0, 1); e[1].color = (1, 1, 1, 1)
    L.new(d.outputs[0], s2r.inputs[0]); L.new(s2r.outputs[0], bw.inputs[0]); L.new(bw.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], ramp.inputs[0])
    sq = N.new('ShaderNodeMix'); sq.data_type = 'RGBA'; sq.blend_type = 'MULTIPLY'; sq.inputs['Factor'].default_value = SHADE['mul']
    L.new(base, sq.inputs[6]); L.new(base, sq.inputs[7])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    dk.inputs[7].default_value = (SHADE['dark'],) * 3 + (1,); L.new(sq.outputs[2], dk.inputs[6])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    L.new(ramp.outputs[0], mx.inputs['Factor']); L.new(dk.outputs[2], mx.inputs[6]); L.new(base, mx.inputs[7]); L.new(mx.outputs[2], em.inputs[0])
    L.new(em.outputs[0], out.inputs[0]); MATS[name] = m; return m
def bands_mat(name, bands, z0=BOT, z1=TOP + 0.02):
    """soil strata as z bands on one object (no stacked plates -> no seams or stray lines at the cutaway)"""
    def mk(nt):
        N = nt.nodes; g = N.new('ShaderNodeNewGeometry'); sx = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1
        r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'
        while len(cr.elements) < len(bands): cr.elements.new(0.5)
        for el, (z, col) in zip(cr.elements, bands):
            el.position = max(0.0, min(1.0, (z - z0) / (z1 - z0))); el.color = (*srgb(col), 1)
        nt.links.new(g.outputs['Position'], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0])
        return r.outputs[0]
    return toon_base(name, mk)
SOILB = bands_mat('soilbands', [(BOT, '#9a6745'), (-3.2, '#a5734f'), (-2.9, '#b07a55'), (-1.95, '#a5734f'), (-1.82, '#c08b62'), (-1.30, '#d8ab7e'),
                                (-1.22, '#c08b62'), (-0.66, '#d8ab7e'), (-0.60, '#c08b62'), (-0.16, '#a5734f'), (-0.08, '#c08b62'), (TOP - 0.045, '#9fd16b')])
SOILR = bands_mat('soilbandsR', [(BOT, '#9a6745'), (-3.2, '#a5734f'), (-2.9, '#b07a55'), (-1.95, '#a5734f'), (-1.82, '#c08b62'), (-1.30, '#d8ab7e'),
                                (-1.22, '#c08b62'), (-0.66, '#d8ab7e'), (-0.60, '#c08b62'), (-0.16, '#a5734f'), (-0.08, '#c08b62'), (RTOP - 0.045, '#9fd16b')], z1=RTOP + 0.02)
BEDB = bands_mat('bedbands', [(BOT, '#9a6745'), (-3.2, '#a5734f'), (-2.9, '#b07a55'), (-1.95, '#a5734f'), (-1.82, '#c08b62'), (-1.30, '#d8ab7e'), (BED - 0.05, '#b9965f')])
BUR = toon('burrow', '#5e3a22'); MUD = toon('mud', '#6a4128'); CHIP = toon('chip', '#efc98c')
BARK = toon('bark', '#7a4a2a'); STICK = toon('stick', '#8a5a32'); FRESH = toon('fresh', '#9bbf5a')
GHOST = bpy.data.materials.new('ghost'); GHOST.use_nodes = True
for x in list(GHOST.node_tree.nodes): GHOST.node_tree.nodes.remove(x)
_o = GHOST.node_tree.nodes.new('ShaderNodeOutputMaterial'); _t = GHOST.node_tree.nodes.new('ShaderNodeBsdfTransparent'); GHOST.node_tree.links.new(_t.outputs[0], _o.inputs[0])
GHOST.surface_render_method = 'DITHERED'

def mbox(name, x0, x1, y0, y1, z0, z1, mats):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    return o
def ink_shell(src, w=0.006):
    """un-cut copy of a block that only draws its outer ink line (the cut block itself has no ink -> no boolean line artefacts)"""
    o = mbox(src.name + '_ink', *src['bb'], [GHOST]); outline(o, w); return o

def build_world():
    GR = toon('grass', P('grass', '#86c463'))
    bl = mbox('bankL', X0, BANK_X, Y0, Y1, BOT, TOP, [SOILB, BUR]); bl['bb'] = (X0, BANK_X, Y0, Y1, BOT, TOP)
    br = mbox('bankR', RB, X1, Y0, Y1, BOT, RTOP, [SOILR]); br['bb'] = (RB, X1, Y0, Y1, BOT, RTOP)
    bd = mbox('bed', BANK_X, RB, Y0, Y1, BOT, BED, [BEDB]); bd['bb'] = (BANK_X, RB, Y0, Y1, BOT, BED)
    # far ground so no camera ever sees sky below the horizon
    mbox('deep', -60, 60, -60, Y1, -80, BOT + 0.001, [toon('deepsoil', '#9a6745')])
    mbox('front_floor', -60, 60, -60, Y0 - 0.001, -80, -6.0, [toon('deepsoil', '#9a6745')])
    fg = mbox('farground', -150, 150, Y1 - 0.05, 160, RTOP - 0.6, RTOP - 0.015, [GR])
    FY = Y0 - 0.004
    for i in range(70):   # pebbles on the cut face (removed later where a cavity opens)
        x = random.choice([random.uniform(-5.0, BANK_X - 0.05), random.uniform(RB + 0.05, 5.0)])
        z = random.uniform(-3.0, -0.12)
        s = prim('ico_sphere', 'pebble', (x, FY - 0.003, z), (random.uniform(0.02, 0.05), 0.006, random.uniform(0.015, 0.035)), toon('peb', '#9aa0a8'), subdivisions=1); outline(s, 0.003)
    for i in range(14):   # roots
        x = random.uniform(-4.0, BANK_X - 0.2)
        r = prim('cylinder', 'root', (x, FY - 0.004, TOP - 0.14 - random.uniform(0, 0.12)), (0.006, 0.006, random.uniform(0.05, 0.11)), toon('root', '#6e4426'), vertices=6)
        r.rotation_euler = (0, random.uniform(-0.6, 0.6), 0)
    for i in range(30):
        rock(random.uniform(BANK_X + 0.05, RB - 0.05), random.uniform(Y0 + 0.6, Y1), BED + 0.01, random.uniform(0.02, 0.05))
    for (x, y, h, r, col) in [(-2.3, 1.6, 1.1, 0.42, '#7cc45c'), (-3.6, 2.6, 1.3, 0.48, '#6db552'), (2.0, 2.2, 1.2, 0.45, '#86c96a'), (2.6, 0.7, 0.9, 0.35, '#7cc45c'), (-4.4, 0.6, 1.2, 0.45, '#7cc45c')]:
        blobtree(x, y, TOP if x < 0 else RTOP, h, r, col, trunk='#e8e2d6' if random.random() < 0.5 else '#7a4a2a')
    for (x, y, h) in [(-2.6, 2.7, 1.5), (-0.9, 2.9, 1.3), (2.7, 2.8, 1.6), (1.6, 2.9, 1.2), (-4.0, 1.4, 1.3), (3.6, 1.2, 1.4), (-1.9, 0.9, 1.0)]:
        pine(x, y, TOP if x < 0 else RTOP, h, '#3f8f5a')
    st = prim('cylinder', 'stump', (-1.9, -0.6, TOP + 0.06), (0.06, 0.06, 0.06), toon('trunk', '#7a4a2a'), vertices=12); outline(st, 0.005)
    prim('cone', 'stumptop', (-1.9, -0.6, TOP + 0.14), (0.06, 0.06, 0.03), toon('chew', '#f2c27a'), vertices=12)
    for i in range(14):
        x = random.uniform(-4.5, BANK_X - 0.1) if i % 3 else random.uniform(RB + 0.1, 4.5)
        rock(x, random.uniform(Y0 + 0.1, Y1 - 0.2), (TOP if x < 0 else RTOP) + 0.01, random.uniform(0.04, 0.09))
    for i in range(140):
        x = random.uniform(-4.5, BANK_X - 0.05) if i % 3 else random.uniform(RB + 0.05, 4.5)
        tuft(x, random.uniform(Y0 + 0.05, 3.0), TOP if x < 0 else RTOP, random.choice(['#5aa83f', '#4c9a38']))
    for i in range(30):
        x = random.uniform(-4.5, BANK_X - 0.05) if i % 3 else random.uniform(RB + 0.05, 4.5)
        flower(x, random.uniform(Y0 + 0.1, 3.0), TOP if x < 0 else RTOP, random.choice(['#ffd23f', '#ffffff', '#ff7fa8']))
    for i in range(14):   # cattails on the stream edges
        x = random.choice([BANK_X + 0.04, RB - 0.04]); y = random.uniform(-0.2, 2.6); h = random.uniform(0.7, 1.0)
        prim('cylinder', 'reed', (x, y, BED + h / 2), (0.006, 0.006, h / 2), toon('reed', '#4a9a32'), vertices=5)
        c = prim('cylinder', 'cat', (x, y, BED + h - 0.05), (0.016, 0.016, 0.05), toon('cat', '#6b3f22'), vertices=8); outline(c, 0.003)
    for i in range(110):   # forest on both banks, wide enough for every camera
        side = i % 2; x = random.uniform(-9.0, BANK_X - 0.3) if side == 0 else random.uniform(RB + 0.3, 9.0)
        y = random.uniform(3.2, 10.8) if abs(x) < 4.6 else random.uniform(1.2, 10.8); z = TOP if side == 0 else RTOP
        if random.random() < 0.6: pine(x, y, z, random.uniform(1.0, 1.7), random.choice(['#3f8f5a', '#4a9a63']))
        else: blobtree(x, y, z, random.uniform(0.9, 1.3), random.uniform(0.35, 0.5), random.choice(['#7cc45c', '#6db552']), trunk='#e8e2d6')
    for i in range(140):
        x = random.uniform(-4.5, BANK_X - 0.05) if i % 2 else random.uniform(RB + 0.05, 4.5)
        tuft(x, random.uniform(3.0, 8.9), TOP if x < 0 else RTOP, random.choice(['#5aa83f', '#4c9a38']))
    for i in range(46):   # backdrop forest band
        x = -6.0 + i * 0.27
        if BANK_X - 0.1 < x < RB + 0.1: continue
        pine(x, 10.9 + random.uniform(0, 0.4), RTOP, random.uniform(1.2, 1.9), random.choice(['#5f9f78', '#6aa983', '#58947a']))
    for (x, z, sx, sz, c) in [(-3.6, -0.4, 2.6, 1.5, '#a6d796'), (0.2, -0.5, 2.6, 1.8, '#98cd8a'), (3.8, -0.4, 2.4, 1.6, '#a6d796')]:
        prim('uv_sphere', 'hill', (x, 12.6, z), (sx * 1.6, 0.4, sz * 2.3), toon('hill' + c, c), segments=32, ring_count=16)
    CL = toon('cloud', '#ffffff', emit=True)
    for (cx, cz, sc_) in [(-2.2, 4.1, 1.0), (1.3, 4.6, 1.2), (-0.4, 5.3, 0.8), (3.0, 3.8, 0.7), (-4.2, 4.8, 0.9)]:
        for k in range(5):
            r = sc_ * random.uniform(0.35, 0.55)
            c = prim('ico_sphere', 'cloud', (cx + (k - 2) * 0.38 * sc_, 14.0, cz + random.uniform(-0.1, 0.25) * sc_), (r, r * 0.6, r * 0.8), CL, subdivisions=3); outline(c, 0.02)
    for (x, y, h) in [(BANK_X - 0.1, 11.2, 1.8), (RB + 0.1, 11.3, 1.9), (BANK_X - 0.05, 11.7, 1.6), (RB + 0.05, 11.8, 1.7)]:
        pine(x, y, TOP if x < 0 else RTOP, h, random.choice(['#3f8f5a', '#4a9a63']))
    for i in range(10):
        x = BANK_X - 0.05 + i * (RB - BANK_X + 0.1) / 9; r = random.uniform(0.32, 0.4)
        c = prim('ico_sphere', 'bush', (x, 9.85 + random.uniform(0, 0.2), RTOP - 0.12 + random.uniform(0, 0.1)), (r, r * 0.8, r * 0.85), toon('leaf#5fae4c', random.choice(['#5fae4c', '#6db552'])), subdivisions=3)
        disp(c, 0.08 * r, 0.4 * r); outline(c, 0.008)
    return bl
BANKL = build_world(); LOG('world')

# ---------------- sky: Gate 3 '#cdeeff' with a soft gradient (keyed for night) ----------------
wnt = sc.world.node_tree; WN = wnt.nodes
bg = WN['Background']; tc = WN.new('ShaderNodeTexCoord'); sxz = WN.new('ShaderNodeSeparateXYZ'); mr = WN.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.6
SKY_H = WN.new('ShaderNodeRGB'); SKY_Z = WN.new('ShaderNodeRGB'); mixs = WN.new('ShaderNodeMix'); mixs.data_type = 'RGBA'
wnt.links.new(tc.outputs['Generated'], sxz.inputs[0]); wnt.links.new(sxz.outputs[2], mr.inputs[0]); wnt.links.new(mr.outputs[0], mixs.inputs['Factor'])
wnt.links.new(SKY_H.outputs[0], mixs.inputs[6]); wnt.links.new(SKY_Z.outputs[0], mixs.inputs[7]); wnt.links.new(mixs.outputs[2], bg.inputs[0])
SKY = {'day': ('#cdeeff', '#a9dcfb'), 'night': ('#2c4272', '#18244a')}

# ---------------- burrow: organic, noise-wobbled cavities (2D outline -> prism), baked per dig state ----------------
def nz(a, b, c=0.0): return noise.noise(Vector((a, b, c)))
def capsule(p0, p1, r, seed, roof=0.035, floor=0.008, n=40):
    """wobbly capsule outline from p0 to p1 (x, z)"""
    (x0, z0), (x1, z1) = p0, p1; dx, dz = x1 - x0, z1 - z0; L = math.hypot(dx, dz); tx, tz = dx / L, dz / L
    nx, nz_ = -tz, tx
    pts = []
    def push(cx, cz, ax, az, s):
        up = max(0.0, az); amp = floor + (roof - floor) * up
        rr = r * (1 + 0.08 * nz(s * 3.1, seed)) + amp * nz(s * 9.0, seed, 1.7)
        pts.append((cx + ax * rr, cz + az * rr))
    steps = max(4, int(L / 0.03))
    for i in range(steps + 1):                      # side A (normal +n)
        k = i / steps; push(x0 + dx * k, z0 + dz * k, nx, nz_, k * L)
    for i in range(1, n):                            # end cap
        a = math.pi * i / n; ax = nx * math.cos(a) + tx * math.sin(a); az = nz_ * math.cos(a) + tz * math.sin(a)
        push(x1, z1, ax, az, L + i * 0.01)
    for i in range(steps + 1):                       # side B (normal -n)
        k = 1 - i / steps; push(x0 + dx * k, z0 + dz * k, -nx, -nz_, k * L + 7.0)
    for i in range(1, n):                            # start cap
        a = math.pi * i / n; ax = -nx * math.cos(a) - tx * math.sin(a); az = -nz_ * math.cos(a) - tz * math.sin(a)
        push(x0, z0, ax, az, 20 + i * 0.01)
    return pts
def den(cx, zf, rx, H, b, seed, s=1.0, n=120):
    """domed den: tall rounded roof, shallow bowl floor; s scales it about the floor centre (dig progress)"""
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n; c, sn = math.cos(th), math.sin(th)
        x = cx + rx * s * c * (1 + 0.04 * nz(th * 2, seed))
        if sn >= 0: z = zf + H * s * (sn ** 0.75) * (1 + 0.06 * nz(th * 3, seed, 2.0))
        else: z = zf + b * s * sn
        pts.append((x, z))
    return pts
def prism(name, poly, y0=Y0 - 0.3, y1=Y0 + 0.95, mat=BUR, wob=0.05, seed=0):      # round 4: deeper burrows (room to turn)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    Fv = [bm.verts.new((x, y0, z)) for x, z in poly]
    Bv = [bm.verts.new((x, y1 + wob * nz(x * 3, z * 3, seed), z)) for x, z in poly]
    n = len(poly); f1 = bm.faces.new(Fv); f2 = bm.faces.new(list(reversed(Bv)))
    for i in range(n): bm.faces.new((Fv[i], Fv[(i + 1) % n], Bv[(i + 1) % n], Bv[i]))
    bmesh.ops.triangulate(bm, faces=[f1, f2], ngon_method='EAR_CLIP')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for _ in range(2): me.materials.append(mat)
    for p in me.polygons: p.material_index = 1
    o.hide_render = True; o.display_type = 'WIRE'; return o
# layout (x, z)
T1P = ((-0.36, -0.58), (-1.22, -0.58)); T1R = 0.20
D1 = dict(cx=-1.72, zf=-0.76, rx=0.70, H=0.44, b=0.06)          # round 4: roomier nursery
T2A = ((-1.78, -0.72), (-1.45, -0.99)); T2B = ((-1.45, -0.99), (-0.36, -0.99)); T2R = 0.20
SHP = ((-2.0, -0.56), (-2.56, -0.25)); SHR = 0.20
D2 = dict(cx=-3.00, zf=-0.28, rx=0.68, H=0.36, b=0.04)          # round 4: roomier dry den (beaver + 3 kits without overlaps)
VP = ((-3.13, -0.02), (-3.18, 0.27)); VR = 0.17          # round 4: wide enough to climb through
def seg_part(p0, p1, k):
    return (p0, (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k))
def chain_part(segs, p):
    """segments of a chain cut at fraction p of its total length"""
    Ls = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]; tot = sum(Ls); left = p * tot; out = []
    for (a, b), L in zip(segs, Ls):
        if left <= 0.02: break
        k = min(1.0, left / L); out.append(seg_part(a, b, k)); left -= L * k
    return out
def chain_point(segs, s):
    """point and direction at arc length s along a chain"""
    for a, b in segs:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if s <= L or (a, b) == segs[-1]:
            k = max(0.0, min(1.0, s / L)); return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        s -= L
CUTTERS = {}
def cutter(key, poly, seed):
    if key not in CUTTERS: CUTTERS[key] = prism('cav_' + key, poly, seed=seed)
    return CUTTERS[key]
def _clip(prefix, poly):
    # round 5: the straight prism never reaches an outside surface; an organic mouth makes the opening there
    if prefix in ('T1', 'T2'): return [(min(x, BANK_X - 0.10), z) for x, z in poly]
    if prefix == 'V': return [(x, min(z, TOP - 0.08)) for x, z in poly]
    return poly
def caps(prefix, segs, r, seed):
    return [cutter('%s_%d_%.3f_%.3f' % (prefix, i, b[0], b[1]), _clip(prefix, capsule(a, b, r, seed + i)), seed + i) for i, (a, b) in enumerate(segs)]
MOUTHS = dict(T1=((BANK_X - 0.04, Y0 + 0.17, -0.58), (0.26, 0.30, 0.19), 7), T2=((BANK_X - 0.04, Y0 + 0.17, -0.99), (0.26, 0.30, 0.20), 8),
              V=((VP[1][0], Y0 + 0.25, TOP + 0.02), (0.115, 0.11, 0.14), 9))
def mouth(key):
    """irregular rounded opening: a noise-displaced blob cut where the tunnel meets the outside (door / vent hole)"""
    if 'mouth_' + key in CUTTERS: return CUTTERS['mouth_' + key]
    c, r, seed = MOUTHS[key]; me = bpy.data.meshes.new('mouth_' + key); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized(); k = 1.0 + 0.22 * nz(n.x * 2.3 + seed, n.y * 2.3, n.z * 2.3) + 0.08 * nz(n.x * 6 + seed, n.y * 6, n.z * 6)
        v.co = Vector((n.x * r[0] * k, n.y * r[1] * k, n.z * r[2] * k)) + Vector(c)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('mouth_' + key, me); sc.collection.objects.link(o)
    for _ in range(2): me.materials.append(BUR)
    for p in me.polygons: p.material_index = 1
    o.hide_render = True; o.display_type = 'WIRE'; CUTTERS['mouth_' + key] = o; return o
def state_cutters(t1=1.0, d1=True, t2=0.0, sh=0.0, d2=0.0, v=0.0, d1s=1.0):
    cs = []
    if t1 > 0: cs += caps('T1', [seg_part(T1P[0], T1P[1], t1)], T1R, 11) + [mouth('T1')]
    if d1: cs.append(cutter('D1' if d1s >= 1.0 else 'D1_%.2f' % d1s, den(**D1, seed=3, s=d1s), 3))
    if t2 > 0: cs += caps('T2', chain_part([T2A, T2B], t2), T2R, 21) + ([mouth('T2')] if t2 >= 1.0 else [])
    if sh > 0: cs += caps('SH', chain_part([SHP], sh), SHR, 31)
    if d2 > 0: cs.append(cutter('D2_%.2f' % d2, den(**D2, seed=5, s=d2), 5))
    if v > 0: cs += caps('V', chain_part([VP], v), VR, 41) + ([mouth('V')] if v >= 1.0 else [])
    return cs
BANK_STATES = []      # (t_start, object)
def bake_bank(t, **kw):
    cs = state_cutters(**kw)
    col = bpy.data.collections.new('cut'); sc.collection.children.link(col)
    for c in cs: col.objects.link(c)
    o = BANKL.copy(); o.data = BANKL.data.copy(); o.name = 'bankL_%05.2f' % t; sc.collection.objects.link(o)
    m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.operand_type = 'COLLECTION'; m.collection = col; m.solver = 'EXACT'
    m.use_self = True
    try: m.material_mode = 'INDEX'
    except Exception: pass
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='cut')
    for c in cs: col.objects.unlink(c)
    sc.collection.children.unlink(col); bpy.data.collections.remove(col)
    BANK_STATES.append((t, o)); return o
# dig timeline (seconds on the slowed VO)
HOOK_T = 0.0    # the film opens on the beaver digging the first tunnel
for k, p in enumerate((0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90)): bake_bank(k * 0.36, t1=p, d1=False)
bake_bank(2.40, t1=1.0, d1s=0.45); bake_bank(2.62, t1=1.0, d1s=0.75)
bake_bank(2.86, t1=1.0)
for k, p in enumerate((0.15, 0.30, 0.45, 0.60, 0.75, 0.90)): bake_bank(47.0 + k * 0.3, t1=1.0, t2=p)
bake_bank(48.75, t1=1.0, t2=1.0)
for k, (p, s) in enumerate(((0.35, 0), (0.7, 0), (1.0, 0), (1.0, 0.45), (1.0, 0.7), (1.0, 0.88))): bake_bank(62.35 + k * 0.27, t1=1.0, t2=1.0, sh=p, d2=s)
bake_bank(63.93, t1=1.0, t2=1.0, sh=1.0, d2=1.0)
for k, p in enumerate((0.3, 0.55, 0.8)): bake_bank(77.00 + k * 0.32, t1=1.0, t2=1.0, sh=1.0, d2=1.0, v=p)
bake_bank(77.95, t1=1.0, t2=1.0, sh=1.0, d2=1.0, v=1.0)
bpy.data.objects.remove(BANKL); LOG('bank states', len(BANK_STATES))
def bank_at(t):
    cur = BANK_STATES[0][1]
    for (ts, o) in BANK_STATES:
        if t >= ts - 1e-6: cur = o
    return cur
# full outline of every cavity (2D) for pebble clean-up and floors
ALLPOLY = [capsule(*T1P, T1R, 11), den(**D1, seed=3), capsule(*T2A, T2R, 21), capsule(*T2B, T2R, 22), capsule(*SHP, SHR, 31), den(**D2, seed=5), capsule(*VP, VR, 41)]
def inside(poly, x, z):
    c = False; n = len(poly)
    for i in range(n):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1 + 1e-12) + x1: c = not c
    return c
for o in list(bpy.data.objects):
    if o.name.startswith(('pebble', 'root')) and o.location.x < BANK_X + 0.05:
        if any(inside(pl, o.location.x + dx, o.location.z + dz) for pl in ALLPOLY for dx in (-0.06, 0, 0.06) for dz in (-0.05, 0, 0.05)): bpy.data.objects.remove(o)
_FC = {}
def floor_at(x, poly):
    key = (round(x, 2), id(poly))
    if key not in _FC: _FC[key] = _floor_at(round(x, 2), poly)
    return _FC[key]
def _floor_at(x, poly):
    """lowest floor z of a cavity at x (scan from the bottom)"""
    zs = [z for z in [k * 0.005 - 1.3 for k in range(400)] if inside(poly, x, z)]
    return (min(zs) if zs else None)
D1POLY, D2POLY = ALLPOLY[1], ALLPOLY[5]
def D1floor(x): return (floor_at(x, D1POLY) or D1['zf']) + 0.012
def D2floor(x): return (floor_at(x, D2POLY) or D2['zf']) + 0.012
def T1floor(x): return (floor_at(x, ALLPOLY[0]) or (T1P[0][1] - T1R)) + 0.01

# ---------------- water ----------------
def wmat(name, alpha, col='#3aa0ec'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = (*srgb(col), 1); mx.inputs[0].default_value = alpha
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m
def tintmat(name, col, glow, amt):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); ad = nt.nodes.new('ShaderNodeAddShader')
    t.inputs[0].default_value = (*srgb(col), 1); e.inputs[0].default_value = (*srgb(glow), 1); e.inputs[1].default_value = amt
    nt.links.new(t.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m
WTOP = wmat('wtop', 0.82); WSIDE = tintmat('wside', '#c8e8ff', '#3aa6f0', 0.10); WIN = tintmat('win', '#b4ddff', '#3aa6f0', 0.14)
def wbox(name, x0, x1, y0, y1, z0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    for fc in bm.faces: fc.material_index = 0 if fc.normal.z > 0.5 else 1
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(WTOP); me.materials.append(WSIDE)
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, z0); o.scale = (x1 - x0, y1 - y0, 0.01); return o
pond = wbox('pond', BANK_X + 0.001, RB - 0.001, Y0, DAMY0 + 0.2, BED)
down = wbox('down', BANK_X + 0.001, RB - 0.001, DAMY0 + 0.2, Y1, BED); down.scale.z = L0 - BED
RIPS = []
RIPM = toon('ripple', '#d8f1ff', emit=True)
rip_pond = bpy.data.objects.new('rip_pond', None); sc.collection.objects.link(rip_pond)
rip_down = bpy.data.objects.new('rip_down', None); sc.collection.objects.link(rip_down)
for i in range(46):
    r = prim('plane', 'ripple', (random.uniform(BANK_X + 0.08, RB - 0.08), random.uniform(Y0 + 0.1, DAMY0 - 0.1), 0.003), (0.006, random.uniform(0.04, 0.1), 1), RIPM); r.parent = rip_pond; RIPS.append(r)
for i in range(60):
    r = prim('plane', 'ripple', (random.uniform(BANK_X + 0.08, RB - 0.08), random.uniform(DAMY0 + 0.6, 9.4), L0 + 0.003), (0.006, random.uniform(0.04, 0.12), 1), RIPM); r.parent = rip_down
# water inside the burrow: one body (union of the cavity pieces), clipped live by a keyed level box
def water_body(name, polys, xmax):
    pieces = [prism(name + '_p%d' % i, pl, y0=Y0 + 0.002, y1=Y0 + 0.92, mat=WIN, wob=0.0, seed=i) for i, pl in enumerate(polys)]
    base = pieces[0]; base.name = name; base.hide_render = False; base.display_type = 'TEXTURED'
    col = bpy.data.collections.new(name + '_u'); sc.collection.children.link(col)
    for p in pieces[1:]: col.objects.link(p)
    m = base.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.operand_type = 'COLLECTION'; m.collection = col; m.solver = 'EXACT'; m.use_self = True
    bpy.context.view_layer.objects.active = base; bpy.ops.object.modifier_apply(modifier='u')
    for p in pieces[1:]: bpy.data.objects.remove(p)
    sc.collection.children.unlink(col); bpy.data.collections.remove(col)
    for p in base.data.polygons: p.material_index = 0
    lv = mbox(name + '_lvl', -6.0, xmax, Y0 - 0.2, Y0 + 0.8, -3.0, 0.0, [WIN]); lv.hide_render = True; lv.display_type = 'WIRE'
    m = base.modifiers.new('lvl', 'BOOLEAN'); m.operation = 'INTERSECT'; m.object = lv; m.solver = 'EXACT'
    return base, lv
# lv: box from z=-3 up to z=0 in mesh space -> object z location = level
WB, WBL = water_body('wnet', [capsule(*T2A, T2R, 21), capsule(*T2B, T2R, 22), den(**D1, seed=3), capsule(*SHP, SHR, 31), capsule(*T1P, T1R, 11)], BANK_X - 0.0005)
WA, WAL = water_body('wold', [capsule(*T1P, T1R, 11)], BANK_X - 0.0005)

LOG('water')
# ---------------- props ----------------
PROPS = {}
def group(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; PROPS[name] = e; return e
def stick(p, length, r, rot, mat=STICK, parent=None, line=0.003):
    o = prim('cylinder', 'stick', p, (r, r, length / 2), mat, rot=rot, vertices=7); outline(o, line)
    if parent: o.parent = parent
    return o
def parent_keep(o, par):
    mw = o.matrix_world.copy(); o.parent = par; o.matrix_world = mw
# old-door mud plug (grows from the door inward)
plug = group('plug', (BANK_X, YC, -0.58))
pb_ = prim('ico_sphere', 'plugmud', (BANK_X - 0.12, YC, -0.58), (0.15, 0.34, 0.20), MUD, subdivisions=3); disp(pb_, 0.02, 0.05); outline(pb_, 0.004)
bpy.context.view_layer.update(); parent_keep(pb_, plug)
# dam: sticks with a build order, mud patches, leaks
dam_sticks = []
random.seed(11)
for i in range(300):
    u = random.random(); zt = BED + (L1 + 0.12 - BED) * u
    half = 0.24 * (1 - u) + 0.06
    p = (random.uniform(BANK_X + 0.02, RB - 0.02), (DAMY0 + DAMY1) / 2 + random.uniform(-half, half), zt)
    rot = (random.uniform(-0.3, 0.3), math.radians(90) + random.uniform(-0.5, 0.5), random.uniform(-0.6, 0.6))
    s = stick(p, random.uniform(0.25, 0.6), random.uniform(0.014, 0.028), rot, mat=random.choice([STICK, BARK, toon('stick2', '#a06a3c')]))
    dam_sticks.append((u, s))
dam_mud = []
for i in range(70):
    u = random.random(); zt = BED + (L1 + 0.05 - BED) * u; half = 0.24 * (1 - u) + 0.05
    b = prim('ico_sphere', 'mudpatch', (random.uniform(BANK_X + 0.05, RB - 0.05), DAMY0 + random.uniform(-0.02, 0.05) + (0.2 - half), zt), (0.09, 0.04, 0.06), MUD, subdivisions=2)
    disp(b, 0.02, 0.05); outline(b, 0.004); dam_mud.append((u, b))
LEAKS = []
for i, x in enumerate((BANK_X + 0.3, 0.35, RB - 0.25)):
    j = prim('cone', 'leak', (x, DAMY1 + 0.14, -0.62 - 0.1 * i), (0.035, 0.035, 0.18), toon('leakw', '#bfe8ff', emit=True), rot=(math.radians(-80), 0, 0), vertices=10)
    outline(j, 0.003); LEAKS.append(j)
# hero aspen (pivot at its base)
HT = (-1.25, 0.62, TOP)
tree = group('hero_tree', HT)
tr = prim('cylinder', 'htrunk', (HT[0], HT[1], TOP + 0.7), (0.06, 0.06, 0.7), toon('trunk#e8e2d6', '#e8e2d6'), vertices=12); outline(tr, 0.006)
parts = [tr]
for i in range(5):
    a = i * 2.1; c = prim('ico_sphere', 'hleaf', (HT[0] + math.cos(a) * 0.2, HT[1] + math.sin(a) * 0.2, TOP + 1.45 + random.uniform(-0.05, 0.1)), (0.28, 0.28, 0.24), toon('leaf#7cc45c', '#7cc45c'), subdivisions=3)
    disp(c, 0.04, 0.15); outline(c, 0.008); parts.append(c)
bpy.context.view_layer.update()
for o in parts: parent_keep(o, tree)
hstump = group('hero_stump')
s1 = prim('cylinder', 'hst', (HT[0], HT[1], TOP + 0.05), (0.06, 0.06, 0.05), toon('trunk#e8e2d6', '#e8e2d6'), vertices=12); outline(s1, 0.005); s1.parent = hstump
s2 = prim('cone', 'hst2', (HT[0], HT[1], TOP + 0.12), (0.06, 0.06, 0.03), toon('chew', '#f2c27a'), vertices=12); s2.parent = hstump
chips_ground = group('chips_ground')
CHIPS_G = []
for i in range(16):
    c = prim('cube', 'chip', (HT[0] + random.uniform(-0.18, 0.18), HT[1] + random.uniform(-0.18, 0.18), TOP + 0.01), (0.015, 0.008, 0.004), CHIP); c.parent = chips_ground; CHIPS_G.append(c)
def make_branch(name, length=0.7, leaves=True):
    g = group(name)
    stick((0, 0, 0), length, 0.022, (0, math.radians(90), 0), mat=BARK, parent=g)
    for k in range(4):
        x = -length / 2 + 0.15 + k * 0.15
        stick((x, 0.05, 0.02), 0.18, 0.009, (math.radians(70), 0, random.uniform(-0.5, 0.5)), mat=BARK, parent=g, line=0.002)
        if leaves:
            lf = prim('ico_sphere', 'bleaf', (x, 0.12, 0.05), (0.06, 0.05, 0.04), toon('leaf#7cc45c', '#7cc45c'), subdivisions=2); outline(lf, 0.003); lf.parent = g
    return g
drag_branch = make_branch('drag_branch')
FALLLEAF = toon('fallleaf', '#e0a03a'); TWIG = toon('twig', '#6e4426')
def make_branch2(name, length=0.62, seed=1, outer_only=False, leafmat=None):
    """a real branch: butt end at the origin, stick along +x, side twigs with small attached leaf clusters"""
    rnd = random.Random(seed); g = group(name)
    stick((length / 2, 0, 0), length, 0.019, (0, math.radians(90), 0), mat=BARK, parent=g, line=0.003)
    segs = [((length * 0.55, 0.0), (1.0, 0.0), length * 0.45)]          # leaves spread ALONG every twig (round 4: no tip clusters / lollipops)
    for k in range(5):
        x = 0.16 + k * 0.095; sg = 1 if k % 2 or outer_only else -1; ang = sg * math.radians(rnd.uniform(35, 55)); tl = rnd.uniform(0.09, 0.15)
        d = (math.cos(ang), math.sin(ang), 0.0)
        stick((x + d[0] * tl / 2, d[1] * tl / 2, 0.0), tl, 0.006, (0, math.radians(90), ang), mat=TWIG, parent=g, line=0.002)
        segs.append(((x, 0.0), d, tl))
    for (p0, d, tl) in segs:
        n = max(2, int(tl / 0.045))
        for j in range(n):
            u = (j + 0.7) / n; sd = 1 if j % 2 else -1; px, py = p0[0] + d[0] * tl * u, p0[1] + d[1] * tl * u
            a = math.atan2(d[1], d[0]) + sd * math.radians(rnd.uniform(40, 65))
            lf = prim('ico_sphere', 'fleaf', (px + math.cos(a) * 0.016, py + math.sin(a) * 0.016, rnd.uniform(-0.003, 0.006)),
                      (0.022, 0.011, 0.004), leafmat or FALLLEAF, subdivisions=1, rot=(0, 0, a)); outline(lf, 0.0012); lf.parent = g
    return g
fall_branch = make_branch2('fall_branch', seed=3, outer_only=True)
FLOATBR = [make_branch2('float_br%d' % k, seed=5, outer_only=True, leafmat=toon('leaf#7cc45c', '#7cc45c')) for k in range(3)]     # loose branches from the felled aspen
DAMPL = [make_branch2('dam_pl%d' % k, seed=5, outer_only=True, leafmat=toon('leaf#7cc45c', '#7cc45c')) for k in range(4)]         # hand-off copies wedged into the dam
jam_branch = make_branch2('jam_branch', seed=3, outer_only=True)
sum_branch = make_branch2('sum_branch', seed=5, outer_only=True, leafmat=toon('leaf#7cc45c', '#7cc45c'))
chew_stick = group('chew_stick'); stick((0, 0, 0), 0.22, 0.016, (0, math.radians(90), 0), mat=BARK, parent=chew_stick)
mudball = group('mudball'); mb = prim('ico_sphere', 'mb', (0, 0, 0), (0.05, 0.05, 0.045), MUD, subdivisions=2); outline(mb, 0.003); mb.parent = mudball
den_chips = []
for i in range(80):
    x = random.uniform(D2['cx'] - 0.42, D2['cx'] + 0.42)
    c = prim('cube', 'dchip', (x, Y0 + random.uniform(0.04, 0.46), D2floor(x) - 0.004), (0.02, 0.01, 0.005), CHIP, rot=(0, 0, random.uniform(0, 3.14))); den_chips.append(c)
drip = prim('uv_sphere', 'drip', (D2['cx'] + 0.15, YC, 0.0), (0.012, 0.012, 0.018), toon('dripw', '#bfe8ff', emit=True), segments=10, ring_count=6); outline(drip, 0.002)
stale = []
for i, (x, z) in enumerate(((-3.15, -0.06), (-2.92, -0.02), (-2.68, -0.07))):
    for k in range(2):
        w = prim('torus', 'stalewisp', (x + k * 0.045, Y0 + 0.02, z + k * 0.03), (0.022, 0.022, 0.022), toon('stalew', '#8fae3a', emit=True), major_radius=1, minor_radius=0.18, rot=(math.radians(90), 0, 0))
        stale.append(w)
VENTX = VP[1][0]
pile_sticks = []          # round 4: a real stick heap on the bank top; he carries them over the vent 3 at a time
HEAP = (-3.62, YC + 0.85, TOP)      # round 6: deep enough that his tail stays on the bank top
for i in range(26):
    a = random.uniform(-0.5, 0.5) + (0.0 if i % 2 else 1.4)
    pile_sticks.append(stick((HEAP[0] + random.uniform(-0.07, 0.07), HEAP[1] + random.uniform(-0.07, 0.07), TOP + 0.014 + (i // 6) * 0.02), random.uniform(0.26, 0.34), 0.012, (0, math.radians(90), a), mat=random.choice([STICK, BARK])))
SPILL = {}           # round 5: disturbed-soil lumps at each opening (visible from when the opening exists)
SOILM = toon('spill', '#a5734f'); SOILD = toon('spilld', '#8e6040')
def lumps(key, pts):
    out = []
    for i, (p, sc_) in enumerate(pts):
        o = prim('ico_sphere', 'spill_' + key, p, sc_, SOILM if i % 2 else SOILD, subdivisions=2, rot=(0, 0, i * 1.3)); disp(o, 0.015, 0.04); outline(o, 0.003); out.append(o)
    SPILL[key] = out
lumps('T1', [((BANK_X + 0.02, Y0 + 0.08, -0.79), (0.07, 0.06, 0.03)), ((BANK_X + 0.04, Y0 + 0.24, -0.8), (0.06, 0.05, 0.025)), ((BANK_X + 0.0, Y0 + 0.38, -0.78), (0.05, 0.05, 0.03)),
             ((BANK_X + 0.01, Y0 + 0.45, -0.46), (0.03, 0.05, 0.04)), ((BANK_X + 0.01, Y0 + 0.02, -0.40), (0.03, 0.05, 0.035))])
lumps('T2', [((BANK_X + 0.08, Y0 + 0.1 + 0.12 * i, BED + 0.01), (0.08, 0.06, 0.035)) for i in range(4)])
import math as _m
lumps('V', [((VP[1][0] + 0.15 * _m.cos(a), Y0 + 0.25 + 0.15 * _m.sin(a), TOP + 0.005), (0.05, 0.04, 0.02)) for a in [i * 1.05 + 0.3 for i in range(6)]])
VMUD = []
for i in range(7):
    a = i * 0.9; o = prim('ico_sphere', 'ventmud', (VP[1][0] + 0.07 * _m.cos(a), Y0 + 0.25 + 0.07 * _m.sin(a), TOP + 0.03 + 0.012 * (i % 3)), (0.04, 0.032, 0.022), MUD, subdivisions=2)
    disp(o, 0.01, 0.03); outline(o, 0.002); VMUD.append(o)
STONEM = toon('stonegrey', '#9aa3ab'); STONED = toon('stonedark', '#7d868f')
PILE_C = (0.05, 0.53, BED)
PILE = []
for i, (dx, dy, r) in enumerate(((-0.07, 0.0, 0.035), (0.05, 0.03, 0.03), (0.0, -0.05, 0.028), (0.09, -0.04, 0.026), (-0.04, 0.06, 0.03))):
    o = prim('ico_sphere', 'pilestone', (PILE_C[0] + dx, PILE_C[1] + dy, BED + r * 0.7), (r, r * 0.85, r * 0.7), STONEM if i % 2 else STONED, subdivisions=2, rot=(0, 0, i)); disp(o, 0.006, 0.02); outline(o, 0.002); PILE.append(o)
MUDPILE = prim('ico_sphere', 'mudmound', (PILE_C[0] + 0.02, PILE_C[1] + 0.0, BED + 0.01), (0.12, 0.09, 0.05), MUD, subdivisions=3); disp(MUDPILE, 0.012, 0.04); outline(MUDPILE, 0.003)
STC = []
for i in range(2):
    o = prim('ico_sphere', 'carrystone', (0, 0, -20), (0.032, 0.027, 0.024), STONEM, subdivisions=2); disp(o, 0.005, 0.02); outline(o, 0.002); STC.append(o)
POUR = prim('cone', 'pour', (BANK_X - 0.16, YC, -0.63), (0.055, 0.07, 0.17), toon('pourw', '#bfe8ff', emit=True), rot=(0, _m.radians(-100), 0), vertices=12); outline(POUR, 0.003)
wisps = []
for i in range(3):
    w = prim('torus', 'wisp', (VENTX, Y0 + 0.02, 0.0), (0.035, 0.035, 0.035), toon('wisp', '#ffffff', emit=True), major_radius=1, minor_radius=0.14, rot=(math.radians(90), 0, 0)); wisps.append(w)
# FOOD CACHE: a big, obvious pile of leafy branches stuck in the mud right beside the underwater door
CACHE = []
random.seed(5)
CX0, CX1 = -0.22, 0.42
for i in range(18):
    x = random.uniform(CX0, CX1); y = Y0 + 0.30 + random.uniform(0, 0.17); h = random.uniform(0.45, 0.72)
    g = group('cache%d' % i)
    stick((x, y, BED + h / 2), h, random.uniform(0.018, 0.026), (random.uniform(-0.45, 0.45), random.uniform(-0.45, 0.45), 0), mat=BARK, parent=g)
    for k in range(4):
        lf = prim('ico_sphere', 'cleaf', (x + random.uniform(-0.1, 0.1), y + random.uniform(-0.07, 0.07), BED + h * random.uniform(0.45, 1.0)), (0.055, 0.045, 0.04), FRESH, subdivisions=2)
        outline(lf, 0.003); lf.parent = g
    CACHE.append(g)
cmound = prim('ico_sphere', 'cachemud', ((CX0 + CX1) / 2, Y0 + 0.38, BED), (0.42, 0.14, 0.07), MUD, subdivisions=3); disp(cmound, 0.02, 0.06); outline(cmound, 0.004); CACHE_MOUND = cmound
# ice and snow
ICE = []
for (y0_, y1_, z) in ((Y0, DAMY0 + 0.2, L1), (DAMY0 + 0.2, Y1, L0)):
    o = mbox('iceslab', BANK_X, RB, y0_, y1_, z - 0.03, z + 0.035, [toon('ice', '#e4f4ff')]); outline(o, 0.004); ICE.append(o)
    for k in range(6):
        cr = prim('plane', 'crack', (random.uniform(BANK_X + 0.1, RB - 0.1), random.uniform(y0_ + 0.2, min(y1_, 9) - 0.2), z + 0.037), (0.004, random.uniform(0.06, 0.18), 1), toon('crack', '#9cc6e4', emit=True), rot=(0, 0, random.uniform(-1, 1))); ICE.append(cr)
SNOW = []
for (x0, x1, z) in ((X0, BANK_X, TOP), (RB, X1, RTOP)):
    o = mbox('snowcap', x0, x1, Y0, 11.0, z, z + 0.02, [toon('snow', '#f7fbff')]); SNOW.append(o)
SNOWF = []
for i in range(90):   # falling snow, cycled
    SNOWF.append(prim('ico_sphere', 'flake', (0, 0, 0), (0.012,) * 3, toon('snow', '#f7fbff'), subdivisions=1))
# particles: dirt clods and wood chips flung by digging / chewing
DIRT = [prim('ico_sphere', 'clod', (0, 0, -20), (0.03, 0.026, 0.022), toon('clodsoil', '#9a6a45'), subdivisions=1) for _ in range(12)]
CRUMB = [prim('ico_sphere', 'crumb', (0, 0, -20), (0.012, 0.01, 0.009), toon('crumbsoil', '#a87650'), subdivisions=1) for _ in range(14)]
SPL = [prim('ico_sphere', 'splash', (0, 0, -20), (0.026, 0.026, 0.034), toon('splashw', '#f4fbff', emit=True), subdivisions=1) for _ in range(22)]
for o in SPL: outline(o, 0.002)
SPLR = [prim('torus', 'splring', (0, 0, -20), (1, 1, 1), toon('ringw', '#e9f7ff', emit=True), major_radius=0.1, minor_radius=0.014) for _ in range(2)]
RINGS = [prim('torus', 'legring', (0, 0, -20), (1, 1, 1), toon('ringw', '#e9f7ff', emit=True), major_radius=0.05, minor_radius=0.006) for _ in range(4)]
FLY = [prim('cube', 'flychip', (0, 0, -20), (0.016, 0.009, 0.004), CHIP) for _ in range(8)]
BUBS = [prim('uv_sphere', 'bubble', (0, 0, -20), (0.012,) * 3, toon('bub', '#e8f7ff', emit=True), segments=8, ring_count=5) for _ in range(6)]
for o in DIRT + FLY: outline(o, 0.002)

LOG('props')
_fastprim = prim
# ---------------- characters (sculpted meshes, rigged) ----------------
exec(open(SRC + '/build_beaver.py').read().split("if __name__")[0].replace('/tmp/claude-0/v3', SRC))
exec(open(SRC + '/build_wolf.py').read().replace('/tmp/claude-0/v3', SRC))
from rig import build_rig
prim = _fastprim
def decimate(o, r):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = r
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0); bpy.ops.object.modifier_apply(modifier='dec')
DARK = toon('eye', '#141010', emit=True)
def arc(name, loc, r, up):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.22, major_segments=24, minor_segments=6, location=loc, rotation=(0, math.radians(90), 0))
    o = bpy.context.object; o.name = name; me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    kill = [v for v in bm.verts if (v.co.x < -0.0001 if up else v.co.x > 0.0001)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free(); me.materials.append(DARK); return o
def moods(name, eye_pos, eye_r, brow_dy, s=1.0):
    M = {'brow_scared': [], 'brow_det': [], 'happy': [], 'sleep': []}
    for sgn in (-1, 1):
        ex, ey, ez = eye_pos(sgn)
        for k, ang in (('brow_scared', 28), ('brow_det', -26)):
            b = prim('uv_sphere', name + '_' + k, (ex - 0.004 * s, ey, ez + brow_dy), (0.005 * s, 0.022 * s, 0.006 * s), DARK, segments=10, ring_count=6)
            b.rotation_euler.x = math.radians(ang) * sgn; M[k].append(b)
        M['happy'].append(arc(name + '_happy', (ex + 0.004 * s, ey, ez - eye_r * 0.2), eye_r * 1.1, True))
        M['sleep'].append(arc(name + '_sleep', (ex + 0.004 * s, ey, ez + eye_r * 0.2), eye_r * 1.1, False))
    return M
def rig_beaver_m(name='beaver'):
    P_ = make_beaver(name); body, tail = P_[0], P_[1]; decimate(body, 0.4)
    E = lambda sgn: (0.355, sgn * 0.066, 0.248)
    M = moods(name, E, 0.017, 0.026)
    extra = [o for v in M.values() for o in v]
    B = [('hips', (-0.22, 0, 0.20), (0.02, 0, 0.19), None), ('chest', (0.02, 0, 0.19), (0.20, 0, 0.19), 'hips'),
         ('head', (0.22, 0, 0.20), (0.46, 0, 0.19), 'chest'), ('tail', (-0.30, 0, 0.14), (-0.66, 0, 0.05), 'hips')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        yf, yh = 0.09 * s, 0.14 * s
        B += [('fu' + sd, (0.15, yf, 0.15), (0.18, yf, 0.08), 'chest'), ('fl' + sd, (0.18, yf, 0.08), (0.20, yf, 0.035), 'fu' + sd), ('fh' + sd, (0.20, yf, 0.035), (0.25, yf, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.14, yh, 0.16), (-0.09, yh, 0.085), 'hips'), ('hl' + sd, (-0.09, yh, 0.085), (-0.06, yh, 0.03), 'hu' + sd), ('hf' + sd, (-0.06, yh, 0.03), (0.08, yh, 0.012), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.20, yf, 0.035), (-0.1, yf, 0.10)), ('H' + sd, 'hl' + sd, 2, (-0.06, yh, 0.03), (0.2, yh, 0.10))]
    ao, tg = build_rig(name, [body], B, Lg, [(tail, 'tail')] + [(o, 'head') for o in P_[2:] + extra])
    eyes = [o for o in P_[2:] if o.name.startswith(name + '_eye') or o.name.startswith(name + '_hl')]
    return ao, tg, M, eyes
def rig_wolf_m():
    P_ = make_wolf(); body = P_[0]; decimate(body, 0.35)
    E = lambda sgn: (0.705, sgn * 0.058, 0.865)
    M = moods('wolf', E, 0.012, 0.022)
    extra = [o for v in M.values() for o in v]
    B = [('hips', (-0.28, 0, 0.62), (0.02, 0, 0.62), None), ('chest', (0.02, 0, 0.62), (0.38, 0, 0.64), 'hips'),
         ('neck', (0.38, 0, 0.66), (0.58, 0, 0.82), 'chest'), ('head', (0.58, 0, 0.82), (0.84, 0, 0.79), 'neck'),
         ('tail1', (-0.42, 0, 0.66), (-0.55, 0, 0.52), 'hips'), ('tail2', (-0.55, 0, 0.52), (-0.72, 0, 0.30), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = 0.10 * s
        B += [('fu' + sd, (0.33, y, 0.60), (0.31, y, 0.33), 'chest'), ('fl' + sd, (0.31, y, 0.33), (0.35, y, 0.07), 'fu' + sd), ('fp' + sd, (0.35, y, 0.07), (0.41, y, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.27, y, 0.60), (-0.22, y, 0.40), 'hips'), ('hl' + sd, (-0.22, y, 0.40), (-0.36, y, 0.20), 'hu' + sd),
              ('hm' + sd, (-0.36, y, 0.20), (-0.33, y, 0.05), 'hl' + sd), ('hp' + sd, (-0.33, y, 0.05), (-0.27, y, 0.02), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.35, y, 0.07), (0.0, y, 0.33)), ('H' + sd, 'hl' + sd, 2, (-0.36, y, 0.20), (0.3, y, 0.40))]
    ao, tg = build_rig('wolf', [body], B, Lg, [(o, 'head') for o in P_[1:] + extra])
    eyes = [o for o in P_[1:] if '_eye' in o.name or '_pupil' in o.name or '_hl' in o.name]
    return ao, tg, M, eyes
def flat_feet(ao, names):
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for b in ao.data.edit_bones:
        if b.name[:-1] in names: b.use_inherit_rotation = False
    bpy.ops.object.mode_set(mode='OBJECT')
BA, BT, BM, BE = rig_beaver_m(); flat_feet(BA, ('fh', 'hf'))
WA_, WT, WM, WE = rig_wolf_m(); flat_feet(WA_, ('fp', 'hp'))
for ao in (BA, WA_):
    for pb in ao.pose.bones: pb.rotation_mode = 'XYZ'
BSC = 0.9; BA.scale = (BSC,) * 3
KITS = []
for i in range(3):
    P_ = make_beaver('kit%d' % i, tag='kit', hs=1.3)
    H_ = lambda c: (0.20 + (c[0] - 0.20) * 1.3, c[1] * 1.3, 0.19 + (c[2] - 0.19) * 1.3)
    E = lambda sgn: H_((0.355, sgn * 0.066, 0.248))
    M = moods('kit%d' % i, E, 0.022, 0.034, s=1.3)
    root = bpy.data.objects.new('kitroot%d' % i, None); sc.collection.objects.link(root)
    for o in P_ + [o for v in M.values() for o in v]: o.parent = root
    root.scale = (0.45,) * 3
    eyes = [o for o in P_ if '_eye' in o.name or '_hl' in o.name]
    KITS.append((root, M, eyes, P_))
EYE0 = {o.name: tuple(o.scale) for o in BE + WE}

# ---------------- keying helpers ----------------
def vis(o, f, on):
    o.hide_render = not on; o.hide_viewport = not on
    o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
def calib(ao, bone):
    pb = ao.pose.bones[bone]; bpy.context.view_layer.update(); z0 = (ao.matrix_world @ pb.tail).z
    pb.rotation_euler.x = 0.3; bpy.context.view_layer.update(); z1 = (ao.matrix_world @ pb.tail).z; pb.rotation_euler.x = 0; bpy.context.view_layer.update()
    return 1 if z1 < z0 else -1
PITCH = {('b', 'head'): calib(BA, 'head'), ('b', 'chest'): calib(BA, 'chest'), ('b', 'tail'): calib(BA, 'tail'), ('b', 'hips'): calib(BA, 'hips'),
         ('w', 'neck'): calib(WA_, 'neck'), ('w', 'head'): calib(WA_, 'head'), ('w', 'chest'): calib(WA_, 'chest'), ('w', 'tail1'): calib(WA_, 'tail1'), ('w', 'tail2'): calib(WA_, 'tail2')}
WALK = {'HL': 0.0, 'FL': 0.25, 'HR': 0.5, 'FR': 0.75}
def pose(ao, tg, who, f, pos, head, bp=0.0, u=None, stride=0.5, lift=0.05, pitch=None, yaw=None, feet=None, s=1.0, ground=None, lock=True):
    """one frame of a rig. pos = ground point under the body; head = heading; bp = whole-body pitch (rad, + = nose down).
    u = gait phase (None = standing). feet: {leg: (dx, dy, dz)} in body space."""
    pitch = pitch or {}; yaw = yaw or {}; feet = feet or {}
    ao.location = pos; ao.rotation_euler = (0, bp, head); ao.keyframe_insert('location', frame=f); ao.keyframe_insert('rotation_euler', frame=f)
    for pb in ao.pose.bones:
        d = pitch.get(pb.name, 0.0)
        pb.rotation_euler = (math.radians(d) * PITCH.get((who, pb.name), 1), 0, math.radians(yaw.get(pb.name, 0.0)))
        pb.keyframe_insert('rotation_euler', frame=f)
    R = Euler((0, bp, head)).to_matrix()
    for ln, (t, rest) in tg.items():
        off, up = 0.0, 0.0
        if u is not None:
            uu = (u + WALK[ln]) % 1.0; duty = 0.62; D = duty * stride / s
            if uu < duty: off = D / 2 - (uu / duty) * D
            else: s_ = (uu - duty) / (1 - duty); e_ = s_ * s_ * (3 - 2 * s_); off = -D / 2 + e_ * D; up = lift / s * math.sin(math.pi * s_)
        dx, dy, dz = feet.get(ln, (0, 0, 0))
        loc = Vector((rest.x + off + dx, rest.y + dy, rest.z + up + dz)) * s
        w = Vector(pos) + R @ loc
        if bp == 0.0 and ground is None: w.z = pos[2] + loc.z + 0.004
        elif ground is not None: w.z = max(w.z, ground + 0.004)
        # round 5: planted paws. In stance a paw keeps its world x/y (zero slide, also through turns); a swing
        # travels from where the paw lifted off to where the gait puts it down.
        lk = _LOCK.get((ao.name, ln)); stance = u is None or uu < duty
        if lock and lk is not None and lk['f'] == f - 1 and u is not None and abs(dx) + abs(dy) < 0.005:      # paws that scrape/pat on purpose are free
            if stance and lk['stance']: w = Vector((lk['pt'].x, lk['pt'].y, w.z))
            elif not stance:
                lo = lk['pt'] if lk['stance'] else lk['lo']; xy = lo.lerp(w, e_); w = Vector((xy.x, xy.y, w.z))
        _LOCK[(ao.name, ln)] = dict(f=f, stance=stance, pt=w.copy(), lo=(lk['pt'] if (lk and lk['stance'] and not stance) else (lk['lo'] if lk and not stance else w.copy())))
        prv = _IKP.get((ao.name, ln))
        if prv is not None and prv[2] == f - 1:        # anti-pop: a paw never jumps (step <= 4.5 cm or 2.2x its last step)
            dv = w - prv[0]; lim = max(0.045, 2.2 * prv[1])
            if dv.length > lim: w = prv[0] + dv.normalized() * lim
        _IKP[(ao.name, ln)] = (w.copy(), (w - prv[0]).length if prv is not None else 0.0, f)
        t.location = w; t.keyframe_insert('location', frame=f)
_IKP = {}; _LOCK = {}
def set_mood(M, eyes, f, m):
    for k, objs in M.items():
        on = (k == 'brow_scared' and m == 'scared') or (k == 'brow_det' and m in ('determined', 'angry')) or (k == m)
        for o in objs: vis(o, f, on)
    for o in eyes: vis(o, f, m not in ('happy', 'sleep'))
def hide_actor(ao, extra, f):
    for o in [ao] + list(ao.children) + extra: vis(o, f, False)
PARK = (6.0, -6.0, -6.0)
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
def along(pts, k):
    """point + direction at fraction k of a polyline's length"""
    if len(pts) == 1: return Vector(pts[0]), Vector((1, 0, 0))
    segs = [(Vector(a), Vector(b)) for a, b in zip(pts[:-1], pts[1:])]; Ls = [(b - a).length for a, b in segs]; tot = max(sum(Ls), 1e-6); s = k * tot
    for (a, b), L in zip(segs, Ls):
        if s <= L or (a, b) == segs[-1]:
            d = (b - a); return a + d * (max(0, min(1, s / max(L, 1e-6)))), (d.normalized() if L > 1e-6 else Vector((1, 0, 0)))
        s -= L
def F(t): return int(round(t * FPS)) + 1
DEG = math.radians

exec(open(SRC + '/film_anim.py').read())
