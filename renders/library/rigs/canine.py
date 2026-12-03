# Generic CANINE base rig (wolf / fox / dog), from the beaver v3 wolf sculpt + rig.
#   build('wolf'|'fox'|'dog', name=None, **params) -> armature object
# params: eye (eye size, default 1), brows (True), height (leg/shoulder scale), length, girth, head, snout, ear, tail ('bushy'|'thin'), palette [main, cream, saddle, nose, tail tip], scale
import bpy, math
from rigbase import make_rig, set_expression
PRESETS = {
    'wolf': dict(height=1.0, length=1.0, girth=1.0, head=1.0, snout=1.0, ear=1.0, tail='bushy',
                 palette=['#8d8f98', '#ece3d0', '#55565f', '#1c1c20', '#2e2f36'], scale=1.0),
    'fox':  dict(height=0.62, length=0.8, girth=0.75, head=0.9, snout=1.25, ear=1.5, tail='bushy',
                 palette=['#d9692b', '#f6ece0', '#8a3a18', '#1c1c20', '#f6ece0'], scale=1.0),
    # Dingo (Canis dingo), from photos: lean medium dog, ginger coat, white feet / chest / muzzle underside / tail tip,
    # wedge-shaped head, big erect pointed ears, bushy tail carried low-curved; amber eyes with a round pupil.
    # face redone from photos 1:1 (aadi 2026-12-03): long tapering muzzle, big ears with cream insides, cream cheeks / muzzle
    # sides / under the eyes, a darker ginger blaze up the forehead, amber almond eyes with a dark rim, black nose
    'dingo': dict(height=0.9, length=0.96, girth=0.92, head=1.0, snout=0.95, ear=1.12, chest=1.18, neck=1.25, flat_ears=True, tail='bushy', dingo_face=True,
                  palette=['#cf8a48', '#f4e8d2', '#b8743a', '#1c1c20', '#f4e8d2'], scale=0.92, eye=1.6, iris='#a8571c'),   # brown-amber (aadi's dingo photo)
    'dog':  dict(height=0.8, length=0.85, girth=1.05, head=1.1, snout=0.8, ear=0.8, tail='thin',
                 palette=['#b07a45', '#efdcc0', '#7a4f2a', '#1c1c20', '#b07a45'], scale=1.0),
}
VARIANTS = tuple(PRESETS)

