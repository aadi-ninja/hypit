# African savanna set pieces (added for "porcupine vs leopard", 2026-12-02). Look A: toon + ink, beaver-style colours.
#   build('acacia', loc, height=2.6, radius=1.5, seed=0)      -> umbrella thorn tree: dark forked trunk, flat layered canopy,
#        one strong low horizontal branch (a leopard can lie on it: returns group with g['branch'] = (x, y, z) world point)
#   build('termite_mound', loc, height=0.9, seed=0)          -> red-ochre mound with chimneys
#   build('kopje', loc, size=1.0, seed=0)                    -> a pile of rounded granite boulders (the rock pile)
#   build('drygrass', x0=,x1=,y0=,y1=, z=0, height=0.34, density=30, colors=None, seed=0, clip=None) -> ONE mesh of grass clumps
#   build('cutaway', x0,x1,y0,y1, top=0, bottom=-2.4)        -> savanna soil block (red-brown laterite strata, no ink on cuts)
#   build('hills', loc, size=1.0)                            -> far savanna hills (olive and gold)
import math, random, bmesh, bpy
from mathutils import Vector, Matrix, noise
from common import toon, outline, prim, disp, group, parent_all, box
from ground import bands_mat
VARIANTS = ('acacia', 'termite_mound', 'kopje', 'drygrass', 'cutaway', 'hills')
GRASS = ['#b4bd6c', '#a3b25e', '#c2c47a', '#99aa58']        # r4: green-gold savanna like the leopard photos (a real golden-tan leopard sank into straw grass)
TOP = '#c7b452'                                              # ground top (dry grass lid)
STRATA = [(-9.0, '#b7774a'), (-2.2, '#c98d5c'), (-1.6, '#e0b07c'), (-1.45, '#c98d5c'), (-0.95, '#d9a06a'),
          (-0.6, '#ecc796'), (-0.5, '#d39660'), (-0.12, '#b97a4c')]          # beaver-bright laterite with pale stripes (r3: too dark)

def _bake(o):
    """bake object scale into the mesh so the inverted-hull ink keeps an even width (squashed primitives lost their ink)"""
    o.data.transform(Matrix.Diagonal((*o.scale, 1.0))); o.scale = (1, 1, 1); return o

def _cyl(name, a, b, r0, r1, mat, col, sides=16):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    o = prim('cone' if r1 < 1e-4 else 'cylinder', name, (a + b) / 2, (r0, r0, L / 2), mat, rot=Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler(), vertices=sides, col=col)
    if r1 >= 1e-4 and r1 != r0:                    # taper: scale the top ring
        for v in o.data.vertices:
            if v.co.z > 0: v.co.x *= r1 / r0; v.co.y *= r1 / r0
    return o

def _tube(name, pts, r0, r1, mat, col, sides=14, steps=8):
    """smooth tapered branch through control points (Catmull-Rom, parallel-transported rings): no straight segments or elbows"""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    C = []
    for i in range(1, len(P) - 2):
        for k in range(steps):
            t = k / steps; p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            C.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    C.append(P[-2])
    bm = bmesh.new(); rings = []; n = len(C)
    d = (C[1] - C[0]).normalized(); a = d.orthogonal().normalized()
    for i, c in enumerate(C):
        dn = (C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized()
        a = (a - dn * a.dot(dn)).normalized(); b = dn.cross(a)
        r = r0 + (r1 - r0) * (i / (n - 1))
        rings.append([bm.verts.new(c + (a * math.cos(2 * math.pi * j / sides) + b * math.sin(2 * math.pi * j / sides)) * r) for j in range(sides)])
    for i in range(n - 1):
        for j in range(sides): bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); return o

