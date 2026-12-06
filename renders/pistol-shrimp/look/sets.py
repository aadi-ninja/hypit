# Pistol shrimp Short: the sand flat (units = cm). Refs 12-13: pale sand with ripples and bright caustic nets, turquoise
# water, coral heads and seagrass further off, the surface visible overhead. Ref 14 is night mood only.
import bpy, bmesh, math, random
from mathutils import Vector, noise
import pslib as P, common
from pslib import pattern, _uv, _sep, _math, _mix, _vor, _step, warp, vscale, rgb, tube, ball
from lib3 import toon, outline

DAY = dict(fog='#2f9ad3', top='#a8ecff', mid='#3aaee0', low='#1a6aa3', sun=3.4, surf='#d8fbff', surf2='#7fd8f2')
NIGHT = dict(fog='#0e2650', top='#3b6fb0', mid='#163a72', low='#0a1a3c', sun=1.6, surf='#7fa6dc', surf2='#2d5a98')

def _ridge(nt, vec, scale, w, soft):  # noqa
    """thin wavy bright lines where noise crosses 0.5 (caustic net)"""
    n = P._noise(nt, vec, scale, 3.0)
    d = _math(nt, 'ABSOLUTE', _math(nt, 'SUBTRACT', n, 0.5))
    return _step(nt, d, w, soft)

def sand_mat(name='sand', caustics=1.0, glass=None, hole=None):
    """glass: (x0, x1, y0, y1) region turned see-through (cutaway); the material is then BLENDED"""
    def mk(nt):
        ob = _uv(nt, 'Object'); S = _sep(nt, ob)
        cam = nt.nodes.new('ShaderNodeCameraData')
        near = _math(nt, 'EXPONENT', _math(nt, 'DIVIDE', cam.outputs['View Z Depth'], -220.0))
        gr = _vor(nt, vscale(nt, ob, (1.6, 1.6, 1.6)), 1.0)
        wv = _math(nt, 'MULTIPLY', P._noise(nt, vscale(nt, ob, (0.012, 0.012, 0.012)), 1.0), 18.0)
        rip = _math(nt, 'SINE', _math(nt, 'MULTIPLY', _math(nt, 'ADD', S[0], wv), 2 * math.pi / 10.0))
        c = rgb('#efd8a6')
        c = _mix(nt, _math(nt, 'MULTIPLY', _step(nt, rip, -0.35, 0.25), 0.8), c, rgb('#d8bb84'))
        c = _mix(nt, _math(nt, 'MULTIPLY', _step(nt, _math(nt, 'MULTIPLY', rip, -1.0), -0.8, 0.15), 0.5), c, rgb('#f8e8c4'))
        c = _mix(nt, _step(nt, gr, 0.09, 0.01), c, rgb('#c9a874'))
        c = _mix(nt, _math(nt, 'MULTIPLY', _step(nt, _vor(nt, vscale(nt, ob, (0.9, 0.9, 0.9)), 1.0), 0.07, 0.01), 0.9), c, rgb('#fbf6ea'))
        cv = warp(nt, ob, 6.0, 0.05)
        r1 = _ridge(nt, cv, 0.09, 0.022, 0.006)
        r2 = _ridge(nt, cv, 0.21, 0.018, 0.005)
        k = _math(nt, 'MULTIPLY', near, caustics)
        c = _mix(nt, _math(nt, 'MULTIPLY', r2, _math(nt, 'MULTIPLY', k, 0.35)), c, rgb('#fff4d2'))
        c = _mix(nt, _math(nt, 'MULTIPLY', r1, _math(nt, 'MULTIPLY', k, 0.7)), c, rgb('#fffbea'))
        if hole:     # burrow throat: dark below the crater lip, only near the door
            hx, hy, zt = hole
            rr = _math(nt, 'ADD', _math(nt, 'POWER', _math(nt, 'SUBTRACT', S[0], hx), 2.0), _math(nt, 'POWER', _math(nt, 'SUBTRACT', S[1], hy), 2.0))
            dk = _math(nt, 'MULTIPLY', _step(nt, S[2], zt, 0.25), _math(nt, 'LESS_THAN', rr, 9.0))
            c = _mix(nt, dk, c, rgb('#24160d'))
        return c
    m = pattern(name, mk)
    if glass:
        nt = m.node_tree; N = nt.nodes; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
        S = _sep(nt, _uv(nt, 'Object')); x0, x1, y0, y1 = glass
        inside = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', S[0], x0), _math(nt, 'LESS_THAN', S[0], x1)),
                       _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', S[1], y0), _math(nt, 'LESS_THAN', S[1], y1)))
        tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = rgb('#fff3d0')
        gl = N.new('ShaderNodeMixShader'); gl.inputs[0].default_value = 0.22; nt.links.new(tr.outputs[0], gl.inputs[1]); nt.links.new(em.outputs[0], gl.inputs[2])
        mx = N.new('ShaderNodeMixShader'); nt.links.new(inside, mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0]); P.blended(m)
    return m

