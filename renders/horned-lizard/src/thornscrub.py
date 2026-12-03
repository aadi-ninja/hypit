# South Texas thornscrub set pieces (horned lizard film, after Gate 3 critic r1: "the set reads as African savanna").
# Real plants of Texas horned lizard country (TPWD: arid/semi-arid open ground with sparse plants, bunch grass, cactus,
# mesquite, creosote, yucca). Look A: toon + ink, smooth round tubes (no square sections), clustered foliage (no flat discs).
#   mesquite(loc, height, seed, perch=True, perch_dir=(x, y)) -> dict(parts, perch_top=(x, y, z), perch_dir=(x, y, z), perch_r)
#   creosote(loc, radius, seed)      open bush of thin dark stems and small olive leaf clusters (she can hide under its edge)
#   prickly_pear(loc, size, seed)    chains of flat oval pads with pale spine dots
#   yucca(loc, size, seed)           rosette of stiff sword leaves
#   hills(loc, size)                 far dry tan hills
import math, random, bpy, bmesh
from mathutils import Vector, Matrix
from common import toon, outline, prim, disp
from savanna import _tube, _bake

BARK = '#4b3a2e'; MLEAF = ['#a9bb6c', '#b7c47c', '#9aae60']; CLEAF = ['#7f8c45', '#8d9a50']; PAD = ['#7f9d52', '#8aa85c']   # mesquite: light feathery green; creosote: olive

def _clump(name, c, r, mat, col, seed, flat=0.55, ink=0.006):
    rnd = random.Random(seed); o = prim('uv_sphere', name, c, (r, r * rnd.uniform(0.8, 1.0), r * flat), mat, segments=28, ring_count=14, col=col)
    _bake(o); disp(o, 0.18 * r, 0.6 * r); outline(o, ink); o['kind'] = 'set'; return o

def mesquite(loc, height=2.2, seed=4, col=None, perch=True, perch_dir=(0.75, 0.66), dense=1.0):
    rnd = random.Random(seed); L = Vector(loc); h = height; parts = []
    TR = toon('mesq_bark', BARK); LF = [toon('mesq_leaf%d' % i, c) for i, c in enumerate(MLEAF)]
    # two or three twisted, leaning stems from one base (mesquite is a low, multi-trunked, crooked tree)
    tips = []
    for k in range(3):
        a = k * 2.1 + rnd.uniform(-0.4, 0.4); lean = rnd.uniform(0.25, 0.45) * h
        p0 = L + Vector((0.03 * math.cos(a), 0.03 * math.sin(a), -0.05)); p3 = L + Vector((lean * math.cos(a), lean * math.sin(a), h * rnd.uniform(0.72, 0.85)))
        p1 = p0.lerp(p3, 0.33) + Vector((0.08 * math.cos(a + 1.6), 0.08 * math.sin(a + 1.6), 0)); p2 = p0.lerp(p3, 0.66) + Vector((-0.07 * math.cos(a + 1.6), -0.07 * math.sin(a + 1.6), 0.05))
        parts.append(_tube('mesq_stem', [p0, p1, p2, p3], 0.07 * h / 2.2, 0.03 * h / 2.2, TR, col, sides=16)); tips.append((p2, p3, a))
        for j in range(3):                                         # arching side limbs that droop at the ends
            b = p1.lerp(p3, 0.3 + 0.3 * j); aa = a + rnd.uniform(-1.2, 1.2); rr = rnd.uniform(0.35, 0.6) * h / 2.2
            e = b + Vector((rr * math.cos(aa), rr * math.sin(aa), rnd.uniform(0.05, 0.25)))
            parts.append(_tube('mesq_limb', [b, b.lerp(e, 0.5) + Vector((0, 0, 0.08)), e], 0.025 * h / 2.2, 0.008, TR, col, sides=12)); tips.append((b, e, aa))
    # feathery crown: many small airy leaf clumps along the limb ends (bipinnate leaves read as soft, broken, light olive masses)
    for i, (b, e, a) in enumerate(tips):
        for k in range(int((8 if i % 4 == 0 else 6) * dense)):      # many small sprays, gaps between them (feathery, not balls)
            c = e + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.08, 0.16))) * (h / 2.2)
            parts.append(_clump('mesq_leaf', c, rnd.uniform(0.08, 0.14) * h / 2.2, LF[(i + k) % 3], col, seed * 100 + i * 10 + k, flat=0.45, ink=0.004))
    out = dict(parts=parts)
    if perch:                                                      # one low, nearly level, gently curved limb: the hawk's perch
        d = Vector((perch_dir[0], perch_dir[1], 0)).normalized(); b0 = L + Vector((0, 0, h * 0.40)); b1 = b0 + d * 0.95 * h / 2.2 + Vector((0, 0, 0.10))
        mid = b0.lerp(b1, 0.55) + Vector((0, 0, 0.05)); r_mid = 0.045 * h / 2.2
        parts.append(_tube('mesq_perch', [b0 - d * 0.05, b0.lerp(b1, 0.3) + Vector((0, 0, 0.04)), mid, b1], 0.055 * h / 2.2, 0.02, TR, col, sides=16))
        out.update(perch_top=tuple(mid + Vector((0, 0, r_mid * 0.95))), perch_dir=tuple((b1 - b0).normalized()), perch_r=r_mid)
    for p in parts:
        if 'leaf' not in p.name: outline(p, 0.006)
        p['kind'] = 'set'
    return out

