# Sahara set for the camel film (2026-12-07): golden dunes with wind ripples, a flat action pad at the origin,
# dry shrubs, pebbles, rock outcrop, distant dune rows and a warm desert sky. Look A (toon + ink), beaver palette family,
# graded warm (aadi refs 12/13). Animals stay untinted so they pop.
#   setup_scene(samples)            engine, sun, sky
#   build_dunes(plain=False)        ground + distant dunes; returns G(x, y) height function
#   acacia(loc, h, seed)            umbrella thorn tree with visible long white thorns (aadi refs 10/15)
#   dry_shrubs(...), sandstorm(...), waterhole(...), night(), sunset()
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, noise
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (os.path.join(R, 'library'), os.path.join(R, 'beaver-v3', 'src'), os.path.join(R, 'wombat', 'src')):
    if p not in sys.path: sys.path.insert(0, p)
from common import toon, outline, prim, srgb, disp
import sky

SAND = '#f2c98c'          # lit sand (golden, ref 12)
SAND_D = '#d9944e'        # darker ripple / shadow-side sand
SAND_FAR = '#f6d6a2'      # distant dunes, a little paler (colour fade, not fog)
sky.STATES['desert'] = ('#fde7c4', '#6fb9ee', 0.0)
sky.STATES['desert_sunset'] = ('#ffb36b', '#6a5fae', -0.15)
sky.STATES['desert_night'] = ('#30487a', '#141d3d', -0.7)
sky.STATES['sandstorm'] = ('#e9b87e', '#c9935f', -0.05)
SUN = {}
PAD = [4.0, 6.0]          # flat action pad radius + blend (cast board uses a wider pad)
ACACIA = {}
TWIGS = []

def setup_scene(samples=16, res=(1080, 1920)):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
    sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = samples
    sc.render.resolution_x, sc.render.resolution_y = res
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.8; sun.angle = math.radians(4); sun.color = (1.0, 0.97, 0.9)
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(56), math.radians(6), math.radians(-35)); sc.collection.objects.link(so)
    SUN['light'] = sun; SUN['obj'] = so
    sky.build('world'); sky.set_state('desert')
    return so

def _ripples(mat, scale=7.0, dark=(0.86, 0.8, 0.76), light=(1.06, 1.04, 1.0)):
    """wind ripples: thin wavy darker lines across the sand (ref 12), plus soft grain"""
    import look
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale * 0.35, scale)
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(20))
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 1.0
    wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 1.5; wv.inputs['Detail Scale'].default_value = 0.6
    wv.wave_profile = 'SAW'
    L.new(mp.outputs[0], wv.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 0.82; r.inputs['From Max'].default_value = 0.9
    L.new(wv.outputs['Fac'], r.inputs['Value'])
    cdn = N.new('ShaderNodeCameraData'); fd = N.new('ShaderNodeMapRange'); fd.inputs['From Min'].default_value = 12.0; fd.inputs['From Max'].default_value = 35.0
    fd.inputs['To Min'].default_value = 1.0; fd.inputs['To Max'].default_value = 0.0; L.new(cdn.outputs['View Distance'], fd.inputs['Value'])
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(r.outputs['Result'], mm.inputs[0]); L.new(fd.outputs['Result'], mm.inputs[1])
    # no ripples on steep dune faces (they stretched into vertical stripes there)
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    flat = N.new('ShaderNodeMapRange'); flat.inputs['From Min'].default_value = 0.88; flat.inputs['From Max'].default_value = 0.97; L.new(sep.outputs['Z'], flat.inputs['Value'])
    mm2 = N.new('ShaderNodeMath'); mm2.operation = 'MULTIPLY'; L.new(mm.outputs[0], mm2.inputs[0]); L.new(flat.outputs['Result'], mm2.inputs[1]); mm = mm2
    ml = look._mask(nt, 'Object', (scale * 0.08,) * 3, 0.55, 0.62, detail=3.0)
    look._overlay(mat, mm.outputs[0], ml, dark, light)

def _grid(name, x0, x1, y0, y1, nx, ny, hfn, mat, col=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); V = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny; row.append(bm.verts.new((x, y, hfn(x, y))))
        V.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat); o['kind'] = 'set'
    return o

