"""Golden California grassland set for the ground squirrel film (Lockopia toon): rolling hills, dense dry-grass
tufts, a cleared dirt yard around the burrow, the dirt mound beside the door, burrow holes, rocks, valley oaks,
and a side-view burrow cutaway (soil block with tunnels + the pups' nest)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
import toon2
COL = dict(grass=(0.78, 0.60, 0.30), grass2=(0.62, 0.46, 0.20), grassdk=(0.42, 0.30, 0.12), green=(0.42, 0.50, 0.20),
           dirt=(0.86, 0.75, 0.57), dirtdot=(0.66, 0.53, 0.38), hole=(0.07, 0.04, 0.025), rock=(0.56, 0.54, 0.50),
           soil=(0.70, 0.50, 0.32), soil2=(0.62, 0.43, 0.27), soil3=(0.54, 0.37, 0.23), tunnel=(0.40, 0.26, 0.15),
           bark=(0.30, 0.22, 0.15), leaf=(0.26, 0.36, 0.16), leaf2=(0.34, 0.45, 0.2), nest=(0.70, 0.56, 0.30),
           hill=(0.86, 0.68, 0.38), hillfar=(0.80, 0.72, 0.56))
COL = {k: tuple(c ** 2.2 for c in v) for k, v in COL.items()}   # palette is written in display (sRGB) values
TOON = dict(shadow_tint=(0.68, 0.55, 0.55), mid=0.93, light=1.06, cuts=(0.3, 0.62), sat=1.0)
YARD = 1.6          # radius (m) of the cleared dirt yard around the main burrow at the origin

def _sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def G(x, y):
    """ground height: flat yard around the burrow, gentle rolling hills outside"""
    r = math.hypot(x, y)
    h = 0.55 * noise.noise(Vector((x * 0.06, y * 0.06, 0.3))) + 0.15 * noise.noise(Vector((x * 0.2, y * 0.2, 1.7)))
    h += 0.04 * max(0, y) ** 1.0 * 0.15
    h = h * _sm(YARD + 1.0, YARD + 6.0, r)
    h += 7.0 * _sm(18.0, 70.0, r) * (0.6 + noise.noise(Vector((x * 0.025, y * 0.025, 5.1))))   # golden hills on the horizon
    return h

def flat_mat(name, col, toon=TOON):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1)
    toon2.toonify(m, **toon); return m

def emit_mat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m

def ground_mat():
    """golden grass ground, dirt yard blended by distance (crisp edge), speckle dots"""
    m = bpy.data.materials.new('ground'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    def M(op, a, b=None):
        x = N.new('ShaderNodeMath'); x.operation = op
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[k].default_value = v
            else: L.new(v, x.inputs[k])
        return x.outputs[0]
    def rgb(c):
        r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*c, 1); return r.outputs[0]
    def mix(f, a, b):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(f, x.inputs[0]); L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    r = M('SQRT', M('ADD', M('MULTIPLY', sep.outputs['X'], sep.outputs['X']), M('MULTIPLY', sep.outputs['Y'], sep.outputs['Y'])))
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    edge = M('ADD', YARD, M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], 0.5), 0.9))
    yard = M('LESS_THAN', r, edge)
    # grass colour patches (two golds), crisp
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 0.35; L.new(tc.outputs['Object'], nz2.inputs['Vector'])
    gcol = mix(M('GREATER_THAN', nz2.outputs['Fac'], 0.55), rgb(COL['grass']), rgb(COL['grass2']))
    col = mix(yard, gcol, rgb(COL['dirt']))
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 9.0; L.new(tc.outputs['Object'], vor.inputs['Vector'])
    dots = M('LESS_THAN', vor.outputs['Distance'], 0.09)
    col = mix(M('MULTIPLY', dots, yard), col, rgb(COL['dirtdot']))
    col = mix(M('MULTIPLY', dots, M('SUBTRACT', 1, yard)), col, rgb(COL['grassdk']))
    pr = N.new('ShaderNodeBsdfPrincipled'); L.new(col, pr.inputs['Base Color']); out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    toon2.toonify(m, **TOON); return m

def ground(col, size=170.0, n=170):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    for v in bm.verts: v.co.z = G(v.co.x, v.co.y)
    me = bpy.data.meshes.new('ground'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('ground', me); col.objects.link(o); me.materials.append(ground_mat()); return o

KEEP_CLEAR = []   # (x, y, r): no tufts here (keeps faces unblocked)
def tufts(col, n=2600, inner=1.9, outer=16.0, seed=7, name='tufts', green=0.1):
    """dense dry-grass tufts (inked V blades) outside the yard, thinning with distance"""
    rnd = random.Random(seed); me = bpy.data.meshes.new(name); bm = bmesh.new(); cls = []
    for i in range(n):
        a = rnd.uniform(0, 6.283); d = inner + (outer - inner) * rnd.random() ** 1.6; x = math.cos(a) * d; y = math.sin(a) * d
        if any(math.hypot(x - cx, y - cy) < cr for cx, cy, cr in KEEP_CLEAR): continue
        z = G(x, y) - 0.01; h = rnd.uniform(0.10, 0.24) * (1.0 if d > inner + 0.4 else 0.6)
        c = 2 if rnd.random() < green else (0 if rnd.random() < 0.68 else 1)
        for b in range(rnd.randint(4, 7)):
            ang = rnd.uniform(-0.55, 0.55); rot = rnd.uniform(0, 3.14); w = 0.009
            dx, dy = math.cos(rot), math.sin(rot); hh = h * rnd.uniform(0.7, 1.15)
            ox, oy = rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03)
            v1 = bm.verts.new((x + ox - dx * w, y + oy - dy * w, z)); v2 = bm.verts.new((x + ox + dx * w, y + oy + dy * w, z))
            v3 = bm.verts.new((x + ox + dx * math.sin(ang) * hh, y + oy + dy * math.sin(ang) * hh, z + hh * math.cos(ang)))
            f = bm.faces.new((v1, v2, v3)); f.material_index = c
    bm.to_mesh(me); bm.free()
    for nm, cc in (('tuft_gold', (0.86, 0.68, 0.34)), ('tuft_dark', (0.6, 0.44, 0.2)), ('tuft_green', COL['green'])):
        me.materials.append(flat_mat(nm, cc))
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.lineart.usage = 'EXCLUDE'; return o

def mound(col, pos=(0.55, 0.25), r=0.42, h=0.24, seed=3, name='mound'):
    """loose dug-dirt mound beside the door (lumpy, crumbs around it)"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    rnd = random.Random(seed)
    for v in bm.verts:
        z = v.co.z; v.co.z = max(0.0, z)
        k = 1 + 0.12 * noise.noise(v.co * 3.0 + Vector((seed, 0, 0)))
        v.co.x *= r * k; v.co.y *= r * k * 0.85; v.co.z = h * (v.co.z ** 1.4) * k
        v.co.x += pos[0]; v.co.y += pos[1]; v.co.z += G(pos[0], pos[1]) - 0.01
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(dirt_mat()); o = bpy.data.objects.new(name, me); col.objects.link(o)
    sm_ = o.modifiers.new('sub', 'SUBSURF'); sm_.levels = 1; sm_.render_levels = 1
    clods(col, pos, r * 1.6, n=40, seed=seed + 1)
    return o

