# Trapdoor spider set: ONE cutaway diorama like the beaver / prairie / ground-squirrel v5 sets (renders/library look A).
# Mossy hillside (aadi ref 07): warm clay strata on the cut face, deep-green moss on top, layered stone ledges stepping up the
# slope behind, ferns, shady trees. The burrow is a straight vertical shaft (ref 05) at x 0 with the nursery at the bottom.
# Scale: 1 unit = 10 cm. Shaft 20 cm deep (2.0), lid a bevelled cork plug hinged on the uphill (+y) side.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (R + '/library', R + '/beaver-v3/src'):
    if p not in sys.path: sys.path.insert(0, p)
import common, prairie, ground, trees, sky
from lib3 import toon, outline, srgb

FY = -0.6                     # front cut face
TR = 0.19                     # shaft radius
YC = FY + 0.10                # shaft axis plane (behind the face, so the hole and lid are whole on the surface)
DEPTH = 2.0                   # 20 cm
X0, X1, BOT = -3.2, 3.2, -2.75
MOSS = ['#3f8f37', '#4f9e3f', '#5fae46', '#367f31']
WARM = {'#9a6745': '#4f2f1c', '#a5734f': '#5f3922', '#b07a55': '#673e25', '#c08b62': '#714428', '#d8ab7e': '#8e5d3a'}
ground.STRATA[:] = [(z, WARM.get(c, c)) for z, c in ground.STRATA]
SILK = '#e8e2d2'; CLAY_WALL = '#5a3722'
H = {}

def _closed_leaf(bm, base, d, side, L, W, th=0.004):
    """thin closed leaflet (top + bottom + rim) so the inverted-hull ink works on it"""
    n = 7; top = []; bot = []
    for i in range(n + 1):
        t = i / n; w = W * math.sin(math.pi * t) ** 0.8
        p = base + d * (L * t) + side * w * 0.5
        q = base + d * (L * t) - side * w * 0.5
        top += [p, q]
    ups = Vector((0, 0, 1))
    T = [bm.verts.new(p + ups * th) for p in top]; B = [bm.verts.new(p - ups * th) for p in top]
    for i in range(n):
        a, b, c, e = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        bm.faces.new((T[a], T[e], T[c], T[b])); bm.faces.new((B[a], B[b], B[c], B[e]))
        bm.faces.new((T[a], B[a], B[e], T[e])); bm.faces.new((T[b], T[c], B[c], B[b]))
    bm.faces.new((T[0], T[1], B[1], B[0])); bm.faces.new((T[-2], B[-2], B[-1], T[-1]))

def fern(loc, size=1.0, n=7, seed=0, col=None, color='#3f9a3a'):
    """fern clump: n arching fronds of paired leaflets (pinnae), one mesh, toon + ink"""
    rr = random.Random(seed); bm = bmesh.new(); base = Vector(loc)
    for f in range(n):
        az = 2 * math.pi * f / n + rr.uniform(-0.3, 0.3); L = size * rr.uniform(0.8, 1.15)
        out = Vector((math.cos(az), math.sin(az), 0)); pts = []
        for k in range(15):
            t = k / 14; pts.append(base + out * (L * 0.75 * t) + Vector((0, 0, L * (0.95 * t - 0.75 * t * t))))
        for k in range(1, 14):
            d = (pts[k + 1] - pts[k - 1]).normalized(); side = d.cross(Vector((0, 0, 1))).normalized()
            pl = L * 0.2 * math.sin(math.pi * (0.15 + 0.85 * k / 14)) * (1.15 - k / 14)
            for s in (1, -1):
                dd = (side * s * 0.85 + d * 0.5 + Vector((0, 0, -0.15))).normalized()
                _closed_leaf(bm, pts[k], dd, d.cross(dd).normalized() if d.cross(dd).length > 1e-3 else d, pl, pl * 0.32, 0.003 * size)
        for a, b in zip(pts[:-1], pts[1:]):   # midrib
            r = 0.012 * size; v = [bm.verts.new(a + Vector((r, 0, 0))), bm.verts.new(a + Vector((-r, 0, 0))), bm.verts.new(b + Vector((-r * 0.6, 0, 0))), bm.verts.new(b + Vector((r * 0.6, 0, 0)))]
            bm.faces.new(v)
    me = bpy.data.meshes.new('fern'); bm.to_mesh(me); bm.free()
    me.materials.append(toon('fern' + color, color)); o = bpy.data.objects.new('fern', me); (col or bpy.context.scene.collection).objects.link(o)
    outline(o, 0.006 * size); o['kind'] = 'set'; return o

