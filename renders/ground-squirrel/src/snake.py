"""Northern Pacific rattlesnake built on the animalanimator Black Mamba rig (CC BY): stout body, short tail
ending in a rattle, wide triangular viper head, blotch pattern with pale borders, banded tail, slit-pupil eyes,
heat pits. Real clips: 01_Idle 02_Strike 03_Move_Fast 04_Move_Slow 06_Coiled_Rest."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
import toon2
import os as _os
ASSETS = _os.environ.get('GS_ASSETS', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'assets'))
GLB = _os.path.join(ASSETS, 'black_mamba_animalanimator.glb')
CUT = 'tail_08_22'          # the rattle sits on this bone; everything after it collapses into the rattle
C = dict(base=(0.56, 0.49, 0.40), blot=(0.30, 0.19, 0.11), rim=(0.88, 0.82, 0.68), side=(0.38, 0.28, 0.19),
         belly=(0.90, 0.84, 0.70), band=(0.16, 0.14, 0.12), band2=(0.58, 0.55, 0.50), head=(0.52, 0.42, 0.31),
         stripe=(0.24, 0.16, 0.10), lip=(0.90, 0.85, 0.72), rattle=(0.80, 0.74, 0.64), rattle2=(0.60, 0.53, 0.44))
C = {k: tuple(c ** 2.2 for c in v) for k, v in C.items()}   # palette is written in display (sRGB) values
TOON = dict(shadow_tint=(0.58, 0.47, 0.5), mid=0.9, light=1.12, cuts=(0.3, 0.62), sat=1.1, val=1.0, hue=0.5)

def _sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def load(name='sn', col=None, clip='04_Move_Slow', offset=0):
    before = set(bpy.data.objects); im_before = set(bpy.data.images); me_before = set(bpy.data.meshes)
    bpy.ops.import_scene.gltf(filepath=GLB)
    for im in [i for i in bpy.data.images if i not in im_before]: bpy.data.images.remove(im)
    new = [o for o in bpy.data.objects if o not in before]
    col = col or bpy.context.scene.collection
    for o in list(new):
        if o.name.startswith('Icosphere'): bpy.data.objects.remove(o, do_unlink=True); new.remove(o); continue
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    arm = [o for o in new if o.type == 'ARMATURE'][0]; arm.name = name + '_arm'
    root = arm
    while root.parent: root = root.parent
    root.name = name + '_root'
    meshes = [o for o in new if o.type == 'MESH']
    head = [o for o in meshes if o.data.materials and 'Head' in o.data.materials[0].name][0]; head.name = name + '_head'
    body = [o for o in meshes if o.data.materials and 'Body' in o.data.materials[0].name][0]; body.name = name + '_body'
    tongue = [o for o in meshes if o not in (head, body)][0]; tongue.name = name + '_tongue'
    sn = dict(name=name, arm=arm, root=root, head=head, body=body, tongue=tongue, col=col)
    arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
    _chain(sn); _shape_body(sn); _shape_head(sn); _eyes(sn); _rattle(sn); _materials(sn)
    arm.data.pose_position = 'POSE'
    for m in [m for m in bpy.data.meshes if m not in me_before and m.users == 0]: bpy.data.meshes.remove(m)
    _strip_cut_scale(sn)
    play(sn, clip, offset=offset)
    head = sn['head']
    for o in (head,):
        sm_ = o.modifiers.new('sub', 'SUBSURF'); sm_.levels = 1; sm_.render_levels = 1
        for p in o.data.polygons: p.use_smooth = True
    return sn

def _chain(sn):
    arm = sn['arm']; b = arm.pose.bones['spine_01_102']; ch = []
    while b:
        ch.append(b.name); kids = [c for c in b.children if c.name.startswith(('spine', 'tail'))]; b = kids[0] if kids else None
    pts = [arm.matrix_world @ arm.pose.bones[ch[0]].head] + [arm.matrix_world @ arm.pose.bones[n].tail for n in ch]
    # head tip in front of spine_01
    h = arm.pose.bones['head_101']; hd = (arm.matrix_world @ h.tail - arm.matrix_world @ h.head).normalized()
    acc = [0.0]
    for i in range(1, len(pts)): acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    sn['chain'] = ch; sn['pts'] = pts; sn['acc'] = acc; sn['cut_s'] = acc[ch.index(CUT) + 1]

def _near(sn, p):
    pts, acc = sn['pts'], sn['acc']; best = None
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)); q = a + ab * t
        d = (p - q).length
        if best is None or d < best[0]: best = (d, q, acc[i] + t * (acc[i + 1] - acc[i]), ab.normalized())
    return best

def _target_k(s, S):
    """thickness multiplier along the body (s in rest units, S = cut length): stout middle, thin neck, short tail"""
    u = s / S
    k = 0.8 + 1.6 * _sm(0.02, 0.2, u)               # thin neck -> stout body (real girth ~4-5 cm at 0.9 m)
    k *= 1 - 0.22 * _sm(0.55, 0.85, u)              # taper in the back third
    return k

def _shape_body(sn, R0=0.0177, rings_per_bone=2, RG=28):
    """clean procedural body skin (the mamba body is 423 separate scale plates that ink as scribbles): a tube
    along the rest spine chain up to the rattle bone, flat belly, stout middle, skinned to the real bones"""
    arm = sn['arm']; ch = sn['chain']; pts = sn['pts']; acc = sn['acc']; S = sn['cut_s']
    nb = ch.index(CUT) + 1
    bm = bmesh.new(); rings = []; info = []
    up0 = Vector((0, 0, 1))
    def rad(s):
        u = s / S; r = R0 * _target_k(s, S)
        r *= 1 - 0.62 * _sm(0.80, 0.94, u)        # short tail: under half the body width before the rattle
        return r
    for b in range(nb):
        a, c = pts[b], pts[b + 1]; d = (c - a).normalized()
        for k in range(rings_per_bone):
            t = k / rings_per_bone; p = a + (c - a) * t; s = acc[b] + (acc[b + 1] - acc[b]) * t
            side = d.cross(up0).normalized(); up = side.cross(d).normalized(); r = rad(s)
            ring = []
            for q in range(RG):
                ang = q / RG * 2 * math.pi; ca, sa = math.cos(ang), math.sin(ang)
                zz = sa * (1.0 if sa > 0 else 0.72); yy = ca * 1.08
                v = bm.verts.new(p + (up * zz + side * yy) * r); ring.append(v)
                info.append((b, t, s / S, math.atan2(yy, zz)))
            rings.append(ring)
    # last ring at the end of the cut bone
    a, c = pts[nb - 1], pts[nb]; d = (c - a).normalized(); side = d.cross(up0).normalized(); up = side.cross(d).normalized(); r = rad(acc[nb])
    ring = []
    for q in range(RG):
        ang = q / RG * 2 * math.pi; ca, sa = math.cos(ang), math.sin(ang); zz = sa * (1.0 if sa > 0 else 0.72); yy = ca * 1.08
        ring.append(bm.verts.new(c + (up * zz + side * yy) * r)); info.append((nb - 1, 1.0, 1.0, math.atan2(yy, zz)))
    rings.append(ring)
    for A, B in zip(rings[:-1], rings[1:]):
        for q in range(RG): bm.faces.new((A[q], A[(q + 1) % RG], B[(q + 1) % RG], B[q]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(sn['name'] + '_skin'); bm.to_mesh(me); bm.free()
    for pp in me.polygons: pp.use_smooth = True
    ob = bpy.data.objects.new(sn['name'] + '_skin', me); sn['col'].objects.link(ob); ob.parent = arm
    groups = {}
    def g(n):
        if n not in groups: groups[n] = ob.vertex_groups.new(name=n)
        return groups[n]
    for vi, (b, t, su, th) in enumerate(info):
        w_prev = max(0.0, 0.5 - t); w_next = max(0.0, t - 0.5); w = 1 - w_prev - w_next
        g(ch[b]).add([vi], w, 'REPLACE')
        if w_prev > 0 and b > 0: g(ch[b - 1]).add([vi], w_prev, 'REPLACE')
        elif w_prev > 0: g(ch[b]).add([vi], w + w_prev, 'REPLACE')
        if w_next > 0 and b + 1 < len(ch): g(ch[b + 1]).add([vi], w_next, 'REPLACE')
    sv = me.attributes.new('s_u', 'FLOAT', 'POINT')
    for vi, inf in enumerate(info): sv.data[vi].value = inf[2]
    th = me.attributes.new('theta', 'FLOAT', 'POINT')
    for vi, inf in enumerate(info): th.data[vi].value = inf[3]
    m = ob.modifiers.new('arm', 'ARMATURE'); m.object = arm
    bpy.data.objects.remove(sn['body'], do_unlink=True); sn['body'] = ob
    sn['rn_body'] = rad

def _shape_head(sn):
    """clean procedural viper head (the mamba head is 2,300 separate scale plates that ink badly): wide jaw
    corners, narrow neck, flat top with brow ridges, rounded snout; upper part on head_101, lower jaw on jaw_95"""
    arm = sn['arm']; hb = arm.pose.bones['head_101']; o = arm.matrix_world @ hb.head
    old = sn['head']; xs = [(v.co - o).x for v in old.data.vertices]; x0, x1 = min(xs), max(xs)
    x0 = x0 * 0.55; x1 = x1 * 0.85
    rn = 0.0177 * 1.15                       # head scale stays fixed; the neck behind it is thinner (0.8)
    sn['head_x'] = (x0, x1); sn['head_o'] = o; sn['rn'] = rn
    def W(u): return rn * (0.70 + 2.35 * _sm(0.04, 0.26, u) - 2.62 * _sm(0.27, 1.0, u) ** 0.8)   # wide jaw corners, straight taper to a pointed snout   # broad jaw corners, narrow neck
    def T(u): return rn * (0.74 + 0.08 * _sm(0.04, 0.3, u) - 0.26 * _sm(0.35, 1.0, u))   # flat top
    def B(u): return rn * (0.74 + 0.1 * _sm(0.04, 0.3, u) - 0.34 * _sm(0.3, 1.0, u))
    sn['W'], sn['T'], sn['B'] = W, T, B
    N = 40; R = 32; bm = bmesh.new(); rings = []; info = []
    for j_ in range(N + 1):
        u = j_ / N; x = x0 + (x1 - x0) * u
        tipk = math.sqrt(max(0.0, 1 - _sm(0.94, 1.0, u) ** 2 * 0.985))
        ring = []
        for k_ in range(R):
            a = k_ / R * 2 * math.pi; ca, sa = math.cos(a), math.sin(a)
            e = 2.0 / 3.2
            yy = math.copysign(abs(ca) ** e, ca) * W(u) * tipk
            zz = math.copysign(abs(sa) ** e, sa) * (T(u) if sa > 0 else B(u)) * tipk
            if sa > 0: zz += 0.22 * rn * _sm(0.45, 0.62, u) * (1 - _sm(0.66, 0.85, u)) * _sm(0.4, 0.8, abs(ca))   # brow ridge
            ring.append(bm.verts.new((o.x + x, o.y + yy, o.z + zz))); info.append((u, zz, yy, sa))
        rings.append(ring)
    for a_, b_ in zip(rings[:-1], rings[1:]):
        for k_ in range(R): bm.faces.new((a_[k_], a_[(k_ + 1) % R], b_[(k_ + 1) % R], b_[k_]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(sn['name'] + '_viperhead'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(sn['name'] + '_viperhead', me); sn['col'].objects.link(ob); ob.parent = arm
    gh = ob.vertex_groups.new(name='head_101'); gj = ob.vertex_groups.new(name='jaw_95')
    mouth = -0.2 * rn
    for i_, (u, zz, yy, sa) in enumerate(info):
        jw = _sm(mouth + 0.06 * rn, mouth - 0.06 * rn, zz) * _sm(0.2, 0.35, u)
        if jw > 0: gj.add([i_], jw, 'REPLACE')
        gh.add([i_], 1 - jw, 'REPLACE')
    Lh = (x1 - x0); A = Vector((0.58 * Lh, 0.28 * rn)); Bq = Vector((0.1 * Lh, -0.55 * rn))
    def segd(P):
        ab = Bq - A; t = max(0, min(1, (P - A).dot(ab) / ab.length_squared)); return (P - (A + ab * t)).length
    ms = me.attributes.new('m_stripe', 'FLOAT', 'POINT')
    for i_, (u, zz, yy, sa) in enumerate(info):
        side_ok = abs(yy) > 0.45 * rn
        ms.data[i_].value = (1 - segd(Vector((u * Lh, zz))) / (0.42 * rn)) if side_ok else -1
    for j2, nm in enumerate(('hx', 'hz', 'hy')):
        at = me.attributes.new(nm, 'FLOAT', 'POINT')
        for i_, inf in enumerate(info): at.data[i_].value = (inf[0], inf[1], inf[2])[j2]
    m = ob.modifiers.new('arm', 'ARMATURE'); m.object = arm
    bpy.data.objects.remove(old, do_unlink=True)
    sn['head'] = ob; sn['mouth_z'] = mouth

def _eyes(sn):
    """golden iris + vertical slit pupil + catch light, and a heat pit, on each side (parented to the head bone)"""
    arm = sn['arm']; o = sn['head_o']; x0, x1 = sn['head_x']; rn = sn['rn']
    ue = 0.6; xe = x0 + (x1 - x0) * ue
    p1 = Vector((o.x + xe, o.y + sn['W'](ue) * 0.93, o.z + sn['T'](ue) * 0.45))
    sn['eyes'] = []
    mi = bpy.data.materials.new(sn['name'] + '_iris'); mi.use_nodes = True; N = mi.node_tree.nodes; L = mi.node_tree.links
    for n in list(N): N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5; L.new(sep.outputs['X'], sub.inputs[0])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sub.outputs[0], ab.inputs[0])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.09; L.new(ab.outputs[0], lt.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.62, 0.42, 0.08, 1); mx.inputs[7].default_value = (0.01, 0.01, 0.01, 1)
    L.new(lt.outputs[0], mx.inputs[0]); e = N.new('ShaderNodeEmission'); L.new(mx.outputs[2], e.inputs[0]); out = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], out.inputs[0])
    msh = bpy.data.materials.new(sn['name'] + '_shine'); msh.use_nodes = True; N2 = msh.node_tree.nodes
    for n in list(N2): N2.remove(n)
    e2 = N2.new('ShaderNodeEmission'); e2.inputs[0].default_value = (1, 1, 1, 1); o2 = N2.new('ShaderNodeOutputMaterial'); msh.node_tree.links.new(e2.outputs[0], o2.inputs[0])
    mpit = bpy.data.materials.new(sn['name'] + '_pit'); mpit.use_nodes = True; N3 = mpit.node_tree.nodes
    for n in list(N3): N3.remove(n)
    e3 = N3.new('ShaderNodeEmission'); e3.inputs[0].default_value = (0.02, 0.012, 0.008, 1); o3 = N3.new('ShaderNodeOutputMaterial'); mpit.node_tree.links.new(e3.outputs[0], o3.inputs[0])
    for side in (1, -1):
        p = p1.copy(); p.y = o.y + (p1.y - o.y) * side
        r = rn * 0.4
        c = p - Vector((0, side * r * 0.55, 0))
        def sphere(nm, rad, loc, mat, sq=(1, 1, 1), rot=None):
            me = bpy.data.meshes.new(nm); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=rad); bm.to_mesh(me); bm.free()
            for pp in me.polygons: pp.use_smooth = True
            me.materials.append(mat); ob = bpy.data.objects.new(nm, me); sn['col'].objects.link(ob)
            ob.scale = sq; ob.location = loc
            if rot: ob.rotation_euler = rot
            bpy.context.view_layer.update(); mwv = ob.matrix_world.copy()
            ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = 'head_101'; bpy.context.view_layer.update(); ob.matrix_world = mwv
            sn['eyes'].append(ob); return ob
        # iris: slit runs vertically -> object X across must be the forward axis; rotate so local X = world X
        sphere(sn['name'] + '_eye', r, c, mi, (1, 1, 1))
        sphere(sn['name'] + '_eyeshine', r * 0.22, c + Vector((r * 0.35, side * r * 0.8, r * 0.45)), msh)
        # heat pit: between eye and nostril, a little lower
        up_ = 0.78; xp = x0 + (x1 - x0) * up_
        sphere(sn['name'] + '_pit', r * 0.62, Vector((o.x + xp, o.y + side * sn['W'](up_) * 0.95, o.z - rn * 0.05)), mpit, (1.25, 0.55, 0.9))
        un = 0.96; xn = x0 + (x1 - x0) * un
        sphere(sn['name'] + '_nostril', r * 0.11, Vector((o.x + xn, o.y + side * sn['W'](un) * 0.55, o.z + sn['T'](un) * 0.55)), mpit)
        # dark brow scale above the eye (rattlers look 'angry' from the supraocular scale)
        # v5d (aadi: scarier predator): heavy dark brow plate tilted down at the front = a mean glare
        sphere(sn['name'] + '_brow', r * 1.0, c + Vector((r * 0.15, -side * r * 0.05, r * 0.72)), mpit, (1.6, 0.75, 0.32), rot=(0.0, 0.32, 0.0))
    mi.node_tree.nodes['Mix'].inputs[6].default_value = (0.9, 0.36, 0.03, 1)      # v5d: hot amber-orange iris
    # v5d: two long white fangs on the upper jaw, shown only while the jaw is open (dio_film adds them to DEB_ON)
    mf = bpy.data.materials.new(sn['name'] + '_fang'); mf.use_nodes = True; Nf = mf.node_tree.nodes
    for n in list(Nf): Nf.remove(n)
    ef = Nf.new('ShaderNodeEmission'); ef.inputs[0].default_value = (0.97, 0.95, 0.9, 1); of = Nf.new('ShaderNodeOutputMaterial'); mf.node_tree.links.new(ef.outputs[0], of.inputs[0])
    sn['fangs'] = []; uf = 0.86; xf = x0 + (x1 - x0) * uf
    for side in (1, -1):
        me = bpy.data.meshes.new(sn['name'] + '_fang'); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=rn * 0.075, radius2=0.0, depth=rn * 0.55); bm.to_mesh(me); bm.free()
        me.materials.append(mf); ob = bpy.data.objects.new(sn['name'] + '_fang', me); sn['col'].objects.link(ob)
        ob.location = Vector((o.x + xf, o.y + side * sn['W'](uf) * 0.45, o.z + sn['mouth_z'] - rn * 0.22)); ob.rotation_euler = (0.0, -0.35, 0.0)
        bpy.context.view_layer.update(); mwv = ob.matrix_world.copy()
        ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = 'head_101'; bpy.context.view_layer.update(); ob.matrix_world = mwv
        sn['fangs'].append(ob)
    return

def _rattle(sn, n=8):
    arm = sn['arm']; b = arm.pose.bones[CUT]
    h = arm.matrix_world @ b.head; t = arm.matrix_world @ b.tail; d = (t - h).normalized()
    m = bpy.data.materials.new(sn['name'] + '_rattle'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'seg'
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(at.outputs['Fac'], fr.inputs[0])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.22; L.new(fr.outputs[0], lt.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*C['rattle'], 1); mx.inputs[7].default_value = (*C['rattle2'], 1)
    L.new(lt.outputs[0], mx.inputs[0]); pr = N.new('ShaderNodeBsdfPrincipled'); L.new(mx.outputs[2], pr.inputs['Base Color']); out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    toon2.toonify(m, **TOON)
    # tail radius at the cut (after thickening)
    R0 = sn['rn_body'](sn['cut_s']) * 1.05
    bm = bmesh.new(); segs = []; L0 = R0 * 1.25; Rg = 16; ring_all = []
    seg_attr = []
    for i in range(n):
        sc = 1.0 - 0.025 * i
        for j in range(9):
            u = j / 8; x = (i * 0.78 + u) * L0
            prof = (0.62 + 0.38 * math.sin(u * math.pi)) * sc * R0 * 1.4
            ring = []
            for k in range(Rg):
                a = k / Rg * 2 * math.pi; ring.append(bm.verts.new((x, math.cos(a) * prof * 0.72, math.sin(a) * prof)))
                seg_attr.append(i + u)
            ring_all.append(ring)
    for a_, b_ in zip(ring_all[:-1], ring_all[1:]):
        for k in range(Rg): bm.faces.new((a_[k], a_[(k + 1) % Rg], b_[(k + 1) % Rg], b_[k]))
    bm.faces.new(list(reversed(ring_all[0]))); bm.faces.new(ring_all[-1])
    me = bpy.data.meshes.new(sn['name'] + '_rattle'); bm.to_mesh(me); bm.free()
    a = me.attributes.new('seg', 'FLOAT', 'POINT')
    for i, v in enumerate(seg_attr): a.data[i].value = v
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new(sn['name'] + '_rattle', me); sn['col'].objects.link(ob)
    # orient local +x along the bone direction, start just before the cut bone's tail
    rot = Vector((1, 0, 0)).rotation_difference(d).to_matrix().to_4x4()
    ob.matrix_world = Matrix.Translation(t - d * L0 * 0.6) @ rot
    bpy.context.view_layer.update(); mwv = ob.matrix_world.copy()
    ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = CUT; bpy.context.view_layer.update(); ob.matrix_world = mwv
    sm_ = ob.modifiers.new('sub', 'SUBSURF'); sm_.levels = 1; sm_.render_levels = 1
    sn['rattle'] = ob

def _strip_cut_scale(sn):
    """collapse the mamba's long whip tail past the rattle bone: drop scale keys on those bones, scale to ~0"""
    ch = sn['chain']; i = ch.index(CUT) + 1; first = ch[i]
    for a in bpy.data.actions:
        for f in list(a.fcurves):
            if f.data_path == 'pose.bones["%s"].scale' % first: a.fcurves.remove(f)
    pb = sn['arm'].pose.bones[first]; pb.scale = (0.02, 0.02, 0.02)

