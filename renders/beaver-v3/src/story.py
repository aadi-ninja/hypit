# Gate 4 storyboard scene: approved look-A set + characters, one frame per shot.
# Build (cloud, no rendering):  blender -b -P story.py      -> storyboard.blend + shots.json in the kit
import bpy, sys, math, random, json, os, bmesh
sys.path.insert(0, '/tmp/claude-0/v3')
from lib3 import *
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
KIT = '/home/user/hypit/renders/beaver-v3/gate4'
os.makedirs(KIT, exist_ok=True)

# ---------- environment (approved look A), deeper bank for the burrow cutaway ----------
src = open('/tmp/claude-0/v3/env.py').read().split('VARIANTS = {')[0]
src = src.replace("TOP, RTOP, BED, BOT = 0.0, -0.10, -0.80, -1.30", "TOP, RTOP, BED, BOT = 0.0, -0.10, -1.60, -2.10")
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(src)
PAL.update({'grass': '#9fd16b', 'soil': '#c08b62', 'soil2': '#a5734f', 'clay': '#d8ab7e'})
sc = scene_setup(res=(1080, 1920), samples=16, sky='#cdeeff'); sc.render.fps = 30
build_set()
exec(open('/tmp/claude-0/v3/build_beaver.py').read().split("if __name__")[0])
exec(open('/tmp/claude-0/v3/build_wolf.py').read())
from rig import build_rig

L0, L1 = -1.35, -0.65            # knee-deep stream, pond after the dam
YC = Y0 + 0.25                    # middle of the cutaway slice (characters stand here)
DAMY0, DAMY1 = 0.7, 1.1
SOIL = MATS['soil']; MUD = toon('mud', '#6a4128'); BUR = toon('burrow', '#5e3a22'); CHIP = toon('chip', '#efc98c')
BARK = toon('bark', '#7a4a2a'); STICK = toon('stick', '#8a5a32'); FRESH = toon('fresh', '#9bbf5a')

def vis(o, f, on):
    o.hide_render = not on; o.hide_viewport = not on
    o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
def constant(o):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------- burrow cavities: one boolean per cavity, switched per shot ----------
def cav_box(name, x0, x1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, Y0 + 0.24, (z0 + z1) / 2)); o = bpy.context.object
    o.name = name; o.scale = (x1 - x0, 0.6, z1 - z0); bpy.ops.object.transform_apply(scale=True)
    m_ = o.modifiers.new('bv', 'BEVEL'); m_.width = 0.08; m_.segments = 5; m_.limit_method = 'NONE'; m_.affect = 'EDGES'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='bv'); return o
def cav_ell(name, cx, cz, rx, rz):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, location=(cx, Y0 + 0.24, cz), rotation=(math.radians(90), 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (rx, rz, 0.3); bpy.ops.object.transform_apply(rotation=True, scale=True)
    # flatten the floor so feet have somewhere to stand
    for v in o.data.vertices: v.co.z = max(v.co.z, cz - rz * 0.82 - cz) if False else v.co.z
    return o
D1C, D1R = (-1.5, -1.12), (0.38, 0.22)
D2C, D2R = (-1.2, -0.40), (0.50, 0.20)
CAV = {
    'T1': cav_box('cav_T1', -1.15, BANK_X + 0.02, -1.32, -1.00),
    'D1': cav_ell('cav_D1', *D1C, *D1R),
    'T2': cav_box('cav_T2', -0.80, BANK_X + 0.45, -1.86, -1.48),      # also digs the trench in the stream bed
    'SL': cav_box('cav_SL', -0.80, -0.52, -1.80, -1.00),
    'SH': cav_box('cav_SH', -0.80, -0.52, -1.05, -0.42),
    'D2': cav_ell('cav_D2', *D2C, *D2R),
    'V': cav_box('cav_V', -1.31, -1.21, -0.25, 0.03),
}
for o in CAV.values():
    o.hide_render = True; o.display_type = 'WIRE'
targets = [bpy.data.objects[n] for n in ('bankL', 'turfL', 'bed')] + [o for o in bpy.data.objects if o.name.startswith('stratum') and o.location.x < 0]
for c in CAV.values():
    c.data.materials.clear()
    for _ in range(3): c.data.materials.append(BUR)
    for pl in c.data.polygons: pl.material_index = 2
    c.hide_viewport = True
for t in targets:
    while len(t.data.materials) < 2: t.data.materials.append(t.data.materials[0])
    t.data.materials.append(BUR)
MODS = {}
for t in targets:
    for k, c in CAV.items():
        m = t.modifiers.new('cut_' + k, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
        try: m.material_mode = 'INDEX'
        except Exception: pass
        MODS.setdefault(k, []).append(m)
for t in targets:   # cut first, then draw the ink shell
    bpy.context.view_layer.objects.active = t
    if 'ink' in t.modifiers: bpy.ops.object.modifier_move_to_index(modifier='ink', index=len(t.modifiers) - 1)
# front-face pebbles/roots that would float in a hole
def in_cav(p):
    for k, c in CAV.items():
        bb = [c.matrix_world @ Vector(v) for v in c.bound_box]
        if min(v.x for v in bb) - 0.05 < p.x < max(v.x for v in bb) + 0.05 and min(v.z for v in bb) - 0.05 < p.z < max(v.z for v in bb) + 0.05: return True
    return False
for o in list(bpy.data.objects):
    if (o.name.startswith('pebble') or o.name.startswith('root')) and o.location.x < BANK_X and in_cav(o.location):
        bpy.data.objects.remove(o)
def cav_state(f, opened):
    for k, ms in MODS.items():
        for m in ms:
            m.show_render = m.show_viewport = (k in opened)
            m.keyframe_insert('show_render', frame=f); m.keyframe_insert('show_viewport', frame=f)

# ---------- water: pond (rises), downstream, water inside the burrow ----------
def wmat(name, alpha, col='#3aa0ec'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = (*srgb(col), 1); mx.inputs[0].default_value = alpha
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m
def tintmat(name, col, glow, amt):
    """see-through water that tints what's behind it blue (multiply), with a little blue glow"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); ad = nt.nodes.new('ShaderNodeAddShader')
    t.inputs[0].default_value = (*srgb(col), 1); e.inputs[0].default_value = (*srgb(glow), 1); e.inputs[1].default_value = amt
    nt.links.new(t.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m
WTOP = wmat('wtop', 0.82); WSIDE = tintmat('wside', '#c8e8ff', '#3aa6f0', 0.10); WIN = tintmat('win', '#b4ddff', '#3aa6f0', 0.14)
def wbox(name, x0, x1, y0, y1, z0):
    """unit-height water box (scale z to set level); top face opaque, sides see-through for the cutaway"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    for fc in bm.faces: fc.material_index = 0 if fc.normal.z > 0.5 else 1
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(WTOP); me.materials.append(WSIDE)
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, z0); o.scale = (x1 - x0, y1 - y0, 0.01); return o
pond = wbox('pond', BANK_X + 0.001, RB - 0.001, Y0, DAMY0 + 0.2, BED)
down = wbox('down', BANK_X + 0.001, RB - 0.001, DAMY0 + 0.2, Y1, BED); down.scale.z = L0 - BED
trench_w = wbox('trench_w', BANK_X + 0.001, BANK_X + 0.45, Y0, Y0 + 0.5, -1.86)
def level(o, f, z, base):
    o.scale.z = max(z - base, 0.001); o.keyframe_insert('scale', index=2, frame=f)
RIPS = []
for i in range(40):
    r = prim('plane', 'ripple', (random.uniform(BANK_X + 0.08, RB - 0.08), random.uniform(Y0 + 0.1, DAMY0 - 0.1), L0 + 0.003), (0.006, random.uniform(0.04, 0.1), 1), toon('ripple', '#d8f1ff', emit=True)); RIPS.append(r)
for i in range(40):
    prim('plane', 'ripple', (random.uniform(BANK_X + 0.08, RB - 0.08), random.uniform(DAMY0 + 0.6, 9.4), L0 + 0.003), (0.006, random.uniform(0.04, 0.1), 1), toon('ripple', '#d8f1ff', emit=True))
# water inside the burrow (flooded shots)
def inbox(name, x0, x1, z0, z1):
    o = wbox(name, x0, x1, Y0, Y0 + 0.5, z0); o.data.materials[0] = WIN; o.data.materials[1] = WIN; o.scale.z = z1 - z0; return o
def union_water(name, rects):
    """one water body filling several cavity boxes (no overlapping slabs)"""
    objs = []
    for (x0, x1, z0, z1) in rects:
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, Y0 + 0.25, (z0 + z1) / 2)); o = bpy.context.object
        o.scale = (x1 - x0, 0.497, z1 - z0); bpy.ops.object.transform_apply(scale=True)
        m_ = o.modifiers.new('bv', 'BEVEL'); m_.width = 0.07; m_.segments = 5; m_.limit_method = 'NONE'
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='bv'); objs.append(o)
    base = objs[0]; base.name = name
    for o in objs[1:]:
        m = base.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.object = o; m.solver = 'EXACT'
        bpy.context.view_layer.objects.active = base; bpy.ops.object.modifier_apply(modifier='u'); bpy.data.objects.remove(o)
    base.data.materials.append(WIN); outline(base, 0.003); return base
