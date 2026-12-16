import bpy, sys
p = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=p)
print('=== FILE', p)
for o in bpy.data.objects:
    d = o.dimensions
    extra = ''
    if o.type == 'MESH':
        extra = 'verts=%d faces=%d mats=%s mods=%s' % (len(o.data.vertices), len(o.data.polygons), [m.name for m in o.data.materials if m], [m.type for m in o.modifiers])
    if o.type == 'ARMATURE':
        extra = 'bones=%d: %s' % (len(o.data.bones), [b.name for b in o.data.bones][:80])
    print('OBJ', o.name, o.type, 'parent=', o.parent.name if o.parent else None, 'dims=(%.3f,%.3f,%.3f)' % tuple(d), 'loc=', tuple(round(v,3) for v in o.location), 'rot=', tuple(round(v,3) for v in o.rotation_euler), 'scale=', tuple(round(v,3) for v in o.scale), extra)
for a in bpy.data.actions:
    print('ACTION', a.name, 'frames', tuple(a.frame_range), 'fcurves', len(a.fcurves))
for m in bpy.data.materials:
    nodes = [n.type for n in m.node_tree.nodes] if m.use_nodes else []
    print('MAT', m.name, nodes)
for i in bpy.data.images:
    print('IMG', i.name, tuple(i.size))
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        print('SHAPEKEYS', o.name, [k.name for k in o.data.shape_keys.key_blocks])
