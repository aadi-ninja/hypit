# Termite mound film (Macrotermes, African savanna): the cast, built from scratch from photos (refs in the project folder
# termites/refs/). Look: bru3D flat colour + cel shadow + thin ink, PETOPIA smoothness (lessons-look-quality).
#
#   termite('worker'|'soldier'|'queen'|'alate', name)  -> armature (bones hips/chest/head/jaw/antL/antR, 6 IK legs FL..HR)
#   aardvark(name)                                      -> armature (canine-style bones, IK legs FL/FR/HL/HR)
#
# Scale: termites are built in "macro units" (1 unit = 1.2 cm), so a worker (~6 mm real) is ~0.5 units long; the
# queen is built 1:1 in the same units (14 cm real = ~11.7 units), so worker vs queen is true to life. The aardvark is
# built in metres (1.3 m head + body, 0.6 m at the shoulder) for the outside world.
#
# Tell-tale features (checked against refs):
#   worker  : orange-tan rounded head, small mandibles, bead-chain antennae, narrow 3-part thorax, soft banded abdomen
#             (pale cream with tan bands), six short legs splayed out with the knees up. BLIND: shut eyelid lines (aadi).
#   soldier : huge glossy dark red-brown head, long black sickle jaws that cross at the tips, same body as a worker.
#   queen   : tiny dark-brown head + thorax at the front of an enormous cream sausage abdomen with thin brown plates
#             spaced along the top (refs/queen2.jpg). Open eyes (queens are winged adults and have eyes).
#   alate   : dark-brown body, open eyes, four long smoky wings (twice the body length) laid flat over the back.
#   aardvark: arched back (hips higher than shoulders), long tube snout with a pig-like pink nose disc, tall tube ears,
#             thick tapering kangaroo-like tail, pale yellow-grey skin with darker brown legs, big spade claws on the
#             front feet (4 toes), small eyes with long lashes.
import bpy, bmesh, math, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
from mathutils import Vector
from rigbase import make_rig, set_expression
from common import toon, outline, prim

# blind eyes: every mood keeps both lids shut (upper + lower meet); the mood shows in the brow tilt and lid curve
SHUT = {'calm': (1.6, 1.56, 0.0), 'scared': (1.6, 1.56, -0.35), 'determined': (1.6, 1.56, 0.5),
        'happy': (1.78, 1.38, 0.0), 'sleepy': (1.66, 1.5, 0.0)}

BLIND_BROWS = {'calm': (0.95, 0.0, 0.08), 'scared': (1.3, 0.45, 0.3), 'determined': (0.78, -0.55, -0.05),
               'happy': (1.1, 0.0, 0.3), 'sleepy': (0.82, -0.2, 0.0)}

def _tube_mesh(name, pts, r0, r1, mat, col, sides=10, steps=6):
    """smooth tapered tube along a Catmull-Rom curve through pts"""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; C = []
    for i in range(1, len(P) - 2):
        for k in range(steps):
            t = k / steps; p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            C.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    C.append(P[-2]); n = len(C); bm = bmesh.new(); rings = []
    a = (C[1] - C[0]).normalized().orthogonal().normalized()
    for i, c in enumerate(C):
        d = (C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized(); a = (a - d * a.dot(d)).normalized(); b = d.cross(a)
        r = r0 + (r1 - r0) * (i / (n - 1)) ** 1.2
        rings.append([bm.verts.new(c + (a * math.cos(2 * math.pi * j / sides) + b * math.sin(2 * math.pi * j / sides)) * r) for j in range(sides)])
    for i in range(n - 1):
        for j in range(sides): bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]))
    bm.faces.new(rings[0][::-1]); tip = bm.verts.new(C[-1] + (C[-1] - C[-2]).normalized() * r1 * 0.6)
    for j in range(sides): bm.faces.new((rings[-1][j], rings[-1][(j + 1) % sides], tip))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat); return o

def _beads(name, pts, radii, mat, col):
    """one mesh of small spheres (termite antennae are bead chains: moniliform)"""
    bm = bmesh.new()
    for p, r in zip(pts, radii):
        g = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
        bmesh.ops.translate(bm, verts=g['verts'], vec=Vector(p))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat); return o

