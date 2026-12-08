"""real rigged camel (E.A.Cornell, Sketchfab CC BY) imported, coat removed, toon-ready"""
import bpy, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, 'assets', 'camel_rigged_walk', 'camel.glb')

def load_camel(name='camel', col=None, keep_coat=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    new = [o for o in bpy.data.objects if o not in before]
    col = col or bpy.context.scene.collection
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    for o in new:
        if o.type == 'MESH' and (not o.data.materials or o.data.materials[0].name.split('.')[0] in ('Camel_Coat', 'CamelHair')) :
            if keep_coat and o.data.materials and o.data.materials[0].name.startswith('Camel_Coat'): o['coat'] = True; continue
            bpy.data.objects.remove(o, do_unlink=True)
    top = [o for o in bpy.data.objects if o in new or True]
    root = arm
    while root.parent: root = root.parent
    root.name = name + '_root'; arm.name = name + '_arm'
    meshes = sorted([o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm], key=lambda o: o.get('coat', False))
    import bmesh
    for m in meshes:
        bm = bmesh.new(); bm.from_mesh(m.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(m.data); bm.free()   # glTF split seams drew as ink 'panels'
        for p in m.data.polygons: p.use_smooth = True
    # flatten the photo textures into soft painted colour zones (Lockopia look: flat colour, ink carries detail)
    for m in meshes:
        for mat in m.data.materials:
            for n in mat.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and n.inputs['Base Color'].is_linked:
                    t = n.inputs['Base Color'].links[0].from_node
                    if t.type == 'TEX_IMAGE' and t.image and t.image.size[0] > 64:
                        t.image.scale(6, 6); t.interpolation = 'Cubic'
    return root, arm, meshes

def play(arm, clip, offset=0, speed=1.0, name=None):
    """put an action on the armature as an NLA strip starting at frame offset"""
    act = [a for a in bpy.data.actions if clip in a.name][0]
    ad = arm.animation_data or arm.animation_data_create()
    tr = ad.nla_tracks.new(); st = tr.strips.new(name or clip, int(offset), act); st.scale = 1.0 / speed
    st.extrapolation = 'HOLD'; return st

LEGS = ['FrontLeg.001_L_05', 'FrontLeg.002_L_06', 'FrontLeg.001_R_010', 'FrontLeg.002_R_011',
        'BackLeg.001_L_060', 'BackLeg.002_L_061', 'BackLeg.001_R_064', 'BackLeg.002_R_065']
NECK = ['Neck.001_00', 'Neck.002_013', 'Neck.003_014', 'Neck.004_015', 'Neck.005_016', 'Neck.006_017']
FEET = ['FrontFoot_L_012', 'FrontFoot_R_07', 'BackFoot_L_062', 'BackFoot_R_066']
UNIFORM_LEGS = False
GROUND_Y = -158.755          # rest-space: up is -y, forward is +z (sketchfab fbx conversion)

def add_hump_key(body):
    """shape key 'nohump': the back between rump and shoulders flattened to a straight line (the ancestor's back)"""
    if body.data.shape_keys is None: body.shape_key_add(name='Basis')
    k = body.shape_key_add(name='nohump', from_mix=False)
    z0, z1, h0, h1 = 2.12, 3.18, 1.53, 1.62
    for i, v in enumerate(body.data.vertices):
        z = v.co.z; H = GROUND_Y - v.co.y
        if z0 < z < z1 and H > 1.25:
            t = (z - z0) / (z1 - z0); base = h0 + (h1 - h0) * t
            edge = min(1.0, min(z - z0, z1 - z) / 0.12)          # soft ends
            if H > base - 0.3:
                # squash everything above (base - 0.3) so the old peak (1.81) lands on the base line
                hb = base - 0.3; f = (base - hb) / max(1e-4, 1.81 - hb)
                Hn = hb + (H - hb) * f
                Hn = H + (min(Hn, H) - H) * edge
                k.data[i].co.y = GROUND_Y - Hn
    k.value = 0.0
    return k

def set_stage(root, arm, body, leg=1.0, neck=1.0, hump=1.0, size=1.0, muzzle=1.0, foot=1.0):
    """grow the ancestor into the camel: bone lengths (legs, neck) and the hump shape key"""
    for b in arm.data.bones: b.inherit_scale = 'NONE'
    for n in LEGS: arm.pose.bones[n].scale = (leg, leg, leg) if UNIFORM_LEGS else (1, leg, 1)
    for n in NECK: arm.pose.bones[n].scale = (1, neck, 1)
    arm.pose.bones['Head_018'].scale = (1, muzzle, 1)
    for n in FEET: arm.pose.bones[n].scale = (foot, foot, foot)
    k = body.data.shape_keys.key_blocks.get('nohump') if body.data.shape_keys else None
    if k is None and hump < 1: k = add_hump_key(body)
    if k is not None: k.value = 1.0 - hump
    root.scale = (size,) * 3 if root.scale[0] == 1 else root.scale
    root['leg'] = leg

def ground(root, meshes, frame=None):
    """drop/lift the whole camel so its lowest vertex sits on z=0"""
    sc = bpy.context.scene
    if frame is not None: sc.frame_set(frame)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    zmin = min((m.evaluated_get(dg).matrix_world @ v.co).z for m in meshes for v in m.evaluated_get(dg).data.vertices)
    root.location.z -= zmin; return zmin

def turn(root, heading):
    """rotate the imported camel about world Z (the glTF root uses a quaternion; 0 = facing +y)"""
    from mathutils import Matrix
    bpy.context.view_layer.update()
    loc = root.location.copy(); root.matrix_world = Matrix.Rotation(heading, 4, 'Z') @ root.matrix_world; root.location = loc


def _mat(name, rgba):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = rgba; o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m

def _disc(name, r, sx, sy, mat, col, segs=20):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=r, segments=segs)
    for v in bm.verts: v.co.x *= sx; v.co.y *= sy
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(mat); col.objects.link(o); return o

def _bone_parent(o, arm, bone):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy()
    o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone
    bpy.context.view_layer.update(); o.matrix_world = mw

def eye_kit(arm, body, name='c', col=None):
    """readable eye on the real camel: brown iris, dark pupil, white catch-light, dark upper lid with lashes.
    Placed by ray-casting from outside the head toward each eye bone; parented to the head bone."""
    from mathutils import Vector, Matrix
    import bmesh
    col = col or bpy.context.scene.collection
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg)
    inv = be.matrix_world.inverted()
    IR = _mat('eye_iris', (0.36, 0.18, 0.07, 1)); PU = _mat('eye_pupil', (0.02, 0.01, 0.01, 1)); SH = _mat('eye_shine', (1, 1, 1, 1)); LD = _mat('eye_lid', (0.05, 0.025, 0.015, 1))
    obs = []
    hd = arm.matrix_world @ arm.pose.bones['Head_018'].head
    for bn in ('Eye_L_051', 'Eye_R_046'):
        e = arm.matrix_world @ arm.pose.bones[bn].head
        out = Vector((e.x - hd.x, 0, 0)).normalized()
        ok, loc, nor, idx = be.ray_cast(inv @ (e + out * 0.4), inv.to_3x3() @ (-out))
        if not ok: print('EYE miss', bn); continue
        p = be.matrix_world @ loc; n = (be.matrix_world.to_3x3() @ nor).normalized()
        rot = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        iris = _disc(name + '_iris', 0.021, 1.0, 1.0, IR, col); iris.matrix_world = Matrix.Translation(p + n * 0.002) @ rot
        pup = _disc(name + '_pupil', 0.011, 1.25, 0.85, PU, col); pup.matrix_world = Matrix.Translation(p + n * 0.003) @ rot
        sh = _disc(name + '_glint', 0.0055, 1, 1, SH, col, 12); sh.matrix_world = Matrix.Translation(p + n * 0.004) @ rot @ Matrix.Translation((0.007, 0.008, 0))
        me = bpy.data.meshes.new(name + '_lid'); bm = bmesh.new(); vs = []
        for k in range(13):
            t = math.pi * (0.08 + 0.84 * k / 12); w = 0.0028 + 0.0018 * math.sin(t)
            for rr in (0.0225, 0.0225 + w): vs.append(bm.verts.new((math.cos(t) * rr * 1.05, math.sin(t) * rr * 0.9 - 0.002, 0.0045)))
        for k in range(12): bm.faces.new((vs[2 * k], vs[2 * k + 2], vs[2 * k + 3], vs[2 * k + 1]))
        for j in range(4):
            t = math.pi * (0.25 + 0.17 * j); b = Vector((math.cos(t) * 0.025, math.sin(t) * 0.022, 0.0045)); d = Vector((math.cos(t), math.sin(t), 0)) * 0.007
            bm.faces.new([bm.verts.new(b + Vector((-0.0012, 0, 0))), bm.verts.new(b + Vector((0.0012, 0, 0))), bm.verts.new(b + d + Vector((0.004 * math.cos(t), 0.003, 0)))])
        bm.to_mesh(me); bm.free(); lid = bpy.data.objects.new(name + '_lid', me); me.materials.append(LD); col.objects.link(lid)
        lid.matrix_world = Matrix.Translation(p) @ rot
        for o in (iris, pup, sh, lid):
            _bone_parent(o, arm, 'Head_018'); o['no_ink'] = True; obs.append(o)
    return obs

def hooves(arm, name='c', col=None, n=4):
    """the ancestor's four little toes with small dark hooves at the front of each foot (stage 0 only)"""
    from mathutils import Vector
    import bmesh
    col = col or bpy.context.scene.collection
    HM = _mat('hoof', (0.16, 0.11, 0.08, 1)); obs = []
    bpy.context.view_layer.update()
    for fb in FEET:
        pb = arm.pose.bones[fb]; h = arm.matrix_world @ pb.head; t = arm.matrix_world @ pb.tail
        fwd = Vector((t.x - h.x, t.y - h.y, 0)).normalized(); side = Vector((-fwd.y, fwd.x, 0))
        for k in range(n):
            o_ = (k - (n - 1) / 2) * 0.028
            me = bpy.data.meshes.new(name + '_hoof'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.03, radius2=0.012, depth=0.07); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(name + '_hoof', me); me.materials.append(HM); col.objects.link(o)
            o.location = t + side * o_ + fwd * (0.012 if abs(o_) < 0.02 else -0.004)
            o.rotation_euler = (math.radians(70), 0, math.atan2(fwd.y, fwd.x) - math.pi / 2)
            _bone_parent(o, arm, fb); obs.append(o)
    return obs
