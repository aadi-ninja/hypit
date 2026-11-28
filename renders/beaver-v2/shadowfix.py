# applied on top of the scene for shadowed renders: rescale the toon ramp so cast shadows land in the shade band
import bpy, math
K = float(__import__('os').environ.get('TK', '0.4')); P0 = float(__import__('os').environ.get('TP0', '0.30')); P1 = P0 + 0.10
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; ramp = next((n for n in nt.nodes if n.type == 'VALTORGB'), None)
    bw = next((n for n in nt.nodes if n.type == 'RGBTOBW'), None)
    if not ramp or not bw or any(n.name == 'shk' for n in nt.nodes): continue
    mm = nt.nodes.new('ShaderNodeMath'); mm.name = 'shk'; mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = K
    nt.links.new(bw.outputs[0], mm.inputs[0]); nt.links.new(mm.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements; e[0].position = P0; e[1].position = P1
sc = bpy.context.scene
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
for l in bpy.data.lights:
    l.angle = math.radians(8); l.use_shadow_jitter = True
