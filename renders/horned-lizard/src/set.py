# Texas horned lizard vs hawk: the one connected set, a south Texas scrub clearing (sunny day), cutaway diorama.
#   build(col=None, dress=True) -> dict(ground, front_y, ANTS, BUSH, TREE, branch, PUDDLE, PALE, GRASS_HIDE, ...)
# Layout (metres, real scale: the lizard is ~12 cm). x along the set, y depth (camera at -y), z up. Cut face at y = FRONT_Y.
#   - ANTS: a harvester ant nest (a cleared disc of fine gravel round a hole) with a trail of ants: where she feeds.
#   - BUSH: a low creosote-like bush she darts under (first attack), on dirt-and-pebble ground that matches her back.
#   - TREE: a mesquite-like thorn tree on the left with a low branch where the hawk perches and watches.
#   - PUDDLE on the right with PALE sand round it (pale open sand where her colours don't match: second attack).
#   - GRASS_HIDE: a clump of dry grass beyond the puddle where she escapes at the end.
import math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import chars                                       # puts library / rigs / motion on sys.path
import bpy, bmesh
import common, savanna, sky, trees, water, thornscrub as TX
from ground import bands_mat
from mathutils import Vector, Matrix

FRONT_Y = -0.9
X0, X1, Y1 = -12.0, 12.0, 3.0
ANTS = (-0.55, 0.05)            # nest hole
BUSH = (-1.25, 0.25)
TREE = (-2.3, 1.2)
PUDDLE = (1.25, 0.35, 0.34, 0.22)   # x, y, half-width, half-depth
PALE = (1.05, 0.05, 0.9, 0.55)      # x, y, rx, ry of the pale sand patch
GRASS_HIDE = (2.15, 0.05)
SOIL = '#c99d68'                    # dirt: tan, a little darker than her back so she reads but blends (camouflage beat)
PALE_C = '#eddcb6'
STRATA = [(-3.0, '#b07a4e'), (-0.9, '#c48d5e'), (-0.62, '#dcb27e'), (-0.5, '#c99560'), (-0.32, '#e3bf8c'), (-0.24, '#cf9c66'), (-0.07, '#bd8a5a')]
GRASSC = ['#d6c486', '#cbb877', '#c2b36e', '#ddd09a']   # pale straw bunch grass (r1: near-black tufts)

def ground(x, y):
    """walk height: the pale sand patch, the puddle's damp rim and the ant clearing sit a few mm above the soil (no coplanar faces)"""
    e = lambda c, rx, ry: ((x - c[0]) / rx) ** 2 + ((y - c[1]) / ry) ** 2
    if e(PUDDLE, PUDDLE[2] + 0.05, PUDDLE[3] + 0.04) < 1.0: return 0.0055
    if e(PALE, PALE[2] * 0.92, PALE[3] * 0.92) < 1.0: return 0.003
    if e(ANTS, 0.16, 0.15) < 1.0: return 0.0025
    return 0.0

def _scatter_mesh(name, pts, mats, col, ink=0.0016, seg=8):
    """many small flattened pebbles as ONE mesh (fast): pts = [(x, y, r, mat_index)]"""
    bm = bmesh.new()
    for (x, y, r, mi) in pts:
        ret = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=5, radius=r)
        vs = ret['verts']
        for v in vs: v.co = Vector((x + v.co.x, y + v.co.y * 0.85, max(-0.002, v.co.z * 0.55)))
        for f in {f for v in vs for f in v.link_faces}: f.material_index = mi; f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    for m in mats: me.materials.append(m)
    if ink: common.outline(o, ink)
    o['kind'] = 'set'; return o