def sand_floor(R=900.0, step=2.0, ripple=0.55, wave=11.0, dips=(), mounds=(), holes=(), name='sand', mat=None, core=150.0, cut=None):
    """ripple field: fine grid in the middle (|x|,|y| < core), coarser outside. dips/mounds: (x, y, radius, depth)"""
    bm = bmesh.new()
    def h(x, y):
        w = noise.noise(Vector((x * 0.012, y * 0.012, 0.3))) * 18
        z = ripple * math.sin(2 * math.pi * (x + w) / wave) * (0.7 + 0.3 * noise.noise(Vector((x * 0.02, y * 0.02, 1.7))))
        z += 3.0 * noise.noise(Vector((x * 0.004, y * 0.004, 5.0)))
        for (cx, cy, r, d) in dips: z -= d * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (r * r))
        for (cx, cy, r, d) in mounds: z += d * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (r * r))
        return z
    xs = sorted(set([round(-R + i * 30.0, 3) for i in range(int(2 * R / 30) + 1)] + [round(-core + i * step, 3) for i in range(int(2 * core / step) + 1)]))
    V = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(xs):
            V[i, j] = bm.verts.new((x, y, h(x, y)))
    n = len(xs)
    for i in range(n - 1):
        for j in range(n - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (xs[j] + xs[j + 1]) / 2
            if any((cx - hx) ** 2 + (cy - hy) ** 2 < hr * hr for hx, hy, hr in holes): continue
            if cut and cut[0] < cx < cut[1] and cut[2] < cy < cut[3]: continue
            bm.faces.new((V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat or sand_mat())
    o['h'] = 1
    return o, h

def sun(energy=3.4, rot=(18, 8, -30)):
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = energy; s.angle = math.radians(5)
    o = bpy.data.objects.new('sun', s); o.rotation_euler = tuple(math.radians(a) for a in rot); bpy.context.scene.collection.objects.link(o)
    return o

def look(state=DAY, fog_dist=260.0):
    P.FOG['col'] = state['fog']; P.FOG['dist'] = fog_dist
    P.world(state['top'], state['mid'], state['low'])

def studio():
    look(DAY, 420.0)
    sand_floor(R=600, step=1.0, core=60.0, ripple=0.35, wave=9.0)
    sun()
    return {}

# ------------------------------------------------------------------ water surface seen from below + light shafts
def surface(z=160.0, state=DAY, size=3000):
    """underside of the surface: bright Snell's window overhead (inside ~49 deg), wavy light net, darker mirror outside"""
    m = bpy.data.materials.new('surface'); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    pos = warp(nt, geo.outputs['Position'], 25.0, 0.01)
    r1 = _ridge(nt, pos, 0.03, 0.022, 0.008); r2 = _ridge(nt, pos, 0.07, 0.016, 0.006)
    w = _math(nt, 'MULTIPLY', _sep(nt, geo.outputs['Incoming'])[2], -1.0)
    win = _step(nt, _math(nt, 'MULTIPLY', w, -1.0), -0.68, 0.06)
    c = _mix(nt, win, rgb(state['low']), rgb(state['surf2']))
    c = _mix(nt, _math(nt, 'MULTIPLY', _math(nt, 'MAXIMUM', r1, _math(nt, 'MULTIPLY', r2, 0.5)), _math(nt, 'ADD', 0.1, _math(nt, 'MULTIPLY', win, 0.55))), c, rgb(state['surf']))
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(c, em.inputs[0])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    o = common.prim('plane', 'surface', (0, 0, z), (size, size, 1), m)
    sub = o.modifiers.new('s', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 6
    t = bpy.data.textures.new('swell', 'CLOUDS'); t.noise_scale = 0.004
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = 6.0; d.texture_coords = 'GLOBAL'
    m['_fog'] = 1
    return o

def shafts(n=9, z=160.0, seed=3, col='#e9fbff', alpha=0.10, spread=260, tilt=(14, 0, -30), center=(0, 0)):
    m = bpy.data.materials.new('shaft'); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.5
    soft = _math(nt, 'POWER', _math(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), 5.0)
    a = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'POWER', sp.outputs[2], 1.6), alpha), soft)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = rgb(col)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); add = nt.nodes.new('ShaderNodeAddShader')
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(a, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs[0])
    P.blended(m); m['_fog'] = 1
    rnd = random.Random(seed); obs = []
    for i in range(n):
        x = center[0] + rnd.uniform(-spread, spread); y = center[1] + rnd.uniform(-spread * 0.3, spread)
        w = rnd.uniform(6, 22)
        o = common.prim('cylinder', 'shaft%d' % i, (x, y, z / 2), (w, w * 0.4, z / 2), m, vertices=16)
        o.rotation_euler = tuple(math.radians(v + rnd.uniform(-3, 3)) for v in tilt)
        obs.append(o)
    return obs

