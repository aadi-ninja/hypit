"""Lockopia-style look for Blender 4.2 EEVEE: 3 hard tone bands with colour-tinted shadows, Line Art ink
(silhouette + creases), speckle decals, one hard sun. Works on any imported (glb) mesh with or without textures."""
import bpy, math
from mathutils import Vector

INK = (0.035, 0.018, 0.01, 1.0)          # dark brown ink, not black (linear)

def _base_node(nt, mat):
    """find the base colour source of an imported material (image texture or flat colour)"""
    for n in mat.node_tree.nodes if mat and mat.use_nodes else []:
        if n.type == 'BSDF_PRINCIPLED':
            inp = n.inputs['Base Color']
            if inp.is_linked: return inp.links[0].from_node, inp.links[0].from_socket.name, None
            return None, None, tuple(inp.default_value)
    return None, None, (0.7, 0.5, 0.3, 1.0)

def toonify(mat, shadow_tint=(0.62, 0.5, 0.62), mid=0.86, light=1.06, cuts=(0.28, 0.6), sat=1.15, val=1.0, hue=0.5):
    """rebuild a material as 3-band toon. Keeps its image texture as the colour source."""
    nt = mat.node_tree; src, sock, flat = _base_node(nt, mat)
    keep = set()
    if src is not None:
        stack = [src]
        while stack:
            n = stack.pop(); keep.add(n.name)
            for i in n.inputs:
                for l in i.links: stack.append(l.from_node)
    for n in list(nt.nodes):
        if n.name not in keep: nt.nodes.remove(n)
    N = nt.nodes; L = nt.links
    out = N.new('ShaderNodeOutputMaterial'); dif = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB')
    L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs[0], bw.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    E = ramp.color_ramp.elements; E[0].position = 0.0; E[0].color = (*shadow_tint, 1); E[1].position = cuts[0]; E[1].color = (mid, mid, mid, 1)
    e3 = E.new(cuts[1]); e3.color = (light, light, light, 1)
    L.new(bw.outputs[0], ramp.inputs[0])
    if src is not None: col = src.outputs[sock]
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = flat; col = rgb.outputs[0]
    hsv = N.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = sat; hsv.inputs['Value'].default_value = val; hsv.inputs['Hue'].default_value = hue; L.new(col, hsv.inputs['Color'])
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    L.new(hsv.outputs[0], mul.inputs[6]); L.new(ramp.outputs[0], mul.inputs[7])
    em = N.new('ShaderNodeEmission'); L.new(mul.outputs[2], em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    return mat

def toonify_objects(objs, **kw):
    done = set()
    for o in objs:
        if o.type != 'MESH': continue
        if not o.data.materials:
            m = bpy.data.materials.new(o.name + '_toon'); m.use_nodes = True; o.data.materials.append(m)
        for m in o.data.materials:
            if m and m.name not in done:
                m.use_nodes = True; toonify(m, **kw); done.add(m.name)

def ink(collection, thickness=3, crease_deg=140, name='ink'):
    """Line Art over a collection: silhouettes + creases + material borders, constant pixel thickness"""
    sc = bpy.context.scene
    gpd = bpy.data.grease_pencils.new(name); gp = bpy.data.objects.new(name, gpd); sc.collection.objects.link(gp)
    lay = gpd.layers.new('lines'); lay.frames.new(bpy.context.scene.frame_start)
    m = bpy.data.materials.new(name + '_mat'); bpy.data.materials.create_gpencil_data(m); m.grease_pencil.color = INK; gpd.materials.append(m)
    mod = gp.grease_pencil_modifiers.new('la', 'GP_LINEART')
    mod.source_type = 'COLLECTION'; mod.source_collection = collection; mod.target_layer = 'lines'; mod.target_material = m
    mod.thickness = thickness; mod.use_crease = crease_deg is not None
    if crease_deg is not None: mod.crease_threshold = math.radians(crease_deg)
    mod.use_contour = True; mod.use_material = True; mod.use_intersection = False
    gpd.pixel_factor = 1.0
    gpd.stroke_thickness_space = 'SCREENSPACE'   # constant pixel width at any distance (cm-scale scenes)
    return gp

def hard_sun(rot=(math.radians(50), 0, math.radians(35)), energy=4.0, color=(1.0, 0.95, 0.85)):
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = energy; d.color = color; d.angle = math.radians(0.5)
    o = bpy.data.objects.new('sun', d); bpy.context.scene.collection.objects.link(o); o.rotation_euler = rot
    return o

def speckle_ground(mat_color=(0.93, 0.74, 0.47), dot=(0.6, 0.42, 0.25), scale=6.0, name='ground_toon'):
    """flat sand material in 3 bands with sparse dark speckle dots (decal look)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*mat_color, 1)
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = scale; vor.feature = 'DISTANCE_TO_EDGE' if False else 'F1'
    rmp = N.new('ShaderNodeValToRGB'); rmp.color_ramp.interpolation = 'CONSTANT'
    rmp.color_ramp.elements[0].position = 0.0; rmp.color_ramp.elements[0].color = (*dot, 1)
    rmp.color_ramp.elements[1].position = 0.12; rmp.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(vor.outputs['Distance'], rmp.inputs[0])
    # thin out the dots: only where a coarse noise is high
    noi = N.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = scale / 6
    gate = N.new('ShaderNodeMath'); gate.operation = 'GREATER_THAN'; gate.inputs[1].default_value = 0.5; L.new(noi.outputs[0], gate.inputs[0])
    mixd = N.new('ShaderNodeMix'); mixd.data_type = 'RGBA'; mixd.inputs[6].default_value = (1, 1, 1, 1)
    L.new(gate.outputs[0], mixd.inputs[0]); L.new(rmp.outputs[0], mixd.inputs[7])
    base = N.new('ShaderNodeMix'); base.data_type = 'RGBA'; base.blend_type = 'MULTIPLY'; base.inputs[0].default_value = 1.0
    L.new(rgb.outputs[0], base.inputs[6]); L.new(mixd.outputs[2], base.inputs[7])
    pr = N.new('ShaderNodeBsdfPrincipled'); L.new(base.outputs[2], pr.inputs['Base Color'])
    out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    toonify(m, shadow_tint=(0.78, 0.62, 0.66), mid=0.93, light=1.03, cuts=(0.3, 0.62), sat=1.0)
    return m

def render_setup(res=(1080, 1920), samples=16, sky_col=(0.62, 0.78, 0.92), ambient=0.25):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = samples
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'Standard'
    sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 1; sc.eevee.shadow_step_count = 6
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes
    for n in list(N): N.remove(n)
    sky = N.new('ShaderNodeBackground'); sky.inputs[0].default_value = (*sky_col, 1)
    amb = N.new('ShaderNodeBackground'); amb.inputs[0].default_value = (*sky_col, 1); amb.inputs[1].default_value = ambient
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); out = N.new('ShaderNodeOutputWorld')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(sky.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])

def deepen_shadows(ambient=0.25):
    """keep the visible sky, but light the scene with a weak ambient so the sun's cast shadows read deep"""
    w = bpy.context.scene.world; nt = w.node_tree; N = nt.nodes; L = nt.links
    out = [n for n in N if n.type == 'OUTPUT_WORLD'][0]
    if not out.inputs[0].is_linked: return
    src = out.inputs[0].links[0].from_socket
    amb = N.new('ShaderNodeBackground'); amb.inputs[0].default_value = (0.75, 0.82, 0.95, 1); amb.inputs[1].default_value = ambient
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(amb.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])

