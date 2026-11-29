# part 2 of film.py (exec'd in its namespace): shot list, per-frame animation, checks, save
LOG('chars')
VW = 0.675
def C(xc, zc, w, side=0.20, lift=0.12):
    d = w / VW; return ((xc + side * d, Y0 - d * 0.93, zc + lift * d), (xc, YC, zc), 30)
def Hh(xc, yc, zc, w, back=-1):
    d = w / VW; v = Vector((0.25, 0.70 * back, 0.85)).normalized() * d
    return ((xc + v.x, yc + v.y, zc + v.z), (xc, yc, zc), 30)
S = []
def shot(t, txt, cam, **k): S.append(dict(t=t, txt=txt, cam=cam, **k))
PI = math.pi
T1F = T1P[0][1] - T1R + 0.012          # T1 floor
def sw(L, x, y=YC): return (x, y, L - 0.17)     # swimming at the surface of level L
def bspec(path, act='walk', **k): d = dict(path=path, act=act); d.update(k); return d
d1 = lambda x: (x, YC, D1floor(x)); d2 = lambda x: (x, YC, D2floor(x)); t1 = lambda x: (x, YC, T1F)
KD1 = lambda *xs, m='sleep': [('D1', x, m) for x in xs]
KD2 = lambda *xs, m='happy': [('D2', x, m) for x in xs]
# ---- 1-4 hook ----
shot(0.00, 'HOOK: the finished burrow, high and wide, pushing in', ((-3.75, Y0 - 2.15, 0.78), (-2.55, YC, -0.22), 30), cam2=((-3.45, Y0 - 1.55, 0.45), (-2.75, YC, -0.18), 30),
     beaver=bspec([d2(-2.62)], 'idle', head=PI), bmood='happy', kits=KD2(-3.22, -3.04, -2.86), wisps=True, hook=True)
shot(HOOK_T, 'Rewind: the bare bank; the beaver digs a tunnel just above the knee-deep stream', C(-0.62, -0.55, 1.7), cam2=C(-0.82, -0.55, 1.5),
     beaver=bspec([t1(-0.32), t1(-0.78)], 'dig', head=PI, lin=True, mv=(0.0, 0.95)), bmood='determined')
shot(2.86, "He's got a front door", C(-0.62, -0.56, 1.25),
     beaver=bspec([t1(-1.08), t1(-0.66)], 'walk', mv=(0.0, 0.6), look=True), bmood='happy')
shot(4.62, 'A home for his kits', C(-1.68, -0.5, 1.55),
     beaver=bspec([d1(-1.15), d1(-1.48)], 'walk', mv=(0.0, 0.55)), bmood='happy', kits=KD1(-2.0, -1.84))
# ---- 5-11 threat ----
shot(7.05, 'But a wolf on the far bank', Hh(2.0, -0.45, RTOP + 0.45, 2.0),
     wolf=bspec([(2.45, 0.45, RTOP), (2.05, -0.4, RTOP)], 'walk', mv=(0.0, 0.7), look=True), wmood='determined')
shot(8.60, 'He can easily find the door', Hh(1.0, -0.9, -0.35, 3.0),
     wolf=bspec([(1.9, -0.72, RTOP)], 'sniff', head=DEG(185), pitch={'neck': 22}), wmood='determined')
shot(10.66, 'The stream is only knee-deep', C(0.45, -0.72, 2.0),
     wolf=bspec([(1.15, YC + 0.55, BED), (0.5, YC + 0.55, BED)], 'walk', mv=(0.0, 0.9)), wmood='neutral', ripples=True)
shot(12.90, 'The door sits right above the water', C(-0.42, -0.66, 1.1))
shot(14.75, 'Babies sleeping just inside', C(-1.82, -0.55, 1.15), kits=KD1(-2.03, -1.87, -1.71))
shot(17.74, 'One night, the wolf walks right up', Hh(0.2, -0.65, -0.85, 2.6), night=True,
     wolf=bspec([(1.05, -0.15, BED), (0.32, YC + 0.12, BED)], 'walk', mv=(0.0, 0.95)), wmood='angry')
shot(19.50, 'KEY BEAT: he sticks his head in; the family is terrified', C(-0.75, -0.55, 2.6), night=True,
     wolf=bspec([(0.30, YC + 0.02, BED), (0.0, YC + 0.02, BED)], 'headin', head=PI, mv=(0.15, 0.6)), wmood='angry',
     beaver=bspec([d1(-1.45)], 'scared', head=0.0), bmood='scared', kits=KD1(-2.0, -1.86, m='scared'))
# ---- 12-17 dam ----
shot(21.63, 'So the beaver chews through an aspen', Hh(-1.35, 0.5, TOP + 0.3, 1.3),
     beaver=bspec([(-1.66, 0.6, TOP)], 'chew', head=DEG(-3)), bmood='determined')
shot(22.80, 'The tree topples into the stream', Hh(-1.15, 0.45, TOP + 0.25, 2.8),
     beaver=bspec([(-1.66, 0.6, TOP), (-2.0, 0.3, TOP)], 'walk', head=DEG(-10), mv=(0.15, 0.55), back=True), bmood='scared')
shot(24.15, 'He drags the branches into the stream', Hh(0.3, 0.25, L0 + 0.05, 1.8),
     beaver=bspec([sw(L0, -0.25, 0.05), sw(L0, 0.3, 0.5)], 'swim', mv=(0.0, 1.0)), bmood='determined', carry='drag_branch')
shot(26.15, 'Piles them up from bank to bank', Hh(0.35, 0.65, L0 + 0.05, 2.0),
     beaver=bspec([sw(L0, -0.1, 0.52), sw(L0, 0.75, 0.52)], 'swim', mv=(0.0, 0.9)), bmood='determined', carry='drag_branch')
shot(28.33, 'And the water starts to rise', Hh(0.35, 0.35, -0.9, 2.6),
     beaver=bspec([('lvl', 0.1, 0.25)], 'float', head=DEG(70)), bmood='happy')
shot(30.51, "LABEL: That's the dam", Hh(0.35, 0.75, -0.65, 2.2), label=('THE DAM', (0.35, 0.9, -0.42)),
     beaver=bspec([('lvl', 0.15, 0.3)], 'float', head=DEG(60)), bmood='happy')
# ---- 18-23 mud seal ----
shot(31.60, 'But the stream keeps pushing', Hh(0.35, 0.8, -0.6, 1.5), push=True)
shot(33.67, 'Water squirts through the gaps', Hh(0.35, 1.25, -0.85, 1.7, back=1))
shot(35.20, 'Close on a leak', Hh(0.35, 1.3, -0.8, 0.95, back=1))
shot(37.12, 'So he packs mud and stones into the gaps', Hh(0.3, 0.5, -0.45, 1.3),
     beaver=bspec([('lvl', 0.25, 0.44)], 'pack', head=DEG(90)), bmood='determined', carry='mudball')
shot(38.62, 'Until it goes quiet', Hh(0.35, 1.25, -0.85, 1.7, back=1))
shot(41.49, "LABEL: That's the mud seal", Hh(0.35, 0.7, -0.5, 1.7), label=('MUD SEAL', (0.35, 0.74, -0.42)),
     beaver=bspec([('lvl', 0.1, 0.3)], 'float', head=DEG(70)), bmood='happy')
# ---- 24-31 underwater entrance ----
shot(42.90, 'Now the pond is deep: water pours into the old door', C(-0.75, -0.52, 2.2),
     beaver=bspec([d1(-1.62), d1(-1.42)], 'walk', head=0.0, mv=(0.2, 0.6)), bmood='scared')
