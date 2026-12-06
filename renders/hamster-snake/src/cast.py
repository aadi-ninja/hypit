# Hamster vs whip snake cast (2026-12-06). Real scale, metres.
#   hamster(name) -> armature: wild golden hamster (Mesocricetus auratus), ~15 cm. Built at 4x in rig space, ao.scale 0.25.
#       body shape key 'q_pouch' = cheek pouches stuffed full back to the shoulders (set_expression leaves q_ keys alone).
#   snake(name, path) -> (body, curve): large whip snake (Dolichophis jugularis) adult, 2.0 m, glossy black, red-orange lip
#       scales, big eye with a copper ring. Built straight along +x and bent by a Curve modifier, so posing / slithering =
#       editing or sliding along the curve.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (os.path.join(R, 'library'), os.path.join(R, 'library', 'rigs'), os.path.join(R, 'beaver-v3', 'src')):
    if p not in sys.path: sys.path.insert(0, p)
from rigbase import make_rig, set_expression, whisker_mesh, tuft_mesh
from common import toon, outline, prim, srgb

# golden back, white belly, dark collar / cheek flash, pink nose, pink paws, cream muzzle, grey-brown ear back
HPAL = ['#e8873a', '#f7e8d2', '#5a463e', '#e48f93', '#f4b6ab', '#f8ead8', '#6e5850']   # aadi refs 01/02: rich orange, cream chest + muzzle, dark ears

def _bake(o):
    o.data.transform(Matrix.Diagonal((*o.scale, 1.0))); o.scale = (1, 1, 1); return o

