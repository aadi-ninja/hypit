# part 2 of film.py (exec'd in its namespace): shot list, ONE continuous performance per character,
# one continuous camera, global-clock water/sky/season, checks, save.   (round 3)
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
def sw(L, x, y=YC): return (x, y, L - 0.17)
def bspec(path, act='walk', **k): d = dict(path=path, act=act); d.update(k); return d
d1 = lambda x: (x, YC, D1floor(x)); d2 = lambda x: (x, YC, D2floor(x)); t1 = lambda x: (x, YC, T1F)
K1 = (-2.03, -1.87, -1.71); K2 = (-3.22, -3.04, -2.86)
KD1 = lambda m='sleep': [('D1', x, m) for x in K1]
KD2 = lambda m='happy': [('D2', x, m) for x in K2]
ICE_Z = L1 + 0.035
# sky transitions on a beat boundary: camera tilts up into the sky, the world changes while it looks up, then tilts down
SKY = {17.74: dict(kind='night', up=0.6, hold=1.4, down=0.6), 21.63: dict(kind='dawn', up=0.35, hold=0.5, down=0.4),
       92.81: dict(kind='fall', up=0.35, hold=0.5, down=0.4), 98.90: dict(kind='winter', up=0.35, hold=0.5, down=0.4)}
# ---- 1-4: the beaver digs ----
shot(0.00, 'The beaver digs a tunnel into the riverbank, just above the knee-deep stream', C(-0.5, -0.5, 2.5, lift=0.32), cam2=C(-0.62, -0.58, 1.35),
     beaver=bspec([t1(-0.24), t1(-0.80)], 'dig', head=PI, lin=True, mv=(0.0, 0.97)), bmood='determined')
shot(2.86, "He's got a front door", C(-0.62, -0.56, 1.25),
     beaver=bspec([t1(-0.80), t1(-0.62)], 'walk', mv=(0.1, 0.55), look=True), bmood='happy', kits=KD1())
shot(4.62, 'A home for his kits', C(-1.68, -0.5, 1.55),
     beaver=bspec([t1(-0.62), t1(-1.15), d1(-1.48)], 'walk', mv=(0.0, 0.7)), bmood='happy', kits=KD1())
# ---- 5-11 threat ----
shot(7.05, 'But a wolf on the far bank', Hh(2.0, -0.45, RTOP + 0.45, 2.0),
     wolf=bspec([(2.9, 1.6, RTOP), (2.05, -0.4, RTOP)], 'walk', mv=(0.0, 0.75), look=True, enter=True), wmood='determined')
shot(8.60, 'He can easily find the door', Hh(1.0, -0.9, -0.35, 3.0),
     wolf=bspec([(1.9, -0.72, RTOP)], 'sniff', head=DEG(185), pitch={'neck': 22}), wmood='determined')
shot(10.66, 'The stream is only knee-deep', C(0.45, -0.72, 2.0),
     wolf=bspec([(1.4, YC + 0.55, RTOP), (1.0, YC + 0.55, BED), (0.5, YC + 0.55, BED)], 'walk', mv=(0.0, 0.9)), wmood='neutral')
shot(12.90, 'The door sits right above the water', C(-0.2, -0.66, 1.5),
     wolf=bspec([(0.5, YC + 0.55, BED)], 'sniff', head=PI, pitch={'neck': 30}), wmood='determined')
shot(14.75, 'Babies sleeping just inside', C(-1.82, -0.55, 1.15), kits=KD1())
shot(17.74, 'One night: sunset, the moon rises, the wolf walks right up', Hh(0.2, -0.65, -0.85, 2.6),
     wolf=bspec([(1.05, -0.15, BED), (0.32, YC + 0.12, BED)], 'walk', mv=(0.45, 0.98)), wmood='angry')
shot(19.50, 'KEY BEAT: he sticks his head in; the family is terrified', C(-0.75, -0.55, 2.6),
     wolf=bspec([(0.30, YC + 0.02, BED), (0.0, YC + 0.02, BED)], 'headin', head=PI, mv=(0.1, 0.5)), wmood='angry',
     beaver=bspec([d1(-1.45)], 'scared', head=0.0), bmood='scared', kits=KD1('scared'))
# ---- 12-17 dam ----
shot(21.63, 'Dawn. So the beaver chews through an aspen', Hh(-1.35, 0.5, TOP + 0.3, 1.3),
     beaver=bspec([(-1.66, 0.6, TOP)], 'chew', head=DEG(-3)), bmood='determined', wolf_gone=True)
shot(22.80, 'The tree topples into the stream', Hh(-1.15, 0.45, TOP + 0.25, 2.8),
     beaver=bspec([(-1.66, 0.6, TOP), (-2.0, 0.3, TOP)], 'walk', head=DEG(-10), mv=(0.15, 0.55), back=True), bmood='scared')
shot(24.15, 'He drags the branches into the stream', Hh(-0.3, 0.25, L0 + 0.15, 2.4), cam2=Hh(0.25, 0.3, L0 + 0.05, 1.8),
     beaver=bspec([(-2.0, 0.3, TOP), (-0.55, 0.15, TOP), sw(L0, -0.25, 0.1), sw(L0, 0.3, 0.5)], 'auto', mv=(0.0, 1.0)), bmood='determined', carry='sum_branch')
shot(26.15, 'Piles them up from bank to bank', Hh(0.35, 0.65, L0 + 0.05, 2.0),
     beaver=bspec([sw(L0, 0.3, 0.5), sw(L0, 0.75, 0.52)], 'swim', mv=(0.0, 0.8)), bmood='determined', carry='sum_branch')
shot(28.33, 'And the water starts to rise', Hh(0.35, 0.35, -0.9, 2.6),
     beaver=bspec([('lvl', 0.1, 0.25)], 'float', head=DEG(70)), bmood='happy')
shot(30.51, "LABEL: That's the dam", Hh(0.35, 0.75, -0.65, 2.2), label=('THE DAM', (0.35, 0.9, -0.42)),
     beaver=bspec([('lvl', 0.15, 0.3)], 'float', head=DEG(60)), bmood='happy')
# ---- 18-23 mud seal ----
shot(31.60, 'But the stream keeps pushing', Hh(0.35, 0.8, -0.6, 1.5))
shot(33.67, 'Water squirts through the gaps', Hh(0.35, 1.25, -0.85, 1.7, back=1), beaver=bspec([('lvl', 0.2, 0.32)], 'float', head=DEG(80)), bmood='scared')
shot(35.20, 'Close on a leak', Hh(0.35, 1.3, -0.8, 0.95, back=1))
shot(37.12, 'So he packs mud and stones into the gaps', Hh(0.3, 0.5, -0.45, 1.3),
     beaver=bspec([('lvl', 0.25, 0.44)], 'pack', head=DEG(90)), bmood='determined', carry='mudball')
shot(38.62, 'Until it goes quiet', Hh(0.35, 1.25, -0.85, 1.7, back=1))
shot(41.49, "LABEL: That's the mud seal", Hh(0.35, 0.7, -0.5, 1.7), label=('MUD SEAL', (0.35, 0.74, -0.42)),
     beaver=bspec([('lvl', 0.1, 0.3), (-0.05, YC + 0.1, -0.5)], 'auto', head=None, mv=(0.45, 1.0)), bmood='happy')
# ---- 24-31 underwater entrance ----
shot(42.90, 'Now the pond is deep: water pours into the old door', C(-0.75, -0.52, 2.2),
     beaver=bspec([(-0.05, YC + 0.1, -0.5), (-0.3, YC, -0.66), t1(-0.8), d1(-1.42)], 'auto', mv=(0.0, 0.7)), bmood='scared')
shot(44.62, 'He plugs the old door with mud', C(-0.8, -0.58, 1.25),
     beaver=bspec([d1(-1.42), t1(-1.3), t1(-1.02)], 'walk', head=None, mv=(0.0, 0.35), then='pack'), bmood='determined')
T2PATH = [t1(-1.02), d1(-1.6), d1(-1.95), (-1.8, YC, -0.86), (-1.45, YC, -1.13), (-0.62, YC, -1.13)]
shot(46.00, 'And digs a new tunnel lower down', C(-1.55, -0.82, 1.4), cam2=C(-0.75, -0.98, 1.4),
     beaver=bspec(T2PATH, 'dig', mv=(0.0, 0.97), lin=True, bp='auto'), bmood='determined')
shot(48.40, 'It opens at the bottom of the pond', C(-0.5, -0.95, 1.5), cam2=C(-0.1, -0.95, 1.5),
     beaver=bspec([(-0.62, YC, -1.12), (0.15, YC + 0.04, -0.98)], 'swimu', mv=(0.0, 0.85)), bmood='happy')
