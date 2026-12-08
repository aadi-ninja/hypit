"""Pistol shrimp v2 cast: REAL models (Sketchfab), rigged/recoloured for the Lockopia toon look.
- shrimp: boxgizmo "Alpheidae Pistol Shrimp" (Sketchfab Standard licence). Rigid-piece model (238 islands);
  we rig it: each island rides one bone (crustaceans ARE rigid segments), feelers get per-vertex chain weights.
  Big snapping claw on the shrimp's left (+y in model space). Model space: head -x, up +z, ~3.5 units body.
- goby: nataleesha_kissinger "Round goby" (CC BY 4.0), own rig + swim clip; recoloured as the yellow watchman goby.
- eel: animalanimator.com "Black Mamba" (CC BY 4.0), 104-bone rig + 6 clips; recoloured as the spotted snake eel.
All in metres. Files: assets/dl/<name>/model.glb (not in git: download with the Sketchfab API)."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
import toon2

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = {k: os.path.join(HERE, 'assets', 'dl', k, 'model.glb') for k in ('shrimp', 'goby', 'eel')}
SHRIMP_SCALE = 0.0135          # 3.5 model units of body -> ~4.7 cm (Alpheus bellulus ~4-5 cm)
GOBY_LEN = 0.085               # yellow watchman goby ~8-10 cm
EEL_LEN = 0.85                 # spotted snake eel ~ up to 1 m

def _import(path, coll):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)
    return new

def _bake_world(o):
    """move a mesh's world transform into its vertices, unparent it"""
    mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4)

def weld(objs, dist=1e-5):
    """glTF splits vertices at UV/normal seams; Line Art draws every split as an ink 'panel' line -> weld them"""
    for o in objs:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist); bm.to_mesh(o.data); bm.free()
        for p in o.data.polygons: p.use_smooth = True

