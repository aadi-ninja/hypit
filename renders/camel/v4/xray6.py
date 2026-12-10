# v6 inside-the-camel kit, exec'd inside anim6.py (uses its names: arm, body, meshes, bonep, K, rp, sm, win, toon, outline, prim,
# blob, col, fx_col, NOSE_AX, nose_pt, cam, HR, Matrix, Vector, Quaternion, math, random, bpy).
# aadi 2026-12-09 on v5:
#  * "The maze of cool tunnels and water dripping back ... The camel is not visible at all in that area, and the tongue is not
#    visible at all. Make sure the water dripping goes back into its esophagus."  -> HEAD + NECK x-ray on the real camel, framed so
#    the whole head and neck read; tongue in the mouth; drops run from the nose tunnels back to the throat and DOWN the esophagus.
#  * "the tongue is not coming out to eat the thorn ... the thorns that push straight down the mouth need a good visual"
#    -> the tongue reaches out and wraps a thorny twig; in the x-ray the cone papillae line the mouth and steer the twig, thorns
#    folded flat, point-first down the throat.
#  * "The camel getting hurt by the thorn is not shown clearly" -> the thorn stabs the lip on "stabs": red pain burst, a drop of
#    blood, flinch, eyes squeezed, tongue snaps back.
import bmesh as _bm6

class DynTube:
    """a tube whose centre line and radii are rewritten every frame (fixed topology: rings x sides + an end cap)"""
    def __init__(self, name, nr, mat, sides=8, ink=0.0):
        me = bpy.data.meshes.new(name); bm = _bm6.new(); R = []
        for i in range(nr): R.append([bm.verts.new((0, 0, 0)) for _ in range(sides)])
        for i in range(nr - 1):
            for j in range(sides): bm.faces.new((R[i][j], R[i][(j + 1) % sides], R[i + 1][(j + 1) % sides], R[i + 1][j]))
        bm.faces.new(R[-1]); bm.faces.new(list(reversed(R[0])))
        bm.to_mesh(me); bm.free()
        for pl in me.polygons: pl.use_smooth = True
        self.o = bpy.data.objects.new(name, me); col.objects.link(self.o); me.materials.append(mat); self.nr = nr; self.sides = sides
        self.flat = (1.0, 1.0); self.smooth = False
        self.o['no_ink'] = True
        if ink: outline(self.o, ink); self.o['ink_px'] = 1.6
    def set(self, pts, radii):
        if self.smooth and len(pts) >= 3: pts = _catmull(pts, 10)
        n = self.nr; P = [_resample(pts, i / (n - 1)) for i in range(n)]; co = []; wx, hz = self.flat
        for i, p in enumerate(P):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
            if self.flat != (1.0, 1.0) and abs(t.z) < 0.95:     # flat ribbon: wide sideways, thin up-down (a real tongue)
                n1 = t.cross(Vector((0, 0, 1))).normalized(); n2 = n1.cross(t).normalized()
            else:
                up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0)); n1 = t.cross(up).normalized(); n2 = t.cross(n1).normalized()
            r = radii(i / (n - 1))
            for j in range(self.sides):
                a = 2 * math.pi * j / self.sides; q = p + (n1 * math.cos(a) * wx + n2 * math.sin(a) * hz) * r; co += [q.x, q.y, q.z]
        self.o.data.vertices.foreach_set('co', co); self.o.data.update()

def _catmull(pts, per=10):
    """smooth curve through the points (no kinks)"""
    P = [pts[0] + (pts[0] - pts[1]) * 0.0] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            u = k / per; u2 = u * u; u3 = u2 * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(pts[-1]); return out
def _cum(pts):
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    return L
def _resample(pts, u):
    L = _cum(pts); s = u * L[-1]
    for i in range(len(pts) - 1):
        if s <= L[i + 1] or i == len(pts) - 2:
            w = 0.0 if L[i + 1] - L[i] < 1e-9 else (s - L[i]) / (L[i + 1] - L[i]); return pts[i].lerp(pts[i + 1], max(0.0, min(1.0, w)))
def _tangent(pts, u, h=0.01):
    return (_resample(pts, min(1.0, u + h)) - _resample(pts, max(0.0, u - h))).normalized()

