# Trapdoor spider animatic v2 cast (aadi v1 notes): procedural, fully connected characters with IK legs that plant their feet.
#  spider():  glossy black carapace + eye mound + chelicerae/fangs + palps, round velvety brown abdomen joined by a pedicel,
#             8 legs of 3 segments (femur / tibia / metatarsus+tarsus) with pale joint knobs and bristles (aadi ref 01-03).
#  beetle():  metallic emerald ground beetle: domed wing cases with a seam, pronotum, head, mandibles, beaded antennae,
#             6 short bronze legs (reads as a beetle, never as a spider).
#  grub():    segmented wasp grub that wriggles (peristaltic wave) with a brown head capsule.
#  egg_sac(): see-through silk sac (ghost shell + thread mesh) with curled spiderlings inside.
# Pose each frame with pose_legs(): feet come from gait_feet() (stateless: plants are body poses sampled at step times).
# Scale: 1 unit = 10 cm. Body frame: front +y, up +z, feet on z 0.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion
from tdchars import gloss_toon, _tube, _seg_path, _join
from lib3 import outline, toon, srgb
import common

def _sc(): return bpy.context.scene.collection
def V(*a): return Vector(a)
def frame(a, b, up):
    """matrix with local +Y from a to b, local Z toward up, origin at a"""
    y = (b - a); y = y.normalized() if y.length > 1e-9 else Vector((0, 1, 0))
    x = y.cross(up)
    if x.length < 1e-6: x = y.cross(Vector((0.31, 0.17, 0.93)))
    x.normalize(); z = x.cross(y).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = a; return m
def _ell(name, c, r, mat, rot=(0, 0, 0), seg=28, ring=14):
    o = common.prim('uv_sphere', name, c, r, mat, rot=rot, segments=seg, ring_count=ring)
    o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); return o
def _seg_mesh(name, L, r0, r1, mat, knob=0.0, knob_mat=None, hairs=0, hair_len=0.0, seed=0):
    """leg segment along +Y from 0 to L (tapered), optional joint knob at the far end and bristles"""
    pts = [V(0, L * k / 8, 0) for k in range(9)]
    parts = [_tube(name, pts, [r0 + (r1 - r0) * k / 8 for k in range(9)], mat, None, seg=12)]
    if knob > 0:
        parts.append(_ell(name + '_k', (0, L, 0), (knob, knob, knob), knob_mat or mat, seg=16, ring=8))
    o = _join(parts, name) if len(parts) > 1 else parts[0]
    hp = []
    rr = random.Random(seed)
    for i in range(hairs):
        y = L * (0.15 + 0.75 * i / max(1, hairs - 1)); a = (i * 2.4 + rr.uniform(-0.4, 0.4))
        r = r0 + (r1 - r0) * y / L
        base = V(math.cos(a) * r * 0.8, y, math.sin(a) * r * 0.8 + r * 0.2)
        d = (V(math.cos(a), 0.9, math.sin(a) + 0.6)).normalized()
        hp.append(_tube(name + '_h', [base, base + d * hair_len], [r * 0.14, r * 0.03], mat, None, seg=4))
    if hp:   # bristles: no ink hull (it turned them into blobs), parented to the segment
        h = _join(hp, name + '_hairs'); h.parent = o; h.matrix_parent_inverse = Matrix.Identity(4); h['kind'] = 'char'
    return o

def ik3(H, F, up, L1, L2, L3, out):
    """3-segment leg: tarsus comes down onto the foot from above/outside, 2-bone IK hip -> ankle, knee bends toward up"""
    A = F + (up * 0.8 + out * 0.35).normalized() * L3
    d = A - H; D = max(1e-6, d.length); dh = d / D
    if D >= (L1 + L2) * 0.999:
        Dc = (L1 + L2) * 0.999; A = H + dh * Dc
    else: Dc = D
    a = (L1 * L1 - L2 * L2 + Dc * Dc) / (2 * Dc); h = math.sqrt(max(0.0, L1 * L1 - a * a))
    b = up - dh * up.dot(dh)
    if b.length < 1e-6: b = out - dh * out.dot(dh)
    b.normalize(); K = H + dh * a + b * h
    return K, A, A + (F - A).normalized() * L3

