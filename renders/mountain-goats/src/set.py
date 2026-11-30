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
NURSERY = [(9.5, 3.62), (10.4, 3.70), (11.6, 3.74), (12.4, 3.76)]; NURSERY_W = 0.95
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
    cliff = mountain.build('cliff', x0=-18, x1=24, z0=FLOOR, z1=26, face=face, step=0.7, col=col)
    meadow = mountain.build('meadow', x0=-18, x1=1.2, y0=-14, y1=3.2, z=0.0, edge=EDGE, seed=2, col=col)
    led = mountain.build('ledge', path=LEDGE, width=LEDGE_W, thick=0.2, face=face, seed=3, col=col)
    nur = mountain.build('ledge', path=NURSERY, width=NURSERY_W, thick=0.35, face=face, seed=5, col=col)
    # overhang above the nursery (shelter) and a boulder at its outer end (a wall the kid can't fall past)
    ov = mountain.build('boulder', loc=(10.5, face(10.5, 4.9) - 0.35, 4.85), size=2.0, seed=7, col=col); ov.scale.z *= 0.55
    mountain.build('valley', x0=-30, x1=60, y0=-120, y1=2.0, z=FLOOR, seed=3, col=col)
    mountain.build('peaks', loc=(10, 150, -20), size=1.6, seed=1, col=col)
    sky.build('world')
    for loc, sz in (((-6, 70, 16), 3.2), ((14, 80, 20), 2.6), ((30, 90, 14), 3.0)):
        g_ = sky.build('clouds', loc=loc, size=sz)
        for c in g_.children: c.visible_shadow = False; c['kind'] = 'set'
    yc = lambda x: face(x, _interp(LEDGE, x)) + 0.06 - LEDGE_W * 0.55      # walk line: a little out from the wall
    yn = lambda x: face(x, _interp(NURSERY, x)) + 0.06 - NURSERY_W * 0.5
    def ground(x, y):
        on_ledge = LEDGE[0][0] - 0.3 <= x and face(x, _interp(LEDGE, x)) + 0.06 - LEDGE_W - 0.04 <= y
        if x < EDGE(y) - 0.05 and not (on_ledge and x > EDGE(y) - 0.5): return meadow_z(x, y)
        if LEDGE[0][0] - 0.3 <= x <= LEDGE[-1][0] + 0.1 and face(x, _interp(LEDGE, x)) + 0.06 - LEDGE_W - 0.04 <= y: return _interp(LEDGE, x) + 0.02
        if NURSERY[0][0] - 0.1 <= x <= NURSERY[-1][0] and face(x, _interp(NURSERY, x)) + 0.06 - NURSERY_W - 0.04 <= y: return _interp(NURSERY, x) + 0.02
        return FLOOR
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
            rocks_plants.build('flower', loc=(x, y, meadow_z(x, y)), size=rnd.uniform(2.0, 2.8), color=['#ffd23f', '#ffffff', '#c58cff', '#ff7fa8'][i % 4], seed=i)
        PILE = [(-4.6, 1.2, 1.6), (-3.9, 1.7, 1.2), (-5.3, 1.9, 1.1), (-4.4, 2.3, 0.9)]          # ambush rock pile against the wall
        for i, (x, y, s) in enumerate(PILE): mountain.build('boulder', loc=(x, y, meadow_z(x, y) + 0.15 * s), size=s, seed=20 + i, col=col)
        for i, (x, y) in enumerate([(-9.5, -2.6), (-2.2, -4.5), (-7.4, -1.9), (-12.0, -6.0), (-1.0, 1.9)]):
            mountain.build('boulder', loc=(x, y, meadow_z(x, y) + 0.1), size=rnd.uniform(0.6, 1.0), seed=40 + i, col=col)
        for i, (x, y) in enumerate([(-13.5, 1.2), (-11.0, 2.0), (-15.5, -1.0), (-8.5, 2.3), (-16.5, 1.8)]):
            trees.build('pine', loc=(x, y, meadow_z(x, y)), height=rnd.uniform(2.6, 3.6), seed=i, col=col)
        for P, W in ((LEDGE, LEDGE_W), (NURSERY, NURSERY_W)):
            for i in range(14):
                x = rnd.uniform(P[0][0], P[-1][0]); zt = _interp(P, x)
                rocks_plants.build('tuft', loc=(x, face(x, zt) + 0.03, zt + 0.02), size=1.4, seed=60 + i)
        # tufts and small shrubs in cracks on the wall itself, so it isn't a bare grey sheet
        for i in range(60):
            x, z = rnd.uniform(-6, 20), rnd.uniform(-20, 14)
            if abs(z - _interp(LEDGE, x)) < 0.6 and 0 < x < 10: continue
            rocks_plants.build('tuft', loc=(x, face(x, z) - 0.05, z), size=rnd.uniform(2.0, 3.2), seed=90 + i)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    return dict(ground=ground, face=face, ledge_y=yc, ledge_z=lambda x: _interp(LEDGE, x), nursery_y=yn, nursery_z=lambda x: _interp(NURSERY, x),
                edge=EDGE, meadow_z=meadow_z, LEDGE=LEDGE, NURSERY=NURSERY)
