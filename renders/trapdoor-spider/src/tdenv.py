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
    def ok(x, y, clear=0.5): return math.hypot(x, y - YC) > clear and abs(x) < 3.1
    for i in range(70):
        x, y = rr.uniform(-3.0, 3.0), rr.uniform(FY + 0.25, 3.6)
        if ok(x, y, 0.55): _flower((x, y), rr.choice(['#ffffff', '#ffb3d1', '#ffd23f', '#b48cff', '#ff8a5c']), rr, rr.uniform(0.08, 0.15))
    for i in range(90):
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