def quiet(substrs, amount=0.35, darker=0.92):
    """desaturate set materials (e.g. shrubs) so the hero is the most saturated thing on screen"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        named = any(s in m.name.lower() for s in substrs)
        for n in m.node_tree.nodes:
            if n.type == 'RGB':
                c = n.outputs[0].default_value
                if not (named or (c[1] > c[0] * 1.05 and c[1] > c[2])): continue   # any green set colour
                g = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
                n.outputs[0].default_value = tuple((c[i] + (g - c[i]) * amount) * darker for i in range(3)) + (1,)

def decals(center, radius, n=700, seed=3, col=(0.62, 0.43, 0.26), G=None, name='speck'):
    """speckle-dot decals: tiny flat dark discs on the sand (Lockopia ground dots)"""
    import random, bmesh
    rnd = random.Random(seed); me = bpy.data.meshes.new(name); bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 6.283); d = radius * math.sqrt(rnd.random()); x = center[0] + math.cos(a) * d; y = center[1] + math.sin(a) * d
        z = (G(x, y) if G else 0.0) + 0.004; r = rnd.uniform(0.008, 0.022) * (2.2 if rnd.random() < 0.08 else 1)
        ring = [bm.verts.new((x + math.cos(t * 6.283 / 7) * r, y + math.sin(t * 6.283 / 7) * r * 0.8, z)) for t in range(7)]
        bm.faces.new(ring)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; N = m.node_tree.nodes
    for x in list(N): N.remove(x)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); out = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], out.inputs[0])
    me.materials.append(m); return o

def grass_tufts(center, radius, n=60, seed=7, G=None, col=(0.42, 0.36, 0.17), name='tuft'):
    """inked dry-grass tufts: 3-5 thin blades each (Lockopia grass V marks)"""
    import random, bmesh
    rnd = random.Random(seed); me = bpy.data.meshes.new(name); bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 6.283); d = radius * math.sqrt(rnd.random()); x = center[0] + math.cos(a) * d; y = center[1] + math.sin(a) * d
        z = G(x, y) if G else 0.0; h = rnd.uniform(0.07, 0.16)
        for b in range(rnd.randint(3, 5)):
            ang = rnd.uniform(-0.6, 0.6); rot = rnd.uniform(0, 3.14); w = 0.006
            dx, dy = math.cos(rot), math.sin(rot)
            v1 = bm.verts.new((x - dx * w, y - dy * w, z)); v2 = bm.verts.new((x + dx * w, y + dy * w, z))
            v3 = bm.verts.new((x + dx * math.sin(ang) * h, y + dy * math.sin(ang) * h, z + h * math.cos(ang)))
            bm.faces.new((v1, v2, v3))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; N = m.node_tree.nodes
    for x in list(N): N.remove(x)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); out = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], out.inputs[0])
    me.materials.append(m); return o
