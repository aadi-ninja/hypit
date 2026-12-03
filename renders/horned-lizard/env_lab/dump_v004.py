import bpy, json
sc = bpy.context.scene; out = {}
for t in (18.85, 55.1, 61.3, 65.6):
    f = int(round(t * 30)) + 1; sc.frame_set(f); c = sc.camera
    L = next(o for o in bpy.data.objects if o.name.startswith('lizard') and o.type == 'ARMATURE'); H = bpy.data.objects.get('hawk_root') or bpy.data.objects.get('hawk')
    out[str(t)] = dict(f=f, cam=[list(r) for r in c.matrix_world], lens=c.data.lens, liz=list(L.matrix_world.translation), liz_rz=L.matrix_world.to_euler().z,
                       hawk=list(H.matrix_world.translation) if H else None)
json.dump(out, open(r'C:/Users/Mohith Raj/Downloads/renders/horned-lizard/env_work/v004_cams.json', 'w'), indent=1); print('DUMPED')
