"""Pistol shrimp v2 (Lockopia rebuild): the ONE persistent reef-flat set, real metres (shrimp ~5 cm).
Toon: 3 hard bands (toon2), Line Art ink, speckle decals, one hard sun, cel caustics, mist-to-water fade in the compositor.
The burrow sits at the origin; the side cutaway (section block) is the same burrow cut at y=0."""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import toon2

SAND = (0.93, 0.83, 0.62)          # warm pale reef sand (sRGB-ish, used as linear base for emission toon)
SAND_DEEP = (0.62, 0.47, 0.30)     # cut face (damp sand)
TUNNEL = (0.20, 0.12, 0.07)
WATER_TOP = (0.16, 0.55, 0.72)
WATER_FAR = (0.36, 0.74, 0.80)
WATER_SURF = (0.70, 0.94, 0.97)
INK = toon2.INK

def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def G(x, y):
    """sand height: gentle ripples + slow swells; flat (0) near the burrow except the mound"""
    r = math.hypot(x, y)
    rip = 0.004 * math.sin(x * 38 + 3 * noise.noise(Vector((x * 1.2, y * 1.2, 0)))) * min(1, max(0, (r - 0.12) / 0.2))
    swell = 0.05 * noise.noise(Vector((x * 0.6, y * 0.6, 0.3))) * min(1, r / 1.0)
    return rip + swell + mound(x, y)

def mound(x, y):
    """excavated sand fan pushed out of the door toward +x (the shrimp bulldozes it out one side)"""
    d = math.hypot((x - 0.06) / 1.25, y)
    h = 0.022 * max(0, 1 - (d / 0.09) ** 2) ** 1.5
    rim = 0.007 * max(0, 1 - abs(math.hypot(x, y) - 0.038) / 0.018)
    crater = -0.016 * max(0, 1 - (math.hypot(x, y) / 0.032) ** 2) ** 0.7
    return h + rim + crater

def _emit_mat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); o = N.new('ShaderNodeOutputMaterial')
    m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m

