# Porcupine vs leopard: the one connected set, an African savanna diorama (sunset into night).
#   build(col=None, dress=True) -> dict(ground=fn(x, y) -> z, front_y, ARENA, KOPJE, ACACIA, branch, branch_dir, DIG, ...)
#   set_time(state, frame=None)  state 'day' | 'dusk' | 'night': sky, sun lamp, sun/moon/stars visibility (keyable)
# Layout (metres; x along the set, y depth with the camera at -y, z up). The cut front face is at y = FRONT_Y.
#   - A wide block of red savanna soil (laterite strata on the cut face, a dry-grass lid) runs across the whole frame.
#   - KOPJE (granite rock pile) on the left: where she spends the day; she waddles out of the rocks into the open.
#   - ARENA in the middle: open, short-grazed ground where she digs for roots (DIG patch: loose earth, a dug-up bulb).
#   - ACACIA on the right with a low horizontal branch (where the leopard waits for dark), a termite mound in front of it.
#   - Tall dry grass all round the arena (the leopard creeps through it at night), far acacias, mounds, olive hills.
import math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import chars                                       # puts library / rigs / motion on sys.path
import bpy
import common, savanna, sky
from mathutils import Vector

FRONT_Y = -2.6                                     # the cut face: nobody's body comes closer than ~0.5 m to it
X0, X1, Y1 = -30.0, 30.0, 4.5                      # soil block extents (wide, so wide shots never see its sides)
ARENA = (0.4, 0.5, 1.7)                            # (x, y, r): the open patch
DIG = (0.9, 0.35)                                  # her digging spot
KOPJE = (-3.7, 1.7)
ACACIA = (3.9, 2.5)
MOUND = (5.4, 0.7)

NEAR = ['#8aa64f', '#7f9b48', '#94ab55', '#7a9644']   # r10 (laptop: leopard vs grass 16-20 < 20): greener, away from the gold coat   # r9: near grass a step darker and richer than v012 (contrast >= 20 to the far plain)

FAR_MATS = {'dryblade' + c for c in ('#e2e0c8', '#dad8bd', '#e9e6d1')}

def ground(x, y):
    return 0.006                                   # paws stand a hair above the lid and the sandy arena disc (top 0.004)