def _ridge(x, y, cx, cy, ang, length, height, width):
    """one crescent dune: steep slip face on +y, long gentle windward slope on -y, crest curving"""
    ca, sa = math.cos(ang), math.sin(ang); u = (x - cx) * ca + (y - cy) * sa; v = -(x - cx) * sa + (y - cy) * ca
    v -= 0.25 * width * (u / length) ** 2 * 4                 # crescent bend
    if abs(u) > length: return 0.0
    along = math.cos(u / length * math.pi / 2) ** 1.5
    prof = max(0.0, 1 - (-v) / (width * 1.6)) ** 1.6 if v < 0 else max(0.0, 1 - v / (width * 0.45)) ** 1.2
    return height * along * prof

DUNES = [(-14, 30, 0.25, 26, 7.0, 7.0), (18, 26, -0.2, 22, 6.0, 6.0), (2, 52, 0.1, 40, 13.0, 11.0), (-30, 60, 0.4, 30, 10.0, 9.0),
         (34, 62, -0.3, 34, 12.0, 10.0), (-6, 18, 0.05, 12, 2.6, 3.6), (12, 14, -0.15, 9, 1.8, 3.0), (-18, 12, 0.3, 9, 1.6, 3.0),
         (-40, 30, 0.2, 18, 5.0, 6.0), (44, 34, -0.1, 18, 5.0, 6.0), (0, 90, 0.0, 70, 20.0, 18.0),
         (-9, 9, 0.35, 6, 0.9, 2.2), (9, 8, -0.4, 5, 0.8, 2.0), (25, 20, 0.1, 10, 3.0, 4.0), (-26, 22, -0.2, 11, 3.2, 4.0)]

def G(x, y):
    """ground height: flat action pad (r < 4 m) around the origin, gentle swells, then dunes"""
    r = math.hypot(x, y * 0.8); pad = min(1.0, max(0.0, (r - PAD[0]) / PAD[1])); pad = pad * pad * (3 - 2 * pad)
    h = 0.25 * noise.noise(Vector((x * 0.08, y * 0.08, 0.3))) + 0.12 * noise.noise(Vector((x * 0.2, y * 0.2, 1.7)))
    d = max([_ridge(x, y, *D) for D in DUNES])
    return pad * (h + d)

def build_dunes(plain=False, extent=110):
    SM = toon('sand', SAND); _ripples(SM)
    g = _grid('dunes', -extent * 2, extent * 2, -60, extent * 1.3, 300, 190, G, SM); g['ink_px'] = 1.6
    outline(g, 0.02)
    FM = toon('sandfar', SAND_FAR)
    far = _grid('dunes_far', -420, 420, 135, 320, 120, 30, lambda x, y: 18 * max(0.0, math.sin(x * 0.03 + 1.3 * math.sin(x * 0.011)) ** 2) + 9 * noise.noise(Vector((x * 0.02, y * 0.02, 2.0))) + 6, FM)
    far['ink_px'] = 1.4; outline(far, 0.05)
    pebbles()
    foreground()
    if not plain: dry_shrubs()
    return G

def pebbles(n=420, seed=4, x0=-9, x1=9, y0=-5, y1=9):
    rnd = random.Random(seed); mats = [toon('peb' + c, c) for c in ('#e2b77f', '#d3a06a', '#f0cb92', '#c4925f')]
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); r = rnd.uniform(0.008, 0.035) * (1 if rnd.random() < 0.85 else 2.2)
        o = prim('uv_sphere', 'pebble', (x, y, G(x, y) + r * 0.15), (r, r * rnd.uniform(0.7, 1.0), r * 0.5), mats[i % 4], rot=(0, 0, rnd.uniform(0, 3)), segments=10, ring_count=6)
        o['ink_px'] = 1.2; outline(o, 0.002); o['kind'] = 'set'

