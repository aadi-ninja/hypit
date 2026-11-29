# Water: river / pond / still pool. Opaque-ish blue top, see-through multiply tint on the sides (cutaway friendly),
# NO ink outline (outlines on water made stray seam lines). Ripples are a periodic field (copies at +-period) masked by
# world-y in the shader and slid on ONE global clock, so nothing ever resets at beat boundaries.
#   build('river'|'pond'|'pool', x0=-0.45, x1=1.15, y0=-1.4, y1=12.0, bed=-1.15, level=-0.8, ripples=60, col=None) -> water object
#   animate_ripples(field, frames, fps=60, speed=lambda t: 0.35)    # call once for the whole film
import bmesh, bpy, random
from common import srgb, prim, group
VARIANTS = ('river', 'pond', 'pool')

def wmat(name, alpha=0.82, col='#3aa0ec'):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = (*srgb(col), 1); mx.inputs[0].default_value = alpha
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m

def tintmat(name, col='#c8e8ff', glow='#3aa6f0', amt=0.10):
    """see-through water that multiplies what is behind it blue, with a little glow"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); ad = nt.nodes.new('ShaderNodeAddShader')
    t.inputs[0].default_value = (*srgb(col), 1); e.inputs[0].default_value = (*srgb(glow), 1); e.inputs[1].default_value = amt
    nt.links.new(t.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; m.show_transparent_back = False; return m

def ripple_mat(name, ya, yb):
    """white ripple streaks visible only for world y in [ya, yb] (masks the periodic copies)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb('#d8f1ff'), 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ')
    a = N.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = ya
    b = N.new('ShaderNodeMath'); b.operation = 'LESS_THAN'; b.inputs[1].default_value = yb
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L = nt.links
    L.new(g.outputs['Position'], sp.inputs[0]); L.new(sp.outputs[1], a.inputs[0]); L.new(sp.outputs[1], b.inputs[0])
    L.new(a.outputs[0], mm.inputs[0]); L.new(b.outputs[0], mm.inputs[1]); L.new(mm.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'DITHERED'; return m

def build(variant='river', x0=-0.45, x1=1.15, y0=-1.4, y1=12.0, bed=-1.15, level=-0.8, ripples=None, seed=4, col=None):
    """unit-height box scaled to (level - bed); set obj.scale.z to change the level. Returns the water object;
    its ripple field empty is obj['ripples'] (name) with obj['period']."""
    rnd = random.Random(seed)
    me = bpy.data.meshes.new('water_' + variant); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    for fc in bm.faces: fc.material_index = 0 if fc.normal.z > 0.5 else 1
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('water_' + variant, me); (col or bpy.context.scene.collection).objects.link(o)
    me.materials.append(wmat('wtop', 0.82 if variant != 'pool' else 0.7)); me.materials.append(tintmat('wside'))
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, bed); o.scale = (x1 - x0, y1 - y0, level - bed)
    n = ripples if ripples is not None else (60 if variant == 'river' else 30 if variant == 'pond' else 12)
    if n:
        P = min(8.8, (y1 - y0) * 0.8); fld = group('ripples_' + variant, (0, 0, level), col); fld['period'] = P
        RM = ripple_mat('ripple_' + variant, y0 + 0.02, y1)
        for i in range(n):
            x = rnd.uniform(x0 + 0.08, x1 - 0.08); y = rnd.uniform(y0, y0 + P); L = rnd.uniform(0.04, 0.12)
            for k in (-1, 0, 1):
                r = prim('plane', 'ripple', (x, y + k * P, 0.003), (0.006, L, 1), RM, col=col); r.parent = fld
        o['ripples'] = fld.name; o['period'] = P
    return o

def animate_ripples(fld, frames, fps=60, speed=lambda t: 0.35):
    """slide the ripple field on one global clock (speed(t) in m/s, 0 for still water); wraps by exactly one period"""
    P = fld['period']; off = 0.0
    for f in frames:
        off += speed((f - 1) / fps) / fps; fld.location.y = off % P; fld.keyframe_insert('location', index=1, frame=f)
    for fc in fld.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
