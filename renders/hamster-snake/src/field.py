# Hamster vs whip snake sets (2026-12-06). Real scale, metres. Syria, Aleppo plateau crop field after harvest:
# straw-gold wheat stubble in rows on red-brown soil, a weedy grass margin and standing wheat behind, pale limestone rocks,
# fallen dry branches (the escape route), olive trees and ochre hills far back, the burrow entrance (4-5 cm, straight down).
#   build_surface(col) -> dict(G=ground_z_fn, hole=(x, y), rocks=[...], escape=(x0, x1)) ; build_cutaway(...) -> soil block with
#   drop shaft, earth plug, pantry side tunnel with seeds, nest chamber with grass bedding.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (os.path.join(R, 'library'), os.path.join(R, 'beaver-v3', 'src'), os.path.join(R, 'wombat', 'src')):
    if p not in sys.path: sys.path.insert(0, p)
from common import toon, outline, prim, disp, box, srgb
import savanna, sky, ground, rocks_plants, trees

SOIL_TOP = '#c7a47c'          # dusty tan field soil (sun-bleached terra rossa); paler than the hamster so she pops
STRAW = ['#f0d690', '#e2c070', '#f6e3a8', '#d8b05e']
MARGIN = ['#c9b45e', '#b8a957', '#d8c46c', '#a9a651', '#8fa24c']
LIME = ['#ddd5c4', '#cfc6b3', '#e8e1d1']
BARK = '#8b725c'              # sun-bleached dead wood, grey-brown
STRATA = [(-3.0, '#8f6448'), (-0.9, '#9c6f50'), (-0.62, '#ab7d5a'), (-0.55, '#cfa781'), (-0.5, '#ab7d5a'),
          (-0.3, '#b98b66'), (-0.24, '#d8b691'), (-0.2, '#b98b66'), (-0.06, '#a77858')]   # terra rossa, bright with pale stripes

def _bake(o):
    o.data.transform(Matrix.Diagonal((*o.scale, 1.0))); o.scale = (1, 1, 1); return o

def G(x, y):
    """ground height: gentle undulation, flat near the action area"""
    k = min(1.0, max(0.0, (math.hypot(x, y) - 1.2) / 3.0))
    return 0.04 * noise.noise(Vector((x * 0.35, y * 0.35, 0.3))) * k

