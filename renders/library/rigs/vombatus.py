# Common wombat (Vombatus ursinus) rig, built from scratch from photos (NOT the beaver/rodent body):
#   build('wombat'|'joey', name=None, **params) -> armature object (same bone names as rodent.py, so motion/ works)
# Tell-tale features (checked against refs/wombat_1.jpg): a low, broad barrel body that is wider than it is tall; very short,
# thick legs with broad front paws and long digging claws; a big, broad, flat-topped head carried low with almost no neck;
# a blunt square muzzle with a wide, bare, dark nose pad; small dark eyes set far apart; small rounded ears on top of the
# head; the back end is a flat, near-vertical rump (the cartilage shield) with only a tiny stub of tail; coarse grey-brown fur.
# Real size: head + body 0.8-1.2 m, about 0.35-0.40 m at the shoulder, 20-35 kg.
import bpy, math
from rigbase import make_rig, set_expression
from common import toon, outline, prim

PRESETS = {
    'wombat': dict(length=1.0, girth=1.0, head=1.0, legs=1.0, scale=1.34, eye=1.0,
                   palette=['#9b7f66', '#b39a82', '#4a3b2f', '#2a2320', '#8a705a']),
    # joey: a scaled-down copy with a bigger head (style reference: babies are scaled copies with bigger heads)
    'joey':   dict(length=0.9, girth=0.95, head=1.45, legs=0.8, scale=0.5, eye=1.35,
                   palette=['#a88b71', '#c1a78d', '#54443a', '#2a2320', '#94785f']),
}
VARIANTS = tuple(PRESETS)