def _flat_mat(name, col, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; p.inputs['Base Color'].default_value = (*lin(col), 1)
    toon2.toonify(m, **kw); return m

def sand_material(caustic=False):
    """sand: 3 tinted bands + sparse speckles + cel caustic net (lighter band only where lit)"""
    m = bpy.data.materials.new('sand_toon'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); dif = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs[0], bw.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; E = ramp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.5, 0.52, 0.72, 1); E[1].position = 0.3; E[1].color = (0.72, 0.74, 0.88, 1)
    e3 = E.new(0.62); e3.color = (1.0, 1.0, 1.0, 1); L.new(bw.outputs[0], ramp.inputs[0])
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = (*lin(SAND), 1)
    tc = N.new('ShaderNodeTexCoord')
    # speckles
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 140; L.new(tc.outputs['Object'], vor.inputs['Vector'])
    sr = N.new('ShaderNodeMath'); sr.operation = 'LESS_THAN'; sr.inputs[1].default_value = 0.11; L.new(vor.outputs['Distance'], sr.inputs[0])
    gn = N.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 9; L.new(tc.outputs['Object'], gn.inputs['Vector'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.52; L.new(gn.outputs[0], gt.inputs[0])
    sp = N.new('ShaderNodeMath'); sp.operation = 'MULTIPLY'; L.new(sr.outputs[0], sp.inputs[0]); L.new(gt.outputs[0], sp.inputs[1])
    spc = N.new('ShaderNodeMix'); spc.data_type = 'RGBA'; L.new(sp.outputs[0], spc.inputs[0]); L.new(base.outputs[0], spc.inputs[6])
    spc.inputs[7].default_value = (*lin((0.62, 0.50, 0.36)), 1)
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    L.new(spc.outputs[2], mul.inputs[6]); L.new(ramp.outputs[0], mul.inputs[7]); col = mul.outputs[2]
    if caustic:   # cel caustic net: voronoi cell edges, wobbled, only in the lit band
        cv = N.new('ShaderNodeTexVoronoi'); cv.feature = 'DISTANCE_TO_EDGE'; cv.voronoi_dimensions = '4D'; cv.inputs['Scale'].default_value = 7.0
        cv.name = 'caustic'
        wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 5; L.new(tc.outputs['Object'], wn.inputs['Vector'])
        wsub = N.new('ShaderNodeVectorMath'); wsub.operation = 'SUBTRACT'; L.new(wn.outputs['Color'], wsub.inputs[0]); wsub.inputs[1].default_value = (0.5, 0.5, 0.5)
        wsc = N.new('ShaderNodeVectorMath'); wsc.operation = 'SCALE'; wsc.inputs['Scale'].default_value = 0.09; L.new(wsub.outputs[0], wsc.inputs[0])
        wadd = N.new('ShaderNodeVectorMath'); wadd.operation = 'ADD'; L.new(tc.outputs['Object'], wadd.inputs[0]); L.new(wsc.outputs[0], wadd.inputs[1])
        L.new(wadd.outputs[0], cv.inputs['Vector'])   # wobbly, uneven net (straight voronoi edges read as cracked tiles)
        drv = cv.inputs['W'].driver_add('default_value'); drv.driver.expression = 'frame/90'
        ce = N.new('ShaderNodeMath'); ce.operation = 'LESS_THAN'; ce.inputs[1].default_value = 0.02; L.new(cv.outputs['Distance'], ce.inputs[0])
        lit = N.new('ShaderNodeMath'); lit.operation = 'GREATER_THAN'; lit.inputs[1].default_value = 0.5; L.new(bw.outputs[0], lit.inputs[0])
        cm = N.new('ShaderNodeMath'); cm.operation = 'MULTIPLY'; L.new(ce.outputs[0], cm.inputs[0]); L.new(lit.outputs[0], cm.inputs[1])
        cf = N.new('ShaderNodeMath'); cf.operation = 'MULTIPLY'; cf.inputs[1].default_value = 0.13; L.new(cm.outputs[0], cf.inputs[0])
        add = N.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'MIX'; L.new(cf.outputs[0], add.inputs[0])
        L.new(col, add.inputs[6]); add.inputs[7].default_value = (*lin((1.0, 0.98, 0.86)), 1); col = add.outputs[2]
    em = N.new('ShaderNodeEmission'); L.new(col, em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    return m

def floor(size=40.0, res=0.012, center=(0, 0), name='sand', cut=False):
    """the sand floor as a grid following G(); near the burrow fine, far coarse. cut=True keeps only y>=0 (cutaway shots)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    def axis(lo, hi):
        xs = []; x = lo
        while x < hi:
            xs.append(x); a = abs(x); x += 0.004 if a < 0.16 else (0.012 if a < 0.6 else (0.06 if a < 3 else (0.25 if a < 8 else 1.0)))
        xs.append(hi); return xs
    big = size / 2; xs = axis(-big, big); ys = [y for y in axis(-big, big) if (y >= 0.0 or not cut)]
    if cut and ys[0] > 0: ys.insert(0, 0.0)
    vs = [[bm.verts.new((x, y, G(x, y))) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(sand_material(caustic=True))
    o.lineart.usage = 'OCCLUSION_ONLY'   # far ripple folds drew long parallel ink stripes
    return o

def burrow_hole(name='door'):
    """dark round door at the bottom of the crater (2.5 cm tunnel)"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0125, depth=0.002, location=(0, 0, mound(0, 0) + 0.0025))
    o = bpy.context.object; o.name = name; o.data.materials.append(_emit_mat('door_dark', lin(TUNNEL))); return o

def rock(loc, r, seed, col=(0.86, 0.80, 0.70), name='rubble', squash=0.6):
    """chunky low-poly coral rubble / shell grit (inked; carries the detail like Lockopia props)"""
    rnd = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        v.co *= rnd.uniform(0.75, 1.2)
    o.scale = (rnd.uniform(0.8, 1.5), rnd.uniform(0.7, 1.2), squash); o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    o.data.materials.append(_flat_mat('rubble_%d' % (seed % 5), col, shadow_tint=(0.62, 0.6, 0.78), mid=0.88, light=1.04, cuts=(0.25, 0.55), sat=1.0, hue=0.5))
    return o

def scatter_rubble(n=160, rmin=0.06, rmax=1.6, seed=11, coll=None):
    rnd = random.Random(seed); out = []
    cols = [(0.90, 0.86, 0.78), (0.82, 0.76, 0.66), (0.93, 0.80, 0.74), (0.74, 0.70, 0.64)]
    for i in range(n):
        a = rnd.uniform(0, 6.28); d = rmin + (rmax - rmin) * rnd.random() ** 1.6
        x, y = math.cos(a) * d, math.sin(a) * d; r = rnd.uniform(0.004, 0.012) * (1 + d)
        out.append(rock((x, y, G(x, y) + r * 0.2), r, seed + i, cols[i % 4]))
    return out

def brain_coral(loc, r, seed=1, col=(0.86, 0.62, 0.36)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=r, location=(loc[0], loc[1], G(loc[0], loc[1]) - r * 0.35))
    o = bpy.context.object; o.name = 'coral_brain'; o.scale = (1.15, 1.0, 0.72)
    rnd = random.Random(seed)
    for v in o.data.vertices:   # meander grooves: inked creases come from these
        p = v.co.normalized(); g = math.sin(p.x * 9 + 2.5 * math.sin(p.y * 7 + seed)) * math.sin(p.y * 8 + p.z * 5)
        v.co *= 1 + 0.06 * (1 if g > 0.25 else 0)
    for p in o.data.polygons: p.use_smooth = False
    o.data.materials.append(_flat_mat('coral_brain_%d' % seed, col, shadow_tint=(0.6, 0.5, 0.66), mid=0.86, light=1.05, cuts=(0.25, 0.55), sat=1.05, hue=0.5))
    return o

def branch_coral(loc, h, seed=2, col=(0.72, 0.52, 0.74), n=9):
    """staghorn clump: tapered cylinders (low-poly kit, like Lockopia trees)"""
    rnd = random.Random(seed); objs = []
    mat = _flat_mat('coral_branch_%d' % seed, col, shadow_tint=(0.58, 0.5, 0.7), mid=0.86, light=1.05, cuts=(0.25, 0.55), sat=1.05, hue=0.5)
    z0 = G(loc[0], loc[1])
    for i in range(n):
        ang = rnd.uniform(0, 6.28); tilt = rnd.uniform(0.15, 0.75); L = h * rnd.uniform(0.6, 1.0)
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.07, radius2=h * 0.035, depth=L, location=(0, 0, 0))
        o = bpy.context.object; o.name = 'coral_branch'
        d = Vector((math.sin(tilt) * math.cos(ang), math.sin(tilt) * math.sin(ang), math.cos(tilt)))
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = Vector((loc[0], loc[1], z0)) + d * L * 0.5
        o.data.materials.append(mat); objs.append(o)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=h * 0.04, location=Vector((loc[0], loc[1], z0)) + d * L)
        t = bpy.context.object; t.name = 'coral_tip'; t.data.materials.append(_flat_mat('coral_tip_%d' % seed, (0.96, 0.86, 0.9), cuts=(0.25, 0.55), sat=1.0, hue=0.5)); objs.append(t)
    return objs

def seagrass(center, radius, n=40, seed=5, col=(0.36, 0.66, 0.38), hmin=0.06, hmax=0.16):
    """curved flat blades (inked), sway driven by frame"""
    rnd = random.Random(seed); me = bpy.data.meshes.new('seagrass'); bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 6.28); d = radius * math.sqrt(rnd.random()); x = center[0] + math.cos(a) * d; y = center[1] + math.sin(a) * d
        z = G(x, y); h = rnd.uniform(hmin, hmax); rot = rnd.uniform(0, 3.14); w = h * 0.07; bend = rnd.uniform(-0.5, 0.5)
        dx, dy = math.cos(rot), math.sin(rot); nx, ny = -dy, dx; prev = None
        for k in range(5):
            t = k / 4; ww = w * (1 - 0.8 * t); off = bend * h * t * t
            vl = bm.verts.new((x - dx * ww + nx * off, y - dy * ww + ny * off, z + h * t)); vr = bm.verts.new((x + dx * ww + nx * off, y + dy * ww + ny * off, z + h * t))
            if prev: bm.faces.new((prev[0], prev[1], vr, vl))
            prev = (vl, vr)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('seagrass', me); bpy.context.scene.collection.objects.link(o)
    o['ink_thin'] = True
    m = _flat_mat('seagrass', col, shadow_tint=(0.55, 0.62, 0.72), mid=0.85, light=1.05, cuts=(0.2, 0.5), sat=1.0, hue=0.5)
    m.use_backface_culling = False; me.materials.append(m)
    return o

