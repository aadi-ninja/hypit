# Termite film, gate 3 (key frames + motion test): every set of the film, built on the approved look board
# (termites/look_v1, aadi 2026-12-05 12:30 PM IST) with the board's weak spots fixed:
#   more separate spires + groove lines on the mound, royal chamber as a vaulted clay room (queen fully inside),
#   far grass as an even soft band (no speckle), feelers arc low and outward.
# Units: OUTSIDE + CUT in metres; macro sets (SURF, FARM, WALL, ROYAL) in termite units (1 unit = 1.2 cm).
#   OUTSIDE x~0 | CUT x~300 | FARM x~600 | ROYAL x~900 | SURF x~1200 | WALL x~1500
import bpy, bmesh, math, random, os, sys, json
from mathutils import Vector, Euler, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (HERE, SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    if p not in sys.path: sys.path.insert(0, p)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)      # bru3D soft cel shadow (approved look)
import cast, mound, common, sky, look, savanna
from rigbase import set_expression
from motion import set_rest
import motion

SETX = dict(outside=0.0, cut=300.0, farm=600.0, royal=900.0, surf=1200.0, wall=1500.0)
GROUPS = {}
HIDE = set()      # objects that never render (e.g. the new queen's wings once she has snapped them off)
def group(name):
    c = common.coll(name); GROUPS[name] = c; return c

def scene_setup(samples=16, res=(1080, 1920)):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
    sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = samples
    sc.render.resolution_x, sc.render.resolution_y = res
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(5)
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(52), math.radians(8), math.radians(-40)); sc.collection.objects.link(so)
    sky.STATES['savanna'] = ('#f6e6c4', '#4f8fd0', 0.0)
    sky.STATES['storm'] = ('#8d98a6', '#4a5566', -0.35)
    sky.STATES['tunnel'] = ('#3a1a10', '#2a120a', 0.0)
    sky.build('world'); sky.set_state('savanna')
    return sc, so

# ------------------------------------------------------------------ pose helpers
def pose(rig, **deg):
    """pitch bones by degrees (positive = tail down), e.g. pose(w, head=20, chest=-5); '~bone' = yaw"""
    M = motion.info(rig)
    for b, d in deg.items():
        yaw = b.startswith('y_'); bn = b[2:] if yaw else b
        pb = rig.pose.bones[bn]
        if yaw: pb.rotation_euler.z = math.radians(d)
        else: pb.rotation_euler.x = math.radians(d) * M['pitch'].get(bn, 1) + M['ikbend'].get(bn, 0.0)
    bpy.context.view_layer.update()

def foot(rig, leg, world):
    M = motion.info(rig); M['ikobj'][leg].location = Vector(world); bpy.context.view_layer.update()

def attach(obj, rig, bone, world_loc):
    """rigidly carry obj on a bone in its current pose, placed at world_loc (keeps obj's scale)"""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]; scl = obj.scale.copy()
    PM = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, rig.data.bones[bone].length, 0))
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = bone
    obj.matrix_parent_inverse = PM.inverted()
    obj.matrix_basis = Matrix.Translation(Vector(world_loc)) @ Matrix.Diagonal((*scl, 1.0))
    return obj

def bone_tail(rig, bone):
    bpy.context.view_layer.update(); return rig.matrix_world @ rig.pose.bones[bone].tail

def bone_head(rig, bone):
    bpy.context.view_layer.update(); return rig.matrix_world @ rig.pose.bones[bone].head

def tube(name, pts, r0, r1, colhex, col, sides=12, steps=6, ink=0.0, emit=False):
    o = cast._tube_mesh(name, pts, r0, r1, common.toon(name + '_m', colhex, emit=emit), col, sides=sides, steps=steps)
    if ink: common.outline(o, ink)
    o['kind'] = 'set'; return o

def lumps(name, centres, colhex, col, ink=0.0, seg=14, rings=8, rnd=None, mat=None):
    """one mesh of many small round lumps (mud bricks, crumbs, pellets): list of (centre, (rx, ry, rz))"""
    bm = bmesh.new()
    for c, r in centres:
        g = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
        bmesh.ops.transform(bm, verts=g['verts'], matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*r, 1.0)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(mat or common.toon(name + '_m', colhex))
    if ink: common.outline(o, ink)
    o['kind'] = 'set'; return o

