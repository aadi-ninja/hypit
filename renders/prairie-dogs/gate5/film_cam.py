# exec'd at the end of build_film.py. Beaver-style camera (aadi fix 10, from the beaver r6 camera study in gate6/ref/beaver_camera):
# ONE shot per narration line, the camera is never still (push-in + orbit drift inside every shot), it orbits the set
# (yaw -55..+55 deg), swings from near top-down to below eye level looking up, and follow shots ride with her. Shots
# blend with fast arced glides (<= 0.42 s each side of the cut, like the beaver film).
VW = 0.675                                                   # visible width per metre of distance (30 mm, portrait)
def _dir(yaw, el):
    y, e = math.radians(yaw), math.radians(el); return Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))
def P(xc, yc, zc, w, yaw=0.0, elev=15.0, yaw2=None, elev2=None, w2=None, tgt2=None):
    """orbit pose round a target: yaw 0 = from the front (cut face), + = from the right; elev up from horizontal; w = framed width (m)"""
    t1 = Vector((xc, yc, zc)); t2 = Vector(tgt2) if tgt2 else t1
    yaw2 = yaw + 6 if yaw2 is None else yaw2; elev2 = elev if elev2 is None else elev2; w2 = w * 0.9 if w2 is None else w2
    def pose(t, k):
        tg = t1.lerp(t2, k); d = (w + (w2 - w) * k) / VW
        return tg + _dir(yaw + (yaw2 - yaw) * k, elev + (elev2 - elev) * k) * d, tg
    return pose
def LT(loc, tgt, loc2, tgt2):
    a, b, c_, d_ = Vector(loc), Vector(tgt), Vector(loc2), Vector(tgt2)
    return lambda t, k: (a.lerp(c_, k), b.lerp(d_, k))
def FOLLOW(rig, w, yaw=0.0, elev=15.0, yaw2=None, elev2=None, w2=None, off=(0, 0, 0.06), lockx=None, smooth=0.3):
    """the camera rides with `rig` (its root, smoothed over +-smooth s), orbiting/pushing like P"""
    o_ = Vector(off); yaw2 = yaw + 6 if yaw2 is None else yaw2; elev2 = elev if elev2 is None else elev2; w2 = w * 0.92 if w2 is None else w2
    def pose(t, k):
        acc = Vector((0, 0, 0))
        for j in range(7):
            f_ = max(1, min(NF, F(t + smooth * (j / 3 - 1)))); acc += Vector([fc_val(rig, 'location', i, f_, rig.location[i]) for i in range(3)])
        tg = acc / 7 + o_
        if lockx is not None: tg.x = lockx
        d = (w + (w2 - w) * k) / VW
        return tg + _dir(yaw + (yaw2 - yaw) * k, elev + (elev2 - elev) * k) * d, tg
    return pose
