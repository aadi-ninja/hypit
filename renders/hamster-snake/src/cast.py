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

DZ = 0.05      # animatic v3 (aadi: "the legs are not visible at all... its stomach is walking"): body raised on longer legs (rig units)
def hamster(name='hamster', col=None):
    D = DZ
    parts = [('ell', (-0.11, 0, 0.15 + D), (0.155, 0.135, 0.14)),    # round rump (pear body, tall)
             ('ell', (0.02, 0, 0.14 + D), (0.13, 0.125, 0.122)),            # chest
             ('ell', (0.16, 0, 0.175 + D), (0.12, 0.112, 0.11)),           # big head, no visible neck
             ('ell', (0.14, 0, 0.13 + D), (0.08, 0.118, 0.075)),           # cheeks (pouches, empty)
             ('ell', (0.255, 0, 0.15 + D), (0.06, 0.06, 0.054)),           # blunt muzzle
             ('ell', (0.306, 0, 0.158 + D), (0.013, 0.018, 0.013)),        # nose
             ('cap', (-0.29, 0, 0.09 + D), (-0.32, 0, 0.07 + D), 0.016)]       # stub tail
    for s in (-1, 1):
        parts += [('cap', (0.105, 0.066 * s, 0.1 + D), (0.125, 0.066 * s, 0.02), 0.024),   # front legs (visible below the chest)
                  ('ell', (0.145, 0.066 * s, 0.011), (0.03, 0.021, 0.011)),              # front paws
                  ('ell', (-0.15, 0.105 * s, 0.085 + D), (0.1, 0.05, 0.075)),                # haunches
                  ('cap', (-0.145, 0.108 * s, 0.07 + D), (-0.125, 0.11 * s, 0.02), 0.026),   # hind legs (visible below the haunch)
                  ('ell', (-0.09, 0.11 * s, 0.012), (0.055, 0.026, 0.012))]              # long hind feet
    def zone(x, y, z, nz):
        ay = abs(y)
        if x > 0.312 and 0.148 + D < z < 0.172 + D and ay < 0.014: return 3                     # nose
        if z < 0.024: return 4                                                    # paws / feet
        if x > 0.215 and z < 0.145 + D: return 5                                       # cream muzzle and chin
        if x > 0.07 and ay < 0.05 and 0.05 < z < 0.12 + D and nz < 0.3: return 1            # cream chest / throat stripe (aadi ref 01)
        bl = D + 0.07 + 0.05 * min(1.0, max(0.0, (x + 0.1) / 0.28)) + 0.006 * math.sin(x * 60.0)    # soft curved belly line, rising to the chest
        if z < bl or (nz < -0.35): return 1                                       # cream belly and lower flanks
        if 0.16 < x < 0.215 and D + 0.05 < z < 0.135 + D and ay > 0.04: return 5                # cream lower cheeks round the muzzle
        return 0
    B = [('hips', (-0.26, 0, 0.13 + D), (0.0, 0, 0.13 + D), None), ('chest', (0.0, 0, 0.13 + D), (0.1, 0, 0.14 + D), 'hips'),
         ('head', (0.1, 0, 0.15 + D), (0.31, 0, 0.14 + D), 'chest'), ('jaw', (0.2, 0, 0.11 + D), (0.29, 0, 0.11 + D), 'head'),
         ('tail', (-0.29, 0, 0.09 + D), (-0.31, 0, 0.075 + D), 'hips'), ('tail2', (-0.31, 0, 0.075 + D), (-0.325, 0, 0.068 + D), 'tail')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        yf, yh = 0.066 * s, 0.11 * s
        B += [('fu' + sd, (0.1, yf, 0.1 + D), (0.112, yf, 0.06), 'chest'), ('fl' + sd, (0.112, yf, 0.06), (0.125, yf, 0.015), 'fu' + sd),
              ('fh' + sd, (0.125, yf, 0.015), (0.165, yf, 0.008), 'fl' + sd),
              ('hu' + sd, (-0.15, yh, 0.11 + D), (-0.14, yh, 0.06), 'hips'), ('hl' + sd, (-0.14, yh, 0.06), (-0.13, yh, 0.015), 'hu' + sd),
              ('hf' + sd, (-0.13, yh, 0.015), (-0.04, yh, 0.008), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.125, yf, 0.015), (0.3, yf, 0.06)), ('H' + sd, 'hl' + sd, 2, (-0.13, yh, 0.015), (0.1, yh, 0.06))]
    extra = []
    EB, EI = toon(name + '_earback', HPAL[6]), toon(name + '_earin', '#e9a3a0')
    for s in (-1, 1):   # big round upright ears, tipped slightly out and back
        rot = (s * math.radians(-18), math.radians(-12), s * math.radians(12))
        e = prim('uv_sphere', name + '_ear', (0.125, 0.085 * s, 0.272 + D), (0.05, 0.012, 0.055), EB, rot=rot, segments=32, ring_count=16, col=col); _bake(e)
        outline(e, 0.004); extra.append((e, 'head'))
        i = prim('uv_sphere', name + '_earin', (0.131, 0.0925 * s, 0.274 + D), (0.038, 0.007, 0.043), EI, rot=rot, segments=24, ring_count=12, col=col); _bake(i)
        extra.append((i, 'head'))
        w = whisker_mesh(name + '_whisk', (0.29, 0.037 * s, 0.145 + D), s, 0.1, color='#3a2e28', col=col); extra.append((w, 'head'))
    NO = toon(name + '_nose', '#e17f86')            # modelled nose pad (lesson: vertex zones stair-step on small features)
    n = prim('uv_sphere', name + '_nose', (0.318, 0, 0.163 + D), (0.011, 0.017, 0.011), NO, segments=20, ring_count=12, col=col); outline(n, 0.0015); extra.append((n, 'head'))
    for s_ in (-1, 1):                              # fluffy cheek and flank tufts break the smooth silhouette (aadi ref 01: a fluffy coat)
        extra.append((tuft_mesh(name + '_ctuft', (0.15, 0.112 * s_, 0.12 + D), (-0.3, s_, -0.35), 0.035, 0.009, HPAL[0], n=4, spread=0.8, col=col, ink=0.002, seed=3 + s_), 'head'))
        extra.append((tuft_mesh(name + '_ftuft', (-0.05, 0.125 * s_, 0.085 + D), (-0.4, s_, -0.6), 0.03, 0.009, HPAL[0], n=4, spread=0.8, col=col, ink=0.002, seed=7 + s_), 'chest'))
    extra += _mouth_parts(name, parts, col)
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
            # animatic v2 (aadi: "not realistic"): full pouches make the face much wider from just behind the mouth corner all
            # the way back along the neck to the shoulders, so the x-ray sacs sit inside this bulge instead of inside her body
            # v3 (aadi: "the build of the pouch is very ass"): one big smooth round bag per side, from the mouth corner back to the
            # shoulder, no x-ray. Full = the face is about twice as wide and the bulge runs back past the ear to the front leg.
            A_ = Vector((0.2, 0.075 * s, 0.11 + D)); B_ = Vector((0.0, 0.09 * s, 0.12 + D)); ab = B_ - A_
            u = max(0.0, min(1.0, (co - A_).dot(ab) / ab.length_squared)); q = A_ + ab * u; r = co - q
            dist = r.length; w = max(0.0, 1 - (dist / 0.14) ** 2) ** 2 * (0.8 + 0.2 * math.sin(math.pi * min(1.0, u * 1.2)))
            w *= max(0.0, min(1.0, (0.2 + D - co.z) / 0.05)) * min(1.0, abs(co.y) / 0.07)   # under the eyes and ears; no crease under the chin
            if w > 0 and co.y * s > 0.0 and dist > 1e-5:
                n = r / dist; n = Vector((n.x * 0.5, n.y * 2.2, min(n.z, 0.15) * 0.8)); n.normalize(); co += n * 0.07 * w
        return co
    ao = make_rig(name, parts, zone, HPAL, B, Lg, dict(eye=(0.222, 0.076, 0.205 + D), eye_r=0.026, mouth=(0.29, 0, 0.115 + D), lid_line='#3a2418',
                                                     brow_gain=1.2, brow_thick=0.15, brow_shapes={'calm': (1.4, 0.15, 0.3), 'happy': (1.6, 0.1, 0.6)},
                                                     lid_shapes={'happy': (0.55, 0.62, 0.0), 'scared': (0.2, 0.15, -0.3)}),
                  extra, col=col, res=0.005, body_keys={'q_pouch': pouch},
                  meta=dict(family='rodent', preset='hamster', stride=0.12, lift=0.02, swim_depth=0.1, tail='thin', unit=0.25))
    ao.scale = (0.25,) * 3
    set_expression(ao, 'calm', weight=0.0)
    return ao


