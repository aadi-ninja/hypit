# Mountain goat vs snow leopard: the one connected set.
#   build() -> dict(ground=fn(x, y) -> z, ledge_y=fn(x) -> walk-line y on the hero ledge, ledge_z=fn(x), face=fn(x, z) -> wall y, ...)
# Layout (metres; x = along the cliff, y = depth with the camera at -y, z = up):
#   - Alpine meadow (z ~ 0) on the left, x < ~0.5, ending in a rocky lip over a gorge.
#   - The cliff wall runs behind everything (y ~ 3) from the gorge floor (z = -90) to snowy shoulders (z ~ 26).
#   - The HERO LEDGE starts at the lip and runs right across the wall above the 90 m drop, rising to the nursery.
#   - The NURSERY LEDGE: a wider shelf with an overhang, high on the wall at the right (the kid's hiding place).
#   - Far below: the valley floor with a river and tiny pines, so the drop reads. Behind: snowy peaks, clouds, sky.
import math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import chars                                       # puts library / rigs / motion on sys.path
import bpy
import common, mountain, trees, rocks_plants, sky
from mathutils import Vector

LEDGE = [(0.3, 0.0), (2.5, 0.25), (4.5, 0.9), (6.5, 1.8), (8.4, 2.9), (9.7, 3.55)]   # hero ledge (x, top z)
LEDGE_W = 0.42
NURSERY = [(9.5, 3.62), (10.4, 3.70), (11.6, 3.74), (12.4, 3.76), (13.0, 3.75)]; NURSERY_W = 0.95
EDGE = lambda y: 0.45 + 0.25 * math.sin(y * 0.9)      # the meadow lip (x of the drop) as a function of y
FLOOR = -90.0

def _interp(P, x):
    if x <= P[0][0]: return P[0][1]
    for (ax, az), (bx, bz) in zip(P[:-1], P[1:]):
        if x <= bx: return az + (bz - az) * (x - ax) / (bx - ax)
    return P[-1][1]

