# Animation helpers for the horned lizard film: hawk flight along timed key points, the blood squirt, camera keys.
import math, bpy, bmesh
from mathutils import Vector
import common

def catmull(keys, f):
    """keys: [(frame, (x, y, z))] sorted; Catmull-Rom position at frame f (clamped)"""
    if f <= keys[0][0]: return Vector(keys[0][1])
    if f >= keys[-1][0]: return Vector(keys[-1][1])
    for i in range(len(keys) - 1):
        if keys[i][0] <= f <= keys[i + 1][0]: break
    p0 = Vector(keys[max(i - 1, 0)][1]); p1 = Vector(keys[i][1]); p2 = Vector(keys[i + 1][1]); p3 = Vector(keys[min(i + 2, len(keys) - 1)][1])
    t = (f - keys[i][0]) / max(1e-6, keys[i + 1][0] - keys[i][0]); t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)

def fly(hawk, f0, f1, keys, ctrl, pose_fn, heading0=0.0, fps=30, state=None):
    """key the hawk every frame f0..f1 along Catmull-Rom `keys`. ctrl(f) -> dict of pose overrides:
    amp, rate (flaps/s), spread, legs, grip, look, fan, heading (fixed), pitch (extra), hold (stay still).
    Heading follows the horizontal velocity (rate-limited); pitch follows the climb/dive angle. Returns end state."""
    st = state or dict(phase=0.0, heading=heading0)
    hd = st['heading']; ph = st['phase']
    for f in range(f0, f1 + 1):
        c = dict(amp=0.0, rate=3.2, spread=1.0, legs=0.0, grip=0.0, look=(0.0, 0.0), fan=0.5, pitch=0.0)
        c.update(ctrl(f) or {})
        p = catmull(keys, f); v = (catmull(keys, f + 1) - catmull(keys, f - 1)) * 0.5 * fps
        want = c['heading'] if 'heading' in c else (math.atan2(v.y, v.x) if v.xy.length > 0.15 else hd)
        dh = (want - hd + math.pi) % (2 * math.pi) - math.pi; hd += max(-0.12, min(0.12, dh * 0.25))
        pit = (-math.atan2(v.z, max(v.xy.length, 0.3)) * 0.8 if v.length > 0.3 else 0.0) + c['pitch']
        ph += c['rate'] / fps
        pose_fn(hawk, f, tuple(p), heading=hd, pitch=pit, flap=ph, amp=c['amp'], spread=c['spread'], legs=c['legs'], grip=c['grip'], look=c['look'], fan=c['fan'],
                roll=c.get('roll', 0.0))
    st.update(phase=ph, heading=hd); return st

def blood(name, src_fn, dst_fn, f0, f1, n=26, col=None, fps=30, tf=6, r0=0.0085, r1=0.0050):
    """a jet of red from src (lizard eye) to dst (hawk face): src_fn(f), dst_fn(f) -> Vector.
    Many elongated drops leave in sequence over f0..f1 and fly tf frames each on a slight arc, so 5-8 are in the air at once and
    read as one tapering stream (thick at the eye, thinner at the face); they vanish on arrival (splat added by caller)."""
    col = col or bpy.context.scene.collection; M = common.toon('blood', '#b3121b'); drops = []
    for i in range(n):
        d = common.prim('uv_sphere', name, (0, 0, -5), (r0, r0, r0), M, segments=10, ring_count=6, col=col); d['kind'] = 'fx'
        common.vis(d, 1, False); drops.append(d)
        t0 = f0 + (f1 - f0) * i / n
        for k in range(tf + 1):
            f = int(round(t0)) + k; u = k / tf
            bpy.context.scene.frame_set(f); a = src_fn(f); b = dst_fn(f)
            p = a.lerp(b, u) + Vector((0, 0, 0.03 * 4 * u * (1 - u))); dv = (b - a) + Vector((0, 0, 0.03 * 4 * (1 - 2 * u)))
            r = r0 + (r1 - r0) * u
            d.location = p; d.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler(); d.scale = (r, r, 2.6 * r)
            d.keyframe_insert('location', frame=f); d.keyframe_insert('scale', frame=f); d.keyframe_insert('rotation_euler', frame=f)
        common.vis(d, int(round(t0)), True); common.vis(d, int(round(t0)) + tf + 1, False)
    return drops

def key_cam(cam, f, loc, target, lens=None):
    cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    if lens: cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)

def key_outlines(frames, px=3.6, only=None, dmin=0.06):
    """lib3.key_outlines with a small minimum distance (our set pieces are lizard-sized: pebbles 30 cm from the lens)"""
    sc = bpy.context.scene; cam = sc.camera
    objs = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers and (only is None or o in only)]
    BB = {o: [o.matrix_world @ Vector(c) for c in o.bound_box] for o in objs if not (o.parent and o.parent.type in ('ARMATURE', 'EMPTY', 'MESH'))}
    for f in frames:
        sc.frame_set(f); cw = cam.matrix_world.translation; lens = cam.data.lens; sw = cam.data.sensor_width
        resx = max(sc.render.resolution_x, sc.render.resolution_y)
        for o in objs:
            if o in BB:
                W = BB[o]; q = Vector([min(max(cw[i], min(v[i] for v in W)), max(v[i] for v in W)) for i in range(3)]); d = max((q - cw).length, dmin)
            else: d = max((o.matrix_world.translation - cw).length, dmin)
            w = px * d * sw / lens / resx; sc_ = max(o.matrix_world.to_scale()); m = o.modifiers['ink']; m.thickness = w / max(sc_, 1e-6)
            m.keyframe_insert('thickness', frame=f)
