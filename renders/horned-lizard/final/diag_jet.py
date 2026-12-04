import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; F = lambda t: int(round(t * 30)) + 1
neck = bpy.data.objects['hawk_neck']; hk = bpy.data.objects['hawk_root']
head = set(neck.children_recursive)
body = [o for o in hk.children_recursive if o.type == 'MESH' and o not in head and not o.hide_render]
eyes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('lizard_eye')]
for f in (F(63.95), F(64.6), F(65.5), F(66.3), F(66.6)):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    face = neck.matrix_world @ Vector((0.075, 0, 0.03)); a = min((e.matrix_world.translation for e in eyes), key=lambda p: (p - face).length)
    print('f', f, 'eye', tuple(round(x, 3) for x in a), 'face', tuple(round(x, 3) for x in face), 'hawk', tuple(round(x, 3) for x in hk.matrix_world.translation), 'len %.3f' % (face - a).length)
    ab = face - a; aw = (a + face) / 2 - hk.matrix_world.translation; aw -= ab.normalized() * aw.dot(ab.normalized()); aw = aw.normalized()
    print('   away', tuple(round(x, 2) for x in aw))
    pts = [a.lerp(face, k / 12) + aw * 0.03 * 4 * (k / 12) * (1 - k / 12) for k in range(13)]
    for o in body:
        bvh = BVHTree.FromObject(o, dg); mi = o.matrix_world.inverted()
        hits = []
        for k in range(12):
            q0, q1 = mi @ pts[k], mi @ pts[k + 1]; dv = q1 - q0
            if bvh.ray_cast(q0, dv.normalized(), dv.length)[0] is not None: hits.append(k)
        if hits: print('   hit', o.name, hits)