shot(44.62, 'He plugs the old door with mud', C(-0.8, -0.58, 1.25),
     beaver=bspec([t1(-1.3), t1(-1.02)], 'walk', head=0.0, mv=(0.0, 0.3), then='pack'), bmood='determined')
T2PATH = [d1(-1.95), (-1.8, YC, -0.86), (-1.45, YC, -1.13), (-0.62, YC, -1.13)]
shot(46.00, 'And digs a new tunnel lower down', C(-1.55, -0.82, 1.4), cam2=C(-0.75, -0.98, 1.4),
     beaver=bspec(T2PATH, 'dig', mv=(0.25, 0.97), lin=True, bp='auto'), bmood='determined')
shot(48.40, 'It opens at the bottom of the pond', C(-0.5, -0.95, 1.5), cam2=C(-0.1, -0.95, 1.5),
     beaver=bspec([(-0.85, YC, -1.12), (0.15, YC + 0.04, -0.98)], 'swimu', mv=(0.0, 0.85)), bmood='happy')
shot(50.15, 'The wolf would have to swim down', Hh(0.95, -0.75, -0.25, 2.6),
     wolf=bspec([(1.75, -0.65, RTOP)], 'sniff', head=DEG(185), pitch={'neck': 45, 'head': 12}), wmood='neutral')
shot(52.04, 'In the dark, holding his breath', C(0.7, -0.6, 2.4), night=True,
     wolf=bspec([(1.62, YC + 0.32, RTOP)], 'idle', head=PI, pitch={'neck': 50, 'head': 15}), wmood='scared')
shot(54.24, "Which he won't do: the wolf turns away", Hh(2.05, -0.3, RTOP + 0.45, 2.6),
     wolf=bspec([(1.75, -0.6, RTOP), (2.45, 0.2, RTOP)], 'walk', head=[(0.0, DEG(185)), (0.35, DEG(45))], mv=(0.25, 1.0)), wmood='scared')
shot(55.50, "LABEL: That's an underwater entrance", C(-0.35, -0.88, 1.6), label=('UNDERWATER ENTRANCE', (-0.45, YC, -0.99)),
     beaver=bspec([(0.3, YC + 0.04, -0.97), (-0.65, YC, -1.12)], 'swimu', mv=(0.05, 0.95)), bmood='happy')
# ---- 32-38 dry den ----
shot(57.78, 'But water fills the tunnel', C(-1.35, -0.72, 1.9),
     beaver=bspec([d1(-1.45)], 'scared', head=PI, pitch={'head': 18}), bmood='scared')
shot(59.89, 'The babies are sleeping in a puddle', C(-1.86, -0.62, 1.2), kits=KD1(-2.03, -1.86, m='scared'))
SHPATH = [d1(-1.85), (-2.05, YC, -0.70), (-2.56, YC, -0.40), d2(-2.78)]
shot(62.00, 'So he digs the room up higher', C(-2.35, -0.4, 1.85),
     beaver=bspec(SHPATH, 'dig', mv=(0.12, 0.98), lin=True, bp='auto'), bmood='determined')
shot(63.93, 'Above the waterline', C(-2.2, -0.32, 2.3), waterline=True,
     beaver=bspec([d2(-2.7), d2(-2.88)], 'walk', head=PI, mv=(0.0, 0.4), then='idle'), bmood='happy')
shot(65.30, 'He shreds wood into soft chips', C(-2.9, -0.1, 1.3),
     beaver=bspec([d2(-2.85)], 'chew', head=DEG(-20)), bmood='determined', carry='chew_stick')
shot(66.73, 'Chips soak up every drip', C(-2.9, -0.1, 1.2), kits=KD2(-3.15, -2.93, -2.7))
shot(69.12, "LABEL: That's the dry den", C(-2.78, -0.12, 1.7), label=('DRY DEN', (-2.9, YC, -0.12)),
     beaver=bspec([d2(-2.62)], 'idle', head=PI), bmood='happy', kits=KD2(-3.2, -3.0))
FAMB = bspec([d2(-2.62)], 'idle', head=PI)
shot(70.60, 'But the den is sealed with mud', C(-2.9, -0.08, 1.7), beaver=FAMB, bmood='neutral', kits=KD2(-3.22, -3.04, -2.86, m='neutral'))
shot(72.66, 'The whole family breathing inside', C(-2.9, -0.1, 1.25), beaver=bspec([d2(-2.62)], 'breathe', head=PI), bmood='neutral',
     kits=[('D2', -3.22, 'neutral'), ('D2', -3.04, 'neutral'), ('D2', -2.86, 'neutral')], bigbreath=True)
shot(74.95, 'The air goes stale', C(-2.9, -0.1, 1.25), beaver=bspec([d2(-2.62)], 'scared', head=PI), bmood='scared',
     kits=[('D2', -3.22, 'sleep'), ('D2', -3.04, 'sleep'), ('D2', -2.86, 'scared')], stale=True)
shot(76.40, 'So he digs a small hole up to the surface', C(-2.92, -0.02, 1.15, side=-0.16, lift=0.06),
     beaver=bspec([d2(-2.66)], 'digup', head=DEG(200)), bmood='determined')
shot(79.30, 'And covers it with a pile of sticks', Hh(-3.0, YC + 0.12, TOP + 0.15, 1.3),
     beaver=bspec([(-2.62, YC + 0.12, TOP), (-2.8, YC + 0.12, TOP), (-2.62, YC + 0.12, TOP)], 'walk', head=PI, mv=(0.0, 1.0)), bmood='determined', carry='drag_branch')
shot(81.08, 'So air can get through', C(-2.95, 0.0, 1.4), wisps=True, beaver=FAMB, bmood='happy', kits=KD2(-3.22, -3.04, -2.86))
shot(82.50, "But paws can't", C(-3.0, 0.1, 2.0),
     wolf=bspec([(-3.55, YC + 0.08, TOP)], 'paw', head=0.0, pitch={'neck': 30}), wmood='angry', beaver=FAMB, bmood='neutral', kits=KD2(-3.22, -3.04, -2.86, m='scared'))
shot(84.00, "LABEL: That's a natural air vent", C(-2.95, 0.0, 1.6), wisps=True, label=('AIR VENT', (VENTX, YC, TOP + 0.05)),
     beaver=FAMB, bmood='happy', kits=KD2(-3.22, -3.04, -2.86))
# ---- 46-58 winter ----
shot(86.15, 'But then winter comes', Hh(0.0, 0.5, -0.4, 3.2), snowfall=True)
shot(88.26, 'The pond freezes', Hh(0.35, -0.2, L1, 1.8), snowfall=True)
shot(90.00, 'The trees they eat are on the other side of the ice', C(0.35, -0.68, 1.6),
     beaver=bspec([(0.15, YC + 0.12, L1 - 0.36), (0.42, YC + 0.12, L1 - 0.30)], 'bump', mv=(0.0, 0.6), head=DEG(10)), bmood='scared')
shot(92.81, 'So in the fall, he drags branches toward the pond', Hh(-0.75, -0.6, TOP + 0.15, 1.7),
     beaver=bspec([(-1.55, -0.72, TOP), (-0.72, -0.82, TOP)], 'walk', mv=(0.0, 1.0)), bmood='determined', carry='fall_branch')
shot(94.40, 'Sinks them down to the bottom, beside the door', C(-0.05, -0.75, 1.6),
     beaver=bspec([(0.8, YC - 0.14, L1 - 0.15), (0.5, YC - 0.14, -0.72), (0.32, YC - 0.14, BED + 0.14)], 'swimu', mv=(0.0, 1.0), bp='auto'), bmood='determined', carry='fall_branch')