def build(col=None, dress=True):
    rnd = random.Random(4)
    face = mountain.face_fn(base_y=3.0, lean=0.06, amp=0.35, seed=1)
    # Gate 3 notes: warm sandy strata instead of flat grey, and the wall tops out at a snowy shoulder ~8 m up so sky and peaks show
    cliff = mountain.build('cliff', x0=-18, x1=24, z0=FLOOR, z1=8.0, face=face, step=0.7, bands=mountain.WARM_BANDS, col=col)
    meadow = mountain.build('meadow', x0=-18, x1=1.2, y0=-14, y1=3.2, z=0.0, edge=EDGE, seed=2, bands=mountain.WARM_BANDS, col=col)
    led = mountain.build('ledge', path=LEDGE, width=LEDGE_W, thick=0.2, face=face, seed=3, ledge_color='#c9ab86', col=col)
    nur = mountain.build('ledge', path=NURSERY, width=NURSERY_W, thick=0.35, face=face, seed=5, ledge_color='#c9ab86', col=col)
    # overhang above the nursery (shelter): a faceted rock roof growing out of the wall (root buried in the face, tapering into
    # it at both ends), high enough to clear mum's horns (underside ~5.0 m, nursery floor 3.7 m)
    mountain.build('overhang', x0=9.2, x1=12.9, z=5.75, face=face, size=1.15, thick=0.85, seed=7, color='#b08f72', col=col)
    # the drop: rock buttresses under the ledges falling away into layered mist, a few pines on their tops for scale,
    # and vertical cracks / joint facets so the strata don't read as a layered cake
    for i, (bx, bt, bw, br) in enumerate([(1.6, -3.2, 2.2, 1.6), (6.2, -7.0, 2.8, 2.0), (10.8, -4.6, 2.4, 1.8), (3.9, -12.5, 2.6, 2.4), (14.5, -9.0, 3.2, 2.4)]):
        mountain.build('buttress', loc=(bx, bt), width=bw, z0=-60.0, face=face, size=br, seed=30 + i, col=col)
        if dress:
            for k in range(2):
                px = bx + (k - 0.5) * bw * 0.35; trees.build('pine', loc=(px, face(px, bt) - br * 0.55, bt + 0.05), height=rnd.uniform(1.3, 1.9), seed=80 + 2 * i + k, col=col)
    mountain.build('cracks', x0=-3.0, x1=15.0, z0=-14.0, z1=7.2, face=face, size=16, seed=11, col=col, avoid=[(8.8, 13.4, 2.8, 8.0)])     # nothing hanging off the overhang
    mountain.build('valley', x0=-30, x1=60, y0=-120, y1=2.0, z=FLOOR, seed=3, col=col)
    mountain.build('peaks', loc=(10, 150, 2), size=1.6, seed=1, col=col)
    sky.build('world')
    # mist layers in the gorge, so the drop below the ledge reads as deep (no ink, semi-transparent)
    mm = bpy.data.materials.new('gorge_mist'); mm.use_nodes = True; N = mm.node_tree.nodes; Lk = mm.node_tree.links
    for x_ in list(N): N.remove(x_)
    o_ = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    em.inputs[0].default_value = (*common.srgb('#e4f1fb'), 1); mx.inputs[0].default_value = 0.24     # thin layers: depth fades in steps
    Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], o_.inputs[0])
    try: mm.surface_render_method = 'BLENDED'
    except Exception: mm.blend_method = 'BLEND'
    for zm in (-5.5, -10.0, -16.0, -24.0, -36.0):
        me_ = bpy.data.meshes.new('mist'); me_.from_pydata([(-30, -60, zm), (60, -60, zm), (60, 4, zm), (-30, 4, zm)], [], [(0, 1, 2, 3)])
        mo = bpy.data.objects.new('gorge_mist', me_); (col or bpy.context.scene.collection).objects.link(mo); me_.materials.append(mm)
        mo['kind'] = 'fx'; mo.visible_shadow = False
    for loc, sz in (((-6, 70, 30), 3.2), ((14, 80, 36), 2.6), ((30, 90, 28), 3.0)):
        g_ = sky.build('clouds', loc=loc, size=sz)
        for c in g_.children: c.visible_shadow = False; c['kind'] = 'set'
    yc = lambda x: face(x, _interp(LEDGE, x)) + 0.06 - LEDGE_W * 0.62      # walk line: a little out from the wall
    yn = lambda x: face(x, _interp(NURSERY, x)) + 0.06 - NURSERY_W * 0.5
    def ground(x, y):
        # the highest walkable surface under (x, y): where the hero ledge runs into the (higher) nursery shelf both exist, and
        # returning the lower one let feet scrape through the nursery top (Gate 3 foot-slide at the ledge -> nursery step)
        on_ledge = LEDGE[0][0] - 0.3 <= x and face(x, _interp(LEDGE, x)) + 0.06 - LEDGE_W - 0.04 <= y
        c = []
        if x < EDGE(y) - 0.05 and not (on_ledge and x > EDGE(y) - 0.5): c.append(meadow_z(x, y))
        if LEDGE[0][0] - 0.3 <= x <= LEDGE[-1][0] + 0.1 and face(x, _interp(LEDGE, x)) + 0.06 - LEDGE_W - 0.04 <= y: c.append(_interp(LEDGE, x) + 0.02)
        if NURSERY[0][0] - 0.1 <= x <= NURSERY[-1][0] and face(x, _interp(NURSERY, x)) + 0.06 - NURSERY_W - 0.04 <= y: c.append(_interp(NURSERY, x) + 0.02)
        return max(c) if c else FLOOR
    def meadow_z(x, y):
        return 0.06 * mountain._fbm(x * 0.4, y * 0.4, 2) - 0.12 * max(0.0, x - (EDGE(y) - 0.35)) ** 2
    if dress:
        # meadow: tufts, flowers, boulders, the rock pile the leopard bursts from, pines further back, grass tufts on the ledges
        for i in range(180):
            x, y = rnd.uniform(-16, EDGE(0) - 0.4), rnd.uniform(-10, 2.4)
            if x > EDGE(y) - 0.3: continue
            rocks_plants.build('tuft', loc=(x, y, meadow_z(x, y)), size=rnd.uniform(1.6, 2.6), seed=i)
        for i in range(70):
            x, y = rnd.uniform(-14, EDGE(0) - 0.6), rnd.uniform(-8, 2.2)
            if y < -3.0 and x > -5.0: continue                                             # nothing right under the close cameras
            rocks_plants.build('flower', loc=(x, y, meadow_z(x, y)), size=rnd.uniform(2.0, 2.8), color=['#ffd23f', '#ffffff', '#c58cff', '#ff7fa8'][i % 4], seed=i)
        PILE = [(-4.6, 1.2, 1.6), (-3.9, 1.7, 1.2), (-5.3, 1.9, 1.1), (-4.4, 2.3, 0.9)]          # ambush rock pile against the wall
        for i, (x, y, s) in enumerate(PILE): mountain.build('boulder', loc=(x, y, meadow_z(x, y) + 0.15 * s), size=s, seed=20 + i, detail=2, color=['#b39a82', '#a58f7c', '#c0a68a'][i % 3], col=col)
        for i, (x, y) in enumerate([(-9.5, -2.6), (-2.2, -4.5), (-7.4, -1.9), (-12.0, -6.0), (-1.0, 1.9)]):
            mountain.build('boulder', loc=(x, y, meadow_z(x, y) + 0.1), size=rnd.uniform(0.6, 1.0), seed=40 + i, detail=2, color=['#b39a82', '#a58f7c', '#c0a68a'][i % 3], col=col)
        for i, (x, y) in enumerate([(-13.5, 1.2), (-11.0, 2.0), (-15.5, -1.0), (-8.5, 2.3), (-16.5, 1.8)]):
            trees.build('pine', loc=(x, y, meadow_z(x, y)), height=rnd.uniform(2.6, 3.6), seed=i, col=col)
        for P, W in ((LEDGE, LEDGE_W), (NURSERY, NURSERY_W)):
            for i in range(14):
                x = rnd.uniform(P[0][0], P[-1][0]); zt = _interp(P, x)
                rocks_plants.build('tuft', loc=(x, face(x, zt) + 0.03, zt + 0.02), size=1.4, seed=60 + i)
        # (Gate 3 note) no grass tufts stuck on the vertical wall: they read as floating confetti
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    return dict(ground=ground, face=face, ledge_y=yc, ledge_z=lambda x: _interp(LEDGE, x), nursery_y=yn, nursery_z=lambda x: _interp(NURSERY, x),
                edge=EDGE, meadow_z=meadow_z, LEDGE=LEDGE, NURSERY=NURSERY)
