import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; F = lambda t: int(round(t * 30)) + 1
neck = bpy.data.objects['hawk_neck']; hk = bpy.data.objects['hawk_root']; head = set(neck.children_recursive)
body = [o for o in hk.children_recursive if o.type == 'MESH' and o not in head and not o.hide_render]
eyes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('lizard_eye')]
BOW = Vector((0.042, 0, 0.042))
for f in (F(64.0), F(65.0), F(66.2)):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    b = neck.matrix_world @ Vector((0.075, 0, 0.03)); a = min((e.matrix_world.translation for e in eyes), key=lambda p: (p - b).length)
    ab = b - a; aw = hk.matrix_world.to_3x3().normalized() @ BOW; aw -= ab.normalized() * aw.dot(ab.normalized())
    pts = [a.lerp(b, k / 12) + aw * 4 * (k / 12) * (1 - k / 12) for k in range(13)]
    print('f', f, 'eye', tuple(round(x, 3) for x in a), 'face', tuple(round(x, 3) for x in b), 'root', tuple(round(x, 3) for x in hk.matrix_world.translation))
    for o in body:
        bvh = BVHTree.FromObject(o, dg); mi = o.matrix_world.inverted(); hits = []
        for k in range(12):
            q0, q1 = mi @ pts[k], mi @ pts[k + 1]; dv = q1 - q0
            r = bvh.ray_cast(q0, dv.normalized(), dv.length)
            if r[0] is not None: hits.append((k, tuple(round(x, 3) for x in (o.matrix_world @ r[0]))))
        if hits: print('   hit', o.name, hits[:4])
