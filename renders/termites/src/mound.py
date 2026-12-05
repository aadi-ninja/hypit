# Termite film: the Macrotermes mound (aadi's refs 06/07: a tall red-laterite "cathedral" of fused, fluted spires with
# deep vertical grooves, a few dark holes low on the sides, a worn dirt apron at the base), plus its cutaway.
#   spire(name, H=5.5, seed=3, cut=False, col=None) -> mesh object (metres). cut=True: front half removed (y < 0),
#        showing the inside: nest ball with fungus-comb galleries, royal chamber, central chimney, wall air channels,
#        cellar and deep well tunnels down to the wet soil (soil block built separately: cut_soil()).
#   cut_soil(name, depth=4.0, w=6.0, col=None)      -> the soil block under the cutaway (strata, wet band at the bottom)
#   combs(name, centre, size, seed, col=None)       -> a fungus comb: a lumpy grey-tan sponge with many round cells
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs')):
    if p not in sys.path: sys.path.insert(0, p)
from common import toon, outline, prim
from rigbase import blob_mesh

LAT = '#b8552c'       # red laterite (ref 07), slightly lighter than the photo for the bru3D palette
LAT_IN = '#8f3f22'    # inside walls of tunnels and rooms
CUT = '#c4683b'
CHUNK = None                 # (angle rad, z0, z1, depth): the storm washes a chunk of the tower away (keyframes v2)
FLUTE, NFL = 0.2, 15         # deeper vertical grooves (v2; look board had 0.13 x 13)       # cut face
COMB = '#cdb48a'; COMB_DK = '#9b8160'; FUNGUS = '#f4efe2'

COLUMNS = [  # (angle deg, distance from axis, base radius, height fraction): fused organ-pipe spires (refs 06/07).
             # keyframes v2: more, thinner columns with clearly separate tips (aadi look-board weak spot: "more separate spires")
    (95, 0.15, 0.72, 1.0), (30, 0.72, 0.46, 0.82), (150, 0.8, 0.44, 0.9), (210, 0.75, 0.48, 0.66), (265, 0.7, 0.48, 0.76),
    (330, 0.8, 0.44, 0.6), (60, 1.1, 0.34, 0.5), (180, 1.18, 0.32, 0.44), (300, 1.12, 0.34, 0.4), (240, 1.2, 0.32, 0.33),
    (120, 0.55, 0.36, 0.7), (0, 0.5, 0.36, 0.55), (350, 1.2, 0.28, 0.27), (110, 1.25, 0.27, 0.3)]

def _radius(th, z, H, cols):
    """outer radius of the union of tapered spire columns along the ray at angle th, height z (0 if no column there)"""
    best = 0.0
    for (a, d, r0, hc) in cols:
        if z >= hc: continue
        t = z / hc; rho = r0 * (1 - t) ** 0.55 + 0.03
        dl = d * (1 - 0.3 * t)                                   # spires lean in toward the centre as they rise
        da = th - a; s_ = dl * math.sin(da)
        if rho > abs(s_):
            best = max(best, dl * math.cos(da) + math.sqrt(rho * rho - s_ * s_))
    return best

def _cols(H, seed):
    rnd = random.Random(seed); k = H / 5.5
    return [(math.radians(a + rnd.uniform(-6, 6)), d * k, r0 * k, H * hf * rnd.uniform(0.95, 1.04)) for a, d, r0, hf in COLUMNS]

