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
    if os.environ.get('LOOK_B'): return _scatter_fast(name, pts, mats, col, ink, seg)
    return _scatter_mesh_a(name, pts, mats, col, ink, seg)

def _scatter_fast(name, pts, mats, col, ink=0.0016, seg=8):
    """same pebbles, built with from_pydata (bmesh ops on a growing mesh went quadratic: 6000 pebbles never finished)"""
    import numpy as np
    vseg = max(5, seg // 2); V0 = [(0.0, 0.0, 1.0)]
    for j in range(1, vseg):
        th = math.pi * j / vseg
        for i in range(seg): a_ = 2 * math.pi * i / seg; V0.append((math.sin(th) * math.cos(a_), math.sin(th) * math.sin(a_), math.cos(th)))
    V0.append((0.0, 0.0, -1.0)); V0 = np.array(V0); nv = len(V0); F0 = []
    for i in range(seg): F0.append((0, 1 + i, 1 + (i + 1) % seg))
    for j in range(vseg - 2):
        for i in range(seg):
            a_ = 1 + j * seg + i; b_ = 1 + j * seg + (i + 1) % seg; F0.append((a_, a_ + seg, b_ + seg, b_))
    last = nv - 1; base = 1 + (vseg - 2) * seg
    for i in range(seg): F0.append((base + (i + 1) % seg, base + i, last))
    V, F, MI = [], [], []
    for k, (x, y, r, mi) in enumerate(pts):
        v = V0 * r; v[:, 1] *= 0.85; v[:, 2] = np.maximum(-0.002, v[:, 2] * 0.55); v[:, 0] += x; v[:, 1] += y
        V.append(v); o = k * nv; F += [tuple(i + o for i in f) for f in F0]; MI += [mi] * len(F0)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist() if V else [], [], F); me.update()
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(MI))
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if ink: common.outline(o, ink)
    o['kind'] = 'set'; return o

def _scatter_mesh_a(name, pts, mats, col, ink=0.0016, seg=8):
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
    if os.environ.get('LOOK_B'): return build_b(col, dress)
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
    if os.environ.get('LOOK_B'):                         # v005 (aadi: 'wtf are those ants'): real ant shapes, harvester-ant red
        me = _ant_mesh('ant_b', common.toon('ant_body_b', '#b0391c'), common.toon('ant_head_b', '#7a2412'), common.toon('ant_leg_b', '#5a1c0e'))
        for i in range(n):
            a = bpy.data.objects.new('ant', me); col.objects.link(a); a['kind'] = 'fx'; ants.append(a)
            if i == 0: common.outline(a, 0.0004)
            else:
                m0 = ants[0].modifiers['ink']; md = a.modifiers.new('ink', 'SOLIDIFY'); md.thickness = m0.thickness; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False; md.material_offset = m0.material_offset
            for f in range(f0, f1 + 1, 3):
                p, d = at(speed * f / fps + i * 2 * L / n)
                a.location = p + Vector((0, 0.004 * math.sin(i * 1.7), 0)); a.rotation_euler = (0, 0, math.atan2(d.y, d.x))
                a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_euler', frame=f)
        return ants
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


# ======================================================================================================================
# LOOK B v005 set (aadi 2026-12-03 on v004: "trash ... too low poly and low quality ... use bright colours, study the beaver
# video ... the environment is too small, the void is visible"). Same layout and walk heights as above (the film's blocking
# keeps working), but: one continuous ground to the horizon (no cut face, no edge), bright beaver-palette colours, dense
# small detail where she walks, mid and far rings of scrub all round, hills all round the horizon, clouds and a sun disc.
SAND_B = '#e4b27a'; DIRT_B = '#c99460'; LIGHT_B = '#f0cf98'; CAMO_B = '#b98a5e'; PALE_B = '#f6e3b8'; FAR_B = '#e9c48e'
SKY_B = ('#a8dbfa', '#b7e3fb')                  # horizon / top (style.md)