shot(95.69, 'And jams them into the mud: a food cache', C(0.05, -0.85, 1.25),
     beaver=bspec([(0.32, YC - 0.14, BED + 0.1)], 'pack', head=PI, pitch={'chest': 25}), bmood='determined', carry='fall_branch')
shot(97.38, 'Right outside the door', C(-0.45, -0.8, 1.9), label=('FOOD CACHE', (0.1, YC, -0.6)),
     beaver=bspec([(0.1, YC - 0.12, -0.97), (-0.7, YC, -1.12)], 'swimu', mv=(0.2, 1.0)), bmood='happy')
shot(98.90, 'The bark stays fresh for months', C(0.1, -0.85, 1.05))
shot(101.16, 'All winter, he swims out under the ice', C(-0.2, -0.82, 1.6),
     beaver=bspec([(-0.8, YC, -1.12), (-0.05, YC - 0.08, -0.98)], 'swimu', mv=(0.0, 0.95)), bmood='happy')
shot(102.70, '...to eat', C(0.05, -0.85, 1.05),
     beaver=bspec([(-0.08, YC - 0.08, -0.98)], 'chewu', head=0.0), bmood='happy', carry='chew_stick')
shot(104.68, 'Up on the ice, the wolf walks right over them', C(0.25, -0.5, 2.3), cam2=C(-2.35, -0.2, 2.5),
     wolf=bspec([(0.35, 1.6, L1 + 0.035), (0.35, YC + 0.5, L1 + 0.035)], 'walk', mv=(0.0, 1.0)), wmood='neutral',
     beaver=FAMB, bmood='happy', kits=KD2(-3.2, -3.0))
shot(106.90, "And never knows they're there", C(-2.55, -0.05, 2.4, lift=0.18), cam2=C(-2.45, -0.05, 3.0, lift=0.2),
     wolf=bspec([(-1.3, YC + 0.42, TOP + 0.02), (-3.2, YC + 0.42, TOP + 0.02)], 'walk', head=PI, mv=(0.0, 1.0)), wmood='neutral',
     beaver=FAMB, bmood='happy', kits=KD2(-3.22, -3.04, -2.86))
END = 109.6
for i, s in enumerate(S): s['end'] = S[i + 1]['t'] if i + 1 < len(S) else END
NF = F(END) - 1
sc.frame_start, sc.frame_end = 1, NF
LOG('shots', len(S), 'frames', NF)

# ---------------- global timelines ----------------
def pwl(t, pts):
    if t <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts[:-1], pts[1:]):
        if t <= b: return va + (vb - va) * sm((t - a) / (b - a))
    return pts[-1][1]
POND = [(28.33, L0), (30.5, -0.64), (31.6, -0.58), (37.1, -0.50), (41.5, -0.42), (42.9, L1)]
WBLV = [(48.11, -0.78), (57.9, -0.78), (59.6, -0.72), (59.9, -0.72), (61.3, -0.68), (62.2, -0.68), (63.9, -0.45), (64.6, L1)]
def pondL(t): return pwl(t, POND)
def season(t): return 'summer' if t < 86.15 else ('fall' if 92.81 <= t < 98.90 else 'winter')
def is_night(t): return 17.74 <= t < 21.63 or 52.04 <= t < 54.24
def keyall(objs, f, on):
    for o in objs: vis(o, f, on)
def tree_of(g): return [g] + list(g.children_recursive)
ALLF = range(1, NF + 1)
def tf(f): return (f - 1) / FPS
# bank states
for i, (ts, o) in enumerate(BANK_STATES):
    te = BANK_STATES[i + 1][0] if i + 1 < len(BANK_STATES) else 1e9
    vis(o, 1, ts <= 0);
    if ts > 0: vis(o, F(ts), True)
    if te < 1e9: vis(o, F(te), False)
# pond level + ripples
for f in range(F(28.0), F(43.3)):
    L = pondL(tf(f)); pond.scale.z = L - BED; pond.keyframe_insert('scale', index=2, frame=f)
    rip_pond.location.z = L; rip_pond.keyframe_insert('location', index=2, frame=f)
for f in (1, F(28.0) - 1):
    pond.scale.z = L0 - BED; pond.keyframe_insert('scale', index=2, frame=f); rip_pond.location.z = L0; rip_pond.keyframe_insert('location', index=2, frame=f)
pond.scale.z = L1 - BED; pond.keyframe_insert('scale', index=2, frame=F(43.3)); rip_pond.location.z = L1; rip_pond.keyframe_insert('location', index=2, frame=F(43.3))
for s in S:   # downstream ripples flow; reset on every cut
    f0, f1 = F(s['t']), F(s['end']) - 1
    rip_down.location.y = 0.0; rip_down.keyframe_insert('location', index=1, frame=f0)
    rip_down.location.y = 0.35 * (f1 - f0) / FPS; rip_down.keyframe_insert('location', index=1, frame=f1)
    rip_pond.location.y = 0.0 if not s.get('push') else 0.0; rip_pond.keyframe_insert('location', index=1, frame=f0)
    rip_pond.location.y = (0.08 if s['t'] < 28.33 else 0.03) * (f1 - f0) / FPS; rip_pond.keyframe_insert('location', index=1, frame=f1)
# burrow water
vis(WA, 1, False); vis(WA, F(42.90), True); vis(WA, F(48.11), False); WAL.location.z = -0.66; WAL.keyframe_insert('location', index=2, frame=1)
vis(WB, 1, False); vis(WB, F(48.11), True)
for f in range(F(48.0), F(65.0)):
    WBL.location.z = pwl(tf(f), WBLV); WBL.keyframe_insert('location', index=2, frame=f)
# plug
keyall(tree_of(plug), 1, False); keyall(tree_of(plug), F(44.99), True)
for f in range(F(44.95), F(45.95)):
    k = sm((tf(f) - 44.99) / 0.9); plug.scale = (max(0.02, k), 1, max(0.3, k)); plug.keyframe_insert('scale', frame=f)
# hero tree: chew, fall, lie in the stream
keyall(tree_of(tree), 1, True); keyall(tree_of(tree), F(24.15), False); keyall(tree_of(hstump), 1, False); keyall(tree_of(hstump), F(22.99), True)
for f in range(F(21.63), F(24.4)):
    t = tf(f)
    if t < 22.99: ry = 0.012 * math.sin(t * 40) * sm((t - 21.8) / 0.5)
    else:
        k = min(1.0, (t - 22.99) / 0.62); ry = DEG(87) * k * k
        if k >= 1.0: ry = DEG(87) - DEG(4) * math.exp(-(t - 23.61) * 6) * abs(math.sin((t - 23.61) * 18))
    tree.rotation_euler = (0, ry, 0); tree.keyframe_insert('rotation_euler', frame=f)
tree.rotation_euler = (0, 0, 0); tree.keyframe_insert('rotation_euler', frame=1)
keyall(tree_of(chips_ground), 1, False)
for i, c in enumerate(CHIPS_G):
    vis(c, 1, False); vis(c, F(21.75 + i * 0.065), True); vis(c, F(31.0), False)
# dam sticks drop in, in build order
for (u, o) in dam_sticks:
    ta = 24.6 + u * 5.4; z = o.location.z
    vis(o, 1, False); vis(o, F(ta), True)
    for j in range(7):
        o.location.z = z + 0.14 * (1 - j / 6) ** 2; o.keyframe_insert('location', index=2, frame=F(ta) + j)
