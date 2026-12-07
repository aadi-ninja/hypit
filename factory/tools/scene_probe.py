"""scene_probe.py: Blender scene checks for the video factory (2026-12-07). Run BEFORE any render.

    blender -b film.blend --python scene_probe.py -- --out probe.json [--frames 1-4500] [--step 3]
        [--animals "shrimp|goby|eel"] [--set "sand|rock|reef"] [--faces "eye"] [--cam-clear 0.05]
        [--merge-faces 30] [--clip-faces 60] [--snap-only] [--allow 1203,2400]

Who is who (either way works):
  * custom properties on objects: factory_role = "animal" | "set" | "face", and factory_animal = "<name>"
    on every mesh of one animal (body, eyes, claws) so they count as one;
  * or name regexes: --animals (animal meshes; grouped by their top parent), --set (solid set pieces),
    --faces (eye/face marker objects; their animal is their top parent).
Checks (rule IDs from production/factory/RULEBOOK.md):
  C06 cam_inside     camera inside, or closer than --cam-clear to, any animal or set mesh
  M01 animal_merge   two animals' meshes intersect (more than --merge-faces face pairs)
  M02 set_clip       an animal intersects a set piece (more than --clip-faces face pairs; feet on the ground touch a few)
  C05 face_blocked   the ray camera -> eye hits another object first (reports what blocks it)
  C04 out_of_frame   an animal on screen is partly cut by the frame edge (>10% of its vertices outside)
  T03 face_in_band   an eye sits in the caption band (0.62-0.76 of the height from the top)
  M03 snap           an animal root or the camera jumps in one frame (6x the local motion), checked every frame
Writes the json report and prints a summary. Exit code 1 when anything is flagged.
"""
import bpy, re, sys, json, argparse, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--out', default='probe.json')
ap.add_argument('--frames')
ap.add_argument('--step', type=int, default=3)
ap.add_argument('--animals')
ap.add_argument('--set', dest='setre')
ap.add_argument('--faces')
ap.add_argument('--cam-clear', type=float)
ap.add_argument('--merge-faces', type=int, default=30)
ap.add_argument('--clip-faces', type=int, default=60)
ap.add_argument('--snap-only', action='store_true')
ap.add_argument('--max-list', type=int, default=60)
ap.add_argument('--allow', default='', help='comma list of frames with a planned cut (camera/animal jumps there are allowed)')
a = ap.parse_args(argv)
ALLOW = [int(x) for x in a.allow.split(',') if x.strip()]

sc = bpy.context.scene
cam = sc.camera
f0, f1 = (map(int, a.frames.split('-')) if a.frames else (sc.frame_start, sc.frame_end))
fps = sc.render.fps / sc.render.fps_base


def top(o):
    while o.parent:
        o = o.parent
    return o


def role(o):
    r = o.get('factory_role')
    if r:
        return r
    if a.faces and re.search(a.faces, o.name, re.I):
        return 'face'
    if a.animals and re.search(a.animals, o.name, re.I):
        return 'animal'
    if a.setre and re.search(a.setre, o.name, re.I):
        return 'set'
    return None


def group(o):
    return o.get('factory_animal') or top(o).name


animals, sets, faces = {}, [], []
for o in sc.objects:
    r = role(o)
    if r == 'animal' and o.type == 'MESH':
        animals.setdefault(group(o), []).append(o)
    elif r == 'set' and o.type == 'MESH':
        sets.append(o)
    elif r == 'face':
        faces.append(o)
print(f'[probe] frames {f0}-{f1} step {a.step}; animals {list(animals)}; set pieces {len(sets)}; face markers {len(faces)}')
if not animals:
    print('[probe] WARNING: no animals found: tag objects with factory_role or pass --animals')


def visible(o):
    return o.visible_get() and not o.hide_render


def world_mesh(objs, dg):
    verts, polys = [], []
    for o in objs:
        if not visible(o):
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        base = len(verts)
        verts.extend(mw @ v.co for v in me.vertices)
        polys.extend([base + i for i in p.vertices] for p in me.polygons)
        oe.to_mesh_clear()
    return verts, polys


def tree(objs, dg):
    v, p = world_mesh(objs, dg)
    return (BVHTree.FromPolygons(v, p), v) if p else (None, v)


def fmt(f):
    t = (f - 1) / fps
    return f'{int(t // 60)}:{t % 60:05.2f} (fr {f})'


flags = {k: [] for k in ('cam_inside', 'animal_merge', 'set_clip', 'face_blocked', 'out_of_frame', 'face_in_band', 'snap')}
track = {n: [] for n in animals}
track['_camera'] = []
size_hint = []