FLOOD = [union_water('fl_new', [(-0.80, BANK_X, -1.86, -1.48), (-0.80, -0.52, -1.86, L1 - 0.002), (-1.15, -0.38, -1.32, -1.00)])]
FLOOD_OLD = union_water('fl_old', [(-1.15, BANK_X, -1.32, -1.00)])
def inell(name, ztop):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, location=(D1C[0], Y0 + 0.25, D1C[1]), rotation=(math.radians(90), 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (D1R[0] * 0.985, D1R[1] * 0.985, 0.25); bpy.ops.object.transform_apply(rotation=True, scale=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(D1C[0], Y0 + 0.25, (D1C[1] - 0.3 + ztop) / 2)); cb = bpy.context.object
    cb.scale = (1.0, 0.6, ztop - (D1C[1] - 0.3)); bpy.ops.object.transform_apply(scale=True)
    m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'INTERSECT'; m.object = cb; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='cut'); bpy.data.objects.remove(cb)
    o.data.materials.append(WIN); return o
PUDDLE = inell('puddle', -1.22)
D1FULL = inell('d1full', -0.90)

# ---------- props ----------
PROPS = {}
def group(name):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); PROPS[name] = e; return e
def stick(p, length, r, rot, mat=STICK, parent=None, line=0.003):
    o = prim('cylinder', 'stick', p, (r, r, length / 2), mat, rot=rot, vertices=7); outline(o, line)
    if parent: o.parent = parent
    return o
# old-door mud plug
plug = group('plug'); o = box('plugbox', -0.38, BANK_X + 0.01, Y0 - 0.002, Y0 + 0.5, -1.32, -1.00, MUD, line=0.004); o.parent = plug
# dam: sticks with a build order, mud patches, leaks
dam_sticks = []
random.seed(11)
for i in range(240):
    u = random.random(); zt = BED + (L1 + 0.1 - BED) * u
    half = 0.22 * (1 - u) + 0.06
    p = (random.uniform(BANK_X + 0.02, RB - 0.02), (DAMY0 + DAMY1) / 2 + random.uniform(-half, half), zt)
    rot = (random.uniform(-0.3, 0.3), math.radians(90) + random.uniform(-0.5, 0.5), random.uniform(-0.6, 0.6))
    s = stick(p, random.uniform(0.25, 0.6), random.uniform(0.014, 0.028), rot, mat=random.choice([STICK, BARK, toon('stick2', '#a06a3c')]))
    dam_sticks.append((u, s))
dam_mud = []
for i in range(60):
    u = random.random(); zt = BED + (L1 + 0.05 - BED) * u; half = 0.22 * (1 - u) + 0.05
    b = prim('ico_sphere', 'mudpatch', (random.uniform(BANK_X + 0.05, RB - 0.05), DAMY0 + random.uniform(-0.02, 0.05) + (0.2 - half), zt), (0.09, 0.04, 0.06), MUD, subdivisions=2)
    disp(b, 0.02, 0.05); outline(b, 0.004); dam_mud.append((u, b))
leaks = group('leaks')
for i, x in enumerate((BANK_X + 0.25, 0.30, RB - 0.2)):
    j = prim('cone', 'leak', (x, DAMY1 + 0.12, -1.0 - 0.1 * i), (0.035, 0.035, 0.16), toon('leakw', '#bfe8ff', emit=True), rot=(math.radians(-80), 0, 0), vertices=10)
    outline(j, 0.003); j.parent = leaks
# hero aspen the beaver fells (pivot at its base)
HT = (-0.95, 0.75, TOP)
tree = group('hero_tree'); tree.location = HT
tr = prim('cylinder', 'htrunk', (HT[0], HT[1], 0.6), (0.06, 0.06, 0.6), toon('trunk#e8e2d6', '#e8e2d6'), vertices=12); outline(tr, 0.006); tr.parent = tree
for i in range(5):
    a = i * 2.1; c = prim('ico_sphere', 'hleaf', (HT[0] + math.cos(a) * 0.2, HT[1] + math.sin(a) * 0.2, 1.3 + random.uniform(-0.05, 0.1)), (0.28, 0.28, 0.24), toon('leaf#7cc45c', '#7cc45c'), subdivisions=3)
    disp(c, 0.04, 0.15); outline(c, 0.008); c.parent = tree
