# Trapdoor spider v2 set dressing (aadi v1 notes): many greens instead of one, red maple + yellow/olive trees, flowers,
# grass tufts, mushrooms and fallen leaves; woven silk material for the lining; lid hinged on the LEFT with a visible silk hinge.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import common
from lib3 import toon, outline, srgb
from common import toon_base

GREENS = ['#2f7d32', '#3f9a3a', '#5aae3e', '#79bf45', '#9ccc4a', '#4e8f2a', '#2e6f4a', '#6aa84f', '#87b13a', '#3c8a5c']
MOSSES = ['#4a8f2e', '#6aaa36', '#8dbb3c', '#3d7d3a', '#5d9a54', '#a6c248', '#2f6b3c']
LEAVES = ['#3f8f5a', '#6fb24a', '#a8c83c', '#d8a531', '#c4472f', '#2f6d45', '#88b85a', '#e07b2a']
FERNS = ['#3f9a3a', '#5fb043', '#2f7f3b', '#7cb83f', '#4a9a5a']

def recolor(seed=21):
    rr = random.Random(seed)
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.data.materials: continue
        n = o.name.split('.')[0]
        if n in ('mossclump', 'mossmound') or n.endswith('_moss'): c = rr.choice(MOSSES)
        elif n == 'fern': c = rr.choice(FERNS)
        elif n == 'bank': c = rr.choice(['#4e8f2a', '#5aa040', '#3f8a3a'])
        elif n in ('leaf', 'bush'): continue
        else: continue
        o.data.materials[0] = toon('env' + c, c)
    # trees: one colour per tree (a red maple and some yellow/olive among the greens, like aadi ref 07)
    for g in [o for o in bpy.data.objects if o.name.startswith('tree_')]:
        c = rr.choice(LEAVES); m = toon('env' + c, c)
        for ch in g.children:
            if ch.name.split('.')[0] in ('leaf', 'bush'): ch.data.materials[0] = m

def _flower(loc, color, rr, h=0.12):
    st = common.prim('cylinder', 'fl_stem', (loc[0], loc[1], h / 2), (0.006, 0.006, h / 2), toon('fl_stem', '#3f8a35'), vertices=6)
    parts = [st]; P = toon('fl' + color, color); C = toon('fl_c', '#ffd23f')
    for k in range(5):
        a = 2 * math.pi * k / 5 + rr.uniform(-0.1, 0.1)
        parts.append(common.prim('uv_sphere', 'petal', (loc[0] + math.cos(a) * 0.022, loc[1] + math.sin(a) * 0.022, h), (0.02, 0.012, 0.005), P, rot=(0, 0, a), segments=10, ring_count=5))
    parts.append(common.prim('uv_sphere', 'fl_ctr', (loc[0], loc[1], h + 0.004), (0.011, 0.011, 0.007), C, segments=10, ring_count=5))
    for p in parts: outline(p, 0.0025); p['kind'] = 'set'
    return parts
def _tuft(loc, color, rr, h=0.16):
    out = []
    for k in range(7):
        a = rr.uniform(0, 2 * math.pi); tilt = rr.uniform(0.1, 0.45); hh = h * rr.uniform(0.6, 1.1)
        b = common.prim('cone', 'tuft', (loc[0], loc[1], hh / 2), (0.008, 0.008, hh / 2), toon('env' + color, color), rot=(tilt * math.cos(a), tilt * math.sin(a), 0), vertices=5)
        b['kind'] = 'set'; out.append(b)
    return out
def _mush(loc, rr):
    s = rr.uniform(0.7, 1.2)
    st = common.prim('cylinder', 'mush_st', (loc[0], loc[1], 0.03 * s), (0.01 * s, 0.01 * s, 0.03 * s), toon('mush_st', '#f2e6cf'), vertices=8)
    cap = common.prim('uv_sphere', 'mush_cap', (loc[0], loc[1], 0.062 * s), (0.035 * s, 0.035 * s, 0.02 * s), toon('mush_cap', rr.choice(['#c8452f', '#d98b3a', '#b5653a'])), segments=14, ring_count=7)
    for p in (st, cap): outline(p, 0.003); p['kind'] = 'set'
