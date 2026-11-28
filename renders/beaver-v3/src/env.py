import bpy, math, random, sys
sys.path.insert(0, '/tmp/claude-0/v3')
from lib3 import *
from mathutils import Vector
random.seed(7)
X0, X1, Y0, Y1 = -2.4, 2.4, -1.4, 12.0
PAL = {}
def P(k, d): return PAL.get(k, d)
BANK_X, RB = -0.25, 0.85          # stream between BANK_X and RB (runs along y)
TOP, RTOP, BED, BOT = 0.0, -0.10, -0.80, -1.30
def disp(o, strength, size, seed=0):
    t = bpy.data.textures.new('n', 'CLOUDS'); t.noise_scale = size; t.noise_depth = 2
    m = o.modifiers.new('d', 'DISPLACE'); m.texture = t; m.strength = strength; m.mid_level = 0.5
    return o
def box(name, x0, x1, y0, y1, z0, z1, mat, line=0.006, sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    if line: outline(o, line)
    return o
def blobtree(x, y, z, h, r, leaf, trunk='#7a4a2a', lean=0.0):
    tr = prim('cylinder', 'trunk', (x, y, z + h / 2), (0.045 * h, 0.045 * h, h / 2), toon('trunk' + trunk, trunk), vertices=10); outline(tr, 0.006)
    for i in range(5):
        a = i * 2.1; rr = r * random.uniform(0.55, 0.8)
        c = prim('ico_sphere', 'leaf', (x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, z + h + random.uniform(-0.1, 0.25) * r), (rr, rr, rr * 0.85), toon('leaf' + leaf, leaf), subdivisions=3)
        disp(c, 0.10 * r, 0.4 * r); outline(c, 0.008)
    top = prim('ico_sphere', 'leaf', (x, y, z + h + 0.35 * r), (r * 0.7,) * 3, toon('leaf' + leaf, leaf), subdivisions=3); disp(top, 0.1 * r, 0.4 * r); outline(top, 0.008)
def pine(x, y, z, h, col='#2f8a4a'):
    tr = prim('cylinder', 'ptrunk', (x, y, z + h * 0.15), (0.03 * h, 0.03 * h, h * 0.15), toon('trunk', '#6b4226'), vertices=8); outline(tr, 0.005)
    for i in range(3):
        c = prim('cone', 'pine', (x, y, z + h * (0.35 + i * 0.22)), (h * (0.26 - i * 0.06),) * 2 + (h * 0.22,), toon('pine' + col, col), vertices=10); outline(c, 0.007)
def rock(x, y, z, s):
    r = prim('ico_sphere', 'rock', (x, y, z), (s, s * 0.8, s * 0.6), toon('rock', '#8c95a3'), subdivisions=2); disp(r, 0.3 * s, 0.5 * s); outline(r, 0.005)
def tuft(x, y, z, col='#3f9e2e'):
    for k in range(3):
        c = prim('cone', 'blade', (x + random.uniform(-0.02, 0.02), y + random.uniform(-0.02, 0.02), z + 0.04), (0.012, 0.012, 0.05), toon('blade' + col, col), vertices=4,
                 rot=(random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), 0))
def flower(x, y, z, col):
    st = prim('cylinder', 'stem', (x, y, z + 0.04), (0.004, 0.004, 0.04), toon('stem', '#3f9e2e'), vertices=5)
    hd = prim('uv_sphere', 'fl', (x, y, z + 0.085), (0.018, 0.018, 0.01), toon('fl' + col, col), segments=8, ring_count=6); outline(hd, 0.003)