for o in tree.children: o.matrix_parent_inverse = tree.matrix_world.inverted()
hstump = group('hero_stump')
s1 = prim('cylinder', 'hst', (HT[0], HT[1], 0.05), (0.06, 0.06, 0.05), toon('trunk#e8e2d6', '#e8e2d6'), vertices=12); outline(s1, 0.005); s1.parent = hstump
s2 = prim('cone', 'hst2', (HT[0], HT[1], 0.12), (0.06, 0.06, 0.03), toon('chew', '#f2c27a'), vertices=12); s2.parent = hstump
chips_ground = group('chips_ground')
for i in range(14):
    c = prim('cube', 'chip', (HT[0] + random.uniform(-0.15, 0.15), HT[1] + random.uniform(-0.15, 0.15), 0.01), (0.015, 0.008, 0.004), CHIP); c.parent = chips_ground
# a branch the beaver drags / carries
def make_branch(name, length=0.7):
    g = group(name)
    stick((0, 0, 0), length, 0.022, (0, math.radians(90), 0), mat=BARK, parent=g)
    for k in range(4):
        x = -length / 2 + 0.15 + k * 0.15
        stick((x, 0.05, 0.02), 0.18, 0.009, (math.radians(70), 0, random.uniform(-0.5, 0.5)), mat=BARK, parent=g, line=0.002)
        lf = prim('ico_sphere', 'bleaf', (x, 0.12, 0.05), (0.06, 0.05, 0.04), toon('leaf#7cc45c', '#7cc45c'), subdivisions=2); outline(lf, 0.003); lf.parent = g
    return g
drag_branch = make_branch('drag_branch')
mudball = group('mudball'); mb = prim('ico_sphere', 'mb', (0, 0, 0), (0.05, 0.05, 0.045), MUD, subdivisions=2); outline(mb, 0.003); mb.parent = mudball
# wood chips in the new den
den_chips = group('den_chips')
for i in range(70):
    x = random.uniform(D2C[0] - 0.42, D2C[0] + 0.42); dz = D2R[1] * math.sqrt(max(0, 1 - ((x - D2C[0]) / D2R[0]) ** 2))
    c = prim('cube', 'dchip', (x, Y0 + random.uniform(0.03, 0.47), D2C[1] - dz + 0.012), (0.02, 0.01, 0.005), CHIP, rot=(0, 0, random.uniform(0, 3.14))); c.parent = den_chips
# stale air haze
stale = group('stale')
for i, (x, z) in enumerate(((-1.5, -0.33), (-1.25, -0.28), (-1.0, -0.33))):
    for k in range(2):
        w = prim('torus', 'stalewisp', (x + k * 0.045, Y0 + 0.02, z + k * 0.03), (0.022, 0.022, 0.022), toon('stalew', '#8fae3a', emit=True), major_radius=1, minor_radius=0.18, rot=(math.radians(90), 0, 0))
        w.parent = stale
# vent stick pile on the surface + air wisps
pile = group('vent_pile')
for i in range(26):
    a = random.uniform(0, math.pi); stick((-1.26 + random.uniform(-0.06, 0.06), Y0 + 0.24 + random.uniform(-0.06, 0.06), 0.02 + i * 0.006), random.uniform(0.25, 0.4), 0.012,
                                          (0, math.radians(90), a), mat=random.choice([STICK, BARK]), parent=pile)
wisps = group('wisps')
for i in range(3):
    w = prim('torus', 'wisp', (-1.26 + (i - 1) * 0.07, Y0 + 0.24, 0.25 + i * 0.08), (0.04, 0.04, 0.04), toon('wisp', '#ffffff', emit=True), major_radius=1, minor_radius=0.12,
             rot=(math.radians(90), 0, 0)); w.parent = wisps
# food cache: branches stuck in the pond mud right outside the new door
cache = group('cache')
cache_sticks = []
for i in range(11):
    x = BANK_X + 0.3 + random.uniform(0, 0.45); y = Y0 + 0.08 + random.uniform(0, 0.5); h = random.uniform(0.6, 0.8)
    g = stick((x, y, BED + h / 2), h, 0.022, (random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35), 0), mat=BARK, parent=cache)
    for k in range(3):
        lf = prim('ico_sphere', 'cleaf', (x + random.uniform(-0.08, 0.08), y + random.uniform(-0.08, 0.08), BED + h * random.uniform(0.6, 1.0)), (0.05, 0.04, 0.035), FRESH, subdivisions=2); lf.parent = cache
    cache_sticks.append(g)
# ice and snow
ice = group('ice')
for (y0_, y1_, z) in ((Y0, DAMY0 + 0.2, L1), (DAMY0 + 0.2, Y1, L0)):
    o = box('iceslab', BANK_X, RB, y0_, y1_, z - 0.03, z + 0.035, toon('ice', '#e4f4ff'), line=0.004); o.parent = ice
    for k in range(6):
        cr = prim('plane', 'crack', (random.uniform(BANK_X + 0.1, RB - 0.1), random.uniform(y0_ + 0.2, min(y1_, 9) - 0.2), z + 0.037), (0.004, random.uniform(0.06, 0.18), 1), toon('crack', '#9cc6e4', emit=True), rot=(0, 0, random.uniform(-1, 1))); cr.parent = ice
snow = group('snow')
for (x0, x1, z) in ((X0, BANK_X, TOP), (RB, X1, RTOP)):
    o = box('snowcap', x0, x1, Y0, 9.6, z, z + 0.02, toon('snow', '#f7fbff'), line=0.004); o.parent = snow
night_stars = group('night')   # (night is done with exposure + sky colour)

# ---------- characters ----------
def decimate(o, r):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = r
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0); bpy.ops.object.modifier_apply(modifier='dec')
DARK = toon('eye', '#141010', emit=True)
def arc(name, loc, r, up, s=1.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.22, major_segments=24, minor_segments=6, location=loc, rotation=(0, math.radians(90), 0))
    o = bpy.context.object; o.name = name; me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    kill = [v for v in bm.verts if (v.co.x < -0.0001 if up else v.co.x > 0.0001)]   # local x is world z after the y-rotation
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free(); me.materials.append(DARK); return o
def moods(name, eye_pos, eye_r, brow_dy, H=lambda c: c, s=1.0):
    """expression props; keyed per shot: neutral, scared, determined, happy, sleep"""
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
    P = make_beaver(name); body, tail = P[0], P[1]; decimate(body, 0.4)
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
    ao, tg = build_rig(name, [body], B, Lg, [(tail, 'tail')] + [(o, 'head') for o in P[2:] + extra])
    eyes = [o for o in P[2:] if o.name.startswith(name + '_eye') or o.name.startswith(name + '_hl')]
    return ao, tg, M, eyes
def rig_wolf_m():
    P = make_wolf(); body = P[0]; decimate(body, 0.35)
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
    ao, tg = build_rig('wolf', [body], B, Lg, [(o, 'head') for o in P[1:] + extra])
    eyes = [o for o in P[1:] if '_eye' in o.name or '_pupil' in o.name or '_hl' in o.name]
    return ao, tg, M, eyes
def flat_feet(ao, names):
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for b in ao.data.edit_bones:
        if b.name[:-1] in names: b.use_inherit_rotation = False
    bpy.ops.object.mode_set(mode='OBJECT')