def _wavy_disc(name, x, y, rx, ry, z, mat, col, seed, wob=0.12, n=72, h=0.0012):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.3) for _ in range(3)]
    o = common.prim('cylinder', name, (x, y, z - h / 2), (rx, ry, h / 2), mat, vertices=n, col=col)
    for v in o.data.vertices:
        if v.co.xy.length > 0.5:
            a_ = math.atan2(v.co.y, v.co.x); k = 1 + wob * (math.sin(3 * a_ + ph[0]) * 0.6 + math.sin(7 * a_ + ph[1]) * 0.3 + math.sin(13 * a_ + ph[2]) * 0.15)
            v.co.x *= k; v.co.y *= k
    for p in o.data.polygons: p.use_smooth = False
    o['kind'] = 'set'; return o

def _merge(objs, name, col):
    """fold a set piece's objects into ONE mesh (materials kept, ink re-added once): far copies are then one object each"""
    bm = bmesh.new(); mats = []
    drop = [o for o in objs if 'fruit' in o.name or 'flower' in o.name or 'spine' in o.name or 'areole' in o.name]   # far copies: no tiny dots (they read as dark noise)
    for o in drop: bpy.data.objects.remove(o, do_unlink=True)
    objs = [o for o in objs if o not in drop]
    for o in objs:
        me = o.data; idx = {}
        for i, m in enumerate(me.materials):
            if m is None or m.name.startswith('ink'): continue
            if m not in mats: mats.append(m)
            idx[i] = mats.index(m)
        tmp = bmesh.new(); tmp.from_mesh(me); tmp.transform(o.matrix_world)
        for f in tmp.faces: f.material_index = idx.get(f.material_index, 0)
        m2 = bpy.data.meshes.new('tmp'); tmp.to_mesh(m2); tmp.free(); bm.from_mesh(m2); bpy.data.meshes.remove(m2)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['kind'] = 'set'; common.outline(o, 0.006); return [o]

def _inst(protos, loc, rz, s, col):
    out = []
    for p in protos:
        o = p.copy(); col.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s, s, s); o['kind'] = 'set'; out.append(o)
    return out