def build(col=None, dress=True):
    col = col or bpy.context.scene.collection
    rnd = random.Random(11)
    blk = common.box('soil_block', X0, X1, FRONT_Y, Y1, -8.0, 0.0, [bands_mat('hl_bands', [(-8.0, STRATA[0][1])] + STRATA + [(-0.02, SOIL)], -8.0, 0.02, warp=0.02)], col); blk['kind'] = 'set'
    far = common.box('plain', -200, 200, Y1 - 0.05, 260, -0.4, -0.006, [common.toon('plain', '#cfae7c')], col); far['kind'] = 'set'
    # pale sand patch round the puddle (ragged edge, its top a hair above the soil: no coplanar faces)
    pale = common.prim('cylinder', 'pale_sand', (PALE[0], PALE[1], -0.004), (PALE[2], PALE[3], 0.0070), common.toon('pale', PALE_C), vertices=96, col=col)
    for v in pale.data.vertices:
        if v.co.xy.length > 0.5: a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.08 * math.sin(5 * a_) + 0.04 * math.sin(9 * a_ + 1); v.co.x *= k; v.co.y *= k      # soft wavy edge (r1: jagged)
    pale['kind'] = 'set'
    # the puddle: shallow water in a damp dark rim
    rim = common.prim('cylinder', 'puddle_rim', (PUDDLE[0], PUDDLE[1], -0.002), (PUDDLE[2] + 0.05, PUDDLE[3] + 0.04, 0.0075), common.toon('damp', '#b89a72'), vertices=64, col=col); rim['kind'] = 'set'
    for v in rim.data.vertices:
        if v.co.xy.length > 0.5: a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.07 * math.sin(4 * a_ + 0.5) + 0.04 * math.sin(9 * a_); v.co.x *= k; v.co.y *= k
    wt = common.prim('cylinder', 'puddle', (PUDDLE[0], PUDDLE[1], 0.0), (PUDDLE[2], PUDDLE[3], 0.0080), water.wmat('puddle_top', 0.7), vertices=64, col=col); wt['kind'] = 'water'
    for v in wt.data.vertices:
        if v.co.xy.length > 0.5: a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.07 * math.sin(4 * a_ + 0.5) + 0.04 * math.sin(9 * a_); v.co.x *= k * 0.92; v.co.y *= k * 0.9
    # dirt and pebbles everywhere off the pale patch (what her spotty back matches)
    PEB = [common.toon('peb%d' % i, c) for i, c in enumerate(('#9c8468', '#b39878', '#7a6651', '#cdb594', '#8e7a62'))]
    pts = []
    for _ in range(1400):
        x, y = rnd.uniform(-3.2, 3.4), rnd.uniform(FRONT_Y + 0.05, 1.9)
        if ((x - PALE[0]) / PALE[2]) ** 2 + ((y - PALE[1]) / PALE[3]) ** 2 < 1.05: continue
        if math.hypot(x - ANTS[0], y - ANTS[1]) < 0.17: continue
        pts.append((x, y, rnd.uniform(0.004, 0.014) * (2.2 if rnd.random() < 0.06 else 1.0), rnd.randrange(5)))
    _scatter_mesh('pebbles', pts, PEB, col)
    # harvester ant nest: a cleared disc of fine gravel, a low crater, the hole
    nest = common.prim('cylinder', 'ant_clear', (ANTS[0], ANTS[1], -0.003), (0.16, 0.15, 0.0055), common.toon('antclear', '#d4b483'), vertices=64, col=col); nest['kind'] = 'set'
    for v in nest.data.vertices:                         # irregular cleared patch (r1: the hard ellipse + ring read as a giant eye)
        if v.co.xy.length > 0.5: a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.16 * math.sin(3 * a_ + 0.7) + 0.08 * math.sin(7 * a_ + 2); v.co.x *= k; v.co.y *= k
    hole = common.prim('cylinder', 'ant_hole', (ANTS[0] + 0.01, ANTS[1], 0.0), (0.009, 0.007, 0.0062), common.toon('anthole', '#4a3624'), vertices=16, col=col); hole['kind'] = 'set'
    _scatter_mesh('ant_gravel', [(ANTS[0] + rnd.uniform(-0.13, 0.13), ANTS[1] + rnd.uniform(-0.12, 0.12), rnd.uniform(0.002, 0.004), rnd.randrange(2)) for _ in range(160)
                                 if True], [common.toon('gr0', '#c7ac83'), common.toon('gr1', '#a98d6a')], col, ink=0.0, seg=6)
    # set pieces
    tr = TX.mesquite((TREE[0], TREE[1], 0.0), height=2.2, seed=4, col=col, perch=True, perch_dir=(0.75, 0.66))   # honey mesquite, low perch limb
    TX.creosote((BUSH[0], BUSH[1], 0.0), radius=0.26, seed=1, col=col)                  # the creosote bush she darts under
    for (x, y, r, s) in ((-0.2, 0.95, 0.3, 2), (2.7, 1.1, 0.32, 4)): TX.creosote((x, y, 0.0), radius=r, seed=s, col=col)
    for (x, y, sz, s) in ((0.45, 1.25, 1.1, 3), (-3.0, 0.2, 1.3, 5), (1.9, 1.35, 0.9, 7)): TX.prickly_pear((x, y, 0.0), size=sz, seed=s, col=col)
    for (x, y, sz, s) in ((3.2, -0.2, 1.0, 6), (-1.75, 1.6, 1.2, 8)): TX.yucca((x, y, 0.0), size=sz, seed=s, col=col)
    for (x, y, sz, sd) in ((-0.15, 0.6, 1.1, 1), (0.6, -0.45, 0.8, 2), (-1.7, -0.3, 1.3, 3), (2.6, 0.55, 1.0, 4), (-0.9, -0.55, 0.7, 5), (0.15, 0.25, 0.6, 6)):
        rb = common.prim('ico_sphere', 'rock', (x, y, 0.025 * sz), (0.07 * sz, 0.055 * sz, 0.045 * sz), common.toon('rock%d' % sd, ['#a3917a', '#8f806d', '#b5a48b'][sd % 3]), subdivisions=2, col=col)
        common.disp(rb, 0.012 * sz, 0.04 * sz); common.outline(rb, 0.004); rb['kind'] = 'set'
    # dry grass: clumps round the edges and behind; one thick clump (her final hiding place) beyond the puddle
    savanna.build('drygrass', x0=-3.4, x1=3.6, y0=0.75, y1=1.9, z=0.0, height=0.22, density=9, seed=21, colors=GRASSC, col=col, ink=0.0012)
    for (cx, cy, rr, n) in ((GRASS_HIDE[0], GRASS_HIDE[1], 0.2, 1.0), (-1.9, -0.35, 0.18, 0.8), (3.0, -0.4, 0.2, 0.8), (-0.1, -0.62, 0.12, 0.6)):
        savanna.build('drygrass', x0=cx - rr, x1=cx + rr, y0=cy - rr, y1=cy + rr, z=0.0, height=0.16, density=110 * n, seed=int(cx * 10) + 50, colors=GRASSC, col=col, ink=0.0012, blades=7)
    if os.environ.get('LOOK_B'):                         # look B (PETOPIA ref): dense near ground - grit, more pebbles, low grass tufts everywhere she walks
        pts = []
        for _ in range(5000):
            x, y = rnd.uniform(-3.2, 3.4), rnd.uniform(FRONT_Y + 0.02, 1.9)
            if ((x - PALE[0]) / PALE[2]) ** 2 + ((y - PALE[1]) / PALE[3]) ** 2 < 0.9 or math.hypot(x - PUDDLE[0], y - PUDDLE[1]) < 0.12: continue
            pts.append((x, y, rnd.uniform(0.0025, 0.009), rnd.randrange(5)))
        _scatter_mesh('grit', pts, PEB, col, ink=0.0, seg=5)
        for i in range(36):
            cx, cy = rnd.uniform(-2.8, 3.2), rnd.uniform(FRONT_Y + 0.1, 0.8); rr = rnd.uniform(0.04, 0.08)
            if ((cx - PALE[0]) / PALE[2]) ** 2 + ((cy - PALE[1]) / PALE[3]) ** 2 < 1.1 or math.hypot(cx - ANTS[0], cy - ANTS[1]) < 0.2: continue
            savanna.build('drygrass', x0=cx - rr, x1=cx + rr, y0=cy - rr, y1=cy + rr, z=0.0, height=rnd.uniform(0.06, 0.12), density=260, seed=300 + i,
                          colors=GRASSC, col=col, ink=0.0010, blades=5)
    if dress:
        for i in range(46):                              # far thornscrub: scattered mesquites, creosote and prickly pear
            x, y = rnd.uniform(-40, 40), rnd.uniform(Y1 + 1.5, 60)
            if i % 3 == 0: TX.mesquite((x, y, -0.006), height=rnd.uniform(1.8, 2.8), seed=60 + i, col=col, perch=False, dense=0.7)
            elif i % 3 == 1: TX.creosote((x, y, -0.006), radius=rnd.uniform(0.35, 0.6), seed=60 + i, col=col)
            else: TX.prickly_pear((x, y, -0.006), size=rnd.uniform(1.5, 2.5), seed=60 + i, col=col)
        savanna.build('drygrass', x0=-20, x1=20, y0=Y1 - 0.05, y1=30, z=-0.006, height=0.25, density=4, seed=70, colors=GRASSC, col=col, seg=2, blades=6, ink=0)
        TX.hills((0, 120, 0), size=5.0, col=col)
        for loc, sz in (((-8, 45, 10), 2.2), ((7, 50, 12), 2.6), ((18, 44, 9), 2.0), ((-20, 52, 16), 2.6), ((4, 64, 20), 3.0)):
            g_ = sky.build('clouds', loc=loc, size=sz)
            for c in g_.children: c.visible_shadow = False; c['kind'] = 'sky'
    lid = common.box('lid_edge', X0 + 0.05, X1 - 0.05, FRONT_Y - 0.008, FRONT_Y + 0.012, -0.05, 0.003, [common.toon('lidedge', '#c69f6e')], col); common.outline(lid, 0.004); lid['kind'] = 'set'
    for i in range(40):                                  # stones and roots set into the cut face
        x, z_ = rnd.uniform(-4.0, 4.0), -rnd.uniform(0.08, 0.9); r_ = rnd.uniform(0.012, 0.035)
        st = common.prim('uv_sphere', 'cutstone', (x, FRONT_Y + r_ * 0.35, z_), (r_, r_ * 0.8, r_ * 0.7), common.toon('cutstone%d' % (i % 3), ['#a89f93', '#8f877d', '#c2a27e'][i % 3]), segments=10, ring_count=6, col=col)
        common.outline(st, 0.002); st['kind'] = 'set'
    for o in bpy.data.objects:                           # bake squashed scales so ink stays even (savanna lesson)
        if o.type == 'MESH' and 'ink' in o.modifiers and o.data.users == 1 and (max(o.scale) - min(o.scale)) > 1e-3:
            o.data.transform(Matrix.Diagonal(tuple(o.scale)).to_4x4()); o.scale = (1, 1, 1)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    bpy.context.scene['front_y'] = FRONT_Y
    return dict(ground=ground, front_y=FRONT_Y, ANTS=ANTS, BUSH=BUSH, TREE=TREE, PUDDLE=PUDDLE, PALE=PALE, GRASS_HIDE=GRASS_HIDE,
                branch=tuple(tr['perch_top']), branch_dir=tuple(tr['perch_dir']), perch_top=tuple(tr['perch_top']))