BA, BT, BM, BE = rig_beaver_m(); flat_feet(BA, ('fh', 'hf'))
WA, WT, WM, WE = rig_wolf_m(); flat_feet(WA, ('fp', 'hp'))
for ao in (BA, WA):
    for pb in ao.pose.bones: pb.rotation_mode = 'XYZ'
# kits: static, three of them, each with its own expression props
KITS = []
for i in range(3):
    P = make_beaver('kit%d' % i, tag='kit', hs=1.3)
    H = lambda c: (0.20 + (c[0] - 0.20) * 1.3, c[1] * 1.3, 0.19 + (c[2] - 0.19) * 1.3)
    E = lambda sgn: H((0.355, sgn * 0.066, 0.248))
    M = moods('kit%d' % i, E, 0.022, 0.034, s=1.3)
    root = bpy.data.objects.new('kitroot%d' % i, None); sc.collection.objects.link(root)
    for o in P + [o for v in M.values() for o in v]: o.parent = root
    root.scale = (0.45,) * 3
    eyes = [o for o in P if '_eye' in o.name or '_hl' in o.name]
    KITS.append((root, M, eyes, P))

# ---------- posing helpers ----------
def calib(ao, bone):
    """sign of local-x rotation that pitches a bone's tail downward"""
    pb = ao.pose.bones[bone]; bpy.context.view_layer.update(); z0 = (ao.matrix_world @ pb.tail).z
    pb.rotation_euler.x = 0.3; bpy.context.view_layer.update(); z1 = (ao.matrix_world @ pb.tail).z; pb.rotation_euler.x = 0; bpy.context.view_layer.update()
    return 1 if z1 < z0 else -1
PITCH = {('b', 'head'): calib(BA, 'head'), ('b', 'chest'): calib(BA, 'chest'), ('b', 'tail'): calib(BA, 'tail'),
         ('w', 'neck'): calib(WA, 'neck'), ('w', 'head'): calib(WA, 'head'), ('w', 'chest'): calib(WA, 'chest'), ('w', 'tail1'): calib(WA, 'tail1')}
WALK = {'HL': 0.0, 'FL': 0.25, 'HR': 0.5, 'FR': 0.75}
def place(ao, tg, who, f, pos, head, u=None, stride=0.5, lift=0.05, pitch=None, yaw=None, feet=None, hide=False):
    """pose a rig for one frame. pos = ground point under the body, head = heading (rad, 0 = +x).
    u: walk phase (None = standing). pitch/yaw: {bone: degrees down / sideways}. feet: {leg: (dx, dy, dz)} extra offsets."""
    pitch = pitch or {}; yaw = yaw or {}; feet = feet or {}
    ao.location = pos; ao.rotation_euler = (0, 0, head); ao.keyframe_insert('location', frame=f); ao.keyframe_insert('rotation_euler', frame=f)
    for pb in ao.pose.bones:
        key = (who, pb.name); d = pitch.get(pb.name, 0.0)
        pb.rotation_euler = (math.radians(d) * PITCH.get(key, 1), 0, math.radians(yaw.get(pb.name, 0.0)))
        pb.keyframe_insert('rotation_euler', frame=f)
    R = Matrix.Rotation(head, 3, 'Z')
    for ln, (t, rest) in tg.items():
        off, up = 0.0, 0.0
        if u is not None:
            uu = (u + WALK[ln]) % 1.0; duty = 0.62; D = duty * stride
            if uu < duty: off = D / 2 - (uu / duty) * D
            else: s_ = (uu - duty) / (1 - duty); off = -D / 2 + s_ * D; up = lift * math.sin(math.pi * s_)
        dx, dy, dz = feet.get(ln, (0, 0, 0))
        w = Vector(pos) + R @ Vector((rest.x + off + dx, rest.y + dy, rest.z + dz)); w.z = pos[2] + rest.z + up + dz + 0.004
        t.location = w; t.keyframe_insert('location', frame=f)
    for o in [ao] + [c for c in ao.children]:
        vis(o, f, not hide)
def mood(M, eyes, f, m):
    for k, objs in M.items():
        on = (k == 'brow_scared' and m == 'scared') or (k == 'brow_det' and m in ('determined', 'angry')) or (k == m)
        for o in objs: vis(o, f, on)
    for o in eyes: vis(o, f, m not in ('happy', 'sleep'))
PARK = (6.0, -6.0, 0.0)

# ---------- shots (times locked to the slowed voiceover, seconds) ----------
def D1floor(x): return D1C[1] - D1R[1] * math.sqrt(max(0, 1 - ((x - D1C[0]) / D1R[0]) ** 2)) + 0.01
def D2floor(x): return D2C[1] - D2R[1] * math.sqrt(max(0, 1 - ((x - D2C[0]) / D2R[0]) ** 2)) + 0.02
VW = 0.675            # visible width per metre of distance (30 mm lens, portrait frame)
def C(xc, zc, w, side=0.20, lift=0.12):
    """cutaway camera: faces the cross-section, a little from the right and above, frame w metres wide"""
    d = w / VW; return ((xc + side * d, Y0 - d * 0.93, zc + lift * d), (xc, YC, zc), 30)
def Hh(xc, yc, zc, w, back=-1):
    """high three-quarter camera (bru3D): from the front-right and above, frame w metres wide"""
    d = w / VW; v = Vector((0.25, 0.70 * back, 0.85)).normalized() * d
    return ((xc + v.x, yc + v.y, zc + v.z), (xc, yc, zc), 30)
S = []
def shot(t, txt, cam, **k): S.append(dict(t=t, txt=txt, cam=cam, **k))
DEG = math.radians
WOLF_DOOR = dict(pos=(0.25, YC + 0.35, BED), head=DEG(215), pitch={'neck': 55, 'head': 10, 'chest': 8})
# 1-4 hook
shot(0.00, 'Beaver digs into the riverbank, just above the knee-deep stream', C(-0.35, -1.2, 1.8), cav=['T1'],
     beaver=dict(pos=(-0.62, YC, -1.32), head=math.pi, pitch={'head': 15}), bmood='determined')
shot(1.30, 'Cutaway: the tunnel runs into the bank', C(-0.9, -1.15, 1.6), cav=['T1', 'D1'],
     beaver=dict(pos=(-1.25, YC, D1floor(-1.25)), head=math.pi, pitch={'head': 20}), bmood='determined')
shot(2.86, 'The tunnel mouth: a front door', C(-0.3, -1.2, 1.2), cav=['T1', 'D1'],
     beaver=dict(pos=(-0.62, YC, -1.32), head=0.0), bmood='happy')
shot(4.62, 'A home: kits curled up in the den', C(-1.2, -1.12, 1.5), cav=['T1', 'D1'],
     beaver=dict(pos=(-0.85, YC, -1.32), head=math.pi), bmood='happy', kits=[('D1', -1.66, 'sleep'), ('D1', -1.42, 'sleep')])
