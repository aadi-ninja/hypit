# LIZARD base rig: Texas horned lizard (Phrynosoma cornutum), built fresh from reference photos (horned-lizard/refs).
#   build('horned_lizard', name=None, col=None, **params) -> armature object (rig['rigmeta'] for motion/, family 'rodent'
#   so the motion library's walk / trot / turn / idle work; legs are SPRAWLED out to the sides like a real lizard)
# Tell-tale features (refs + TPWD/ADW): flat, round, pancake body; wide triangular head with a crown of horns at the back
# (two long central occipital horns, 3 temporal horns each side); rows of spiny scales on the back; two rows of pale
# fringe scales along each side; short tapering tail; tan/grey-brown with dark brown spots edged in white, a pale stripe
# down the spine, two big dark patches on the neck; cream belly, yellowish edge; short sprawled legs.
# Real size ~9-13 cm long. Built in "unit" space (~0.62 long) and scaled down with `scale` (default 0.2 -> ~12.5 cm).
# Puff up (body inflation): set_puff(rig, k, frame) keys the body shape key 'q_puff' (wider, taller trunk); the back spines
# and side fringe are vertex-parented to the skin so they ride out with it ("every spike sticks out").
import bpy, math, bmesh
from mathutils import Vector, Matrix
from rigbase import make_rig, set_expression
from common import toon, outline

PRESETS = {
    'horned_lizard': dict(scale=0.2, palette=['#a88d6c', '#ece0c6', '#4c3828', '#6e5642', '#9c8264',
                                               '#efe4cc', '#f6efe0', '#d4bd6c', '#8a6e52']),
}
VARIANTS = tuple(PRESETS)
HZ = 0.068                                          # body centre height (unit space); low and flat