def creosote(loc, radius=0.25, seed=1, col=None):
    rnd = random.Random(seed); L = Vector(loc); parts = []; ST = toon('creo_stem', '#5b4a3a'); LF = [toon('creo_leaf%d' % i, c) for i, c in enumerate(CLEAF)]
    h = radius * 1.5
    for k in range(11):                                            # thin stems fanning up and out from the base: open underneath
        a = k * 2.4 + rnd.uniform(-0.3, 0.3); rr = radius * rnd.uniform(0.6, 1.0)
        e = L + Vector((rr * math.cos(a), rr * math.sin(a), h * rnd.uniform(0.7, 1.0)))
        b0 = L + Vector((0.015 * math.cos(a), 0.015 * math.sin(a), -0.01)); parts.append(_tube('creo_stem', [b0, b0.lerp(e, 0.5) + Vector((0, 0, 0.03)), e], 0.008, 0.003, ST, col, sides=8, steps=5))
        outline(parts[-1], 0.0015)
        for j in range(4):                                         # small leaf tufts along the upper stem
            c = L.lerp(e, 0.55 + 0.15 * j) + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), 0.01))
            parts.append(_clump('creo_leaf', c, radius * rnd.uniform(0.08, 0.12), LF[(k + j) % 2], col, seed * 50 + k * 5 + j, flat=0.7, ink=0.0022))
    for p in parts: p['kind'] = 'set'
    return parts

def prickly_pear(loc, size=1.0, seed=2, col=None):
    rnd = random.Random(seed); L = Vector(loc); parts = []; PM = [toon('pear_pad%d' % i, c) for i, c in enumerate(PAD)]; SP = toon('pear_spine', '#efe6c8')
    pads = [(L + Vector((0, 0, 0.11 * size)), 0.0, 0)]
    for k in range(1, 6):
        base, ang, _ = pads[rnd.randrange(len(pads))]; a = ang + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.0)   # pads branch out sideways
        pads.append((base + Vector((0.09 * size * math.sin(a), rnd.uniform(-0.03, 0.03), 0.16 * size * math.cos(a))), a, k))
    for (c, a, k) in pads:
        yaw = rnd.uniform(-0.5, 0.5) + (0.0 if k % 2 == 0 else 0.4)
        o = prim('uv_sphere', 'pear_pad', c, (0.075 * size, 0.022 * size, 0.11 * size), PM[k % 2], rot=(0, a, yaw), segments=24, ring_count=12, col=col)
        _bake(o); outline(o, 0.004); o['kind'] = 'set'; parts.append(o)
        for j in range(6):                                          # pale areoles (spine dots) on both faces
            u, v = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.7, 0.7); s_ = 1 if j % 2 else -1
            R = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(a, 4, 'Y')
            p = c + (R @ Vector((u * 0.075 * size, s_ * 0.02 * size, v * 0.11 * size)))
            d = prim('uv_sphere', 'pear_spine', p, (0.0045 * size,) * 3, SP, segments=6, ring_count=4, col=col); d['kind'] = 'set'; parts.append(d)
    return parts

