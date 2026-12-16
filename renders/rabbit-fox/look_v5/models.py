"""Free CC-BY Sketchfab rigs (fox: freddy1231, rabbit: FourthGreen) loaded and restyled to our toon look."""
import bpy, os, math, bmesh
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')
FOX_GLB = os.path.join(ASSETS, 'fox_rigged_freddy1231.glb')
RAB_GLB = os.path.join(ASSETS, 'rabbit_rigged_FourthGreen.glb')

# fox clip library inside action foxx_* (frames)
FOX_CLIPS = {'run': (0, 120), 'sit': (150, 330), 'idle': (360, 630), 'play': (660, 760), 'lie': (770, 800),
             'pounce': (800, 840), 'stalk': (840, 1035)}

def _import(path, name, col=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    col = col or bpy.context.scene.collection
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    ico = [o for o in new if o.name.startswith('Icosphere')]
    new = [o for o in new if o not in ico]
    for o in ico: bpy.data.objects.remove(o, do_unlink=True)
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    root = arm
    while root.parent: root = root.parent
    meshes = [o for o in new if o.type == 'MESH']
    root.name = name + '_root'; arm.name = name + '_arm'
    for m in meshes:
        bm = bmesh.new(); bm.from_mesh(m.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(m.data); bm.free()
        for p in m.data.polygons: p.use_smooth = True
    return root, arm, meshes, new

def islands(bm):
    bm.verts.ensure_lookup_table(); seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        out.append(comp)
    return out

def strip_cards(m, ratio=0.25, keep_closed_max=400):
    """delete fur cards / whiskers (open loose parts); keep the body and small closed parts (eyes, teeth, claws)"""
    bm = bmesh.new(); bm.from_mesh(m.data); isl = islands(bm); isl.sort(key=len, reverse=True)
    kill = []
    for comp in isl[1:]:
        bnd = sum(1 for x in comp for e in x.link_edges if e.is_boundary) / 2
        if bnd > ratio * len(comp) or len(comp) > keep_closed_max: kill += comp
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(m.data); bm.free()
    return len(kill)

def strip_alpha(m, thr=0.97):
    """delete faces whose texture alpha (sampled at UV centroid and corners) is mostly transparent: fur fringe cards"""
    img = None
    for n in m.data.materials[0].node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and n.inputs['Alpha'].is_linked: img = n.inputs['Alpha'].links[0].from_node.image
    if img is None: return 0
    W, H = img.size; px = img.pixels[:]
    def a(u, v):
        x = int((u % 1) * (W - 1)); y = int((v % 1) * (H - 1)); return px[(y * W + x) * 4 + 3]
    bm = bmesh.new(); bm.from_mesh(m.data); uv = bm.loops.layers.uv.active
    kill = []
    for f in bm.faces:
        us = [l[uv].uv for l in f.loops]; cu = sum(u.x for u in us) / len(us); cv = sum(u.y for u in us) / len(us)
        vals = [a(cu, cv)] + [a(u.x, u.y) for u in us]
        if min(vals) < thr: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(m.data); bm.free(); return len(kill)

def strip_shells(m, frac=0.08, passes=4):
    """delete overlying fur shells: faces that sit just above another surface of the same mesh (ray cast inward hits within frac*size)"""
    from mathutils.bvhtree import BVHTree
    total = 0
    for _ in range(passes):
        bm = bmesh.new(); bm.from_mesh(m.data); bm.faces.ensure_lookup_table()
        size = max(m.data.vertices[i].co[k] for i in range(len(m.data.vertices)) for k in range(1)) if False else max(m.dimensions) / max(m.scale)
        tree = BVHTree.FromBMesh(bm); d = frac * size; kill = []
        for f in bm.faces:
            c = f.calc_center_median(); n = f.normal
            hit = tree.ray_cast(c - n * 1e-4 * size, -n, d)
            if hit[0] is not None and hit[2] != f.index and hit[1].dot(n) > 0.4:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(m.data); bm.free(); total += len(kill)
        if not kill: break
    return total

def strip_thin(m, aspect=4.0, maxv=40):
    """delete small elongated loose parts (whiskers)"""
    bm = bmesh.new(); bm.from_mesh(m.data); isl = islands(bm); isl.sort(key=len, reverse=True); kill = []
    for comp in isl[1:]:
        if len(comp) > maxv: continue
        xs = sorted(max(v.co[i] for v in comp) - min(v.co[i] for v in comp) for i in range(3))
        if xs[2] > aspect * max(xs[1], 1e-6): kill += comp
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(m.data); bm.free(); return len(kill)

def bbox(meshes):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for m in meshes:
        e = m.evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi

def fit(root, meshes, length):
    """scale so the longest horizontal extent = length (m), centre on origin, feet on z=0"""
    lo, hi = bbox(meshes); L = max(hi.x - lo.x, hi.y - lo.y)
    root.scale = root.scale * (length / L)
    lo, hi = bbox(meshes); c = (lo + hi) / 2
    root.location -= Vector((c.x, c.y, lo.z))

def ground(root, meshes):
    lo, hi = bbox(meshes); root.location.z -= lo.z

def turn(root, heading):
    bpy.context.view_layer.update(); loc = root.location.copy()
    root.matrix_world = Matrix.Rotation(heading, 4, 'Z') @ root.matrix_world; root.location = loc

def flatten_texture(meshes, px=48):
    """shrink the photo texture so it reads as soft flat colour zones (toon look; the ink carries detail)"""
    for m in meshes:
        for mat in m.data.materials:
            for n in mat.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] > px and n.outputs['Color'].is_linked:
                    if any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links):
                        n.image.scale(px, px); n.interpolation = 'Cubic'

