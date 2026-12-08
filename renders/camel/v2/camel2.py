"""real rigged camel (E.A.Cornell, Sketchfab CC BY) imported, coat removed, toon-ready"""
import bpy, os
HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, 'assets', 'camel_rigged_walk', 'camel.glb')

def load_camel(name='camel', col=None):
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
            bpy.data.objects.remove(o, do_unlink=True)
    top = [o for o in bpy.data.objects if o in new or True]
    root = arm
    while root.parent: root = root.parent
    root.name = name + '_root'; arm.name = name + '_arm'
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    for m in meshes:
        for p in m.data.polygons: p.use_smooth = True
    # flatten the photo textures into soft painted colour zones (Lockopia look: flat colour, ink carries detail)
    for m in meshes:
        for mat in m.data.materials:
            for n in mat.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and n.inputs['Base Color'].is_linked:
                    t = n.inputs['Base Color'].links[0].from_node
                    if t.type == 'TEX_IMAGE' and t.image and t.image.size[0] > 64:
                        t.image.scale(24, 24); t.interpolation = 'Cubic'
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

def set_stage(root, arm, body, leg=1.0, neck=1.0, hump=1.0, size=1.0):
    """grow the ancestor into the camel: bone lengths (legs, neck) and the hump shape key"""
    for b in arm.data.bones: b.inherit_scale = 'NONE'
    for n in LEGS: arm.pose.bones[n].scale = (1, leg, 1)
    for n in NECK: arm.pose.bones[n].scale = (1, neck, 1)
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