shot(50.15, 'The wolf would have to swim down', Hh(0.95, -0.75, -0.25, 2.6),
     wolf=bspec([(2.9, 1.5, RTOP), (1.75, -0.65, RTOP)], 'walk', mv=(0.0, 0.6), then='sniff', head=None, pitch={'neck': 40, 'head': 12}, enter=True), wmood='neutral',
     beaver=bspec([(0.15, YC + 0.04, -0.98), (0.4, YC + 0.04, -0.95)], 'swimu', mv=(0.0, 1.0)), bmood='happy')
shot(52.04, 'In the dark, holding his breath', C(0.7, -0.6, 2.4),
     wolf=bspec([(1.62, YC + 0.32, RTOP)], 'idle', head=PI, pitch={'neck': 50, 'head': 15}), wmood='scared')
shot(54.24, "Which he won't do: the wolf turns away", Hh(2.05, -0.3, RTOP + 0.45, 2.6),
     wolf=bspec([(1.62, YC + 0.32, RTOP), (2.2, -0.2, RTOP), (2.7, 0.7, RTOP)], 'walk', mv=(0.15, 1.0), exit=True), wmood='scared')
shot(55.50, "LABEL: That's an underwater entrance", C(-0.35, -0.88, 1.6), label=('UNDERWATER ENTRANCE', (-0.45, YC, -0.99)),
     beaver=bspec([(0.4, YC + 0.04, -0.97), (-0.65, YC, -1.12)], 'swimu', mv=(0.05, 0.95)), bmood='happy')
# ---- 32-38 dry den ----
shot(57.78, 'But water fills the tunnel', C(-1.35, -0.72, 1.9),
     beaver=bspec([(-0.65, YC, -1.12), (-1.45, YC, -1.12), (-1.78, YC, -0.84), d1(-1.6), d1(-1.45)], 'auto', mv=(0.0, 0.6), then='scared'), bmood='scared')
shot(59.89, 'The babies are sleeping in a puddle', C(-1.86, -0.62, 1.2), kits=KD1('scared'))
SHPATH = [d1(-1.45), d1(-1.85), (-2.05, YC, -0.70), (-2.56, YC, -0.40), d2(-2.78)]
shot(62.00, 'So he digs the room up higher', C(-2.35, -0.4, 1.85),
     beaver=bspec(SHPATH, 'dig', mv=(0.0, 0.98), lin=True, bp='auto'), bmood='determined')
shot(63.93, 'Above the waterline; the kits climb up after him', C(-2.2, -0.32, 2.3), waterline=True,
     beaver=bspec([d2(-2.78), d2(-2.62)], 'walk', head=PI, mv=(0.0, 0.35), then='idle'), bmood='happy', kits=KD2('happy'))
shot(65.30, 'He shreds wood into soft chips', C(-2.9, -0.1, 1.3),
     beaver=bspec([d2(-2.62)], 'chew', head=DEG(-20)), bmood='determined', carry='chew_stick')
shot(66.73, 'Chips soak up every drip', C(-2.9, -0.1, 1.2), kits=KD2('happy'))
shot(69.12, "LABEL: That's the dry den", C(-2.78, -0.12, 1.7), label=('DRY DEN', (-2.9, YC, -0.12)),
     beaver=bspec([d2(-2.62)], 'idle', head=PI), bmood='happy')
FAMB = bspec([d2(-2.62)], 'idle', head=PI)
shot(70.60, 'But the den is sealed with mud', C(-2.9, -0.08, 1.7), beaver=FAMB, bmood='neutral', kits=KD2('neutral'))
shot(72.66, 'The whole family breathing inside', C(-2.9, -0.1, 1.25), beaver=bspec([d2(-2.62)], 'breathe', head=PI), bmood='neutral', kits=KD2('neutral'), bigbreath=True)
shot(74.95, 'The air goes stale', C(-2.9, -0.1, 1.25), beaver=bspec([d2(-2.62)], 'scared', head=PI), bmood='scared',
     kits=[('D2', K2[0], 'sleep', 0.17), ('D2', K2[1], 'sleep', 0.2), ('D2', K2[2], 'scared', 0.17)])
VENT_UNDER = (-2.70, YC, None)
shot(76.40, 'So he digs a small hole straight up to the surface', C(-2.92, -0.02, 1.15, side=-0.16, lift=0.06),
     beaver=bspec([(-2.76, YC + 0.05, D2floor(-2.76)), (-2.80, YC + 0.04, D2floor(-2.80)), (-3.02, YC - 0.02, -0.06), (-3.04, YC - 0.02, TOP - 0.02), (-2.86, YC + 0.12, TOP)], 'digup', head=DEG(200),
                  mv=(0.72, 1.0), pre=0.25, climb=True), bmood='determined', kits=[('D2', -3.32, 'scared', 0.2), ('D2', -3.2, 'scared', 0.24), ('D2', -2.5, 'scared', 0.18)])
shot(79.30, 'And covers it with a pile of sticks', Hh(-3.0, YC + 0.12, TOP + 0.15, 1.3),
     beaver=bspec([(-2.86, YC + 0.12, TOP), (-2.62, YC + 0.18, TOP), (-2.9, YC + 0.1, TOP), (-3.04, YC - 0.02, TOP - 0.02), (-3.02, YC - 0.02, -0.06), d2(-2.70)], 'walk',
                  mv=(0.0, 0.98), climb=True), bmood='determined', carry='sum_branch')
shot(81.08, 'So air can get through', C(-2.95, 0.0, 1.4), beaver=FAMB, bmood='happy', kits=KD2('happy'))
shot(82.50, "But paws can't", C(-3.0, 0.1, 2.0),
     wolf=bspec([(-4.6, -0.5, TOP), (-3.55, YC + 0.08, TOP)], 'walk', mv=(0.0, 0.6), then='paw', head=None, pitch={'neck': 30}, enter=True), wmood='angry',
     beaver=FAMB, bmood='neutral', kits=KD2('scared'))
shot(84.00, "LABEL: That's a natural air vent", C(-2.95, 0.0, 1.6), label=('AIR VENT', (VENTX, YC, TOP + 0.05)),
     wolf=bspec([(-3.55, YC + 0.08, TOP), (-4.9, 1.5, TOP)], 'walk', mv=(0.2, 1.0), exit=True), wmood='neutral',
     beaver=FAMB, bmood='happy', kits=KD2('happy'))
# ---- 46-58 winter ----
shot(86.15, 'But then winter comes: leaves fall, snow starts, the grass whitens', Hh(-0.2, 0.4, -0.35, 2.6), cam2=Hh(0.0, 0.6, -0.25, 3.4),
     beaver=bspec([d2(-2.62), (-2.56, YC, -0.40), (-2.05, YC, -0.70), d1(-1.75), (-1.78, YC, -0.84), (-1.45, YC, -1.12), (-0.4, YC, -1.12), (0.0, YC + 0.1, -1.0)],
                  'auto', mv=(0.05, 1.0)), bmood='neutral')
shot(88.26, 'The pond freezes, ice spreading from the banks', Hh(0.35, -0.2, L1, 1.8), cam2=Hh(0.35, -0.1, L1, 2.2),
     beaver=bspec([(0.0, YC + 0.1, -1.0), (0.15, YC + 0.12, L1 - 0.36)], 'swimu', mv=(0.0, 1.0)), bmood='neutral')
shot(90.00, 'The trees they eat are on the other side of the ice', C(0.35, -0.68, 1.6),
     beaver=bspec([(0.15, YC + 0.12, L1 - 0.36), (0.42, YC + 0.12, L1 - 0.30)], 'bump', mv=(0.0, 0.6), head=DEG(10)), bmood='scared')
shot(92.81, 'Flashback: so in the fall, he drags branches toward the pond', Hh(-0.75, -0.6, TOP + 0.15, 1.7),
     beaver=bspec([(-1.55, -0.72, TOP), (-0.72, -0.82, TOP)], 'walk', mv=(0.45, 1.0)), bmood='determined', carry='fall_branch')
shot(94.40, 'Sinks them down to the bottom, beside the door', C(-0.05, -0.75, 1.6),
     beaver=bspec([(-0.72, -0.82, TOP), (-0.48, -0.85, TOP), (0.05, -0.95, L1 - 0.15), (0.5, YC - 0.14, -0.72), (0.32, YC - 0.14, BED + 0.14)], 'auto', mv=(0.0, 1.0), bp='auto'),
     bmood='determined', carry='fall_branch')
shot(95.69, 'And jams them into the mud: a food cache', C(0.05, -0.85, 1.25),
     beaver=bspec([(0.32, YC - 0.14, BED + 0.1)], 'pack', head=PI, pitch={'chest': 25}), bmood='determined', carry='fall_branch')
