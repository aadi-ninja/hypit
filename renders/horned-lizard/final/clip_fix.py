# v008: key the film camera's clip_start per frame.
# With clip_start fixed at 0.005 m the flat ground layers (0.2-0.4 mm apart) z-fight in the high shots:
# whole frames flip to the bare sand layer (v007/v008 flashes at 3.0-3.9 s and elsewhere).
# clip_start = clamp(0.5 * distance to the nearest surface, 0.005, 0.05), the minimum over +-2 frames.
# Use: exec in a build before save (apply(sc, cam, NF)), or run on a saved film.blend:
#   blender -b film.blend --python clip_fix.py -- --save out.blend
import bpy, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LO, HI, K, STEP = 0.005, 0.05, 0.5, 2   # STEP: sample every 2nd key frame (frame_set is ~0.8 s); window min covers the gaps

def _animated(o, memo):
    if o.name in memo: return memo[o.name]
    a = bool(o.animation_data and (o.animation_data.action or o.animation_data.drivers)) or len(o.constraints) > 0
    a = a or any(m.type in ('ARMATURE', 'HOOK', 'CURVE', 'LATTICE') for m in getattr(o, 'modifiers', []))
    d = getattr(o, 'data', None)
    if d is not None and getattr(d, 'shape_keys', None) and d.shape_keys.animation_data: a = True
    if d is not None and getattr(d, 'animation_data', None) and d.animation_data.action: a = True
    if o.parent: a = a or _animated(o.parent, memo)
    memo[o.name] = a; return a

def _aabb(oe):
    mw = np.array(oe.matrix_world); bb = np.array([list(c) + [1.0] for c in oe.bound_box])
    w = (mw @ bb.T).T[:, :3]; return w.min(0), w.max(0)

def _dist(lo, hi, p):  # distances from p to AABBs (N,3)
    d = np.maximum(np.maximum(lo - p, 0), p - hi); return np.sqrt((d * d).sum(1))

def _bvh_dist(oe, dg, p):
    try:
        t = BVHTree.FromObject(oe, dg)
    except Exception:
        return 0.0
    mi = oe.matrix_world.inverted(); lp = mi @ Vector(p)
    r = t.find_nearest(lp)
    if r[0] is None: return 1e9
    return (oe.matrix_world @ r[0] - Vector(p)).length

def apply(sc, cam, NF, log=print):
    T0 = time.time(); memo = {}
    objs = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'SURFACE', 'META', 'FONT') and not o.hide_render and o.visible_get() is not None]
    stat = [o for o in objs if not _animated(o, memo)]; anim = [o for o in objs if _animated(o, memo)]
    sc.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
    S = [_aabb(o.evaluated_get(dg)) for o in stat]
    slo = np.array([s[0] for s in S]) if S else np.zeros((0, 3)); shi = np.array([s[1] for s in S]) if S else np.zeros((0, 3))
    sbvh = {}
    FR = list(range(1, NF + 1, STEP)) + ([NF] if (NF - 1) % STEP else [])
    D = np.zeros(len(FR)); nin = 0
    for j, f in enumerate(FR):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        p = np.array(cam.matrix_world.translation); dmin = 1e9
        if len(stat):
            ds = _dist(slo, shi, p); inside = np.where(ds <= 0)[0]
            if len(ds): dmin = min(dmin, float(ds[ds > 0].min()) if (ds > 0).any() else 1e9)
            for i in inside:                                   # camera inside a static object's box: real surface distance
                o = stat[i]
                dmin = min(dmin, _bvh_dist(o.evaluated_get(dg), dg, p)); nin += 1
        for o in anim:
            oe = o.evaluated_get(dg); lo, hi = _aabb(oe); d = float(_dist(lo[None], hi[None], p)[0])
            if d <= 0: d = _bvh_dist(oe, dg, p); nin += 1
            dmin = min(dmin, d)
        D[j] = dmin
    C = np.clip(K * D, LO, HI)
    C = np.array([C[max(0, i - 2):i + 3].min() for i in range(len(FR))])
    cd = cam.data
    if cd.animation_data and cd.animation_data.action:
        for fc in list(cd.animation_data.action.fcurves):
            if fc.data_path == 'clip_start': cd.animation_data.action.fcurves.remove(fc)
    for j, f in enumerate(FR):
        cd.clip_start = float(C[j]); cd.keyframe_insert('clip_start', frame=f)
    for fc in cd.animation_data.action.fcurves:
        if fc.data_path == 'clip_start':
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    lowf = [round((FR[i] - 1) / 30.0, 2) for i in range(len(FR)) if C[i] < HI]
    log('CLIPFIX %.1f s: %d static + %d animated objects, %d inside-box checks; clip_start < %.2f on %d of %d sampled frames; min %.4f; e.g. %s'
        % (time.time() - T0, len(stat), len(anim), nin, HI, len(lowf), len(FR), C.min(), lowf[:40]))
    return C

if __name__ == '__main__' and '--save' in sys.argv:
    argv = sys.argv[sys.argv.index('--') + 1:]
    sc = bpy.context.scene; cam = bpy.data.objects['cam']
    fm = (sc.render.frame_map_old, sc.render.frame_map_new, sc.render.fps, sc.frame_start, sc.frame_end)
    sc.render.frame_map_old = sc.render.frame_map_new = 1          # work in 30 fps key frames
    NF = int(argv[argv.index('--nf') + 1]) if '--nf' in argv else (sc.frame_end - 1) // 2
    apply(sc, cam, NF)
    sc.render.frame_map_old, sc.render.frame_map_new, sc.render.fps, sc.frame_start, sc.frame_end = fm
    sc.frame_set(sc.frame_start)
    bpy.ops.wm.save_as_mainfile(filepath=argv[argv.index('--save') + 1])
    print('CLIPFIX SAVED', flush=True)
