# Re-key the opening chase camera (frames 1..CH_END) in film.blend and report framing of both animals.
#   blender -b film.blend --python chase_cam.py -- OUT.blend [save]
import bpy, sys, math
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; SAVE = 'save' in argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target
mum = O['mum_rig']; cat = O['leopard_rig']; NF = sc.frame_end
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pos(r): return r.matrix_world.translation.copy()
def fwd_of(r, f):
    sc.frame_set(max(1, f - 6)); a_ = pos(r); sc.frame_set(min(NF, f + 6)); b_ = pos(r); d_ = b_ - a_; d_.z = 0
    return d_.normalized() if d_.length > 1e-3 else (r.matrix_world.to_3x3() @ V3((1, 0, 0)))
CH_END = F(4.66) + 25
ac = cam.animation_data.action; at = tgt.animation_data.action
# base (shot) camera after the chase: read before re-keying
base = {f: (V3([fc.evaluate(f) for fc in ac.fcurves if fc.data_path == 'location'][:3]),
            V3([fc.evaluate(f) for fc in at.fcurves if fc.data_path == 'location'][:3])) for f in range(F(4.66), CH_END + 1)}
goatcam = (V3((-2.3, -3.6, 0.5)), V3((-2.4, -0.5, 0.7)))
leocam = (V3((-5.45, -5.0, 0.55)), V3((-5.6, -1.6, 0.85)))
widecam = (V3((-4.1, -9.4, 1.2)), V3((-4.1, -1.0, 0.4)))
dg = bpy.context.evaluated_depsgraph_get()
def inside(p):
    h = sc.ray_cast(dg, p, V3((0, 0, 1)), distance=60); return h[0] and h[2].z > 0
def blocked(p, q):
    d = q - p; h = sc.ray_cast(dg, p, d.normalized(), distance=d.length - 0.6); return h[0] and h[4].name.split('_')[0] not in ('mum', 'leopard')
def bad(FA_, FB_, FH_):
    n = 0
    for f in range(F(3.2), F(4.66), 4):
        sc.frame_set(f); L_ = pos(cat); G_ = pos(mum); sep = G_ - L_; sep.z = 0
        du = sep.normalized() if sep.length > 0.3 else RUN; su = V3((du.y, -du.x, 0)); c = G_ + du * FA_ + su * FB_ + V3((0, 0, FH_))
        n += 3 * (inside(c) + blocked(c, G_ + V3((0, 0, 0.4))) + blocked(c, L_ + V3((0, 0, 0.4))))
        tq = L_.lerp(G_, 0.5) - c; tq.z = 0
        for q in (L_, G_):
            v = q - c; v.z = 0; n += abs(tq.angle(v)) > math.radians(13)
    return n
RUN = V3((1.0, -0.15, 0)).normalized()
CANDS = [(0.8, 4.0, 1.5), (0.4, 4.8, 1.7), (1.2, 3.6, 1.5), (0.0, 5.5, 1.9), (1.6, 3.2, 1.4), (2.8, 0.55, 0.95), (2.2, 1.2, 1.0), (1.8, 1.8, 1.1), (1.2, 2.4, 1.2), (0.6, 2.9, 1.3), (2.2, -1.2, 1.0), (1.6, -2.0, 1.2), (0.6, -2.8, 1.3)]
SC_ = [(bad(*c_), i, c_) for i, c_ in enumerate(CANDS)]; print('FRONT CANDIDATES', SC_)
FA, FB, FH = min(SC_)[2]; print('FRONT PICK', FA, FB, FH)
sm_c = sm_t = None; K = {}
RUN = V3((1.0, -0.15, 0)).normalized()                        # fixed run direction (meadow -> lip): no side flip when she hops
for f in range(1, CH_END + 1):
    t = (f - 1) / 60.0
    sc.frame_set(f); L_ = pos(cat); G_ = pos(mum); sep = (G_ - L_); sep.z = 0
    fl = fwd_of(cat, f); fg = fwd_of(mum, f); sc.frame_set(f); sl = V3((-fl.y, fl.x, 0))
    # over the leopard's shoulder, high and back: leopard low in frame, goat ahead
    behind = (L_ - fl * 2.7 + V3((0, 0, 1.25)) - sl * 0.15, L_.lerp(G_, 0.4) + V3((0, 0, 0.25)))
    # in front of both, looking back along the run: distance grows with their gap so both stay in frame
    mid = L_.lerp(G_, 0.5); D = max(3.2, 1.2 + 1.3 * sep.length); fg = RUN; sg = V3((0, -1, 0))
    du = sep.normalized() if sep.length > 0.3 else RUN; su = V3((du.y, -du.x, 0))
    front = (G_ + du * FA + su * FB + V3((0, 0, FH)), L_.lerp(G_, 0.5) + V3((0, 0, 0.3)))   # on the leopard->goat line, ahead of her: both run at camera
    if t < 0.47: c, tg_ = goatcam                                   # hard cut to the leopard's drop
    elif t < 0.95: c, tg_ = leocam
    elif t < 1.1: w = sm((t - 0.95) / 0.15); c, tg_ = leocam[0].lerp(widecam[0], w), leocam[1].lerp(widecam[1], w)
    elif t < 1.35: c, tg_ = widecam
    elif t < 1.75: w = sm((t - 1.35) / 0.4); c, tg_ = widecam[0].lerp(behind[0], w), widecam[1].lerp(behind[1], w)
    elif t < 2.7: c, tg_ = behind
    elif t < 3.3: w = sm((t - 2.7) / 0.6); c, tg_ = behind[0].lerp(front[0], w) + V3((0, 0, 2.4 * math.sin(math.pi * w))), behind[1].lerp(front[1], w)
    elif t < 4.66: c, tg_ = front
    else: w = sm((f - F(4.66)) / 25.0); c, tg_ = front[0].lerp(base[f][0], w), front[1].lerp(base[f][1], w)
    a_ = 1.0 if t < 1.35 or t >= 4.66 else 0.3
    sm_c = c if sm_c is None else sm_c.lerp(c, a_); sm_t = tg_ if sm_t is None else sm_t.lerp(tg_, a_)
    K[f] = (sm_c.copy(), sm_t.copy())
for fc in list(ac.fcurves) + list(at.fcurves):
    if fc.data_path == 'location':
        for k in [k for k in fc.keyframe_points if k.co.x <= CH_END][::-1]: fc.keyframe_points.remove(k)
for f, (c, tg_) in K.items():
    cam.location = c; tgt.location = tg_; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
def box(r):
    pts = [w2c(sc, cam, r.matrix_world @ b.head) for b in r.pose.bones]
    vis = sum(1 for p in pts if 0 <= p.x <= 1 and 0 <= p.y <= 1 and p.z > 0) / len(pts)
    return vis, min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts)
for f in range(1, CH_END + 1, 6):
    sc.frame_set(f); s = '%5.2fs' % ((f - 1) / 60)
    for n, r in (('goat', mum), ('leo', cat)):
        v, x0, x1, y0, y1 = box(r); s += '  %s %3d%% x[%.2f,%.2f] y[%.2f,%.2f]' % (n, v * 100, x0, x1, y0, y1)
    up = sc.ray_cast(bpy.context.view_layer.depsgraph, cam.location, V3((0, 0, 1)), distance=50)
    s += '  INSIDE(%s)' % up[4].name if up[0] and up[2].z > 0 else ''
    dn = sc.ray_cast(bpy.context.view_layer.depsgraph, cam.location, V3((0, 0, -1)), distance=400)
    s += '  above-ground %.2f' % (cam.location.z - dn[1].z if dn[0] else 999)
    print(s)
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