# ------------------------------------------------------------------ spider
SP_COL = dict(body='#1f1510', hi='#e0d2c6', joint='#3b2a20', abd='#6b4a36', abd_hi='#a07e66', fang='#3a1c10', eye='#0c0807')
def spider(name='SP', length=0.30, ink=0.0032, col=None):
    s = length / 0.30
    C = SP_COL
    BODY = gloss_toon('sp2_body', C['body'], hi=C['hi'], hi_k=0.32, cut=0.86, rim='#8aa6c8')
    JNT = gloss_toon('sp2_joint', C['joint'], hi=C['hi'], hi_k=0.35, cut=0.8)
    ABD = gloss_toon('sp2_abd', C['abd'], hi=C['abd_hi'], hi_k=0.12, cut=0.9, rim='#8aa6c8')
    EYE = gloss_toon('sp2_eye', C['eye'], hi='#ffffff', hi_k=0.95, cut=0.3)
    FNG = gloss_toon('sp2_fang', C['fang'], hi='#e8c8a8', hi_k=0.5, cut=0.7)
    S = lambda *v: V(*v) * s
    # ---- body (cephalothorax): carapace, eye mound, eyes, chelicerae + fangs
    parts = [_ell('car', S(0, 0.03, 0.062), S(0.052, 0.058, 0.03), BODY, seg=36, ring=18)]
    bm = bmesh.new(); bm.from_mesh(parts[0].data)
    for v in bm.verts:   # flatter top, a little raised head region at the front
        if v.co.z > 0.062 * s: v.co.z = 0.062 * s + (v.co.z - 0.062 * s) * (0.75 + 0.35 * max(0, (v.co.y - 0.03 * s) / (0.058 * s)))
    bm.to_mesh(parts[0].data); bm.free()
    parts.append(_ell('eyemound', S(0, 0.074, 0.083), S(0.02, 0.014, 0.01), BODY, seg=16, ring=8))
    eyes = [_ell('eye', S(x, y, z), S(r, r, r), EYE, seg=10, ring=6) for (x, y, z, r) in
            ((0.0092, 0.086, 0.089, 0.0088), (-0.0092, 0.086, 0.089, 0.0088), (0.0165, 0.077, 0.087, 0.0032), (-0.0165, 0.077, 0.087, 0.0032),
             (0.009, 0.068, 0.094, 0.0022), (-0.009, 0.068, 0.094, 0.0022), (0.0125, 0.071, 0.087, 0.002), (-0.0125, 0.071, 0.087, 0.002))]
    for sx in (1, -1):
        parts.append(_ell('chel', S(sx * 0.016, 0.092, 0.056), S(0.016, 0.026, 0.019), BODY, rot=(math.radians(-28), 0, 0), seg=20, ring=10))
        for k in range(4):   # rastellum: little digging spines on the chelicerae
            parts.append(_tube('rast', [S(sx * (0.01 + 0.004 * k), 0.113, 0.05), S(sx * (0.011 + 0.004 * k), 0.122, 0.046)], [0.0016 * s, 0.0004 * s], BODY, None, seg=5))
    body = _join(parts, name + '_body'); outline(body, ink); body['own_ink'] = 1
    SPK_ = toon('sp2_sparkle', '#ffffff', emit=True)                    # big glossy front eyes with sparkles: cute (aadi v2)
    for sx in (1, -1):
        eyes.append(_ell('spark', S(sx * 0.0092 + 0.0028, 0.0935, 0.0935), S(0.0028, 0.0022, 0.0028), SPK_, seg=8, ring=5))
        eyes.append(_ell('spark2', S(sx * 0.0092 - 0.002, 0.094, 0.0858), S(0.0012, 0.001, 0.0012), SPK_, seg=6, ring=4))
    eyeo = _join(eyes, name + '_eyes')
    fangs = []
    for sx in (1, -1):
        f = _tube(name + '_fang', [S(sx * 0.016, 0.112, 0.042), S(sx * 0.015, 0.118, 0.03), S(sx * 0.012, 0.11, 0.019)], [0.0045 * s, 0.003 * s, 0.0008 * s], FNG, None, seg=8)
        outline(f, ink * 0.6); f['own_ink'] = 1; fangs.append(f)
    # ---- pedicel + abdomen (own pivot: pulse / dab silk) with bristles and spinnerets
    ped = _tube(name + '_ped', [S(0, -0.012, 0.056), S(0, -0.04, 0.062)], [0.013 * s, 0.014 * s], ABD, None, seg=12)
    ap = [_ell('abd', S(0, -0.092, 0.074), S(0.056, 0.074, 0.052), ABD, seg=36, ring=18)]
    bm = bmesh.new(); bm.from_mesh(ap[0].data)
    for v in bm.verts:   # fuller at the rear, flatter belly
        if v.co.z < 0.05 * s: v.co.z = 0.05 * s + (v.co.z - 0.05 * s) * 0.8
        if v.co.y < -0.1 * s: v.co.z += (v.co.y + 0.1 * s) * -0.12
    bm.to_mesh(ap[0].data); bm.free()
    ap.append(ped)
    rr = random.Random(3)
    for i in range(0):
        a = rr.uniform(0, 2 * math.pi); e = rr.uniform(-0.2, 1.2)
        n = V(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * 1.2, math.sin(e)).normalized()
        p = S(0, -0.092, 0.074) + V(n.x * 0.056, n.y * 0.074, n.z * 0.052) * s
        ap.append(_tube('ahair', [p, p + (n + V(0, -0.6, 0.2)).normalized() * 0.011 * s], [0.0011 * s, 0.0003 * s], ABD, None, seg=4))
    for sx in (1, -1):
        ap.append(_tube('spinneret', [S(sx * 0.007, -0.155, 0.066), S(sx * 0.009, -0.172, 0.068), S(sx * 0.008, -0.181, 0.075)], [0.0042 * s, 0.0036 * s, 0.002 * s], ABD, None, seg=8))
    abd = _join(ap, name + '_abd'); outline(abd, ink); abd['own_ink'] = 1
    APIV = S(0, -0.03, 0.06)
    # ---- legs + palps
    c = S(0, 0.03, 0.058)
    HIPA = [28, 62, 104, 146]; FOOTA = [24, 60, 112, 158]; FOOTR = [0.175, 0.16, 0.152, 0.185]
    LENS = [(0.078, 0.072, 0.06), (0.072, 0.067, 0.056), (0.068, 0.062, 0.054), (0.086, 0.079, 0.066)]
    legs = []
    for sx in (-1, 1):
        for k in range(4):
            a = math.radians(HIPA[k]); fa = math.radians(FOOTA[k])
            hip = c + V(sx * math.sin(a) * 0.044, math.cos(a) * 0.05, -0.004) * s
            rest = V(sx * math.sin(fa) * FOOTR[k], 0.03 + math.cos(fa) * FOOTR[k], 0) * s
            L1, L2, L3 = (x * s for x in LENS[k])
            segs = [_seg_mesh(name + '_fem', L1, 0.0145 * s, 0.0118 * s, BODY, 0.0122 * s, JNT, hairs=4, hair_len=0.008 * s, seed=k),
                    _seg_mesh(name + '_tib', L2, 0.0116 * s, 0.0096 * s, BODY, 0.0099 * s, JNT, hairs=7, hair_len=0.011 * s, seed=10 + k),
                    _seg_mesh(name + '_tar', L3, 0.0094 * s, 0.0048 * s, BODY, 0.0, None, hairs=6, hair_len=0.009 * s, seed=20 + k)]
            for o in segs: outline(o, ink * 0.75); o['own_ink'] = 1
            cox = _ell(name + '_cox', (0, 0, 0), (0.012 * s,) * 3, JNT, seg=14, ring=8); outline(cox, ink * 0.7); cox['own_ink'] = 1
            legs.append(dict(hip=hip, rest=rest, L=(L1, L2, L3), segs=segs, cox=cox, side=sx, k=k))
    palps = []
    for sx in (-1, 1):
        hip = S(sx * 0.024, 0.082, 0.05); rest = S(sx * 0.05, 0.15, 0.0)
        L1, L2, L3 = 0.034 * s, 0.03 * s, 0.022 * s
        segs = [_seg_mesh(name + '_pf', L1, 0.0085 * s, 0.0075 * s, BODY, 0.0078 * s, JNT, hairs=3, hair_len=0.007 * s),
                _seg_mesh(name + '_pt', L2, 0.0072 * s, 0.0065 * s, BODY, 0.007 * s, JNT, hairs=3, hair_len=0.007 * s),
                _seg_mesh(name + '_pa', L3, 0.0068 * s, 0.0052 * s, BODY, 0.0, None, hairs=4, hair_len=0.007 * s)]
        for o in segs: outline(o, ink * 0.7); o['own_ink'] = 1
        palps.append(dict(hip=hip, rest=rest, L=(L1, L2, L3), segs=segs, side=sx))
    objs = [body, eyeo, abd] + fangs + [o for d in legs + palps for o in d['segs']] + [d['cox'] for d in legs]
    for o in objs:
        o['kind'] = 'char'
        if col is not None:
            for x in [o] + list(o.children):
                for c_ in list(x.users_collection): c_.objects.unlink(x)
                col.objects.link(x)
    return dict(name=name, s=s, body=body, eyes=eyeo, abd=abd, apiv=APIV, fangs=fangs, legs=legs, palps=palps, objs=objs,
                abd_top=S(0, -0.095, 0.126), abd_c=S(0, -0.092, 0.074), spin=S(0, -0.18, 0.072))