def build_set(cutaway=True):
    GR = toon('grass', P('grass', '#86c463')); SOIL = toon('soil', P('soil', '#a87a58')); SOIL2 = toon('soil2', P('soil2', '#8f664a')); CLAY = toon('clay', P('clay', '#c49a72')); BEDM = toon('bed', '#b9965f')
    # left bank (burrow side), right bank, stream bed, under-plinth
    box('bankL', X0, BANK_X, Y0, Y1, BOT, TOP - 0.05, SOIL); box('turfL', X0, BANK_X, Y0, Y1, TOP - 0.05, TOP, GR)
    box('bankR', RB, X1, Y0, Y1, BOT, RTOP - 0.05, SOIL); box('turfR', RB, X1, Y0, Y1, RTOP - 0.05, RTOP, GR)
    box('bed', BANK_X, RB, Y0, Y1, BOT, BED, BEDM)
    # soil strata + stones + roots on the cut face (front, y = Y0)
    FY = Y0 - 0.004
    for (z, h, m) in [(-0.22, 0.05, SOIL2), (-0.55, 0.04, CLAY), (-0.95, 0.05, SOIL2)]:
        box('stratum', X0, BANK_X, FY - 0.002, FY, z - h, z + h, m, line=0)
        box('stratum', RB, X1, FY - 0.002, FY, z - h - 0.1, z + h - 0.1, m, line=0)
    for i in range(40):
        x = random.choice([random.uniform(X0 + 0.05, BANK_X - 0.05), random.uniform(RB + 0.05, X1 - 0.05)])
        z = random.uniform(BOT + 0.05, -0.1)
        s = prim('ico_sphere', 'pebble', (x, FY - 0.003, z), (random.uniform(0.02, 0.05), 0.006, random.uniform(0.015, 0.035)), toon('peb', '#9aa0a8'), subdivisions=1); outline(s, 0.003)
    for i in range(10):   # roots
        x = random.uniform(X0 + 0.2, BANK_X - 0.2)
        prim('cylinder', 'root', (x, FY - 0.004, -0.12 - random.uniform(0, 0.15)), (0.006, 0.006, random.uniform(0.06, 0.14)), toon('root', '#6e4426'), vertices=6,
             rot=(math.radians(90), random.uniform(-0.6, 0.6), 0)).rotation_euler = (0, random.uniform(-0.6, 0.6), 0)
    # bed pebbles
    for i in range(30):
        rock(random.uniform(BANK_X + 0.05, RB - 0.05), random.uniform(Y0 + 0.1, Y1), BED + 0.01, random.uniform(0.02, 0.05))
    # dressing
    for (x, y, h, r, col) in [(-1.9, 1.6, 1.1, 0.42, '#7cc45c'), (-1.2, 2.6, 1.3, 0.48, '#6db552'), (1.6, 2.2, 1.2, 0.45, '#86c96a'), (2.1, 0.9, 0.9, 0.35, '#7cc45c')]:
        blobtree(x, y, TOP if x < 0 else RTOP, h, r, col, trunk='#e8e2d6' if random.random() < 0.5 else '#7a4a2a')
    for (x, y, h) in [(-2.2, 2.7, 1.5), (-0.7, 2.9, 1.3), (2.3, 2.8, 1.6), (1.2, 2.9, 1.2), (-1.6, 0.2, 1.0)]:
        pine(x, y, TOP if x < 0 else RTOP, h, '#3f8f5a')
    st = prim('cylinder', 'stump', (-1.3, -0.3, 0.06), (0.06, 0.06, 0.06), toon('trunk', '#7a4a2a'), vertices=12); outline(st, 0.005)
    prim('cone', 'stumptop', (-1.3, -0.3, 0.14), (0.06, 0.06, 0.03), toon('chew', '#f2c27a'), vertices=12)
    for i in range(10):
        x = random.uniform(X0 + 0.1, BANK_X - 0.1) if i % 3 else random.uniform(RB + 0.1, X1 - 0.1)
        rock(x, random.uniform(Y0 + 0.1, Y1 - 0.2), (TOP if x < 0 else RTOP) + 0.01, random.uniform(0.04, 0.09))
    for i in range(90):
        x = random.uniform(X0 + 0.05, BANK_X - 0.05) if i % 3 else random.uniform(RB + 0.05, X1 - 0.05)
        tuft(x, random.uniform(Y0 + 0.05, Y1 - 0.05), TOP if x < 0 else RTOP, random.choice(['#5aa83f', '#4c9a38']))
    for i in range(24):
        x = random.uniform(X0 + 0.05, BANK_X - 0.05) if i % 3 else random.uniform(RB + 0.05, X1 - 0.05)
        flower(x, random.uniform(Y0 + 0.1, Y1 - 0.1), TOP if x < 0 else RTOP, random.choice(['#ffd23f', '#ffffff', '#ff7fa8']))
    for i in range(12):   # cattails
        x = random.choice([BANK_X + 0.04, RB - 0.04]); y = random.uniform(-0.6, 2.6); h = random.uniform(0.45, 0.7)
        prim('cylinder', 'reed', (x, y, BED + h / 2), (0.006, 0.006, h / 2), toon('reed', '#4a9a32'), vertices=5)
        c = prim('cylinder', 'cat', (x, y, BED + h - 0.05), (0.016, 0.016, 0.05), toon('cat', '#6b3f22'), vertices=8); outline(c, 0.003)
    # trees along the far banks so the river runs into the forest
    for i in range(56):
        side = i % 2; x = random.uniform(X0 + 0.2, BANK_X - 0.25) if side == 0 else random.uniform(RB + 0.25, X1 - 0.2)
        y = random.uniform(3.2, 10.6); z = TOP if side == 0 else RTOP
        if random.random() < 0.6: pine(x, y, z, random.uniform(1.0, 1.7), random.choice(['#3f8f5a', '#4a9a63']))
        else: blobtree(x, y, z, random.uniform(0.9, 1.3), random.uniform(0.35, 0.5), random.choice(['#7cc45c', '#6db552']), trunk='#e8e2d6')
    for i in range(120):
        x = random.uniform(X0 + 0.05, BANK_X - 0.05) if i % 2 else random.uniform(RB + 0.05, X1 - 0.05)
        tuft(x, random.uniform(3.0, 8.9), TOP if x < 0 else RTOP, random.choice(['#5aa83f', '#4c9a38']))
    # backdrop: forest band + hills
    for i in range(26):
        x = -3.4 + i * 0.27
        if BANK_X - 0.1 < x < RB + 0.1: continue
        pine(x, 10.7 + random.uniform(0, 0.4), RTOP, random.uniform(1.2, 1.9), random.choice(['#5f9f78', '#6aa983', '#58947a']))
    for (x, z, sx, sz, c) in [(-2.2, -0.4, 2.2, 1.5, '#a6d796'), (1.4, -0.5, 2.6, 1.8, '#98cd8a')]:
        h = prim('uv_sphere', 'hill', (x, 11.6, z), (sx * 1.6, 0.4, sz * 2.3), toon('hill' + c, c), segments=32, ring_count=16)
    CL = toon('cloud', '#ffffff', emit=True)
    for (cx, cz, sc_) in [(-1.6, 4.1, 1.0), (1.3, 4.6, 1.2), (0.0, 5.3, 0.8), (2.6, 3.8, 0.7)]:
        for k in range(5):
            r = sc_ * random.uniform(0.35, 0.55)
            c = prim('ico_sphere', 'cloud', (cx + (k - 2) * 0.38 * sc_, 13.0, cz + random.uniform(-0.1, 0.25) * sc_), (r, r * 0.6, r * 0.8), CL, subdivisions=3); outline(c, 0.02)
    # far end: the stream runs on straight into the distance and disappears behind the hills
    for (x, y, h) in [(BANK_X - 0.1, 11.2, 1.8), (RB + 0.1, 11.3, 1.9), (BANK_X - 0.05, 11.7, 1.6), (RB + 0.05, 11.8, 1.7)]:
        pine(x, y, TOP if x < 0 else RTOP, h, random.choice(['#3f8f5a', '#4a9a63']))
    for i in range(9):   # bushes lean over the water so the stream slips out of sight under them
        x = BANK_X - 0.05 + i * (RB - BANK_X + 0.1) / 8; r = random.uniform(0.32, 0.4)
        c = prim('ico_sphere', 'bush', (x, 9.85 + random.uniform(0, 0.2), RTOP - 0.12 + random.uniform(0, 0.1)), (r, r * 0.8, r * 0.85), toon('leaf#5fae4c', random.choice(['#5fae4c', '#6db552'])), subdivisions=3)
        disp(c, 0.08 * r, 0.4 * r); outline(c, 0.008)
    return dict(BANK_X=BANK_X, RB=RB, TOP=TOP, RTOP=RTOP, BED=BED, Y0=Y0, Y1=Y1)