YI = Y_IN
SH = [  # (t, what the line says, pose)
    (0.00, 'lands + digs a hole', P(0.15, YI, 0.05, 1.7, yaw=-18, elev=28, yaw2=-6, elev2=12, w2=1.45, tgt2=(0.25, YI, -0.15))),
    (2.88, 'front door', P(-0.05, YI, 0.05, 1.0, yaw=20, elev=10, yaw2=30, elev2=16, w2=0.9)),
    (4.40, 'safe place for her pups', P(0.45, YI, -0.28, 1.25, yaw=-10, elev=6, yaw2=-2, elev2=4, w2=1.1)),
    (6.20, 'grass too tall', P(-0.15, -0.30, 0.20, 1.0, yaw=35, elev=4, yaw2=50, elev2=8, w2=0.95)),
    (8.68, 'coyote creeps up unseen', FOLLOW(CAST['coyote'], 2.0, yaw=4, elev=20, yaw2=12, elev2=16, w2=1.8, off=(0.3, -0.15, 0.06), smooth=0.5)),
    (12.16, 'climbs up, bites every tall stem', FOLLOW(m, 1.15, yaw=12, elev=24, yaw2=-14, elev2=36, off=(0, 0.08, 0.05))),
    (15.00, 'sees it coming from far away', P(-1.0, 1.2, 0.20, 2.3, yaw=30, elev=12, yaw2=24, elev2=10, w2=2.05)),
    (17.40, 'LOOKOUT LAWN', P(-0.10, -0.30, 0.20, 1.4, yaw=-30, elev=12, yaw2=-42, elev2=17, w2=1.3)),
    (19.00, 'paw down the hole', P(0.15, YI, -0.15, 1.45, yaw=-15, elev=14, yaw2=-5, elev2=8, w2=1.25)),
    (21.96, 'digs 3 m down', FOLLOW(m, 1.55, yaw=8, elev=6, yaw2=2, elev2=4, w2=1.5, off=(0, 0, -0.1), lockx=-0.30)),
    (23.96, 'deeper than a coyote can reach', P(-0.10, YI, -0.95, 2.1, yaw=-12, elev=8, yaw2=-4, elev2=4, w2=2.0)),
    (25.92, 'lines a room with straw', P(0.70, YI, -2.12, 1.05, yaw=14, elev=8, yaw2=6, elev2=5, w2=0.95)),
    (29.20, 'NURSERY', P(0.72, YI, -2.05, 1.35, yaw=-12, elev=12, yaw2=-18, elev2=16, w2=1.25)),
    (30.64, 'storm rolls in', LT((0.6, -1.4, 0.35), (0.0, 6.0, 2.4), (0.3, -1.2, 0.45), (0.0, 6.0, 2.0))),
    (32.48, 'rain pours down the hole', P(0.1, -0.3, 0.0, 1.6, yaw=10, elev=40, yaw2=4, elev2=10, w2=2.0, tgt2=(0.25, YI, -1.2))),
    (34.76, 'piles dirt in a ring', P(0.35, -0.40, 0.10, 1.5, yaw=12, elev=26, yaw2=22, elev2=20, w2=1.35)),
    (37.40, 'like a volcano', P(0.25, -0.45, 0.14, 1.3, yaw=-6, elev=8, yaw2=4, elev2=5, w2=1.2)),
    (38.44, 'packs it with her nose', FOLLOW(m, 0.7, yaw=4, elev=12, yaw2=-8, elev2=8, off=(-0.06, 0, 0.08))),
    (40.52, 'CRATER MOUND', P(0.05, -0.45, 0.12, 1.5, yaw=20, elev=18, yaw2=30, elev2=24, w2=1.4)),
    (42.08, 'water runs around it', P(0.10, -0.30, 0.0, 2.0, yaw=-10, elev=62, yaw2=10, elev2=70, w2=1.85)),
    (43.44, 'a tower to keep watch from', LT((0.55, -1.75, 0.15), (0.12, -0.44, 0.42), (0.48, -1.68, 0.10), (0.12, -0.44, 0.45))),
    (46.00, 'but deep down', P(0.35, YI, -1.2, 2.2, yaw=5, elev=10, yaw2=0, elev2=4, w2=2.0)),
    (46.96, 'only one door', P(0.30, YI, -0.9, 2.3, yaw=-14, elev=16, yaw2=-20, elev2=20, w2=2.2)),
    (48.24, 'stale and stuffy', P(0.70, YI, -2.05, 1.05, yaw=10, elev=6, yaw2=4, elev2=4, w2=0.95)),
    (50.60, 'digs a tunnel the other way', FOLLOW(m, 1.3, yaw=-8, elev=8, yaw2=4, elev2=6)),
    (52.40, 'second door, low round mound', P(1.45, -0.40, 0.05, 1.2, yaw=25, elev=22, yaw2=35, elev2=16, w2=1.1)),
    (55.56, 'wind sucks the stale air out', P(0.70, YI, -0.8, 2.7, yaw=-10, elev=12, yaw2=-4, elev2=8, w2=2.55)),
    (58.96, 'fresh air in the low door', P(1.20, YI, -0.9, 2.1, yaw=12, elev=10, yaw2=4, elev2=6, w2=1.95)),
    (61.28, 'NATURAL AIR CONDITIONING', P(0.70, YI, -0.9, 2.6, yaw=0, elev=12, yaw2=-8, elev2=16, w2=2.5)),
    (63.44, "can't guard and feed", P(0.40, YI, -0.9, 2.4, yaw=8, elev=10, yaw2=14, elev2=14, w2=2.3)),
    (66.76, 'family moves in', P(1.60, 0.0, 0.10, 2.2, yaw=40, elev=26, yaw2=30, elev2=22, w2=2.0)),
    (68.04, 'take turns guarding', P(1.45, -0.50, 0.20, 1.0, yaw=-20, elev=10, yaw2=-30, elev2=14, w2=0.9)),
    (69.52, 'eating and babysitting', P(0.90, YI, -0.9, 2.6, yaw=-6, elev=14, yaw2=4, elev2=10, w2=2.5)),
    (71.08, 'COTERIE', P(0.80, YI, -0.85, 2.7, yaw=8, elev=16, yaw2=0, elev2=12, w2=2.6)),
    (72.45, 'the coyote comes back', P(1.60, 1.40, 0.15, 2.8, yaw=-30, elev=24, yaw2=-20, elev2=18, w2=2.5)),
    (74.40, 'stands tall and barks', P(0.12, -0.44, 0.50, 1.2, yaw=10, elev=6, yaw2=2, elev2=4, w2=1.15)),
    (79.04, 'thought cloud', P(0.12, -0.44, 0.62, 1.25, yaw=-10, elev=6, yaw2=-4, elev2=4, w2=1.2)),
    (82.76, 'whole family runs for the holes', P(0.55, 0.9, 0.0, 4.0, yaw=0, elev=32, yaw2=6, elev2=36, w2=3.8)),
    (86.16, 'ALARM CALL', P(0.12, -0.44, 0.42, 0.95, yaw=-25, elev=10, yaw2=-12, elev2=6, w2=0.85)),
    (87.76, 'head shoved in the hole', P(-0.05, -0.50, 0.22, 1.3, yaw=15, elev=40, yaw2=8, elev2=36, w2=1.2)),
    (90.28, 'just inside', P(0.25, YI, -0.35, 1.05, yaw=-8, elev=6, yaw2=-2, elev2=4, w2=0.95)),
    (91.48, 'waiting in a side room', P(0.30, YI, -0.38, 0.95, yaw=8, elev=4, w2=0.85)),
    (93.36, 'listening', P(0.32, YI, -0.40, 0.7, yaw=-10, elev=4, w2=0.65)),
    (94.24, 'LISTENING POST', P(0.28, YI, -0.30, 1.15, yaw=6, elev=10, w2=1.05)),
    (96.16, 'digs till exhausted', P(-0.15, -0.30, 0.10, 1.4, yaw=-30, elev=20, yaw2=-20, elev2=16, w2=1.3)),
    (98.48, "can't reach the pups", P(0.05, YI, -1.0, 2.4, yaw=4, elev=8, yaw2=0, elev2=4, w2=2.3)),
    (100.00, 'gives up and leaves', P(-1.2, 1.2, 0.10, 2.6, yaw=-25, elev=26, yaw2=-15, elev2=22, w2=2.5)),
    (101.84, 'she pops out', P(0.12, -0.44, 0.35, 1.0, yaw=15, elev=10, yaw2=5, elev2=6, w2=0.9)),
    (102.88, 'arms up, yips', P(0.12, -0.44, 0.45, 0.95, yaw=-15, elev=-6, yaw2=-25, elev2=-10, w2=0.9)),
    (104.80, 'the all-clear', P(0.12, -0.44, 0.40, 1.4, yaw=20, elev=14, w2=1.3)),
    (105.88, 'neighbours yip back', P(0.30, 2.0, 0.10, 5.0, yaw=-8, elev=30, yaw2=6, elev2=36, w2=4.6)),
    (108.96, 'next spring', P(0.65, FY + 0.14, 0.10, 1.5, yaw=20, elev=24, yaw2=10, elev2=20, w2=1.35)),
    (111.00, 'leave home', P(0.65, FY + 0.14, 0.10, 1.2, yaw=0, elev=16, yaw2=-10, elev2=12, w2=1.1))]
