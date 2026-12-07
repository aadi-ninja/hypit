# Pistol shrimp animatic v2: camera + visual cues, rebuilt from the approved wombat / termite / beaver / prairie-dog lessons.
# exec'd from animatic.py after every performance is keyed (needs ST, GT, E1..E3b, S, G, RF, CO, TG, LABELS, label(), front_state SINK).
#   * one shot per narration line (~1.5-2.5 s), each a new angle, slow push-in + drift, 0.4 s glides with a small lift arc
#     (wombat build.py); a glide that would pass through the sand / a body becomes a clean cut (ray test, wombat v5)
#   * framed by WIDTH IN CM so the animals fill the frame (shrimp whole body ~9 cm wide, faces ~4 cm): no zoomed-out autofit
#   * no sky tilts (aadi: never point at empty sky): time jumps (morning, night, sunrise) are dips to black in post
#   * the camera lands on what each line names; faces are held to the end of their line; the end lands on frame 1 (loop)
#   * every line gets a cartoon cue (bru3D / wombat set) and every action a sound (sfx cues -> audio/sfx_cues.json)
import json
SENS = 13.5                                   # frame width at distance d = d * SENS / lens (sensor_fit VERTICAL, height 24)
def R_(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def gscale(t):
    return 0.72 if 87.4 <= t <= 147.5 else 1.0
def s_pt(t, loc=(1.0, 0, 0.1)):
    p, y, pi_, ro = ST.sample(t); return p + R_(y) @ Vector(loc)
def g_pt(t, loc=(0.6, 0, 0.4)):
    p, y, pi_, ro = GT.sample(t); return p + R_(y) @ (Vector(loc) * gscale(t))
def s_yaw(t, win=0.35):
    v = Vector((0, 0, 0))
    for k in range(-3, 4): y = ST.sample(t + win * k / 3)[1]; v += Vector((math.cos(math.radians(y)), math.sin(math.radians(y)), 0))
    return math.degrees(math.atan2(v.y, v.x))
def g_yaw(t, win=0.35):
    v = Vector((0, 0, 0))
    for k in range(-3, 4): y = GT.sample(t + win * k / 3)[1]; v += Vector((math.cos(math.radians(y)), math.sin(math.radians(y)), 0))
    return math.degrees(math.atan2(v.y, v.x))
def f_pt(t): return RF.matrix_world.translation.copy() if False else _fishp(t)
def _fishp(t):
    fc = RF.animation_data.action.fcurves; return Vector([fc.find('location', index=i).evaluate(F(t)) for i in range(3)])

# eel snouts, cached every 2 frames over each eel's visible window (curve-deformed: needs frame_set)
SN = {}
for nm, E, a, b in (('E1', E1, 50.0, 62.5), ('E1b', E1b, 62.3, 67.7), ('E2', E2, 93.6, 102.7), ('E3', E3, 112.0, 144.3), ('E3b', E3b, 144.1, 147.0)):
    rows = []
    for f in range(Fi(a), Fi(b) + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update(); rows.append((f, eel_snout(E)))
    SN[nm] = rows
def e_pt(nm, t):
    rows = SN[nm]; f = F(t)
    if f <= rows[0][0]: return rows[0][1].copy()
    for (fa, pa), (fb, pb) in zip(rows, rows[1:]):
        if fa <= f <= fb: return pa.lerp(pb, (f - fa) / max(1e-6, fb - fa))
    return rows[-1][1].copy()

def pr_pt(t, up=0.0):
    fc = PRED.animation_data.action.fcurves; return Vector([fc.find('location', index=i).evaluate(F(t)) for i in range(3)]) + Vector((0, 0, up))
def vdir(az, el):
    a, e = math.radians(az), math.radians(el); return Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
SH = []                                       # (t_start, pose(t, k) -> (loc, tgt, lens))
def at(line_start): return line_start - 0.12  # settled when the line starts
def fixw(t, tgt, az, el, w, lens=30, w_b=None, az_b=None, el_b=None, tgt_b=None, lens_b=None):
    """static target; camera from compass az (camera direction from target: 0 = +x, -90 = -y side, 180 = -x side), el above
    horizontal, frame width w cm; over the shot: w -> w_b (default 12% push-in), az -> az_b (orbit), tgt -> tgt_b"""
    tgt = Vector(tgt); tgt_b = Vector(tgt_b) if tgt_b is not None else tgt
    w_b = w * 0.88 if w_b is None else w_b; az_b = az + (4 if len(SH) % 2 else -4) if az_b is None else az_b; el_b = el if el_b is None else el_b
    lb = lens_b or lens
    def pose(t_, k):
        ln = lens + (lb - lens) * k; ww = w + (w_b - w) * k; tg = tgt.lerp(tgt_b, k)
        return tg + vdir(az + (az_b - az) * k, el + (el_b - el) * k) * (ww * ln / SENS), tg, ln
    SH.append((t, pose))
def folw(t, who, az, el, w, lens=30, part=(1.0, 0, 0.1), w_b=None, az_b=None, el_b=None, rel=True, lens_b=None, tz=0.0):
    """follow a cast member: who 'S' | 'G' | eel name | callable(t) -> Vector; az relative to its smoothed heading if rel
    (0 = in front of its face, 90 = on its left, 180 = behind), else compass"""
    w_b = w * 0.88 if w_b is None else w_b; az_b = az + (5 if len(SH) % 2 else -5) if az_b is None else az_b; el_b = el if el_b is None else el_b
    lb = lens_b or lens
    def base(t_):
        if who == 'S': return s_pt(t_, part), s_yaw(t_)
        if who == 'G': return g_pt(t_, part), g_yaw(t_)
        if callable(who): return who(t_), 0.0
        return e_pt(who, t_), 0.0
    def pose(t_, k):
        p, hy = base(t_); p = p + Vector((0, 0, tz)); ln = lens + (lb - lens) * k; ww = w + (w_b - w) * k
        a = (hy if rel else 0.0) + az + (az_b - az) * k
        return p + vdir(a, el + (el_b - el) * k) * (ww * ln / SENS), p, ln
    SH.append((t, pose))
def fitw(t, pts, az, el, fill=0.62, lens=30, push=0.88, minw=6.0, az_b=None, el_b=None, follow=False, ty=0.0):
    """frame a set of subject points (callables of t or Vectors) evaluated at the shot start: centred, their spread filling
    `fill` of the frame width (or 55% of the height); follow=True re-centres on them every frame"""
    def ev(t_): return [p(t_) if callable(p) else Vector(p) for p in pts]
    P0 = ev(t); c = sum(P0, Vector((0, 0, 0))) / len(P0); d = vdir(az, el)
    xa = Vector((-d.y, d.x, 0)).normalized(); ya = d.cross(xa).normalized()
    hx = max([abs((p - c).dot(xa)) for p in P0] + [0.0]); hy = max([abs((p - c).dot(ya)) for p in P0] + [0.0])
    w = max(minw, 2 * hx / fill, 2 * hy / (0.55 * 16 / 9))
    az_b = az + (4 if len(SH) % 2 else -4) if az_b is None else az_b; el_b = el if el_b is None else el_b
    def pose(t_, k):
        cc = (sum(ev(t_), Vector((0, 0, 0))) / len(P0)) if follow else c
        cc = cc + Vector((0, 0, ty)); ww = w * (1 + (push - 1) * k)
        return cc + vdir(az + (az_b - az) * k, el + (el_b - el) * k) * (ww * lens / SENS), cc, lens
    SH.append((t, pose))
    return w

DOORP = Vector((0.2, 0.0, z0 - 0.4))
sl = lambda loc: (lambda t_: s_pt(t_, loc))
gl = lambda loc: (lambda t_: g_pt(t_, loc))
EYE_S = (2.05, 0, 0.55); HEAD_S = (1.9, 0, 0.3); BODY_S = (0.4, 0, 0.2); CLAW_S = (2.4, -0.6, 0.0)
EYE_G = (3.45, 0, 0.76); BODY_G = (0.6, 0, 0.4); TAIL_G = (-4.3, 0, 0.6)
TIPL = lambda t_: S['bigclawL'].matrix_world @ Vector((2.5, 0, -0.1))   # new claw tip (evaluated after frame_set in pose: see below)

# ============================================================== THE SHOTS (line by line, locked VO times)
HOOK_TGT = Vector((0.1, -1.4, z0 - 0.6)); HOOK = dict(az=180, el=6, w=10.5, lens=32)    # v5 (aadi, repeated): digging in SIDE view, beaver/prairie-dog cutaway     # v3 note 1: side-on, head down, claws raking, sand spraying
def hook_pose(k):                                             # frame 1 == last frame (loop)
    ww = HOOK['w'] * (1 - 0.1 * k); a = HOOK['az'] + 6 * k
    return HOOK_TGT + vdir(a, HOOK['el']) * (ww * HOOK['lens'] / SENS), HOOK_TGT.copy(), HOOK['lens']
SH.append((0.0, lambda t_, k: hook_pose(k)))                                                  # "If a pistol shrimp": she shoves sand out of her door
folw(1.30, 'S', 180, 8, 7.0, part=CLAW_S, rel=False, w_b=6.2)                                                    # "digs a burrow in the sand": low front 3/4, claws + flying sand
fixw(at(2.78), Vector((0.2, -0.6, z0 - 2.0)), 180, 6, 11.0, w_b=10.0)                                 # "already got a place to hide": high, she runs home down the hole
fixw(at(4.78), s_pt(5.75, HEAD_S), 185, 8, 6.5, lens=34)                                    # "but she can barely see": her face peeking out
fixw(at(6.62), s_pt(6.7, EYE_S), 175, 6, 4.4, lens=38, w_b=3.6)                             # "her tiny eyes": on the eyes
EYEPOV = s_pt(7.6, EYE_S) + Vector((0, -0.25, 0.1))
SH.append((7.55, lambda t_, k: (EYEPOV, EYEPOV + Vector((0.6, -20.0, 1.2)), 22 + 2 * k)))     # what she sees (blurred in post): her POV out of the door
fixw(9.55, s_pt(9.6, HEAD_S), -70, 16, 5.5, lens=34)                                         # "than ours": back on her face
folw(at(10.84), lambda t_: pr_pt(t_).lerp(DOORP, 0.4), -120, 22, 28.0, rel=False, lens=28, w_b=19.0)   # "anything hungry could slide right up to her door": the shadow slides in
folw(at(13.72), 'G', -60, 18, 15.0, part=BODY_G, rel=False)                                  # "so she lets a goby fish move in": he swims in, side on
fitw(at(16.10), [g_pt(16.3, BODY_G), s_pt(17.3, BODY_S)], -95, 26, fill=0.72)                # "he doesn't dig": him idle, her digging behind
folw(at(17.08), 'G', 25, 10, 4.5, part=EYE_G, lens=36)                                       # "but he has sharp eyes": on his eyes
fixw(at(18.70), g_pt(19.0, BODY_G), -150, 30, 16.0, az_b=-60, w_b=15.0)                      # "sits at the door all day": orbit (time passes)
folw(at(20.78), 'G', 0, 6, 6.0, part=(2.6, 0, 0.6), lens=34)                                 # "watching": his face, eyes scanning
fitw(at(21.60), [g_pt(21.7, BODY_G), DOORP, s_pt(21.7, BODY_S)], -100, 30, fill=0.8)        # "that's the lookout"
folw(at(22.70), 'G', 35, 16, 11.0, part=BODY_G)                                             # "but even when he spots danger": he thrashes
fitw(at(24.62), [s_pt(24.7, HEAD_S), g_pt(24.7, BODY_G)], 160, 18, fill=0.75)               # "her blurry eyes can't see him warn her": over her shoulder
folw(at(26.88), 'S', 95, 18, 9.0, part=BODY_S)                                              # "so whenever she steps outside": side on as she walks
fitw(at(29.32), [s_pt(30.0, HEAD_S), g_pt(30.0, TAIL_G), g_pt(30.0, (-2.0, 0, 0.5))], 150, 48, fill=0.55)   # "rests one feeler on his tail"
fitw(at(31.80), [g_pt(32.0, TAIL_G), s_pt(32.0, EYE_S)], 125, 40, fill=0.6, minw=7.0)     # "a little flick means careful"
fitw(at(34.04), [lambda t_: g_pt(t_, EYE_G), lambda t_: g_pt(t_, TAIL_G), lambda t_: s_pt(t_, HEAD_S), DOORP], -95, 48, fill=0.66, follow=True)   # v4: whole goby in frame as he thrashes       # "a hard thrash means get inside"
fitw(at(36.70), [s_pt(37.4, HEAD_S), g_pt(37.4, TAIL_G), g_pt(37.4, BODY_G)], -125, 28, fill=0.72)   # "that's the alarm line"
fixw(at(38.14), DOORP + Vector((0, 0, -0.2)), -105, 40, 8.0, w_b=6.0, az_b=-75)        # v4: grains pour in, the hole fills (push + orbit)                                # "but the sand keeps caving in": grains slide in
fixw(40.10, DOORP + Vector((0, 0, -0.2)), -70, 46, 9.0, az_b=-110, w_b=7.0)                                     # (dip to black) "by morning, the door is buried"
folw(at(42.38), 'S', 180, 50, 8.0, part=(1.8, 0, 0.0), rel=False, w_b=6.8)                                     # "she bulldozes it out with her claws": front 3/4, sand ahead of her claws
folw(44.30, 'S', 180, 24, 8.5, part=(1.2, 0, 0.0), rel=False)                                        # "all day": side on the whole lane (trips out and back)
fixw(at(45.50), DOORP + Vector((0, 0, -0.4)), -150, 70, 6.5, w_b=5.6)                         # "keeping the tunnel just 2.5 cm wide": looking down the door
fixw(at(48.42), s_pt(49.0, BODY_S), -115, 50, 14.0, w_b=24.0)                               # "but all that digging keeps her in the open": pull back, alone on open sand
folw(at(50.84), 'E1', -75, 14, 9.0, rel=False, w_b=7.5)                                     # v4 note 4: "one day, a snake eel glides toward her": close on the eel first
fitw(52.70, [s_pt(53.0, HEAD_S), g_pt(53.0, BODY_G)], -100, 24, fill=0.72)                  # then the goby + shrimp it is heading for
fitw(at(53.70), [g_pt(54.2, BODY_G), e_pt('E1', 54.2)], -60, 22, fill=0.7)                  # "the goby thrashes"
fitw(at(55.05), [s_pt(55.1, BODY_S), DOORP], -130, 36, fill=0.6, minw=8.0)                  # "she dives in first"
fitw(at(56.50), [g_pt(56.55, BODY_G), DOORP], -60, 36, fill=0.6, minw=9.0)                  # "he follows"
fitw(at(57.50), [e_pt('E1', 58.1), DOORP + Vector((0, 0, 0.6))], -150, 18, fill=0.55, minw=8.0)   # "and the eel bites an empty door"
fitw(at(59.50), [s_pt(61.0, HEAD_S), e_pt('E1', 60.5)], -95, 14, fill=0.8)                  # "but with the eel still out there"
fixw(at(61.14), s_pt(61.2, HEAD_S), -80, 14, 5.5, lens=34)                                  # "she can't go far to eat": her face
fixw(at(62.84), s_pt(63.6, HEAD_S), -110, 20, 7.0, lens=34)                                 # "so she waits in the doorway"
fixw(at(64.80), Vector((0.2, -4.6, z0 + 1.5)), 92, 10, 11.0, w_b=9.5)                        # v4 note 6: low at the doorway, behind her, the fish drifts in
fitw(66.10, [s_pt(66.4, CLAW_S), f_pt(66.5)], 10, 16, fill=0.6, minw=7.5)                   # she charges out: "Crack!"
fitw(at(68.22), [s_pt(68.3, BODY_S), f_pt(68.3)], -120, 30, fill=0.65, follow=True)        # "and she drags it in"
fixw(at(69.48), Vector((-2.0, -16.0, z0 + 2.0)), 95, 12, 26.0, lens=26, w_b=22.0)           # "but fishes are rare to swim by her home": empty sand past her door
fixw(at(71.80), Vector((3.3, 3.2, z0 + 0.6)), 180, 26, 9.0, lens=34, w_b=8.0)                                     # "so she eats the goby's droppings": her mouth + small claw
fitw(at(73.82), [s_pt(74.6, HEAD_S), WORM_PT + Vector((0, 0, 1.3)), g_pt(75.4, EYE_G)], -110, 22, fill=0.7, minw=7.0)               # "her digging stirs up food for him"
fitw(at(75.92), [s_pt(76.0, BODY_S), g_pt(76.0, EYE_G)], -70, 26, fill=0.72)                # "that's the trade"
fitw(at(77.04), [s_pt(77.2, BODY_S), g_pt(77.2, BODY_G), DOORP], -100, 34, fill=0.75)      # "now they have everything"
fixw(at(78.76), DOORP + Vector((0.5, -1.2, 0)), -95, 26, 11.0, w_b=9.0)                     # "until night falls" (dip to black 79.55-80.05, night after)
# ---- NIGHT (night world from the 79.8 cut)
fitw(79.80, [g_pt(80.5, BODY_G), DOORP, s_pt(80.5, BODY_S)], -80, 18, fill=0.8)             # "but in the dark"
folw(at(81.36), 'G', 20, 8, 4.5, part=EYE_G, lens=36)                                       # "even the goby's sharp eyes are useless"
folw(at(83.72), lambda t_: pr_pt(t_).lerp(DOORP, 0.4), -110, 22, 28.0, rel=False, lens=28, w_b=19.0)
fitw(85.25, [lambda t_: pr_pt(t_), DOORP], -120, 30, fill=0.75, lens=28, minw=14.0)            # v4 note 7: it reaches an EMPTY door, shakes its head   # "their door is wide open to anything hungry"
fixw(at(86.70), DOORP + Vector((0, -0.6, 0)), -100, 38, 8.0, w_b=7.0)                        # "so at sunset": she comes back up to the door
fixw(at(88.02), DOORP + Vector((0, 0, -0.3)), -100, 60, 7.0)                                # "she pushes sand over the doorway"
fixw(89.30, Vector((XC, 7.5, z0 - 6.0)), 180, 6, 22.0, w_b=19.0)                            # "and seals them both inside": side cutaway
fixw(at(91.68), Vector((XC, 1.0, z0 - 1.5)), 180, 10, 10.0, w_b=8.5)                         # "that's the night door"
# ---- DAY 2 (cut at 93.8 under the dip)
fitw(93.80, [s_pt(95.0, HEAD_S), DOORP], -100, 30, fill=0.6, minw=8.0)                      # "she has to dig the door open again"
fitw(at(95.84), [s_pt(96.5, HEAD_S), e_pt('E2', 96.5), e_pt('E2', 96.5) + Vector((-3.0, -3.0, 0))], 45, 24, fill=0.72, minw=9.0)                # "and the eel is waiting right outside"
fitw(at(98.12), [s_pt(98.6, CLAW_S), e_pt('E2', 98.6), e_pt('E2', 98.6) + Vector((0, 0, 1.4))], 20, 32, fill=0.6, minw=9.0)   # v4 note 8: the eel's face in frame on the bite
fixw(99.80, JOINT_W, 25, 40, 4.8, lens=36, w_b=3.4)       # "she lets it break off at the joint"
fixw(101.28, DOORP + Vector((0, 0, -0.6)), -95, 66, 9.0, w_b=3.0)                            # v4 note 9: "and escapes inside": we dive into the hole after her
folw(101.75, 'S', 180, 8, 9.0, part=BODY_S, rel=False, w_b=10.0)                            # out of the dark: the cutaway, her racing down
folw(at(102.86), 'S', 180, 6, 10.0, part=BODY_S, rel=False)                                 # "but without that claw" (side cutaway)
folw(at(104.24), 'S', 180, 8, 6.0, part=HEAD_S, rel=False, lens=34)                         # "she has no gun"
folw(at(105.52), 'S', 180, 6, 6.5, part=(1.6, 0.6, 0.0), rel=False, lens=34)                # "so her small claw starts to grow"
fixw(at(107.76), Vector((XC, 15.6, CH_POS[2] + 0.2)), 180, 8, 10.0)                          # "over her next few molts"
folw(at(109.54), 'S', 180, 8, 6.0, part=(2.0, 0.6, 0.0), rel=False, lens=34)                # "a brand new snapping claw"
folw(at(112.32), 'S', 180, 10, 8.0, part=BODY_S, rel=False)                                 # "that's the switch"
fitw(at(113.58), [lambda t_: e_pt('E3', t_), DOORP], 180, 20, fill=0.75, minw=12.0, follow=True)       # "but the eel comes back one last time"
folw(at(116.08), 'E3', 180, 6, 14.0, rel=False, w_b=12.0)                                   # "it shoves its head straight down the burrow"
fitw(at(118.40), [e_pt('E3', 119.0), g_pt(119.0, BODY_G)], 180, 6, fill=0.7, minw=8.0)      # "and the goby is the one closest to its jaws"
fitw(at(121.12), [s_pt(122.4, BODY_S), g_pt(122.4, BODY_G)], 180, 6, fill=0.7, minw=8.0, follow=True)   # "so she pushes past him"
folw(123.30, 'S', 180, 8, 5.5, part=(2.4, 0.6, 0.3), rel=False, lens=34)                    # "and pulls her new claw wide open"
folw(at(124.90), 'S', 180, 8, 4.0, part=(2.4, 0.6, 0.5), rel=False, lens=38, w_b=3.5)      # "like the hammer of a gun"
fitw(at(126.54), [s_pt(126.6, BODY_S), e_pt('E3', 126.6)], 180, 6, fill=0.68)                # "then she lets go"
folw(at(128.10), 'S', 180, 6, 4.0, part=(2.4, 0.6, 0.3), rel=False, lens=36, w_b=3.4)                # "the claw snaps shut"
def _jet(t_): u = max(0.0, min(1.0, (t_ - JET_T[0]) / (JET_T[1] - JET_T[0]))); return JET_A.lerp(JET_B, u)
folw(129.72, _jet, 180, 6, 4.0, rel=False, lens=36, w_b=5.0)                                  # v3 note 9: ride along with the jet
fitw(130.70, [s_pt(130.8, (2.6, 0.6, 0.0)), e_pt('E3', 130.8)], 180, 6, fill=0.82)          # whole jet: claw to eel     # "a jet of water shoots out at 90 km/h"
fixw(at(133.36), Vector(BMID), 180, 6, 5.0, lens=34, w_b=4.2)                               # "so fast, it tears open a bubble"
fixw(at(135.36), Vector(BMID), -150, 14, 5.5, lens=34, az_b=-205, w_b=5.0)                  # "and that bubble is the real weapon": slow orbit round it
fitw(at(138.08), [Vector(BMID), e_pt('E3', 138.1)], 180, 6, fill=0.62, minw=7.0)            # "it collapses in the eel's face"
folw(139.40, 'E3', 180, 10, 10.0, rel=False)                    # "one of the loudest cracks in the ocean"
folw(at(142.32), 'S', 180, 8, 6.0, part=(1.8, 0.6, 0.2), rel=False, lens=34)                # "that's the bubble gun"
fixw(at(143.80), Vector((-5.0, 2.5, z0)), -115, 42, 26.0, lens=28, w_b=30.0, tgt_b=Vector((-10.0, 4.0, z0)))   # "the eel jerks back out and slides away"
folw(at(147.76), 'G', -100, 22, 10.0, part=BODY_G, rel=False)                               # "and the goby takes his spot at the door again"
HOOK0 = hook_pose(0.0)
PRE = HOOK_TGT + vdir(HOOK['az'] - 8, HOOK['el'] + 4) * (HOOK['w'] * 1.25 * HOOK['lens'] / SENS)
SH.append((at(150.08), lambda t_, k: (PRE.lerp(HOOK0[0], 1 - (1 - k) ** 2), HOOK_TGT.copy(), HOOK['lens'])))   # "she gets back to digging": lands on frame 1

SH.sort(key=lambda s_: s_[0])
ENDS = [s_[0] for s_ in SH[1:]] + [DUR + 1 / FPS]
def sm1(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def sm2(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def pose_at(i, t):
    t0_, fn = SH[i]; t1_ = ENDS[i]
    if i == len(SH) - 1: return fn(t, min(1.0, (t - t0_) / max(0.2, DUR - t0_)))
    return fn(t, sm1((t - t0_) / max(0.2, t1_ - t0_)))
DIP_CUTS = (40.10, 79.80, 93.80, 89.30, 101.75, round(at(143.80), 3), round(at(150.08), 3))                               # cuts hidden in dips to black (post)
CUTS = set(j for j in range(1, len(SH)) if any(abs(SH[j][0] - c_) < 1e-3 for c_ in DIP_CUTS) or SH[j][0] in (7.55, 9.55))
def front_sunk(t):
    z = 0.0
    for t0, t1, sunk in sorted(SINK):
        if t >= t1: z = -90.0 if sunk else 0.0
        elif t > t0: z = -45.0
    return z < -1
# glides that would pass through the sand / a body become cuts (ray test at the boundary frame)
for j in range(1, len(SH)):
    if j in CUTS: continue
    b = SH[j][0]; sc.frame_set(Fi(b)); dg_ = bpy.context.evaluated_depsgraph_get()
    la = pose_at(j - 1, b)[0]; lb = pose_at(j, b)[0]; dv = lb - la
    if dv.length < 0.05: continue
    st, trav = la.copy(), 0.0
    for _i in range(10):
        h_, p_, n_, i_, ob_, m_ = sc.ray_cast(dg_, st, dv.normalized(), distance=dv.length - trav)
        if not h_: break
        if ob_.hide_render or ob_.name.startswith(('spray', 'bspray', 'h0spray', 'h1spray', 'h2spray', 'brst', 'pt', 'trk', 'speed', 'jet', 'shadow', 'surface', 'cflash', 'flash')):
            trav += (p_ - st).length + 0.01; st = p_ + dv.normalized() * 0.01; continue
        CUTS.add(j); print('CUT at %.2f (glide hits %s)' % (b, ob_.name), flush=True); break
def cam_at(t):
    i = max(j for j in range(len(SH)) if SH[j][0] <= t + 1e-6)
    loc, tg, ln = pose_at(i, t)
    for j in (i + 1, i):
        if j <= 0 or j >= len(SH) or j in CUTS: continue
        b = SH[j][0]; g = min(0.4, 0.4 * (ENDS[j - 1] - SH[j - 1][0]), 0.4 * (ENDS[j] - b))
        if b - g < t < b + g:
            w = sm2((t - (b - g)) / (2 * g)); la, ta, na = pose_at(j - 1, t); lb, tb, nb = pose_at(j, t)
            d = (la - lb).length; loc = la.lerp(lb, w) + Vector((0, 0, 1)) * 0.06 * d * math.sin(math.pi * w); tg = ta.lerp(tb, w); ln = na + (nb - na) * w
            break
    if not (front_sunk(t) and loc.x < XC):                     # never under the sand (unless looking at the cut face)
        loc.z = max(loc.z, H(loc.x, loc.y) + 0.45)
    for t0_, amp in ((66.45, 0.35), (138.25, 0.6)):           # cartoon shake on the cracks
        if t0_ <= t <= t0_ + 0.45:
            e = (1 - (t - t0_) / 0.45) * amp; loc = loc + Vector((math.sin(t * 97) * e, math.sin(t * 131 + 1) * e * 0.6, math.sin(t * 89 + 2) * e))
    return loc, tg, ln
print('CAMERA %d shots, cuts at: %s' % (len(SH), ', '.join('%.2f' % SH[j][0] for j in sorted(CUTS))), flush=True)
CO.constraints.clear()
prev_e = None
for f in range(1, NF + 1):
    t = (f - 1) / FPS; loc, tg, ln = cam_at(t)
    q = (tg - loc).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', prev_e) if prev_e is not None else q.to_euler('XYZ'); prev_e = e
    CO.location = loc; CO.rotation_euler = e; CO.data.lens = ln; TG.location = tg
    CO.keyframe_insert('location', frame=f); CO.keyframe_insert('rotation_euler', frame=f); CO.data.keyframe_insert('lens', frame=f)
    TG.keyframe_insert('location', frame=f)
for ad in (CO.animation_data, CO.data.animation_data, TG.animation_data):
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
CO.data.shift_y = 0.0

# ============================================================== VISUAL CUES (one per line) + SOUND CUES
# anchors: fn=callable(t) -> world point. Kinds drawn by post_v2.py (wombat set: sign tick cross danger sparkle clock ff arrowsign
# circle bubble speed measure bar pin growl + pistol: blurpov stars burst tag ring)
LB = []
def cue(kind, t0, dur, fn=None, **kw):
    d = dict(kind=kind, t0=t0, t1=t0 + dur); d.update(kw)
    if fn is not None: d['fn'] = fn
    LABELS.append(d)
SFX = []
def sfx(name, t, gain=0.6): SFX.append(dict(sfx=name, time=round(t, 3), gain=gain))
door = lambda t_: DOORP
sh_ = lambda t_: s_pt(t_, HEAD_S) + Vector((0, 0, 0.6))
gbh = lambda t_: g_pt(t_, (2.6, 0, 1.2))
cue('pin', 3.1, 1.5, door, text='home'); sfx('pop.mp3', 3.1, 0.5)
for t in (0.25, 0.9, 1.6, 2.3): sfx('dig.mp3', t, 0.45)
sfx('whoosh.mp3', 3.6, 0.35)
cue('circle', 5.75, 0.9, lambda t_: s_pt(t_, EYE_S))
cue('sign', 6.9, 0.65, lambda t_: s_pt(t_, EYE_S) + Vector((0, 0, 0.3)), text='tiny eyes')
cue('blurpov', 7.55, 2.0, text=''); sfx('whoosh.mp3', 7.5, 0.3)
cue('sign', 8.6, 0.95, None, xy=[540, 640], text='100s x blurrier', col='red')
cue('danger', 11.2, 2.0, lambda t_: pr_pt(t_, 5.0)); sfx('growl.mp3', 11.0, 0.45); sfx('whoosh.mp3', 11.6, 0.4)
sfx('bubbles.mp3', 13.8, 0.35); cue('tick', 15.6, 0.9, gbh); sfx('tick_ding.mp3', 15.65, 0.5)
cue('cross', 16.2, 1.0, lambda t_: g_pt(t_, (0.0, 0, 2.0))); sfx('wrong_buzz.mp3', 16.25, 0.35)
cue('sparkle', 17.3, 1.1, lambda t_: g_pt(t_, EYE_G)); sfx('chime.mp3', 17.35, 0.45)
cue('clock', 18.8, 1.9, gbh, text='all day'); sfx('clock_tick.mp3', 18.8, 0.5)
cue('sign', 21.6, 1.4, gbh, text='the lookout'); sfx('pop.mp3', 21.62, 0.55)
cue('danger', 23.2, 1.3, gbh); sfx('fin_thrash.wav', 23.3, 0.6)
cue('blurpov', 24.7, 1.8, text='')                                      # v5: her blurry eyes again: she can't see him warn her
cue('cross', 24.9, 1.6, lambda t_: s_pt(t_, EYE_S) + Vector((0, 0, 0.2))); sfx('wrong_buzz.mp3', 25.0, 0.35)
cue('arrowsign', 29.9, 1.6, lambda t_: g_pt(t_, TAIL_G), dir=0, text='feeler'); sfx('pop.mp3', 29.95, 0.45)
cue('sign', 32.0, 1.4, lambda t_: g_pt(t_, TAIL_G) + Vector((0, 0, 1.5)), text='careful', col='green'); sfx('tick_ding.mp3', 32.1, 0.45)
cue('danger', 34.2, 1.4, gbh); cue('bubble', 34.6, 1.3, sh_, text='GET IN!'); sfx('fin_thrash.wav', 34.2, 0.65); sfx('whoosh.mp3', 35.5, 0.4)
cue('sign', 36.7, 1.3, lambda t_: s_pt(t_, HEAD_S), text='the alarm line'); sfx('pop.mp3', 36.72, 0.55)
cue('arrowsign', 38.4, 1.4, lambda t_: DOORP + Vector((1.6, 0, 0.4)), dir=0, text='sand'); sfx('pebble_fall.mp3', 38.3, 0.55)
cue('tag', 39.95, 1.7, text='morning'); sfx('fast_forward.mp3', 39.8, 0.45)
cue('cross', 40.9, 1.1, door); sfx('plug_thunk.mp3', 40.12, 0.5)
for t in (42.5, 43.0, 43.6, 44.2, 45.0, 46.2, 47.0): sfx('dig.mp3', t, 0.4)
cue('arrowsign', 42.9, 1.3, lambda t_: s_pt(t_, (3.3, 0, 0.6)), dir=0, text='sand'); sfx('dig.mp3', 42.4, 0.55); sfx('dig.mp3', 42.9, 0.4); sfx('pebble_fall.mp3', 39.0, 0.45); sfx('dig.mp3', 45.5, 0.4)
cue('clock', 44.4, 1.0, lambda t_: s_pt(t_, BODY_S) + Vector((0, 0, 2.0)), text='all day')
cue('measure', 45.6, 2.4, lambda t_: Vector((-1.25, 0.0, H(-1.25, 0) + 0.15)), fn2=lambda t_: Vector((1.25, 0.0, H(1.25, 0) + 0.15)), text='2.5 cm')
cue('sign', 46.4, 1.6, door, text='2.5 cm'); sfx('pop.mp3', 46.4, 0.4)
cue('danger', 49.0, 1.5, lambda t_: s_pt(t_, BODY_S))
cue('tag', 50.84, 1.4, text='one day'); sfx('whoosh.mp3', 50.7, 0.35)
cue('danger', 51.9, 0.8, lambda t_: e_pt('E1', t_)); sfx('growl.mp3', 51.6, 0.45)
cue('danger', 53.8, 1.1, gbh); sfx('fin_thrash.wav', 53.8, 0.65)
sfx('whoosh.mp3', 55.1, 0.45); sfx('whoosh.mp3', 56.6, 0.4)
sfx('chomp.mp3', 58.3, 0.7); cue('bubble', 58.35, 0.9, door, text='CHOMP!'); cue('cross', 58.6, 0.8, door)
cue('danger', 59.6, 1.4, lambda t_: e_pt('E1', t_))
cue('noturn', 61.3, 1.2, sh_); sfx('wrong_buzz.mp3', 61.4, 0.3)
cue('clock', 63.0, 1.5, sh_, text='waiting'); sfx('clock_tick.mp3', 63.0, 0.4)
cue('arrowsign', 65.0, 1.0, lambda t_: f_pt(t_) + Vector((0, 0, 0.6)), dir=0, text='food'); sfx('pop.mp3', 65.0, 0.4); sfx('scramble.mp3', 65.95, 0.45); sfx('whoosh.mp3', 66.05, 0.4)
cue('burst', 66.44, 0.8, lambda t_: f_pt(66.44), text='CRACK!'); cue('shock', 66.45, 0.9, lambda t_: s_pt(66.45, CLAW_S).lerp(f_pt(66.45), 0.5)); sfx('snap_crack.wav', 66.45, 0.9)
cue('stars', 66.8, 1.4, lambda t_: f_pt(t_) + Vector((0, 0, 0.9))); sfx('stun_ring.wav', 66.9, 0.45)
sfx('whoosh.mp3', 68.3, 0.35)
cue('cross', 69.9, 1.4, None, xy=[540, 760]); sfx('wrong_buzz.mp3', 70.0, 0.3)
cue('arrowsign', 72.0, 1.4, lambda t_: PELLETS[1][0] + Vector((0, 0, 0.3)), dir=0, text='droppings')
for _p, _tp in PELLETS: sfx('munch.mp3', _tp + 0.35, 0.4)
for t in (72.7, 73.3): sfx('munch.mp3', t, 0.5)
cue('arrowsign', 74.75, 0.75, lambda t_: WORM_PT + Vector((0, 0, 1.4)), dir=0, text='worms'); sfx('dig.mp3', 74.3, 0.45); sfx('munch.mp3', 75.5, 0.5)
cue('sign', 75.92, 1.1, lambda t_: g_pt(t_, BODY_G) + Vector((0, 0, 1.0)), text='the trade'); sfx('pop.mp3', 75.95, 0.55)
cue('tick', 77.2, 1.0, door); cue('sparkle', 77.5, 1.0, lambda t_: s_pt(t_, BODY_S)); sfx('tick_ding.mp3', 77.25, 0.45)
cue('tag', 79.85, 1.4, text='night'); sfx('day_to_night.mp3', 79.3, 0.5)
cue('cross', 81.7, 1.6, lambda t_: g_pt(t_, EYE_G)); sfx('wrong_buzz.mp3', 81.8, 0.35)
cue('danger', 83.9, 1.2, lambda t_: pr_pt(t_, 5.0)); sfx('growl.mp3', 83.9, 0.45); sfx('scramble.mp3', 84.4, 0.5); sfx('whoosh.mp3', 84.8, 0.35)
cue('cross', 85.55, 0.9, door); cue('bubble', 85.7, 0.9, lambda t_: pr_pt(t_, 2.0), text='GRRR!'); sfx('wrong_buzz.mp3', 85.55, 0.4); sfx('snarl.mp3', 85.7, 0.5)
cue('arrowsign', 88.2, 1.4, door, dir=0, text='sand'); sfx('dig.mp3', 87.6, 0.45); sfx('dig.mp3', 88.3, 0.45); sfx('plug_thunk.mp3', 89.0, 0.55)
cue('tick', 90.4, 0.9, lambda t_: Vector((XC, 0.0, z0 + 0.4)))
cue('sign', 91.68, 1.2, lambda t_: Vector((XC, 0.0, z0 + 0.4)), text='the night door'); sfx('pop.mp3', 91.7, 0.55)
cue('tag', 93.85, 1.5, text='sunrise'); sfx('chime.mp3', 93.8, 0.45)
for t in (94.5, 95.0, 95.5): sfx('dig.mp3', t, 0.45)
cue('danger', 96.4, 1.4, lambda t_: e_pt('E2', t_)); sfx('growl.mp3', 96.0, 0.4)
sfx('chomp.mp3', 98.42, 1.0); sfx('teeth_skid.mp3', 98.5, 0.45); cue('bubble', 98.45, 0.8, lambda t_: e_pt('E2', t_), text='CHOMP!'); cue('danger', 98.9, 0.9, lambda t_: s_pt(t_, CLAW_S))
cue('xray', 99.9, 1.35); cue('arrowsign', 100.0, 1.1, lambda t_: JOINT_W + Vector((0, 0, 0.3)), dir=0, text='joint'); sfx('chime.mp3', 99.9, 0.3); sfx('root_snap.mp3', CLAW_OFF, 0.8)
sfx('whoosh.mp3', 101.3, 0.45); sfx('whoosh.mp3', 101.75, 0.35)
cue('cross', 103.4, 1.2, lambda t_: s_pt(t_, (1.6, -0.6, 0.0))); cue('sign', 104.3, 0.9, lambda t_: s_pt(t_, HEAD_S), text='no gun', col='red'); sfx('wrong_buzz.mp3', 104.35, 0.4)
cue('sparkle', 105.8, 1.6, lambda t_: s_pt(t_, (1.6, 0.6, 0.0))); sfx('chime.mp3', 105.9, 0.4)
cue('tag', 107.8, 3.2, text='next few molts'); cue('ff', 108.0, 1.4, lambda t_: s_pt(t_, BODY_S) + Vector((0, 0, 2.5)), text=''); sfx('fast_forward.mp3', 107.8, 0.45)
cue('sparkle', 109.6, 1.0, lambda t_: s_pt(t_, (2.0, 0.6, 0.0))); sfx('tick_ding.mp3', 109.7, 0.5)
cue('sign', 110.4, 1.5, lambda t_: s_pt(t_, (2.0, 0.6, 0.6)), text='new claw')
cue('sign', 112.32, 1.1, lambda t_: s_pt(t_, HEAD_S), text='the switch'); sfx('pop.mp3', 112.35, 0.55)
cue('danger', 114.0, 1.6, lambda t_: e_pt('E3', t_)); sfx('growl.mp3', 113.7, 0.45)
sfx('whoosh.mp3', 116.3, 0.5); cue('danger', 118.6, 2.0, lambda t_: g_pt(t_, BODY_G)); sfx('scramble.mp3', 118.6, 0.35)
sfx('whoosh.mp3', 121.6, 0.35); sfx('claw_cock.wav', 125.0, 0.7)
cue('arrowsign', 123.9, 1.0, lambda t_: s_pt(t_, (2.4, 0.6, 0.6)), dir=0, text='cocked')
cue('hammer', 125.0, 1.4, lambda t_: s_pt(t_, (2.4, 0.6, 0.6)) + Vector((0, 0, 1.6)))   # v5: a gun hammer cocking, not a clock
sfx('snap_click.wav', 128.57, 0.8); cue('bubble', 128.6, 0.7, lambda t_: s_pt(t_, (2.4, 0.6, 0.4)), text='SNAP!')
cue('flashframe', 128.57, 0.3); cue('sign', 130.8, 2.4, lambda t_: Vector(BMID) + Vector((0, 0, 1.6)), text='90 km/h'); sfx('zoom_by.mp3', 129.8, 0.6)
cue('arrowsign', 134.3, 1.1, lambda t_: Vector(BMID) + Vector((0, 0, 1.0)), dir=0, text='bubble'); sfx('bubbles.mp3', 130.5, 0.55)
cue('circle', 135.6, 2.1, lambda t_: Vector(BMID)); cue('sign', 136.3, 1.4, lambda t_: Vector(BMID) + Vector((0, 0, 1.8)), text='real weapon')
cue('flashframe', 138.25, 0.35); cue('burst', 138.25, 1.0, lambda t_: Vector(BMID), text='CRACK!'); sfx('snap_crack.wav', 138.25, 1.0)
cue('stars', 139.0, 2.0, lambda t_: e_pt('E3', t_) + Vector((0, 0, 1.2))); sfx('stun_ring.wav', 139.1, 0.55); sfx('victory.wav', 139.45, 0.75)   # v4 note 11
cue('shock', 138.3, 1.6, lambda t_: Vector(BMID))
cue('sign', 142.32, 1.2, lambda t_: s_pt(t_, (2.0, 0.6, 0.6)), text='the bubble gun'); sfx('pop.mp3', 142.35, 0.6)
sfx('whoosh.mp3', 143.9, 0.5); sfx('whoosh.mp3', 145.0, 0.35)
cue('tick', 148.3, 1.0, gbh); cue('sign', 148.6, 1.3, gbh, text='the lookout'); sfx('tick_ding.mp3', 148.35, 0.45)
for t in (150.2, 150.9, 151.6): sfx('dig.mp3', t, 0.45)
SFX.sort(key=lambda c_: c_['time'])
os.makedirs(OUT, exist_ok=True)
json.dump(dict(cues=SFX), open(os.path.join(OUT, 'sfx_cues.json'), 'w'), indent=1)