def _islands(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = [False] * len(bm.verts); out = []
    for v in bm.verts:
        if seen[v.index]: continue
        stack = [v]; seen[v.index] = True; comp = []
        while stack:
            x = stack.pop(); comp.append(x.index)
            for e in x.link_edges:
                y = e.other_vert(x)
                if not seen[y.index]: seen[y.index] = True; stack.append(y)
        out.append(comp)
    bm.free(); return out

# ---------------------------------------------------------------- shrimp
# bones in model units: name -> (head, tail, parent)
SHRIMP_BONES = {
    'body':      ((1.20, 0, 0.62), (-0.30, 0, 0.62), None),
    'ab1':       ((1.15, 0, 0.62), (1.45, 0, 0.62), 'body'),
    'ab2':       ((1.45, 0, 0.62), (1.75, 0, 0.62), 'ab1'),
    'ab3':       ((1.75, 0, 0.60), (2.05, 0, 0.58), 'ab2'),
    'ab4':       ((2.05, 0, 0.58), (2.40, 0, 0.55), 'ab3'),
    'ab5':       ((2.40, 0, 0.55), (2.65, 0, 0.50), 'ab4'),
    'tail':      ((2.65, 0, 0.50), (3.20, 0, 0.40), 'ab5'),
    # big snapping claw (left, +y): arm -> palm -> finger (dactyl hinge on top of the palm tip)
    'bigarm':    ((0.30, 0.33, 0.48), (-0.45, 0.40, 0.45), 'body'),
    'bigpalm':   ((-0.45, 0.40, 0.45), (-1.30, 0.40, 0.15), 'bigarm'),
    'bigfinger': ((-1.30, 0.44, 0.06), (-1.98, 0.45, -0.20), 'bigpalm'),
    # small claw (right, -y)
    'smallarm':  ((0.30, -0.33, 0.48), (-0.55, -0.38, 0.45), 'body'),
    'smallpalm': ((-0.55, -0.38, 0.45), (-1.20, -0.36, 0.05), 'smallarm'),
    'smallfinger': ((-1.20, -0.36, 0.05), (-1.94, -0.35, -0.25), 'smallpalm'),
}
LEG_X = [0.37, 0.55, 0.75, 0.95, 1.12]           # five pereiopod slots per side, by base x
FEELERS = 3                                       # bones per feeler chain

def _shrimp_bone_layout():
    B = dict(SHRIMP_BONES)
    for side, sy in (('L', 1), ('R', -1)):
        for i, x in enumerate(LEG_X):
            B['leg%d%s_up' % (i, side)] = ((x, 0.25 * sy, 0.25), (x + 0.02, 0.75 * sy, 0.0), 'body')
            B['leg%d%s_lo' % (i, side)] = ((x + 0.02, 0.75 * sy, 0.0), (x + 0.04, 0.95 * sy, -0.85), 'leg%d%s_up' % (i, side))
        prev = 'body'
        for k in range(FEELERS):
            x0 = -0.2 - k * 0.96; x1 = x0 - 0.96
            n = 'feel%d%s' % (k, side); B[n] = ((x0, 0.05 * sy, 0.85), (x1, 0.08 * sy, 0.85), prev); prev = n
    return B

def _shrimp_part(c, side_y, zlo, zhi, xlo, xhi, n, src):
    """which bone a rigid island belongs to (c = centre, from claws mesh if src=='claw')"""
    x, y, z = c
    if src == 'eye': return 'body'
    if src == 'claw':
        big = y > 0
        if big:
            if xlo > -1.05: return 'bigarm'                                           # merus/carpus piece
            return 'bigfinger' if (n < 600 and xlo < -1.9) else 'bigpalm'             # dactyl = 457-vert piece at the tip
        return 'smallarm' if n < 300 else 'smallpalm'
    # body mesh
    if abs(y) > 0.2 and zhi > 0.33 and zlo > 0.3 and xlo < -0.2 and xhi < 0.4:   # claw basal pieces
        return 'bigarm' if y > 0 else 'smallarm'
    if x > 1.12 and (zlo > 0.05):                                                  # abdomen tergites + swimmerets + tail fan
        for b, x1 in (('ab1', 1.45), ('ab2', 1.75), ('ab3', 2.05), ('ab4', 2.40), ('ab5', 2.64)):
            if x < x1: return b
        return 'tail'
    if (abs(y) > 0.45 or zlo < 0.12) and 0.2 < x < 1.35:                           # walking legs
        side = 'L' if y > 0 else 'R'
        base_x = x
        i = min(range(len(LEG_X)), key=lambda k: abs(LEG_X[k] - base_x))
        return 'leg%d%s_%s' % (i, side, 'up' if zhi > -0.12 else 'lo')
    return 'body'

def load_shrimp(name='shrimp', coll=None):
    """returns (root, arm, mesh). root.scale sets size; pose bones for claw/legs/feelers/tail."""
    coll = coll or bpy.context.scene.collection
    new = _import(GLB['shrimp'], coll)
    keep = []
    for o in new:
        if o.type != 'MESH': continue
        if o.name.startswith(('Object05', 'Object09', 'Object06', 'Object07')): continue   # hair cards (fuzz) off
        keep.append(o)
    for o in keep: _bake_world(o)
    for o in keep:   # swimmerets hang under the abdomen like extra thin legs (checker): drop them
        if not (o.name.startswith('Object01') and 'mia' in o.name): continue
        me = o.data; kill = set()
        for comp in _islands(me):
            P = [me.vertices[i].co for i in comp]; lo = [min(p[k] for p in P) for k in range(3)]; hi = [max(p[k] for p in P) for k in range(3)]
            cx = (lo[0] + hi[0]) / 2; cy = (lo[1] + hi[1]) / 2
            if lo[2] < 0.15 and 1.15 < cx < 2.7 and abs(cy) < 0.4: kill.update(comp)
        if kill:
            bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[i] for i in kill], context='VERTS'); bm.to_mesh(me); bm.free()
    for o in new:
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    body = [o for o in keep if 'mia' in o.name and o.name.startswith('Object01')][0]
    claw = [o for o in keep if o.name.startswith('Object04')][0]
    eye = [o for o in keep if 'blinn' in o.name][0]
    B = _shrimp_bone_layout()
    # assign islands to bones per source object BEFORE joining (vertex groups merge by name on join)
    for o, src in ((body, 'body'), (claw, 'claw'), (eye, 'eye')):
        me = o.data; G = {}
        def grp(n):
            if n not in G: G[n] = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
            return G[n]
        for comp in _islands(me):
            P = [me.vertices[i].co for i in comp]
            lo = [min(p[k] for p in P) for k in range(3)]; hi = [max(p[k] for p in P) for k in range(3)]
            c = [(lo[k] + hi[k]) / 2 for k in range(3)]
            if src == 'body' and lo[0] < -0.3 and lo[2] > 0.75:      # feelers: per-vertex chain weights
                side = 'L' if c[1] > 0 else 'R'
                for i in comp:
                    x = me.vertices[i].co.x; f = min(max((-0.2 - x) / 0.96, 0.0), FEELERS - 1e-3)
                    k = int(f); w = f - k
                    grp('feel%d%s' % (k, side)).add([i], 1.0 - w if k + 1 < FEELERS else 1.0, 'REPLACE')
                    if k + 1 < FEELERS: grp('feel%d%s' % (k + 1, side)).add([i], w, 'REPLACE')
                continue
            bone = _shrimp_part(c, lo[1] if c[1] < 0 else hi[1], lo[2], hi[2], lo[0], hi[0], len(comp), src)
            grp(bone).add(comp, 1.0, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for o in keep: o.select_set(True)
    bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
    me_o = body; me_o.name = name + '_mesh'; me = me_o.data
    ad = bpy.data.armatures.new(name + '_arm'); arm = bpy.data.objects.new(name + '_arm', ad); coll.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for n, (h, t, p) in B.items():
        b = ad.edit_bones.new(n); b.head = h; b.tail = t; eb[n] = b
    for n, (h, t, p) in B.items():
        if p: eb[n].parent = eb[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    groups = {n: (me_o.vertex_groups.get(n) or me_o.vertex_groups.new(name=n)) for n in B}
    tint = me.attributes.new('tint', 'FLOAT', 'POINT')
    legv = set()
    for n, g in groups.items():
        if n.startswith('leg'): legv.add(g.index)
    for v in me.vertices:
        legs = any(gg.group in legv and gg.weight > 0.5 for gg in v.groups)
        tint.data[v.index].value = 1.0 if (legs or v.co.x > 3.05) else 0.0
    # flat colour zones (checker LOOK2 v2: the texture-luminance remap gave blotchy patches): 0 cream, 1 orange, 2 red-brown, 3 dark tip
    zone = me.attributes.new('zone', 'FLOAT', 'POINT'); gname = {g.index: g.name for g in me_o.vertex_groups}
    fr = lambda t: t - math.floor(t)
    for v in me.vertices:
        g = gname.get(max(v.groups, key=lambda gg: gg.weight).group, 'body') if len(v.groups) else 'body'
        x, y, z = v.co; zn = 0
        if g == 'body' or g.startswith('ab'):
            f = fr((x - 0.05) / 0.36); zn = 2 if f < 0.12 else (1 if f < 0.42 else 0)
        elif g == 'tail': zn = 0 if x > 3.0 else 1
        elif g in ('bigarm', 'smallarm'): zn = 1
        elif g in ('bigpalm', 'smallpalm'): zn = 1 if (x > -0.62 or -1.0 < x < -0.82) else 0
        elif g in ('bigfinger', 'smallfinger'): zn = 3 if x < -1.72 else 1
        elif g.startswith('leg'): zn = 1 if fr(z / 0.28) < 0.45 else 0
        elif g.startswith('feel'): zn = 1 if fr(-x / 0.35) < 0.5 else 0
        zone.data[v.index].value = zn
    me_o.parent = arm; md = me_o.modifiers.new('arm', 'ARMATURE'); md.object = arm
    for p in me.polygons: p.use_smooth = True
    root = bpy.data.objects.new(name + '_root', None); coll.objects.link(root); arm.parent = root
    root.scale = (SHRIMP_SCALE,) * 3
    _shrimp_material(me_o)
    hull(me_o, 0.00018)                                 # ink on the claw + legs where Line Art drops them
    return root, arm, me_o

def _shrimp_material(o):
    """tiger pistol shrimp: flat colour zones from the 'zone' attribute (clean tiger bands), 3 toon bands"""
    for m in o.data.materials:
        if not m or not m.use_nodes: continue
        toon2.toonify(m, shadow_tint=(0.72, 0.46, 0.36), mid=0.88, light=1.04, cuts=(0.3, 0.62), sat=1.0, hue=0.5)
        nt = m.node_tree; N = nt.nodes; L = nt.links
        hsv = [n for n in N if n.type == 'HUE_SAT'][0]
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'zone'; at.attribute_type = 'GEOMETRY'
        sc = N.new('ShaderNodeMath'); sc.operation = 'MULTIPLY_ADD'; sc.inputs[1].default_value = 0.25; sc.inputs[2].default_value = 0.01
        L.new(at.outputs['Fac'], sc.inputs[0])
        rmp = N.new('ShaderNodeValToRGB'); rmp.color_ramp.interpolation = 'CONSTANT'; E = rmp.color_ramp.elements
        E[0].position = 0.0; E[0].color = (0.97, 0.86, 0.68, 1)          # warm cream
        E[1].position = 0.25; E[1].color = (0.86, 0.30, 0.03, 1)         # orange band
        e = E.new(0.5); e.color = (0.40, 0.07, 0.015, 1)                 # red-brown band core
        e = E.new(0.75); e.color = (0.07, 0.03, 0.02, 1)                 # dark claw tip
        L.new(sc.outputs[0], rmp.inputs[0])
        for l in list(hsv.inputs['Color'].links): nt.links.remove(l)
        L.new(rmp.outputs[0], hsv.inputs['Color'])
        if 'blinn' in m.name:   # eyes: glossy black
            for el in rmp.color_ramp.elements: el.color = (0.01, 0.01, 0.015, 1)

def shrimp_pose(arm, cock=0.0, claw_raise=1.0, curl=0.0, step=0.0, feel=0.0, splay=0.0, claw_fat=1.65, feeler_len=0.6):
    """cock 0..1 opens the big finger ~80 deg like a gun hammer; claw_raise lifts both claws;
    curl bends the abdomen down; step 0..1 phase of the leg wave; feel = feeler sway"""
    P = arm.pose.bones
    for b in P: b.rotation_mode = 'XYZ'
    P['bigfinger'].rotation_euler = (math.radians(90 * cock), 0, 0)
    P['bigpalm'].scale = (claw_fat, 1.0, claw_fat)                  # fat club claw (checker: model's palm read as a stick)
    P['bigfinger'].scale = (0.95, 0.42, 0.95)                    # short thick dactyl (~0.4 of the palm), not a flag
    for side in 'LR':
        P['feel0%s' % side].scale = (1, feeler_len, 1)                # shorter whips: reads as a pistol shrimp, not a prawn
        for k in (0, 1): P['leg%d%s_up' % (k, side)].scale = (0.001, 0.001, 0.001)   # 3 walking pairs per side (checker)
    P['bigarm'].rotation_euler = (math.radians(28 * claw_raise), 0, 0)
    P['smallarm'].rotation_euler = (math.radians(28 * claw_raise), 0, 0)
    for i, b in enumerate(('ab1', 'ab2', 'ab3', 'ab4', 'ab5', 'tail')):
        P[b].rotation_euler = (0, 0, math.radians(-8 * curl * (0.6 + 0.1 * i)))
    for side in 'LR':
        for i in range(len(LEG_X)):
            ph = step * 6.283 + i * 1.3 + (math.pi if side == 'R' else 0)
            P['leg%d%s_up' % (i, side)].rotation_euler = (math.radians(10 * max(0, math.sin(ph)) + splay), 0, math.radians(14 * math.cos(ph)))
            P['leg%d%s_lo' % (i, side)].rotation_euler = (math.radians(-1.2 * splay), 0, 0)
        for k in range(FEELERS):
            P['feel%d%s' % (k, side)].rotation_euler = (0, 0, math.radians(feel * (6 + 4 * k) * (1 if side == 'L' else -1)))

# ---------------------------------------------------------------- goby
def load_goby(name='goby', coll=None):
    coll = coll or bpy.context.scene.collection
    new = _import(GLB['goby'], coll)
    fish_arm = [o for o in new if o.type == 'ARMATURE' and any('spine' in b.name for b in o.data.bones)][0]
    keep = set([fish_arm]) | {o for o in new if o.type == 'MESH' and o.parent == fish_arm}
    # keep the chain of empties above the fish armature
    p = fish_arm.parent
    while p: keep.add(p); p = p.parent
    for o in new:
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in keep if o.type == 'MESH']
    root = fish_arm
    while root.parent: root = root.parent
    root.name = name + '_root'; fish_arm.name = name + '_arm'
    for m in meshes: m.name = name + '_mesh'
    weld(meshes, 1e-4)
    W = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]
    L = max(max(v[k] for v in W) - min(v[k] for v in W) for k in range(3))
    root.scale = tuple(s * GOBY_LEN / L for s in root.scale)
    bpy.context.view_layer.update()
    # drop the see-through alpha fin cards; rebuild solid toon fins + a big bulging eye on the body (LOOK2 v1 checker)
    fins = _split_fins(meshes[0], name + '_cards')
    if fins: bpy.data.objects.remove(fins, do_unlink=True)
    body = meshes[0]
    for o in meshes[1:]: bpy.data.objects.remove(o, do_unlink=True)
    _drop_small_islands(body, 60)                       # the model's own tiny eyes + stick-like pelvic fins
    _goby_build_parts(body, name)
    _goby_toon(body)
    hull(body, 0.0006)                                  # backup silhouette ink (Line Art drops bits where the body meets the sand)
    sub = body.modifiers.new('smooth', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    body.lineart.usage = 'INHERIT'
    return root, fish_arm, [body]

def _drop_small_islands(o, nmax):
    me = o.data; kill = set()
    for comp in _islands(me):
        if len(comp) <= nmax: kill.update(comp)
    if not kill: return
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in kill], context='VERTS'); bm.to_mesh(me); bm.free()