def disc(name, c, r, colhex, col, n=40, normal=(0, 0, 1), rx=None):
    bm = bmesh.new(); cv = bm.verts.new((0, 0, 0)); rx = rx or r
    ring = [bm.verts.new((rx * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
    for i in range(n): bm.faces.new((cv, ring[i], ring[(i + 1) % n]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(common.toon(name + '_m', colhex))
    o.matrix_world = Matrix.Translation(Vector(c)) @ Vector(normal).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    o['kind'] = 'set'; return o

# ------------------------------------------------------------------ OUTSIDE (metres)
GC = ['#d6b25e', '#c9a24f', '#e2c26c', '#b8994c']
def build_outside(chunk=False, name='outside', x0=0.0):
    C = group(name)
    gr = common.box(name + '_ground', x0 - 80, x0 + 80, -80, 120, -0.2, 0.0, [common.toon('veld', '#c79a55')], col=C); gr['kind'] = 'set'
    look.speckle(bpy.data.materials['veld'], scale=3.0, dark=(0.92, 0.9, 0.88), light=(1.03, 1.02, 1.01))
    ap = common.prim('uv_sphere', name + '_apron', (x0, 0.2, -0.02), (2.7, 2.5, 0.07), common.toon('apron', '#b9673a'), segments=64, ring_count=16, col=C)
    common.disp(ap, 0.04, 0.6); ap['kind'] = 'set'
    M = mound.spire(name + '_mound', H=5.5, seed=3, col=C)
    M.location.x = x0
    for o in list(C.objects):
        if o.name.startswith(name + '_mound_') and o.parent is None: o.location.x += x0
    savanna.build('drygrass', x0=x0 - 14, x1=x0 + 14, y0=-16, y1=9, z=0.0, height=0.45, density=12, colors=GC, seed=2, clip=(0, 0.2, 2.9), col=C)
    # far plain: an even soft band of short grass close to the ground colour (look board's sparse far clumps read as speckle)
    savanna.build('drygrass', x0=x0 - 45, x1=x0 + 45, y0=9, y1=55, z=0.0, height=0.32, density=4.0, colors=['#cfa95c', '#c8a052', '#d4b064'], seed=5, ink=0.0, blades=5, col=C)
    for i, (x, y, h) in enumerate(((-9, 14, 4.2), (12, 22, 5.0), (-20, 35, 4.6), (25, 40, 4.0), (-4, 45, 3.8))):
        savanna.build('acacia', loc=(x0 + x, y, 0), height=h, radius=h * 0.62, seed=i, col=C)
    import trees
    for i, (x, y) in enumerate(((-6, 7), (6, 10), (9, 4), (-12, 5), (15, 12))):
        trees.build('bush', loc=(x0 + x, y, 0), radius=random.Random(i).uniform(0.5, 0.8), leaf=['#7f9b4a', '#8ca655', '#6f8c42'][i % 3], seed=i, col=C)
    savanna.build('hills', loc=(x0, 70, -1.5), size=4.0, col=C)
    for i, (x, z) in enumerate(((-18, 16), (6, 20), (24, 15))):
        sky.build('clouds', loc=(x0 + x, 70, z), size=4.0, seed=i, col=C)
    return C, M

# ------------------------------------------------------------------ CUTAWAY (metres)
def build_cut():
    C = group('cut'); X = SETX['cut']
    MC = mound.spire('mound_cut', H=5.5, seed=3, cut=True, col=C)
    mound.cut_soil('soil', depth=9.0, w=16.0, back=4.0, col=C)
    cg = common.box('cground', -60, 60, 4.0, 90, -0.2, 0.0, [bpy.data.materials['veld']], col=C); cg['kind'] = 'set'
    savanna.build('drygrass', x0=-30, x1=30, y0=4.2, y1=30, z=0.0, height=0.32, density=3.0, colors=['#cfa95c', '#c8a052', '#d4b064'], seed=8, ink=0.0, blades=5, col=C)
    savanna.build('hills', loc=(0, 70, -1.5), size=4.0, col=C)
    mound.cut_face_decals('inside', H=5.5, col=C)
    WET = common.toon('wet', '#3b6f9a')
    for k, x1 in enumerate((-1.3, 1.1, 0.2)):
        common.prim('uv_sphere', 'wellwater', (x1, -0.02, -4.12), (0.14, 0.01, 0.07), WET, segments=16, ring_count=8, col=C)
    wb = common.box('wetband', -8, 8, -0.03, -0.012, -4.6, -4.05, [common.toon('wetband', '#4d6a80')], col=C); wb['kind'] = 'set'
    for k, (x, z) in enumerate(((-0.6, 0.45), (0.6, 0.5), (-0.35, 0.85), (0.4, 0.9), (0.0, 1.05), (-0.75, 0.15), (0.75, 0.2))):
        mound.combs('comb%d' % k, (x, -0.04, z), size=0.17, seed=k, col=C)
    for o in list(C.all_objects):
        if o.parent is None: o.location.x += X
    look.speckle(bpy.data.materials['mound_cut_lat'], scale=4.0, dark=(0.84, 0.82, 0.8), light=(1.08, 1.06, 1.03))
    return C

def crowd(name, x0, x1, z0, z1, n, col, seed=0, y=-0.03, r=0.012):
    """'millions': tiny cream termite dots swarming the galleries (cutaway scale)"""
    rnd = random.Random(seed); pts = []
    for _ in range(n):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1); pts.append(((x, y, z), (r * 1.5, r * 0.5, r)))
    return lumps(name, pts, '#f1e3bf', col, seg=8, rings=5)

# ------------------------------------------------------------------ macro floor helpers (termite units)
def floor_soil(name, x0, x1, y0, y1, colhex, col, z=0.0, speck=12.0):
    fl = common.box(name, x0, x1, y0, y1, z - 0.4, z, [common.toon(name, colhex)], col=col); fl['kind'] = 'set'
    look.speckle(bpy.data.materials[name], scale=speck, dark=(0.82, 0.8, 0.78), light=(1.08, 1.06, 1.03))
    return fl

def pebbles(name, cx, cy, R, n, col, seed=0, z=0.0, rmin=0.02, rmax=0.07, colhex='#8a3c22'):
    rnd = random.Random(seed); pts = []
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); d = R * math.sqrt(rnd.random()); r = rnd.uniform(rmin, rmax)
        pts.append(((cx + d * math.cos(a), cy + d * math.sin(a), z + r * 0.2), (r, r * rnd.uniform(0.7, 1.0), r * 0.6)))
    return lumps(name, pts, colhex, col, seg=10, rings=6, ink=0.006)

def tunnel_wall(name, cx, cy, R, H, col, colhex='#8f3f22', seed=0, back_only=True):
    """curved earthen wall behind a macro scene, made of packed round mud pellets (termites build with pellets)"""
    rnd = random.Random(seed); wall = common.prim('uv_sphere', name, (cx, cy, 0.0), (R, R * 0.75, H), common.toon(name, colhex), segments=72, ring_count=36, col=col)
    bm = bmesh.new(); bm.from_mesh(wall.data)             # open the camera side: cameras stand in front of the back wall
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.15], context='VERTS'); bm.to_mesh(wall.data); bm.free()
    common.disp(wall, 0.05 * R / 8, 0.12 * R / 8); wall['kind'] = 'set'
    for f in wall.data.polygons: f.flip()
    pts = []
    for _ in range(int(380 * R / 8)):
        a = rnd.uniform(math.radians(15), math.radians(165)) if back_only else rnd.uniform(0, 2 * math.pi)
        e = rnd.uniform(0.0, 1.1); rr = rnd.uniform(0.06, 0.12) * R / 8
        p = Vector((cx + R * 0.97 * math.cos(a) * math.cos(e), cy + R * 0.75 * 0.97 * math.sin(a) * math.cos(e), H * 0.97 * math.sin(e)))
        pts.append((tuple(p), (rr, rr, rr * 0.8)))
    lumps(name + '_pellets', pts, colhex, col, seg=10, rings=6, mat=common.toon(name + '_pel', '#9a4a2a'))
    return wall

# ------------------------------------------------------------------ FARM (termite units)
def build_farm():
    C = group('farm'); X = SETX['farm']
    floor_soil('ffloor', X - 14, X + 14, -9, 9, '#9a4a28', C)
    tunnel_wall('fwall', X, 0.5, 11.0, 5.5, C, seed=2)
    mound.combs('mcomb', (X, 1.4, 0.75), size=2.2, seed=9, col=C)
    mound.combs('mcomb2', (X + 3.8, 2.6, 0.9), size=1.8, seed=11, col=C)
    pebbles('fpeb', X, -1.0, 6.0, 70, C, seed=3)
    W = []
    for k, (x, y, hd) in enumerate(((-1.6, -0.9, 30), (-0.4, -1.3, 95), (1.4, -0.8, 160), (2.4, -1.6, 210))):
        w = cast.termite('worker', 'fw%d' % k, col=C); W.append(w); set_rest(w, (X + x, y, 0.0), math.radians(hd))
    return C, W

def straw(name, pts, col, r=0.09, colhex='#d8b866'):
    """a cut piece of dry grass stem at termite scale (2 mm stem = 0.17 units)"""
    o = tube(name, pts, r, r * 0.9, colhex, col, sides=14, steps=4, ink=0.008)
    return o

# ------------------------------------------------------------------ ROYAL (termite units)
def build_royal(claws=False):
    """vaulted royal cell: a low clay dome cut open at the front, thick walls, the queen fully inside"""
    C = group('royal'); X = SETX['royal']
    floor_soil('rfloor', X - 16, X + 16, -12, 12, '#93452a', C)
    c = Vector((X, 0.6, 0.0)); R = 6.8
    vault = common.prim('uv_sphere', 'rvault', tuple(c), (R, R * 0.78, 3.6), common.toon('rvault', '#a24a26'), segments=96, ring_count=48, col=C)
    bm = bmesh.new(); bm.from_mesh(vault.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.25 + 0.0 * v.co.z], context='VERTS')     # open the front half
    bm.to_mesh(vault.data); bm.free()
    for f in vault.data.polygons: f.flip()
    common.disp(vault, 0.03, 0.2); common.outline(vault, 0.05); vault['kind'] = 'set'
    # the thick clay rim of the cut (shows the wall thickness: "thick clay walls")
    rim = []
    for i in range(61):
        a = math.pi * i / 60; rim.append((c.x + R * math.cos(a) * 1.02, c.y - 0.2, 3.6 * math.sin(a) * 1.0))
    tube('rrim', rim, 0.55, 0.55, '#b5582c', C, sides=10, steps=2, ink=0.04)
    # pellet texture on the inner wall (packed clay)
    rnd = random.Random(7); pts = []
    for _ in range(420):
        a = rnd.uniform(0.1, math.pi - 0.1); e = rnd.uniform(0.05, 1.25)
        p = Vector((c.x + R * 0.95 * math.cos(a) * math.cos(e), c.y + R * 0.78 * 0.95 * math.sin(a) * math.cos(e), 3.6 * 0.95 * math.sin(e)))
        rr = rnd.uniform(0.12, 0.22); pts.append((tuple(p), (rr, rr, rr * 0.8)))
    lumps('rpellets', pts, '#b3562c', C, seg=10, rings=6)
    Q = cast.termite('queen', 'rq', col=C); set_rest(Q, (X + 1.8, 1.4, 0.0), math.radians(-8))
    RW = []
    for k, (x, y, hd) in enumerate(((2.9, -0.6, 150), (1.3, -1.4, 110), (-1.6, -0.8, 40), (-3.6, 1.9, -20), (3.8, 0.9, 175), (-2.6, -2.0, 60))):
        w = cast.termite('worker', 'rw%d' % k, col=C); RW.append(w); set_rest(w, (X + x, y, 0.0), math.radians(hd))
    eggs = [((X - 3.6 + 0.16 * (i % 6), -1.2 + 0.16 * (i // 6) % 0.48 + 0.0, 0.08), (0.09, 0.06, 0.06)) for i in range(18)]
    lumps('reggs', eggs, '#f6f0dd', C, seg=10, rings=6, ink=0.008)
    return C, Q, RW

# ------------------------------------------------------------------ SURF (termite units): the soil surface at termite scale
def build_surf():
    C = group('surf'); X = SETX['surf']
    floor_soil('sfloor', X - 60, X + 60, -30, 120, '#c27a45', C, speck=6.0)
    pebbles('speb', X, 2.0, 12.0, 160, C, seed=5, rmin=0.04, rmax=0.22, colhex='#a85f36')
    rnd = random.Random(3)
    for k in range(26):      # giant dry grass stems rising out of the soil (behind the action only)
        x = X + rnd.uniform(-14, 14); y = rnd.uniform(4.5, 24.0); h = rnd.uniform(9, 22); lean = rnd.uniform(-0.25, 0.25)
        pts = [(x, y, -0.1), (x + lean * h * 0.3, y, h * 0.5), (x + lean * h * 0.8, y + 0.4, h)]
        tube('sstem%d' % k, pts, rnd.uniform(0.16, 0.26), 0.04, GC[k % 4], C, sides=12, steps=5, ink=0.02)
    for k in range(10):      # fallen dry blades lying on the soil (their food: "it's dry grass")
        x = X + rnd.uniform(-6, 6); y = rnd.uniform(-1, 4); a = rnd.uniform(0, math.pi); L = rnd.uniform(3, 6)
        p0 = Vector((x, y, 0.07)); d = Vector((math.cos(a), math.sin(a), 0)) * L
        straw('sblade%d' % k, [p0, p0 + d * 0.5 + Vector((0, 0, 0.05)), p0 + d], C, r=0.08, colhex=GC[k % 4])
    return C

def queen_dig(C, X, y=0.0):
    """the new queen without her wings, digging a tiny hole: dark hole + crumb ring, her four shed wings beside her"""
    Q = cast.termite('alate', 'nq', col=C)
    for o in list(Q.children_recursive):
        if '_wing' in o.name: o.hide_render = o.hide_viewport = True; HIDE.add(o)
    disc('qhole', (X + 0.62, y, 0.004), 0.32, '#3b1d10', C, rx=0.4)
    rnd = random.Random(2)
    crumbs = [((X + 0.62 + 0.55 * math.cos(a) * rnd.uniform(0.8, 1.2), y + 0.45 * math.sin(a) * rnd.uniform(0.8, 1.2), 0.03),
               (rnd.uniform(0.022, 0.04),) * 3) for a in [rnd.uniform(0, 2 * math.pi) for _ in range(40)]]
    lumps('qcrumbs', crumbs, '#a85f36', C, ink=0.004)
    W = common.toon('shedwing', '#b9a487')
    for k, (dx, dy, a) in enumerate(((-1.6, 0.9, 20), (-1.9, 1.3, 35), (-1.1, -1.0, -25), (-1.5, -1.35, -10))):
        w = common.prim('uv_sphere', 'shedwing%d' % k, (X + dx, y + dy, 0.02), (0.51, 0.09, 0.009), W, rot=(0, 0, math.radians(a)), segments=32, ring_count=10, col=C)
        cast._bake(w); common.outline(w, 0.004); w['kind'] = 'set'
    return Q

# ------------------------------------------------------------------ WALL (termite units): building the tower + the breach
def build_wall():
    C = group('wall'); X = SETX['wall']
    floor_soil('wfloor', X - 20, X + 40, -14, 14, '#9a4a28', C)
    tunnel_wall('wback', X + 10, 3.0, 16.0, 7.0, C, seed=4)
    # A: a wall being built: rows of pellets with a ragged top edge at ~1.1 units, the worker presses the next brick on
    rnd = random.Random(5); pts = []
    for row in range(4):
        z = 0.05 + row * 0.09
        for i in range(44):
            x = X - 2.6 + i * 0.12 + (0.06 if row % 2 else 0.0)
            top = 0.27 + 0.06 * math.sin(i * 0.7) + 0.03 * math.sin(i * 1.9)
            if z > top: continue
            r = rnd.uniform(0.05, 0.058); pts.append(((x, 0.42 + rnd.uniform(-0.012, 0.012), z), (r, r * 0.9, r * 0.85)))
    lumps('wbuild', pts, '#b0552e', C, ink=0.006, seg=12, rings=8)
    # B: the breach at x+12: a wall face across the tunnel with a ragged hole the tongue comes through
    bx = X + 12.0; HZ, HR = 0.95, 1.05            # hole reaches the floor: workers can rebuild it from the bottom up
    wf = common.box('wface', bx - 8, bx + 8, 1.6, 2.4, 0.0, 6.5, [common.toon('wface', '#93421f')], col=C); wf['kind'] = 'set'
    b = wf.modifiers.new('hole', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
    cutter = common.prim('cylinder', 'wcut', (bx, 2.0, HZ), (HR, HR, 1.0), common.toon('tmp', '#000000'), rot=(math.radians(90), 0, 0), vertices=48, col=C)
    common.disp(cutter, 0.25, 0.5)
    b.object = cutter; bpy.context.view_layer.objects.active = wf; bpy.ops.object.modifier_apply(modifier=b.name)
    bpy.data.objects.remove(cutter); look.speckle(bpy.data.materials['wface'], scale=4.0, dark=(0.84, 0.82, 0.8), light=(1.08, 1.06, 1.03))
    common.outline(wf, 0.03)
    # torn pellet edge around the hole + crumbs fallen on the floor
    pts = []
    for i in range(60):
        a = 2 * math.pi * i / 60; rr = HR + rnd.uniform(-0.05, 0.12)
        if HZ + rr * math.sin(a) < 0.05: continue
        pts.append(((bx + rr * math.cos(a), 1.55, HZ + rr * math.sin(a)), (0.13, 0.08, 0.11)))
    lumps('wtorn', pts, '#a84e28', C, ink=0.01)
    pts = [((bx + rnd.uniform(-2.2, 2.2), rnd.uniform(-0.5, 1.4), 0.08), (rnd.uniform(0.08, 0.2),) * 3) for _ in range(40)]
    lumps('wrubble', pts, '#a84e28', C, ink=0.008)
    # beyond the hole: daylight outside (a bright warm card behind the wall so the hole reads as a breach to the outside)
    sky_card = common.prim('plane', 'wout', (bx, 4.5, HZ), (6, 6, 1), common.toon('wout', '#f3d79a', emit=True), rot=(math.radians(90), 0, 0), col=C); sky_card['kind'] = 'set'
    return C, bx, HZ, HR

def tongue(name, pts, col, r=0.32):
    """the aardvark's sticky tongue at termite scale: long, round, pink"""
    o = tube(name, pts, r, r * 0.55, '#e07f8a', col, sides=24, steps=10, ink=0.02)
    return o

def slide_tongue(name, path_pts, length, col, r=0.3):
    """a tongue that slides along path_pts (Curve modifier): animate obj.location.x from -length (hidden behind the
    first point) to 0 (tip at the end of the path). Returns (tongue, path)."""
    cu = bpy.data.curves.new(name + '_path', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(path_pts) - 1)
    for p, q in zip(sp.points, path_pts): p.co = (*q, 1.0)
    path = bpy.data.objects.new(name + '_path', cu); col.objects.link(path)
    n = 80; sides = 20; bm = bmesh.new(); rings = []
    for i in range(n + 1):
        x = length * i / n; rr = r * (1 - 0.45 * (i / n) ** 2) if i < n else r * 0.3
        rings.append([bm.verts.new((x, rr * math.cos(2 * math.pi * j / sides), rr * 0.8 * math.sin(2 * math.pi * j / sides))) for j in range(sides)])
    for i in range(n):
        for j in range(sides): bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]))
    tip = bm.verts.new((length + r * 0.3, 0, 0))
    for j in range(sides): bm.faces.new((rings[-1][j], rings[-1][(j + 1) % sides], tip))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(common.toon(name + '_m', '#e07f8a'))
    cm = o.modifiers.new('path', 'CURVE'); cm.object = path; cm.deform_axis = 'POS_X'
    common.outline(o, 0.02); o['kind'] = 'set'
    return o, path