# 5-11 threat
shot(7.05, 'But a wolf on the far bank', Hh(1.2, -0.6, RTOP + 0.4, 2.0), cav=['T1', 'D1'],
     wolf=dict(pos=(1.5, -0.5, RTOP), head=DEG(200), pitch={'neck': 10}), wmood='determined')
shot(8.60, 'He can easily find the door', Hh(0.6, -0.9, -0.5, 2.8), cav=['T1', 'D1'],
     wolf=dict(pos=(1.35, -0.6, RTOP), head=DEG(205), pitch={'neck': 25, 'head': 10}), wmood='determined')
shot(10.66, 'The stream is only knee-deep', C(0.3, -1.1, 1.9), cav=['T1', 'D1'],
     wolf=dict(pos=(0.3, YC + 0.75, BED), head=DEG(90)), wmood='neutral')
shot(12.90, 'The door sits right above the water', C(-0.25, -1.25, 1.1), cav=['T1', 'D1'])
shot(14.75, 'Babies sleeping just inside', C(-1.45, -1.12, 1.2), cav=['T1', 'D1'],
     kits=[('D1', -1.68, 'sleep'), ('D1', -1.46, 'sleep'), ('D1', -1.25, 'sleep')])
shot(17.74, 'One night, the wolf walks right up', Hh(0.2, -0.6, -1.0, 2.2), night=True, cav=['T1', 'D1'],
     wolf=dict(pos=(0.3, -0.1, BED), head=DEG(255), u=0.3, stride=0.72, lift=0.06), wmood='angry')
shot(19.50, 'KEY BEAT: he sticks his head in; family terrified', C(-0.6, -1.12, 2.8), night=True, cav=['T1', 'D1'],
     wolf=WOLF_DOOR, wmood='angry', beaver=dict(pos=(-1.42, YC, D1floor(-1.42)), head=0.0), bmood='scared',
     kits=[('D1', -1.78, 'scared'), ('D1', -1.64, 'scared')])
# 12-17 dam
shot(21.63, 'So the beaver chews through an aspen', Hh(-0.88, 0.5, 0.3, 1.3), cav=['T1', 'D1'],
     beaver=dict(pos=(-0.76, 0.42, TOP), head=DEG(150), pitch={'head': -10}), bmood='determined', chips_ground=True)
shot(22.80, 'The tree topples into the stream', Hh(-0.7, 0.5, 0.2, 2.5), tree='falling', cav=['T1', 'D1'],
     beaver=dict(pos=(-1.35, 0.0, TOP), head=DEG(30)), bmood='scared', chips_ground=True)
shot(24.15, 'Drags the branches into the stream', Hh(0.2, 0.3, L0, 1.7), tree='down', cav=['T1', 'D1'],
     beaver=dict(pos=(0.25, 0.15, L0 - 0.2), head=DEG(90), swim=True), bmood='determined', branch=((0.25, 0.65, L0 + 0.02), 0.2))
shot(26.15, 'Piles them up from bank to bank', Hh(0.25, 0.55, L0, 1.7), tree='down', dam=0.55, cav=['T1', 'D1'],
     beaver=dict(pos=(0.45, 0.25, L0 - 0.2), head=DEG(90), swim=True), bmood='determined', branch=((0.4, 0.62, L0 + 0.05), 0.0))
shot(28.33, 'And the water starts to rise', Hh(0.3, 0.4, -1.1, 2.4), tree='down', dam=1.0, L=-1.0, cav=['T1', 'D1'])
shot(30.51, "LABEL: That's the dam", Hh(0.3, 0.7, -0.95, 2.0), tree='down', dam=1.0, L=-0.85, label=('THE DAM', (0.3, 0.9, -0.75)), cav=['T1', 'D1'],
     beaver=dict(pos=(0.25, 0.25, -0.85 - 0.22), head=DEG(80), swim=True), bmood='happy')
# 18-23 mud seal
shot(31.60, 'But the stream keeps pushing', Hh(0.3, 0.75, -0.85, 1.4), tree='down', dam=1.0, L=-0.75, cav=['T1', 'D1'])
shot(33.67, 'Water squirts through the gaps', Hh(0.3, 1.15, -1.15, 1.6, back=1), tree='down', dam=1.0, L=-0.75, leaks=True, cav=['T1', 'D1'],
     beaver=dict(pos=(0.5, 0.45, -0.75 - 0.22), head=DEG(-90), swim=True), bmood='scared')
shot(35.20, 'Close on a leak', Hh(0.3, 1.2, -1.1, 0.9, back=1), tree='down', dam=1.0, L=-0.75, leaks=True, cav=['T1', 'D1'])
shot(37.12, 'So he packs mud and stones into the gaps', Hh(0.3, 0.6, -0.8, 1.2), tree='down', dam=1.0, mud=0.5, L=-0.75, leaks=True, cav=['T1', 'D1'],
     beaver=dict(pos=(0.2, 0.3, -0.75 - 0.22), head=DEG(90), swim=True), bmood='determined', mudball=(0.24, 0.62, -0.73))
shot(38.62, 'Until it goes quiet', Hh(0.3, 1.15, -1.15, 1.6, back=1), tree='down', dam=1.0, mud=1.0, L=-0.70, cav=['T1', 'D1'])
shot(41.49, "LABEL: That's the mud seal", Hh(0.3, 0.7, -0.9, 1.6), tree='down', dam=1.0, mud=1.0, L=-0.68, label=('MUD SEAL', (0.3, 0.72, -0.85)), cav=['T1', 'D1'],
     beaver=dict(pos=(0.15, 0.2, -0.68 - 0.22), head=DEG(70), swim=True), bmood='happy')
# 24-31 underwater entrance
AFTER = dict(tree='down', dam=1.0, mud=1.0, L=L1)
OPEN2 = ['T1', 'D1', 'T2', 'SL']
shot(42.90, 'Now the pond is deep: the old door is under water', C(-0.45, -1.0, 2.2), cav=['T1', 'D1'], flood_old=True, **AFTER)
shot(44.62, 'He plugs the old door with mud', C(-0.5, -1.15, 1.2), cav=['T1', 'D1'], plug=True, **AFTER,
     beaver=dict(pos=(-0.9, YC, -1.32), head=0.0, pitch={'head': 10}), bmood='determined')
shot(46.00, 'And digs a new tunnel lower down', C(-0.45, -1.45, 1.3), cav=OPEN2, plug=True, **AFTER,
     beaver=dict(pos=(-0.66, YC, -1.84), head=0.0, pitch={'head': 10}), bmood='determined')
shot(48.40, 'It opens at the bottom of the pond', C(-0.05, -1.55, 1.4), cav=OPEN2, plug=True, **AFTER,
     beaver=dict(pos=(0.15, YC, -1.83), head=math.pi, swim=True), bmood='happy')
shot(50.15, 'The wolf would have to swim down', Hh(0.7, -0.8, -0.2, 2.6), cav=OPEN2, plug=True, **AFTER,
     wolf=dict(pos=(1.15, -0.8, RTOP), head=DEG(185), pitch={'neck': 45, 'head': 15}), wmood='neutral')