def _body_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    def rgb(c):
        r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*c, 1); return r.outputs[0]
    def attr(nm):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = nm; return a.outputs['Fac']
    def M(op, a, b=None, v=None):
        x = N.new('ShaderNodeMath'); x.operation = op
        if isinstance(a, (int, float)): x.inputs[0].default_value = a
        else: L.new(a, x.inputs[0])
        if b is not None:
            if isinstance(b, (int, float)): x.inputs[1].default_value = b
            else: L.new(b, x.inputs[1])
        return x.outputs[0]
    def mix(fac, a, b):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(fac, x.inputs[0]); L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    s = attr('s_u'); th = attr('theta'); ath = M('ABSOLUTE', th)
    NB = 34.0                                    # dorsal blotches from neck to the tail bands
    u = M('SUBTRACT', M('FRACT', M('MULTIPLY', s, NB)), 0.5); au = M('ABSOLUTE', u)
    v = M('DIVIDE', ath, 1.05)                  # 0 on the spine, 1 at ~60 deg down the side
    e1 = M('ADD', M('POWER', M('MULTIPLY', au, 2.3), 2.0), M('POWER', M('MULTIPLY', v, 0.95), 2.0))
    e2 = M('ADD', M('MULTIPLY', au, 2.0), M('MULTIPLY', v, 0.8))
    d = M('ADD', M('MULTIPLY', M('SQRT', e1), 0.6), M('MULTIPLY', e2, 0.4))
    core = M('LESS_THAN', d, 0.62); rim = M('LESS_THAN', d, 0.78)
    # lateral spots, offset half a period
    u2 = M('SUBTRACT', M('FRACT', M('ADD', M('MULTIPLY', s, NB), 0.5)), 0.5); au2 = M('ABSOLUTE', u2)
    v2 = M('ABSOLUTE', M('DIVIDE', M('SUBTRACT', ath, 1.75), 0.32))
    sp = M('LESS_THAN', M('ADD', M('MULTIPLY', au2, au2), M('MULTIPLY', M('MULTIPLY', v2, v2), 0.06)), 0.045)
    belly = M('GREATER_THAN', ath, 2.25)
    tail = M('GREATER_THAN', s, 0.92)
    band = M('LESS_THAN', M('FRACT', M('MULTIPLY', s, 60.0)), 0.55)
    neck = M('LESS_THAN', s, 0.006)
    col = rgb(C['base'])
    col = mix(M('MULTIPLY', rim, M('SUBTRACT', 1, neck)), col, rgb(C['rim']))
    col = mix(M('MULTIPLY', core, M('SUBTRACT', 1, neck)), col, rgb(C['blot']))
    col = mix(sp, col, rgb(C['side']))
    col = mix(belly, col, rgb(C['belly']))
    col = mix(tail, col, mix(band, rgb(C['band2']), rgb(C['band'])))
    pr = N.new('ShaderNodeBsdfPrincipled'); L.new(col, pr.inputs['Base Color'])
    out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    return m