def build_b(col, dress=True):
    import look_b                                  # v005: the set stays clean flat beaver toon - look B paints only the characters
    look_b.KINDS.update({p: None for p in ('bleaf', 'mesqb', 'creob', 'pearb', 'tuft', 'twig', 'rockb', 'pebb', 'camop', 'sand_b', 'dirt_b', 'light_b', 'camo_b',
                                           'pale_b', 'damp_b', 'far_b', 'antclear_b', 'antmound_b', 'anthole', 'gr0', 'gr1', 'hillb', 'ant_', 'sun', 'hill')})
    rnd = random.Random(11); _T0 = __import__('time').time()
    h_, z_ = sky._world(); h_.outputs[0].default_value = (*common.srgb(SKY_B[0]), 1); z_.outputs[0].default_value = (*common.srgb(SKY_B[1]), 1)
    if os.environ.get('SET_DEBUG'): print('build_b: %s %.1f' % ('one ground to the horizon: a', __import__('time').time() - _T0), flush=True)
    # one ground to the horizon: a big slab plus a far disc (no cut face, no edge from any camera)
    g = common.box('ground_b', -90, 90, -90, 90, -1.0, 0.0, [common.toon('sand_b', SAND_B)], col); g['kind'] = 'set'
    far = common.prim('cylinder', 'far_plain', (0, 0, -0.03), (2500, 2500, 0.02), common.toon('far_b', FAR_B), vertices=96, col=col); far['kind'] = 'set'
    if os.environ.get('SET_DEBUG'): print('build_b: %s %.1f' % ('ground colour variety: soft ', __import__('time').time() - _T0), flush=True)
    # ground colour variety: soft darker dirt and lighter sand patches (no gradients: flat toon patches with wavy edges)
    PD, PL = common.toon('dirt_b', DIRT_B), common.toon('light_b', LIGHT_B)
    for i in range(90):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-5, 9)
        if ((x - PALE[0]) / (PALE[2] + 0.3)) ** 2 + ((y - PALE[1]) / (PALE[3] + 0.3)) ** 2 < 1.0: continue
        r = rnd.uniform(0.15, 0.7) * (1.0 + 0.15 * max(0.0, y))
        _wavy_disc('ground_patch', x, y, r, r * rnd.uniform(0.5, 0.9), 0.0004 + 0.0002 * (i % 3), PD if i % 3 else PL, col, 100 + i, wob=0.18)
    if os.environ.get('SET_DEBUG'): print('build_b: %s %.1f' % ('her dirt: the bush / ant gro', __import__('time').time() - _T0), flush=True)
    # her dirt: the bush / ant ground is darker and speckled like her back (camouflage beat: zoomed in she melts into it)
    _wavy_disc('camo_ground', -0.95, -0.05, 1.05, 0.62, 0.0012, common.toon('camo_b', CAMO_B), col, 7, wob=0.10, n=128)
    pale = _wavy_disc('pale_sand', PALE[0], PALE[1], PALE[2], PALE[3], 0.003, common.toon('pale_b', PALE_B), col, 8, wob=0.06, n=128, h=0.006)
    rim = _wavy_disc('puddle_rim', PUDDLE[0], PUDDLE[1], PUDDLE[2] + 0.05, PUDDLE[3] + 0.04, 0.0055, common.toon('damp_b', '#a87b55'), col, 9, wob=0.07, n=96, h=0.0075)
    wt = _wavy_disc('puddle', PUDDLE[0], PUDDLE[1], PUDDLE[2] * 0.93, PUDDLE[3] * 0.9, 0.0080, water.wmat('puddle_top', 0.7), col, 9, wob=0.07, n=96, h=0.008); wt['kind'] = 'water'
    if os.environ.get('SET_DEBUG'): print('build_b: %s %.1f' % ('pebbles and grit: warm + gre', __import__('time').time() - _T0), flush=True)
    # pebbles and grit: warm + grey stones; on her dirt the speckle uses her own blotch colours (dark brown, cream, rust)
    PEB = [common.toon('pebb%d' % i, c) for i, c in enumerate(('#979fa6', '#b7bec4', '#c99a6c', '#a77a52', '#e7cfa6'))]
    CAMOP = [common.toon('camop%d' % i, c) for i, c in enumerate(('#6a4e36', '#ead9b8', '#8d6d4e', '#9b7652', '#c4a463'))]   # her blotch / cream / body browns
    def off_pale(x, y, m=1.05): return ((x - PALE[0]) / PALE[2]) ** 2 + ((y - PALE[1]) / PALE[3]) ** 2 >= m
    def camo(x, y): return ((x + 0.95) / 1.0) ** 2 + ((y + 0.05) / 0.58) ** 2 < 1.0
    pts, cp = [], []
    for _ in range(6000):
        x, y = rnd.uniform(-5, 5.5), rnd.uniform(-3.5, 3.5)
        if not off_pale(x, y) or math.hypot(x - ANTS[0], y - ANTS[1]) < 0.17: continue
        r = rnd.uniform(0.0035, 0.012) * (2.0 if rnd.random() < 0.06 else 1.0)
        (cp if camo(x, y) else pts).append((x, y, r, rnd.randrange(5)))
    for _ in range(1100):                                            # extra speckle on her dirt
        x, y = rnd.uniform(-1.95, 0.05), rnd.uniform(-0.63, 0.53)
        if camo(x, y) and math.hypot(x - ANTS[0], y - ANTS[1]) > 0.17: cp.append((x, y, rnd.uniform(0.003, 0.009), rnd.randrange(5)))
    _scatter_mesh('pebbles', [p for p in pts if p[2] < 0.010], PEB, col, ink=0.0012, seg=16); _scatter_mesh('pebbles_big', [p for p in pts if p[2] >= 0.010], PEB, col, ink=0.0012, seg=32); _scatter_mesh('camo_speckle', cp, CAMOP, col, ink=0.0, seg=24)
    gp = [(rnd.uniform(-5, 5.5), rnd.uniform(-3.5, 3.5), rnd.uniform(0.002, 0.005), rnd.randrange(5)) for _ in range(9000)]
    _scatter_mesh('grit', [p for p in gp if off_pale(p[0], p[1], 0.9) and math.hypot(p[0] - PUDDLE[0], p[1] - PUDDLE[1]) > 0.12], PEB, col, ink=0.0, seg=6)
    if os.environ.get('SET_DEBUG'): print('build_b: %s %.1f' % ('harvester ant nest', __import__('time').time() - _T0), flush=True)
    # harvester ant nest
    nest = _wavy_disc('ant_clear', ANTS[0], ANTS[1], 0.16, 0.15, 0.0025, common.toon('antclear_b', '#dcb886'), col, 12, wob=0.16, h=0.0055)
    mound = common.prim('uv_sphere', 'ant_mound', (ANTS[0] + 0.01, ANTS[1], 0.0), (0.045, 0.040, 0.012), common.toon('antmound_b', '#d1a875'), segments=24, ring_count=12, col=col); mound['kind'] = 'set'
    hole = common.prim('cylinder', 'ant_hole', (ANTS[0] + 0.01, ANTS[1], 0.010), (0.010, 0.008, 0.003), common.toon('anthole', '#4a3624'), vertices=20, col=col); hole['kind'] = 'set'
    _scatter_mesh('ant_gravel', [(ANTS[0] + rnd.uniform(-0.13, 0.13), ANTS[1] + rnd.uniform(-0.12, 0.12), rnd.uniform(0.002, 0.004), rnd.randrange(2)) for _ in range(220)],
                  [common.toon('gr0', '#c7ac83'), common.toon('gr1', '#a98d6a')], col, ink=0.0, seg=6)
    if os.environ.get('SET_DEBUG'): print('build_b: %s %.1f' % ('hero set pieces (same spots ', __import__('time').time() - _T0), flush=True)
    # hero set pieces (same spots as look A)
    tr = TX.mesquite_b((TREE[0], TREE[1], 0.0), height=2.2, seed=4, col=col, perch=True, perch_dir=(0.75, 0.66))
    TX.creosote_b((BUSH[0], BUSH[1], 0.0), radius=0.26, seed=1, col=col)
    for (x, y, r, s_) in ((-0.2, 0.95, 0.3, 2), (2.7, 1.1, 0.32, 4), (-2.9, -0.6, 0.28, 9), (3.4, -0.9, 0.3, 10)): TX.creosote_b((x, y, 0.0), radius=r, seed=s_, col=col)
    for (x, y, sz, s_) in ((0.45, 1.25, 1.1, 3), (-3.0, 0.2, 1.3, 5), (1.9, 1.35, 0.9, 7), (3.2, -0.2, 1.0, 6), (-1.75, 1.6, 1.2, 8), (-2.2, -1.5, 0.8, 11)):
        TX.prickly_pear_b((x, y, 0.0), size=sz, seed=s_, col=col)
    RK = [common.toon('rockb%d' % i, c) for i, c in enumerate(('#979fa6', '#aab2b8', '#c9a27a'))]
    TX.rocks_b('rocks', [(x, y, r_, i % 3) for i, (x, y, r_) in enumerate(((-0.15, 0.6, 0.075), (0.6, -0.45, 0.06), (-1.7, -0.3, 0.09), (2.6, 0.55, 0.07), (-0.9, -0.55, 0.05),
                                                                         (0.15, 0.25, 0.04), (-2.5, 0.9, 0.11), (1.6, -1.2, 0.08), (3.0, 1.6, 0.12), (-3.6, 1.4, 0.1)))], col, RK)
    small = [(rnd.uniform(-4.5, 5), rnd.uniform(-3, 3), rnd.uniform(0.015, 0.035), rnd.randrange(3)) for _ in range(70)]
    TX.rocks_b('rocks_small', [p for p in small if off_pale(p[0], p[1], 1.2) and math.hypot(p[0] - ANTS[0], p[1] - ANTS[1]) > 0.25], col, RK)
    if os.environ.get('SET_DEBUG'): print('build_b: %s %.1f' % ('grass tufts everywhere off h', __import__('time').time() - _T0), flush=True)
    # grass tufts everywhere off her paths; a thick clump at GRASS_HIDE (her final hiding place)
    tp = []
    for _ in range(420):
        x, y = rnd.uniform(-5, 5.5), rnd.uniform(-3.2, 3.2)
        if not off_pale(x, y, 1.25) or math.hypot(x - ANTS[0], y - ANTS[1]) < 0.3 or abs(y - (-0.42 + (x + 0.5) * 0.25)) < 0.08 and -0.9 < x < 1.0: continue
        tp.append((x, y, 0.0, rnd.uniform(0.045, 0.13) * (1.3 if y > 1.0 else 1.0), rnd.randrange(5)))
    for _ in range(26): tp.append((GRASS_HIDE[0] + rnd.uniform(-0.18, 0.18), GRASS_HIDE[1] + rnd.uniform(-0.15, 0.15), 0.0, rnd.uniform(0.12, 0.2), rnd.randrange(3)))
    TX.tufts('tufts', tp, col)
    TX.tufts('tufts_front', [(rnd.uniform(-5, 5.5), rnd.uniform(-3.4, -1.3), 0.0, rnd.uniform(0.05, 0.1), rnd.randrange(3)) for _ in range(120)], col,
             colors=('#8a9a3e', '#77893a', '#6c8034'))               # darker foreground layer (depth)
    TX.twigs('twigs', [(x, y, rnd.uniform(0.05, 0.14), rnd.uniform(0, 6.3)) for x, y in ((rnd.uniform(-4.5, 5), rnd.uniform(-3, 3)) for _ in range(90)) if off_pale(x, y, 1.1)], col)
    if dress:
        # mid and far scrub rings all round (linked copies of a few prototypes: cheap)
        PROT = []
        for k in range(3):
            PROT.append(_merge(TX.mesquite_b((0, 0, 0), height=2.0 + 0.4 * k, seed=60 + k, col=col, perch=False)['parts'], 'far_mesq', col))
            PROT.append(_merge(TX.creosote_b((0, 0, 0), radius=0.35 + 0.1 * k, seed=70 + k, col=col), 'far_creo', col))
            PROT.append(_merge(TX.prickly_pear_b((0, 0, 0), size=1.4 + 0.4 * k, seed=80 + k, col=col), 'far_pear', col))
        for P_ in PROT:
            for o in P_: o.location.x += 0.0; o.hide_render = True; o.hide_viewport = True       # prototypes themselves stay hidden
        placed = 0
        for i in range(280):                                         # r1b: sparse thornscrub, not an orchard: open ground between plants
            a = rnd.uniform(0, 2 * math.pi); R = 6.5 + rnd.random() ** 1.3 * 75.0
            x, y = R * math.sin(a), R * math.cos(a)
            if -6.5 < x < 7.0 and -4.5 < y < 4.5: continue
            u = rnd.random(); k = 3 * rnd.randrange(3) + (0 if u < 0.25 else 1 if u < 0.7 else 2); s_ = rnd.uniform(0.8, 1.3) * (1.0 if k % 3 == 0 else 1.0 + R / 40.0)
            objs = _inst(PROT[k], (x, y, 0.0), rnd.uniform(0, 6.3), s_, col)
            for o in objs: o.hide_render = False; o.hide_viewport = False
            placed += 1
        TX.tufts('tufts_mid', [(R_ * math.sin(a_), R_ * math.cos(a_), 0.0, rnd.uniform(0.1, 0.22), rnd.randrange(5))
                               for a_, R_ in ((rnd.uniform(0, 6.283), 5.5 + rnd.random() * 14.0) for _ in range(500))], col, ink=0.0)
        TX.hills_ring(col)
        for i in range(16):                                         # clouds all round the sky
            a = i * 2 * math.pi / 16 + rnd.uniform(-0.15, 0.15); R = rnd.uniform(70, 110)
            g_ = sky.build('clouds', loc=(R * math.sin(a), R * math.cos(a), rnd.uniform(18, 40)), size=rnd.uniform(5, 9), seed=i)
            g_.rotation_euler = (0, 0, -a)
            for c in g_.children: c.visible_shadow = False; c['kind'] = 'sky'
        sun_ = sky.build('sun', loc=sky.skypos(18, 34, R=95.0, base=(0, 0, 0)), size=1.5)
        sun_.rotation_euler = (0, 0, 0)
        for c in sun_.children: c.visible_shadow = False; c['kind'] = 'sky'
        SUN_POS = sky.skypos(18, 34, R=95.0, base=(0, 0, 0))
    for o in bpy.data.objects:                           # bake squashed scales so ink stays even (savanna lesson); skip shared (instanced) meshes
        if o.type == 'MESH' and 'ink' in o.modifiers and o.data.users == 1 and (max(o.scale) - min(o.scale)) > 1e-3:
            o.data.transform(Matrix.Diagonal(tuple(o.scale)).to_4x4()); o.scale = (1, 1, 1)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    bpy.context.scene['front_y'] = FRONT_Y
    return dict(ground=ground, front_y=FRONT_Y, ANTS=ANTS, BUSH=BUSH, TREE=TREE, PUDDLE=PUDDLE, PALE=PALE, GRASS_HIDE=GRASS_HIDE,
                branch=tuple(tr['perch_top']), branch_dir=tuple(tr['perch_dir']), perch_top=tuple(tr['perch_top']),
                SUN=tuple(sky.skypos(18, 34, R=95.0, base=(0, 0, 0))))

