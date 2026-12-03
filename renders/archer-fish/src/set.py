# Archer fish vs dragonfly: the one connected set, a mangrove creek cutaway in daylight.
#   build(col=None, dress=True) -> dict(front_y, level, bed, PERCH, REED_TIP, ...)
# Layout (metres; x along the creek bank, y depth with the camera at -y, z up; water surface z = 0):
#   - A creek of brackish green water runs across the middle (x -1.3..1.7), cut open at the front (FRONT_Y) so we see
#     the fish under the surface and the bugs above it in one frame. Grey-brown mangrove mud below, strata on the cut face.
#   - Mud flats on both sides (z +0.08) with pencil-like breathing roots (pneumatophores) poking up.
#   - HERO mangrove on the left bank: a short trunk on arching prop roots (some reach into the creek), a dense dark-green
#     canopy, and one long branch reaching out over the water; its bare twig tip is the dragonfly's high PERCH (~0.7 m up).
#   - A reed clump standing in the water on the right: its tip, just above the surface, is the LOW perch (the jump).
#   - Behind: a wall of mangroves along the far bank, a second creek mangrove on the right, then hills, clouds, sun.
import math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import chars                                       # puts library on sys.path
import bpy, bmesh
import common, sky, water
from common import toon, outline, prim, srgb
from mathutils import Vector, noise

FRONT_Y = -4.0                                    # v9 (aadi #2: don't cut the water): the set runs on far past every camera
LEVEL, BED = 0.0, -0.55                           # water surface, creek bed
CX0, CX1 = -1.30, 1.70                            # creek banks
CREEK_END = 3.0                                   # the creek bends away here: a mud bank closes the back of the water
FLAT = -0.07                                      # v9 (aadi: real mangroves stand in water): the forest floor floods at high tide (exposed at low tide -0.17)
TREE = (-1.75, 0.55)                              # hero mangrove trunk base (on the left mud flat)
PERCH = (0.30, 0.30, 0.46)                        # bare twig tip at the end of the branch over the water
REED = (0.95, 0.15)                               # reed clump (in the water)
REED_TIP = (0.76, 0.15, 0.17)                     # v6: right beside the leap, so she jumps AT the dragonfly (critic g5 r2)
LEAF, LEAF2, LEAF3 = '#34a13a', '#1f7e33', '#62c447'   # v9 (aadi 6:42 PM: "make the colour of the plants richer"): deep, saturated mangrove greens                 # richer greens (saturation vs the style frames)
BARK = '#5a3521'; MUD_TOP = '#8e6a4c'   # v9 (aadi: stems were dull/chalky): rich warm mangrove brown.                # wet mud top; strata warm like the style reference soil (style.md)
STRATA = [(-6.0, '#9a6a4a'), (-1.6, '#a8764f'), (-1.15, '#c08b62'), (-0.95, '#a8764f'), (-0.70, '#c08b62'), (-0.62, '#e2b467'), (-0.05, '#a3724e')]

def tube(name, pts, r0, r1, mat, col, ring=12, ink=0.004):
    ink = ink * 1.8 if ink else ink                                    # v9 (aadi: "I don't see black outlines"): bolder ink on roots and branches
    """tapered tube along points (roots, branches): r0 at the first point, r1 at the last"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); V = []; n = len(pts)
    a = None
    for i, p in enumerate(pts):                                       # v9 (critic r4: plank branch, elbowed roots): parallel-transport frame, no twist
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if a is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)); a = t.cross(up).normalized()
        else:
            a = (a - t * a.dot(t)).normalized()
        b = t.cross(a).normalized(); r = r0 + (r1 - r0) * i / (n - 1)
        V += [bm.verts.new(p + (a * math.cos(2 * math.pi * j / ring) + b * math.sin(2 * math.pi * j / ring)) * r) for j in range(ring)]
    for i in range(n - 1):
        for j in range(ring): bm.faces.new((V[i * ring + j], V[i * ring + (j + 1) % ring], V[(i + 1) * ring + (j + 1) % ring], V[(i + 1) * ring + j]))
    bm.faces.new(V[:ring][::-1]); bm.faces.new(V[-ring:])
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(mat)
    if ink: outline(o, ink)
    o['kind'] = 'set'; return o

def bez(p0, p1, p2, n=12):
    return [p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u for u in [k / (n - 1) for k in range(n)]]

def canopy(name, centre, rx, rz, n, rnd, col, ink=0.007, sub=3):
    out = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0.2, 0.8)
        c = Vector(centre) + Vector((math.cos(a) * rx * d, math.sin(a) * rx * 0.5 * d, rnd.uniform(-0.4, 0.5) * rz))
        r = rx * rnd.uniform(0.38, 0.55); lc = rnd.choice((LEAF, LEAF, LEAF2, LEAF3))
        s = prim('ico_sphere', name, c, (r, r * 0.85, r * 0.72), toon('leaf' + lc, lc), subdivisions=sub, col=col)
        common.disp(s, 0.12 * r, 0.45 * r); outline(s, ink); s['kind'] = 'set'; out.append(s)
        for pl in s.data.polygons: pl.use_smooth = True
    return out

def _bark_tide():
    """v9 (aadi #1, real mangroves): wet dark bark under the water, a pale barnacle/oyster band at the tide line, dry bark above"""
    def mk(nt):
        N = nt.nodes; g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60.0
        ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.05
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = LEVEL - 0.25; mr.inputs['From Max'].default_value = LEVEL + 0.45
        nt.links.new(g.outputs['Position'], sp.inputs[0]); nt.links.new(g.outputs['Position'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], mu.inputs[0]); nt.links.new(sp.outputs[2], ad.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1])
        nt.links.new(ad.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0])
        e[0].position = 0.0; e[0].color = (*srgb('#3e2416'), 1); e[1].position = (0.22 + 0.01) / 0.70; e[1].color = (*srgb('#6e4a32'), 1)   # subtle tide band (a pale band read as broken ends)
        e2 = e.new((0.22 + 0.12) / 0.70); e2.color = (*srgb(BARK), 1)
        return r.outputs[0]
    return common.toon_base('bark_tide', mk)