def _ground(col, x0=-12, x1=12, y0=-4, y1=30, step=0.25):
    me = bpy.data.meshes.new('field_ground'); bm = bmesh.new(); nx = int((x1 - x0) / step); ny = int((y1 - y0) / step)
    V = [[bm.verts.new((x0 + i * step, y0 + j * step, G(x0 + i * step, y0 + j * step))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny): bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('field_ground', me); col.objects.link(o); m = toon('fieldsoil', SOIL_TOP); me.materials.append(m)
    import look; look.speckle(m, scale=9.0, dark=(0.7, 0.66, 0.62), light=(1.12, 1.1, 1.05)); o['kind'] = 'set'; return o

def _stubble(col, x0, x1, y0, y1, seed=1, row=0.17, clear=()):
    """wheat stubble in rows: short hollow straw stalks, cut flat, plus loose straw lying on the soil"""
    rnd = random.Random(seed); bm = bmesh.new(); mats = []
    def stalk(base, h, r, tilt, az, mi):
        d = Vector((math.sin(tilt) * math.cos(az), math.sin(tilt) * math.sin(az), math.cos(tilt)))
        a = d.orthogonal().normalized(); b = d.cross(a); n = 6; ring0 = []; ring1 = []
        for j in range(n):
            o = (a * math.cos(2 * math.pi * j / n) + b * math.sin(2 * math.pi * j / n)) * r
            ring0.append(bm.verts.new(base + o)); ring1.append(bm.verts.new(base + d * h + o * 0.85))
        for j in range(n): bm.faces.new((ring0[j], ring0[(j + 1) % n], ring1[(j + 1) % n], ring1[j])).material_index = mi
        bm.faces.new(ring1).material_index = mi
    y = y0
    while y < y1:
        x = x0 + rnd.uniform(0, 0.03)
        while x < x1:
            if not any(math.hypot(x - cx, y - cy) < cr for cx, cy, cr in clear):
                for k in range(rnd.randint(3, 5)):         # a tuft of 3-5 stalks per plant
                    p = Vector((x + rnd.uniform(-0.02, 0.02), y + rnd.uniform(-0.015, 0.015), G(x, y) - 0.005))
                    stalk(p, rnd.uniform(0.03, 0.07), 0.002, rnd.uniform(0.0, 0.45), rnd.uniform(0, 6.3), rnd.randrange(4))
            x += rnd.uniform(0.045, 0.08)
        y += row + rnd.uniform(-0.01, 0.01)
    # loose straw lying flat
    for _ in range(int((x1 - x0) * (y1 - y0) * 22)):
        x, yy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any(math.hypot(x - cx, yy - cy) < cr for cx, cy, cr in clear): continue
        az = rnd.uniform(0, 6.3); p = Vector((x, yy, G(x, yy) + 0.002))
        stalk(p, rnd.uniform(0.06, 0.16), 0.0018, math.radians(88), az, rnd.randrange(4))
    me = bpy.data.meshes.new('stubble'); bm.to_mesh(me); bm.free()
    for c in STRAW: me.materials.append(toon('straw' + c, c))
    o = bpy.data.objects.new('stubble', me); col.objects.link(o); outline(o, 0.0012); o['kind'] = 'set'; o['ink_px'] = 1.2; return o

def _wheat(col, x0, x1, y0, y1, seed=4, h=0.75):
    """standing (unharvested) wheat along the back of the field: stalks with ears"""
    rnd = random.Random(seed); bm = bmesh.new()
    n = int((x1 - x0) * (y1 - y0) * 160)
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); hh = h * rnd.uniform(0.85, 1.1); lean = rnd.uniform(-0.12, 0.12)
        top = Vector((x + lean * hh * 0.3, y + rnd.uniform(-0.05, 0.05), G(x, y) + hh))
        base = Vector((x, y, G(x, y))); d = (top - base).normalized(); a = d.orthogonal().normalized(); b = d.cross(a)
        r0 = [bm.verts.new(base + (a * math.cos(2 * math.pi * j / 4) + b * math.sin(2 * math.pi * j / 4)) * 0.003) for j in range(4)]
        r1 = [bm.verts.new(top + (a * math.cos(2 * math.pi * j / 4) + b * math.sin(2 * math.pi * j / 4)) * 0.002) for j in range(4)]
        for j in range(4): bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j])).material_index = 0
        # ear: a small spindle
        e0 = top; e1 = top + d * 0.08; m = (e0 + e1) / 2; rr = 0.011
        ring = [bm.verts.new(m + (a * math.cos(2 * math.pi * j / 6) + b * math.sin(2 * math.pi * j / 6)) * rr) for j in range(6)]
        v0 = bm.verts.new(e0); v1 = bm.verts.new(e1)
        for j in range(6):
            bm.faces.new((v0, ring[(j + 1) % 6], ring[j])).material_index = 1; bm.faces.new((v1, ring[j], ring[(j + 1) % 6])).material_index = 1
    me = bpy.data.meshes.new('wheat'); bm.to_mesh(me); bm.free()
    me.materials.append(toon('wheatstalk', '#d9b55e')); me.materials.append(toon('wheatear', '#eac46a'))
    o = bpy.data.objects.new('wheat', me); col.objects.link(o); outline(o, 0.0015); o['kind'] = 'set'; o['ink_px'] = 1.0; return o

def _rock(col, loc, size, seed, c=None):
    rnd = random.Random(seed); c = c or rnd.choice(LIME)
    r = prim('ico_sphere', 'limestone', (loc[0], loc[1], G(loc[0], loc[1]) + size * 0.3), (size, size * rnd.uniform(0.7, 0.9), size * rnd.uniform(0.5, 0.65)),
             toon('lime' + c, c), subdivisions=4, rot=(0, 0, rnd.uniform(0, 3)), col=col)
    disp(r, 0.22 * size, 0.6 * size); _bake(r); outline(r, 0.004); r['kind'] = 'set'; return r

def _branch(col, pts, r0, r1, seed=0, twigs=3):
    rnd = random.Random(seed); m = toon('deadwood', BARK)
    b = savanna._tube('deadbranch', pts, r0, r1, m, col, sides=12, steps=8); outline(b, 0.003); b['kind'] = 'set'; out = [b]
    P = [Vector(p) for p in pts]
    for k in range(twigs):                       # short dead side twigs
        i = rnd.randrange(1, len(P) - 1); base = P[i]; d = (P[i + 1] - P[i - 1]).normalized()
        side = Vector((-d.y, d.x, 0)).normalized() * rnd.choice((-1, 1))
        tip = base + (d * 0.4 + side + Vector((0, 0, 0.35))).normalized() * rnd.uniform(0.12, 0.22)
        t = savanna._tube('deadtwig', [base, (base + tip) / 2 + Vector((0, 0, 0.01)), tip], r0 * 0.35, 0.002, m, col, sides=8, steps=5); outline(t, 0.002); t['kind'] = 'set'; out.append(t)
    return out

