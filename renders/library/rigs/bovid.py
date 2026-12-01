# Generic BOVID base rig (wild goats: Siberian ibex, Alpine ibex, markhor-ish; domestic goat), built for the mountain goat short.
#   build('ibex'|'ibex_kid'|'goat', name=None, **params) -> armature object (rig['rigmeta'] holds legs/ik/mouth for motion/)
# params: eye (size), brows (True), height (leg/shoulder scale), length, girth, head, snout, ear, horn ('short'|'long'|'none'), horn_len,
#         beard (bool), palette [coat, pale (belly/muzzle/rump), dark (leg stripes, back stripe), nose, hoof], scale, iris
# Anatomy that the story explains is modelled on the rig itself and readable at Shorts size:
#   - cloven hooves: a dedicated hoof model per foot (hoof_mesh): two split toes with a V cleft, a hard dark rim wall and a
#     pale soft pad (heel bulbs + a pale sole lip), parented to the foot bone
#   - dewclaws: two small dark claws at the back of every leg, just above the hoof (dewclaw_mesh)
#   - beard: a short tapered tuft under the chin, a little darker than the coat (beard_mesh)
#   - eyes: amber iris with a horizontal bar pupil
import bpy, math
from rigbase import make_rig, set_expression, tuft_mesh
from common import toon, outline, prim
from mathutils import Vector
PRESETS = {
    # female Siberian ibex: warm tan-brown coat, pale belly and muzzle, dark leg fronts, short back-curved horns
    'ibex':     dict(height=0.96, length=0.98, girth=1.14, head=1.0, snout=1.0, ear=1.0, horn='short', horn_len=1.1, beard=True,
                     palette=['#c98a4e', '#f3e4c8', '#6b4227', '#2a1d16', '#2b221c'], scale=1.0, iris='#e0a330', eye=1.85),
    # kid: big head, short body, long legs, no horns yet (tiny buds), lighter coat
    'ibex_kid': dict(height=0.62, length=0.62, girth=0.78, head=1.22, snout=0.82, ear=0.8, horn='buds', horn_len=0.5, beard=False,
                     palette=['#dcae78', '#f8ecd6', '#8a5a36', '#2a1d16', '#3a2c22'], scale=1.0, iris='#e0a330', eye=2.05),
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
        u = i / n; rr = r0 * (1 - 0.85 * u) * (1 + (0.24 * max(0.0, math.sin(u * math.pi * 9)) if kind != 'buds' else 0.0))   # ridges (clearly visible)
        vs.append([bm.verts.new(Vector(root) + p + (n1 * math.cos(2 * math.pi * j / ring) + n2 * math.sin(2 * math.pi * j / ring)) * rr) for j in range(ring)])
    for i in range(n):
        for j in range(ring): bm.faces.new((vs[i][j], vs[i][(j + 1) % ring], vs[i + 1][(j + 1) % ring], vs[i + 1][j]))
    bm.faces.new(list(reversed(vs[0]))); tip = bm.verts.new(Vector(root) + pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.004)
    for j in range(ring): bm.faces.new((vs[n][j], vs[n][(j + 1) % ring], tip))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); me.materials.append(toon('horn' + color, color))
    outline(ob, 0.0035); return ob

def _two_mat_mesh(name, verts, faces, mat_idx, mats, col, ink=0.003, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for m in mats: me.materials.append(m)
    for pl, k in zip(me.polygons, mat_idx): pl.material_index = k; pl.use_smooth = smooth
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); outline(ob, ink); return ob