def _head_mat(name, rn=0.01):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    def rgb(c):
        r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*c, 1); return r.outputs[0]
    def attr(nm):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = nm; return a.outputs['Fac']
    def M(op, a, b=None):
        x = N.new('ShaderNodeMath'); x.operation = op
        if isinstance(a, (int, float)): x.inputs[0].default_value = a
        else: L.new(a, x.inputs[0])
        if b is not None:
            if isinstance(b, (int, float)): x.inputs[1].default_value = b
            else: L.new(b, x.inputs[1])
        return x.outputs[0]
    def mix(fac, a, b):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(fac, x.inputs[0]); L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    hx = attr('hx'); hz = attr('hz'); hy = M('ABSOLUTE', attr('hy'))
    # dark stripe from behind the eye down-back to the jaw corner: z ~ line through (hx .72, z .004) and (hx .15, z -.006)
    ms = attr('m_stripe')
    stripe = M('GREATER_THAN', ms, 0.45); rim = M('GREATER_THAN', ms, 0.0)
    lip = M('LESS_THAN', hz, -0.22 * rn)
    col = rgb(C['head'])
    col = mix(rim, col, rgb(C['lip']))
    col = mix(stripe, col, rgb(C['stripe']))
    col = mix(lip, col, rgb(C['lip']))
    pr = N.new('ShaderNodeBsdfPrincipled'); L.new(col, pr.inputs['Base Color'])
    out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    return m