def _tuft(col, x, y, seed, h=0.12, c=None):
    rnd = random.Random(seed); c = c or rnd.choice(['#8fae4e', '#a3b85a', '#7d9c45'])
    o = savanna.build('drygrass', x0=x - 0.03, x1=x + 0.03, y0=y - 0.03, y1=y + 0.03, z=G(x, y), height=h, density=900, colors=[c], seed=seed, blades=7, ink=0.0012, col=col)
    o['ink_px'] = 1.2; return o

def _thistle(col, x, y, seed):
    """a small wild thistle (common in Syrian field margins): grey-green leaves, purple head"""
    rnd = random.Random(seed); z = G(x, y); out = []
    st = prim('cylinder', 'thistle_stem', (x, y, z + 0.12), (0.004, 0.004, 0.12), toon('thstem', '#8a9e66'), vertices=6, col=col); out.append(st)
    hd = prim('uv_sphere', 'thistle_head', (x, y, z + 0.25), (0.022, 0.022, 0.026), toon('thhead', '#a5568f'), segments=12, ring_count=8, col=col); outline(hd, 0.002); out.append(hd)
    bs = prim('uv_sphere', 'thistle_base', (x, y, z + 0.215), (0.02, 0.02, 0.018), toon('thbase', '#7f9a5e'), segments=12, ring_count=8, col=col); outline(bs, 0.002); out.append(bs)
    for k in range(5):
        a = k * 1.26 + rnd.uniform(-0.2, 0.2)
        lf = prim('uv_sphere', 'thistle_leaf', (x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, z + 0.02), (0.06, 0.016, 0.006), toon('thleaf', '#90a874'), rot=(0, -0.3, a), segments=12, ring_count=6, col=col)
        _bake(lf); outline(lf, 0.0015); out.append(lf)
    for o in out: o['kind'] = 'set'
    return out

def backdrop(col, y=0.0):
    """olive trees, low ochre hills and clouds far back (lighter and less saturated than the foreground)"""
    for i, (x, yy) in enumerate([(-7, 14), (-3.5, 15.5), (1.5, 14.5), (5.5, 15), (9, 13.5), (-10.5, 13)]):
        trees.build('deciduous', (x, yy + y, 0), height=2.0, radius=1.1, leaf='#8fa862', trunk='#6e5a48', seed=i, col=col)
    h = sky.build('hills', (0, 60 + y, -3.0), size=2.2, col=col)
    for k, o in enumerate(h.children):
        o.data.materials[0] = toon('ochrehill%d' % k, ['#dcc79a', '#d3bd8c', '#e2cfa3'][k % 3]); outline(o, 0.04)
    sky.build('clouds', (-8, 70 + y, 12), size=3.0, col=col); sky.build('clouds', (10, 72 + y, 15), size=2.4, seed=3, col=col)

