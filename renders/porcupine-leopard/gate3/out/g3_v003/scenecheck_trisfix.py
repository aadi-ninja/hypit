"""scenecheck.py: static checks on a .blend before anything is rendered (Gates 3, 4, 5).

Run inside Blender (render PC):
    blender.exe -b scene.blend --python scenecheck.py -- --out DIR [--frame 1] [--tol 0.002]

Checks
  coplanar   Two different visible meshes have faces lying in the same plane and overlapping
             (gap under --tol metres, normals parallel). That is what flickers green/brown in motion
             (prairie-dog mound cut face on the soil cut face). Offset one surface by a few mm.
  helpers    Objects tagged kind=helper, or named like cutter/level/proxy/bool, that are visible in
             renders or the viewport (viewport renders show them: the blue rain rods).
  old_assets Leaf-disc "lollipop" branches or anything whose name matches --banned.
  sky_gap    Optional: with --ground NAME, camera views (every --cam-step frames) whose bottom
             corners miss the ground (sky below the horizon).
Output: DIR/scenecheck.json and DIR/scenecheck.txt. Exit code 1 on any finding (critic decides on
each coplanar pair: list it in the report even when it is hidden by other geometry).
"""
import bpy, bmesh, json, os, sys, re, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None, cast=str):
    if name in argv:
        return cast(argv[argv.index(name) + 1])
    return default


OUT = arg('--out', 'scenecheck_out')
FRAME = arg('--frame', None, int)
TOL = arg('--tol', 0.002, float)          # 2 mm
ANG = math.radians(arg('--angle', 2.0, float))
BANNED = arg('--banned', r'lollipop|leafdisc|leaf_disc', str)
GROUND = arg('--ground', None)
CAM_STEP = arg('--cam-step', 30, int)
MAX_PAIRS = arg('--max-pairs', 200, int)
os.makedirs(OUT, exist_ok=True)

sc = bpy.context.scene
if FRAME is not None:
    sc.frame_set(FRAME)
dg = bpy.context.evaluated_depsgraph_get()

