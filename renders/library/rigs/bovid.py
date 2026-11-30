# Generic BOVID base rig (wild goats: Siberian ibex, Alpine ibex, markhor-ish; domestic goat), built for the mountain goat short.
#   build('ibex'|'ibex_kid'|'goat', name=None, **params) -> armature object (rig['rigmeta'] holds legs/ik/mouth for motion/)
# params: eye (size), brows (True), height (leg/shoulder scale), length, girth, head, snout, ear, horn ('short'|'long'|'none'), horn_len,
#         beard (bool), palette [coat, pale (belly/muzzle/rump), dark (leg stripes, back stripe), nose, hoof], scale, iris
# Anatomy that the story explains is modelled on the rig itself and readable at Shorts size:
#   - cloven hooves: two dark toes per foot with a cleft between them (close-ups use the separate hoof prop, props_goat.hoof())
#   - dewclaws: two small dark toes at the back of every leg, just above the hoof
#   - eyes: amber iris with a horizontal bar pupil
import bpy, math
from rigbase import make_rig, set_expression
from common import toon, outline, prim
PRESETS = {
    # female Siberian ibex: warm tan-brown coat, pale belly and muzzle, dark leg fronts, short back-curved horns
    'ibex':     dict(height=0.96, length=0.98, girth=1.14, head=1.0, snout=1.0, ear=1.0, horn='short', horn_len=1.1, beard=True,
                     palette=['#c98a4e', '#f3e4c8', '#6b4227', '#2a1d16', '#2b221c'], scale=1.0, iris='#e0a330', eye=1.55),
    # kid: big head, short body, long legs, no horns yet (tiny buds), lighter coat
    'ibex_kid': dict(height=0.62, length=0.62, girth=0.78, head=1.22, snout=0.82, ear=0.8, horn='buds', horn_len=0.5, beard=False,
                     palette=['#dcae78', '#f8ecd6', '#8a5a36', '#2a1d16', '#3a2c22'], scale=1.0, iris='#e0a330', eye=1.6),
    'goat':     dict(height=0.85, length=0.95, girth=1.05, head=1.0, snout=1.1, ear=1.5, horn='short', horn_len=0.8, beard=True,
                     palette=['#efe8dc', '#ffffff', '#9c8f80', '#2a1d16', '#3a3029'], scale=1.0, iris='#d9a43a'),
}
VARIANTS = tuple(PRESETS)

def horn_mesh(name, root, side, length, kind, col=None, color='#5b4a3a'):
    """a tapered, back-swept horn with growth ridges, as one tube mesh (rigidly parented to the head bone)"""
    import bmesh
    from mathutils import Vector
    me = bpy.data.meshes.new(name); bm = bmesh.new(); ring = 10; n = 16
    r0 = 0.026 * (length ** 0.4) if kind != 'buds' else 0.016
    pts = []
    for i in range(n + 1):
        span = {'long': 150, 'short': 100, 'buds': 40}.get(kind, 100)
        u = i / n; a = math.radians(12 + span * u); R = 0.17 * length     # an arc that rises, sweeps back over the neck and (long) curls down
        p = Vector((-R + R * math.cos(a) + R * (1 - math.cos(math.radians(12))), side * (0.008 + 0.03 * u), R * math.sin(a) - R * math.sin(math.radians(12))))
        pts.append(p)
    vs = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized(); n1 = t.cross(Vector((0, 1, 0))).normalized(); n2 = t.cross(n1).normalized()
        u = i / n; rr = r0 * (1 - 0.85 * u) * (1 + (0.12 * max(0.0, math.sin(u * math.pi * 9)) if kind != 'buds' else 0.0))   # ridges
        vs.append([bm.verts.new(Vector(root) + p + (n1 * math.cos(2 * math.pi * j / ring) + n2 * math.sin(2 * math.pi * j / ring)) * rr) for j in range(ring)])
    for i in range(n):
        for j in range(ring): bm.faces.new((vs[i][j], vs[i][(j + 1) % ring], vs[i + 1][(j + 1) % ring], vs[i + 1][j]))
    bm.faces.new(list(reversed(vs[0]))); tip = bm.verts.new(Vector(root) + pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.004)
    for j in range(ring): bm.faces.new((vs[n][j], vs[n][(j + 1) % ring], tip))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); me.materials.append(toon('horn' + color, color))
    outline(ob, 0.0035); return ob