# ------------------------------------------------------------------ set dressing
def rock(name, loc, size, col='#b9ad98', seed=0):
    o = common.prim('ico_sphere', name, loc, (size, size * 0.85, size * 0.6), toon('rock' + col, col), subdivisions=3)
    common.disp(o, 0.3, 0.7); outline(o, 0.03 + size * 0.02); return o

def shell(name, loc, size, rot=0.0, col='#f3e6d4', band='#c98a5a'):
    """small cone shell lying on its side (rubble around real burrows)"""
    def mk(nt):
        ob = _uv(nt, 'Object'); S = _sep(nt, ob)
        b = _math(nt, 'LESS_THAN', _math(nt, 'FRACT', _math(nt, 'MULTIPLY', S[2], 3.0)), 0.35)
        return _mix(nt, b, rgb(col), rgb(band))
    m = pattern('shell' + col + band, mk)
    o = common.prim('cone', name, loc, (size * 0.45, size * 0.45, size), m, vertices=20)
    sub = o.modifiers.new('s', 'SUBSURF'); sub.levels = sub.render_levels = 2
    o.rotation_euler = (math.radians(90), 0, rot); outline(o, 0.03); return o

def rubble(name, loc, size, col='#efe6da'):
    """broken shell / coral chip lying flat (real burrow doors are paved with them)"""
    import zlib; rnd = random.Random(zlib.crc32(name.encode()) & 0xffff)     # deterministic across runs (hash() is salted per process)
    o = common.prim('ico_sphere', name, loc, (size * 0.6, size * 0.42, size * 0.13), toon('chip' + col, col), subdivisions=2)
    o.rotation_euler = (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(0, 6.3))
    common.disp(o, 0.25, 0.8); outline(o, 0.03); return o

