import bpy, sys, os, math
sys.path.insert(0, r'C:\Users\Mohith Raj\Downloads\renders\horned-lizard\hypit\renders\library\rigs'); sys.path.insert(0, r'C:\Users\Mohith Raj\Downloads\renders\horned-lizard\hypit\renders\library')
os.environ['LOOK_B'] = '1'
import bird
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; F = lambda t: int(round(t * 30)) + 1
hk = bpy.data.objects['hawk_root']; P = bird.parts(hk); neck = P['neck']; head = set(neck.children_recursive)
body = [o for o in hk.children_recursive if o.type == 'MESH' and o not in head and not o.hide_render and o.name in ('hawk_body', 'hawk_fcoat_body')]

eyes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('lizard_eye')]
f = F(64.6); sc.frame_set(f)
ank0 = (P['ankL'].matrix_world.translation + P['ankR'].matrix_world.translation) / 2
face0 = neck.matrix_world @ Vector((0.075, 0, 0.03)); eye0 = min((e.matrix_world.translation for e in eyes), key=lambda p: (p - face0).length)
off = eye0 - ank0; loc = hk.matrix_world.translation.copy(); hd = hk.rotation_euler.z
print('eye-ankle offset', tuple(round(x, 3) for x in off))
for legs in (1.3, 1.6, 1.9, 2.2):
    for lp in (0.9, 1.2, 1.5, 1.8):
        for pt in (-0.25, 0.1, 0.4):
            bird.pose(hk, f, tuple(loc), heading=hd, pitch=pt, flap=0.0, amp=0.0, spread=1.0, legs=legs, grip=1.0, look=(0.0, lp), fan=0.9)
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            ank = (P['ankL'].matrix_world.translation + P['ankR'].matrix_world.translation) / 2; a = ank + off
            b = neck.matrix_world @ Vector((0.075, 0, 0.03))
            pts = [a.lerp(b, k / 12) + Vector((0, 0, 0.03 * 4 * (k / 12) * (1 - k / 12))) for k in range(13)]
            nh = 0; mind = 9
            for o in body:
                bvh = BVHTree.FromObject(o, dg); mi = o.matrix_world.inverted()
                for k in range(12):
                    q0, q1 = mi @ pts[k], mi @ pts[k + 1]; dv = q1 - q0
                    if bvh.ray_cast(q0, dv.normalized(), dv.length)[0] is not None: nh += 1
                for k in range(1, 12):
                    h = bvh.find_nearest(mi @ pts[k])
                    if h[0] is not None: mind = min(mind, (o.matrix_world @ h[0] - pts[k]).length)
            print('legs %.1f look %.1f pitch %.2f  hits %d  minclear %.3f  len %.3f' % (legs, lp, pt, nh, mind, (b - a).length))