def bm_from_tris(me):
    """g3_v003 local copy: bmesh.from_mesh crashes Blender 4.2.3 (access violation) on the quills and
    leopard body meshes, so the bmesh is built from the mesh's triangles in Python instead."""
    bm = bmesh.new()
    co = [0.0] * (len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    vs = [bm.verts.new(co[i:i + 3]) for i in range(0, len(co), 3)]
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        try:
            bm.faces.new([vs[k] for k in t.vertices])
        except ValueError:
            pass
    return bm


HELPER_RX = re.compile(r'cutter|level_?box|proxy|helper|bool|_cut\b|collider', re.I)


def kind(o):
    k = o.get('kind') if hasattr(o, 'get') else None
    if k:
        return str(k)
    if HELPER_RX.search(o.name):
        return 'helper'
    return ''


def visible(o):
    return not o.hide_render and o.visible_get()


# ---- helpers / old assets
helpers, old = [], []
for o in sc.objects:
    vis_r = not o.hide_render
    vis_v = o.visible_get()
    if kind(o) == 'helper' and (vis_r or vis_v):
        helpers.append({'object': o.name, 'render_visible': vis_r, 'viewport_visible': vis_v})
    if re.search(BANNED, o.name, re.I) and (vis_r or vis_v):
        old.append(o.name)

# ---- coplanar overlapping faces between different objects
meshes = []
for o in sc.objects:
    if o.type != 'MESH' or not visible(o) or kind(o) in ('helper', 'fx'):
        continue
    if o.name.endswith(('_ink', '_outline', '_hull')) or 'outline' in o.name.lower():
        continue  # inverted-hull outline shells sit on their body by design
    ev = o.evaluated_get(dg)
    try:
        me = ev.to_mesh()
    except RuntimeError:
        continue
    if me is None or len(me.polygons) == 0:
        ev.to_mesh_clear()
        continue
    bm = bm_from_tris(me)
    bm.transform(o.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    meshes.append({'name': o.name, 'bm': bm, 'tree': tree, 'lo': lo, 'hi': hi})
    ev.to_mesh_clear()


def boxes_touch(a, b, pad):
    return all(a['lo'][i] - pad <= b['hi'][i] and b['lo'][i] - pad <= a['hi'][i] for i in range(3))


def coplanar_hits(a, b):
    """Sample face centres of a; for each, look for a face of b within TOL with a parallel normal."""
    hits, area = [], 0.0
    for f in a['bm'].faces:
        if f.calc_area() < 1e-6:
            continue
        c = f.calc_center_median()
        loc, nrm, idx, dist = b['tree'].find_nearest(c, TOL)
        if loc is None:
            continue
        if f.normal.dot(nrm) < math.cos(ANG):  # same facing only: back-to-back caps never show
            continue
        # the nearest point must lie (nearly) on the face plane, not on an edge brushing past
        if abs((c - loc).dot(f.normal)) > TOL:
            continue
        hits.append(tuple(round(x, 3) for x in c))
        area += f.calc_area()
    return hits, area


pairs = []
for i in range(len(meshes)):
    for j in range(i + 1, len(meshes)):
        a, b = meshes[i], meshes[j]
        if not boxes_touch(a, b, TOL):
            continue
        h1, ar1 = coplanar_hits(a, b)
        h2, ar2 = coplanar_hits(b, a)
        ar = max(ar1, ar2)
        if ar > 1e-4:  # at least 1 cm^2 of shared plane
            pairs.append({'a': a['name'], 'b': b['name'], 'shared_area_m2': round(ar, 5),
                          'sample_points': (h1 or h2)[:5]})
pairs.sort(key=lambda p: -p['shared_area_m2'])

# ---- sky below the horizon (optional)
sky = []
if GROUND and GROUND in sc.objects and sc.camera:
    g = sc.objects[GROUND]
    ge = g.evaluated_get(dg)
    gm = ge.to_mesh()
    gb = bmesh.new(); gb.from_mesh(gm); gb.transform(g.matrix_world)
    gt = BVHTree.FromBMesh(gb)
    ge.to_mesh_clear()
    for fr in range(sc.frame_start, sc.frame_end + 1, CAM_STEP):
        sc.frame_set(fr)
        cam = sc.camera
        frame = cam.data.view_frame(scene=sc)
        mw = cam.matrix_world
        origin = mw.translation
        for corner in (frame[1], frame[2]):  # bottom corners (view_frame order: TR, BR, BL, TL)
            d = (mw @ corner - origin).normalized()
            if gt.ray_cast(origin, d, 10000)[0] is None:
                sky.append(fr)
                break

res = {'blend': bpy.data.filepath, 'frame': sc.frame_current, 'tol_m': TOL,
       'coplanar': pairs[:MAX_PAIRS], 'helpers_visible': helpers, 'old_assets': old, 'sky_gap_frames': sky}
res['fails'] = {'coplanar': len(pairs), 'helpers': len(helpers), 'old_assets': len(old), 'sky_gap': len(sky)}
res['pass'] = not any(res['fails'].values())
json.dump(res, open(os.path.join(OUT, 'scenecheck.json'), 'w'), indent=1)
lines = [f'SCENECHECK {os.path.basename(bpy.data.filepath)}  frame {sc.frame_current}  {"PASS" if res["pass"] else "FAIL"}',
         f'  coplanar   {len(pairs)} object pairs share a surface (z-fight / flicker risk)']
lines += [f'     {p["a"]}  <->  {p["b"]}  {p["shared_area_m2"] * 1e4:.0f} cm2  e.g. {p["sample_points"][:1]}' for p in pairs[:25]]
lines += [f'  helpers    {len(helpers)} visible: {[h["object"] for h in helpers][:15]}',
          f'  old_assets {len(old)}: {old[:15]}',
          f'  sky_gap    {len(sky)} frames {sky[:20]}' + ('' if GROUND else '  (skipped: pass --ground NAME)')]
txt = '\n'.join(lines)
open(os.path.join(OUT, 'scenecheck.txt'), 'w').write(txt + '\n')
print(txt)
for m in meshes:
    m['bm'].free()
sys.exit(0 if res['pass'] else 1)