def load_fox(col=None):
    root, arm, meshes, new = _import(FOX_GLB, 'fox', col)
    for o in new:
        base = o.name.rsplit('.', 1)[0]
        for a in bpy.data.actions:
            if a.name == 'foxx_' + base and o.animation_data: o.animation_data.action = a
    for m in meshes: print('fox cards removed', strip_cards(m), 'alpha faces', strip_alpha(m))
    if os.environ.get('EYES', '1') == '1':
        R = float(os.environ.get('FEYE', 0.019))
        acts = {o.name: o.animation_data.action for o in new if o.animation_data}
        for o in new:
            if o.animation_data: o.animation_data.action = None
        bpy.context.scene.frame_set(0)
        eye_kit(arm, meshes[0], 'Bip01_Head_022', [((1.762, -0.066, 0.145), (0.25, -1, 0.15)), ((1.762, 0.06, 0.142), (0.25, 1, 0.15))], R, 'scary', col, fwd=(1, 0, 0))
        for o in new:
            if o.name in acts: o.animation_data.action = acts[o.name]
    if os.environ.get('REMESH', '0') == '1':
        bpy.context.scene.frame_set(0)
        for o in new:
            if o.animation_data: o.animation_data.action, o['_act'] = None, o.animation_data.action.name if o.animation_data.action else ''
        meshes = meshes + [remesh_clean(meshes[0])]
        for o in new:
            if o.get('_act'): o.animation_data.action = bpy.data.actions[o['_act']]
    return root, arm, meshes

def load_rabbit(col=None):
    root, arm, meshes, new = _import(RAB_GLB, 'rabbit', col)
    for m in meshes: print('rabbit whiskers removed', strip_cards(m, ratio=-1))
    if os.environ.get('EYES', '1') == '1':
        R = float(os.environ.get('REYE', 1.05))
        root['eyes'] = len(eye_kit(arm, meshes[0], 'Head_M_020', [((-2.166, -9.233, 18.65), (-1, -0.35, 0.1)), ((2.166, -9.233, 18.65), (1, -0.35, 0.1))], R, 'cute', col, fwd=(0, -1, 0)))
    return root, arm, meshes

def remesh_clean(m, voxel_frac=0.006, smooth=6, keep_small=True):
    """rebuild the main body as one clean closed surface (voxel remesh + smooth), then transfer UVs and
    skin weights from the original. Small closed parts (eyes, teeth, claws) are kept as they are."""
    sc = bpy.context.scene; vl = bpy.context.view_layer
    arm_mod = [md for md in m.modifiers if md.type == 'ARMATURE'][0]; armob = arm_mod.object
    # split small islands off the original
    bm = bmesh.new(); bm.from_mesh(m.data); isl = islands(bm); isl.sort(key=len, reverse=True)
    main = set(v.index for v in isl[0]); bm.free()
    src = m.copy(); src.data = m.data.copy(); src.modifiers.clear()
    for c in m.users_collection: c.objects.link(src)
    new = m.copy(); new.data = m.data.copy(); new.modifiers.clear()
    for c in m.users_collection: c.objects.link(new)
    # new: keep only main island, remesh
    bm = bmesh.new(); bm.from_mesh(new.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in main], context='VERTS'); bm.to_mesh(new.data); bm.free()
    size = max(max(v.co[i] for v in new.data.vertices) - min(v.co[i] for v in new.data.vertices) for i in range(3))
    rm = new.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel_frac * size; rm.adaptivity = 0
    sm = new.modifiers.new('sm', 'LAPLACIANSMOOTH'); sm.iterations = smooth; sm.lambda_factor = 0.6
    dt = new.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = src
    dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
    dt.use_loop_data = True; dt.data_types_loops = {'UV'}; dt.loop_mapping = 'POLYINTERP_NEAREST'
    for g in src.vertex_groups: new.vertex_groups.new(name=g.name)
    for o in vl.objects: o.select_set(False)
    vl.objects.active = new; new.select_set(True)
    if not new.data.uv_layers: new.data.uv_layers.new()
    for md in list(new.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    for p in new.data.polygons: p.use_smooth = True
    am = new.modifiers.new('arm', 'ARMATURE'); am.object = armob
    # old mesh: keep only the small parts
    bm = bmesh.new(); bm.from_mesh(m.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in main], context='VERTS'); bm.to_mesh(m.data); bm.free()
    bpy.data.objects.remove(src, do_unlink=True)
    new.name = m.name + '_clean'
    return new

