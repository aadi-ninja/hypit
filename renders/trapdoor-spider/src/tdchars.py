# Trapdoor spider vs spider wasp: characters in the beaver look (lib3 cel toon + inverted-hull ink).
#  spider(): "Ravine Trapdoor Spider" (gentryhsEAST, CC BY). Its drum-shaped Cyclocosmia abdomen is replaced by the round,
#            matte, oval abdomen of the California trapdoor spider (aadi refs 01-03). Glossy black-brown carapace + legs.
#  wasp():   "Black wasp" (Cyril43, CC BY) head/thorax/abdomen/wings, abdomen swung level, wings folded flat over the back
#            (resting spider wasp), recoloured metallic blue-green with smoky-blue wings (aadi refs 08-09). Its pinned
#            specimen legs are replaced by long spiny procedural legs + curled antennae that can be posed.
#  beetle(): "Dung beetle" (heavenlygnochi, CC BY) recoloured to a dull black darkling beetle (prey).
# Scale: 1 scene unit = 10 cm real (spider body 3 cm -> 0.30). Every builder returns a root empty (front = +y, feet at z 0).
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (R + '/library', R + '/beaver-v3/src'):
    if p not in sys.path: sys.path.insert(0, p)
import common
from lib3 import srgb, MATS, outline
M = os.path.join(HERE, '..', 'assets', 'models')

