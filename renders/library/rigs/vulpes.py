# Red fox (Vulpes vulpes) rig, built from scratch from photos + aadi's refs (rabbit-fox/refs/aadi_refs 05-09, 16, 18):
#   build('fox', name=None, **params) -> armature object (same bone names as canine.py, so the canine gaits in motion/ work)
# Tell-tale features: long lean body on long THIN legs (a cat-like build, much slimmer than a wolf or dingo); legs black from
# mid-leg down ("stockings"); a narrow wedge head with a long thin pointed muzzle and a small black nose; big pointed ears,
# black on the back, white inside; white chin, lips, cheeks and throat; amber eyes with VERTICAL SLIT pupils; a long, very
# bushy tail carried low, with a white tip. Flat clean coat, no shaggy fur (aadi: "a fox must look like a fox").
# Real size: head + body ~0.65 m, shoulder ~0.38 m, tail ~0.40 m, 5-7 kg.
import bpy, math
from rigbase import make_rig, set_expression
from common import toon, outline, prim

PRESETS = {
    # palette: rust orange, white, black stockings, nose, tail tip
    'fox': dict(scale=1.0, head=1.0, ear=1.0, legs=1.0, girth=1.0, snout=1.0, eye=1.0,
                palette=['#d2622a', '#f5eee6', '#231a17', '#141113', '#f5eee6'], iris='#f0a21c'),
}
VARIANTS = tuple(PRESETS)