def build(col=None, dress=True):
    rnd = random.Random(7)
    soil = savanna.build('cutaway', x0=X0, x1=X1, y0=FRONT_Y, y1=Y1, top=0.0, bottom=-40.0, col=col)   # deep: no sky under the block
    soil.data.materials.append(common.toon('grass_floor', '#7d9748', emit=True))   # r5 (aadi: soil showing between the clumps): the block's top face is a flat grassy floor
    for pg in soil.data.polygons:                                                  # (lit toon ground always fell into the shadow tone and read red-orange)
        if pg.normal.z > 0.9: pg.material_index = len(soil.data.materials) - 1
    # far plain behind the block, a hair below its lid (no coplanar faces), out to the hills
    far = common.box('plain', -200, 200, Y1 - 0.2, 260, -0.4, -0.012, [common.toon('plain', '#d6d4bb')], col); far['kind'] = 'set'   # r5 (aadi: far grass blended with the near grass): hazy, paler far plain
    # ---- the arena and the dig patch ----
    bare = common.prim('cylinder', 'arena_bare', (ARENA[0], ARENA[1], -0.004), (ARENA[2] * 0.95, ARENA[2] * 0.8, 0.01), common.toon('bare', '#b98d60', emit=True), vertices=96, col=col)   # no ink, close to the soil (r2: hard patch)
    edge = common.prim('cylinder', 'arena_edge', (ARENA[0], ARENA[1], -0.007), (ARENA[2] * 1.12, ARENA[2] * 0.95, 0.01), common.toon('bare_edge', '#a69a5e', emit=True), vertices=128, col=col)
    edge['kind'] = 'set'                                                     # r5: emit (flat ground always fell under the toon ramp's shadow threshold, so the porcupine sank into it); a trampled grass-and-soil ring blends the arena into the grass
    for v in edge.data.vertices:
        if v.co.xy.length > 0.5: a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.15 * math.sin(7 * a_ + 0.5) + 0.08 * math.sin(13 * a_ + 2) + 0.05 * math.sin(29 * a_); v.co.x *= k; v.co.y *= k
    bare['kind'] = 'set'                                                     # sandy trampled ground, its top just under the lid
    for v in bare.data.vertices:                                             # ragged edge, not a perfect disc
        if v.co.xy.length > 0.5: a_ = math.atan2(v.co.y, v.co.x); k = 1 + 0.12 * math.sin(5 * a_) + 0.07 * math.sin(11 * a_ + 1) + 0.04 * math.sin(23 * a_ + 2); v.co.x *= k; v.co.y *= k
    soil = common.toon('loose_soil', '#b0805a', emit=True)   # r7: was a rust blob behind her rump
    for i, (dx, dy, r) in enumerate(((0.0, 0.0, 0.16), (0.14, 0.06, 0.1), (-0.1, 0.09, 0.08), (0.06, -0.1, 0.07))):
        m = common.prim('uv_sphere', 'dig_soil', (DIG[0] - 0.05 + dx, DIG[1] + 0.42 + dy, 0.0), (r, r * 0.9, r * 0.35), soil, segments=28, ring_count=14, col=col)
        common.disp(m, 0.02, 0.06); m['kind'] = 'set'   # r4: no ink (its top line read as a strand at the porcupine's nose)
    pit = common.prim('cylinder', 'dig_pit', (DIG[0], DIG[1], 0.0033), (0.13, 0.1, 0.0052), common.toon('pit', '#8a5a39', emit=True), vertices=20, col=col); pit['kind'] = 'set'   # a flat dark scrape (top 5 mm)
    rim = common.prim('torus', 'dig_rim', (DIG[0], DIG[1], 0.004), (1.0, 0.78, 0.5), common.toon('rim', '#9a5b36'), major_radius=0.14, minor_radius=0.022, major_segments=24, minor_segments=6, col=col)
    common.disp(rim, 0.012, 0.05); common.outline(rim, 0.004); rim['kind'] = 'set'                 # a lip of thrown-out earth: the scrape reads as a dent (r3)
    bulb = common.prim('uv_sphere', 'bulb', (DIG[0] - 0.7, DIG[1] - 0.45, 0.025), (0.035, 0.03, 0.028), common.toon('bulb', '#e8d6b0'), segments=12, ring_count=8, col=col)
    common.outline(bulb, 0.004); bulb['kind'] = 'prop'
    for k in range(3):                                                        # thin roots trailing off the bulb
        a_ = -1.2 + k * 0.5; p0 = Vector((DIG[0] - 0.7, DIG[1] - 0.45, 0.02)); p1 = p0 + Vector((math.cos(a_) * 0.07, math.sin(a_) * 0.07, -0.012))
        p1 = p0 + Vector((math.cos(a_) * 0.035, math.sin(a_) * 0.035, -0.008))         # short pale rootlets (r3: a long dark root read as a rat tail)
        r_ = savanna._cyl('bulb_root', p0, p1, 0.003, 0.001, common.toon('root', '#e2cfa6'), col, sides=5); r_['kind'] = 'prop'
    # ---- set pieces ----
    savanna.build('kopje', loc=(KOPJE[0], KOPJE[1], 0.0), size=1.35, seed=2, col=col)
    savanna.build('kopje', loc=(KOPJE[0] - 1.3, KOPJE[1] + 0.9, 0.0), size=0.8, seed=5, col=col)
    ac = savanna.build('acacia', loc=(ACACIA[0], ACACIA[1], 0.0), height=3.0, radius=1.8, seed=1, col=col, perch=True)
    savanna.build('termite_mound', loc=(MOUND[0], MOUND[1], 0.0), height=0.95, seed=3, col=col)
    # grass: tall gold clumps everywhere except the arena; a few short tufts inside it
    savanna.build('drygrass', x0=-9.0, x1=22.0, y0=FRONT_Y + 0.05, y1=Y1 - 0.05, z=0.0, height=0.36, density=40, seed=11, clip=ARENA, col=col, ink=0.0012, emit=True, colors=NEAR)   # r9 (critic: near and far merged): richer near grass with thin ink   # r4: patchy foreground
    savanna.build('drygrass', x0=ARENA[0] - ARENA[2], x1=ARENA[0] + ARENA[2], y0=ARENA[1] - ARENA[2], y1=ARENA[1] + ARENA[2], z=0.0, height=0.12, density=7, seed=12, emit=True, ink=0, colors=NEAR,
                  clip=(DIG[0], DIG[1], 0.45), col=col)
    for (a, b) in ((X0, -9.0), (22.0, X1)):
        savanna.build('drygrass', x0=a, x1=b, y0=FRONT_Y + 0.05, y1=Y1 - 0.05, z=0.0, height=0.36, density=24, seed=13 + int(a), col=col, emit=True, ink=0.0012, colors=NEAR)   # r3 (aadi: grass only in places): full cover to the block ends
    if dress:
        for i in range(70):                                                   # far savanna: scattered acacias, mounds, grass patches
            x, y = rnd.uniform(-70, 70), rnd.uniform(Y1 + 2, 90)
            if i % 4 == 3: savanna.build('termite_mound', loc=(x, y, -0.012), height=rnd.uniform(0.7, 1.4), seed=40 + i, col=col)
            else: savanna.build('acacia', loc=(x, y, -0.012), height=rnd.uniform(2.4, 4.0), radius=rnd.uniform(1.3, 2.4), seed=40 + i, col=col)
        savanna.build('drygrass', x0=-30, x1=30, y0=Y1 - 0.1, y1=40, z=-0.012, height=0.4, density=7, seed=60, col=col, seg=2, blades=7, ink=0, colors=['#e2e0c8', '#dad8bd', '#e9e6d1'])   # r10 critic: back to v013 (the warm straw dropped the night boundary to 15.5)   # r9: lighter and greyer (haze) than the near grass   # r4: no ink on the far plain (dense ink lines read as a dark strip)   # even, sparse grass on the plain (r1: dark rows)
        savanna.build('hills', loc=(0, 150, 0), size=6.0, col=col)
        savanna.build('hills', loc=(-60, 200, 2), size=8.0, col=col)
        for loc, sz in (((-10, 55, 13), 2.6), ((8, 60, 15), 3.0), ((20, 52, 12), 2.4), ((-22, 60, 22), 3.0), ((6, 70, 26), 3.6), ((28, 60, 20), 2.8), ((-6, 90, 34), 4.0), ((40, 100, 30), 3.6), ((-40, 95, 28), 3.4)):
            g_ = sky.build('clouds', loc=loc, size=sz)
            for c in g_.children: c.visible_shadow = False; c['kind'] = 'sky'
    # sky bodies: a low sunset sun on the left, a moon and stars for the night (hidden until set_time('night'))
    sun = sky.build('sun', loc=sky.skypos(-22, 10, R=135, base=(0, 0, 0)), size=3.2)       # in the frame, low over the hills
    moon = sky.build('moon', loc=sky.skypos(-12, 14, R=135, base=(0, 0, 0)), size=2.8)
    stars = sky.build('stars', loc=(0, 150, 60), size=3.2, n=90, seed=3)
    for g_ in (sun, moon, stars):
        g_.rotation_euler.z = 0.0
        for c in g_.children: c.visible_shadow = False; c['kind'] = 'sky'
    # the grass lid along the top edge of the cut face: a thin olive turf strip with grass hanging over it
    lid = common.box('turf_lid', X0 + 0.05, X1 - 0.05, FRONT_Y - 0.012, FRONT_Y + 0.02, -0.09, 0.004, [common.toon('turf', '#9fb24a')], col); common.outline(lid, 0.01)   # ink on the grass edge (r3); lid['kind'] = 'set'
    # stones and old roots set into the cut face (the house cutaway look), poking a little out of it
    for i in range(46):
        x, z_ = rnd.uniform(-9.0, 22.0), -rnd.uniform(0.25, 2.6); r_ = rnd.uniform(0.04, 0.11)
        st = common.prim('uv_sphere', 'cutstone', (x, FRONT_Y + r_ * 0.35, z_), (r_, r_ * 0.8, r_ * 0.7), common.toon('cutstone' + str(i % 3), ['#a89f93', '#8f877d', '#c2a27e'][i % 3]), segments=12, ring_count=8, col=col)
        st.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)); common.outline(st, 0.006); st['kind'] = 'set'
    for i in range(14):
        x = rnd.uniform(-9.0, 22.0); p0 = Vector((x, FRONT_Y + 0.01, -0.02)); p1 = p0 + Vector((rnd.uniform(-0.3, 0.3), 0, -rnd.uniform(0.35, 0.8)))
        rt = savanna._cyl('cutroot', p0, p1, 0.012, 0.004, common.toon('cutroot', '#5e3b26'), col, sides=6); common.outline(rt, 0.003); rt['kind'] = 'set'
    # ink width: the solidify is in local space, so flattened primitives (canopy pads, hills) lost their lines (r1 critic). Bake the scale.
    from mathutils import Matrix
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'ink' in o.modifiers and o.data.users == 1 and (max(o.scale) - min(o.scale)) > 1e-3:
            o.data.transform(Matrix.Diagonal(tuple(o.scale)).to_4x4()); o.scale = (1, 1, 1)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
        if o.type == 'MESH' and o.name.startswith('drygrass') and 'ink' in o.modifiers: o['ink_px'] = 1.0   # r9: thin ink on near blades (key_outlines used 3.6 px: the dark wall of v011)
    bpy.context.scene['front_y'] = FRONT_Y
    return dict(ground=ground, front_y=FRONT_Y, ARENA=ARENA, DIG=DIG, KOPJE=KOPJE, ACACIA=ACACIA, MOUND=MOUND,
                branch=tuple(ac['branch']), branch_dir=tuple(ac['branch_dir']), sun=sun, moon=moon, stars=stars)

