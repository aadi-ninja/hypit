# Mountain goat vs snow leopard: the one connected set.
#   build() -> dict(ground=fn(x, y) -> z, ledge_y=fn(x) -> walk-line y on the hero ledge, ledge_z=fn(x), face=fn(x, z) -> wall y, ...)
# Layout (metres; x = along the cliff, y = depth with the camera at -y, z = up):
#   - Alpine meadow (z ~ 0) on the left, x < ~0.5, ending in a rocky lip over a gorge.
#   - The MOUNTAINSIDE runs behind everything (y ~ 3) from the gorge floor (z = -90) up to a jagged snowy ridge (z ~ 9-17):
#     ribs, gullies, jointed blocks, tilted strata, lichen and shrubs in the cracks, snow on the high ledgy facets.
#   - The ROUTE starts at the lip: broken ledges, a wedged block and a slanted slab at different depths, with gaps to jump,
#     rising above the 90 m drop to the nursery.
#   - The NURSERY LEDGE: a wider shelf with an overhang, high on the wall at the right (the kid's hiding place).
#   - Far below: the valley floor with a river and tiny pines, so the drop reads. Behind: snowy peaks, clouds, sky.
import math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import chars                                       # puts library / rigs / motion on sys.path
import bpy
import common, mountain, trees, rocks_plants, sky
from mathutils import Vector

# The ROUTE (Gate 3 round 4, after the natural-mountain reference): not one smooth ramp but broken ledges, a wedged block and a
# slanted slab at different depths and angles, with gaps mum has to JUMP. (x, top z) polylines; dy pushes the rock around a
# segment out of (-) or into (+) the mountain so the steps sit at different depths.
ROUTE = [dict(path=[(0.3, 0.0), (0.8, 0.06), (1.3, 0.12)], w=0.28, thick=0.24, dy=0.0),     # thin lips (~22 cm walkable)
         dict(path=[(2.2, 0.55), (2.7, 0.68), (3.1, 0.8)], w=0.28, thick=0.28, dy=0.0),
         dict(path=[(3.9, 1.35), (4.5, 1.4)], w=0.32, thick=0.5, dy=0.0),                      # a block wedged in the face
         dict(path=[(5.3, 2.45), (5.62, 2.43), (5.85, 2.15), (6.4, 1.85)], w=0.3, thick=0.3, dy=0.0),     # flat top where she stands (all four hooves down)       # steep slab she steps DOWN (dewclaws)
         dict(path=[(7.3, 2.55), (8.2, 2.75)], w=0.28, thick=0.26, dy=0.0)]
LEDGE = [p for sg in ROUTE for p in sg['path']]                                            # (compat: the whole route, x -> z)
LEDGE_W = 0.2
NURSERY = [(9.4, 3.66), (10.4, 3.72), (11.6, 3.76), (12.4, 3.78), (13.0, 3.77)]; NURSERY_W = 0.5
BUTTRESS = [(1.4, -3.4, 2.2, 1.6), (6.3, -6.6, 2.8, 2.0), (10.8, -4.6, 2.4, 1.8), (3.9, -12.5, 2.6, 2.4), (14.5, -9.0, 3.2, 2.4)]
SEGS = ROUTE + [dict(path=NURSERY, w=NURSERY_W, thick=0.4, dy=0.0, nursery=True)]
KIDLIP = dict(path=[(13.2, 3.5), (13.7, 3.53)], w=0.22, thick=0.22, dy=0.0)      # a thin lip just past the nursery: the kid's first step
SEGS = SEGS + [KIDLIP]
EDGE = lambda y: 0.45 + 0.25 * math.sin(y * 0.9)      # the meadow lip (x of the drop) as a function of y
FLOOR = -175.0                                       # the cliff is taller than a 50-storey building (~150 m)

def _interp(P, x):
    if x <= P[0][0]: return P[0][1]
    for (ax, az), (bx, bz) in zip(P[:-1], P[1:]):
        if x <= bx: return az + (bz - az) * (x - ax) / (bx - ax)
    return P[-1][1]

