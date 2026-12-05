# Pistol shrimp Short: shared builders (units = centimetres). Toon + ink look from beaver v3 (lib3) via renders/library/common.
#   tube()  one smooth continuous surface swept along a 3D path (bodies, legs, antennae, eel)
#   pattern materials drawn in the shader (bands, spots, edges) so markings stay smooth at any zoom (archer fish lesson: no vertex zones)
#   underwater(): fog by camera depth, sky-from-below world, surface sheet, light shafts
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, noise
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, '..', '..', 'library'), os.path.join(HERE, '..', '..', 'beaver-v3', 'src')):
    sys.path.insert(0, os.path.normpath(p))
import common
from lib3 import srgb, toon, outline, ink_mat, MATS

ink_mat('#121214')            # bold near-black ink (aadi, archer fish v8: "navy reads as no outlines")

def rgb(h): return (*srgb(h), 1)

# ------------------------------------------------------------------ geometry
def _catmull(pts, n=6):
    P = [Vector(p) for p in pts]
    if len(P) < 3: return [P[0].lerp(P[-1], i / (n * 2)) for i in range(n * 2 + 1)]
    out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1]); return out

def _interp(vals, n_out):
    """vals: per control point (float or tuple), linearly resampled to n_out"""
    m = len(vals); res = []
    for i in range(n_out):
        f = i / (n_out - 1) * (m - 1); a = int(min(f, m - 2)); t = f - a
        va, vb = vals[a], vals[a + 1]
        res.append(tuple(x + (y - x) * t for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * t)
    return res

def tube(name, pts, radii, mat, ring=24, sub=6, up=(0, 0, 1), cap=(True, True), subsurf=2, ink=None, roll=0.0, col=None, flat=None, round_ends=True):
    """sweep an ellipse along a Catmull-Rom path. radii: per control point r or (ry, rz). UV: u = arc length, v = angle * mean radius.
    round_ends: domed ends (no flat box caps)"""
    pts = [Vector(p) for p in pts]; radii = [r if isinstance(r, tuple) else (r, r) for r in radii]
    C0 = _catmull(pts, sub); R0 = _interp(radii, len(C0)); u0 = 0.0
    if round_ends:
        def dome(c, nxt, r):
            T = (c - nxt).normalized(); m = max(r)
            return [(c + T * m * f, (r[0] * k, r[1] * k)) for f, k in ((0.92, 0.32), (0.7, 0.72), (0.38, 0.93))]
        a = dome(C0[0], C0[1], R0[0]); b = dome(C0[-1], C0[-2], R0[-1])
        u0 = (a[0][0] - C0[0]).length
        C = [p for p, _ in a] + C0 + [p for p, _ in reversed(b)]; R = [r for _, r in a] + R0 + [r for _, r in reversed(b)]
    else:
        C, R = C0, R0
    n = len(C)
    U = Vector(up); verts, uvs_u = [], []
    s = -u0; ss = []
    for i, c in enumerate(C):
        if i: s += (c - C[i - 1]).length
        ss.append(s)
    rings = []
    for i, c in enumerate(C):
        T = (C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized()
        side = T.cross(U)
        if side.length < 1e-4: side = T.cross(Vector((0, 1, 0)))
        side.normalize(); upv = side.cross(T).normalized()
        ry, rz = R[i]; rr = []
        for j in range(ring):
            a = 2 * math.pi * j / ring + roll
            rr.append(len(verts)); verts.append(c + side * (ry * math.cos(a)) + upv * (rz * math.sin(a)))
        rings.append(rr)
    faces = []; fuv = []
    rm = sum((a + b) / 2 for a, b in R) / n
    for i in range(n - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            faces.append((rings[i][j], rings[i + 1][j], rings[i + 1][j2], rings[i][j2]))
            va, vb = j / ring * 2 * math.pi * rm, (j + 1) / ring * 2 * math.pi * rm
            fuv.append(((ss[i], va), (ss[i + 1], va), (ss[i + 1], vb), (ss[i], vb)))
    for end, i, rev in ((0, 0, True), (1, n - 1, False)):
        if not cap[end]: continue
        ci = len(verts); verts.append(C[i].copy())
        for j in range(ring):
            j2 = (j + 1) % ring
            f = (rings[i][j2], rings[i][j], ci) if rev else (rings[i][j], rings[i][j2], ci)
            faces.append(f); fuv.append(tuple((ss[i], 0.0) for _ in f))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    uv = me.uv_layers.new(name='UVMap')
    for p, fu in zip(me.polygons, fuv):
        for li, val in zip(p.loop_indices, fu): uv.data[li].uv = val
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat)
    if subsurf:
        m = o.modifiers.new('sub', 'SUBSURF'); m.levels = subsurf; m.render_levels = subsurf
    if ink: outline(o, ink)
    return o

def fan(name, base, tip, mat, nu=10, nv=5, thick=0.02, ink=None, col=None, bulge=0.0):
    """fin / tail-fan membrane between a base polyline and a tip polyline (same count). UV v: 0 at base, 1 at the edge"""
    B = _catmull(base, 4); Tt = _catmull(tip, 4)
    B = [B[int(round(i * (len(B) - 1) / nu))] for i in range(nu + 1)]; Tt = [Tt[int(round(i * (len(Tt) - 1) / nu))] for i in range(nu + 1)]
    verts = []; faces = []
    for i in range(nu + 1):
        for k in range(nv + 1):
            t = k / nv; p = B[i].lerp(Tt[i], t)
            verts.append(p)
    for i in range(nu):
        for k in range(nv):
            a = i * (nv + 1) + k; faces.append((a, a + nv + 1, a + nv + 2, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            i, k = divmod(vi, nv + 1); uv.data[li].uv = (i / nu, k / nv)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat)
    s = o.modifiers.new('th', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = 1; m.render_levels = 2
    if ink: outline(o, ink)
    return o

def ball(name, loc, r, mat, ink=None, seg=32, col=None):
    r = r if isinstance(r, tuple) else (r, r, r)
    o = common.prim('uv_sphere', name, loc, r, mat, segments=seg, ring_count=seg // 2, col=col)
    if ink: outline(o, ink)
    return o

def eye(name, loc, r, look=(1, 0, 0), iris=None, ink=0.02, col=None):
    """toon eye: dark ball (or coloured iris ring + pupil) with a white glint toward the camera side"""
    L = Vector(look).normalized(); objs = []
    if iris:
        objs.append(ball(name + '_iris', loc, r, toon(name + '_irism', iris), ink=ink, col=col))
        objs.append(ball(name + '_pupil', Vector(loc) + L * r * 0.62, r * 0.55, toon('pupil', '#0d0d10', emit=True), col=col))
    else:
        objs.append(ball(name + '_ball', loc, r, toon('pupil', '#0d0d10', emit=True), ink=ink, col=col))
    g = Vector(loc) + (L * 0.75 + Vector((0, 0, 0.45))).normalized() * r * 0.86
    objs.append(ball(name + '_glint', g, r * 0.28, toon('glint', '#ffffff', emit=True), col=col))
    return objs

# ------------------------------------------------------------------ pattern materials
def _nodes(m):
    return m.node_tree.nodes, m.node_tree.links

def pattern(name, fn):
    """toon material whose base colour is computed by fn(nt) -> colour socket"""
    return common.toon_base(name, fn)

def _uv(nt, coord='UV'):
    N = nt.nodes
    if coord == 'UV':
        u = N.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; return u.outputs[0]
    tc = N.new('ShaderNodeTexCoord'); return tc.outputs[coord]

def _sep(nt, v):
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v, s.inputs[0]); return s.outputs

def _math(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: nt.links.new(x, m.inputs[i])
    return m.outputs[0]

def _mix(nt, fac, a, b):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'
    for sock, val in ((m.inputs['Factor'], fac), (m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(val, (int, float)): sock.default_value = val
        elif isinstance(val, tuple): sock.default_value = val
        else: nt.links.new(val, sock)
    return m.outputs[2]

def _noise(nt, vec, scale, detail=2.0):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    nt.links.new(vec, n.inputs['Vector']); return n.outputs['Fac']

def _vor(nt, vec, scale, feature='F1', rand=1.0):
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = feature; v.inputs['Scale'].default_value = scale
    v.inputs['Randomness'].default_value = rand; nt.links.new(vec, v.inputs['Vector']); return v.outputs['Distance']

def _step(nt, x, edge, soft=0.0):
    """1 where x < edge (smooth over soft)"""
    if soft <= 0: return _math(nt, 'LESS_THAN', x, edge)
    m = nt.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value = edge - soft; m.inputs[2].default_value = edge + soft
    m.inputs[3].default_value = 1.0; m.inputs[4].default_value = 0.0; nt.links.new(x, m.inputs[0]); return m.outputs[0]

def warp(nt, vec, amt, scale):
    """offset a vector by noise (organic edges on bands and spots)"""
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; nt.links.new(vec, n.inputs['Vector'])
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; nt.links.new(n.outputs['Color'], sub.inputs[0]); sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; nt.links.new(sub.outputs[0], sc.inputs[0]); sc.inputs[3].default_value = amt
    ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; nt.links.new(vec, ad.inputs[0]); nt.links.new(sc.outputs[0], ad.inputs[1])
    return ad.outputs[0]

def vscale(nt, vec, s):
    m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; nt.links.new(vec, m.inputs[0]); m.inputs[1].default_value = s
    return m.outputs[0]

# ------------------------------------------------------------------ underwater look
FOG = {'col': '#2f97cf', 'dist': 260.0, 'max': 0.93}

def world(top='#9fe6fb', mid='#3aa8da', low='#1c5f96', strength=1.0):
    w = bpy.data.worlds.get('uw') or bpy.data.worlds.new('uw'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.35; e[0].color = rgb(low); e[1].position = 0.75; e[1].color = rgb(top)
    m = e.new(0.5); m.color = rgb(mid)
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    L.new(sep.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], ramp.inputs[0])
    bg = N.new('ShaderNodeBackground'); bg.inputs[1].default_value = strength; L.new(ramp.outputs[0], bg.inputs[0])
    out = N.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0], out.inputs[0])
    return w

def apply_fog(skip=()):
    """every material: mix toward the water colour by camera depth (underwater haze, depth layering)"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name in skip or m.get('_fog'): continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        out = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs[0].links: continue
        src = out.inputs[0].links[0].from_socket
        cam = N.new('ShaderNodeCameraData')
        d = _math(nt, 'DIVIDE', cam.outputs['View Z Depth'], FOG['dist'])
        e = _math(nt, 'EXPONENT', _math(nt, 'MULTIPLY', d, -1.0))
        f = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, e), FOG['max'])
        em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = rgb(FOG['col'])
        mx = N.new('ShaderNodeMixShader'); L.new(f, mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        if m.name == 'ink':       # ink keeps its shadow-ray transparency; fade it with the haze too
            pass
        L.new(mx.outputs[0], out.inputs[0]); m['_fog'] = 1

def blended(m):
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    m.use_backface_culling = False
    return m