def yucca(loc, size=1.0, seed=3, col=None):
    rnd = random.Random(seed); L = Vector(loc); bm = bmesh.new(); M = toon('yucca_leaf', '#7b9150')
    for k in range(26):                                             # stiff tapering sword leaves in a rosette
        a = k * 2.399; tilt = 0.15 + 0.9 * (k % 7) / 7; ln = size * rnd.uniform(0.32, 0.45)
        d = Vector((math.sin(tilt) * math.cos(a), math.sin(tilt) * math.sin(a), math.cos(tilt))); side = Vector((-math.sin(a), math.cos(a), 0)) * 0.012 * size
        b = L + Vector((0, 0, 0.02)); t = b + d * ln
        v = [bm.verts.new(b - side), bm.verts.new(b + side), bm.verts.new(b.lerp(t, 0.5) + side * 0.7 + d.cross(side).normalized() * 0.003), bm.verts.new(t), bm.verts.new(b.lerp(t, 0.5) - side * 0.7)]
        bm.faces.new((v[0], v[1], v[2], v[3], v[4]))
    me = bpy.data.meshes.new('yucca'); bm.to_mesh(me); bm.free(); me.materials.append(M)
    o = bpy.data.objects.new('yucca', me); (col or bpy.context.scene.collection).objects.link(o)
    sol = o.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.004 * size; outline(o, 0.002); o['kind'] = 'set'
    return [o]

def hills(loc, size=5.0, col=None):
    parts = []
    for (x, zz, sx, sz, c) in [(-4.0, -0.5, 2.8, 1.1, '#c9b07c'), (0.4, -0.6, 3.0, 1.35, '#bba06c'), (4.2, -0.5, 2.6, 1.2, '#d3bd88')]:
        o = prim('uv_sphere', 'tx_hill', (loc[0] + x * size, loc[1], loc[2] + zz * size), (sx * 1.6 * size, 0.4 * size, sz * 2.0 * size), toon('txhill' + c, c), segments=48, ring_count=20, col=col)
        outline(o, 0.05 * size); o['kind'] = 'set'; parts.append(o)
    return parts

# ======================================================================================================================
# LOOK B v005 (aadi 2026-12-03: "too low poly and low quality ... use bright colours, study the beaver video").
# Beaver palette (refs/beaver_style/style.md): bright saturated greens, lumpy cloud canopies, outlined everything,
# smooth (not faceted) shapes. Merged bmesh pieces keep the object count (and the ink-keying pass) small.
import bmesh as _bm
from savanna import _tube as _tb
BLEAF = ['#6cb252', '#7bc45c', '#5a9e45']; BSHADE = '#4b8a3c'; BTRUNK = '#6b4a32'
CREO = ['#5f9f42', '#74b552', '#86c45c']; PADB = ['#5fae5c', '#74c169', '#68b862']; SPINE_B = '#fff1c2'; FRUIT = '#d2386c'

def _mesh_obj(name, bm, mats, col, ink=0.0, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); o['kind'] = 'set'
    if ink: outline(o, ink)
    return o

def _lobe(bm, c, r, sq, mi, rnd, seg=24, wob=0.06):        # r1c: low wobble (a noisy lobe let the ink hull poke through as cells)
    """one lumpy leaf lobe (a squashed sphere with a soft noisy surface) added to bm"""
    ret = _bm.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=1.0)
    ph = [rnd.uniform(0, 6.3) for _ in range(4)]
    for v in ret['verts']:
        d = v.co.normalized(); k = 1.0 + wob * (math.sin(3 * d.x + ph[0]) * math.sin(3 * d.y + ph[1]) + 0.6 * math.sin(5 * d.z + ph[2]) * math.cos(4 * d.x + ph[3]))
        v.co = Vector((c[0] + d.x * r * k, c[1] + d.y * r * k * sq[0], c[2] + d.z * r * k * sq[1]))
    for f in {f for v in ret['verts'] for f in v.link_faces}: f.material_index = mi

