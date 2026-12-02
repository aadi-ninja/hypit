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
