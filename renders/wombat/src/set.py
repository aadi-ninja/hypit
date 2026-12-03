# Wombat vs dingo: the ONE connected set, an Australian eucalypt woodland with a cutaway wombat burrow (dusk into night).
#   build(col=None, dress=True) -> dict(ground=fn(x, y) -> z, FY, YC, R, DOOR, ROOM, ...)
#   set_time(state, frame=None, W=None)  state 'day' | 'dusk' | 'night' | 'dawn': sky, lamp, TOD tint on every toon material (keyable)
# Layout (metres; x along the set, y depth with the camera at -y, z up). The cut front face is at y = FY.
#   - The chase lane: open woodland ground for x < 0 (pale-trunk gum trees, grey-green tussocks, a flat rock by the door).
#   - DOOR at x ~ -0.45: the burrow mouth, a round hole in the ground opening to the right.
#   - The tunnel (radius R, exactly her body's width) slopes down to the right to a sleeping chamber (ROOM) at x ~ 3.2.
#     Its centre line runs at y = YC, just behind the cut face, so the cutaway shows the inside of the tunnel.
#   - Ochre clay strata with roots and stones on the cut face.
import math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import chars                                       # puts library / rigs / motion on sys.path
import bpy
import common, prairie, ground as GR, trees, rocks_plants, sky, savanna
from mathutils import Vector, Matrix

FY = -0.6                                          # the cut face
R = 0.30                                           # tunnel radius: she is 0.49 m wide, 0.44 m tall: a tight fit with a gap over her back
YC = FY + 0.55 * R                                 # tunnel centre line (y)
TUNNEL = [(-0.62, 0.32), (-0.2, 0.0), (0.3, -0.34), (1.1, -0.55), (2.7, -0.6)]
ROOM = ((3.25, -0.52), (0.62, 0.42, 0.32))         # sleeping chamber (x, z), (rx, ry, rz)
ROOM_FLOOR = -0.84
X0, X1, Y1 = -18.0, 9.0, 5.0
STRATA = [(-8.0, '#b9825a'), (-2.6, '#c99266'), (-2.2, '#d9a77a'), (-1.55, '#cc9568'), (-1.42, '#ecc99c'), (-1.3, '#d4a173'),   # critic r1: lighter, beaver-like
          (-0.92, '#e3b788'), (-0.5, '#d2a070'), (-0.42, '#e8c294'), (-0.12, '#b08a5e')]                                              # steps (value 0.75-0.85), a pale stripe
GRASS = '#a3a868'                                  # dry grey-green tussock (Australian woodland, not the beaver's bright lawn)
FLOOR = '#9c9a63'                                  # woodland floor: dry grass and leaf litter

def _path_z(x):
    P = TUNNEL
    if x <= P[0][0]: return P[0][1]
    for (ax, az), (bx, bz) in zip(P[:-1], P[1:]):
        if x <= bx: return az + (bz - az) * (x - ax) / (bx - ax)
    return P[-1][1]

def tunnel_floor(x):
    if x >= 2.7: return ROOM_FLOOR if x < ROOM[0][0] + ROOM[1][0] * 0.7 else 0.0
    return _path_z(x) - R

def ground(x, y):
    """surface 0.0; inside the tunnel corridor (|y - YC| < 0.3) the tunnel floor, so walks run down the ramp into the burrow"""
    if abs(y - YC) < 0.3 and x > TUNNEL[0][0]:
        return min(0.0, tunnel_floor(x))
    return 0.0