def hoof_mesh(name, c, rim='#2b221c', pad='#dccbb2', col=None, size=1.0):
    """a rounded cartoon cloven hoof at c=(x, y) on the ground (x forward): two smooth rounded wedge toes with a clear V gap
    between them, a dark hard rim (the outer wall), a pale soft pad underneath and pale heel bulbs at the back"""
    from rigbase import blob_mesh, paint_zones
    x0, y0 = c; parts = []
    for k in (-1, 1):
        yy = y0 + k * 0.0135 * size
        parts += [('ell', (x0 + 0.010 * size, yy + k * 0.002, 0.022 * size), (0.030 * size, 0.0118 * size, 0.024 * size)),   # toe body (tall: reaches up into the fetlock)
                  ('ell', (x0 + 0.030 * size, yy + k * 0.005, 0.010 * size), (0.016 * size, 0.0085 * size, 0.011 * size)),  # rounded tip, splayed out
                  ('ell', (x0 - 0.016 * size, yy, 0.012 * size), (0.012 * size, 0.0105 * size, 0.012 * size))]             # heel bulb
    parts += [('ell', (x0 - 0.004 * size, y0, 0.044 * size), (0.027 * size, 0.025 * size, 0.014 * size))]               # coronet: joins the hoof to the leg, no gap
    parts += [('sub', (x0 + 0.032 * size, y0, 0.016 * size), (0.028 * size, 0.0028 * size, 0.03 * size))]                  # the V cleft (front toes only)
    ob = blob_mesh(name, parts, 0.0014 * size, col)
    def zone(x, y, z, nz):
        if x < x0 - 0.017 * size and z < 0.02 * size: return 1                         # heel bulbs
        return 0                                                                      # hard rim / wall: dark, all round the sole
    paint_zones(ob, zone, [rim, pad]); outline(ob, 0.0018)
    # soft rubbery pads: one smooth cushion under each toe, set inside the dark rim (own fine mesh + soft pink-cream toon)
    pp = []
    for k in (-1, 1):
        yy = y0 + k * 0.0135 * size
        pp += [('ell', (x0 + 0.006 * size, yy + k * 0.001, 0.0009 * size), (0.0205 * size, 0.0074 * size, 0.0046 * size))]
    po = blob_mesh(name + '_pad', pp, 0.0007 * size, col)
    po.data.materials.append(toon('hoofpad', '#efc3b3')); outline(po, 0.0007)
    sk = po.shape_key_add(name='Basis'); sq = po.shape_key_add(name='squash', from_mix=False)       # pad flattens and spreads under weight
    for i, v in enumerate(po.data.vertices):
        x, y, z = v.co; w = max(0.0, 1 - (z + 0.004 * size) / (0.0095 * size)); kk = 1 if y > y0 else -1; yy = y0 + kk * 0.0135 * size
        sq.data[i].co = (x0 + 0.006 * size + (x - x0 - 0.006 * size) * (1 + 0.12 * w), yy + (y - yy) * (1 + 0.16 * w), z + 0.0026 * size * w)
    po['pad_of'] = ob.name; ob['pad'] = po.name
    return ob

def _old_hoof_mesh(name, c, rim='#2b221c', pad='#dccbb2', col=None, size=1.0):
    """one cloven hoof centred at c=(x, y) on the ground (x forward): two toes, each a pointed D-shaped hard wall (dark rim)
    with a flat inner face along the cleft, the toes spreading into a V at the front; pale soft heel bulbs at the back and a
    pale pad lip all round the sole"""
    V, F, K = [], [], []; n = 18
    H = [0.0, 0.004, 0.010, 0.019, 0.029, 0.039, 0.046]
    for k in (-1, 1):
        base = len(V)
        for hi, t in enumerate(H):
            u = t / H[-1]; a = (0.034 - 0.015 * u) * size; b = (0.0145 - 0.005 * u) * size; cx = (0.008 - 0.32 * t) * size
            bulge = 1.0 if hi > 3 else 1.12                         # the soft heel bulb swells out at the bottom
            if hi == 0: a *= 0.93; b *= 0.9                          # sole slightly inset
            for i in range(n):
                ph = 2 * math.pi * i / n; x = a * math.cos(ph); y = b * math.sin(ph)
                if x > 0: y *= 1 - 0.72 * (x / a) ** 2                   # pointed toe tip
                else: x *= bulge; y *= bulge if hi <= 3 else 1.0
                if y * k < 0: y *= 0.42                                  # flat inner wall along the cleft
                ang = k * 0.2 * (1 - 0.4 * u)                           # toes splay apart at the front: the V gap
                xr = (x + a) * math.cos(ang) - y * math.sin(ang) - a; yr = (x + a) * math.sin(ang) + y * math.cos(ang)
                V.append((c[0] + cx + xr, c[1] + k * (0.0022 * size + 0.42 * b) + yr, t * size))
        for hi in range(len(H) - 1):
            for i in range(n):
                a_ = base + hi * n + i; b_ = base + hi * n + (i + 1) % n
                F.append((a_, b_, b_ + n, a_ + n))
                ph = 2 * math.pi * (i + 0.5) / n
                soft = hi == 0 or (math.cos(ph) < -0.55 and hi <= 3)     # sole lip + heel bulb = pale pad
                K.append(1 if soft else 0)
        F.append(tuple(base + i for i in range(n))[::-1]); K.append(1)                          # sole
        F.append(tuple(base + (len(H) - 1) * n + i for i in range(n))); K.append(0)             # top (hidden in the fetlock)
    return _two_mat_mesh(name, V, F, K, [toon('hoofrim' + rim, rim), toon('hoofpad' + pad, pad)], col, ink=0.0022)