def dry_shrub(loc, size=0.5, seed=0, dead=False):
    """desert shrub: a low dome of thin twiggy branches, few olive-grey leaves (or dead: bare grey-brown twigs)"""
    rnd = random.Random(seed); TW = toon('twig' + ('d' if dead else ''), '#7a5a40' if not dead else '#9a8068'); objs = []
    for k in range(9):
        a = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(0.6, 1.3); L = size * rnd.uniform(0.6, 1.0)
        tip = Vector((math.cos(a) * math.cos(el) * L, math.sin(a) * math.cos(el) * L, math.sin(el) * L * 0.8))
        pts = [Vector((0, 0, -0.02)), tip * 0.5 + Vector((0, 0, 0.03)), tip]
        me = bpy.data.meshes.new('twig'); bm = bmesh.new(); rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, 2)] - pts[max(i - 1, 0)]).normalized(); n1 = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized(); n2 = t.cross(n1)
            rr = size * 0.025 * (1 - 0.8 * i / 2)
            rings.append([bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / 5) + n2 * math.sin(2 * math.pi * j / 5)) * rr) for j in range(5)])
        for i in range(2):
            for j in range(5): bm.faces.new((rings[i][j], rings[i][(j + 1) % 5], rings[i + 1][(j + 1) % 5], rings[i + 1][j]))
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('twig', me); bpy.context.scene.collection.objects.link(o); me.materials.append(TW)
        o.location = loc; outline(o, 0.004); o['kind'] = 'set'; objs.append(o)
        if not dead:
            LF = toon('shrubleaf', '#8f9a4e')
            for q in range(3):
                c = prim('ico_sphere', 'shrubleaf', Vector(loc) + tip * rnd.uniform(0.55, 1.0) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * 0.03 * size,
                         (size * 0.09,) * 3, LF, subdivisions=1); outline(c, 0.003); c['kind'] = 'set'
    return objs

def dry_shrubs(n=26, seed=9, dead=False, ring=(5.0, 30.0)):
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0.2, math.pi - 0.2) if rnd.random() < 0.8 else rnd.uniform(-math.pi, 0)
        d = rnd.uniform(*ring); x, y = math.cos(a) * d, math.sin(a) * d
        dry_shrub((x, y, G(x, y)), rnd.uniform(0.3, 0.65), seed=i + seed, dead=dead)