# lamp + sky per time of day: (sky state, sun lamp energy, lamp colour, lamp elevation deg, show sun, show moon/stars)
TIMES = {'day': ('day', 3.5, '#fff4e0', 42, False, False),
         'dusk': ('dusk', 3.0, '#ffc78a', 18, True, False),
         'night': ('night', 3.4, '#8fa8ff', 60, False, True)}   # r7: lamp higher and stronger so lit animals and trees lift too

# The toon look is emission-based, so the lamp and the view exposure barely change it (Gate 3 v1: the night ground stayed
# sunset-bright). Each material gets a multiply node 'TOD' in front of its emission colour, keyed per time of day.
TINT = {'day': ('#ffffff', '#ffffff'), 'dusk': ('#ffffff', '#ffffff'), 'night': ('#8f9fcc', '#dbe3f8')}   # v005 (aadi's camera now looks down, the sky is mostly out of frame): night must read from the ground: blue and darker   # r8: the darker tint greyed the set and the coat; night now reads from the sky, moon and a light cool cast   # r7: blue cast without dimming the blue channel: cooler, not darker (target value 0.40)   # r6: cooler blue cast; the ground/grass are flat now so night reads by tint   # r4: still 0.30 vs 0.40, animals sank into the ground   # r3: still 0.24-0.29 vs 0.40   # r1: night crushed (0.15) -> lifted   # (world, sky things)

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

def _is_sky(m):
    return any(k in m.name for k in ('cloud', 'sun', 'moon', 'star', 'crater'))

def set_time(state, frame=None, W=None):
    sk, en, colr, el, show_sun, show_night = TIMES[state]
    sky.set_state(sk, frame=frame)
    cm = {m.name for o in bpy.data.objects if o.get('kind') == 'char' and o.type == 'MESH' for m in o.data.materials if m}
    for m in _tod_nodes():
        n = m.node_tree.nodes['TOD']; c = TINT[state][1 if _is_sky(m) else 0]
        if state == 'night' and m.name in cm: c = '#dde5fb'   # v005: animals stay brighter than the set (contrast), cooled
        if state == 'night' and (m.name == 'plain' or m.name.split('.')[0] in FAR_MATS): c = '#93a3d8'   # v008 (v007 57-65 s: the plain filled the top of the frame flat grey; bluer, a touch darker)   # v005: still lighter than the near ground (depth order)   # G3 r11: lighter than near grass at night (was #7a8698: darker than the hills behind = inverted depth)   # G4 r2: the far plain read as fog at night; cool blue-grey by hue, not brightness    # r10 (leopard vs grass at night 18.7 < 20): animals keep more light than the set at night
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