def _ant_mesh(name, M, MH, ML):
    """a harvester ant (~12 mm, a touch big so it reads on a phone): head, thorax, round gaster, 6 bent legs, antennae"""
    bm = bmesh.new()
    def blob(x, z, rx, ry, rz, mi):
        r_ = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
        for v in r_['verts']: v.co = Vector((x + v.co.x * rx, v.co.y * ry, z + v.co.z * rz))
        for f in {f for v in r_['verts'] for f in v.link_faces}: f.material_index = mi
    blob(0.0050, 0.0030, 0.0019, 0.0017, 0.0016, 1); blob(0.0012, 0.0031, 0.0022, 0.0012, 0.0013, 0); blob(-0.0040, 0.0034, 0.0032, 0.0025, 0.0024, 0)
    def stick(a, b, r):
        a, b = Vector(a), Vector(b); d = b - a; r_ = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=r, radius2=r * 0.7, depth=d.length)
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        for v in r_['verts']: v.co = a.lerp(b, 0.5) + q @ v.co
        for f in {f for v in r_['verts'] for f in v.link_faces}: f.material_index = 2
    for s in (-1, 1):
        for k, dx in enumerate((0.0022, 0.0010, -0.0004)):
            kn = (dx + (k - 1) * 0.0012, s * 0.0040, 0.0042); ft = (dx + (k - 1) * 0.0030, s * 0.0062, 0.0)
            stick((dx, s * 0.0008, 0.0028), kn, 0.00035); stick(kn, ft, 0.0003)
        stick((0.0064, s * 0.0007, 0.0040), (0.0082, s * 0.0028, 0.0058), 0.00025); stick((0.0082, s * 0.0028, 0.0058), (0.0102, s * 0.0034, 0.0046), 0.0002)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (M, MH, ML): me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return me
