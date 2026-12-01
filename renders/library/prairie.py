# Prairie / burrowing-animal set pieces (added for "prairie dogs vs coyotes", 2026-11-30). Look A, toon + ink.
#   build('tube', path=[(x,z),...], radius=0.15, face_y=-0.6, yc=None, seed=0)   -> round, noise-wobbled tunnel cutter (hidden).
#        Swept along the x-z path at y = yc (default face_y + 0.55*radius), so the front cut shows a rounded channel and the
#        opening where the path meets the surface is a ROUND irregular hole (never a slot or rectangle).
#   build('room', centre=(x,z), size=(rx,ry,rz), face_y=-0.6, yc=None, seed=0) -> lumpy ellipsoid room cutter (hidden)
#   build('crater_mound', loc=(x,y,z), radius=0.55, height=0.28, hole=0.075, cut_y=None) -> volcano ring of packed soil.
#        cut_y: keep only y >= cut_y (a cutaway half with a flat soil cross-section, no ink on the cut face)
#   build('dome_mound', loc, radius=0.45, height=0.10, hole=0.07, cut_y=None)          -> low rounded mound around a door
#   build('tallgrass', x0,x1,y0,y1, z=0, height=0.52, density=60, color='#a9c25a', seed=0, clip=None)
#        -> ONE mesh of grass clumps (fast to render). clip=(cx, cy, r): leave a clipped lawn circle (stubble only) inside r.
#   build('stubble', ...) same args as tallgrass, short bitten-off stems.
#   build('straw_bed', loc, radius=0.22, color='#e3c46a')  -> nest of dry grass for a nursery floor
# Openings are organic: every cutter and mound is noise-displaced. Cut faces carry no ink (outline only on the outside).
import math, random, bmesh, bpy
from mathutils import Vector, noise
from common import toon, outline, prim, srgb
from ground import bands_mat, STRATA
VARIANTS = ('tube', 'room', 'crater_mound', 'dome_mound', 'tallgrass', 'stubble', 'straw_bed')
SOIL = '#c08b62'; SOIL_TOP = '#b98457'
GRASS_COLS = ['#a9c25a', '#b7cc66', '#98b84f']; STUB_COLS = ['#9fbf55']
BLADE_W, BLADES, BLADE_INK = 0.012, 6, 0.0022        # film overrides (beaver-style tufts: wider, fewer, bolder ink)     # override per film (e.g. the beaver-style greens)

def _nz(*a): return noise.noise(Vector((a + (0.0, 0.0, 0.0))[:3]))

def _hide(o):
    o.hide_render = True; o.display_type = 'WIRE'; o['kind'] = 'helper'; return o