# ---------------------------------------------------------------- hamster mouth (aadi ref 01: open smile, two incisors)
MOUTH_C = (0.0, 0.131 + 0.05)          # (y, z) of the mouth line centre on the muzzle front, rig space (4x)
def _mouth_parts(name, parts, col):
    """modelled mouth on the muzzle surface, with expression shape keys (set_expression drives them):
    a dark ink smile line + philtrum (always), an open maroon mouth with pink tongue (happy wide open, scared small 'o'),
    two cream incisors under the lip line. Every vertex is projected onto the real body surface (ray from the front)."""
    from rigbase import blob_mesh, EXPRESSIONS
    col = col or bpy.context.scene.collection
    tmp = blob_mesh(name + '_tmpsurf', parts, 0.005, col); bpy.context.view_layer.update()
    def surf(y, z, off):
        hit, loc, nrm, _ = tmp.ray_cast(Vector((0.6, y, z)), Vector((-1, 0, 0)))
        if not hit: return Vector((0.29, y, z))
        return loc + nrm * off
    y0, z0 = MOUTH_C; N = 28
    def outline_pts(kind, hw, hd, dz=0.0):
        P = []
        for i in range(N):
            a = 2 * math.pi * i / N
            if kind == 'D':                        # straight-ish top edge (the smile line), round bottom
                yy = math.cos(a) * hw; zz = (math.sin(a) * hd if math.sin(a) < 0 else math.sin(a) * hd * 0.12) + 0.0035 * (abs(math.cos(a))) ** 2
            else:
                yy = math.cos(a) * hw; zz = math.sin(a) * hd
            P.append((y0 + yy, z0 + dz + zz))
        return P
    def patch(pname, mat, shapes, off, ink=0.0):
        """shapes: expression -> (kind, hw, hd, dz, off_override). basis = 'calm'."""
        def verts(sh):
            kind, hw, hd, dz, o2 = sh; pts = outline_pts(kind, hw, hd, dz); cy = sum(p[0] for p in pts) / N; cz = sum(p[1] for p in pts) / N
            return [surf(cy, cz, o2)] + [surf(y, z, o2) for y, z in pts]
        me = bpy.data.meshes.new(pname); me.from_pydata([tuple(v) for v in verts(shapes['calm'])], [], [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)]); me.update()
        ob = bpy.data.objects.new(pname, me); col.objects.link(ob); me.materials.append(mat)
        ob.shape_key_add(name='calm')
        for ex in EXPRESSIONS[1:]:
            sk = ob.shape_key_add(name=ex, from_mix=False)
            for v, p in zip(sk.data, verts(shapes.get(ex, shapes['calm']))): v.co = p
        if ink: outline(ob, ink)
        return ob
    HID = ('E', 0.004, 0.0006, 0.0, -0.004)                               # hidden inside the muzzle
    hole = patch(name + '_mouthhole', toon(name + '_mouthin', '#5b1e2a', emit=True),
                 dict(calm=HID, determined=HID, sleepy=HID, happy=('D', 0.025, 0.027, 0.0, 0.0016), scared=('E', 0.0075, 0.009, -0.009, 0.0016)), 0.0016, ink=0.0012)
    tongue = patch(name + '_tongue', toon(name + '_tonguec', '#e9798c'),
                   dict(calm=HID, determined=HID, sleepy=HID, happy=('E', 0.014, 0.0085, -0.018, 0.0024), scared=('E', 0.004, 0.003, -0.014, 0.0024)), 0.0024)
    out = [(hole, 'head'), (tongue, 'head')]
    # ink smile line + philtrum (a thin tube on the surface)
    pts = [surf(0.0, z0 + 0.016, 0.0012), surf(0.0, z0 + 0.004, 0.0012)]
    lm = [surf(y0 + u * 0.02, z0 + 0.0035 * (u * u) + 0.0025 * (1 - abs(u)) , 0.0012) for u in [k / 6 - 1 for k in range(13)]]
    me = bpy.data.meshes.new(name + '_mouthline'); V = [tuple(p) for p in pts + lm]
    E = [(0, 1)] + [(2 + k, 3 + k) for k in range(12)]; me.from_pydata(V, E, []); me.update()
    ml = bpy.data.objects.new(name + '_mouthline', me); col.objects.link(ml); sk = ml.modifiers.new('skin', 'SKIN')
    for v in ml.data.skin_vertices[0].data: v.radius = (0.0016, 0.0016)
    ml.modifiers.new('sub', 'SUBSURF').levels = 1
    me.materials.append(toon(name + '_mouthlinec', '#3a2418', emit=True)); out.append((ml, 'head'))
    # incisors: two rounded cream teeth just under the lip line (longer when the mouth is open)
    TE = toon(name + '_tooth', '#f7ecd2')
    for s in (-1, 1):
        tshape = lambda L: ('E', 0.0043, L, 0.0, 0.0028)
        def tooth_pts(L, dz):
            return ('E', 0.0042, L, dz, 0.0028)
        o = patch(name + '_tooth', TE, dict(calm=('E', 0.0042, 0.0045, -0.003, 0.0026), happy=('E', 0.0052, 0.0075, -0.0062, 0.003),
                                            scared=('E', 0.0042, 0.006, -0.0045, 0.003), determined=('E', 0.0042, 0.0045, -0.003, 0.0026),
                                            sleepy=('E', 0.0042, 0.0045, -0.003, 0.0026)), 0.0026, ink=0.0009)
        me = o.data
        for kb in me.shape_keys.key_blocks:     # shift each tooth sideways (built at the centre)
            for v in kb.data: v.co.y += s * 0.0047
        for v in me.vertices: v.co.y += s * 0.0047
        out.append((o, 'head'))
    bpy.data.objects.remove(tmp)
    return out