def mangrove(name, base, height, spread, col, seed=1, reach=None, roots=9, scale=1.0, aerial=4, lite=False, lean=0.0, rthin=1.0):
    """a red mangrove (Rhizophora): a trunk standing on a cage of high arching prop roots, branching limbs, a dense dark canopy,
    and thin aerial roots dropping from the limbs. v9 (aadi #1): real scale, 10-20x the fish, with a barnacle band at the tide line."""
    rnd = random.Random(seed); B = Vector(base); BK = toon('bark', BARK); BT = _bark_tide(); parts = []
    hip = B + Vector((0, 0, 0.30 * height))                                    # where the prop roots leave the trunk
    top = B + Vector((rnd.uniform(-0.1, 0.1) * height + lean * height, rnd.uniform(-0.05, 0.05) * height, 0.72 * height))   # lean: over the channel (aadi's ref photo)
    tr = 0.030 * height * scale
    parts.append(tube(name + '_trunk', bez(hip, hip.lerp(top, 0.5) + Vector((0.03 * height, 0, 0)), top), tr, 0.018 * height * scale, BT, col, ink=0.006))
    parts.append(tube(name + '_leader', bez(top, top + Vector((0.02 * height, 0, 0.12 * height)), top + Vector((0.0, 0.01 * height, 0.26 * height)), 8), 0.018 * height * scale, 0.0012 * height, BK, col, ring=8, ink=0.004))   # step 1c: no sawn-off trunk top
    parts.append(tube(name + '_trunkfoot', [hip, hip - Vector((0, 0, 0.05 * height))], tr, tr * 0.25, BT, col, ink=0.004))   # no flat cap under the trunk
    def cubic(p0, p1, p2, p3, n=18):
        return [p0 * (1 - u) ** 3 + p1 * 3 * u * (1 - u) ** 2 + p2 * 3 * u * u * (1 - u) + p3 * u ** 3 for u in [k_ / (n - 1) for k_ in range(n)]]
    for k in range(roots):                                                     # v9 (aadi's photo): prop roots ARCH - out and up from the trunk, then down into the water
        a = 2 * math.pi * k / roots + rnd.uniform(-0.3, 0.3); d = spread * rnd.uniform(0.55, 1.05); dv = Vector((math.cos(a), math.sin(a) * 0.8, 0))
        s0 = hip + Vector((0, 0, rnd.uniform(-0.02, 0.40) * height)) - dv * tr * 0.5
        end = B + dv * d; end.z = BED - 0.02 if CX0 < end.x < CX1 else FLAT - 0.02
        p1 = s0 + dv * d * rnd.uniform(0.40, 0.60) + Vector((0, 0, rnd.uniform(0.14, 0.28) * height))   # step 1c: higher, rounder arches
        p2 = end + Vector((0, 0, rnd.uniform(0.35, 0.50) * height)) + dv * d * 0.10
        r0 = 0.008 * height * scale * rnd.uniform(0.8, 1.15) * rthin
        path = cubic(s0, p1, p2, end); parts.append(tube(name + '_root', path, r0, r0 * 0.75, BT, col, ring=10, ink=0.003))
        if rnd.random() < 0.55:                                                # roots branch again lower down (the tangle)
            q = path[rnd.randint(8, 11)]; a2 = a + rnd.uniform(-0.9, 0.9); d2 = d * rnd.uniform(0.3, 0.55); dv2 = Vector((math.cos(a2), math.sin(a2) * 0.8, 0))
            e2 = q + dv2 * d2; e2.z = BED - 0.02 if CX0 < e2.x < CX1 else FLAT - 0.02
            parts.append(tube(name + '_root2', cubic(q, q + dv2 * d2 * 0.5 + Vector((0, 0, 0.05 * height)), e2 + Vector((0, 0, 0.15 * height)), e2, 12), r0 * 0.7, r0 * 0.5, BT, col, ring=8, ink=0.0025))
    cn = []
    for k in range(4):                                                         # limbs spreading into the crown
        a = 2 * math.pi * k / 4 + rnd.uniform(-0.4, 0.4); L_ = 0.28 * height
        tip = top + Vector((math.cos(a) * L_, math.sin(a) * L_ * 0.7, rnd.uniform(0.12, 0.25) * height))
        parts.append(tube(name + '_limb', bez(top, top.lerp(tip, 0.5) + Vector((0, 0, 0.06 * height)), tip, 10), 0.012 * height, 0.002 * height, BK, col, ring=8, ink=0.004))
        cn.append(tip)
        for j_ in range(2):                                                    # step 1c: every limb forks into crooked branches that vanish into the leaves
            a3 = a + rnd.uniform(-0.7, 0.7); t2 = tip + Vector((math.cos(a3) * 0.12 * height, math.sin(a3) * 0.09 * height, rnd.uniform(0.05, 0.14) * height))
            parts.append(tube(name + '_twigs', bez(tip, tip.lerp(t2, 0.5) + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), 0.02 * height)), t2, 8), 0.006 * height, 0.0008 * height, BK, col, ring=6, ink=0.003))
        if j_aer := (aerial > 0 and k % 2 == 0 and not (CX0 + 0.25 < tip.x < CX1 - 0.25)):   # a few aerial roots, never hanging into the channel
            q = top.lerp(tip, rnd.uniform(0.5, 0.9)); bot = q + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0)); bot.z = FLAT - 0.02
            parts.append(tube(name + '_aerial', cubic(q, q + Vector((0.03, 0, -0.2 * height)), bot + Vector((-0.03, 0.02, 0.25 * height)), bot, 12), 0.0035 * height, 0.0025 * height, BT, col, ring=6, ink=0.002))
    for c in cn + [top + Vector((0, 0, 0.30 * height))]:
        parts += canopy(name + '_leaf', c + Vector((0, 0, 0.06 * height)), 0.30 * height, 0.13 * height, 3 if lite else 5, rnd, col, ink=0.008, sub=2 if lite else 3)
    if reach:                                                                  # the long branch over the creek, ending in a bare twig
        p2 = Vector(reach); p0 = B + Vector((0.02, 0, min(0.55 * height, p2.z + 0.55)))
        pts = bez(p0, (p0 + p2) / 2 + Vector((0, 0, 0.12)), p2 + Vector((-0.06, 0, 0.02)), 16)
        parts.append(tube(name + '_branch', pts, 0.030 * scale, 0.008, BK, col))
        parts.append(tube(name + '_twig', bez(p2 + Vector((-0.07, 0, 0.015)), p2 + Vector((-0.035, 0, 0.012)), p2, n=8), 0.006, 0.0028, BK, col, ring=10, ink=0.002))
        for u in (0.12, 0.24, 0.36, 0.48, 0.60, 0.70):                     # leaf clusters all along the branch (none at the perch tip)
            q = pts[int(u * (len(pts) - 1))]
            parts += canopy(name + '_btuft', q + Vector((0, 0.03, 0.06)), 0.20 - 0.10 * u, 0.07, 4, rnd, col, ink=0.004)
    return parts