def build(preset='ibex', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    Hh, L, G, HS, SN, EA = p['height'], p['length'], p['girth'], p['head'], p['snout'], p['ear']
    z = lambda v: v * Hh                              # vertical scale (legs carry the height)
    def H(x, y, zz):                                  # head points, scaled around the top of the neck
        return (0.52 * L + (x - 0.52) * HS, y * HS, z(0.92) + (zz - 0.92) * HS)
    # ---- body: deep chest, level back, compact rump, long neck carried up, short wedge head ----
    parts = [('ell', (0.24 * L, 0, z(0.60)), (0.25 * L, 0.15 * G, 0.20 * G)),             # chest (deep)
             ('ell', (-0.02 * L, 0, z(0.62)), (0.27 * L, 0.14 * G, 0.16 * G)),            # barrel
             ('ell', (-0.28 * L, 0, z(0.64)), (0.17 * L, 0.13 * G, 0.15 * G)),            # rump
             ('ell', (0.34 * L, 0, z(0.73)), (0.12 * L, 0.10 * G, 0.12 * G)),             # withers / shoulder hump
             ('cap', (0.36 * L, 0, z(0.70)), H(0.53, 0, 0.92), 0.075 * G * HS ** 0.3),    # neck
             ('ell', H(0.56, 0, 0.95), (0.095 * HS, 0.07 * HS, 0.08 * HS)),               # skull
             ('cap', H(0.60, 0, 0.93), H(0.60 + 0.075 * SN, 0, 0.905), 0.040 * HS),       # muzzle, tapering to a narrow goat nose
             ('cap', H(0.60 + 0.075 * SN, 0, 0.905), H(0.60 + 0.145 * SN, 0, 0.885), 0.029 * HS),
             ('ell', H(0.60 + 0.15 * SN, 0, 0.888), (0.016 * HS, 0.024 * HS, 0.02 * HS))]  # nose pad (small)
    for s in (-1, 1):
        y = 0.085 * s * G
        parts += [('cap', H(0.545, s * 0.05, 0.99), H(0.49, s * (0.05 + 0.07 * EA), 0.965), 0.017 * HS),          # ears: back, out and a little down
                  # front leg: muscled forearm, slim cannon, fetlock, cloven hoof (two toes, cleft between) and dewclaws behind
                  ('cap', (0.29 * L, y * 1.05, z(0.60)), (0.30 * L, y, z(0.32)), 0.052 * G),
                  ('cap', (0.30 * L, y, z(0.32)), (0.31 * L, y, 0.075), 0.022),
                  ('ell', (0.31 * L, y, 0.07), (0.026, 0.024, 0.024)),
                  ('ell', (0.335 * L, y + 0.014, 0.025), (0.03, 0.009, 0.025)), ('ell', (0.335 * L, y - 0.014, 0.025), (0.03, 0.009, 0.025)),
                  ('sub', (0.355 * L, y, 0.025), (0.03, 0.006, 0.035)),
                  ('ell', (0.285 * L, y + 0.011, 0.075), (0.011, 0.008, 0.011)), ('ell', (0.285 * L, y - 0.011, 0.075), (0.011, 0.008, 0.011)),
                  # hind leg: big thigh, gaskin angled back to the hock, slim cannon, hoof and dewclaws
                  ('ell', (-0.27 * L, y * 1.15, z(0.53)), (0.13 * L, 0.06 * G, 0.17 * Hh)),
                  ('cap', (-0.22 * L, y, z(0.42)), (-0.33 * L, y, z(0.24)), 0.042),
                  ('cap', (-0.33 * L, y, z(0.24)), (-0.31 * L, y, 0.075), 0.022),
                  ('ell', (-0.31 * L, y, 0.07), (0.026, 0.024, 0.024)),
                  ('ell', (-0.285 * L, y + 0.014, 0.025), (0.03, 0.009, 0.025)), ('ell', (-0.285 * L, y - 0.014, 0.025), (0.03, 0.009, 0.025)),
                  ('sub', (-0.265 * L, y, 0.025), (0.03, 0.006, 0.035)),
                  ('ell', (-0.335 * L, y + 0.011, 0.075), (0.011, 0.008, 0.011)), ('ell', (-0.335 * L, y - 0.011, 0.075), (0.011, 0.008, 0.011))]
    parts += [('cap', (-0.43 * L, 0, z(0.70)), (-0.49 * L, 0, z(0.77)), 0.028)]       # short tail, flicked up
    if p['beard']: parts += [('cap', H(0.645, 0, 0.87), H(0.635, 0, 0.815), 0.013 * HS)]      # small chin beard (females have one too)
    NP = H(0.60 + 0.15 * SN, 0, 0.892); ear_x = H(0.52, 0, 0)[0]; beard_z = H(0, 0, 0.855)[2]
    def zone(x, yy, zz, nz):
        if zz < 0.052: return 4                                                          # hooves
        if zz < 0.10 and (x < -0.325 * L or 0.27 * L < x < 0.295 * L) and zz > 0.055: return 4   # dewclaws
        if ((x - NP[0]) / (0.022 * HS)) ** 2 + (yy / (0.028 * HS)) ** 2 + ((zz - NP[2]) / (0.02 * HS)) ** 2 < 1 and x > NP[0] - 0.006 * HS: return 3   # nose pad only
        if p['beard'] and abs(yy) < 0.022 * HS and zz < beard_z and H(0.62, 0, 0)[0] < x < H(0.67, 0, 0)[0]: return 2   # dark beard
        if x < -0.45 * L and zz > z(0.70): return 2                                       # tail (tip only)
        if zz < z(0.34) and (x > 0.2 * L or x < -0.2 * L): return 2 if (zz < z(0.30) and nz > -0.2) else 1   # lower legs: dark fronts
        if x > H(0.62, 0, 0)[0] and zz < H(0, 0, 0.90)[2]: return 1                       # pale muzzle / chin
        if nz < -0.35 and -0.3 * L < x < 0.4 * L: return 1                                 # pale belly
        if nz > 0.75 and -0.42 * L < x < 0.30 * L and abs(yy) < 0.035 * G: return 2        # dark dorsal stripe
        if x < ear_x and abs(yy) > 0.10 * HS and zz > H(0, 0, 0.94)[2] and x > H(0.47, 0, 0)[0]: return 2   # ear tips
        return 0
    B = [('hips', (-0.30 * L, 0, z(0.64)), (0.02 * L, 0, z(0.63)), None), ('chest', (0.02 * L, 0, z(0.63)), (0.34 * L, 0, z(0.70)), 'hips'),
         ('neck', (0.34 * L, 0, z(0.70)), H(0.53, 0, 0.92), 'chest'), ('head', H(0.53, 0, 0.92), H(0.76, 0, 0.88), 'neck'),
         ('jaw', H(0.58, 0, 0.88), H(0.60 + 0.14 * SN, 0, 0.865), 'head'),
         ('tail1', (-0.43 * L, 0, z(0.69)), (-0.47 * L, 0, z(0.74)), 'hips'), ('tail2', (-0.47 * L, 0, z(0.74)), (-0.50 * L, 0, z(0.78)), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = 0.085 * s * G
        B += [('fu' + sd, (0.29 * L, y, z(0.60)), (0.30 * L, y, z(0.32)), 'chest'), ('fl' + sd, (0.30 * L, y, z(0.32)), (0.31 * L, y, 0.075), 'fu' + sd),
              ('fp' + sd, (0.31 * L, y, 0.075), (0.345 * L, y, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.27 * L, y, z(0.60)), (-0.22 * L, y, z(0.42)), 'hips'), ('hl' + sd, (-0.22 * L, y, z(0.42)), (-0.33 * L, y, z(0.24)), 'hu' + sd),
              ('hm' + sd, (-0.33 * L, y, z(0.24)), (-0.31 * L, y, 0.075), 'hl' + sd), ('hp' + sd, (-0.31 * L, y, 0.075), (-0.275 * L, y, 0.02), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.31 * L, y, 0.075), (0.0, y, z(0.32))), ('H' + sd, 'hl' + sd, 2, (-0.33 * L, y, z(0.24)), (0.3, y, z(0.42)))]
    extra = []
    if p['horn'] != 'none':
        for s in (-1, 1):
            hn = horn_mesh(name + '_horn', H(0.55, s * 0.03, 1.0), s, p['horn_len'] * HS, p['horn'], col=col)
            extra.append((hn, 'head'))
    eye = H(0.605, 0.06, 0.965); mouth = H(0.60 + 0.13 * SN, 0, 0.865)
    ao = make_rig(name, parts, zone, p['palette'], B, Lg,
                  dict(eye=eye, eye_r=0.0155 * HS * p.get('eye', 1.0), brows=p.get('brows', True), mouth=mouth, iris=p.get('iris'), pupil='bar', look=0.15),
                  extra, col=col, res=0.005,
                  meta=dict(family='bovid', preset=preset, stride=0.66 * Hh * L * p['scale'], lift=0.07 * Hh, swim_depth=z(0.55) * p['scale'], tail='short'))
    ao.scale = (p['scale'],) * 3
    return ao
