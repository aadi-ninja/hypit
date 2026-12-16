# European rabbit (Oryctolagus cuniculus) rig, built from scratch from photos + aadi's refs (rabbit-fox/refs/aadi_refs 01/02/13/14/17):
#   build('mother'|'kit'|'newborn', name=None, **params) -> armature object (rodent-family bone names, so motion/ works)
# Tell-tale features: an egg-shaped body with a big round rump/haunch; long flat hind feet; short thin front legs;
# a round head with a short blunt muzzle, a pink-brown nose, big dark eyes high on the side of the head ringed in cream;
# long upright ears (wild brown outside, pink inside, dark tips); cream chin, throat and belly; a white cotton tail turned up.
# Wild BROWN in every frame (aadi colour lock 15 Dec). Newborn kits: pink, hairless, eyes sealed, ears folded flat.
# Real size: adult head + body ~0.40 m, ears ~0.07-0.08 m, 1.2-2 kg; newborn ~0.10 m.
import bpy, math
from rigbase import make_rig, set_expression, whisker_mesh
from common import toon, outline, prim

PRESETS = {
    # palette: main brown, cream belly, darker back, nose, cotton tail
    'mother':  dict(scale=1.0, head=1.05, ear=1.0, legs=1.0, girth=1.0, eye=1.3,
                    palette=['#8d5b36', '#f1e5d1', '#74482a', '#d98a8e', '#f8f4ec'], ear_in='#e8a3a6', ear_tip='#3b2a22', ring='#f1e5d1'),
    # 3-week kit (furred): scaled-down mother with a bigger head and eyes, shorter ears
    'kit':     dict(scale=0.42, head=1.42, ear=0.62, legs=0.9, girth=1.05, eye=1.4,
                    palette=['#93613b', '#f3e8d6', '#7a4c2d', '#e39aa0', '#f8f4ec'], ear_in='#eeb0b2', ear_tip='#5a3e2c', ring='#f3e8d6'),
    # newborn (day 0): pink and hairless, eyes sealed, tiny folded ears (aadi ref 17: plump pink kits in a row)
    'newborn': dict(scale=0.38, head=1.3, ear=0.32, legs=0.7, girth=1.12, eye=1.0, newborn=True,
                    palette=['#e6a7a3', '#f0bdb7', '#d9938f', '#d97f86', '#e6a7a3'], ear_in='#ef9fa4', ear_tip='#d58b89', ring=None),
}
VARIANTS = tuple(PRESETS)