def shell(loc, r, seed=1, col=(0.97, 0.90, 0.84)):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, depth=r * 1.6, location=(loc[0], loc[1], G(loc[0], loc[1]) + r * 0.4))
    o = bpy.context.object; o.name = 'shell'; o.rotation_euler = (1.4, 0, random.Random(seed).uniform(0, 6.28))
    o.data.materials.append(_flat_mat('shell', col, cuts=(0.25, 0.55), sat=1.0, hue=0.5)); return o

def section_outline(w, depth, grow=1.0, width=0.025):
    """2D (x,z) outline of the cut face with the tunnel carved out (open to the crater). shapely when present,
    else the cached json (the laptop Blender has no shapely)."""
    import json, os
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'section_%.2f_%.2f_%.3f.json' % (w, depth, grow))
    try:
        from shapely.geometry import Polygon, LineString, Point
        from shapely import affinity
    except ImportError:
        return json.load(open(cache))
    nx = 300; top = [(-w / 2 + i * w / nx, G(-w / 2 + i * w / nx, 0.0) + 0.0012) for i in range(nx + 1)]
    poly = Polygon(top + [(w / 2, -depth), (-w / 2, -depth)])
    pts = [(TUNNEL_PATH[0][0], TUNNEL_PATH[0][1] + 0.04)] + list(TUNNEL_PATH)
    line = LineString(pts)
    if grow < 1.0: line = LineString([line.interpolate(t * line.length * grow, normalized=False).coords[0] for t in [i / 40 for i in range(41)]])
    hole = line.buffer(width / 2, quad_segs=10)
    if grow >= 1.0:
        cx, cz, hw, hh = CHAMBER; hole = hole.union(affinity.scale(Point(cx, cz).buffer(1.0, quad_segs=16), hw, hh))
    res = poly.difference(hole)
    if res.geom_type != 'Polygon': res = max(res.geoms, key=lambda g: g.area)
    from shapely.ops import triangulate
    res = res.simplify(0.0002)
    # densify interior points so the triangles stay small, then keep only triangles inside the cut face
    import random as _r; rnd = _r.Random(1); minx, minz, maxx, maxz = res.bounds; extra = []
    for i in range(1500):
        p = Point(rnd.uniform(minx, maxx), rnd.uniform(minz, maxz))
        if res.contains(p) and res.exterior.distance(p) > 0.004: extra.append(p.coords[0])
    from shapely.geometry import MultiPoint
    tris = [t for t in triangulate(MultiPoint(list(res.exterior.coords) + extra)) if res.contains(t.representative_point()) and t.within(res.buffer(1e-7))]
    out = [[list(c) for c in t.exterior.coords][:3] for t in tris]
    os.makedirs(os.path.dirname(cache), exist_ok=True); json.dump(out, open(cache, 'w'))
    return out

