# Camel film effects (gate 5): hot sand, heat shimmer, breath fog, blowing sand, hump x-ray, blood vein.
import bpy, bmesh, math, random
from mathutils import Vector
from common import toon, outline, prim
import desert, look

HUMP = {}

def _tube(name, pts, radii, mat, sides=6):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []; P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        n1 = t.cross(up).normalized(); n2 = t.cross(n1).normalized()
        rings.append([bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / sides) + n2 * math.sin(2 * math.pi * j / sides)) * radii[i]) for j in range(sides)])
    for i in range(len(P) - 1):
        for j in range(sides): bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o['kind'] = 'fx'; return o

def heat_patches(rig, scale=0.62):
    """burning sand: a soft red-orange glow around each sunk foot"""
    import motion
    M = motion.info(rig); out = []; GL = desert._soft('hotglow', '#ff6a2a', 0.55); GL2 = desert._soft('hotglow2', '#ffb347', 0.4)
    for k, o in M['ikobj'].items():
        p = o.location
        out.append(prim('uv_sphere', 'hotglow', (p.x, p.y, 0.002), (0.09 * scale / 0.62, 0.07 * scale / 0.62, 0.006), GL, segments=24, ring_count=6))
        out.append(prim('uv_sphere', 'hotglow2', (p.x, p.y, 0.001), (0.15 * scale / 0.62, 0.12 * scale / 0.62, 0.004), GL2, segments=24, ring_count=6))
    return out

def heat_wisps(points, height=0.12, seed=1, n=3):
    """wavy heat lines rising off the hot sand around the feet (orange, tapering)"""
    rnd = random.Random(seed); out = []; WM = toon('heatwisp', '#ff8a3d', emit=True)
    for p in points:
        for k in range(n):
            x0 = p.x + rnd.uniform(-0.06, 0.06); y0 = p.y + rnd.uniform(-0.05, 0.05); ph = rnd.uniform(0, 6)
            pts = [(x0 + 0.012 * math.sin(ph + j * 1.3), y0, 0.01 + height * j / 7) for j in range(8)]
            o = _tube('heatwisp', pts, [0.0035 * (1 - 0.8 * j / 7) for j in range(8)], WM); out.append(o)
    return out

def hot_layer(c, r=2.4, h=0.25, seed=3):
    """the hottest air hugging the sand: a thin orange haze slab with wavy shimmer lines in it"""
    rnd = random.Random(seed); out = []
    out.append(prim('cube', 'hotlayer', (c[0], c[1], h / 2), (r, r * 0.6, h / 2), desert._soft('hotair', '#ff7b2e', 0.22)))
    WM = toon('heatwisp', '#ff8a3d', emit=True)
    for k in range(16):
        x0 = c[0] + rnd.uniform(-r * 0.8, r * 0.8); y0 = c[1] + rnd.uniform(-r * 0.5, -0.1); z0 = rnd.uniform(0.04, h * 0.85); ph = rnd.uniform(0, 6)
        pts = [(x0 + 0.06 * j, y0, z0 + 0.012 * math.sin(ph + j * 1.6)) for j in range(9)]
        out.append(_tube('shimmer', pts, [0.004 * math.sin(math.pi * (j + 0.5) / 9) for j in range(9)], WM))
    return out

def breath_fog(nose, heading, seed=4):
    """breath fogging up in front of the nose (soft white puffs), and drops of water running back into the nostrils"""
    rnd = random.Random(seed); out = []; FM = desert._soft('fog', '#ffffff', 0.55); DM = toon('drop', '#5fb8ff', emit=True)
    fwd = Vector((math.cos(heading), math.sin(heading), 0))
    for k in range(9):
        p = nose + fwd * (0.05 + 0.035 * k) + Vector((0, 0, -0.01 + 0.01 * k)) + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0))
        r = 0.018 + 0.008 * k
        out.append(prim('uv_sphere', 'fog', p, (r, r, r * 0.85), FM, segments=16, ring_count=10))
    for k in range(2):
        p = nose + fwd * (0.03 + 0.025 * k) + Vector((0, -0.012, -0.012 - 0.006 * k))
        d = prim('uv_sphere', 'drop', p, (0.005, 0.005, 0.007), DM, segments=12, ring_count=8); outline(d, 0.0015); out.append(d)
    return out

