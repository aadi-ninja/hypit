# r5: the six small rock holds up the wall (same list as build_film_v3.FACE_HOLDS), as ledge rock knobs sticking out of
# the face with their top at the hold height. Runs on any film blend (the rebuilt one and the accepted ones for later shots).
#   blender -b X.blend --python add_face_holds.py -- [save]
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects
HOLDS = [(-0.6, 1.25), (0.3, 1.6), (0.85, 1.85), (1.4, 2.05), (1.95, 2.05)]
for o in [o for o in O if o.name.startswith('facehold')]: bpy.data.objects.remove(o)
dg = bpy.context.evaluated_depsgraph_get()
def wall_y(x, z):        # first rock surface met going +y (toward the cliff) at (x, z)
    for y0 in (-3.0, -2.0, -1.0):
        o = V3((x, y0, z)); h = sc.ray_cast(dg, o, V3((0, 1, 0)), distance=8.0)
        for _ in range(12):
            if not h[0]: break
            n = h[4].name.lower()
            if n.startswith(('mum', 'kid', 'leopard', 'wolf', 'goat2')) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'mist', 'cloud', 'tree', 'pine')):
                o = h[1] + V3((0, 1e-3, 0)); h = sc.ray_cast(dg, o, V3((0, 1, 0)), distance=8.0); continue
            return h[1].y, h[4]
    return None, None
random.seed(21); made = []
src = O.get('ledge.001') or O.get('ledge.003') or [o for o in O if o.name.startswith('ledge')][0]
for i, (x, z) in enumerate(HOLDS):
    y = None
    for dz in (-0.02, 0.08, -0.12, 0.18):
        y, hit = wall_y(x, z + dz)
        if y is not None: break
    if y is None: print('NO WALL at', x, z); continue
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co.x *= 0.13; v.co.y *= 0.16; v.co.z *= 0.07
        v.co += V3((random.uniform(-1, 1) * 0.01, random.uniform(-1, 1) * 0.01, random.uniform(-1, 1) * 0.006))
        if v.co.z > 0.045: v.co.z = 0.045 + (v.co.z - 0.045) * 0.2
    me = bpy.data.meshes.new('facehold'); bm.to_mesh(me); bm.free()
    for m in src.data.materials: me.materials.append(m)
    o = bpy.data.objects.new('facehold', me); sc.collection.objects.link(o); o['kind'] = 'set'
    o.location = (x, y - 0.06, z - 0.047)
    sm_ = [m for m in src.modifiers if m.type == 'SOLIDIFY']
    if sm_: md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = sm_[0].thickness * 0.5; md.material_offset = sm_[0].material_offset; md.use_flip_normals = sm_[0].use_flip_normals; md.offset = sm_[0].offset
    for pl in me.polygons: pl.material_index = 0
    made.append((x, round(y, 3), z))
print('FACEHOLDS', made)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