def build(col=None, dress=True):
    rnd = random.Random(4)
    base = mountain.face_fn(base_y=3.0, lean=0.06, amp=0.35, seed=1)
    def near(x, z):
        """(weight 0..1, dy) of the route segment / overhang nearest to (x, z): there the face is calm so ledges sit cleanly"""
        best = (0.0, 0.0)
        for sg in SEGS:
            P = sg['path']; dx = max(P[0][0] - x, 0.0, x - P[-1][0]); dz = z - _interp(P, x)
            wx = 1.0 - min(1.0, dx / 0.7); wz = 1.0 - min(1.0, max(0.0, -0.8 - dz, dz - 1.5) / 0.7)
            w = (wx * wx * (3 - 2 * wx)) * (wz * wz * (3 - 2 * wz))
            if w > best[0]:
                wd = 1.0 - min(1.0, max(0.0, dz - 0.5) / 0.5)          # the depth step stays below head height (it hid mum from the camera)
                best = (w, sg['dy'] * wd)
        if 8.9 < x < 13.3 and 3.5 < z < 7.2: best = (1.0, best[1])                            # nursery + overhang
        if ROUTE[0]['path'][0][0] - 0.9 < x < NURSERY[0][0] + 0.3:                               # the whole route corridor, gaps included:
            dzr = z - _interp(LEDGE, x)                                                          # no rock bulge where hooves, head or a jump pass
            wz_ = 1.0 - min(1.0, max(0.0, -0.9 - dzr, dzr - 1.7) / 0.6)
            if wz_ > best[0]: best = (wz_, best[1])
        if -3.0 < x < 0.8 and -0.8 < z < 1.7: best = (max(best[0], min(1.0, (x + 3.0) / 0.8)), best[1])   # the meadow strip mum runs along to the lip
        return best
    rel = mountain.side_relief(seed=1, calm=lambda x, z: near(x, z)[0])
    def face(x, z):
        w, dy = near(x, z); return base(x, z) - rel(x, z) + w * dy
    # the mountain itself: one broken, faceted face with ribs, gullies, jointed blocks, tilted strata, lichen, snow, a jagged ridge
    cliff = mountain.build('mountainside', x0=-60, x1=70, z0=FLOOR, z1=24.0, face=lambda x, z: face(x, z) + 0.07 * near(x, z)[0], clean=True,
                           top_cap=lambda x: 3.2 + 7.0 * max(0.0, x + 1.6),      # behind the meadow the rock is low: the forested ridge + far range show over it
                             # coarse facets: set back a hair along the route so they never cut over a hoof
                            step=0.55, snowline=13.5, seed=1, col=col)
    meadow = mountain.build('meadow', x0=-60, x1=1.2, y0=-14, y1=3.2, z=0.0, edge=EDGE, seed=2, bands=mountain.WARM_BANDS, col=col)
    for i, sg in enumerate(SEGS):
        mountain.build('ledge', path=sg['path'], width=sg['w'], thick=sg['thick'], face=face, seed=3 + i, ledge_color=['#c39274', '#b5866b', '#c89d7d'][i % 3], col=col, rocky=True)
    # overhang above the nursery (shelter): a faceted rock roof growing out of the face, clear of mum's horns
    mountain.build('overhang', x0=9.2, x1=12.9, z=5.75, face=face, size=1.15, thick=0.85, seed=7, color='#b08f72', col=col)
    # the drop: rock buttresses under the route falling away into layered mist, pines on their tops for scale
    for i, (bx, bt, bw, br) in enumerate(BUTTRESS):
        mountain.build('buttress', loc=(bx, bt), width=bw, z0=-130.0, face=face, size=br, seed=30 + i, col=col)
        if dress:
            for k in range(2):
                px = bx + (k - 0.5) * bw * 0.35; trees.build('pine', loc=(px, face(px, bt) - br * 0.55, bt + 0.05), height=rnd.uniform(1.3, 1.9), seed=80 + 2 * i + k, col=col)
    # mid-scale detail so the face reads as rock up close: straight joint cracks, little decorative ledges with scree and tufts
    mountain.build('cracks', x0=-3.0, x1=16.0, z0=-10.0, z1=9.5, face=face, size=26, seed=11, col=col,
                   avoid=[(sg['path'][0][0] - 0.5, sg['path'][-1][0] + 0.5, sg['path'][0][1] - 0.6, sg['path'][-1][1] + 1.6) for sg in SEGS] + [(8.8, 13.4, 2.8, 8.0)])
    chips = []
    for i in range(26):
        x, z = rnd.uniform(-2.5, 16.0), rnd.uniform(-7.0, 9.0)
        if near(x, z)[0] > 0.02 or near(x, z + 1.0)[0] > 0.02 or (x < 0.9 and z > -1.5): continue
        L_ = rnd.uniform(0.5, 1.3); pth = [(x, z), (x + L_, z + rnd.uniform(-0.15, 0.25))]
        mountain.build('ledge', path=pth, width=rnd.uniform(0.09, 0.14), thick=rnd.uniform(0.1, 0.18), face=face, seed=200 + i,
                       ledge_color=['#b5866b', '#c39274', '#a98172'][i % 3], col=col, rocky=True)
        for k in range(rnd.randint(2, 6)):                                         # loose chips lying on it
            xx = x + rnd.uniform(0.1, L_ - 0.1); zz = z + (pth[1][1] - z) * (xx - x) / L_
            chips.append((xx, face(xx, zz) + 0.06 - rnd.uniform(0.07, 0.11), zz))
        if dress and i % 3 == 0: rocks_plants.build('tuft', loc=(x + L_ * 0.5, face(x + L_ * 0.5, z) - 0.04, z + 0.01), size=1.2, seed=300 + i)
    # scree: chips on the buttress tops, and below the route ledges on the face's small shelves
    for i, (bx, bt, bw, br) in enumerate(BUTTRESS):
        for k in range(14):
            px = bx + rnd.uniform(-0.4, 0.4) * bw * 0.6; chips.append((px, face(px, bt) - br * rnd.uniform(0.25, 0.75), bt + 0.06))
    mountain.build('scree', path=chips, size=1.0, seed=17, color='#a88f7d', col=col)
    # shrubs and grass clumps rooted in cracks on the face (the reference walls are full of them), never on the route
    if dress:
        for i in range(34):
            x, z = rnd.uniform(-3.5, 18.0), rnd.uniform(-8.0, 9.0)
            if near(x, z)[0] > 0.05 or (x < 0.9 and z > -1.0): continue
            c_ = ['#5e9a50', '#6fae5c', '#4f8a48'][i % 3]
            for k in range(3):                                   # a clump of three small blobs sunk in a crack, not a disc
                sz = rnd.uniform(0.12, 0.26); xx, zz = x + rnd.uniform(-0.25, 0.25), z + rnd.uniform(-0.12, 0.15)
                b = common.prim('ico_sphere', 'shrub', (xx, face(xx, zz) - sz * 0.25, zz), (sz, sz * 0.9, sz * 0.75), common.toon('shrub' + c_, c_), subdivisions=2, col=col)
                common.outline(b, 0.008); b['kind'] = 'set'
    mountain.build('valley', x0=-260, x1=260, y0=-420, y1=2.0, z=FLOOR, seed=3, col=col)
    mountain.build('peaks', loc=(10, 150, 2), size=1.6, seed=1, col=col)
    far = mountain.build('peaks', loc=(-20, 300, -30), size=2.6, seed=5, col=col)          # a far blue-grey range behind
    for m_ in far.data.materials: pass

    sky.build('world')
    # mist layers in the gorge, so the drop below the ledge reads as deep (no ink, semi-transparent)
    mm = bpy.data.materials.new('gorge_mist'); mm.use_nodes = True; N = mm.node_tree.nodes; Lk = mm.node_tree.links
    for x_ in list(N): N.remove(x_)
    o_ = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    em.inputs[0].default_value = (*common.srgb('#e4f1fb'), 1); mx.inputs[0].default_value = 0.24     # thin layers: depth fades in steps
    Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], o_.inputs[0])
    try: mm.surface_render_method = 'BLENDED'
    except Exception: mm.blend_method = 'BLEND'
    for zm in (-5.5, -10.0, -16.0, -24.0, -36.0, -60.0, -100.0, -140.0):
        me_ = bpy.data.meshes.new('mist'); me_.from_pydata([(-30, -60, zm), (60, -60, zm), (60, 4, zm), (-30, 4, zm)], [], [(0, 1, 2, 3)])
        mo = bpy.data.objects.new('gorge_mist', me_); (col or bpy.context.scene.collection).objects.link(mo); me_.materials.append(mm)
        mo['kind'] = 'fx'; mo.visible_shadow = False
    # near layer behind the meadow: a green forested ridge (rolling hills + pines), then the far blue-grey range
    for i in range(7):
        hx = -62 + i * 9.0; hz = rnd.uniform(5.0, 9.0)
        h_ = common.prim('uv_sphere', 'greenridge', (hx, 22.0 + rnd.uniform(-3, 3), -2.0), (7.5, 5.0, hz), common.toon('ridge_green' + str(i % 2), ['#8fcf73', '#7fc067'][i % 2]), segments=24, ring_count=12, col=col)
        common.outline(h_, 0.12); h_['kind'] = 'set'
        for k in range(6):
            px = hx + rnd.uniform(-5, 5); pz = hz * math.sqrt(max(0.0, 1 - ((px - hx) / 7.5) ** 2)) - 2.6
            trees.build('pine', loc=(px, 18.0 + rnd.uniform(-1, 2), pz), height=rnd.uniform(2.6, 4.2), seed=300 + i * 6 + k, col=col)
    for loc, sz in (((-30, 40, 16), 2.0), ((-12, 38, 19), 1.6), ((6, 42, 21), 1.8), ((20, 36, 18), 1.5), ((-45, 45, 20), 2.2), ((34, 44, 22), 1.9), ((-22, 32, 23), 1.4), ((12, 30, 25), 1.3),
                    ((-6, 70, 30), 3.2), ((-40, 60, 48), 2.6), ((-18, 55, 52), 2.2), ((2, 60, 58), 2.8), ((24, 58, 50), 2.4), ((46, 62, 46), 2.6), ((-30, 48, 38), 1.8),
                    ((14, 46, 40), 1.7), ((36, 50, 36), 1.9), ((-8, 40, 34), 1.5), ((-52, 70, 40), 3.0), ((14, 80, 36), 2.6), ((30, 90, 28), 3.0), ((-25, 60, 22), 2.4), ((4, 55, 20), 2.0), ((22, 50, 24), 2.2),
                    ((-14, 90, 40), 3.4), ((40, 100, 34), 3.0), ((-35, 110, 30), 3.0), ((10, 120, 46), 3.6), ((-2, 45, 17), 1.8), ((32, 60, 18), 1.9)):
        g_ = sky.build('clouds', loc=loc, size=sz)
        for c in g_.children: c.visible_shadow = False; c['kind'] = 'set'
    def seg_at(x):
        """the route segment under x (or the nearest one)"""
        return min(SEGS, key=lambda sg: max(sg['path'][0][0] - x, 0.0, x - sg['path'][-1][0]))
    def walk_y(sg, x): return face(x, _interp(sg['path'], x)) - 0.17      # body line: flank just clear of the face, body over the drop;
                                                                          # hooves are pulled in under it onto the thin lip (motion stance=)
    yc = lambda x: walk_y(seg_at(x), x)
    yn = lambda x: walk_y([sg for sg in SEGS if sg.get('nursery')][0], x)
    def ground(x, y):
        # the highest walkable surface under (x, y): meadow, any route segment, the nursery
        c = []
        if x < EDGE(y) - 0.05 and not (x > EDGE(y) - 0.5 and y > face(x, 0.0) + 0.06 - ROUTE[0]['w'] - 0.04): c.append(meadow_z(x, y))
        for sg in SEGS:
            P = sg['path']
            if P[0][0] - 0.12 <= x <= P[-1][0] + 0.1 and face(x, _interp(P, x)) + 0.06 - sg['w'] - 0.14 <= y: c.append(_interp(P, x) + 0.02)   # (the body centre hangs a little past a thin lip)
        return max(c) if c else FLOOR
    def meadow_z(x, y):
        return 0.06 * mountain._fbm(x * 0.4, y * 0.4, 2) - 0.12 * max(0.0, x - (EDGE(y) - 0.35)) ** 2
    if dress:
        # meadow: tufts, flowers, boulders, the rock pile the leopard bursts from, pines further back, grass tufts on the ledges
        for i in range(650):                                                               # beaver-density grass
            x, y = rnd.uniform(-16, EDGE(0) - 0.4), rnd.uniform(-10, 2.4)
            if x > EDGE(y) - 0.3: continue
            rocks_plants.build('tuft', loc=(x, y, meadow_z(x, y)), size=rnd.uniform(1.6, 2.6), seed=i)
        for i in range(240):                                                               # flower clusters
            x, y = rnd.uniform(-14, EDGE(0) - 0.6), rnd.uniform(-8, 2.2)
            if y < -3.0 and x > -5.0: continue                                             # nothing right under the close cameras
            rocks_plants.build('flower', loc=(x, y, meadow_z(x, y)), size=rnd.uniform(2.0, 2.8), color=['#ffd23f', '#ffffff', '#c58cff', '#ff7fa8'][i % 4], seed=i)
        PILE = [(-4.6, 1.2, 1.6), (-3.9, 1.7, 1.2), (-5.3, 1.9, 1.1), (-4.4, 2.3, 0.9)]          # ambush rock pile against the wall
        for i, (x, y, s) in enumerate(PILE): mountain.build('boulder', loc=(x, y, meadow_z(x, y) + 0.15 * s), size=s, seed=20 + i, detail=2, color=['#b39a82', '#a58f7c', '#c0a68a'][i % 3], col=col)
        for i, (x, y) in enumerate([(-9.5, -2.6), (-2.2, -4.5), (-7.4, -1.9), (-12.0, -6.0), (-1.4, -1.0)]):
            mountain.build('boulder', loc=(x, y, meadow_z(x, y) + 0.1), size=rnd.uniform(0.6, 1.0), seed=40 + i, detail=2, color=['#b39a82', '#a58f7c', '#c0a68a'][i % 3], col=col)
        for i, (x, y) in enumerate([(-13.5, 1.2), (-11.0, 2.0), (-15.5, -1.0), (-8.5, 2.3), (-16.5, 1.8)]):
            trees.build('pine', loc=(x, y, meadow_z(x, y)), height=rnd.uniform(2.6, 3.6), seed=i, col=col)
        for i in range(26):                                                               # a pine + deciduous tree line along the back and left
            x = rnd.uniform(-17.5, -6.5) if i % 3 else rnd.uniform(-17.5, -12.0); y = rnd.uniform(1.8, 2.9) if i % 3 else rnd.uniform(-9.0, 1.5)
            if i % 2: trees.build('pine', loc=(x, y, meadow_z(x, y)), height=rnd.uniform(2.4, 3.8), seed=100 + i, col=col)
            else: trees.build('deciduous', loc=(x, y, meadow_z(x, y)), height=rnd.uniform(1.6, 2.4), radius=rnd.uniform(0.7, 1.0), seed=100 + i, col=col)
        pebbles = []                                                                      # small inked pebbles set into the rock bands
        for i in range(140):
            x, z = rnd.uniform(-3.0, 18.0), rnd.uniform(-14.0, 9.0)
            if near(x, z)[0] > 0.05: continue
            pebbles.append((x, face(x, z) - 0.05, z))
        mountain.build('scree', path=pebbles, size=1.3, seed=31, color='#9e9a98', col=col)
        for sg in SEGS:
            P = sg['path']
            for i in range(5 if not sg.get('nursery') else 12):
                x = rnd.uniform(P[0][0], P[-1][0]); zt = _interp(P, x)
                rocks_plants.build('tuft', loc=(x, face(x, zt) + 0.03, zt + 0.02), size=1.4, seed=60 + i)
        # (Gate 3 note) no grass tufts stuck on the vertical wall: they read as floating confetti
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    return dict(ground=ground, face=face, ledge_y=yc, ledge_z=lambda x: _interp(seg_at(x)['path'], x), route=SEGS, seg_at=seg_at, walk_y=walk_y, nursery_y=yn, nursery_z=lambda x: _interp(NURSERY, x),
                edge=EDGE, meadow_z=meadow_z, LEDGE=LEDGE, NURSERY=NURSERY)