def _sweep(name, path, radius, yc, seed, ring=20, col=None):
    """closed tube (with round end caps) along a polyline in the x-z plane at y = yc"""
    pts = [Vector((x, yc, z)) for x, z in path]
    dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(2, int((b - a).length / 0.03))
        dense += [a.lerp(b, i / n) for i in range(n)]
    dense.append(pts[-1])
    # extend both ends by a hemisphere-ish cap
    bm = bmesh.new(); rings = []; L = 0.0
    def frame(i):
        a = dense[max(0, i - 1)]; b = dense[min(len(dense) - 1, i + 1)]; t = (b - a).normalized()
        n1 = Vector((0, 1, 0)); n2 = t.cross(n1).normalized(); return t, n1, n2
    caps = 6
    t0, n10, n20 = frame(0); t1, n11, n21 = frame(len(dense) - 1)
    seq = [(dense[0] - t0 * radius * math.cos(math.pi / 2 * (1 - j / caps)), math.sin(math.pi / 2 * (j / caps)) + 1e-3, 0) for j in range(caps)]
    seq += [(p, 1.0, i) for i, p in enumerate(dense)]
    seq += [(dense[-1] + t1 * radius * math.sin(math.pi / 2 * (j + 1) / caps), math.cos(math.pi / 2 * (j + 1) / caps) + 1e-3, len(dense) - 1) for j in range(caps)]
    for k, (c, sc, i) in enumerate(seq):
        t, n1, n2 = frame(i); L += 0.03
        r = radius * sc * (1 + 0.10 * _nz(L * 2.5, seed))
        ring_v = []
        for j in range(ring):
            th = 2 * math.pi * j / ring; rr = r * (1 + 0.07 * _nz(L * 6, th * 2, seed + 3))
            ring_v.append(bm.verts.new(c + (n1 * math.cos(th) + n2 * math.sin(th)) * rr))
        rings.append(ring_v)
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(ring): bm.faces.new((a[j], a[(j + 1) % ring], b[(j + 1) % ring], b[j]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    for _ in range(2): me.materials.append(toon('burrow', '#5e3a22'))
    for p in me.polygons: p.material_index = 1
    return _hide(o)

def _lathe(name, profile, loc, cut_y, seed, mats, col=None, seg=48):
    """revolve an (r, z) profile (outer edge -> rim -> crater floor, open polyline) about z; cut_y keeps y >= cut_y with a flat cap"""
    x0, y0, z0 = loc; bm = bmesh.new()
    half = cut_y is not None
    a0, a1 = (0.0, math.pi) if half else (0.0, 2 * math.pi)
    if half:   # rotate so the kept half faces +y from the cut plane
        a0, a1 = 0.0, math.pi
    n = seg // 2 if half else seg
    rows = []
    for i in range(n + (1 if half else 0)):
        th = a0 + (a1 - a0) * i / n
        row = []
        for j, (r, z) in enumerate(profile):
            w = 1 + 0.06 * _nz(math.cos(th) * 2 + seed, math.sin(th) * 2, j * 0.3) if 0 < j < len(profile) - 1 else 1.0
            row.append(bm.verts.new((x0 + r * w * math.cos(th), (cut_y if half else y0) + r * w * math.sin(th) * (1 if half else 1), z0 + z * (1 + 0.05 * _nz(th * 3, seed)))))
        rows.append(row)
    m = len(profile)
    for i in range(len(rows) - (0 if not half else 1)):
        a, b = rows[i], rows[(i + 1) % len(rows)]
        for j in range(m - 1): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    if half:   # two flat cross-section caps on the cut plane (soil bands, no ink)
        for row in (rows[0], rows[-1]):
            f = bm.faces.new(row + [])
            f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    for mt in mats: me.materials.append(mt)
    for p in me.polygons: p.use_smooth = p.material_index == 0
    if half: o.location = (0, 0, 0)
    else: o.location = (0, 0, 0)
    return o

def _mound(name, loc, radius, height, hole, crater, cut_y, seed, col):
    MOUNDS.append((loc[0], cut_y if cut_y is not None else loc[1], loc[2], radius, height, hole, crater))
    prof = []
    for i in range(9):                                       # outer flank: from the ground up to the rim
        k = i / 8; r = radius - (radius - hole - 0.035) * k
        z = height * (math.sin(k * math.pi / 2) ** (1.6 if crater else 0.7)); prof.append((r, z - 0.01 * (i == 0)))
    if crater:                                               # rim, then down the inside of the crater to the hole
        prof += [(hole + 0.02, height * 0.98), (hole + 0.004, height * 0.6), (hole, 0.0), (hole * 0.98, -0.06)]
    else:
        prof += [(hole + 0.01, height * 0.7), (hole, 0.0), (hole * 0.98, -0.06)]
    mats = [toon('moundsoil', SOIL), bands_mat('moundcut', STRATA[-3:] + [(height * 0.5, SOIL)], -0.3, height + 0.02)]
    o = _lathe(name, prof, loc, cut_y, seed, mats, col)
    if cut_y is None: outline(o, 0.004)          # a cutaway half gets no ink (stray lines on the cut face)
    o['kind'] = 'set'; return o

def _grass(name, x0, x1, y0, y1, z, height, density, color, seed, clip, stub, col):
    rnd = random.Random(seed); bm = bmesh.new(); area = (x1 - x0) * (y1 - y0); n = int(area * density)
    cols = ([color] + GRASS_COLS[1:] if color == GRASS_COLS[0] else [color, '#b7cc66', '#98b84f']) if not stub else STUB_COLS
    for _ in range(n):
        cx, cy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        h = (0.035 if stub else height) * rnd.uniform(0.7, 1.15); blades = 3 if stub else BLADES
        rb = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.05, 0.35), rnd.random()) for _b in range(blades)]   # drawn for EVERY clump: clipping never reshuffles the rest
        inside = clip is not None and math.hypot(cx - clip[0], cy - clip[1]) < clip[2]
        if inside and not stub: continue
        if stub and not inside and clip is not None: continue
        if any(math.hypot(cx - ex, cy - ey) < er for ex, ey, er in EXCLUDE): continue
        for b in range(blades):
            a, lean, mr = rb[b]; w = BLADE_W if not stub else 0.008
            bx, by = cx + 0.02 * math.cos(a), cy + 0.02 * math.sin(a)
            tip = Vector((bx + lean * h * math.cos(a), by + lean * h * math.sin(a), z + h))
            v1 = bm.verts.new((bx - w * math.sin(a), by + w * math.cos(a), z - 0.01)); v2 = bm.verts.new((bx + w * math.sin(a), by - w * math.cos(a), z - 0.01))
            v3 = bm.verts.new((bx + 0.012 * math.cos(a), by + 0.012 * math.sin(a), z - 0.01)); vt = bm.verts.new(tip)
            mi = int(mr * len(cols)) % len(cols)
            for f in ((v1, v2, vt), (v2, v3, vt), (v3, v1, vt)): bm.faces.new(f).material_index = mi
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    for c in cols: me.materials.append(toon('grassblade' + c, c))
    if not stub: outline(o, BLADE_INK)
    o['kind'] = 'set'; return o

