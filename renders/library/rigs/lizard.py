# LIZARD base rig: Texas horned lizard (Phrynosoma cornutum), built fresh from reference photos (horned-lizard/refs).
#   build('horned_lizard', name=None, col=None, **params) -> armature object (rig['rigmeta'] for motion/, family 'lizard'
#   so the motion library's walk / trot / turn / idle work; legs are SPRAWLED out to the sides like a real lizard)
# Tell-tale features (refs + TPWD/ADW): flat, round, pancake body; wide triangular head with a crown of horns at the back
# (two long central occipital horns, 3 temporal horns each side); rows of spiny scales on the back; two rows of pale
# fringe scales along each side; short tapering tail; tan/grey-brown with dark brown spots edged in white, a pale stripe
# down the spine, two big dark patches on the neck; cream belly, yellowish edge; short sprawled legs.
# Real size ~9-13 cm long. Built in "unit" space (~0.62 long) and scaled down with `scale` (default 0.2 -> ~12.5 cm).
# Puff up (body inflation): set_puff(rig, k, frame) keys the body shape key 'q_puff' (wider, taller trunk); the back spines
# and side fringe are vertex-parented to the skin so they ride out with it ("every spike sticks out").
import bpy, math, bmesh, os
LOOKB = bool(os.environ.get('LOOK_B'))      # look B (aadi 2026-12-03, PETOPIA ref): finer body, inked blotches, stipple, eye bars
from mathutils import Vector, Matrix
from rigbase import make_rig, set_expression
from common import toon, outline

PRESETS = {
    'horned_lizard': dict(scale=0.2, palette=['#9b7652', '#ead9b8', '#47301f', '#6a4e36', '#8d6d4e',
                                               '#ecdcbc', '#f4e9d4', '#c4a463', '#7f6145',
                                               '#2b1c12', '#6e5238', '#c8ab82', '#3a2717']),   # look B: blotch outline, speckles, eye bars   # warm brown (photo hue ~25-28 deg)
}
VARIANTS = tuple(PRESETS)
HZ = 0.068                                          # body centre height (unit space); low and flat
def MX(x):                                          # v2 proportions (critic r1: read skink-long): head 25% shorter, tail 35% shorter
    if x > 0.19: return 0.19 + (x - 0.19) * 0.75
    if x < -0.20: return -0.20 + (x + 0.20) * 0.65
    return x
def IX(x):
    if x > 0.19: return 0.19 + (x - 0.19) / 0.75
    if x < -0.20: return -0.20 + (x + 0.20) / 0.65
    return x
def MV(v): return Vector((MX(v[0]), v[1], v[2]))

_CN = [0]
def _cone_raw(name, base, tip, r, mat, col, ink=0.0035, segs=7):
    _CN[0] += 1; ph = 0.61 * _CN[0]; r *= 1 + 0.06 * ((_CN[0] * 7) % 5 - 2) / 2   # each cone turned and sized a little differently: neighbours never share a face plane (scenecheck)
    base, tip = Vector(base), Vector(tip); d = (tip - base); L = d.length; d.normalize()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)); t1 = d.cross(up).normalized(); t2 = d.cross(t1).normalized()
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    ring = [bm.verts.new(base + (t1 * math.cos(2 * math.pi * i / segs + ph) + t2 * math.sin(2 * math.pi * i / segs + ph)) * r) for i in range(segs)]
    mid = [bm.verts.new(base + d * L * 0.55 + (t1 * math.cos(2 * math.pi * i / segs + ph) + t2 * math.sin(2 * math.pi * i / segs + ph)) * r * 0.5) for i in range(segs)]
    tp = bm.verts.new(tip)
    for i in range(segs):
        j = (i + 1) % segs; bm.faces.new((ring[i], ring[j], mid[j], mid[i])); bm.faces.new((mid[i], mid[j], tp))
    bm.faces.new(ring[::-1]); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat)
    if ink: outline(o, ink)
    return o