def _curve_pts(a, b, c, n):
    """n points on a quadratic curve a -> b (control c)"""
    a, b, c = Vector(a), Vector(b), Vector(c)
    return [(1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b for t in [k / (n - 1) for k in range(n)]]

def _bake(o):
    """bake object scale into the mesh (even ink width on squashed primitives)"""
    from mathutils import Matrix
    o.data.transform(Matrix.Diagonal((*o.scale, 1.0))); o.scale = (1, 1, 1); return o

def _tag(rig):
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

# ---------------------------------------------------------------- termites
TPAL = {   # [head, thorax/legs, brow+lash dark, pale belly/membrane, abdomen band]
    'worker':  ['#c97b2e', '#ecd49c', '#4a2810', '#e8dec4', '#d2c39f', '#8d7d66'],   # aadi ref 05: amber head, pale body, grey gut
    'soldier': ['#93321a', '#ecd49c', '#3a160a', '#e8dec4', '#d2c39f', '#8d7d66'],   # glossy dark red-brown head, black jaws
    'queen':   ['#a65a1e', '#c98a45', '#3a1a08', '#f2e8cf', '#7a4a22', '#f2e8cf'],   # aadi ref 04: amber head, cream body
    'alate':   ['#4d2d1a', '#5b3721', '#24120a', '#7a5236', '#3f2414', '#3f2414'],
}

def termite(kind='worker', name=None, col=None):
    name = name or kind; pal = TPAL[kind]
    Q = kind == 'queen'; S = kind == 'soldier'; A = kind == 'alate'
    hz = 0.075                                                 # body centre height
    HC = Vector((0.19, 0, 0.088)) if S else Vector((0.175, 0, 0.088))
    HA = (0.105, 0.078, 0.07) if S else (0.08, 0.074, 0.068)      # head semi-axes (soldier: huge, longer than wide)
    if Q: HA = (0.068, 0.07, 0.06)
    parts = [('ell', tuple(HC), HA),
             ('ell', (HC.x + HA[0] * 0.8, 0, HC.z - 0.018), (0.03, 0.042, 0.028)),          # face / clypeus
             ('ell', (0.092, 0, 0.08), (0.036, 0.056, 0.03)),                                # pronotum (saddle)
             ('ell', (0.052, 0, 0.074), (0.03, 0.05, 0.032)), ('ell', (0.016, 0, 0.074), (0.032, 0.056, 0.034))]
    if Q:      # physogastric queen: 14 cm sausage, ~11.5 units, raised off the floor on its own belly
        AL, AW, AH = 0.95, 0.25, 0.215                             # built at 1/2.2 and the whole queen scaled 2.2x (see below)
        parts += [('ell', (-0.05, 0, 0.085), (0.05, 0.07, 0.055))]
    else:
        AL = 0.17 if A else 0.155
        parts += [('ell', (-0.125, 0, hz + 0.002), (AL, 0.085, 0.072)), ('ell', (-0.235, 0, hz - 0.004), (0.07, 0.064, 0.056))]
    hips = [(0.092, 0.04), (0.052, 0.042), (0.016, 0.044)]
    knee_dx, foot_dx = (0.05, 0.0, -0.05), (0.13, 0.03, -0.1)
    LEG = {}
    for i, (pn, (hx, hy)) in enumerate(zip('FMH', hips)):
        for s, sd in ((1, 'L'), (-1, 'R')):
            hp = Vector((hx, s * hy, 0.066)); kn = Vector((hx + knee_dx[i], s * 0.112, 0.112)); ft = Vector((hx + foot_dx[i], s * 0.158, 0.008))
            LEG[pn + sd] = (hp, kn, ft)
            parts += [('cap', tuple(hp), tuple(kn), 0.0115), ('ell', tuple(kn), (0.013, 0.013, 0.013)), ('cap', tuple(kn), tuple(ft), 0.0085)]
    hx_ = HC.x
    def zone(x, y, z, nz):
        if ((x - hx_) / HA[0]) ** 2 + (y / HA[1]) ** 2 + ((z - HC.z) / HA[2]) ** 2 < 1.25: return 0   # head capsule only
        if x < -0.02 and abs(y) < 0.1 and z > 0.02:                                          # abdomen: banded tergites
            u = ((-x - 0.02) / 0.042) % 1.0
            return 4 if (nz > 0.0 and u < 0.3) else 3
        return 1
    B = [('hips', (-0.3 if not Q else -11.0, 0, hz), (0.0, 0, hz), None), ('chest', (0.0, 0, hz), (0.11, 0, hz + 0.005), 'hips'),
         ('head', (0.11, 0, hz + 0.008), (HC.x + HA[0] + 0.02, 0, HC.z - 0.01), 'chest'),
         ('jaw', (HC.x + HA[0] * 0.6, 0, HC.z - 0.03), (HC.x + HA[0] + 0.05, 0, HC.z - 0.035), 'head')]
    eye = Vector((HC.x + HA[0] * 0.5, HA[1] * 0.68, HC.z + HA[2] * 0.45))
    antroot = {s: Vector((HC.x + HA[0] * 0.8, s * HA[1] * 0.42, HC.z + HA[2] * 0.62)) for s in (1, -1)}   # top-front of the head, inside of and above the eyes (aadi: no tears)
    for s, sd in ((1, 'L'), (-1, 'R')):
        B.append(('ant' + sd, tuple(antroot[s]), tuple(antroot[s] + Vector((0.08, s * 0.06, 0.03))), 'head'))
    Lg = []
    for ln, (hp, kn, ft) in LEG.items():
        B += [('u' + ln, tuple(hp), tuple(kn), 'chest'), ('l' + ln, tuple(kn), tuple(ft), 'u' + ln), ('p' + ln, tuple(ft), tuple(ft + Vector((0.02, 0, -0.004))), 'l' + ln)]
        Lg.append((ln, 'l' + ln, 2, tuple(ft), tuple(kn + Vector((0, 0, 0.1)))))
    extra = []
    DK = toon(name + '_dark', pal[2]); HD = toon(name + '_headc', pal[0])
    # antennae: ~15 beads each, out and forward then curving down (moniliform)
    for s, sd in ((1, 'L'), (-1, 'R')):
        r0 = antroot[s]; L_ = 0.16 if not Q else 0.15
        # held up and forward like feelers, gentle droop only at the tip; thin, many overlapping segments, darker than the face
        pts = _curve_pts(r0, r0 + Vector((L_ * 1.0, s * L_ * 0.62, L_ * 0.22)), r0 + Vector((L_ * 0.55, s * L_ * 0.38, L_ * 0.36)), 24)   # v2: lower arc, outward (aadi weak spot: feeler arcing over the brow)
        ant = _beads(name + '_ant' + sd, pts, [0.0058 - 0.0022 * k / 23 for k in range(24)], toon(name + '_antc', '#a8733c' if not A else '#2e1a10'), col)
        outline(ant, 0.0007); extra.append((ant, 'ant' + sd))
    # mandibles: soldier = long black sickles crossing at the tips; others = small brown jaws
    for s in (1, -1):
        base = Vector((HC.x + HA[0] * 0.85, s * 0.03, HC.z - HA[2] * 0.45))
        if S:
            pts = [base, base + Vector((0.07, s * 0.012, 0.004)), base + Vector((0.14, -s * 0.004, 0.012)), base + Vector((0.18, -s * 0.03, 0.01))]
            md = _tube_mesh(name + '_mand', pts, 0.012, 0.0025, toon(name + '_mandc', '#1e120c'), col)
        else:
            pts = [base, base + Vector((0.03, -s * 0.004, -0.004)), base + Vector((0.045, -s * 0.02, -0.006))]
            md = _tube_mesh(name + '_mand', pts, 0.009, 0.003, toon(name + '_mandc', '#7a4420'), col)
        outline(md, 0.0014); extra.append((md, 'jaw'))
    # small mouth line under the face (expression is in brows + lids; the mouth keeps the face readable)
    mc = Vector((HC.x + HA[0] * 0.93, 0, HC.z - HA[2] * 0.28))
    mouth = _tube_mesh(name + '_mouth', [mc + Vector((-0.004, 0.022, 0.006)), mc + Vector((0.004, 0, -0.003)), mc + Vector((-0.004, -0.022, 0.006))], 0.0032, 0.0028, DK, col, sides=6)
    extra.append((mouth, 'head'))
    if A:     # four long smoky wings laid flat over the back, longer than the body
        W = toon(name + '_wing', '#b9a487')
        for s in (1, -1):
            for k, (dy, dz) in enumerate(((0.018, 0.13), (0.03, 0.125))):
                w = prim('uv_sphere', name + '_wing', (-0.25, s * dy, dz), (0.34, 0.06, 0.006), W, rot=(0, math.radians(2), s * math.radians(4 + 4 * k)), segments=32, ring_count=10, col=col); _bake(w)
                outline(w, 0.0015); extra.append((w, 'chest'))
    if Q:     # 14 cm abdomen: cream, soft segment creases, thin brown tergite plates spread apart along the top (refs/queen2.jpg)
        AB = toon(name + '_abdomen', pal[3]); PL = toon(name + '_plate', pal[4])
        ab = prim('uv_sphere', name + '_abdomen', (0.07 - AL, 0, AH * 0.8), (AL, AW, AH), AB, segments=96, ring_count=48, col=col)
        _bake(ab)
        for v in ab.data.vertices:                              # segment creases: rings pinched every 0.24 units
            k = 1.0 - 0.12 * max(0.0, math.cos(2 * math.pi * v.co.x / 0.24)) ** 6
            v.co.y *= k; v.co.z *= k
        outline(ab, 0.003); extra.append((ab, 'hips'))
        nP = int((2 * AL - 0.1) / 0.24)
        for k in range(nP):
            off = (k - (nP - 1) / 2) * 0.24; x = 0.07 - AL + off; u = off / AL; rr = math.sqrt(max(0.0, 1 - u * u))
            if rr < 0.25: continue
            pl = prim('uv_sphere', name + '_plate', (x, 0, AH * 0.8 + AH * rr * 0.95), (0.028, AW * rr * 0.3, 0.016), PL, segments=24, ring_count=10, col=col); _bake(pl)
            outline(pl, 0.0012); extra.append((pl, 'hips'))
    head_pts = dict(eye=tuple(eye), eye_r=0.021, mouth=tuple(mc), brow_gain=1.2, brow_thick=0.22, lid_line=pal[2])
    if Q or A: head_pts.update(iris='#2a1a12', pupil='round', look=0.45)
    else: head_pts.update(lid_shapes=SHUT, brow_shapes=BLIND_BROWS)
    ao = make_rig(name, parts, zone, pal, B, Lg, head_pts, extra, col=col, res=0.0035,
                  meta=dict(family='insect', preset='termite_' + kind, stride=0.09, lift=0.025, swim_depth=hz, tail='none'))
    if not (Q or A):                                            # blind: no eyeball or catch-light under the shut lids
        for o in list(ao.children_recursive):
            if o.name.startswith(name + '_hl'): bpy.data.objects.remove(o)
            elif o.name.startswith(name + '_eye'): o.data.materials[0] = HD
    if S: ao.scale = (1.15,) * 3                               # major soldiers are a little bigger than workers
    if A: ao.scale = (1.5,) * 3                                # winged alates: ~1.5 cm body
    if Q: ao.scale = (2.2,) * 3                                # queen ~4.3 units = ~9 workers long (aadi ref 04 proportions; real is ~25x)
    set_expression(ao, 'calm', weight=0.0)
    return _tag(ao)

# ---------------------------------------------------------------- aardvark
APAL = ['#b39784', '#c8aa98', '#3e2f28', '#b0816e', '#a88d7a']   # aadi refs 01-03: pinkish grey-tan skin, near-black legs   # skin, pale face/belly, dark legs + brows, pink nose, tail

def aardvark(name='aardvark', col=None):
    parts = [('ell', (-0.06, 0, 0.53), (0.42, 0.2, 0.24)),            # long body
             ('ell', (-0.36, 0, 0.58), (0.25, 0.21, 0.25)),           # high rump: the arched back
             ('ell', (0.27, 0, 0.47), (0.2, 0.165, 0.2)),             # chest, lower than the rump
             ('cap', (0.38, 0, 0.5), (0.56, 0, 0.53), 0.11),          # short thick neck
             ('ell', (0.63, 0, 0.53), (0.13, 0.1, 0.1)),              # head
             ('cap', (0.7, 0, 0.51), (0.86, 0, 0.44), 0.062),         # long tube snout
             ('cap', (0.86, 0, 0.44), (0.97, 0, 0.395), 0.052),
             ('ell', (0.98, 0, 0.39), (0.02, 0.056, 0.052)),         # flat pig-like nose disc
             ('cap', (-0.58, 0, 0.56), (-0.84, 0, 0.32), 0.095),      # thick tail base
             ('cap', (-0.84, 0, 0.32), (-1.08, 0, 0.12), 0.05), ('cap', (-1.08, 0, 0.12), (-1.2, 0, 0.06), 0.028)]
    for s in (-1, 1):
        y = 0.12 * s
        parts += [('cap', (0.25, y, 0.42), (0.27, y, 0.19), 0.072), ('cap', (0.27, y, 0.19), (0.29, y, 0.055), 0.052), ('ell', (0.32, y, 0.035), (0.06, 0.052, 0.032)),
                  ('ell', (-0.38, 0.14 * s, 0.45), (0.18, 0.085, 0.2)), ('cap', (-0.41, 0.14 * s, 0.3), (-0.46, 0.14 * s, 0.08), 0.052),
                  ('ell', (-0.38, 0.14 * s, 0.032), (0.1, 0.052, 0.03))]
    def zone(x, y, z, nz):
        if x > 0.982: return 3
        if 0.16 < x < 0.42 and z < 0.36 and abs(y) > 0.07 and z < 0.36 - 0.6 * max(0.0, 0.12 - abs(y) + 0.07): return 2   # front legs dark up to the elbow
        if -0.65 < x < -0.2 and z < 0.2: return 2                       # hind feet dark
        if x > 0.66 and z < 0.46: return 1
        if nz < -0.45 and -0.4 < x < 0.4: return 1
        if x < -0.9: return 4
        return 0
    B = [('hips', (-0.48, 0, 0.58), (0.0, 0, 0.53), None), ('chest', (0.0, 0, 0.53), (0.36, 0, 0.5), 'hips'),
         ('neck', (0.36, 0, 0.5), (0.58, 0, 0.53), 'chest'), ('head', (0.58, 0, 0.53), (0.99, 0, 0.39), 'neck'),
         ('jaw', (0.72, 0, 0.46), (0.97, 0, 0.37), 'head'),
         ('tail1', (-0.58, 0, 0.56), (-0.84, 0, 0.32), 'hips'), ('tail2', (-0.84, 0, 0.32), (-1.2, 0, 0.06), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y, yh = 0.12 * s, 0.14 * s
        B += [('fu' + sd, (0.25, y, 0.44), (0.27, y, 0.19), 'chest'), ('fl' + sd, (0.27, y, 0.19), (0.29, y, 0.055), 'fu' + sd),
              ('fp' + sd, (0.29, y, 0.055), (0.37, y, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.38, yh, 0.52), (-0.41, yh, 0.3), 'hips'), ('hl' + sd, (-0.41, yh, 0.3), (-0.46, yh, 0.08), 'hu' + sd),
              ('hp' + sd, (-0.46, yh, 0.08), (-0.3, yh, 0.02), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.29, y, 0.055), (0.0, y, 0.2)), ('H' + sd, 'hl' + sd, 2, (-0.46, yh, 0.08), (0.2, yh, 0.3))]
    extra = []
    SK, IN = toon(name + '_ear', APAL[0]), toon(name + '_earin', '#e2a596')
    for s in (-1, 1):       # tall tube ears, standing up and tipped back
        tilt = (s * math.radians(-30), math.radians(-18), 0)            # big leaf ears standing up in a V (aadi ref 01)
        e = prim('uv_sphere', name + '_ear', (0.565, 0.11 * s, 0.75), (0.075, 0.022, 0.19), SK, rot=tilt, segments=32, ring_count=16, col=col); _bake(e)
        outline(e, 0.004); extra.append((e, 'head'))
        i = prim('uv_sphere', name + '_earin', (0.575, 0.124 * s, 0.755), (0.055, 0.012, 0.16), IN, rot=tilt, segments=24, ring_count=12, col=col); _bake(i)
        extra.append((i, 'head'))
    CL = toon(name + '_claw', '#ddd0b6')
    for s, sd in ((1, 'L'), (-1, 'R')):   # big spade claws: 4 on each front foot, 5 smaller on the hind feet
        for k in range(4):
            c = prim('cone', name + '_claw', (0.375, 0.12 * s + (k - 1.5) * 0.024, 0.024), (0.013, 0.011, 0.04), CL, rot=(0, math.radians(100), 0), vertices=12, col=col)
            outline(c, 0.002); extra.append((c, 'fp' + sd))
        for k in range(5):
            c = prim('cone', name + '_hclaw', (-0.27, 0.14 * s + (k - 2) * 0.02, 0.02), (0.009, 0.008, 0.028), CL, rot=(0, math.radians(100), 0), vertices=10, col=col)
            outline(c, 0.0015); extra.append((c, 'hp' + sd))
    ND = toon(name + '_nostril', '#6a3c34')
    for s in (-1, 1):
        n = prim('uv_sphere', name + '_nostril', (1.013, 0.022 * s, 0.39), (0.007, 0.014, 0.016), ND, segments=12, ring_count=8, col=col); extra.append((n, 'head'))
    ao = make_rig(name, parts, zone, APAL, B, Lg, dict(eye=(0.69, 0.078, 0.565), eye_r=0.017, mouth=(0.95, 0, 0.36), lid_line='#2a1c16', brow_gain=1.5, brow_thick=0.28),
                  extra, col=col, res=0.012,
                  meta=dict(family='canine', preset='aardvark', stride=0.42, lift=0.05, swim_depth=0.4, tail='thin'))
    set_expression(ao, 'calm', weight=0.0)
    return _tag(ao)