EXCLUDE = []       # (x, y, r): no grass here (doorways)
MOUNDS = []        # (x, y, z, radius, height, hole, crater) of every mound built: feeds height()

def height(x, y, base=0.0):
    """ground height on the prairie surface including the mounds (for motion ground=...): flank rises to the rim,
    the crater floor dips back down to the hole"""
    z = base
    for (mx, my, mz, R, H, hole, crater) in MOUNDS:
        d = math.hypot(x - mx, y - my)
        if d >= R: continue
        rim = hole + 0.035
        if d >= rim: k = (R - d) / (R - rim); h = H * (math.sin(k * math.pi / 2) ** (1.6 if crater else 0.7))
        else: h = H * (d - hole) / (rim - hole) if d > hole else -0.2
        z = max(z, mz + h) if d > hole else min(z, mz + h)
    return z

def build(variant, loc=(0, 0, 0), path=None, radius=0.15, face_y=-0.6, yc=None, seed=0, centre=(0, 0), size=(0.3, 0.2, 0.16),
          height=None, hole=0.075, cut_y=None, x0=-1, x1=1, y0=-1, y1=1, z=0.0, density=60, color=None, clip=None, col=None):
    if variant == 'tube':
        return _sweep('tube_cutter', path, radius, face_y + 0.55 * radius if yc is None else yc, seed, col=col)
    if variant == 'room':
        rx, ry, rz = size; yy = face_y + 0.35 * ry if yc is None else yc
        o = prim('ico_sphere', 'room_cutter', (centre[0], yy, centre[1]), (rx, ry, rz), toon('burrow', '#5e3a22'), subdivisions=4, col=col)
        t = bpy.data.textures.new('roomn', 'CLOUDS'); t.noise_scale = 0.25; m = o.modifiers.new('d', 'DISPLACE'); m.texture = t; m.strength = 0.05; m.mid_level = 0.5
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False)
        o.data.materials.append(toon('burrow', '#5e3a22'))
        for p in o.data.polygons: p.material_index = 1
        return _hide(o)
    if variant == 'crater_mound':
        return _mound('crater_mound', loc, radius if radius != 0.15 else 0.55, height or 0.28, hole, True, cut_y, seed, col)
    if variant == 'dome_mound':
        return _mound('dome_mound', loc, radius if radius != 0.15 else 0.45, height or 0.10, hole, False, cut_y, seed, col)
    if variant in ('tallgrass', 'stubble'):
        return _grass(variant, x0, x1, y0, y1, z, height or 0.52, density, color or '#a9c25a', seed, clip, variant == 'stubble', col)
    if variant == 'straw_bed':
        rnd = random.Random(seed); r = radius if radius != 0.15 else 0.22; bm = bmesh.new(); c = color or '#e3c46a'
        for _ in range(140):
            a = rnd.uniform(0, 2 * math.pi); d = r * math.sqrt(rnd.random()); L = rnd.uniform(0.05, 0.11); b = rnd.uniform(0, 2 * math.pi)
            p = Vector((loc[0] + d * math.cos(a), loc[1] + d * 0.6 * math.sin(a), loc[2] + 0.02 + 0.04 * (1 - d / r) * rnd.random()))
            q = p + Vector((L * math.cos(b), L * math.sin(b) * 0.6, rnd.uniform(-0.01, 0.02)))
            w = Vector((-math.sin(b), math.cos(b), 0)) * 0.004
            v = [bm.verts.new(x) for x in (p - w, p + w, q + w, q - w)]; bm.faces.new(v)
        me = bpy.data.meshes.new('straw'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('straw_bed', me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(toon('straw' + c, c)); o['kind'] = 'set'
        bed = prim('uv_sphere', 'straw_base', (loc[0], loc[1], loc[2] + 0.005), (r, r * 0.6, 0.03), toon('strawb', '#cfa94f'), segments=20, ring_count=8, col=col); bed['kind'] = 'set'
        return o
    raise ValueError(variant)