def dewclaw_mesh(name, c, col=None, color='#2b221c', size=1.0):
    """two small dark claws at the back of the leg above the hoof, pointing down and back"""
    V, F = [], []; n = 8
    for k in (-1, 1):
        root = Vector((c[0], c[1] + k * 0.0085 * size, c[2])); d = Vector((-0.55, 0.12 * k, -1.0)).normalized(); L = 0.017 * size
        t1 = d.cross(Vector((0, 1, 0))).normalized(); t2 = d.cross(t1).normalized(); b0 = len(V)
        for j, (f_, r) in enumerate(((0.0, 0.0062), (0.45, 0.0052), (0.8, 0.003))):
            for i in range(n):
                ph = 2 * math.pi * i / n; V.append(tuple(root + d * (f_ * L) + (t1 * math.cos(ph) + t2 * math.sin(ph)) * r * size))
        tip = len(V); V.append(tuple(root + d * L))
        for j in range(2):
            for i in range(n): F.append((b0 + j * n + i, b0 + j * n + (i + 1) % n, b0 + (j + 1) * n + (i + 1) % n, b0 + (j + 1) * n + i))
        for i in range(n): F.append((b0 + 2 * n + i, b0 + 2 * n + (i + 1) % n, tip))
        F.append(tuple(b0 + i for i in range(n))[::-1])
    return _two_mat_mesh(name, V, F, [0] * len(F), [toon('dewclaw' + color, color)], col, ink=0.0018)