def _dead_leaf(loc, rr):
    c = rr.choice(['#b5652e', '#d08a35', '#8a5a2b', '#c9a24a'])
    o = common.prim('uv_sphere', 'dleaf', (loc[0], loc[1], 0.004), (0.045, 0.024, 0.004), toon('dl' + c, c), rot=(0, 0, rr.uniform(0, 3.14)), segments=10, ring_count=5)
    outline(o, 0.002); o['kind'] = 'set'

def dress(FY, YC, seed=7):
    """flowers, grass tufts, mushrooms, fallen leaves on the slope (door area and the camera side kept clear)"""
    rr = random.Random(seed)
    def ok(x, y, clear=0.5): return math.hypot(x, y - YC) > (clear if y < YC + 0.45 else 0.32) and abs(x) < 3.1
    for i in range(110):
        x, y = rr.uniform(-3.0, 3.0), rr.uniform(FY + 0.25, 3.6)
        if ok(x, y, 0.55): _flower((x, y), rr.choice(['#ffffff', '#ffb3d1', '#ffd23f', '#b48cff', '#ff8a5c']), rr, rr.uniform(0.08, 0.15))
    for i in range(160):
        x, y = rr.uniform(-3.0, 3.0), rr.uniform(FY + 0.08, 3.4)
        if ok(x, y, 0.45): _tuft((x, y), rr.choice(['#9ccc4a', '#b8d45a', '#6aa84f', '#c8c060', '#4e8f2a']), rr, rr.uniform(0.1, 0.2))
    for i in range(14):
        x, y = rr.uniform(-2.8, 2.8), rr.uniform(FY + 0.3, 2.5)
        if ok(x, y, 0.6): _mush((x, y), rr)
    for i in range(60):
        x, y = rr.uniform(-3.0, 3.0), rr.uniform(FY + 0.06, 3.0)
        if ok(x, y, 0.36): _dead_leaf((x, y), rr)

def woven_silk(name='silk_woven', base='#f1ead8', thread='#bfae8c'):
    """cel shader whose base colour is a criss-cross weave (two diagonal wave bands) so the lining reads as silk cloth"""
    def mk(nt):
        N = nt.nodes; L = nt.links
        tc = N.new('ShaderNodeTexCoord')
        def band(rot, scale):
            mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = rot
            L.new(tc.outputs['Object'], mp.inputs['Vector'])
            w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.inputs['Scale'].default_value = scale
            w.inputs['Distortion'].default_value = 0.0; w.inputs['Detail'].default_value = 0.0
            L.new(mp.outputs['Vector'], w.inputs['Vector'])
            r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.78; r.color_ramp.elements[1].position = 0.92
            L.new(w.outputs['Fac'], r.inputs[0]); return r.outputs[0]
        # four diagonal thread sets (mixing z with x and with y) so the weave crosses on walls, floors and the lid alike
        bs = [band((0.0, 0.785, 0.0), 45.0), band((0.0, -0.785, 0.0), 45.0), band((0.0, 0.0, 0.785), 45.0), band((0.0, 0.0, -0.785), 45.0)]
        c_ = band((0.785, 0.0, 1.57), 16.0)
        m1 = N.new('ShaderNodeMath'); m1.operation = 'MAXIMUM'; L.new(bs[0], m1.inputs[0]); L.new(bs[1], m1.inputs[1])
        m2 = N.new('ShaderNodeMath'); m2.operation = 'MAXIMUM'; L.new(bs[2], m2.inputs[0]); L.new(bs[3], m2.inputs[1])
        mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(m1.outputs[0], mx.inputs[0]); L.new(m2.outputs[0], mx.inputs[1])
        mx2 = N.new('ShaderNodeMath'); mx2.operation = 'MULTIPLY_ADD'; mx2.inputs[1].default_value = 0.35
        L.new(c_, mx2.inputs[0]); L.new(mx.outputs[0], mx2.inputs[2])
        cl = N.new('ShaderNodeClamp'); L.new(mx2.outputs[0], cl.inputs[0])
        col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'
        col.inputs[6].default_value = (*srgb(base), 1); col.inputs[7].default_value = (*srgb(thread), 1)
        L.new(cl.outputs[0], col.inputs['Factor']); return col.outputs[2]
    return toon_base(name, mk)