def hamster(name='hamster', col=None):
    parts = [('ell', (-0.11, 0, 0.15), (0.155, 0.135, 0.148)),        # round rump (pear body, tall)
             ('ell', (0.02, 0, 0.14), (0.13, 0.125, 0.13)),            # chest
             ('ell', (0.16, 0, 0.175), (0.12, 0.112, 0.11)),           # big head, no visible neck
             ('ell', (0.14, 0, 0.13), (0.08, 0.118, 0.075)),           # cheeks (pouches, empty)
             ('ell', (0.255, 0, 0.15), (0.06, 0.06, 0.054)),           # blunt muzzle
             ('ell', (0.306, 0, 0.158), (0.013, 0.018, 0.013)),        # nose
             ('cap', (-0.29, 0, 0.09), (-0.32, 0, 0.07), 0.016)]       # stub tail
    for s in (-1, 1):
        parts += [('cap', (0.11, 0.065 * s, 0.075), (0.125, 0.066 * s, 0.022), 0.022),   # front legs (short)
                  ('ell', (0.145, 0.066 * s, 0.011), (0.028, 0.02, 0.011)),              # front paws
                  ('ell', (-0.15, 0.105 * s, 0.085), (0.1, 0.05, 0.075)),                # haunches
                  ('ell', (-0.09, 0.11 * s, 0.012), (0.055, 0.026, 0.012))]              # long hind feet
    def zone(x, y, z, nz):
        ay = abs(y)
        if x > 0.312 and 0.148 < z < 0.172 and ay < 0.014: return 3                     # nose
        if z < 0.024: return 4                                                    # paws / feet
        if x > 0.215 and z < 0.145: return 5                                       # cream muzzle and chin
        if x > 0.07 and ay < 0.05 and z < 0.12 and nz < 0.3: return 1            # cream chest / throat stripe (aadi ref 01)
        bl = 0.07 + 0.05 * min(1.0, max(0.0, (x + 0.1) / 0.28)) + 0.006 * math.sin(x * 60.0)    # soft curved belly line, rising to the chest
        if z < bl or (nz < -0.35): return 1                                       # cream belly and lower flanks
        if 0.16 < x < 0.215 and z < 0.135 and ay > 0.04: return 5                # cream lower cheeks round the muzzle
        return 0
    B = [('hips', (-0.26, 0, 0.13), (0.0, 0, 0.13), None), ('chest', (0.0, 0, 0.13), (0.1, 0, 0.14), 'hips'),
         ('head', (0.1, 0, 0.15), (0.31, 0, 0.14), 'chest'), ('jaw', (0.2, 0, 0.11), (0.29, 0, 0.11), 'head'),
         ('tail', (-0.29, 0, 0.09), (-0.31, 0, 0.075), 'hips'), ('tail2', (-0.31, 0, 0.075), (-0.325, 0, 0.068), 'tail')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        yf, yh = 0.066 * s, 0.11 * s
        B += [('fu' + sd, (0.1, yf, 0.1), (0.115, yf, 0.05), 'chest'), ('fl' + sd, (0.115, yf, 0.05), (0.125, yf, 0.015), 'fu' + sd),
              ('fh' + sd, (0.125, yf, 0.015), (0.165, yf, 0.008), 'fl' + sd),
              ('hu' + sd, (-0.15, yh, 0.11), (-0.14, yh, 0.05), 'hips'), ('hl' + sd, (-0.14, yh, 0.05), (-0.13, yh, 0.015), 'hu' + sd),
              ('hf' + sd, (-0.13, yh, 0.015), (-0.04, yh, 0.008), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.125, yf, 0.015), (0.3, yf, 0.06)), ('H' + sd, 'hl' + sd, 2, (-0.13, yh, 0.015), (0.1, yh, 0.06))]
    extra = []
    EB, EI = toon(name + '_earback', HPAL[6]), toon(name + '_earin', '#e9a3a0')
    for s in (-1, 1):   # big round upright ears, tipped slightly out and back
        rot = (s * math.radians(-18), math.radians(-12), s * math.radians(12))
        e = prim('uv_sphere', name + '_ear', (0.125, 0.085 * s, 0.272), (0.05, 0.012, 0.055), EB, rot=rot, segments=32, ring_count=16, col=col); _bake(e)
        outline(e, 0.004); extra.append((e, 'head'))
        i = prim('uv_sphere', name + '_earin', (0.131, 0.0925 * s, 0.274), (0.038, 0.007, 0.043), EI, rot=rot, segments=24, ring_count=12, col=col); _bake(i)
        extra.append((i, 'head'))
        w = whisker_mesh(name + '_whisk', (0.29, 0.037 * s, 0.145), s, 0.1, color='#3a2e28', col=col); extra.append((w, 'head'))
    NO = toon(name + '_nose', '#e17f86')            # modelled nose pad (lesson: vertex zones stair-step on small features)
    n = prim('uv_sphere', name + '_nose', (0.318, 0, 0.163), (0.011, 0.017, 0.011), NO, segments=20, ring_count=12, col=col); outline(n, 0.0015); extra.append((n, 'head'))
    for s_ in (-1, 1):                              # fluffy cheek and flank tufts break the smooth silhouette (aadi ref 01: a fluffy coat)
        extra.append((tuft_mesh(name + '_ctuft', (0.15, 0.112 * s_, 0.12), (-0.3, s_, -0.35), 0.035, 0.009, HPAL[0], n=4, spread=0.8, col=col, ink=0.002, seed=3 + s_), 'head'))
        extra.append((tuft_mesh(name + '_ftuft', (-0.05, 0.125 * s_, 0.085), (-0.4, s_, -0.6), 0.03, 0.009, HPAL[0], n=4, spread=0.8, col=col, ink=0.002, seed=7 + s_), 'chest'))
    TE = toon(name + '_tooth', '#f4e6c4')
    for s in (-1, 1):
        t = prim('cube', name + '_tooth', (0.293, 0.006 * s, 0.11), (0.004, 0.0055, 0.01), TE, col=col); outline(t, 0.0012); extra.append((t, 'head'))
    CL = toon(name + '_claw', '#f7e9e0')
    for s, sd in ((1, 'L'), (-1, 'R')):     # little toes on the front paws (separate toes, PETOPIA rule)
        for k in range(4):
            c = prim('uv_sphere', name + '_toe', (0.168, 0.066 * s + (k - 1.5) * 0.009, 0.008), (0.008, 0.0045, 0.006), CL, segments=10, ring_count=6, col=col)
            outline(c, 0.0012); extra.append((c, 'fh' + sd))
        for k in range(5):
            c = prim('uv_sphere', name + '_htoe', (-0.035, 0.11 * s + (k - 2) * 0.009, 0.008), (0.009, 0.0042, 0.006), CL, segments=10, ring_count=6, col=col)
            outline(c, 0.0012); extra.append((c, 'hf' + sd))
    def pouch(co):          # pouches stuffed full: cheeks swell sideways and back to the shoulders
        for s in (-1, 1):
            c = Vector((0.08, 0.08 * s, 0.13)); d = Vector(((co.x - c.x) / 0.17, (co.y - c.y) / 0.12, (co.z - c.z) / 0.1))
            w = max(0.0, 1 - d.length) ** 1.2
            if w > 0 and co.y * s > 0.0: co.y += s * 0.075 * w; co.z -= 0.015 * w; co.x -= 0.015 * w
        return co
    ao = make_rig(name, parts, zone, HPAL, B, Lg, dict(eye=(0.222, 0.076, 0.205), eye_r=0.026, mouth=(0.29, 0, 0.115), lid_line='#3a2418',
                                                     brow_gain=1.2, brow_thick=0.15, brow_shapes={'calm': (1.4, 0.15, 0.3)}),
                  extra, col=col, res=0.005, body_keys={'q_pouch': pouch},
                  meta=dict(family='rodent', preset='hamster', stride=0.12, lift=0.02, swim_depth=0.1, tail='thin', unit=0.25))
    ao.scale = (0.25,) * 3
    set_expression(ao, 'calm', weight=0.0)
    return ao

