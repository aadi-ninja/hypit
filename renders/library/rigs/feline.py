# Generic FELINE base rig (snow leopard, leopard, cougar, house cat), built for the mountain goat short.
#   build('snow_leopard'|'leopard'|'cougar', name=None, **params) -> armature object
# params: eye, brows, height, length, girth, head, snout, ear, tail_len, tail_r (thickness), spots ('rosette'|'none'),
#         palette [coat, cream underside, spots/dark, nose, tail tip], scale, iris
# A cat reads as a cat through: a round head with a short muzzle, small round ears, a low long body, big round paws,
# and (snow leopard) a very long, very thick tail. Rosettes are painted into the vertex-colour zones (3D Voronoi rings).
import bpy, math, json
from mathutils import Vector, Quaternion, noise
from common import toon, outline
from rigbase import make_rig, set_expression, tuft_mesh, whisker_mesh
PRESETS = {
    # snow leopard: smoky grey, cream underside, dark grey rosettes, pink-grey nose, a tail nearly as long as the body
    'snow_leopard': dict(height=0.92, length=0.86, girth=1.12, head=1.25, snout=0.62, ear=1.05, tail_len=1.05, tail_r=1.15, spots='rosette',
                         palette=['#b4b3b0', '#f2ece0', '#4c4e57', '#8a5d5a', '#33353d'], scale=1.0, iris='#b7cf8c', eye=1.7),
    # African leopard (Gate 3 r2, critic): heavier chest and shoulders, thick forelegs, broad head, dense small rosettes,
    # solid spots on face/legs/feet (no white socks), black ear backs with a white spot, a long spotted tail (no dark club)
    'leopard':      dict(height=0.98, length=0.92, girth=1.12, head=1.35, snout=0.9, ear=0.75, tail_len=0.95, tail_r=0.5, spots='leopard',
                         palette=['#d2b384', '#f4e8d0', '#1f160e', '#b97a6e', '#b7793c', '#e3cfa6'], scale=1.0, iris='#d1b23a', eye=1.35,
                         chest=1.3, fore=1.12, socks=False, taper=True, pose_add={'head': 6, 'neck': 4},
                         head_x=0.56, head_z=0.63, pads_whisk=True, ruff=False, rump=1.25, legs_detail=True, face_detail=True, smooth_tail=True, pale_flanks=True, legs_sculpt=True, face_sculpt=True, res=0.0045),   # r3: big head carried LOW at shoulder height on a short neck, compact deep-chested body
    'cougar':       dict(height=0.9, length=1.0, girth=0.95, head=0.9, snout=0.62, ear=0.85, tail_len=0.85, tail_r=0.65, spots='none',
                         palette=['#c39466', '#f1e3cd', '#6a4a33', '#c08c86', '#3d2c22'], scale=1.0, iris='#c8a23a', eye=1.1),
}
VARIANTS = tuple(PRESETS)

LIDS = {'scared': (0.12, 0.08, -0.5), 'determined': (1.5, 0.78, 0.7), 'happy': (1.45, 1.8, 0.0), 'sleepy': (1.95, 1.2, 0.0)}   # stronger than the base

def nose_mesh(name, c, HS, color, col=None, ns=1.0):
    """a small clean cat nose pad: a rounded inverted triangle facing forward (+x), top tipped back, own material (no smear)"""
    tri = [(0.0, -0.0115), (0.0175, 0.0075), (-0.0175, 0.0075)]; R = 0.004; pts = []   # counter-clockwise
    for i in range(3):                                           # rounded triangle: arcs around each corner
        p0, p1, p2 = [Vector(tri[(i + k) % 3]) for k in (-1, 0, 1)]
        d0 = (p1 - p0).normalized(); d1 = (p2 - p1).normalized()
        n0 = Vector((d0.y, -d0.x)); n1 = Vector((d1.y, -d1.x))
        a0, a1 = math.atan2(n0.y, n0.x), math.atan2(n1.y, n1.x)
        while a1 < a0: a1 += 2 * math.pi
        inner = p1 - (n0 + n1).normalized() * (R / math.cos((a1 - a0) / 2))
        for j in range(5): a = a0 + (a1 - a0) * j / 4; pts.append(inner + Vector((math.cos(a), math.sin(a))) * R)
    V = []; m = len(pts); tilt = math.radians(18)
    for depth, sc in ((-0.012, 0.85), (0.0045, 1.0)):
        for q in pts:
            y_, z_ = q.x * HS * sc * 1.3 * ns, q.y * HS * sc * 1.3 * ns; x_ = depth * HS - z_ * math.tan(tilt)   # top tipped back into the head
            V.append((c[0] + x_, c[1] + y_, c[2] + z_))
    F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(toon('catnose' + color, color))
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); outline(ob, 0.0018); return ob

