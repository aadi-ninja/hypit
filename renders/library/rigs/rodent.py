# Generic RODENT base rig (beaver / otter / squirrel / rat / hamster proportions), from the beaver v3 sculpt + rig.
#   build('beaver'|'otter'|'squirrel', name=None, **params) -> armature object (rig['rigmeta'] holds legs/ik/mouth for motion/)
# params: eye (eye size, default 1), brows (True), length (body scale x), girth (body scale y/z), legs (leg length scale), head, snout, ear, tail ('flat'|'bushy'|'thin'),
#         tail_len, palette [fur, belly, dark (paws/ears), nose, tail], scale (overall)
import bpy, math
from rigbase import make_rig, set_expression, EXPRESSIONS
from common import toon, outline, prim
PRESETS = {
    'beaver':   dict(length=1.0, girth=1.0, legs=1.0, head=1.0, snout=1.0, ear=1.0, tail='flat', tail_len=1.0,
                     palette=['#9a5a2e', '#c98e5c', '#4a2c1c', '#2a1a14', '#3e3433'], scale=0.9, teeth=True),
    'otter':    dict(length=1.35, girth=0.72, legs=0.85, head=0.88, snout=0.85, ear=0.6, tail='thin', tail_len=1.4,
                     palette=['#6b4a33', '#d9c3a0', '#3a281c', '#1e1612', '#6b4a33'], scale=0.9, teeth=False),
    'squirrel': dict(length=0.75, girth=0.68, legs=1.15, head=0.95, snout=0.8, ear=1.9, tail='bushy', tail_len=1.3,
                     palette=['#c8642e', '#f2dcc0', '#7a3a1a', '#2a1a14', '#d27a40'], scale=0.75, teeth=True),
}
VARIANTS = tuple(PRESETS)