_DIRT = {}
def dirt_mat():
    if 'm' in _DIRT: return _DIRT['m']
    m = toon2.speckle_ground(COL['dirt'], COL['dirtdot'], scale=14.0, name='dirt'); _DIRT['m'] = m; return m

def clods(col, pos, rad, n=30, seed=1, name='clods'):
    rnd = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 6.283); d = rad * (0.6 + 0.5 * rnd.random()); x = pos[0] + math.cos(a) * d; y = pos[1] + math.sin(a) * d
        s = rnd.uniform(0.012, 0.03)
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in g['verts']: v.co.z *= 0.45; v.co += Vector((x, y, G(x, y) - s * 0.1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(flat_mat('clod', (0.62, 0.45, 0.29)))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.lineart.usage = 'EXCLUDE'; return o

def hole(col, pos=(0.0, 0.0), r=0.075, tilt=35, heading=0.0, name='hole'):
    """burrow entrance: dark tunnel mouth sunk into the ground at an angle, with a dirt rim"""
    x, y = pos; z = G(x, y)
    # dark mouth: an angled disc just above the ground + a short dark tube going down
    bm = bmesh.new(); ring = []
    for k in range(28):
        a = k / 28 * 2 * math.pi; ring.append(bm.verts.new((math.cos(a) * r * 1.15, math.sin(a) * r * 0.85, 0)))
    bm.faces.new(ring)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(emit_mat(name + '_m', COL['hole']))
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.matrix_world = Matrix.Translation((x, y, z + 0.006)) @ Matrix.Rotation(heading, 4, 'Z')
    # rim: torus of dug dirt
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=12, radius=1.0)
    for v in bm.verts:
        rr = math.hypot(v.co.x, v.co.y)
        v.co.x *= r * 1.75 * (1 + 0.1 * noise.noise(v.co * 4)); v.co.y *= r * 1.45; v.co.z = max(0, v.co.z) * 0.045
    me2 = bpy.data.meshes.new(name + '_rim'); bm.to_mesh(me2); bm.free(); me2.materials.append(dirt_mat())
    for p in me2.polygons: p.use_smooth = True
    o2 = bpy.data.objects.new(name + '_rim', me2); col.objects.link(o2)
    o2.matrix_world = Matrix.Translation((x - math.cos(heading) * r * 0.5, y - math.sin(heading) * r * 0.5, z - 0.01)) @ Matrix.Rotation(heading, 4, 'Z')
    return o

def rocks(col, n=14, seed=5, inner=1.2, outer=9.0):
    rnd = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 6.283); d = inner + (outer - inner) * rnd.random(); x = math.cos(a) * d; y = math.sin(a) * d
        s = rnd.uniform(0.06, 0.22); g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in g['verts']:
            v.co.x *= rnd.uniform(1.0, 1.4) if False else 1.25; v.co.z *= 0.65
            v.co += Vector((x, y, G(x, y) + s * 0.15))
    me = bpy.data.meshes.new('rocks'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    me.materials.append(flat_mat('rock', COL['rock'])); o = bpy.data.objects.new('rocks', me); col.objects.link(o); return o

def oak(col, pos, h=4.5, R=3.0, seed=2):
    """valley oak: dark trunk with forked limbs, clustered round canopy (Lockopia blob trees)"""
    rnd = random.Random(seed); x, y = pos; z = G(x, y)
    bm = bmesh.new()
    def limb(a, b, r0, r1):
        d = b - a; L = d.length; g = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r0, radius2=r1, depth=L)
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ rot, verts=g['verts'])
    base = Vector((x, y, z - 0.2)); top = Vector((x + 0.2, y, z + h * 0.45)); limb(base, top, 0.32, 0.22)
    ends = []
    for k in range(5):
        a = k / 5 * 6.283 + rnd.uniform(-0.3, 0.3); e = top + Vector((math.cos(a) * R * 0.55, math.sin(a) * R * 0.55, h * rnd.uniform(0.25, 0.45)))
        limb(top, e, 0.2, 0.08); ends.append(e)
    me = bpy.data.meshes.new('oak_wood'); bm.to_mesh(me); bm.free(); me.materials.append(flat_mat('bark', COL['bark']))
    o = bpy.data.objects.new('oak_wood', me); col.objects.link(o)
    bm = bmesh.new()
    cen = top + Vector((0, 0, h * 0.42))
    for k in range(26):
        a = rnd.uniform(0, 6.283); d = R * math.sqrt(rnd.random()) * 0.85; c = cen + Vector((math.cos(a) * d, math.sin(a) * d * 0.9, rnd.uniform(-0.35, 0.45) * h * 0.35))
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rnd.uniform(0.7, 1.15) * R * 0.38)
        for v in g['verts']: v.co.z *= 0.72; v.co += c
    me2 = bpy.data.meshes.new('oak_leaf'); bm.to_mesh(me2); bm.free()
    for p in me2.polygons: p.use_smooth = False
    me2.materials.append(flat_mat('leaf', COL['leaf'], dict(TOON, shadow_tint=(0.55, 0.6, 0.6))))
    o2 = bpy.data.objects.new('oak_leaf', me2); col.objects.link(o2)
    return o, o2