def build(preset='fox', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    HS, EA, LG, G, SN = p['head'], p['ear'], p['legs'], p['girth'], p['snout']
    HR = (0.33, 0.0, 0.42)                                                  # head root (top of the neck)
    def H(x, y, z): return (HR[0] + (x - HR[0]) * HS, y * HS, HR[2] + (z - HR[2]) * HS)
    def S(x): return 0.40 + (x - 0.40) * SN                                 # muzzle length
    parts = [('ell', (0.16, 0, 0.32), (0.13, 0.084 * G, 0.10 * G)),                    # deep narrow chest
             ('ell', (-0.03, 0, 0.335), (0.17, 0.062 * G, 0.07 * G)),                  # lean waist
             ('ell', (-0.20, 0, 0.335), (0.10, 0.068 * G, 0.082 * G)),                 # hips
             ('cap', (0.22, 0, 0.35), H(0.33, 0, 0.42), 0.06 * G),                    # neck
             ('ell', H(0.37, 0, 0.44), (0.064 * HS, 0.056 * HS, 0.052 * HS)),          # skull
             ('cap', H(0.39, 0, 0.432), H(S(0.48), 0, 0.418), 0.027 * HS),             # long muzzle
             ('cap', H(S(0.47), 0, 0.419), H(S(0.515), 0, 0.414), 0.0155 * HS),        # tapering to a point
             ('ell', H(S(0.522), 0, 0.416), (0.012 * HS, 0.012 * HS, 0.01 * HS))]      # small nose
    for s in (-1, 1):
        y = s * 0.05 * G; yh = s * 0.055 * G
        parts += [('ell', H(0.36, s * 0.042, 0.415), (0.048 * HS, 0.03 * HS, 0.034 * HS)),       # white cheek ruff
                  ('cap', (0.19, y, 0.28), (0.185, y, 0.13 * LG), 0.027), ('cap', (0.185, y, 0.13 * LG), (0.20, y, 0.028), 0.016),   # long thin front leg
                  ('ell', (0.215, y, 0.015), (0.028, 0.017, 0.015)),
                  ('ell', (-0.20, yh, 0.28), (0.085, 0.034, 0.095)),                               # thigh
                  ('cap', (-0.17, yh, 0.22), (-0.255, yh, 0.12 * LG), 0.025), ('cap', (-0.255, yh, 0.12 * LG), (-0.235, yh, 0.028), 0.0155),
                  ('ell', (-0.215, yh, 0.015), (0.028, 0.017, 0.015))]
    parts += [('cap', (-0.28, 0, 0.345), (-0.44, 0, 0.28), 0.05), ('cap', (-0.44, 0, 0.28), (-0.60, 0, 0.225), 0.058),   # long bushy tail, low
              ('ell', (-0.645, 0, 0.212), (0.05, 0.044, 0.044))]
    nc = H(S(0.522), 0, 0.416)
    def zone(x, y, z, nz):
        if ((x - nc[0]) / (0.016 * HS)) ** 2 + (y / (0.015 * HS)) ** 2 + ((z - nc[2]) / (0.013 * HS)) ** 2 < 1: return 3
        if x < -0.635: return 4                                                                    # white tail tip
        if z < 0.135 and x > 0.12: return 2                                                         # black front stockings
        if z < 0.115 and -0.32 < x < -0.12: return 2                                                # black hind stockings
        hx = HR[0] + (x - HR[0]) / HS; hz = HR[2] + (z - HR[2]) / HS
        if 0.335 < hx < 0.405 and hz < 0.447 - 0.25 * max(0.0, hx - 0.385) and abs(y) > 0.036 * HS: return 1   # white cheek sweeping up behind the eye (ref 16)
        if hx > 0.33 and hz < 0.423 - 0.06 * max(0.0, hx - 0.40) and (abs(y) > 0.024 * HS or hz < 0.41): return 1   # white cheeks, lips, chin
        if 0.2 < x < 0.36 and z < 0.40 and z > 0.22 and abs(y) < 0.034 * G and nz < 0.35: return 1   # white throat + chest
        return 0
    B = [('hips', (-0.22, 0, 0.335), (0.02, 0, 0.335), None), ('chest', (0.02, 0, 0.335), (0.22, 0, 0.35), 'hips'),
         ('neck', (0.22, 0, 0.35), HR, 'chest'), ('head', HR, H(S(0.52), 0, 0.416), 'neck'),
         ('jaw', H(0.37, 0, 0.415), H(S(0.50), 0, 0.408), 'head'),
         ('tail1', (-0.28, 0, 0.345), (-0.44, 0, 0.28), 'hips'), ('tail2', (-0.44, 0, 0.28), (-0.66, 0, 0.21), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = s * 0.05 * G; yh = s * 0.055 * G
        B += [('fu' + sd, (0.19, y, 0.30), (0.185, y, 0.13 * LG), 'chest'), ('fl' + sd, (0.185, y, 0.13 * LG), (0.20, y, 0.03), 'fu' + sd),
              ('fp' + sd, (0.20, y, 0.03), (0.24, y, 0.012), 'fl' + sd),
              ('hu' + sd, (-0.20, yh, 0.32), (-0.17, yh, 0.22), 'hips'), ('hl' + sd, (-0.17, yh, 0.22), (-0.255, yh, 0.12 * LG), 'hu' + sd),
              ('hm' + sd, (-0.255, yh, 0.12 * LG), (-0.235, yh, 0.03), 'hl' + sd), ('hp' + sd, (-0.235, yh, 0.03), (-0.19, yh, 0.012), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.20, y, 0.03), (0.1, y, 0.13)), ('H' + sd, 'hl' + sd, 2, (-0.255, yh, 0.12 * LG), (-0.05, yh, 0.2))]
    extra = []
    EB, EW = toon(name + '_earback', p['palette'][2]), toon(name + '_earin', '#f3ebe2')
    for s in (-1, 1):                                       # big pointed ears: black backs, white insides, tipped out a little
        tilt = (-s * math.radians(14), math.radians(-12), s * math.radians(6)); h = 0.074 * HS * EA
        o = prim('cone', name + '_ear', H(0.352, s * 0.038, 0.488 + 0.5 * 0.058 * EA), (0.03 * HS, 0.011 * HS, h), EB, rot=tilt, vertices=24, col=col)
        outline(o, 0.0022); extra.append((o, 'head'))
        from mathutils import Euler as _E, Vector as _V
        off = _E(tilt).to_matrix() @ _V((0.007 * HS, s * 0.0045 * HS, -0.004 * HS))      # white inner fur on the outer face, toward the front edge
        i = prim('cone', name + '_earin', tuple(a_ + b_ for a_, b_ in zip(H(0.352, s * 0.038, 0.488 + 0.5 * 0.058 * EA), off)), (0.021 * HS, 0.0075 * HS, h * 0.78), EW, rot=tilt, vertices=24, col=col)
        extra.append((i, 'head'))
        lip = prim('uv_sphere', name + '_lip', H(S(0.462), s * 0.0185, 0.407), (0.045 * SN * HS, 0.003 * HS, 0.0026 * HS), toon(name + '_lipline', '#1d1514'),
                   rot=(0, math.radians(-5), s * math.radians(-6)), segments=16, ring_count=8, col=col)
        extra.append((lip, 'head'))                         # the dark lip line (refs 16/18), reads as a long sly mouth
    for s in (-1, 1):                                       # black tear line from the eye's front corner down the muzzle (ref 16): the fox look
        tl = prim('uv_sphere', name + '_tear', H(0.44, s * 0.031, 0.436), (0.03 * HS, 0.003 * HS, 0.0032 * HS), toon(name + '_lipline', '#1d1514'),
                  rot=(0, math.radians(22), s * math.radians(-9)), segments=16, ring_count=8, col=col)
        extra.append((tl, 'head'))
    eye = H(0.405, 0.037, 0.452); er = 0.0158 * HS * p['eye']
    ao = make_rig(name, parts, zone, p['palette'], B, Lg, dict(eye=eye, eye_r=er, brows=False, mouth=H(S(0.49), 0, 0.405), iris=p['iris'], pupil='slit', look=0.55,
                  lid_line='#1d1514', lid_shapes={'calm': (0.6, 0.38, 0.28), 'determined': (0.95, 0.5, 0.5)}), extra, col=col,
                  res=0.0026, flat_zones=True, meta=dict(family='canine', preset='redfox', stride=0.46 * p['scale'], lift=0.04, swim_depth=0.33 * p['scale'], tail='bushy'))
    ao.scale = (p['scale'],) * 3
    set_expression(ao, 'calm', weight=0.0)
    return ao

# ---- longer legs (LW refs 16/18 + photos: a fox stands tall on thin legs): build() is wrapped so every point above the paws
#      is lifted and the legs stretch; zone() sees the un-lifted heights.
_build0 = build
LIFT = 0.07
def _Z(z): return z + LIFT * min(1.0, max(0.0, (z - 0.03) / 0.27))
def _Zi(z):
    if z <= 0.03: return z
    if z >= 0.30 + LIFT: return z - LIFT
    return 0.03 + (z - 0.03) / (1 + LIFT / 0.27)
def build(preset='fox', name=None, col=None, **params):
    import rigbase as _rb
    mk0, pr0 = _rb.make_rig, prim
    def T(pt): return (pt[0], pt[1], _Z(pt[2]))
    def mk(name_, parts, zone, palette, B, Lg, hp, extra, **kw):
        parts = [(q[0], T(q[1]), T(q[2]), q[3]) if q[0] == 'cap' else (q[0], T(q[1]), q[2]) for q in parts]
        z0 = zone; zone = lambda x, y, z, nz: z0(x, y, _Zi(z), nz)
        B = [(b[0], T(b[1]), T(b[2]), b[3]) for b in B]
        Lg = [(l[0], l[1], l[2], T(l[3]), T(l[4])) for l in Lg]
        hp = dict(hp); hp['eye'] = T(hp['eye']); hp['mouth'] = T(hp['mouth'])
        for o, _ in extra: o.location = T(tuple(o.location))
        return mk0(name_, parts, zone, palette, B, Lg, hp, extra, **kw)
    g = globals(); g['make_rig'] = mk
    try: return _build0(preset, name, col, **params)
    finally: g['make_rig'] = mk0
