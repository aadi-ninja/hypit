# Camel "build a camel from scratch" cast (2026-12-07, look board gate). Real scale in metres via ao.scale.
#   camel(name)    -> armature: one-hump dromedary (Camelus dromedarius), shoulder ~1.9 m, hump top ~2.15 m.
#                    Built at unit scale (shoulder = 1.0), ao.scale = 1.9.
#                    Story parts modelled so each "upgrade" can be shown on its own:
#                      wide leathery two-toed foot pads (sand shoe), long legs (stilts), thick wool on back/hump (sun shield),
#                      slit nostrils (sand guard: shape key 'q_nose_shut'), double row of long lashes, thick split lips
#                      (thorn-proof mouth), one hump (shape key 'q_hump_empty' = flat, drooping hump),
#                      ribs showing (shape key 'q_skinny').
#   ancestor(name) -> armature: Protylopus-like first camelid (Eocene, ~0.8 m incl. tail): short legs, four small toes,
#                    no hump, slim forest leaf-eater, warm brown with pale belly (aadi ref 01).
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (os.path.join(R, 'library'), os.path.join(R, 'library', 'rigs'), os.path.join(R, 'beaver-v3', 'src')):
    if p not in sys.path: sys.path.insert(0, p)
from rigbase import make_rig, set_expression, tuft_mesh, blob_mesh, paint_zones
from common import toon, outline, prim, srgb

# dromedary (aadi refs 02/03/05/06): warm sandy tan coat, paler cream legs/belly/muzzle, darker brown wool on the hump top,
# dark grey-brown nostril slits and lip line, leathery grey-brown foot pads, near-black toenails
CPAL = ['#b0703a', '#e2bd8a', '#8e5730', '#3a2a22', '#8a6a52', '#c98c52', '#7e4f2c']
# Protylopus (aadi ref 01): warm chestnut-brown back, cream belly and throat, dark hooflets, darker back line
APAL = ['#9c6236', '#ead2a8', '#5b3820', '#2a1d16', '#2b221c', '#c08552']

def _bake(o):
    o.data.transform(Matrix.Diagonal((*o.scale, 1.0))); o.scale = (1, 1, 1); return o

def _tube(name, pts, radii, mat, col, sides=8, ink=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        n1 = t.cross(up).normalized(); n2 = t.cross(n1).normalized(); r = radii[i]
        rings.append([bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / sides) + n2 * math.sin(2 * math.pi * j / sides)) * r) for j in range(sides)])
    for i in range(len(P) - 1):
        for j in range(sides): bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); me.materials.append(mat)
    if ink: outline(ob, ink)
    return ob

def lash_mesh(name, eye, er, side, col, color='#2a1d16', rows=2, n=11, length=1.25):
    """camel eyelashes: two rows of long dark curved lashes along the upper lid (aadi ref 07), plus a short lower row"""
    rnd = random.Random(7 + side); V = []; F = []; m = 4
    for row in range(rows + 1):
        lower = row == rows; L = er * (length * (1.0 - 0.18 * row) if not lower else 0.45)
        for k in range(n if not lower else 6):
            u = (k + 0.5) / (n if not lower else 6); a = math.radians(-60 + 120 * u)             # along the lid edge, back (-x) to front (+x)
            base = Vector((er * 1.08 * math.sin(a) * 0.95, side * er * 0.55, (er * 0.95 if not lower else -er * 0.95) * math.cos(a) * 0.9))
            base.y = side * (er * 0.62 + 0.04 * er * row)
            d = Vector((0.55 * math.sin(a) + 0.2, side * 1.0, (0.25 if not lower else -0.3))).normalized()
            pts = []
            for j in range(4):
                t = j / 3; curl = Vector((0, 0, 0.45 * t * t)) * (1 if not lower else -0.6)
                pts.append(Vector(eye) + base + (d * t + curl) * L * rnd.uniform(0.8, 1.05))
            b0 = len(V)
            for j, p in enumerate(pts):
                r = er * 0.05 * (1 - 0.85 * j / 3)
                for i in range(m):
                    ph = 2 * math.pi * i / m; V.append(tuple(p + Vector((math.cos(ph) * r, 0, math.sin(ph) * r))))
            for j in range(3):
                for i in range(m): F.append((b0 + j * m + i, b0 + j * m + (i + 1) % m, b0 + (j + 1) * m + (i + 1) % m, b0 + (j + 1) * m + i))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(toon('lash' + color, color, emit=True))
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob

def camel_foot(name, c, size, col, pad='#7d6a5c', nail='#4a3a30', skin='#efd5a8'):
    """sand shoe (aadi ref 04): a broad, flat, leathery pad (19 cm across at full size) under two clearly separate
    rounded toes, each with a flat nail on its top front"""
    x0, y0 = c; s = size
    parts = [('ell', (x0 - 0.01 * s, y0, 0.012 * s), (0.068 * s, 0.062 * s, 0.014 * s)),          # the broad flat pad
             ('ell', (x0 - 0.022 * s, y0, 0.05 * s), (0.04 * s, 0.036 * s, 0.032 * s))]            # fetlock joining the leg
    for k in (-1, 1):
        parts += [('ell', (x0 + 0.032 * s, y0 + k * 0.038 * s, 0.026 * s), (0.044 * s, 0.024 * s, 0.027 * s))]   # two separate toes
    parts += [('sub', (x0 + 0.072 * s, y0, 0.034 * s), (0.068 * s, 0.016 * s, 0.05 * s))]                        # deep split between the toes
    ob = blob_mesh(name, parts, 0.0028 * s, col)
    def zone(x, y, z, nz):
        if z < 0.009 * s or nz < -0.55: return 1                    # leathery sole (grey-brown)
        return 0
    paint_zones(ob, zone, [skin, pad]); outline(ob, 0.0028 * s)
    NM = toon('camelnail', '#5e4a3c')
    nails = []
    for k in (-1, 1):
        n = prim('uv_sphere', name + '_nail', (x0 + 0.06 * s, y0 + k * 0.04 * s, 0.043 * s), (0.02 * s, 0.015 * s, 0.004 * s), NM,
                 rot=(0, math.radians(-22), 0), segments=16, ring_count=8, col=col); outline(n, 0.0008 * s); nails.append(n)
    # dark crease running down the split between the toes (reads from the front and the side)
    cr = _tube(name + '_cleft', [(x0 - 0.005 * s, y0, 0.05 * s), (x0 + 0.02 * s, y0, 0.046 * s), (x0 + 0.038 * s, y0, 0.04 * s)],
               [0.0025 * s] * 3, toon('cleftline', '#2a1a10', emit=True), col, sides=6)
    nails.append(cr)
    return ob, nails

def _sline(ao, body, name, pts, toward, bone, width, color, col, hidden=False, tag=None):
    """an ink line drawn ON the body surface: each point is ray-cast from outside toward `toward` (point or per-point list)"""
    hits = []
    for i, p in enumerate(pts):
        t = Vector(toward[i] if isinstance(toward, list) else toward); p = Vector(p); d = (t - p).normalized()
        ok, loc, nrm, _ = body.ray_cast(p, d)
        if ok: hits.append(loc + nrm * 0.003)
    if len(hits) < 2: return None
    rr = [width * (0.35 + 0.65 * math.sin(math.pi * (i + 0.5) / len(hits))) for i in range(len(hits))]
    o = _tube(name, hits, rr, toon('sline' + color, color, emit=True), col, sides=6)
    o.hide_render = hidden
    if tag: o[tag] = 1
    mw = o.matrix_world.copy(); o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_world = mw
    return o