def sand_stream(target, wind=(0.0, 1.0, 0.1), seed=1, n=160, bounce=False):
    """blowing sand: short tan streaks flying at the face; with bounce they hit and fly back off"""
    rnd = random.Random(seed); out = []; SM = toon('sandgrain', '#e9b06a', emit=True); SD = toon('sandgrain2', '#c98a4a', emit=True)
    w = Vector(wind).normalized(); me = bpy.data.meshes.new('sandstream'); bm = bmesh.new()
    for k in range(n):
        u = rnd.uniform(0.0, 1.0)
        p = Vector(target) - w * (0.05 + 0.9 * u) + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.15, 0.15)))
        d = -w if not (bounce and u < 0.18) else (w * -0.4 + Vector((rnd.uniform(-1, 1), 0, rnd.uniform(0.2, 1)))).normalized()
        if bounce and (p - Vector(target)).length < 0.08: continue
        L = rnd.uniform(0.02, 0.06); a = p; b = p - d * L; side = d.cross(Vector((0, 0, 1))).normalized() * 0.003
        v = [bm.verts.new(a + side), bm.verts.new(a - side), bm.verts.new(b - side * 0.3), bm.verts.new(b + side * 0.3)]
        f = bm.faces.new(v); f.material_index = k % 2
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('sandstream', me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(SM); me.materials.append(SD); o['kind'] = 'fx'; out.append(o)
    return out

def _glass_mat():
    GL = bpy.data.materials.get('glass')
    if GL: return GL
    GL = bpy.data.materials.new('glass'); GL.use_nodes = True; nt = GL.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.85, 0.95, 1.0, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.14
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    try: GL.surface_render_method = 'BLENDED'
    except Exception: GL.blend_method = 'BLEND'
    return GL

def hump_xray(rig):
    """Zack D glass cutaway of the hump (camera side): creamy packed fat lobes inside, no water"""
    from rigbase import blob_mesh
    nm = rig.name[:-4]; body = bpy.data.objects[nm + '_body']; st = rig.get('stage', 7)
    dz = 0.85 * (0.40 - 0.035)
    GL = _glass_mat(); body.data.materials.append(GL); gi = len(body.data.materials) - 1
    for pl in body.data.polygons:
        cx, cy, cz = pl.center
        if cy < -0.005 and cz > 0.565 + dz and -0.24 < cx < 0.2: pl.material_index = gi
    fat = blob_mesh('humpfat', [('ell', (-0.03, 0, 0.58 + dz), (0.18, 0.08, 0.105)), ('ell', (-0.02, 0, 0.655 + dz), (0.115, 0.06, 0.07)), ('ell', (-0.01, 0, 0.7 + dz), (0.06, 0.04, 0.03))], 0.004)
    bm = bmesh.new(); bm.from_mesh(fat.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.575 + dz], context='VERTS'); bm.to_mesh(fat.data); bm.free()
    FM = toon('humpfat', '#f5cf6a'); fat.data.materials.append(FM)
    look.speckle(FM, scale=16.0, dark=(0.74, 0.62, 0.42), light=(1.12, 1.1, 1.05))
    bpy.context.view_layer.update(); fat.matrix_world = rig.matrix_world.copy(); outline(fat, 0.003)
    HUMP['top'] = rig.matrix_world @ Vector((-0.02, -0.06, 0.66 + dz))
    return [fat]