def gum(loc, h=4.0, seed=0, leaf='#8fa47c', bark='#e9e1d3', col=None):
    """eucalypt: a pale smooth trunk that forks into 2-3 leaning limbs, sparse flat grey-green leaf clumps high up,
    a ribbon of darker shed bark round the foot"""
    rnd = random.Random(seed); x, y, z = loc; parts = []
    BK = common.toon('gumbark' + bark, bark); LF = common.toon('gumleaf' + leaf, leaf); RB = common.toon('ribbon', '#a8906c')
    lean_ = rnd.uniform(-0.25, 0.25) * h / 4                              # critic r1: curved, leaning trunks (not straight Y sticks)
    fork = Vector((x + lean_, y + rnd.uniform(-0.1, 0.1), z + h * rnd.uniform(0.38, 0.5)))
    tr = savanna._tube('gum_trunk', [(x, y, z - 0.05), (x - 0.4 * lean_ + rnd.uniform(-0.05, 0.05), y, z + h * 0.16), (x + 0.5 * lean_, y, z + h * 0.32), tuple(fork)], 0.075 * h ** 0.5, 0.045 * h ** 0.5, BK, col, sides=12)
    common.outline(tr, 0.008); parts.append(tr)
    n = rnd.choice((3, 3, 4))
    for i in range(n):
        a = i * 2 * math.pi / n + rnd.uniform(-0.5, 0.5); lean = rnd.uniform(0.18, 0.42) * h; up = rnd.uniform(0.3, 0.5) * h
        k1 = Vector((math.cos(a) * lean * 0.35, math.sin(a) * lean * 0.25, up * 0.35)); k1 += Vector((rnd.uniform(-0.1, 0.1), 0, 0)) * h / 4
        mid = fork + k1; end = fork + Vector((math.cos(a) * lean, math.sin(a) * lean * 0.6, up))
        kink = mid.lerp(end, 0.5) + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.08, 0.08), rnd.uniform(-0.05, 0.08))) * h / 4
        br = savanna._tube('gum_limb', [tuple(fork), tuple(mid), tuple(kink), tuple(end)], 0.04 * h ** 0.5, 0.014 * h ** 0.5, BK, col, sides=8); common.outline(br, 0.006); parts.append(br)
        for k in range(rnd.choice((5, 6, 7))):                                # irregular lumpy crown: many overlapping clumps of mixed size
            c = end + Vector((rnd.uniform(-0.45, 0.45), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.25))) * (h / 4)
            rr = rnd.uniform(0.25, 0.55) * (h / 4)
            lf = common.prim('ico_sphere', 'gum_leaf', tuple(c), (rr * rnd.uniform(1.0, 1.4), rr, rr * rnd.uniform(0.6, 0.85)), LF, subdivisions=3, col=col)
            common.disp(lf, 0.28 * rr, 0.3 * rr); common.outline(lf, 0.008); parts.append(lf)
    for o in parts: o['kind'] = 'set'
    return parts