def _wmat(name, col, alpha):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = (*srgb(col), 1); mx.inputs[0].default_value = alpha
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; m.show_transparent_back = False; return m

def _depthtint(name, top='#f4fffc', deep='#9cd6ca', glow='#2fb3a4', amt=0.008):   # light tint: the fish keeps its own colours
    """see-through water whose tint deepens with depth (a clear waterline, darker toward the bed), like the style frames"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); ad = N.new('ShaderNodeAddShader')
    g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange'); r = N.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = BED; mr.inputs['From Max'].default_value = LEVEL
    r.color_ramp.elements[0].color = (*srgb(deep), 1); r.color_ramp.elements[1].color = (*srgb(top), 1)
    e.inputs[0].default_value = (*srgb(glow), 1); e.inputs[1].default_value = amt
    L = nt.links; L.new(g.outputs['Position'], sp.inputs[0]); L.new(sp.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0])
    L.new(r.outputs[0], t.inputs[0]); L.new(t.outputs[0], ad.inputs[0]); L.new(e.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m

def _surfmat(name, col, alpha, under='#8fd6cb', under_alpha=0.94):
    """surface sheet: see-through from above; from below it is the bright mirror of Snell's window (no sky or trees seen
    through the water from an underwater camera, critic r2)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e1 = N.new('ShaderNodeEmission'); e2 = N.new('ShaderNodeEmission')
    m1 = N.new('ShaderNodeMixShader'); m2 = N.new('ShaderNodeMixShader'); m3 = N.new('ShaderNodeMixShader')
    g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0
    e1.inputs[0].default_value = (*srgb(col), 1); e2.inputs[0].default_value = (*srgb(under), 1)
    m1.inputs[0].default_value = alpha; m2.inputs[0].default_value = under_alpha
    L = nt.links
    L.new(t.outputs[0], m1.inputs[1]); L.new(e1.outputs[0], m1.inputs[2]); L.new(t.outputs[0], m2.inputs[1]); L.new(e2.outputs[0], m2.inputs[2])
    L.new(g.outputs['Incoming'], sp.inputs[0]); L.new(sp.outputs[2], lt.inputs[0]); L.new(lt.outputs[0], m3.inputs[0])
    L.new(m1.outputs[0], m3.inputs[1]); L.new(m2.outputs[0], m3.inputs[2])
    m4 = N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'], m4.inputs[0]); L.new(m3.outputs[0], m4.inputs[1]); L.new(t.outputs[0], m4.inputs[2])
    L.new(m4.outputs[0], o.inputs[0])                                  # only the face toward the camera tints: one layer, not two
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; m.show_transparent_back = False; return m