def canopy(name, c, R, seed, col, mats=None, lobes=7, flat=0.62, ink=0.006):
    """a lumpy cloud-shaped canopy (beaver trees): a big core lobe plus smaller lobes round its top and rim, 2-3 greens"""
    rnd = random.Random(seed); mats = mats or [toon('bleaf%d' % i, h) for i, h in enumerate(BLEAF)]; bm = _bm.new(); C = Vector(c)
    _lobe(bm, C, R, (0.95, flat), 2 % len(mats), rnd)
    for k in range(lobes):
        a = k * 2 * math.pi / lobes + rnd.uniform(-0.3, 0.3); up = rnd.uniform(-0.15, 0.55)
        p = C + Vector((math.cos(a) * R * 0.62, math.sin(a) * R * 0.62, up * R * flat))
        _lobe(bm, p, R * rnd.uniform(0.42, 0.6), (0.95, 0.8), (k % 2) if up < 0.3 else 1, rnd)
    for k in range(max(2, lobes // 3)):                             # light top lobes
        p = C + Vector((rnd.uniform(-0.3, 0.3) * R, rnd.uniform(-0.3, 0.3) * R, R * flat * rnd.uniform(0.45, 0.7)))
        _lobe(bm, p, R * rnd.uniform(0.35, 0.5), (0.95, 0.75), 1, rnd)
    return _mesh_obj(name, bm, mats, col, ink)

def mesquite_b(loc, height=2.2, seed=4, col=None, perch=True, perch_dir=(0.75, 0.66), dense=1.0):
    """honey mesquite, beaver-tree look: crooked multi-stem trunk, lumpy layered canopy clusters at the limb ends"""
    rnd = random.Random(seed); L = Vector(loc); h = height; parts = []
    TR = toon('mesqb_bark', BTRUNK); LF = [toon('bleaf%d' % i, c) for i, c in enumerate(BLEAF)]
    tips = []
    for k in range(3):
        a = k * 2.1 + rnd.uniform(-0.4, 0.4); lean = rnd.uniform(0.25, 0.45) * h
        p0 = L + Vector((0.03 * math.cos(a), 0.03 * math.sin(a), -0.05)); p3 = L + Vector((lean * math.cos(a), lean * math.sin(a), h * rnd.uniform(0.72, 0.85)))
        p1 = p0.lerp(p3, 0.33) + Vector((0.08 * math.cos(a + 1.6), 0.08 * math.sin(a + 1.6), 0)); p2 = p0.lerp(p3, 0.66) + Vector((-0.07 * math.cos(a + 1.6), -0.07 * math.sin(a + 1.6), 0.05))
        parts.append(_tb('mesqb_stem', [p0, p1, p2, p3], 0.075 * h / 2.2, 0.03 * h / 2.2, TR, col, sides=18)); tips.append((p3, a, 1.0))
        for j in range(2):
            b = p1.lerp(p3, 0.35 + 0.3 * j); aa = a + rnd.uniform(-1.2, 1.2); rr = rnd.uniform(0.35, 0.6) * h / 2.2
            e = b + Vector((rr * math.cos(aa), rr * math.sin(aa), rnd.uniform(0.1, 0.3)))
            parts.append(_tb('mesqb_limb', [b, b.lerp(e, 0.5) + Vector((0, 0, 0.08)), e], 0.028 * h / 2.2, 0.01, TR, col, sides=12)); tips.append((e, aa, 0.75))
    for i, (e, a, s) in enumerate(tips):                              # layered canopy: one lumpy cluster per limb end, overlapping
        R = rnd.uniform(0.30, 0.40) * h / 2.2 * s * dense ** 0.5
        parts.append(canopy('mesqb_canopy', e + Vector((0, 0, R * 0.25)), R, seed * 31 + i, col, LF, lobes=7, flat=0.6))
    out = dict(parts=parts)
    if perch:
        d = Vector((perch_dir[0], perch_dir[1], 0)).normalized(); b0 = L + Vector((0, 0, h * 0.40)); b1 = b0 + d * 0.95 * h / 2.2 + Vector((0, 0, 0.10))
        mid = b0.lerp(b1, 0.55) + Vector((0, 0, 0.05)); r_mid = 0.045 * h / 2.2
        parts.append(_tb('mesqb_perch', [b0 - d * 0.05, b0.lerp(b1, 0.3) + Vector((0, 0, 0.04)), mid, b1], 0.055 * h / 2.2, 0.02, TR, col, sides=16))
        out.update(perch_top=tuple(mid + Vector((0, 0, r_mid * 0.95))), perch_dir=tuple((b1 - b0).normalized()), perch_r=r_mid)
    for p in parts:
        if 'canopy' not in p.name: outline(p, 0.006)
        p['kind'] = 'set'
    return out

def creosote_b(loc, radius=0.25, seed=1, col=None):
    """creosote bush: open fan of thin stems (she hides under its edge), a crown of small lumpy leaf clusters, yellow flowers"""
    rnd = random.Random(seed); L = Vector(loc); h = radius * 1.5
    ST = toon('creob_stem', '#6b4f38'); LF = [toon('creob_leaf%d' % i, c) for i, c in enumerate(CREO)]; FL = toon('creob_flower', '#fed23d')
    bs = _bm.new(); bl = _bm.new(); bf = _bm.new(); stems = []
    for k in range(13):
        a = k * 2.4 + rnd.uniform(-0.3, 0.3); rr = radius * rnd.uniform(0.55, 1.0)
        e = L + Vector((rr * math.cos(a), rr * math.sin(a), h * rnd.uniform(0.7, 1.0))); b0 = L + Vector((0.015 * math.cos(a), 0.015 * math.sin(a), -0.01))
        stems.append(_tb('creob_stem', [b0, b0.lerp(e, 0.5) + Vector((0, 0, 0.03)), e], 0.009 * radius / 0.25, 0.003, ST, col, sides=8, steps=5))
        for j in range(3):
            c = L.lerp(e, 0.62 + 0.17 * j) + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), 0.015)) * (radius / 0.25)
            _lobe(bl, c, radius * rnd.uniform(0.11, 0.16), (0.95, 0.75), (k + j) % 3, rnd, seg=16, wob=0.06)
            if rnd.random() < 0.45:
                fc = c + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 1.0)).normalized() * radius * 0.12
                r_ = _bm.ops.create_uvsphere(bf, u_segments=8, v_segments=5, radius=0.0075 * radius / 0.25)
                for v in r_['verts']: v.co += fc
    for so in stems: outline(so, 0.0016); so['kind'] = 'set'
    bs.free(); lo = _mesh_obj('creob_leaves', bl, LF, col, ink=0.0026); fo = _mesh_obj('creob_flowers', bf, [FL], col, ink=0.0008)
    return stems + [lo, fo]