GOBY_YELLOW = (0.96, 0.60, 0.0)
GOBY_FIN = (0.97, 0.50, 0.0)

def _toon_mat(name, base, shadow=(0.72, 0.42, 0.30), mid=0.88, light=1.06, cuts=(0.32, 0.62), spots=None):
    """3 hard bands: shadow tint / mid / light, times a base colour (optionally voronoi spots on Generated)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    for n in list(N): N.remove(n)
    dif = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); Lk.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); Lk.new(s2r.outputs[0], bw.inputs[0])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; E = r.color_ramp.elements
    E[0].position = 0; E[0].color = (*shadow, 1); E[1].position = cuts[0]; E[1].color = (mid, mid, mid, 1)
    e = E.new(cuts[1]); e.color = (light, light, light, 1); Lk.new(bw.outputs[0], r.inputs[0])
    col = N.new('ShaderNodeRGB'); col.outputs[0].default_value = (*base, 1); cs = col.outputs[0]
    if spots:
        sc, th, sp = spots
        tc = N.new('ShaderNodeTexCoord'); vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = sc
        Lk.new(tc.outputs['Generated'], vor.inputs['Vector'])
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = th; Lk.new(vor.outputs['Distance'], lt.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; Lk.new(lt.outputs[0], mx.inputs[0]); Lk.new(cs, mx.inputs[6]); mx.inputs[7].default_value = (*sp, 1); cs = mx.outputs[2]
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    Lk.new(cs, mul.inputs[6]); Lk.new(r.outputs[0], mul.inputs[7])
    em = N.new('ShaderNodeEmission'); Lk.new(mul.outputs[2], em.inputs[0]); out = N.new('ShaderNodeOutputMaterial'); Lk.new(em.outputs[0], out.inputs[0])
    return m

def _goby_toon(body):
    m = _toon_mat('goby_body', GOBY_YELLOW, shadow=(0.80, 0.46, 0.22), mid=0.86, light=1.08, spots=(9, 0.2, (0.45, 0.78, 1.0)))
    fm = _toon_mat('goby_fin', GOBY_FIN, shadow=(0.78, 0.44, 0.24), mid=0.86, light=1.06, spots=(14, 0.12, (0.45, 0.78, 1.0)))
    ew = _toon_mat('goby_eye_w', (0.96, 0.86, 0.30), shadow=(0.75, 0.6, 0.5)); ep = _toon_mat('goby_eye_p', (0.01, 0.01, 0.015), shadow=(1, 1, 1), mid=1, light=1)
    eh = _toon_mat('goby_eye_hi', (1.0, 1.0, 1.0), shadow=(1, 1, 1), mid=1, light=1)
    me = body.data; me.materials.clear()
    for x in (m, fm, ew, ep, eh): me.materials.append(x)
    for p in me.polygons: p.material_index = int(body.data.attributes['part'].data[p.index].value) if 'part' in me.attributes else 0

def _goby_build_parts(body, name):
    """solid fins (dorsal x2, anal, caudal, pectorals) + bulging eyes, built against the body's own profile,
    skinned by copying the nearest body vertex's bone weights, then joined into the body (so Line Art inks all of it)"""
    from mathutils import kdtree
    M = body.matrix_world; P = [M @ v.co for v in body.data.vertices]
    x0 = min(p.x for p in P); x1 = max(p.x for p in P); Lb = x1 - x0; cy = sum(p.y for p in P) / len(P)
    def prof(u):
        xs = x0 + u * Lb; band = [p for p in P if abs(p.x - xs) < Lb * 0.04] or P
        return max(p.z for p in band), min(p.z for p in band), max(abs(p.y - cy) for p in band)
    tops = {}
    def X(u): return x0 + u * Lb
    parts = []   # (verts world, faces, material index)
    def fin(pts_uz, y, thick, mat=1, tilt=None):
        vs = [Vector((X(u), y, z)) for u, z in pts_uz]
        n = len(vs); verts = [v + Vector((0, thick / 2, 0)) for v in vs] + [v - Vector((0, thick / 2, 0)) for v in vs]
        if tilt: verts = [tilt(v) for v in verts]
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        parts.append((verts, faces, mat))
    T = lambda u: prof(u)[0]; B = lambda u: prof(u)[1]; c = lambda u: (prof(u)[0] + prof(u)[1]) / 2
    th = Lb * 0.012
    fin([(0.36, T(0.36) - th), (0.38, T(0.38) + 0.10 * Lb), (0.43, T(0.43) + 0.15 * Lb), (0.49, T(0.49) + 0.10 * Lb), (0.53, T(0.53) - th)], cy, th)
    fin([(0.56, T(0.56) - th), (0.58, T(0.58) + 0.09 * Lb), (0.80, T(0.80) + 0.09 * Lb), (0.88, T(0.88) + 0.03 * Lb), (0.90, T(0.90) - th)], cy, th)
    fin([(0.58, B(0.58) + th), (0.61, B(0.61) - 0.07 * Lb), (0.83, B(0.83) - 0.07 * Lb), (0.90, B(0.90) + th)], cy, th)
    cc = c(0.97)
    fin([(0.95, cc + 0.05 * Lb), (1.08, cc + 0.11 * Lb), (1.20, cc + 0.09 * Lb), (1.26, cc + 0.02 * Lb), (1.26, cc - 0.02 * Lb), (1.20, cc - 0.09 * Lb), (1.08, cc - 0.11 * Lb), (0.95, cc - 0.05 * Lb)], cy, th)
    cp = c(0.30)
    for sgn in (1, -1):
        hw = prof(0.30)[2]
        fin([(0.26, cp + 0.03 * Lb), (0.33, cp + 0.09 * Lb), (0.42, cp + 0.04 * Lb), (0.43, cp - 0.03 * Lb), (0.36, cp - 0.08 * Lb), (0.27, cp - 0.03 * Lb)], cy + sgn * (hw + th), th)
    # eyes: big, high on the head, bulging up/out (gobies look up), with a catch-light
    ue = 0.13; te, be, hwe = prof(ue); r = 0.055 * Lb
    for sgn in (1, -1):
        ctr = Vector((X(ue), cy + sgn * hwe * 0.42, te + 0.05 * r)); out = Vector((0, sgn * 0.6, 0.8)).normalized()   # on top of the head, slightly apart; out = Vector((0, sgn * 0.8, 0.6)).normalized()
        for rad, off, mat in ((r, 0.0, 2), (r * 0.62, r * 0.48, 3), (r * 0.2, r * 0.95, 4)):
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=rad)
            cen = ctr + out * off + (Vector((-r * 0.25, 0, r * 0.25)) if mat == 4 else Vector())
            parts.append(([cen + v.co for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], mat)); bm.free()
    # one mesh, weights from nearest body vertex
    kd = kdtree.KDTree(len(P))
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance()
    Minv = M.inverted(); me = body.data
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify(); pl = bm.faces.layers.int.get('part') or bm.faces.layers.int.new('part')
    for f in bm.faces: f[pl] = 0
    for verts, faces, mat in parts:
        vv = []
        for v in verts:
            nv = bm.verts.new(Minv @ v); _, j, _ = kd.find(v)
            for g in me.vertices[j].groups: nv[dl][g.group] = g.weight
            vv.append(nv)
        for f in faces:
            try: nf = bm.faces.new([vv[i] for i in f]); nf[pl] = mat
            except ValueError: pass
    bm.normal_update(); bm.to_mesh(me); bm.free()