def far_hills(col):
    """soft golden hills on the horizon (no ink), lighter with distance"""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=8, size=1)
    for v in bm.verts:
        u = v.co.x; w = v.co.y
        x = u * 260; y = 95 + (w + 1) * 30
        v.co = Vector((x, y, (12 + 8 * noise.noise(Vector((x * 0.015, 3.3, 0)))) * max(0, 1 - (w + 1) * 0.1) - 1.0))
    me = bpy.data.meshes.new('farhills'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(flat_mat('farhill', COL['hillfar'], dict(TOON, shadow_tint=(0.85, 0.8, 0.82))))
    o = bpy.data.objects.new('farhills', me); col.objects.link(o); o.lineart.usage = 'EXCLUDE'; return o

# ---------------- side-view burrow cutaway ----------------
def tube(points, r, name, col, mat=None, rings=14):
    """tube mesh along a polyline (for boolean tunnel cutters)"""
    bm = bmesh.new(); rs = []
    pts = [Vector(p) for p in points]
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a).normalized(); ring = []
        rr = r[i] if isinstance(r, (list, tuple)) else r
        for k in range(rings):
            t = k / rings * 2 * math.pi; ring.append(bm.verts.new(p + (a * math.cos(t) + b * math.sin(t)) * rr))
        rs.append(ring)
    for A, B in zip(rs[:-1], rs[1:]):
        for k in range(rings): bm.faces.new((A[k], A[(k + 1) % rings], B[(k + 1) % rings], B[k]))
    bm.faces.new(list(reversed(rs[0]))); bm.faces.new(rs[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if mat: me.materials.append(mat)
    return o

def soil_mat():
    """cut soil face: horizontal layers (topsoil, subsoil, clay), pebbles and root dots"""
    m = bpy.data.materials.new('soil'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    def M(op, a, b=None):
        x = N.new('ShaderNodeMath'); x.operation = op
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[k].default_value = v
            else: L.new(v, x.inputs[k])
        return x.outputs[0]
    def rgb(c):
        r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*c, 1); return r.outputs[0]
    def mix(f, a, b):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(f, x.inputs[0]); L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.2; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    z = M('ADD', sep.outputs['Z'], M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], 0.5), 0.12))
    col = rgb(COL['soil'])
    col = mix(M('LESS_THAN', z, -0.32), col, rgb(COL['soil2']))
    col = mix(M('LESS_THAN', z, -1.05), col, rgb(COL['soil3']))
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 7.0; L.new(tc.outputs['Object'], vor.inputs['Vector'])
    peb = M('LESS_THAN', vor.outputs['Distance'], 0.07)
    col = mix(peb, col, rgb((0.45, 0.33, 0.22)))
    v2 = N.new('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = 22.0; L.new(tc.outputs['Object'], v2.inputs['Vector'])
    col = mix(M('LESS_THAN', v2.outputs['Distance'], 0.05), col, rgb(COL['soil3']))
    pr = N.new('ShaderNodeBsdfPrincipled'); L.new(col, pr.inputs['Base Color']); out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    toon2.toonify(m, **dict(TOON, shadow_tint=(0.6, 0.48, 0.5))); return m

def cutaway(col, origin=(0.0, 0.0), length=3.4, depth=3.5, thick=1.2):
    """soil block whose FRONT face (y = origin.y) cuts through the tunnel centre line: entrance slope -> long
    tunnel 0.9 m (3 ft) down -> pups' nest chamber at the end. Returns dict with tunnel path + nest centre."""
    ox, oy = origin; zt = 0.0
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = ox + (v.co.x + 0.5) * length - 0.3; v.co.y = oy + (v.co.y + 0.5) * thick; v.co.z = zt - (0.5 - v.co.z) * depth
    me = bpy.data.meshes.new('soilblock'); bm.to_mesh(me); bm.free()
    me.materials.append(soil_mat())
    blk = bpy.data.objects.new('soilblock', me); col.objects.link(blk)
    # tunnel path: entrance at x=ox, slopes 35 deg to 0.9 m down, runs, then the nest chamber
    R = 0.085
    path = [(ox + 0.0, oy, zt + 0.05), (ox + 0.25, oy, zt - 0.16), (ox + 0.55, oy, zt - 0.45), (ox + 0.85, oy, zt - 0.72),
            (ox + 1.15, oy, zt - 0.86), (ox + 1.6, oy, zt - 0.9), (ox + 2.1, oy, zt - 0.9), (ox + 2.45, oy, zt - 0.92)]
    cut = bpy.data.collections.new('cutters')
    bpy.context.scene.collection.children.link(cut)
    t = tube(path, R, 'tunnel_cut', cut)
    nest_c = Vector((ox + 2.72, oy, zt - 0.88))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=1.0)
    for v in bm.verts: v.co = nest_c + Vector((v.co.x * 0.3, v.co.y * 0.26, v.co.z * 0.19))
    me2 = bpy.data.meshes.new('nest_cut'); bm.to_mesh(me2); bm.free(); n = bpy.data.objects.new('nest_cut', me2); cut.objects.link(n)
    for c in (t, n):
        b = blk.modifiers.new('bool_' + c.name, 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = c; b.solver = 'EXACT'
        c.hide_render = True; c.hide_viewport = True
    # tunnel walls: darker inner colour so the tunnel reads as a hole (material of the cutter faces)
    tm = flat_mat('tunnelwall', COL['tunnel'], dict(TOON, shadow_tint=(0.55, 0.45, 0.45)))
    t.data.materials.append(tm); n.data.materials.append(tm)
    for b in blk.modifiers: b.use_self = False; b.material_mode = 'TRANSFER'
    # nest: a bowl of dry grass in the chamber floor
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=10, radius=1.0)
    for v in bm.verts: v.co = nest_c + Vector((v.co.x * 0.25, v.co.y * 0.2, min(v.co.z, -0.1) * 0.12 - 0.07))
    me3 = bpy.data.meshes.new('nest'); bm.to_mesh(me3); bm.free(); me3.materials.append(flat_mat('nestgrass', COL['nest']))
    for p in me3.polygons: p.use_smooth = True
    nb = bpy.data.objects.new('nest', me3); col.objects.link(nb)
    # grass top: a thin golden strip + tufts along the top edge (the world continues above the cut)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = ox + (v.co.x + 0.5) * length - 0.3; v.co.y = oy + (v.co.y + 0.5) * thick; v.co.z = zt + (v.co.z - 0.5) * 0.04 + 0.005
    me4 = bpy.data.meshes.new('cut_top'); bm.to_mesh(me4); bm.free(); me4.materials.append(flat_mat('cuttop', COL['grass']))
    top = bpy.data.objects.new('cut_top', me4); col.objects.link(top)
    b = top.modifiers.new('bool_hole', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = t; b.solver = 'EXACT'
    rnd = random.Random(4); bm = bmesh.new()
    for i in range(260):
        x = ox - 0.3 + rnd.random() * length; y = oy + 0.02 + rnd.random() * thick * 0.9
        if abs(x - ox) < 0.16 and y < oy + 0.25: continue
        h = rnd.uniform(0.08, 0.2)
        for k in range(rnd.randint(4, 6)):
            ang = rnd.uniform(-0.5, 0.5); rot = rnd.uniform(0, 3.14); dx, dy = math.cos(rot), math.sin(rot); w = 0.008
            v1 = bm.verts.new((x - dx * w, y - dy * w, zt)); v2 = bm.verts.new((x + dx * w, y + dy * w, zt))
            v3 = bm.verts.new((x + dx * math.sin(ang) * h, y + dy * math.sin(ang) * h, zt + h * math.cos(ang))); bm.faces.new((v1, v2, v3))
    me5 = bpy.data.meshes.new('cut_tufts'); bm.to_mesh(me5); bm.free(); me5.materials.append(flat_mat('cuttuft', (0.86, 0.68, 0.34)))
    tt = bpy.data.objects.new('cut_tufts', me5); col.objects.link(tt); tt.lineart.usage = 'EXCLUDE'
    return dict(block=blk, path=[Vector(p) for p in path], nest=nest_c, R=R)