for (u, o) in dam_mud:
    vis(o, 1, False); vis(o, F(37.35 + u * 2.9), True)
    s0 = tuple(o.scale)
    for j in range(6):
        k = 0.3 + 0.7 * j / 5; o.scale = (s0[0] * k, s0[1] * k, s0[2] * k); o.keyframe_insert('scale', frame=F(37.35 + u * 2.9) + j)
for j_, o in enumerate(LEAKS):
    vis(o, 1, False); vis(o, F(33.6), True); vis(o, F(40.35), False); s0 = tuple(o.scale)
    for f in range(F(33.6), F(40.4)):
        t = tf(f); k = 1.0 - sm((t - 38.7) / 1.6); p = 1 + 0.25 * math.sin(t * 25 + j_ * 2)
        o.scale = (s0[0] * k, s0[1] * k, s0[2] * k * p); o.keyframe_insert('scale', frame=f)
# den chips, drip, stale air, vent pile, air wisps
for i, c in enumerate(den_chips):
    vis(c, 1, False); vis(c, F(65.45 + 1.2 * i / len(den_chips)), True)
vis(drip, 1, False); vis(drip, F(66.73), True); vis(drip, F(69.12), False)
for f in range(F(66.73), F(69.12)):
    ph = ((tf(f) - 66.73) / 0.8) % 1.0; drip.location.z = D2['zf'] + D2['H'] - 0.03 - ph * ph * (D2['H'] - 0.02); drip.keyframe_insert('location', index=2, frame=f)
for i, w in enumerate(stale):
    vis(w, 1, False); vis(w, F(74.95), True); vis(w, F(76.4), False); z0 = w.location.z
    for f in range(F(74.95), F(76.4), 2):
        t = tf(f); w.location.z = z0 + 0.012 * math.sin(t * 3 + i); w.rotation_euler.y = t * 1.5 + i; w.keyframe_insert('location', index=2, frame=f); w.keyframe_insert('rotation_euler', index=1, frame=f)
for i, o in enumerate(pile_sticks):
    ta = 79.45 + 0.95 * i / len(pile_sticks); z = o.location.z
    vis(o, 1, False); vis(o, F(ta), True)
    for j in range(7): o.location.z = z + 0.12 * (1 - j / 6) ** 2; o.keyframe_insert('location', index=2, frame=F(ta) + j)
for w in wisps: vis(w, 1, False)
for s in S:
    if s.get('wisps'):
        f0, f1 = F(s['t']), F(s['end']) - 1
        for i, w in enumerate(wisps):
            vis(w, f0, True); vis(w, f1 + 1, False)
            for f in range(f0, f1 + 1):
                ph = ((tf(f) - s['t']) / 1.4 + i / 3) % 1.0
                w.location = (VENTX + 0.02 * math.sin(ph * 9 + i), Y0 + 0.02, D2['zf'] + 0.25 + ph * 0.6); w.scale = (0.03 + 0.03 * ph,) * 3
                w.keyframe_insert('location', frame=f); w.keyframe_insert('scale', frame=f)
# seasons: snow, ice, snowfall, cache
GRASS = MATS['grass']; LEAFM = [m for n, m in MATS.items() if n.startswith('leaf')]
def rgbnode(m): n = [x for x in m.node_tree.nodes if x.type == 'RGB']; return n[0] if n else None
leaf_orig = {m.name: tuple(rgbnode(m).outputs[0].default_value) for m in LEAFM if rgbnode(m)}
grass_orig = tuple(rgbnode(GRASS).outputs[0].default_value)
SOILTOPS = [SOILB.node_tree.nodes['Color Ramp'].color_ramp.elements[-1], SOILR.node_tree.nodes['Color Ramp'].color_ramp.elements[-1]]
for o in SNOW + ICE: vis(o, 1, False)
for s in S:
    f = F(s['t']); se = season(s['t']); night = is_night(s['t'])
    for o in SNOW: vis(o, f, se == 'winter')
    for o in ICE: vis(o, f, se == 'winter' and s['t'] >= 88.26)
    rgbnode(GRASS).outputs[0].default_value = (*srgb('#f2f6fa'), 1) if se == 'winter' else ((*srgb('#c2c76a'), 1) if se == 'fall' else grass_orig)
    rgbnode(GRASS).outputs[0].keyframe_insert('default_value', frame=f)
    for SOILTOP in SOILTOPS: SOILTOP.color = (*srgb('#f2f6fa'), 1) if se == 'winter' else ((*srgb('#c2c76a'), 1) if se == 'fall' else (*srgb('#9fd16b'), 1)); SOILTOP.keyframe_insert('color', frame=f)
    for m in LEAFM:
        if m.name in leaf_orig:
            rgbnode(m).outputs[0].default_value = (*srgb('#eef3f7'), 1) if se == 'winter' else ((*srgb('#f39a3a'), 1) if se == 'fall' else leaf_orig[m.name])
            rgbnode(m).outputs[0].keyframe_insert('default_value', frame=f)
    h, z = SKY['night' if night else 'day']
    SKY_H.outputs[0].default_value = (*srgb(h), 1); SKY_Z.outputs[0].default_value = (*srgb(z), 1)
    SKY_H.outputs[0].keyframe_insert('default_value', frame=f); SKY_Z.outputs[0].keyframe_insert('default_value', frame=f)
    sc.view_settings.exposure = -0.55 if night else 0.0; sc.view_settings.keyframe_insert('exposure', frame=f)
    rip_pond.hide_render = False
    for r in RIPS + list(rip_down.children): vis(r, f, not (se == 'winter' and s['t'] >= 88.26))
vis(ICE[0], F(88.80), True)   # freezes on the word
for o in ICE[1:]: vis(o, F(88.80), True)
for o in ICE: vis(o, F(88.26), False)
for fl in SNOWF: vis(fl, 1, False)
random.seed(3)
FLK = [(random.uniform(-1.8, 2.2), random.uniform(-1.2, 2.5), random.uniform(0, 1), random.uniform(0.25, 0.4)) for _ in SNOWF]
for s in S:
    if s.get('snowfall'):
        f0, f1 = F(s['t']), F(s['end']) - 1
        for fl, (x, y, ph, sp) in zip(SNOWF, FLK):
            vis(fl, f0, True); vis(fl, f1 + 1, False)
            for f in range(f0, f1 + 1, 3):
                t = tf(f); z = 1.6 - ((t * sp + ph * 2.0) % 2.0)
                fl.location = (x + 0.05 * math.sin(t * 2 + ph * 6), y, z); fl.keyframe_insert('location', frame=f)
CACHE_N = [(92.81, 7), (95.9, 9), (96.25, 11), (96.6, 13), (96.95, 15), (97.25, 18)]
for g in CACHE: keyall(tree_of(g), 1, False)
vis(CACHE_MOUND, 1, False); vis(CACHE_MOUND, F(92.81), True)
for ta, n in CACHE_N:
    for g in CACHE[:n]: keyall(tree_of(g), F(ta), True)
LOG('timelines')