def cascade(level, mat):
    # upper stream winding off between the trees, falling into the main stream: shows where the water comes from
    up = RTOP + 0.405
    bpy.ops.mesh.primitive_plane_add(size=1, location=((BANK_X + RB) / 2, Y1 + 0.45, up)); o = bpy.context.object
    o.scale = (RB - BANK_X - 0.25, 0.9, 1); o.data.materials.append(mat)
    bpy.ops.mesh.primitive_plane_add(size=1); f = bpy.context.object; f.data.materials.append(mat)
    v = f.data.vertices; xa, xb = BANK_X + 0.01, RB - 0.01
    for vv, co in zip(v, [(xa, Y1 - 0.12, level), (xb, Y1 - 0.12, level), (xa, Y1 - 0.06, up), (xb, Y1 - 0.06, up)]): vv.co = co
    FOAM = toon('foam', '#ffffff', emit=True); foams = []
    for i in range(12):
        x = xa + (i + 0.5) * (xb - xa) / 12; r = random.uniform(0.04, 0.07)
        foams.append(prim('ico_sphere', 'foam', (x, Y1 - 0.15, level + 0.01), (r, r, r * 0.45), FOAM, subdivisions=2))
    for i in range(10):   # falling streaks
        x = random.uniform(xa + 0.03, xb - 0.03)
        prim('plane', 'streak', (x, Y1 - 0.095, (level + up) / 2), (0.008, (up - level) / 2 * 0.8, 1), FOAM, rot=(math.atan2(up - level, 0.06) - math.pi, 0, 0))
    return foams