def camel(name='camel', col=None, scale=1.9):
    col = col or bpy.data.collections.new(name)
    if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
    # ---- unit space: x forward, shoulder (withers) at z = 1.0 ----
    HX, HZ = 0.98, 1.16                                   # head centre
    parts = [('ell', (0.30, 0, 0.80), (0.24, 0.19, 0.21)),             # deep chest
             ('ell', (0.00, 0, 0.84), (0.36, 0.18, 0.18)),             # barrel
             ('ell', (-0.36, 0, 0.86), (0.19, 0.16, 0.16)),            # rump (narrow, sloping)
             ('ell', (0.32, 0, 0.66), (0.10, 0.07, 0.06)),             # chest pad (sternal callus)
             ('ell', (0.0, 0, 1.02), (0.31, 0.15, 0.20)),              # THE hump (one, centred on the back)
             ('ell', (0.02, 0, 1.17), (0.19, 0.11, 0.12)),             # hump peak, rising ~30 cm over the back
             ('ell', (0.04, 0, 1.27), (0.10, 0.07, 0.05)),
             # long S-neck: forward-down from the shoulder, then up to the head
             ('cap', (0.44, 0, 0.90), (0.66, 0, 0.88), 0.105),
             ('cap', (0.66, 0, 0.88), (0.80, 0, 0.97), 0.085),
             ('cap', (0.80, 0, 0.97), (0.88, 0, 1.11), 0.07),
             ('ell', (HX, 0, HZ), (0.10, 0.065, 0.075)),               # skull
             ('cap', (HX + 0.03, 0, HZ - 0.01), (HX + 0.17, 0, HZ - 0.05), 0.05),   # long muzzle
             ('ell', (HX + 0.18, 0, HZ - 0.075), (0.05, 0.05, 0.05)),   # big soft lips (droop)
             ('ell', (HX + 0.16, 0, HZ - 0.115), (0.045, 0.038, 0.03)),   # lower lip, hanging
             ('sub', (HX + 0.235, 0, HZ - 0.07), (0.03, 0.006, 0.03)),    # split upper lip (cleft)
             ('cap', (-0.52, 0, 0.92), (-0.56, 0, 0.62), 0.022)]          # thin tail hanging down
    FX, BX, Y = 0.34, -0.40, 0.11
    for s in (-1, 1):
        y = Y * s
        parts += [('cap', (HX - 0.075, s * 0.045, HZ + 0.05), (HX - 0.105, s * 0.058, HZ + 0.082), 0.015),     # small rounded ears, tipped back
                  # front leg: shoulder/forearm, knee callus, slim long cannon down to the pad
                  ('ell', (FX - 0.02, y * 1.05, 0.68), (0.11, 0.08, 0.16)),           # thick shoulder / upper arm
                  ('cap', (FX, y, 0.62), (FX + 0.01, y, 0.36), 0.055),
                  ('ell', (FX + 0.02, y, 0.35), (0.05, 0.048, 0.055)),         # knobby knee (with callus)
                  ('cap', (FX + 0.01, y, 0.35), (FX + 0.02, y, 0.07), 0.03),
                  # hind leg: thigh tucked high, long gaskin, hock, long cannon
                  ('ell', (BX + 0.02, y * 1.12, 0.72), (0.15, 0.078, 0.2)),           # thick thigh
                  ('cap', (BX + 0.04, y, 0.62), (BX - 0.04, y, 0.38), 0.05),
                  ('ell', (BX - 0.045, y, 0.37), (0.044, 0.044, 0.05)),          # knobby hock
                  ('cap', (BX - 0.04, y, 0.37), (BX - 0.02, y, 0.07), 0.028)]
    def zone(x, y, z, nz):
        ay = abs(y)
        if x > HX + 0.12 and z < HZ - 0.095: return 1                                                        # pale hanging lower lip and chin
        if x > HX + 0.06 and z < HZ - 0.02: return 5                                                         # lighter muzzle and upper lip
        if 0.29 < z < 0.41 and (x > FX + 0.035 or x < BX - 0.07) and ay > 0.04: return 6                     # dark knee / hock calluses
        if z < 0.40: return 5                                                                                # lighter lower legs
        if 0.25 < x < 0.42 and z < 0.66 and nz < -0.5: return 6                                              # chest callus
        if nz < -0.6 and -0.3 < x < 0.25: return 5                                                           # slightly lighter belly
        if z > 1.16 and -0.22 < x < 0.26: return 2                                                           # darker wool on the hump top
        if x < -0.5 and z < 0.75: return 2                                                                   # tail tip
        return 0
    def nose_shut(co):    # sand guard: nostrils pinch shut into thin slits (moves the nose bulge in a little)
        return co
    def skinny(co):       # hunger: flanks thin out smoothly, belly tucks up (rib lines are separate meshes: set_ribs)
        x, y, z = co
        w = max(0.0, 1 - (x / 0.42) ** 2) * max(0.0, 1 - ((z - 0.82) / 0.22) ** 2)
        co.y *= 1 - 0.12 * w
        if -0.32 < x < 0.28 and z < 0.74: co.z += 0.035 * max(0.0, 1 - (x / 0.32) ** 2)
        return co
    def hump_empty(co):   # hump used up: shrinks and flops over to one side
        x, y, z = co
        if z > 0.95 and -0.25 < x < 0.28:
            w = min(1.0, (z - 0.95) / 0.2)
            co.z = 0.95 + (z - 0.95) * (1 - 0.75 * w); co.y += 0.05 * w
        return co
    B = [('hips', (-0.40, 0, 0.88), (0.02, 0, 0.88), None), ('chest', (0.02, 0, 0.88), (0.40, 0, 0.90), 'hips'),
         ('neck', (0.44, 0, 0.90), (0.80, 0, 0.97), 'chest'), ('neck2', (0.80, 0, 0.97), (HX - 0.05, 0, HZ), 'neck'),
         ('head', (HX - 0.05, 0, HZ), (HX + 0.22, 0, HZ - 0.06), 'neck2'),
         ('jaw', (HX + 0.02, 0, HZ - 0.08), (HX + 0.2, 0, HZ - 0.115), 'head'),
         ('tail1', (-0.52, 0, 0.92), (-0.54, 0, 0.78), 'hips'), ('tail2', (-0.54, 0, 0.78), (-0.56, 0, 0.62), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = Y * s
        B += [('fu' + sd, (FX, y, 0.70), (FX + 0.012, y, 0.35), 'chest'), ('fl' + sd, (FX + 0.012, y, 0.35), (FX + 0.02, y, 0.06), 'fu' + sd),
              ('fp' + sd, (FX + 0.02, y, 0.06), (FX + 0.08, y, 0.02), 'fl' + sd),
              ('hu' + sd, (BX + 0.02, y, 0.80), (BX + 0.04, y, 0.62), 'hips'), ('hl' + sd, (BX + 0.04, y, 0.62), (BX - 0.045, y, 0.37), 'hu' + sd),
              ('hm' + sd, (BX - 0.045, y, 0.37), (BX - 0.02, y, 0.06), 'hl' + sd), ('hp' + sd, (BX - 0.02, y, 0.06), (BX + 0.04, y, 0.02), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (FX + 0.02, y, 0.06), (0.0, y, 0.35)), ('H' + sd, 'hl' + sd, 2, (BX - 0.045, y, 0.37), (0.0, y, 0.62))]
    extra = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = Y * s
        ff, fn = camel_foot(name + '_ffoot', (FX + 0.03, y), 1.0, col, pad=CPAL[4], skin=CPAL[5])
        hf, hn = camel_foot(name + '_hfoot', (BX - 0.01, y), 0.92, col, pad=CPAL[4], skin=CPAL[5])
        extra += [(ff, 'fp' + sd), (hf, 'hp' + sd)] + [(n, 'fp' + sd) for n in fn] + [(n, 'hp' + sd) for n in hn]
    # sun shield: shaggy darker wool tufts on the hump top, the shoulders and the throat (dromedary mane under the neck)
    W = CPAL[2]; Wl = CPAL[6]
    for k, (px, pz) in enumerate(((-0.16, 1.2), (-0.06, 1.29), (0.05, 1.31), (0.15, 1.25), (0.24, 1.12), (-0.25, 1.08))):
        extra.append((tuft_mesh(name + '_wool', (px, 0, pz - 0.01), (-0.35, 0, 1), 0.05, 0.028, W if k % 2 else Wl, n=6, spread=1.3, col=col, ink=0.003, seed=20 + k), 'hips' if px < 0.02 else 'chest'))
    for k, px in enumerate((0.56, 0.64, 0.72)):
        extra.append((tuft_mesh(name + '_mane', (px, 0, 0.80 + 0.05 * k), (-0.2, 0, -1), 0.06, 0.022, Wl, n=5, spread=0.9, col=col, ink=0.0025, seed=40 + k), 'neck'))
    extra.append((tuft_mesh(name + '_tailtuft', (-0.56, 0, 0.64), (0, 0, -1), 0.07, 0.02, W, n=5, spread=0.5, col=col, ink=0.0025, seed=5), 'tail2'))
    # sand guard: slit nostrils on top of the muzzle (dark grooves), set as separate meshes so they can pinch shut
    NO = toon(name + '_nostril', '#3a2a22')
    for s in (-1, 1):
        n = prim('uv_sphere', name + '_nostril', (HX + 0.212, s * 0.034, HZ - 0.03), (0.02, 0.006, 0.008), NO, rot=(s * 0.5, 0.35, s * -0.45), segments=12, ring_count=8, col=col)
        n['open'] = 1.0; extra.append((n, 'head'))
    eye = (HX + 0.025, 0.056, HZ + 0.025); er = 0.027
    for s in (-1, 1):
        extra.append((lash_mesh(name + '_lash', (eye[0], s * eye[1], eye[2]), er, s, col), 'head'))
    mouth = (HX + 0.2, 0, HZ - 0.1)
    ao = make_rig(name, parts, zone, CPAL, B, Lg,
                  dict(eye=eye, eye_r=er, brows=True, mouth=mouth, iris='#4a2c1a', pupil='round', look=0.05, lid_line='#2a1d16', brow_thick=0.42, brow_gain=1.0, brow_shapes={'calm': (1.35, 0.0, 0.15), 'happy': (1.45, 0.15, 0.5), 'determined': (1.05, -1.3, -0.15), 'scared': (1.6, 0.6, 0.45), 'sleepy': (1.2, -0.2, 0.0)},
                       lid_shapes={'calm': (0.45, 0.3, 0.0), 'scared': (0.12, 0.12, -0.35), 'determined': (1.25, 0.6, 0.75), 'happy': (0.7, 1.6, 0.0), 'sleepy': (1.6, 1.1, 0.0)}),
                  extra, col=col, res=0.006,
                  meta=dict(family='camel', preset='dromedary', stride=0.9 * scale, lift=0.1, tail='long'),
                  body_keys={'q_skinny': skinny, 'q_hump_empty': hump_empty})
    _pupils(ao); _ribs(ao, name, col); _camel_lines(ao, name, col, HX, HZ)
    ao.scale = (scale,) * 3
    set_mood(ao, 'calm')
    return ao

INK2 = '#2a1a10'
def _camel_lines(ao, name, col, HX, HZ):
    """PETOPIA-style inner lines: neck creases, hump fur strokes, elbow/thigh creases, chest line, and the mouth for each mood"""
    body = bpy.data.objects[name + '_body']; bpy.context.view_layer.update()
    for s in (-1, 1):
        for k, x in enumerate((0.58, 0.66, 0.74)):                       # neck folds (short curved strokes on the lower neck)
            _sline(ao, body, name + '_neckfold', [(x + 0.02 * j, s * 0.5, 0.76 + 0.03 * j) for j in range(4)], [(x + 0.02 * j, 0, 0.8 + 0.03 * j) for j in range(4)], 'neck', 0.004, INK2, col)
        for k, (x, z) in enumerate(((-0.14, 1.08), (-0.04, 1.13), (0.07, 1.14), (0.17, 1.08))):   # hump fur strokes
            _sline(ao, body, name + '_humpfur', [(x - 0.03 + 0.02 * j, s * 0.5, z - 0.05 + 0.035 * j) for j in range(3)], [(x, 0, z) for j in range(3)], 'hips' if x < 0.02 else 'chest', 0.0035, INK2, col)
        _sline(ao, body, name + '_elbow', [(0.27 + 0.02 * j, s * 0.5, 0.62 - 0.03 * j) for j in range(4)], (0.3, 0, 0.62), 'chest', 0.004, INK2, col)     # elbow crease
        _sline(ao, body, name + '_thigh', [(-0.28 - 0.02 * j, s * 0.5, 0.7 - 0.04 * j) for j in range(5)], (-0.36, 0, 0.66), 'hips', 0.004, INK2, col)   # stifle crease
        _sline(ao, body, name + '_flank', [(-0.2 + 0.08 * j, s * 0.5, 0.7 + 0.008 * j) for j in range(6)], (0.0, 0, 0.84), 'hips', 0.003, INK2, col)    # belly line
    # mouths (side seam of the lips, both sides + front): calm = straight closed, happy = corners up, determined = corners down, scared = open
    mz = HZ - 0.098
    shapes = {'calm': (0.0, 0.0), 'happy': (0.04, 0.0), 'determined': (-0.022, -0.006), 'scared': (0.0, 0.0)}
    for mood, (corner, mid) in shapes.items():
        pts = []; tw = []
        for j in range(9):
            u = j / 8; x = HX + 0.09 + 0.15 * u
            for s in (-1,):
                pass
            pts.append((x, -0.4, mz + corner * (1 - u) ** 2 + mid)); tw.append((x, 0, mz + corner * (1 - u) ** 2 + mid))
        for s in (-1, 1):
            P = [(p[0], s * 0.4, p[2]) for p in pts]
            o = _sline(ao, body, name + '_mouth_' + mood, P, tw, 'jaw', 0.0055 if mood == 'determined' else 0.0042, '#2a1410', col, tag='mood_' + mood)
        fr = [(HX + 0.4, 0.035 * (j - 2) / 2, mz + 0.002 + corner * 0.15 * abs(j - 2)) for j in range(5)]   # front seam under the split lip
        _sline(ao, body, name + '_mouth_' + mood, fr, [(HX + 0.1, f[1], f[2]) for f in fr], 'jaw', 0.004, '#2a1410', col, tag='mood_' + mood)
    for s in (-1, 1):
        _sline(ao, body, name + '_cheek_happy', [(HX + 0.0 + 0.025 * j, s * 0.4, HZ - 0.022 + 0.012 * math.sin(j / 3 * math.pi)) for j in range(4)], [(HX + 0.0 + 0.025 * j, 0, HZ - 0.03) for j in range(4)], 'head', 0.0038, '#2a1410', col, tag='mood_happy')
        _sline(ao, body, name + '_jaw_det', [(HX + 0.02 + 0.03 * j, s * 0.4, HZ - 0.075 - 0.006 * j) for j in range(4)], [(HX + 0.02 + 0.03 * j, 0, HZ - 0.075) for j in range(4)], 'head', 0.0038, '#2a1410', col, tag='mood_determined')
    MO = toon('mouthin', '#6a1f22', emit=True)
    o = prim('uv_sphere', name + '_mouth_open', (HX + 0.225, 0, mz - 0.006), (0.014, 0.03, 0.012), MO, segments=16, ring_count=8, col=col)
    outline(o, 0.002); o['mood_scared'] = 1; bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = 'jaw'; o.matrix_world = mw

def set_mood(ao, mood, frame=None):
    """eyes + brows (shape keys) AND the matching mouth line"""
    set_expression(ao, mood, frame=frame)
    m = mood if mood in ('happy', 'determined', 'scared') else 'calm'
    for o in ao.children_recursive:
        keys = [k for k in o.keys() if k.startswith('mood_')]
        if keys:
            o.hide_render = ('mood_' + m) not in keys
            if frame is not None: o.keyframe_insert('hide_render', frame=frame)

def _ribs(ao, name, col):
    """rib lines for the hunger beat: dark curved strokes on each flank, found by ray-casting the rest-pose body; hidden by default"""
    body = bpy.data.objects[name + '_body']; bpy.context.view_layer.update()
    RM = toon('ribline', '#7a4a28'); out = []
    for s in (-1, 1):
        for k, x in enumerate((-0.14, -0.06, 0.02, 0.10, 0.18)):
            pts = []
            for j in range(7):
                z = 0.70 + 0.03 * k * 0 + j * 0.035
                ok, loc, nrm, _ = body.ray_cast(Vector((x, s * 0.6, z)), Vector((0, -s, 0)))
                if ok: pts.append(loc + nrm * 0.004)
            if len(pts) < 4: continue
            t = _tube(name + '_rib', pts, [0.006 * (0.4 + 0.6 * math.sin(math.pi * (i + 0.5) / len(pts))) for i in range(len(pts))], RM, col, sides=6)
            t.hide_render = True; t['rib'] = 1; out.append(t)
            mw = t.matrix_world.copy(); t.parent = ao; t.parent_type = 'BONE'; t.parent_bone = 'chest'; t.matrix_world = mw
    return out

def set_ribs(ao, on=True):
    for o in ao.children_recursive:
        if o.get('rib'): o.hide_render = not on

def set_hump(ao, empty=1.0):
    """hump used up: body key q_hump_empty + wool tufts shrink into the flopped hump"""
    nm = ao.name[:-4]; kb = bpy.data.objects[nm + '_body'].data.shape_keys.key_blocks; kb['q_hump_empty'].value = empty
    for o in ao.children_recursive:
        if '_wool' in o.name: o.hide_render = empty > 0.5

def set_hunger(ao, v=1.0):
    nm = ao.name[:-4]; kb = bpy.data.objects[nm + '_body'].data.shape_keys.key_blocks; kb['q_skinny'].value = v; set_ribs(ao, v > 0.5)

def _pupils(ao):
    for o in ao.children_recursive:
        if '_pupil' in o.name: o.scale = (o.scale[0] * 1.15, o.scale[1] * 2.2, o.scale[2] * 0.85)

def ancestor(name='ancestor', col=None, scale=0.62):
    """Protylopus-like: slim, arched back, short legs, four little hooved toes, long thin tail, small head with big eyes"""
    col = col or bpy.data.collections.new(name)
    if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
    HX, HZ = 0.56, 0.60
    parts = [('ell', (0.20, 0, 0.42), (0.17, 0.11, 0.13)),            # chest
             ('ell', (-0.02, 0, 0.45), (0.22, 0.11, 0.12)),           # barrel, arched back
             ('ell', (-0.22, 0, 0.47), (0.15, 0.11, 0.12)),           # high rump (Protylopus: hind legs longer)
             ('cap', (0.30, 0, 0.46), (0.46, 0, 0.58), 0.06),          # short neck
             ('ell', (HX, 0, HZ), (0.09, 0.064, 0.072)),              # skull (big, young-looking)
             ('cap', (HX + 0.03, 0, HZ - 0.005), (HX + 0.13, 0, HZ - 0.04), 0.03),   # slim snout
             ('ell', (HX + 0.135, 0, HZ - 0.04), (0.02, 0.022, 0.02)),
             ('cap', (-0.34, 0, 0.50), (-0.47, 0, 0.42), 0.024),       # long tail, hanging in a curve
             ('cap', (-0.47, 0, 0.42), (-0.53, 0, 0.26), 0.018)]
    FX, BX, Y = 0.20, -0.24, 0.065
    for s in (-1, 1):
        y = Y * s
        parts += [('cap', (HX - 0.03, s * 0.035, HZ + 0.05), (HX - 0.07, s * 0.06, HZ + 0.11), 0.018),   # upright ears
                  ('cap', (FX, y, 0.38), (FX + 0.01, y, 0.18), 0.04),
                  ('cap', (FX + 0.01, y, 0.18), (FX + 0.02, y, 0.04), 0.026),
                  ('ell', (BX, y * 1.1, 0.42), (0.11, 0.055, 0.13)),
                  ('cap', (BX + 0.02, y, 0.34), (BX - 0.06, y, 0.18), 0.038),
                  ('cap', (BX - 0.06, y, 0.18), (BX - 0.04, y, 0.04), 0.025)]
    def zone(x, y, z, nz):
        if z < 0.035: return 3
        if x > HX + 0.12 and nz > -0.2: return 3 if x > HX + 0.145 else 1
        if nz < -0.4 and -0.3 < x < 0.5: return 1                                      # cream belly, throat
        if x > HX - 0.02 and z < HZ - 0.03: return 1                                    # cream chin
        if nz > 0.8 and -0.35 < x < 0.3 and abs(y) < 0.03: return 2                     # dark back line
        if x < -0.45 and z < 0.36: return 2                                             # dark tail tip
        if z < 0.16: return 5                                                           # lighter lower legs
        return 0
    B = [('hips', (-0.26, 0, 0.47), (0.02, 0, 0.45), None), ('chest', (0.02, 0, 0.45), (0.30, 0, 0.46), 'hips'),
         ('neck', (0.30, 0, 0.46), (0.48, 0, 0.58), 'chest'), ('head', (0.48, 0, 0.58), (HX + 0.15, 0, HZ - 0.04), 'neck'),
         ('jaw', (HX, 0, HZ - 0.04), (HX + 0.13, 0, HZ - 0.055), 'head'),
         ('tail1', (-0.34, 0, 0.50), (-0.47, 0, 0.42), 'hips'), ('tail2', (-0.47, 0, 0.42), (-0.53, 0, 0.26), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = Y * s
        B += [('fu' + sd, (FX, y, 0.38), (FX + 0.01, y, 0.18), 'chest'), ('fl' + sd, (FX + 0.01, y, 0.18), (FX + 0.02, y, 0.035), 'fu' + sd),
              ('fp' + sd, (FX + 0.02, y, 0.035), (FX + 0.06, y, 0.01), 'fl' + sd),
              ('hu' + sd, (BX, y, 0.44), (BX + 0.02, y, 0.34), 'hips'), ('hl' + sd, (BX + 0.02, y, 0.34), (BX - 0.06, y, 0.18), 'hu' + sd),
              ('hm' + sd, (BX - 0.06, y, 0.18), (BX - 0.04, y, 0.035), 'hl' + sd), ('hp' + sd, (BX - 0.04, y, 0.035), (BX, y, 0.01), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, (FX + 0.02, y, 0.035), (0.0, y, 0.18)), ('H' + sd, 'hl' + sd, 2, (BX - 0.06, y, 0.18), (0.0, y, 0.34))]
    extra = []
    HO = toon('protohoof', APAL[3])
    for s, sd in ((1, 'L'), (-1, 'R')):           # four little toes per foot, each with a tiny dark hooflet, splayed
        y = Y * s
        for (fx, bone) in ((FX + 0.022, 'fp' + sd), (BX - 0.04, 'hp' + sd)):
            for k, (dx, dy) in enumerate(((0.028, -0.012), (0.03, 0.006), (0.024, 0.022), (0.016, -0.026))):
                t = prim('uv_sphere', name + '_toe', (fx + dx * 1.2, y + dy * 1.3, 0.011), (0.02, 0.0105, 0.012), HO, rot=(0, 0, dy * 9), segments=12, ring_count=8, col=col)
                outline(t, 0.0015); extra.append((t, bone))
    extra.append((tuft_mesh(name + '_tailtuft', (-0.53, 0, 0.27), (-0.1, 0, -1), 0.05, 0.016, APAL[2], n=4, spread=0.6, col=col, ink=0.002, seed=3), 'tail2'))
    eye = (HX + 0.03, 0.052, HZ + 0.02); mouth = (HX + 0.13, 0, HZ - 0.055)
    ao = make_rig(name, parts, zone, APAL, B, Lg,
                  dict(eye=eye, eye_r=0.026, brows=True, mouth=mouth, iris='#3a2418', pupil='round', look=0.1, lid_line='#2a1d16'),
                  extra, col=col, res=0.0045, meta=dict(family='camel', preset='protylopus', stride=0.3, lift=0.04, tail='long'))
    _pupils(ao); ao.scale = (scale,) * 3
    return ao