def hull(o, width):
    """classic inverted-hull ink outline (dark brown), for meshes Line Art can't ink cleanly"""
    m = bpy.data.materials.get('ink_hull')
    if not m:
        m = bpy.data.materials.new('ink_hull'); m.use_nodes = True; N = m.node_tree.nodes
        for n in list(N): N.remove(n)
        e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = toon2.INK; out = N.new('ShaderNodeOutputMaterial')
        lp = N.new('ShaderNodeLightPath'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); Lk = m.node_tree.links
        Lk.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); Lk.new(e.outputs[0], mx.inputs[1]); Lk.new(tr.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs[0])
        m.use_backface_culling = True
        for attr, val in (('use_transparent_shadow', True), ('blend_method', 'HASHED')):   # the shell must not shadow the body it wraps
            try: setattr(m, attr, val)
            except Exception: pass
    o.data.materials.append(m)
    s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = width / max(o.matrix_world.to_scale()); s.offset = 1.0
    s.use_flip_normals = True; s.use_rim = False; s.material_offset = len(o.data.materials) - 1
    return s

def _split_fins(o, name):
    """fin cards (flat alpha quads) go to their own object that Line Art skips, so no rectangle outlines"""
    me = o.data; flat = set()
    for comp in _islands(me):
        P = [me.vertices[i].co for i in comp]; ext = sorted(max(p[k] for p in P) - min(p[k] for p in P) for k in range(3))
        if ext[0] < 0.03 * ext[2]: flat.update(comp)
    if not flat: return None
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for v in me.vertices: v.select = v.index in flat
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    f = [x for x in bpy.context.selected_objects if x != o][0]; f.name = name
    f.lineart.usage = 'EXCLUDE'
    return f