def acacia(loc, h=4.2, R_=3.0, seed=2, thorns=True, bare=False):
    """umbrella thorn acacia (Vachellia tortilis, refs 13/15): dark twisting trunk forking low, flat-topped layered crown,
    long paired white thorns along the outer twigs"""
    rnd = random.Random(seed); TR = toon('acbark', '#5e4130'); LF = [toon('acleaf1', '#6d9a3c'), toon('acleaf2', '#87b04a')]
    TH = toon('thorn', '#f4efe2'); objs = []; loc = Vector(loc)
    def tube(pts, r0, r1, sides=10):
        me = bpy.data.meshes.new('acbranch'); bm = bmesh.new(); rings = []; P = [Vector(p) for p in pts]
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n1 = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))).normalized(); n2 = t.cross(n1)
            rr = r0 + (r1 - r0) * i / (len(P) - 1)
            rings.append([bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / sides) + n2 * math.sin(2 * math.pi * j / sides)) * rr) for j in range(sides)])
        for i in range(len(P) - 1):
            for j in range(sides): bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]))
        bm.faces.new(rings[-1])
        bm.to_mesh(me); bm.free()
        for pl in me.polygons: pl.use_smooth = True
        o = bpy.data.objects.new('acbranch', me); bpy.context.scene.collection.objects.link(o); me.materials.append(TR); o.location = loc
        outline(o, 0.01); o['kind'] = 'set'; objs.append(o); return o
    fork = Vector((0.1, 0, h * 0.32))
    tube([(0, 0, -0.2), (0.05, 0.02, h * 0.15), fork], 0.2, 0.15)
    tips = []
    for k in range(5):
        a = k * 2 * math.pi / 5 + rnd.uniform(-0.3, 0.3); tip = Vector((math.cos(a) * R_ * rnd.uniform(0.6, 0.85), math.sin(a) * R_ * 0.6, h * rnd.uniform(0.82, 0.95)))
        mid = fork.lerp(tip, 0.45) + Vector((math.cos(a + 1) * 0.25, 0, 0.1)); tips.append(tip)
        tube([fork, fork.lerp(mid, 0.5) + Vector((0, 0, 0.1)), mid, mid.lerp(tip, 0.5) + Vector((0, 0, 0.1)), tip], 0.11, 0.035)
        # outer twigs, reaching out under the canopy, with thorns
        for q in range(3):
            b = rnd.uniform(-1.0, 1.0); t2 = tip + Vector((math.cos(a + b) * R_ * 0.22, math.sin(a + b) * R_ * 0.18, rnd.uniform(-0.12, 0.08)))
            tube([tip, tip.lerp(t2, 0.5) + Vector((0, 0, 0.05)), t2], 0.03, 0.012, sides=6); TWIGS.append((loc + tip, loc + t2))
            if thorns:
                for z in range(7):
                    u = (z + 0.5) / 7; p = tip.lerp(t2, u); d = (t2 - tip).normalized()
                    for sgn in (-1, 1):
                        sd = d.cross(Vector((0, 0, 1))).normalized() * sgn + Vector((0, 0, -0.25)) + d * 0.3
                        tn = tube([p, p + sd.normalized() * 0.1], 0.008, 0.001, sides=5); tn.data.materials[0] = TH
    if not bare:
        # layered umbrella crown (ref 15): 7 separate leaf pads at different heights, each built from many small twiglets
        # carrying tiny paired leaflets (one mesh, toon-shaded, outlined); gaps between pads give a broken, layered edge
        LFm = [toon('acleaf1', '#5f8f34'), toon('acleaf2', '#7fa947'), toon('acleaf3', '#4b7a2a')]
        me = bpy.data.meshes.new('accrown'); bm = bmesh.new()
        pads = [(0.0, 0.0, h * 0.97, R_ * 0.55)] + [(math.cos(k * 2 * math.pi / 6 + 0.4) * R_ * 0.62, math.sin(k * 2 * math.pi / 6 + 0.4) * R_ * 0.45,
                                                     h * rnd.uniform(0.8, 0.93), R_ * rnd.uniform(0.35, 0.45)) for k in range(6)]
        for (px, py, pz, pr) in pads:
            for k in range(int(900 * (pr / R_) ** 2) + 120):
                a = rnd.uniform(0, 2 * math.pi); dd = pr * math.sqrt(rnd.uniform(0, 1))
                zz = pz + 0.18 * (1 - (dd / pr) ** 2) + rnd.uniform(-0.12, 0.1) - 0.1 * (dd / pr) ** 3
                c0 = Vector((px + math.cos(a) * dd, py + math.sin(a) * dd * 0.8, zz)); b_ = rnd.uniform(0, 2 * math.pi)
                dv = Vector((math.cos(b_), math.sin(b_), rnd.uniform(-0.1, 0.2))).normalized(); L = rnd.uniform(0.18, 0.3)
                mi = 2 if zz < pz - 0.02 else rnd.randrange(2); side = dv.cross(Vector((0, 0, 1))).normalized()
                for j in range(9):
                    p = c0 + dv * L * (j + 0.5) / 9
                    for sg in (-1, 1):
                        q = p + side * sg * 0.028; w = 0.011
                        v = [bm.verts.new(p + side * sg * 0.003), bm.verts.new(q + dv * w + Vector((0, 0, 0.012))), bm.verts.new(q + side * sg * 0.012), bm.verts.new(q - dv * w)]
                        f = bm.faces.new(v); f.material_index = mi
        bm.to_mesh(me); bm.free()
        cr = bpy.data.objects.new('accrown', me); bpy.context.scene.collection.objects.link(cr); cr.location = loc
        for m in LFm: me.materials.append(m)
        cr['ink_px'] = 0.7; outline(cr, 0.003); cr['kind'] = 'set'; objs.append(cr)
        for (px, py, pz, pr) in pads:      # a dark core inside each pad so it reads as a mass, never see-through
            c = prim('ico_sphere', 'accanopy', loc + Vector((px, py, pz + 0.02)), (pr * 0.85, pr * 0.7, 0.16), LFm[2], subdivisions=3)
            disp(c, 0.05, 0.3); c['kind'] = 'set'; objs.append(c)
    ACACIA['tips'] = [loc + t for t in tips]; ACACIA['twigs'] = TWIGS[:]
    return objs