_CN = [0]
def _cone(name, base, tip, r, mat, col, ink=0.0035, segs=7):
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
    parts = [('ell', (-0.03, 0, hz), (0.205, 0.150, 0.060)),                 # the round pancake body
             ('ell', (0.10, 0, hz + 0.004), (0.10, 0.115, 0.052)),           # shoulders
             ('ell', (0.185, 0, hz + 0.012), (0.06, 0.080, 0.045)),          # short neck
             ('ell', (0.245, 0, hz + 0.018), (0.075, 0.088, 0.042)),         # wide flat head
             ('ell', (0.305, 0, hz + 0.004), (0.042, 0.052, 0.028)),         # short blunt snout
             ('sub', (0.245, 0, hz + 0.075), (0.06, 0.05, 0.02)),            # flat top of the head
             ('cap', (-0.20, 0, hz - 0.006), (-0.36, 0, 0.032), 0.036),      # tail: wide at the base,
             ('cap', (-0.36, 0, 0.032), (-0.50, 0, 0.022), 0.016)]           # short and tapering
    for s in (-1, 1):
        parts += [('cap', (0.11, s * 0.085, hz - 0.005), (0.13, s * 0.165, 0.048), 0.022),      # front upper arm, out to the side
                  ('cap', (0.13, s * 0.165, 0.048), (0.165, s * 0.175, 0.016), 0.017),          # forearm down to the wrist
                  ('ell', (0.19, s * 0.182, 0.009), (0.032, 0.024, 0.009)),                     # hand
                  ('cap', (-0.13, s * 0.11, hz - 0.006), (-0.105, s * 0.205, 0.055), 0.027),   # thigh, sprawled
                  ('cap', (-0.105, s * 0.205, 0.055), (-0.165, s * 0.215, 0.016), 0.02),       # shin
                  ('ell', (-0.13, s * 0.225, 0.009), (0.040, 0.026, 0.009))]                    # long hind foot
    SPOTS = [(0.165, 0.055, 0.034), (0.07, 0.072, 0.028), (0.0, 0.085, 0.028), (-0.075, 0.08, 0.026), (-0.14, 0.06, 0.022),
             (0.03, 0.02, 0.016), (-0.05, 0.025, 0.016)]
    def zone(x, y, z, nz):
        ay = abs(y)
        if nz < -0.45 or z < 0.012: return 1                                          # cream belly and soles
        if x > 0.325 and z > hz - 0.01: return 3                                     # snout tip
        if -0.42 < x < 0.20 and ay < 0.011 and nz > 0.3: return 5                     # pale stripe down the spine
        if x < -0.24:                                                                 # tail: tan with dark bands
            return 2 if (math.floor((-x - 0.24) / 0.045) % 2 == 1 and nz > -0.2) else 4
        for sx, sy, r in SPOTS:
            d = math.hypot(x - sx, ay - sy)
            if d < r: return 2                                                        # dark brown spots
            if d < r + 0.007 and x < sx - 0.4 * r: return 6                                     # with a white crescent behind
        if 0.125 < ay < 0.152 and 0.03 < z < hz + 0.006 and -0.2 < x < 0.12: return 7                       # yellowish lower edge of the sides
        if x > 0.21 and nz > 0.5: return 8                                            # head: a little darker, scaly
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
    # crown of horns, back spines and side fringe: separate inked cones riding on the bones
    HORN = toon('horn_' + name, '#d2b48a'); SPINE = toon('spine_' + name, '#8f7556'); FRINGE = toon('fringe_' + name, '#efe3c8')
    extra = []; c_ = col
    hb = Vector((0.205, 0, hz + 0.045))
    for s in (-1, 1):
        extra.append((_cone(name + '_horn_occ', hb + Vector((0, s * 0.018, 0)), hb + Vector((-0.095, s * 0.04, 0.065)), 0.014, HORN, c_), 'head'))       # two long central horns
        for k, (ox, oy, L, up) in enumerate(((0.215, 0.050, 0.055, 0.03), (0.235, 0.068, 0.045, 0.02), (0.26, 0.080, 0.032, 0.012))):
            b = Vector((ox, s * oy, hz + 0.035 - 0.004 * k))
            extra.append((_cone(name + '_horn_tmp', b, b + Vector((-0.05 + 0.005 * k, s * L * 1.1, up + 0.01)), 0.011 - 0.0015 * k, HORN, c_), 'head'))
        for k in range(5):                                                            # small spiky scales along the jaw edge
            b = Vector((0.30 - 0.03 * k, s * (0.055 + 0.006 * k), hz - 0.012))
            extra.append((_cone(name + '_jawspike', b, b + Vector((-0.012, s * 0.016, -0.004)), 0.0045, HORN, c_, ink=0.0025), 'head'))
    import random; rnd = random.Random(7)
    _sp = []
    for k in range(60):                                                               # enlarged spiny scales on the back
        x = rnd.uniform(-0.19, 0.14); y = rnd.uniform(-0.12, 0.12)
        if abs(y) < 0.02 or any((x - px) ** 2 + (y - py) ** 2 < 0.022 ** 2 for px, py in _sp): continue   # spaced: no two spines overlap
        _sp.append((x, y))
        zt = hz + 0.060 * math.sqrt(max(0.0, 1 - (x + 0.03) ** 2 / 0.205 ** 2 - y ** 2 / 0.15 ** 2)) - 0.004
        b = Vector((x, y, zt)); n = Vector((0, y * 0.6, 0.06)).normalized()
        extra.append((_cone(name + '_spine', b, b + n * rnd.uniform(0.014, 0.022) + Vector((-0.006, 0, 0)), 0.0055, SPINE, c_, ink=0.0025), 'hips' if x < 0.02 else 'chest'))
    for s in (-1, 1):                                                                 # two rows of pale fringe scales along each side
        for row, (dz, rr) in enumerate(((0.004, 1.0), (-0.012, 0.93))):
            for k in range(10):
                x = 0.12 - k * 0.032 - row * 0.016; ry = 0.150 * math.sqrt(max(0.0, 1 - ((x + 0.03) / 0.205) ** 2)) * rr
                b = Vector((x, s * (ry - 0.006), hz + dz))
                extra.append((_cone(name + '_fringe', b, b + Vector((-0.008, s * 0.02, 0.0)), 0.0055, FRINGE, c_, ink=0.0022), 'hips' if x < 0.02 else 'chest'))
    tg = _cone(name + '_tongue', (0.30, 0, hz - 0.012), (0.37, 0, hz - 0.016), 0.006, toon('tongue_' + name, '#d9707a'), col, ink=0.0015)
    tg.data.transform(Matrix.Translation((-0.30, 0, -(hz - 0.012)))); tg.location = (0.30, 0, hz - 0.012)
    extra.append((tg, 'head'))
    eye = (0.262, 0.058, hz + 0.034); mouth = (0.335, 0, hz - 0.008)
    def puff(co):                                   # shape key 'q_puff': trunk inflated with air, belly stays on the ground
        w = max(0.0, 1.0 - ((co.x + 0.03) / 0.26) ** 2)
        if abs(co.y) > 0.155 and co.z < 0.07: w *= 0.25                     # legs barely move
        if co.x < -0.24 or co.x > 0.21: w = 0.0
        return Vector((co.x, co.y * (1 + 0.30 * w), co.z + max(0.0, co.z - 0.012) * 0.50 * w))
    def flat(co):                                   # shape key 'q_flat': pressed flat against the ground (hiding, no shadow)
        w = max(0.0, 1.0 - ((co.x + 0.03) / 0.30) ** 2) if -0.30 < co.x < 0.30 else 0.0
        return Vector((co.x, co.y * (1 + 0.08 * w), 0.004 + max(0.0, co.z - 0.004) * (1 - 0.42 * w) if co.z > 0.004 else co.z))
    head_extra = [e for e in extra if e[0].name.startswith((name + '_horn', name + '_jawspike', name + '_tongue'))]
    ride = [e[0] for e in extra if e not in head_extra]
    ao = make_rig(name, parts, zone, pal, B, Lg,
                  dict(eye=eye, eye_r=0.0135, iris='#c8a45c', pupil='round', look=0.25, brows=True, brow_gain=0.8, brow_thick=0.24, mouth=mouth),
                  head_extra, col=col, res=0.0045, body_keys={'q_puff': puff, 'q_flat': flat},
                  meta=dict(family='rodent', preset=preset, stride=0.13 * p['scale'], lift=0.018, swim_depth=hz * p['scale'], tail='thin', clear=0.004))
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
