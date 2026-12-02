# African savanna set pieces (added for "porcupine vs leopard", 2026-12-02). Look A: toon + ink, beaver-style colours.
#   build('acacia', loc, height=2.6, radius=1.5, seed=0)      -> umbrella thorn tree: dark forked trunk, flat layered canopy,
#        one strong low horizontal branch (a leopard can lie on it: returns group with g['branch'] = (x, y, z) world point)
#   build('termite_mound', loc, height=0.9, seed=0)          -> red-ochre mound with chimneys
#   build('kopje', loc, size=1.0, seed=0)                    -> a pile of rounded granite boulders (the rock pile)
#   build('drygrass', x0=,x1=,y0=,y1=, z=0, height=0.34, density=30, colors=None, seed=0, clip=None) -> ONE mesh of grass clumps
#   build('cutaway', x0,x1,y0,y1, top=0, bottom=-2.4)        -> savanna soil block (red-brown laterite strata, no ink on cuts)
#   build('hills', loc, size=1.0)                            -> far savanna hills (olive and gold)
import math, random, bmesh, bpy
from mathutils import Vector, noise
from common import toon, outline, prim, disp, group, parent_all, box
from ground import bands_mat
VARIANTS = ('acacia', 'termite_mound', 'kopje', 'drygrass', 'cutaway', 'hills')
GRASS = ['#dcc879', '#cdb968', '#bfbb6c', '#e6d48e']        # pale dry-season straw with some olive (r3: the orange leopard sank into gold grass)
TOP = '#c7b452'                                              # ground top (dry grass lid)
STRATA = [(-9.0, '#b7774a'), (-2.2, '#c98d5c'), (-1.6, '#e0b07c'), (-1.45, '#c98d5c'), (-0.95, '#d9a06a'),
          (-0.6, '#ecc796'), (-0.5, '#d39660'), (-0.12, '#b97a4c')]          # beaver-bright laterite with pale stripes (r3: too dark)

def _cyl(name, a, b, r0, r1, mat, col, sides=16):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    o = prim('cone' if r1 < 1e-4 else 'cylinder', name, (a + b) / 2, (r0, r0, L / 2), mat, rot=Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler(), vertices=sides, col=col)
    if r1 >= 1e-4 and r1 != r0:                    # taper: scale the top ring
        for v in o.data.vertices:
            if v.co.z > 0: v.co.x *= r1 / r0; v.co.y *= r1 / r0
    return o

def build(variant, loc=(0, 0, 0), height=None, radius=None, size=1.0, seed=0, x0=-1, x1=1, y0=-1, y1=1, z=0.0, density=30,
          colors=None, clip=None, top=0.0, bottom=-2.4, col=None, seg=4, blades=9):
    rnd = random.Random(seed)
    if variant == 'acacia':
        h = height or 2.6; R = radius or 1.5; g = group('acacia', loc, col); parts = []
        TR = toon('acaciabark', '#4a3326'); LF = [toon('acacialeaf#5f9a3a', '#5f9a3a'), toon('acacialeaf#74ad45', '#74ad45')]
        # trunk forks at ~45% height into 3 limbs that spread up and out to the flat crown
        fork = Vector((0.05, 0, h * 0.45))
        parts.append(_cyl('trunk', (0, 0, -0.05), fork, 0.075 * h / 2.6, 0.06 * h / 2.6, TR, col))
        tips = []
        for k in range(3):
            a = k * 2.2 + rnd.uniform(-0.3, 0.3); tip = Vector((math.cos(a) * R * 0.55, math.sin(a) * R * 0.45, h * rnd.uniform(0.86, 0.95)))
            mid = fork.lerp(tip, 0.5) + Vector((0, 0, 0.12)); tips.append(tip)
            q1 = fork.lerp(mid, 0.55) + Vector((0, 0, 0.05)); q2 = mid.lerp(tip, 0.5) + Vector((0, 0, 0.06))   # r3: curved limbs (were two straight sticks)
            parts += [_cyl('limb', fork, q1, 0.05 * h / 2.6, 0.045 * h / 2.6, TR, col), _cyl('limb', q1, q2, 0.045 * h / 2.6, 0.035 * h / 2.6, TR, col),
                      _cyl('limb', q2, tip, 0.035 * h / 2.6, 0.022 * h / 2.6, TR, col)]
        # the low horizontal branch (leopard perch), facing -y (toward the camera side), slightly rising
        b0 = Vector((0.02, -0.02, h * 0.36)); b1 = Vector((R * 0.85, -R * 0.25, h * 0.42))
        parts.append(_cyl('perch', b0, b1, 0.055 * h / 2.6, 0.03 * h / 2.6, TR, col)); g['branch'] = tuple(Vector(loc) + b0.lerp(b1, 0.55))
        g['branch_dir'] = tuple((b1 - b0).normalized())
        for k in range(5):                         # flat layered canopy pads (umbrella)
            a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, R * 0.45); zz = h * rnd.uniform(0.93, 1.02)
            rr = R * rnd.uniform(0.45, 0.65); c = prim('uv_sphere', 'canopy', (math.cos(a) * d, math.sin(a) * d * 0.8, zz), (rr, rr * 0.9, rr * 0.16),
                                                       LF[k % 2], segments=40, ring_count=16, col=col)
            disp(c, 0.05 * R, 0.25 * R); outline(c, 0.012); parts.append(c)
        top_ = prim('uv_sphere', 'canopy', (0, 0, h * 1.04), (R * 0.75, R * 0.65, R * 0.15), LF[0], segments=48, ring_count=16, col=col)
        disp(top_, 0.04 * R, 0.25 * R); outline(top_, 0.012); parts.append(top_)
        for p in parts:
            if 'canopy' not in p.name: outline(p, 0.008)
            p['kind'] = 'set'
        return parent_all(parts, g)
    if variant == 'termite_mound':
        h = height or 0.9; g = group('termite', loc, col); parts = []; M = toon('termite', '#b5653a')
        b = prim('cone', 'termite', (0, 0, h * 0.5), (h * 0.42, h * 0.36, h * 0.5), M, vertices=14, col=col); disp(b, 0.05 * h, 0.2 * h); parts.append(b)
        for k in range(3):
            a = k * 2.1 + 0.4; hh = h * rnd.uniform(0.45, 0.8)
            c = prim('cone', 'chimney', (math.cos(a) * h * 0.18, math.sin(a) * h * 0.15, hh * 0.5 + h * 0.25), (h * 0.12, h * 0.12, hh * 0.5), M, vertices=10, col=col)
            disp(c, 0.02 * h, 0.1 * h); parts.append(c)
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
        for c in cols: me.materials.append(toon('dryblade' + c, c))
        outline(o, 0.002); o['kind'] = 'set'; return o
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