def waterhole(loc, rx=2.4, ry=1.6):
    """small desert waterhole: muddy rim, blue-green water with light ripples, a few reeds and a palm-less clean look"""
    loc = Vector(loc); objs = []
    MU = toon('mudrim', '#a9774b'); WA = toon('water', '#4fa6c9', emit=False)
    rim = prim('uv_sphere', 'rim', loc + Vector((0, 0, -0.05)), (rx * 1.18, ry * 1.18, 0.08), MU, segments=48, ring_count=12); outline(rim, 0.01); rim['kind'] = 'set'
    w = prim('uv_sphere', 'water', loc + Vector((0, 0, 0.0)), (rx, ry, 0.04), WA, segments=48, ring_count=12); w['kind'] = 'set'
    import look
    look.speckle(WA, scale=3.0, dark=(0.86, 0.9, 0.95), light=(1.25, 1.2, 1.12))
    rnd = random.Random(5); RE = toon('reed', '#7da34a')
    for k in range(14):
        a = rnd.uniform(0.6, 2.6); x = loc.x + math.cos(a) * rx * 1.05; y = loc.y + math.sin(a) * ry * 1.05
        r = prim('cone', 'reed', (x, y, 0.25), (0.025, 0.025, 0.35), RE, rot=(rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0), vertices=6); outline(r, 0.004); r['kind'] = 'set'
    return objs

def rock_outcrop(loc, size=3.0, seed=1):
    rnd = random.Random(seed); RM = [toon('rk1', '#b97a4c'), toon('rk2', '#a3683f')]
    for k in range(6):
        p = Vector(loc) + Vector((rnd.uniform(-1, 1) * size * 0.6, rnd.uniform(-0.4, 0.4) * size, 0))
        s = size * rnd.uniform(0.3, 0.6)
        o = prim('ico_sphere', 'rock', p, (s, s * 0.8, s * rnd.uniform(0.5, 0.9)), RM[k % 2], subdivisions=2); disp(o, s * 0.2, 0.6); outline(o, 0.03); o['kind'] = 'set'