def _materials(sn):
    bm_ = _body_mat(sn['name'] + '_skin'); hm = _head_mat(sn['name'] + '_headskin', sn['rn'])
    sn['body'].data.materials.clear(); sn['body'].data.materials.append(bm_)
    sn['head'].data.materials.clear(); sn['head'].data.materials.append(hm)
    toon2.toonify(bm_, **TOON); toon2.toonify(hm, **TOON)
    tm = bpy.data.materials.new(sn['name'] + '_tonguem'); tm.use_nodes = True
    tm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.02, 0.03, 1); toon2.toonify(tm, **TOON)
    sn['tongue'].data.materials.clear(); sn['tongue'].data.materials.append(tm)

def play(sn, clip, offset=0, speed=1.0):
    arm = sn['arm']; act = [a for a in bpy.data.actions if a.name.startswith(clip) and 'GLTF_created' in a.name][0]
    ad = arm.animation_data or arm.animation_data_create(); ad.action = None
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    tr = ad.nla_tracks.new(); st = tr.strips.new(clip, int(offset), act); st.scale = 1.0 / speed; st.extrapolation = 'HOLD'
    st.repeat = 4
    # shape-key actions of the meshes (if any) are not needed
    for o in (sn['head'], sn['body']):
        if o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
    return st

def objects(sn):
    return [sn['head'], sn['body'], sn['tongue'], sn['rattle']] + sn['eyes']