def pose_legs(Ldefs, Mw, feet, up_w, proj=None):
    """place each leg's segments for world foot targets (feet[i]); up_w = body up in world"""
    for d, F in zip(Ldefs, feet):
        H = Mw @ d['hip']
        if proj: F = proj(F)
        out = (F - H); out = out - up_w * out.dot(up_w)
        out = out.normalized() if out.length > 1e-6 else (Mw.to_3x3() @ V(d['side'], 0, 0)).normalized()
        K, A, F2 = ik3(H, F, up_w, *d['L'], out)
        for o, (a, b) in zip(d['segs'], ((H, K), (K, A), (A, F2))): o.matrix_world = frame(a, b, up_w)
        if 'cox' in d: d['cox'].matrix_world = Matrix.Translation(H)

def pose_spider(S, Mw, feet, palp_feet=None, abd_s=1.0, abd_p=0.0, fang=0.0, proj=None):
    S['body'].matrix_world = Mw; S['eyes'].matrix_world = Mw
    P = S['apiv']
    S['abd'].matrix_world = Mw @ Matrix.Translation(P) @ Matrix.Rotation(abd_p, 4, 'X') @ Matrix.Scale(abd_s, 4) @ Matrix.Translation(-P)
    piv = V(0, 0.112, 0.042) * S['s']
    for f, sx in zip(S['fangs'], (1, -1)):
        pv = V(sx * 0.016, 0.112, 0.042) * S['s']
        f.matrix_world = Mw @ Matrix.Translation(pv) @ Matrix.Rotation(-0.6 * fang, 4, 'X') @ Matrix.Rotation(sx * 0.35 * fang, 4, 'Z') @ Matrix.Translation(-pv)
    up = (Mw.to_3x3() @ V(0, 0, 1)).normalized()
    pose_legs(S['legs'], Mw, feet, up, proj)
    if palp_feet is None: palp_feet = [Mw @ d['rest'] for d in S['palps']]
    pose_legs(S['palps'], Mw, palp_feet, up, proj)