shot(97.38, 'Right outside the door', C(-0.45, -0.8, 1.9), label=('FOOD CACHE', (0.1, YC, -0.6)),
     beaver=bspec([(0.32, YC - 0.14, BED + 0.1), (0.1, YC - 0.12, -0.97), (-0.7, YC, -1.12)], 'swimu', mv=(0.1, 1.0)), bmood='happy')
shot(98.90, 'Winter again: the bark stays fresh for months', C(0.1, -0.85, 1.05))
shot(101.16, 'All winter, he swims out under the ice', C(-0.2, -0.82, 1.6),
     beaver=bspec([(-0.7, YC, -1.12), (-0.05, YC - 0.08, -0.98)], 'swimu', mv=(0.0, 0.95)), bmood='happy')
CHEW = bspec([(-0.05, YC - 0.08, -0.98)], 'chewu', head=0.0)
shot(102.70, '...to eat', C(0.05, -0.85, 1.05), beaver=CHEW, bmood='happy', carry='chew_stick')
shot(104.68, 'Up on the ice, the wolf walks right over him', C(0.25, -0.5, 2.3), cam2=C(-2.35, -0.2, 2.5),
     wolf=bspec([(1.9, 0.9, RTOP), (1.3, 0.55, RTOP), (0.9, 0.45, ICE_Z), (0.35, YC + 0.5, ICE_Z)], 'walk', mv=(0.0, 1.0), enter=True), wmood='neutral',
     beaver=CHEW, bmood='happy', carry='chew_stick', kits=KD2('happy'))
shot(106.90, "And never knows they're there", C(-2.55, -0.05, 2.4, lift=0.18), cam2=C(-2.45, -0.05, 3.0, lift=0.2),
     wolf=bspec([(0.35, YC + 0.5, ICE_Z), (-0.3, YC + 0.5, ICE_Z), (-0.58, YC + 0.45, TOP + 0.02), (-3.2, YC + 0.42, TOP + 0.02)], 'walk', mv=(0.0, 1.0)), wmood='neutral',
     beaver=CHEW, bmood='happy', carry='chew_stick', kits=KD2('happy'))
END = 109.6
for i, s in enumerate(S): s['end'] = S[i + 1]['t'] if i + 1 < len(S) else END
NF = F(END) - 1
sc.frame_start, sc.frame_end = 1, NF
LOG('shots', len(S), 'frames', NF)
def sky_window(b):
    k = SKY[b]; return (b - k['hold'] / 2 - k['up'], b - k['hold'] / 2, b + k['hold'] / 2, b + k['hold'] / 2 + k['down'])

# ---------------- global timelines (one clock) ----------------
def pwl(t, pts):
    if t <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts[:-1], pts[1:]):
        if t <= b: return va + (vb - va) * sm((t - a) / (b - a))
    return pts[-1][1]
POND = [(28.33, L0), (30.5, -0.64), (31.6, -0.58), (37.1, -0.50), (41.5, -0.42), (42.9, L1)]
WBLV = [(48.11, -0.78), (57.9, -0.78), (59.6, -0.72), (59.9, -0.72), (61.3, -0.68), (62.2, -0.68), (63.9, -0.45), (64.6, L1)]
def pondL(t): return pwl(t, POND)
WINTER_A, WINTER_B = 86.35, 87.7          # leaves fall, grass whitens
FREEZE_A, FREEZE_B = 88.35, 89.75         # ice spreads from the banks
def in_fall(t): return 92.81 <= t < 98.90
def winter_k(t):
    if in_fall(t): return 0.0
    if t >= 98.90: return 1.0
    return sm((t - WINTER_A) / (WINTER_B - WINTER_A))
def ice_k(t):
    if in_fall(t): return 0.0
    if t >= 98.90: return 1.0
    return sm((t - FREEZE_A) / (FREEZE_B - FREEZE_A))
def keyall(objs, f, on):
    for o in objs: vis(o, f, on)
def tree_of(g): return [g] + list(g.children_recursive)
ALLF = range(1, NF + 1)
def tf(f): return (f - 1) / FPS
def wlevel(p, t):
    """water surface over point p (pond, stream or flooded burrow)"""
    if p[0] > BANK_X: return pondL(t) if p[1] < DAMY0 + 0.2 else L0
    if t >= 48.11: return pwl(t, WBLV)
    if 42.9 <= t < 48.11 and p[0] > -1.25 and p[2] < -0.4: return -0.66
    return -9.0
# bank states
for i, (ts, o) in enumerate(BANK_STATES):
    te = BANK_STATES[i + 1][0] if i + 1 < len(BANK_STATES) else 1e9
    vis(o, 1, ts <= 0)
    if ts > 0: vis(o, F(ts), True)
    if te < 1e9: vis(o, F(te), False)
# pond level
for f in range(F(28.0), F(43.3)):
    pond.scale.z = pondL(tf(f)) - BED; pond.keyframe_insert('scale', index=2, frame=f)
for f in (1, F(28.0) - 1):
    pond.scale.z = L0 - BED; pond.keyframe_insert('scale', index=2, frame=f)