def vein(c):
    """a vein cut open (side view): round cells piled up and jammed on the left, flat ovals sliding through in single file on the right"""
    VX, VZ = c[0], c[2]; out = []
    VE = toon('veinwall', '#c94a4a'); VI = toon('veinin', '#f0a8a0'); TIS = toon('tissue', '#7a1f2a', emit=True)
    out.append(prim('plane', 'tissue_bg', (VX, 1.2, VZ), (30.0, 30.0, 1.0), TIS, rot=(math.radians(90), 0, 0)))
    out.append(prim('plane', 'vein_bg', (VX, 0.35, VZ), (6.0, 0.5, 1.0), VI, rot=(math.radians(90), 0, 0)))
    for zz in (VZ - 0.5, VZ + 0.5):
        w = prim('cylinder', 'vein_wall', (VX, 0.0, zz), (0.07, 0.07, 6.0), VE, rot=(0, math.radians(90), 0)); outline(w, 0.01); out.append(w)
    RC = toon('rbc', '#d8343a'); RCd = toon('rbcdip', '#a51f2a'); rnd = random.Random(5)
    for k in range(26):
        x = VX - 3.2 + rnd.uniform(0, 2.7); z = VZ + rnd.uniform(-0.3, 0.3)
        d = prim('cylinder', 'rbc_round', (x, -0.05 + rnd.uniform(-0.08, 0.08), z), (0.19, 0.19, 0.05), RC, rot=(math.radians(90) + rnd.uniform(-0.35, 0.35), rnd.uniform(-0.4, 0.4), 0), vertices=28)
        bev = d.modifiers.new('b', 'BEVEL'); bev.width = 0.035; bev.segments = 3; outline(d, 0.008)
        dp = prim('cylinder', 'rbc_dip', (0, 0, 0), (0.09, 0.09, 0.052), RCd, vertices=20); dp.parent = d; dp.scale = (0.47, 0.47, 1.02); out += [d, dp]
    for k in range(7):
        x = VX + 0.6 + k * 0.42; z = VZ + 0.04 * math.sin(k)
        d = prim('cylinder', 'rbc_oval', (x, -0.05, z), (0.2, 0.1, 0.03), RC, rot=(math.radians(90), 0, 0), vertices=28)
        bev = d.modifiers.new('b', 'BEVEL'); bev.width = 0.02; bev.segments = 3; outline(d, 0.008)
        dp = prim('cylinder', 'rbc_dip', (0, 0, 0), (1, 1, 1), RCd, vertices=20); dp.parent = d; dp.scale = (0.55, 0.4, 1.05); out += [d, dp]
    return out

def sand_mounds(points, r=0.05, seed=6):
    """sunk feet: a little ring of pushed-up sand around each ankle"""
    rnd = random.Random(seed); SM = toon('sandmound', '#e8b877'); out = []
    for p in points:
        for k in range(5):
            a = 2 * math.pi * k / 5 + rnd.uniform(-0.3, 0.3)
            o = prim('uv_sphere', 'sandmound', (p.x + math.cos(a) * r * 0.8, p.y + math.sin(a) * r * 0.8, 0.0), (r * 0.6, r * 0.45, r * 0.32), SM, rot=(0, 0, a), segments=16, ring_count=8)
            outline(o, 0.0015); out.append(o)
    return out