def slab(name, c, sx, sy, sz, rot=0.0, seed=0, color='#b3ab95', col=None, moss=True):
    """flat layered limestone ledge with a moss cap"""
    o = common.prim('cube', name, c, (sx, sy, sz), toon('stone' + color, color), rot=(0, 0, rot), col=col)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); bm.to_mesh(o.data); bm.free()
    b = o.modifiers.new('bev', 'BEVEL'); b.width = min(sx, sy, sz) * 0.35; b.segments = 2
    common.disp(o, 0.35 * sz, 1.2 * sz); outline(o, 0.008); o['kind'] = 'set'
    if moss:
        m = common.prim('uv_sphere', name + '_moss', (c[0], c[1] + sy * 0.05, c[2] + sz * 0.95), (sx * 0.92, sy * 0.85, sz * 0.32),
                        toon('moss' + MOSS[seed % 4], MOSS[seed % 4]), rot=(0, 0, rot), segments=20, ring_count=10, col=col)
        common.disp(m, 0.25 * sz, 0.5 * sz); outline(m, 0.006); m['kind'] = 'set'
    return o

def lid(col=None, open_deg=0.0, name='lid'):
    """cork lid: bevelled plug (wide top, narrow base), mossy soil top, silk underside; hinge on the +y rim; bisected at the face"""
    bm = bmesh.new(); seg = 40; prof = [(0.0, 0.05), (0.16, 0.05), (0.225, 0.04), (0.235, 0.01), (0.2, -0.03), (0.17, -0.06), (0.0, -0.065)]
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * j / seg) * (1 + 0.03 * noise.noise(Vector((j * 0.4, r * 9, 1))) if r else 1),
                                    r * math.sin(2 * math.pi * j / seg), z)) for j in range(seg)])
    for A, B in zip(rings[:-1], rings[1:]):
        for j in range(seg): bm.faces.new((A[j], B[j], B[(j + 1) % seg], A[(j + 1) % seg]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    cy = FY - YC + 0.004                                     # cutaway: keep only what is behind the cut face
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, cy, 0), plane_no=(0, 1, 0), clear_inner=True)
    edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    if edges: bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    for m_ in (toon('lidtop', MOSS[1]), toon('lidside', '#7a4e30'), toon('silk', SILK)): me.materials.append(m_)
    for p in me.polygons:
        z = p.center.z; p.material_index = 0 if z > 0.03 else (2 if z < -0.055 else 1)
        if abs(p.normal.y + 1) < 0.05: p.material_index = 1
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    hinge = Vector((0.0, YC + 0.2, 0.005))
    o.location = (0.0, YC, -0.05)
    me.transform(Matrix.Translation((0, 0, 0)))
    piv = bpy.data.objects.new(name + '_hinge', None); (col or bpy.context.scene.collection).objects.link(piv); piv.location = hinge
    o.parent = piv; o.location = Vector((0.0, YC, -0.05)) - hinge
    piv.rotation_euler = (math.radians(-open_deg), 0, 0)
    # moss crumbs on top (camouflage)
    rr = random.Random(5)
    for i in range(14):
        a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0.0, 0.17)
        if r * math.sin(a) < -0.05: continue
        c = common.prim('ico_sphere', 'lidmoss', (r * math.cos(a), r * math.sin(a), 0.05), (0.035, 0.035, 0.016), toon('moss' + MOSS[i % 4], MOSS[i % 4]), subdivisions=2, col=col)
        c.parent = o; c['kind'] = 'set'
    o['kind'] = 'set'; outline(o, 0.006)
    return piv, o

def _soil(cutters_fn, wall_mat):
    cut = cutters_fn()
    o = ground.build('cutaway', x0=X0, x1=X1, y0=FY, y1=4.0, top=0.0, bottom=BOT, cutters=cut, color=MOSS[1]); o['kind'] = 'set'
    for c in cut: bpy.data.objects.remove(c)
    if len(o.data.materials) > 1: o.data.materials[1] = wall_mat
    return o

def _cutters():
    sh = prairie.build('tube', path=[(0.0, 0.35), (0.0, -DEPTH + 0.15)], radius=TR, face_y=FY, yc=YC, seed=2)
    nest = prairie.build('room', centre=(0.0, -DEPTH + 0.05), size=(0.32, 0.26, 0.2), face_y=FY, yc=YC, seed=3)
    seat = prairie.build('room', centre=(0.0, -0.005), size=(0.245, 0.245, 0.07), face_y=FY, yc=YC, seed=4)
    return [sh, nest, seat]