def _bm_of(bn): return arm.matrix_world @ arm.pose.bones[bn].matrix
def loc_in(bn, p): return _bm_of(bn).inverted() @ p
def at(bn, lp): return _bm_of(bn) @ lp

def _depth(p, d):
    """distance from p (inside the body) to the skin along d"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg); Mi = be.matrix_world.inverted()
    ok, loc, nor, idx = be.ray_cast(Mi @ p, (Mi.to_3x3() @ d).normalized())
    return ((be.matrix_world @ loc) - p).length if ok else 0.1 * K(60.0)

# ---------------------------------------------------------------- anchors, built on the pose at 60 s (the tunnel shot)
set_state(F(60.0))
_e, _ax, _NL = NOSE_AX; _J = bonep('Jaw_019'); _H = bonep('Head_018'); _tipn = _e + _ax * _NL
_down = Vector((0, 1, 0)).cross(_ax).normalized()                       # ventral (toward the jaw) across the head
TH_PTS = []                                                              # (bone, local point): pharynx -> esophagus down the neck
_ph = _H.lerp(_J, 0.6); _ph = _ph + _down * 0.45 * _depth(_ph, _down); TH_PTS.append(('Head_018', loc_in('Head_018', _ph)))
for bn in ('Neck.006_017', 'Neck.005_016', 'Neck.004_015', 'Neck.003_014', 'Neck.002_013', 'Neck.001_00'):
    h_ = bonep(bn); d_ = (bonep(bn, True) - h_).normalized(); v_ = Vector((0, 1, 0)).cross(d_).normalized()
    if v_.dot(_down) < 0: v_ = -v_
    p_ = h_ + v_ * 0.6 * _depth(h_, v_); TH_PTS.append((bn, loc_in(bn, p_)))
_nb = bonep('Neck.001_00'); TH_PTS.append(('Neck.001_00', loc_in('Neck.001_00', _nb + Vector((-0.12, 0, -0.1)) * K(60.0))))   # on into the chest
NA_PTS = [('Head_018', loc_in('Head_018', _e + _ax * u * _NL + _down * dv * _NL)) for u, dv in ((0.86, 0.06), (0.62, 0.08), (0.36, 0.14), (0.12, 0.22))]
def throat_path(): return [at(b, p) for b, p in TH_PTS]
def drip_path(): return [at(b, p) for b, p in NA_PTS] + throat_path()
# mouth: hinge -> lips along the jaw; tongue lies on the jaw floor
_mth = _J.lerp(_tipn, 0.55); _md = _depth(_mth, _down)
MOUTH = dict(base=loc_in('Jaw_019', _J.lerp(_tipn, 0.22) + _down * 0.25 * _md), mid=loc_in('Jaw_019', _J.lerp(_tipn, 0.5) + _down * 0.35 * _md),
             tip=loc_in('Jaw_019', _J.lerp(_tipn, 0.8) + _down * 0.45 * _md), lip=loc_in('Head_018', _tipn - _ax * 0.04 * _NL + _down * 0.55 * _md),
             exit=loc_in('Jaw_019', _J.lerp(_tipn, 0.93) + _down * 0.8 * _md))   # v6.1: the gap between the lips, where the tongue comes out (v6 came out at nostril height)
print('XRAY6 throat', [tuple(round(c, 3) for c in p) for p in throat_path()], 'mouth depth', round(_md, 3))

# ---------------------------------------------------------------- glass: the whole head + neck on the camera (-y) side
_nb0 = bonep('Neck.001_00'); _ndir = (_H - _nb0).normalized()
_axis6 = [bonep(n) for n in ('Neck.001_00', 'Neck.002_013', 'Neck.003_014', 'Neck.004_015', 'Neck.005_016', 'Neck.006_017', 'Head_018')] + [_e, _tipn]
def _glass_test(c):
    if (c - _nb0).dot(_ndir) <= -0.04 * K(60.0): return False
    q = min(_axis6, key=lambda a: (Vector((a.x, a.z)) - Vector((c.x, c.z))).length)
    return c.y < q.y + 0.005                                               # the camera (-y) half of the head and neck
GLASS_HEAD = glass_set(_glass_test, (Vector((0, 1e6, 0)), Vector((0, -1, 0))))
print('XRAY6 glass faces', len(GLASS_HEAD))

# ---------------------------------------------------------------- the pieces
ESO = DynTube('esophagus6', 24, _alpha_mat('eso6', '#f08a98', 0.5), sides=10, ink=0.0)
TONGUE = DynTube('tongue6', 24, toon('tongue6', '#d98290'), sides=14, ink=0.0015); TONGUE.flat = (1.45, 0.62); TONGUE.smooth = True   # v6.1 (aadi: "the tongue is not okay"): a broad, flat, soft tongue with a rounded tip, curving smoothly, not a bent pipe
_DM = toon('drip6', '#3fa9ff', emit=True)
DRIPS = [prim('uv_sphere', 'drip6', (0, 0, -900), (1, 1, 1), _DM, segments=12, ring_count=8) for _ in range(12)]
for o in DRIPS: o['no_ink'] = True
_dew = []                                                                  # beads of dew forming on the tunnel walls
for o in TM:
    vs = o.data.vertices
    for k in range(3): _dew.append((o, vs[(k * 97 + 13) % len(vs)].co.copy()))
DEW = [prim('uv_sphere', 'dew6', (0, 0, -900), (1, 1, 1), _DM, segments=10, ring_count=6) for _ in _dew]
# cone papillae lining the mouth, all leaning back toward the throat (upper row on the palate, lower row on the jaw)
_CN = toon('cone6', '#f6e3c8'); CONES = []
set_state(F(93.5)); _J2 = bonep('Jaw_019'); _e2 = (bonep('Eye_L_051') + bonep('Eye_R_046')) / 2; _t2 = nose_pt(); _ax2 = (_t2 - _e2).normalized()
_dn2 = Vector((0, 1, 0)).cross(_ax2).normalized(); _m2 = _J2.lerp(_t2, 0.5); _md2 = _depth(_m2, _dn2); _mu2 = _depth(_m2, -_dn2)
for row, (bn, sg, dd) in enumerate((('Head_018', -1, _mu2), ('Jaw_019', 1, _md2))):
    for k in range(9):
        u = 0.18 + 0.62 * k / 8; base = _J2.lerp(_t2, u) - _dn2 * sg * 0.7 * dd + Vector((0, -0.012, 0)) * K(93.5)
        tipc = base + (-(_t2 - _J2).normalized() * 0.75 + _dn2 * sg * 0.55).normalized() * 0.05 * K(93.5)
        o = fx._tube('cone6', [base, base.lerp(tipc, 0.5), tipc], [0.013 * K(93.5), 0.007 * K(93.5), 0.001], _CN, sides=8)
        for cc in list(o.users_collection): cc.objects.unlink(o)
        col.objects.link(o); outline(o, 0.0015); camel2._bone_parent(o, arm, bn); CONES.append(o)
# the thorny twig the camel eats (built along +x around its own centre, moved every frame)
_BK = toon('twig6', '#6b4a33'); _TH = toon('thorn6', '#fbf4e4')
def _twig():
    objs = [fx._tube('mtw6', [Vector((-0.07, 0, 0)), Vector((0, 0.004, 0.003)), Vector((0.07, 0, 0))], [0.006, 0.0055, 0.004], _BK, sides=8)]
    for k in range(4):
        p = Vector((-0.05 + 0.033 * k, 0, 0))
        for sg in (-1, 1):
            objs.append(fx._tube('mth6', [p, p + Vector((0.012, 0.01 * sg, 0.034 * sg))], [0.0022, 0.0003], _TH, sides=6))
    for o in objs:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        col.objects.link(o); outline(o, 0.0012)
    for o in objs[1:]: o.parent = objs[0]
    return objs
TWIG6 = _twig(); TW_ROOT = TWIG6[0]
# pain burst on the stabbed lip + a drop of blood
_PB = toon('pain6', '#ff3a1c', emit=True); _PC = toon('pain6c', '#fff2c0', emit=True)
def _star(name, n, r0, r1, m):
    me = bpy.data.meshes.new(name); bm = _bm6.new(); c = bm.verts.new((0, 0, 0)); ring = []
    for k in range(2 * n): r = r1 if k % 2 == 0 else r0; a = math.pi * k / n; ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
    for k in range(2 * n): bm.faces.new((c, ring[k], ring[(k + 1) % (2 * n)]))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m); o['no_ink'] = True; return o
PAIN = [_star('pain6', 8, 0.018, 0.05, _PB), _star('pain6c', 8, 0.01, 0.024, _PC)]
BLOOD = prim('uv_sphere', 'blood6', (0, 0, -900), (1, 1, 1), toon('blood6', '#c0121c'), segments=12, ring_count=8); BLOOD['no_ink'] = True
fx_col(DRIPS + DEW + PAIN + [BLOOD], col)
ALL6 = [ESO.o, TONGUE.o] + DRIPS + DEW + CONES + TWIG6 + PAIN + [BLOOD]
for o in ALL6: o.hide_render = True

# ---------------------------------------------------------------- timing
W_TUN = (58.04, 63.06); W_MOUTH = (92.24, 95.82)
TONGUE_OUT = (87.95, 89.0)              # out, wraps a thorny twig and pulls it in; the thorn stabs on "stabs" (88.92)
T_STAB = 88.92
def tongue_ext(t):
    """0 = resting in the mouth, 1 = reaching the branch"""
    if t < TONGUE_OUT[0] or t > 88.9: return 0.0
    if t < 88.4: return sm((t - TONGUE_OUT[0]) / 0.45)              # pokes out through the lip gap and curls round the twig
    if t < 88.55: return 1.0
    return 1.0 - sm((t - 88.55) / 0.3)                               # pulls the twig in; the thorn stabs the lip on "stabs" (88.92)
def jaw_open6(t):                       # degrees of extra jaw opening (react_pose adds it)
    return 12 * (rp(t, 87.85, 0.25) * (1 - rp(t, 88.6, 0.25))) + 4 * (rp(t, 88.5, 0.2) * (1 - rp(t, 89.2, 0.3))) + 6 * (rp(t, 92.3, 0.3) * (1 - rp(t, 93.4, 0.3)))   # open, then the lips close on the twig
def branch_target():
    return min(THORN_PTS, key=lambda p: (p - nose_pt()).length) if THORN_PTS else nose_pt() + Vector((0.12, 0, 0)) * K(88.5)

def xray6_update(t, camloc):
    on_t = win(t, *W_TUN); on_m = win(t, *W_MOUTH); tg = tongue_ext(t)
    HR(ESO.o, not (on_t or on_m))
    if on_t or on_m:
        k = K(t); ESO.set(throat_path(), lambda u: (0.016 + 0.006 * (1 - u)) * k)
    # tongue: shown in the x-ray shots (inside the mouth) and when it reaches out for the thorns
    show_tg = on_t or on_m or tg > 0.001
    HR(TONGUE.o, not show_tg)
    if show_tg:
        k = K(t); b_ = at('Jaw_019', MOUTH['base']); m_ = at('Jaw_019', MOUTH['mid']); r_ = at('Jaw_019', MOUTH['tip'])
        if tg > 0.001:
            # v6.3 (aadi on v6.2: the tongue stuck out like a party blower). A real camel grabs a thorny twig with its split, mobile
            # LIPS and pulls it in; the tongue only shows for a moment at the lip edge, curling UP around the twig from below.
            # So: the head reaches until the twig is at the lips; the tongue pokes out ~4 cm through the lip gap and wraps it.
            lg = lip_gap()
            if lg:
                ub, lt, ax_, L_ = lg; gap = (ub.z - lt.z); ex_ = (ub + lt) / 2; ex_.z = lt.z + 0.4 * gap
                if OPTM.get('dbg'): print('LIPGAP', round(t, 2), 'gap', round(gap, 4), 'upper', tuple(round(c, 3) for c in ub), 'lower', tuple(round(c, 3) for c in lt))
                fw = Vector((ax_.x, ax_.y, 0)).normalized()
            else:
                ex_ = at('Jaw_019', MOUTH['exit']); fw = Vector((1, 0, 0))
            up = Vector((0, 0, 1)); out1 = ex_ + fw * 0.012 * k
            tip = out1 + fw * 0.032 * k * tg + up * 0.004 * k * tg
            curl = tip + fw * 0.007 * k * tg + up * 0.012 * k * tg            # the tip curls up and over the twig
            pts = [b_, m_, ex_, out1, tip, curl] if tg > 0.12 else [b_, m_, ex_, out1 + fw * 0.03 * k * tg]
        else: pts = [b_, m_, r_]
        TONGUE.set(pts, lambda u: 0.0145 * k * (1 - 0.25 * u) * (math.sqrt(max(0.0, 1 - ((u - 0.8) / 0.2) ** 2)) if u > 0.8 else 1.0) + 0.0008 * k)
    # drips: dew beads form in the tunnels, then drops run back along the nose, into the throat and down the esophagus
    HR_all = not on_t
    for o in DRIPS + DEW: HR(o, HR_all)
    if on_t:
        k = K(t); P = drip_path(); grow = rp(t, 59.0, 1.0)
        for (o_, co), d_ in zip(_dew, DEW):
            d_.location = o_.matrix_world @ co; d_.scale = (0.011 * k * grow,) * 3
        for i, o in enumerate(DRIPS):
            u = ((t - 60.0) * 0.42 + i / len(DRIPS)) % 1.0
            vis = t > 60.0 + i * 0.12
            o.location = _resample(P, u) if vis else Vector((0, 0, -900))
            d = _tangent(P, u); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.scale = Vector((0.016 * k, 0.016 * k, 0.024 * k))
    # thorny twig: on the branch tip for the tongue (88-89), then in the x-ray mouth: lips -> cones -> folded flat -> down the throat
    held = win(t, 88.6, 90.25)          # v6.3: the lips tear a thorny twig off the branch and hold it; a thorn stabs the upper lip
    show_tw = on_m or held
    for o in TWIG6: HR(o, not show_tw)
    if show_tw:
        k = K(t)
        if not on_m:
            _lg = lip_gap()
            if _lg:
                ub, lt, ax_, L_ = _lg; fw = Vector((ax_.x, ax_.y, 0)).normalized(); ex_ = (ub + lt) / 2
                pull = sm((t - 89.35) / 0.85)                                          # chewed in after the stab
                c_ = ex_ + fw * (0.05 - 0.14 * pull) * k
                y_ = Vector((0, 0, 1)).cross(fw).normalized(); z_ = fw.cross(y_)
                R_ = Matrix((fw, y_, z_)).transposed().to_quaternion()
                TW_ROOT.matrix_world = Matrix.LocRotScale(c_, R_, Vector((k, k, k)))
                for o in TWIG6[1:]: o.scale = (1.0, 1.0, 1.0)
        else:
            lip = at('Head_018', MOUTH['lip']); mid = at('Jaw_019', MOUTH['mid']) + Vector((0, 0, 0.015 * k)); TP = throat_path()
            path = [lip + (lip - mid).normalized() * 0.05 * k, mid] + TP
            u = 0.0 if t < 92.5 else 0.16 * sm((t - 92.5) / 1.0) if t < 93.9 else 0.16 + 0.1 * sm((t - 93.9) / 0.6) if t < 94.6 else 0.26 + 0.6 * sm((t - 94.6) / 1.2)
            p = _resample(path, u); d = _tangent(path, max(0.01, u))
            al = sm((t - 93.6) / 0.6)                                                  # cones turn it point-first, thorns folded back flat
            q_al = Vector((1, 0, 0)).rotation_difference(d)
            q_x = q_al @ Quaternion(Vector((0, 0, 1)), math.radians(75 * (1 - al))) @ Quaternion(Vector((1, 0, 0)), math.radians(20 * math.sin(t * 3) * (1 - al)))
            TW_ROOT.matrix_world = Matrix.LocRotScale(p, q_x, Vector((k, k, k)) * (1.0 - 0.15 * al))
            for o in TWIG6[1:]: o.scale = (1.0, 1.0, 1.0 - 0.7 * al)                  # thorns fold flat against the twig
    for o in CONES: HR(o, not on_m)
    # stab: pain burst on the lip, a drop of blood
    sp = _pulse(t, T_STAB - 0.02, 0.42)
    for o in PAIN: HR(o, sp <= 0.001)
    if sp > 0.001:
        k = K(t); _lg = lip_gap(); lip = (_lg[0] + Vector((0.004, 0, 0.006)) * k) if _lg else at('Head_018', MOUTH['lip'])   # v6.3: ON the upper lip (v6.2 drew it on the forehead)
        for j, o in enumerate(PAIN):
            o.location = lip + (camloc - lip).normalized() * (0.004 + 0.002 * j) * k
            o.rotation_euler = (camloc - lip).to_track_quat('Z', 'Y').to_euler(); o.rotation_euler.z += 0.6 * (t - T_STAB) * (1 if j else -1)
            o.scale = Vector((1, 1, 1)) * k * (0.4 + 0.9 * sm((t - T_STAB + 0.02) / 0.12)) * (0.6 + 0.4 * sp)
    bl = win(t, T_STAB + 0.05, T_STAB + 0.8); HR(BLOOD, not bl)
    if bl:
        k = K(t); _lg = lip_gap(); lip = _lg[0] if _lg else at('Head_018', MOUTH['lip']); u = (t - T_STAB - 0.05) / 1.05
        BLOOD.location = lip + Vector((0.003, -0.012, -0.004)) * k + Vector((0, 0, -0.025 * k * min(1.0, u * 1.4)))
        BLOOD.scale = Vector((0.007, 0.007, 0.007 + 0.006 * min(1.0, u * 2))) * k

# ---------------------------------------------------------------- v6.2 (aadi: "The tongue is passing through the mouth's top lip"):
# the tongue must leave through the real gap between the lips. Find the lip vertices on the mesh: upper lip = front of the muzzle,
# weighted to Head; lower lip = front of the jaw, weighted to Jaw. Each frame the tongue's exit is the middle of that gap.
def _lip_sets():
    gi_ = {g.index: g.name for g in body.vertex_groups}; up_, lo_ = [], []
    for v in body.data.vertices:
        wj = sum(g.weight for g in v.groups if gi_.get(g.group, '').startswith('Jaw')); wh = sum(g.weight for g in v.groups if gi_.get(g.group, '').startswith('Head'))
        if wj > 0.6: lo_.append(v.index)
        elif wh > 0.6: up_.append(v.index)
    return up_, lo_
LIP_UP, LIP_LO = _lip_sets()
def lip_gap():
    """(upper lip bottom, lower lip top, forward axis) at the front of the mouth, from the deformed mesh"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg); M = be.matrix_world; V = be.data.vertices
    e = (bonep('Eye_L_051') + bonep('Eye_R_046')) / 2; tip = nose_pt(); ax = (tip - e).normalized(); L = (tip - e).length
    def front(ids):
        P = [M @ V[i].co for i in ids]; P = [p for p in P if (p - e).length < 1.6 * L and abs((p - e).dot(Vector((0, 1, 0)))) < 0.25 * L]
        if not P: return []
        fx = max((p - e).dot(ax) for p in P); return [p for p in P if (p - e).dot(ax) > fx - 0.18 * L]
    U = front(LIP_UP); D = front(LIP_LO)
    if not U or not D: return None
    ub = min(U, key=lambda p: p.z); lt = max(D, key=lambda p: p.z)
    return ub, lt, ax, L

# v6.3: put the thorny twig AT the lips at full reach (88.5 s), so the lips can grab it and the tongue only needs to poke out
set_state(F(88.5)); _lg = lip_gap()
if _lg:
    _fw = Vector((_lg[2].x, _lg[2].y, 0)).normalized(); _want = (_lg[0] + _lg[1]) / 2 + _fw * 0.014 * K(88.5) + Vector((0, 0, 0.004 * K(88.5)))
    _d = _want - bl0
    for o in branch:
        if o.parent is None: o.location += _d
    THORN_PTS[:] = [p + _d for p in THORN_PTS]
    print('XRAY6 branch moved to the lips by', tuple(round(c, 3) for c in _d))