def hide_spider(S, on): hide_list(S['objs'], on)

def gait_feet(Ldefs, Wfn, t, P=0.5, duty=0.62, lift=0.03, offsets=None, idle=0.12):
    """stateless walk: leg i's plant for step k = its rest foot under the body pose at mid-stance of step k"""
    out = []
    n = len(Ldefs)
    for i, d in enumerate(Ldefs):
        o = offsets[i] if offsets else 0.0
        u = t / P + o; k = math.floor(u); f = u - k
        def plant(kk): return Wfn((kk - o + duty * 0.5) * P) @ d['rest']
        if f < duty: out.append(plant(k)); continue
        s = (f - duty) / (1 - duty); a = plant(k); b = plant(k + 1)
        Mb = Wfn(t); up = (Mb.to_3x3() @ V(0, 0, 1)).normalized()
        dist = (b - a).length; h = lift * math.sin(math.pi * s) * max(idle, min(1.0, dist / (lift * 1.2)))
        ss_ = s * s * (3 - 2 * s)
        out.append(a.lerp(b, ss_) + up * h)
    return out
SP_OFFS = [0.0, 0.5, 0.0, 0.5, 0.5, 0.0, 0.5, 0.0]   # L1..L4, R1..R4: alternating tetrapod
BT_OFFS = [0.0, 0.5, 0.0, 0.5, 0.0, 0.5]             # L1 L2 L3 R1 R2 R3: tripod