def mouth_cones(c):
    """inside the mouth (side cutaway): pink palate and tongue lined with rows of tough pale cones (papillae) all pointing back
    toward the throat, and a thorny twig being pushed straight down between them"""
    X, Z = c[0], c[2]; out = []
    BG = toon('mouthbg', '#5a1a22', emit=True); GUM = toon('palate', '#e58a8f'); TG = toon('tongue', '#d9646e'); CN = toon('cone', '#f6e3c8')
    out.append(prim('plane', 'mouth_bg', (X, 1.0, Z), (30.0, 30.0, 1.0), BG, rot=(math.radians(90), 0, 0)))
    for zz, nm, m in ((Z + 0.95, 'palate', GUM), (Z - 0.95, 'tongue', TG)):
        o = prim('uv_sphere', nm, (X, 0.2, zz), (3.4, 0.5, 0.42), m, segments=48, ring_count=16); outline(o, 0.012); out.append(o)
    rnd = random.Random(3)
    for row, (zz, sgn) in enumerate(((Z + 0.55, -1), (Z - 0.55, 1))):
        for k in range(13):
            x = X - 2.6 + k * 0.42 + rnd.uniform(-0.05, 0.05)
            tip = Vector((x - 0.32, 0.0, zz + sgn * 0.42))          # each cone leans back toward the throat (-x)
            base = Vector((x, 0.0, zz - sgn * 0.08))
            o = _tube('cone', [base, base.lerp(tip, 0.5), tip], [0.1, 0.055, 0.008], CN, sides=10); outline(o, 0.008); out.append(o)
    BK = toon('acbark', '#5e4130'); TH = toon('thorn', '#f4efe2')
    tw = _tube('mtwig', [(X + 1.6, -0.25, Z + 0.25), (X + 0.2, -0.25, Z - 0.05), (X - 1.2, -0.25, Z - 0.3)], [0.07, 0.065, 0.06], BK, sides=10); outline(tw, 0.01); out.append(tw)
    for k in range(5):
        p = Vector((X + 1.3 - 0.6 * k, -0.25, Z + 0.2 - 0.11 * k))
        for sg in (-1, 1):
            t = _tube('mthorn', [p, p + Vector((0.12, 0, 0.32 * sg))], [0.03, 0.004], TH, sides=6); outline(t, 0.006); out.append(t)
    return out

def heat_patches_at(points, r=0.3):
    """warm sand glowing under a lying body (the hot sand it has to lie on)"""
    GL = desert._soft('hotglow', '#ff6a2a', 0.5); out = []
    for p in points: out.append(prim('uv_sphere', 'hotglow', (p.x, p.y, 0.004), (r, r * 0.6, 0.006), GL, segments=24, ring_count=6))
    return out

def nose_xray(rig):
    """Zack D glass cutaway of the snout (camera side): a maze of curled pale tunnels inside, blue drops running back in"""
    nm = rig.name[:-4]; body = bpy.data.objects[nm + '_body']; st = rig.get('stage', 5)
    LEG = 1.85; dz = (LEG - 1.0) * (0.40 - 0.035); HX, HZ = 0.56, 0.60 + dz
    GL = _glass_mat(); body.data.materials.append(GL); gi = len(body.data.materials) - 1
    for pl in body.data.polygons:
        cx, cy, cz = pl.center
        if cy < -0.004 and cx > HX + 0.025 and cz < HZ + 0.03: pl.material_index = gi
    TM = toon('noseturb', '#f2b6b0'); DM = toon('drop', '#4fb2ff', emit=True); out = []
    for k, zc in enumerate((HZ - 0.012, HZ - 0.03, HZ - 0.048)):
        pts = []
        for j in range(26):
            u = j / 25; x = HX + 0.035 + 0.1 * u
            a = u * 6 * math.pi + k
            pts.append(Vector((x, -0.004 + 0.006 * math.cos(a), zc + 0.007 * math.sin(a))))
        out.append(_tube('noseturb', pts, [0.0035] * len(pts), TM, sides=6))
    for k in range(6):
        p = Vector((HX + 0.05 + 0.017 * k, -0.012, HZ - 0.022 - 0.012 * (k % 3)))
        out.append(prim('uv_sphere', 'drop', p, (0.0045, 0.0045, 0.006), DM, segments=12, ring_count=8))
    for o in out:
        o.data.transform(rig.matrix_world); o.location = (0, 0, 0)
        if o.name.startswith('noseturb'): outline(o, 0.0012)
    return out

def ripples(c, n=3, r0=0.12):
    """drinking ripples: thin pale rings spreading round the lips on the water"""
    M = toon('ripple', '#d9f3ff', emit=True); out = []
    for k in range(n):
        r = r0 * (1 + 0.8 * k); pts = [Vector((c.x + r * math.cos(2 * math.pi * j / 40), c.y + r * 0.8 * math.sin(2 * math.pi * j / 40), 0.045)) for j in range(41)]
        out.append(_tube('ripple', pts, [0.008 * (1 - 0.25 * k)] * 41, M, sides=5))
    return out