def build(preset='beaver', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    L, G, LG, HS, SN, EA = p['length'], p['girth'], p['legs'], p['head'], p['snout'], p['ear']
    hz = 0.19 * (0.6 + 0.4 * LG)                   # body centre height follows leg length
    def H(x, y, z):                                 # head points scale around the neck
        nx = 0.20 * L; return (nx + (x - 0.20) * HS, y * HS, hz + (z - 0.19) * HS)
    parts = [('ell', (-0.12 * L, 0, hz + 0.01), (0.23 * L, 0.17 * G, 0.17 * G)),
             ('ell', (0.07 * L, 0, hz - 0.01), (0.18 * L, 0.135 * G, 0.135 * G)),
             ('ell', (0.20 * L, 0, hz), (0.10, 0.105 * G, 0.10 * G)),
             ('ell', H(0.31, 0, 0.215), (0.105 * HS, 0.088 * HS, 0.085 * HS)),
             ('ell', H(0.31 + 0.09 * SN, 0, 0.19), (0.07 * HS * SN, 0.068 * HS, 0.058 * HS)),
             ('ell', H(0.36 + 0.09 * SN, 0, 0.205), (0.025 * HS, 0.033 * HS, 0.022 * HS))]
    for s in (-1, 1):
        parts += [('ell', H(0.275, s * 0.078, 0.285 + 0.01 * (EA - 1)), (0.022 * HS * EA ** 0.5, 0.012 * HS, 0.022 * HS * EA)),
                  ('cap', (0.15 * L, s * 0.085 * G, hz - 0.04), (0.20 * L, s * 0.095 * G, 0.05 * LG), 0.03 * G),
                  ('ell', (0.225 * L, s * 0.095 * G, 0.025), (0.038, 0.028, 0.018)),
                  ('ell', (-0.14 * L, s * 0.125 * G, hz - 0.05), (0.11 * L, 0.065 * G, 0.10 * G)),
                  ('cap', (-0.10 * L, s * 0.14 * G, hz - 0.1), (-0.06 * L, s * 0.15 * G, 0.03), 0.035 * G),
                  ('ell', (0.0 * L, s * 0.15 * G, 0.014), (0.10 * (0.7 if p['tail'] != 'flat' else 1.0), 0.05, 0.014))]
    if p.get('body') == 'prairie':
        # black-tailed prairie dog: NOT the beaver template. Even sausage body (no hump), narrow chest so it reads as a pear when it
        # sits up, round flat-topped head with a short blunt muzzle, tiny flush ears, thin arms, small hind feet (no webbed paddles)
        parts = [('ell', (-0.07 * L, 0, hz), (0.19 * L, 0.125 * G, 0.12 * G)),
                 ('ell', (0.07 * L, 0, hz + 0.005), (0.13 * L, 0.098 * G, 0.098 * G)),
                 ('ell', (0.17 * L, 0, hz + 0.012), (0.07, 0.082 * G, 0.082 * G)),
                 ('ell', H(0.30, 0, 0.222), (0.094 * HS, 0.09 * HS, 0.08 * HS)),
                 ('ell', H(0.36 + 0.03 * SN, 0, 0.198), (0.05 * HS * SN, 0.056 * HS, 0.046 * HS)),
                 ('ell', H(0.40 + 0.05 * SN, 0, 0.205), (0.014 * HS, 0.02 * HS, 0.013 * HS))]
        for s_ in (-1, 1):
            parts += [('ell', H(0.36, s_ * 0.045, 0.188), (0.042 * HS, 0.04 * HS, 0.04 * HS)),                          # cheeks
                      ('ell', H(0.262, s_ * 0.074, 0.268), (0.014 * HS * EA ** 0.5, 0.008 * HS, 0.013 * HS * EA)),          # tiny flush ears
                      ('cap', (0.14 * L, s_ * 0.07 * G, hz - 0.03), (0.17 * L, s_ * 0.08 * G, 0.04 * LG), 0.022 * G),           # thin arms
                      ('ell', (0.19 * L, s_ * 0.08 * G, 0.02), (0.026, 0.02, 0.013)),                                     # little hands
                      ('ell', (-0.12 * L, s_ * 0.105 * G, hz - 0.05), (0.08 * L, 0.05 * G, 0.075 * G)),                    # haunches
                      ('cap', (-0.10 * L, s_ * 0.12 * G, hz - 0.09), (-0.07 * L, s_ * 0.125 * G, 0.03), 0.026 * G),
                      ('ell', (-0.03 * L, s_ * 0.125 * G, 0.012), (0.05, 0.026, 0.012))]                                  # small hind feet
    tl = p['tail_len']; tx0 = -0.30 * L
    if p.get('body') == 'prairie': tx0 = -0.24 * L
    if p['tail'] == 'flat':
        parts += [('cap', (tx0, 0, hz - 0.04), (tx0 - 0.07, 0, hz - 0.10), 0.05 * G), ('ell', (tx0 - 0.2 * tl, 0, 0.055), (0.17 * tl, 0.085, 0.022))]
    elif p.get('gs_tail'):     # ground squirrel: long bushy tail carried back and a little up (not curled over the back)
        parts += [('cap', (tx0 + 0.02, 0, hz - 0.02), (tx0 - 0.12 * tl, 0, hz + 0.05 * tl), 0.04 * G),       # big round bushy tail, carried up and back
                  ('cap', (tx0 - 0.12 * tl, 0, hz + 0.06 * tl), (tx0 - 0.30 * tl, 0, hz + 0.16 * tl), 0.085),
                  ('cap', (tx0 - 0.28 * tl, 0, hz + 0.15 * tl), (tx0 - 0.38 * tl, 0, hz + 0.21 * tl), 0.065)]
    elif p.get('body') == 'prairie':
        parts += [('cap', (tx0, 0, hz - 0.04), (tx0 - 0.16 * tl, 0, hz - 0.08), 0.03 * G), ('ell', (tx0 - 0.2 * tl, 0, hz - 0.09), (0.045 * tl, 0.026, 0.02))]
    elif p['tail'] == 'thin':
        parts += [('cap', (tx0, 0, hz - 0.03), (tx0 - 0.25 * tl, 0, 0.05), 0.045 * G), ('cap', (tx0 - 0.25 * tl, 0, 0.05), (tx0 - 0.45 * tl, 0, 0.03), 0.022)]
    else:   # bushy, curled up over the back
        parts += [('cap', (tx0, 0, hz), (tx0 - 0.10, 0, hz + 0.18 * tl), 0.07), ('cap', (tx0 - 0.10, 0, hz + 0.18 * tl), (tx0 - 0.02, 0, hz + 0.36 * tl), 0.09),
                  ('ell', (tx0 + 0.02, 0, hz + 0.40 * tl), (0.08, 0.07, 0.07))]
    nose_x = H(0.36 + 0.09 * SN, 0, 0.2)[0]; ear_x = H(0.275, 0, 0)[0]
    EYEC = H(0.355, 0.066, 0.248); ER = 0.017 * HS * p.get('eye', 1.0)
    def zone(x, y, z, nz):
        if p.get('body') == 'prairie':
            if x > nose_x - 0.006 and z > hz and abs(y) < 0.03: return 3
            if math.dist((x, abs(y), z), EYEC) < ER * 1.6 and x > 0.2 * L: return 1                  # pale eye ring
            if p.get('gs_tail'):
                if x < tx0 - 0.06 * tl:                                                                     # grizzled tail: brown with pale hair tips
                    h_ = math.sin(x * 233.1 + y * 157.7 + z * 291.3) * 43758.5453; h_ -= math.floor(h_)
                    if p.get('clean'): return 4                                                   # v5d (aadi: no white spots): plain tail
                    return 1 if h_ > 0.75 else 4
            elif x < tx0 - 0.15 * tl: return 4                                                        # black tail tip
            if z < 0.03 and abs(x - 0.19 * L) < 0.03: return 2                                         # dark claws on the hands
            if (x > nose_x - 0.06 * SN and z < H(0, 0, 0.205)[2]) or (nz < -0.35 and x > -0.2 * L): return 1   # muzzle, chin, belly
            if p.get('lined13') and -0.26 * L < x < 0.24 * L and z > hz - 0.07 * G:                  # v5d (aadi photo 12 Dec): thirteen-lined back:
                ang = math.atan2(y, z - hz)                                                              # dark + cream stripes nose->tail, rows of
                if abs(ang) < 1.25:                                                                      # cream square spots inside the dark stripes
                    k = int((ang + 1.25) / (2.5 / 13))
                    if k % 2 == 1: return 1                                                              # cream line
                    if (k // 2) % 2 == 0 and ((x / (0.045 * L)) % 1.0) < 0.42: return 1                 # spot row in this dark stripe
                    return 2
            if p.get('gs_tail') and not p.get('lined13') and 0.0 * L < x < 0.24 * L:                    # California ground squirrel (v5c, aadi photo): silvery shawl
                h2 = math.sin(x * 173.1 + y * 263.7 + z * 89.3) * 43758.5453; h2 -= math.floor(h2)
                tri = 0.05 * G * (1.0 - max(0.0, x / (0.24 * L)))                                        # dark mantle: a wedge down the middle of the shoulders
                if p.get('clean'): h2 = 1.0                                                              # v5d: solid shawl + mantle, no speckle
                if nz > 0.35 and abs(y) < tri: return 2 if h2 > 0.2 else 0
                if abs(y) > 0.045 * G and -0.35 < nz < 0.85: return 1 if h2 > 0.18 else 0                # pale shawl over each shoulder + neck side
            if p.get('fleck') and nz > -0.1 and x < 0.2 * L:                                          # ground squirrel: pale flecks on the back
                h_ = math.sin(x * 197.3 + y * 311.7 + z * 101.9) * 43758.5453; h_ -= math.floor(h_)
                if h_ > 1 - p['fleck']: return 1
            return 0
        if x > nose_x - 0.006 and z > hz and abs(y) < 0.03: return 3
        if z < 0.045 or (abs(x - ear_x) < 0.03 and z > H(0, 0, 0.255)[2] and abs(y) > 0.05 * HS): return 2
        if (x > nose_x - 0.09 * SN and z < H(0, 0, 0.215)[2]) or (0.03 < x < 0.3 * L and nz < -0.55): return 1
        if p['tail'] != 'flat' and x < tx0 - 0.05: return 4
        return 0
    B = [('hips', (-0.22 * L, 0, hz + 0.01), (0.02 * L, 0, hz), None), ('chest', (0.02 * L, 0, hz), (0.20 * L, 0, hz), 'hips'),
         ('head', H(0.22, 0, 0.20), H(0.46, 0, 0.19), 'chest'), ('jaw', H(0.30, 0, 0.16), H(0.40 + 0.09 * (SN - 1), 0, 0.14), 'head'),
         ('tail', (tx0, 0, hz - 0.05), (tx0 - 0.2 * tl, 0, 0.06 if p['tail'] != 'bushy' else hz + 0.2), 'hips'),
         ('tail2', (tx0 - 0.2 * tl, 0, 0.06 if p['tail'] != 'bushy' else hz + 0.2), (tx0 - 0.36 * tl, 0, 0.05 if p['tail'] != 'bushy' else hz + 0.36), 'tail')]
    if p.get('gs_tail'):
        B[-2] = ('tail', (tx0 + 0.02, 0, hz - 0.02), (tx0 - 0.2 * tl, 0, hz + 0.09 * tl), 'hips'); B[-1] = ('tail2', (tx0 - 0.2 * tl, 0, hz + 0.09 * tl), (tx0 - 0.43 * tl, 0, hz + 0.22 * tl), 'tail')
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        yf, yh = 0.09 * s * G, 0.14 * s * G
        B += [('fu' + sd, (0.15 * L, yf, hz - 0.04), (0.18 * L, yf, 0.08 * LG), 'chest'), ('fl' + sd, (0.18 * L, yf, 0.08 * LG), (0.20 * L, yf, 0.035), 'fu' + sd),
              ('fh' + sd, (0.20 * L, yf, 0.035), (0.25 * L, yf, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.14 * L, yh, hz - 0.03), (-0.09 * L, yh, 0.085 * LG), 'hips'), ('hl' + sd, (-0.09 * L, yh, 0.085 * LG), (-0.06 * L, yh, 0.03), 'hu' + sd),
              ('hf' + sd, (-0.06 * L, yh, 0.03), (0.08 * L, yh, 0.012), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.20 * L, yf, 0.035), (-0.1, yf, 0.10)), ('H' + sd, 'hl' + sd, 2, (-0.06 * L, yh, 0.03), (0.2, yh, 0.10))]
    extra = []
    if p.get('teeth'):
        T = toon('tooth', '#f0922c')
        for s in (-1, 1):
            tt = prim('cube', name + '_tooth', H(0.40 + 0.09 * (SN - 1) + 0.04, s * 0.0085, 0.137), (0.006 * HS, 0.0078 * HS, 0.016 * HS), T, rot=(0, math.radians(-12), 0)); outline(tt, 0.0018)
            extra.append((tt, 'head'))
    eye = H(0.355, 0.066, 0.248); mouth = H(0.40 + 0.09 * (SN - 1) + 0.055, 0, 0.14)
    ao = make_rig(name, parts, zone, p['palette'], B, Lg, dict(eye=eye, eye_r=0.017 * HS * p.get('eye', 1.0), brows=p.get('brows', True), mouth=mouth), extra, col=col,
                  meta=dict(family='rodent', preset=preset, stride=0.22 * L * p['scale'], lift=0.03, swim_depth=hz * p['scale'], tail=p['tail']))
    ao.scale = (p['scale'],) * 3
    set_expression(ao, 'calm', weight=0.0)
    return ao