shot(52.04, 'In the dark, holding his breath', C(0.85, -0.8, 2.3), cav=OPEN2, plug=True, night=True, **AFTER,
     wolf=dict(pos=(1.2, YC + 0.3, RTOP), head=DEG(185), pitch={'neck': 50, 'head': 15}), wmood='scared')
shot(54.24, "Which he won't do: the wolf turns away", Hh(1.75, -0.55, RTOP + 0.4, 2.0), cav=OPEN2, plug=True, **AFTER,
     wolf=dict(pos=(1.45, -0.6, RTOP), head=DEG(20), u=0.5, stride=0.72, lift=0.06), wmood='scared')
shot(55.50, "LABEL: That's an underwater entrance", C(-0.2, -1.45, 1.6), cav=OPEN2, plug=True, **AFTER,
     label=('UNDERWATER ENTRANCE', (-0.05, YC, -1.65)), beaver=dict(pos=(-0.15, YC, -1.84), head=math.pi, swim=True), bmood='happy')
# 32-38 dry den
shot(57.78, 'But water fills the tunnel', C(-1.0, -1.25, 1.9), cav=OPEN2, plug=True, flood=True, **AFTER,
     beaver=dict(pos=(-1.55, YC, D1floor(-1.55)), head=0.0), bmood='scared')
shot(59.89, 'The babies are sleeping in a puddle', C(-1.45, -1.12, 1.2), cav=OPEN2, plug=True, flood=True, puddle=True, **AFTER,
     kits=[('D1', -1.66, 'scared'), ('D1', -1.38, 'scared')])
OPEN3 = OPEN2 + ['SH', 'D2']
shot(62.00, 'So he digs the room up higher', C(-1.0, -0.8, 1.8), cav=OPEN3, plug=True, flood=True, puddle=True, **AFTER,
     beaver=dict(pos=(-1.1, YC, D2floor(-1.1)), head=math.pi, pitch={'head': -10}), bmood='determined')
shot(63.93, 'Above the waterline', C(-0.9, -0.75, 2.0), cav=OPEN3, plug=True, flood=True, d1full=True, **AFTER, waterline=True,
     beaver=dict(pos=(-1.35, YC, D2floor(-1.35)), head=0.0), bmood='happy')
shot(65.30, 'He shreds wood into soft chips', C(-1.2, -0.45, 1.3), cav=OPEN3, plug=True, flood=True, d1full=True, chips=True, **AFTER,
     beaver=dict(pos=(-1.15, YC, D2floor(-1.15)), head=math.pi, pitch={'head': 10}), bmood='determined')
shot(66.73, 'Chips soak up every drip', C(-1.2, -0.45, 1.2), cav=OPEN3, plug=True, flood=True, d1full=True, chips=True, **AFTER,
     kits=[('D2', -1.38, 'happy'), ('D2', -1.12, 'happy')])
shot(69.12, "LABEL: That's the dry den", C(-1.15, -0.5, 1.7), cav=OPEN3, plug=True, flood=True, d1full=True, chips=True, **AFTER,
     label=('DRY DEN', (-1.2, YC, -0.32)), beaver=dict(pos=(-0.95, YC, D2floor(-0.95)), head=math.pi), bmood='happy', kits=[('D2', -1.45, 'happy'), ('D2', -1.22, 'happy')])
# 39-45 air vent
DEN = dict(cav=OPEN3, plug=True, flood=True, d1full=True, chips=True, **AFTER)
FAM = dict(beaver=dict(pos=(-0.92, YC, D2floor(-0.92)), head=math.pi), kits=[('D2', -1.5, 'happy'), ('D2', -1.3, 'happy'), ('D2', -1.12, 'happy')])
VEN = {**DEN, 'cav': OPEN3 + ['V']}
shot(70.60, 'But the den is sealed with mud', C(-1.2, -0.4, 1.7), **DEN, **FAM, bmood='neutral')
shot(72.66, 'The whole family breathing inside', C(-1.2, -0.45, 1.2), **DEN, beaver=FAM['beaver'], bmood='neutral',
     kits=[('D2', -1.5, 'neutral'), ('D2', -1.3, 'neutral'), ('D2', -1.12, 'neutral')])
shot(74.95, 'The air goes stale', C(-1.2, -0.45, 1.2), **DEN, stale=True, beaver=FAM['beaver'], bmood='scared',
     kits=[('D2', -1.5, 'sleep'), ('D2', -1.3, 'sleep'), ('D2', -1.12, 'scared')])
shot(76.40, 'So he digs a small hole up to the surface', C(-1.25, -0.25, 1.2), **VEN,
     beaver=dict(pos=(-1.42, YC, D2floor(-1.42)), head=0.0, pitch={'head': -28, 'chest': -8}), bmood='determined')
shot(79.30, 'And covers it with a pile of sticks', Hh(-1.2, YC + 0.05, 0.1, 1.3), **VEN, pile=True,
     beaver=dict(pos=(-0.92, YC - 0.02, TOP), head=DEG(170)), bmood='determined', branch=((-1.12, YC - 0.05, 0.06), 0.4))
shot(81.08, 'So air can get through', C(-1.25, -0.2, 1.4), **VEN, pile=True, wisps=True, **FAM, bmood='happy')
shot(82.50, "But paws can't", C(-1.45, -0.15, 2.0), **VEN, pile=True,
     wolf=dict(pos=(-1.75, YC + 0.05, TOP), head=0.0, pitch={'neck': 30}, feet={'FL': (0.18, 0.0, 0.06)}), wmood='angry', **FAM, bmood='neutral')
shot(84.00, "LABEL: That's a natural air vent", C(-1.25, -0.25, 1.6), **VEN, pile=True, wisps=True,
     label=('AIR VENT', (-1.26, YC, -0.1)), **FAM, bmood='happy')
# 46-57 winter
V_ = {**VEN, 'pile': True}
shot(86.15, 'But then winter comes', Hh(0.0, 0.5, -0.5, 3.2), **V_, season='winter', snow=True)
shot(88.26, 'The pond freezes', Hh(0.3, -0.2, L1, 1.8), **V_, season='winter', snow=True, ice=True)
shot(90.00, 'The trees they eat are on the other side of the ice', C(0.3, -1.05, 1.6), **V_, season='winter', snow=True, ice=True,
     beaver=dict(pos=(0.3, YC + 0.2, -1.05), head=DEG(80), swim=True, pitch={'head': -25}), bmood='scared')
shot(92.81, 'So in the fall, he drags branches into the pond', Hh(0.3, -0.5, L1, 1.6), **V_, season='fall',
     beaver=dict(pos=(0.3, -0.7, L1 - 0.22), head=DEG(-100), swim=True), bmood='determined', branch=((0.32, -0.25, L1 + 0.02), 1.3), cache=0.3)