# ---------------- actors, per frame ----------------
co, tgt = camera((0, -4, 0), (0, 0, 0), 30)
BEXTRA = BE + [o for v in BM.values() for o in v]
WEXTRA = WE + [o for v in WM.values() for o in v]
CARRY = {'drag_branch': drag_branch, 'fall_branch': fall_branch, 'chew_stick': chew_stick, 'mudball': mudball}
# the autumn branch is gripped in the teeth: parented to the head bone, butt end in the mouth, trailing back and to one side down to the ground
bpy.context.view_layer.update()
_m = BA.matrix_world @ Vector((0.455, 0.0, 0.14))
_p, _y = math.radians(12), math.radians(180 + 40)        # trail backwards, 33 deg to the beaver's right (-y), sloping to the ground
fall_branch.parent = BA; fall_branch.parent_type = 'BONE'; fall_branch.parent_bone = 'head'
bpy.context.view_layer.update()
fall_branch.matrix_world = Matrix.Translation(_m) @ Euler((0, _p, _y)).to_matrix().to_4x4() @ Matrix.Diagonal((1 / BSC,) * 3 + (1,))
keyall(tree_of(jam_branch), 1, False)
JAM = []
for g in CARRY.values(): keyall(tree_of(g), 1, False)
for p in DIRT + FLY + BUBS: vis(p, 1, False)
def rotv(vx, vz, a):  # rotate (x, z) nose-down by a
    return vx * math.cos(a) + vz * math.sin(a), -vx * math.sin(a) + vz * math.cos(a)
def mouth(pos, head, bp, pitch, s=BSC):
    a = DEG(pitch.get('chest', 0) + pitch.get('head', 0))
    hx, hz = rotv(0.20, 0.01, DEG(pitch.get('chest', 0)))
    mx, mz = rotv(0.25, -0.06, a)
    loc = Vector((0.02 + hx + mx, 0, 0.19 + hz + mz)) * s
    return Vector(pos) + Euler((0, bp, head)).to_matrix() @ loc
def heading_at(spec, k, d, prev):
    h = spec.get('head')
    if isinstance(h, list):
        for (ka, ha), (kb, hb) in zip(h[:-1], h[1:]):
            if k <= kb:
                dh = (hb - ha + PI) % (2 * PI) - PI; return ha + dh * sm((k - ka) / max(kb - ka, 1e-6))
        return h[-1][1] if k > h[-1][0] else h[0][1]
    if h is not None: return h
    if Vector((d.x, d.y)).length > 1e-4:
        a = math.atan2(d.y, d.x)
        if spec.get('back'): a += PI
        return a
    return prev
def resolve(pts, t):
    out = []
    for p in pts:
        if p[0] == 'lvl': out.append((p[1], p[2], pondL(t) - 0.17))
        else: out.append(p)
    return out
def particles(pool, f, on, origin=None, R=None, t=0.0, back=0.32, up=0.22, rate=2.6, spread=0.05):
    for i, p in enumerate(pool):
        if not on:
            continue
        ph = (t * rate + i / len(pool)) % 1.0
        local = Vector((-back * ph + 0.03, spread * math.sin(i * 2.3), up * math.sin(PI * ph) - 0.02 * ph))
        p.location = origin + R @ local; p.rotation_euler = (t * 7 + i, t * 5, i); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
def bubbles(f, on, origin, t):
    for i, p in enumerate(BUBS):
        if not on: continue
        ph = (t * 0.9 + i / len(BUBS)) % 1.0
        p.location = origin + Vector((0.02 * math.sin(i * 3 + t * 6), 0.0, 0.5 * ph)); p.scale = (0.008 + 0.01 * ph,) * 3
        p.keyframe_insert('location', frame=f); p.keyframe_insert('scale', frame=f)
BLINK_T = 2.7
def blink(eyes, f, t, off, on=True):
    ph = ((t + off) % BLINK_T) / BLINK_T; closed = on and ph > 0.965
    for o in eyes:
        s0 = EYE0[o.name]; o.scale = (s0[0], s0[1], s0[2] * (0.12 if closed else 1.0)); o.keyframe_insert('scale', index=2, frame=f)
def key_ink(objs, f, cam, center, sc_=1.0):
    d = (Vector(cam) - Vector(center)).length
    w = 3.6 * d * 36 / 30 / 1920
    for o in objs:
        if 'ink' in o.modifiers:
            m = o.modifiers['ink']; m.thickness = w / max(sc_ * max(o.scale), 1e-6) if o.parent is None or o.parent.type == 'ARMATURE' else w / max(sc_ * max(o.scale), 1e-6); m.keyframe_insert('thickness', frame=f)
