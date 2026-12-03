"""v9 render cost: the dense mangrove set is ~14.6k separate inked objects; each Blender render job needed ~7 GB and v8's speed
dropped 4x. Once the film's per-object work is done (line of sight, ink widths), join the STATIC set into a few meshes:
same materials + similar ink width + same 2 m area -> one object."""
import bpy, math, time
def merge_static_set(cell=2.0, ratio=1.25, log=print):
    t0 = time.time(); groups = {}
    # canopy clumps carry a DISPLACE: bake it into the mesh first (one scene evaluation for all of them), keep only the ink
    disp = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.get('kind') in ('set', 'water_fx') and not o.animation_data
            and o.data.users == 1 and any(m.type == 'DISPLACE' for m in o.modifiers)]
    for o in disp:
        for m in o.modifiers:
            if m.type == 'SOLIDIFY': m.show_render = m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get()
    for o in disp:
        old = o.data; o.data = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        bpy.data.meshes.remove(old)
        for m in [m for m in o.modifiers if m.type == 'DISPLACE']: o.modifiers.remove(m)
        for m in o.modifiers: m.show_render = m.show_viewport = True
    log('MERGE SET: baked %d displaced clumps in %.1f s' % (len(disp), time.time() - t0))
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or o.get('kind') not in ('set', 'water_fx') or o.animation_data or o.parent or o.children or o.data.users != 1: continue
        if o.data.shape_keys or any(m.type not in ('SOLIDIFY', 'DISPLACE') for m in o.modifiers): continue
        ink = o.modifiers.get('ink')
        if any(m.type == 'SOLIDIFY' and m.name != 'ink' for m in o.modifiers): continue
        sc_ = max(o.matrix_world.to_scale())
        w = ink.thickness * sc_ if ink else 0.0
        mats = tuple(m.name if m else '' for m in o.data.materials)
        c = o.matrix_world.translation
        key = (mats, round(math.log(w, ratio)) if w > 0 else None, ink.material_offset if ink else None,
               bool(o.visible_shadow), o.get('kind'), int(c.x // cell), int(c.y // cell))
        groups.setdefault(key, []).append((o, w))
    n0 = sum(len(v) for v in groups.values()); out = 0
    for key, lst in groups.items():
        objs = [o for o, _ in lst]
        for o in objs:
            o.data.transform(o.matrix_world); o.matrix_world.identity()
        if len(objs) > 1:
            a = objs[0]
            with bpy.context.temp_override(active_object=a, object=a, selected_objects=objs, selected_editable_objects=objs):
                bpy.ops.object.join()
        else: a = objs[0]
        if key[1] is not None: a.modifiers['ink'].thickness = sum(w for _, w in lst) / len(lst)
        out += 1
    log('MERGE SET: %d objects -> %d in %.1f s' % (n0, out, time.time() - t0))