def build(col=None, dress=True):
    rnd = random.Random(5)
    cut = [prairie.build('tube', path=TUNNEL, radius=R, face_y=FY, yc=YC, seed=3),
           prairie.build('room', centre=ROOM[0], size=ROOM[1], face_y=FY, yc=YC + 0.05, seed=8)]
    GR.STRATA[:] = STRATA
    soil = GR.build('cutaway', x0=X0, x1=X1, y0=FY, y1=Y1, top=0.0, bottom=-8.0, color=FLOOR, cutters=cut); soil['kind'] = 'set'
    for c in cut: bpy.data.objects.remove(c)
    soil.visible_shadow = False                                                  # the cutaway block must not shade the animals inside the tunnel (r1: she read as a dark blob)
    soil.data.materials.append(common.toon('wood_floor', FLOOR, emit=True))          # flat lit floor (porcupine r5: lit ground fell into shadow)
    for pg in soil.data.polygons:
        if pg.normal.z > 0.9 and pg.center.z > -0.01: pg.material_index = len(soil.data.materials) - 1
    far = common.box('far_floor', -200, 200, Y1 - 0.2, 260, -0.4, -0.012, [common.toon('far_floor', '#c3c39a')], col); far['kind'] = 'set'
    under = common.box('under', -200, 200, -40, 260, -8.4, -8.2, [common.toon('under', '#8a5236')], col); under['kind'] = 'set'
    # ---- the door: a fan of fresh spoil (bare dug clay) in front of and around the mouth ----
    sp = common.prim('uv_sphere', 'spoil', (-1.0, YC + 0.32, -0.03), (0.8, 0.55, 0.09), common.toon('spoil', '#c59362'), segments=40, ring_count=16, col=col); sp['kind'] = 'set'   # critic r1: a soft mounded spoil heap, not a flat disc
    common.disp(sp, 0.03, 0.12)
    for v in sp.data.vertices:
        a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.1 * math.sin(5 * a_) + 0.06 * math.sin(11 * a_ + 1); v.co.x *= k; v.co.y *= k
    for i, (dx, dy, r) in enumerate(((-1.25, 0.5, 0.16), (-1.0, 0.75, 0.12), (-1.45, 0.25, 0.1), (-0.75, 0.85, 0.09))):
        m = common.prim('uv_sphere', 'spoil_lump', (dx, YC + dy, 0.0), (r, r * 0.85, r * 0.32), common.toon('spoil_l', '#a8774a'), segments=20, ring_count=10, col=col)
        common.disp(m, 0.02, 0.05); common.outline(m, 0.004); m['kind'] = 'set'
    rk = rocks_plants.build('rock', loc=(-1.75, YC + 0.05, 0.0), size=4.2, color='#9c968c', seed=4, col=col)    # the flat rock by the door
    rk.scale = (1.2, 1.0, 0.8)
    # ---- gum trees (pale smooth trunks, grey-green crowns, high and open), tussocks, fallen bark ----
    GUMS = [(-4.2, 1.6, 3.6), (-8.5, 2.6, 4.2), (2.4, 2.2, 3.9), (5.6, 1.4, 3.3), (-12.0, 1.5, 3.8), (-1.4, 3.6, 4.4)]
    for i, (x, y, h) in enumerate(GUMS):
        gum((x, y, 0.0), h=h, seed=20 + i, leaf=['#8fa47c', '#9aae86', '#86996f'][i % 3], col=col)
    prairie.GRASS_COLS[:] = ['#a3a868', '#b2b276', '#959b5c']
    prairie.build('tallgrass', x0=X0 + 0.5, x1=X1 - 0.5, y0=FY + 0.9, y1=Y1 - 0.1, z=0.0, height=0.34, density=7, seed=2, clip=(-0.5, YC + 0.6, 1.4), col=col)   # look pass: denser (PETOPIA)
    prairie.build('tallgrass', x0=X0 + 0.5, x1=X1 - 0.5, y0=FY + 0.04, y1=FY + 0.9, z=0.0, height=0.22, density=5, seed=3, clip=(-0.5, YC + 0.6, 1.4), col=col)
    for i in range(16):                                                      # fallen bark strips and leaves on the floor
        x, y = rnd.uniform(-9, 6), rnd.uniform(FY + 0.8, 3.5)
        b = common.prim('cube', 'bark', (x, y, 0.009), (rnd.uniform(0.12, 0.3), 0.03, 0.006), common.toon('bark', rnd.choice(['#c9b89a', '#a88d6a'])), rot=(0, 0, rnd.uniform(0, 3)), col=col); b['kind'] = 'set'
    for i, (x, y, L_, a_) in enumerate(((-3.0, 0.9, 1.6, 0.3), (-6.8, 1.6, 2.2, -0.5), (1.6, 1.3, 1.3, 2.6), (-10.5, 0.8, 1.8, 0.9))):   # fallen logs
        p0 = Vector((x, y, 0.07)); p1 = p0 + Vector((math.cos(a_) * L_, math.sin(a_) * L_, 0.02))
        lg = savanna._tube('log', [tuple(p0), tuple(p0.lerp(p1, 0.5) + Vector((0, 0.05, 0.02))), tuple(p1)], 0.075, 0.05, common.toon('logbark', '#cfc2ad'), col, sides=10)
        common.outline(lg, 0.006); lg['kind'] = 'set'
    for i, (x, y, sz) in enumerate(((-2.6, 0.2, 2.6), (-5.4, 0.5, 3.2), (0.9, 0.9, 2.2), (3.8, 0.4, 2.8), (-8.0, 0.4, 2.4))):     # rounded stones
        rocks_plants.build('rock', loc=(x, YC + y, 0.0), size=sz, color='#a39b8f', seed=60 + i, col=col)
    prairie.build('straw_bed', loc=(ROOM[0][0] + 0.05, YC + 0.06, ROOM_FLOOR + 0.004), radius=0.38, color='#c9a46a', seed=4)   # bark-and-grass bedding in the chamber
    if dress:
        for i in range(60):                                                  # far open woodland
            x, y = rnd.uniform(-60, 60), rnd.uniform(Y1 + 1, 60)
            gum((x, y, -0.012), h=rnd.uniform(3.4, 5.2), seed=100 + i, leaf=rnd.choice(['#a3b393', '#9cad8a', '#aab99b']), bark='#ece6da', col=col)
        prairie.build('tallgrass', x0=-30, x1=30, y0=Y1 - 0.1, y1=30, z=-0.012, height=0.3, density=0.6, seed=9, col=col)
        sky.build('hills', loc=(0, 90, -1.0), size=4.0)
        for loc, sz in (((-14, 55, 14), 2.2), ((10, 60, 17), 2.6), ((26, 52, 12), 2.0), ((-30, 62, 20), 2.6)):
            g_ = sky.build('clouds', loc=loc, size=sz)
            for c in g_.children: c.visible_shadow = False; c['kind'] = 'sky'
    sun = sky.build('sun', loc=(-28, 80, 7), size=2.4)
    moon = sky.build('moon', loc=(14, 85, 22), size=2.2)
    stars = sky.build('stars', loc=(0, 110, 45), size=3.0, n=90, seed=3)
    for g_ in (sun, moon, stars):
        for c in g_.children: c.visible_shadow = False; c['kind'] = 'sky'
    # turf lid on the cut face's top edge, stones and gum roots in the face (roots stop short of the tunnel)
    # the lid stops over the open door ramp (where the tunnel roof is above the ground), so nothing reads as legs through turf (critic g5 r1)
    gx = [x / 100 for x in range(int(TUNNEL[0][0] * 100) - 10, 300) if _path_z(x / 100) + R > -0.04]
    g0, g1 = (max(min(gx), -0.5), max(gx)) if gx else (X1, X1)
    for i_, (a_, b_) in enumerate(((X0 + 0.05, g0), (g1, X1 - 0.05))):
        if b_ - a_ < 0.05: continue
        lid = common.box('turf_lid', a_, b_, FY - 0.012, FY + 0.02, -0.07, 0.004, [common.toon('turf', '#8f9658')], col); common.outline(lid, 0.008); lid['kind'] = 'set'
    def near(x, z):
        if abs(z - _path_z(x)) < R + 0.16 and TUNNEL[0][0] - 0.2 < x < 2.8: return True
        c, s = ROOM; return math.hypot((x - c[0]) / (s[0] + 0.15), (z - c[1]) / (s[2] + 0.15)) < 1 or z > -0.08
    for i in range(60):
        x, z_ = rnd.uniform(-8, 7), -rnd.uniform(0.1, 2.4)
        if near(x, z_): continue
        r_ = rnd.uniform(0.03, 0.09)
        st = common.prim('uv_sphere', 'cutstone', (x, FY + r_ * 0.3, z_), (r_, r_ * 0.8, r_ * 0.65), common.toon('cutstone' + str(i % 3), ['#a89f93', '#8f877d', '#c7a37a'][i % 3]), segments=12, ring_count=8, col=col)
        st.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)); common.outline(st, 0.005); st['kind'] = 'set'
    for i in range(12):
        x0 = rnd.uniform(-7, 7); pts = [(x0, -0.03)]
        for k in range(6): pts.append((pts[-1][0] + rnd.uniform(-0.1, 0.1), pts[-1][1] - rnd.uniform(0.07, 0.14)))
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            if near(bx, bz): break
            L = math.hypot(bx - ax, bz - az)
            rt = common.prim('cylinder', 'root', ((ax + bx) / 2, FY + 0.004, (az + bz) / 2), (0.009, 0.009, L / 2), common.toon('root', '#5e3b26'), rot=(0, math.atan2(bx - ax, bz - az), 0), vertices=6, col=col); rt['kind'] = 'set'
    for o in bpy.data.objects:                                               # ink width: bake object scale (porcupine r1)
        if o.type == 'MESH' and 'ink' in o.modifiers and o.data.users == 1 and (max(o.scale) - min(o.scale)) > 1e-3:
            o.data.transform(Matrix.Diagonal(tuple(o.scale)).to_4x4()); o.scale = (1, 1, 1)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    bpy.context.scene['front_y'] = FY
    return dict(ground=ground, FY=FY, YC=YC, R=R, TUNNEL=TUNNEL, ROOM=ROOM, ROOM_FLOOR=ROOM_FLOOR, DOOR=(-0.45, YC), ROCK=(-1.75, YC + 0.05),
                tunnel_floor=tunnel_floor, sun=sun, moon=moon, stars=stars)