B_MESH = [o for o in BA.children if o.type == 'MESH']; W_MESH = [o for o in WA_.children if o.type == 'MESH']
INFO = []
for si, s in enumerate(S):
    f0, f1 = F(s['t']), F(s['end']) - 1; T0s, T1s = s['t'], s['end']; dur = T1s - T0s
    (cl, ct, lens) = s['cam']; cl, ct = Vector(cl), Vector(ct)
    co.data.lens = lens; co.data.keyframe_insert('lens', frame=f0)
    # carry props default hidden
    used = s.get('carry')
    for name, g in CARRY.items(): keyall(tree_of(g), f0, name == used)
    for p in DIRT + FLY + BUBS: vis(p, f0, False)
    # ---------- beaver ----------
    b = s.get('beaver')
    if b:
        vis(BA, f0, True); keyall(B_MESH, f0, True)
        set_mood(BM, BE, f0, s.get('bmood', 'neutral'))
        key_ink(B_MESH, f0, cl, resolve(b['path'], T0s)[0], BSC)
        act0 = b['act']; mv = b.get('mv', (0.0, 1.0)); dist = 0.0; prevp = None; hd = PI; partic = None
        for p in (DIRT if act0 in ('dig', 'digup') else FLY if act0 in ('chew',) else BUBS if act0 in ('swimu', 'chewu', 'bump') or (act0 == 'pack' and s['t'] > 90) else []):
            vis(p, f0, True); vis(p, f1 + 1, False)
        for f in range(f0, f1 + 1):
            t = tf(f); lt = t - T0s; k = (t - T0s) / dur
            m = (k - mv[0]) / (mv[1] - mv[0]); m = max(0.0, min(1.0, m)); m = m if b.get('lin') else sm(m)
            pts = resolve(b['path'], t); pos, d = along(pts, m)
            moving = mv[0] <= k <= mv[1] and len(pts) > 1
            act = act0 if (moving or not b.get('then')) else b['then']
            if prevp is not None: dist += (pos - prevp).length
            prevp = pos.copy()
            hd = heading_at(b, k, d, hd)
            bp = 0.0
            if b.get('bp') == 'auto' and Vector((d.x, d.y)).length > 1e-4:
                bp = max(-0.5, min(0.5, math.atan2(-d.z, Vector((d.x, d.y)).length)))
                if d.x * math.cos(hd) + d.y * math.sin(hd) < 0: bp = -bp
            pitch = dict(b.get('pitch', {})); feet = {}; u = None; P = Vector(pos)
            w2 = 2 * PI
            if act in ('walk', 'carry'):
                u = dist / 0.22
                pitch['chest'] = pitch.get('chest', 0) + 2 * math.sin(w2 * dist / 0.22 * 2); pitch['tail'] = pitch.get('tail', 0) + 4 * math.sin(w2 * dist / 0.22)
                if not moving: pitch['head'] = pitch.get('head', 0) + 3 * math.sin(w2 * 0.4 * lt); u = dist / 0.22
                if b.get('look') and not moving: pitch['head'] = pitch.get('head', 0) - 8 * sm((lt - dur * 0.6) / 0.3)
            elif act in ('idle', 'breathe', 'scared'):
                br = 4 if act == 'breathe' else 2
                pitch['chest'] = pitch.get('chest', 0) + br * math.sin(w2 * 0.45 * lt); pitch['head'] = pitch.get('head', 0) + 3 * math.sin(w2 * 0.3 * lt + 1)
                pitch['tail'] = pitch.get('tail', 0) + 5 * math.sin(w2 * 0.35 * lt)
                if act == 'scared':
                    pitch['head'] = pitch.get('head', 0) - 10; P = P + Vector((0.004 * math.sin(lt * 70), 0, 0))
                    feet = {'FL': (-0.02, 0, 0), 'FR': (-0.02, 0, 0)}
            elif act in ('dig', 'digup'):
                fq = 2.4; a = w2 * fq * lt
                u = dist / 0.22 if moving else None
                if act == 'dig':
                    pitch['head'] = pitch.get('head', 0) + 14 + 9 * math.sin(a); pitch['chest'] = pitch.get('chest', 0) + 6 * math.sin(a + 0.6)
                    feet.update({'FL': (0.05 * math.sin(a), 0, 0.035 * max(0, math.sin(a))), 'FR': (0.05 * math.sin(a + PI), 0, 0.035 * max(0, math.sin(a + PI)))})
                else:
                    pitch['chest'] = -14 + 4 * math.sin(a + 0.6); pitch['head'] = -26 + 8 * math.sin(a)
                    feet.update({'FL': (0.04, 0, 0.11 + 0.05 * math.sin(a)), 'FR': (0.04, 0, 0.11 + 0.05 * math.sin(a + PI))})
                pitch['tail'] = 8 * math.sin(a * 0.5)
            elif act in ('chew', 'chewu'):
                a = w2 * 3.2 * lt
                pitch['head'] = pitch.get('head', 0) + 4 * math.sin(a * 2); pitch['chest'] = pitch.get('chest', 0) + 2 * math.sin(a)
                feet.update({'FL': (0.05, 0, 0.05), 'FR': (0.05, 0, 0.05)}) if act == 'chewu' or used == 'chew_stick' else None
                if act == 'chewu': P = P + Vector((0, 0, 0.01 * math.sin(w2 * 0.6 * lt)))
            elif act == 'pack':
                a = w2 * 1.7 * lt
                pitch['chest'] = pitch.get('chest', 0) + 8 * max(0, math.sin(a)); pitch['head'] = pitch.get('head', 0) + 10 * max(0, math.sin(a))
                feet.update({'FL': (0.03 + 0.06 * max(0, math.sin(a)), 0, 0.06), 'FR': (0.03 + 0.06 * max(0, math.sin(a + 0.4)), 0, 0.06)})
                P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.025 * max(0, math.sin(a))
            if act in ('swim', 'swimu', 'float', 'bump') or (act == 'pack' and pos.z < pondL(t) - 0.05) or act == 'chewu':
                a = w2 * (1.7 if act != 'float' else 0.9) * lt
                feet.update({'HL': (-0.12 + 0.06 * math.sin(a), 0.02, 0.07 + 0.03 * math.cos(a)), 'HR': (-0.12 + 0.06 * math.sin(a + PI), -0.02, 0.07 + 0.03 * math.cos(a + PI))})
                if act != 'pack': feet.update({'FL': (-0.06, 0, 0.06), 'FR': (-0.06, 0, 0.06)})
                pitch['tail'] = pitch.get('tail', 0) + 14 * math.sin(a); pitch['chest'] = pitch.get('chest', 0) + 3 * math.sin(a + 1)
                P = P + Vector((0, 0, 0.012 * math.sin(a)))
                if act == 'bump': P = P + Vector((0, 0, 0.05 * max(0, math.sin(w2 * 0.9 * lt)) ** 3))
                u = None
            pose(BA, BT, 'b', f, P, hd, bp=bp, u=u, stride=0.22, lift=0.03, pitch=pitch, feet=feet, s=BSC)
            blink(BE, f, t, 0.0, s.get('bmood') not in ('happy', 'sleep'))
            R = Euler((0, bp, hd)).to_matrix(); mo = mouth(P, hd, bp, pitch)
            if used:
                g = CARRY[used]
                if used == 'fall_branch':
                    if act0 == 'pack' and f == f0: JAM.append((f0 + int(0.35 * FPS), f1))
                elif used == 'drag_branch':
                    lift_ = 0.05 if pos.z >= TOP - 0.01 else 0.02
                    g.location = mo + R @ Vector((-0.27, 0.13, lift_)); g.rotation_euler = (0.0, -bp, hd + 0.3 + 0.12 * math.sin(lt * 3))
                elif used == 'chew_stick':
                    g.location = mo + R @ Vector((0.01, 0, -0.01)); g.rotation_euler = (0, 0, hd + PI / 2 + 0.25 * math.sin(lt * 5))
                elif used == 'mudball':
                    g.location = mo + R @ Vector((0.03, 0, -0.03)); g.rotation_euler = (0, 0, 0)
                    sk = 1.0 - 0.6 * ((lt % 1.2) / 1.2); g.scale = (sk,) * 3; g.keyframe_insert('scale', frame=f)
                if used != 'fall_branch': g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
            if act0 in ('dig', 'digup'):
                fo = Vector(P) + R @ (Vector((0.28, 0, 0.06 if act0 == 'dig' else 0.2)) * BSC)
                particles(DIRT, f, True, fo, R, lt, back=0.4 if act0 == 'dig' else 0.25, up=0.2 if act0 == 'dig' else -0.1)
            if act0 == 'chew':
                particles(FLY, f, True, mo, R, lt, back=0.25, up=0.18, rate=2.0, spread=0.12)
            if act0 in ('swimu', 'chewu', 'bump') or (act0 == 'pack' and s['t'] > 90):
                bubbles(f, True, mo, lt)
    else:
        hide_actor(BA, BEXTRA, f0)
    # ---------- wolf ----------
    w = s.get('wolf')
    if w:
        vis(WA_, f0, True); keyall(W_MESH, f0, True); set_mood(WM, WE, f0, s.get('wmood', 'neutral'))
        key_ink(W_MESH, f0, cl, w['path'][0], 1.0)
        mv = w.get('mv', (0.0, 1.0)); dist = 0.0; prevp = None; hd = PI
        for f in range(f0, f1 + 1):
            t = tf(f); lt = t - T0s; k = (t - T0s) / dur
            m = sm(max(0.0, min(1.0, (k - mv[0]) / (mv[1] - mv[0])))); pos, d = along(w['path'], m)
            moving = mv[0] <= k <= mv[1] and len(w['path']) > 1
            if prevp is not None: dist += (pos - prevp).length
            prevp = pos.copy(); hd = heading_at(w, k, d, hd)
            pitch = dict(w.get('pitch', {})); feet = {}; u = dist / 0.72; P = Vector(pos); act = w['act']; a = 2 * PI * lt
            pitch['tail1'] = pitch.get('tail1', 0) + 6 * math.sin(a * 0.8); pitch['chest'] = pitch.get('chest', 0) + 1.5 * math.sin(a * 0.5)
            if act == 'sniff': pitch['neck'] = pitch.get('neck', 0) + 8 * math.sin(a * 1.6); pitch['head'] = pitch.get('head', 0) + 6 * math.sin(a * 3.2)
            if act == 'walk' and w.get('look') and not moving: pitch['neck'] = pitch.get('neck', 0) + 10 * sm((lt - dur * 0.7) / 0.3)
            if act == 'headin':
                kk = sm((k - 0.1) / 0.5); pitch['neck'] = 30 + 30 * kk + 4 * math.sin(a * 2.5) * kk; pitch['head'] = 8 + 10 * kk
            if act == 'paw':
                ph = (lt * 1.6) % 1.0; feet['FL'] = (0.18 + 0.06 * math.sin(2 * PI * ph), 0.0, 0.14 * max(0, math.sin(2 * PI * ph)))
                pitch['neck'] = pitch.get('neck', 0) + 6 * math.sin(a * 1.6)
            pose(WA_, WT, 'w', f, P, hd, u=u, stride=0.72, lift=0.06, pitch=pitch, feet=feet, s=1.0)
            blink(WE, f, t, 1.1, s.get('wmood') not in ('happy', 'sleep'))
    else:
        hide_actor(WA_, WEXTRA, f0)
    # ---------- kits ----------
    ks = s.get('kits', [])
    for kidx, (root, M, eyes, P_) in enumerate(KITS):
        on = kidx < len(ks)
        for o in P_: vis(o, f0, on)
        if not on:
            for o in eyes + [o for v in M.values() for o in v]: vis(o, f0, False)
            root.location = PARK; root.keyframe_insert('location', frame=f0); continue
        den_, x, md = ks[kidx]; z = D1floor(x) if den_ == 'D1' else D2floor(x)
        set_mood(M, eyes, f0, md); key_ink(P_, f0, cl, (x, YC, z), 0.45)
        root.rotation_euler = (0, 0, math.radians(200 if kidx % 2 else -20)); root.keyframe_insert('rotation_euler', frame=f0)
        base = Vector((x, YC + (0.08 if kidx % 2 else -0.06), z))
        for f in range(f0, f1 + 1):
            lt = tf(f) - T0s; ph = kidx * 1.3
            amp = 0.07 if s.get('bigbreath') else (0.035 if md == 'sleep' else 0.025)
            br = math.sin(2 * PI * (0.32 if md == 'sleep' else 0.5) * lt + ph)
            root.scale = (0.45 * (1 - 0.01 * br), 0.45 * (1 + amp * 0.5 * br), 0.45 * (1 + amp * br))
            L_ = base.copy()
            if md == 'scared': L_.x += 0.004 * math.sin(lt * 75 + ph)
            if md == 'happy': L_.z += 0.025 * max(0.0, math.sin(2 * PI * 0.8 * lt + ph)) ** 4
            root.location = L_; root.keyframe_insert('location', frame=f); root.keyframe_insert('scale', frame=f)
    INFO.append(dict(n=si + 1, f0=f0, f1=f1, t=round(s['t'], 3), end=round(s['end'], 3), txt=s['txt'], label=s['label'][0] if s.get('label') else None,
                     _label3d=s['label'][1] if s.get('label') else None, waterline=bool(s.get('waterline'))))
    if si % 10 == 0: LOG('keyed shot', si + 1)

