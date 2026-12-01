# Prairie dogs vs coyotes: the ONE connected set (used by the storyboard and the film).
# Every story state lives in the set and is switched in place (no separate sets, no cuts):
#   soil  : 'shallow' (short door tunnel + oval home chamber) -> 'deep' (3 m shaft + nursery) -> 'vent' (+ back tunnel to the low door)
#           -> 'full' (+ the listening post side room, shown only from the listening-post beat on)
#   grass : lawn radius 0 (all tall) -> 'half' -> 'done' (clipped lawn around the burrow)
#   mounds: fresh dirt ring -> crater mound (grows) ; dome mound at the back door (grows)
#   fx    : rain, water down the shaft + puddle, rivulets round the mound, stale air puffs, wind arrows
# build() -> dict of handles; state(S, frame, **kw) keys the set into a story state at a frame (constant until the next key).
import bpy, math, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import chars                                                  # library paths
import common, prairie, ground, trees, rocks_plants, sky
from mathutils import Vector

FY = -0.6                                                     # front cut face
prairie.GRASS_COLS[:] = ['#5aa83f', '#6db552', '#4c9a38']; prairie.STUB_COLS[:] = ['#7cc45c', '#5aa83f']   # beaver style-reference greens
prairie.BLADE_W, prairie.BLADES, prairie.BLADE_INK = 0.02, 4, 0.0035                                      # chunky outlined tufts like the beaver film
sky.STATES['day'] = ('#a8dbfa', '#b7e3fb', 0.0)
# aadi: darker brown, but as rich and warm as the beaver film (warm red-orange browns, light bands kept for contrast)
# round 2 (aadi): the ground a clearly DARKER chocolate brown than the golden prairie dogs, light bands kept for the layered look
WARM = {'#9a6745': '#4f2f1c', '#a5734f': '#5f3922', '#b07a55': '#673e25', '#c08b62': '#714428', '#d8ab7e': '#8e5d3a'}
ground.STRATA[:] = [(z, WARM.get(c, c)) for z, c in ground.STRATA]; prairie.SOIL = '#714428'; prairie.SOIL_TOP = '#5f3922'
ground.BUR = '#2e1a10'; common.toon('burrow', '#2e1a10')            # tunnels/rooms: deep shadow brown (cached first, so every cutter uses it)
prairie.EXCLUDE[:] = [(0.0, FY, 0.34), (1.45, FY, 0.30)]           # no grass growing out of the doorways
CRATER = (0.0, FY); DOME = (1.45, FY)
T_DOOR = [(0.0, 0.30), (0.0, -0.32), (-0.06, -0.50)]
T_LISTEN = [(-0.04, -0.46), (0.22, -0.48)]
T_DEEP = [(-0.06, -0.50), (-0.24, -1.05), (-0.14, -1.70), (0.30, -2.02)]
T_BACK = [(0.92, -2.02), (1.22, -1.50), (1.40, -0.80), (1.45, 0.30)]
R_LISTEN = ((0.38, -0.48), (0.20, 0.20, 0.13))
R_NURSERY = ((0.74, -2.04), (0.70, 0.36, 0.22))       # roomy oval nursery: mum + 3 pups side by side
T_HOME = [(0.0, 0.30), (0.0, -0.24), (0.10, -0.34)]
R_HOME = ((0.47, -0.30), (0.68, 0.36, 0.22))           # roomy oval first room (mum + 3 pups in a row)
HOME_FLOOR = -0.50

def room_floor(room, x, y, lift=0.012):
    """z of the bowl-shaped floor of an elliptical room at (x, y) (characters lie in the bowl, not in the soil)"""
    (cx, cz), (rx, ry, rz) = room; yy = FY + 0.35 * ry
    q = 1 - ((x - cx) / rx) ** 2 - ((y - yy) / ry) ** 2
    return cz - rz * math.sqrt(max(q, 0.0)) + lift
NURSERY_FLOOR = -2.24; LISTEN_FLOOR = -0.58
RULER_X = -0.62; RAIN_H = 3.4
sky.STATES['storm'] = ('#8a97b8', '#34405f', -0.22)              # round 3: a richer, moodier storm sky
LAWN_C = (0.15, -0.35)                                         # the lawn is bitten down in rings around the door
DIG_STEPS = []; LAWN_STEPS = []; VENT_STEPS = []; HOME_STEPS = []   # HOME_STEPS: (k tunnel, k room) as she digs the first hole                               # film only: progressive dig / lawn states (set before build())
def cut_path(P, k):
    """the first fraction k of a polyline (by length)"""
    L = [math.dist(a, b) for a, b in zip(P[:-1], P[1:])]; want = k * sum(L); out = [P[0]]
    for (a, b), l in zip(zip(P[:-1], P[1:]), L):
        if want <= l: out.append((a[0] + (b[0] - a[0]) * want / l, a[1] + (b[1] - a[1]) * want / l)); return out
        out.append(b); want -= l
    return out
STATES = {}

def _soil(name, tubes, rooms, seed0=0):
    cut = [prairie.build('tube', path=p, radius=0.15, face_y=FY, seed=seed0 + i) for i, p in enumerate(tubes)]
    cut += [prairie.build('room', centre=c, size=s, face_y=FY, seed=7 + i) for i, (c, s) in enumerate(rooms)]
    o = ground.build('cutaway', x0=-2.6, x1=3.4, y0=FY, y1=3.2, top=0.0, bottom=-4.2, cutters=cut); o.name = 'soil_' + name; o['kind'] = 'set'
    for c in cut: bpy.data.objects.remove(c)
    return o