def build(col=None):
    H['soil_silk'] = _soil(_cutters, toon('silkwall', SILK))
    H['soil_bare'] = _soil(_cutters, toon('clayw', CLAY_WALL)); H['soil_bare'].hide_render = True
    # silk strands/streaks on the wall (lined state)
    # surface: moss carpet beside the face, then the slope steps up in stone ledges
    M = toon('mossfloor', MOSS[1])
    for x0, x1 in ((-30, X0), (X1, 30)):
        common.box('side_ground', x0, x1, FY, 4.0, -0.3, 0.0, [M])
    common.box('far_ground', -30, 30, 4.0, 40, -0.3, 2.0, [M])
    common.box('floor', -30, 30, -12, 40, BOT - 0.2, BOT, [toon('floorsoil', '#4f2f1c')])
    rr = random.Random(11)
    # moss clumps (dark + light greens) all over the near carpet, door area kept clear
    for i in range(240):
        x, y = rr.uniform(X0, X1), rr.uniform(FY + 0.05, 4.0)
        if math.hypot(x, y - YC) < 0.42: continue
        s = rr.uniform(0.05, 0.14); m = common.prim('ico_sphere', 'mossclump', (x, y, 0.0), (s, s * rr.uniform(0.8, 1.2), s * 0.45),
                                                    toon('moss' + MOSS[i % 4], MOSS[i % 4]), subdivisions=2, col=col)
        m['kind'] = 'set'
        if s > 0.1: outline(m, 0.004)
    for i in range(70):   # pebbles + clay crumbs (dirt shows between moss)
        x, y = rr.uniform(X0, X1), rr.uniform(FY + 0.03, 3.0)
        if math.hypot(x, y - YC) < 0.3: continue
        s = rr.uniform(0.015, 0.04)
        p = common.prim('ico_sphere', 'pebble', (x, y, 0.005), (s, s * 0.8, s * 0.55), toon('peb' + str(i % 3), ['#9c8f7c', '#7d6a58', '#b3a58e'][i % 3]), subdivisions=1, col=col)
        p['kind'] = 'set'
    # layered stone ledges stepping up the slope (ref 07)
    tiers = [(1.15, 0.0, 0.2), (1.95, 0.3, 0.26), (2.85, 0.68, 0.3), (3.8, 1.1, 0.34)]
    for t, (y, z, h) in enumerate(tiers):
        x = X0 - 1.4
        while x < X1 + 1.4:
            w = rr.uniform(0.5, 1.3)
            if (t == 0 and abs(x + w / 2) < 0.8) or rr.random() < 0.3:      # moss gaps between outcrops
                m = common.prim('uv_sphere', 'mossmound', (x + w / 2, y + 0.1, z), (w * 0.6, 0.45, h * 0.9), toon('moss' + MOSS[t % 4], MOSS[(t + 1) % 4]), segments=20, ring_count=10, col=col)
                common.disp(m, 0.06, 0.3); m['kind'] = 'set'; x += w; continue
            stack = rr.choice((1, 2, 2, 3)); zz = z - 0.03; dy = 0.0
            for k in range(stack):     # flat layers, each set back and turned (layered limestone, ref 07)
                th = h / stack * rr.uniform(0.7, 1.3); ww = w * rr.uniform(0.38, 0.52) * (1 - 0.15 * k)
                slab('ledge', (x + w / 2 + rr.uniform(-0.12, 0.12), y + dy + rr.uniform(-0.08, 0.08), zz + th * 0.5),
                     ww, rr.uniform(0.3, 0.45), th * 0.5, rot=rr.uniform(-0.35, 0.35), seed=t * 7 + int(x * 10) + k,
                     color=rr.choice(['#b9b19b', '#a9a28e', '#c4bca6', '#9d978a', '#b0a487']), col=col, moss=(k == stack - 1 and rr.random() < 0.8))
                zz += th * 0.9; dy += rr.uniform(0.04, 0.12)
            x += w * rr.uniform(0.85, 1.15)
        # mossy bank between ledges, rounded so no hard green box edge shows
        bank = common.prim('cylinder', 'bank', (0, y + 0.75, z - 0.4), (h + 0.4, 0.55, 30), toon('mossT' + str(t), MOSS[t % 4]), rot=(0, math.pi / 2, 0), vertices=24, col=col)
        bank['kind'] = 'set'
    # ferns: on and between the ledges and at the sides (never between camera and the door)
    for i, (x, y, z, s) in enumerate([(-1.7, 0.9, 0.0, 0.85), (1.75, 0.95, 0.0, 0.95), (-0.95, 1.7, 0.3, 0.7), (0.9, 1.75, 0.32, 0.75),
                                      (-2.4, 2.6, 0.66, 1.0), (2.3, 2.7, 0.7, 1.05), (0.1, 2.75, 0.68, 0.9), (-1.3, 3.7, 1.1, 1.1),
                                      (1.5, 3.8, 1.1, 1.15), (3.1, 1.6, 0.3, 0.9), (-3.1, 1.5, 0.3, 0.9), (-1.35, 0.45, 0.0, 1.2), (1.45, 0.5, 0.0, 1.25)]):
        fern((x, y, z), size=s, n=7, seed=i, col=col, color=['#3f9a3a', '#4aa543', '#378d35'][i % 3])
    for i in range(18):   # little fern sprouts close to the door (scale reference) but behind it
        a = rr.uniform(0.2, math.pi - 0.2); r = rr.uniform(0.55, 1.1)
        fern((r * math.cos(a), YC + r * math.sin(a) * 0.9, 0.0), size=rr.uniform(0.22, 0.34), n=5, seed=40 + i, col=col)
    # shady woods behind (ref 07 trees), sky
    for i in range(26):
        x = -12 + i * 0.95 + rr.uniform(-0.3, 0.3)
        trees.build(rr.choice(['deciduous', 'deciduous', 'pine', 'bush']), loc=(x, rr.uniform(7.5, 10.0), 2.0), height=rr.uniform(2.4, 3.4),
                    leaf=rr.choice(['#3f8f5a', '#4a9a63', '#357d4c', '#5aa86a']), seed=100 + i)
    H['clouds'] = []
    for loc, sz in (((-4.5, 30.0, 9.0), 1.4), ((3.5, 34.0, 11.0), 1.1), ((8.0, 32.0, 8.0), 1.2)):
        g_ = sky.build('clouds', loc=loc, size=sz); H['clouds'].append(g_)
        for c in g_.children: c.visible_shadow = False
    H['moon'] = sky.build('moon', loc=(4.0, 34.0, 12.0), size=0.6)
    for c in H['moon'].children: c.hide_render = True
    # lids: closed, propped, open
    H['lid'] = lid(col, 0.0, 'lid')
    # depth ruler in cm on the cut face beside the shaft
    WHITE = toon('depthline', '#ffffff', emit=True); INKM = toon('scaleink', '#1d2226', emit=True)
    def txt(name, body, loc, size, align='RIGHT'):
        tc = bpy.data.curves.new(name, 'FONT'); tc.body = body; tc.size = size; tc.align_x = align; tc.align_y = 'CENTER'; tc.extrude = 0.004
        to = bpy.data.objects.new(name, tc); bpy.context.scene.collection.objects.link(to); to.location = loc; to.rotation_euler = (math.pi / 2, 0, 0)
        to.data.materials.append(WHITE); ol = to.copy(); ol.data = tc.copy(); ol.data.offset = 0.012; ol.data.materials.clear(); ol.data.materials.append(INKM)
        ol.location.y += 0.006; bpy.context.scene.collection.objects.link(ol); return [to, ol]
    yb = FY - 0.03; rx = 0.62; grp = [common.prim('cube', 'depth_line', (rx, yb, -DEPTH / 2), (0.014, 0.01, DEPTH / 2), WHITE)]
    for k in range(5):
        z = -k * 0.5; grp.append(common.prim('cube', 'depth_tick', (rx + 0.03, yb - 0.004, z), (0.045, 0.006, 0.01), WHITE))
        grp += txt('dlab%d' % k, '%d cm' % (k * 5), (rx - 0.07, yb - 0.01, z), 0.12)
    for o in grp:
        if o.type == 'MESH': outline(o, 0.005)
    H['ruler'] = grp
    for o in bpy.data.objects:
        if o.type in ('MESH', 'FONT') and 'kind' not in o: o['kind'] = 'set'
    return H

def night(on=True):
    """moonlit blue grade (one mood colour per scene, L07)"""
    sc = bpy.context.scene
    sky.STATES['night'] = ('#34507f', '#1c2b55', -0.45)
    sky.set_state('night' if on else 'day')
    for g in H.get('clouds', []):
        for c in g.children: c.hide_render = on
    for c in H['moon'].children: c.hide_render = not on
    sc.use_nodes = True; nt = sc.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    rl = nt.nodes.new('CompositorNodeRLayers'); comp = nt.nodes.new('CompositorNodeComposite')
    if on:
        cb = nt.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'OFFSET_POWER_SLOPE'
        cb.slope = (0.7, 0.85, 1.15); cb.offset = (0.0, 0.015, 0.05)
        nt.links.new(rl.outputs[0], cb.inputs[1]); nt.links.new(cb.outputs[0], comp.inputs[0])
    else:
        nt.links.new(rl.outputs[0], comp.inputs[0])