def set_pouch(rig, v, frame=None):
    b = bpy.data.objects.get(rig.name + '_body') or [o for o in rig.children if o.name.endswith('_body')][0]
    kb = b.data.shape_keys.key_blocks['q_pouch']; kb.value = v
    if frame is not None: kb.keyframe_insert('value', frame=frame)

# ---------------------------------------------------------------- snake
SPAL = dict(back='#1c1f25', belly='#2c3038', lip='#eee6d6', liplight='#e4dccb', iris='#0d0b0b', ring='#e0802c')   # aadi refs 03-06: cream lip scales with black bars, black eye, thin copper ring
L_SNAKE = 2.0
HI_LO = 1.35

def _radius(t):
    """body radius (m) at distance t from the snout tip"""
    if t < 0.012: return 0.0075 + 0.85 * t                      # rounded, slightly pointed snout
    if t < 0.05: return 0.0177 + (t - 0.012) * 0.135             # head widens to the jaw corners
    if t < 0.09: return 0.0228 - (t - 0.05) * 0.07              # gentle neck (no notch)
    if t < 0.5: return 0.0200 + (t - 0.09) * 0.0185              # body thickens
    if t < 1.35: return 0.0276 - (t - 0.5) * 0.004
    u = (t - 1.35) / (L_SNAKE - 1.35); return max(0.0018, 0.0242 * (1 - u) ** 1.25)   # long thin whip tail