# ---------------- one continuous camera (bru3D: no cuts, the camera glides between beats) ----------------
POSES = []
for i, s_ in enumerate(S):
    (cl, ct, lens) = s_['cam']; cl, ct = Vector(cl), Vector(ct)
    if s_.get('cam2'): cl2, ct2 = Vector(s_['cam2'][0]), Vector(s_['cam2'][1])
    else:
        dv = ct - cl; side = Vector((dv.y, -dv.x, 0)).normalized() * dv.length * 0.035 * (1 if i % 2 else -1)
        cl2 = cl + dv * 0.12 + side; ct2 = ct + side * 0.5
    POSES.append((cl, ct, cl2, ct2))
def cpose(i, t):
    s_ = S[i]; k = sm((t - s_['t']) / (s_['end'] - s_['t'])); cl, ct, cl2, ct2 = POSES[i]; return cl.lerp(cl2, k), ct.lerp(ct2, k)
GLIDES = []
for i in range(len(S) - 1):
    b = S[i + 1]['t']; g = min(0.42, 0.35 * (S[i]['end'] - S[i]['t']), 0.35 * (S[i + 1]['end'] - S[i + 1]['t']))
    if S[i].get('hook'): g = 0.22
    dist = (POSES[i][2] - POSES[i + 1][0]).length
    GLIDES.append((b, g, dist))
def blend(ca, ta_, cb, tb_, w, dist):
    c = ca.lerp(cb, w) + Vector((0, 0, 1)) * 0.12 * dist * math.sin(PI * w)
    return c, ta_.lerp(tb_, w)
si = 0
for f in ALLF:
    t = tf(f)
    while si + 1 < len(S) and t >= S[si + 1]['t']: si += 1
    c, tg_ = cpose(si, t)
    if si + 1 < len(S):
        b, g, dist = GLIDES[si]
        if t > b - g:
            w = sm((t - (b - g)) / (2 * g)); c2, t2 = cpose(si + 1, t); c, tg_ = blend(c, tg_, c2, t2, w, dist)
    if si > 0:
        b, g, dist = GLIDES[si - 1]
        if t < b + g:
            w = sm((t - (b - g)) / (2 * g)); c0, t0 = cpose(si - 1, t); c, tg_ = blend(c0, t0, c, tg_, w, dist)
    co.location = c; tgt.location = tg_; co.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
for inf, (b, g, dist) in zip(INFO[1:], GLIDES): inf['glide'] = [round(b, 3), round(g, 3), round(dist, 3)]
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
# ---------------- hook: everything finished for the first beat, then rewind ----------------
FH = F(HOOK_T)
def fval(o, path, idx, frame):
    fc = o.animation_data.action.fcurves.find(path, index=idx); return fc.evaluate(frame)
for (u, o) in dam_sticks:
    z = fval(o, 'location', 2, F(24.6 + u * 5.4) + 7); vis(o, 1, True); vis(o, FH, False)
    o.location.z = z; o.keyframe_insert('location', index=2, frame=1); o.keyframe_insert('location', index=2, frame=FH - 1)
for o in pile_sticks:
    fc = o.animation_data.action.fcurves.find('location', index=2); z = fc.keyframe_points[-1].co[1]
    vis(o, 1, True); vis(o, FH, False); o.location.z = z; o.keyframe_insert('location', index=2, frame=1); o.keyframe_insert('location', index=2, frame=FH - 1)
for (u, o) in dam_mud:
    fc = [o.animation_data.action.fcurves.find('scale', index=j) for j in range(3)]; sc3 = [c.keyframe_points[-1].co[1] for c in fc]
    vis(o, 1, True); vis(o, FH, False); o.scale = sc3; o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=FH - 1)
for o in tree_of(plug): vis(o, 1, True); vis(o, FH, False)
plug.scale = (1, 1, 1); plug.keyframe_insert('scale', frame=1); plug.keyframe_insert('scale', frame=FH - 1)
for o in den_chips: vis(o, 1, True); vis(o, FH, False)
for g_ in CACHE: keyall(tree_of(g_), 1, True); keyall(tree_of(g_), FH, False)
vis(CACHE_MOUND, 1, True); vis(CACHE_MOUND, FH, False)
vis(WB, 1, True); vis(WB, FH, False)
for fr, z in ((1, L1), (FH - 1, L1), (FH, -0.78)): WBL.location.z = z; WBL.keyframe_insert('location', index=2, frame=fr)
for fr, z in ((1, L1), (FH - 1, L1), (FH, L0)):
    pond.scale.z = z - BED; pond.keyframe_insert('scale', index=2, frame=fr); rip_pond.location.z = z; rip_pond.keyframe_insert('location', index=2, frame=fr)
keyall(tree_of(tree), 1, False); keyall(tree_of(tree), FH, True)
keyall(tree_of(hstump), 1, True); keyall(tree_of(hstump), FH, False)
LOG('camera path + hook')