def silk_soft(name='silk_soft', base='#f1e9d8', strand='#fffef9', shade='#ddd2bd', sheen='#fff8ec'):
    """final v3 (aadi: the woven grid lining wasn't nice to look at): soft pearly silk - loose wavy strands
    drawn over a warm ivory sheet, faint darker matting, and a cool pearly sheen at grazing angles"""
    def mk(nt):
        N = nt.nodes; L = nt.links
        tc = N.new('ShaderNodeTexCoord')
        def strands(rot, scale, dist, seed):
            mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = rot; mp.inputs['Location'].default_value = (seed, seed * 0.7, seed * 0.3)
            L.new(tc.outputs['Object'], mp.inputs['Vector'])
            w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.inputs['Scale'].default_value = scale
            w.inputs['Distortion'].default_value = dist * 0.5; w.inputs['Detail'].default_value = 1.0; w.inputs['Detail Scale'].default_value = 1.5
            L.new(mp.outputs['Vector'], w.inputs['Vector'])
            r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.9; r.color_ramp.elements[1].position = 0.975
            L.new(w.outputs['Fac'], r.inputs[0]); return r.outputs[0]
        s1 = strands((0.0, 0.0, 0.45), 22.0, 6.0, 0.0); s2 = strands((0.0, 0.0, -0.6), 26.0, 7.0, 3.1); s3 = strands((1.2, 0.3, 0.0), 18.0, 5.0, 7.3)
        m1 = N.new('ShaderNodeMath'); m1.operation = 'MAXIMUM'; L.new(s1, m1.inputs[0]); L.new(s2, m1.inputs[1])
        m2 = N.new('ShaderNodeMath'); m2.operation = 'MAXIMUM'; L.new(m1.outputs[0], m2.inputs[0]); L.new(s3, m2.inputs[1])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 3.0
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        nr = N.new('ShaderNodeValToRGB'); nr.color_ramp.elements[0].position = 0.45; nr.color_ramp.elements[1].position = 0.75
        L.new(nz.outputs['Fac'], nr.inputs[0])
        c0 = N.new('ShaderNodeMix'); c0.data_type = 'RGBA'; c0.inputs[6].default_value = (*srgb(base), 1); c0.inputs[7].default_value = (*srgb(shade), 1)
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.3; L.new(nr.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], c0.inputs['Factor'])
        c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; c1.inputs[7].default_value = (*srgb(strand), 1)
        L.new(c0.outputs[2], c1.inputs[6]); L.new(m2.outputs[0], c1.inputs['Factor'])
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
        sr = N.new('ShaderNodeValToRGB'); sr.color_ramp.elements[0].position = 0.35; sr.color_ramp.elements[1].position = 0.9
        L.new(lw.outputs['Facing'], sr.inputs[0])
        c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; c2.inputs[7].default_value = (*srgb(sheen), 1)
        sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 0.4; L.new(sr.outputs[0], sm.inputs[0]); L.new(sm.outputs[0], c2.inputs['Factor'])
        L.new(c1.outputs[2], c2.inputs[6]); return c2.outputs[2]
    return toon_base(name, mk)

def hinge_left(H, YC, mat):
    """move the lid's hinge to its left (-x) edge and add a visible silk hinge strap"""
    piv, lid = H['lid']
    hp = Vector((-0.215, YC, 0.006))
    wm = Matrix.Translation((0.0, YC, -0.05))            # tdset's closed-lid placement
    piv.location = hp; piv.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    lid.matrix_world = wm
    # strap: a curved silk band from the rim over the hinge line onto the lid top (bends with the lid in two parts)
    def band(name, pts, w):
        bm = bmesh.new(); vs = []
        for p in pts: vs.append((bm.verts.new(p + Vector((0, -w, 0))), bm.verts.new(p + Vector((0, w, 0)))))
        for (a, b), (c, d) in zip(vs[:-1], vs[1:]): bm.faces.new((a, b, d, c))
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.012)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['kind'] = 'set'; return o
    rim = band('hinge_rim', [Vector((-0.31 + 0.1 * k / 6, YC, 0.006 + 0.004 * math.sin(math.pi * k / 6))) for k in range(7)], 0.07)
    top = band('hinge_lid', [Vector((0.0 + 0.09 * k / 6, 0.0, 0.004 * math.sin(math.pi * k / 6))) for k in range(7)], 0.07)
    top.parent = piv; top.matrix_parent_inverse = Matrix.Identity(4); top.location = (0.0, 0.0, wm.translation.z + 0.051 - hp.z)
    return rim, top