def _snake_mat(name):
    """toon black with a real moving glossy highlight (specular -> cel step), a faint scale lattice and lighter belly plates"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    va = N.new('ShaderNodeVertexColor'); va.layer_name = 'zone'
    d = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); bw = N.new('ShaderNodeRGBToBW')
    L.new(d.outputs[0], s2r.inputs[0]); L.new(s2r.outputs[0], bw.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.83; L.new(bw.outputs[0], st.inputs[0])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    L.new(va.outputs[0], dk.inputs[6]); dk.inputs[7].default_value = (0.55, 0.55, 0.62, 1)
    sh = N.new('ShaderNodeMix'); sh.data_type = 'RGBA'; L.new(st.outputs[0], sh.inputs['Factor']); L.new(dk.outputs[2], sh.inputs[6]); L.new(va.outputs[0], sh.inputs[7])
    # scale lattice (UV: u along the body, v around): diamond rows read as a faint lighter grid
    uv = N.new('ShaderNodeUVMap'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], sx.inputs[0])
    def wave(a, b):
        m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = a; L.new(sx.outputs[0], m1.inputs[0])
        m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY_ADD'; m2.inputs[1].default_value = b; L.new(sx.outputs[1], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[2])
        fr = N.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 0.5; L.new(m2.outputs[0], fr.inputs[0]); return fr.outputs[0]
    p1, p2 = wave(35.0, 17.0), wave(35.0, -17.0)
    def lt(x, v, op='LESS_THAN'):
        n = N.new('ShaderNodeMath'); n.operation = op; n.inputs[1].default_value = v; L.new(x, n.inputs[0]); return n.outputs[0]
    mn = N.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; L.new(p1, mn.inputs[0]); L.new(p2, mn.inputs[1])
    edge = lt(mn.outputs[0], 0.04)                                   # dark seams between scales
    spot = lt(mn.outputs[0], 0.24, 'GREATER_THAN')                   # each scale's raised centre catches the light
    lit = N.new('ShaderNodeMath'); lit.operation = 'MULTIPLY'; L.new(spot, lit.inputs[0]); L.new(st.outputs[0], lit.inputs[1])
    lw = N.new('ShaderNodeMath'); lw.operation = 'MULTIPLY'; lw.inputs[1].default_value = 0.45; L.new(lit.outputs[0], lw.inputs[0])
    sp = N.new('ShaderNodeMix'); sp.data_type = 'RGBA'; L.new(lw.outputs[0], sp.inputs['Factor']); L.new(sh.outputs[2], sp.inputs[6]); sp.inputs[7].default_value = (*srgb('#414a5b'), 1)
    ed = N.new('ShaderNodeMath'); ed.operation = 'MULTIPLY'; ed.inputs[1].default_value = 0.55; L.new(edge, ed.inputs[0])
    lat = N.new('ShaderNodeMix'); lat.data_type = 'RGBA'; L.new(ed.outputs[0], lat.inputs['Factor']); L.new(sp.outputs[2], lat.inputs[6])
    lat.inputs[7].default_value = (*srgb('#08090b'), 1)
    # glossy highlight: the brightest lit band of the diffuse light gets a blue-white sheen (cel step)
    gs = N.new('ShaderNodeMapRange'); gs.inputs['From Min'].default_value = HI_LO; gs.inputs['From Max'].default_value = HI_LO * 1.08; L.new(bw.outputs[0], gs.inputs[0])
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.inputs[1].default_value = 0.75; L.new(gs.outputs[0], gm.inputs[0])
    hi = N.new('ShaderNodeMix'); hi.data_type = 'RGBA'; L.new(gm.outputs[0], hi.inputs['Factor']); L.new(lat.outputs[2], hi.inputs[6])
    hi.inputs[7].default_value = (*srgb('#8ea3c4'), 1)
    L.new(hi.outputs[2], em.inputs[0]); L.new(em.outputs[0], out.inputs[0]); return m

def snake(name='snake', path=None, col=None, sides=28):
    """path: list of (x, y, z) world points the body lies along, head first (>= 2.0 m of path). Returns (body, curve)."""
    col = col or bpy.context.scene.collection
    me = bpy.data.meshes.new(name + '_body'); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    ts = [i * 0.002 for i in range(40)] + [0.08 + i * 0.008 for int_ in [0] for i in range(int((L_SNAKE - 0.08) / 0.008) + 1)]
    rings = []
    for t in ts:
        r = _radius(t); flat = 0.86 if t > 0.04 else 0.78          # snake body is a little flattened; the head more so
        zoff = 0.0
        if t < 0.05: zoff = -0.15 * r * (1 - t / 0.05)              # snout tip sits a bit lower (sloping face)
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides; y = math.cos(a) * r; z = math.sin(a) * r * flat
            if t > 0.06 and z < -0.55 * r * flat: z = -0.55 * r * flat - (z + 0.55 * r * flat) * 0.25   # flat belly (body only; the head stays rounded)
            ring.append(bm.verts.new((t, y, z + zoff + r * flat * 0.8)))
        rings.append(ring)
    tip = bm.verts.new((-0.004, 0, rings[0][0].co.z)); end = bm.verts.new((L_SNAKE + 0.004, 0, rings[-1][0].co.z))
    for i in range(len(rings) - 1):
        for j in range(sides):
            f = bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % sides], rings[i][(j + 1) % sides]))
            for lp, (u, v) in zip(f.loops, ((ts[i], j / sides), (ts[i + 1], j / sides), (ts[i + 1], (j + 1) / sides), (ts[i], (j + 1) / sides))):
                lp[uvl].uv = (u / L_SNAKE * 8, v)
    z0 = rings[0][0].co.z
    for j in range(sides):
        bm.faces.new((tip, rings[0][(j + 1) % sides], rings[0][j])); bm.faces.new((end, rings[-1][j], rings[-1][(j + 1) % sides]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        t = v.co.x; r = _radius(min(max(t, 0), L_SNAKE)); zc = r * 0.86 * 0.8; rel = (v.co.z - zc) / max(r, 1e-4)
        c = SPAL['back']
        if rel < -0.38: c = SPAL['belly']
        if t < 0.052:                                                # red-orange lip scales along the jaw line, dark bars between
            if -0.34 < rel < -0.02 and abs(v.co.y) > 0.5 * r:
                c = SPAL['lip'] if (int(t / 0.0065) % 3) else SPAL['back']
            if rel < -0.34: c = SPAL['liplight'] if t > 0.01 else SPAL['lip']   # pale orange chin / throat (jugularis)
        if 0.052 <= t < 0.16 and rel < -0.3: c = SPAL['lip'] if (int(t / 0.012) % 3) else SPAL['belly']   # pale throat plates, barred, fading into the dark belly
        ca.data[i].color = (*srgb(c), 1)
    body = bpy.data.objects.new(name + '_body', me); col.objects.link(body); me.materials.append(_snake_mat(name + '_skin')); outline(body, 0.0016)
    # eyes: big, round pupil, copper ring (see refs/snake_2): placed on the head sides, high
    ex, ez = 0.019, _radius(0.019) * 0.78 * 0.8 + 0.0062
    parts = []
    IR = toon(name + '_iris', SPAL['iris'], emit=True); RG = toon(name + '_ring', SPAL['ring'], emit=True)
    PU = toon(name + '_pup', '#0b0908', emit=True); HL = toon(name + '_hl', '#ffffff', emit=True)
    for s in (-1, 1):
        yy = s * (_radius(0.019) * 0.7)
        e = prim('uv_sphere', name + '_eye', (ex, yy, ez), (0.0062, 0.0058, 0.0062), IR, segments=20, ring_count=12, col=col); parts.append(e); outline(e, 0.0006)
        rg = prim('torus', name + '_ring', (ex, yy + s * 0.0049, ez), (0.0036, 0.0036, 0.0036), RG, rot=(math.radians(90), 0, 0), major_radius=1.0, minor_radius=0.16, col=col); parts.append(rg)
        p = prim('uv_sphere', name + '_pupil', (ex, yy + s * 0.0052, ez), (0.0033, 0.0012, 0.0033), PU, segments=12, ring_count=8, col=col); parts.append(p)
        h = prim('uv_sphere', name + '_hl', (ex - 0.0018, yy + s * 0.0058, ez + 0.0018), (0.0011, 0.0005, 0.0011), HL, segments=8, ring_count=6, col=col); parts.append(h)
        # mouth line: a thin dark groove from the snout to the jaw corner
        def surf(t, ang):
            r = _radius(t); flat = 0.86 if t > 0.04 else 0.78; zoff = -0.15 * r * (1 - t / 0.05) if t < 0.05 else 0.0
            return Vector((t, s * math.cos(ang) * r * 1.03, math.sin(ang) * r * flat * 1.03 + zoff + r * flat * 0.8))
        mpts = [surf(0.003 + k * 0.0047, math.radians(-20 + 6 * k / 10)) for k in range(11)]
        mm = bpy.data.meshes.new(name + '_mouth'); mm.from_pydata([tuple(p) for p in mpts], [(k, k + 1) for k in range(10)], []); mm.update()
        mo = bpy.data.objects.new(name + '_mouth', mm); col.objects.link(mo); parts.append(mo)
        sk = mo.modifiers.new('skin', 'SKIN')
        for v in mo.data.skin_vertices[0].data: v.radius = (0.0006, 0.0006)
        mo.data.materials.append(toon(name + '_mouthc', '#0d0c0e', emit=True))
    # tongue (hidden by default; forked, dark with a reddish base) for the flick beats
    tg = bpy.data.meshes.new(name + '_tongue'); tp = [(0.0, 0, 0), (0.012, 0, 0), (0.024, 0, 0), (0.034, 0.004, 0), (0.034, -0.004, 0)]
    tg.from_pydata([(-x - 0.002, y, z0 - 0.004) for x, y, z in tp], [(0, 1), (1, 2), (2, 3), (2, 4)], []); tg.update()
    to = bpy.data.objects.new(name + '_tongue', tg); col.objects.link(to); parts.append(to)
    sk = to.modifiers.new('skin', 'SKIN')
    for k, v in enumerate(to.data.skin_vertices[0].data): v.radius = ((0.0012, 0.0008) if k < 3 else (0.0005, 0.0004))
    to.data.materials.append(toon(name + '_tonguec', '#4a2a4e'))   # dark purple-black (aadi ref 03); to.hide_render = True
    # bend along the path: the snout is at x=0 and the body runs along +x, so x maps to distance from the curve START (= head)
    cu = bpy.data.curves.new(name + '_path', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS')
    P = [Vector(p) for p in (path or [(k * 0.25, 0, 0) for k in range(10)])]
    sp.points.add(len(P) - 1)
    for pt, p in zip(sp.points, P): pt.co = (*p, 1)
    sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 24
    co = bpy.data.objects.new(name + '_path', cu); col.objects.link(co)
    for o in [body] + parts:
        m2 = o.modifiers.new('path', 'CURVE'); m2.object = co; m2.deform_axis = 'POS_X'
        o.modifiers.move(len(o.modifiers) - 1, 0)
    body['parts'] = [o.name for o in parts]
    body['kind'] = 'char'; return body, co

def snake_path(pts, n_out=None):
    return [Vector(p) for p in pts]