def beard_mesh(name, root, HS, color, col=None):
    """a short tapered chin tuft: three flattened strands from one root under the chin, hanging down and a little back"""
    V, F = [], []; n = 8
    for dy, Ls, lean in ((-0.006, 0.058, -0.22), (0.0, 0.072, -0.28), (0.006, 0.058, -0.22)):
        L = Ls * HS; r0 = 0.019 * HS; b0 = len(V)
        for j in range(5):
            u = j / 4; zc = -L * u; xc = lean * L * u - 0.12 * L * u * u + 0.10 * L * u ** 3 * 2   # hangs down, tip flicks forward
            r = r0 * (1 - u) ** 0.9 + 0.0006
            for i in range(n):
                ph = 2 * math.pi * i / n
                V.append((root[0] + xc + r * math.cos(ph), root[1] + dy * HS + 0.75 * r * math.sin(ph), root[2] + zc))
        tip = len(V); V.append((root[0] + lean * L * 1.05 + 0.08 * L, root[1] + dy * HS, root[2] - L * 1.04))
        for j in range(4):
            for i in range(n): F.append((b0 + j * n + i, b0 + j * n + (i + 1) % n, b0 + (j + 1) * n + (i + 1) % n, b0 + (j + 1) * n + i))
        for i in range(n): F.append((b0 + 4 * n + i, b0 + 4 * n + (i + 1) % n, tip))
        F.append(tuple(b0 + i for i in range(n))[::-1])
    return _two_mat_mesh(name, V, F, [0] * len(F), [toon('beard' + color, color)], col, ink=0.0025)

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
                  ('ell', (0.31 * L, y, 0.068), (0.026, 0.024, 0.026)),                                  # fetlock (hoof + dewclaws: own meshes)
                  # hind leg: big thigh, gaskin angled back to the hock, slim cannon, hoof and dewclaws
                  ('ell', (-0.27 * L, y * 1.15, z(0.53)), (0.13 * L, 0.06 * G, 0.17 * Hh)),
                  ('cap', (-0.22 * L, y, z(0.42)), (-0.33 * L, y, z(0.24)), 0.042),
                  ('cap', (-0.33 * L, y, z(0.24)), (-0.31 * L, y, 0.075), 0.022),
                  ('ell', (-0.31 * L, y, 0.068), (0.026, 0.024, 0.026))]
    parts += [('cap', (-0.43 * L, 0, z(0.70)), (-0.49 * L, 0, z(0.77)), 0.028)]       # short tail, flicked up
    NP = H(0.60 + 0.15 * SN, 0, 0.892); ear_x = H(0.52, 0, 0)[0]; beard_z = H(0, 0, 0.855)[2]
    def zone(x, yy, zz, nz):
        if zz < 0.052: return 4                                                          # hooves
        if ((x - NP[0]) / (0.022 * HS)) ** 2 + (yy / (0.028 * HS)) ** 2 + ((zz - NP[2]) / (0.02 * HS)) ** 2 < 1 and x > NP[0] - 0.006 * HS: return 3   # nose pad only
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
    for s, sd in ((1, 'L'), (-1, 'R')):                # dedicated hooves (foot bones) and dewclaws (cannon bones)
        y = 0.085 * s * G
        hf_, hh_ = hoof_mesh(name + '_hoof', (0.335 * L, y), rim=p['palette'][4], col=col), hoof_mesh(name + '_hoof', (-0.285 * L, y), rim=p['palette'][4], col=col)
        extra += [(hf_, 'fp' + sd), (bpy.data.objects[hf_['pad']], 'fp' + sd), (hh_, 'hp' + sd), (bpy.data.objects[hh_['pad']], 'hp' + sd),
                  (dewclaw_mesh(name + '_dewclaw', (0.283 * L, y, 0.082), col=col, color=p['palette'][4]), 'fl' + sd),
                  (dewclaw_mesh(name + '_dewclaw', (-0.337 * L, y, 0.082), col=col, color=p['palette'][4]), 'hm' + sd)]
    # fur detail (beaver-level richness): a pale chest ruff, cheek tufts, a dark tail tuft; the kid is extra fluffy
    co, pale, dark = p['palette'][0], p['palette'][1], p['palette'][2]; kidf = preset == 'ibex_kid'
    extra.append((tuft_mesh(name + '_ruff', (0.38 * L, 0, z(0.66)), (0.5, 0, -1), 0.07 * (1.3 if kidf else 1), 0.022, pale, n=5, spread=0.9, col=col, seed=1), 'chest'))
    for s_ in (-1, 1):
        extra.append((tuft_mesh(name + '_cheek', H(0.585, s_ * 0.062, 0.905), (-0.5, s_ * 0.6, -0.6), 0.035 * HS, 0.009 * HS, co, n=3, spread=0.6, col=col, seed=2 + s_), 'head'))
    extra.append((tuft_mesh(name + '_tailtuft', (-0.49 * L, 0, z(0.77)), (-0.3, 0, 1), 0.05, 0.016, dark, n=4, spread=0.6, col=col, seed=4), 'tail1'))
    if kidf:
        extra.append((tuft_mesh(name + '_crown', H(0.55, 0, 1.02), (-0.2, 0, 1), 0.04, 0.012, co, n=4, spread=0.8, col=col, seed=5), 'head'))
        extra.append((tuft_mesh(name + '_back', (0.0, 0, z(0.77)), (0, 0, 1), 0.035, 0.014, co, n=5, spread=1.0, col=col, seed=6), 'hips'))
    if p['beard']:                                     # short chin tuft (females have one too), a little darker than the coat
        extra.append((beard_mesh(name + '_beard', H(0.665, 0, 0.884), HS, p.get('beard_color', '#a46a3a'), col=col), 'jaw'))
    if p['horn'] != 'none':
        for s in (-1, 1):
            hn = horn_mesh(name + '_horn', H(0.55, s * 0.03, 1.0), s, p['horn_len'] * HS, p['horn'], col=col)
            extra.append((hn, 'head'))
    eye = H(0.605, 0.06, 0.965); mouth = H(0.60 + 0.13 * SN, 0, 0.865)
    ao = make_rig(name, parts, zone, p['palette'], B, Lg,
                  dict(eye=eye, eye_r=0.0155 * HS * p.get('eye', 1.0), brows=p.get('brows', True), mouth=mouth, iris=p.get('iris'), pupil='bar', look=0.15, lid_line='#3a2418'),
                  extra, col=col, res=0.005,
                  meta=dict(family='bovid', preset=preset, stride=0.66 * Hh * L * p['scale'], lift=0.07 * Hh, swim_depth=z(0.55) * p['scale'], tail='short'))
    ao.scale = (p['scale'],) * 3
    return ao