for f in range(f0, f1 + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    camw = cam.matrix_world.copy()
    cpos = camw.translation.copy()
    track['_camera'].append((f, cpos.copy(), camw.to_euler()))
    for n, objs in animals.items():
        track[n].append((f, top(objs[0]).matrix_world.translation.copy()))
    if a.snap_only or (f - f0) % a.step:
        continue
    trees = {n: tree(objs, dg) for n, objs in animals.items()}
    if not size_hint:
        for n, (t, v) in trees.items():
            if v:
                xs = [p.x for p in v]; ys = [p.y for p in v]; zs = [p.z for p in v]
                size_hint.append(max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)))
    clear = a.cam_clear if a.cam_clear else max(cam.data.clip_start * 2, 0.25 * min(size_hint or [1]))
    set_trees = [(o.name, tree([o], dg)[0]) for o in sets if visible(o)]
    # C06 camera inside / too close
    for name, t in [(n, tv[0]) for n, tv in trees.items()] + set_trees:
        if t is None:
            continue
        loc, nor, idx, dist = t.find_nearest(cpos)
        if loc is None:
            continue
        inside = (cpos - loc).dot(nor) < 0
        if dist < clear or (inside and dist < 4 * clear):
            flags['cam_inside'].append({'frame': f, 'at': fmt(f), 'object': name, 'dist': round(dist, 4), 'inside': inside})
    # M01 animal vs animal
    names = list(trees)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            ta, tb = trees[names[i]][0], trees[names[j]][0]
            if ta and tb:
                ov = len(ta.overlap(tb))
                if ov > a.merge_faces:
                    flags['animal_merge'].append({'frame': f, 'at': fmt(f), 'pair': [names[i], names[j]], 'faces': ov})
    # M02 animal vs set
    for n, (ta, _) in trees.items():
        if not ta:
            continue
        for sn, ts in set_trees:
            if ts:
                ov = len(ta.overlap(ts))
                if ov > a.clip_faces:
                    flags['set_clip'].append({'frame': f, 'at': fmt(f), 'animal': n, 'set': sn, 'faces': ov})
    # C04 partly out of frame
    for n, (_, v) in trees.items():
        pts = v[::max(1, len(v) // 400)]
        proj = [world_to_camera_view(sc, cam, p) for p in pts]
        front = [p for p in proj if p.z > 0]
        if not front:
            continue
        inside = [p for p in front if 0 <= p.x <= 1 and 0 <= p.y <= 1]
        if inside and len(inside) < 0.9 * len(front):
            flags['out_of_frame'].append({'frame': f, 'at': fmt(f), 'animal': n,
                                          'outside_pct': round(100 * (1 - len(inside) / len(front)))})
    # C05 faces blocked + T03 face in caption band
    for fo in faces:
        if not visible(fo):
            continue
        p = fo.matrix_world.translation
        v = world_to_camera_view(sc, cam, p)
        if not (v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1):
            continue
        if 0.62 <= 1 - v.y <= 0.76:
            flags['face_in_band'].append({'frame': f, 'at': fmt(f), 'face': fo.name, 'y_from_top': round(1 - v.y, 3)})
        d = p - cpos
        hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, cpos, d.normalized(), distance=d.length * 0.97)
        if hit and ob is not None:
            own = group(fo) == group(ob) or top(ob) == top(fo)
            if not own:
                flags['face_blocked'].append({'frame': f, 'at': fmt(f), 'face': fo.name, 'blocked_by': ob.name})

# M03 snaps: per-frame motion spikes
def spikes(series, label, is_cam=False):
    if len(series) < 5:
        return
    d = [0.0] + [(series[i][1] - series[i - 1][1]).length for i in range(1, len(series))]
    for i in range(2, len(d) - 1):
        nb = sorted(d[max(1, i - 6):i] + d[i + 1:i + 7])
        med = nb[len(nb) // 2] if nb else 0
        floor = 0.02 * (size_hint[0] if size_hint else 1)
        if d[i] > max(6 * med, floor) and not any(abs(series[i][0] - x) <= 2 for x in ALLOW):
            flags['snap'].append({'frame': series[i][0], 'at': fmt(series[i][0]), 'what': label, 'move': round(d[i], 4),
                                  'local': round(med, 4)})

for n in animals:
    spikes(track[n], n)
spikes(track['_camera'], 'camera', True)

report = {'blend': bpy.data.filepath, 'frames': [f0, f1], 'step': a.step,
          'animals': {n: [o.name for o in objs] for n, objs in animals.items()},
          'counts': {k: len(v) for k, v in flags.items()},
          'flags': {k: v[:a.max_list] for k, v in flags.items()}}
report['verdict'] = 'FAIL' if any(report['counts'].values()) else 'PASS'
json.dump(report, open(a.out, 'w'), indent=1)
print('[probe] verdict', report['verdict'], report['counts'])
for k, v in flags.items():
    for x in v[:8]:
        print(f'  {k}: {x}')
sys.exit(1 if report['verdict'] == 'FAIL' else 0)