pond.scale.z = L1 - BED; pond.keyframe_insert('scale', index=2, frame=F(43.3))
# ripples: periodic fields (copies at +-P) clipped by a world-y mask, slid on ONE global clock -> wraps are invisible, nothing resets
def masked_ripple_mat(name, ya, yb):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb('#d8f1ff'), 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ')
    a = N.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = ya
    b = N.new('ShaderNodeMath'); b.operation = 'LESS_THAN'; b.inputs[1].default_value = yb
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
    L = nt.links; L.new(g.outputs['Position'], sp.inputs[0]); L.new(sp.outputs[1], a.inputs[0]); L.new(sp.outputs[1], b.inputs[0])
    L.new(a.outputs[0], mm.inputs[0]); L.new(b.outputs[0], mm.inputs[1]); L.new(mm.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'DITHERED'; return m
P_POND, P_DOWN = 2.2, 8.8
def periodic(parent, P, mat):
    kids = list(parent.children)
    for r in kids:
        r.data.materials[0] = mat
        for sgn in (-1, 1):
            c = r.copy(); sc.collection.objects.link(c); c.parent = parent; c.location.y = r.location.y + sgn * P
    return list(parent.children)
RIPS = periodic(rip_pond, P_POND, masked_ripple_mat('rip_pond_m', Y0 + 0.02, DAMY0 + 0.15))
RIPD = periodic(rip_down, P_DOWN, masked_ripple_mat('rip_down_m', DAMY0 + 0.25, Y1))
off_p = 0.0
for f in ALLF:
    t = tf(f)
    off_p += (0.25 if t < 26.0 else 0.04) / FPS
    rip_pond.location = (0.0, off_p % P_POND, pondL(t)); rip_pond.keyframe_insert('location', frame=f)
    rip_down.location.y = (0.35 * t) % P_DOWN; rip_down.keyframe_insert('location', index=1, frame=f)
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
    vis(c, 1, False); vis(c, F(22.3 + i * 0.03), True); vis(c, F(31.0), False)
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
for i, c in enumerate(den_chips):
    vis(c, 1, False); vis(c, F(65.45 + 1.2 * i / len(den_chips)), True)
vis(drip, 1, False); vis(drip, F(66.73), True); vis(drip, F(69.12), False)
for f in range(F(66.73), F(69.12)):
    ph = ((tf(f) - 66.73) / 0.8) % 1.0; drip.location.z = D2['zf'] + D2['H'] - 0.03 - ph * ph * (D2['H'] - 0.02); drip.keyframe_insert('location', index=2, frame=f)
for i, w in enumerate(stale):
    vis(w, 1, False); vis(w, F(74.95), True); vis(w, F(76.4), False); z0 = w.location.z
    for f in range(F(74.95), F(76.4), 2):
        t = tf(f); w.location.z = z0 + 0.012 * math.sin(t * 3 + i); w.rotation_euler.y = t * 1.5 + i; w.keyframe_insert('location', index=2, frame=f); w.keyframe_insert('rotation_euler', index=1, frame=f)
# vent pile: sticks drop while he arranges them; the last ones land after he slips back down the hole
for i, o in enumerate(pile_sticks):
    ta = 79.5 + 1.45 * i / len(pile_sticks); z = o.location.z
    vis(o, 1, False); vis(o, F(ta), True)
    for j in range(7): o.location.z = z + 0.12 * (1 - j / 6) ** 2; o.keyframe_insert('location', index=2, frame=F(ta) + j)
# air wisps: one clock, 81.08 -> winter
for w in wisps: vis(w, 1, False); vis(w, F(81.08), True); vis(w, F(86.15), False)
for f in range(F(81.08), F(86.15)):
    t = tf(f)
    for i, w in enumerate(wisps):
        ph = (t / 1.4 + i / 3) % 1.0
        w.location = (VENTX + 0.02 * math.sin(ph * 9 + i), Y0 + 0.02, D2['zf'] + 0.25 + ph * 0.6); w.scale = (0.03 + 0.03 * ph,) * 3
        w.keyframe_insert('location', frame=f); w.keyframe_insert('scale', frame=f)
# ---- seasons, sky, night: smooth, on one clock ----
GRASS = MATS['grass']; LEAFM = [m for n, m in MATS.items() if n.startswith('leaf')]
def rgbnode(m): n = [x for x in m.node_tree.nodes if x.type == 'RGB']; return n[0] if n else None
leaf_orig = {m.name: tuple(rgbnode(m).outputs[0].default_value) for m in LEAFM if rgbnode(m)}
grass_orig = tuple(rgbnode(GRASS).outputs[0].default_value)
SOILTOPS = [SOILB.node_tree.nodes['Color Ramp'].color_ramp.elements[-1], SOILR.node_tree.nodes['Color Ramp'].color_ramp.elements[-1]]
def mixc(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(4))
WGR = (*srgb('#f2f6fa'), 1); FGR = (*srgb('#c2c76a'), 1); SGR = (*srgb('#9fd16b'), 1); WLF = (*srgb('#eef3f7'), 1); FLF = (*srgb('#f39a3a'), 1)
DAYH, DAYZ = (*srgb('#cdeeff'), 1), (*srgb('#a9dcfb'), 1)
DUSKH, DUSKZ = (*srgb('#ffb27a'), 1), (*srgb('#7d6bb5'), 1)
NIGHTH, NIGHTZ = (*srgb('#2c4272'), 1), (*srgb('#18244a'), 1)
DAWNH, DAWNZ = (*srgb('#ffc9a0'), 1), (*srgb('#8fb7e8'), 1)
WINH, WINZ = (*srgb('#dfe9f2'), 1), (*srgb('#b8cde0'), 1)
NA, NB = sky_window(17.74)[1], sky_window(17.74)[2]        # sunset -> night during the hold
DA, DB = sky_window(21.63)[1], sky_window(21.63)[2]        # night -> dawn -> day
def night_k(t):
    if t < NA or t > DB: return 0.0
    if t <= NB: return sm((t - NA) / (NB - NA))
    if t < DA: return 1.0
    return 1.0 - sm((t - DA) / (DB - DA))
def sky_cols(t):
    if NA <= t <= NB:
        k = (t - NA) / (NB - NA)
        return (mixc(DAYH, DUSKH, sm(k / 0.5)), mixc(DAYZ, DUSKZ, sm(k / 0.5))) if k < 0.5 else (mixc(DUSKH, NIGHTH, sm((k - 0.5) / 0.5)), mixc(DUSKZ, NIGHTZ, sm((k - 0.5) / 0.5)))
    if NB < t < DA: return NIGHTH, NIGHTZ
    if DA <= t <= DB:
        k = (t - DA) / (DB - DA)
        return (mixc(NIGHTH, DAWNH, sm(k / 0.5)), mixc(NIGHTZ, DAWNZ, sm(k / 0.5))) if k < 0.5 else (mixc(DAWNH, DAYH, sm((k - 0.5) / 0.5)), mixc(DAWNZ, DAYZ, sm((k - 0.5) / 0.5)))
    wk = winter_k(t)
    return mixc(DAYH, WINH, wk), mixc(DAYZ, WINZ, wk)
def exposure(t):
    e = -0.85 * night_k(t)
    e += -0.3 * (sm((t - 52.0) / 0.4) - sm((t - 54.2) / 0.4))        # "in the dark": a soft dim, not a flip
    return e
def season_cols(t):
    if in_fall(t): return FGR, FLF
    wk = winter_k(t); return mixc(grass_orig, WGR, wk), None
KEYF = sorted(set([1] + [f for f in ALLF if f % 3 == 1] + list(range(F(NA) - 2, F(DB) + 3)) + list(range(F(WINTER_A) - 2, F(WINTER_B) + 3))
                  + [F(92.81) - 1, F(92.81), F(98.90) - 1, F(98.90)]))
for f in KEYF:
    if f < 1 or f > NF: continue
    t = tf(f); h, z = sky_cols(t)
    SKY_H.outputs[0].default_value = h; SKY_Z.outputs[0].default_value = z
    SKY_H.outputs[0].keyframe_insert('default_value', frame=f); SKY_Z.outputs[0].keyframe_insert('default_value', frame=f)
    sc.view_settings.exposure = exposure(t); sc.view_settings.keyframe_insert('exposure', frame=f)
    gr, _ = season_cols(t); rgbnode(GRASS).outputs[0].default_value = gr; rgbnode(GRASS).outputs[0].keyframe_insert('default_value', frame=f)
    st_ = FGR if in_fall(t) else mixc(SGR, WGR, winter_k(t))
    for SOILTOP in SOILTOPS: SOILTOP.color = st_; SOILTOP.keyframe_insert('color', frame=f)
    for m in LEAFM:
        if m.name in leaf_orig:
            c = FLF if in_fall(t) else mixc(leaf_orig[m.name], WLF, winter_k(t))
            rgbnode(m).outputs[0].default_value = c; rgbnode(m).outputs[0].keyframe_insert('default_value', frame=f)
# sun, moon and stars (seen during the sky tilts)
SUNM = toon('sun', '#ffd23f', emit=True); MOONM = toon('moon', '#fff3cf', emit=True); CRAT = toon('crater', '#e3d7ae', emit=True); STARM = toon('star', '#fffbe6', emit=True)
sun = prim('uv_sphere', 'sun_disc', (0, 60, 20), (2.6,) * 3, SUNM, segments=24, ring_count=12); outline(sun, 0.25)
moon = prim('uv_sphere', 'moon_disc', (0, 60, -5), (2.0,) * 3, MOONM, segments=24, ring_count=12); outline(moon, 0.2)
for (dx, dz, r) in ((-0.6, 0.5, 0.45), (0.55, -0.3, 0.35), (-0.1, -0.8, 0.3)):
    c = prim('uv_sphere', 'crater', (dx, -1.85, dz), (r, 0.2, r), CRAT, segments=12, ring_count=8); c.parent = moon
random.seed(9)
STARS = [prim('ico_sphere', 'star', (random.uniform(-30, 30), 70, random.uniform(8, 45)), (0.22,) * 3, STARM, subdivisions=1) for _ in range(60)]
def skypos(az, el, R=58.0, base=Vector((0.0, -2.0, 0.0))):
    return base + R * Vector((math.sin(DEG(az)) * math.cos(DEG(el)), math.cos(DEG(az)) * math.cos(DEG(el)), math.sin(DEG(el))))
for f in ALLF:
    t = tf(f)
    if NA - 0.8 <= t <= NB + 0.2:
        k = sm((t - NA) / (NB - NA)); sun.location = skypos(-12 - 6 * k, 26 - 32 * k); moon.location = skypos(14 - 6 * k, -8 + 24 * k)
    elif DA - 0.2 <= t <= DB + 0.8:
        k = sm((t - DA) / (DB - DA)); moon.location = skypos(8 + 8 * k, 16 - 24 * k); sun.location = skypos(-18 + 6 * k, -6 + 32 * k)
    elif NB < t < DA: sun.location = skypos(-18, -20); moon.location = skypos(8, 16)
    else: sun.location = skypos(-12, 26); moon.location = skypos(14, -20)
    if (NA - 0.9 <= t <= DB + 0.9) or f in (1, F(NA) - 60):
        sun.keyframe_insert('location', frame=f); moon.keyframe_insert('location', frame=f)
        sk = night_k(t)
        for i, s_ in enumerate(STARS): s_.scale = (0.22 * sk * (0.6 + 0.4 * ((i * 37) % 10) / 10),) * 3; s_.keyframe_insert('scale', frame=f)
for s_ in STARS: s_.scale = (0.0,) * 3; s_.keyframe_insert('scale', frame=1)
# snow caps, falling leaves, snowfall, spreading ice
for o in SNOW + ICE: vis(o, 1, False)
for o in SNOW:
    vis(o, F(87.0), True); vis(o, F(92.81), False); vis(o, F(98.90), True)
for o in ICE: vis(o, F(98.90), True)
ICEM = toon('ice', '#e4f4ff')
SPREAD = []
for (y0_, y1_, z) in ((Y0, DAMY0 + 0.2, L1), (DAMY0 + 0.2, Y1, L0)):
    mid = (BANK_X + RB) / 2
    for side, xb in ((-1, BANK_X), (1, RB)):
        o = mbox('icespread', min(xb, mid) - xb, max(xb, mid) - xb, y0_, y1_, z - 0.03, z + 0.035, [ICEM]); o.location.x = xb; outline(o, 0.004)
        SPREAD.append(o); vis(o, 1, False); vis(o, F(FREEZE_A), True); vis(o, F(92.81), False)
for f in range(F(FREEZE_A) - 1, F(FREEZE_B) + 2):
    k = max(0.02, ice_k(tf(f)))
    for o in SPREAD: o.scale.x = k * 1.002; o.keyframe_insert('scale', index=0, frame=f)
for o in ICE:     # cracks + the full slabs take over once the spread is complete
    if o.name.startswith('crack'): vis(o, F(FREEZE_B), True); vis(o, F(92.81), False)
for r in RIPS + RIPD: vis(r, 1, True); vis(r, F(FREEZE_A + 0.6), False); vis(r, F(92.81), True); vis(r, F(98.90), False)
LEAVESF = []
random.seed(21)
for i in range(46):
    lf = prim('ico_sphere', 'fallingleaf', (0, 0, -20), (0.035, 0.024, 0.006), random.choice([FALLLEAF, toon('leafdry', '#d98a3a')]), subdivisions=1); LEAVESF.append(lf)
    x0, y0_, z0 = random.uniform(-2.6, 2.6), random.uniform(0.6, 3.2), random.uniform(1.0, 1.7); t0 = WINTER_A - 0.2 + random.uniform(0, 1.0); dur_ = random.uniform(1.0, 1.6)
    vis(lf, 1, False); vis(lf, F(t0), True); vis(lf, F(t0 + dur_), False)
    for f in range(F(t0), F(t0 + dur_) + 1, 2):
        k = (tf(f) - t0) / dur_; lf.location = (x0 + 0.25 * math.sin(k * 9 + i), y0_ + 0.1 * math.cos(k * 7 + i), z0 + (TOP - z0) * k)
        lf.rotation_euler = (k * 8 + i, k * 5, k * 3); lf.keyframe_insert('location', frame=f); lf.keyframe_insert('rotation_euler', frame=f)
for fl in SNOWF: vis(fl, 1, False)
random.seed(3)
FLK = [(random.uniform(-2.2, 2.4), random.uniform(-1.3, 3.0), random.uniform(0, 1), random.uniform(0.25, 0.4)) for _ in SNOWF]
for (a_, b_) in ((86.6, 92.81), (98.90, 103.0)):
    for fl, (x, y, ph, sp) in zip(SNOWF, FLK):
        vis(fl, F(a_), True); vis(fl, F(b_), False)
        for f in range(F(a_), F(b_) + 1, 3):
            t = tf(f); z = 1.6 - ((t * sp + ph * 2.0) % 2.0)
            fl.location = (x + 0.05 * math.sin(t * 2 + ph * 6), y, z); fl.keyframe_insert('location', frame=f)
CACHE_N = [(92.81, 7), (95.9, 9), (96.25, 11), (96.6, 13), (96.95, 15), (97.25, 18)]
for g in CACHE: keyall(tree_of(g), 1, False)
vis(CACHE_MOUND, 1, False); vis(CACHE_MOUND, F(92.81), True)
for ta, n in CACHE_N:
    for g in CACHE[:n]: keyall(tree_of(g), F(ta), True)
LOG('timelines')

# ---------------- characters: ONE continuous performance each ----------------
co, tgt = camera((0, -4, 0), (0, 0, 0), 30)
BEXTRA = BE + [o for v in BM.values() for o in v]
WEXTRA = WE + [o for v in WM.values() for o in v]
bpy.context.view_layer.update()
def grip(br):
    """branch gripped in the teeth: parented to the head bone, butt end in the mouth, trailing back and to the outer side"""
    m_ = BA.matrix_world @ Vector((0.455, 0.0, 0.14)); p_, y_ = math.radians(12), math.radians(180 + 40)
    br.parent = BA; br.parent_type = 'BONE'; br.parent_bone = 'head'; bpy.context.view_layer.update()
    br.matrix_world = Matrix.Translation(m_) @ Euler((0, p_, y_)).to_matrix().to_4x4() @ Matrix.Diagonal((1 / BSC,) * 3 + (1,))
grip(fall_branch); grip(sum_branch)
for old in tree_of(drag_branch): vis(old, 1, False)         # the old leaf-disc branch is gone film-wide
CARRY = {'fall_branch': fall_branch, 'sum_branch': sum_branch, 'chew_stick': chew_stick, 'mudball': mudball}
GRIPPED = ('fall_branch', 'sum_branch')
keyall(tree_of(jam_branch), 1, False)
JAM = []
for g in CARRY.values(): keyall(tree_of(g), 1, False)
for p in DIRT + FLY + BUBS + CRUMB: vis(p, 1, False)
def rotv(vx, vz, a): return vx * math.cos(a) + vz * math.sin(a), -vx * math.sin(a) + vz * math.cos(a)
def mouth(pos, head, bp, pitch, s=BSC):
    a = DEG(pitch.get('chest', 0) + pitch.get('head', 0)); hx, hz = rotv(0.20, 0.01, DEG(pitch.get('chest', 0))); mx, mz = rotv(0.25, -0.06, a)
    return Vector(pos) + Euler((0, bp, head)).to_matrix() @ (Vector((0.02 + hx + mx, 0, 0.19 + hz + mz)) * s)
def angblend(a, b, k): d = (b - a + PI) % (2 * PI) - PI; return a + d * k
def heading_at(spec, k, d, prev):
    h = spec.get('head')
    if isinstance(h, list):
        for (ka, ha), (kb, hb) in zip(h[:-1], h[1:]):
            if k <= kb: return angblend(ha, hb, sm((k - ka) / max(kb - ka, 1e-6)))
        return h[-1][1] if k > h[-1][0] else h[0][1]
    if h is not None and not (d is not None and Vector((d.x, d.y)).length > 1e-4 and spec.get('_moving')): return h
    if d is not None and Vector((d.x, d.y)).length > 1e-4:
        a = math.atan2(d.y, d.x)
        return a + PI if spec.get('back') else a
    return prev if h is None else h
def resolve(pts, t):
    return [((p[1], p[2], pondL(t) - 0.17) if p[0] == 'lvl' else p) for p in pts]
def particles(pool, f, origin, R, t, back=0.32, up=0.22, rate=2.6, spread=0.05, fall=False):
    for i, p in enumerate(pool):
        ph = (t * rate + i / len(pool)) % 1.0
        if fall: local = Vector((0.06 * math.sin(i * 2.1 + 0.7), spread * math.cos(i * 1.7), -0.34 * ph * ph))
        else: local = Vector((-back * ph + 0.03, spread * math.sin(i * 2.3), up * math.sin(PI * ph) - 0.02 * ph))
        p.location = origin + R @ local; p.rotation_euler = (t * 7 + i, t * 5, i); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
def bubbles(f, origin, t):
    for i, p in enumerate(BUBS):
        ph = (t * 0.9 + i / len(BUBS)) % 1.0
        p.location = origin + Vector((0.02 * math.sin(i * 3 + t * 6), 0.0, 0.5 * ph)); p.scale = (0.008 + 0.01 * ph,) * 3
        p.keyframe_insert('location', frame=f); p.keyframe_insert('scale', frame=f)
BLINK_T = 2.7
def blink(eyes, f, t, off, on=True):
    ph = ((t + off) % BLINK_T) / BLINK_T; closed = on and ph > 0.965
    for o in eyes:
        s0 = EYE0[o.name]; o.scale = (s0[0], s0[1], s0[2] * (0.12 if closed else 1.0)); o.keyframe_insert('scale', index=2, frame=f)
def key_ink(objs, f, cam, center, sc_=1.0):
    w = 3.6 * (Vector(cam) - Vector(center)).length * 36 / 30 / 1920
    for o in objs:
        if 'ink' in o.modifiers: m = o.modifiers['ink']; m.thickness = w / max(sc_ * max(o.scale), 1e-6); m.keyframe_insert('thickness', frame=f)
B_MESH = [o for o in BA.children if o.type == 'MESH']; W_MESH = [o for o in WA_.children if o.type == 'MESH']
SWIMS = ('swim', 'swimu', 'float', 'bump', 'chewu')
def is_sky_boundary(t): return any(abs(t - b) < 1e-6 for b in SKY)
def loco(p, t):
    lv = wlevel(p, t)
    if p[2] + 0.06 < lv: return 'swimu' if p[2] + 0.2 < lv else 'swim'
    return 'walk'
# per-shot travel prefix: wherever a character is, it moves there on screen (no pops)
def plan(actor, speed):
    state = None; out = []
    for si, s in enumerate(S):
        spec = s.get(actor); T0s, dur = s['t'], s['end'] - s['t']
        if actor == 'wolf' and spec is None and (state is None or state.get('gone') or s.get('wolf_gone')):
            out.append(None); state = None if (state is None or state.get('gone') or s.get('wolf_gone')) else state; continue
        if spec is None:
            pt = state['pt']; act = state['hold']
            spec = dict(path=[pt], act=act, head=state['head_hold'], hold=True)
        spec = dict(spec)
        p0 = Vector(resolve(spec['path'], T0s)[0])
        ta = 0.0; travel = None
        if state is not None and not is_sky_boundary(T0s) and not spec.get('enter'):
            prev = Vector(resolve([state['pt']], T0s)[0])
            if (prev - p0).length > 0.03:
                ta = max(0.25, min(0.55 * dur, (prev - p0).length / speed)); travel = [tuple(prev), tuple(p0)]
        spec['_ta'] = ta; spec['_travel'] = travel
        out.append(spec)
        last = spec['path'][-1]; a = spec.get('then', spec['act'])
        if last[0] == 'lvl': hold = 'float'
        elif a == 'chewu': hold = 'chewu'
        else:
            lc = loco(resolve([last], s['end'])[0], s['end'])
            hold = 'swimu' if lc == 'swimu' else ('float' if lc == 'swim' else ('scared' if a == 'scared' else 'idle'))
        if actor == 'wolf': hold = 'idle'
        state = dict(pt=last, hold=hold, head_hold=spec.get('head'), gone=spec.get('exit', False))
    return out
BPLAN = plan('beaver', 0.9); WPLAN = plan('wolf', 1.2)
MOODB = []; m_ = 'determined'
for s in S: m_ = s.get('bmood', m_); MOODB.append(m_)
MOODW = []; m_ = 'neutral'
for s in S: m_ = s.get('wmood', m_); MOODW.append(m_)
def perform(ao, tg, who, PLAN, MOODS, MSH, EXTRA, eyes, M, stride, scale, label):
    dist = 0.0; prevp = None; hd = PI; last = None; vis_now = None
    for si, s in enumerate(S):
        spec = PLAN[si]; f0, f1 = F(s['t']), F(s['end']) - 1; T0s, dur = s['t'], s['end'] - s['t']
        if spec is None:
            if vis_now is not False: hide_actor(ao, EXTRA, f0); vis_now = False
            prevp = None; continue
        if vis_now is not True: vis(ao, f0, True); keyall(MSH, f0, True); vis_now = True
        set_mood(M, eyes, f0, MOODS[si]); key_ink(MSH, f0, s['cam'][0], resolve(spec['path'], T0s)[0], scale)
        used = s.get('carry') if who == 'b' else None
        if who == 'b':
            for name, g in CARRY.items(): keyall(tree_of(g), f0, name == used)
        ta = spec['_ta']; act0 = spec['act']; mv = spec.get('mv', (0.0, 1.0))
        pvis = []
        if who == 'b':
            want = DIRT if act0 == 'dig' else CRUMB if act0 == 'digup' else FLY if act0 == 'chew' else BUBS if act0 in ('swimu', 'chewu', 'bump') or (act0 == 'pack' and s['t'] > 90) else []
            for p in DIRT + FLY + BUBS + CRUMB: vis(p, f0, p in want)
        for f in range(f0, f1 + 1):
            t = tf(f); lt = t - T0s
            if spec['_travel'] and lt < ta:
                k = sm(lt / ta); a_, b_ = Vector(spec['_travel'][0]), Vector(spec['_travel'][1]); pos = a_.lerp(b_, k); d = (b_ - a_)
                act = loco(pos, t) if who == 'b' else 'walk'; moving = True; kk = 0.0
                if who == 'b' and act0 in SWIMS and act == 'walk': act = 'swimu'
            else:
                kk = (lt - ta) / max(dur - ta, 1e-3)
                m = max(0.0, min(1.0, (kk - mv[0]) / max(mv[1] - mv[0], 1e-3))); m = m if spec.get('lin') else sm(m)
                pts = resolve(spec['path'], t); pos, d = along(pts, m)
                moving = mv[0] <= kk <= mv[1] and len(pts) > 1
                act = act0 if (moving or not spec.get('then')) else spec['then']
                if act == 'auto': act = loco(pos, t) if moving else ('float' if loco(pos, t) == 'swim' else ('swimu' if loco(pos, t) == 'swimu' else 'idle'))
                if spec.get('hold') and act == 'walk': act = 'idle'
            if prevp is not None: dist += (pos - prevp).length
            spec['_moving'] = moving and (d is not None and Vector((d.x, d.y)).length > 0.02)
            hd_new = heading_at(spec, kk, d if moving else None, hd)
            if prevp is not None:
                dh = (hd_new - hd + PI) % (2 * PI) - PI; cap = (2.6 if who == 'b' else 1.6) / FPS      # turning speed limit (rad/frame)
                hd = hd + max(-cap, min(cap, dh * 0.12))
            else: hd = hd_new
            prevp = pos.copy()
            bp = 0.0; climbing = False
            if who == 'b' and spec.get('climb') and moving and d is not None:
                vert = abs(d.z) / max(d.length, 1e-6)
                if vert > 0.6: climbing = True; bp = -1.15 if d.z > 0 else 1.0
            if who == 'b' and spec.get('bp') == 'auto' and moving and d is not None and Vector((d.x, d.y)).length > 1e-4:
                fwd = d.x * math.cos(hd) + d.y * math.sin(hd)
                bp = max(-0.5, min(0.5, math.atan2(-d.z, abs(fwd)))) if abs(fwd) > 0.15 * d.length else 0.0
            pitch = dict(spec.get('pitch', {})); feet = {}; u = None; P = Vector(pos); w2 = 2 * PI
            if who == 'w':
                u = dist / stride; a = w2 * t
                pitch['tail1'] = pitch.get('tail1', 0) + 6 * math.sin(a * 0.8); pitch['chest'] = pitch.get('chest', 0) + 1.5 * math.sin(a * 0.5)
                if act == 'sniff': pitch['neck'] = pitch.get('neck', 0) + 8 * math.sin(a * 1.6); pitch['head'] = pitch.get('head', 0) + 6 * math.sin(a * 3.2)
                if act == 'walk' and spec.get('look') and not moving: pitch['neck'] = pitch.get('neck', 0) + 10 * sm((lt - dur * 0.7) / 0.3)
                if act == 'headin':
                    k2 = sm((kk - 0.05) / 0.5); pitch['neck'] = 30 + 30 * k2 + 4 * math.sin(a * 2.5) * k2; pitch['head'] = 8 + 10 * k2
                if act == 'paw':
                    ph = (t * 1.6) % 1.0; feet['FL'] = (0.18 + 0.06 * math.sin(2 * PI * ph), 0.0, 0.14 * max(0, math.sin(2 * PI * ph))); pitch['neck'] = pitch.get('neck', 0) + 6 * math.sin(a * 1.6)
                if moving: pitch.pop('neck', None) if spec.get('then') else None
            else:
                if act in ('walk', 'carry'):
                    u = dist / 0.22
                    pitch['chest'] = pitch.get('chest', 0) + 2 * math.sin(w2 * dist / 0.22 * 2); pitch['tail'] = pitch.get('tail', 0) + 4 * math.sin(w2 * dist / 0.22)
                    if not moving: pitch['head'] = pitch.get('head', 0) + 3 * math.sin(w2 * 0.4 * t)
                    if spec.get('look') and not moving: pitch['head'] = pitch.get('head', 0) - 8 * sm((lt - dur * 0.6) / 0.3)
                elif act in ('idle', 'breathe', 'scared'):
                    u = dist / 0.22; br = 4 if act == 'breathe' else 2
                    pitch['chest'] = pitch.get('chest', 0) + br * math.sin(w2 * 0.45 * t); pitch['head'] = pitch.get('head', 0) + 3 * math.sin(w2 * 0.3 * t + 1); pitch['tail'] = pitch.get('tail', 0) + 5 * math.sin(w2 * 0.35 * t)
                    if act == 'scared':
                        pitch['head'] = pitch.get('head', 0) - 10; P = P + Vector((0.004 * math.sin(t * 70), 0, 0)); feet = {'FL': (-0.02, 0, 0), 'FR': (-0.02, 0, 0)}
                elif act == 'dig':
                    a = w2 * 2.4 * t; u = dist / 0.22
                    pitch['head'] = pitch.get('head', 0) + 14 + 9 * math.sin(a); pitch['chest'] = pitch.get('chest', 0) + 6 * math.sin(a + 0.6); pitch['tail'] = 8 * math.sin(a * 0.5)
                    feet.update({'FL': (0.09 * math.sin(a), 0.01, 0.06 * max(0, math.sin(a))), 'FR': (0.09 * math.sin(a + PI), -0.01, 0.06 * max(0, math.sin(a + PI)))})
                elif act == 'digup':
                    # head-up: body tipped steeply up under the vent, paws scraping the ceiling overhead
                    a = w2 * 2.6 * t; bp = -0.8; P = P + Vector((0, 0, 0.12))
                    pitch['chest'] = -4 + 3 * math.sin(a + 0.6); pitch['head'] = -22 + 7 * math.sin(a); pitch['tail'] = 18
                    feet.update({'FL': (0.06, 0.03, 0.15 + 0.07 * math.sin(a)), 'FR': (0.06, -0.03, 0.15 + 0.07 * math.sin(a + PI)),
                                 'HL': (0.03, 0, -0.01), 'HR': (0.03, 0, -0.01)})
                elif act in ('chew', 'chewu'):
                    a = w2 * 3.2 * t
                    pitch['head'] = pitch.get('head', 0) + 4 * math.sin(a * 2); pitch['chest'] = pitch.get('chest', 0) + 2 * math.sin(a)
                    if act == 'chewu' or used == 'chew_stick': feet.update({'FL': (0.05, 0, 0.05), 'FR': (0.05, 0, 0.05)})
                    if act == 'chewu': P = P + Vector((0, 0, 0.01 * math.sin(w2 * 0.6 * t)))
                elif act == 'pack':
                    a = w2 * 1.7 * t
                    pitch['chest'] = pitch.get('chest', 0) + 8 * max(0, math.sin(a)); pitch['head'] = pitch.get('head', 0) + 10 * max(0, math.sin(a))
                    feet.update({'FL': (0.03 + 0.06 * max(0, math.sin(a)), 0, 0.06), 'FR': (0.03 + 0.06 * max(0, math.sin(a + 0.4)), 0, 0.06)})
                    P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.025 * max(0, math.sin(a))
                if act in SWIMS or (act == 'pack' and pos.z < pondL(t) - 0.05):
                    a = w2 * (1.7 if act != 'float' else 0.9) * t
                    feet.update({'HL': (-0.12 + 0.06 * math.sin(a), 0.02, 0.07 + 0.03 * math.cos(a)), 'HR': (-0.12 + 0.06 * math.sin(a + PI), -0.02, 0.07 + 0.03 * math.cos(a + PI))})
                    if act != 'pack': feet.update({'FL': (-0.06, 0, 0.06), 'FR': (-0.06, 0, 0.06)})
                    pitch['tail'] = pitch.get('tail', 0) + 14 * math.sin(a); pitch['chest'] = pitch.get('chest', 0) + 3 * math.sin(a + 1)
                    P = P + Vector((0, 0, 0.012 * math.sin(a)))
                    if act == 'bump': P = P + Vector((0, 0, 0.05 * max(0, math.sin(w2 * 0.9 * t)) ** 3))
                    u = None
                if climbing:
                    pitch = {'head': -20, 'chest': -5}; feet = {'FL': (0.05, 0.02, 0.12), 'FR': (0.05, -0.02, 0.12)}; u = None
            # every pose channel is low-passed on one continuous clock: act switches and beat boundaries never snap
            poff = P - Vector(pos)
            if last is not None:
                al = 0.3
                for kk_ in set(pitch) | set(last['pitch']): pitch[kk_] = last['pitch'].get(kk_, 0) + (pitch.get(kk_, 0) - last['pitch'].get(kk_, 0)) * al
                for kk_ in set(feet) | set(last['feet']):
                    a0 = Vector(last['feet'].get(kk_, (0, 0, 0))); a1 = Vector(feet.get(kk_, (0, 0, 0))); feet[kk_] = tuple(a0.lerp(a1, al))
                bp = last['bp'] + (bp - last['bp']) * al
                poff = last['poff'].lerp(poff, al); P = Vector(pos) + poff
            sq = 1.0
            if who == 'b':
                lv = wlevel(pos, t); in_vent = climbing and -0.1 < pos.z < TOP + 0.02 and pos.x < -2.95
                sq_t = 0.55 if in_vent else 1.0
                sq = sq_t if last is None else last.get('sq', 1.0) + (sq_t - last.get('sq', 1.0)) * 0.2
                ao.scale = (BSC * (1.0 + 0.33 * (1.0 - sq)), BSC * sq, BSC * sq); ao.keyframe_insert('scale', frame=f)
            pose(ao, tg, who, f, P, hd, bp=bp, u=u, stride=stride, lift=0.03 if who == 'b' else 0.06, pitch=pitch, feet=feet, s=scale,
                 ground=(pos.z if (who == 'b' and act == 'digup') else None))
            last = dict(pitch=dict(pitch), feet={k_: tuple(v_) for k_, v_ in feet.items()}, bp=bp, poff=poff.copy(), sq=sq)
            blink(eyes, f, t, 0.0 if who == 'b' else 1.1, MOODS[si] not in ('happy', 'sleep'))
            if who == 'w':
                for ri, (ln, (tgo, _r)) in enumerate(sorted(tg.items())):
                    fp = tgo.location; lv = wlevel(fp, t); ring = RINGS[ri]
                    if fp.z < lv - 0.03 and not s.get('_ice'):
                        ring.location = (fp.x, fp.y, lv + 0.004); r_ = 1.0 + 0.3 * math.sin(t * 9 + ri); ring.scale = (r_, r_, 1)
                    else: ring.location = (0, 0, -20)
                    ring.keyframe_insert('location', frame=f); ring.keyframe_insert('scale', frame=f)
            if who == 'b':
                R = Euler((0, bp, hd)).to_matrix(); mo = mouth(P, hd, bp, pitch)
                if used and used not in GRIPPED:
                    g = CARRY[used]
                    if used == 'chew_stick': g.location = mo + R @ Vector((0.01, 0, -0.01)); g.rotation_euler = (0, 0, hd + PI / 2 + 0.25 * math.sin(t * 5))
                    elif used == 'mudball':
                        g.location = mo + R @ Vector((0.03, 0, -0.03)); g.rotation_euler = (0, 0, 0)
                        sk = 1.0 - 0.6 * ((lt % 1.2) / 1.2); g.scale = (sk,) * 3; g.keyframe_insert('scale', frame=f)
                    g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
                if used == 'fall_branch' and act0 == 'pack' and f == f0: JAM.append((f0 + int(0.35 * FPS), f1))
                if act0 == 'dig' and act == 'dig':
                    particles(DIRT, f, Vector(P) + R @ (Vector((0.28, 0, 0.06)) * BSC), R, t, back=0.6, up=0.3, rate=3.0, spread=0.06)
                if act0 == 'digup':
                    particles(CRUMB, f, Vector((-3.02, YC - 0.03, 0.05)), Matrix.Identity(3), t, rate=1.6, spread=0.06, fall=True)
                if act0 == 'chew': particles(FLY, f, mo, R, t, back=0.25, up=0.18, rate=2.0, spread=0.12)
                if act in ('swimu', 'chewu', 'bump') or (act0 == 'pack' and s['t'] > 90): bubbles(f, mo, t)
    LOG('performed', label)
perform(BA, BT, 'b', BPLAN, MOODB, B_MESH, BEXTRA, BE, BM, 0.22, BSC, 'beaver')
perform(WA_, WT, 'w', WPLAN, MOODW, W_MESH, WEXTRA, WE, WM, 0.72, 1.0, 'wolf')
# kits: all three present from their first beat on; they walk (not pop) between dens
KFIRST = next(i for i, s in enumerate(S) if s.get('kits'))
kstate = [None, None, None]; kmood = ['sleep'] * 3
for kidx, (root, M, eyes, P_) in enumerate(KITS):
    for o in P_ + eyes + [o for v in M.values() for o in v]: vis(o, 1, False)
    root.location = PARK; root.keyframe_insert('location', frame=1)
for si, s in enumerate(S):
    if si < KFIRST: continue
    f0, f1 = F(s['t']), F(s['end']) - 1; T0s, dur = s['t'], s['end'] - s['t']
    ks = s.get('kits')
    for kidx, (root, M, eyes, P_) in enumerate(KITS):
        if ks: den_, x, md = ks[kidx][:3]; dyk = ks[kidx][3] if len(ks[kidx]) > 3 else None; kmood[kidx] = md
        else: den_, x = kstate[kidx][0], kstate[kidx][1]; md = kmood[kidx]; dyk = kstate[kidx][3]
        z = D1floor(x) if den_ == 'D1' else D2floor(x)
        goal = Vector((x, YC + (dyk if dyk is not None else (0.08 if kidx % 2 else -0.06)), z))
        if si == KFIRST:
            for o in P_: vis(o, f0, True)
        set_mood(M, eyes, f0, md); key_ink(P_, f0, s['cam'][0], tuple(goal), 0.45)
        prev = kstate[kidx]
        route = None
        if prev is not None and (prev[2] - goal).length > 0.01:
            if prev[0] == 'D1' and den_ == 'D2': route = [prev[2], Vector((-2.0, YC, D1floor(-2.0))), Vector((-2.05, YC, -0.70)), Vector((-2.56, YC, -0.40)), goal]
            else: route = [prev[2], goal]
        delay = 0.12 * kidx; tr = min(1.0 if route and len(route) > 2 else 0.5, dur - 0.45 - delay)
        root.rotation_euler = (0, 0, math.radians(200 if kidx % 2 else -20)); root.keyframe_insert('rotation_euler', frame=f0)
        for f in range(f0, f1 + 1):
            t = tf(f); lt = t - T0s; ph = kidx * 1.3
            if route:
                k = sm((lt - 0.2 - delay) / tr); L_, dd = along([tuple(v) for v in route], k)
                moving = 0.0 < k < 1.0
            else: L_ = goal.copy(); moving = False
            amp = 0.07 if s.get('bigbreath') else (0.035 if md == 'sleep' else 0.025)
            br = math.sin(2 * PI * (0.32 if md == 'sleep' else 0.5) * t + ph)
            pop = 1.0
            sc_ = 0.45 * max(pop, 0.001)
            root.scale = (sc_ * (1 - 0.01 * br), sc_ * (1 + amp * 0.5 * br), sc_ * (1 + amp * br))
            L_ = Vector(L_)
            if moving: L_.z += 0.02 * abs(math.sin(t * 14 + ph))
            elif md == 'scared': L_.x += 0.004 * math.sin(t * 75 + ph)
            elif md == 'happy': L_.z += 0.025 * max(0.0, math.sin(2 * PI * 0.8 * t + ph)) ** 4
            root.location = L_; root.keyframe_insert('location', frame=f); root.keyframe_insert('scale', frame=f)
        kstate[kidx] = (den_, x, goal, dyk)
LOG('kits')
INFO = [dict(n=si + 1, f0=F(s['t']), f1=F(s['end']) - 1, t=round(s['t'], 3), end=round(s['end'], 3), txt=s['txt'], label=s['label'][0] if s.get('label') else None,
             _label3d=s['label'][1] if s.get('label') else None, waterline=bool(s.get('waterline')), sky=SKY[s['t']]['kind'] if s['t'] in SKY else None) for si, s in enumerate(S)]

# ---------------- one continuous camera: glides, and sky tilts for time / season jumps ----------------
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
    b = S[i + 1]['t']
    if b in SKY: GLIDES.append((b, None, 0.0)); continue
    g = min(0.42, 0.35 * (S[i]['end'] - S[i]['t']), 0.35 * (S[i + 1]['end'] - S[i + 1]['t']))
    GLIDES.append((b, g, (POSES[i][2] - POSES[i + 1][0]).length))
def blend(ca, ta_, cb, tb_, w, dist):
    return ca.lerp(cb, w) + Vector((0, 0, 1)) * 0.12 * dist * math.sin(PI * w), ta_.lerp(tb_, w)
def skycam(i, t):
    """tilt up from beat i-1, hold on the sky, tilt down into beat i"""
    b = S[i]['t']; a0, a1, a2, a3 = sky_window(b)
    ca, ta_ = cpose(i - 1, a0); cb, tb_ = cpose(i, a3)
    loc = ca.lerp(cb, 0.5) + Vector((0, -0.4, 0.5)); skyt = loc + Vector((0.0, 14.0, 6.5))
    if t < a1: w = sm((t - a0) / (a1 - a0)); c0, t0_ = cpose(i - 1, t); return c0.lerp(loc, w), t0_.lerp(skyt, w)
    if t <= a2: return loc + Vector((0, 0, 0.05 * (t - a1))), skyt
    w = sm((t - a2) / (a3 - a2)); c1, t1_ = cpose(i, t); return loc.lerp(c1, w), skyt.lerp(t1_, w)
si = 0
for f in ALLF:
    t = tf(f)
    while si + 1 < len(S) and t >= S[si + 1]['t']: si += 1
    c, tg_ = cpose(si, t)
    done = False
    for j in (si, si + 1):
        if 0 < j < len(S) and S[j]['t'] in SKY:
            a0, a1, a2, a3 = sky_window(S[j]['t'])
            if a0 <= t <= a3: c, tg_ = skycam(j, t); done = True
    if not done:
        if si + 1 < len(S) and GLIDES[si][1] is not None:
            b, g, dist = GLIDES[si]
            if t > b - g: w = sm((t - (b - g)) / (2 * g)); c2, t2 = cpose(si + 1, t); c, tg_ = blend(c, tg_, c2, t2, w, dist)
        if si > 0 and GLIDES[si - 1][1] is not None:
            b, g, dist = GLIDES[si - 1]
            if t < b + g: w = sm((t - (b - g)) / (2 * g)); c0, t0 = cpose(si - 1, t); c, tg_ = blend(c0, t0, c, tg_, w, dist)
    co.location = c; tgt.location = tg_; co.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
    if f in (1,): co.data.lens = 30; co.data.keyframe_insert('lens', frame=1)
for inf, (b, g, dist) in zip(INFO[1:], GLIDES):
    if g is not None: inf['glide'] = [round(b, 3), round(g, 3), round(dist, 3)]
    else: a0, a1, a2, a3 = sky_window(b); inf['skytilt'] = [round(a0, 3), round(a3, 3)]
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
LOG('camera')
# cache jam: hand the gripped branch to a free copy, swing it upright into the mud
for (fs, fe) in JAM:
    sc.frame_set(fs); M0 = fall_branch.matrix_world.copy()
    keyall(tree_of(fall_branch), fs, False); keyall(tree_of(jam_branch), fs, True)
    l0, q0, _s = M0.decompose(); l1 = Vector((0.08, Y0 + 0.37, BED + 0.0)); q1 = Euler((0, -PI / 2, 0.4)).to_quaternion()
    jam_branch.rotation_mode = 'QUATERNION'
    for f in range(fs, NF + 1):
        k = sm((f - fs) / (0.8 * FPS)); sink = 0.07 * sm((f - fs - 0.8 * FPS) / (0.3 * FPS))
        jam_branch.location = l0.lerp(l1, k) + Vector((0, 0, 0.12 * math.sin(PI * k))) - Vector((0, 0, sink)); jam_branch.rotation_quaternion = q0.slerp(q1, k)
        jam_branch.keyframe_insert('location', frame=f); jam_branch.keyframe_insert('rotation_quaternion', frame=f)
        if f > fs + 1.2 * FPS: break

# ---------------- interpolation + fixed set ink ----------------
CONST = ('hide_render', 'hide_viewport', 'lens', 'thickness')
def fix_interp(ad):
    if ad and ad.action:
        for fc in ad.action.fcurves:
            mode = 'CONSTANT' if fc.data_path.endswith(CONST) else 'LINEAR'
            for kp in fc.keyframe_points: kp.interpolation = mode
for idb in list(bpy.data.objects) + [sc, sc.world.node_tree, co.data, SOILB.node_tree, SOILR.node_tree] + [m.node_tree for m in bpy.data.materials if m.node_tree]:
    fix_interp(idb.animation_data)
for fc in (rip_pond.animation_data.action.fcurves.find('location', index=1), rip_down.animation_data.action.fcurves.find('location', index=1)):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'       # per-frame keys; periodic wraps must not tween
CAMS = [Vector(s['cam'][0]) for s in S]
for o in bpy.data.objects:
    if o.type == 'MESH' and 'ink' in o.modifiers and not (o.animation_data and o.animation_data.action and any('thickness' in fc.data_path for fc in o.animation_data.action.fcurves)):
        p = o.matrix_world.translation; ds = sorted((p - c).length for c in CAMS); d = ds[len(ds) // 4]
        o.modifiers['ink'].thickness = 3.6 * d * 36 / 30 / 1920 / max(max(o.matrix_world.to_scale()), 1e-6)
for o in (sun, moon): o.modifiers['ink'].thickness = 0.12
LOG('interp + ink')
json.dump(INFO, open(os.path.join(KIT, os.environ.get('SHOTS_OUT', 'shots.json')), 'w'), indent=1, default=str)
sc.frame_set(1)
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KIT, os.environ.get('FILM_OUT', 'film.blend')))
LOG('saved', NF, 'frames')