def settle(root, meshes, xy, z, lift=0.0):
    """move root so the (posed) meshes' bounding-box centre sits over xy and their lowest point at z + lift"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for m in meshes:
        e = m.evaluated_get(dg); me = e.to_mesh(); M = m.matrix_world
        pts += [M @ v.co for v in me.vertices if v.index % 7 == 0]; e.to_mesh_clear()
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
    root.location += Vector((xy[0] - (lo.x + hi.x) / 2, xy[1] - (lo.y + hi.y) / 2, z + lift - lo.z))
    bpy.context.view_layer.update()

def _goby_material(meshes):
    """yellow watchman goby: saturated yellow, pale blue spots on head/cheeks, fins keep the model's alpha"""
    for o in meshes:
        for m in o.data.materials:
            nt = m.node_tree; N = nt.nodes; L = nt.links
            pr = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
            alpha = None
            if pr.inputs['Alpha'].is_linked:       # trace through the glTF math nodes to the image alpha (toonify drops the math)
                stack = [pr.inputs['Alpha'].links[0].from_node]
                while stack and alpha is None:
                    n = stack.pop()
                    if n.type == 'TEX_IMAGE': alpha = n.outputs['Alpha']
                    else: stack += [l.from_node for i in n.inputs for l in i.links]
            toon2.toonify(m, shadow_tint=(0.86, 0.72, 0.6), mid=1.0, light=1.08, cuts=(0.22, 0.55), sat=1.0, hue=0.5)
            N = nt.nodes; hsv = [n for n in N if n.type == 'HUE_SAT'][0]
            tc = N.new('ShaderNodeTexCoord')
            vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 9; L.new(tc.outputs['Generated'], vor.inputs['Vector'])
            dot = N.new('ShaderNodeMath'); dot.operation = 'LESS_THAN'; dot.inputs[1].default_value = 0.2; L.new(vor.outputs['Distance'], dot.inputs[0])
            sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
            front = N.new('ShaderNodeMath'); front.operation = 'GREATER_THAN'; front.inputs[1].default_value = -1.0; L.new(sep.outputs[0], front.inputs[0])
            dm = N.new('ShaderNodeMath'); dm.operation = 'MULTIPLY'; L.new(dot.outputs[0], dm.inputs[0]); L.new(front.outputs[0], dm.inputs[1])
            mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(dm.outputs[0], mix.inputs[0])
            mix.inputs[6].default_value = (0.98, 0.70, 0.02, 1); mix.inputs[7].default_value = (0.45, 0.78, 1.0, 1)
            for l in list(hsv.inputs['Color'].links): nt.links.remove(l)
            L.new(mix.outputs[2], hsv.inputs['Color'])
            m['front_axis'] = 'x'
            if alpha is not None:   # fins: alpha cut-out
                out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; em = out.inputs[0].links[0].from_node
                tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
                gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.25; L.new(alpha, gt.inputs[0])
                L.new(gt.outputs[0], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
                m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else m.blend_method

# ---------------------------------------------------------------- eel
def load_eel(name='eel', coll=None):
    coll = coll or bpy.context.scene.collection
    new = _import(GLB['eel'], coll)
    for o in list(new):
        if o.name.startswith('Icosphere'): bpy.data.objects.remove(o, do_unlink=True); new.remove(o)
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    for o in [o for o in new if o.type == 'MESH' and 'Tongue' in ''.join(m.name for m in o.data.materials)]:
        bpy.data.objects.remove(o, do_unlink=True)       # snake eels have no forked tongue
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    root = arm
    while root.parent: root = root.parent
    root.name = name + '_root'; arm.name = name + '_arm'
    L = sum((arm.data.bones[i].head_local - arm.data.bones[i].tail_local).length for i in range(len(arm.data.bones)) if arm.data.bones[i].name.startswith(('spine', 'tail', 'head')))
    s = EEL_LEN / max(L * max(arm.matrix_world.to_scale()), 1e-6)
    root.scale = tuple(v * s for v in root.scale)
    weld(meshes, 1e-4)
    _eel_material(meshes)
    return root, arm, meshes

def _eel_material(meshes):
    """spotted snake eel (Myrichthys maculosus): white-cream body with big dark-brown oval spots"""
    for o in meshes:
        for m in o.data.materials:
            toon2.toonify(m, shadow_tint=(0.6, 0.6, 0.78), mid=0.88, light=1.04, cuts=(0.3, 0.62), sat=1.0, hue=0.5)
            nt = m.node_tree; N = nt.nodes; L = nt.links; hsv = [n for n in N if n.type == 'HUE_SAT'][0]
            tc = N.new('ShaderNodeTexCoord')
            vs = [v.co for v in o.data.vertices]; dims = [max(v[k] for v in vs) - min(v[k] for v in vs) for k in range(3)]
            ws = max(o.matrix_world.to_scale())
            vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = tuple(d * ws for d in dims)
            L.new(tc.outputs['Generated'], vm.inputs[0])
            vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 1 / 0.034; vor.inputs['Randomness'].default_value = 0.5; L.new(vm.outputs[0], vor.inputs['Vector'])
            dot = N.new('ShaderNodeMath'); dot.operation = 'LESS_THAN'; dot.inputs[1].default_value = 0.30; L.new(vor.outputs['Distance'], dot.inputs[0])
            mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(dot.outputs[0], mix.inputs[0])
            mix.inputs[6].default_value = (0.95, 0.88, 0.84, 1); mix.inputs[7].default_value = (0.09, 0.05, 0.035, 1)
            for l in list(hsv.inputs['Color'].links): nt.links.remove(l)
            L.new(mix.outputs[2], hsv.inputs['Color'])

def play(arm, action_prefix, frame0=1, speed=1.0, name='clip'):
    """put a model's own clip on an NLA strip (shape-key actions of the same clip follow on the meshes)"""
    acts = [a for a in bpy.data.actions if a.name.startswith(action_prefix) and arm.name.split('_')[0] in a.name or a.name.startswith(action_prefix)]
    if not acts: raise KeyError(action_prefix)
    act = [a for a in acts if 'GLTF_created' in a.name or a.name.startswith(action_prefix)][0]
    arm.animation_data_create(); arm.animation_data.action = None
    tr = arm.animation_data.nla_tracks.new(); st = tr.strips.new(name, frame0, act)
    st.scale = 1.0 / speed; st.repeat = 50; st.extrapolation = 'HOLD'
    return st

def bbox(meshes):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for m in meshes:
        e = m.evaluated_get(dg); me = e.to_mesh(); M = m.matrix_world
        pts += [M @ v.co for v in me.vertices if v.index % 5 == 0]; e.to_mesh_clear()
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
    return lo, hi

def frame(cam, meshes, az, el, fill=0.6, lens=40, offset=(0, 0, 0), aspect=9 / 16):
    """aim cam at the meshes' bbox from azimuth/elevation (deg); distance so the subject's size fills `fill` of the frame WIDTH"""
    lo, hi = bbox(meshes); c = (lo + hi) / 2 + Vector(offset); size = max((hi - lo).x, (hi - lo).y, (hi - lo).z * 1.0)
    fov_w = 2 * math.atan(36 / 2 / lens) * (aspect if aspect < 1 else 1)   # sensor 36 mm on the long side (portrait: height)
    d = size / fill / 2 / math.tan(fov_w / 2)
    a, e = math.radians(az), math.radians(el)
    cam.location = c + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * d
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.data.sensor_fit = 'AUTO'; cam.data.sensor_width = 36
    return c, d

def aim_eel(root, arm, meshes, target_xy, head_bone='head_101'):
    """turn the eel about z so its head points at target_xy (from its body centre)"""
    bpy.context.view_layer.update()
    lo, hi = bbox(meshes); c = (lo + hi) / 2
    h = arm.matrix_world @ arm.pose.bones[head_bone].head
    a_now = math.atan2(h.y - c.y, h.x - c.x); a_want = math.atan2(target_xy[1] - c.y, target_xy[0] - c.x)
    root.rotation_euler[2] += a_want - a_now; bpy.context.view_layer.update()

def head_pos(arm, bone='head_101'):
    bpy.context.view_layer.update(); return arm.matrix_world @ arm.pose.bones[bone].head