# ------------------------------------------------------------------ beetle
BT_COL = dict(shell='#14a05a', shell_hi='#e6ffd8', pro='#1f8f6a', head='#0f5c3c', leg='#3a2a1a', rim='#ffb86b')
def beetle(name='BT', length=0.16, ink=0.0024):
    s = length / 0.16; C = BT_COL; S = lambda *v: V(*v) * s
    SH = gloss_toon('bt2_shell', C['shell'], hi=C['shell_hi'], hi_k=0.65, cut=0.72, rim=C['rim'])
    PR = gloss_toon('bt2_pro', C['pro'], hi=C['shell_hi'], hi_k=0.6, cut=0.74, rim=C['rim'])
    HD = gloss_toon('bt2_head', C['head'], hi='#c8ffe0', hi_k=0.5, cut=0.76)
    LG = gloss_toon('bt2_leg', C['leg'], hi='#ffcf9a', hi_k=0.4, cut=0.78)
    SEAM = toon('bt2_seam', '#073821')
    parts = []
    shell = _ell(name + '_shell', S(0, -0.02, 0.05), S(0.046, 0.066, 0.034), SH, seg=32, ring=16)   # wing cases + a dark seam
    seam = common.prim('cube', name + '_seam', S(0, -0.024, 0.0832), S(0.0016, 0.055, 0.0016), SEAM)
    seam.data.transform(seam.matrix_basis); seam.matrix_basis = Matrix.Identity(4)
    pro = _ell(name + '_pro', S(0, 0.056, 0.05), S(0.036, 0.024, 0.024), PR, seg=24, ring=12)
    head = [_ell('head', S(0, 0.086, 0.044), S(0.021, 0.017, 0.015), HD, seg=20, ring=10)]
    for sx in (1, -1):
        head.append(_tube('mand', [S(sx * 0.008, 0.1, 0.038), S(sx * 0.011, 0.112, 0.036), S(sx * 0.004, 0.118, 0.035)], [0.004 * s, 0.003 * s, 0.001 * s], HD, None, seg=6))
        b0 = S(sx * 0.012, 0.098, 0.05); pts = [b0 + S(sx * 0.02 * k / 8, 0.06 * k / 8, 0.012 * math.sin(k / 8 * 2.2)) for k in range(9)]
        head.append(_tube('ant', pts, [0.0022 * s] * 9, LG, None, seg=6))
        for p in pts[2::2]: head.append(_ell('bead', p, (0.003 * s,) * 3, LG, seg=8, ring=4))
        head.append(_ell('beye', S(sx * 0.016, 0.092, 0.048), (0.0045 * s,) * 3, gloss_toon('sp2_eye', '#0c0807', hi='#ffffff', hi_k=0.95, cut=0.3), seg=10, ring=6))
    headm = _join(head, name + '_head')
    bpy.data.objects.remove(seam)                                       # the seam read as an ugly line (aadi v2)
    body = _join([shell, pro, headm], name + '_body'); outline(body, ink); body['own_ink'] = 1
    legs = []
    YH = [0.05, 0.02, -0.012]; FA = [35, 88, 140]; FR = [0.09, 0.085, 0.095]
    for sx in (-1, 1):
        for k in range(3):
            hip = S(sx * 0.024, YH[k], 0.036); fa = math.radians(FA[k])
            rest = V(sx * math.sin(fa) * FR[k], 0.02 + math.cos(fa) * FR[k], 0) * s
            L1, L2, L3 = 0.036 * s, 0.038 * s, 0.024 * s
            segs = [_seg_mesh(name + '_bf', L1, 0.0065 * s, 0.0055 * s, LG, 0.006 * s, LG),
                    _seg_mesh(name + '_bt', L2, 0.005 * s, 0.0042 * s, LG, 0.0045 * s, LG, hairs=4, hair_len=0.006 * s),
                    _seg_mesh(name + '_bs', L3, 0.0038 * s, 0.0025 * s, LG)]
            for o in segs: outline(o, ink * 0.7); o['own_ink'] = 1
            legs.append(dict(hip=hip, rest=rest, L=(L1, L2, L3), segs=segs, side=sx, k=k))
    objs = [body] + [o for d in legs for o in d['segs']]
    for o in objs: o['kind'] = 'char'
    return dict(name=name, s=s, body=body, legs=legs, objs=objs)