def _emat(name, rgba):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = rgba; o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m

def _disc(name, r, sx, sy, mat, col, segs=24, dome=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=r, segments=segs)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy
        if dome: v.co.z += dome * r * (1 - min(1, (v.co.x ** 2 + v.co.y ** 2) / r ** 2))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(mat); col.objects.link(o)
    o['no_ink'] = True; o.lineart.usage = 'EXCLUDE'; return o

def _poly(name, pts2d, z, mat, col):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, y in pts2d]; bm.faces.new(vs)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(mat); col.objects.link(o); o['no_ink'] = True; o.lineart.usage = 'EXCLUDE'; return o

def eye_kit(arm, body, head_bone, eyes, r, kind, col=None, fwd=None):
    """modelled eyes on the real rigs. eyes = [(world point, side vector)], r = eye radius (world units at load).
    kind 'cute': big dark-brown iris, big + small glint. kind 'scary': amber iris, slit pupil, small glint,
    dark brow wedge slanting down toward the nose (angry)."""
    col = col or bpy.context.scene.collection
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg)
    inv = be.matrix_world.inverted(); obs = []
    for p, side in eyes:
        p = Vector(p); side = Vector(side).normalized()
        ok, loc, nor, idx = be.ray_cast(inv @ (p + side * r * 6), inv.to_3x3() @ (-side))
        if not ok: print('EYE miss', p); continue
        s = be.matrix_world @ loc; n = (side * 0.6 + (be.matrix_world.to_3x3() @ nor).normalized() * 0.4).normalized()
        fv = Vector(fwd) if fwd else Vector((0, 0, 1)).cross(n)
        xv = (fv - n * fv.dot(n)).normalized(); yv = n.cross(xv).normalized()
        if yv.z < 0: yv = -yv
        M = Matrix((xv, yv, n)).transposed().to_4x4(); M.translation = s
        def place(o, dx=0, dy=0, dz=0):
            o.matrix_world = M @ Matrix.Translation((dx * r, dy * r, dz * r)); obs.append(o)
        if kind == 'cute':
            place(_disc('eye_white', r * 1.08, 1.0, 1.05, _emat('rab_eyerim', (0.06, 0.035, 0.025, 1)), col), dz=0.02)
            place(_disc('eye_iris', r, 1.0, 1.05, _emat('rab_iris', (0.13, 0.065, 0.035, 1)), col, dome=0.25), dz=0.05)
            place(_disc('eye_pupil', r * 0.62, 1.0, 1.05, _emat('rab_pupil', (0.012, 0.008, 0.006, 1)), col, dome=0.25), dz=0.1)
            place(_disc('eye_glint', r * 0.32, 1.0, 1.0, _emat('glint', (1, 1, 1, 1)), col, 16), dx=0.32, dy=0.36, dz=0.32)
            place(_disc('eye_glint2', r * 0.14, 1.0, 1.0, _emat('glint', (1, 1, 1, 1)), col, 12), dx=-0.35, dy=-0.38, dz=0.32)
        else:
            place(_disc('eye_rim', r * 1.12, 1.25, 0.8, _emat('fox_rim', (0.02, 0.01, 0.006, 1)), col), dz=0.02)
            place(_disc('eye_iris', r, 1.18, 0.72, _emat('fox_iris', (0.95, 0.5, 0.03, 1)), col, dome=0.2), dz=0.06)
            place(_disc('eye_slit', r * 0.62, 0.22, 1.0, _emat('fox_pupil', (0.01, 0.005, 0.003, 1)), col), dz=0.12)
            place(_disc('eye_glint', r * 0.17, 1.0, 1.0, _emat('glint', (1, 1, 1, 1)), col, 12), dx=0.3, dy=0.25, dz=0.18)
            # angry brow/upper lid: dark wedge covering the top of the eye, low at the nose end (x+)
            brow = [(-1.45, 0.55), (-1.25, 1.15), (1.55, 0.45), (1.6, -0.05), (0.2, 0.25)]
            place(_poly('eye_brow', [(x * r, y * r) for x, y in brow], 0.0, _emat('fox_brow', (0.03, 0.012, 0.006, 1)), col), dz=0.2)
    for o in obs:
        mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = head_bone
        bpy.context.view_layer.update(); o.matrix_world = mw
    return obs