def gloss_toon(name, base, hi='#ffffff', hi_k=0.55, cut=0.55, shade_mul=0.6, dark=0.8, alpha=None, rim=None):
    """lib3 'hue' cel shader + a hard specular band (glossy exoskeleton). alpha<1 = see-through (wings)."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*srgb(base), 1); b = rgb.outputs[0]
    d = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); bw = N.new('ShaderNodeRGBToBW')
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.4
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; e = ramp.color_ramp.elements
    e[0].position = 0.33; e[1].position = 0.35; e[0].color = (0, 0, 0, 1); e[1].color = (1, 1, 1, 1)
    L.new(d.outputs[0], s2r.inputs[0]); L.new(s2r.outputs[0], bw.inputs[0]); L.new(bw.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], ramp.inputs[0])
    sq = N.new('ShaderNodeMix'); sq.data_type = 'RGBA'; sq.blend_type = 'MULTIPLY'; sq.inputs['Factor'].default_value = shade_mul
    L.new(b, sq.inputs[6]); L.new(b, sq.inputs[7])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    dk.inputs[7].default_value = (dark,) * 3 + (1,); L.new(sq.outputs[2], dk.inputs[6])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    L.new(ramp.outputs[0], mx.inputs['Factor']); L.new(dk.outputs[2], mx.inputs[6]); L.new(b, mx.inputs[7])
    col = mx.outputs[2]
    if hi_k > 0:   # specular band: glossy -> bw -> hard step -> add highlight colour
        g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.32
        s2 = N.new('ShaderNodeShaderToRGB'); bw2 = N.new('ShaderNodeRGBToBW'); r2 = N.new('ShaderNodeValToRGB')
        r2.color_ramp.interpolation = 'CONSTANT'; e2 = r2.color_ramp.elements; e2[0].position = 0.0; e2[1].position = cut
        e2[0].color = (0, 0, 0, 1); e2[1].color = (*srgb(hi), 1)
        L.new(g.outputs[0], s2.inputs[0]); L.new(s2.outputs[0], bw2.inputs[0]); L.new(bw2.outputs[0], r2.inputs[0])
        ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = hi_k
        L.new(col, ad.inputs[6]); L.new(r2.outputs[0], ad.inputs[7]); col = ad.outputs[2]
    if rim:        # thin cool rim on the shadow side (reads the silhouette of a black animal on dark soil)
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
        r3 = N.new('ShaderNodeValToRGB'); r3.color_ramp.interpolation = 'CONSTANT'; e3 = r3.color_ramp.elements
        e3[0].position = 0.0; e3[1].position = 0.62; e3[0].color = (0, 0, 0, 1); e3[1].color = (*srgb(rim), 1)
        L.new(lw.outputs['Facing'], r3.inputs[0])
        ad2 = N.new('ShaderNodeMix'); ad2.data_type = 'RGBA'; ad2.blend_type = 'ADD'; ad2.inputs['Factor'].default_value = 0.35
        L.new(col, ad2.inputs[6]); L.new(r3.outputs[0], ad2.inputs[7]); col = ad2.outputs[2]
    L.new(col, em.inputs[0])
    if alpha is not None:
        tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); ms.inputs[0].default_value = alpha
        L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
        m.blend_method = 'BLEND'; m.surface_render_method = 'BLENDED' if hasattr(m, 'surface_render_method') else None
        m.use_backface_culling = False
    else:
        L.new(em.outputs[0], out.inputs[0])
    MATS[name] = m; return m

def _import(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type == 'MESH':
            o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    meshes = [o for o in new if o.type == 'MESH']
    for o in [o for o in new if o.type != 'MESH']: bpy.data.objects.remove(o)
    return meshes

def _link(o, col):
    for c in list(o.users_collection): c.objects.unlink(o)
    (col or bpy.context.scene.collection).objects.link(o)

def _join(objs, name):
    ctx = {'active_object': objs[0], 'selected_editable_objects': objs, 'selected_objects': objs}
    with bpy.context.temp_override(**ctx): bpy.ops.object.join()
    objs[0].name = name; return objs[0]

def _root(name, col, objs, s, lift):
    r = bpy.data.objects.new(name, None); (col or bpy.context.scene.collection).objects.link(r)
    for o in objs:
        o.data.transform(Matrix.Translation((0, 0, -lift)))
        o.data.transform(Matrix.Scale(s, 4)); o.parent = r; o['kind'] = 'char'
    r['kind'] = 'char'; return r

# ------------------------------------------------------------------ spider
SPIDER = dict(body='#2a1c15', abd='#6a4632', abd_dark='#57392a', eye='#120c0a', hi='#c9b6a8')
def spider(name='spider', col=None, length=0.30, palette=None, ink=0.0035, baby=False):
    P = dict(SPIDER); P.update(palette or {})
    objs = _import(os.path.join(M, 'spider.glb'))
    o = objs[0]; bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
    parts = [x for x in bpy.data.objects if x.type == 'MESH' and (x == o or x.name.startswith(o.name))]
    big = max(parts, key=lambda x: len(x.data.vertices))
    keep = []
    for x in parts:
        ys = [v.co.y for v in x.data.vertices]
        if x is not big and max(ys) < -6.0: bpy.data.objects.remove(x); continue      # drum-lid ornaments
        keep.append(x)
    bm = bmesh.new(); bm.from_mesh(big.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -6.0], context='VERTS'); bm.to_mesh(big.data); bm.free()
    body = gloss_toon('sp_body' + ('_b' if baby else ''), P['body'], hi=P['hi'], hi_k=0.45, cut=0.82, rim='#8aa6c8')
    eye = gloss_toon('sp_eye', P['eye'], hi='#ffffff', hi_k=0.9, cut=0.3)
    for x in keep:
        x.data.materials.clear()
        small_eye = len(x.data.vertices) > 1000 and max(v.co.x for v in x.data.vertices) - min(v.co.x for v in x.data.vertices) < 1.5
        x.data.materials.append(eye if small_eye else body)
        for p in x.data.polygons: p.use_smooth = True
    # round matte abdomen (Bothriocyrtum): oval, slightly higher at the back, petiole tucked under the carapace
    abd = common.prim('uv_sphere', 'abd', (0, -21.5, 27.0), (14.5, 18.0, 13.0), gloss_toon('sp_abd' + ('_b' if baby else ''), P['abd'], hi='#c89a7c', hi_k=0.05, cut=0.95, rim='#8aa6c8'),
                      rot=(math.radians(-12), 0, 0), segments=48, ring_count=24)
    abd.data.transform(abd.matrix_basis); abd.matrix_basis = Matrix.Identity(4)
    bm = bmesh.new(); bm.from_mesh(abd.data)
    for v in bm.verts:   # slightly flatter belly, fuller rear
        if v.co.z < 25: v.co.z = 25 + (v.co.z - 25) * 0.8
        if v.co.y < -28: v.co.z += (v.co.y + 28) * -0.08
    bm.to_mesh(abd.data); bm.free()
    keep.append(abd)
    sp = _join(keep, name)
    lo = min((sp.matrix_world @ v.co).z for v in sp.data.vertices)
    root = _root(name, col, [sp], length / 88.0, lo)
    _link(sp, col); outline(sp, ink)
    root['sp_mesh'] = sp.name; return root

# ------------------------------------------------------------------ wasp
WASP = dict(body='#123f4a', hi='#2fb0c0', leg='#16171d', wing='#26304f', ant='#111216')
KEEP_W = {'Sphere_Material.001_0': 'thorax', 'Plane_Material.001_0': 'abdomen', 'Plane.009_Material.001_0': 'wingF', 'Plane.010_Material.001_0': 'wingH'}
def _tube(name, pts, radii, mat, col, seg=10):
    """smooth tapered tube through points (model units)"""
    bm = bmesh.new(); rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]; t = (b - a).normalized()
        n1 = t.cross(Vector((0, 0, 1))); n1 = n1.normalized() if n1.length > 1e-4 else Vector((1, 0, 0)); n2 = t.cross(n1)
        rings.append([bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / seg) + n2 * math.sin(2 * math.pi * j / seg)) * r) for j in range(seg)])
    for A, B in zip(rings[:-1], rings[1:]):
        for j in range(seg): bm.faces.new((A[j], A[(j + 1) % seg], B[(j + 1) % seg], B[j]))
    c0 = bm.verts.new(pts[0] - (pts[1] - pts[0]).normalized() * radii[0] * 0.6); c1 = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.6)
    for j in range(seg):
        bm.faces.new((rings[0][(j + 1) % seg], rings[0][j], c0)); bm.faces.new((rings[-1][j], rings[-1][(j + 1) % seg], c1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); return o

def _seg_path(joints, n=5):
    pts = []
    for a, b in zip(joints[:-1], joints[1:]):
        for k in range(n): pts.append(a.lerp(b, k / n))
    pts.append(joints[-1]); return pts

def wasp(name='wasp', col=None, length=0.30, wings_open=0.0, ink=0.003, palette=None, legs='stand'):
    P = dict(WASP); P.update(palette or {})
    objs = _import(os.path.join(M, 'wasp.glb'))
    part = {}
    for o in objs:
        if o.type != 'MESH': continue
        if o.name in KEEP_W: part[KEEP_W[o.name]] = o
        elif min(v.co.y for v in o.data.vertices) > 1450 or o.name.startswith(('Icosphere', 'Plane.013')): part.setdefault('head', []).append(o)
        else: bpy.data.objects.remove(o)
    th, ab = part['thorax'], part['abdomen']
    # swing the hanging abdomen up behind the thorax (pivot at the waist)
    piv = Vector((0, 960, 470))
    tip = max((v.co for v in ab.data.vertices), key=lambda c: (c - piv).length)
    a0 = math.atan2((tip - piv).z, (tip - piv).y); a1 = math.atan2(-0.02, -1.0)
    ab.data.transform(Matrix.Translation(piv) @ Matrix.Rotation(a1 - a0, 4, 'X') @ Matrix.Translation(-piv))
    bm = bmesh.new(); bm.from_mesh(ab.data)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(ab.data); bm.free()
    dmax = max((v.co - piv).length for v in ab.data.vertices)
    for v in ab.data.vertices:          # un-curl the specimen's hooked abdomen (tip lifted ~40 deg, gradually)
        k = ((v.co - piv).length / dmax) ** 1.6
        v.co = piv + Matrix.Rotation(math.radians(-22) * k, 3, 'X') @ (v.co - piv)
    BODY = gloss_toon('w_body', P['body'], hi=P['hi'], hi_k=0.5, cut=0.74, shade_mul=0.75, dark=0.7, rim='#5fc8ff')
    WING = gloss_toon('w_wing', P['wing'], hi='#8fa2e8', hi_k=0.25, cut=0.8, alpha=0.78)
    LEG = gloss_toon('w_leg', P['leg'], hi='#7f8cc0', hi_k=0.35, cut=0.8, rim='#9fb0d8')
    for o in [th, ab] + part.get('head', []):
        o.data.materials.clear(); o.data.materials.append(BODY)
        for p in o.data.polygons: p.use_smooth = True
    # wings: split left/right, fold back flat over the abdomen (open = spread for flight)
    wings = []
    for key in ('wingF', 'wingH'):
        w = part[key]; w.data.materials.clear(); w.data.materials.append(WING)
        bpy.context.view_layer.objects.active = w
        for x in bpy.context.selected_objects: x.select_set(False)
        w.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        for v in w.data.vertices: v.select = v.co.x < 0
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
        halves = [x for x in bpy.data.objects if x.name.startswith(w.name)]
        for h in halves:
            sx = 1 if sum(v.co.x for v in h.data.vertices) > 0 else -1
            base = Vector((sx * 170, 1330 if key == 'wingF' else 1180, 760))
            fold = (1 - wings_open)
            rz = sx * math.radians(-72 if key == 'wingF' else -66) * fold
            M_ = Matrix.Translation(base) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(sx * math.radians(-8) * fold, 4, 'Y') @ Matrix.Translation(-base)
            h.data.transform(M_)
            h.data.transform(Matrix.Translation((0, 0, -120 * fold if key == 'wingH' else -60 * fold)))
            wings.append(h)
    # long spiny legs (pompilid: hind legs longest, spined tibiae), feet planted on z_floor
    z_floor = -120.0; parts_ = [th, ab] + part.get('head', []) + wings
    LEGS = [(1560, 0.62, 45, 640), (1360, 0.7, -5, 760), (1160, 0.85, -50, 980)]
    rr = random.Random(3)
    for (y0, reach, ang, L) in LEGS:
        for sx in (1, -1):
            hip = Vector((sx * 110, y0, 420))
            a = math.radians(ang)
            knee = hip + Vector((sx * 0.45 * L * reach, 0.45 * L * reach * math.sin(a), 300))
            ank = Vector((sx * 0.9 * L * reach, y0 + 0.85 * L * reach * math.sin(a) * 1.3, z_floor + 90))
            foot = ank + Vector((sx * 0.22 * L, 0.22 * L * math.sin(a) * 1.4 + (60 if ang > 0 else -60), -90))
            J = [hip, hip.lerp(knee, 0.25) + Vector((0, 0, 10)), knee, ank, foot]
            pts = _seg_path(J, 6); rad = [max(11.0, 42 * (1 - i / len(pts)) ** 0.7) for i in range(len(pts))]
            parts_.append(_tube('wleg', pts, rad, LEG, col))
            for k in range(6):   # tibia spines
                q = knee.lerp(ank, 0.15 + k * 0.14); d = (ank - knee).normalized()
                sp = _tube('wspine', [q, q + (d * 0.6 + Vector((0, 0, -0.4)) + Vector((sx * 0.3, 0, 0))).normalized() * 55], [5.0, 1.5], LEG, col, seg=5)
                parts_.append(sp)
    # curled antennae (females curl them while they tap the ground)
    for sx in (1, -1):
        b0 = Vector((sx * 70, 1960, 640)); pts = [b0]
        d = Vector((sx * 0.35, 1.0, 0.55)).normalized()
        for i in range(26):
            d = (Matrix.Rotation(math.radians(-6.5 if i > 10 else -2.5), 3, Vector((sx, 0, 0))) @ d).normalized()
            pts.append(pts[-1] + d * 42)
        parts_.append(_tube('want', pts, [11.0 - 4.0 * i / len(pts) for i in range(len(pts))], LEG, col, seg=8))
    bodyparts = [x for x in parts_ if x not in wings]
    wb = _join(bodyparts, name + '_body')
    ww = _join(wings, name + '_wings')
    lo = z_floor - 10
    span = 2100.0; s = length / span
    root = _root(name, col, [wb, ww], s, lo)
    for x in (wb, ww): _link(x, col)
    outline(wb, ink)
    root['w_body'] = wb.name; root['w_wings'] = ww.name; return root

# ------------------------------------------------------------------ beetle (prey)
def beetle(name='beetle', col=None, length=0.13):
    """dull black darkling beetle (procedural: domed elytra, pronotum, head, 6 legs, short antennae). Model units = mm*10."""
    BL = gloss_toon('b_body', '#2b2622', hi='#b8b0a6', hi_k=0.4, cut=0.8, rim='#9fb0d8')
    LG = gloss_toon('b_leg', '#1d1a17', hi='#8c8680', hi_k=0.3, cut=0.8)
    P = []
    el = common.prim('uv_sphere', 'elytra', (0, -14, 16), (15, 26, 11), BL, segments=32, ring_count=16)
    pr = common.prim('uv_sphere', 'pronotum', (0, 15, 15), (12.5, 8.5, 8), BL, segments=28, ring_count=14)
    hd = common.prim('uv_sphere', 'head', (0, 27, 12), (7, 6, 5.5), BL, segments=24, ring_count=12)
    for o in (el, pr, hd): o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); P.append(o)
    for o in (el,):   # flat belly
        for v in o.data.vertices:
            if v.co.z < 11: v.co.z = 11 - (11 - v.co.z) * 0.35
    for i, (y0, ang) in enumerate(((18, 40), (4, -5), (-8, -45))):
        for sx in (1, -1):
            a = math.radians(ang); h = Vector((sx * 6, y0, 8))
            kn = h + Vector((sx * 14, 10 * math.sin(a), 9)); ft = Vector((sx * 30, y0 + 24 * math.sin(a), 0.6))
            P.append(_tube('bleg', _seg_path([h, kn, ft], 5), [1.9 - 0.9 * k / 10 for k in range(11)], LG, col, seg=10))
    for sx in (1, -1):
        b0 = Vector((sx * 4, 31, 14)); P.append(_tube('bant', _seg_path([b0, b0 + Vector((sx * 6, 8, 3)), b0 + Vector((sx * 9, 17, 1))], 4), [1.4] * 9, LG, col, seg=6))
    b = _join(P, name)
    s = length / 60.0
    root = _root(name, col, [b], s, 0.0)
    _link(b, col); outline(b, 0.0016); return root