def build_surface(col=None, hole=(0.0, 0.0), dawn=False):
    col = col or bpy.context.scene.collection
    _ground(col)
    clear = [(hole[0], hole[1], 0.12), (0.9, 0.35, 0.5), (-0.7, 0.2, 0.25), (-0.35, -0.25, 0.22), (-0.2, -0.6, 0.3)]
    _stubble(col, -3.2, 3.2, -1.6, 3.2, clear=clear)
    _stubble(col, -9, 9, 3.2, 9.0, seed=7, row=0.2)
    # weedy margin between the stubble and the standing wheat (the snake comes out of here)
    savanna.build('drygrass', x0=-6, x1=6, y0=3.2, y1=3.9, z=0.0, height=0.32, density=40, colors=MARGIN, seed=5, blades=9, ink=0.0016, col=col)['ink_px'] = 1.0
    _wheat(col, -9, 9, 3.9, 5.4)
    _wheat(col, -14, 14, 9.0, 11.0, seed=9, h=0.9)
    for i, (x, y) in enumerate([(-1.2, 1.2), (1.6, 2.2), (-2.2, 2.6), (2.6, 0.9), (-0.4, 2.9), (0.7, 3.0)]): _thistle(col, x, y, i)
    for i, (x, y) in enumerate([(-0.5, -0.3), (0.4, -0.5), (-1.5, 0.6), (1.3, 1.4), (-0.9, 2.0), (2.2, 1.8), (0.2, 1.6)]): _tuft(col, x, y, 20 + i)
    # the escape route: limestone rocks with fallen dead branches resting across them, gaps just big enough for her
    E = (0.9, 0.35)
    rocks = [_rock(col, (E[0] - 0.32, E[1] + 0.05), 0.11, 1), _rock(col, (E[0] - 0.02, E[1] - 0.12), 0.09, 2), _rock(col, (E[0] + 0.25, E[1] + 0.1), 0.13, 3),
             _rock(col, (E[0] + 0.05, E[1] + 0.32), 0.07, 4), _rock(col, (-0.7, 0.2), 0.16, 5), _rock(col, (-2.5, 1.5), 0.2, 6), _rock(col, (2.9, 2.4), 0.18, 7)]
    br = _branch(col, [(E[0] - 0.7, E[1] - 0.25, 0.015), (E[0] - 0.32, E[1] - 0.05, 0.075), (E[0] + 0.05, E[1] + 0.05, 0.07), (E[0] + 0.55, E[1] + 0.25, 0.05)], 0.022, 0.008, seed=2)
    br += _branch(col, [(E[0] - 0.15, E[1] + 0.6, 0.012), (E[0] + 0.05, E[1] + 0.2, 0.06), (E[0] + 0.25, E[1] - 0.1, 0.09), (E[0] + 0.4, E[1] - 0.45, 0.02)], 0.018, 0.007, seed=3)
    # small pebbles on the soil (no empty ground in close shots)
    rnd = random.Random(11); pm = [toon('peb' + c, c) for c in ('#e0d6c2', '#b9a48a', '#cdbfa6', '#9b8770')]
    for i in range(260):
        x, y = rnd.uniform(-2.5, 2.5), rnd.uniform(-1.4, 3.0)
        if math.hypot(x - hole[0], y - hole[1]) < 0.09: continue
        r = rnd.uniform(0.004, 0.014)
        o = prim('uv_sphere', 'pebble', (x, y, G(x, y) + r * 0.25), (r, r * rnd.uniform(0.7, 1), r * 0.55), pm[i % 4], segments=8, ring_count=5, col=col); outline(o, 0.001); o['kind'] = 'set'
    # burrow entrance: a 5 cm round hole going straight down, a thin ring of loose earth around it
    hx, hy = hole
    d = prim('cylinder', 'hole', (hx, hy, G(hx, hy) - 0.04), (0.026, 0.026, 0.045), toon('holedark', '#2a160c', emit=True), vertices=32, col=col)
    rim = prim('torus', 'hole_rim', (hx, hy, G(hx, hy) + 0.002), (1, 1, 0.35), toon('holerim', '#9c6a44'), major_radius=0.036, minor_radius=0.012, major_segments=40, minor_segments=10, col=col)
    _bake(rim); outline(rim, 0.0012); rim['kind'] = 'set'; d['kind'] = 'set'
    cm = toon('clod', '#a8784f')                    # crumbly loose earth round the door (aadi ref 07)
    for i in range(26):
        a = rnd.uniform(0, 6.3); rr = rnd.uniform(0.04, 0.085); r = rnd.uniform(0.005, 0.012)
        o = prim('ico_sphere', 'clod', (hx + math.cos(a) * rr, hy + math.sin(a) * rr, G(hx, hy) + r * 0.3), (r, r * 0.85, r * 0.6), cm, subdivisions=2, rot=(0, 0, a), col=col)
        outline(o, 0.001); o['kind'] = 'set'
    # a few grains scattered (what she collects)
    gm = toon('grain', '#e7c27a')
    for i in range(40):
        x, y = rnd.uniform(-1.6, -0.6), rnd.uniform(-0.8, 0.4)
        o = prim('uv_sphere', 'grain', (x, y, G(x, y) + 0.002), (0.0035, 0.002, 0.002), gm, rot=(0, 0, rnd.uniform(0, 3)), segments=8, ring_count=5, col=col); o['kind'] = 'set'
    # far: olive trees and ochre hills, sky
    backdrop(col)
    if dawn:
        fr = toon('frost', '#f4f8ff')
        for i in range(1400):
            x, y = rnd.uniform(-1.6, 1.6), rnd.uniform(-1.2, 2.0)
            o = prim('ico_sphere', 'frost', (x, y, G(x, y) + 0.003), (0.003, 0.003, 0.0012), fr, subdivisions=1, col=col); o['kind'] = 'set'
    return dict(hole=hole, escape=E, rocks=rocks)

