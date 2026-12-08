# Home set for the hook and the ending (aadi's animatic v1 notes 1, 2 and 8, 2026-12-07):
#   house()  the house at the field edge: plaster front wall with an open door, a wooden floor and walls inside
#   man()    a cartoon man (built from simple parts, like the wombat film's sprinter); his right arm is placed every frame
#            with a two-bone IK so his hand can scoop her out of the cage, throw her out of the door, and pour seeds
#   cage()   her cage on a small table inside the door: plastic tray, low wire bars, open top, the blue food bowl, her wheel
#   crow()   a crow on a fence post that watches her from above ("anything hungry can see her"), then flies off
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
import common
from common import prim, toon, outline
V = Vector

def _bake(o):
    o.data.transform(Matrix.Diagonal((*o.scale, 1.0))); o.scale = (1, 1, 1); return o

def _box(name, x0, x1, y0, y1, z0, z1, mat, ink=0.004):
    o = prim('cube', name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), mat)
    _bake(o)
    if ink: outline(o, ink)
    o['kind'] = 'home'; return o

def _seg(name, p, q, r, mat, vertices=16, ink=0.003):
    """a cylinder from p to q (static)"""
    p, q = V(p), V(q); d = q - p
    o = prim('cylinder', name, tuple((p + q) / 2), (r, r, d.length / 2), mat, vertices=vertices)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    if ink: outline(o, ink)
    o['kind'] = 'home'; return o