def _tube_mesh(name, path, r, mat, y, n=10, rfn=None):
    """a visible thin tube along an x-z path (water streams, wind arrows)"""
    import bmesh
    bm = bmesh.new(); rings = []
    pts = [Vector(p) if len(p) == 3 else Vector((p[0], y, p[1])) for p in path]; dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        k = max(2, int((b - a).length / 0.03)); dense += [a.lerp(b, i / k) for i in range(k)]
    dense.append(pts[-1])
    for i, p in enumerate(dense):
        t = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized(); up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((0, 0, 1))
        n1 = t.cross(up).normalized(); n2 = t.cross(n1).normalized()
        rr_ = r * (rfn(i / max(len(dense) - 1, 1)) if rfn else 1.0)
        rings.append([bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / n) + n2 * math.sin(2 * math.pi * j / n)) * rr_) for j in range(n)])
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o['kind'] = 'fx'; return o, dense

def _water_mat(name='pd_water', col='#3a8ee0', alpha=0.80):
    """beaver film water surface (wmat): flat emissive blue mixed with transparent"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = (*common.srgb(col), 1); mx.inputs[0].default_value = alpha
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m

def _tint_mat(name='pd_water_in', col='#b4ddff', glow='#3aa6f0', amt=0.14):
    """beaver film water body seen through the cut (tintmat): see-through blue tint over whatever is behind"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); ad = nt.nodes.new('ShaderNodeAddShader')
    t.inputs[0].default_value = (*common.srgb(col), 1); e.inputs[0].default_value = (*common.srgb(glow), 1); e.inputs[1].default_value = amt
    nt.links.new(t.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m

def _top_side(o, top, side):
    """surface faces (pointing up) get the water-surface material, the rest the see-through body"""
    me = o.data; me.materials.clear(); me.materials.append(top); me.materials.append(side)
    for p in me.polygons: p.material_index = 0 if p.normal.z > 0.5 else 1

def _floor_line(cl, off):
    """offset a tunnel centre line (x, z) to its lower wall: perpendicular, on the downhill side"""
    out = []
    for i, (x, z) in enumerate(cl):
        a, b = cl[max(i - 1, 0)], cl[min(i + 1, len(cl) - 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz) or 1
        nx, nz = -dz / L, dx / L
        if nz > 0 or (abs(nz) < 0.2 and nx > 0): nx, nz = -nx, -nz
        out.append((x + nx * off, z + nz * off))
    return out

def _ribbon(name, line, w, y0, y1, mat):
    """flat water band of width w following an (x, z) line, filling y0..y1 (seen side-on through the cut)"""
    import bmesh
    bm = bmesh.new(); rows = []
    for i, (x, z) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz) or 1
        nx, nz = -dz / L * w / 2, dx / L * w / 2
        rows.append([bm.verts.new(c) for c in ((x - nx, y0, z - nz), (x + nx, y0, z + nz), (x + nx, y1, z + nz), (x - nx, y1, z - nz))])
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for j in range(4): bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    acc = [0.0]
    for (a, b) in zip(line[:-1], line[1:]): acc.append(acc[-1] + math.dist(a, b))
    UV = {}
    for i, r in enumerate(rows):
        for j, v in enumerate(r): UV[v] = (acc[i], (0, 1, 1, 0)[j])
    uvl = bm.loops.layers.uv.new('UVMap')
    for fc in bm.faces:
        for lp in fc.loops: lp[uvl].uv = UV[lp.vert]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat); o['kind'] = 'fx'; return o

def _flat_ribbon(name, pts, w, mat, zf=None):
    """flat water strip lying on the ground along 3D points (x, y, z), tapered at the start, with UVs for the flowing shader"""
    import bmesh
    bm = bmesh.new(); rows = []; acc = 0.0; uvs = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        k = min(1.0, (i + 0.5) / 2.5); nx, ny = -dy / L * w / 2 * k, dx / L * w / 2 * k
        if i: acc += math.dist(p, pts[i - 1])
        rows.append((bm.verts.new((p[0] - nx, p[1] - ny, p[2])), bm.verts.new((p[0] + nx, p[1] + ny, p[2])))); uvs.append(acc)
    uvl = bm.loops.layers.uv.new('UVMap')
    for i in range(len(rows) - 1):
        fc = bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
        for lp, uv in zip(fc.loops, ((uvs[i], 0), (uvs[i], 1), (uvs[i + 1], 1), (uvs[i + 1], 0))): lp[uvl].uv = uv
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat); o['kind'] = 'fx'; return o