def set_pouch(rig, v, frame=None):
    b = bpy.data.objects.get(rig.name + '_body') or [o for o in rig.children if o.name.endswith('_body')][0]
    kb = b.data.shape_keys.key_blocks['q_pouch']; kb.value = v
    if frame is not None: kb.keyframe_insert('value', frame=frame)

# ---------------------------------------------------------------- snake
SPAL = dict(back='#1c1f25', belly='#2c3038', lip='#eee6d6', liplight='#e4dccb', iris='#0d0b0b', ring='#a8602a')   # aadi refs 03-06: cream lip scales with black bars, black eye, thin copper ring
L_SNAKE = 2.0
HI_LO = 1.35

def _radius(t):
    """body radius (m) at distance t from the snout tip (body only; the head shape is in _head_ring)"""
    if t < 0.5: return 0.0200 + (t - 0.09) * 0.0185              # body thickens
    if t < 1.35: return 0.0276 - (t - 0.5) * 0.004
    u = (t - 1.35) / (L_SNAKE - 1.35); return max(0.0018, 0.0242 * (1 - u) ** 1.25)   # long thin whip tail

# head (key frames fix, 2026-12-06): a real colubrid head instead of a tube with a blob nose. Long oval head a little wider
# than the neck, rounded snout seen from above, flat crown, sloping face, deep jaw at the corners, slight neck behind.
#           t      half-width  half-height
_HEAD = [(0.000, 0.0000, 0.0000), (0.0015, 0.0040, 0.0030), (0.004, 0.0066, 0.0049), (0.008, 0.0090, 0.0064),
         (0.014, 0.0116, 0.0080), (0.022, 0.0146, 0.0098), (0.030, 0.0172, 0.0113), (0.038, 0.0192, 0.0126),
         (0.046, 0.0203, 0.0136), (0.054, 0.0198, 0.0142), (0.064, 0.0184, 0.0146), (0.076, 0.0186, 0.0156),
         (0.090, 0.0200, 0.0172), (0.100, 0.02019, 0.01736)]
