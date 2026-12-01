# Shot 17 ("That's the dewclaw"): hold on the NEAR hind leg's dug-in dewclaws (HR, camera side), steady and slightly low.
import bpy, sys
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']; cam = sc.camera; tgt = cam.constraints[0].target
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
o = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hmR'][0]
def cen():
    d_ = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(d_); me = oe.to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return sum(P, V3()) / len(P)
A, B = F(33.3), F(35.22); P = {}
for f in range(A - 30, B + 31): sc.frame_set(f); P[f] = cen()
sc.frame_set(F(34.2)); fw = mum.matrix_world.to_3x3() @ V3((1, 0, 0)); fw.z = 0; fw.normalize(); side = V3((fw.y, -fw.x, 0))
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a_, f): return V3([c.evaluate(f) for c in a_.fcurves if c.data_path == 'location'][:3])
K = {}
for f in range(A, B + 1):
    t = (f - 1) / 60; k = 30; p = sum((P[j] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
    c = p + side * 0.5 + fw * 0.08 + V3((0, 0, 0.06)); g = p + V3((0, 0, 0.02)); e = sm((t - 33.3) / 0.45) * sm((35.22 - t) / 0.3)
    K[f] = (ev(ac, f).lerp(c, e), ev(at, f).lerp(g, e))
for f, (c, g) in K.items(): cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
dg = bpy.context.evaluated_depsgraph_get(); occ = 0; n = 0
for f in range(F(33.8), B, 12):
    sc.frame_set(f); c = cam.matrix_world.translation; q = cen(); v = q - c; h = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), c, v.normalized(), distance=v.length - 0.012); n += 1
    occ += 1 if (h[0] and not h[4].name.startswith('mum_dewclaw')) else 0
print('DEW17 occluded %d/%d' % (occ, n))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