def spire(name='mound', H=5.5, seed=3, cut=False, col=None, nt=220, nz=130, grooves=True):
    """the cathedral mound as a radial surface: union of fused spires, deep vertical flutes, low lumps.
    cut=True keeps only y >= 0 and closes it with a flat cut face (inside drawn on it by cut_face_decals())."""
    k = H / 5.5; cols = _cols(H, seed)
    th0, th1 = (0.0, math.pi) if cut else (0.0, 2 * math.pi)
    nT = nt // 2 + 1 if cut else nt
    zs = [H * 1.02 * (i / (nz - 1)) ** 1.15 for i in range(nz)]
    bm = bmesh.new(); grid = []
    for i, z in enumerate(zs):
        row = []
        for j in range(nT):
            th = th0 + (th1 - th0) * j / (nT - 1 if cut else nT)
            r = _radius(th, z, H, cols)
            if z < 0.5 * k: r += (0.5 * k - z) * 0.9                # flared skirt into the ground
            if r > 0:
                fl = 1 - FLUTE * (0.5 + 0.5 * math.cos(th * NFL + 1.5 * noise.noise(Vector((math.cos(th), math.sin(th), z * 0.3 + seed)))))
                r *= fl * (1 + 0.05 * noise.noise(Vector((math.cos(th) * 2, math.sin(th) * 2, z * 1.2 + seed))))
                r *= _chunk(th, z)
            row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), z - 0.05)))
        grid.append(row)
    for i in range(nz - 1):
        for j in range(nT - 1 if cut else nT):
            j2 = (j + 1) % nT
            bm.faces.new((grid[i][j], grid[i][j2], grid[i + 1][j2], grid[i + 1][j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(toon(name + '_lat', LAT))
    outline(o, 0.012 * k)
    if cut:      # flat cut face at y = 0 (no ink): the section outline at th=0 (x>0) and th=pi (x<0)
        pts = [(_radius(0.0, z, H, cols) + (max(0, 0.5 * k - z) * 0.9), z) for z in zs]
        ptsL = [(-(_radius(math.pi, z, H, cols) + (max(0, 0.5 * k - z) * 0.9)), z) for z in zs]
        poly = [(x * 0.985, z - 0.05) for x, z in pts if x > 0.01] + [(x * 0.985, z - 0.05) for x, z in reversed(ptsL) if x < -0.01]
        bm = bmesh.new(); vs = [bm.verts.new((x, 0.0, z)) for x, z in poly]
        es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
        fm = bpy.data.meshes.new(name + '_face'); bm.to_mesh(fm); bm.free()
        f = bpy.data.objects.new(name + '_face', fm); (col or bpy.context.scene.collection).objects.link(f)
        fm.materials.append(toon(name + '_cut', CUT)); f['kind'] = 'set'
    HM = toon('mound_hole', '#3a1a0e'); rnd = random.Random(seed + 1)
    for _ in range(6):        # dark openings low on the outside (ref 06)
        a = rnd.uniform(0.2, math.pi - 0.2) if cut else rnd.uniform(0, 2 * math.pi); z = rnd.uniform(0.4, 1.4) * k
        r = _radius(a, z, H, cols) + max(0, 0.5 * k - z) * 0.9
        if r <= 0: continue
        n = Vector((math.cos(a), math.sin(a), 0))
        h = prim('uv_sphere', name + '_hole', n * (r * 0.93) + Vector((0, 0, z - 0.05)), (0.035, 0.1 * k, 0.15 * k), HM, segments=20, ring_count=10, col=col)
        h.rotation_euler = (0, 0, a); h['kind'] = 'set'
    if grooves: groove_lines(name, H, seed, cols, k, cut, col)
    o['kind'] = 'set'
    return o

def _rfull(th, z, H, cols, k, seed):
    r = _radius(th, z, H, cols)
    if z < 0.5 * k: r += (0.5 * k - z) * 0.9
    if r <= 0: return 0.0
    fl = 1 - FLUTE * (0.5 + 0.5 * math.cos(th * NFL + 1.5 * noise.noise(Vector((math.cos(th), math.sin(th), z * 0.3 + seed)))))
    return r * fl * (1 + 0.05 * noise.noise(Vector((math.cos(th) * 2, math.sin(th) * 2, z * 1.2 + seed)))) * _chunk(th, z)

def _chunk(th, z):
    if not CHUNK: return 1.0
    a, z0, z1, dp = CHUNK; da = abs((th - a + math.pi) % (2 * math.pi) - math.pi)
    if da > 0.75 or z < z0 or z > z1: return 1.0
    u = 1 - da / 0.75; v = math.sin(math.pi * (z - z0) / (z1 - z0))
    return 1 - dp * (u * u * (3 - 2 * u)) * v ** 0.6

def groove_lines(name, H, seed, cols, k, cut, col):
    """thin dark ink lines down the bottom of each flute (inner line detail, lessons-look-quality rule 2)"""
    from cast import _tube_mesh
    INK = toon(name + '_groove', '#5a2412'); out = []
    for m in range(NFL):
        seg = []; last = None
        for i in range(70):
            z = 0.25 * k + (H * 0.97 - 0.25 * k) * i / 69
            th = math.pi * (2 * m + 1) / NFL
            for _ in range(4):
                n = noise.noise(Vector((math.cos(th), math.sin(th), z * 0.3 + seed)))
                th = (math.pi * (2 * m + 1) - 1.5 * n) / NFL
            if cut and not (0.08 < th % (2 * math.pi) < math.pi - 0.08): r = 0.0
            else: r = _rfull(th, z, H, cols, k, seed)
            p = Vector((r * 1.004 * math.cos(th), r * 1.004 * math.sin(th), z - 0.05)) if r > 0.05 else None
            if p is not None and last is not None and (p - last).length > 0.25 * k: p = None
            if p is None:
                if len(seg) > 6: out.append(seg)
                seg = []; last = None
            else: seg.append(p); last = p
        if len(seg) > 6: out.append(seg)
    for j, seg in enumerate(out):
        t = _tube_mesh(name + '_gr%d' % j, seg[::2], 0.012 * k, 0.004 * k, INK, col, sides=6, steps=3); t['kind'] = 'set'
    return out

def cut_face_decals(name, H=5.5, col=None):
    """the inside on the cut face (diagram style, bru3D/Zack D cutaway): dark tunnels and rooms in front of the face"""
    k = H / 5.5; IN = toon('mound_in', '#4a2214'); RIM = toon('mound_rim', '#7a3418'); out = []
    def blob(nm, pts, w):
        """flat dark channel along pts (x, z) with a lighter rim, slightly in front of the cut face"""
        for mat, ww, dy in ((RIM, w * 1.25, -0.004), (IN, w, -0.008)):
            P = [Vector((x, dy, z)) for x, z in pts]; bm = bmesh.new(); L = []; R = []
            for i, p in enumerate(P):
                d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); nrm = Vector((-d.z, 0, d.x))
                L.append(bm.verts.new(p + nrm * ww)); R.append(bm.verts.new(p - nrm * ww))
            for i in range(len(P) - 1): bm.faces.new((L[i], R[i], R[i + 1], L[i + 1]))
            for end, sgn in ((0, -1), (len(P) - 1, 1)):           # round caps
                c = bm.verts.new(P[end]); m = 10
                d = (P[min(end + 1, len(P) - 1)] - P[max(end - 1, 0)]).normalized() * sgn; nrm = Vector((-d.z, 0, d.x))
                ring = [bm.verts.new(P[end] + (nrm * math.cos(math.pi * t / m) + d * math.sin(math.pi * t / m)) * ww) for t in range(m + 1)]
                for t in range(m): bm.faces.new((c, ring[t], ring[t + 1]))
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nm, me)
            (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat); o['kind'] = 'set'; out.append(o)
    def oval(nm, cx, cz, rx, rz):
        n = 40; pts = [(cx + rx * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for mat, s_, dy in ((RIM, 1.12, -0.004), (IN, 1.0, -0.008)):
            bm = bmesh.new(); c = bm.verts.new((cx, dy, cz))
            ring = [bm.verts.new((cx + (x - cx) * s_, dy, cz + (z - cz) * s_)) for x, z in pts]
            for i in range(n): bm.faces.new((c, ring[i], ring[(i + 1) % n]))
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nm, me)
            (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat); o['kind'] = 'set'; out.append(o)
    blob('chimney', [(0.05 * k, z * k) for z in (1.0, 1.8, 2.6, 3.4, 4.2, 4.8)], 0.15 * k)         # central chimney
    for i, (z, sx) in enumerate(((1.7, 1), (2.3, -1), (2.9, 1), (3.5, -1))):                          # air channels to the wall
        blob('chan%d' % i, [(0.05 * k, z * k), (sx * 0.35 * k, (z - 0.2) * k), (sx * 0.62 * k, (z - 0.45) * k)], 0.05 * k)
    for i, (cx, cz, rx, rz) in enumerate(((-0.6, 0.5, 0.3, 0.2), (0.62, 0.55, 0.3, 0.2), (-0.35, 0.95, 0.27, 0.18), (0.38, 0.98, 0.27, 0.18),
                                          (0.0, 1.3, 0.25, 0.17), (-0.82, 0.12, 0.26, 0.16), (0.84, 0.16, 0.26, 0.16))):
        oval('gallery%d' % i, cx * k, cz * k, rx * k, rz * k)                                                # fungus galleries
    oval('royal_cell', 0.0, 0.18 * k, 0.36 * k, 0.15 * k)
    blob('cellar', [(-0.7 * k, -0.45 * k), (0.0, -0.55 * k), (0.7 * k, -0.45 * k)], 0.2 * k)
    for i, (x0, x1) in enumerate(((-0.4, -1.3), (0.35, 1.1), (0.0, 0.2))):                                  # the wells
        pts = [((x0 + (x1 - x0) * t + 0.18 * math.sin(t * 9 + i)) * k, (-0.6 - 3.5 * t) * k) for t in [j / 24 for j in range(25)]]
        blob('well%d' % i, pts, 0.07 * k)
    return out

def combs(name, centre, size=0.35, seed=0, col=None, cells=True):
    """fungus comb: lumpy rounded sponge (grey-tan) riddled with round cells, white fungus nodules dotted on top"""
    rnd = random.Random(seed); c = Vector(centre); parts = []
    for k in range(7):
        parts.append(('ell', tuple(c + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.35, 0.35), rnd.uniform(-0.25, 0.3))) * size),
                      tuple(Vector((rnd.uniform(0.35, 0.55), rnd.uniform(0.3, 0.45), rnd.uniform(0.25, 0.4))) * size)))
    if cells:
        for k in range(34):        # round cells opening on the surface (the comb is a sponge of chambers)
            a = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(-0.2, 1.2)
            d = Vector((math.cos(a) * math.cos(e) * 0.62, math.sin(a) * math.cos(e) * 0.48, math.sin(e) * 0.42))
            parts.append(('sub', tuple(c + d * size), (0.17 * size, 0.17 * size, 0.17 * size)))
    o = blob_mesh(name, parts, res=size * 0.03, col=col)
    for v in o.data.vertices:
        n = noise.noise(v.co * (8.0 / size)); v.co += v.normal * n * size * 0.03
    o.data.materials.append(toon(name + '_comb', COMB)); outline(o, size * 0.012); o['kind'] = 'set'
    HO = toon('comb_cell', '#6e5638'); bmh = bmesh.new(); vs = list(o.data.vertices)
    for k in range(70):      # open cells: dark round pits all over the sponge (refs: comb.webp d/e)
        v = vs[rnd.randrange(len(vs))]
        if v.normal.z < -0.3: continue
        rr = size * rnd.uniform(0.04, 0.075)
        g = bmesh.ops.create_uvsphere(bmh, u_segments=14, v_segments=8, radius=1.0)
        q = v.normal.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.transform(bmh, verts=g['verts'], matrix=Matrix.Translation(v.co + v.normal * size * 0.004) @ q @ Matrix.Diagonal((rr, rr, rr * 0.25, 1.0)))
    hm = bpy.data.meshes.new(name + '_cells'); bmh.to_mesh(hm); bmh.free()
    for pl in hm.polygons: pl.use_smooth = True
    ho = bpy.data.objects.new(name + '_cells', hm); (col or bpy.context.scene.collection).objects.link(ho); hm.materials.append(HO); ho['kind'] = 'set'
    FN = toon('fungus_node', FUNGUS); bm = bmesh.new()
    for k in range(40):       # white Termitomyces nodules (tiny balls) on the comb surface
        v = o.data.vertices[rnd.randrange(len(o.data.vertices))]
        if v.normal.z < 0.1: continue
        g = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=size * 0.035)
        bmesh.ops.translate(bm, verts=g['verts'], vec=v.co + v.normal * size * 0.02)
    me = bpy.data.meshes.new(name + '_fungus'); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    f = bpy.data.objects.new(name + '_fungus', me); (col or bpy.context.scene.collection).objects.link(f); me.materials.append(FN); f['kind'] = 'set'
    return o