def grade_set(mult, skip=('zone_camel', 'zone_anc', 'camel', 'anc', 'lash', 'lid', 'brow', 'eye', 'hl', 'pupil', 'tuft', 'ink', 'proto', 'hoof', 'wool', 'rib'), only=None, mixcol=None):
    """multiply the set's colours toward one mood (night blue, storm orange); animals untinted so they pop"""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        if only is not None:
            if not m.name.startswith(only): continue
        elif m.name.startswith(skip): continue
        nt = m.node_tree; em = [n for n in nt.nodes if n.type == 'EMISSION']
        if not em or not em[0].inputs[0].is_linked: continue
        src = em[0].inputs[0].links[0].from_socket; nt.links.remove(em[0].inputs[0].links[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = (*mult, 1); nt.links.new(src, mx.inputs[6]); out = mx.outputs[2]
        if mixcol is not None:
            m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.inputs['Factor'].default_value = mixcol[1]
            m2.inputs[7].default_value = (*srgb(mixcol[0]), 1); nt.links.new(out, m2.inputs[6]); out = m2.outputs[2]
        nt.links.new(out, em[0].inputs[0])

def sun_disc(loc, size=1.0):
    s = prim('uv_sphere', 'sun_disc', loc, (2.6 * size,) * 3, toon('sundisc', '#ffe07a', emit=True)); outline(s, 0.12 * size); return s

def _soft(name, hexcol, alpha):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(hexcol), 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    return m

def sandstorm(y=26.0, height=40.0, width=200.0, seed=3):
    """a towering wall of dust rolling in (ref 14): many soft, overlapping, semi-transparent billows (no ink), darker and
    denser at the base, lighter at the top, plus a thin dust veil in front so the far dunes fade"""
    rnd = random.Random(seed)
    M = [_soft('dustA', '#b87a45', 0.85), _soft('dustB', '#cf9a63', 0.55), _soft('dustC', '#e2b98a', 0.4)]
    for k in range(260):
        z = rnd.uniform(-4, height); x = rnd.uniform(-width / 2, width / 2); r = rnd.uniform(5, 12) * (1.25 - 0.5 * z / height)
        m = M[0] if z < height * 0.3 else (M[1] if z < height * 0.7 else M[2])
        o = prim('ico_sphere', 'dust', (x, y + rnd.uniform(-4, 6) + z * 0.25, z), (r, r * 0.8, r * 0.75), m, subdivisions=3)
        disp(o, r * 0.18, r * 0.4); o['kind'] = 'set'
    veil = prim('plane', 'dustveil', (0, y - 10, 15), (150, 40, 1), _soft('veil', '#d9a670', 0.28), rot=(math.radians(90), 0, 0)); veil['kind'] = 'set'
    for k in range(50):    # loose low dust puffs blowing ahead of the wall
        x = rnd.uniform(-30, 30); yy = rnd.uniform(4, y - 8); r = rnd.uniform(0.8, 2.6)
        o = prim('ico_sphere', 'dustpuff', (x, yy, r * 0.35), (r * 2.0, r, r * 0.5), M[2], subdivisions=2); disp(o, r * 0.2, r * 0.5); o['kind'] = 'set'

def foreground(seed=12, y0=-9.0, y1=-1.5, x0=-6.0, x1=6.0, keep=()):
    """dense dark foreground layer (PETOPIA / L06): dry grass tufts, stone clusters and darker wind-shadow sand patches"""
    rnd = random.Random(seed)
    GR = [toon('fggrass1', '#c49a55'), toon('fggrass2', '#a77a3e'), toon('fggrass3', '#8a6233')]
    ST = [toon('fgstone1', '#a8794f'), toon('fgstone2', '#8c6040'), toon('fgstone3', '#c49264')]
    PA = toon('fgpatch', '#edc086')
    RD = toon('fgridge', '#d79c5c'); _ripples(RD, scale=9.0)
    rg = _grid('fgridge', -14, 14, y0 - 1.0, y0 + 3.2, 80, 14, lambda x, y: max(0.0, 0.32 * math.sin((y - (y0 - 1.0)) / 4.2 * math.pi)) * (0.8 + 0.2 * math.sin(x * 0.7)) + G(x, y) - 0.02, RD)
    rg['ink_px'] = 2.0; outline(rg, 0.01)
    for k in range(60):                  # wind-shadow patches (darker sand), low and flat
        x, y = rnd.uniform(x0 * 2, x1 * 2), rnd.uniform(y0, 6.0); r = rnd.uniform(0.4, 1.4)
        o = prim('uv_sphere', 'fgpatch', (x, y, G(x, y) - 0.012), (r * 2.6, r * 0.7, 0.02), PA, rot=(0, 0, rnd.uniform(-0.4, 0.4)), segments=20, ring_count=6); o['kind'] = 'set'
    CL = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1)) for _ in range(30)]
    for k in range(150):                 # grass tufts in clusters of 3-6, thin curved blades, one mesh per tuft
        cx_, cy_ = CL[k % 30]; x, y = cx_ + rnd.uniform(-0.35, 0.35), cy_ + rnd.uniform(-0.25, 0.25)
        if any(math.hypot(x - a, y - b) < r for a, b, r in keep): continue
        me = bpy.data.meshes.new('fgtuft'); bm = bmesh.new(); n = rnd.randint(14, 24); hgt = rnd.uniform(0.18, 0.42)
        for b_ in range(n):
            a = rnd.uniform(0, 2 * math.pi); lean = rnd.uniform(0.2, 0.7); hh = hgt * rnd.uniform(0.6, 1.0); w = 0.006
            ca, sa = math.cos(a), math.sin(a); prev = None
            for j in range(4):
                t = j / 3; off = lean * hh * t * t; c_ = Vector((off * ca, off * sa, hh * t)); ww = w * (1 - t)
                ring = [bm.verts.new(c_ + Vector((-ww * sa, ww * ca, 0))), bm.verts.new(c_ + Vector((ww * sa, -ww * ca, 0)))] if j < 3 else [bm.verts.new(c_)]
                if prev:
                    f = bm.faces.new((prev[0], prev[1], ring[-1], ring[0]) if len(ring) == 2 else (prev[0], prev[1], ring[0])); f.material_index = b_ % 3
                prev = ring
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('fgtuft', me); bpy.context.scene.collection.objects.link(o)
        for m in GR: me.materials.append(m)
        o.location = (x, y, G(x, y) - 0.01); o['ink_px'] = 1.2; outline(o, 0.002); o['kind'] = 'set'
    for k in range(45):                  # stone clusters
        cx, cy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any(math.hypot(cx - a, cy - b) < r for a, b, r in keep): continue
        for q in range(rnd.randint(3, 7)):
            x, y = cx + rnd.uniform(-0.25, 0.25), cy + rnd.uniform(-0.2, 0.2); r = rnd.uniform(0.03, 0.12)
            o = prim('ico_sphere', 'fgstone', (x, y, G(x, y) + r * 0.2), (r, r * rnd.uniform(0.7, 1.0), r * 0.6), ST[q % 3], rot=(0, 0, rnd.uniform(0, 3)), subdivisions=2)
            disp(o, r * 0.25, r); o['ink_px'] = 1.8; outline(o, 0.004); o['kind'] = 'set'

