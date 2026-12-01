# In-scene graphics for the mountain goat film (built in 3D so they are always in the render; captions/labels stay in post):
#   measure(a, b, up)          white dimension arrows between two points (ledge depth: "two fingers wide")
#   tower(x, y, z0, h)         a low-poly 50-storey skyscraper (grey, window grid, ink) for the scale comparison
#   view_circle(r)             the panorama-eye view circle: a flat 320 deg yellow fan with a blind spot behind (parent it to the rig)
#   ring(loc, r)               a white highlight ring on a foothold
import bpy, math
from mathutils import Vector
import common

def _mat(name, hexcol, alpha=1.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*common.srgb(hexcol), 1)
    if alpha < 1.0:
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
        try: m.surface_render_method = 'BLENDED'
        except Exception: m.blend_method = 'BLEND'
    else: L.new(em.outputs[0], o.inputs[0])
    return m

def _obj(name, V, F, mat, ink=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['kind'] = 'fx'; o.visible_shadow = False
    if ink: common.outline(o, ink)
    return o

def _bar(V, F, a, b, w, up):
    d = (b - a).normalized(); s = d.cross(up).normalized() * w / 2; k = len(V)
    V += [tuple(a - s), tuple(a + s), tuple(b + s), tuple(b - s)]; F.append((k, k + 1, k + 2, k + 3))

def measure(a, b, up=(0, 0, 1), w=0.006, head=0.02, name='measure', color='#ffd23f'):
    """dimension line a<->b with arrowheads and end ticks, lying flat just above the surface"""
    a, b, up = Vector(a), Vector(b), Vector(up).normalized(); V = []; F = []; d = (b - a).normalized(); s = d.cross(up).normalized()
    _bar(V, F, a + d * head, b - d * head, w, up)
    for p_, dd in ((a, d), (b, -d)):                                   # arrowheads
        k = len(V); V += [tuple(p_), tuple(p_ + dd * head + s * head * 0.6), tuple(p_ + dd * head - s * head * 0.6)]; F.append((k, k + 1, k + 2))
        _bar(V, F, p_ - s * head, p_ + s * head, w, up)                 # end tick
    return _obj(name, V, F, _mat('gfx_measure' + color, color), ink=0.0022)

def tower(x, y, z0, h=150.0, w=16.0, name='tower50'):
    """50 storeys, ~3 m each: a grey box with a window grid (dark floor bands + mullions), ink outline"""
    o = common.box(name, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z0 + h, [common.toon('tower_grey', '#a9b3bf')]); common.outline(o, 0.35); o['kind'] = 'fx'
    V = []; F = []; e = 0.08
    for k in range(50):                                                 # one dark window band per storey on the camera side (-y)
        zb = z0 + k * h / 50 + 0.9; zt = zb + 1.2
        for i in range(6):
            xa = x - w / 2 + 0.8 + i * (w - 1.6) / 6; xb = xa + (w - 1.6) / 6 - 0.6; i0 = len(V)
            V += [(xa, y - w / 2 - e, zb), (xb, y - w / 2 - e, zb), (xb, y - w / 2 - e, zt), (xa, y - w / 2 - e, zt)]; F.append((i0, i0 + 1, i0 + 2, i0 + 3))
    win = _obj(name + '_windows', V, F, common.toon('tower_windows', '#4d5a6b'))
    roof = common.box(name + '_roof', x - w / 2 - 0.4, x + w / 2 + 0.4, y - w / 2 - 0.4, y + w / 2 + 0.4, z0 + h, z0 + h + 1.5, [common.toon('tower_roof', '#7d8896')]); roof['kind'] = 'fx'
    return [o, win, roof]

def view_circle(r=0.9, gap_deg=40.0, name='viewcircle'):
    """a flat fan around the origin (+x = forward), 360-gap degrees, the gap centred BEHIND (-x); yellow, see-through, with a rim"""
    n = 64; V = [(0, 0, 0)]; F = []; a0 = math.radians(180 - (360 - gap_deg) / 2 + 180) ; span = math.radians(360 - gap_deg)
    for i in range(n + 1):
        a = -span / 2 + span * i / n; V.append((r * math.cos(a), r * math.sin(a), 0))
    for i in range(n): F.append((0, i + 1, i + 2))
    fan = _obj(name, V, F, _mat('gfx_view', '#ffd23f', 0.38))
    V2 = []; F2 = []
    for i in range(n + 1):
        a = -span / 2 + span * i / n; c, s_ = math.cos(a), math.sin(a)
        V2 += [(r * c, r * s_, 0.002), ((r - 0.025) * c, (r - 0.025) * s_, 0.002)]
    for i in range(n): F2.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    rim = _obj(name + '_rim', V2, F2, _mat('gfx_view_rim', '#ffd23f'))
    return [fan, rim]

def ring(loc, r=0.12, name='ring'):
    o = common.prim('torus', name, loc, (1, 1, 1), _mat('gfx_white', '#ffffff'), major_radius=r, minor_radius=0.012, major_segments=40, minor_segments=6)
    o['kind'] = 'fx'; o.visible_shadow = False; return o

def fingers(a, b, name='fingers', skin='#f3c7a0', nail='#fbe3d3'):
    """two cartoon fingers lying side by side from a (knuckle end) to b (tips): the scale cue for 'two fingers wide'"""
    a, b = Vector(a), Vector(b); d = (b - a); L = d.length; d.normalize(); s_ = d.cross(Vector((0, 0, 1))).normalized(); r = L * 0.11; out = []
    for k in (-1, 1):
        c0 = a + s_ * k * r * 1.05; c1 = b + s_ * k * r * 1.05 - d * r * (0.3 if k > 0 else 0.0)
        f = common.prim('cylinder', name, (c0 + c1) / 2, (r, r, (c1 - c0).length / 2), _mat('gfx_skin', skin), vertices=16)
        f.rotation_euler = Vector((0, 0, 1)).rotation_difference(c1 - c0).to_euler(); common.outline(f, 0.0015); f['kind'] = 'fx'; f.visible_shadow = False
        tip = common.prim('uv_sphere', name + '_tip', c1, (r, r, r), _mat('gfx_skin', skin), segments=16, ring_count=8); common.outline(tip, 0.0015); tip['kind'] = 'fx'
        nl = common.prim('uv_sphere', name + '_nail', c1 - d * r * 0.4 + Vector((0, 0, r * 0.75)), (r * 0.7, r * 0.55, r * 0.25), _mat('gfx_nail', nail), segments=12, ring_count=6); nl['kind'] = 'fx'
        out += [f, tip, nl]
    return out