def limb(name, L, prof, mat, seg=32, rings=20):
    """FIN (aadi on v020: "The human hand still looks bad"; the 12-sided straight cylinders read as cardboard slabs with a
    thick wrist stump): a smooth round limb along local z (-L/2 .. +L/2), radius following prof [(u 0..1, r metres)], with
    domed ends so the elbow and shoulder read as rounded joints. Object scale stays 1."""
    import bmesh as _bm
    def rad(u):
        for (a, ra), (b, rb) in zip(prof, prof[1:]):
            if u <= b: k = (u - a) / max(b - a, 1e-6); k = k * k * (3 - 2 * k); return ra + (rb - ra) * k
        return prof[-1][1]
    bm = _bm.new(); R = []
    zs = []
    r0, r1 = prof[0][1], prof[-1][1]
    for i in range(1, 5): a_ = math.pi / 2 * (1 - i / 5); zs.append((-L / 2 - r0 * 0.8 * math.sin(a_), r0 * math.cos(a_)))   # bottom dome
    for i in range(rings + 1): u = i / rings; zs.append((-L / 2 + L * u, rad(u)))
    for i in range(1, 5): a_ = math.pi / 2 * i / 5; zs.append((L / 2 + r1 * 0.8 * math.sin(a_), r1 * math.cos(a_)))          # top dome
    for z, r in zs: R.append([bm.verts.new((r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z)) for j in range(seg)])
    for a, b in zip(R, R[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bot = bm.verts.new((0, 0, -L / 2 - r0 * 0.8)); top = bm.verts.new((0, 0, L / 2 + r1 * 0.8))
    for j in range(seg): bm.faces.new((R[0][(j + 1) % seg], R[0][j], bot)); bm.faces.new((R[-1][j], R[-1][(j + 1) % seg], top))
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def _metamesh(name, elems, mat, res=0.0035):
    """fused smooth mesh from metaball elements: (type, loc, half sizes (x,y,z), euler or None)"""
    mb = bpy.data.metaballs.new(name + '_mb'); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    ob = bpy.data.objects.new(name + '_mb', mb); bpy.context.scene.collection.objects.link(ob)
    for typ, loc, sz, rot in elems:
        e = mb.elements.new(); e.type = typ; e.co = loc; e.radius = max(sz[1], sz[2]) * 1.35; e.stiffness = 2.0
        if typ == 'CAPSULE': e.size_x = sz[0]
        else: e.size_x, e.size_y, e.size_z = sz[0] / e.radius, sz[1] / e.radius, sz[2] / e.radius
        if rot: e.rotation = Euler(rot).to_quaternion()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.clear(); me.materials.append(mat)
    for p_ in me.polygons: p_.use_smooth = True
    return o

def hand_mesh(name, mat):
    """one fused hand, fingers along +x, palm up (+z), thumb on -y"""
    return _metamesh(name, [('ELLIPSOID', (0.045, 0, 0.0), (0.05, 0.042, 0.016), None),            # palm
                            ('CAPSULE', (-0.005, 0, -0.004), (0.03, 0.028, 0.024), (0, 0, 0)),     # wrist
                            *[('CAPSULE', (0.105, (k - 1.5) * 0.021, 0.004 + 0.002 * abs(k - 1.5)), (0.022, 0.0095, 0.0095), (0, -0.12, 0)) for k in range(4)],
                            *[('CAPSULE', (0.138 - 0.004 * abs(k - 1.5), (k - 1.5) * 0.021, 0.014 + 0.002 * abs(k - 1.5)), (0.016, 0.0088, 0.0088), (0, -0.55, 0)) for k in range(4)],
                            ('CAPSULE', (0.045, -0.05, 0.004), (0.024, 0.011, 0.011), (0, -0.2, -0.75)),          # thumb base
                            ('CAPSULE', (0.074, -0.07, 0.012), (0.016, 0.0095, 0.0095), (0, -0.4, -0.35))], mat)   # thumb tip

def hand_rig(name, mat, relax=0.15):
    """v4 (aadi: 'the hand is like broken... take human hand references'): a real hand from a skin-modifier skeleton (wrist,
    palm, four 3-joint fingers of human proportions, an opposable thumb), smoothed by subsurf so it is ONE fused surface.
    Shape key 'curl' bends every finger joint toward the palm (grip); set_curl() keys it. Fingers +x, palm up (+z), thumb -y."""
    import bmesh as _bm
    V_ = Vector
    def chain(base, lens, angs):
        pts = [V_(base)]; A = 0.0
        for L, a in zip(lens, angs): A += a; pts.append(pts[-1] + V_((math.cos(A), 0.0, math.sin(A))) * L + V_((0.0, -base[1] * 0.11, 0.0)))
        return pts                                                       # v5 (aadi: 'fingers too separated'): tips converge
    FL = [(0.042, 0.026, 0.021), (0.046, 0.029, 0.023), (0.044, 0.028, 0.022), (0.035, 0.021, 0.019)]   # index..little
    def layout(c):
        P = [V_((-0.035, 0, -0.002)), V_((0.0, 0, 0.0))]; E = [(0, 1)]; R = [(0.023, 0.016), (0.03, 0.013)]
        for j in range(4):
            y = (1.5 - j) * 0.0172; kn = V_((0.074 - 0.006 * abs(j - 1.2), y, 0.003))
            angs = [math.radians(a) * (0.12 + 0.88 * c) for a in (62, 78, 50)]
            ch = chain(kn, FL[j], angs); i0 = len(P); P += ch; R += [(0.0112, 0.0092), (0.0102, 0.0086), (0.0092, 0.008), (0.0078, 0.007)]   # v5: fuller fingers, no gaps between them
            E += [(1, i0)] + [(i0 + k, i0 + k + 1) for k in range(3)]
        t0 = V_((0.012, -0.028, -0.002))                                     # thumb: from the heel of the palm, swings in over the palm
        T_open = [t0, V_((0.036, -0.05, 0.004)), V_((0.058, -0.064, 0.01)), V_((0.076, -0.07, 0.015))]
        T_grip = [t0, V_((0.036, -0.044, 0.018)), V_((0.054, -0.038, 0.038)), V_((0.066, -0.028, 0.052))]
        k_ = 0.12 + 0.88 * c; T = [a.lerp(b, k_) for a, b in zip(T_open, T_grip)]
        i0 = len(P); P += T; R += [(0.0135, 0.011), (0.0105, 0.009), (0.0088, 0.0078), (0.007, 0.0064)]
        E += [(1, i0)] + [(i0 + k, i0 + k + 1) for k in range(3)]
        return P, E, R
    P0, E, R = layout(relax); P1, _, _ = layout(1.0)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P0], E, []); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    sk = o.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True
    for i, r in enumerate(R):
        sv = me.skin_vertices[0].data[i]; sv.radius = r; sv.use_root = (i == 0)
    ss = o.modifiers.new('sub', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
    o.shape_key_add(name='Basis'); kb = o.shape_key_add(name='curl')
    for i, p in enumerate(P1): kb.data[i].co = p
    me.materials.append(mat); return o

def set_curl(o, v, f):
    """key the hand's grip: 0 = relaxed open hand, 1 = tight fist round something"""
    kb = o.data.shape_keys.key_blocks['curl']; kb.value = max(0.0, min(1.0, v)); kb.keyframe_insert('value', frame=f)

# ------------------------------------------------------------------------------------------------------------ the house
WALL_X = 3.3; DOOR_Y = (1.15, 2.05); DOOR_H = 2.05
def house():
    """front wall faces -x (the field). Door opening y 1.15..2.05. Returns dict(door pivot, objects)."""
    PL = toon('plaster', '#f3e4c6'); TR = toon('doortrim', '#8a5a3a'); RF = toon('roof', '#c8613f'); FL = toon('floorwood', '#c99a63')
    IN = toon('plasterin', '#f7ecd6'); DR = toon('doorleaf', '#a0683f'); ST = toon('doorstep', '#cfc3ad'); KN = toon('knob', '#e8c25a')
    x0, x1 = WALL_X, WALL_X + 0.12; y0, y1 = 0.45, 2.75; top = 2.5; X2 = 5.3
    objs = [_box('wall', x0, x1, y0, DOOR_Y[0], 0.0, top, PL), _box('wall', x0, x1, DOOR_Y[1], y1, 0.0, top, PL),
            _box('wall', x0, x1, DOOR_Y[0], DOOR_Y[1], DOOR_H, top, PL)]
    objs += [_box('wallin', x0, X2, y0 - 0.12, y0, 0.0, top, IN), _box('wallin', x0, X2, y1, y1 + 0.12, 0.0, top, IN),
             _box('wallin', X2, X2 + 0.12, y0 - 0.12, y1 + 0.12, 0.0, top, IN),
             _box('floor', x1, X2, y0, y1, -0.02, 0.006, FL, ink=0.0)]
    for k in range(1, 10):                                   # floor planks
        y = y0 + k * (y1 - y0) / 10; objs.append(_box('plank', x1, X2, y - 0.003, y + 0.003, 0.0, 0.0075, TR, ink=0.0))
    # door frame trim, a step, a little roof over the door, two windows (simple)
    objs += [_box('trim', x0 - 0.02, x0 + 0.005, DOOR_Y[0] - 0.07, DOOR_Y[0], 0.0, DOOR_H + 0.07, TR), _box('trim', x0 - 0.02, x0 + 0.005, DOOR_Y[1], DOOR_Y[1] + 0.07, 0.0, DOOR_H + 0.07, TR),
             _box('trim', x0 - 0.02, x0 + 0.005, DOOR_Y[0] - 0.07, DOOR_Y[1] + 0.07, DOOR_H, DOOR_H + 0.07, TR),
             _box('step', x0 - 0.3, x0, DOOR_Y[0] - 0.1, DOOR_Y[1] + 0.1, 0.0, 0.07, ST)]
    r = prim('cube', 'roof', (x0 - 0.1, (y0 + y1) / 2, top + 0.12), (0.3, (y1 - y0) / 2 + 0.2, 0.04), RF, rot=(0, math.radians(-18), 0)); outline(r, 0.006); r['kind'] = 'home'; objs.append(r)
    WI = toon('window', '#bfe3f5', emit=True)
    for wy in (0.7, 2.45):
        objs += [_box('window', x0 - 0.01, x0, wy - 0.18, wy + 0.18, 1.1, 1.6, WI, ink=0.0), _box('wtrim', x0 - 0.02, x0, wy - 0.2, wy + 0.2, 1.08, 1.1, TR),
                 _box('wtrim', x0 - 0.02, x0, wy - 0.2, wy + 0.2, 1.6, 1.62, TR), _box('wtrim', x0 - 0.02, x0, wy - 0.01, wy + 0.01, 1.1, 1.6, TR)]
    # the door: hinged at y = DOOR_Y[0], swings inward (into the room) by -100 deg
    piv = bpy.data.objects.new('doorpivot', None); bpy.context.scene.collection.objects.link(piv); piv.location = (x0 + 0.03, DOOR_Y[0], 0.0)
    leaf = prim('cube', 'doorleaf', (0.0, (DOOR_Y[1] - DOOR_Y[0]) / 2, (DOOR_H - 0.01) / 2), (0.022, (DOOR_Y[1] - DOOR_Y[0]) / 2 - 0.005, (DOOR_H - 0.01) / 2), DR)
    _bake(leaf); outline(leaf, 0.004); leaf.parent = piv; leaf['kind'] = 'home'
    for zz in (0.55, 1.45):
        p = prim('cube', 'doorpanel', (-0.024, (DOOR_Y[1] - DOOR_Y[0]) / 2, zz), (0.004, 0.3, 0.32), TR); p.parent = piv; p['kind'] = 'home'
    kn = prim('uv_sphere', 'doorknob', (-0.04, DOOR_Y[1] - DOOR_Y[0] - 0.09, 1.0), (0.025,) * 3, KN, segments=12, ring_count=8); kn.parent = piv; outline(kn, 0.002)
    kn2 = prim('uv_sphere', 'doorknob', (0.04, DOOR_Y[1] - DOOR_Y[0] - 0.09, 1.0), (0.025,) * 3, KN, segments=12, ring_count=8); kn2.parent = piv
    objs += [leaf, kn, kn2]
    return dict(pivot=piv, objs=objs)

def door(piv, f, open_deg):
    piv.rotation_euler = (0, 0, math.radians(-open_deg)); piv.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------------------------------------------------ cage
CAGE_C = V((3.74, 1.98)); TABLE_Z = 0.74; TRAY_H = 0.06; BAR_H = 0.1; CW, CD = 0.38, 0.28
def cage():
    """table + cage. Returns dict(floor_z, bowl xy, wheel pivot, bowl seeds list)."""
    TB = toon('tablewood', '#b07a4a'); TL = toon('tableleg', '#8a5a3a'); TRAY = toon('cagetray', '#7fc8c0'); BAR = toon('cagebar', '#e9eef2')
    BED = toon('bedding', '#f1dfb4'); cx, cy = CAGE_C
    objs = [_box('tabletop', cx - 0.3, cx + 0.3, cy - 0.24, cy + 0.24, TABLE_Z - 0.04, TABLE_Z, TB)]
    for sx in (-1, 1):
        for sy in (-1, 1): objs.append(_box('tableleg', cx + sx * 0.26 - 0.025, cx + sx * 0.26 + 0.025, cy + sy * 0.2 - 0.025, cy + sy * 0.2 + 0.025, 0.0, TABLE_Z - 0.04, TL))
    z0 = TABLE_Z; hx, hy = CW / 2, CD / 2
    objs += [_box('tray', cx - hx, cx + hx, cy - hy, cy + hy, z0, z0 + 0.008, TRAY, ink=0.002),
             _box('tray', cx - hx, cx + hx, cy - hy, cy - hy + 0.008, z0, z0 + TRAY_H, TRAY, ink=0.002), _box('tray', cx - hx, cx + hx, cy + hy - 0.008, cy + hy, z0, z0 + TRAY_H, TRAY, ink=0.002),
             _box('tray', cx - hx, cx - hx + 0.008, cy - hy, cy + hy, z0, z0 + TRAY_H, TRAY, ink=0.002), _box('tray', cx + hx - 0.008, cx + hx, cy - hy, cy + hy, z0, z0 + TRAY_H, TRAY, ink=0.002),
             _box('bedding', cx - hx + 0.008, cx + hx - 0.008, cy - hy + 0.008, cy + hy - 0.008, z0 + 0.008, z0 + 0.02, BED, ink=0.0)]
    zt = z0 + TRAY_H + BAR_H
    for (ax, ay, bx, by) in ((cx - hx, cy - hy, cx + hx, cy - hy), (cx - hx, cy + hy, cx + hx, cy + hy), (cx - hx, cy - hy, cx - hx, cy + hy), (cx + hx, cy - hy, cx + hx, cy + hy)):
        L = math.hypot(bx - ax, by - ay); n = int(L / 0.025)
        for k in range(n + 1):
            u = k / n; x, y = ax + (bx - ax) * u, ay + (by - ay) * u
            objs.append(_seg('cagebar', (x, y, z0 + TRAY_H - 0.004), (x, y, zt), 0.0016, BAR, vertices=6, ink=0.0006))
        objs.append(_seg('cagerail', (ax, ay, zt), (bx, by, zt), 0.003, BAR, vertices=8, ink=0.0008))
        objs.append(_seg('cagerail', (ax, ay, z0 + TRAY_H + 0.07), (bx, by, z0 + TRAY_H + 0.07), 0.002, BAR, vertices=8, ink=0.0006))
    # the blue food bowl (same bowl as the v1 hook) at the door side of the cage
    bm_ = toon('petbowl', '#3f8fe0'); bi_ = toon('petbowlin', '#2b6fc0'); fz = z0 + 0.02
    BX = V((cx - 0.12, cy - 0.01, fz))
    objs += [prim('cylinder', 'petbowl', (BX.x, BX.y, fz + 0.012), (0.045, 0.045, 0.012), bm_, vertices=40),
             prim('torus', 'petbowlrim', (BX.x, BX.y, fz + 0.024), (1, 1, 1), bm_, major_radius=0.045, minor_radius=0.006, major_segments=40, minor_segments=8),
             prim('cylinder', 'petbowlfill', (BX.x, BX.y, fz + 0.021), (0.04, 0.04, 0.004), bi_, vertices=32)]
    for o in objs[-3:-1]: outline(o, 0.0015)
    rnd = random.Random(3); smt = [toon('bseed' + c, c) for c in ('#e7c27a', '#d8a85a', '#efd9a0')]; seeds = []
    for i in range(60):
        a = rnd.uniform(0, 6.3); r = 0.036 * math.sqrt(rnd.random())
        o = prim('uv_sphere', 'bowlseed', (BX.x + r * math.cos(a), BX.y + r * math.sin(a), fz + 0.026 + 0.012 * (1 - r / 0.036)), (0.0045, 0.0028, 0.0028), smt[i % 3],
                 rot=(i, i * 0.7, i * 1.3), segments=8, ring_count=5); seeds.append(o)
    # her wheel (the treadmill): on a stand at the back of the cage, facing the door
    WH = toon('wheel', '#ff7aa8'); WS = toon('wheelstand', '#c84f7f'); wx, wy, wr = cx + 0.1, cy + 0.04, 0.085
    piv = bpy.data.objects.new('wheelpivot', None); bpy.context.scene.collection.objects.link(piv); piv.location = (wx, wy, fz + wr + 0.012)
    piv.rotation_euler = (0, 0, math.radians(90))
    parts = [prim('torus', 'wheelrim', (0, 0, 0), (1, 1, 1), WH, major_radius=wr, minor_radius=0.006, major_segments=48, minor_segments=8, rot=(math.radians(90), 0, 0))]
    parts.append(prim('torus', 'wheelrim', (0, 0.045, 0), (1, 1, 1), WH, major_radius=wr, minor_radius=0.004, major_segments=48, minor_segments=8, rot=(math.radians(90), 0, 0)))
    for k in range(12):
        a = 2 * math.pi * k / 12; parts.append(_seg('wheelrung', (wr * math.cos(a), 0.0, wr * math.sin(a)), (wr * math.cos(a), 0.045, wr * math.sin(a)), 0.0025, WH, vertices=6, ink=0.0006))
    for k in range(6):
        a = 2 * math.pi * k / 6; parts.append(_seg('wheelspoke', (0, 0.0, 0), (wr * math.cos(a), 0.0, wr * math.sin(a)), 0.003, WH, vertices=6, ink=0.0006))
    for o in parts:
        o.parent = piv
        if o.name.startswith('wheelrim'): outline(o, 0.0012)
    objs += parts
    objs.append(_seg('wheelstand', (wx, wy - 0.01, fz), (wx, wy - 0.01, fz + wr + 0.012), 0.005, WS, vertices=8, ink=0.0008))
    objs.append(_box('wheelbase', wx - 0.03, wx + 0.03, wy - 0.035, wy + 0.015, fz, fz + 0.006, WS, ink=0.0008))
    for o in objs: o['kind'] = 'home'
    return dict(floor_z=fz, bowl=BX, wheel=piv, seeds=seeds, objs=objs + seeds)

def spin_wheel(piv, f0, f1, turns):
    piv.rotation_euler = (0, 0, math.radians(90)); piv.keyframe_insert('rotation_euler', frame=f0)
    piv.rotation_euler = (2 * math.pi * turns, 0, math.radians(90)); piv.keyframe_insert('rotation_euler', frame=f1)
    for fc in piv.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ------------------------------------------------------------------------------------------------------------ the man
SHIRT, JEANS, SKIN, HAIR, SHOE = '#3aa7a0', '#3c5a8c', '#f0c39a', '#3a2a20', '#3b3b46'
UA, FA = 0.31, 0.29                              # upper arm, forearm (m)
class Man:
    """root (feet, facing local +x) -> spine pivot at the hips (pitch = bend forward, yaw = turn) -> chest/head.
    The right arm (3 objects: upper arm, forearm, hand + fingers) is placed in world space every frame by arm_to()."""
    def __init__(self, pos, heading):
        S, J, K, H, SH = toon('manshirt', SHIRT), toon('manjeans', JEANS), toon('manskin', SKIN), toon('manhair', HAIR), toon('manshoe', SHOE)
        W = toon('maneye', '#ffffff'); P = toon('manpupil', '#1b1414', emit=True); M = toon('manmouth', '#8a3b3b')
        sc = bpy.context.scene
        self.root = bpy.data.objects.new('man', None); sc.collection.objects.link(self.root); self.root.location = pos; self.root.rotation_euler = (0, 0, heading)
        self.spine = bpy.data.objects.new('man_spine', None); sc.collection.objects.link(self.spine); self.spine.parent = self.root; self.spine.location = (0, 0, 0.92)
        self.parts = []
        def part(kind, name, loc, scale, mat, parent, rot=(0, 0, 0), ink=0.005, **kw):
            o = prim(kind, name, loc, scale, mat, rot=rot, **kw); o.parent = parent
            if ink: outline(o, ink)
            self.parts.append(o); return o
        for s in (-1, 1):
            part('uv_sphere', 'man_shoe', (0.05, 0.1 * s, 0.045), (0.13, 0.055, 0.045), SH, self.root, segments=16, ring_count=8)
            part('cylinder', 'man_leg', (0.0, 0.1 * s, 0.48), (0.075, 0.075, 0.43), J, self.root, vertices=16)
        part('uv_sphere', 'man_hips', (0, 0, 0.0), (0.15, 0.2, 0.13), J, self.spine, segments=20, ring_count=10)
        part('uv_sphere', 'man_torso', (0, 0, 0.3), (0.16, 0.22, 0.33), S, self.spine, segments=24, ring_count=12)
        part('cylinder', 'man_neck', (0, 0, 0.62), (0.05, 0.05, 0.06), K, self.spine, vertices=12)
        part('uv_sphere', 'man_head', (0.01, 0, 0.79), (0.12, 0.11, 0.135), K, self.spine, segments=24, ring_count=12)
        part('uv_sphere', 'man_hair', (-0.025, 0, 0.85), (0.125, 0.118, 0.105), H, self.spine, segments=24, ring_count=12)
        part('uv_sphere', 'man_nose', (0.13, 0, 0.775), (0.022, 0.02, 0.026), K, self.spine, segments=12, ring_count=8, ink=0.002)
        part('cube', 'man_mouth', (0.12, 0, 0.72), (0.005, 0.03, 0.006), M, self.spine, ink=0.0)
        for s in (-1, 1):
            part('uv_sphere', 'man_eye', (0.11, 0.042 * s, 0.81), (0.014, 0.02, 0.022), W, self.spine, segments=12, ring_count=8, ink=0.0015)
            part('uv_sphere', 'man_pupil', (0.123, 0.042 * s, 0.81), (0.006, 0.009, 0.011), P, self.spine, segments=8, ring_count=6, ink=0.0)
            part('uv_sphere', 'man_ear', (0.0, 0.112 * s, 0.79), (0.02, 0.012, 0.03), K, self.spine, segments=10, ring_count=6, ink=0.002)
        # left arm: hangs, a little bent (static, local to the spine)
        for nm_, L_, pr_, m_, loc_, rot_ in (('man_larm', 0.32, [(0.0, 0.045), (0.55, 0.051), (1.0, 0.053)], S, (0.0, 0.25, 0.37), (0, 0, 0)),    # FIN: round limbs (z up = shoulder)
                                             ('man_lfore', 0.30, [(0.0, 0.025), (0.25, 0.032), (0.7, 0.043), (1.0, 0.039)], K, (0.05, 0.27, 0.1), (0, math.radians(-20), 0))):
            o_ = limb(nm_, L_, pr_, m_); o_.parent = self.spine; o_.location = loc_; o_.rotation_euler = rot_; outline(o_, 0.004); self.parts.append(o_)
        lh = hand_rig('man_lhand', K); set_curl(lh, 0.35, 1); lh.parent = self.spine; lh.location = (0.1, 0.27, -0.03); lh.rotation_euler = (math.pi / 2, math.radians(95), 0)
        outline(lh, 0.003); self.parts.append(lh)
        # right arm (world-placed every frame)
        self.ua = limb('man_rarm', UA, [(0.0, 0.053), (0.45, 0.051), (1.0, 0.045)], S); outline(self.ua, 0.004)       # FIN: round sleeve, tapers to the elbow
        self.fa = limb('man_rfore', FA, [(0.0, 0.039), (0.3, 0.043), (0.75, 0.032), (1.0, 0.025)], K); outline(self.fa, 0.0035)   # FIN: forearm swell, slim wrist into the hand
        self.hand = bpy.data.objects.new('man_rhand', None); sc.collection.objects.link(self.hand)
        # v3 (aadi: "the human's hands are not realistic... make sure the fingers are attached to the hand"): ONE smooth hand mesh
        # (metaball palm + wrist + four jointed fingers + thumb fused together), cupped a little so she can sit in it
        hm = hand_rig('man_hand', K); self.hmesh = hm
        hm.parent = self.hand; outline(hm, 0.003)
        # v4 note 12: his head turns to look at what his hand is doing (head, hair, face parts on a neck pivot)
        self.headp = bpy.data.objects.new('man_headpiv', None); sc.collection.objects.link(self.headp); self.headp.parent = self.spine
        self.headp.location = (0, 0, 0.64)
        for o in self.parts:
            if o.name.split('.')[0] in ('man_head', 'man_hair', 'man_nose', 'man_mouth', 'man_eye', 'man_pupil', 'man_ear'):
                o.parent = self.headp; o.location = V(o.location) - V((0, 0, 0.64))
        for o in (self.ua, self.fa): o.rotation_mode = 'QUATERNION'
        self.hand.rotation_mode = 'QUATERNION'
        self.all = [self.root, self.spine, self.ua, self.fa, self.hand] + self.parts + list(self.hand.children)
        self.pos = V(pos); self.heading = heading

    def spine_matrix(self, pitch, yaw):
        return (Matrix.Translation(self.pos) @ Euler((0, 0, self.heading)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, 0.92))
                @ Euler((0, pitch, yaw)).to_matrix().to_4x4())
    def shoulder(self, pitch, yaw): return self.spine_matrix(pitch, yaw) @ V((0.0, -0.24, 0.52))

    def key(self, f, pitch, yaw, hand, palm_dir=None, tilt=0.0):
        """pose for frame f: spine (radians) + right hand world position. palm_dir: horizontal direction the fingers point.
        tilt: hand roll about the finger axis (pouring)."""
        self.spine.rotation_euler = (0, pitch, yaw); self.spine.keyframe_insert('rotation_euler', frame=f)
        S = self.shoulder(pitch, yaw); H = V(hand); d = H - S; L = d.length
        L2 = max(0.12, min(UA + FA - 0.004, L)); H = S + d.normalized() * L2; dn = d.normalized()
        ca = (UA * UA + L2 * L2 - FA * FA) / (2 * UA * L2); ca = max(-1.0, min(1.0, ca)); sa = math.sqrt(1 - ca * ca)
        R = self.spine_matrix(pitch, yaw).to_3x3(); pole = R @ V((-0.4, -0.6, -1.0))      # elbow down, back and out
        perp = (pole - dn * pole.dot(dn)); perp = perp.normalized() if perp.length > 1e-6 else V((0, 0, -1))
        E = S + dn * (UA * ca) + perp * (UA * sa)
        for o, p, q in ((self.ua, S, E), (self.fa, E, H)):
            o.location = (p + q) / 2; o.rotation_quaternion = (q - p).to_track_quat('Z', 'Y')
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        u = (H - E); u.z = 0.0
        if palm_dir is not None: u = V((math.cos(palm_dir), math.sin(palm_dir), 0.0))
        u = u.normalized() if u.length > 1e-6 else V((1, 0, 0))
        q = Quaternion(V((0, 0, 1)), math.atan2(u.y, u.x)) @ Quaternion(V((1, 0, 0)), tilt)
        # v4 (aadi: hand 'like broken'): the hand continues the forearm (wrist bends only part of the way to level), not a flat
        # paddle snapped horizontal at the end of a sloping forearm
        fd = (H - E).normalized(); pit_ = math.asin(max(-1.0, min(1.0, fd.z))) * 0.45
        q = Quaternion(V((0, 0, 1)), math.atan2(u.y, u.x)) @ Quaternion(V((0, 1, 0)), -pit_) @ Quaternion(V((1, 0, 0)), tilt)
        self.hand.location = H; self.hand.rotation_quaternion = q
        self.hand.keyframe_insert('location', frame=f); self.hand.keyframe_insert('rotation_quaternion', frame=f)
        Ms = self.spine_matrix(pitch, yaw); lp = Ms.inverted() @ H - V((0, 0, 0.75))
        hy = max(-1.0, min(1.0, math.atan2(lp.y, max(lp.x, 0.05)))) * 0.7
        hp = max(-0.25, min(0.75, math.atan2(-lp.z, math.hypot(lp.x, lp.y)))) * 0.75
        self.headp.rotation_euler = (0, hp, hy); self.headp.keyframe_insert('rotation_euler', frame=f)
        return H, u

