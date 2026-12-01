# Targeted rock holds: at the listed (time, hoof bone) spots where Mum stands with a hoof past the ledge edge, add a small
# knob of ledge rock with its top at the sole, growing back into the nearest rock (or into the cliff, +y).
#   blender -b film_p.blend --python holds2_v3.py -- [save]
import bpy, bmesh, sys, math, random
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def ground(p, up=0.25, dist=3.0):
    dg = bpy.context.evaluated_depsgraph_get(); o = p + V3((0, 0, up))
    for _ in range(30):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=dist)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h
    return None
def hoof(bone): return [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == bone][0]
def sole(h):
    pts = [h.matrix_world @ V3(c) for c in h.bound_box]; pad = O.get(h.get('pad', ''))
    if pad: pts += [pad.matrix_world @ V3(c) for c in pad.bound_box]
    return V3((sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), min(p.z for p in pts)))
SPOTS = [(10.5, 'fpR'), (10.5, 'hpR'), (13.5, 'fpR'), (13.5, 'hpR'), (19.0, 'fpR'), (24.0, 'fpR'), (40.0, 'hpL'), (13.5, 'fpL'), (13.5, 'hpL')]
random.seed(11); made = []; ref = O['ledge.003'] if 'ledge.003' in O else None
for t, bone in SPOTS:
    sc.frame_set(F(t)); h = hoof(bone); p = sole(h); g = ground(p); gap = p.z - g[1].z if g else 9
    if gap <= 0.012 or any((p - q).length < 0.04 for q in made): continue
    best = None
    for k in range(12):
        a = 2 * math.pi * k / 12
        for r in (0.05, 0.1, 0.16, 0.24, 0.32):
            gg = ground(p + V3((math.cos(a) * r, math.sin(a) * r, 0)), up=0.08, dist=0.4)
            if gg and gg[1].z > p.z - 0.25 and (best is None or r < best[0]): best = (r, gg)
    if best: d = best[1][1] - p; d.z = 0; src = best[1][4]
    else: d = V3((0, 0.2, 0)); src = ref
    L = max(0.08, d.length + 0.06); ang = math.atan2(d.y, d.x)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co.x *= L * 0.55; v.co.y *= 0.06; v.co.z *= 0.055
        v.co += V3((random.uniform(-1, 1) * 0.006, random.uniform(-1, 1) * 0.006, random.uniform(-1, 1) * 0.004))
        if v.co.z > 0.035: v.co.z = 0.035 + (v.co.z - 0.035) * 0.2
    me = bpy.data.meshes.new('hold'); bm.to_mesh(me); bm.free()
    for m in (src.data.materials if src else []): me.materials.append(m)
    o = bpy.data.objects.new('hold', me); sc.collection.objects.link(o); o['kind'] = 'set'
    o.rotation_euler = (0, 0, ang); o.location = p + V3((math.cos(ang), math.sin(ang), 0)) * (L * 0.55 - 0.035) - V3((0, 0, 0.037))
    if src:
        sm_ = [m for m in src.modifiers if m.type == 'SOLIDIFY']
        if sm_: md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = sm_[0].thickness * 0.5; md.material_offset = sm_[0].material_offset; md.use_flip_normals = sm_[0].use_flip_normals; md.offset = sm_[0].offset
    made.append(p.copy())
    bpy.context.view_layer.update(); g2 = ground(sole(h)); print('HOLD2 %.1fs %s gap %.3f -> %.3f' % (t, bone, gap, sole(h).z - g2[1].z if g2 else 9))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