def place(sn, pos, heading, scale=0.43):
    """scale/turn/move the glTF root while keeping its Y-up -> Z-up base rotation"""
    from mathutils import Quaternion
    r = sn['root']
    if 'base_q' not in sn: r.rotation_mode = 'QUATERNION'; sn['base_q'] = r.rotation_quaternion.copy()
    r.rotation_quaternion = Quaternion((0, 0, 1), heading) @ sn['base_q']
    r.scale = (scale,) * 3; r.location = pos

def lift_rattle(sn, up=0.85):
    """stills/poses: point the rattle up out of the coil (rattlers hold it raised in the coil centre)"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    ob = sn['body'].evaluated_get(dg); me = ob.to_mesh(); su = me.attributes['s_u'].data; mw = ob.matrix_world
    tip = [mw @ v.co for v, a in zip(me.vertices, su) if a.value > 0.999]; pre = [mw @ v.co for v, a in zip(me.vertices, su) if 0.95 < a.value < 0.97]
    t = sum(tip, Vector()) / len(tip); d = (t - sum(pre, Vector()) / len(pre)).normalized(); ob.to_mesh_clear()
    pass
    dd = (d * (1 - up) + Vector((0, 0, 1)) * up).normalized()
    rot = Vector((1, 0, 0)).rotation_difference(dd).to_matrix().to_4x4()
    sc = sn['root'].scale[0]
    sn['rattle'].matrix_world = Matrix.Translation(t - dd * 0.004 * sc) @ rot @ Matrix.Scale(sc, 4)