def build(preset='wolf', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    Hh, L, G, HS, SN, EA = p['height'], p['length'], p['girth'], p['head'], p['snout'], p['ear']
    z = lambda v: v * Hh                              # vertical scale for the body (legs carry the height)
    def H(x, y, zz):                                  # head points around the neck top
        return (0.58 * L + (x - 0.58) * HS, y * HS, z(0.82) + (zz - 0.82) * HS)
    CH, NK = p.get('chest', 1.0), p.get('neck', 1.0); DF = bool(p.get('dingo_face'))
    parts = [('ell', (0.30 * L, 0, z(0.60) - 0.02 * (CH - 1)), (0.24 * L, 0.15 * G, 0.20 * G * Hh ** 0.3 * CH)), ('ell', (0.02 * L, 0, z(0.62)), (0.26 * L, 0.115 * G, 0.13 * G)),
             ('ell', (-0.28 * L, 0, z(0.62)), (0.17 * L, 0.125 * G, 0.15 * G)), ('cap', (0.40 * L, 0, z(0.66)), H(0.56, 0, 0.80), 0.115 * G * NK),
             ('ell', H(0.62, 0, 0.84), (0.115 * HS, 0.092 * HS, 0.092 * HS)), ('cap', H(0.66, 0, 0.81), H(0.66 + (0.12 if DF else 0.17) * SN, 0, 0.79 if DF else 0.785), 0.045 * HS),
             ('ell', H(0.70 + 0.02 * SN, 0, 0.765), (0.08 * HS * SN, 0.04 * HS, 0.025 * HS)), ('ell', H(0.66 + (0.19 if DF else 0.185) * SN, 0, 0.792), tuple(v * HS for v in ((0.021, 0.026, 0.019) if DF else (0.02, 0.024, 0.018))))]
    if DF: parts += [('cap', H(0.66 + 0.12 * SN, 0, 0.79), H(0.66 + 0.17 * SN, 0, 0.785), 0.033 * HS)]   # muzzle tapers to the nose (photo)
    for s in (-1, 1):
        parts += [('ell', H(0.66, s * 0.07, 0.80), (0.06 * HS, 0.04 * HS, 0.05 * HS)),
                  (('ell', H(0.60, s * 0.07, 0.905), (0.022 * HS, 0.04 * HS, 0.03 * HS)) if p.get('dingo_face') else
                   ('ell', H(0.598, s * 0.064, 0.91 + 0.045 * EA), (0.016 * HS, 0.05 * HS, 0.06 * HS * EA)) if p.get('flat_ears') else
                   ('cap', H(0.60, s * 0.058, 0.91), H(0.585, s * 0.072, 0.91 + 0.09 * EA), 0.022 * HS * EA ** 0.5)),   # dingo: broad-based upright ear
                  ('cap', (0.33 * L, s * 0.10 * G, z(0.56)), (0.34 * L, s * 0.10 * G, z(0.33)), 0.055 * G), ('cap', (0.34 * L, s * 0.10 * G, z(0.33)), (0.35 * L, s * 0.10 * G, 0.07), 0.035),
                  ('ell', (0.375 * L, s * 0.10 * G, 0.03), (0.055, 0.038, 0.03)),
                  ('ell', (-0.27 * L, s * 0.10 * G, z(0.50)), (0.13 * L, 0.065 * G, 0.16 * Hh)), ('cap', (-0.22 * L, s * 0.10 * G, z(0.40)), (-0.36 * L, s * 0.10 * G, z(0.20)), 0.042),
                  ('cap', (-0.36 * L, s * 0.10 * G, z(0.20)), (-0.33 * L, s * 0.10 * G, 0.05), 0.03), ('ell', (-0.30 * L, s * 0.10 * G, 0.03), (0.055, 0.038, 0.03))]
    if p['tail'] == 'bushy': parts += [('cap', (-0.42 * L, 0, z(0.66)), (-0.62 * L, 0, z(0.42)), 0.065 * (1 + 0.3 * (preset == 'fox'))), ('ell', (-0.68 * L, 0, z(0.33)), (0.06, 0.06, 0.09))]
    else: parts += [('cap', (-0.42 * L, 0, z(0.66)), (-0.60 * L, 0, z(0.80)), 0.025)]
    nose_x = H(0.66 + 0.185 * SN, 0, 0)[0]
    def zone(x, y, zz, nz):
        if DF:
            nc = H(0.66 + 0.19 * SN, 0, 0.792)
            if ((x - nc[0]) / (0.027 * HS)) ** 2 + (y / (0.03 * HS)) ** 2 + ((zz - nc[2]) / (0.024 * HS)) ** 2 < 1: return 3
        elif x > nose_x - 0.015 and zz > H(0, 0, 0.775)[2]: return 3
        if x < -0.64 * L and p['tail'] == 'bushy': return 4
        if nz > 0.55 and -0.45 * L < x < 0.45 * L and zz > z(0.70): return 2
        if (nz < -0.25 and x > -0.5 * L) or (not p.get('dingo_face') and x > H(0.55, 0, 0)[0] and zz < H(0, 0, 0.80)[2]) or (zz < z(0.32) and x > -0.5 * L): return 1
        if p.get('dingo_face'):
            hz = (zz - z(0.82)) / HS + 0.82                                                       # back to head units
            hx = 0.58 + (x - 0.58 * L) / HS
            if hx > 0.59 and hz < 0.838 - (0.55 * (hx - 0.66) if hx > 0.66 else 0.6 * (0.66 - hx)) and abs(y) > 0.016 * HS: return 1   # pale muzzle sides / cheeks: the line slopes from under the eye down to the nose (photo)
            if hx > 0.70 and hz < 0.772: return 1                                                    # pale chin and lower lip (photo: whitish, not dark)
        return 0
    B = [('hips', (-0.28 * L, 0, z(0.62)), (0.02 * L, 0, z(0.62)), None), ('chest', (0.02 * L, 0, z(0.62)), (0.38 * L, 0, z(0.64)), 'hips'),
         ('neck', (0.38 * L, 0, z(0.66)), H(0.58, 0, 0.82), 'chest'), ('head', H(0.58, 0, 0.82), H(0.84, 0, 0.79), 'neck'),
         ('jaw', H(0.62, 0, 0.77), H(0.66 + 0.17 * SN, 0, 0.765), 'head'),
         ('tail1', (-0.42 * L, 0, z(0.66)), (-0.55 * L, 0, z(0.52)), 'hips'), ('tail2', (-0.55 * L, 0, z(0.52)), (-0.72 * L, 0, z(0.30)), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = 0.10 * s * G
        B += [('fu' + sd, (0.33 * L, y, z(0.60)), (0.31 * L, y, z(0.33)), 'chest'), ('fl' + sd, (0.31 * L, y, z(0.33)), (0.35 * L, y, 0.07), 'fu' + sd),
              ('fp' + sd, (0.35 * L, y, 0.07), (0.41 * L, y, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.27 * L, y, z(0.60)), (-0.22 * L, y, z(0.40)), 'hips'), ('hl' + sd, (-0.22 * L, y, z(0.40)), (-0.36 * L, y, z(0.20)), 'hu' + sd),
              ('hm' + sd, (-0.36 * L, y, z(0.20)), (-0.33 * L, y, 0.05), 'hl' + sd), ('hp' + sd, (-0.33 * L, y, 0.05), (-0.27 * L, y, 0.02), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.35 * L, y, 0.07), (0.0, y, z(0.33))), ('H' + sd, 'hl' + sd, 2, (-0.36 * L, y, z(0.20)), (0.3, y, z(0.40)))]   # 2-bone hind IK (3-bone chains flip)
    eye = H(0.712, 0.06, 0.866) if DF else H(0.705, 0.058, 0.865); mouth = H(0.66 + 0.15 * SN, 0, 0.76)
    extra = []
    if p.get('dingo_face'):                           # big wide-set triangle ears with a reddish inside (aadi's dingo photo)
        from common import toon as _t, prim as _p, outline as _o
        EO, EI = _t(name + '_ear', p['palette'][0]), _t(name + '_earin', '#b4614a')
        for s in (-1, 1):
            tilt = (-s * math.radians(17), math.radians(-8), s * math.radians(12))   # tipped out and turned a little forward-out, like a cupped ear
            hgt = 0.07 * HS * EA
            o = _p('cone', name + '_ear', H(0.598, s * 0.074, 0.905 + 0.07 * EA), (0.026 * HS, 0.064 * HS, hgt), EO, rot=tilt, vertices=20, col=col)
            o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); _o(o, 0.003); extra.append((o, 'head'))
            i = _p('cone', name + '_earin', H(0.62, s * 0.076, 0.90 + 0.062 * EA), (0.012 * HS, 0.045 * HS, hgt * 0.8), EI, rot=tilt, vertices=20, col=col)
            i.data.polygons.foreach_set('use_smooth', [True] * len(i.data.polygons)); extra.append((i, 'head'))
    elif p.get('flat_ears'):                          # pointed ear tips (a metaball blob can't make a point): a flat cone on each ear
        import math as _m
        from common import toon as _t, prim as _p, outline as _o
        EM = _t(name + '_eartip', p['palette'][0])
        for s in (-1, 1):
            c = _p('cone', name + '_eartip', H(0.598, s * 0.066, 0.91 + 0.092 * EA), (0.016 * HS, 0.052 * HS, 0.05 * HS * EA), EM, vertices=4, col=col)
            _o(c, 0.0025); extra.append((c, 'head'))
    ao = make_rig(name, parts, zone, p['palette'], B, Lg, dict(eye=eye, eye_r=0.014 * HS * p.get('eye', 1.0), brows=p.get('brows', not DF), mouth=mouth,
                          **(dict(iris=p['iris'], pupil='round', look=0.68 if DF else 0.55, lid_line='#2a2b31', **(dict(lid_shapes={'calm': (0.8, 0.62, 0.12)}) if DF else {})) if p.get('iris') else {})), extra, col=col,
                  meta=dict(family='canine', preset=preset, stride=0.72 * Hh * L * p['scale'], lift=0.06 * Hh, swim_depth=z(0.55) * p['scale'], tail=p['tail']))
    ao.scale = (p['scale'],) * 3
    return ao