def smooth_path(keys, t):
    """keys: [(t, value tuple)] -> smoothstep between neighbours"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            k = (t - a) / max(b - a, 1e-6); k = k * k * (3 - 2 * k)
            return tuple(x + (y - x) * k for x, y in zip(va, vb))
    return keys[-1][1]

# ------------------------------------------------------------------------------------------------------------ the crow
def crow(post_xy, face_deg, post_h=0.82, tree_xy=None):
    """v3 (aadi: "the crow should be on a tree, not on a random pole"): a small wild olive / almond tree with a low bare branch
    reaching out over her field; the crow perches near the branch tip at post_xy, height post_h. Returns dict(root, head pivot,
    wings, objs, post=tree parts that stay)."""
    WD = toon('treebark', '#7a5f48'); BK = toon('crowblack', '#23232d'); BL = toon('crowsheen', '#34364a'); BE = toon('crowbeak', '#3c3c44')
    EY = toon('croweye', '#f2f2f2'); PU = toon('crowpupil', '#0d0d10', emit=True); LG = toon('crowleg', '#45454d')
    x, y = post_xy; tx, ty = tree_xy or (x - 0.55, y + 0.35)
    rnd = random.Random(12); post = []
    def limb(p, q, r0, r1, ink=0.004):
        p, q = V(p), V(q); d = q - p
        import bmesh
        me = bpy.data.meshes.new('treelimb'); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=r0, radius2=r1, depth=d.length)
        bm.to_mesh(me); bm.free(); me.materials.append(WD)
        for p_ in me.polygons: p_.use_smooth = True
        o = bpy.data.objects.new('treelimb', me); bpy.context.scene.collection.objects.link(o); o.location = (p + q) / 2
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); outline(o, ink); o['kind'] = 'set'; post.append(o); return o
    base = V((tx, ty, 0.0)); top = V((tx + 0.05, ty - 0.02, 1.55))
    limb(base + V((0, 0, -0.05)), base + V((0.02, 0, 0.75)), 0.085, 0.07); limb(base + V((0.02, 0, 0.75)), top, 0.07, 0.035)
    for k in range(4):                                           # root flare
        a = k * 1.57 + 0.4; limb(base + V((0, 0, 0.12)), base + V((math.cos(a) * 0.16, math.sin(a) * 0.16, -0.01)), 0.035, 0.012, ink=0.003)
    # the perch branch: out of the trunk at ~1 m, dipping a little, over her field
    j = base + V((0.02, 0, post_h + 0.12)); tip = V((x, y, post_h - 0.012)); mid = j.lerp(tip, 0.55) + V((0, 0, 0.03))
    limb(j, mid, 0.035, 0.022); limb(mid, tip + (tip - mid).normalized() * 0.18, 0.022, 0.008)
    limb(mid, mid + V((0.1, -0.15, 0.25)), 0.014, 0.005, ink=0.002)
    for k in range(5):                                           # upper branches
        a = k * 1.25 + 0.3; p0 = base + V((0.03, 0, 1.0 + 0.12 * k)); limb(p0, p0 + V((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.35)), 0.03, 0.008, ink=0.003)
    LF = [toon('olivefol%d' % k, c) for k, c in enumerate(('#7f9a52', '#8fa862', '#6f8a48'))]
    for k in range(16):                                          # crown of foliage clumps (above the crow, never in front of her)
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.0, 0.55)
        c = (tx + math.cos(a) * rr, ty + math.sin(a) * rr, rnd.uniform(1.45, 2.05)); sz = rnd.uniform(0.22, 0.34)
        o = prim('ico_sphere', 'treeleaf', c, (sz, sz, sz * 0.75), LF[k % 3], subdivisions=2); outline(o, 0.006); o['kind'] = 'set'; post.append(o)
    cap = post[0]
    sc = bpy.context.scene
    root = bpy.data.objects.new('crow', None); sc.collection.objects.link(root); root.location = (x, y, post_h + 0.004); root.rotation_euler = (0, 0, math.radians(face_deg))
    objs = list(post)
    def part(kind, name, loc, scale, mat, parent, rot=(0, 0, 0), ink=0.0025, **kw):
        o = prim(kind, name, loc, scale, mat, rot=rot, **kw); o.parent = parent
        if ink: outline(o, ink)
        objs.append(o); return o
    part('uv_sphere', 'crow_body', (0.0, 0, 0.11), (0.12, 0.07, 0.075), BK, root, rot=(0, math.radians(-25), 0), segments=20, ring_count=10)
    part('cube', 'crow_tail', (-0.15, 0, 0.06), (0.08, 0.04, 0.008), BK, root, rot=(0, math.radians(-30), 0))
    for s in (-1, 1):
        part('cylinder', 'crow_leg', (0.0, 0.025 * s, 0.03), (0.005, 0.005, 0.03), LG, root, vertices=6, ink=0.001)
        part('uv_sphere', 'crow_foot', (0.02, 0.025 * s, 0.002), (0.025, 0.012, 0.004), LG, root, segments=8, ring_count=4, ink=0.001)
    wings = []
    for s in (-1, 1):
        wp = bpy.data.objects.new('crow_wingpivot', None); sc.collection.objects.link(wp); wp.parent = root; wp.location = (0.03, 0.055 * s, 0.15)
        w = part('uv_sphere', 'crow_wing', (-0.07, 0.01 * s, -0.01), (0.12, 0.022, 0.055), BL, wp, rot=(0, math.radians(-25), 0), segments=16, ring_count=8)
        wings.append(wp); objs.append(wp)
    hp = bpy.data.objects.new('crow_headpivot', None); sc.collection.objects.link(hp); hp.parent = root; hp.location = (0.09, 0, 0.17); objs.append(hp)
    part('uv_sphere', 'crow_head', (0.03, 0, 0.03), (0.05, 0.045, 0.048), BK, hp, segments=16, ring_count=8)
    part('cone', 'crow_beak', (0.1, 0, 0.022), (0.016, 0.014, 0.04), BE, hp, rot=(0, math.radians(95), 0), vertices=10)
    for s in (-1, 1):
        part('uv_sphere', 'crow_eye', (0.058, 0.032 * s, 0.045), (0.011, 0.007, 0.011), EY, hp, segments=10, ring_count=6, ink=0.0008)
        part('uv_sphere', 'crow_pupil', (0.064, 0.036 * s, 0.045), (0.006, 0.004, 0.006), PU, hp, segments=8, ring_count=4, ink=0.0)
    objs.append(root)
    return dict(root=root, head=hp, wings=wings, objs=objs, post=post)