def _flow_water_mat(name, speed=0.8, scale=(9.0, 2.2), col='#2f86e6', hi='#cdeeff', alpha=0.9):
    """flat blue water with light streaks that RUN along the strip (noise on the UVs, offset keyed through time)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Ln = nt.links
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); uv = N.new('ShaderNodeUVMap'); mp = N.new('ShaderNodeMapping'); nz = N.new('ShaderNodeTexNoise')
    rp = N.new('ShaderNodeValToRGB'); e = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    mp.inputs['Scale'].default_value = (scale[0], scale[1], 1.0); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 1.0
    rp.color_ramp.interpolation = 'CONSTANT'; el = rp.color_ramp.elements; el[0].position = 0.0; el[0].color = (*common.srgb(col), 1)
    el[1].position = 0.6; el[1].color = (*common.srgb(hi), 1)
    Ln.new(uv.outputs[0], mp.inputs[0]); Ln.new(mp.outputs[0], nz.inputs[0]); Ln.new(nz.outputs[0], rp.inputs[0]); Ln.new(rp.outputs[0], e.inputs[0])
    mx.inputs[0].default_value = alpha; Ln.new(t.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], o.inputs[0])
    loc = mp.inputs['Location']
    for f, v in ((1, 0.0), (601, -speed * 10.0 * scale[0])):
        loc.default_value = (v, 0.0, 0.0); loc.keyframe_insert('default_value', frame=f)
    for fc in nt.animation_data.action.fcurves:
        fc.extrapolation = 'LINEAR'
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; m.show_transparent_back = False; return m

def _rain_mat():
    m = bpy.data.materials.new('rainstreak_clip'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Ln = nt.links
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.0; e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*common.srgb('#e8f4ff'), 1); t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Ln.new(g.outputs['Position'], sp.inputs[0]); Ln.new(sp.outputs[2], gt.inputs[0]); Ln.new(gt.outputs[0], mx.inputs[0]); Ln.new(t.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2])
    Ln.new(mx.outputs[0], o.inputs[0]); m.surface_render_method = 'DITHERED'; return m

def _ring_h(x, y):
    d = math.hypot(x, y - FY); R, rim, Hh = 0.26, 0.12, 0.05
    if d >= R: return 0.0
    return Hh * (math.sin(((R - d) / (R - rim)) * math.pi / 2) ** 0.7) if d >= rim else Hh

def _pool(name, room, zw, y0, y1, mat, n=40):
    """flat-topped water filling the bottom of an elliptical room up to zw"""
    import bmesh
    (cx, cz), (rx, ry, rz) = room; rx *= 0.96; rz *= 0.96
    pts = []
    for i in range(n + 1):
        t = math.pi + math.pi * i / n; x, z = cx + rx * math.cos(t), cz + rz * math.sin(t)
        if z <= zw: pts.append((x, z))
    k = math.sqrt(max(0.0, 1 - ((zw - cz) / rz) ** 2)); pts = [(cx - rx * k, zw)] + pts + [(cx + rx * k, zw)]
    bm = bmesh.new(); f_ = [bm.verts.new((x, y0, z)) for x, z in pts]; b_ = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(f_); bm.faces.new(b_[::-1])
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((f_[i], f_[j], b_[j], b_[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat); o['kind'] = 'fx'; return o

def _arrow(name, path, r, col, y):
    m = common.toon('arrow' + col, col, emit=True); o, dense = _tube_mesh(name, path, r, m, y)
    a, b = dense[-2], dense[-1]; d = (b - a).normalized()
    head = common.prim('cone', name + '_head', b + d * 0.04, (r * 3, r * 3, 0.06), m, rot=Vector((0, 0, 1)).rotation_difference(d).to_euler(), vertices=12)
    head.parent = o; head.matrix_parent_inverse = o.matrix_world.inverted(); head['kind'] = 'fx'
    common.outline(o, 0.006); common.outline(head, 0.006); return o

def build():
    H = {}
    H['soil'] = {'shallow': _soil('shallow', [T_HOME], [R_HOME]),
                 'deep': _soil('deep', [T_DOOR, T_DEEP], [R_NURSERY]),
                 'vent': _soil('vent', [T_DOOR, T_DEEP, T_BACK], [R_NURSERY]),
                 'full': _soil('full', [T_DOOR, T_LISTEN, T_DEEP, T_BACK], [R_LISTEN, R_NURSERY])}
    if HOME_STEPS:                                                # film: no hole yet, then the door tunnel and the room open up as she digs
        H['soil']['none'] = _soil('none', [], [])
        (cx, cz), (rx, ry, rz) = R_HOME; ex, ez = T_HOME[-1]
        for i, (kt, kr) in enumerate(HOME_STEPS):
            rooms = [((ex + (cx - ex) * kr, ez + (cz - ez) * kr), (max(0.16, rx * kr), ry, max(0.12, rz * min(1.0, 0.5 + kr))))] if kr > 0 else []
            H['soil']['home%d' % i] = _soil('home%d' % i, [cut_path(T_HOME, kt)], rooms)
    if DIG_STEPS:                                                 # film: the shaft grows as she digs (home room kept: no pop)
        for i, k in enumerate(DIG_STEPS):
            H['soil']['dig%d' % i] = _soil('dig%d' % i, [T_HOME, T_DOOR, cut_path(T_DEEP, k)], [R_HOME])
        H['soil']['deep_home'] = _soil('deep_home', [T_HOME, T_DOOR, T_DEEP], [R_HOME, R_NURSERY])
    for i, k in enumerate(VENT_STEPS):                            # film: the back tunnel grows up from the nursery to the low door
        H['soil']['vent%d' % i] = _soil('vent%d' % i, [T_HOME, T_DOOR, T_DEEP, cut_path(T_BACK, k)], [R_HOME, R_NURSERY])
    if VENT_STEPS: H['soil']['vent_home'] = _soil('vent_home', [T_HOME, T_DOOR, T_DEEP, T_BACK], [R_HOME, R_NURSERY])
    far = common.box('far_ground', -20, 20, 3.2, 60, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); far['kind'] = 'set'
    for x0, x1 in ((-20, -2.6), (3.4, 20)):
        sd = common.box('side_ground', x0, x1, FY, 3.2, -0.3, 0.0, [common.toon('grass', '#9fd16b')]); sd['kind'] = 'set'
    fl = common.box('floor', -20, 20, -12, 60, -4.4, -4.2, [common.toon('floorsoil', '#4f2f1c')]); fl['kind'] = 'set'
    prairie.MOUNDS.clear()
    H['dirt_ring'] = prairie.build('dome_mound', loc=(0.0, FY, -0.045), cut_y=FY - 0.004, radius=0.26, height=0.095, hole=0.085, seed=5)   # r5: sunk 4.5 cm so its cut face covers the green turf line
    H['crater'] = prairie.build('crater_mound', loc=(0.0, FY, -0.045), cut_y=FY - 0.004, height=0.325, seed=2)
    H['dome'] = prairie.build('dome_mound', loc=(1.45, FY, 0.0), cut_y=FY - 0.004, seed=3)   # r6: mound cut faces 4 mm proud of the soil face (no z-fight flicker)
    for i, (x, y) in enumerate([(-1.8, 2.2), (2.6, 2.6), (-0.6, 6.0), (1.9, 8.5), (-3.0, 10.0), (4.0, 12.5), (0.7, 15.0)]):
        prairie.build('crater_mound' if i % 2 == 0 else 'dome_mound', loc=(x, y, 0.0), seed=10 + i)
    H['neighbour_mounds'] = [(-1.8, 2.2), (2.6, 2.6), (-0.6, 6.0), (1.9, 8.5)]
    prairie.build('straw_bed', loc=(0.62, FY + 0.12, NURSERY_FLOOR - 0.02), seed=4)
    H['straw'] = [o for o in bpy.data.objects if o.name.startswith('straw')]
    H['grass'] = {}
    for k, r in [('tall', 0.001), ('half', 0.8), ('done', 1.6)] + [('lawn%d' % i, r_) for i, r_ in enumerate(LAWN_STEPS)]:
        t = prairie.build('tallgrass', x0=-2.6, x1=3.4, y0=FY + 0.04, y1=3.2, density=11, seed=2, height=0.62, clip=(LAWN_C[0], LAWN_C[1], r), color=prairie.GRASS_COLS[0]); t.name = 'tall_' + k
        s = prairie.build('stubble', x0=-2.6, x1=3.4, y0=FY + 0.02, y1=3.2, density=14, seed=1, clip=(LAWN_C[0], LAWN_C[1], r)); s.name = 'stub_' + k
        H['grass'][k] = (t, s)
    prairie.build('tallgrass', x0=-7, x1=8, y0=3.2, y1=9.0, density=3.2, seed=5, height=0.42, color=prairie.GRASS_COLS[0])      # meadow behind the set: tall grass too
    for x0_, x1_ in ((-7.0, -2.6), (3.4, 8.0)):
        prairie.build('tallgrass', x0=x0_, x1=x1_, y0=FY + 0.04, y1=3.2, density=6, seed=6, height=0.48, color=prairie.GRASS_COLS[0])   # beside the set
    prairie.build('tallgrass', x0=-20, x1=20, y0=9.0, y1=22, density=1.4, seed=7, height=0.16, color=prairie.GRASS_COLS[0])     # far meadow
    for i, (x, y) in enumerate([(-2.2, 2.9), (3.0, 1.8), (-3.8, 7.0), (4.8, 9.0), (-1.4, 13.0)]):
        trees.build('bush', loc=(x, y, 0.0), radius=0.32, leaf='#9db07a', seed=i)
    for i, (x, y) in enumerate([(-1.1, 0.1), (2.2, 0.3), (1.2, 2.5), (-2.0, 1.0)]):
        rocks_plants.build('rock', loc=(x, y, 0.0), size=1.4, seed=i)
    for i in range(14):
        rocks_plants.build('flower', loc=(-2.4 + 0.42 * i, 0.9 + 1.9 * ((i * 0.37) % 1), 0.0), size=1.6, color=['#ffd23f', '#ffffff', '#c58cff'][i % 3], seed=i)
    rt = random.Random(21)
    for i, (x, y, kind) in enumerate([(-2.3, 3.9, 'pine'), (-1.5, 4.6, 'aspen'), (2.9, 4.2, 'aspen'), (3.6, 5.2, 'pine'), (-3.4, 6.0, 'pine'),
                                      (1.6, 6.6, 'aspen'), (4.6, 7.4, 'pine'), (-0.6, 8.5, 'aspen'), (-4.4, 9.5, 'deciduous'), (2.4, 10.5, 'pine')]):
        trees.build(kind, loc=(x, y, 0.0), height=rt.uniform(1.1, 1.6), seed=40 + i)
    for i in range(34):                                           # forest band on the horizon, then the hills
        x = -12 + i * 0.75 + rt.uniform(-0.2, 0.2)
        trees.build('pine' if rt.random() < 0.6 else 'deciduous', loc=(x, rt.uniform(15.0, 17.5), 0.0), height=rt.uniform(1.4, 2.2),
                    leaf=rt.choice(['#4a9a63', '#3f8f5a', '#6db552', '#7cc45c']), seed=80 + i)
    s_ = sky.build('sun', loc=(-6.0, 38.0, 9.5), size=0.55); H['sun'] = s_
    for c in s_.children: c.visible_shadow = False
    sky.build('hills', loc=(0.6, 34.0, -0.8), size=1.5)
    for loc, sz in (((-2.5, 30.0, 4.2), 1.4), ((3.5, 34.0, 5.6), 1.1), ((0.6, 32.0, 7.2), 1.0), ((-6.5, 33.0, 6.4), 1.2), ((7.0, 31.0, 3.6), 1.0)):
        g_ = sky.build('clouds', loc=loc, size=sz); H.setdefault('white_clouds', []).append(g_)
        for c in g_.children: c.visible_shadow = False
    # pebbles and roots in the cut face (roots stop at the tunnels)
    rr = random.Random(9); TUN = [T_DOOR, T_LISTEN, T_DEEP, T_BACK, T_HOME]; ROOMS = [R_LISTEN, R_NURSERY, R_HOME]
    def near(x, z):
        for P_ in TUN:
            for (ax, az), (bx, bz) in zip(P_[:-1], P_[1:]):
                for k in range(9):
                    if math.hypot(x - (ax + (bx - ax) * k / 8), z - (az + (bz - az) * k / 8)) < 0.3: return True
        return any(math.hypot((x - c[0]) / (s[0] + 0.12), (z - c[1]) / (s[2] + 0.12)) < 1 for c, s in ROOMS)
    for i in range(34):
        x, z = rr.uniform(-2.5, 3.3), rr.uniform(-4.0, -0.15)
        if near(x, z): continue
        sz = rr.uniform(0.03, 0.08); pb = common.prim('ico_sphere', 'pebble', (x, FY + 0.005, z), (sz, sz * 0.5, sz * 0.7), common.toon('pebble', rr.choice(['#8f7a68', '#a08f7d', '#7d6a5a'])), subdivisions=2); pb['kind'] = 'set'
    for i in range(9):
        x0 = rr.uniform(-2.4, 3.2); pts = [(x0, -0.02)]
        for k in range(5): pts.append((pts[-1][0] + rr.uniform(-0.08, 0.08), pts[-1][1] - rr.uniform(0.06, 0.12)))
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            if near(bx, bz): break
            L = math.hypot(bx - ax, bz - az)
            rt = common.prim('cylinder', 'root', ((ax + bx) / 2, FY + 0.004, (az + bz) / 2), (0.007, 0.007, L / 2), common.toon('root', '#3e2617'), rot=(0, math.atan2(bx - ax, bz - az), 0), vertices=6); rt['kind'] = 'set'
    # fx
    # ---- storm water, in the beaver film's water style: flat see-through blue (emission+transparent, crisp ink edge),
    #      white flow dashes, round ripple dots, white foam where it lands. No blobs, no tubes.
    WAT = _water_mat(); FOAM = common.toon('foam', '#ffffff', emit=True); RIP = common.toon('ripple', '#d8f1ff', emit=True)
    cl = [(0.0, 0.02), (0.0, -0.10), (0.0, -0.32), (-0.06, -0.50), (-0.16, -0.78), (-0.24, -1.05), (-0.20, -1.40), (-0.14, -1.70), (0.05, -1.92), (0.30, -2.02)]
    fl = cl + [(0.42, -2.12), (0.58, -2.19)]                     # round 3: pours the full width of the tunnel, right down to the pups
    WIN = _tint_mat(); FW = _flow_water_mat('pd_flowwater', speed=1.0)
    H['stream'] = _ribbon('water_stream', fl, 0.22, FY + 0.004, FY + 0.22, FW); common.outline(H['stream'], 0.004)
    H['runoff'] = []                                              # rain water running over the lawn into the front door
    rro = random.Random(17)
    for i, (a0, r0) in enumerate(((0.35, 1.0), (0.9, 1.15), (1.5, 0.95), (2.1, 1.1), (2.7, 0.9))):
        pts = []
        for k in range(14):
            u = k / 13; r = r0 * (1 - u) + 0.07 * u; a = a0 + 0.35 * math.sin(u * 3.0 + i) * (1 - u)
            x, y = r * math.cos(a), FY + 0.12 + r * math.sin(a) * 0.9
            pts.append((x, y, _ring_h(x, y) + 0.012))
        o = _flat_ribbon('runoff%d' % i, pts, 0.07, FW); common.outline(o, 0.003); H['runoff'].append(o)
    rs = random.Random(12); H['splash'] = []
    for i in range(0):                                            # (round 2: replaced by moving dashes, see H['flows']['stream'])
        k = rs.uniform(0.02, 0.98); j = int(k * (len(fl) - 1)); (x0, z0), (x1, z1) = fl[j], fl[min(j + 1, len(fl) - 1)]
        ang = math.atan2(z1 - z0, x1 - x0); L = rs.uniform(0.05, 0.11); x0, z0 = x0 + (x1 - x0) * rs.random(), z0 + (z1 - z0) * rs.random(); x0 += rs.uniform(-0.018, 0.018)
        d = common.prim('cube', 'flow_dash', (x0, FY + 0.001, z0), (L / 2, 0.002, 0.0025), FOAM, rot=(0, -ang, 0)); d['kind'] = 'fx'; H['splash'].append(d)
    for i in range(3):                                            # foam where it pours into the nursery pool
        f_ = common.prim('ico_sphere', 'foam', (0.30 + 0.06 * i, FY + 0.06 + 0.04 * (i % 2), NURSERY_FLOOR + 0.03), (0.022, 0.022, 0.012), FOAM, subdivisions=2)
        f_['kind'] = 'fx'; H['splash'].append(f_)
    zw = NURSERY_FLOOR + 0.035                                    # a shallow puddle: the pups paddle in it, not drown
    H['puddle'] = _pool('nursery_pool', R_NURSERY, zw, FY + 0.004, FY + 0.3, WAT); _top_side(H['puddle'], WAT, WIN); common.outline(H['puddle'], 0.004)
    (cxr, czr), (rx, ry, rz) = R_NURSERY
    for i in range(7):                                            # ripple dots + dashes on the pool surface
        x = cxr + rs.uniform(-0.6, 0.6) * rx * 0.8; y = FY + rs.uniform(0.05, 0.25)
        o = common.prim('cylinder', 'ripple', (x, y, zw + 0.002), (0.022, 0.014, 0.001), RIP, vertices=16) if i < 4 else \
            common.prim('cube', 'ripple', (x, y, zw + 0.002), (0.035, 0.003, 0.001), FOAM)
        o['kind'] = 'fx'; H['splash'].append(o)
    wl = common.prim('cube', 'waterline', (cxr, FY + 0.003, zw), (rx * 0.92, 0.002, 0.004), FOAM); wl['kind'] = 'fx'; H['splash'].append(wl)
    H['inflow'] = []
    for i, a0 in enumerate((0.6, 1.6, 2.6)):                      # surface water running across the ground into the door
        o, _ = _tube_mesh('inflow%d' % i, [(0.7 * math.cos(a0) * (1 - k / 7.5), FY + 0.05 + 0.7 * abs(math.sin(a0)) * (1 - k / 7.5), 0.01) for k in range(8)], 0.02, WAT, 0)
        H['inflow'].append(o)
    H['storm_clouds'] = []
    for loc, sz in (((-1.2, 9.0, 3.4), 1.3), ((2.2, 10.0, 3.9), 1.5), ((0.2, 12.0, 4.6), 1.4), ((-3.6, 11.0, 4.2), 1.6), ((4.4, 12.0, 4.8), 1.7),
                    ((-0.9, 14.5, 5.8), 1.9), ((1.6, 8.0, 2.9), 1.1), ((-5.0, 26.0, 5.0), 2.4), ((5.5, 28.0, 6.0), 2.4), ((0.5, 30.0, 8.0), 2.6)):
        g_ = sky.build('clouds', loc=loc, size=sz)
        for c in g_.children: c.visible_shadow = False; c.data.materials[0] = common.toon('stormcloud', '#5c6577', emit=True)
        H['storm_clouds'].append(g_)
    H['rivulets'] = []
    FW2 = _flow_water_mat('pd_flowwater2', speed=0.6)
    for i, (r0, a0, a1, out) in enumerate(((0.62, 1.55, 0.05, 0.5), (0.62, 1.6, 3.09, 0.5), (0.74, 1.3, 0.1, 0.7), (0.74, 1.85, 3.05, 0.7), (0.68, 0.8, 0.08, 0.9), (0.68, 2.35, 3.08, 0.9))):
        pts = []                                       # round 3: rain water parts round the crater mound and runs off down the lawn
        for k in range(16):
            u = k / 15; a = a0 + (a1 - a0) * u; r = r0 + out * max(0.0, u - 0.6) ** 2 * 2
            pts.append((r * math.cos(a), FY + r * math.sin(a), 0.012))
        o = _flat_ribbon('rivulet%d' % i, pts, 0.08 if i < 2 else 0.06, FW2); common.outline(o, 0.003); H['rivulets'].append(o)
    rr2 = random.Random(3); import bmesh
    bm = bmesh.new()
    for i in range(1500):
        x, y, z = rr2.uniform(-2.6, 3.4), rr2.uniform(FY + 0.03, 4.5), rr2.uniform(0.0, RAIN_H)
        v = [bm.verts.new(c) for c in ((x, y, z), (x + 0.008, y, z), (x - 0.045, y, z - 0.26), (x - 0.053, y, z - 0.26))]; bm.faces.new((v[0], v[1], v[3], v[2]))
    me = bpy.data.meshes.new('rain'); bm.to_mesh(me); bm.free(); me.materials.append(_rain_mat())
    H['rain'] = bpy.data.objects.new('rain', None); bpy.context.scene.collection.objects.link(H['rain'])
    for k in range(2):
        r_ = bpy.data.objects.new('rain_sheet%d' % k, me); bpy.context.scene.collection.objects.link(r_); r_.parent = H['rain']; r_.location.z = RAIN_H * k; r_['kind'] = 'fx'
    H['bolts'] = []
    BOLT = common.toon('bolt', '#fff6b8', emit=True)
    for bi, (bx, by) in enumerate([(-1.4, 9.0), (2.2, 10.5), (0.4, 11.5)]):
        rb = random.Random(30 + bi); pts = [(bx, 6.0)]
        for k in range(7): pts.append((pts[-1][0] + rb.uniform(-0.45, 0.45), pts[-1][1] - 0.85))
        bm = bmesh.new(); prev = None
        for k, (x, z) in enumerate(pts):
            w = 0.13 * (1 - k / 8) + 0.03
            a, b_ = bm.verts.new((x - w, by, z)), bm.verts.new((x + w, by, z))
            if prev: bm.faces.new((prev[0], prev[1], b_, a))
            prev = (a, b_)
        me = bpy.data.meshes.new('bolt%d' % bi); bm.to_mesh(me); bm.free(); me.materials.append(BOLT)
        o = bpy.data.objects.new('bolt%d' % bi, me); bpy.context.scene.collection.objects.link(o); common.outline(o, 0.05); o['kind'] = 'fx'; H['bolts'].append(o)
    H['stale'] = []
    for i in range(7):
        a = i / 7 * 2 * math.pi; p = common.prim('ico_sphere', 'stale', (0.62 + 0.26 * math.cos(a), FY + 0.22, -1.98 + 0.08 * math.sin(a * 2)), (0.07, 0.05, 0.05), common.toon('stale', '#a7b86a', emit=True), subdivisions=2)
        common.disp(p, 0.02, 0.05); p['kind'] = 'fx'; H['stale'].append(p)
    H['gas'] = []
    for i in range(12):
        p = common.prim('ico_sphere', 'stalegas', (0, 30, 0), (0.06, 0.05, 0.05), common.toon('stalegas', '#9dc25a', emit=True), subdivisions=2)
        common.disp(p, 0.02, 0.05 + i); common.outline(p, 0.004); p['kind'] = 'fx'; H['gas'].append(p)
    # depth line on the cut face beside the shaft (round 2: WHITE, grows down with her, big labels): surface (z 0) to the nursery floor
    WHITE = common.toon('depthline', '#ffffff', emit=True); INKM = common.toon('scaleink', '#1d2226', emit=True); xb = RULER_X; yb = FY - 0.03
    bar = common.prim('cube', 'depth_line', (xb, yb, 0.0), (0.02, 0.01, 0.5), WHITE); bar.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -1.0)))   # mesh z -2..0 (x object scale.z 0.5 = 1 m)
    common.outline(bar, 0.007); bar['kind'] = 'fx'; marks = []
    for k in range(4):
        z = NURSERY_FLOOR * k / 3; w = 0.12 if k in (0, 3) else 0.09; grp = []
        grp.append(common.prim('cube', 'depth_tick', (xb + w / 2 - 0.03, yb - 0.004, z), (w / 2, 0.006, 0.012), WHITE)); common.outline(grp[-1], 0.006)
        tc = bpy.data.curves.new('lab%d' % k, 'FONT'); tc.body = '%d m' % k; tc.size = 0.2; tc.align_x = 'RIGHT'; tc.align_y = 'CENTER'
        to = bpy.data.objects.new('depth_lab%d' % k, tc); bpy.context.scene.collection.objects.link(to); to.location = (xb - 0.07, yb - 0.01, z); to.rotation_euler = (math.pi / 2, 0, 0)
        to.data.materials.append(WHITE); to.data.extrude = 0.004; grp.append(to)
        ol = to.copy(); ol.data = tc.copy(); ol.data.offset = 0.014; ol.data.materials.clear(); ol.data.materials.append(INKM); ol.location.y += 0.006; bpy.context.scene.collection.objects.link(ol); grp.append(ol)
        for o in grp: o['kind'] = 'fx'
        marks.append((z, grp))
    H['ruler'] = bar; H['ruler_marks'] = marks
    y_ar = FY + 0.24
    H['flows'] = {}
    WIND = common.toon('windarrow', '#ffffff', emit=True)
    for key, path, n in [('wind_in', [(1.62, y_ar, 0.40), (1.47, y_ar, 0.12), (1.42, y_ar, -0.75), (1.22, y_ar, -1.45), (0.95, y_ar, -1.95)], 7),
                         ('wind_mid', [(0.85, y_ar, -2.1), (0.35, y_ar, -2.1), (-0.12, y_ar, -1.72)], 4),
                         ('wind_out', [(-0.2, y_ar, -1.2), (-0.06, y_ar, -0.55), (0.0, y_ar, -0.1), (0.05, y_ar, 0.55)], 5),
                         ('wind_top', [(-1.6, FY + 0.6, 0.62), (-0.4, FY + 0.6, 0.58), (0.9, FY + 0.6, 0.62), (1.9, FY + 0.6, 0.6)], 6)]:
        H['flows'][key] = _flow(key, path, n, 'arrow', WIND, 0.16 if key != 'wind_top' else 0.22)
    H['flows']['stream'] = _flow('stream', [(x, FY + 0.001, z) for x, z in cl], 0, 'dash', FOAM, 0.09)
    for i_, a0 in enumerate((0.15, 1.25, 2.3)):
        H['flows']['rivulet%d' % i_] = _flow('rivulet%d' % i_, [(0.64 * math.cos(a0 + 0.1 * k), FY + 0.64 * math.sin(a0 + 0.1 * k), 0.03) for k in range(8)], 0, 'dash', FOAM, 0.07)
    H['wind'] = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    return H

def _flow(name, path, n, kind, mat, size):
    """markers (white water dashes / wind arrows) that travel along a 3D path; keyed by animate_flow()"""
    objs = []
    for i in range(n):
        if kind == 'dash':
            o = common.prim('cube', name + '_dash', (0, 0, 0), (size / 2, 0.003, 0.004), mat)
        else:
            o = common.prim('cylinder', name + '_arrow', (0, 0, 0), (size * 0.09, size * 0.09, size * 0.32), mat, rot=(0, math.pi / 2, 0), vertices=10)
            o.data.transform(o.matrix_basis); o.matrix_basis = __import__('mathutils').Matrix.Identity(4)
            hd = common.prim('cone', name + '_head', (size * 0.42, 0, 0), (size * 0.24, size * 0.24, size * 0.2), mat, rot=(0, math.pi / 2, 0), vertices=12)
            hd.parent = o; common.outline(hd, 0.006); hd['kind'] = 'fx'
            common.outline(o, 0.006)
        o['kind'] = 'fx'; objs.append(o)
    return dict(path=[Vector(p) for p in path], objs=objs)

def animate_flow(H, key, f0, f1, speed, fps=60):
    """slide the markers of flow `key` along their path at `speed` m/s (wrapping), keyed every frame f0..f1"""
    fl = H['flows'][key]; P = fl['path']; L = [(b - a).length for a, b in zip(P[:-1], P[1:])]; T = sum(L); n = len(fl['objs'])
    def at(s_):
        for (a, b), l in zip(zip(P[:-1], P[1:]), L):
            if s_ <= l: return a.lerp(b, s_ / l), (b - a).normalized()
            s_ -= l
        return P[-1], (P[-1] - P[-2]).normalized()
    for i, o in enumerate(fl['objs']):
        for f in range(f0, f1 + 1):
            s_ = (T * i / n + speed * (f - f0) / fps) % T; p, d = at(s_)
            o.location = p; o.rotation_euler = (0, -math.atan2(d.z, math.hypot(d.x, d.y)), math.atan2(d.y, d.x))
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

def animate_rain(H, f0, f1, speed=5.0, fps=60):
    for f in range(f0, f1 + 1):
        H['rain'].location.z = -((speed * (f - f0) / fps) % RAIN_H); H['rain'].keyframe_insert('location', index=2, frame=f)

def lightning(H, f, i=0):
    """one flash: a bolt for 4 frames, the sky blinks bright, then back to the storm"""
    b = H['bolts'][i % len(H['bolts'])]; common.vis(b, f, True); common.vis(b, f + 6, False)
    sc = bpy.context.scene
    sky.set_state('storm', frame=f - 1); sky.set_state('day', frame=f); sky.set_state('storm', frame=f + 6)
    for df, ex in ((-1, 0.0), (0, 0.8), (2, 0.15), (3, 0.6), (6, 0.0)):         # double flicker
        sc.view_settings.exposure = ex; sc.view_settings.keyframe_insert('exposure', frame=f + df)
    for fc in sc.animation_data.action.fcurves:
        if fc.data_path.endswith('exposure'):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def animate_gas(H, f0, f1, speed=0.55, fps=60):
    """green stale air drifting up from the nursery, out of the front door, swelling and fading away above it"""
    P = [Vector(p) for p in ((0.55, FY + 0.12, -2.08), (0.30, FY + 0.12, -2.0), (0.05, FY + 0.12, -1.92), (-0.14, FY + 0.12, -1.70), (-0.20, FY + 0.12, -1.40),
                             (-0.24, FY + 0.12, -1.05), (-0.16, FY + 0.12, -0.78), (-0.06, FY + 0.12, -0.50), (0.0, FY + 0.12, -0.32), (0.0, FY + 0.12, 0.30),
                             (0.04, FY + 0.16, 0.65), (0.10, FY + 0.2, 1.0))]
    L = [(b - a).length for a, b in zip(P[:-1], P[1:])]; T = sum(L); n = len(H['gas'])
    def at(s_):
        for (a, b), l in zip(zip(P[:-1], P[1:]), L):
            if s_ <= l: return a.lerp(b, s_ / l)
            s_ -= l
        return P[-1]
    for i, o in enumerate(H['gas']):
        b0 = Vector(o.get('bs', tuple(o.scale))); o['bs'] = tuple(b0)
        common.vis(o, f0, True); common.vis(o, f1 + 1, False)
        for f in range(f0, f1 + 1, 2):
            s_ = (T * i / n + speed * (f - f0) / fps) % T; p = at(s_)
            k = 1.0 if p.z < 0.3 else max(0.0, 1 - (p.z - 0.3) / 0.7); g = 1.0 + 1.2 * (1 - k) if k > 0 else 0.0
            o.location = p + Vector((0.03 * math.sin(f * 0.07 + i), 0, 0)); o.scale = b0 * (g * k + 0.001)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)

def ruler_grow(H, f, depth):
    """the white depth line reaches `depth` (m, positive) at frame f"""
    H['ruler'].scale.z = max(depth, 0.001) * 0.5; H['ruler'].keyframe_insert('scale', index=2, frame=f)

def vis_all(o, f, on):
    for x in [o] + list(o.children_recursive): common.vis(x, f, on)

def _scale_z(o, f, k):
    o.scale = (1, 1, max(k, 0.001)); o.keyframe_insert('scale', frame=f)
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def state(H, f, soil='deep', grass='done', ring=False, crater=1.0, dome=0.0, sky_state='day', rain=False, stream=False, puddle=False,
          rivulets=False, stale=False, wind=False, straw=True, ruler=False, ruler_depth=9.0):
    for k, o in H['soil'].items(): common.vis(o, f, k == soil)
    for k, (t, s) in H['grass'].items(): common.vis(t, f, k == grass); common.vis(s, f, k == grass)
    common.vis(H['dirt_ring'], f, ring); common.vis(H['crater'], f, crater > 0.01); _scale_z(H['crater'], f, crater)
    common.vis(H['dome'], f, dome > 0.01); _scale_z(H['dome'], f, dome)
    for r_ in H['rain'].children: common.vis(r_, f, rain)
    vis_all(H['stream'], f, stream); vis_all(H['puddle'], f, puddle); common.vis(H['ruler'], f, ruler)
    for z_, grp in H['ruler_marks']:
        for o in grp: common.vis(o, f, ruler and z_ >= -ruler_depth - 1e-3)
    for b in H['bolts']: common.vis(b, f, False)
    for k_, fl in H['flows'].items():
        on_ = wind if k_.startswith('wind') else stream if k_ == 'stream' else rivulets
        for o in fl['objs']: vis_all(o, f, on_)
    for o in H['splash']: common.vis(o, f, (puddle if o.name.startswith(('ripple', 'waterline')) else stream))
    for o in H['inflow']: common.vis(o, f, False)                  # straight rods over the grass read badly: kept hidden
    for g_ in H['storm_clouds']: vis_all(g_, f, rain)
    for g_ in H.get('white_clouds', []): vis_all(g_, f, not rain)
    for o in H['runoff']: common.vis(o, f, stream)
    for o in H['gas']: common.vis(o, f, False)
    vis_all(H['sun'], f, not rain)
    for o in H['rivulets']: common.vis(o, f, rivulets)
    for o in H['stale']: common.vis(o, f, stale)
    for o in H['wind']: vis_all(o, f, wind)
    for o in H['straw']: common.vis(o, f, straw)
    if sky_state == 'storm': sky.set_state('storm', frame=f)
    else: sky.set_state(sky_state, frame=f)

def height_fn(crater=1.0, dome=0.0):
    """surface height with the mounds at their current growth"""
    def h(x, y):
        z = 0.0
        for (mx, my, mz, R, Hh, hole, cr) in prairie.MOUNDS:
            k = 1.0
            if abs(mx) < 1e-6 and abs(my - FY) < 0.01: k = crater if cr else 0.0
            if abs(mx - 1.45) < 1e-6 and abs(my - FY) < 0.01 and not cr: k = dome
            if k <= 0: continue
            d = math.hypot(x - mx, y - my)
            if d >= R: continue
            rim = hole + 0.035
            hh = Hh * (math.sin(((R - d) / (R - rim)) * math.pi / 2) ** (1.6 if cr else 0.7)) if d >= rim else Hh
            z = max(z, mz + hh * k)
        return z
    return h
