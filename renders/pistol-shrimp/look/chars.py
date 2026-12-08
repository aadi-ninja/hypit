# Pistol shrimp Short cast (units = cm, head toward +x, built from aadi's refs in pistol-shrimp/refs/aadi):
#   shrimp(): tiger pistol shrimp Alpheus bellulus (ref 01: cream body, rust-brown band on every tail segment, orange-brown
#             blotches on the carapace, leopard-blotched claws, see-through bluish legs with yellow joints, blue-edged tail fan,
#             long orange antennae, eyes hidden under the hood). One big snapping claw (her right) + one slender small claw.
#   goby():   yellow watchman goby Cryptocentrus cinctus (refs 06-09: lemon yellow, small pale-blue spots with a blue rim,
#             blue fin edges, big eyes high on the head, big mouth, tall first dorsal, rounded tail)
#   eel():    spotted snake eel Myrichthys maculosus (refs 10-11: cream-white with big round black spots, yellow-tinged head,
#             pointed snout, tube nostrils, no tail fin)
import bpy, math
from mathutils import Vector, Euler
import pslib as P
from pslib import tube, fan, ball, eye, pattern, _uv, _sep, _math, _mix, _vor, _step, warp, vscale, rgb
from lib3 import toon

def _group(name, objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    g = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(g)
    for o in objs:
        if o.parent is None: o.parent = g
    g.location = loc; g.rotation_euler = rot; g.scale = (scale,) * 3
    return g

# ------------------------------------------------------------------ materials
def shrimp_body_mat():
    def mk(nt):
        uv = _uv(nt); S = _sep(nt, uv); u = S[0]
        ob = _uv(nt, 'Object')
        uw = _math(nt, 'ADD', u, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', P._noise(nt, ob, 5.0), 0.5), 0.12))
        a = _math(nt, 'FRACT', _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', uw, 0.30), 0.37))
        tail = _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', u, 0.32), _math(nt, 'LESS_THAN', u, 2.45))
        band = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', a, 0.38), _math(nt, 'LESS_THAN', a, 0.86)), tail)
        seam = _math(nt, 'MULTIPLY', _math(nt, 'LESS_THAN', a, 0.07), tail)          # inked segment joint
        car = _math(nt, 'GREATER_THAN', uw, 2.45)
        blot = _step(nt, _vor(nt, warp(nt, vscale(nt, ob, (2.6, 3.2, 3.2)), 0.35, 3.0), 1.0), 0.36, 0.02)
        rear = _math(nt, 'MULTIPLY', car, _math(nt, 'LESS_THAN', uw, 2.72))
        c = _mix(nt, band, rgb('#f1e4d6'), rgb('#b9532a'))
        c = _mix(nt, seam, c, rgb('#5c2818'))
        c = _mix(nt, _math(nt, 'MULTIPLY', car, blot), c, rgb('#cc6a31'))
        c = _mix(nt, rear, c, rgb('#a2462a'))
        return c
    return pattern('shrimp_body', mk)

def claw_mat(name='claw', spot='#9e4a2a', base='#f2e3cf', scale=2.2):
    def mk(nt):
        ob = _uv(nt, 'Object')
        bl = _step(nt, _vor(nt, warp(nt, vscale(nt, ob, (scale, scale * 1.2, scale * 1.2)), 0.4, 2.5), 1.0), 0.34, 0.02)
        return _mix(nt, bl, rgb(base), rgb(spot))
    return pattern(name, mk)

def legs_mat():
    def mk(nt):
        u = _sep(nt, _uv(nt))[0]
        j = _math(nt, 'LESS_THAN', _math(nt, 'FRACT', _math(nt, 'DIVIDE', u, 0.55)), 0.2)
        return _mix(nt, j, rgb('#bcd8f0'), rgb('#efd47a'))
    return pattern('legs', mk)

def fin_mat(name, base, edge, ray='#00000000', edge_at=0.78, base_col=None, nrays=0, raycol=None):
    def mk(nt):
        S = _sep(nt, _uv(nt)); u, v = S[0], S[1]
        c = rgb(base) if base_col is None else None
        c = _mix(nt, 0.0, rgb(base), rgb(base))
        if nrays:
            r = _math(nt, 'LESS_THAN', _math(nt, 'FRACT', _math(nt, 'MULTIPLY', u, nrays)), 0.12)
            c = _mix(nt, _math(nt, 'MULTIPLY', r, _math(nt, 'GREATER_THAN', v, 0.1)), c, rgb(raycol))
        if base_col:
            c = _mix(nt, _math(nt, 'LESS_THAN', v, 0.22), c, rgb(base_col))
        c = _mix(nt, _step(nt, _math(nt, 'MULTIPLY', v, -1.0), -edge_at, 0.01), c, rgb(edge))
        return c
    return pattern(name, mk)

def goby_mat():
    def mk(nt):
        ob = _uv(nt, 'Object'); S = _sep(nt, ob)
        d = _vor(nt, vscale(nt, ob, (1.9, 1.9, 1.9)), 1.0, rand=0.85)
        c = _mix(nt, _step(nt, S[2], -0.42, 0.06), rgb('#ffd51c'), rgb('#ffe678'))
        c = _mix(nt, _math(nt, 'MULTIPLY', _step(nt, d, 0.165, 0.004), _math(nt, 'GREATER_THAN', S[0], -3.4)), c, rgb('#3d79c9'))
        c = _mix(nt, _math(nt, 'MULTIPLY', _step(nt, d, 0.12, 0.004), _math(nt, 'GREATER_THAN', S[0], -3.4)), c, rgb('#a8e2ff'))
        return c
    return pattern('goby_body', mk)

def eel_mat(L):
    def mk(nt):
        uv = _uv(nt); S = _sep(nt, uv); u = S[0]
        d = _vor(nt, warp(nt, vscale(nt, uv, (0.36, 0.36, 0.36)), 0.12, 0.5), 1.0, rand=0.7)
        head = _step(nt, _math(nt, 'MULTIPLY', u, -1.0), -(L - 4.8), 0.05)   # hard head band (Lockopia look bar b: no airbrush gradients)
        r = _math(nt, 'SUBTRACT', 0.33, _math(nt, 'MULTIPLY', head, 0.06))
        sp = _step(nt, _math(nt, 'SUBTRACT', d, r), 0.0, 0.004)
        c = _mix(nt, head, rgb('#f4f1e6'), rgb('#f0e49a'))
        sp = _math(nt, 'MULTIPLY', sp, _math(nt, 'SUBTRACT', 1.0, head))           # no spots on the yellow head (read as a double eye)
        c = _mix(nt, sp, c, rgb('#1d1b21'))
        return c
    return pattern('eel_body', mk)

# ------------------------------------------------------------------ tiger pistol shrimp
def shrimp(name='shrimp', loc=(0, 0, 0), rot=(0, 0, 0), claw_open=0.0, scale=1.0, minor_open=0.0):
    """~4.6 cm body. Ground at z = -0.62 (feet). Returns dict(root, dactyl, ...). claw_open in degrees (cocked: ~70)"""
    O = []; BODY = shrimp_body_mat(); CL = claw_mat(); TIP = toon('claw_tip', '#e9843f'); LEG = legs_mat()
    ANT = toon('antenna', '#dc6f36')
    body = tube(name + '_body', [(-2.45, 0, -0.22), (-1.8, 0, -0.06), (-1.0, 0, 0.05), (0.0, 0, 0.09), (1.0, 0, 0.09), (1.7, 0, 0.03), (2.08, 0, -0.04)],
                [(0.2, 0.16), (0.32, 0.29), (0.42, 0.39), (0.5, 0.47), (0.53, 0.5), (0.4, 0.36), (0.09, 0.07)], BODY, ring=28, ink=0.035)
    O.append(body)
    # tail fan: telson + two uropod blades per side, blue edge, rust band at the base (ref 01)
    FAN = P.fin_mat if False else None
    TF = fin_mat('tailfan', '#e4ecf5', '#3f63d6', edge_at=0.74, base_col='#ad4f2a')
    c0 = Vector((-2.42, 0, -0.24))
    def arc(a0, a1, r, n=4):
        return [tuple(c0 + Vector((-r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), -0.05 - 0.04 * abs(a) / 60))) for a in [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]]
    def basel(y0, y1): return [(-2.42, y0, -0.24), (-2.42, (y0 + y1) / 2, -0.24), (-2.42, y1, -0.24)]
    O.append(fan(name + '_telson', basel(-0.1, 0.1), arc(-12, 12, 1.0), TF, thick=0.03, ink=0.02))
    for sgn in (1, -1):
        O.append(fan(name + '_uro_in%d' % sgn, basel(0.05 * sgn, 0.16 * sgn), arc(14 * sgn, 36 * sgn, 1.05), TF, thick=0.03, ink=0.02))
        O.append(fan(name + '_uro_out%d' % sgn, basel(0.12 * sgn, 0.22 * sgn), arc(38 * sgn, 64 * sgn, 1.0), TF, thick=0.03, ink=0.02))
    # eyes peek from under the clear hood (they are there, just covered)
    for sgn in (1, -1):
        O += eye(name + '_eye%d' % sgn, (1.9, 0.16 * sgn, 0.0), 0.12, look=(1, 0.5 * sgn, 0.1), ink=0.015)
    # walking legs: 4 pairs, sprawled, feet on the ground
    for i, (x, dx) in enumerate(((1.35, 0.3), (0.95, 0.12), (0.55, -0.1), (0.15, -0.3))):
        for sgn in (1, -1):
            O.append(tube('%s_leg%d%d' % (name, i, sgn), [(x, 0.3 * sgn, -0.3), (x + dx, 0.85 * sgn, 0.12), (x + dx * 1.7, 1.25 * sgn, -0.25), (x + dx * 2.2, 1.42 * sgn, -0.6)],
                          [0.05, 0.045, 0.035, 0.02], LEG, ring=10, sub=4, ink=0.014, subsurf=0))
    # big snapping claw (her right = -y). Palm laterally flattened, dactyl hinged at the top front.
    yb = -0.8
    O.append(tube(name + '_arm', [(1.5, -0.3, -0.22), (1.95, -0.6, -0.3), (2.35, yb, -0.24)], [0.11, 0.14, 0.17], CL, ring=14, ink=0.025))
    palm = tube(name + '_palm', [(2.25, yb, -0.14), (2.8, yb, -0.1), (3.45, yb - 0.02, -0.06), (4.0, yb - 0.02, -0.1)],
                [(0.24, 0.3), (0.34, 0.5), (0.36, 0.56), (0.3, 0.46)], CL, ring=28, ink=0.035)
    O.append(palm)
    O.append(tube(name + '_pollex', [(3.95, yb - 0.02, -0.34), (4.3, yb - 0.02, -0.38), (4.62, yb - 0.02, -0.32)], [(0.16, 0.17), (0.12, 0.12), (0.05, 0.05)], TIP, ring=16, ink=0.022))
    hinge = Vector((3.95, yb - 0.02, 0.14))
    dac = tube(name + '_dactyl', [(0, 0, 0), (0.38, 0, 0.0), (0.66, 0, -0.14), (0.74, 0, -0.34)], [(0.17, 0.2), (0.15, 0.17), (0.1, 0.1), (0.05, 0.05)], TIP, ring=16, ink=0.022)
    dac.location = hinge; dac.rotation_euler = (0, -math.radians(claw_open), 0); O.append(dac)
    # small claw (left = +y): slender, long thin fingers
    ys = 0.56
    O.append(tube(name + '_arm2', [(1.5, 0.3, -0.22), (1.9, 0.48, -0.24), (2.2, ys, -0.2)], [0.08, 0.09, 0.1], CL, ring=12, ink=0.02))
    O.append(tube(name + '_palm2', [(2.15, ys, -0.16), (2.5, ys + 0.02, -0.13), (2.85, ys + 0.03, -0.14)], [(0.1, 0.13), (0.14, 0.18), (0.11, 0.13)], CL, ring=16, ink=0.025))
    O.append(tube(name + '_pollex2', [(2.82, ys + 0.03, -0.22), (3.15, ys + 0.03, -0.24), (3.45, ys + 0.03, -0.22)], [0.06, 0.045, 0.02], TIP, ring=10, ink=0.015))
    d2 = tube(name + '_dactyl2', [(0, 0, 0), (0.32, 0, 0.0), (0.6, 0, -0.07)], [0.06, 0.045, 0.02], TIP, ring=10, ink=0.015)
    d2.location = (2.85, ys + 0.03, -0.07); d2.rotation_euler = (0, math.radians(8 - minor_open), 0); O.append(d2)
    # antennae (long, orange) + antennules (short, forked)
    for sgn in (1, -1):
        O.append(tube('%s_ant%d' % (name, sgn), [(2.0, 0.1 * sgn, 0.02), (2.8, 0.35 * sgn, 0.38), (4.0, 0.95 * sgn, 0.55), (5.6, 1.7 * sgn, 0.25), (6.6, 2.3 * sgn, -0.1)],
                      [0.035, 0.03, 0.022, 0.015, 0.008], ANT, ring=8, sub=6, ink=0.01, subsurf=0))
        for k, (dy, dz) in enumerate(((0.1, 0.25), (0.25, 0.05))):
            O.append(tube('%s_aul%d%d' % (name, sgn, k), [(2.02, 0.06 * sgn, 0.04), (2.55, (0.12 + dy * 0.5) * sgn, 0.12 + dz), (3.15, (0.15 + dy) * sgn, 0.2 + dz)],
                          [0.03, 0.022, 0.01], ANT, ring=8, sub=5, ink=0.008, subsurf=0))
    root = _group(name, O, loc, rot, scale)
    return dict(root=root, dactyl=dac, objs=O, ground=-0.62, hinge=hinge)

# ------------------------------------------------------------------ yellow watchman goby
def goby(name='goby', loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, dorsal_up=1.0):
    """~8.5 cm incl. tail. Resting on its pelvic disc, ground at z = -1.3"""
    O = []; B = goby_mat()
    xs = [-4.3, -3.7, -2.5, -1.0, 0.5, 2.0, 3.2, 3.95, 4.35]
    zs = [-0.05, -0.02, 0.0, 0.03, 0.05, 0.07, 0.05, -0.04, -0.12]
    rs = [(0.12, 0.3), (0.22, 0.45), (0.38, 0.62), (0.55, 0.8), (0.68, 0.92), (0.78, 0.98), (0.8, 0.95), (0.6, 0.7), (0.22, 0.26)]
    O.append(tube(name + '_body', [(x, 0, z) for x, z in zip(xs, zs)], rs, B, ring=32, ink=0.045))
    def surf(x, ang, k=1.0):
        i = max(0, min(len(xs) - 2, next((j for j in range(len(xs) - 1) if xs[j + 1] >= x), len(xs) - 2))); t = (x - xs[i]) / (xs[i + 1] - xs[i])
        ry = rs[i][0] + (rs[i + 1][0] - rs[i][0]) * t; rz = rs[i][1] + (rs[i + 1][1] - rs[i][1]) * t; z = zs[i] + (zs[i + 1] - zs[i]) * t
        return (x, ry * k * math.cos(ang), z + rz * k * math.sin(ang))
    # big mouth line from the snout back under the eye
    MO = toon('goby_mouth', '#6b3d10')
    mp = [surf(3.3, math.radians(-160), 1.0), surf(3.9, math.radians(-158), 1.0), surf(4.3, math.radians(-150), 0.98), surf(4.42, math.radians(-90), 0.6),
          surf(4.3, math.radians(-30), 0.98), surf(3.9, math.radians(-22), 1.0), surf(3.3, math.radians(-20), 1.0)]
    O.append(tube(name + '_mouth', mp, [0.04, 0.05, 0.05, 0.05, 0.05, 0.05, 0.04], MO, ring=8, subsurf=0))
    # gill-cover line (inner ink)
    for sgn in (1, -1):
        O.append(tube('%s_gill%d' % (name, sgn), [surf(2.6, math.radians(90 - 50 * sgn) if sgn > 0 else math.radians(-90 - 50 * sgn), 1.0), surf(2.4, 0.0 if sgn > 0 else math.pi, 1.0), surf(2.55, math.radians(-40) if sgn > 0 else math.radians(-140), 1.0)], [0.03, 0.03, 0.03], toon('goby_line', '#b07c0c'), ring=8, subsurf=0))
        O += eye('%s_eye%d' % (name, sgn), (3.45, 0.38 * sgn, 0.76), 0.27, look=(0.5, 0.85 * sgn, 0.15), iris='#d7e04a', ink=0.03)
    FIN = fin_mat('goby_fin', '#ffd51c', '#4766dc', edge_at=0.8, nrays=7, raycol='#f0b50f')
    FIN2 = fin_mat('goby_fin2', '#ffd51c', '#4766dc', edge_at=0.84, nrays=12, raycol='#f0b50f')
    k = dorsal_up
    O.append(fan(name + '_d1', [(1.9, 0, 0.98), (1.4, 0, 1.01), (0.9, 0, 1.0), (0.4, 0, 0.98)],
                 [(1.9 - 0.2 * k, 0, 0.98 + 0.95 * k), (1.35 - 0.2 * k, 0, 1.0 + 1.35 * k), (0.8 - 0.2 * k, 0, 1.0 + 1.2 * k), (0.35 - 0.3 * k, 0, 0.98 + 0.35 * k)], FIN, thick=0.04, ink=0.025))
    O.append(fan(name + '_d2', [(0.1, 0, 0.96), (-1.0, 0, 0.85), (-2.2, 0, 0.66), (-3.3, 0, 0.42)],
                 [(0.0, 0, 1.75), (-1.1, 0, 1.75), (-2.4, 0, 1.55), (-3.65, 0, 0.98)], FIN2, nu=14, thick=0.04, ink=0.025))
    O.append(fan(name + '_anal', [(-0.4, 0, -0.85), (-1.4, 0, -0.74), (-2.4, 0, -0.58), (-3.3, 0, -0.38)],
                 [(-0.6, 0, -1.25), (-1.6, 0, -1.2), (-2.7, 0, -1.08), (-3.65, 0, -0.75)], FIN2, nu=12, thick=0.04, ink=0.025))
    O.append(fan(name + '_tail', [(-4.05, 0, 0.32), (-4.3, 0, 0.0), (-4.05, 0, -0.32)],
                 [(-4.9, 0, 1.0), (-5.7, 0, 0.75), (-6.05, 0, 0.0), (-5.7, 0, -0.72), (-4.9, 0, -0.95)], fin_mat('goby_tail', '#ffd51c', '#5a4fd8', edge_at=0.8, nrays=10, raycol='#f0b50f'), nu=14, thick=0.04, ink=0.025))
    for sgn in (1, -1):
        O.append(fan('%s_pec%d' % (name, sgn), [(2.55, 0.74 * sgn, 0.05), (2.55, 0.76 * sgn, -0.25), (2.5, 0.72 * sgn, -0.55)],
                     [(1.5, 1.05 * sgn, 0.35), (1.15, 1.2 * sgn, -0.25), (1.5, 1.08 * sgn, -0.85)], fin_mat('goby_pec', '#ffe35a', '#4766dc', edge_at=0.86, nrays=9, raycol='#f2c21a'), thick=0.03, ink=0.02))
    O.append(fan(name + '_pelvic', [(2.75, -0.38, -0.82), (2.8, 0, -0.9), (2.75, 0.38, -0.82)],
                 [(1.85, -0.5, -1.27), (1.55, 0, -1.3), (1.85, 0.5, -1.27)], fin_mat('goby_pel', '#ffe35a', '#4766dc', edge_at=0.85), thick=0.03, ink=0.02))
    root = _group(name, O, loc, rot, scale)
    return dict(root=root, objs=O, ground=-1.3)

# ------------------------------------------------------------------ spotted snake eel
def eel(name='eel', loc=(0, 0, 0), rot=(0, 0, 0), path=None, r=1.55, head_up=3.0, scale=1.0, mouth_open=0.0):
    """~100 cm. path: control points tail -> snout tip (default: an S on the sand, head lifted head_up cm)"""
    if path is None:
        path = []
        for i in range(13):
            t = i / 12
            path.append((-48 + 96 * t, 13 * math.sin(2 * math.pi * 1.05 * t + 0.4) * (0.4 + 0.6 * t), r * 0.9 + head_up * max(0.0, (t - 0.8) / 0.2) ** 2))
    L = sum((Vector(path[i + 1]) - Vector(path[i])).length for i in range(len(path) - 1))
    n = len(path)
    radii = []
    for i in range(n):
        t = i / (n - 1)
        rr = r * min(1.0, (t / 0.25) ** 0.6 * 0.9 + 0.1) if t < 0.25 else r
        radii.append(max(rr, 0.12))
    # snout: taper over the last few cm (append fine points along the last direction)
    a, b = Vector(path[-2]), Vector(path[-1]); dvec = (b - a).normalized()
    pts = [tuple(p) for p in path[:-1]] + [tuple(b), tuple(b + dvec * 2.2), tuple(b + dvec * 3.6 + Vector((0, 0, -0.25))), tuple(b + dvec * 4.6 + Vector((0, 0, -0.45)))]
    radii = radii[:-1] + [r * 0.95, (r * 0.8, r * 0.8), (r * 0.5, r * 0.48), (0.22, 0.2)]
    L += 4.6
    O = [tube(name + '_body', pts, radii, eel_mat(L), ring=28, sub=6, ink=0.12)]
    tip = b + dvec * 4.6 + Vector((0, 0, -0.45)); side = dvec.cross(Vector((0, 0, 1))).normalized()
    for sgn in (1, -1):
        O += eye('%s_eye%d' % (name, sgn), tuple(b + dvec * 1.9 + side * (1.0 * sgn) + Vector((0, 0, 0.78))), 0.4, look=tuple(side * sgn + dvec * 0.6), iris='#d9c75a', ink=0.04)
        nb = b + dvec * 4.2 + side * (0.18 * sgn) + Vector((0, 0, -0.55))
        O.append(tube('%s_nost%d' % (name, sgn), [tuple(nb), tuple(nb + Vector((0, 0, -0.38)) + dvec * 0.08)], [0.09, 0.07], toon('eel_nost', '#efe39b'), ring=8, subsurf=0, ink=0.02))
        O.append(tube('%s_mouth%d' % (name, sgn), [tuple(b + dvec * 4.45 + Vector((0, 0, -0.6))), tuple(b + dvec * 3.4 + side * (0.62 * sgn) + Vector((0, 0, -0.7))), tuple(b + dvec * 1.8 + side * (1.1 * sgn) + Vector((0, 0, -0.6))), tuple(b + dvec * 0.6 + side * (1.38 * sgn) + Vector((0, 0, -0.45)))],
                      [0.06, 0.07, 0.07, 0.05], toon('eel_mouth', '#3b2f2a'), ring=8, subsurf=0))
    root = _group(name, O, loc, rot, scale)
    return dict(root=root, objs=O, head=b, dir=dvec, tip=tip)