def build(preset='snow_leopard', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    Hh, L, G, HS, SN, EA, TL, TR = p['height'], p['length'], p['girth'], p['head'], p['snout'], p['ear'], p['tail_len'], p['tail_r']
    z = lambda v: v * Hh
    def H(x, y, zz):
        return (p.get('head_x', 0.55) * L + (x - 0.55) * HS, y * HS, z(p.get('head_z', 0.74)) + (zz - 0.74) * HS)   # head_x/head_z: where the head is carried
    # ---- low, long body; heavy shoulders; round head carried low and level ----
    CH, FO, RU = p.get('chest', 1.0), p.get('fore', 1.0), p.get('rump', 1.0)
    parts = [('ell', (0.27 * L, 0, z(0.55) + 0.12 * (CH - 1) * 0.17 * G), (0.23 * L, 0.14 * G * CH * p.get('chest_w', 1.0), 0.17 * G * (1 + 0.5 * (CH - 1)))),             # chest / shoulders
             ('ell', (0.0, 0, z(0.56)), (0.28 * L, 0.125 * G * p.get('chest_w', 1.0) ** 0.5, 0.135 * G)),               # barrel
             ('ell', (-0.28 * L, 0, z(0.57) + 0.03 * (RU - 1)), (0.17 * L * RU, 0.125 * G * RU, 0.14 * G * RU)),          # haunches (rump: leopard r4, the back half lacked a hip)
             ('cap', (0.40 * L, 0, z(0.60)), H(0.53, 0, 0.73), 0.085 * G),               # thick short neck
             ('ell', H(0.58, 0, 0.75), (0.105 * HS, 0.095 * HS, 0.088 * HS)),            # round skull
             ('ell', H(0.665, 0, 0.715), (0.06 * HS * (0.6 + 0.4 * SN / 0.55), 0.062 * HS, 0.045 * HS)),   # short broad muzzle
             ('ell', H(0.67, 0, 0.69), (0.045 * HS, 0.04 * HS, 0.025 * HS)),             # chin
             ('ell', H(0.715 + 0.02 * (SN - 0.55), 0, 0.735), (0.016 * HS, 0.02 * HS, 0.014 * HS))]   # nose
    if p.get('face_sculpt'):                       # r9 (critic: round head, short muzzle): broad flat forehead, brow ridge, a longer straight muzzle
        parts += [('ell', H(0.575, 0, 0.785), (0.07 * HS, 0.06 * HS, 0.035 * HS)),                         # flat broad forehead
                  ('ell', H(0.675, 0, 0.742), (0.03 * HS, 0.026 * HS, 0.02 * HS)),                         # straight nose bridge to a longer muzzle
                  ('ell', H(0.61, 0, 0.672), (0.045 * HS, 0.04 * HS, 0.022 * HS))]                          # heavy jaw underneath
        for s in (-1, 1):
            parts += [('ell', H(0.63, s * 0.05, 0.802), (0.024 * HS, 0.026 * HS, 0.01 * HS)),             # brow ridge over each eye
                      ('ell', H(0.595, s * 0.078, 0.715), (0.035 * HS, 0.022 * HS, 0.03 * HS))]               # broad cheekbones
    for s in (-1, 1):
        y = 0.095 * s * G
        parts += [('ell', H(0.665, s * 0.04, 0.715), (0.04 * HS, 0.035 * HS, 0.035 * HS)),           # whisker pads
                  ('ell', H(0.6, s * 0.075, 0.815), (0.022 * HS, 0.03 * HS * EA, 0.03 * HS * EA)),    # small round ears
                  ('ell', H(0.64, s * 0.09, 0.73), (0.045 * HS, 0.025 * HS, 0.04 * HS)),             # cheek ruff
                  # front leg: heavy forearm, short wrist, BIG round paw (snowshoe)
                  ('cap', (0.30 * L, y, z(0.52)), (0.31 * L, y, z(0.26)), 0.058 * G * FO), ('cap', (0.31 * L, y, z(0.26)), (0.33 * L, y, 0.07), 0.04 * (1 + 0.6 * (FO - 1))),
                  ('ell', (0.36 * L, y, 0.035), (0.062, 0.048, 0.035)),
                  # hind leg: big haunch, hock, long foot
                  ('ell', (-0.27 * L, y, z(0.48)), (0.14 * L, 0.06 * G, 0.17 * Hh)), ('cap', (-0.22 * L, y, z(0.36)), (-0.36 * L, y, z(0.17)), 0.045 * (1 + 0.6 * (FO - 1))),
                  ('cap', (-0.36 * L, y, z(0.17)), (-0.33 * L, y, 0.06), 0.034 * (1 + 0.6 * (FO - 1))), ('ell', (-0.30 * L, y, 0.033), (0.06, 0.045, 0.033))]
    if p.get('legs_sculpt'):                       # r9 (critic: tube legs, silhouette unchanged): muscled upper limbs, a slim wrist and pastern,
        cut = []                                   # an angled shin with a sharp hock; replaces the plain tube caps
        for s in (-1, 1):
            y = 0.095 * s * G
            cut += [('cap', (0.31 * L, y, z(0.26)), (0.33 * L, y, 0.07), 0.04 * (1 + 0.6 * (FO - 1))),
                    ('cap', (-0.22 * L, y, z(0.36)), (-0.36 * L, y, z(0.17)), 0.045 * (1 + 0.6 * (FO - 1))),
                    ('cap', (-0.36 * L, y, z(0.17)), (-0.33 * L, y, 0.06), 0.034 * (1 + 0.6 * (FO - 1)))]
        parts = [q for q in parts if q not in cut]
        for s in (-1, 1):
            y = 0.095 * s * G
            parts += [('ell', (0.285 * L, y, z(0.42)), (0.085 * L, 0.06 * G, 0.15 * Hh)),            # triceps: a heavy bulge behind the upper arm
                      ('ell', (0.33 * L, y * 0.85, z(0.66)), (0.09 * L, 0.04 * G, 0.06 * Hh)),        # shoulder blade ridge above the back line
                      ('cap', (0.305 * L, y, z(0.30)), (0.318 * L, y, z(0.19)), 0.046 * FO),           # forearm muscle, thick at the top
                      ('ell', (0.205 * L, y, z(0.27)), (0.03, 0.026, 0.036)),                         # r10: the elbow point jutting out behind the leg
                      ('cap', (0.32 * L, y, z(0.17)), (0.325 * L, y, 0.085), 0.02),                    # slim wrist (r10: thinner, metaballs fatten it)
                      ('cap', (0.325 * L, y, 0.085), (0.345 * L, y, 0.045), 0.03),                     # short pastern into the big paw
                      ('ell', (-0.24 * L, y, z(0.40)), (0.1 * L, 0.055 * G, 0.1 * Hh)),               # stifle / thigh front: the knee juts forward
                      ('cap', (-0.22 * L, y, z(0.36)), (-0.38 * L, y, z(0.19)), 0.032),                # lean shin angled back
                      ('cap', (-0.38 * L, y, z(0.19)), (-0.33 * L, y, 0.055), 0.016),                  # thin metatarsal under a sharp hock
                      ('ell', (-0.405 * L, y, z(0.2)), (0.024, 0.018, 0.026))]                        # hock point (r10: sharper, further back)
    if p.get('legs_detail'):                       # r5 (aadi: legs too simple): elbow, hock heel, slimmer lower legs, four toes on every paw
        for s in (-1, 1):
            y = 0.095 * s * G
            parts += [('ell', (0.255 * L, y, z(0.40)), (0.045, 0.034, 0.05)),                      # elbow point behind the forearm (r8: bigger, set back)
                      ('ell', (0.322 * L, y, 0.105), (0.026, 0.03, 0.03)) if not p.get('legs_sculpt') else ('ell', (0.296 * L, y, 0.1), (0.016, 0.018, 0.018)),   # wrist (carpal) knob; sculpted legs: a small carpal pad behind the slim wrist
                      ('ell', (-0.385 * L, y, z(0.18)), (0.03, 0.026, 0.03))]                      # hock heel
            for (px, pz) in ((0.36 * L, 0.035), (-0.30 * L, 0.033)):
                for k in range(4):
                    ty = y + (k - 1.5) * 0.019
                    parts.append(('ell', (px + 0.042 - 0.008 * abs(k - 1.5), ty, 0.02), (0.017, 0.0105, 0.017)))   # toes, split by small gaps
    # ---- the tail: about as long as the body, thick all the way, hanging low then curling up at the tip ----
    T = [(-0.42 * L, 0, z(0.58)), (-0.62 * L, 0, z(0.40)), (-0.86 * L * TL, 0, z(0.22)), (-1.08 * L * TL, 0, z(0.20)), (-1.22 * L * TL, 0, z(0.32))]
    if p.get('smooth_tail'):                       # r6 (critic: tail read as two sticks with a hard elbow): a gentle J that hangs and lifts at the tip
        T = [(-0.42 * L, 0, z(0.58)), (-0.60 * L, 0, z(0.42)), (-0.80 * L * TL, 0, z(0.30)), (-1.02 * L * TL, 0, z(0.26)), (-1.20 * L * TL, 0, z(0.33))]
    if p.get('smooth_tail'):
        TP = [Vector(t_) for t_ in T]; TP = [TP[0] * 2 - TP[1]] + TP + [TP[-1] * 2 - TP[-2]]; CS = []
        for i_ in range(1, len(TP) - 2):
            for k_ in range(4):
                t = k_ / 4; p0, p1, p2, p3 = TP[i_ - 1], TP[i_], TP[i_ + 1], TP[i_ + 2]
                CS.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        CS.append(TP[-2])
        for j_ in range(len(CS) - 1):
            parts.append(('cap', tuple(CS[j_]), tuple(CS[j_ + 1]), (0.06 - 0.022 * j_ / (len(CS) - 2)) * TR))
    else:
        for (a, b), r in zip(zip(T[:-1], T[1:]), (0.06, 0.052, 0.045, 0.04) if p.get('taper') else (0.06, 0.058, 0.058, 0.062)):
            parts.append(('cap', a, b, r * TR))
    NP = H(0.715 + 0.02 * (SN - 0.55), 0, 0.735)
    def zone(x, yy, zz, nz):
        if x < -1.12 * L * TL and p['spots'] != 'leopard': return 4                                     # tail tip
        if nz < -0.3 and x > (-0.48 if p.get('socks', True) else -0.36) * L and (p.get('socks', True) or (zz > z(0.3) and abs(yy) < 0.08 * G)): return 1   # cream underside (leopard r3: belly only, no bands at elbows/knees)
        if p.get('face_detail') and H(0.63, 0, 0)[0] < x and abs(yy) < 0.055 * HS and abs(zz - H(0, 0, 0.698 + 0.25 * (abs(yy) / HS) ** 1.5)[2]) < (0.003 if p.get('v2') else 0.0075 if p.get('face_sculpt') else 0.0045) * HS and abs(yy) < (0.042 if p.get('face_sculpt') else 1.0) * HS: return 2   # r10: shorter than v014 (read as a grin); r11: wide enough to survive the finer mesh   # r5: dark mouth line curving up into the cheeks
        if p.get('face_detail') and H(0.655, 0, 0)[0] < x < H(0.70, 0, 0)[0] and 0.025 * HS < abs(yy) < 0.06 * HS and H(0, 0, 0.705)[2] < zz < H(0, 0, 0.735)[2]:
            if any((Vector((x, abs(yy), zz)) - Vector(H(0.665 + 0.012 * i_, 0.035 + 0.008 * j_, 0.712 + 0.008 * j_))).length < 0.0042 * HS for i_ in range(3) for j_ in range(3)): return 2   # r8: whisker-pad dot rows
        if p.get('face_sculpt') and not p.get('v2'):   # r9: the dark tear line from the inner eye corner down the side of the muzzle
            a_, b_ = Vector(H(0.665, 0.035, 0.755)), Vector(H(0.685, 0.05, 0.712)); q_ = Vector((x, abs(yy), zz)); ab = b_ - a_
            t_ = max(0.0, min(1.0, (q_ - a_).dot(ab) / ab.length_squared))
            if (q_ - (a_ + ab * t_)).length < 0.0065 * HS: return 2
        if x > H(0.64, 0, 0)[0] and zz < H(0, 0, 0.715 - (0.5 * abs(yy) / HS if p.get('face_detail') else 0.0))[2]: return 1   # chin and lower muzzle (r5: curved edge, was a straight band)
        if p.get('legs_detail') and zz < 0.042:      # r6: dark toe lines between the four toes
            for px in (0.36 * L, -0.30 * L):
                if px + 0.02 < x < px + 0.07:
                    for sd in (-1, 1):
                        if any(abs(yy - (0.095 * sd * G + g_ * 0.019)) < 0.0024 for g_ in (-1, 0, 1)): return 2
        if zz < (0.07 if p.get('socks', True) else 0.012): return 1                                       # paw pads / toes (leopard: only the soles)
        if p['spots'] == 'leopard':                                                                      # African leopard: OPEN rosettes (no centre dot, that is a jaguar), solid spots on face and legs
            face = x > H(0.62, 0, 0)[0]; legs = zz < z(0.42) and x > -0.6 * L
            ear = zz > H(0, 0, 0.79)[2] and abs(yy) > 0.045 * HS and H(0.54, 0, 0)[0] < x < H(0.61, 0, 0)[0]   # back of the ear (r3: bounded in front too, a low head striped the back)
            if ear and p.get('v2d'):               # v2d (laptop vs aadi photo): no disc with a dark rim; black back, pale inside, tawny rim
                ear = (Vector((x, abs(yy), zz)) - Vector(H(0.57, 0.07, 0.815))).length < 0.034 * HS
                if ear and x < H(0.566, 0, 0)[0]: return 2
                if ear and zz > H(0, 0, 0.805)[2] and abs(abs(yy) - 0.07 * HS) < 0.012 * HS: return 1
                ear = False
            if ear: return 1 if (zz < H(0, 0, 0.83)[2] and abs(abs(yy) - 0.075 * HS) < (0.006 if p.get('face_sculpt') else 0.012) * HS) else 2   # r10: smaller white spot (read as a square block)      # black, with the white spot
            k = p.get('rosette_k', 11.0) if not (face or legs) else ((20.0 if p.get('face_sculpt') else 26.0) if face else 18.0)   # r3 (aadi): body rosettes big enough to read as hollow rings, not dots
            d, fp = noise.voronoi(Vector((x * k, yy * k, zz * k)), distance_metric='DISTANCE', exponent=2.5)
            if SC:                                 # look B (aadi 2026-12-03, PETOPIA ref): spots are painted per pixel by the shader (look_b.coat),
                low = p.get('pale_flanks') and nz < 0.15 and zz < z(0.5) + 0.035 * math.sin(x * 9.0) + 0.02 * math.sin(x * 23.0 + 1.3) - 0.06 * (x / L) ** 2
                if p.get('v2') and x < -1.1 * L * TL: REG[-1] = (0, 0, 0, 0); return 2               # v2: dark tail tip
                if p.get('v2') and not p.get('v2d') and x > H(0.6, 0, 0)[0] and (Vector((x, abs(yy), zz)) - Vector(eye) - Vector((0, 0, -0.006 * HS))).length < 0.027 * HS: return 1   # pale fur round the eyes
                head = x > H(0.50, 0, 0)[0] and zz > z(0.55)      # aadi 2026-12-03 (photo): a paler face, dense small solid spots over crown, cheeks and neck,
                if head: REG[-1] = (0, 0, 0 if (x > H(0.675, 0, 0)[0] and abs(yy) < 0.03 * HS) else 1, 0); return 0   # a plain nose bridge (v2 turnaround: a paler head read as a separate piece)
                if legs: REG[-1] = (0, 1, 0, 0); return 0
                if x < -0.6 * L: REG[-1] = (0, 0, 0, 1); return 0
                REG[-1] = (1, 0, 0, 0); return 5 if low else 0
            if face: return 2 if (d[0] < (0.22 if p.get('face_sculpt') else 0.27) and zz > H(0, 0, (0.74 if p.get('face_sculpt') else 0.71))[2]) else 0   # r9: fewer, crisper spots, kept off the muzzle                           # solid spots, forehead + cheeks (r2: too small to see)
            if legs: return 2 if d[0] < p.get('leg_spot', 0.3) else 0                                                         # solid spots down to the toes
            if x < -0.6 * L:                                                                               # tail: smaller rosettes, rings near the tip
                d2, _ = noise.voronoi(Vector((x * 18, yy * 18, zz * 18)), distance_metric='DISTANCE', exponent=2.5)
                return 2 if (0.2 < d2[0] < 0.38 or (x < -1.1 * L * TL and (d2[1] - d2[0]) < 0.2)) else 0
            # body: a broken black ring (3-4 open gaps) around a darker tawny centre, no centre dot (that is a jaguar)
            c = Vector(fp[0]); v = Vector((x * k, yy * k, zz * k)) - c
            ang = math.atan2(v.z, v.x + 0.5 * v.y); seed = (c.x * 12.9898 + c.y * 78.233 + c.z * 37.719) % 6.283
            gap = math.cos(3.5 * ang + seed) > 0.72
            low = p.get('pale_flanks') and nz < 0.15 and zz < z(0.5) + 0.035 * math.sin(x * 9.0) + 0.02 * math.sin(x * 23.0 + 1.3) - 0.06 * (x / L) ** 2   # r9: a wavy, curved edge (was a straight belt)                                     # r8: paler lower flanks, like the photos
            if d[0] < 0.2: return 5 if low else 4                                                          # rosette centre: darker gold
            return 2 if (d[0] < 0.42 and (d[1] - d[0]) > 0.04 and not gap) else (5 if low else 0)
        if p['spots'] == 'rosette':
            face = x > H(0.62, 0, 0)[0]
            k = 9.0 if not face else 26.0                                                                # small dots on the face, big rosettes on the body
            d, _ = noise.voronoi(Vector((x * k, yy * k, zz * k)), distance_metric='DISTANCE', exponent=2.5)
            if face: return 2 if (d[0] < 0.13 and zz > H(0, 0, 0.78)[2]) else 0                          # a few dots on the forehead only
            if x < -0.6 * L: return 2 if (d[1] - d[0]) < 0.16 else 0                                    # tail: broken bands
            return 2 if (0.24 < d[0] < 0.36) or d[0] < 0.07 else 0                                       # ring + centre dot = rosette
        return 0
    B = [('hips', (-0.28 * L, 0, z(0.57)), (0.02 * L, 0, z(0.56)), None), ('chest', (0.02 * L, 0, z(0.56)), (0.40 * L, 0, z(0.60)), 'hips'),
         ('neck', (0.40 * L, 0, z(0.60)), H(0.55, 0, 0.74), 'chest'), ('head', H(0.55, 0, 0.74), H(0.75, 0, 0.73), 'neck'),
         ('jaw', H(0.60, 0, 0.69), H(0.70, 0, 0.69), 'head'),
         ('tail1', T[0], T[1], 'hips'), ('tail2', T[1], T[2], 'tail1'), ('tail3', T[2], T[3], 'tail2'), ('tail4', T[3], T[4], 'tail3')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = 0.095 * s * G
        B += [('fu' + sd, (0.30 * L, y, z(0.52)), (0.31 * L, y, z(0.26)), 'chest'), ('fl' + sd, (0.31 * L, y, z(0.26)), (0.33 * L, y, 0.07), 'fu' + sd),
              ('fp' + sd, (0.33 * L, y, 0.07), (0.41 * L, y, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.27 * L, y, z(0.55)), (-0.22 * L, y, z(0.36)), 'hips'), ('hl' + sd, (-0.22 * L, y, z(0.36)), (-0.36 * L, y, z(0.17)), 'hu' + sd),
              ('hm' + sd, (-0.36 * L, y, z(0.17)), (-0.33 * L, y, 0.06), 'hl' + sd), ('hp' + sd, (-0.33 * L, y, 0.06), (-0.25 * L, y, 0.02), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.33 * L, y, 0.07), (0.0, y, z(0.26))), ('H' + sd, 'hl' + sd, 2, (-0.36 * L, y, z(0.17)), (0.3, y, z(0.36)))]
    eye = H(0.652, 0.045, 0.765) if p.get('v2') else H(0.655, 0.05, 0.765); mouth = H(0.68, 0, 0.69)   # v2: set deeper under the brow
    # the nose pad is its own small mesh (vertex-colour painting smeared rose into the muzzle)
    nose = nose_mesh(name + '_nose', (NP[0] + 0.019 * HS, 0.0, NP[2] + 0.004 * HS), HS, p.get('nose_color', '#93525e'), col=col, ns=p.get('nose_scale', 1.0))
    # fur detail: whiskers, cheek ruff tufts, fluffy tufts along the big tail
    wy, wx = (0.06, 0.695) if p.get('pads_whisk') else (0.045, 0.69)   # leopard (r3): roots on the whisker pads, out of the muzzle
    furx = [(whisker_mesh(name + '_whisk', H(wx, s_ * wy, 0.712), s_, 0.11 * HS, col=col, back=0.12 if p.get('pads_whisk') else 0.45), 'head') for s_ in (-1, 1)] if not p.get('v2') else \
           [(whisker_mesh(name + '_whisk', H(wx - 0.008 * k_, s_ * wy, 0.716 - 0.006 * k_), s_, 0.17 * HS, color='#f4f1e8', col=col, back=-0.05), 'head') for s_ in (-1, 1) for k_ in (0, 1)]   # v2 (aadi photo): many long WHITE whiskers
    if p.get('ruff', True): furx += [(tuft_mesh(name + '_ruff', H(0.63, s_ * 0.1, 0.71), (-0.4, s_ * 0.8, -0.5), 0.045 * HS, 0.014 * HS, p['palette'][1], n=4, spread=0.7, col=col, seed=7 + s_), 'head') for s_ in (-1, 1)]
    for k, (bn, pt) in enumerate((('tail2', T[1]), ('tail3', T[2]), ('tail4', T[3]))):
        furx += [(tuft_mesh(name + '_tailfluff', pt, (0, s_, 0.3), 0.045 * TR, 0.02 * TR, p['palette'][0], n=3, spread=0.8, col=col, seed=20 + k * 2 + s_), bn) for s_ in (-1, 1)]
    # ears flatten back and out when scared (a body shape key, switched by set_expression with the lids and brows)
    SK, SA = H(0.58, 0, 0.75), Vector((0.105, 0.095, 0.088)) * HS
    def ears_back(v):
        q = math.sqrt(sum(((v[i] - SK[i]) / SA[i]) ** 2 for i in range(3)))
        if v.z < H(0, 0, 0.78)[2] or abs(v.y) < 0.03 * HS or q <= 1.0: return v
        sd = 1 if v.y > 0 else -1; piv = Vector(H(0.585, sd * 0.066, 0.80))
        if (v - Vector(H(0.6, sd * 0.075, 0.815))).length > 0.04 * HS: return v   # r3: only the ear itself (0.07 dragged skull verts into a horn on the bigger head)
        w = min(1.0, (q - 1.0) / 0.10); w = w * w * (3 - 2 * w)
        R = Vector((0, 0, 1)).rotation_difference(Vector((-0.75, sd * 0.55, 0.38)).normalized())
        return piv + Quaternion().slerp(R, w) @ ((v - piv) * (1 - 0.1 * w))
    SC = bool(p.get('shader_coat')); REG = []
    def zone_w(x, yy, zz, nz):
        REG.append((0, 0, 0, 0)); return zone(x, yy, zz, nz)
    if p.get('v2'):                                # leopard v2 head (aadi photo): a broad wedge, not a round plush ball. Flat low cranium,
        hx0 = H(0.53, 0, 0)[0]                     # brow ridges, long straight nose bridge, boxy muzzle with whisker pads, broad cheekbones,
        parts = [q for q in parts if not (q[0] == 'ell' and q[1][0] > hx0)]   # strong jaw, small round ears set low and wide
        E_ = lambda c, ax: ('ell', H(*c), tuple(a_ * HS for a_ in ax))
        parts += [E_((0.585, 0, 0.765), (0.075, 0.068, 0.048)),            # cranium: low and flat
                  E_((0.625, 0, 0.774), (0.05, 0.052, 0.028)),             # forehead plane
                  ('cap', H(0.64, 0, 0.772), H(0.712, 0, 0.748), 0.021 * HS),   # straight nose bridge
                  E_((0.69, 0, 0.722), (0.045, 0.043, 0.034)),             # boxy muzzle
                  E_((0.727, 0, 0.741), (0.012, 0.018, 0.012)),            # nose leather
                  E_((0.672, 0, 0.69), (0.05, 0.034, 0.02))]               # lower jaw / chin
        for s_ in (-1, 1):
            parts += [E_((0.642, s_ * 0.04, 0.786), (0.024, 0.02, 0.011)),   # brow ridge over each eye
                      E_((0.705, s_ * 0.022, 0.714), (0.023, 0.021, 0.02)),  # whisker pad
                      E_((0.62, s_ * 0.068, 0.738), (0.045, 0.03, 0.034)),   # cheekbone: the broad wedge face
                      E_((0.615, s_ * 0.048, 0.70), (0.04, 0.022, 0.032)),   # jaw angle
                      E_((0.575, s_ * 0.074, 0.797), (0.02, 0.011, 0.02))]  # small round ear, low and wide
        if p.get('v2d'):                           # v2d (laptop vs aadi photo): rounded-triangle ears facing forward on the sides of the skull
            parts = [q for q in parts if not (q[0] == 'ell' and abs(q[1][0] - H(0.575, 0, 0)[0]) < 1e-6 and abs(abs(q[1][1]) - 0.074 * HS) < 1e-6)]
            for s_ in (-1, 1):                     # (not discs), and a muzzle that melts into the cheeks (not a mask stuck on)
                parts += [E_((0.572, s_ * 0.066, 0.812), (0.010, 0.027, 0.025)) + (0.012,),
                          ('cap', H(0.571, s_ * 0.068, 0.816), H(0.568, s_ * 0.075, 0.834), 0.012 * HS),
                          E_((0.668, s_ * 0.042, 0.728), (0.04, 0.03, 0.03)) + (0.02,),
                          E_((0.645, s_ * 0.056, 0.716), (0.035, 0.028, 0.03)) + (0.02,)]
    if p.get('sdf'):                               # leopard v2: crisp SDF sculpt of the same parts (metaballs blended into a plush blob)
        import sdfmesh; v_, f_ = sdfmesh.mesh(parts, p.get('sdf_step', 0.004), p.get('sdf_k', 0.35)); parts = ('mesh', v_, f_)
    ao = make_rig(name, parts, zone_w, p['palette'], B, Lg,
                  dict(eye=eye, eye_r=0.016 * HS * p.get('eye', 1.0), brows=p.get('brows', True), hl=p.get('hl', 0.36), mouth=mouth, iris=p.get('iris'), pupil='round', look=p.get('look', 0.55),
                       lid_shapes=dict(LIDS, calm=(0.95, 0.55, 0.15)) if p.get('v2') else LIDS, lid_line=p.get('lid_line', '#2a2b31'), lid_rings=p.get('lid_rings', 5), brow_gain=1.2, brow_thick=0.3,   # v2: almond eyes (lids cover more)
                       brow_shapes={'scared': (1.3, 0.5, 0.35)}),
                  [(nose, 'head')] + furx, col=col, res=p.get('res', 0.0055), body_keys={'scared': ears_back},
                  meta=dict(family='feline', preset=preset, pose_add=p.get('pose_add', {}), stride=0.70 * Hh * L * p['scale'], lift=0.055 * Hh, swim_depth=z(0.5) * p['scale'], tail='long'))
    ao.scale = (p['scale'],) * 3
    body = next((o for o in ao.children_recursive if o.name.startswith(name + '_body') and o.type == 'MESH'), None)
    if body is not None:                           # rest-position coords: painted patterns stick to the skin instead of swimming as the rig moves
        me = body.data; a_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
        a_.data.foreach_set('vector', [c for v in me.vertices for c in v.co])
        if SC and len(REG) == len(me.vertices):
            c_ = me.color_attributes.new('coat', 'FLOAT_COLOR', 'POINT')   # spot regions: R body rosettes, G leg spots, B face spots, A tail rings
            c_.data.foreach_set('color', [c for r in REG for c in r])
            ao['coat'] = json.dumps(dict(k=p.get('rosette_k', 11.0), leg=p.get('leg_spot', 0.3), face_k=p.get('face_k', 48.0), face=p.get('face_spot', 0.27), dark=p['palette'][2], centre=p['palette'][4]))
    return ao