# ---- time of day (same method as porcupine-leopard: the toon look is emission-based, so each material gets a TOD multiply) ----
TIMES = {'day': ('day', 3.5, '#fff4e0', 42, False, False), 'dusk': ('dusk', 3.0, '#ffc78a', 18, True, False),
         'night': ('night', 4.4, '#a5b8ff', 60, False, True), 'dawn': ('dawn', 3.0, '#ffd9b0', 15, False, False)}
TINT = {'day': ('#ffffff', '#ffffff'), 'dusk': ('#ffc4a0', '#ffffff'), 'night': ('#a3b6ff', '#d6e0fb'), 'dawn': ('#ffdcc4', '#ffffff')}   # look pass (PETOPIA): one mood hue per scene on the set; the animals are not tinted, so they pop   # critic r1: night lighter and cooler

def _tod_nodes():
    out = []
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None: continue
        N = m.node_tree.nodes; Lk = m.node_tree.links
        if 'TOD' in N: out.append(m); continue
        em = [n for n in N if n.type == 'EMISSION']
        if len(em) != 1: continue
        em = em[0]; mx = N.new('ShaderNodeMix'); mx.name = 'TOD'; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        ci = em.inputs['Color']
        if ci.is_linked: src = ci.links[0].from_socket; Lk.remove(ci.links[0]); Lk.new(src, mx.inputs[6])
        else: mx.inputs[6].default_value = tuple(ci.default_value)
        mx.inputs[7].default_value = (1, 1, 1, 1); Lk.new(mx.outputs[2], ci); out.append(m)
    return out