def prickly_pear_b(loc, size=1.0, seed=2, col=None):
    """prickly pear: smooth thick oval pads, areoles with real spine clusters, magenta fruit on the top pads"""
    rnd = random.Random(seed); L = Vector(loc); parts = []
    PM = [toon('pearb_pad%d' % i, c) for i, c in enumerate(PADB)]; SP = toon('pearb_spine', SPINE_B); AR = toon('pearb_areole', '#8a6a3c'); FR_ = toon('pearb_fruit', FRUIT)
    pads = [(L + Vector((0, 0, 0.11 * size)), 0.0, 0)]
    for k in range(1, 7):
        base, ang, _ = pads[rnd.randrange(len(pads))]; a = ang + rnd.choice((-1, 1)) * rnd.uniform(0.45, 0.95)
        pads.append((base + Vector((0.09 * size * math.sin(a), rnd.uniform(-0.03, 0.03), 0.16 * size * math.cos(a))), a, k))
    bs = _bm.new(); ba = _bm.new(); bfr = _bm.new()
    for (c, a, k) in pads:
        yaw = rnd.uniform(-0.5, 0.5) + (0.0 if k % 2 == 0 else 0.45)
        o = prim('uv_sphere', 'pearb_pad', c, (0.078 * size, 0.026 * size, 0.112 * size), PM[k % 3], rot=(0, a, yaw), segments=32, ring_count=16, col=col)
        _bake(o); outline(o, 0.004); o['kind'] = 'set'; parts.append(o)
        R = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(a, 4, 'Y')
        for j in range(14):                                          # areoles on both faces, each with 2-3 pale spines
            u, v = rnd.uniform(-0.75, 0.75), rnd.uniform(-0.8, 0.8)
            if u * u + v * v > 0.75: continue
            s_ = 1 if j % 2 else -1; nrm = (R @ Vector((0, s_, 0))).normalized()
            p = c + (R @ Vector((u * 0.078 * size, s_ * 0.026 * size * math.sqrt(max(0.0, 1 - u * u - v * v)), v * 0.112 * size)))
            r_ = _bm.ops.create_uvsphere(ba, u_segments=6, v_segments=4, radius=0.0035 * size)
            for vv in r_['verts']: vv.co = p + Vector((vv.co.x, vv.co.y, vv.co.z))
            for sp in range(rnd.choice((2, 3))):
                dd = (nrm + Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.2, 0.8)))).normalized(); ln = 0.016 * size * rnd.uniform(0.8, 1.2)
                r_ = _bm.ops.create_cone(bs, cap_ends=True, segments=5, radius1=0.0011 * size, radius2=0.0, depth=ln)
                q = Vector((0, 0, 1)).rotation_difference(dd)
                for vv in r_['verts']: vv.co = p + q @ (vv.co + Vector((0, 0, ln / 2)))
        if k >= 3 and rnd.random() < 0.7:                            # tunas along the top rim
            for t in range(rnd.choice((2, 3))):
                q_ = c + (R @ Vector(((t - 1) * 0.045 * size, 0, 0.112 * size * 0.95)))
                r_ = _bm.ops.create_uvsphere(bfr, u_segments=12, v_segments=8, radius=1.0)
                for vv in r_['verts']: vv.co = q_ + Vector((vv.co.x * 0.016, vv.co.y * 0.016, vv.co.z * 0.024 + 0.02)) * size
    parts += [_mesh_obj('pearb_spines', bs, [SP], col), _mesh_obj('pearb_areoles', ba, [AR], col), _mesh_obj('pearb_fruit', bfr, [FR_], col, ink=0.002)]
    return parts