def build(preset='horned_lizard', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset; hz = HZ; pal = p['palette']
    parts = [('ell', (-0.03, 0, hz), (0.205, 0.168, 0.060)),                 # the round pancake body (width ~0.8 of its length)
             ('ell', (0.10, 0, hz + 0.004), (0.10, 0.140, 0.052)),           # broad shoulders
             ('ell', (0.185, 0, hz + 0.012), (0.05, 0.098, 0.045)),          # very short neck
             ('ell', (0.245, 0, hz + 0.018), (0.062, 0.100, 0.042)),         # wide, flat, shovel-shaped head
             ('ell', (0.305, 0, hz + 0.004), (0.032, 0.058, 0.026)),         # short blunt snout
             ('sub', (0.245, 0, hz + 0.075), (0.06, 0.05, 0.02)),            # flat top of the head
             ('cap', (-0.20, 0, hz - 0.006), (-0.36, 0, 0.032), 0.036),      # tail: wide at the base,
             ('cap', (-0.36, 0, 0.032), (-0.47, 0, 0.024), 0.017),            # short and tapering
             ('cap', (-0.47, 0, 0.024), (-0.54, 0, 0.018), 0.010),            # r2: to a fine point, not a blunt cap
             ('cap', (-0.54, 0, 0.018), (-0.585, 0, 0.014), 0.0045)]
    if LOOKB:                                       # look B head: a flat triangle (wide cheeks, tapering snout) with bony brows over the eyes
        parts = [pt for pt in parts if not (pt[0] in ('ell', 'sub') and pt[1][0] in (0.245, 0.305))]   # drops the old head, snout and flat-top cut
        parts += [('ell', (0.238, 0, hz + 0.016), (0.066, 0.108, 0.040)),            # broad back of the head, cheeks
                  ('ell', (0.290, 0, hz + 0.008), (0.045, 0.066, 0.028)),            # tapering face
                  ('ell', (0.322, 0, hz + 0.000), (0.020, 0.036, 0.018))]            # blunt little snout
        for s_ in (-1, 1):
            parts += [('ell', (0.262, s_ * 0.060, hz + 0.040), (0.026, 0.016, 0.010))]  # brow ridge over each eye
    for s in (-1, 1):
        parts += [('cap', (0.11, s * 0.085, hz - 0.005), (0.13, s * 0.165, 0.048), 0.022),      # front upper arm, out to the side
                  ('cap', (0.13, s * 0.165, 0.048), (0.165, s * 0.175, 0.016), 0.017),          # forearm down to the wrist
                  ('ell', (0.19, s * 0.182, 0.009), (0.032, 0.024, 0.009)),                     # hand
                  ('cap', (-0.13, s * 0.11, hz - 0.006), (-0.105, s * 0.205, 0.055), 0.027),   # thigh, sprawled
                  ('cap', (-0.105, s * 0.205, 0.055), (-0.165, s * 0.215, 0.016), 0.02),       # shin
                  ('ell', (-0.13, s * 0.225, 0.009), (0.040, 0.026, 0.009))]                    # long hind foot
    def _mp(pt):
        if pt[0] == 'ell': return ('ell', tuple(MV(pt[1])), (pt[2][0] * (0.75 if pt[1][0] > 0.19 else 1.0), pt[2][1], pt[2][2])) + tuple(pt[3:])
        if pt[0] == 'cap': return ('cap', tuple(MV(pt[1])), tuple(MV(pt[2])), pt[3]) + tuple(pt[4:])
        return (pt[0], tuple(MV(pt[1]))) + tuple(pt[2:])
    parts = [_mp(pt) for pt in parts]
    SPOTS = [(0.165, 0.055, 0.034), (0.07, 0.072, 0.028), (0.0, 0.085, 0.028), (-0.075, 0.08, 0.026), (-0.14, 0.06, 0.022),
             (0.03, 0.02, 0.016), (-0.05, 0.025, 0.016)]
    def zone(x, y, z, nz):
        x = IX(x); ay = abs(y)
        if nz < -0.45 or z < 0.012: return 1                                          # cream belly and soles
        if LOOKB and x > 0.24 and abs(z - (hz - 0.006 - 0.10 * (x - 0.24))) < 0.0028 and nz < 0.6: return 9   # look B: inked mouth line
        if x > 0.325 and z > hz - 0.01 and not LOOKB: return 3                       # snout tip
        if -0.42 < x < 0.20 and ay < 0.011 and nz > 0.3: return 5                     # pale stripe down the spine
        if x < -0.24:                                                                 # tail: tan with dark bands
            return 2 if (((-x - 0.24) / 0.06) % 1.0 < 0.32 and nz > 0.35) else 4     # r2: soft narrow bands on top only
        if LOOKB and nz > -0.2 and 0.215 < x < 0.30 and z > hz - 0.02:              # two dark bars radiating down/back from the eye (real P. cornutum)
            ex_, ey_ = 0.258, 0.064
            for ang in (-1.9, -2.5):
                dx, dy = x - ex_, (ay - ey_); t_ = dx * math.cos(ang) + (z - hz - 0.034) * math.sin(ang)
                if 0.012 < t_ < 0.045 and abs(-dx * math.sin(ang) + (z - hz - 0.034) * math.cos(ang)) < 0.0055 and abs(dy) < 0.03: return 12
        for sx, sy, r in SPOTS:
            d = math.hypot(x - sx, ay - sy)
            if LOOKB and r - 0.0035 < d < r and nz > 0.0: return 9                     # look B: inked rim round each blotch
            if d < r: return 2                                                        # dark brown spots
            if d < r + 0.007 and x < sx - 0.4 * r: return 6                                     # with a white crescent behind
        if 0.135 < ay < 0.172 and 0.022 < z < hz - 0.004 and -0.2 < x < 0.12: return 7                       # soft yellowish wash low on the flanks
        if x > 0.21 and nz > 0.5 and not LOOKB: return 8                              # head: a little darker, scaly
        if LOOKB and nz > -0.2:                                                       # look B: painted stipple (granular scales)
            h_ = math.sin(x * 917.3 + ay * 613.7 + z * 271.1) * 43758.5453; h_ -= math.floor(h_)
            if h_ < 0.035: return 10
            if h_ > 0.975: return 11
        return 0
    B = [('hips', (-0.20, 0, hz), (0.02, 0, hz), None), ('chest', (0.02, 0, hz), (0.19, 0, hz + 0.01), 'hips'),
         ('head', (0.20, 0, hz + 0.015), (0.33, 0, hz + 0.005), 'chest'), ('jaw', (0.25, 0, hz - 0.01), (0.33, 0, hz - 0.012), 'head'),
         ('tail', (-0.20, 0, hz - 0.006), (-0.36, 0, 0.034), 'hips'), ('tail2', (-0.36, 0, 0.034), (-0.50, 0, 0.022), 'tail')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        B += [('fu' + sd, (0.11, s * 0.085, hz - 0.005), (0.13, s * 0.165, 0.048), 'chest'), ('fl' + sd, (0.13, s * 0.165, 0.048), (0.165, s * 0.175, 0.016), 'fu' + sd),
              ('fh' + sd, (0.165, s * 0.175, 0.016), (0.215, s * 0.185, 0.006), 'fl' + sd),
              ('hu' + sd, (-0.13, s * 0.11, hz - 0.006), (-0.105, s * 0.205, 0.055), 'hips'), ('hl' + sd, (-0.105, s * 0.205, 0.055), (-0.165, s * 0.215, 0.016), 'hu' + sd),
              ('hf' + sd, (-0.165, s * 0.215, 0.016), (-0.09, s * 0.23, 0.006), 'hl' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (0.165, s * 0.175, 0.016), (0.05, s * 0.2, 0.06)), ('H' + sd, 'hl' + sd, 2, (-0.165, s * 0.215, 0.016), (-0.05, s * 0.25, 0.06))]
    B = [(n_, tuple(MV(h_)), tuple(MV(t_)), par) for n_, h_, t_, par in B]
    Lg = [(n_, b_, k_, tuple(MV(f_)), tuple(MV(pl))) for n_, b_, k_, f_, pl in Lg]
    # crown of horns, back spines and side fringe: separate inked cones riding on the bones
    HORN = toon('horn_' + name, '#a9764c' if LOOKB else '#cfae80'); SPINE = toon('spine_' + name, '#c2a57e'); FRINGE = toon('fringe_' + name, '#f3e9d2'); TOE = toon('toe_' + name, '#a3825f')
    _c0 = _cone_raw
    def _cone(nm, b, t, r, mat, cl, ink=0.0035, segs=7): return _c0(nm, MV(b), MV(t), r, mat, cl, ink=ink, segs=segs)
    extra = []; c_ = col
    hb = Vector((0.205, 0, hz + 0.045))
    for s in (-1, 1):
        extra.append((_cone(name + '_horn_occ', hb + Vector((0, s * 0.018, 0)), hb + Vector((-0.095, s * 0.04, 0.065)), 0.018, HORN, c_), 'head'))       # two long central horns
        for k, (ox, oy, L, up) in enumerate(((0.215, 0.050, 0.055, 0.03), (0.235, 0.068, 0.045, 0.02), (0.26, 0.080, 0.032, 0.012))):
            b = Vector((ox, s * oy, hz + 0.035 - 0.004 * k))
            extra.append((_cone(name + '_horn_tmp', b, b + Vector((-0.05 + 0.005 * k, s * L * 1.1, up + 0.01)), 0.014 - 0.002 * k, HORN, c_), 'head'))
        for k in range(5):                                                            # small spiky scales along the jaw edge
            b = Vector((0.30 - 0.03 * k, s * (0.055 + 0.006 * k), hz - 0.012))
            extra.append((_cone(name + '_jawspike', b, b + Vector((-0.012, s * 0.016, -0.004)), 0.0045, HORN, c_, ink=0.0025), 'head'))
    import random; rnd = random.Random(7)
    _sp = []
    for k in range(260 if LOOKB else 60):                                             # enlarged spiny scales on the back (look B: dense, like the photos)
        x = rnd.uniform(-0.19, 0.14); y = rnd.uniform(-0.12, 0.12)
        if abs(y) < 0.02 or any((x - px) ** 2 + (y - py) ** 2 < (0.021 if LOOKB else 0.030) ** 2 for px, py in _sp): continue   # spaced: no two spines overlap
        _sp.append((x, y))
        zt = hz + 0.060 * math.sqrt(max(0.0, 1 - (x + 0.03) ** 2 / 0.205 ** 2 - y ** 2 / 0.15 ** 2)) - 0.004
        b = Vector((x, y, zt)); n = Vector((0, y * 0.6, 0.06)).normalized()
        extra.append((_cone(name + '_spine', b, b + n * (rnd.uniform(0.014, 0.026) if LOOKB else rnd.uniform(0.022, 0.032)) + Vector((-0.008, 0, 0)), 0.0065 if LOOKB else 0.0085, SPINE, c_, ink=0.0016), 'hips' if x < 0.02 else 'chest'))
    for s in (-1, 1):                                                                 # two rows of pale fringe scales along each side
        for row, (dz, rr) in enumerate(((0.004, 1.0), (-0.012, 0.93))):
            for k in (range(16) if LOOKB else range(10)):
                x = 0.12 - k * (0.020 if LOOKB else 0.032) - row * 0.010; ry = 0.168 * math.sqrt(max(0.0, 1 - ((x + 0.03) / 0.205) ** 2)) * rr
                b = Vector((x, s * (ry - 0.006), hz + dz))
                extra.append((_cone(name + '_fringe', b, b + Vector((-0.010, s * 0.028, 0.0)), 0.0085, FRINGE, c_, ink=0.0016), 'hips' if x < 0.02 else 'chest'))
    for s in (-1, 1):                                                                 # five short clawed toes on every foot (they ride the foot skin)
        for (fx, fy, fdir) in ((0.195, 0.182, 0.35), (-0.115, 0.225, -0.25)):
            for k in range(5):
                a_ = fdir + (k - 2) * 0.42; b = Vector((fx + 0.018 * math.cos(a_), s * (fy + 0.012 * math.sin(abs(a_) + 0.6)), 0.006))
                L = 0.046 if k in (1, 2, 3) else 0.034
                extra.append((_cone(name + '_toe', b, b + Vector((L * math.cos(a_), s * L * abs(math.sin(a_ + 0.3)) * 0.8, -0.003)), 0.0042, TOE, c_, ink=0.0012), 'chest' if fx > 0 else 'hips'))
    tx = MX(0.30)
    tg = _c0(name + '_tongue', (tx, 0, hz - 0.012), (tx + 0.085, 0, hz - 0.020), 0.0115, toon('tongue_' + name, '#e8586a'), col, ink=0.0015)
    tg.data.transform(Matrix.Translation((-tx, 0, -(hz - 0.012)))); tg.location = (tx, 0, hz - 0.012)
    tg.scale = (0.05, 1.0, 1.0); tg.hide_render = tg.hide_viewport = True             # tongue in at rest (shown only on its lick beats)
    extra.append((tg, 'head'))
    eye = tuple(MV((0.258, 0.064, hz + 0.034))); mouth = tuple(MV((0.335, 0, hz - 0.008)))
    def puff(co):                                   # shape key 'q_puff': trunk inflated with air, belly stays on the ground
        w = max(0.0, 1.0 - ((co.x + 0.03) / 0.26) ** 2)
        if abs(co.y) > 0.175 and co.z < 0.07: w *= 0.25                     # legs barely move
        if co.x < -0.24 or co.x > 0.20: w = 0.0
        return Vector((co.x, co.y * (1 + 0.72 * w), co.z + max(0.0, co.z - 0.012) * 1.10 * w))     # ~1.5x wider, much taller: a spiky ball
    def flat(co):                                   # shape key 'q_flat': pressed flat against the ground (hiding, no shadow)
        w = max(0.0, 1.0 - ((co.x + 0.03) / 0.30) ** 2) if -0.30 < co.x < 0.30 else 0.0
        return Vector((co.x, co.y * (1 + 0.08 * w), 0.004 + max(0.0, co.z - 0.004) * (1 - 0.58 * w) if co.z > 0.004 else co.z))
    head_extra = [e for e in extra if e[0].name.startswith((name + '_horn', name + '_jawspike', name + '_tongue'))]
    ride = [e[0] for e in extra if e not in head_extra]
    ao = make_rig(name, parts, zone, pal, B, Lg,
                  dict(eye=eye, eye_r=0.0200 if LOOKB else 0.0175, iris='#c99a4a', pupil='round', look=0.25, brows=True, brow_gain=1.7, brow_thick=0.32, mouth=mouth),
                  head_extra, col=col, res=0.0030 if LOOKB else 0.0045, body_keys={'q_puff': puff, 'q_flat': flat},
                  meta=dict(family='lizard', preset=preset, stride=0.10 * p['scale'], lift=0.018, swim_depth=hz * p['scale'], tail='thin', clear=0.004))
    body = next(o for o in ao.children if o.name.startswith(name + '_body'))
    from mathutils import kdtree
    kd = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd.insert(v.co, v.index)
    kd.balance()
    for o in ride:                                  # spines and fringe ride the (puffing, walking) skin: vertex-triangle parents
        me = o.data; base = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
        near = [i for (_, i, _) in kd.find_n(base, 3)]
        mw = o.matrix_world.copy(); o.parent = body; o.parent_type = 'VERTEX_3'; o.parent_vertices = near
        o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = mw; bpy.context.view_layer.update()
        o.matrix_parent_inverse = (o.matrix_world @ mw.inverted()).inverted(); o.matrix_basis = mw
    ao.scale = (p['scale'],) * 3
    for pb in ao.pose.bones: pb.rotation_mode = 'XYZ'
    set_expression(ao, 'calm', weight=0.0)
    ao['kind'] = 'char'
    for c in ao.children_recursive: c['kind'] = 'char'
    return ao

def set_flat(rig, k, frame=None):
    body = next(o for o in rig.children if o.name.endswith('_body'))
    kb = body.data.shape_keys.key_blocks['q_flat']; kb.value = k
    if frame is not None: kb.keyframe_insert('value', frame=frame)

def tongue(rig, f, out):
    """key the tongue: out = 0 (inside the mouth) .. 1 (flicked out ~1 cm to lick up an ant)"""
    t = next(o for o in rig.children_recursive if '_tongue' in o.name)
    t.scale = (0.05 + 0.95 * out, 1.0, 1.0); t.hide_render = t.hide_viewport = out < 0.02
    t.keyframe_insert('scale', frame=f); t.keyframe_insert('hide_render', frame=f); t.keyframe_insert('hide_viewport', frame=f)

def set_puff(rig, k, frame=None):
    """k = 0 normal .. 1 fully inflated with air (about 1.3x wider and 1.4x taller trunk, spines spread out)"""
    body = next(o for o in rig.children if o.name.endswith('_body'))
    kb = body.data.shape_keys.key_blocks['q_puff']; kb.value = k
    if frame is not None: kb.keyframe_insert('value', frame=frame)
