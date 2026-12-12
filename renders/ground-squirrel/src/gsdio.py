# Ground squirrel vs rattlesnake: ONE cutaway diorama set, built like the prairie dog film's set (aadi 10 Dec 3:19 AM IST:
# "Literally everything must be like praire and beaver"). The ground is a cut block: the front face (y = FY) shows the
# burrow in warm layered soil, the lush green meadow sits on top, trees / hills / clouds behind, so the surface and the
# burrow are always in the same frame (no separate surface and underground sets, no dips to black).
# Every story stage is a pre-built soil mesh (the tunnels visibly grow as she digs); state(Tg) only switches visibility.
# Layout (metres; x along the face, z up, door at x 0):
#   x -3.4  neighbours' door + room        x 0  front door, tall mound at x -0.8 beside it
#   main tunnel: door -> 3 ft down -> 30 ft along -> pups' room at x 7.65 ; shortcut above the dip x 1.9-4.75
#   back tunnel out of the pups' room to the back door at x 8.8 ; escape holes at x 5.2 (joins the tunnel), 6.6, -1.6
import bpy, math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (R + '/library', R + '/library/rigs', R + '/library/motion', R + '/beaver-v3/src'):
    if p not in sys.path: sys.path.insert(0, p)
import common, prairie, ground, trees, rocks_plants, sky
from mathutils import Vector

FY = -0.6
TR = 0.13                                               # tunnel radius (hero ~0.32 m long at scale 0.3)
Y_IN = FY + 0.55 * TR                                   # tunnel centre plane (where the animals walk)
prairie.GRASS_COLS[:] = ['#5aa83f', '#6db552', '#4c9a38']; prairie.STUB_COLS[:] = ['#7cc45c', '#5aa83f']
prairie.BLADE_W, prairie.BLADES, prairie.BLADE_INK = 0.02, 4, 0.0035
sky.STATES['day'] = ('#a8dbfa', '#b7e3fb', 0.0)
WARM = {'#9a6745': '#4f2f1c', '#a5734f': '#5f3922', '#b07a55': '#673e25', '#c08b62': '#714428', '#d8ab7e': '#8e5d3a'}
ground.STRATA[:] = [(z, WARM.get(c, c)) for z, c in ground.STRATA]; prairie.SOIL = '#714428'; prairie.SOIL_TOP = '#5f3922'
ground.BUR = '#2e1a10'; common.toon('burrow', '#2e1a10')

T_HOME = [(0.0, 0.30), (0.02, -0.20), (0.38, -0.36)]          # v5d: leads into the bigger home room
R_HOME = ((0.82, -0.36), (0.50, 0.30, 0.20))                     # v5d (aadi: first home too small for mum + 3 pups)
T_MAIN = [(0.0, 0.30), (0.03, -0.25), (0.30, -0.62), (0.80, -0.86), (1.60, -0.92), (2.30, -0.98), (2.90, -1.32), (3.60, -1.42),
          (4.20, -1.18), (4.70, -0.95), (5.60, -0.90), (6.50, -0.95), (7.20, -0.93)]