def royal_chamber(name, centre, s=1.0, col=None):
    """a flat oval clay cell with thick walls (cut in half at y=0 so the queen shows inside)"""
    c = Vector(centre)
    outer = [('ell', tuple(c), (0.42 * s, 0.34 * s, 0.2 * s))]
    o = blob_mesh(name, outer, res=0.015 * s, col=col)
    o.data.materials.append(toon(name + '_clay', '#a24a26'))
    inner = blob_mesh(name + '_in', [('ell', tuple(c + Vector((0, 0, 0.01 * s))), (0.32 * s, 0.25 * s, 0.11 * s))], res=0.015 * s, col=col)
    for m, tgt in ((inner, None),):
        b = o.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = inner
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=b.name); bpy.data.objects.remove(inner)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new('rcbox'); bm.to_mesh(me); bm.free()
    bx = bpy.data.objects.new('rcbox', me); (col or bpy.context.scene.collection).objects.link(bx)
    bx.location = (c.x, c.y - 0.5 * s, c.z); bx.scale = (2 * s, 1.0 * s, 2 * s)
    b = o.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = bx
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=b.name); bpy.data.objects.remove(bx)
    o['kind'] = 'set'; return o

def cut_soil(name='soil', depth=4.0, w=6.0, back=4.0, col=None):
    """soil block under the cutaway: laterite strata fading to dark wet soil at the bottom, cut face at y = 0"""
    from ground import bands_mat
    mat = bands_mat(name + '_bands', [(-depth - 1, '#4b3a34'), (-4.6, '#56483f'), (-3.7, '#9a5532'), (-1.6, '#b8693c'),
                                       (-0.9, '#c97a47'), (-0.35, '#b25e35'), (-0.06, '#c79a55')], -depth - 1, 0.0)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    o.location = (0, back / 2, -depth / 2); o.scale = (w, back, depth); bpy.context.view_layer.update()
    o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); me.materials.append(mat); o['kind'] = 'set'
    return o