def make_ants(n=14, f0=1, f1=2400, col=None, path=None, fps=30, speed=0.025):
    """a trail of harvester ants walking out of the nest along `path` and back, on the global clock. Returns the ant objects."""
    col = col or bpy.context.scene.collection
    path = [Vector(p) for p in (path or [(ANTS[0], ANTS[1], 0.0), (ANTS[0] - 0.1, ANTS[1] - 0.06, 0.0), (ANTS[0] - 0.25, ANTS[1] - 0.1, 0.0), (ANTS[0] - 0.45, ANTS[1] - 0.02, 0.0)])]
    Ls = [(b - a).length for a, b in zip(path[:-1], path[1:])]; L = sum(Ls)
    def at(d):
        d = d % (2 * L); d = d if d <= L else 2 * L - d
        for (a, b), l in zip(zip(path[:-1], path[1:]), Ls):
            if d <= l: return a.lerp(b, d / l), (b - a).normalized()
            d -= l
        return path[-1], (path[-1] - path[-2]).normalized()
    M = common.toon('ant', '#5a2416'); ants = []
    for i in range(n):
        bm = bmesh.new()
        for (x, r) in ((0.0045, 0.0018), (0.0, 0.0014), (-0.005, 0.0022)):
            ret = bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=r)
            for v in ret['verts']: v.co.x += x; v.co.z += 0.0022
        me = bpy.data.meshes.new('ant'); bm.to_mesh(me); bm.free(); me.materials.append(M)
        a = bpy.data.objects.new('ant', me); col.objects.link(a); a['kind'] = 'fx'; ants.append(a)
        for f in range(f0, f1 + 1, 3):
            p, d = at(speed * f / fps + i * 2 * L / n)
            a.location = p + Vector((0, 0.004 * math.sin(i * 1.7), 0)); a.rotation_euler = (0, 0, math.atan2(d.y, d.x))
            a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_euler', frame=f)
    return ants