R_NEST = ((7.65, -0.98), (0.52, 0.30, 0.22))
T_SHORT = [(1.25, -0.42), (1.60, -0.52), (2.60, -0.58), (3.60, -0.64), (4.40, -0.80), (4.75, -0.95)]   # v4e: dug out of the home room's far wall (aadi: followable)
WALL = (4.12, -1.22)
T_BACK = [(8.00, -0.92), (8.40, -0.62), (8.70, -0.22), (8.80, 0.30)]
T_ESC = {'escA': [(5.20, 0.30), (5.16, -0.30), (5.22, -0.86)], 'escB': [(6.60, 0.30), (6.56, -0.36)], 'escC': [(-2.05, 0.30), (-2.08, -0.40)]}
T_JOIN = [(0.34, -0.70), (-0.60, -0.86), (-1.60, -0.92), (-2.45, -0.86)]
R_NB = ((-2.95, -0.86), (0.62, 0.3, 0.22))                          # v5c (aadi: neighbours cramped): roomier
R_NB2 = ((-1.85, -1.62), (0.55, 0.3, 0.21))                         # v5c: a second neighbour family, deeper
T_NBLINK = [(-2.62, -1.0), (-2.35, -1.38), (-2.15, -1.6)]           # their rooms are linked
T_NBFAR = [(-3.5, -0.95), (-4.0, -1.25), (-4.45, -1.4)]             # and the colony runs on off the left edge
T_JOIN2 = [(-1.35, -1.65), (-0.55, -1.5), (0.3, -1.22), (0.85, -0.93)]   # v5c: a SECOND join, deep, into the main tunnel
T_NBDOOR = [(-3.40, 0.30), (-3.36, -0.30), (-3.12, -0.70)]
MOUND_X = -1.15; DOORS = {'front': 0.0, 'back': 8.8, 'nb': -3.4, 'escA': 5.2, 'escB': 6.6, 'escC': -2.05}
X0, X1, BOT = -4.4, 9.8, -2.3
NEST_FLOOR = -1.17; HOME_FLOOR = -0.53
# 20 escape holes in a serpentine route (dug in this order, v4e): 4 rows x 5, 0.62 m apart
ESC_SPOTS = []                       # v5c (aadi: random, not arranged): scattered spots, >= 0.42 m apart, in the same field
_rr = random.Random(11)
while len(ESC_SPOTS) < 20:
    _p = (_rr.uniform(-0.45, 3.7), _rr.uniform(0.35, 2.7))
    if all(math.dist(_p, q) > 0.45 for q in ESC_SPOTS) and math.dist(_p, (0.0, 0.0)) > 0.6 and math.dist(_p, (-1.15, 0.0)) > 0.75: ESC_SPOTS.append(_p)
_o = []                              # dig order: nearest-neighbour walk from the first hole, so her run stays short
_left = list(ESC_SPOTS); _c = min(_left, key=lambda q: q[0] + q[1]); 
while _left:
    _c = min(_left, key=lambda q: math.dist(q, _c)); _left.remove(_c); _o.append(_c)
ESC_SPOTS = _o

def cut_path(P, k):
    L = [math.dist(a, b) for a, b in zip(P[:-1], P[1:])]; want = k * sum(L); out = [P[0]]
    for (a, b), l in zip(zip(P[:-1], P[1:]), L):
        if want <= l: out.append((a[0] + (b[0] - a[0]) * want / l, a[1] + (b[1] - a[1]) * want / l)); return out
        out.append(b); want -= l
    return out
def plen(P): return sum(math.dist(a, b) for a, b in zip(P[:-1], P[1:]))

def _soil(name, tubes, rooms):
    cut = [prairie.build('tube', path=p, radius=TR, face_y=FY, seed=i) for i, p in enumerate(tubes) if len(p) > 1 and plen(p) > 0.02]
    cut += [prairie.build('room', centre=c, size=s, face_y=FY, seed=7 + i) for i, (c, s) in enumerate(rooms)]
    o = ground.build('cutaway', x0=X0, x1=X1, y0=FY, y1=3.2, top=0.0, bottom=BOT, cutters=cut); o.name = 'soil_' + name; o['kind'] = 'set'
    for c in cut: bpy.data.objects.remove(c)
    return o

# story stages: (name, tubes, rooms). Order = story order; state() picks one per moment.
NB = [T_NBDOOR, T_NBLINK, T_NBFAR]; NBR = [R_NB, R_NB2]
HOME_K = (0.5, 0.58, 0.66, 0.74, 0.82, 0.91, 1.0)
def stages():
    S = [('none', NB, NBR)]
    for i, k in enumerate(HOME_K): S.append(('home%d' % i, NB + [cut_path(T_HOME, k)], NBR))   # v5: the door shaft grows with every dig burst
    S.append(('home', NB + [T_HOME], NBR + [R_HOME]))
    for i, k in enumerate((0.15, 0.3, 0.45, 0.6, 0.75, 0.9)): S.append(('dig%d' % i, NB + [T_HOME, cut_path(T_MAIN, k)], NBR + [R_HOME]))
    S.append(('deep', NB + [T_HOME, T_MAIN], NBR + [R_HOME, R_NEST]))
    for i, k in enumerate((0.17, 0.33, 0.5, 0.67, 0.83)): S.append(('short%d' % i, NB + [T_HOME, T_MAIN, cut_path(T_SHORT, k)], NBR + [R_HOME, R_NEST]))
    base = [T_HOME, T_MAIN, T_SHORT]
    S.append(('short', NB + base, NBR + [R_HOME, R_NEST]))
    for i, k in enumerate((0.33, 0.66)): S.append(('back%d' % i, NB + base + [cut_path(T_BACK, k)], NBR + [R_HOME, R_NEST]))
    base = base + [T_BACK]
    S.append(('back', NB + base, NBR + [R_HOME, R_NEST]))
    for i, k in enumerate((0.5,)): S.append(('esc%d' % i, NB + base + [cut_path(p, k) for p in T_ESC.values()], NBR + [R_HOME, R_NEST]))
    base = base + list(T_ESC.values())
    S.append(('esc', NB + base, NBR + [R_HOME, R_NEST]))
    for i, k in enumerate((0.33, 0.66)): S.append(('join%d' % i, NB + base + [cut_path(T_JOIN, k), cut_path(T_JOIN2, k)], NBR + [R_HOME, R_NEST]))
    S.append(('join', NB + base + [T_JOIN, T_JOIN2], NBR + [R_HOME, R_NEST]))
    return S

