# Helpers for the prairie-dog film build: travel through tunnels (rigid re-path of an in-place action, feet carried along),
# continuous camera glide between beat cameras, and small keying utilities.
import bpy, math, json
from mathutils import Vector, Matrix, Euler

def fc_val(obj, path, idx, f, default):
    ad = obj.animation_data
    if ad and ad.action:
        fc = ad.action.fcurves.find(path, index=idx)
        if fc: return fc.evaluate(f)
    return default

def root_matrix(rig, f):
    loc = Vector([fc_val(rig, 'location', i, f, rig.location[i]) for i in range(3)])
    rot = Euler([fc_val(rig, 'rotation_euler', i, f, rig.rotation_euler[i]) for i in range(3)])
    return Matrix.Translation(loc) @ rot.to_matrix().to_4x4()

def polyline(P):
    P = [Vector(p) for p in P]; L = [(b - a).length for a, b in zip(P[:-1], P[1:])]; return P, L, sum(L)

def at(P, L, T, s):
    """point + unit tangent at arc length s"""
    s = max(0.0, min(T, s))
    for (a, b), l in zip(zip(P[:-1], P[1:]), L):
        if s <= l or l == L[-1]: return a.lerp(b, s / max(l, 1e-9)), (b - a).normalized()
        s -= l
    return P[-1], (P[-1] - P[-2]).normalized()

def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def angwrap(a): return (a + math.pi) % (2 * math.pi) - math.pi

def repath(rig, f0, f1, pts, ease=True, pitch_max=1.25, blend=12, smooth=0.09, via=None, turn_cap=0.07, head=None, surge=0):
    """the rig was keyed IN PLACE (or along a dummy straight path) over f0..f1; move it rigidly along the 3D polyline `pts`
    (root positions: tunnel floor), turning to face along the path and pitching with the slope. The action's own body pitch
    (e.g. sitting up) is kept on top. The path starts exactly where the rig was on f0-1, and heading/pitch ease in over `blend`
    frames, so there is no pop. IK feet are carried with the same per-frame transform; motion's foot memory and state are
    updated so later motion.apply calls continue seamlessly. smooth: half-window (m) for the tangent, so heading/pitch turn
    gradually through polyline corners. via=+1/-1 forces the direction of a ~180 deg turn (+1 turns through +y: into the set, away
    from the cut face). head: hold this heading for the whole trip (backing into a room) instead of facing along the path."""
    import motion
    M = json.loads(rig['rigmeta']); iks = {ln: bpy.data.objects[n] for ln, n in M['ik'].items()}
    start = root_matrix(rig, f0 - 1); pts = [tuple(start.translation)] + [tuple(p) for p in pts[1:]]
    P, L, T = polyline(pts)
    hd0 = fc_val(rig, 'rotation_euler', 2, f0 - 1, rig.rotation_euler[2]); hd_prev = hd0; pitch_prev = 0.0
    for i, f in enumerate(range(f0, f1 + 1)):
        k = i / max(f1 - f0, 1); k = sm(k) if ease else k
        if surge:                                                  # dig in bursts: paws churn in place, then a quick lunge forward
            q = (i / max(f1 - f0, 1)) * surge; n_ = min(int(q), surge - 1); k = (n_ + sm(min(1.0, (q - n_) / 0.3))) / surge
        p, _ = at(P, L, T, k * T)
        d = at(P, L, T, k * T + smooth)[0] - at(P, L, T, k * T - smooth)[0]
        d = d.normalized() if d.length > 1e-6 else _; hz = math.hypot(d.x, d.y)
        hd_path = math.atan2(d.y, d.x) if hz > 0.3 else hd_prev    # steep (shaft): keep the heading
        if head is not None: hd_path = head
        dh = angwrap(hd_path - hd0)
        if via and abs(dh) > 2.4 and dh * via < 0: dh += via * 2 * math.pi
        if i >= blend:
            dd = angwrap(hd_path - hd_prev)
            if via and abs(dd) > 2.4 and dd * via < 0: dd += via * 2 * math.pi
        w = sm(i / max(blend, 1))
        hd = hd0 + dh * w if i < blend else hd_prev + dd   # unwrapped: no 2*pi jumps
        hd = hd_prev + max(-turn_cap, min(turn_cap, hd - hd_prev))                  # capped turn speed (rad/frame): no swings
        hd_prev = hd
        pitch = -math.atan2(d.z, max(hz, 1e-4)); pitch = max(-pitch_max, min(pitch_max, pitch)) * w
        loc_o = Vector([fc_val(rig, 'location', j, f, rig.location[j]) for j in range(3)])
        hd_o = fc_val(rig, 'rotation_euler', 2, f, rig.rotation_euler[2]); bp_o = fc_val(rig, 'rotation_euler', 1, f, rig.rotation_euler[1])
        B_old = Matrix.Translation(loc_o) @ Euler((0, 0, hd_o)).to_matrix().to_4x4()
        B_new = Matrix.Translation(p) @ Euler((0, 0, hd)).to_matrix().to_4x4() @ Euler((0, pitch, 0)).to_matrix().to_4x4()
        X = B_new @ B_old.inverted()
        rig.location = p; rig.rotation_euler = (0, pitch + bp_o, hd)
        rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
        for ln, t in iks.items():
            wv = X @ Vector([fc_val(t, 'location', j, f, t.location[j]) for j in range(3)])
            t.location = wv; t.keyframe_insert('location', frame=f)
            if f == f1: motion._IKPREV[(rig.name, ln)] = (wv.copy(), 0.0, f)
    st = json.loads(rig['_state']) if '_state' in rig else {}
    st.update(pos=list(P[-1]), head=hd_prev, lastz=P[-1].z); rig['_state'] = json.dumps(st)

def look_euler(loc, target):
    return (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def key_cam(cam, f, loc, target, lens=None):
    cam.location = loc; cam.rotation_euler = look_euler(loc, target)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    if lens: cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)

def smooth_keys(obj):
    for ad in (obj.animation_data, getattr(obj.data, 'animation_data', None)):
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
                fc.update()

def const_keys(obj):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