for (fs, fe) in JAM:
    sc.frame_set(fs); M0 = fall_branch.matrix_world.copy()
    keyall(tree_of(fall_branch), fs, False); keyall(tree_of(jam_branch), fs, True)
    l0, q0, _s = M0.decompose()
    l1 = Vector((0.08, Y0 + 0.37, BED + 0.0)); q1 = Euler((0, -PI / 2, 0.4)).to_quaternion()
    jam_branch.rotation_mode = 'QUATERNION'
    for f in range(fs, NF + 1):
        k = sm((f - fs) / (0.8 * FPS)); sink = 0.07 * sm((f - fs - 0.8 * FPS) / (0.3 * FPS))
        up = Vector((0, 0, 0.12 * math.sin(PI * k)))
        jam_branch.location = l0.lerp(l1, k) + up - Vector((0, 0, sink)); jam_branch.rotation_quaternion = q0.slerp(q1, k)
        jam_branch.keyframe_insert('location', frame=f); jam_branch.keyframe_insert('rotation_quaternion', frame=f)
        if f > fs + 1.2 * FPS: break
# branch vs beaver: no branch vertex inside the beaver body (BVH test on the evaluated meshes)
from mathutils.bvhtree import BVHTree
bad = 0; tested = 0
for f in range(F(92.81), F(98.9), 6):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    if BA.hide_render: continue
    body = [o for o in B_MESH if o.name.endswith('_body')][0]; be = body.evaluated_get(dg)
    bvh = BVHTree.FromObject(be, dg); mi = be.matrix_world.inverted()
    for g in (fall_branch, jam_branch):
        for o in g.children:
            if o.hide_render: continue
            for v in o.data.vertices:
                p_ = mi @ (o.matrix_world @ v.co); loc, nrm, idx, dist = bvh.find_nearest(p_); tested += 1
                if loc is not None and (p_ - loc).dot(nrm) < -0.004: bad += 1
print('BRANCHCHECK inside-body verts: %d of %d' % (bad, tested))

# ---------------- interpolation ----------------
CONST = ('hide_render', 'hide_viewport', 'lens', 'thickness', 'exposure', 'default_value', 'color')
def fix_interp(ad):
    if ad and ad.action:
        for fc in ad.action.fcurves:
            mode = 'CONSTANT' if fc.data_path.endswith(CONST) else 'LINEAR'
            for kp in fc.keyframe_points: kp.interpolation = mode
for idb in list(bpy.data.objects) + [sc, sc.world.node_tree, co.data, SOILB.node_tree, SOILR.node_tree] + [m.node_tree for m in bpy.data.materials if m.node_tree]:
    fix_interp(idb.animation_data)
# rip_down, plug etc are linear; constant fixes done
# fixed ink widths on the set (no per-frame keys -> fast renders)
CAMS = [Vector(s['cam'][0]) for s in S]
for o in bpy.data.objects:
    if o.type == 'MESH' and 'ink' in o.modifiers and not (o.animation_data and o.animation_data.action and any('thickness' in fc.data_path for fc in o.animation_data.action.fcurves)):
        p = o.matrix_world.translation; ds = sorted((p - c).length for c in CAMS); d = ds[len(ds) // 4]
        o.modifiers['ink'].thickness = 3.6 * d * 36 / 30 / 1920 / max(max(o.matrix_world.to_scale()), 1e-6)
LOG('interp + ink')
# ---------------- checks (ray casts: heads not hidden, in frame) + label anchors ----------------
SEE = ('pond', 'down', 'wnet', 'wold', 'ripple', 'leak', 'wisp', 'cav_', 'bubble', 'flake', 'stalewisp', 'drip', 'clod', 'flychip', 'iceslab', 'crack', 'bankL_ink', 'bankR_ink', 'bed_ink')
def first_hit(a, b):
    dg = bpy.context.evaluated_depsgraph_get(); d = (b - a); L = d.length; d.normalize(); o = a.copy(); travelled = 0.0
    for _ in range(16):
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o, d, distance=L - travelled)
        if not ok: return None, None
        travelled += (loc - o).length
        if not ob.name.startswith(SEE) and not ob.hide_render: return ob, travelled
        o = loc + d * 0.002; travelled += 0.002
    return None, None
def owner(ob):
    n = ob.name
    for k in ('beaver', 'wolf', 'kit'):
        if n.startswith(k): return k
    p = ob.parent
    while p:
        if p.name.startswith(('beaver', 'wolf', 'kitroot')): return p.name[:4]
        p = p.parent
    return None
for inf, s in zip(INFO, S):
    probs = []
    for fr in (min(inf['f0'] + 27, (inf['f0'] + inf['f1']) // 2), (inf['f0'] + inf['f1']) // 2, max(inf['f1'] - 27, (inf['f0'] + inf['f1']) // 2)):
        sc.frame_set(fr); cam = co.matrix_world.translation.copy(); pts = []
        if s.get('beaver'): pts += [('beaver head', BA.matrix_world @ BA.pose.bones['head'].tail, 'beav'), ('beaver body', BA.matrix_world @ BA.pose.bones['chest'].head, 'beav')]
        if s.get('wolf'): pts += [('wolf head', WA_.matrix_world @ WA_.pose.bones['head'].tail, 'wolf'), ('wolf body', WA_.matrix_world @ WA_.pose.bones['chest'].head, 'wolf')]
        for kk, _ in enumerate(s.get('kits', [])): pts.append(('kit%d' % kk, KITS[kk][0].matrix_world.translation + Vector((0, 0, 0.06)), 'kit'))
        for name, P_, who in pts:
            v = world_to_camera_view(sc, co, P_)
            if not (0.03 < v.x < 0.97 and 0.05 < v.y < 0.97 and v.z > 0): probs.append('f%d %s out of frame (%.2f, %.2f)' % (fr, name, v.x, v.y)); continue
            ob, dist = first_hit(cam, P_)
            if ob is not None and (P_ - cam).length - dist > 0.06 and (owner(ob) or '')[:4] != who[:4]: probs.append('f%d %s hidden behind %s' % (fr, name, ob.name))
        # horizon check: bottom corners of the frame must hit ground, not sky
        for (vx, vy) in ((0.02, 0.02), (0.98, 0.02), (0.5, 0.02)):
            dvec = (co.matrix_world @ Vector(((vx - 0.5) * 0.675, (vy - 0.5) * 1.2, -1.0)) - cam)
            ok = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam, dvec.normalized(), distance=400)[0]
            if not ok: probs.append('f%d sky at bottom of frame (%.2f)' % (fr, vx))
    mid = (inf['f0'] + inf['f1']) // 2; sc.frame_set(mid)
    if inf['_label3d']:
        p = world_to_camera_view(sc, co, Vector(inf['_label3d'])); inf['label_xy'] = (round(p.x * 1080), round((1 - p.y) * 1920))
        if not (60 < inf['label_xy'][0] < 1020 and 120 < inf['label_xy'][1] < 1450): probs.append('label anchor off safe area %s' % (inf['label_xy'],))
    if inf['waterline']:
        a = world_to_camera_view(sc, co, Vector((-3.6, YC - 0.25, L1))); b_ = world_to_camera_view(sc, co, Vector((BANK_X, YC - 0.25, L1)))
        inf['waterline_xy'] = [(round(a.x * 1080), round((1 - a.y) * 1920)), (round(b_.x * 1080), round((1 - b_.y) * 1920))]
    inf.pop('_label3d'); inf['checks'] = sorted(set(probs))
for inf in INFO: print('CHECK %02d %s' % (inf['n'], '; '.join(inf['checks']) if inf['checks'] else 'ok'))
json.dump(INFO, open(os.path.join(KIT, os.environ.get('SHOTS_OUT', 'shots.json')), 'w'), indent=1)
sc.frame_set(1)
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KIT, os.environ.get('FILM_OUT', 'film.blend')))
LOG('saved', NF, 'frames')