def tufts(name, pts, col, colors=('#e8d07c', '#d9bd62', '#c8ab52', '#9dcf68', '#86bb55'), ink=0.0008):
    """grass tufts as one mesh: pts = [(x, y, z, height, colour index)]; each tuft 7-12 curved tapering blades"""
    rnd = random.Random(len(pts)); bm = _bm.new()
    for (x, y, z, hh, ci) in pts:
        for b in range(rnd.randint(7, 12)):
            a = rnd.uniform(0, 2 * math.pi); tilt = rnd.uniform(0.1, 0.6); ln = hh * rnd.uniform(0.6, 1.0); w = hh * 0.06
            d = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-math.sin(a), math.cos(a), 0)) * w
            base = Vector((x, y, z)) + d * hh * 0.08 * rnd.random()
            m1 = base + d * ln * math.sin(tilt) * 0.4 + Vector((0, 0, ln * 0.55)); tip = base + d * ln * math.sin(tilt) * 1.2 + Vector((0, 0, ln * math.cos(tilt * 0.8)))
            vs = [bm.verts.new(base - sd), bm.verts.new(base + sd), bm.verts.new(m1 + sd * 0.6), bm.verts.new(m1 - sd * 0.6), bm.verts.new(tip)]
            f1 = bm.faces.new((vs[0], vs[1], vs[2], vs[3])); f2 = bm.faces.new((vs[3], vs[2], vs[4]))
            f1.material_index = f2.material_index = ci
    o = _mesh_obj(name, bm, [toon('tuft%d' % i, c) for i, c in enumerate(colors)], col, smooth=False)
    s = o.modifiers.new('thick', 'SOLIDIFY'); s.thickness = 0.0012
    if ink: outline(o, ink)
    return o