shot(94.40, 'Sinks them down to the bottom', C(0.2, -1.15, 1.4), **V_, season='fall', cache=0.6,
     beaver=dict(pos=(0.25, YC + 0.25, -1.15), head=DEG(-150), swim=True, pitch={'chest': 30}), bmood='determined')
shot(95.69, 'And jams them into the mud', C(0.3, -1.35, 1.2), **V_, season='fall', cache=0.85,
     beaver=dict(pos=(0.5, YC + 0.3, -1.4), head=math.pi, swim=True, pitch={'chest': 35}), bmood='determined')
shot(97.38, 'Right outside the door', C(0.0, -1.2, 1.9), **V_, season='fall', cache=1.0)
shot(98.90, 'The bark stays fresh for months', C(0.35, -1.25, 0.9), **V_, season='winter', snow=True, ice=True, cache=1.0)
shot(101.16, 'All winter, he swims out under the ice', C(0.1, -1.0, 1.6), **V_, season='winter', snow=True, ice=True, cache=1.0,
     beaver=dict(pos=(0.05, YC + 0.1, -1.2), head=0.0, swim=True), bmood='happy')
shot(102.70, '...to eat', C(0.35, -1.15, 1.0), **V_, season='winter', snow=True, ice=True, cache=1.0,
     beaver=dict(pos=(0.3, YC + 0.15, -1.35), head=DEG(20), swim=True, pitch={'head': -15}), bmood='happy')
shot(104.68, 'Up on the ice, the wolf walks right over them', C(-0.4, -0.6, 2.4), **V_, season='winter', snow=True, ice=True, cache=1.0,
     wolf=dict(pos=(0.3, YC + 0.75, L1 + 0.035), head=DEG(90), u=0.2, stride=0.72, lift=0.06), wmood='neutral',
     kits=[('D2', -1.45, 'happy'), ('D2', -1.2, 'happy')], beaver=dict(pos=(-0.92, YC, D2floor(-0.92)), head=math.pi), bmood='happy')
shot(106.90, "And never knows they're there", C(-0.5, -0.4, 3.0), **V_, season='winter', snow=True, ice=True, cache=1.0,
     **FAM, bmood='happy', wolf=dict(pos=(0.3, 1.0, L1 + 0.035), head=DEG(90), u=0.7, stride=0.72, lift=0.06), wmood='neutral')
END = 109.6
for i, s in enumerate(S): s['end'] = S[i + 1]['t'] if i + 1 < len(S) else END

# ---------- key every shot as one frame ----------
co, tgt = camera((0, -4, 0), (0, 0, 0), 30)
world_bg = sc.world.node_tree.nodes['Background']
GRASS = MATS['grass']; LEAFM = [m for n, m in MATS.items() if n.startswith('leaf')]
def setcol(m, f, hexcol):
    n = [x for x in m.node_tree.nodes if x.type == 'RGB']
    if n: n[0].outputs[0].default_value = (*srgb(hexcol), 1); n[0].outputs[0].keyframe_insert('default_value', frame=f)
leaf_orig = {}
for m in LEAFM:
    n = [x for x in m.node_tree.nodes if x.type == 'RGB']
    if n: leaf_orig[m.name] = tuple(n[0].outputs[0].default_value)
def setcol_raw(m, f, rgba):
    n = [x for x in m.node_tree.nodes if x.type == 'RGB']
    if n: n[0].outputs[0].default_value = rgba; n[0].outputs[0].keyframe_insert('default_value', frame=f)
grass_orig = tuple([x for x in GRASS.node_tree.nodes if x.type == 'RGB'][0].outputs[0].default_value)
INFO = []
for i, s in enumerate(S):
    f = i + 1
    # camera
    (cl, ct, lens) = s['cam']; co.location = cl; tgt.location = ct; co.data.lens = lens
    co.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f); co.data.keyframe_insert('lens', frame=f)
    # world / season
    night = s.get('night'); dark = s.get('dark')
    sc.view_settings.exposure = -0.55 if night else (-0.5 if dark else 0.0); sc.view_settings.keyframe_insert('exposure', frame=f)
    sky = '#22345e' if night else ('#dde8f2' if s.get('season') == 'winter' else ('#ffe2b8' if s.get('season') == 'fall' else '#cdeeff'))
    world_bg.inputs[0].default_value = (*srgb(sky), 1); world_bg.inputs[0].keyframe_insert('default_value', frame=f)
    season = s.get('season', 'summer')
    setcol_raw(GRASS, f, (*srgb('#f2f6fa'), 1) if season == 'winter' else ((*srgb('#c2c76a'), 1) if season == 'fall' else grass_orig))
    for m in LEAFM:
        if m.name in leaf_orig:
            setcol_raw(m, f, (*srgb('#eef3f7'), 1) if season == 'winter' else ((*srgb('#f39a3a'), 1) if season == 'fall' else leaf_orig[m.name]))
    # burrow + water
    cav_state(f, set(s.get('cav', [])))
    Lv = s.get('L', L0); level(pond, f, Lv, BED); level(trench_w, f, Lv if 'T2' in s.get('cav', []) else -1.86, -1.86); vis(trench_w, f, not s.get('flood'))
    for r in RIPS: r.location.z = Lv + 0.003; r.keyframe_insert('location', index=2, frame=f); vis(r, f, not s.get('ice'))
    for o in FLOOD: vis(o, f, bool(s.get('flood')))
    vis(FLOOD_OLD, f, bool(s.get('flood_old')))
    vis(PUDDLE, f, bool(s.get('puddle'))); vis(D1FULL, f, bool(s.get('d1full') or s.get('flood_old')))
    # props
    for name, on in (('plug', s.get('plug')), ('leaks', s.get('leaks')), ('den_chips', s.get('chips')), ('stale', s.get('stale')), ('vent_pile', s.get('pile')),
                     ('wisps', s.get('wisps')), ('ice', s.get('ice')), ('snow', s.get('snow')), ('chips_ground', s.get('chips_ground'))):
        g = PROPS[name]
        for o in [g] + list(g.children_recursive): vis(o, f, bool(on))
    for (u, o) in dam_sticks: vis(o, f, u <= s.get('dam', 0))
    for (u, o) in dam_mud: vis(o, f, u <= s.get('mud', 0))
    nc = int(round(len(cache_sticks) * s.get('cache', 0)))
    for o in PROPS['cache'].children_recursive: vis(o, f, s.get('cache', 0) > 0)
    for k, o in enumerate(cache_sticks): vis(o, f, k < nc)
    tstate = s.get('tree', 'up')
    tree.rotation_euler = (0, 0, 0) if tstate == 'up' else ((0, math.radians(35), 0) if tstate == 'falling' else (0, 0, 0)); tree.keyframe_insert('rotation_euler', frame=f)
    for o in [tree] + list(tree.children): vis(o, f, tstate in ('up', 'falling'))
    for o in [hstump] + list(hstump.children): vis(o, f, tstate in ('falling', 'down'))
    br = s.get('branch')
    for o in [drag_branch] + list(drag_branch.children_recursive): vis(o, f, bool(br))
    if br: drag_branch.location = br[0]; drag_branch.rotation_euler = (0, 0, br[1])
    drag_branch.keyframe_insert('location', frame=f); drag_branch.keyframe_insert('rotation_euler', frame=f)
    mbp = s.get('mudball')
    for o in [mudball] + list(mudball.children): vis(o, f, bool(mbp))
    if mbp: mudball.location = mbp
    mudball.keyframe_insert('location', frame=f)
    # characters
    b = s.get('beaver')
    if b:
        swim = b.get('swim'); feet = None
        if swim: feet = {'HL': (-0.12, 0.02, 0.06), 'HR': (-0.12, -0.02, 0.06), 'FL': (-0.05, 0, 0.05), 'FR': (-0.05, 0, 0.05)}
        place(BA, BT, 'b', f, b['pos'], b['head'], u=b.get('u'), stride=0.24, lift=0.03, pitch=b.get('pitch'), feet=feet)
        mood(BM, BE, f, s.get('bmood', 'neutral'))
    else:
        place(BA, BT, 'b', f, PARK, 0.0, hide=True); mood(BM, BE, f, 'neutral')
        for o in BE + [o for v in BM.values() for o in v]: vis(o, f, False)
    w = s.get('wolf')
    if w:
        place(WA, WT, 'w', f, w['pos'], w['head'], u=w.get('u'), stride=w.get('stride', 0.72), lift=w.get('lift', 0.06), pitch=w.get('pitch'), feet=w.get('feet'))
        mood(WM, WE, f, s.get('wmood', 'neutral'))
    else:
        place(WA, WT, 'w', f, (PARK[0], PARK[1] - 3, 0), 0.0, hide=True)
        for o in WE + [o for v in WM.values() for o in v]: vis(o, f, False)
    ks = s.get('kits', [])
    for k, (root, M, eyes, P) in enumerate(KITS):
        on = k < len(ks)
        for o in P: vis(o, f, on)
        if on:
            den, x, m = ks[k]; z = D1floor(x) if den == 'D1' else D2floor(x)
            root.location = (x, YC + (0.08 if k % 2 else -0.06), z); root.rotation_euler = (0, 0, math.radians(200 if k % 2 else -20))
            mood(M, eyes, f, m)
        else:
            root.location = PARK
            for o in eyes + [o for v in M.values() for o in v]: vis(o, f, False)
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    INFO.append(dict(n=f, t=round(s['t'], 2), end=round(s['end'], 2), txt=s['txt'], label=s.get('label', (None,))[0] if s.get('label') else None, _label3d=s.get('label', (None, None))[1] if s.get('label') else None,
                     waterline=bool(s.get('waterline'))))

