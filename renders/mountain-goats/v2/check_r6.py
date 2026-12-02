# r6 per-frame climb check (1.3-5.4 s), Mum vs the wall shelves:
#  - body clearance: any body vertex (hooves/pads/dewclaws excluded) inside a shelf, or closer than 0.10 m to a shelf while
#    below that shelf's top (coming from under/the side) = a fail frame;
#  - hoof contact: at stance frames (body vertical speed < 0.4 m/s and a hoof within 6 cm above a shelf top), every such
#    hoof's sole must be 0-2 cm above the top.
import bpy, bmesh, json
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
SH = []
for h in [o for o in O if o.name.startswith('facehold')]:
    bm = bmesh.new(); bm.from_mesh(h.data); bm.transform(h.matrix_world); top = max(v.co.z for v in bm.verts)   # mesh only (no ink shell)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
    SH.append((h.name, BVHTree.FromBMesh(bm), top, (min(xs), max(xs), min(ys), max(ys))))
BODY = [o for o in mum.children_recursive if o.type == 'MESH' and not any(k in o.name for k in ('hoof', 'pad', 'dewclaw'))]
HO = [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad')]
zs = {}
for f in range(F(1.25), F(5.45)): sc.frame_set(f); zs[f] = mum.matrix_world.translation.z
clear_bad = []; contact_bad = []; contact_n = 0
for f in range(F(1.3), F(5.4)):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); t = round((f - 1) / 60, 2); worst = None
    for o in BODY:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); M = o.matrix_world
        for v in list(me.vertices)[::6]:
            p = M @ v.co
            for nm, tr, top, bb in SH:
                if not (bb[0] - 0.12 < p.x < bb[1] + 0.12 and bb[2] - 0.12 < p.y < bb[3] + 0.12 and p.z < top + 0.02): continue
                loc, n, i, d = tr.find_nearest(p, 0.12)
                if loc is None: continue
                inside = (p - loc).dot(n) < 0
                if inside or (d < 0.10 and p.z < top - 0.01):
                    if worst is None or d < worst[1]: worst = (nm, round(d, 3), 'inside' if inside else 'near', o.name.split('.')[0])
        oe.to_mesh_clear()
    if worst: clear_bad.append((t,) + worst)
    vz = (zs[f + 1] - zs[f - 1]) * 30
    if abs(vz) < 0.4:
        for h in HO:
            q = min((h.matrix_world @ v.co for v in list(h.data.vertices)[::8]), key=lambda v: v.z)
            for nm, tr, top, bb in SH:
                if bb[0] - 0.03 < q.x < bb[1] + 0.03 and bb[2] - 0.03 < q.y < bb[3] + 0.03 and -0.02 < q.z - top < 0.06:
                    contact_n += 1; g = q.z - top
                    if not (-0.005 <= g <= 0.02): contact_bad.append((t, h.parent_bone, round(g * 100, 1)))
print('CHECKR6', json.dumps(dict(clearance_fail_frames=len(clear_bad), clearance_fails=clear_bad[:12], contact_samples=contact_n, contact_fails=len(contact_bad), contact_worst=sorted(contact_bad, key=lambda c: -abs(c[2]))[:10])))