def pose_beetle(B, Mw, feet, proj=None):
    B['body'].matrix_world = Mw
    up = (Mw.to_3x3() @ V(0, 0, 1)).normalized()
    pose_legs(B['legs'], Mw, feet, up, proj)
def hide_beetle(B, on): hide_list(B['objs'], on)
def kick_feet(B, Mw, t, amp=1.0):
    """held upside down: legs flail in the air"""
    out = []
    for i, d in enumerate(B['legs']):
        ph = t * 11.0 + i * 1.7; r = d['rest']
        p = V(r.x * (0.75 + 0.25 * math.sin(ph)), r.y + 0.03 * B['s'] * math.cos(ph * 1.3) * amp, 0.05 * B['s'] + 0.035 * B['s'] * amp * math.sin(ph))
        out.append(Mw @ p)
    return out

# ------------------------------------------------------------------ grub
def grub(name='GR', length=0.12, ink=0.0022):
    s = length / 0.12
    G = toon('gr2_body', '#f3ead2'); HDm = gloss_toon('gr2_head', '#8a5a2c', hi='#ffe0b0', hi_k=0.5, cut=0.75)
    segs = []
    for i in range(8):
        r = (0.011 + 0.008 * math.sin(math.pi * (i + 1) / 9)) * s
        o = _ell(name + '_seg', (0, 0, 0), (r, r * 0.95, r * 0.88), G, seg=16, ring=8); outline(o, ink); o['own_ink'] = 1; segs.append(o)
    hp = [_ell('ghead', (0, 0, 0), (0.0095 * s, 0.009 * s, 0.0085 * s), HDm, seg=14, ring=8)]
    for sx in (1, -1): hp.append(_tube('gmand', [V(sx * 0.004, 0.007, -0.002) * s, V(sx * 0.003, 0.013, -0.004) * s, V(0, 0.015, -0.004) * s], [0.0022 * s, 0.0015 * s, 0.0005 * s], HDm, None, seg=5))
    head = _join(hp, name + '_head'); outline(head, ink); head['own_ink'] = 1
    for o in segs + [head]: o['kind'] = 'char'
    return dict(segs=segs, head=head, s=s, objs=segs + [head])