def _snell(name, window='#a8e3ff', mirror='#5fbfae'):
    """the surface seen from under the water: inside Snell's window (rays within ~49 deg of straight up) it is see-through to the
    trees and sky above; outside it, a bright teal mirror of the water; a soft bright ring at the window edge"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); mx = N.new('ShaderNodeMixShader')
    g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    r = N.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
    el[0].position = 0.30; el[0].color = (*srgb(mirror), 1); el[1].position = 0.80; el[1].color = (*srgb(window), 1)
    w = N.new('ShaderNodeMapRange'); w.inputs['From Min'].default_value = 0.30; w.inputs['From Max'].default_value = 0.80   # v9 (aadi: "water is transparent, not entirely blue")
    w.inputs['To Min'].default_value = 0.55; w.inputs['To Max'].default_value = 0.85                    # 55% see-through at grazing angles, 85% overhead: a light tint, never solid
    L.new(g.outputs['Incoming'], sp.inputs[0]); L.new(sp.outputs[2], ab.inputs[0]); L.new(ab.outputs[0], r.inputs[0]); L.new(ab.outputs[0], w.inputs[0])
    L.new(r.outputs[0], e.inputs[0]); L.new(w.outputs[0], mx.inputs[0]); L.new(e.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; m.show_transparent_back = False; return m

def _deepmat(name, top='#4cc3b4', deep='#3a9f95'):
    """opaque saturated teal at the back of the creek: the colour of deep water behind the fish (critic r2: contrast, saturation)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ')
    mr = N.new('ShaderNodeMapRange'); r = N.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = BED; mr.inputs['From Max'].default_value = LEVEL
    r.color_ramp.elements[0].color = (*srgb(deep), 1); r.color_ramp.elements[1].color = (*srgb(top), 1)
    L = nt.links; L.new(g.outputs['Position'], sp.inputs[0]); L.new(sp.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
    return m

def _floormat(name):
    """the creek floor seen through the water: warm sand near the glass fading to teal toward the back wall (r3: a soft
    depth fade, so the bed reads as under water and meets the deep-water wall without a hard edge)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ')
    mr = N.new('ShaderNodeMapRange'); r = N.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = FRONT_Y; mr.inputs['From Max'].default_value = CREEK_END
    r.color_ramp.elements[0].color = (*srgb('#dcc16a'), 1); r.color_ramp.elements[1].color = (*srgb('#33b0a0'), 1)
    mid = r.color_ramp.elements.new(0.45); mid.color = (*srgb('#6cc6a4'), 1)
    L = nt.links; L.new(g.outputs['Position'], sp.inputs[0]); L.new(sp.outputs[1], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
    return m

def creek_water(col):
    """green brackish creek: a see-through tinted volume (the fish reads through the front face) and a lighter surface sheet"""
    side = _depthtint('creek_side')
    top = _surfmat('creek_top', '#7b7a50', 0.55, under_alpha=0.0)   # v9: murky tea-green (aadi's photo)   # r2: lighter from above; v9: from below the creek_under sheet does Snell's window
    nt = side.node_tree                                                   # v9 (aadi #2/#5): real water depth - a teal absorbing volume, so an
    if not any(n.type == 'VOLUME_ABSORPTION' for n in nt.nodes):          # underwater camera sees the far roots fade into green-blue
        va = nt.nodes.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value = (*srgb('#a9bd8c'), 1); va.inputs['Density'].default_value = 0.9
        vs_ = nt.nodes.new('ShaderNodeVolumeScatter'); vs_.inputs['Color'].default_value = (*srgb('#6f8f5c'), 1); vs_.inputs['Density'].default_value = 0.18
        ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(va.outputs[0], ad.inputs[0]); nt.links.new(vs_.outputs[0], ad.inputs[1])
        nt.links.new(ad.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs['Volume'])
    back = common.box('creek_deep', CX0 + 0.006, CX1 - 0.006, CREEK_END - 0.02, CREEK_END - 0.01, BED + 0.004, LEVEL - 0.008, [_deepmat('creek_deep')], col)
    back['kind'] = 'set'; back.visible_shadow = False
    fl = common.box('creek_floor', CX0 + 0.35, CX1 - 0.35, FRONT_Y + 0.001, CREEK_END - 0.02, BED + 0.0005, BED + 0.0012, [_floormat('creek_floor')], col)
    fl['kind'] = 'set'; fl.visible_shadow = False
    # Snell's window: from below, the surface is a bright mirror. A down-facing sheet with backface culling: opaque from
    # under the water, invisible from above (critic r2: sky and trees seen through the water)
    um = _snell('creek_under'); um.use_backface_culling = True            # v9 (aadi #5): Snell's window - the world above shows through overhead
    me = bpy.data.meshes.new('creek_under'); bm = bmesh.new(); z = LEVEL - 0.0045
    vs = [bm.verts.new(q) for q in ((-30, FRONT_Y - 0.002, z), (-30, 12.0, z), (30, 12.0, z), (30, FRONT_Y - 0.002, z))]
    fc = bm.faces.new(vs); bm.normal_update()
    if fc.normal.z > 0: fc.normal_flip()
    bm.to_mesh(me); bm.free(); un = bpy.data.objects.new('creek_under', me); col.objects.link(un); me.materials.append(um)
    un['kind'] = 'water'; un.visible_shadow = False
    o = common.box('creek', -30, 30, FRONT_Y - 0.003, 12.0, BED + 0.002, LEVEL - 0.006, [side], col); o['kind'] = 'water'   # only over the channel: no coplanar faces with the bank cut
    s = common.box('creek_surface', -30, 30, FRONT_Y - 0.003, 12.0, LEVEL - 0.003, LEVEL, [top], col); s['kind'] = 'water'
    for ob in (o, s): ob.visible_shadow = False
    return o, s

def ripples(col, rnd, n=50):
    """short white streaks on the surface; slid on ONE global clock by animate(); periodic in x so it never resets"""
    fld = common.group('ripples', (0, 0, LEVEL + 0.002), col); P = 1.2; fld['period'] = P
    RM = toon('ripple', '#e6fbf4', emit=True)
    for i in range(n):
        x = rnd.uniform(CX0 - P, CX0); y = rnd.uniform(FRONT_Y + 0.05, 3.0); L = rnd.uniform(0.04, 0.10)
        for k in range(4):
            r = prim('plane', 'ripple', (x + k * P, y, 0.0), (L, 0.004, 1), RM, col=col); r.parent = fld; r['kind'] = 'fx'; r.visible_shadow = False
    return fld

def animate(fld, frames, fps=30, speed=0.06):
    P = fld['period']
    for f in frames:
        fld.location.x = (speed * (f - 1) / fps) % P; fld.keyframe_insert('location', index=0, frame=f)
    for fc in fld.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

def build(col=None, dress=True):
    col = col or bpy.context.scene.collection; rnd = random.Random(5)
    import ground
    bands = ground.bands_mat('mudbands', STRATA + [(FLAT - 0.03, MUD_TOP)], -6.0, FLAT + 0.02, warp=0.03)
    # mud: under the creek (top = BED) and the two flats (top = FLAT); front faces at FRONT_Y, no ink on cut faces
    bed = common.box('mud_bed', CX0 - 0.5, CX1 + 0.5, FRONT_Y, 12.0, -6.0, BED, [bands], col)
    lf = common.box('mud_left', -30.0, CX0, FRONT_Y, 12.0, -6.0, FLAT, [bands], col)
    rt = common.box('mud_right', CX1, 30.0, FRONT_Y, 12.0, -6.0, FLAT, [bands], col)
    for o in (bed, lf, rt): o['kind'] = 'set'
    for x0, x1, s_ in ((CX0 - 0.35, CX0, 1), (CX1, CX1 + 0.35, -1)):          # sloping creek banks (wedges from flat to bed)
        me = bpy.data.meshes.new('bank'); bm = bmesh.new()
        xa, xb = (CX0, CX0 + 0.35) if s_ > 0 else (CX1 - 0.35, CX1)
        za, zb = (FLAT, BED) if s_ > 0 else (BED, FLAT)
        v = [bm.verts.new(p) for p in ((xa, FRONT_Y, BED), (xb, FRONT_Y, BED), (xb, FRONT_Y, zb), (xa, FRONT_Y, za),
                                         (xa, 12, BED), (xb, 12, BED), (xb, 12, zb), (xa, 12, za))]
        for f in ((0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1)): bm.faces.new([v[i] for i in f])
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('bank', me); col.objects.link(o); me.materials.append(bands); o['kind'] = 'set'
        # v6: the slope UNDER the water reads wet and green-teal, not as dry sand (critic g5 r1/r2: "the tide floods" showed dry mud)
        zt, zw = (za, zb) if s_ > 0 else (zb, za)                          # top (flat end) and bottom (bed end) heights
        xt, xw = (xa, xb) if s_ > 0 else (xb, xa)
        xs = xt + (xw - xt) * (zt - (LEVEL - 0.004)) / (zt - zw)              # where the slope goes under the surface
        nx, nz = (zt - zw) * (1 if s_ > 0 else -1), abs(xw - xt); nl = math.hypot(nx, nz); off = 0.0025
        def sp(x, y):
            z = zt + (zw - zt) * (x - xt) / (xw - xt); return (x + nx / nl * off, y, z + nz / nl * off)
        me = bpy.data.meshes.new('bank_wet'); bm = bmesh.new()
        q = [bm.verts.new(sp(x, y)) for x, y in ((xs, FRONT_Y + 0.001), (xw, FRONT_Y + 0.001), (xw, CREEK_END - 0.02), (xs, CREEK_END - 0.02))]
        bm.faces.new(q if s_ < 0 else q[::-1]); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('bank_wet', me); col.objects.link(o); me.materials.append(toon('bank_wet', '#93cdaa')); o['kind'] = 'set'
    creek_water(col)
    bk = common.box('mud_back', CX0 - 0.002, CX1 + 0.002, CREEK_END, 11.98, BED - 0.004, FLAT - 0.002, [bands], col); bk['kind'] = 'set'
    # creek bed dressing: a few stones and dead leaves on the mud
    for i in range(56):                                                          # critic r2: the bed was bare
        x = rnd.uniform(CX0 + 0.3, CX1 - 0.3); y = rnd.uniform(FRONT_Y + 0.06, 1.8)
        if i % 2: s = prim('ico_sphere', 'stone', (x, y, BED + 0.01), (0.03, 0.025, 0.015), toon('stone', '#8f969c'), subdivisions=2, col=col); outline(s, 0.003)
        else: s = prim('uv_sphere', 'deadleaf', (x, y, BED + 0.003), (0.035, 0.016, 0.003), toon('deadleaf', '#9a7a3a'), segments=8, ring_count=4, col=col, rot=(0, 0, rnd.uniform(0, 3)))
        s['kind'] = 'set'
    TW = toon('sunk_twig', '#6f5a45')
    for i in range(9):                                                           # sunken mangrove twigs and a few dark crab holes
        x = rnd.uniform(CX0 + 0.35, CX1 - 0.35); y = rnd.uniform(FRONT_Y + 0.1, 1.5); a = rnd.uniform(0, math.pi); ln = rnd.uniform(0.10, 0.22)
        pts = [Vector((x + math.cos(a) * ln * (u - 0.5), y + math.sin(a) * ln * (u - 0.5), BED + 0.006 + 0.004 * math.sin(u * 3))) for u in (0, 0.33, 0.66, 1)]
        tw = chars._tube('sunk_twig', pts, 0.005, TW, col, ring=6); outline(tw, 0.0025); tw['kind'] = 'set'
    for i in range(10):
        x = rnd.uniform(CX0 + 0.4, CX1 - 0.4); y = rnd.uniform(FRONT_Y + 0.1, 1.2)
        h = prim('cylinder', 'crabhole', (x, y, BED + 0.0015), (0.012, 0.009, 0.001), toon('crabhole', '#5b4430'), vertices=12, col=col); h['kind'] = 'set'
    # pneumatophores: pencil roots poking out of the flats (and a few in the shallows)
    PN = toon('pneu', '#9a8470')
    for i in range(220):
        side = rnd.choice((-1, 1, 0)); y = rnd.uniform(FRONT_Y + 0.08, 3.2)
        x = rnd.uniform(-4.2, CX0 - 0.1) if side < 0 else (rnd.uniform(CX1 + 0.1, 4.5) if side > 0 else rnd.uniform(CX0, CX1))
        if side == 0: y = rnd.uniform(CREEK_END + 0.05, 3.6)                    # on the back bank
        h = rnd.uniform(0.05, 0.12)
        p = prim('cone', 'pneumatophore', (x, y, FLAT + h / 2 - 0.01), (0.008, 0.008, h / 2), PN, vertices=12, col=col); outline(p, 0.0025); p['kind'] = 'set'
        for pl in p.data.polygons: pl.use_smooth = True
    LL = [toon('litter' + c, c) for c in ('#b08a3c', '#8f7a3a', '#6f8a3a')]       # fallen mangrove leaves on the mud
    for i in range(160):
        side = rnd.choice((-1, 1)); x = rnd.uniform(-3.5, CX0 - 0.05) if side < 0 else rnd.uniform(CX1 + 0.05, 3.8); y = rnd.uniform(FRONT_Y + 0.06, 3.0)
        lf = prim('uv_sphere', 'litter', (x, y, FLAT + 0.002), (0.022, 0.010, 0.0015), rnd.choice(LL), segments=10, ring_count=4, col=col, rot=(0, 0, rnd.uniform(0, 3.14)))
        lf['kind'] = 'set'
    # trees
    # v9 (aadi #1: "density too low, study real mangroves"): a real red-mangrove creek. Trees 2.5-4 m (12-20x the 20 cm fish) stand
    # shoulder to shoulder along both banks and out into the shallows on high prop roots; their crowns close in over the creek.
    mangrove('hero', (TREE[0], TREE[1], FLAT), 3.2, 1.0, col, seed=3, reach=PERCH, roots=12)
    trng = random.Random(77); n_ = 0; placed = [Vector(TREE)]
    # v9 (aadi: "density not enough"): a packed forest on both sides of the creek, from far in front of the camera to the far bank.
    # Poisson-style spacing 0.42-0.55 m; nearer the creek the trees are full detail, further out lighter.
    for side, xs_ in ((-1, (-5.5, -1.0)), (1, (1.4, 6.0))):
        tries = 0
        while tries < 2600:
            tries += 1; x = trng.uniform(*xs_); y = trng.uniform(-3.6, 3.3)
            if any((Vector((x, y)) - q).length < 0.46 for q in placed): continue
            if side < 0 and (Vector((x, y)) - Vector(TREE)).length < 0.8: continue
            if (Vector((x, y)) - Vector((0.40, -2.15))).length < 0.9: continue          # keep the opening camera's spot clear
            placed.append(Vector((x, y))); h = trng.uniform(2.4, 3.9); near = abs(x) < 3.0 if side < 0 else x < 3.4
            zb = BED if CX0 < x < CX1 else FLAT
            mangrove('bank%d' % n_, (x, y, zb), h, 0.30 * h, col, seed=100 + n_, roots=trng.randint(8, 12) if near else 6,
                     aerial=trng.choice((2, 4, 6)) if near else 2, lite=not near); n_ += 1
    for side, xr in ((-1, (-1.15, -0.95)), (1, (1.40, 1.60))):             # v9 (aadi's channel photo): the channel walls
        y = -3.6
        while y < 3.2:
            x = trng.uniform(*xr)
            if not ((Vector((x, y)) - Vector(TREE)).length < 0.5 or (Vector((x, y)) - Vector((0.40, -2.15))).length < 0.6):
                h = trng.uniform(2.6, 3.6)
                mangrove('edge%d' % n_, (x, y, BED), h, 0.26 * h, col, seed=500 + n_, roots=trng.randint(16, 22), aerial=6, lean=-side * trng.uniform(0.12, 0.22), rthin=0.6); n_ += 1
            y += trng.uniform(0.30, 0.42)
    if dress: pneumatophores(col, random.Random(11))
    if dress: tufts(col, random.Random(12))
    if dress:
        for i in range(30):                                                    # the far-bank mangrove wall: two staggered rows
            x = -6.0 + i * 0.42 + rnd.uniform(-0.15, 0.15); y = rnd.uniform(3.4, 4.1) if i % 2 else rnd.uniform(4.3, 5.2)
            h = rnd.uniform(2.6, 4.2); mangrove('far%d' % i, (x, y, FLAT), h, 0.28 * h, col, seed=20 + i, roots=7, aerial=2)
        for i in range(10):
            x = rnd.uniform(-9, 9); y = rnd.uniform(6.0, 8.5)
            canopy('farleaf', (x, y, rnd.uniform(0.8, 1.2)), rnd.uniform(0.9, 1.3), 0.4, 5, rnd, col, ink=0.012)
        sky.build('hills', loc=(0, 40, 0), size=3.0, col=col)
        for loc, sz in (((-3.5, 30, 6.0), 1.2), ((2.5, 32, 7.5), 1.4), ((5.5, 28, 5.0), 1.0), ((-1.0, 34, 9.0), 1.5)):
            g_ = sky.build('clouds', loc=loc, size=sz)
            for c in g_.children: c.visible_shadow = False; c['kind'] = 'sky'
        sun = sky.build('sun', loc=(-4.5, 36, 9.5), size=0.55)
        for c in sun.children: c.visible_shadow = False; c['kind'] = 'sky'
    # the reed clump standing in the creek (low perch)
    RD = toon('reed', '#4ea83a')
    for k, (dx, dy, h, lean) in enumerate(((0.0, 0.0, REED_TIP[2] - BED, 0.0), (-0.04, 0.03, 0.62, -0.08), (0.04, 0.05, 0.58, 0.1), (0.02, -0.03, 0.66, 0.05))):
        if k == 0:                                                     # v9 notes #5 (aadi): the perch stalk stood at x 0.95 while the
            b = Vector((REED_TIP[0], REED_TIP[1], BED)); t = Vector(REED_TIP)   # dragonfly sat on REED_TIP (x 0.76) in mid-air. Now it IS the tip.
            tube('reed', bez(b, b.lerp(t, 0.6) + Vector((0.006, 0, 0)), t, n=10), 0.007, 0.0034, RD, col, ring=10, ink=0.002); continue
        b = Vector((REED[0] + dx, REED[1] + dy, BED)); t = b + Vector((lean * h, 0, h))
        mid = b.lerp(t, 0.6) + Vector((0.012 * (k % 2 * 2 - 1), 0, 0)); tube('reed', bez(b, mid, t, n=10), 0.007, 0.0022, RD, col, ring=10, ink=0.002)
    fld = ripples(col, rnd)
    # r3: the reed stems get their origin at their own centre. The toon shader (Shader to RGB) renders in EEVEE's forward pass,
    # which orders objects by ORIGIN distance: reeds built at the world origin were drawn over the fish in front of them.
    for o in list(col.objects):
        if not o.name.startswith('reed') or o.type != 'MESH' or o.parent or o.get('kind') == 'water' or o.data.shape_keys or o.animation_data: continue
        if o.matrix_world.translation.length > 1e-6 or o.data.users > 1 or not o.data.vertices: continue
        c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
        for v in o.data.vertices: v.co -= c
        o.location = c
    # v9 (critic r4 M3): no orange soil cut face below the waterline. The front faces of the mud under the water are covered by a
    # deep-water teal sheet, so through the glass they read as more water going down, not as a diorama cut.
    dm = toon('deep_front', '#3e8f88', emit=True); me = bpy.data.meshes.new('deep_front'); bm = bmesh.new(); yf = FRONT_Y - 0.0015; zt = LEVEL - 0.006
    xs = 0.35 * (FLAT - zt) / (FLAT - BED)
    for poly in (((-30, -6), (30, -6), (30, BED), (-30, BED)), ((-30, BED), (CX0, BED), (CX0, zt), (-30, zt)), ((CX1, BED), (30, BED), (30, zt), (CX1, zt)),
                 ((CX0, BED), (CX0 + 0.35, BED), (CX0 + xs, zt), (CX0, zt)), ((CX1 - 0.35, BED), (CX1, BED), (CX1, zt), (CX1 - xs, zt))):
        bm.faces.new([bm.verts.new((x, yf, z)) for x, z in poly])
    bm.to_mesh(me); bm.free(); dfo = bpy.data.objects.new('deep_front', me); col.objects.link(dfo); me.materials.append(dm); dfo['kind'] = 'set'; dfo.visible_shadow = False
    # v9 (aadi: underwater must read as clear water): drifting specks of silt in the water around the action, so the water has life
    SPK = toon('speck', '#e9f2d8', emit=True); sr = random.Random(31)
    for i in range(420):
        p_ = (sr.uniform(-1.3, 1.4), sr.uniform(-1.6, 1.6), sr.uniform(BED + 0.03, LEVEL - 0.19)); r_ = sr.uniform(0.0007, 0.0018)
        o = prim('ico_sphere', 'speck', p_, (r_, r_, r_), SPK, subdivisions=2, col=col); o['kind'] = 'water_fx'; o.visible_shadow = False
    return dict(front_y=FRONT_Y, level=LEVEL, bed=BED, PERCH=PERCH, REED_TIP=REED_TIP, ripples=fld)

def pneumatophores(col, rnd, n=520):
    """pencil roots: thin grey-brown spikes, 2-7 cm, thickest near the water line (one mesh, inked)"""
    me = bpy.data.meshes.new('pneumatophores'); bm = bmesh.new()
    for i in range(n):
        side = -1 if i % 2 else 1
        u = rnd.random() ** 1.6                                              # crowd toward the creek edge
        x = (CX0 + 0.33 - u * 1.6) if side < 0 else (CX1 - 0.33 + u * 1.6)
        y = rnd.uniform(FRONT_Y + 0.08, 3.0)
        if side < 0: z = FLAT if x <= CX0 else FLAT + (BED - FLAT) * (x - CX0) / 0.35
        else: z = FLAT if x >= CX1 else FLAT + (BED - FLAT) * (CX1 - x) / 0.35
        if z < LEVEL - 0.19: continue                                       # v8: down to the low-tide line, so the rising tide visibly drowns them
        h = rnd.uniform(0.02, 0.07); r = rnd.uniform(0.0025, 0.0045)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.45, depth=h)
        lean = Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 1)).normalized()
        bmesh.ops.rotate(bm, verts=ret['verts'], cent=(0, 0, 0), matrix=Vector((0, 0, 1)).rotation_difference(lean).to_matrix())
        bmesh.ops.translate(bm, verts=ret['verts'], vec=Vector((x, y, z + h / 2 - 0.004)))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('pneumatophores', me); col.objects.link(o)
    me.materials.append(toon('pneumato', '#7a6650')); outline(o, 0.0012); o['kind'] = 'set'; return o

def tufts(col, rnd, n=170):
    """v8 (look quality): sedge and grass tufts on the mud flats and bank tops, 5-9 blades each (one mesh, inked)"""
    me = bpy.data.meshes.new('tufts'); bm = bmesh.new()
    for i in range(n):
        side = -1 if i % 2 else 1; u = rnd.random() ** 1.3
        x = (CX0 - 0.02 - u * 2.4) if side < 0 else (CX1 + 0.02 + u * 2.4); y = rnd.uniform(FRONT_Y + 0.06, 3.2)
        for b_ in range(rnd.randint(5, 9)):
            a = rnd.uniform(0, 2 * math.pi); h = rnd.uniform(0.05, 0.12); w = 0.006; lean = rnd.uniform(0.15, 0.45)
            dx, dy = math.cos(a), math.sin(a)
            p0 = Vector((x + dx * 0.006, y + dy * 0.006, FLAT - 0.004)); p2 = p0 + Vector((dx * lean * h, dy * lean * h, h))
            v = [bm.verts.new(q) for q in (p0 + Vector((-dy * w / 2, dx * w / 2, 0)), p0 + Vector((dy * w / 2, -dx * w / 2, 0)), p2)]
            bm.faces.new(v)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tufts', me); col.objects.link(o)
    me.materials.append(toon('tuft', '#7fa648')); outline(o, 0.0008); o['kind'] = 'set'; return o

def ground(x, y):
    return FLAT if (x < CX0 or x > CX1) else BED