H = {}
def build(fast=False):
    """fast=True builds only the final soil (for look tests)"""
    st = stages()
    if fast: st = [s for s in st if s[0] in ('join', 'home')]
    H['soil'] = {n: _soil(n, t, r) for n, t, r in st}
    far = common.box('far_ground', -30, 30, 3.2, 60, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); far['kind'] = 'set'
    for x0, x1 in ((-30, X0), (X1, 30)):
        sd = common.box('side_ground', x0, x1, FY, 3.2, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); sd['kind'] = 'set'
    fl = common.box('floor', -30, 30, -12, 60, BOT - 0.2, BOT, [common.toon('floorsoil', '#4f2f1c')]); fl['kind'] = 'set'
    prairie.MOUNDS.clear()
    prairie.EXCLUDE[:] = [(x, FY, 0.3) for x in DOORS.values()] + [(MOUND_X, FY, 0.48)]
    # checker v4b: nothing between the camera and the action -> cleared patches where animals act on the surface
    prairie.EXCLUDE += [(x, y, 0.36) for x, y in ESC_SPOTS] + [(MOUND_X, FY + 0.2, 0.8), (8.8, FY + 0.2, 0.9), (5.0, FY + 0.2, 0.9), (2.0, FY + 0.2, 0.85), (-2.0, FY + 0.25, 0.7)]
    H['ring'] = {}
    for k, x in DOORS.items():          # dirt ring round each doorway (sunk so its cut face covers the turf line)
        H['ring'][k] = prairie.build('dome_mound', loc=(x, FY, -0.04), cut_y=FY - 0.004, radius=0.24, height=0.07, hole=0.09, seed=5 + len(H['ring']))
    H['mound'] = prairie.build('dome_mound', loc=(MOUND_X, FY, -0.02), cut_y=FY - 0.004, radius=0.46, height=0.42, hole=0.0, seed=3)
    _origin_to(H['mound'], (MOUND_X, FY, -0.02))
    H['plug'] = common.prim('uv_sphere', 'doorplug', (0.0, FY + 0.12, 0.02), (0.16, 0.16, 0.07), common.toon('moundsoil', prairie.SOIL), segments=20, ring_count=10)
    H['wall'] = common.prim('uv_sphere', 'dirtwall', (WALL[0], Y_IN, WALL[1]), (0.07, 0.1, 0.14), common.toon('walldirt', '#8e5d3a'), segments=16, ring_count=10)
    for o in (H['plug'], H['wall']):           # bake the primitive size into the mesh, so state() can scale 0..1
        loc = o.location.copy(); o.location = (0, 0, 0); o.data.transform(o.matrix_basis); o.matrix_basis = __import__('mathutils').Matrix.Identity(4); o.location = loc
    common.outline(H['wall'], 0.004)
    # 20 escape holes all over the field behind the face: little dark doors with dirt rings
    rr = random.Random(4); H['esc_surface'] = []; _HOLE_DARK = common.toon('holedark', '#120b07')
    spots = ESC_SPOTS
    for i, (x, y) in enumerate(spots):
        m = prairie.build('dome_mound', loc=(x, y, 0.0), radius=0.2, height=0.05, hole=0.075, seed=30 + i)
        _origin_to(m, (x, y, 0.0))            # v5d (aadi: rings flew in from elsewhere): lathe meshes sit at world coords with the origin
                                              # at 0,0,0, so state()'s grow-in scaled them in from the world origin; scale about the hole
        dk = common.prim('cylinder', 'esc_dark%d' % i, (x, y, 0.012), (0.074, 0.074, 0.012), _HOLE_DARK, vertices=24)   # v5c: hollow black opening, no grass showing
        H['esc_surface'].append(m); H.setdefault('esc_dark', []).append(dk)
    prairie.build('straw_bed', loc=(R_NEST[0][0] - 0.05, Y_IN + 0.02, NEST_FLOOR - 0.01), radius=0.3, seed=4)
    H['straw'] = [o for o in bpy.data.objects if o.name.startswith('straw')]
    # meadow: clipped lawn round the front door, tall grass elsewhere (the snake creeps through it)
    H['tall'] = prairie.build('tallgrass', x0=X0, x1=X1, y0=FY + 0.04, y1=3.2, density=10, seed=2, height=0.5, clip=(0.0, FY + 0.15, 1.15), color=prairie.GRASS_COLS[0])
    H['stub'] = prairie.build('stubble', x0=X0, x1=X1, y0=FY + 0.02, y1=3.2, density=14, seed=1, clip=(0.0, FY + 0.15, 1.15))
    prairie.build('tallgrass', x0=-9, x1=14, y0=3.2, y1=9.0, density=3.0, seed=5, height=0.42, color=prairie.GRASS_COLS[0])
    for x0_, x1_ in ((-9.0, X0), (X1, 14.0)):
        prairie.build('tallgrass', x0=x0_, x1=x1_, y0=FY + 0.04, y1=3.2, density=6, seed=6, height=0.48, color=prairie.GRASS_COLS[0])
    prairie.build('tallgrass', x0=-25, x1=30, y0=9.0, y1=22, density=1.2, seed=7, height=0.16, color=prairie.GRASS_COLS[0])
    for i, (x, y) in enumerate([(-3.2, 2.9), (3.0, 3.6), (-4.8, 7.0), (9.0, 6.0), (-1.4, 9.0), (6.5, 8.5)]):
        trees.build('bush', loc=(x, y, 0.0), radius=0.32, leaf='#9db07a', seed=i)
    for i, (x, y) in enumerate([(-1.4, 0.2), (2.3, 0.5), (1.3, 2.6), (6.2, 0.1), (-3.9, 1.2), (8.3, 1.6)]):
        rocks_plants.build('rock', loc=(x, y, 0.0), size=1.4, seed=i)
    for i in range(24):
        rocks_plants.build('flower', loc=(-4.0 + 0.58 * i, 0.9 + 1.9 * ((i * 0.37) % 1), 0.0), size=1.6, color=['#ffd23f', '#ffffff', '#c58cff'][i % 3], seed=i)
    rt = random.Random(21)
    for i, (x, y, kind) in enumerate([(-2.3, 4.4, 'deciduous'), (2.9, 4.6, 'aspen'), (6.2, 5.2, 'deciduous'), (-4.4, 6.0, 'pine'),
                                      (1.6, 7.6, 'deciduous'), (8.6, 7.4, 'aspen'), (-0.6, 9.5, 'deciduous'), (4.4, 10.5, 'pine')]):
        trees.build(kind, loc=(x, y, 0.0), height=rt.uniform(1.4, 2.0), seed=40 + i)
    for i in range(52):                                   # tree band on the horizon
        x = -18 + i * 0.75 + rt.uniform(-0.2, 0.2)
        trees.build('deciduous' if rt.random() < 0.6 else 'pine', loc=(x, rt.uniform(16.0, 18.5), 0.0), height=rt.uniform(1.4, 2.2),
                    leaf=rt.choice(['#4a9a63', '#3f8f5a', '#6db552', '#7cc45c']), seed=80 + i)
    # near people (aadi 8 Dec): a split-rail farm fence across the meadow and a red barn + farmhouse past it
    WOOD = common.toon('fencewood', '#8a6240')
    for i in range(16):
        x = -9 + i * 1.6
        p = common.prim('cube', 'fencepost', (x, 6.2, 0.42), (0.05, 0.05, 0.42), WOOD); common.outline(p, 0.01); p['kind'] = 'set'
    for zz in (0.35, 0.65):
        r_ = common.prim('cube', 'fencerail', (3.0, 6.2, zz), (12.0, 0.03, 0.035), WOOD); common.outline(r_, 0.01); r_['kind'] = 'set'
    barn = common.box('barn', 6.0, 9.2, 20.0, 22.5, 0.0, 2.2, [common.toon('barnred', '#b8382c')]); common.outline(barn, 0.03); barn['kind'] = 'set'
    roof = common.prim('cube', 'barnroof', (7.6, 21.25, 2.55), (1.75, 1.4, 0.4), common.toon('barnroof', '#5a4a46'), rot=(0, 0, 0)); common.outline(roof, 0.03); roof['kind'] = 'set'
    hs = common.box('house', -7.5, -5.3, 19.0, 21.0, 0.0, 1.5, [common.toon('housewall', '#f2e6cf')]); common.outline(hs, 0.03); hs['kind'] = 'set'
    s_ = sky.build('sun', loc=(-6.0, 38.0, 9.5), size=0.55); H['sun'] = s_
    for c in s_.children: c.visible_shadow = False
    sky.build('hills', loc=(0.6, 34.0, -0.8), size=1.5); sky.build('hills', loc=(10.0, 36.0, -0.8), size=1.3)
    H['clouds'] = []
    for loc, sz in (((-2.5, 30.0, 4.2), 1.4), ((3.5, 34.0, 5.6), 1.1), ((0.6, 32.0, 7.2), 1.0), ((-6.5, 33.0, 6.4), 1.2), ((7.0, 31.0, 3.6), 1.0), ((11.0, 33.0, 5.0), 1.2)):
        g_ = sky.build('clouds', loc=loc, size=sz); H['clouds'].append(g_)
        for c in g_.children: c.visible_shadow = False
    # pebbles + roots on the cut face (clear of every tunnel)
    rr = random.Random(9); TUN = [T_HOME, T_MAIN, T_SHORT, T_BACK, T_JOIN, T_JOIN2, T_NBDOOR, T_NBLINK, T_NBFAR] + list(T_ESC.values()); ROOMS = [R_HOME, R_NEST, R_NB, R_NB2]
    def near(x, z):
        for P_ in TUN:
            for (ax, az), (bx, bz) in zip(P_[:-1], P_[1:]):
                for k in range(9):
                    if math.hypot(x - (ax + (bx - ax) * k / 8), z - (az + (bz - az) * k / 8)) < 0.26: return True
        return any(math.hypot((x - c[0]) / (s[0] + 0.12), (z - c[1]) / (s[2] + 0.12)) < 1 for c, s in ROOMS)
    for i in range(70):
        x, z = rr.uniform(X0 + 0.1, X1 - 0.1), rr.uniform(BOT + 0.1, -0.15)
        if near(x, z): continue
        sz = rr.uniform(0.03, 0.07)
        pb = common.prim('ico_sphere', 'pebble', (x, FY + 0.005, z), (sz, sz * 0.5, sz * 0.7), common.toon('pebble', rr.choice(['#8f7a68', '#a08f7d', '#7d6a5a'])), subdivisions=2); pb['kind'] = 'set'
    for i in range(16):
        x0 = rr.uniform(X0 + 0.2, X1 - 0.2); pts = [(x0, -0.02)]
        for k in range(5): pts.append((pts[-1][0] + rr.uniform(-0.08, 0.08), pts[-1][1] - rr.uniform(0.05, 0.1)))
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            if near(bx, bz): break
            L = math.hypot(bx - ax, bz - az)
            r_ = common.prim('cylinder', 'root', ((ax + bx) / 2, FY + 0.004, (az + bz) / 2), (0.007, 0.007, L / 2), common.toon('root', '#3e2617'), rot=(0, math.atan2(bx - ax, bz - az), 0), vertices=6); r_['kind'] = 'set'
    # white depth ruler (feet: the script says "three feet down") and the 30 ft length bar under the tunnel
    WHITE = common.toon('depthline', '#ffffff', emit=True); INKM = common.toon('scaleink', '#1d2226', emit=True)
    def txt(name, body, loc, size, align='CENTER'):
        out = []
        tc = bpy.data.curves.new(name, 'FONT'); tc.body = body; tc.size = size; tc.align_x = align; tc.align_y = 'CENTER'; tc.extrude = 0.004
        to = bpy.data.objects.new(name, tc); bpy.context.scene.collection.objects.link(to); to.location = loc; to.rotation_euler = (math.pi / 2, 0, 0)
        to.data.materials.append(WHITE); out.append(to)
        ol = to.copy(); ol.data = tc.copy(); ol.data.offset = 0.012; ol.data.materials.clear(); ol.data.materials.append(INKM); ol.location.y += 0.006
        bpy.context.scene.collection.objects.link(ol); out.append(ol); return out
    yb = FY - 0.03; FT = 0.3048
    rx = 1.02; grp = [common.prim('cube', 'depth_line', (rx, yb, -1.5 * FT), (0.018, 0.01, 1.5 * FT), WHITE)]
    for k in range(4):
        z = -k * FT; grp.append(common.prim('cube', 'depth_tick', (rx + 0.03, yb - 0.004, z), (0.05, 0.006, 0.011), WHITE))
        grp += txt('dlab%d' % k, '%d ft' % k, (rx - 0.08, yb - 0.01, z), 0.13, 'RIGHT')
    for o in grp:
        if o.type == 'MESH': common.outline(o, 0.006)
    H['ruler'] = grp
    x0b, x1b, zb = 0.0, 7.65, -1.78; grp = [common.prim('cube', 'len_line', ((x0b + x1b) / 2, yb, zb), ((x1b - x0b) / 2, 0.01, 0.018), WHITE)]
    for x in (x0b, x1b): grp.append(common.prim('cube', 'len_tick', (x, yb, zb), (0.018, 0.01, 0.09), WHITE))
    for o in grp: common.outline(o, 0.006)
    grp += txt('lenlab', '30 ft', ((x0b + x1b) / 2, yb - 0.01, zb - 0.2), 0.2)
    H['lenbar'] = grp
    for o in bpy.data.objects:
        if o.type in ('MESH', 'FONT') and 'kind' not in o: o['kind'] = 'set'
    return H