def _is_sky(m): return any(k in m.name for k in ('cloud', 'sun', 'moon', 'star', 'crater'))

def set_time(state, frame=None, W=None):
    sk, en, colr, el, show_sun, show_night = TIMES[state]
    sky.set_state(sk, frame=frame)
    for m in _tod_nodes():
        n = m.node_tree.nodes['TOD']; c = TINT[state][1 if _is_sky(m) else 0]
        if 'moon' in m.name or 'star' in m.name: c = '#ffffff'
        n.inputs[7].default_value = (*common.srgb(c), 1)
        if frame is not None: n.inputs[7].keyframe_insert('default_value', frame=frame)
    lamp = bpy.data.objects.get('sun')
    if lamp and lamp.type == 'LIGHT':
        lamp.data.energy = en; lamp.data.color = common.srgb(colr); lamp.rotation_euler = (math.radians(90 - el), math.radians(12), math.radians(-60))
        if frame is not None:
            lamp.data.keyframe_insert('energy', frame=frame); lamp.data.keyframe_insert('color', frame=frame); lamp.keyframe_insert('rotation_euler', frame=frame)
    if W:
        for g_, on in ((W['sun'], show_sun), (W['moon'], show_night), (W['stars'], show_night)):
            for o in [g_] + list(g_.children):
                if frame is None: o.hide_render = o.hide_viewport = not on
                else: common.vis(o, frame, on)