HEAD_T = 0.1
def _interp(t, i):
    for (t0, *a), (t1, *b) in zip(_HEAD, _HEAD[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u) * 0.5 + u * 0.5
            return a[i] + (b[i] - a[i]) * u
    return _HEAD[-1][i + 1]
def _wh(t):
    """(half-width, half-height, centre z) of the body ring at t"""
    if t < HEAD_T: w, h = _interp(t, 0), _interp(t, 1)
    else: r = _radius(t); w, h = r, r * 0.86
    zc = max(h, 0.0) * 0.93                                       # belly rests on the ground
    if t < 0.03: zc += (0.03 - t) * 0.06                          # snout tip lifted a little (it doesn't plough the ground)
    return w, h, zc
EYE_T = 0.024
MOUTH_T1 = 0.05
def _mouth_rel(t):
    """mouth line height, in half-heights relative to the ring centre: low on the face, rising a little at the jaw corner"""
    u = t / MOUTH_T1; return -0.38 - 0.04 * max(0.0, u - 0.7) / 0.3      # animatic: corner turns slightly DOWN (the old upturn read as a grin)
def _mouth_ang(t, s):
    w, h, zc = _wh(t); z = _mouth_rel(t)
    a = math.asin(max(-1.0, min(1.0, z)))                          # approximate: the superellipse puts this close enough, then nudged out
    return -a * -1 if s > 0 and False else (a if s > 0 else math.pi - a)
def _ring_pt(t, a):
    """point on the body surface at distance t, angle a (0 = right side, pi/2 = top)"""
    w, h, zc = _wh(t); ca, sa = math.cos(a), math.sin(a)
    if t < HEAD_T:                                                # head: soft superellipse (flat crown, deep straight sides)
        e = 2.6 * (1 - t / HEAD_T) + 2.0 * (t / HEAD_T)
        y = math.copysign(abs(ca) ** (2 / e), ca) * w; z = math.copysign(abs(sa) ** (2 / e), sa) * h
        if sa < 0: z *= 0.92                                      # flat chin
        # brow ridge (supraocular scale) over each eye: a small shelf that makes the face read as a snake, not a worm
        d = (t - EYE_T) / 0.009; bump = math.exp(-d * d) * max(0.0, math.sin(a * 1.0 + 0.0) if sa > 0 else 0.0) * max(0.0, abs(ca) - 0.35)
        y += math.copysign(0.0011 * bump, ca); z += 0.0011 * bump
    else:
        y, z = ca * w, sa * h
        if sa < 0 and z < -0.55 * h: z = -0.55 * h - (z + 0.55 * h) * 0.25   # flat belly
    return Vector((t, y, z + zc))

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
    hm = lt(sx.outputs[0], 0.42, 'GREATER_THAN')                     # no body lattice on the head (big smooth head plates)
    e0 = lt(mn.outputs[0], 0.035); s0 = lt(mn.outputs[0], 0.24, 'GREATER_THAN')
    em_ = N.new('ShaderNodeMath'); em_.operation = 'MULTIPLY'; L.new(e0, em_.inputs[0]); L.new(hm, em_.inputs[1]); edge = em_.outputs[0]   # dark seams between scales
    sm_ = N.new('ShaderNodeMath'); sm_.operation = 'MULTIPLY'; L.new(s0, sm_.inputs[0]); L.new(hm, sm_.inputs[1]); spot = sm_.outputs[0]  # scale centres catch the light (in the gloss band only)
    lit = N.new('ShaderNodeMath'); lit.operation = 'MULTIPLY'; L.new(spot, lit.inputs[0]); L.new(st.outputs[0], lit.inputs[1])
    lw = N.new('ShaderNodeMath'); lw.operation = 'MULTIPLY'; lw.inputs[1].default_value = 0.45; L.new(lit.outputs[0], lw.inputs[0])
    sp = N.new('ShaderNodeMix'); sp.data_type = 'RGBA'; L.new(lw.outputs[0], sp.inputs['Factor']); L.new(sh.outputs[2], sp.inputs[6]); sp.inputs[7].default_value = (*srgb('#414a5b'), 1)
    ed = N.new('ShaderNodeMath'); ed.operation = 'MULTIPLY'; ed.inputs[1].default_value = 0.3; L.new(edge, ed.inputs[0])
    lat = N.new('ShaderNodeMix'); lat.data_type = 'RGBA'; L.new(ed.outputs[0], lat.inputs['Factor']); L.new(sp.outputs[2], lat.inputs[6])
    lat.inputs[7].default_value = (*srgb('#08090b'), 1)
    # glossy highlight: the brightest lit band of the diffuse light gets a blue-white sheen (cel step)
    gs = N.new('ShaderNodeMapRange'); gs.inputs['From Min'].default_value = HI_LO; gs.inputs['From Max'].default_value = HI_LO * 1.08; L.new(bw.outputs[0], gs.inputs[0])
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.inputs[1].default_value = 0.75; L.new(gs.outputs[0], gm.inputs[0])
    hi = N.new('ShaderNodeMix'); hi.data_type = 'RGBA'; L.new(gm.outputs[0], hi.inputs['Factor']); L.new(lat.outputs[2], hi.inputs[6])
    hi.inputs[7].default_value = (*srgb('#8ea3c4'), 1)
    L.new(hi.outputs[2], em.inputs[0]); L.new(em.outputs[0], out.inputs[0]); return m

def snake(name='snake', path=None, col=None, sides=28, twist='Z_UP'):
    """path: list of (x, y, z) world points the body lies along, head first (>= 2.0 m of path). Returns (body, curve)."""
    col = col or bpy.context.scene.collection
    me = bpy.data.meshes.new(name + '_body'); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    ts = [0.0005 + i * 0.0015 for i in range(67)] + [0.1 + i * 0.008 for i in range(int((L_SNAKE - 0.1) / 0.008) + 1)]
    rings = []
    for t in ts:
        rings.append([bm.verts.new(_ring_pt(t, 2 * math.pi * j / sides)) for j in range(sides)])
    tip = bm.verts.new(_ring_pt(0.0, 0.0) * 0 + Vector((-0.0004, 0, _wh(0.0005)[2]))); end = bm.verts.new((L_SNAKE + 0.004, 0, rings[-1][0].co.z))
    for i in range(len(rings) - 1):
        for j in range(sides):
            f = bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % sides], rings[i][(j + 1) % sides]))
            for lp, (u, v) in zip(f.loops, ((ts[i], j / sides), (ts[i + 1], j / sides), (ts[i + 1], (j + 1) / sides), (ts[i], (j + 1) / sides))):
                lp[uvl].uv = (u / L_SNAKE * 8, v)
    z0 = _wh(0.0005)[2]
    for j in range(sides):
        bm.faces.new((tip, rings[0][(j + 1) % sides], rings[0][j])); bm.faces.new((end, rings[-1][j], rings[-1][(j + 1) % sides]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        t = min(max(v.co.x, 0.0), L_SNAKE); w, h, zc = _wh(t); rel = (v.co.z - zc) / max(h, 1e-4); side = abs(v.co.y) / max(w, 1e-4)
        c = SPAL['back']
        if t >= HEAD_T or True:
            if rel < -0.45 and t > 0.07: c = SPAL['belly']
        if t < MOUTH_T1 + 0.004:
            ml = _mouth_rel(t)                                       # mouth line height (rel units) at t
            bar = ((t + 0.0015) % 0.0075) < 0.0013                      # thin black seam at the back of each lip scale (ref 04)
            if rel < ml + 0.2 and side > 0.6 and t > 0.003:        # narrow cream upper-lip band above the mouth line
                c = SPAL['back'] if bar else SPAL['lip']
            if rel < ml: c = SPAL['lip']                                # lower lip + chin plain cream
        elif t < 0.16 and rel < -0.35: c = SPAL['lip'] if (int(t / 0.012) % 3) else SPAL['belly']   # pale throat plates, barred, fading into the dark belly
        ca.data[i].color = (*srgb(c), 1)
    body = bpy.data.objects.new(name + '_body', me); col.objects.link(body); me.materials.append(_snake_mat(name + '_skin')); outline(body, 0.0016)
    # eyes (refs 04/snake_2): big black eye with a thin copper ring, set INTO the head side under the brow ridge (only a dome shows)
    parts = []
    IR = toon(name + '_iris', SPAL['iris'], emit=True); RG = toon(name + '_ring', SPAL['ring'], emit=True)
    HL = toon(name + '_hl', '#ffffff', emit=True); MC = toon(name + '_mouthc', '#0d0c0e', emit=True)
    er = 0.0044
    for s in (-1, 1):
        a_eye = math.radians(32) if s > 0 else math.pi - math.radians(32)
        p = _ring_pt(EYE_T, a_eye); nrm = Vector((0, p.y, (p.z - _wh(EYE_T)[2]) * 0.6)).normalized()
        c = p - nrm * er * 0.82
        e = prim('uv_sphere', name + '_eye', tuple(c), (er, er, er), IR, segments=24, ring_count=14, col=col); parts.append(e); outline(e, 0.0005)
        rot = nrm.to_track_quat('Z', 'X').to_euler()
        rg = prim('torus', name + '_ring', tuple(c + nrm * er * 0.8), (er * 0.6,) * 3, RG, rot=tuple(rot), major_radius=1.0, minor_radius=0.07, major_segments=32, minor_segments=6, col=col); parts.append(rg)
        h = prim('uv_sphere', name + '_hl', tuple(c + nrm * er * 0.92 + Vector((-0.0012, 0, 0.0016))), (0.0009, 0.0009, 0.0009), HL, segments=8, ring_count=6, col=col); parts.append(h)
        # mouth line: from the snout tip back to the jaw corner below the eye's rear, curving up slightly at the end (resting snake 'smile')
        mpts = [_ring_pt(t, _mouth_ang(t, s)) for t in [0.002 + k * (MOUTH_T1 - 0.002) / 14 for k in range(15)]]
        mpts = [q + Vector((0, math.copysign(0.0005, q.y), 0)) for q in mpts]
        mm = bpy.data.meshes.new(name + '_mouth'); mm.from_pydata([tuple(q) for q in mpts], [(k, k + 1) for k in range(14)], []); mm.update()
        mo = bpy.data.objects.new(name + '_mouth', mm); col.objects.link(mo); parts.append(mo)
        mo.modifiers.new('skin', 'SKIN')
        for v in mo.data.skin_vertices[0].data: v.radius = (0.00055, 0.00055)
        mo.data.materials.append(MC)
        # nostril: a small dark dot near the snout tip
        npnt = _ring_pt(0.0045, math.radians(25) if s > 0 else math.pi - math.radians(25))
        n_ = prim('uv_sphere', name + '_nostril', tuple(npnt), (0.0009, 0.0007, 0.0007), MC, segments=8, ring_count=6, col=col); parts.append(n_)
    # tongue (hidden by default; forked, dark with a reddish base) for the flick beats
    tg = bpy.data.meshes.new(name + '_tongue'); tp = [(0.0, 0, 0), (0.012, 0, 0), (0.024, 0, 0), (0.034, 0.004, 0), (0.034, -0.004, 0)]
    tg.from_pydata([(-x - 0.002, y, z0 - 0.004) for x, y, z in tp], [(0, 1), (1, 2), (2, 3), (2, 4)], []); tg.update()
    to = bpy.data.objects.new(name + '_tongue', tg); col.objects.link(to); parts.append(to)
    sk = to.modifiers.new('skin', 'SKIN')
    for k, v in enumerate(to.data.skin_vertices[0].data): v.radius = ((0.0012, 0.0008) if k < 3 else (0.0005, 0.0004))
    to.data.materials.append(toon(name + '_tonguec', '#4a2a4e'))   # dark purple-black (aadi ref 03); to.hide_render = True
    # v3 (aadi: "that snake's eye is popping out... levitating in the air"): eyes, rings, highlights, nostrils and mouth lines are
    # merged INTO the body mesh, so the curve bends them with exactly the same vertices as the head (no separate objects to drift)
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(me)
    keep = []
    for o in parts:
        if o is to: keep.append(o); continue
        mnames = [x.name for x in me.materials]
        for mt in o.data.materials:
            if mt.name not in mnames: me.materials.append(mt); mnames.append(mt.name)
        mi0 = mnames.index(o.data.materials[0].name) if o.data.materials else 0
        Mb = o.matrix_basis.copy()
        if o.name.startswith(name + '_mouth'):                   # skin line -> a thin tube built by hand (no depsgraph)
            P = [Mb @ v.co for v in o.data.vertices]; rr = 0.00055; prev = None
            for i, c in enumerate(P):
                t_ = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u_ = t_.cross(Vector((0, 0, 1)))
                u_ = u_.normalized() if u_.length > 1e-6 else Vector((0, 1, 0)); w_ = t_.cross(u_)
                ring = [bm.verts.new(c + (u_ * math.cos(a) + w_ * math.sin(a)) * rr) for a in [k * math.pi / 3 for k in range(6)]]
                if prev:
                    for k in range(6):
                        f_ = bm.faces.new((prev[k], prev[(k + 1) % 6], ring[(k + 1) % 6], ring[k])); f_.material_index = mi0
                prev = ring
        else:
            vs = [bm.verts.new(Mb @ v.co) for v in o.data.vertices]
            for pl in o.data.polygons:
                try: fc = bm.faces.new([vs[i] for i in pl.vertices]); fc.material_index = mi0; fc.smooth = True
                except ValueError: pass
        bpy.data.objects.remove(o)
    bm.to_mesh(me); bm.free(); parts = keep
    # bend along the path: the snout is at x=0 and the body runs along +x, so x maps to distance from the curve START (= head)
    cu = bpy.data.curves.new(name + '_path', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS')
    P = [Vector(p) for p in (path or [(k * 0.25, 0, 0) for k in range(10)])]
    sp.points.add(len(P) - 1)
    for pt, p in zip(sp.points, P): pt.co = (*p, 1)
    sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 24; cu.twist_mode = twist   # Z_UP: the belly stays down on the ground (no twisted ribbon)
    co = bpy.data.objects.new(name + '_path', cu); col.objects.link(co)
    for o in [body] + parts:
        m2 = o.modifiers.new('path', 'CURVE'); m2.object = co; m2.deform_axis = 'POS_X'
        o.modifiers.move(len(o.modifiers) - 1, 0)
    body['parts'] = [o.name for o in parts]
    body['kind'] = 'char'; return body, co

def snake_path(pts, n_out=None):
    return [Vector(p) for p in pts]
