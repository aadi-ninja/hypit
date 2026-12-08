"""Golf-course / farm-field edge set for the ground squirrel animatic (Lockopia toon look).
California ground squirrels really burrow along golf-course roughs, park lawns and farm-field edges, often under
oaks and along fence lines. Layout (metres, burrow door at the origin):
  x > ~1.3   mowed fairway (striped greens), cart path at x 4-5.2, bench, golf green + flag in the distance
  -2.8 < x < 1.3  dry golden rough strip with the dirt yard around the burrow (the squirrels' strip)
  x = -2.8   wooden split-rail fence, then a golden farm field (wheat stubble rows) and a red barn far away
Side-view cutaway: soil block at x = CX whose front face is the plane y = 0; tunnels are drawn on that face as
'ribbons' whose growth is keyed by a 'prog' value (the burrow visibly grows each loop)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
import toon2, gsset

CX = 60.0               # cutaway origin (x); the cutaway entrance (front door) is at (CX, 0, 0)
COL = dict(fair=(0.47, 0.66, 0.25), fair2=(0.41, 0.60, 0.22), green=(0.55, 0.74, 0.30), rough=(0.80, 0.66, 0.36),
           rough2=(0.70, 0.56, 0.28), dirt=(0.86, 0.75, 0.57), dirtdot=(0.66, 0.53, 0.38), field=(0.88, 0.74, 0.42),
           field2=(0.78, 0.63, 0.32), path=(0.86, 0.84, 0.78), wood=(0.56, 0.40, 0.26), wood2=(0.45, 0.31, 0.2),
           barn=(0.66, 0.20, 0.16), roof=(0.38, 0.36, 0.36), wall=(0.93, 0.89, 0.80), house2=(0.80, 0.84, 0.88),
           treeline=(0.30, 0.45, 0.20), flag=(0.90, 0.16, 0.12), pole=(0.95, 0.95, 0.92), bench=(0.50, 0.34, 0.22),
           metal=(0.35, 0.36, 0.38), sprink=(0.24, 0.26, 0.25), tunnel=(0.25, 0.15, 0.08), tunnelfloor=(0.36, 0.23, 0.12),
           ink=(0.07, 0.035, 0.02))
COL = {k: tuple(c ** 2.2 for c in v) for k, v in COL.items()}
TOON = gsset.TOON
FENCE_X = -2.8

def G(x, y):
    """gentle park ground: flat yard at the burrow, soft undulation, flat around the cutaway"""
    r = math.hypot(x, y)
    h = 0.18 * noise.noise(Vector((x * 0.07, y * 0.07, 0.3))) * gsset._sm(2.2, 7.0, r)
    h += 1.2 * gsset._sm(45.0, 90.0, r) * (0.5 + noise.noise(Vector((x * 0.02, y * 0.02, 5.1))))
    if abs(x - CX) < 25 and abs(y) < 25: h *= gsset._sm(12.0, 24.0, max(abs(x - CX), abs(y)))
    return h

gsset.G = G     # the reused gsset helpers (hole, mound, clods, rocks, oak, tufts) now sit on this ground

def _mix_nodes(m):
    nt = m.node_tree; N = nt.nodes; L = nt.links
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
    return N, L, tc, sep, M, rgb, mix

def ground_mat():
    m = bpy.data.materials.new('parkground'); m.use_nodes = True
    N, L, tc, sep, M, rgb, mix = _mix_nodes(m)
    X, Y = sep.outputs['X'], sep.outputs['Y']
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    wob = M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], 0.5), 0.8)
    # fairway stripes along y (mower passes 2.4 m wide)
    stripe = M('GREATER_THAN', M('FRACT', M('DIVIDE', Y, 4.8)), 0.5)
    fair = mix(stripe, rgb(COL['fair']), rgb(COL['fair2']))
    # golf green: a lighter disc far away
    gx = M('SUBTRACT', X, 13.0); gy = M('SUBTRACT', Y, 16.0)
    gd = M('SQRT', M('ADD', M('MULTIPLY', gx, gx), M('MULTIPLY', gy, gy)))
    fair = mix(M('LESS_THAN', gd, 3.2), fair, rgb(COL['green']))
    # rough strip (dry gold, patchy)
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 0.5; L.new(tc.outputs['Object'], nz2.inputs['Vector'])
    rough = mix(M('GREATER_THAN', nz2.outputs['Fac'], 0.56), rgb(COL['rough']), rgb(COL['rough2']))
    # farm field rows beyond the fence
    rows = M('GREATER_THAN', M('FRACT', M('DIVIDE', Y, 0.9)), 0.62)
    field = mix(rows, rgb(COL['field']), rgb(COL['field2']))
    is_fair = M('GREATER_THAN', X, M('ADD', 1.3, M('MULTIPLY', wob, 0.6)))
    is_field = M('LESS_THAN', X, FENCE_X - 0.25)
    col = mix(is_fair, rough, fair)
    col = mix(is_field, col, field)
    # dirt yard around the burrow door (origin) and around the cutaway top
    r = M('SQRT', M('ADD', M('MULTIPLY', X, X), M('MULTIPLY', Y, Y)))
    yard = M('LESS_THAN', r, M('ADD', 1.15, wob))
    col = mix(yard, col, rgb(COL['dirt']))
    # cart path
    cp = M('MULTIPLY', M('GREATER_THAN', X, 4.0), M('LESS_THAN', X, 5.2))
    col = mix(cp, col, rgb(COL['path']))
    # speckle dots everywhere (darker version of the local colour)
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 7.0; L.new(tc.outputs['Object'], vor.inputs['Vector'])
    dots = M('LESS_THAN', vor.outputs['Distance'], 0.085)
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs[0].default_value = 1.0
    L.new(col, dk.inputs[6]); dk.inputs[7].default_value = (0.72, 0.68, 0.62, 1)
    col = mix(dots, col, dk.outputs[2])
    pr = N.new('ShaderNodeBsdfPrincipled'); L.new(col, pr.inputs['Base Color']); out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    toon2.toonify(m, **TOON); return m

def ground(col, size=200.0, n=200):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    kill = []
    for v in bm.verts: v.co.x += 30.0; v.co.z = G(v.co.x, v.co.y)
    # open the ground in front of the cutaway face (y < 0) so side-view cameras look straight at the cut
    for f in bm.faces:
        c = f.calc_center_median()
        if CX - 9 < c.x < CX + 14 and c.y < 0.0: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    me = bpy.data.meshes.new('ground'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('ground', me); col.objects.link(o); me.materials.append(ground_mat()); return o

def _flat(name, c, **kw): return gsset.flat_mat(name, c, dict(TOON, **kw) if kw else TOON)

def box(bm, c, s, rz=0.0):
    g = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((*s, 1)), verts=g['verts'])

def obj(col, bm, name, mat, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

def fence(col, x=FENCE_X, y0=-30, y1=40, step=2.4):
    bm = bmesh.new(); y = y0
    while y <= y1:
        box(bm, Vector((x, y, G(x, y) + 0.45)), (0.12, 0.12, 0.95)); y += step
    for zz in (0.42, 0.78):
        yy = y0
        while yy < y1:
            box(bm, Vector((x, yy + step / 2, G(x, yy) + zz)), (0.06, step + 0.1, 0.09)); yy += step
    return obj(col, bm, 'fence', _flat('fencewood', COL['wood']))

def cart_path_props(col):
    # bench facing the fairway, a trash bin, a sprinkler head, golf flag on the green, a ball-washer post
    bm = bmesh.new(); bx, by = 5.9, 2.6
    for dy in (-0.7, 0.7):
        box(bm, Vector((bx, by + dy, 0.22 + G(bx, by))), (0.42, 0.06, 0.44))
    box(bm, Vector((bx, by, 0.46 + G(bx, by))), (0.46, 1.7, 0.06))
    box(bm, Vector((bx + 0.22, by, 0.75 + G(bx, by))), (0.05, 1.7, 0.3))
    bench = obj(col, bm, 'bench', _flat('benchwood', COL['bench']))
    bm = bmesh.new()
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.25, radius2=0.28, depth=0.8)
    bmesh.ops.translate(bm, vec=(5.9, 4.1, 0.4 + G(5.9, 4.1)), verts=g['verts'])
    bin_ = obj(col, bm, 'trashbin', _flat('bin', (0.18, 0.32, 0.24)))
    # flag on the green
    bm = bmesh.new(); fx, fy = 13.0, 16.0
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.03, radius2=0.03, depth=2.3)
    bmesh.ops.translate(bm, vec=(fx, fy, 1.15 + G(fx, fy)), verts=g['verts'])
    pole = obj(col, bm, 'flagpole', _flat('pole', COL['pole']))
    bm = bmesh.new(); box(bm, Vector((fx + 0.36, fy, 2.05 + G(fx, fy))), (0.7, 0.03, 0.44))
    flag = obj(col, bm, 'flag', _flat('flagred', COL['flag'], sat=1.0))
    # sprinkler heads on the fairway edge
    bm = bmesh.new()
    for sx, sy in ((1.9, -1.4), (2.3, 3.8), (6.8, -3.0)):
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.05, radius2=0.04, depth=0.07)
        bmesh.ops.translate(bm, vec=(sx, sy, 0.02 + G(sx, sy)), verts=g['verts'])
    spr = obj(col, bm, 'sprinklers', _flat('sprink', COL['sprink']))
    return dict(bench=bench, flag=flag, pole=pole)

def buildings(col):
    """clubhouse + houses past the fairway, a red barn + silo beyond the farm field (Lockopia town backdrop)"""
    bm = bmesh.new(); bmr = bmesh.new()
    def house(x, y, w, d, h, rz=0.0, bmw=bm):
        z = G(x, y)
        box(bmw, Vector((x, y, z + h / 2)), (w, d, h), rz)
        g = bmesh.ops.create_cone(bmr, cap_ends=True, segments=4, radius1=max(w, d) * 0.78, radius2=0.0, depth=h * 0.6)
        bmesh.ops.transform(bmr, matrix=Matrix.Translation((x, y, z + h + h * 0.3)) @ Matrix.Rotation(math.pi / 4 + rz, 4, 'Z') @ Matrix.Diagonal((w / max(w, d), d / max(w, d), 1, 1)), verts=g['verts'])
    house(22, 34, 9, 6, 4.0, 0.1)      # clubhouse
    for i, (x, y) in enumerate(((34, 30), (40, 44), (8, 46), (-4, 50))):
        house(x, y, 5, 5, 3.6, 0.3 * i)
    walls = obj(col, bm, 'houses', _flat('housewall', COL['wall']))
    roofs = obj(col, bmr, 'roofs', _flat('roof', COL['roof']))
    bm = bmesh.new(); bmr = bmesh.new()
    house(-30, 24, 8, 12, 6.0, 0.0, bm)
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.8, radius2=1.8, depth=11)
    bmesh.ops.translate(bm, vec=(-30, 34, 5.5 + G(-30, 34)), verts=g['verts'])
    barn = obj(col, bm, 'barn', _flat('barnred', COL['barn'], sat=0.9))
    broof = obj(col, bmr, 'barnroof', _flat('barnroof', COL['roof']))
    return walls, roofs, barn

def treeline(col, seed=21):
    """row of round trees on the far side (behind the houses) + a few on the farm side"""
    rnd = random.Random(seed); bm = bmesh.new(); bmt = bmesh.new()
    pts = [(x, 58 + rnd.uniform(-4, 4)) for x in range(-50, 90, 6)] + [(-45 + rnd.uniform(-3, 3), y) for y in range(-30, 50, 7)]
    for x, y in pts:
        z = G(x, y); R = rnd.uniform(2.4, 3.6)
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=R)
        for v in g['verts']: v.co.z *= 0.85; v.co += Vector((x, y, z + R * 1.3 + 1.2))
        c = bmesh.ops.create_cone(bmt, cap_ends=True, segments=8, radius1=0.35, radius2=0.25, depth=2.6)
        bmesh.ops.translate(bmt, vec=(x, y, z + 1.3), verts=c['verts'])
    t = obj(col, bm, 'treeline', _flat('treeline', COL['treeline'], shadow_tint=(0.55, 0.6, 0.6)))
    tr = obj(col, bmt, 'treetrunks', _flat('trunk2', gsset.COL['bark']))
    return t

def fairway_tufts(col, n=900, seed=31):
    """short green grass V-marks on the fairway, sparse (Lockopia lawn ticks)"""
    rnd = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        x = rnd.uniform(1.6, 22); y = rnd.uniform(-14, 24)
        if 3.9 < x < 5.3: continue
        z = G(x, y); h = rnd.uniform(0.04, 0.08)
        for b in range(3):
            ang = (b - 1) * 0.45; rot = rnd.uniform(0, 3.14); dx, dy = math.cos(rot), math.sin(rot); w = 0.006
            v1 = bm.verts.new((x - dx * w, y - dy * w, z)); v2 = bm.verts.new((x + dx * w, y + dy * w, z))
            v3 = bm.verts.new((x + dx * math.sin(ang) * h, y + dy * math.sin(ang) * h, z + h * math.cos(ang))); bm.faces.new((v1, v2, v3))
    o = obj(col, bm, 'fairtufts', gsset.emit_mat('fairtuft', (0.16, 0.30, 0.06))); o.lineart.usage = 'EXCLUDE'; return o

def rough_tufts(col, n=2200, seed=7, cx=0.0, yr=(-16, 22)):
    """dense dry-grass tufts along the rough strip (x between the fence and the fairway), none on the yard"""
    rnd = random.Random(seed); me = bpy.data.meshes.new('roughtufts'); bm = bmesh.new()
    for i in range(n):
        x = cx + rnd.uniform(FENCE_X + 0.2, 1.4); y = rnd.uniform(*yr)
        if math.hypot(x - cx, y) < 2.0: continue
        if any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in gsset.KEEP_CLEAR): continue
        z = G(x, y) - 0.01; h = rnd.uniform(0.10, 0.22)
        c = 2 if rnd.random() < 0.12 else (0 if rnd.random() < 0.68 else 1)
        for b in range(rnd.randint(4, 6)):
            ang = rnd.uniform(-0.55, 0.55); rot = rnd.uniform(0, 3.14); w = 0.009
            dx, dy = math.cos(rot), math.sin(rot); hh = h * rnd.uniform(0.7, 1.15)
            ox, oy = rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03)
            v1 = bm.verts.new((x + ox - dx * w, y + oy - dy * w, z)); v2 = bm.verts.new((x + ox + dx * w, y + oy + dy * w, z))
            v3 = bm.verts.new((x + ox + dx * math.sin(ang) * hh, y + oy + dy * math.sin(ang) * hh, z + hh * math.cos(ang)))
            f = bm.faces.new((v1, v2, v3)); f.material_index = c
    bm.to_mesh(me); bm.free()
    for nm, cc in (('tuft_gold', (0.86, 0.68, 0.34)), ('tuft_dark', (0.6, 0.44, 0.2)), ('tuft_green', (0.42, 0.55, 0.2))):
        me.materials.append(gsset.flat_mat(nm, cc))
    o = bpy.data.objects.new('roughtufts', me); col.objects.link(o); o.lineart.usage = 'EXCLUDE'; return o

def field_rows(col, seed=41):
    """wheat-stubble tufts in rows beyond the fence"""
    rnd = random.Random(seed); bm = bmesh.new()
    for row in range(0, 70):
        y = -24 + row * 0.9
        for k in range(22):
            x = FENCE_X - 0.6 - k * 1.1 - rnd.uniform(0, 0.4); z = G(x, y); h = rnd.uniform(0.18, 0.3)
            for b in range(4):
                ang = (b - 1.5) * 0.25; rot = rnd.uniform(0, 3.14); dx, dy = math.cos(rot), math.sin(rot); w = 0.01
                v1 = bm.verts.new((x - dx * w, y - dy * w, z)); v2 = bm.verts.new((x + dx * w, y + dy * w, z))
                v3 = bm.verts.new((x + dx * math.sin(ang) * h, y + dy * math.sin(ang) * h, z + h * math.cos(ang))); bm.faces.new((v1, v2, v3))
    o = obj(col, bm, 'fieldrows', gsset.flat_mat('wheat', (0.92, 0.78, 0.45))); o.lineart.usage = 'EXCLUDE'; return o

# ---------------- cutaway ----------------
def _ribbon_mat(name, rim_off=(0.0, 0.0), z_order=0):
    """tunnel drawn on the soil face: dark interior, lighter floor, ink rim, rounded growing tip.
    Value node 'prog' = how far (m) the tunnel has been dug; 'len' = full length."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L, tc, sep, M, rgb, mix = _mix_nodes(m)
    def attr(nm):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = nm; return a.outputs['Fac']
    s = attr('s'); u = attr('u'); R = attr('r'); Ltot = attr('len')
    prog = N.new('ShaderNodeValue'); prog.name = 'prog'; prog.label = 'prog'; prog.outputs[0].default_value = 1000.0
    au = M('ABSOLUTE', u)
    cap = M('MULTIPLY', R, M('SUBTRACT', 1.0, M('SQRT', M('MAXIMUM', 0.0, M('SUBTRACT', 1.0, M('MULTIPLY', u, u))))))
    lim = M('SUBTRACT', prog.outputs[0], cap)
    visible = M('LESS_THAN', s, lim)
    # rim: sides (|u| > 1 - 0.014/R) except near the start/end where it joins another tunnel; plus the tip cap
    rimw = M('SUBTRACT', 1.0, M('DIVIDE', 0.016, R))
    side = M('GREATER_THAN', au, rimw)
    okstart = M('GREATER_THAN', s, rim_off[0]); okend = M('LESS_THAN', s, M('SUBTRACT', Ltot, rim_off[1]))
    side = M('MULTIPLY', side, M('MULTIPLY', okstart, okend))
    tip = M('MULTIPLY', M('GREATER_THAN', s, M('SUBTRACT', lim, 0.018)), M('LESS_THAN', prog.outputs[0], M('SUBTRACT', Ltot, 0.001)))
    rim = M('MAXIMUM', side, tip)
    floor = M('LESS_THAN', u, -0.45)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    col = mix(floor, rgb(COL['tunnel']), rgb(COL['tunnelfloor']))
    col = mix(M('MULTIPLY', M('GREATER_THAN', nz.outputs['Fac'], 0.62), M('LESS_THAN', au, 0.8)), col, rgb(tuple(c * 0.75 for c in COL['tunnel'])))
    col = mix(rim, col, rgb(COL['ink']))
    em = N.new('ShaderNodeEmission'); L.new(col, em.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(visible, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    out = N.new('ShaderNodeOutputMaterial'); L.new(mx.outputs[0], out.inputs[0])
    m.surface_render_method = 'DITHERED' if hasattr(m, 'surface_render_method') else None
    m.blend_method = 'CLIP'
    return m

TUNNELS = {}
def ribbon(col, name, pts, R, y=-0.004, rim_off=(0.0, 0.0), seg=0.03):
    """tunnel ribbon on the cut face along polyline pts [(x, z)], radius R (m)"""
    P = [Vector((p[0], 0.0, p[1])) for p in pts]
    # resample evenly
    dense = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int((b - a).length / seg))
        for k in range(1, n + 1): dense.append(a.lerp(b, k / n))
    # smooth corners
    for _ in range(4):
        dense = [dense[0]] + [(dense[i - 1] + dense[i] * 2 + dense[i + 1]) / 4 for i in range(1, len(dense) - 1)] + [dense[-1]]
    acc = [0.0]
    for i in range(1, len(dense)): acc.append(acc[-1] + (dense[i] - dense[i - 1]).length)
    bm = bmesh.new(); rows = []
    for i, p in enumerate(dense):
        d = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized(); nrm = Vector((-d.z, 0, d.x))
        row = [bm.verts.new((p + nrm * (R * uu)) + Vector((0, y, 0))) for uu in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        rows.append(row)
    for A, B in zip(rows[:-1], rows[1:]):
        for k in range(4): bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    # extend the start with a round cap behind (so the beginning has a rounded end too)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    sa = me.attributes.new('s', 'FLOAT', 'POINT'); ua = me.attributes.new('u', 'FLOAT', 'POINT')
    ra = me.attributes.new('r', 'FLOAT', 'POINT'); la = me.attributes.new('len', 'FLOAT', 'POINT')
    for i in range(len(dense)):
        for k, uu in enumerate((-1.0, -0.5, 0.0, 0.5, 1.0)):
            vi = i * 5 + k; sa.data[vi].value = acc[i]; ua.data[vi].value = uu; ra.data[vi].value = R; la.data[vi].value = acc[-1]
    m = _ribbon_mat(name + '_m', rim_off); me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.lineart.usage = 'EXCLUDE'
    TUNNELS[name] = dict(obj=o, mat=m, pts=dense, acc=acc, R=R, length=acc[-1])
    return TUNNELS[name]

def chamber(col, name, c, rx, rz, y=-0.0035):
    """oval room on the cut face (ink rim), grows with object scale"""
    bm = bmesh.new(); n = 40; ring = []; inner = []
    cen = bm.verts.new((0, 0, 0))
    for k in range(n):
        a = k / n * 2 * math.pi; ring.append(bm.verts.new((math.cos(a) * rx, 0, math.sin(a) * rz)))
        inner.append(bm.verts.new((math.cos(a) * (rx - 0.017), 0, math.sin(a) * (rz - 0.017))))
    for k in range(n):
        f = bm.faces.new((inner[k], inner[(k + 1) % n], ring[(k + 1) % n], ring[k])); f.material_index = 1
        bm.faces.new((cen, inner[(k + 1) % n], inner[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(gsset.emit_mat(name + '_in', COL['tunnel'])); me.materials.append(gsset.emit_mat(name + '_rim', COL['ink']))
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = (c[0], y, c[1]); o.lineart.usage = 'EXCLUDE'
    floor = bpy.data.meshes.new(name + '_floor'); bm = bmesh.new(); pts = []
    for k in range(n // 2 + 1):
        a = math.pi + k / (n // 2) * math.pi; pts.append(bm.verts.new((math.cos(a) * (rx - 0.02), 0, math.sin(a) * (rz - 0.02))))
    bm.faces.new(pts); bm.to_mesh(floor); bm.free(); floor.materials.append(gsset.emit_mat(name + '_fl', COL['tunnelfloor']))
    fo = bpy.data.objects.new(name + '_floor', floor); col.objects.link(fo); fo.parent = o; fo.location = (0, -0.0004, -rz * 0.45); fo.scale = (1, 1, 0.55)
    fo.lineart.usage = 'EXCLUDE'
    return o

def soil_block(col, x0, x1, depth=2.6, thick=1.6):
    bm = bmesh.new(); box(bm, Vector(((x0 + x1) / 2, thick / 2, -depth / 2 - 0.01)), (x1 - x0, thick, depth))
    o = obj(col, bm, 'soilblock', gsset.soil_mat())
    o.lineart.usage = 'OCCLUSION_ONLY'
    # grass lip along the top edge of the cut + tufts (the world continues above)
    bm = bmesh.new(); box(bm, Vector(((x0 + x1) / 2, 0.03, -0.012)), (x1 - x0, 0.06, 0.03))
    lip = obj(col, bm, 'cutlip', gsset.flat_mat('cutlip', (0.5, 0.62, 0.26)))
    rnd = random.Random(4); bm = bmesh.new()
    for i in range(int((x1 - x0) * 70)):
        x = x0 + rnd.random() * (x1 - x0); yy = 0.01 + rnd.random() * 0.5; h = rnd.uniform(0.05, 0.13)
        for k in range(3):
            ang = (k - 1) * 0.4; rot = rnd.uniform(0, 3.14); dx, dy = math.cos(rot), math.sin(rot); w = 0.007
            v1 = bm.verts.new((x - dx * w, yy - dy * w, 0)); v2 = bm.verts.new((x + dx * w, yy + dy * w, 0))
            v3 = bm.verts.new((x + dx * math.sin(ang) * h, yy + dy * math.sin(ang) * h, h * math.cos(ang))); bm.faces.new((v1, v2, v3))
    t = obj(col, bm, 'cuttufts', gsset.emit_mat('cuttuft', (0.22, 0.36, 0.08))); t.lineart.usage = 'EXCLUDE'
    return o

def surface_hole_marker(col, x, name):
    """the dark mouth where a tunnel meets the surface, seen from the side"""
    bm = bmesh.new(); ring = []
    for k in range(20):
        a = k / 20 * 2 * math.pi; ring.append(bm.verts.new((x + math.cos(a) * 0.09, 0.08 + math.sin(a) * 0.07, 0.004)))
    bm.faces.new(ring)
    return obj(col, bm, name, gsset.emit_mat(name + '_m', gsset.COL['hole']))