def seagrass(name, loc, n=9, h=28.0, seed=0, col='#4fae4c'):
    rnd = random.Random(seed); obs = []
    m = toon('grass' + col, col)
    for i in range(n):
        x, y = loc[0] + rnd.uniform(-4, 4), loc[1] + rnd.uniform(-4, 4)
        hh = h * rnd.uniform(0.6, 1.15); lean = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1)).normalized()
        pts = [(x, y, loc[2] - 1), tuple(Vector((x, y, loc[2])) + lean * hh * 0.5 + Vector((rnd.uniform(-2, 2), 0, 0))), tuple(Vector((x, y, loc[2])) + lean * hh + Vector((rnd.uniform(-5, 5), rnd.uniform(-5, 5), 0)))]
        obs.append(tube('%s_%d' % (name, i), pts, [(0.6, 0.12), (0.62, 0.1), (0.3, 0.06)], m, ring=8, sub=5, ink=0.06, up=(1, 0, 0), subsurf=0))
    return obs

def coral_head(name, loc, size, col='#e7867b', seed=0, kind='blob'):
    rnd = random.Random(seed); obs = []
    if kind == 'blob':
        def mk(nt):
            ob = _uv(nt, 'Object'); rg = _ridge(nt, ob, 6.0, 0.06, 0.02)
            return _mix(nt, _math(nt, 'MULTIPLY', rg, 0.7), rgb(col), rgb('#ffffff'))
        o = common.prim('uv_sphere', name, loc, (size, size * 0.9, size * 0.6), pattern('coralb' + col, mk), segments=48, ring_count=24)
        common.disp(o, 0.1, 0.45); outline(o, 0.012); obs.append(o)
    elif kind == 'branch':
        m = toon('coral' + col, col)
        for i in range(9):
            a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, size * 0.4)
            b = Vector((loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2]))
            tip = b + Vector((rnd.uniform(-.4, .4) * size, rnd.uniform(-.4, .4) * size, size * rnd.uniform(0.7, 1.2)))
            obs.append(tube('%s_%d' % (name, i), [tuple(b), tuple(b.lerp(tip, 0.5) + Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 2), 0))), tuple(tip)],
                            [size * 0.09, size * 0.07, size * 0.05], m, ring=10, sub=4, ink=0.2))
    elif kind == 'fan':
        m = toon('coral' + col, col)
        base = Vector(loc)
        for i in range(7):
            t = (i - 3) / 3.0
            tip = base + Vector((t * size * 0.8, rnd.uniform(-2, 2), size * (1.0 - 0.3 * t * t)))
            obs.append(tube('%s_%d' % (name, i), [tuple(base), tuple(base.lerp(tip, 0.5) + Vector((t * size * 0.2, 0, 0))), tuple(tip)], [size * 0.04, size * 0.03, size * 0.02], m, ring=8, sub=4, ink=0.15))
    return obs

def fish_school(center, n=14, seed=1, col='#2c6f9f', size=6.0):
    rnd = random.Random(seed); m = toon('school' + col, col); obs = []
    for i in range(n):
        p = Vector(center) + Vector((rnd.uniform(-60, 60), rnd.uniform(-30, 30), rnd.uniform(-20, 20)))
        o = common.prim('uv_sphere', 'fishs%d' % i, p, (size, size * 0.3, size * 0.45), m, segments=16, ring_count=8)
        t = common.prim('cone', 'fisht%d' % i, p + Vector((-size * 1.1, 0, 0)), (size * 0.4, size * 0.05, size * 0.45), m, vertices=3)
        t.rotation_euler = (0, math.radians(90), 0); obs += [o, t]
    return obs

def glass_patch(h, rect, step=0.5, name='sandglass'):
    x0, x1, y0, y1 = rect; bm = bmesh.new(); nx = int((x1 - x0) / step); ny = int((y1 - y0) / step); V = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = x0 + i * step, y0 + j * step; V[i, j] = bm.verts.new((x, y, h(x, y)))
    for i in range(nx):
        for j in range(ny): bm.faces.new((V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new('sand_glass'); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = rgb('#fff1cc')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.12
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs[0]); P.blended(m); m['_fog'] = 1
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