# ------------------------------------------------------------------ v3 (aadi v2): no flat green walls anywhere
def grass_mat(name='grass_var'):
    """mottled meadow: big soft patches of three greens + fine light flecks (cel shaded)"""
    def mk(nt):
        N = nt.nodes; L = nt.links
        tc = N.new('ShaderNodeTexCoord')
        n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.6; n1.inputs['Detail'].default_value = 2.0
        L.new(tc.outputs['Object'], n1.inputs['Vector'])
        r1 = N.new('ShaderNodeValToRGB'); cr = r1.color_ramp; cr.interpolation = 'CONSTANT'
        cr.elements[0].position = 0.0; cr.elements[0].color = (*srgb('#3f8a34'), 1)
        cr.elements[1].position = 0.47; cr.elements[1].color = (*srgb('#5ea543'), 1)
        e = cr.elements.new(0.6); e.color = (*srgb('#7bb84c'), 1)
        e = cr.elements.new(0.7); e.color = (*srgb('#97c455'), 1)
        L.new(n1.outputs['Fac'], r1.inputs[0])
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 38.0
        L.new(tc.outputs['Object'], n2.inputs['Vector'])
        r2 = N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = 0.66; r2.color_ramp.elements[1].position = 0.7
        L.new(n2.outputs['Fac'], r2.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*srgb('#c4dc78'), 1)
        L.new(r2.outputs[0], mx.inputs['Factor']); L.new(r1.outputs[0], mx.inputs[6])
        return mx.outputs[2]
    return toon_base(name, mk)

def carpet(FY, YC, X0, X1, hole=0.27):
    """thin mottled grass sheet over the flat cutaway top (hole + lid seat left open), cut at the face"""
    G = grass_mat(); bm = bmesh.new(); nx, ny = 64, 46; y1 = 4.0
    vs = [[bm.verts.new((X0 + (X1 - X0) * i / nx, FY + 0.004 + (y1 - FY - 0.004) * j / ny, 0.004)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            q = (vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1])
            c = sum((v.co for v in q), Vector()) / 4
            if math.hypot(c.x, c.y - YC) < hole: continue
            bm.faces.new(q)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new('carpet'); bm.to_mesh(me); bm.free(); me.materials.append(G)
    o = bpy.data.objects.new('carpet', me); bpy.context.scene.collection.objects.link(o); o['kind'] = 'set'
    for n in ('side_ground', 'far_ground'):
        for x in bpy.data.objects:
            if x.name.split('.')[0] == n: x.data.materials[0] = G
    return o

def backdrop(seed=31):
    """the far bank (y=4, 2 high) was a flat green wall: hedge of mixed bushes, rocks, tall ferns and colourful trees on and in front of it"""
    import trees
    from tdset import fern
    rr = random.Random(seed)
    for i in range(46):
        x = -4.2 + 8.4 * i / 45 + rr.uniform(-0.1, 0.1); y = rr.uniform(3.55, 3.95)
        trees.build('bush', loc=(x, y, 0.0), radius=rr.uniform(0.22, 0.42), leaf=rr.choice(GREENS + ['#b5c94a', '#d9a336', '#7c9f3a']), seed=i)
        if i % 3 == 0: fern((x + 0.12, y - 0.25, 0.0), size=rr.uniform(0.35, 0.55), seed=i, color=rr.choice(FERNS))
        if i % 4 == 1:
            r = common.prim('ico_sphere', 'brock', (x, y - 0.2, 0.05), (rr.uniform(0.1, 0.2), rr.uniform(0.08, 0.14), rr.uniform(0.07, 0.12)), toon('brock', rr.choice(['#a39e8c', '#8f8a7a', '#b8b2a0'])), subdivisions=2)
            common.disp(r, 0.03, 0.2); outline(r, 0.005); r['kind'] = 'set'
    for i in range(22):
        x = -4.5 + 9.0 * i / 21 + rr.uniform(-0.15, 0.15); y = rr.uniform(4.2, 5.6)
        trees.build(rr.choice(['deciduous', 'deciduous', 'pine', 'aspen']), loc=(x, y, 2.0), height=rr.uniform(1.0, 1.7), leaf=rr.choice(LEAVES), seed=40 + i)
    for i in range(40):                                        # bushes + flowers along the bank top edge
        x = rr.uniform(-4.5, 4.5); y = rr.uniform(4.05, 4.4)
        trees.build('bush', loc=(x, y, 2.0), radius=rr.uniform(0.18, 0.3), leaf=rr.choice(GREENS + ['#c9d34a']), seed=90 + i)