def section_block(name='section', w=0.9, depth=0.5, grow=1.0):
    """side cutaway of the burrow: the sand under the floor cut at y=0, with the tunnel carved out of it
    (characters stand inside the tunnel, in front of tunnel_back)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for tri in section_outline(w, depth, grow):
        bm.faces.new([bm.verts.new((x, 0.0, z)) for x, z in tri])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    for fc in bm.faces:
        if fc.normal.y > 0: fc.normal_flip()
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new('section_mat'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 5; wv.inputs['Distortion'].default_value = 6
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    st = N.new('ShaderNodeValToRGB'); st.color_ramp.interpolation = 'CONSTANT'; E = st.color_ramp.elements
    E[0].position = 0; E[0].color = (*lin((0.66, 0.51, 0.33)), 1); E[1].position = 0.6; E[1].color = (*lin((0.72, 0.57, 0.38)), 1)
    L.new(wv.outputs['Fac'], st.inputs[0])
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 160; L.new(tc.outputs['Object'], vor.inputs['Vector'])
    sr = N.new('ShaderNodeMath'); sr.operation = 'LESS_THAN'; sr.inputs[1].default_value = 0.1; L.new(vor.outputs['Distance'], sr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(sr.outputs[0], mx.inputs[0]); L.new(st.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin((0.45, 0.33, 0.21)), 1)
    em = N.new('ShaderNodeEmission'); L.new(mx.outputs[2], em.inputs[0]); out = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    return o

TUNNEL_PATH = [(0.0, 0.0), (0.0, -0.035), (-0.02, -0.07), (-0.06, -0.095), (-0.11, -0.11), (-0.16, -0.12)]   # (x, z) door -> chamber
CHAMBER = (-0.17, -0.125, 0.04, 0.028)   # x, z, half-width, half-height

def _ribbon_mesh(name, y, width, grow=1.0, chamber=True, chamber_scale=1.0):
    pts = [Vector((x, y, z)) for x, z in TUNNEL_PATH]
    me = bpy.data.meshes.new(name); bm = bmesh.new(); prev = None; segs = []
    for i in range(len(pts) - 1):
        for k in range(8): segs.append(pts[i].lerp(pts[i + 1], k / 8))
    segs.append(pts[-1]); segs.insert(0, pts[0] + Vector((0, 0, 0.008)))   # poke just into the crater (0.03 stuck up behind the mound as a dark block)
    nmax = max(2, int(len(segs) * grow))
    for i in range(nmax):
        p = segs[i]; q = segs[min(i + 1, len(segs) - 1)] - segs[max(i - 1, 0)]; q.y = 0
        nrm = Vector((-q.z, 0, q.x)).normalized() * width / 2
        a = bm.verts.new(p - nrm); b = bm.verts.new(p + nrm)
        if prev: bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    if chamber and grow >= 1.0:
        cx, cz, hw, hh = CHAMBER; hw *= chamber_scale; hh *= chamber_scale; ring = [bm.verts.new((cx + math.cos(t * 6.283 / 24) * hw, y, cz + math.sin(t * 6.283 / 24) * hh)) for t in range(24)]
        bm.faces.new(ring)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def tunnel(grow=1.0, width=0.025):
    """real hollow: the cut face gets a hole in the tunnel shape (boolean), a back wall sits 1.25 cm behind it,
    so the shrimp and goby can stand INSIDE the tunnel and be seen (beaver/prairie-dog style cutaway)"""
    back = _ribbon_mesh('tunnel_back', 0.026, width * 2.2, grow, chamber_scale=1.6)
    m = bpy.data.materials.new('tunnel_in'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 220; L.new(tc.outputs['Object'], vor.inputs['Vector'])
    sr = N.new('ShaderNodeMath'); sr.operation = 'LESS_THAN'; sr.inputs[1].default_value = 0.12; L.new(vor.outputs['Distance'], sr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(sr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*lin((0.42, 0.29, 0.18)), 1); mx.inputs[7].default_value = (*lin((0.30, 0.20, 0.12)), 1)
    em = N.new('ShaderNodeEmission'); L.new(mx.outputs[2], em.inputs[0]); out = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], out.inputs[0])
    back.data.materials.append(m)
    return back

def water_world(top=WATER_TOP, far=WATER_FAR, ambient=0.55, amb_col=(0.55, 0.8, 0.9)):
    """camera sees a vertical water gradient; scene is lit by one hard sun + a bluish ambient"""
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    rmp = N.new('ShaderNodeValToRGB'); E = rmp.color_ramp.elements
    E[0].position = 0.40; E[0].color = (*lin(tuple(c * 0.78 for c in far)), 1); E[1].position = 0.50; E[1].color = (*lin(far), 1)
    e2 = rmp.color_ramp.elements.new(0.535); e2.color = (*lin(top), 1)   # deeper teal just above the haze
    e3 = rmp.color_ramp.elements.new(0.64); e3.color = (*lin(WATER_SURF), 1)   # depth gradient: darker below, bright toward the surface
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    L.new(sep.outputs['Z'], mr.inputs['Value']); L.new(mr.outputs[0], rmp.inputs[0])
    bg = N.new('ShaderNodeBackground'); L.new(rmp.outputs[0], bg.inputs[0])
    amb = N.new('ShaderNodeBackground'); amb.inputs[0].default_value = (*lin(amb_col), 1); amb.inputs[1].default_value = ambient
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); out = N.new('ShaderNodeOutputWorld')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(amb.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])

def water_fade(start=0.4, depth=3.5, col=WATER_FAR, amount=0.85):
    """distance fade to water colour through the mist pass (no volumetrics, Lockopia rule)"""
    sc = bpy.context.scene; vl = sc.view_layers[0]; vl.use_pass_mist = True
    sc.world.mist_settings.start = start; sc.world.mist_settings.depth = depth; sc.world.mist_settings.falloff = 'QUADRATIC'
    sc.use_nodes = True; nt = sc.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    rl = N.new('CompositorNodeRLayers'); comp = N.new('CompositorNodeComposite')
    vl.use_pass_z = True
    msk = N.new('CompositorNodeMath'); msk.operation = 'LESS_THAN'; msk.inputs[1].default_value = 50.0; L.new(rl.outputs['Depth'], msk.inputs[0])   # world stays a gradient (mist=1 on the background flattened it)
    am = N.new('CompositorNodeMath'); am.operation = 'MULTIPLY'; am.inputs[1].default_value = amount; L.new(msk.outputs[0], am.inputs[0])
    mul = N.new('CompositorNodeMath'); mul.operation = 'MULTIPLY'; L.new(rl.outputs['Mist'], mul.inputs[0]); L.new(am.outputs[0], mul.inputs[1])
    mix = N.new('CompositorNodeMixRGB'); L.new(mul.outputs[0], mix.inputs[0]); L.new(rl.outputs['Image'], mix.inputs[1]); mix.inputs[2].default_value = (*lin(col), 1)
    L.new(mix.outputs[0], comp.inputs['Image'])

def sun(elev=38, az=-40, energy=3.2, color=(1.0, 0.97, 0.88)):
    o = toon2.hard_sun(rot=(math.radians(90 - elev), 0, math.radians(az)), energy=energy, color=color)
    d = o.data; d.angle = 0.0; d.shadow_filter_radius = 0.0; d.shadow_maximum_resolution = 0.0002
    try: d.use_shadow_jitter = False
    except Exception: pass
    sc = bpy.context.scene; sc.eevee.shadow_resolution_scale = 1.0; sc.eevee.use_shadow_jitter_viewport = False
    return o

def bommie(loc, r, seed, col=(0.72, 0.60, 0.50)):
    """distant reef outcrop: a lumpy rock mound topped with coral knobs (depth layers behind the hero set)"""
    rnd = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(loc[0], loc[1], G(loc[0], loc[1]) - r * 0.3))
    o = bpy.context.object; o.name = 'bommie'; o.scale = (1.3, 1.0, 0.8)
    for v in o.data.vertices: v.co *= rnd.uniform(0.85, 1.12)
    o.data.materials.append(_flat_mat('bommie_%d' % seed, col, shadow_tint=(0.55, 0.58, 0.78), cuts=(0.25, 0.55), sat=0.9, hue=0.5))
    out = [o]
    top = r * 0.5   # height of the bommie crown above the sand
    for i in range(4):   # inked toon corals on the crown (checker: blurry ball knobs read as blobs)
        a = rnd.uniform(0, 6.28); d = r * rnd.uniform(0.15, 0.6); x = loc[0] + math.cos(a) * d * 1.2; y = loc[1] + math.sin(a) * d
        lift = top * (1 - (d / r) ** 2) * 0.9
        if i < 3:
            k = brain_coral((x, y), r * rnd.uniform(0.2, 0.32), seed=seed * 7 + i, col=[(0.90, 0.62, 0.42), (0.80, 0.66, 0.86), (0.86, 0.80, 0.46)][i]); k.location.z += lift; out.append(k)
        else:
            for k in branch_coral((x, y), r * 0.7, seed=seed * 5 + i, col=(0.74, 0.50, 0.80), n=6): k.location.z += lift; out.append(k)
    return out

def light_rays(n=9, seed=13):
    """sun shafts from the surface: tall soft quads, additive-looking pale emission fading down (no ink, no shadow)"""
    rnd = random.Random(seed); out = []
    m = bpy.data.materials.new('ray'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    ed = N.new('ShaderNodeMath'); ed.operation = 'PINGPONG'; ed.inputs[1].default_value = 0.5; L.new(sep.outputs['X'], ed.inputs[0])
    a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY'; L.new(ed.outputs[0], a1.inputs[0]); L.new(sep.outputs['Z'], a1.inputs[1])
    a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; a2.inputs[1].default_value = 0.55; L.new(a1.outputs[0], a2.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*lin((0.85, 0.98, 1.0)), 1); tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader'); L.new(a2.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    out_n = N.new('ShaderNodeOutputMaterial'); L.new(mx.outputs[0], out_n.inputs[0])
    for attr, val in (('blend_method', 'BLEND'), ('use_transparent_shadow', True)):
        try: setattr(m, attr, val)
        except Exception: pass
    for i in range(n):
        x = rnd.uniform(-3.5, 3.5); y = rnd.uniform(2.5, 6.0); w = rnd.uniform(0.15, 0.5)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, 3.0)); o = bpy.context.object; o.name = 'ray'
        o.scale = (w, 1, 7.0); o.rotation_euler = (math.radians(90), math.radians(rnd.uniform(14, 24)), 0)
        o.data.materials.append(m); o.lineart.usage = 'EXCLUDE'
        try: o.visible_shadow = False
        except Exception: pass
        out.append(o)
    return out

def fish_school(center, n=14, seed=3, size=0.05, col=(0.3, 0.42, 0.6)):
    """small far fish (flat inked diamonds with a tail) for life in the water column"""
    rnd = random.Random(seed); me = bpy.data.meshes.new('school'); bm = bmesh.new()
    for i in range(n):
        x = center[0] + rnd.uniform(-0.6, 0.6); y = center[1] + rnd.uniform(-0.3, 0.3); z = center[2] + rnd.uniform(-0.2, 0.2); s = size * rnd.uniform(0.8, 1.2)
        vs = [bm.verts.new((x + dx * s, y, z + dz * s)) for dx, dz in ((0.5, 0), (0.05, 0.18), (-0.35, 0), (0.05, -0.18))]
        bm.faces.new(vs)
        t = [bm.verts.new((x + dx * s, y, z + dz * s)) for dx, dz in ((-0.3, 0), (-0.55, 0.14), (-0.55, -0.14))]; bm.faces.new(t)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('school', me); bpy.context.scene.collection.objects.link(o)
    m = _flat_mat('school', col, cuts=(0.25, 0.55), sat=1.0, hue=0.5); m.use_backface_culling = False; me.materials.append(m); return o

def night(moon_energy=1.1):
    """night look: same set, deep blue water, cold moon key, low ambient (aadi ref 14 mood)"""
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = moon_energy; o.data.color = (0.5, 0.64, 1.0)
    water_world(top=(0.04, 0.12, 0.26), far=(0.05, 0.16, 0.30), ambient=0.2, amb_col=(0.3, 0.42, 0.85))
    for mn in ('section_mat', 'tunnel_in', 'door_dark'):   # unlit cutaway materials: dim + cool them by hand
        m = bpy.data.materials.get(mn)
        if not m: continue
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION':
                src = n.inputs[0]; N = m.node_tree.nodes; L = m.node_tree.links
                mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
                mul.inputs[7].default_value = (0.28, 0.36, 0.62, 1)
                if src.is_linked: L.new(src.links[0].from_socket, mul.inputs[6])
                else: mul.inputs[6].default_value = src.default_value
                L.new(mul.outputs[2], src)
    sc = bpy.context.scene
    if sc.node_tree:
        for n in sc.node_tree.nodes:
            if n.type == 'MIX_RGB': n.inputs[2].default_value = (*lin((0.05, 0.16, 0.30)), 1)

def build(cut=False, coll_name='set'):
    """the whole persistent set. Returns the set collection (ink it with toon2.ink)."""
    sc = bpy.context.scene; coll = bpy.data.collections.new(coll_name); sc.collection.children.link(coll)
    before = set(bpy.data.objects)
    floor(cut=cut); burrow_hole()
    scatter_rubble()
    for i, (x, y, r, c) in enumerate([(-0.55, 0.9, 0.16, (0.86, 0.62, 0.36)), (0.8, 1.4, 0.22, (0.80, 0.70, 0.40)), (-1.3, 2.2, 0.3, (0.85, 0.55, 0.42)), (1.6, 2.6, 0.26, (0.72, 0.66, 0.38))]):
        brain_coral((x, y), r, seed=i + 1, col=c)
    for i, (x, y, h, c) in enumerate([(0.35, 0.75, 0.22, (0.72, 0.52, 0.74)), (-0.95, 1.5, 0.3, (0.92, 0.62, 0.52)), (1.2, 2.0, 0.34, (0.60, 0.62, 0.82)), (-0.3, 2.4, 0.4, (0.72, 0.52, 0.74))]):
        branch_coral((x, y), h, seed=i + 7, col=c)
    for i, (x, y, r) in enumerate([(-0.62, 0.62, 0.12), (0.78, 0.45, 0.1), (-0.8, -0.3, 0.15), (0.9, 0.9, 0.2), (-0.2, 1.2, 0.25)]):
        seagrass((x, y), r, n=int(60 * r / 0.15), seed=i + 3)
    for i, (x, y, rr) in enumerate([(-2.6, 4.5, 0.7), (1.9, 5.5, 0.9), (4.0, 3.6, 0.6), (-4.5, 3.0, 0.8), (0.2, 7.5, 1.2), (-1.5, -3.5, 0.6)]):
        bommie((x, y), rr, seed=20 + i)
    light_rays()
    fish_school((-0.6, 3.2, 0.9), seed=4); fish_school((1.6, 4.5, 1.3), n=9, seed=8, size=0.07)
    for i, (x, y) in enumerate([(0.07, -0.05), (-0.09, 0.06), (0.15, 0.1), (-0.2, -0.12)]):
        shell((x, y), 0.006, seed=i)
    if cut:
        section_block(); tunnel()
        for o in list(bpy.data.objects):
            if o not in before and o.type == 'MESH' and o.name not in ('sand',) and not o.name.startswith(('section', 'tunnel', 'door')):
                if (o.matrix_world.translation.y < 0.0): bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.data.objects:
        if o not in before:
            for c in list(o.users_collection): c.objects.unlink(o)
            coll.objects.link(o)
    return coll

def night_grade(tint=(0.40, 0.50, 0.82), fade_col=(0.05, 0.16, 0.30)):
    """toon bands ignore light strength, so night is a grade: multiply the frame by a cold tint after the water fade"""
    nt = bpy.context.scene.node_tree; N = nt.nodes; L = nt.links
    mix = [n for n in N if n.type == 'MIX_RGB'][0]; mix.inputs[2].default_value = (*lin(fade_col), 1)
    comp = [n for n in N if n.type == 'COMPOSITE'][0]
    mul = N.new('CompositorNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    mul.inputs[2].default_value = (*tint, 1); L.new(mix.outputs[0], mul.inputs[1]); L.new(mul.outputs[0], comp.inputs['Image'])