def build(variant, loc=(0, 0, 0), height=None, radius=None, size=1.0, seed=0, x0=-1, x1=1, y0=-1, y1=1, z=0.0, density=30,
          colors=None, clip=None, top=0.0, bottom=-2.4, col=None, seg=4, blades=9, ink=0.002, perch=False, emit=False):
    rnd = random.Random(seed)
    if variant == 'acacia':
        h = height or 2.6; R = radius or 1.5; g = group('acacia', loc, col); parts = []
        TR = toon('acaciabark', '#4a3326'); LF = [toon('acacialeaf#5f9a3a', '#5f9a3a'), toon('acacialeaf#74ad45', '#74ad45')]
        # trunk forks at ~45% height into 3 limbs that spread up and out to the flat crown
        fork = Vector((0.05, 0, h * 0.45))
        parts.append(_tube('trunk', [(0, 0, -0.05), (0.02, 0, h * 0.2), fork], 0.078 * h / 2.6, 0.062 * h / 2.6, TR, col))
        tips = []
        for k in range(3):                         # r3 (aadi: low poly): each limb one smooth curved tube from the fork to the crown
            a = k * 2.2 + rnd.uniform(-0.3, 0.3); tip = Vector((math.cos(a) * R * 0.55, math.sin(a) * R * 0.45, h * rnd.uniform(0.86, 0.95)))
            mid = fork.lerp(tip, 0.5) + Vector((0, 0, 0.12)); tips.append(tip)
            parts.append(_tube('limb', [fork - Vector((0, 0, 0.08)), fork.lerp(mid, 0.5) + Vector((0, 0, 0.04)), mid, mid.lerp(tip, 0.55) + Vector((0, 0, 0.05)), tip],
                               0.055 * h / 2.6, 0.02 * h / 2.6, TR, col))
        # the low branch (leopard perch), facing -y (toward the camera side): gently curved and rising, not a straight bar
        b0 = Vector((0.02, -0.02, h * 0.36)); b1 = Vector((R * 0.85, -R * 0.25, h * 0.42))
        bm_ = b0.lerp(b1, 0.5) + Vector((0, -0.04, 0.035))
        if perch: parts.append(_tube('perch', [b0 - (b1 - b0).normalized() * 0.04, b0.lerp(b1, 0.25) + Vector((0, -0.01, 0.02)), bm_, b0.lerp(b1, 0.8) + Vector((0, -0.02, 0.01)), b1 + Vector((0, 0, 0.05))],
                           0.058 * h / 2.6, 0.022 * h / 2.6, TR, col))
        g['branch'] = tuple(Vector(loc) + bm_)
        g['branch_dir'] = tuple((b1 - b0).normalized())
        for k in range(5):                         # flat layered canopy pads (umbrella)
            a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, R * 0.45); zz = h * rnd.uniform(0.93, 1.02)
            rr = R * rnd.uniform(0.45, 0.65); c = prim('uv_sphere', 'canopy', (math.cos(a) * d, math.sin(a) * d * 0.8, zz), (rr, rr * 0.9, rr * 0.16),
                                                       LF[k % 2], segments=40, ring_count=16, col=col); _bake(c)
            disp(c, 0.05 * R, 0.25 * R); outline(c, 0.012); parts.append(c)
        top_ = prim('uv_sphere', 'canopy', (0, 0, h * 1.04), (R * 0.75, R * 0.65, R * 0.15), LF[0], segments=48, ring_count=16, col=col); _bake(top_)
        disp(top_, 0.04 * R, 0.25 * R); outline(top_, 0.012); parts.append(top_)
        for p in parts:
            if 'canopy' not in p.name: outline(p, 0.008)
            p['kind'] = 'set'
        return parent_all(parts, g)
    if variant == 'termite_mound':
        h = height or 0.9; g = group('termite', loc, col); parts = []; M = toon('termite', '#b5653a')
        # r4 (critic: faceted spikes, no ink): smooth dense domes, scale baked so the ink shows
        b = _bake(prim('uv_sphere', 'termite', (0, 0, h * 0.3), (h * 0.42, h * 0.36, h * 0.7), M, segments=32, ring_count=16, col=col))
        for v in b.data.vertices:
            if v.co.z < 0: v.co.z *= 0.45                      # flat base, tall pointed-ish top
            else: v.co.x *= 1 - 0.35 * v.co.z / (h * 0.7); v.co.y *= 1 - 0.35 * v.co.z / (h * 0.7)
        disp(b, 0.03 * h, 0.2 * h); parts.append(b)
        for k in range(3):
            a = k * 2.1 + 0.4; hh = h * rnd.uniform(0.45, 0.8)
            c = _bake(prim('uv_sphere', 'chimney', (math.cos(a) * h * 0.18, math.sin(a) * h * 0.15, hh * 0.5 + h * 0.25), (h * 0.1, h * 0.1, hh * 0.55), M, segments=20, ring_count=12, col=col))
            disp(c, 0.015 * h, 0.1 * h); parts.append(c)
        for p in parts: outline(p, 0.01); p['kind'] = 'set'
        return parent_all(parts, g)
    if variant == 'kopje':
        g = group('kopje', loc, col); parts = []
        for k, (dx, dy, s) in enumerate(((0, 0, 0.55), (0.55, 0.15, 0.4), (-0.5, 0.2, 0.42), (0.2, 0.45, 0.35), (0.25, -0.1, 0.28), (-0.15, -0.05, 0.3))):
            s *= size; c_ = rnd.choice(['#a89f93', '#b5aa9b', '#9b938a'])
            zz = s * 0.45 + (0.35 * size if k == 4 else 0.0)
            b = prim('uv_sphere', 'kopje_rock', (dx * size, dy * size, zz), (s, s * rnd.uniform(0.75, 0.95), s * rnd.uniform(0.6, 0.8)), toon('kopje' + c_, c_), segments=16, ring_count=10, col=col)
            disp(b, 0.12 * s, 0.7 * s); outline(b, 0.01 * size); b['kind'] = 'set'; parts.append(b)
        return parent_all(parts, g)
    if variant == 'drygrass':
        cols = colors or GRASS; bm = bmesh.new(); n = int((x1 - x0) * (y1 - y0) * density); hgt = height or 0.34
        for _ in range(n):
            cx, cy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if clip is not None and math.hypot(cx - clip[0], cy - clip[1]) < clip[2]: continue
            h = hgt * rnd.uniform(0.6, 1.2)
            for b_ in range(blades):                  # r3 (aadi: grass looked low poly): curved, tapering blades in `seg` segments
                a = rnd.uniform(0, 2 * math.pi); lean = rnd.uniform(0.15, 0.5); w = 0.008; hh = h * rnd.uniform(0.75, 1.0)
                bx, by = cx + 0.025 * math.cos(a), cy + 0.025 * math.sin(a)
                ca, sa = math.cos(a), math.sin(a); mi = rnd.randrange(len(cols)); prev = None
                for j in range(seg + 1):
                    t = j / seg; ww = w * (1 - t) ** 0.8; off = lean * hh * t * t      # bends over more toward the tip
                    c_ = Vector((bx + off * ca, by + off * sa, z - 0.01 + hh * t * (1 - 0.25 * lean * t)))
                    if j == seg: ring = [bm.verts.new(c_)]
                    else: ring = [bm.verts.new(c_ + Vector((-ww * sa, ww * ca, 0))), bm.verts.new(c_ + Vector((ww * sa, -ww * ca, 0))), bm.verts.new(c_ + Vector((ww * 0.8 * ca, ww * 0.8 * sa, 0)))]
                    if prev is not None:
                        for i in range(3):
                            q = (prev[i], prev[(i + 1) % 3], ring[(i + 1) % len(ring)], ring[i % len(ring)]) if len(ring) == 3 else (prev[i], prev[(i + 1) % 3], ring[0])
                            bm.faces.new(q).material_index = mi
                    prev = ring
        me = bpy.data.meshes.new('drygrass'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('drygrass', me); (col or bpy.context.scene.collection).objects.link(o)
        for c in cols: me.materials.append(toon('dryblade' + c + ('e' if emit else ''), c, emit=emit))   # emit: flat, never falls into the dark ramp tone (r6: near-black band at night)
        if ink: outline(o, ink)
        o['kind'] = 'set'; return o
    if variant == 'cutaway':
        bands = STRATA + [(top - 0.04, TOP)]
        o = box('savanna_soil', x0, x1, y0, y1, bottom, top, [bands_mat('savbands_%.2f' % top, bands, bottom, top + 0.02, warp=0.03)], col)
        o['kind'] = 'set'; return o
    if variant == 'hills':
        g = group('sav_hills', loc, col); parts = []
        for (x, zz, sx, sz, c) in [(-4.0, -0.5, 2.8, 1.2, '#b9b860'), (0.4, -0.6, 3.0, 1.5, '#a8ad5a'), (4.2, -0.5, 2.6, 1.3, '#c2bd68')]:
            parts.append(prim('uv_sphere', 'savhill', (x * size, 0, zz * size), (sx * 1.6 * size, 0.4 * size, sz * 2.0 * size), toon('savhill' + c, c), segments=32, ring_count=16, col=col))
        for p in parts: outline(p, 0.05 * size); p['kind'] = 'set'
        return parent_all(parts, g)
    raise ValueError(variant)
