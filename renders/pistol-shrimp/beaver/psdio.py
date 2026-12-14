# Pistol shrimp: ONE underwater cutaway diorama in the beaver / prairie-dog look (aadi 11 Dec 2026: drop Lockopia, every film
# matches the crisp beaver film). A cut block of sand: the front face (y = FY) shows the burrow in warm layered sand, the
# seabed (seagrass, corals, rocks) sits on top, the reef and the shimmering water surface behind, so the door and the burrow
# are always in the same frame. Burrow stages are pre-built sand meshes; state() only switches visibility.
# World units are "film metres": the cast is drawn ~6.5x real size (shrimp ~0.3, goby ~0.5), labels give real sizes.
import bpy, math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (R + '/library', R + '/beaver-v3/src', HERE + '/../film', HERE + '/../look'):
    if p not in sys.path: sys.path.insert(0, p)
import common, prairie, ground, trees, rocks_plants, sky
from common import toon, outline, prim
from mathutils import Vector

FY = -0.6
TR = 0.13                                               # tunnel radius (2.5 cm real door, drawn a bit wide so the goby fits)
# aadi 11 Dec: no clipping into walls. Like the beaver film, burrows are PRISM slots cut straight back from the face
# (flat floor across the depth, flat back wall), so legs/feelers never meet a curved side wall. Animals walk on plane Y_IN.
DEPTH = 0.44                                            # tunnel slot depth behind the face
ROOM_DEPTH = 0.9                                        # chamber is deep enough for her to turn round (facing away)
Y_IN = FY + 0.18
prairie.GRASS_COLS[:] = ['#3f9e52', '#4fb35f', '#2f8a45']; prairie.STUB_COLS[:] = ['#5fbf68', '#4fae5a']
prairie.BLADE_W, prairie.BLADES, prairie.BLADE_INK = 0.022, 4, 0.0035
SAND = '#ecd6a2'
ground.STRATA[:] = [(-8.0, '#a8804f'), (-2.0, '#b8915d'), (-1.55, '#c9a26b'), (-1.45, '#b8915d'), (-1.05, '#d4ae78'),
                    (-0.98, '#c9a26b'), (-0.55, '#dfbd86'), (-0.5, '#d4ae78'), (-0.14, '#e8cc96'), (-0.06, '#efd8a6')]
prairie.SOIL = '#e0c38e'; prairie.SOIL_TOP = '#d7b783'
ground.BUR = '#3a2618'; toon('burrow', '#3a2618')
sky.STATES['day'] = ('#a6e6f0', '#2f97cf', 0.0)       # underwater: pale turquoise at the seabed, deep blue up top
sky.STATES['night'] = ('#1d3b63', '#0b1a33', -0.6)

DOOR = 0.0
T_HOME = [(0.0, 0.16), (0.05, 0.0), (0.26, -0.21), (0.60, -0.44), (0.98, -0.57)]
R_HOME = ((1.38, -0.62), (0.50, 0.30, 0.24))          # (centre), (rx, -, rz): den cutter, floor at centre z - 0.8 rz
T_SIDE = [(1.55, -0.62), (1.95, -0.80), (2.35, -0.84)]          # a side gallery (pantry) off the chamber
X0, X1, BOT = -4.5, 6.0, -2.4

def cut_path(P, k):
    L = [math.dist(a, b) for a, b in zip(P[:-1], P[1:])]; want = k * sum(L); out = [P[0]]
    for (a, b), l in zip(zip(P[:-1], P[1:]), L):
        if want <= l: out.append((a[0] + (b[0] - a[0]) * want / l, a[1] + (b[1] - a[1]) * want / l)); return out
        out.append(b); want -= l
    return out
def plen(P): return sum(math.dist(a, b) for a, b in zip(P[:-1], P[1:]))

def room_geom(room, k=1.0):
    (cx, cz), (rx, _, rz) = room; zf = cz - 0.8 * rz
    return dict(cx=cx - (1 - k) * rx * 0.7, floor=zf, rx=rx * k, height=2.0 * rz * k, bowl=0.035 * k)