def black_ink():
    """black outlines (aadi rejected navy; look pass 2 sets navy, this restores black)"""
    ink = bpy.data.materials.get('ink')
    if ink:
        for n in ink.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs[0].default_value = (*srgb('#141210'), 1)

def thorn_branch(loc, length=1.2, seed=8):
    """close-up prop for the thorn beat (refs 09/10): a thin acacia twig with side twiglets, long paired white thorns and
    small paired leaflets, built along +x from loc"""
    rnd = random.Random(seed); loc = Vector(loc)
    BK = toon('acbark', '#5e4130'); TH = toon('thorn', '#f4efe2'); LF = [toon('acleaf1', '#5f8f34'), toon('acleaf2', '#7fa947')]
    def tube(pts, r0, r1, mat, sides=10):
        me = bpy.data.meshes.new('tb'); bm = bmesh.new(); rings = []; P = [Vector(p) for p in pts]
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n1 = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))).normalized(); n2 = t.cross(n1)
            rr = r0 + (r1 - r0) * i / (len(P) - 1)
            rings.append([bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / sides) + n2 * math.sin(2 * math.pi * j / sides)) * rr) for j in range(sides)])
        for i in range(len(P) - 1):
            for j in range(sides): bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]))
        bm.faces.new(rings[-1]); bm.to_mesh(me); bm.free()
        for pl in me.polygons: pl.use_smooth = True
        o = bpy.data.objects.new('tb', me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o['ink_px'] = 2.2; outline(o, 0.004); o['kind'] = 'set'; return o
    main = [loc + Vector((length * u, 0.03 * math.sin(u * 5), 0.06 * math.sin(u * 3))) for u in (0, 0.25, 0.5, 0.75, 1.0)]
    tube(main, 0.022, 0.008, BK)
    for k in range(7):                                  # paired thorns along the main twig, angled forward
        u = (k + 0.5) / 7; p = loc + Vector((length * u, 0.03 * math.sin(u * 5), 0.06 * math.sin(u * 3)))
        for sg in (-1, 1):
            d = Vector((0.45, 0.25 * sg, 0.85 * sg)).normalized()
            tube([p, p + d * 0.11], 0.0065, 0.0008, TH, sides=6)
    for k in range(6):                                  # side twiglets with leaflets
        u = (k + 0.6) / 6.5; p = loc + Vector((length * u, 0.03 * math.sin(u * 5), 0.06 * math.sin(u * 3))); sg = 1 if k % 2 else -1
        e = p + Vector((0.16, rnd.uniform(-0.12, 0.12), 0.14 * sg)); tube([p, e], 0.007, 0.003, BK, sides=6)
        me = bpy.data.meshes.new('lf'); bm = bmesh.new(); dv = (e - p).normalized(); side = dv.cross(Vector((0, 1, 0))).normalized()
        for j in range(8):
            q0 = p + (e - p) * (j + 1) / 9
            for s2 in (-1, 1):
                q = q0 + side * s2 * 0.022
                v = [bm.verts.new(q0), bm.verts.new(q + dv * 0.009), bm.verts.new(q + side * s2 * 0.012), bm.verts.new(q - dv * 0.009)]
                bm.faces.new(v).material_index = j % 2
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('lf', me); bpy.context.scene.collection.objects.link(o)
        for m in LF: me.materials.append(m)
        o['ink_px'] = 1.2; outline(o, 0.002); o['kind'] = 'set'