def build_cutaway(col=None, x0=-1.2, x1=1.2, face_y=-0.15, top=0.0, bottom=-2.5):
    """the burrow, cut open along y = face_y: 5 cm entrance -> vertical drop shaft (35 cm) -> side tunnel to the pantry,
    sloping tunnel down to the nest (~60 cm deep). Returns dict of story points (shaft top/bottom, plug, pantry, nest)."""
    col = col or bpy.context.scene.collection
    ground.STRATA[:] = STRATA
    cut = [ground.build('tunnel', p0=(0.0, 0.08), p1=(0.0, -0.33), radius=0.032, face_y=face_y, depth=0.32, seed=1, col=col),
           ground.build('tunnel', p0=(0.0, -0.33), p1=(-0.36, -0.36), radius=0.03, face_y=face_y, depth=0.32, seed=2, col=col),
           ground.build('den', cx=-0.47, floor=-0.42, rx=0.15, height=0.13, bowl=0.02, face_y=face_y, depth=0.32, seed=3, col=col),
           ground.build('tunnel', p0=(0.0, -0.33), p1=(0.34, -0.58), radius=0.03, face_y=face_y, depth=0.32, seed=4, col=col),
           ground.build('den', cx=0.48, floor=-0.66, rx=0.16, height=0.14, bowl=0.02, face_y=face_y, depth=0.32, seed=5, col=col)]
    blk = ground.build('cutaway', x0=x0, x1=x1, y0=face_y, y1=2.0, top=top, bottom=bottom, color=SOIL_TOP, cutters=cut, col=col)
    import look; look.speckle(blk.data.materials[0], scale=22.0, dark=(0.78, 0.74, 0.72), light=(1.08, 1.06, 1.03)); blk['kind'] = 'set'
    for c in cut: bpy.data.objects.remove(c)
    rnd = random.Random(8)
    # earth plug in the shaft, just under the entrance (lighter, loose earth)
    pl = prim('ico_sphere', 'plug', (0.0, face_y + 0.06, -0.08), (0.034, 0.06, 0.035), toon('plugearth', '#b47a4e'), subdivisions=3, col=col); disp(pl, 0.006, 0.01); _bake(pl); outline(pl, 0.0015)
    pl['kind'] = 'plug'
    # pantry: a heap of grains and seeds (wheat, lentils, chickpeas)
    sm = [toon('seed' + c, c) for c in ('#e7c27a', '#d8a85a', '#b98b4a', '#efd9a0')]
    for i in range(420):
        a = rnd.uniform(0, math.pi); rr = rnd.uniform(0, 1) ** 0.6
        x = -0.5 + math.cos(a) * 0.1 * rr; z = -0.42 + 0.004 + math.sin(a) * 0.075 * rr * (1 - rr * 0.4)
        y = face_y + rnd.uniform(0.01, 0.2)
        o = prim('uv_sphere', 'seed', (x, y, z), (0.0045, 0.0028, 0.0028), sm[i % 4], rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)), segments=8, ring_count=5, col=col); o['kind'] = 'set'
    # nest: a bed of shredded dry grass
    nm = [toon('nest' + c, c) for c in ('#e9d08a', '#d8b86c', '#c9a85e')]
    for i in range(260):
        a = rnd.uniform(0, math.pi); rr = rnd.uniform(0.2, 1)
        x = 0.48 + math.cos(a) * 0.15 * rr; z = -0.66 + 0.006 + rnd.uniform(0, 0.03) * (1 - abs(math.cos(a)))
        y = face_y + rnd.uniform(0.01, 0.22)
        o = prim('cylinder', 'nestgrass', (x, y, z), (0.0018, 0.0018, rnd.uniform(0.015, 0.03)), nm[i % 3], rot=(rnd.uniform(1.2, 1.9), 0, rnd.uniform(0, 3.1)), vertices=5, col=col); o['kind'] = 'set'
    # stubble and grass on the lid (top) so the cutaway reads as the same field
    _stubble(col, x0, x1, face_y + 0.02, 1.5, seed=21, clear=[(0.0, face_y + 0.1, 0.1)])
    _ground(col, x0=-12, x1=12, y0=2.0, y1=30)
    _stubble(col, -6, 6, 1.5, 4.0, seed=22, row=0.2)
    _wheat(col, -9, 9, 2.6, 4.2, seed=31, h=0.6)
    backdrop(col)
    return dict(shaft_top=(0.0, -0.0), shaft_bottom=(0.0, -0.33), plug=(0.0, -0.08), pantry=(-0.47, -0.42), nest=(0.48, -0.66), face_y=face_y)