def _soil(name, tubes, rooms):
    cut = []
    for i, p in enumerate(tubes):
        if len(p) < 2 or plen(p) < 0.02: continue
        for j, (a, b) in enumerate(zip(p[:-1], p[1:])):
            if math.dist(a, b) > 0.005: cut.append(ground.build('tunnel', p0=a, p1=b, radius=TR, face_y=FY, depth=DEPTH, seed=10 * i + j))
    for i, (room, k) in enumerate(rooms):
        g = room_geom(room, k); cut.append(ground.build('den', face_y=FY, depth=ROOM_DEPTH, seed=7 + i, scale=1.0, **g))
    o = ground.build('cutaway', x0=X0, x1=X1, y0=FY, y1=3.2, top=0.0, bottom=BOT, color=SAND, cutters=cut or None); o.name = 'soil_' + name; o['kind'] = 'set'
    for c in cut: bpy.data.objects.remove(c)
    return o

STAGE_K = [0.40 + 0.04 * i for i in range(16)]          # 0.40 .. 1.00: she digs in small steps, the slot grows with her
ROOM_K = (0.35, 0.6, 0.85)
def stages():
    S = [('none', [], [])]
    for i, k in enumerate(STAGE_K): S.append(('dig%d' % i, [cut_path(T_HOME, k)], []))
    for i, k in enumerate(ROOM_K): S.append(('room%d' % i, [T_HOME], [(R_HOME, k)]))
    S.append(('home', [T_HOME], [(R_HOME, 1.0)]))
    S.append(('full', [T_HOME, T_SIDE], [(R_HOME, 1.0)]))
    return S

def branch_coral(loc, col, h=0.5, seed=0, n=7):
    rnd = random.Random(seed); g = common.group('coral_branch', loc); M = toon('coral' + col, col)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.3, 0.3); lean = rnd.uniform(0.15, 0.5); L = h * rnd.uniform(0.6, 1.0); r = h * 0.07
        d = Vector((math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean)))
        c = prim('cylinder', 'cbr', tuple(d * L / 2), (r, r, L / 2), M, rot=d.to_track_quat('Z', 'Y').to_euler(), vertices=10); c.parent = g; outline(c, 0.008)
        t = prim('uv_sphere', 'ctip', tuple(d * L), (r * 1.15,) * 3, M, segments=12, ring_count=8); t.parent = g; outline(t, 0.008)
    return g

def brain_coral(loc, col, r=0.3, seed=0):
    o = prim('uv_sphere', 'coral_brain', loc, (r, r * 0.9, r * 0.62), toon('coral' + col, col), segments=24, ring_count=12)
    common.disp(o, 0.04 * r / 0.3, 0.12); outline(o, 0.01); return o