# constant interpolation on everything that was keyed
for o in bpy.data.objects: constant(o)
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in m.node_tree.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for idb in (sc, sc.world.node_tree, co.data):
    ad = idb.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.frame_start, sc.frame_end = 1, len(S)
key_outlines(range(1, len(S) + 1))
for o in bpy.data.objects:
    if o.name.startswith('stratum') or o.name.startswith('bankL') or o.name.startswith('turfL') or o.name == 'bed': constant(o)
# label anchors -> screen positions
for inf in INFO:
    sc.frame_set(inf['n'])
    if inf['_label3d']:
        p = world_to_camera_view(sc, co, Vector(inf['_label3d'])); inf['label_xy'] = (round(p.x * 1080), round((1 - p.y) * 1920))
    if inf['waterline']:
        a = world_to_camera_view(sc, co, Vector((-1.9, YC - 0.25, L1))); b = world_to_camera_view(sc, co, Vector((BANK_X, YC - 0.25, L1)))
        inf['waterline_xy'] = [(round(a.x * 1080), round((1 - a.y) * 1920)), (round(b.x * 1080), round((1 - b.y) * 1920))]
    inf.pop('_label3d')
# automatic checks (no rendering): key points in frame and not hidden behind walls, camera not inside anything
SEE = ('pond', 'down', 'trench_w', 'fl_', 'puddle', 'd1full', 'haze', 'ripple', 'leak', 'wisp', 'cav_')
def first_hit(a, b):
    dg = bpy.context.evaluated_depsgraph_get(); d = (b - a); L = d.length; d.normalize(); o = a.copy(); travelled = 0.0
    for _ in range(12):
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o, d, distance=L - travelled)
        if not ok: return None, None
        travelled += (loc - o).length
        if not ob.name.startswith(SEE): return ob, travelled
        o = loc + d * 0.002; travelled += 0.002
    return None, None
def owner(ob):
    n = ob.name
    for k in ('beaver', 'wolf', 'kit'):
        if n.startswith(k): return k
    p = ob.parent
    while p:
        if p.name.startswith(('beaver', 'wolf', 'kitroot')): return p.name[:4]
        p = p.parent
    return None
REPORT = []
for inf, s in zip(INFO, S):
    f = inf['n']; sc.frame_set(f); bpy.context.view_layer.update()
    cam = co.matrix_world.translation.copy(); probs = []
    ob, dist = first_hit(cam, tgt.matrix_world.translation.copy())
    if ob is not None and dist < 0.35: probs.append('camera inside/against %s' % ob.name)
    pts = []
    if s.get('beaver'): pts.append(('beaver head', BA.matrix_world @ BA.pose.bones['head'].tail, 'beav')); pts.append(('beaver body', BA.matrix_world @ BA.pose.bones['chest'].head, 'beav'))
    if s.get('wolf'): pts.append(('wolf head', WA.matrix_world @ WA.pose.bones['head'].tail, 'wolf')); pts.append(('wolf body', WA.matrix_world @ WA.pose.bones['chest'].head, 'wolf'))
    for k, kk in enumerate(s.get('kits', [])): pts.append(('kit%d' % k, KITS[k][0].matrix_world.translation + Vector((0, 0, 0.06)), 'kit'))
    for name, P_, who in pts:
        v = world_to_camera_view(sc, co, P_)
        if not (0.03 < v.x < 0.97 and 0.03 < v.y < 0.97 and v.z > 0): probs.append('%s out of frame (%.2f, %.2f)' % (name, v.x, v.y)); continue
        ob, dist = first_hit(cam, P_)
        if ob is not None and (P_ - cam).length - dist > 0.12 and (owner(ob) or '')[:4] != who[:4]: probs.append('%s hidden behind %s' % (name, ob.name))
    if inf.get('label_xy'):
        x, y = inf['label_xy']
        if not (60 < x < 1020 and 120 < y < 1380): probs.append('label anchor off the safe area %s' % (inf['label_xy'],))
    inf['checks'] = probs; REPORT.append((f, probs))
for f, p in REPORT: print('CHECK %02d %s' % (f, '; '.join(p) if p else 'ok'))
json.dump(INFO, open(os.path.join(KIT, 'shots.json'), 'w'), indent=1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KIT, 'storyboard.blend'))
print('SHOTS', len(S))