BRIPS = []
def water(level, y0=Y0, y1=Y1, name='water'):
    m = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = (*srgb('#3aa0ec'), 1); mx.inputs[0].default_value = 0.82
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False
    BW = 0.6; BX = X0 - 1.2; xa, xb = BANK_X + 0.001, RB - 0.001; yb = y1 + BW - 0.001
    outline_pts = [(xa, y0), (xb, y0), (xb, y1), (xa, y1)]
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    top = [bm.verts.new((x, y, level)) for x, y in outline_pts]; bot = [bm.verts.new((x, y, BED)) for x, y in outline_pts]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    n = len(top)
    for i in range(n): bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    w = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(w); me.materials.append(m); outline(w, 0.004)
    RIP = toon('ripple', '#d8f1ff', emit=True)
    rips = []; BRIPS.clear()
    for i in range(80):
        x = random.uniform(BANK_X + 0.08, RB - 0.08); y = random.uniform(y0 + 0.1, 9.5); L = random.uniform(0.08, 0.22)
        r = prim('plane', 'ripple', (x, y, level + 0.003), (0.006, L / 2, 1), RIP); rips.append((r, y, L))
    for i in range(0):   # (no bend) run off to the left
        x = random.uniform(BX + 0.1, xb - 0.1); y = random.uniform(y1 + 0.08, yb - 0.08); L = random.uniform(0.08, 0.22)
        r = prim('plane', 'ripple', (x, y, level + 0.003), (L / 2, 0.006, 1), RIP); BRIPS.append((r, x, L))
    return w, rips
def animate_ripples(rips, y0, y1, frames, fps, speed=0.25):
    for (r, y, L) in rips:
        for f in frames:
            t = (f - 1) / fps; yy = y0 + ((y - y0 + speed * t) % (y1 - y0 - 0.2)) + 0.1
            r.location.y = yy; r.keyframe_insert('location', index=1, frame=f)
        for fc in r.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
VARIANTS = {
    'A': dict(shade={'mode': 'hue', 'mul': 0.6, 'dark': 0.85, 'soft': False}, sky='#cdeeff', pal={'grass': '#9fd16b', 'soil': '#c08b62', 'soil2': '#a5734f', 'clay': '#d8ab7e'}),
    'B': dict(shade={'mode': 'hue', 'mul': 0.6, 'dark': 0.80, 'soft': False}, sky='#8fd3ff', pal={'grass': '#5fb83f', 'soil': '#a4673a', 'soil2': '#8a5230', 'clay': '#c08a55'}),
    'C': dict(shade={'mode': 'tint', 'mul': 0.6, 'dark': 0.82, 'soft': True}, sky='#a8dcf7', pal={}),
}
if __name__ == '__main__':
    V = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'A'
    cfg = VARIANTS[V]; SHADE.update(cfg['shade']); PAL.update(cfg['pal'])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = scene_setup(res=(1080, 1920), samples=16, sky=cfg['sky'])
    build_set(); w, rips = water(-0.62)
    exec(open('/tmp/claude-0/v3/build_beaver.py').read().split("if __name__")[0])
    exec(open('/tmp/claude-0/v3/build_wolf.py').read())
    b = make_beaver(); br = bpy.data.objects.new('br', None); sc.collection.objects.link(br)
    for o in b: o.parent = br
    br.location = (-0.75, -0.8, 0.0); br.rotation_euler.z = math.radians(-30)
    wo = make_wolf(); wr = bpy.data.objects.new('wr', None); sc.collection.objects.link(wr)
    for o in wo: o.parent = wr
    wr.location = (1.5, -0.2, RTOP); wr.rotation_euler.z = math.radians(200)
    co, t = camera((0.25, -3.1, 1.75), (0.15, 1.6, -0.35), lens=24)
    sc.render.resolution_percentage = int(__import__('os').environ.get('PCT', '50'))
    key_outlines([1])
    if __import__('os').environ.get('SAVE'):
        sc.render.resolution_percentage = 100; sc.render.fps = 30; F = range(1, 91); sc.frame_start, sc.frame_end = 1, 90
        animate_ripples(rips, Y0, 9.7, F, 30, speed=0.35)
        BX = X0 - 1.2
        for (r, x, L) in BRIPS:
            for f in F:
                tt = (f - 1) / 30; r.location.x = RB - 0.1 - ((RB - 0.1 - x + 0.35 * tt) % (RB - 0.2 - BX)); r.keyframe_insert('location', index=0, frame=f)
            for fc in r.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        key_outlines(F)
        bpy.ops.wm.save_as_mainfile(filepath=__import__('os').environ['SAVE'])
    else:
        sc.render.filepath = f'/tmp/claude-0/v3/pal_{V}.png'; bpy.ops.render.render(write_still=True)
