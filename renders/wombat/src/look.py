# Look-quality pass (aadi 2026-12-03, PETOPIA reference; production/lessons-look-quality.md):
# painted fur strokes on the animals, pebble/grain speckle on the soil, and a stronger per-scene grade on the set only
# (the animals stay untinted, so they stay warmer than the background and pop).
import bpy

def _src(mat):
    """the colour socket feeding the final emission (before the time-of-day tint when there is one)"""
    N = mat.node_tree.nodes
    tgt = N['TOD'].inputs[6] if 'TOD' in N else [n for n in N if n.type == 'EMISSION'][0].inputs['Color']
    return tgt

def _overlay(mat, mask_dark, mask_light, dark, light):
    nt = mat.node_tree; N = nt.nodes; L = nt.links; tgt = _src(mat)
    if not tgt.is_linked: return
    src = tgt.links[0].from_socket; L.remove(tgt.links[0])
    def mul(a, k):
        m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs['Factor'].default_value = 1.0
        L.new(a, m.inputs[6]); m.inputs[7].default_value = (k[0], k[1], k[2], 1); return m.outputs[2]
    m1 = N.new('ShaderNodeMix'); m1.data_type = 'RGBA'; L.new(mask_dark, m1.inputs['Factor']); L.new(src, m1.inputs[6]); L.new(mul(src, dark), m1.inputs[7])
    out = m1.outputs[2]
    if mask_light is not None:
        m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; L.new(mask_light, m2.inputs['Factor']); L.new(out, m2.inputs[6]); L.new(mul(out, light), m2.inputs[7])
        out = m2.outputs[2]
    L.new(out, tgt)

def _mask(nt, coord, scale, lo, hi, invert=False, detail=2.0, kind='noise'):
    N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale
    L.new(tc.outputs[coord], mp.inputs['Vector'])
    if kind == 'noise':
        tx = N.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 1.0; tx.inputs['Detail'].default_value = detail; sock = tx.outputs['Fac']
    else:
        tx = N.new('ShaderNodeTexVoronoi'); tx.inputs['Scale'].default_value = 1.0; sock = tx.outputs['Distance']; invert = not invert
    L.new(mp.outputs[0], tx.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi
    if invert: r.inputs['To Min'].default_value = 1.0; r.inputs['To Max'].default_value = 0.0
    L.new(sock, r.inputs['Value']); return r.outputs['Result']

def fur(mat, along=10.0, across=34.0, dark=(0.52, 0.5, 0.56), light=(1.3, 1.26, 1.18)):
    """short painted fur strokes running along the body (Generated coords stick to the undeformed mesh)"""
    nt = mat.node_tree
    md = _mask(nt, 'Generated', (along, across, across), 0.57, 0.6)
    ml = _mask(nt, 'Generated', (along * 1.1, across * 1.2, across * 1.2), 0.41, 0.38)
    _overlay(mat, md, ml, dark, light)

def speckle(mat, scale=14.0, dark=(0.58, 0.54, 0.52), light=(1.2, 1.17, 1.1)):
    """pebbles and grain on soil and ground: small dark dots plus soft lighter patches"""
    nt = mat.node_tree
    md = _mask(nt, 'Object', (scale, scale, scale), 0.0, 0.13, kind='voronoi')
    ml = _mask(nt, 'Object', (scale * 0.3,) * 3, 0.55, 0.6, detail=4.0)
    _overlay(mat, md, ml, dark, light)

def apply(chars=('zone_wombat_body', 'zone_dingo_body', 'zone_joey_body'), soils=('soilbands_0.00', 'wood_floor', 'spoil', 'spoil_l', 'turf', 'under', 'burrow')):
    for n in chars:
        m = bpy.data.materials.get(n)
        if m: fur(m)
    for n in soils:
        m = bpy.data.materials.get(n)
        if m: speckle(m)

def pebbles(W, n=160, seed=11):
    """pebbles scattered on the ground in front of and around the burrow (PETOPIA: no empty ground in close shots)"""
    import random, math, common
    rnd = random.Random(seed); G = W['ground']; FY = W['FY']; YC = W['YC']
    mats = [common.toon('pebble' + c, c) for c in ('#cfc3ae', '#a89a86', '#e2d6bf', '#8f8272')]
    for i in range(n):
        x = rnd.uniform(-3.5, 4.5); y = rnd.uniform(FY + 0.03, FY + 2.2)
        if math.hypot(x + 0.5, y - YC - 0.6) < 0.75: continue        # keep the door and spoil heap clear
        r = rnd.uniform(0.012, 0.035)
        o = common.prim('uv_sphere', 'pebble', (x, y, G(x, y) + r * 0.25), (r, r * rnd.uniform(0.7, 1.0), r * 0.55), mats[i % 4], rot=(0, 0, rnd.uniform(0, 3)), segments=10, ring_count=6)
        common.outline(o, 0.003); o['kind'] = 'set'