def build(preset='mother', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    HS, EA, LG, G = p['head'], p['ear'], p['legs'], p['girth']; NB = bool(p.get('newborn'))
    HR = (0.125, 0.0, 0.15)                                            # head root (top of the neck)
    def H(x, y, z): return (HR[0] + (x - HR[0]) * HS, y * HS, HR[2] + (z - HR[2]) * HS)
    parts = [('ell', (-0.075, 0, 0.115), (0.115, 0.088 * G, 0.10 * G)),           # big round rump / haunch
             ('ell', (0.005, 0, 0.105), (0.115, 0.074 * G, 0.083 * G)),            # body
             ('ell', (0.075, 0, 0.11), (0.068, 0.062 * G, 0.075 * G)),             # chest
             ('cap', (0.085, 0, 0.13), H(0.135, 0, 0.165), 0.046),                 # short neck
             ('ell', H(0.165, 0, 0.18), (0.064 * HS, 0.052 * HS, 0.056 * HS)),     # round head
             ('ell', H(0.208, 0, 0.165), (0.036 * HS, 0.034 * HS, 0.032 * HS)),    # short blunt muzzle
             ('ell', H(0.236, 0, 0.17), (0.013 * HS, 0.017 * HS, 0.012 * HS))]     # nose
    for s in (-1, 1):
        parts += [('ell', H(0.19, s * 0.026, 0.16), (0.03 * HS, 0.026 * HS, 0.026 * HS)),       # cheeks
                  ('ell', (-0.07, s * 0.058 * G, 0.085), (0.085, 0.036 * G, 0.075)),          # thigh (the haunch side)
                  ('ell', (-0.035, s * 0.058 * G, 0.013), (0.072 * LG, 0.022, 0.013)),         # long flat hind foot
                  ('cap', (0.085, s * 0.036 * G, 0.085), (0.098, s * 0.036 * G, 0.018 * LG), 0.0165),   # thin front leg
                  ('ell', (0.108, s * 0.036 * G, 0.011), (0.022, 0.014, 0.011))]               # front paw
    parts += [('ell', (-0.188, 0, 0.135), (0.03, 0.032, 0.032))]                               # cotton tail, turned up
    nose_c = H(0.236, 0, 0.17)
    def zone(x, y, z, nz):
        if ((x - nose_c[0]) / (0.016 * HS)) ** 2 + (y / (0.017 * HS)) ** 2 + ((z - nose_c[2]) / (0.013 * HS)) ** 2 < 0.8: return 3
        if x < -0.165 and z > 0.1: return 4                                                    # white cotton tail
        if NB: return 2 if (nz > 0.75 and x < 0.1) else 0
        if x > H(0.195, 0, 0)[0] and z < H(0, 0, 0.156)[2]: return 1                             # cream chin / lower muzzle
        if x > 0.06 and z < H(0, 0, 0.148)[2] and z > 0.04 and abs(y) < 0.05 * G: return 1     # cream throat + chest
        if nz < -0.6 and x > -0.1 and z < 0.06: return 1                                       # cream belly
        return 0
    B = [('hips', (-0.15, 0, 0.12), (0.0, 0, 0.11), None), ('chest', (0.0, 0, 0.11), (0.1, 0, 0.13), 'hips'),
         ('head', HR, H(0.24, 0, 0.17), 'chest'), ('jaw', H(0.17, 0, 0.15), H(0.22, 0, 0.145), 'head'),
         ('tail', (-0.17, 0, 0.12), (-0.19, 0, 0.14), 'hips'), ('tail2', (-0.19, 0, 0.14), (-0.205, 0, 0.15), 'tail')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        yf, yh = 0.036 * s * G, 0.058 * s * G
        B += [('fu' + sd, (0.085, yf, 0.1), (0.092, yf, 0.05 * LG), 'chest'), ('fl' + sd, (0.092, yf, 0.05 * LG), (0.098, yf, 0.016), 'fu' + sd),
              ('fh' + sd, (0.098, yf, 0.016), (0.125, yf, 0.008), 'fl' + sd),
              ('hu' + sd, (-0.06, yh, 0.11), (-0.03, yh, 0.06), 'hips'), ('hl' + sd, (-0.03, yh, 0.06), (-0.09, yh, 0.016), 'hu' + sd),
              ('hf' + sd, (-0.09, yh, 0.016), (0.03, yh, 0.008), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.098, yf, 0.016), (0.0, yf, 0.08)), ('H' + sd, 'hl' + sd, 2, (-0.09, yh, 0.016), (0.1, yh, 0.08))]
    extra = []
    EO, EI, ET = toon(name + '_ear', p['palette'][0]), toon(name + '_earin', p['ear_in']), toon(name + '_eartip', p['ear_tip'])
    for s in (-1, 1):
        if NB:                                                                                 # newborn: tiny ears folded flat back on the head
            o = prim('uv_sphere', name + '_ear', H(0.135, s * 0.03, 0.215), (0.03 * HS, 0.008 * HS, 0.014 * HS), EO,
                     rot=(s * math.radians(25), math.radians(-10), 0), segments=20, ring_count=10, col=col)
            outline(o, 0.0015); extra.append((o, 'head')); continue
        tilt = (s * math.radians(-8), math.radians(-14), s * math.radians(-12))               # upright, tipped back a little, splayed out
        h = 0.068 * EA * HS
        base = H(0.142, s * 0.026, 0.226)
        def up(f):                                                                            # a point f of the way up the ear axis
            from mathutils import Euler, Vector
            v = Euler(tilt).to_matrix() @ Vector((0, 0, h * f)); return tuple(b + c for b, c in zip(base, v))
        o = prim('uv_sphere', name + '_ear', up(0.9), (0.021 * HS, 0.0085 * HS, h), EO, rot=tilt, segments=24, ring_count=14, col=col)
        outline(o, 0.002); extra.append((o, 'head'))
        i = prim('uv_sphere', name + '_earin', up(0.88), (0.0145 * HS, 0.004 * HS, h * 0.8), EI, rot=tilt, segments=20, ring_count=12, col=col)
        i.location = tuple(a + b for a, b in zip(i.location, (0.0055 * HS, 0, 0))); extra.append((i, 'head'))     # pink inside faces forward
    NM = toon(name + '_nosepad', p['palette'][3])                                              # modelled pink nose (zone colours stair-step)
    nz_ = prim('uv_sphere', name + '_nose', H(0.243, 0, 0.172), (0.009 * HS, 0.014 * HS, 0.008 * HS), NM, segments=24, ring_count=12, col=col)
    outline(nz_, 0.0012); extra.append((nz_, 'head'))
    eye = H(0.178, 0.050, 0.19); er = 0.0145 * HS * p['eye']
    if p.get('ring'):                                                                         # cream ring around the eye (refs 13/14/17)
        RM = toon(name + '_ring', p['ring'])
        for s in (-1, 1):
            r_ = prim('uv_sphere', name + '_ring', (eye[0], s * (eye[1] + er * 0.05), eye[2]), (er * 1.32, er * 0.8, er * 1.38), RM, segments=20, ring_count=10, col=col)
            extra.append((r_, 'head'))
    if not NB:
        for s in (-1, 1):
            w = whisker_mesh(name + '_wh', H(0.224, s * 0.022, 0.158), s, 0.05 * HS, color='#3a2a22', col=col)
            if w: extra.append((w, 'head'))
    mouth = H(0.228, 0, 0.152)
    ao = make_rig(name, parts, zone, p['palette'], B, Lg, dict(eye=eye, eye_r=er, brows=False, mouth=mouth, lid_line='#3a2a22',
                  lid_shapes={'calm': (1.75, 1.15, 0.0)} if NB else {'calm': (0.38, 0.22, 0.0)}), extra, col=col,
                  meta=dict(family='rodent', preset='rabbit_' + preset, stride=0.16 * p['scale'], lift=0.03, swim_depth=0.11 * p['scale'], tail='thin'))
    ao.scale = (p['scale'],) * 3
    set_expression(ao, 'sleepy' if NB else 'calm', weight=1.0 if NB else 0.0)
    return ao