ENDS = [s_[0] for s_ in SH[1:]] + [END_T]
def cpose(i, t): return SH[i][2](t, sm((t - SH[i][0]) / (ENDS[i] - SH[i][0])))
GL = []
for i in range(len(SH) - 1):
    g = min(0.42, 0.35 * (ENDS[i] - SH[i][0]), 0.35 * (ENDS[i + 1] - SH[i + 1][0])); b = SH[i + 1][0]
    GL.append((b, g, (cpose(i, b) [0] - cpose(i + 1, b)[0]).length))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 30
ctg = bpy.data.objects.new('cam_target', None); sc.collection.objects.link(ctg)
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = ctg; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
si = 0
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    while si + 1 < len(SH) and t >= SH[si + 1][0]: si += 1
    c0, t0 = cpose(si, t)
    if si + 1 < len(SH):
        b, g, dist = GL[si]
        if t > b - g: w = sm((t - (b - g)) / (2 * g)); c1, t1 = cpose(si + 1, t); c0, t0 = c0.lerp(c1, w) + Vector((0, 0, 0.12 * dist * math.sin(PI * w))), t0.lerp(t1, w)
    if si > 0:
        b, g, dist = GL[si - 1]
        if t < b + g: w = sm((t - (b - g)) / (2 * g)); cp, tp = cpose(si - 1, t); c0, t0 = cp.lerp(c0, w) + Vector((0, 0, 0.12 * dist * math.sin(PI * w))), tp.lerp(t0, w)
    if f == 1: LOOP0 = (c0.copy(), t0.copy())
    if t > END_T - 1.6:                                     # aadi r4: the last 1.6 s glide back to the opening frame, so the Short loops
        w = sm((t - (END_T - 1.6)) / 1.6); c0, t0 = c0.lerp(LOOP0[0], w), t0.lerp(LOOP0[1], w)
    cam.location = c0; ctg.location = t0; cam.keyframe_insert('location', frame=f); ctg.keyframe_insert('location', frame=f)
for ob in (cam, ctg):
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
CAMS = SH
for o in [H['sun']] + list(H['sun'].children_recursive):     # sun off while the camera is low / underground / stormy
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in [k for k in fc.keyframe_points if F(19.0) <= k.co.x < F(46.0)][::-1]: fc.keyframe_points.remove(kp)
    common.vis(o, F(19.0), False); common.vis(o, F(46.0), True)
sc.frame_start, sc.frame_end = 1, NF
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
key_outlines(range(1, NF + 1, 6), px=3.6)