def pose_grub(G, M, t, grow=1.0, chew=1.0):
    """segments along local -Y from the head (local origin, facing +Y, lying on local z 0); wriggle + peristalsis"""
    s = G['s'] * max(0.05, grow); n = len(G['segs']); pts = []
    for i in range(n + 1):
        y = -i * 0.0135 * s
        x = 0.006 * s * math.sin(t * 7.0 - i * 0.9) * (0.4 + i / n)
        z = 0.004 * s * max(0.0, math.sin(t * 5.0 - i * 1.1))
        pts.append(V(x, y, z))
    for i, o in enumerate(G['segs']):
        p = (pts[i] + pts[i + 1]) / 2; pul = 1.0 + 0.12 * math.sin(t * 9.0 - i * 1.3)
        o.matrix_world = M @ Matrix.Translation(p + V(0, 0, 0.01 * s)) @ Matrix.Scale(max(0.05, grow), 4) @ Matrix.Diagonal((pul, 1 / pul, pul, 1))
    G['head'].matrix_world = M @ Matrix.Translation(pts[0] + V(0, 0.008 * s, 0.01 * s + 0.002 * s * math.sin(t * 13 * chew))) @ Matrix.Rotation(0.25 * math.sin(t * 6), 4, 'Z') @ Matrix.Scale(max(0.05, grow), 4)
def hide_list(objs, on):
    for o in objs:
        o.hide_render = not on
        for c in o.children: c.hide_render = not on

# ------------------------------------------------------------------ egg sac
def ghost_mat(name, col, alpha):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(col), 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mp = N.new('ShaderNodeMapRange'); mp.inputs['To Min'].default_value = alpha; mp.inputs['To Max'].default_value = min(1.0, alpha * 3.2)
    Lk.new(lw.outputs['Facing'], mp.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    Lk.new(mp.outputs[0], ms.inputs[0]); Lk.new(tr.outputs[0], ms.inputs[1]); Lk.new(em.outputs[0], ms.inputs[2]); Lk.new(ms.outputs[0], out.inputs[0])
    m.blend_method = 'BLEND'
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    m.use_backface_culling = True; m.show_transparent_back = False
    return m
def egg_sac(name, c, r, baby_coll, n=22, seed=5):
    """see-through silk sac: faint shell with a fresnel rim + a loose thread net, spiderlings curled inside"""
    shell = common.prim('uv_sphere', name + '_shell', c, r, ghost_mat('sac_ghost', '#f6efdc', 0.12), segments=32, ring_count=16)
    shell.visible_shadow = False
    net = common.prim('ico_sphere', name + '_net', c, tuple(x * 1.01 for x in r), toon('sac_thread', '#f3ecd8', emit=True), subdivisions=2)
    w = net.modifiers.new('wire', 'WIREFRAME'); w.thickness = 0.0022; w.use_replace = True; w.use_even_offset = False
    net.visible_shadow = False
    rr = random.Random(seed); babies = []
    for i in range(n):
        while True:
            p = V(rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))
            if p.length < 0.8: break
        e = bpy.data.objects.new(name + '_in', None); e.instance_type = 'COLLECTION'; e.instance_collection = baby_coll; _sc().objects.link(e)
        e.location = V(c[0] + p.x * r[0], c[1] + p.y * r[1], c[2] + p.z * r[2] - 0.012)
        e.rotation_euler = (rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), rr.uniform(0, 6.28)); e.scale = (1.05,) * 3
        babies.append(e)
    return dict(shell=shell, net=net, babies=babies)

