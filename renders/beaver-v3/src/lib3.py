import bpy, math, numpy as np
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
MATS = {}
SHADE = {'mode': 'hue', 'mul': 0.6, 'dark': 0.85, 'soft': False}  # look A: soft bru3D style (approved pick)
def toon(name, hexcol=None, emit=False, use_attr=False, shade=(0.60, 0.58, 0.72)):
    """cel shader: base colour (or the 'zone' colour attribute) * [shadow tint .. 1] by light"""
    key = name
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    if use_attr:
        a = N.new('ShaderNodeVertexColor'); a.layer_name = 'zone'; base = a.outputs[0]
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*srgb(hexcol), 1); base = rgb.outputs[0]
    if emit:
        L.new(base, em.inputs[0])
    else:
        d = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); bw = N.new('ShaderNodeRGBToBW')
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.4
        ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'EASE' if SHADE['soft'] else 'CONSTANT'
        e = ramp.color_ramp.elements; e[0].position = 0.33; e[1].position = 0.37 if SHADE['soft'] else 0.35
        L.new(d.outputs[0], s2r.inputs[0]); L.new(s2r.outputs[0], bw.inputs[0]); L.new(bw.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], ramp.inputs[0])
        if SHADE['mode'] == 'tint':
            e[0].color = (*shade, 1); e[1].color = (1, 1, 1, 1)
            mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
            L.new(base, mul.inputs[6]); L.new(ramp.outputs[0], mul.inputs[7]); L.new(mul.outputs[2], em.inputs[0])
        else:   # 'hue': shadow is the same hue, darker and richer (base * base), like bru3D's cel shadows
            e[0].color = (0, 0, 0, 1); e[1].color = (1, 1, 1, 1)
            sq = N.new('ShaderNodeMix'); sq.data_type = 'RGBA'; sq.blend_type = 'MULTIPLY'; sq.inputs['Factor'].default_value = SHADE['mul']
            L.new(base, sq.inputs[6]); L.new(base, sq.inputs[7])
            dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
            dk.inputs[7].default_value = (SHADE['dark'],) * 3 + (1,); L.new(sq.outputs[2], dk.inputs[6])
            if SHADE.get('bands3'):   # Lockopia look (hamster v5): 3 hard bands = shadow (tinted), mid, lit
                ramp.color_ramp.interpolation = 'CONSTANT'; e[0].position = 0.0; e[1].position = 0.42
                em_ = e.new(0.3); em_.color = (0.5, 0.5, 0.5, 1)
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
            L.new(ramp.outputs[0], mx.inputs['Factor']); L.new(dk.outputs[2], mx.inputs[6]); L.new(base, mx.inputs[7]); L.new(mx.outputs[2], em.inputs[0])
    L.new(em.outputs[0], out.inputs[0])
    MATS[key] = m; return m
def ink_mat(hexcol='#2a201c'):
    if 'ink' in MATS: return MATS['ink']
    m = bpy.data.materials.new('ink'); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb(hexcol), 1)
    lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); nt.links.new(e.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0]); m.use_backface_culling = True; m.use_transparent_shadow = True
    try: m.use_backface_culling_shadow = True
    except Exception: pass
    MATS['ink'] = m; return m
def outline(o, width):
    """inverted-hull ink line, drawn by the GPU (no Freestyle)"""
    o.data.materials.append(ink_mat())
    s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = width; s.offset = 1.0; s.use_flip_normals = True
    s.use_rim = False; s.material_offset = len(o.data.materials) - 1
    return o
def mesh_from(name, v, f, mat, zone=None, palette=None, smooth=True, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if zone is not None:
        ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'POINT')
        cols = np.array([(*srgb(palette[z]), 1) for z in range(len(palette))], np.float32)[zone]
        ca.data.foreach_set('color', cols.ravel())
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
    return o
def prim(kind, name, loc, scale, mat, rot=(0, 0, 0), **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(mat)
    if kind in ('uv_sphere', 'cylinder', 'cone', 'ico_sphere'): bpy.ops.object.shade_smooth()
    return o
def scene_setup(res=(1080, 1920), samples=16, shadows=True, sky='#7fc4f0'):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = res; sc.eevee.taa_render_samples = samples
    sc.view_settings.view_transform = 'Standard'; sc.render.use_freestyle = False
    sc.eevee.use_shadows = shadows; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb(sky), 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8); sun.use_shadow_jitter = True
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(45), math.radians(15), math.radians(-35)); sc.collection.objects.link(so)
    return sc
def camera(loc, target, lens=50):
    cam = bpy.data.cameras.new('cam'); cam.lens = lens; co = bpy.data.objects.new('cam', cam); bpy.context.scene.collection.objects.link(co)
    t = bpy.data.objects.new('tgt', None); bpy.context.scene.collection.objects.link(t); t.location = target
    c = co.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    co.location = loc; bpy.context.scene.camera = co
    return co, t
def key_outlines(frames, px=3.6, only=None):
    """keep ink lines ~px pixels wide whatever the camera distance (keys solidify thickness per frame);
    only: restrict to these objects (e.g. re-key one character for the camera that films it)"""
    sc = bpy.context.scene; cam = sc.camera
    objs = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers and (only is None or o in only)]
    for f in frames:
        sc.frame_set(f)
        cw = cam.matrix_world.translation; lens = cam.data.lens; sw = cam.data.sensor_width
        resx = max(sc.render.resolution_x, sc.render.resolution_y)
        for o in objs:
            if o.parent is not None and o.parent.type == 'ARMATURE': d = (o.parent.matrix_world.translation - cw).length
            else:                                  # big set meshes have their origin at the world origin: use the nearest point of the bounding box
                from mathutils import Vector as _V
                W = [o.matrix_world @ _V(c) for c in o.bound_box]
                q = _V([min(max(cw[i], min(v[i] for v in W)), max(v[i] for v in W)) for i in range(3)])
                d = max((q - cw).length, 1.0)
            w = o.get('ink_px', px) * d * sw / lens / resx       # per-object width (dense grass: 1 px, or the blades merge into a dark wall)
            sc_ = max(o.matrix_world.to_scale()); m = o.modifiers['ink']; m.thickness = w / max(sc_, 1e-6)
            m.keyframe_insert('thickness', frame=f)