def build(preset='wombat', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    L, G, HS, LG = p['length'], p['girth'], p['head'], p['legs']
    hz = 0.175 * (0.75 + 0.25 * LG)                  # body centre height: short legs
    def H(x, y, z):                                  # head points scale around the head root (0.22, 0, hz)
        return (0.22 * L + (x - 0.22) * HS, y * HS, hz + (z - hz) * HS)
    parts = [('ell', (-0.06 * L, 0, hz + 0.015), (0.235 * L, 0.142 * G, 0.12 * G)),        # barrel
             ('ell', (0.12 * L, 0, hz - 0.005), (0.13 * L, 0.122 * G, 0.106 * G)),                     # shoulders
             ('ell', (-0.20 * L, 0, hz + 0.008), (0.115 * L, 0.138 * G, 0.118 * G)),           # rump block
             ('sub', (-0.43 * L, 0, hz + 0.01), (0.115 * L, 0.32 * G, 0.32 * G)),              # flattens the back end: the near-vertical rump shield
             ('ell', H(0.225, 0, hz - 0.006), (0.075 * HS, 0.098 * HS, 0.088 * HS)),            # short thick neck
             ('ell', H(0.30, 0, hz + 0.004), (0.105 * HS, 0.108 * HS, 0.086 * HS)),            # broad flat head
             ('ell', H(0.36, 0, hz - 0.022), (0.052 * HS, 0.074 * HS, 0.056 * HS)),           # blunt square muzzle
             ('ell', H(0.402, 0, hz - 0.012), (0.016 * HS, 0.042 * HS, 0.028 * HS))]           # wide bare nose pad
    for s in (-1, 1):
        parts += [('ell', H(0.272, s * 0.066, hz + 0.076), (0.017 * HS, 0.010 * HS, 0.026 * HS)),   # small rounded ears
                  ('cap', (0.15 * L, s * 0.095 * G, hz - 0.05), (0.165 * L, s * 0.10 * G, 0.045), 0.043 * G),  # thick front legs
                  ('ell', (0.19 * L, s * 0.102 * G, 0.021), (0.044, 0.040, 0.018)),                 # broad front paws
                  ('ell', (-0.17 * L, s * 0.112 * G, hz - 0.03), (0.10 * L, 0.052 * G, 0.085 * G)),  # haunches
                  ('cap', (-0.16 * L, s * 0.118 * G, hz - 0.08), (-0.13 * L, s * 0.122 * G, 0.036), 0.039 * G),
                  ('ell', (-0.10 * L, s * 0.122 * G, 0.019), (0.056, 0.035, 0.016))]               # hind feet
    parts += [('ell', (-0.305 * L, 0, hz - 0.03), (0.012, 0.014, 0.012))]                           # a tiny stub of a tail
    nose_x = H(0.39, 0, 0)[0]; ear_x = H(0.272, 0, 0)[0]
    def zone(x, y, z, nz):
        if z < 0.034: return 2                                                                      # paws (dark ear backs read as black squares in bru3D shading)
        if x > H(0.34, 0, 0)[0] and z < hz - 0.035 * HS: return 1                                  # paler chin / lower muzzle
        if x < -0.26 * L and abs(y) < 0.13 * G and abs(z - hz) < 0.12: return 4                    # rump: a shade darker (the shield)
        return 0
    B = [('hips', (-0.24 * L, 0, hz + 0.01), (0.02 * L, 0, hz), None), ('chest', (0.02 * L, 0, hz), (0.20 * L, 0, hz), 'hips'),
         ('head', H(0.22, 0, hz + 0.0), H(0.42, 0, hz - 0.02), 'chest'), ('jaw', H(0.31, 0, hz - 0.05), H(0.385, 0, hz - 0.06), 'head'),
         ('tail', (-0.29 * L, 0, hz - 0.02), (-0.315 * L, 0, hz - 0.035), 'hips'), ('tail2', (-0.315 * L, 0, hz - 0.035), (-0.33 * L, 0, hz - 0.045), 'tail')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        yf, yh = 0.10 * s * G, 0.125 * s * G
        B += [('fu' + sd, (0.15 * L, yf, hz - 0.04), (0.162 * L, yf, 0.07 * LG), 'chest'), ('fl' + sd, (0.162 * L, yf, 0.07 * LG), (0.175 * L, yf, 0.03), 'fu' + sd),
              ('fh' + sd, (0.175 * L, yf, 0.03), (0.225 * L, yf, 0.014), 'fl' + sd),
              ('hu' + sd, (-0.17 * L, yh, hz - 0.03), (-0.14 * L, yh, 0.075 * LG), 'hips'), ('hl' + sd, (-0.14 * L, yh, 0.075 * LG), (-0.12 * L, yh, 0.03), 'hu' + sd),
              ('hf' + sd, (-0.12 * L, yh, 0.03), (-0.05 * L, yh, 0.012), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.175 * L, yf, 0.03), (-0.1, yf, 0.10)), ('H' + sd, 'hl' + sd, 2, (-0.12 * L, yh, 0.03), (0.2, yh, 0.10))]
    extra = []
    CL = toon('wombat_claw', '#e8dcc4')                 # pale horn claws: four long digging claws per front paw
    for s, sd in ((1, 'L'), (-1, 'R')):
        for k in range(4):
            yy = s * 0.10 * G + (k - 1.5) * 0.017
            c = prim('cone', name + '_claw', (0.238 * L, yy, 0.014), (0.0075, 0.0075, 0.026), CL, rot=(0, math.radians(100), 0), vertices=10, col=col)
            outline(c, 0.0012); extra.append((c, 'fh' + sd))
    NP = toon(name + '_nosepad', '#3b3634')        # the wide bare nose pad as a real modelled mesh (lessons-wombat: zone colours stair-step)
    nz_ = prim('uv_sphere', name + '_nose', H(0.41, 0, hz - 0.008), (0.026 * HS, 0.04 * HS, 0.027 * HS), NP, segments=32, ring_count=16, col=col)
    for f_ in nz_.data.polygons: f_.use_smooth = True
    outline(nz_, 0.0015); extra.append((nz_, 'head'))
    eye = H(0.335, 0.094, hz + 0.03); mouth = H(0.395, 0, hz - 0.054)
    ao = make_rig(name, parts, zone, p['palette'], B, Lg, dict(eye=eye, eye_r=0.0135 * HS * p.get('eye', 1.0), brows=p.get('brows', False), mouth=mouth,
                  lid_line='#2a2320', brow_gain=1.8, brow_thick=0.34), extra, col=col,
                  meta=dict(family='rodent', preset='wombat_' + preset, stride=0.24 * L * p['scale'], lift=0.028, swim_depth=hz * p['scale'], tail='thin'))
    ao.scale = (p['scale'],) * 3
    set_expression(ao, 'calm', weight=0.0)
    return ao