# ------------------------------------------------------------------ wasp upgrade (aadi v2): IK stepping legs with big spines, angry red eyes
WA_OFFS = None
def wasp_ik(WA, ink=0.0022):
    """replace the FK legs of td_rig.wasp_rig with IK legs (same hips/rest feet), add angry red eyes + brows"""
    LEG = WA['legs'][0]['fem'].data.materials[0]
    root = WA['root']; s = WA['s']; legs = []
    SPN = gloss_toon('w_spine', '#8796e0', hi='#ffffff', hi_k=0.5, cut=0.8)      # pale steel spines read against the dark legs
    for d in WA['legs']:
        for o in (d['fem'], d['tib']): bpy.data.objects.remove(o)
        H = d['hipL']; K = d['kneeL']; A = d['ankL']; F = d['footL'].copy(); F.z = 0.0
        L1, L2, L3 = (K - H).length, (A - K).length, (F - A).length
        segs = [_seg_mesh(WA['root'].name + '_wf', L1, 46 * s, 38 * s, LEG, 34 * s, LEG),
                _seg_mesh(WA['root'].name + '_wt', L2, 32 * s, 24 * s, LEG, 22 * s, LEG),
                _seg_mesh(WA['root'].name + '_wa', L3, 20 * s, 10 * s, LEG)]
        big = d['k'] in (0, 2)                               # front legs hook the lid, hind legs walk: both big-spined
        sp = []
        for j in range(8 if big else 5):                     # spines along the tibia, splayed both ways, light tips catch the eye
            y = L2 * (0.12 + 0.11 * j); sd = 1 if j % 2 else -1; ln = (230 if big else 150) * s
            sp.append(_tube('wspn', [V(0, y, 0), V(sd * ln * 0.55, y + ln * 0.6, -ln * 0.55)], [13 * s, 2 * s], SPN, None, seg=5))
        tib = _join([segs[1]] + sp, segs[1].name); segs[1] = tib
        for o in segs: outline(o, ink); o['own_ink'] = 1; o['kind'] = 'char'
        legs.append(dict(hip=H, rest=F, L=(L1, L2, L3), segs=segs, side=d['side'], k=d['k']))
    WA['ik'] = legs
    WA['offs'] = [0.5 * ((d['k'] + (0 if d['side'] > 0 else 1)) % 2) for d in legs]
    # eyes: big red compound eyes with a dark angry brow ridge
    lo, hi = WA['headbb']; dx = hi.x - lo.x; dy = hi.y - lo.y; dz = hi.z - lo.z
    RED = toon('w_eye', '#ff1408', emit=True); PUP = toon('w_pupil', '#3a0000', emit=True)   # glowing red, angry slit
    BROW = toon('w_brow', '#0b0c18')
    ex = []
    for sx in (1, -1):
        c = V(sx * 0.27 * dx, lo.y + 0.7 * dy, lo.z + 0.6 * dz)                # set into the head's sides (aadi v3: eyes stuck out)
        e = _ell('weye', c, (0.09 * dx, 0.11 * dy, 0.15 * dz), RED, seg=16, ring=8); ex.append(e)
        b = _ell('wslit', c + V(sx * 0.075 * dx, 0.02 * dy, 0.0), (0.015 * dx, 0.05 * dy, 0.1 * dz), PUP, rot=(0, sx * math.radians(20), 0), seg=10, ring=6); ex.append(b)
    eyes = _join(ex, root.name + '_eyes'); outline(eyes, ink); eyes['own_ink'] = 1; eyes.parent = root; eyes.matrix_parent_inverse = Matrix.Identity(4)
    WA['eyes'] = eyes
    return WA
def pose_wasp_legs(WA, Mw, feet):
    up = (Mw.to_3x3() @ V(0, 0, 1)).normalized()
    pose_legs(WA['ik'], Mw, feet, up)
def hide_wasp_legs(WA, on): hide_list([o for d in WA['ik'] for o in d['segs']], on)