def ray_mat():
    m = bpy.data.materials.get('lightray')
    if m: return m
    m = bpy.data.materials.new('lightray'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*common.srgb('#e9fbff'), 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -1.0; mr.inputs['From Max'].default_value = 1.0; mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 0.22
    nt.links.new(tc.outputs['Object'], sx.inputs[0]); nt.links.new(sx.outputs[1], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    m.blend_method = 'BLEND'; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    return m

def surface_mat():
    """the water surface seen from below: bright, with soft wave bands"""
    def mk(nt):
        N = nt.nodes; tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.inputs['Scale'].default_value = 0.35
        w.inputs['Distortion'].default_value = 6.0; w.inputs['Detail'].default_value = 1.0
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
        e[0].position = 0.0; e[0].color = (*common.srgb('#8fdcf2'), 1); e[1].position = 0.72; e[1].color = (*common.srgb('#e6fbff'), 1)
        nt.links.new(tc.outputs['Object'], w.inputs[0]); nt.links.new(w.outputs['Fac'], r.inputs[0]); return r.outputs[0]
    m = common.toon_base('water_surface', mk)
    return m

H = {}
def build(fast=False):
    st = stages()
    if fast: st = [s for s in st if s[0] in (fast if isinstance(fast, (list, tuple)) else ('dig3', 'home', 'full'))]
    H['soil'] = {n: _soil(n, t, r) for n, t, r in st}
    SANDM = toon('seabed', SAND)
    far = common.box('far_bed', -40, 40, 3.2, 80, -0.3, 0.0, [SANDM]); far['kind'] = 'set'
    for x0, x1 in ((-40, X0), (X1, 40)):
        sd = common.box('side_bed', x0, x1, FY, 3.2, -0.3, 0.0, [SANDM]); sd['kind'] = 'set'
    fl = common.box('floor', -40, 40, -12, 80, BOT - 0.2, BOT, [toon('floorsand', '#8f6a43')]); fl['kind'] = 'set'
    prairie.MOUNDS.clear()
    prairie.EXCLUDE[:] = [(DOOR, FY, 0.7), (DOOR, FY + 0.5, 0.8), (-0.4, FY + 0.2, 0.6)]
    # sand ring round the door (pistol shrimp doors have a low spoil fan), cut at the face
    # (no ring mound over the door: a separate mesh would cover the slot; the spoil heap sits behind the door instead)
    H['spoil'] = prairie.build('dome_mound', loc=(DOOR + 0.55, FY + 0.35, -0.03), radius=0.38, height=0.07, hole=0.0, seed=8)
    # seagrass beds (clear round the door, nothing between camera and action)
    prairie.build('tallgrass', x0=X0, x1=X1, y0=FY + 0.7, y1=3.2, density=5, seed=2, height=0.55, clip=(DOOR, FY + 0.3, 1.3), color=prairie.GRASS_COLS[0])
    prairie.build('tallgrass', x0=-14, x1=16, y0=3.2, y1=10.0, density=2.0, seed=5, height=0.6, color=prairie.GRASS_COLS[0])
    for x0_, x1_ in ((-10.0, X0), (X1, 12.0)):
        prairie.build('tallgrass', x0=x0_, x1=x1_, y0=FY + 0.04, y1=3.2, density=4, seed=6, height=0.5, color=prairie.GRASS_COLS[0])
    # corals: branch (purple, pink, orange), brain corals, rocks, shells
    for i, (x, y, c, h) in enumerate([(-1.7, 0.9, '#9b7fd6', 0.7), (1.9, 1.2, '#f08aa8', 0.55), (-3.0, 2.4, '#f39a4a', 0.8), (3.4, 2.6, '#9b7fd6', 0.9),
                                      (0.6, 3.6, '#f39a4a', 0.7), (-0.9, 5.5, '#f08aa8', 1.0), (4.8, 5.2, '#9b7fd6', 1.1), (-4.2, 6.0, '#f39a4a', 1.0)]):
        branch_coral((x, y, 0.0), c, h=h, seed=i)
    for i, (x, y, c, r) in enumerate([(-2.6, 0.4, '#d9b45a', 0.3), (2.8, 0.5, '#c9905a', 0.26), (1.2, 2.6, '#d9b45a', 0.4), (-2.0, 4.2, '#c9905a', 0.5), (3.2, 7.5, '#d9b45a', 0.6)]):
        brain_coral((x, y, 0.0), c, r=r, seed=i)
    for i, (x, y) in enumerate([(-1.1, 0.1), (1.0, 0.0), (2.3, 1.9), (-3.6, 1.2), (0.2, 1.7)]):
        rocks_plants.build('rock', loc=(x, y, 0.0), size=1.6, color=['#a7a39a', '#b8aa94', '#8f8b84'][i % 3], seed=i)
    rr = random.Random(11)
    for i in range(26):                                     # little pink / white shells and pebbles on the seabed
        x, y = rr.uniform(X0 + 0.3, X1 - 0.3), rr.uniform(FY + 0.08, 2.5)
        if math.hypot(x - DOOR, y - FY) < 0.45: continue
        s = rr.uniform(0.025, 0.045)
        p = prim('uv_sphere', 'shell', (x, y, 0.005), (s, s * 0.7, s * 0.45), toon('shell' + str(i % 3), ['#f4c6cf', '#fff4e6', '#c9b6e8'][i % 3]), segments=10, ring_count=6)
        outline(p, 0.004); p['kind'] = 'set'
    # far reef silhouettes (blue-faded) instead of hills
    for i in range(40):
        x = -22 + i * 1.15 + rr.uniform(-0.3, 0.3); y = rr.uniform(13.0, 16.0); c = rr.choice(['#6cb8d0', '#77c2d6', '#5fadc8'])
        if rr.random() < 0.5: branch_coral((x, y, 0.0), c, h=rr.uniform(1.0, 1.8), seed=100 + i, n=6)
        else: brain_coral((x, y, 0.0), c, r=rr.uniform(0.6, 1.0), seed=i)
    sky.build('hills', loc=(0.0, 26.0, -0.8), size=1.4); sky.build('hills', loc=(11.0, 28.0, -0.8), size=1.3)
    for o in bpy.data.objects:
        if o.name.startswith('hill') and o.type == 'MESH': o.data.materials[0] = toon('hillsea', '#86cde0')
    # the water surface overhead + god rays
    surf = prim('plane', 'water_surface', (0, 20, 4.2), (60, 60, 1), surface_mat()); surf.rotation_euler = (math.pi, 0, 0); surf['kind'] = 'set'
    H['surface'] = surf
    RM = ray_mat(); H['rays'] = []
    for i, (x, y) in enumerate([(-2.4, 2.0), (-0.6, 4.5), (1.4, 3.0), (3.2, 6.0), (-3.8, 7.0), (5.0, 3.5)]):
        r_ = prim('plane', 'ray', (x, y, 2.1), (0.22 + 0.1 * (i % 2), 1, 2.1), RM); r_.rotation_euler = (math.radians(90), math.radians(14), math.radians(-8))
        r_.visible_shadow = False; r_['kind'] = 'set'; H['rays'].append(r_)
    # pebbles on the cut face (clear of the burrow)
    TUN = [T_HOME, T_SIDE]; ROOMS = [R_HOME]
    H['ringcut'] = True
    def near(x, z):
        for P_ in TUN:
            for (ax, az), (bx, bz) in zip(P_[:-1], P_[1:]):
                for k in range(9):
                    if math.hypot(x - (ax + (bx - ax) * k / 8), z - (az + (bz - az) * k / 8)) < 0.24: return True
        return any(math.hypot((x - c[0]) / (s[0] + 0.12), (z - c[1]) / (s[2] + 0.12)) < 1 for c, s in ROOMS)
    for i in range(60):
        x, z = rr.uniform(X0 + 0.1, X1 - 0.1), rr.uniform(BOT + 0.1, -0.12)
        if near(x, z): continue
        sz = rr.uniform(0.025, 0.06)
        pb = prim('ico_sphere', 'pebble', (x, FY + 0.004, z), (sz, sz * 0.5, sz * 0.7), toon('pebble' + str(i % 3), ['#a8998a', '#c2b39f', '#8e8173'][i % 3]), subdivisions=2); pb['kind'] = 'set'
    for i in range(10):                                     # bits of shell in the sand layers
        x, z = rr.uniform(X0 + 0.2, X1 - 0.2), rr.uniform(BOT + 0.2, -0.2)
        if near(x, z): continue
        sz = rr.uniform(0.03, 0.05)
        pb = prim('uv_sphere', 'shellbit', (x, FY + 0.004, z), (sz, sz * 0.4, sz * 0.55), toon('shellbit', '#f6e9d8'), segments=10, ring_count=6, rot=(0, rr.uniform(0, 3), 0)); pb['kind'] = 'set'
    for o in bpy.data.objects:
        if o.type in ('MESH', 'FONT') and 'kind' not in o: o['kind'] = 'set'
    return H

def state(soil='full'):
    for k, o in H['soil'].items(): o.hide_render = k != soil

# --- path helpers on the tunnel floor (centre plane Y_IN) ---
def _dense(P, n=12):
    out = []
    for (ax, az), (bx, bz) in zip(P[:-1], P[1:]):
        for k in range(n): out.append(Vector((ax + (bx - ax) * k / n, Y_IN, az + (bz - az) * k / n)))
    out.append(Vector((P[-1][0], Y_IN, P[-1][1]))); return out
def floor_path(P, lift=0.0):
    """slot floor under the centre line (capsule radius wobbles +-8%, so stay 0.95 R down: feet sit on or just above it)"""
    D = _dense(P); out = []
    for i, p in enumerate(D):
        a = D[max(0, i - 1)]; b = D[min(len(D) - 1, i + 1)]; tg = (b - a).normalized()
        n = Vector((-tg.z, 0, tg.x))
        if n.z < 0: n = -n
        out.append(p - n * (TR * 0.93 - lift))
    return out
def room_floor(room, x, lift=0.0):
    g = room_geom(room); q = max(0.0, 1 - ((x - g['cx']) / g['rx']) ** 2)
    return g['floor'] - g['bowl'] * math.sqrt(q) + lift
