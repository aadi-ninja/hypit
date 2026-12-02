# r5: the six small rock holds up the wall (same list as build_film_v3.FACE_HOLDS), as ledge rock knobs sticking out of
# the face with their top at the hold height. Runs on any film blend (the rebuilt one and the accepted ones for later shots).
#   blender -b X.blend --python add_face_holds.py -- [save]
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects
HOLDS = [(-0.65, 1.45), (0.3, 1.65), (0.85, 1.85), (1.4, 2.05), (1.95, 2.05)]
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
            if not n.startswith('mountainside'): o = h[1] + V3((0, 1e-3, 0)); h = sc.ray_cast(dg, o, V3((0, 1, 0)), distance=8.0); continue   # the wall itself only
            return h[1].y, h[4]
    return None, None
random.seed(21); made = []
src = O.get('ledge.001') or O.get('ledge.003') or [o for o in O if o.name.startswith('ledge')][0]
def _wallat(x, z):
    for dz in (0.0, 0.08, -0.12, 0.18):
        y, hit = wall_y(x, z + dz)
        if y is not None: return y
    return None
_prev = (-0.55, 0.0); BODY = []
for x, z in HOLDS:                                       # same body line as build_film_v3 (>= 0.45 m off the wall over each bound)
    ws = [_wallat(_prev[0] + (x - _prev[0]) * u, _prev[1] + (z - _prev[1]) * u + 1.0 * 0.28 * u * (1 - u) + dz) for u in (0.25, 0.5, 0.75, 1.0) for dz in (0.15, 0.45)]
    BODY.append(min(w for w in ws if w is not None) - 0.45); _prev = (x, z)
for i, (x, z) in enumerate(HOLDS):
    yw = _wallat(x, z - 0.02)
    if yw is None: print('NO WALL at', x, z); continue
    y0, y1 = BODY[i] - 0.16, yw + 0.05; yc = (y0 + y1) / 2; hy = (y1 - y0) / 2
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co.x *= 0.16; v.co.y *= hy; v.co.z *= 0.08
        v.co += V3((random.uniform(-1, 1) * 0.012, random.uniform(-1, 1) * 0.012, random.uniform(-1, 1) * 0.006))
        if v.co.z > 0.05: v.co.z = 0.05 + (v.co.z - 0.05) * 0.15          # a flat-ish top
    me = bpy.data.meshes.new('facehold'); bm.to_mesh(me); bm.free()
    for m in src.data.materials: me.materials.append(m)
    o = bpy.data.objects.new('facehold', me); sc.collection.objects.link(o); o['kind'] = 'set'
    o.location = (x, yc, z - 0.0525)
    sm_ = [m for m in src.modifiers if m.type == 'SOLIDIFY']
    if sm_: md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = sm_[0].thickness * 0.5; md.material_offset = sm_[0].material_offset; md.use_flip_normals = sm_[0].use_flip_normals; md.offset = sm_[0].offset
    for pl in me.polygons: pl.material_index = 0
    made.append((x, round(BODY[i], 3), round(yw, 3), z))
print('FACEHOLDS (x, body_y, wall_y, z)', made)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
