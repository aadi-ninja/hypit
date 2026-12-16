# Shared helpers for the asset library: look-A toon shader + ink outline (from beaver v3 lib3.py),
# fast bmesh primitives (no bpy.ops scene updates), collections, a global-clock helper.
import bpy, bmesh, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', 'beaver-v3', 'src')))
from lib3 import srgb, toon, outline, MATS, SHADE          # noqa: E402  (look A: SHADE hue 0.6/0.85)

def coll(name, parent=None):
    """get or create a collection (linked under parent or the scene)"""
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent.children if parent else bpy.context.scene.collection.children
    if c.name not in par: par.link(c)
    return c

def prim(kind, name, loc, scale, mat, rot=(0, 0, 0), col=None, **kw):
    """fast primitive with the same defaults as bpy.ops.mesh.primitive_*_add"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    if kind == 'cylinder': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=kw.get('vertices', 24), radius1=1, radius2=1, depth=2)
    elif kind == 'cone': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=kw.get('vertices', 24), radius1=1, radius2=0, depth=2)
    elif kind == 'ico_sphere': bmesh.ops.create_icosphere(bm, subdivisions=kw.get('subdivisions', 2), radius=1)
    elif kind == 'uv_sphere': bmesh.ops.create_uvsphere(bm, u_segments=kw.get('segments', 24), v_segments=kw.get('ring_count', 12), radius=1)
    elif kind == 'cube': bmesh.ops.create_cube(bm, size=2)
    elif kind == 'plane':
        vs = [bm.verts.new(c) for c in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]; bm.faces.new(vs)
    elif kind == 'torus':
        R, r, u, v = kw.get('major_radius', 1.0), kw.get('minor_radius', 0.25), kw.get('major_segments', 32), kw.get('minor_segments', 8)
        rings = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                  for b in [2 * math.pi * j / v for j in range(v)]] for a in [2 * math.pi * i / u for i in range(u)]]
        for i in range(u):
            for j in range(v): bm.faces.new((rings[i][j], rings[(i + 1) % u][j], rings[(i + 1) % u][(j + 1) % v], rings[i][(j + 1) % v]))
    bm.to_mesh(me); bm.free()
    if kind in ('uv_sphere', 'cylinder', 'cone', 'ico_sphere', 'torus'):
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale; me.materials.append(mat); return o

def disp(o, strength, size):
    """cloud-noise displacement for organic blobs (leaves, rocks, mud)"""
    t = bpy.data.textures.new('n', 'CLOUDS'); t.noise_scale = size; t.noise_depth = 2
    m = o.modifiers.new('d', 'DISPLACE'); m.texture = t; m.strength = strength; m.mid_level = 0.5; return o

def box(name, x0, x1, y0, y1, z0, z1, mats, col=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    for m in mats: me.materials.append(m)
    return o

def group(name, loc=(0, 0, 0), col=None):
    """empty that parents an asset; children are built around the origin, so move/rotate/scale the group"""
    e = bpy.data.objects.new(name, None); (col or bpy.context.scene.collection).objects.link(e); e.location = loc; return e

def parent_all(objs, g):
    for o in objs: o.parent = g
    return g

def vis(o, f, on):
    o.hide_render = not on; o.hide_viewport = not on
    o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)

def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def toon_base(name, make_base):
    """lib3 cel shader with a computed base colour socket (used for soil bands, gradients)"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); base = make_base(nt)
    d = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); bw = N.new('ShaderNodeRGBToBW')
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.4
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements; e[0].position = 0.33; e[1].position = 0.35; e[0].color = (0, 0, 0, 1); e[1].color = (1, 1, 1, 1)
    L.new(d.outputs[0], s2r.inputs[0]); L.new(s2r.outputs[0], bw.inputs[0]); L.new(bw.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], ramp.inputs[0])
    sq = N.new('ShaderNodeMix'); sq.data_type = 'RGBA'; sq.blend_type = 'MULTIPLY'; sq.inputs['Factor'].default_value = SHADE['mul']
    L.new(base, sq.inputs[6]); L.new(base, sq.inputs[7])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    dk.inputs[7].default_value = (SHADE['dark'],) * 3 + (1,); L.new(sq.outputs[2], dk.inputs[6])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    L.new(ramp.outputs[0], mx.inputs['Factor']); L.new(dk.outputs[2], mx.inputs[6]); L.new(base, mx.inputs[7]); L.new(mx.outputs[2], em.inputs[0])
    L.new(em.outputs[0], out.inputs[0]); MATS[name] = m; return m