def show(o, on):
    for x in [o] + list(o.children_recursive): x.hide_render = not on

def _origin_to(o, p):
    from mathutils import Matrix, Vector
    p = Vector(p) - o.location; o.data.transform(Matrix.Translation(-p)); o.location = o.location + p
def state(soil='join', mound=1.0, plug=0.0, wall=0.0, back_ring=True, esc=0, nest=True, ruler=False, lenbar=False):
    for k, o in H['soil'].items(): o.hide_render = k != soil
    m = H['mound']; m.hide_render = mound < 0.02; m.scale = (0.45 + 0.55 * mound, 0.45 + 0.55 * mound, max(mound, 0.02))
    H['plug'].hide_render = plug < 0.02; H['plug'].scale = (plug,) * 3
    H['wall'].hide_render = wall < 0.02; H['wall'].scale = (1.0, 1.0, max(wall, 0.02))
    order = list(H['soil'].keys())
    def after(name): return name in order and soil in order and order.index(soil) >= order.index(name)
    H['ring']['back'].hide_render = not after('back')
    for k in ('escA', 'escB', 'escC'): H['ring'][k].hide_render = not after('esc')
    for i, o in enumerate(H['esc_surface']):                       # esc may be fractional: the hole being dug grows in
        k = max(0.0, min(1.0, esc - i)); o.hide_render = k < 0.05; o.scale = (0.3 + 0.7 * k, 0.3 + 0.7 * k, k)
        dk = H['esc_dark'][i]; dk.hide_render = k < 0.05; dk.scale = ((0.3 + 0.7 * k) * 0.074, (0.3 + 0.7 * k) * 0.074, 0.012)
    for o in H['straw']: o.hide_render = not nest
    for o in H['ruler']: o.hide_render = not ruler
    for o in H['lenbar']: o.hide_render = not lenbar

# --- paths the animals use (centre plane Y_IN, on the tunnel floor) ---
def _dense(P, n=12):
    out = []
    for (ax, az), (bx, bz) in zip(P[:-1], P[1:]):
        for k in range(n): out.append(Vector((ax + (bx - ax) * k / n, Y_IN, az + (bz - az) * k / n)))
    out.append(Vector((P[-1][0], Y_IN, P[-1][1]))); return out
def floor_path(P, lift=0.0):
    """tunnel centre line lowered to its floor (normal points down-ish)"""
    D = _dense(P); out = []
    for i, p in enumerate(D):
        a = D[max(0, i - 1)]; b = D[min(len(D) - 1, i + 1)]; tg = (b - a).normalized()
        n = Vector((-tg.z, 0, tg.x))
        if n.z < 0: n = -n
        out.append(p - n * (TR * 0.86 - lift))
    return out
def room_floor(room, x, lift=0.01):
    (cx, cz), (rx, ry, rz) = room; q = max(0.0, 1 - ((x - cx) / rx) ** 2)
    return cz - rz * math.sqrt(q) * 0.92 + lift