def twigs(name, pts, col):
    """dry twigs lying on the ground (one mesh): pts = [(x, y, length, angle)]"""
    rnd = random.Random(len(pts)); bm = _bm.new()
    for (x, y, ln, a) in pts:
        segs = [Vector((x, y, 0.004))]
        for k in range(3): a += rnd.uniform(-0.5, 0.5); segs.append(segs[-1] + Vector((math.cos(a), math.sin(a), 0)) * ln / 3)
        for p0, p1 in zip(segs[:-1], segs[1:]):
            d = p1 - p0; r_ = _bm.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0022, radius2=0.0016, depth=d.length)
            q = Vector((0, 0, 1)).rotation_difference(d.normalized())
            for v in r_['verts']: v.co = p0.lerp(p1, 0.5) + q @ v.co
        if rnd.random() < 0.5:
            b = segs[1]; e = b + Vector((math.cos(a + 1.0), math.sin(a + 1.0), 0)) * ln * 0.3
            r_ = _bm.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0014, radius2=0.0008, depth=(e - b).length); q = Vector((0, 0, 1)).rotation_difference((e - b).normalized())
            for v in r_['verts']: v.co = b.lerp(e, 0.5) + q @ v.co
    return _mesh_obj(name, bm, [toon('twig', '#7a5a3e')], col, ink=0.0012)

def rocks_b(name, pts, col, mats):
    """smooth rounded rocks (one mesh): pts = [(x, y, r, mat_index)]"""
    rnd = random.Random(len(pts)); bm = _bm.new()
    for (x, y, r, mi) in pts:
        ret = _bm.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=1.0); ph = [rnd.uniform(0, 6.3) for _ in range(3)]
        sx, sy, sz = rnd.uniform(0.9, 1.3), rnd.uniform(0.75, 1.0), rnd.uniform(0.55, 0.75); rot = Matrix.Rotation(rnd.uniform(0, 6.3), 3, 'Z')
        for v in ret['verts']:
            d = v.co.normalized(); k = 1 + 0.10 * math.sin(2 * d.x + ph[0]) * math.sin(2 * d.y + ph[1]) + 0.06 * math.sin(3 * d.z + ph[2])
            v.co = Vector((x, y, r * sz * 0.35)) + rot @ Vector((d.x * sx, d.y * sy, d.z * sz)) * r * k
        for f in {f for v in ret['verts'] for f in v.link_faces}: f.material_index = mi
    return _mesh_obj(name, bm, mats, col, ink=0.003)

def hills_ring(col, R0=140.0):
    """distant hills all round the horizon: soft green ridges and warm mesas, paler than the foreground (colour fade, no fog)"""
    rnd = random.Random(77); parts = []
    for i in range(22):
        a = i * 2 * math.pi / 22 + rnd.uniform(-0.08, 0.08); R = R0 * rnd.uniform(0.9, 1.4)
        c = ('#a6d796', '#99cc89', '#b2dca0', '#ead0a0', '#e4c18e')[i % 5]
        sx, sz = rnd.uniform(28, 48), rnd.uniform(9, 20) * (0.8 if c.startswith('#e') else 1.0)
        o = prim('uv_sphere', 'tx_hill', (R * math.sin(a), R * math.cos(a), -sz * 0.35), (sx, 12.0, sz), toon('hillb' + c, c), rot=(0, 0, -a), segments=40, ring_count=16, col=col)
        _bake(o); outline(o, 0.35); o['kind'] = 'set'; o.visible_shadow = False; parts.append(o)
    return parts
