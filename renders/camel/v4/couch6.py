"""v6 kush (couch) solver, aadi 2026-12-09: real camel lying down = all four legs folded flat under the body, front knees and forearms
on the sand in front, hind hocks at the rear, belly + chest pad on the sand. Nothing in the air. Each leg bone is AIMED at a world-space
target built from the live pose, so the fold is exact at any body size; c_front / c_hind blend each bone from its clip direction."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
FRONT = [('FrontLeg.001_L_05', 'FrontLeg.002_L_06', 'FrontFoot_R_07'), ('FrontLeg.001_R_010', 'FrontLeg.002_R_011', 'FrontFoot_L_012')]
HIND = [('Hip_R_059', 'BackLeg.001_L_060', 'BackLeg.002_L_061', 'BackFoot_L_062'), ('Hip_L_063', 'BackLeg.001_R_064', 'BackLeg.002_R_065', 'BackFoot_R_066')]
ELBOW_ABOVE_BELLY = 0.127     # rest units: FrontLeg.001 head sits this far above the belly underside
P = dict(spread=0.06, sh=0.0, kz=0.07, fz=0.06, ftz=0.09, kback=0.97, sz=0.11, hz=0.065, fwd_out=0.05, sink=0.015)

def _W(arm, pb, tail=False): return arm.matrix_world @ (pb.tail if tail else pb.head)

def _aim(arm, name, dir_w, c, dir0):
    """turn bone `name` about its head so it points along slerp(dir0, dir_w, c) (world directions)"""
    pb = arm.pose.bones[name]
    d = dir0.slerp(dir_w, c) if c < 0.999 else dir_w
    Mi = arm.matrix_world.to_3x3().inverted()
    cur = (pb.tail - pb.head).normalized(); want = (Mi @ d).normalized()
    q = cur.rotation_difference(want); h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()

def couch(arm, cf, ch):
    if cf < 0.001 and ch < 0.001: return
    bpy.context.view_layer.update(); pb = arm.pose.bones
    sc = (_W(arm, pb['FrontLeg.001_L_05'], True) - _W(arm, pb['FrontLeg.001_L_05'])).length / 0.524 * 0  # placeholder (bone lengths read below)
    L = lambda n: (_W(arm, pb[n], True) - _W(arm, pb[n])).length
    s = L('Hip_R_059') / 0.44                                     # live body scale
    el = [_W(arm, pb[f[0]]) for f in FRONT]
    G = sum(e.z for e in el) / 2 - ELBOW_ABOVE_BELLY * s + P['sink'] * s     # the sand level once the belly rests on it
    dir0 = {n: (_W(arm, pb[n], True) - _W(arm, pb[n])).normalized() for ch_ in FRONT + HIND for n in ch_}
    plan = []
    for up, lo, ft in FRONT:
        E = _W(arm, pb[up]); l1, l2, l3 = L(up), L(lo), L(ft)
        dz = max(-l1 * 0.999, G + P['kz'] * s - E.z); oy = P['spread'] * s * (1 if E.y > 0 else -1); K = E + Vector((math.sqrt(max(0.0, l1 * l1 - dz * dz - oy * oy)), oy, dz))      # knee forward, on the sand
        Pf = Vector((K.x - l2 * P['kback'], K.y, G + P['fz'] * s)); Pf.x = K.x - math.sqrt(max(0.0, l2 * l2 - (Pf.z - K.z) ** 2))   # cannon folded back under
        T = Vector((Pf.x - l3 * 0.97, Pf.y, G + P['ftz'] * s)); T.x = Pf.x - math.sqrt(max(0.0, l3 * l3 - (T.z - Pf.z) ** 2))      # foot tucked back, sole up
        plan.append((cf, [(up, K - E), (lo, Pf - K), (ft, T - Pf)]))
    for hp, up, lo, ft in HIND:
        H = _W(arm, pb[hp]); l0, l1, l2, l3 = L(hp), L(up), L(lo), L(ft)
        dz = max(-l0 * 0.999, G + P['sz'] * s - H.z); oy = P['spread'] * s * (1 if H.y > 0 else -1); S = H + Vector((math.sqrt(max(0.0, l0 * l0 - dz * dz - oy * oy)), oy, dz))       # stifle forward, low beside the belly
        dz = max(-l1 * 0.999, G + P['hz'] * s - S.z); A = S + Vector((-math.sqrt(max(0.0, l1 * l1 - dz * dz)), 0, dz))       # hock back at the rear, on the sand
        dz = (G + P['hz'] * s) - A.z; Fl = A + Vector((math.sqrt(max(0.0, l2 * l2 - dz * dz)), 0, dz))                        # cannon forward under the shin
        out = P['fwd_out'] * s * (1 if Fl.y > 0 else -1)
        Tt = Fl + Vector((math.sqrt(max(0.0, l3 * l3 - out * out - (0.02 * s) ** 2)), out, 0.02 * s))                       # foot tucked forward under the belly
        plan.append((ch, [(hp, S - H), (up, A - S), (lo, Fl - A), (ft, Tt - Fl)]))
    for c, bones in plan:
        if c < 0.001: continue
        for n, v in bones: _aim(arm, n, v.normalized(), c, dir0[n])
    return G
