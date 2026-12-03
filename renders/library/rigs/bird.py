# BIRD base rig: hawks (red-tailed hawk preset, from aadi's reference photos in horned-lizard/refs).
#   build('red_tailed_hawk', name=None, col=None, **params) -> root empty (bird['birdmeta'] json; kind 'char')
# A pivot hierarchy (no armature: wings are rigid feather panels hinged at shoulder and wrist, like bru3D's birds):
#   root -> body (one smooth metaball mesh: chest, back, rump), neck -> head (+ beak, cere, eyes, lids, brows),
#   shoulder_L/R -> wing_in_L/R, wrist_L/R -> wing_out_L/R (primaries spread as separate "fingers"),
#   tailp -> tail fan, hip_L/R -> leg (feathered thigh, yellow tarsus, 4 toes with black talons; toes curl with `grip`).
# pose(bird, f, ...) keys one frame from a few readable controls (flap phase/amplitude, wing spread, legs, head look, tail fan).
# Real size: red-tailed hawk 45-65 cm long, wingspan 1.1-1.4 m. Built at real size (metres).
# Tell-tale features (refs): brown head and back, white chest with a brown streaked belly band, rufous-red upper tail,
# pale underwings with a dark leading-edge bar and dark wingtips, yellow legs and cere, dark hooked beak, amber eye, a strong
# brow ridge (fierce look).
import bpy, bmesh, math, json, os
LOOKB = bool(os.environ.get('LOOK_B'))      # look B (aadi 2026-12-03, PETOPIA ref): fine panels, scalloped feather rows, drop streaks
from mathutils import Vector, Matrix, Euler
from rigbase import blob_mesh, paint_zones, lid_mesh, brow_mesh, EXPRESSIONS
from common import toon, outline, prim

PRESETS = {
    'red_tailed_hawk': dict(scale=1.0, back='#7a4f30', head='#8c5b36', chest='#f3e9d8', streak='#6e4429', tail='#c25a2c',
                            under='#efe5d4', bar='#4a3020', tip='#2e221b', leg='#e6b83a', beak='#3a3a40', cere='#e9c64a',
                            iris='#b8742c', claw='#1c1816', mottle='#b08a62', barl='#9a8a7a', tailu='#ead6c4'),
    # aadi's reference 2026-12-03 (refs/hawk4_aadi_ferruginous_perched.jpg): rust back and coverts with dark feather centres,
    # cream chest with rust teardrop streaks, rust-barred feathered legs to the yellow feet, streaky pale head, long yellow gape,
    # pale gold eye, pale tail
    'ferruginous_hawk': dict(scale=1.0, back='#a5552e', head='#a3825f', chest='#f4e9d6', streak='#a95c33', tail='#efe4d2',
                             under='#f3ebde', bar='#5b3524', tip='#2b2220', leg='#f2be2e', beak='#46464c', cere='#f2c43a',
                             iris='#e8cd78', claw='#1a1614', mottle='#4b2b1b', barl='#b4a592', tailu='#f4eee4', thigh='#a95c33'),
}
VARIANTS = tuple(PRESETS)

def _empty(name, parent, loc, col):
    e = bpy.data.objects.new(name, None); col.objects.link(e); e.empty_display_size = 0.03
    e.parent = parent; e.location = loc; e.rotation_mode = 'XYZ'; e['kind'] = 'char'; return e

def _mesh(name, V, F, mats, col, mat_idx=None, smooth=False, ink=0.004):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for m in mats: me.materials.append(m)
    if mat_idx:
        for i, p in enumerate(me.polygons): p.material_index = mat_idx(i, p)
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['kind'] = 'char'
    if ink: outline(o, ink)
    return o

FC_PANEL = [False]
def _panel(name, pts, thick, side, colfn, M, col, camber=None, lead=0.0, ink=0.004):
    """a curved feather panel from a 2D outline (x forward, y out along the span): a finely triangulated upper surface,
    arched by camber(x, y) (an airfoil, not a flat slab), a thicker leading edge (lead m extra at the front), and a closed
    underside. colfn(x, y) -> (under_key, top_key) paints each face from the palette dict M (markings painted, not decals)."""
    bm = bmesh.new(); vs = [bm.verts.new((x, side * y, 0.0)) for x, y in pts]
    if FC_PANEL[0]:                                 # r2: concave outlines (separate primaries) need real tessellation, an n-gon fill closed the notches
        from mathutils.geometry import tessellate_polygon
        for tri in tessellate_polygon([[Vector((x, side * y, 0.0)) for x, y in pts]]):
            t_ = [vs[i] for i in tri]
            if side < 0: t_ = t_[::-1]
            try: bm.faces.new(t_)
            except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f_ in bm.faces:
            if f_.normal.z < 0: f_.normal_flip()
    else:
        f0 = bm.faces.new(vs if side > 0 else vs[::-1])
        bmesh.ops.triangulate(bm, faces=[f0])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=14 if LOOKB else 5, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    xs = [x for x, _ in pts]; xmax = max(xs)
    for v in bm.verts:
        if camber: v.co.z = camber(v.co.x, abs(v.co.y))
    top = list(bm.faces); bot = {}
    for v in list(bm.verts):
        extra = thick + lead * max(0.0, 1.0 - (xmax - v.co.x) / 0.05)
        bot[v] = bm.verts.new((v.co.x, v.co.y, v.co.z - extra))
    keys = []; K = lambda k: keys.index(k) if k in keys else (keys.append(k) or len(keys) - 1)
    for f in top:
        c = f.calc_center_median(); u, t = colfn(c.x, abs(c.y)); f.material_index = K(t)
        b = bm.faces.new([bot[v] for v in reversed(f.verts)]); b.material_index = K(u)
    for e in [e for e in bm.edges if e.is_boundary and e.verts[0] in bot]:
        a_, b_ = e.verts; c = (a_.co + b_.co) / 2; u, t = colfn(c.x, abs(c.y))
        try: q = bm.faces.new((a_, b_, bot[b_], bot[a_])); q.material_index = K(u)
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for k in keys: me.materials.append(M[k])
    for p_ in me.polygons: p_.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['kind'] = 'char'
    if ink: outline(o, ink)
    return o

def _rows(x, y, pitch=0.034, edge=0.22, wav=0.006, k=95.0):
    """look B: rows of overlapping feathers - True on the pale scalloped tip band of each row"""
    u = (x + wav * abs(math.sin(y * k))) / pitch; return (u - math.floor(u)) < edge

def _spots(x, y, f=1.0):
    return (math.sin(x * 210 * f + 1.3) * math.sin(y * 170 * f + 0.4) + 0.35 * math.sin(x * 90 + y * 130)) > 0.62

def _hexlin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]

def _mixc(a, b, t): return [a[i] + (b[i] - a[i]) * t for i in range(3)]

def _fcoat(name, cards, col, parent, nu=7, nv=5, strip=False):
    """feather coat (aadi 2026-12-03, 'add realistic feathers'): one mesh of small curved feather cards laid in overlapping
    rows. cards: (root, d, n, L, W, lift, paint) with root on the skin, d the flow direction (unit, tangent), n the skin
    normal; each card is a rounded-tipped vane, its tip lifted off the skin (lift) so the next row tucks under it.
    paint(u, v) -> linear rgb, u 0 root .. 1 tip, v -1 .. 1 across: the markings are painted per card (shaft streak,
    teardrop, bars, pale fringe), so they stay crisp at Shorts size instead of blocky vertex-zone blobs."""
    V = []; F = []; C = []
    for root, d, n, L, W, lift, paint in cards:
        b = n.cross(d).normalized(); base = len(V)
        for i in range(nu + 1):
            u = i / nu; w = W * max(0.18, math.sin(math.pi * (0.12 + 0.80 * u)) ** 0.6) if u < 1.0 else W * 0.18   # narrow quill, broad vane, rounded tip
            if strip: w = W
            for j in range(nv + 1):
                v = -1 + 2 * j / nv
                cup = 0.18 * W * v * v                                                         # vane cupped round the shaft
                p = root + d * (L * u) + b * (w * v) + n * (lift * u ** 1.4 + cup - 0.0015)
                V.append(tuple(p)); C.append(paint(u, v))
        for i in range(nu):
            for j in range(nv):
                a = base + i * (nv + 1) + j; F.append((a, a + 1, a + nv + 2, a + nv + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for p_ in me.polygons: p_.use_smooth = True
    ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(C): ca.data[i].color = (*c, 1.0)
    me.materials.append(toon('zone_' + name, use_attr=True))
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['kind'] = 'char'; o.parent = parent
    o.modifiers.new('fc_nosub', 'SUBSURF').levels = 0                                         # look B must not subdivide the coat (cards are dense already)
    o.modifiers['fc_nosub'].render_levels = 0
    return o

def _scatter(verts, spacing, keep, seed=1):
    """even-ish (Poisson-like) pick of skin points: (co, normal) with keep(co, normal) True, no two closer than spacing"""
    import random; rnd = random.Random(seed); vs = list(verts); rnd.shuffle(vs); grid = {}; out = []
    for co, nr in vs:
        if not keep(co, nr): continue
        k = (int(co.x // spacing), int(co.y // spacing), int(co.z // spacing)); ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        if (q - co).length < spacing: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: grid.setdefault(k, []).append(co); out.append((co.copy(), nr.copy()))
    return out

def _tangent(d, n):
    t = d - n * d.dot(n)
    return t.normalized() if t.length > 1e-6 else n.orthogonal().normalized()

def build(preset='red_tailed_hawk', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    from common import coll
    col = col or coll(name)
    M = {k: toon('%s_%s' % (name, k), p[k]) for k in ('back', 'head', 'chest', 'streak', 'tail', 'under', 'bar', 'tip', 'leg', 'beak', 'cere', 'claw', 'mottle', 'barl', 'tailu')}
    FERR = 'thigh' in p
    HEADC = '#c4a27e' if (FERR and LOOKB) else p['head']   # r3 (aadi photo): warm cream-buff head with fine streaks (r2 grey read as a hood)
    FC_PANEL[0] = FERR and LOOKB
    FC = FERR and LOOKB                             # feather coat (aadi 2026-12-03): layered feather cards on body, head and thighs
    if FERR: M['thigh'] = toon('%s_thigh' % name, p['thigh'])
    root = _empty(name + '_root', None, (0, 0, 0), col)
    # ---- body: chest forward and deep, back flat, tapering rump into the tail (one smooth mesh) ----
    parts = [('ell', (0.02, 0, 0.0), (0.150, 0.085, 0.090)), ('ell', (0.09, 0, 0.012), (0.090, 0.075, 0.085)),
             ('ell', (-0.10, 0, 0.012), (0.110, 0.062, 0.060)), ('ell', (-0.17, 0, 0.022), (0.06, 0.04, 0.03)),
             ('ell', (0.155, 0, 0.065), (0.055, 0.050, 0.060))]                                       # lower neck into the head
    if 'thigh' in p: parts[-1] = ('ell', (0.150, 0, 0.058), (0.046, 0.042, 0.052))                 # ferruginous: slimmer neck, the head reads separately
    body = blob_mesh(name + '_body', parts, (0.0025 if 'thigh' in p else 0.0035) if LOOKB else 0.006, col)
    pal = [p['back'], p['chest'], p['streak'], p['head'], p['mottle']]
    def bzone(x, y, z, nz):
        if nz > 0.25 or (z > 0.03 and abs(y) > 0.05):
            if x < 0.11 and (_rows(-x, y, 0.028, 0.18, 0.005, 140.0) if LOOKB else _spots(x, y)): return 4   # pale-edged back feathers (look B: scalloped rows)
            return 0 if x < 0.11 else 3                                                          # back and upper sides brown
        if 'thigh' in p and LOOKB and nz < 0.25:                                                  # ferruginous: small rust teardrops in rows over chest and belly
            g_ = 0.027; iz = round(z / g_); cz_ = iz * g_ + 0.004 * math.sin(iz * 7.1 + y * 40); cy_ = (round(y / g_ - 0.5 * (iz % 2)) + 0.5 * (iz % 2)) * g_
            if not FC and x > -0.12 and ((y - cy_) / 0.0045) ** 2 + ((z - cz_) / 0.0120) ** 2 * (1.8 if z > cz_ else 1.0) < 1.0 and z < 0.05: return 2   # slim teardrop: round below, pointed above
            return 1
        if LOOKB and -0.10 < x < 0.04 and nz < 0.1:                                             # look B: teardrop streaks on the belly band
            cx_ = round(x / 0.022) * 0.022; cy_ = round((y + 0.011 * (round(x / 0.022) % 2)) / 0.022) * 0.022 - 0.011 * (round(x / 0.022) % 2)
            if ((x - cx_) / 0.0095) ** 2 + ((y - cy_) / 0.0045) ** 2 < 1.0: return 2
            return 1
        if -0.09 < x < 0.035 and nz < 0.1 and (math.sin(x * 150 + 0.5) * math.sin(y * 120) > 0.05 or (math.sin(x * 260) + math.sin(y * 200)) > 0.9): return 2   # dark streaked belly band
        if 0.03 < x < 0.12 and nz < 0.0 and (math.sin(x * 300) + math.sin(y * 260)) > 1.55: return 2   # a few chest streaks
        return 1                                                                                 # white chest
    paint_zones(body, bzone, pal); outline(body, 0.005); body.parent = root; body['kind'] = 'char'
    # ---- head (turns on the neck) ----
    neck = _empty(name + '_neck', root, (0.16, 0, 0.07), col)
    hparts = [('ell', (0.035, 0, 0.03), (0.062, 0.050, 0.052)), ('ell', (0.0, 0, 0.0), (0.05, 0.046, 0.05)),
              ('ell', (0.072, 0, 0.022), (0.032, 0.030, 0.026))]
    if FERR:                                        # aadi r1 (face 'not like a hawk'): flat broad skull, full cheeks, a bony brow shelf over each eye
        hparts = [('ell', (0.024, 0, 0.026), (0.060, 0.050, 0.036 if FC else 0.040)), (('ell', (-0.004, 0, -0.004), (0.056, 0.046, 0.040)) if FC else ('ell', (0.0, 0, 0.0), (0.05, 0.047, 0.05))),
                  ('ell', (0.054, 0, 0.018), (0.030, 0.036, 0.026)),                      # face ends at x ~0.084: the bill shows in full
                  ('ell', (0.058, 0, 0.034), (0.024, 0.024, 0.017))]                      # long flat forehead sloping down to the cere
        hparts += [('ell', (0.058, s_ * 0.030, 0.050), (0.020, 0.014, 0.007)) for s_ in (-1, 1)]   # brow shelf
        if FC: hparts.append(('ell', (-0.036, 0, 0.014), (0.036, 0.040, 0.032)))                # r2: long back of the skull (flat crown, not owl-round)
    head = blob_mesh(name + '_head', hparts, 0.0022 if FERR else 0.004, col)
    def hzone(x, y, z, nz):
        if x > 0.02 and z < 0.012 and nz < 0.2 and not FC: return 1                              # white throat
        if FC:                                      # feather coat r2: grey-brown head base, pale throat and lores (cards carry the fine streaks)
            return 1 if ((x > 0.030 and z < 0.004 and nz < 0.0) or (x > 0.074 and z < 0.030)) else 0   # small pale throat and lores only
        if FERR:                                    # photo: dark line back from the eye, darker brow shelf, fine pale streaks on crown and cheeks
            ay_ = abs(y)
            if 0.050 < x < 0.092 and ay_ > 0.008 and abs(z - (0.024 - 0.10 * (x - 0.050))) < 0.0032: return 3   # the long yellow gape, from the bill back under the eye
            if -0.01 < x < 0.050 and 0.028 < z < 0.040 and ay_ > 0.030 and nz < 0.6: return 2          # eye-line behind the eye
            if 0.040 < x < 0.075 and 0.043 < z < 0.058 and 0.018 < ay_ < 0.042: return 2             # heavy brow over the eye
            if math.sin(y * 520 + 6 * z + 0.4 * math.sin(x * 120)) > 0.70: return 1
        return 0
    paint_zones(head, hzone, ([HEADC, p['chest'], '#5a3a24', p['cere']] if FERR else [p['head'], p['chest']]) if True else None); outline(head, 0.0035); head.parent = neck; head['kind'] = 'char'
    if FC:                                          # ---- feather coat: body and head (aadi: 'add realistic feathers to its head and body') ----
        CR, RU, BK, DK = (_hexlin(p[k]) for k in ('chest', 'streak', 'back', 'mottle')); HD = _hexlin(HEADC)
        CR = _mixc(CR, _hexlin('#ecd3ad'), 0.55); RU = _hexlin('#b0612f')                       # r3: warmer cream, richer rust
        FR, HP, ED, SH = _hexlin('#d8a274'), _hexlin('#f1e4cc'), _hexlin('#c8b294'), _hexlin('#4e3222'); RS_ = _hexlin('#8e5530')
        import random; R_ = random.Random(7)
        def chest_paint(spot, k, off=0.0):
            u0 = 0.10 + 0.30 * k; u1 = min(1.0, u0 + 0.45 + 0.35 * ((k * 7.3) % 1.0)); wd = 0.18 + 0.30 * ((k * 3.7) % 1.0)
            def f(u, v):
                c = _mixc(CR, ED, 0.25) if u > 0.96 else CR
                if spot and u0 < u < u1 and abs(v - off) < wd * math.sin(math.pi * (u - u0) / (u1 - u0)) ** 0.5: c = _mixc(RU, DK, 0.35 * ((k * 5.1) % 1.0))   # thin varied rust streak
                return c
            return f
        def back_paint(k):
            def f(u, v):
                c = _mixc(BK, FR, 0.15 * k)
                if u > 0.84: c = FR                                                          # pale fringe at the tip
                elif abs(v) < 0.62 * (1 - u) + 0.10 and 0.12 < u: c = _mixc(DK, BK, 0.25 * k)  # dark centre wedge
                if abs(v) > 0.92: c = _mixc(c, DK, 0.35)
                return c
            return f
        def flank_paint(k):
            def f(u, v):
                c = _mixc(CR, BK, 0.10 + 0.15 * k)
                if abs(v) < 0.18 + 0.15 * ((k * 3.1) % 1.0) and 0.2 < u < 0.9: c = _mixc(RU, DK, 0.25)  # rust flank streaks
                if abs(v) > 0.92: c = _mixc(c, DK, 0.3)
                return c
            return f
        bc = []
        sk = lambda co, nr: co.x < 0.20 and co.x > -0.16
        for co, nr in _scatter([(v.co, v.normal) for v in body.data.vertices], 0.013, sk, seed=11):
            back_ = nr.z > 0.25 or (co.z > 0.03 and abs(co.y) > 0.05)
            side_ = (not back_) and abs(nr.y) > 0.72 and co.z > -0.03
            if back_:   d = _tangent(Vector((-1, 0, -0.15)), nr); L = 0.036; W = 0.012; paint = back_paint(R_.random()); lift = 0.006
            elif side_: d = _tangent(Vector((-1, 0, -0.55)), nr); L = 0.032; W = 0.011; paint = flank_paint(R_.random() * 3); lift = 0.0035
            else:
                d = _tangent(Vector((-0.30, 0, -1)), nr); L = 0.028; W = 0.0110; lift = 0.0025
                dens = 0.15 + 0.85 * max(0.0, min(1.0, (co.x + 0.04) / 0.12)) + 0.45 * min(1.0, abs(co.y) / 0.06)   # r3: dense on the upper chest and sides, fading lower
                paint = chest_paint(R_.random() < dens and co.x > -0.13, R_.random(), R_.uniform(-0.25, 0.25))
            d = (d + nr.cross(d) * R_.uniform(-0.12, 0.12)).normalized()                      # a little irregular, not a printed grid
            bc.append((co - nr * 0.002, d, nr, L * R_.uniform(0.9, 1.1), W, lift, paint))
        _fcoat(name + '_fcoat_body', bc, col, root)
        def head_paint(k):
            def f(u, v):
                c = _mixc(HD, HP, 0.20 + 0.45 * k)                                            # cream-buff, each feather a little different
                if abs(v) < 0.10 + 0.05 * k and 0.25 < u < 0.97: c = _mixc(SH, RS_, 0.85 if k > 0.45 else 0.15)   # fine streak: rust-brown or dark
                return c
                return c
            return f
        eyes = [Vector((0.054, s_ * 0.035, 0.037)) for s_ in (-1, 1)]
        hk_ = lambda co, nr: (co.x < 0.070 or (co.x < 0.082 and co.z > 0.040)) and all((co - e).length > 0.0140 for e in eyes) and not (co.x > 0.074 and co.z < 0.031) and not any(abs(co.y) > 0.008 and abs(co.z - (0.020 + 0.007 * (0.094 - co.x) / 0.044)) < 0.0045 and 0.048 < co.x < 0.096 for _ in (0,))   # r2: cheeks feathered; only the gape line stays clear
        hc = []
        def throat_paint(k):
            def f(u, v):
                c = _mixc(CR, HP, 0.3 * k)
                if abs(v) < 0.14 and 0.3 < u < 0.85 and k > 0.45: c = _mixc(CR, SH, 0.55)        # fine dark shaft streaks
                return c
            return f
        for co, nr in _scatter([(v.co, v.normal) for v in head.data.vertices], 0.0060, hk_, seed=5):
            low = co.z < 0.006 and co.x > 0.0 and nr.z < 0.0                                    # throat: pale (r2: cheeks grey-brown like the photo)
            d = _tangent(Vector((-1, 0, -0.30 - 0.9 * max(0.0, -nr.z))), nr)
            nape = co.x < -0.02; face = co.x > 0.035
            L = (0.021 if nape else 0.016 if face else 0.018) * R_.uniform(0.85, 1.15)          # r3: finer, longer head feathers (no shingles)
            brow = 0.036 < co.x < 0.076 and co.z > 0.042 and 0.014 < abs(co.y) < 0.044              # heavy dark brow over the eye
            eyel = -0.012 < co.x < 0.044 and 0.031 < co.z < 0.037 and abs(co.y) > 0.030 and nr.z < 0.5   # thin dark line back from the eye
            pt = (lambda u, v: _mixc(SH, HD, 0.15)) if (brow or eyel) else (throat_paint(R_.random()) if low else head_paint(R_.random()))
            hc.append((co + nr * 0.0004, d, nr, L, 0.0034 if not face else 0.0029, 0.0024 if face else 0.0030, pt))
        _fcoat(name + '_fcoat_head', hc, col, neck)
    # beak: a short deep hooked bill (dark), yellow cere at its base
    bv = []; bf = []
    for i in range(9):
        u = i / 8.0; x = 0.085 + 0.055 * u; zc = 0.022 - 0.030 * u ** 2.2; h = 0.020 * (1 - u) ** 0.8 + 0.002; w = 0.016 * (1 - u) ** 0.9 + 0.0015
        if FERR:                                    # short, deep, strongly hooked raptor bill: the tip curls down well below the gape
            x = 0.086 + 0.046 * u - 0.016 * max(0.0, u - 0.55) / 0.45; zc = 0.029 - 0.040 * u ** 1.7; h = 0.0185 * (1 - u) ** 0.6 + 0.0015; w = 0.0120 * (1 - u) ** 0.75 + 0.0010
        for j in range(8):
            a = 2 * math.pi * j / 8; bv.append((x, w * math.sin(a), zc + h * math.cos(a)))
    for i in range(8):
        for j in range(8): bf.append((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))
    bf.append(tuple(range(8))[::-1]); bf.append(tuple(64 + j for j in range(8)))
    beak = _mesh(name + '_beak', bv, bf, [M['beak']], col, smooth=True, ink=0.0025); beak.parent = neck
    if FC:                                          # cere: a yellow fleshy sleeve over the top of the bill base (photo), not a ball on top
        cv = []; cf = []
        for i in range(4):
            u = 0.08 + i / 3.0 * 0.18; x = 0.086 + 0.046 * u; zc = 0.029 - 0.040 * u ** 1.7; h = 0.0185 * (1 - u) ** 0.6 + 0.0015; w = 0.0120 * (1 - u) ** 0.75 + 0.0010
            for j in range(8):
                a = 2 * math.pi * j / 8; cv.append((x - 0.002, (w * 1.16) * math.sin(a), zc + 0.0012 + (h * 1.10) * math.cos(a)))
        for i in range(3):
            for j in range(8): cf.append((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))
        cf.append(tuple(range(8))[::-1]); cf.append(tuple(24 + j for j in range(8)))
        sl_ = _mesh(name + '_ceresleeve', cv, cf, [M['cere']], col, smooth=True, ink=0.0018); sl_.parent = neck
    if FC:                                          # r4 (aadi: 'the lower part of the beak'): a separate lower mandible under the hooked upper bill
        HX, HZ = 0.084, 0.0135                      # hinge at the gape corner; rotate <name>_jaw about its local Y to open the mouth (closed at 0)
        jaw = _empty(name + '_jaw', neck, (HX, 0.0, HZ), col)
        mv = []; mf = []; NR, NS = 9, 10
        for i in range(NR):
            u = i / (NR - 1.0); x = 0.084 + 0.028 * u                                               # ends at x 0.112, behind the hook tip (x 0.116)
            ub = min(range(201), key=lambda k: abs(0.086 + 0.046 * k / 200 - 0.016 * max(0.0, k / 200 - 0.55) / 0.45 - x)) / 200.0
            bb = (0.029 - 0.040 * ub ** 1.7) - (0.0185 * (1 - ub) ** 0.6 + 0.0015)                 # the upper bill's underside at this x
            ztop = bb + 0.0030                                                                     # top hidden inside the upper bill
            zb = 0.0015 - 0.0030 * u + 0.0040 * u * u                                              # visible jaw below it, slimming to the tip
            hm = max(0.0012, ztop - zb); w = 0.0098 * (1 - u) ** 0.7 + 0.0015                      # a touch narrower than the upper bill: the upper edge overlaps it
            for j in range(NS):
                a_ = 2 * math.pi * j / NS
                mv.append((x - HX, w * math.sin(a_), ztop - hm * 0.5 + 0.5 * hm * math.cos(a_) - HZ))
        for i in range(NR - 1):
            for j in range(NS): mf.append((i * NS + j, i * NS + (j + 1) % NS, (i + 1) * NS + (j + 1) % NS, (i + 1) * NS + j))
        mf.append(tuple(range(NS))[::-1]); mf.append(tuple((NR - 1) * NS + j for j in range(NS)))
        nq = (NR - 1) * NS
        lowb = _mesh(name + '_beak_lower', mv, mf, [toon(name + '_mandible', '#8f98a6'), M['cere']], col,
                     mat_idx=lambda i, p_: 1 if (i < nq and i // NS < 2) or i == nq else 0, smooth=True, ink=0.0016)   # yellow base where it meets the gape
        lowb.parent = jaw
        for s_ in (-1, 1):                          # yellow mouth corner: fills under the cere from the jaw base up to the gape stroke
            rc = prim('uv_sphere', name + '_rictus_' + ('L' if s_ > 0 else 'R'), (0.0905 - HX, s_ * 0.0112, 0.0135 - HZ), (0.0040, 0.0016, 0.0068), M['cere'], segments=10, ring_count=6, col=col)
            rc.parent = jaw; rc['kind'] = 'char'                                                    # a flat yellow fold, no ink: joins jaw base to the gape stroke
    cere = prim('uv_sphere', name + '_cere', ((0.080, 0, 0.034) if FC else (0.086, 0, 0.036)) if FERR else (0.079, 0, 0.033), (0.010, 0.0120, 0.0085) if FERR else (0.015, 0.0195, 0.0105), M['cere'], segments=12, ring_count=8, col=col)
    outline(cere, 0.002); cere.parent = neck; cere['kind'] = 'char'
    if FC:                                          # the long yellow gape: a thin strip of cards that follows the cheek surface (a straight rod sank in)
        from mathutils.bvhtree import BVHTree
        hm = head.data; bvh = BVHTree.FromPolygons([v.co for v in hm.vertices], [tuple(pl.vertices) for pl in hm.polygons])
        gv = []; gf = []
        for s_ in (-1, 1):                          # r2: one solid stroke from the bill corner back under the eye (cards left dashes)
            P_ = lambda t: Vector((0.094 - 0.044 * t, s_ * (0.013 + 0.040 * t), 0.020 + 0.007 * t))
            n_ = 16; b0 = len(gv)
            for i in range(n_ + 1):
                t = i / n_; q = P_(t); hit = bvh.find_nearest(q)
                co, nr = (hit[0], hit[1].normalized()) if hit[0] is not None else (q, Vector((0, s_, 0)))
                if nr.dot(Vector((0, s_, 0.2))) < 0: nr = -nr
                tg = _tangent(P_(min(1.0, t + 0.02)) - P_(max(0.0, t - 0.02)), nr); bn = nr.cross(tg).normalized()
                hw = 0.0026 * (1.0 - 0.55 * t)                                                   # thick at the bill, tapering under the eye
                gv += [tuple(co + nr * 0.0009 + bn * hw), tuple(co + nr * 0.0009 - bn * hw)]
            for i in range(n_): a = b0 + 2 * i; gf.append((a, a + 1, a + 3, a + 2) if s_ > 0 else (a, a + 2, a + 3, a + 1))
        gs = _mesh(name + '_gapestrip', gv, gf, [M['cere']], col, smooth=True, ink=0.0008); gs.parent = neck
    if FERR and not FC:                                                                       # the long yellow gape running back under the eye
        for s_ in (-1, 1):
            a_, b_ = Vector((0.090, s_ * 0.016, 0.021)), Vector((0.054, s_ * (0.052 if FC else 0.046), 0.025)); d_ = b_ - a_   # sits proud of the head's ink hull
            gr_ = 0.0046 if FC else 0.0040
            gp = prim('cylinder', name + '_gape', tuple((a_ + b_) / 2), (gr_, gr_, d_.length / 2), M['cere'], rot=tuple(Vector((0, 0, 1)).rotation_difference(d_.normalized()).to_euler()), vertices=10, col=col)
            outline(gp, 0.0012); gp.parent = neck; gp['kind'] = 'char'
    er = 0.0115; ec = (0.058, 0.040, 0.040)
    if FERR: er = 0.0110; ec = (0.054, 0.035, 0.037)                                  # smaller, deep-set under the brow (not a cute round eye)
    if FC: er = 0.0132; ec = (0.055, 0.036, 0.036)                                   # r3: bigger, fiercer eye
    EYE = toon(name + '_iris', p['iris'], emit=True); PUP = toon(name + '_pupil', '#120c08', emit=True); HL = toon('hl', '#ffffff', emit=True)
    for s in (-1, 1):
        c = (ec[0], s * ec[1], ec[2])
        e = prim('uv_sphere', name + '_eye', c, (er, er, er * 1.05), EYE, segments=16, ring_count=10, col=col); e.parent = neck
        pu = prim('uv_sphere', name + '_pupil', (c[0] + er * 0.62, c[1] + s * er * 0.72, c[2] + er * (0.12 if FC else 0.05)), (er * (0.48 if FC else 0.42), er * 0.2, er * (0.48 if FC else 0.42)), PUP,
                  rot=(0, 0, -s * 0.85), segments=12, ring_count=8, col=col); pu.parent = neck
        h = prim('uv_sphere', name + '_hl', (c[0] + er * 0.75, c[1] + s * er * 0.55, c[2] + er * 0.45), (er * 0.24,) * 3, HL, segments=8, ring_count=6, col=col); h.parent = neck
        if FC: outline(e, 0.0011)                    # r3: no droopy lid, a fine dark eye-ring instead
        lid = lid_mesh(name + '_lid', c, er, col=col, color=p['head'], side=s, line='#2a1c12'); lid.parent = neck
        if FC: lid.hide_render = True; lid.hide_viewport = True
        br = brow_mesh(name + '_brow', (c[0] - 0.002, c[1], c[2] + 0.003), er, col=col, color='#3b2414' if FERR else '#4a2e1a', side=s, gain=1.7 if FERR else 1.2, thick=0.55 if FERR else 0.34,
                       shapes={'calm': (1.0, -0.35, 0.05)}); br.parent = neck
        for o in (e, pu, h, lid, br): o['kind'] = 'char'
        if FERR:                                    # the bony brow shelf that overhangs the eye: the fierce raptor frown (aadi: 'face not like a hawk')
            sh_ = prim('uv_sphere', name + '_browshelf', (c[0] + 0.002, c[1] + s * 0.006, c[2] + er * (0.62 if FC else 0.95)), (er * (2.1 if FC else 1.9), er * 0.9, er * (0.42 if FC else 0.55)), toon(name + '_browc', '#5a3a24'),
                       rot=(s * (0.12 if FC else 0.25), -0.05 if FC else -0.30, 0), segments=14, ring_count=8, col=col)   # r3: a hard straight frown across the top of the eye
            outline(sh_, 0.0018); sh_.parent = neck; sh_['kind'] = 'char'
    # ---- wings: inner (arm) panel hinged at the shoulder, outer (hand) panel hinged at the wrist, primaries as fingers ----
    def _wte(t): return -0.140 - 0.012 * math.sin(math.pi * min(1.0, t * 1.2) * 0.5)   # r3 FC trailing edge: near-constant chord into the wrist
    WI = [(0.075, 0.0), (0.065, 0.12), (0.055, 0.26), (0.03, 0.30), (-0.06, 0.30), (-0.12, 0.26), (-0.15, 0.14), (-0.13, 0.0)]
    if LOOKB:                                       # rounded leading edge and shoulder, scalloped trailing edge (feather tips), not a slab
        WI = [(0.060, 0.0), (0.078, 0.04), (0.074, 0.12), (0.062, 0.22), (0.045, 0.28), (0.02, 0.305), (-0.03, 0.305)]
        if FC: WI = [(0.060, 0.0), (0.078, 0.04), (0.074, 0.12), (0.064, 0.22), (0.052, 0.28), (0.040, 0.308), (-0.05, 0.312)]   # r3: wrist as wide as the hand (aadi: gap at the joint)
        for k in range(9):                          # trailing edge: secondaries' rounded tips
            t = k / 8.0; y = 0.30 - 0.30 * t; x = -0.06 - 0.09 * math.sin(math.pi * min(1.0, t * 1.2) * 0.5) - (0.012 if k % 2 else 0.0)
            if FC: y = 0.312 - 0.312 * t; x = _wte(t) - (0.008 if k % 2 else 0.0)
            WI.append((x, y))
        WI.append((-0.12, 0.0))
    WO = [(0.03, 0.0), (0.02, 0.10), (0.0, 0.20)]
    fing = [(0.0, 0.20, 0.36), (-0.03, 0.20, 0.35), (-0.06, 0.19, 0.33), (-0.09, 0.17, 0.30), (-0.115, 0.14, 0.26)]   # (x root, y root, tip y)
    for (x0, y0, yt) in fing:
        WO += [(x0 + 0.006, y0 + 0.02), (x0 - 0.004, yt), (x0 - 0.022, yt - 0.015)]
    if FC:                                          # r2: deep notches: the primaries separate into 'fingers' at the tip
        WO = [(0.03, 0.0), (0.02, 0.10), (0.0, 0.19)]
        for (x0, y0, yt) in [(0.0, 0.19, 0.37), (-0.028, 0.19, 0.36), (-0.056, 0.18, 0.345), (-0.084, 0.165, 0.32), (-0.110, 0.145, 0.29), (-0.132, 0.12, 0.25)]:
            WO += [(x0 + 0.004, y0 + 0.03), (x0 + 0.002, yt - 0.02), (x0 - 0.006, yt), (x0 - 0.016, yt - 0.012), (x0 - 0.017, y0 + 0.035)]
    WO += [(-0.15, 0.10), (-0.14, 0.0)]
    if FC: WO = [(0.045, -0.03)] + WO[1:-1] + [(-0.150, -0.03)]       # r3: hand root tucks 3 cm under the arm, no seam at any flap angle
    def cam_in(x, y): return 0.026 * math.sin(math.pi * max(0.0, min(1.0, (x + 0.15) / 0.225))) * (1.0 - 0.45 * y / 0.30) + 0.012 * math.sin(math.pi * min(1.0, y / 0.30))
    def cam_out(x, y): return 0.016 * math.sin(math.pi * max(0.0, min(1.0, (x + 0.15) / 0.18))) * (1.0 - 0.6 * min(1.0, y / 0.36)) + 0.012
    def col_in(x, y):
        if FC: return 'under', ('mottle' if _rows(x, y) else 'back')                       # r3: white underwing (ferruginous), no rust leading band
        u = 'bar' if (x > 0.035 and y < 0.24) else ('barl' if (x < -0.11 and math.sin(y * 90) > 0.6) else 'under')   # dark patagial bar on the leading edge
        t = ('mottle' if _rows(x, y) else 'back') if LOOKB else ('mottle' if _spots(x, y, 0.4) else 'back')
        return u, t
    def col_out(x, y):
        if FC:                                      # r2: dark primary tips both sides, pale underside, rust wrist, rust-dark coverts above
            if y > 0.27: return 'tip', 'tip'
            return ('streak' if (0.010 < x < 0.030 and y < 0.065) else 'under'), 'back'         # r3: thin rust wrist comma below; feather cards on top
        if y > 0.29: return 'tip', 'tip'                                                  # dark wingtips
        u = 'barl' if (math.sin(y * 110) > 0.55 and y > 0.14) else ('bar' if (x > 0.01 and y < 0.08) else 'under')   # barred primaries, dark wrist (comma)
        if FC: return u, ('tip' if y > 0.20 else ('mottle' if _rows(y, x, 0.030, 0.12, 0.0, 1.0) else 'back'))   # ferruginous: dark primaries
        if LOOKB: return u, ('mottle' if (_rows(y, x, 0.030, 0.12, 0.0, 1.0) and y < 0.25) else 'back')   # primaries: long feathers with pale edges
        return u, ('mottle' if _spots(x, y, 0.4) else 'back')
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = _empty(name + '_shoulder_' + sd, root, (0.06, s * 0.065, 0.045), col)
        wi = _panel(name + '_wing_in_' + sd, WI, 0.005 if LOOKB else 0.010, s, col_in, M, col, camber=cam_in, lead=0.006 if LOOKB else 0.012); wi.parent = sh
        if FC:
            from mathutils.geometry import intersect_point_tri_2d
            def inside(x, y):
                c0 = Vector((sum(q[0] for q in WI) / len(WI), sum(q[1] for q in WI) / len(WI)))
                return any(intersect_point_tri_2d(Vector((x, y)), c0, Vector(WI[i]), Vector(WI[(i + 1) % len(WI)])) for i in range(len(WI)))
            wc = []; xx = 0.058
            while xx > -0.11:
                rowL = 0.028 + 0.030 * min(1.0, (0.058 - xx) / 0.15)                            # small lesser coverts at the front, long greater coverts behind
                yy = 0.012 + (0.010 if int(xx * 1000) % 2 else 0.0)
                while yy < 0.30:
                    if inside(xx, yy) and inside(xx - rowL * 0.7, yy):
                        wc.append((Vector((xx, s * yy, cam_in(xx, yy) - 0.001)), Vector((-1, s * 0.12, 0)).normalized(), Vector((0, 0, 1)),
                                   rowL * R_.uniform(0.92, 1.08), 0.0105 + 0.004 * min(1.0, (0.068 - xx) / 0.15), 0.004, back_paint(R_.random())))
                    yy += 0.019
                xx -= rowL * 0.55
            _fcoat(name + '_fcoat_wing_' + sd, wc, col, sh)
            def under_paint(k):                         # underwing coverts: pale with a fine rust shaft, rust towards the leading edge
                def f(u, v):
                    c = _mixc(_hexlin(p['under']), _hexlin('#ffffff'), 0.3 * k)
                    if abs(v) < 0.08 and 0.3 < u < 0.8 and k > 0.6: c = _mixc(c, RU, 0.45)          # a few fine rust shafts only
                    if abs(v) > 0.85 or u > 0.95: c = _mixc(c, _hexlin('#b7a28c'), 0.6)            # drawn edge so each covert reads
                    return c
                return f
            uc = []; xx = 0.060
            while xx > -0.07:
                yy = 0.015 + (0.009 if int(xx * 1000) % 2 else 0.0)
                while yy < 0.29:
                    if inside(xx, yy) and inside(xx - 0.03, yy):
                        rust = False
                        uc.append((Vector((xx, s * yy, cam_in(xx, yy) - 0.0065)), Vector((-1, s * 0.10, 0)).normalized(), Vector((0, 0, -1)),
                                   0.032 * R_.uniform(0.9, 1.1), 0.011, 0.0035, (lambda u, v: _mixc(RU, DK, 0.1)) if rust else under_paint(R_.random())))
                    yy += 0.019
                xx -= 0.017
            _fcoat(name + '_fcoat_underwing_' + sd, uc, col, sh)
            DB, WT, DU = _hexlin('#6e4a33'), _hexlin('#f6f1e8'), _hexlin('#8a817a')
            def sec_top(k):
                def f(u, v):
                    c = _mixc(DB, BK, 0.35 + 0.3 * k) if abs(v) > 0.35 else DB                    # dark centre, rust edges
                    if u > 0.88: c = _mixc(FR, WT, 0.3)                                            # pale tip
                    return c
                return f
            def sec_bot(u, v): return DU if u > 0.86 else WT                                       # white below, dusky tip
            sc_ = []
            for k in range(14):
                yy = 0.012 + k * 0.0215; t = (0.30 - yy) / 0.30
                xte = _wte(t); L_ = (-0.045 - xte) + 0.020; kk = R_.random()
                sc_.append((Vector((-0.045, s * yy, cam_in(-0.045, yy) + 0.0005)), Vector((-1, s * 0.04, 0)).normalized(), Vector((0, 0, 1)), L_, 0.0115, 0.003, sec_top(kk)))
                sc_.append((Vector((-0.045, s * yy, cam_in(-0.045, yy) - 0.0060)), Vector((-1, s * 0.04, 0)).normalized(), Vector((0, 0, -1)), L_, 0.0115, 0.003, sec_bot))
            _fcoat(name + '_fcoat_secondaries_' + sd, sc_, col, sh, nu=8, nv=4)
            jc = []; xx = 0.034                         # r3 (aadi: seam at the wrist): a row of coverts that runs across the arm/hand joint on both faces
            while xx > -0.140:
                zj = cam_in(xx, 0.27); dj = Vector((-0.30, s, 0)).normalized(); dz = (0.012 + 0.016 * math.sin(math.pi * max(0.0, min(1.0, (xx + 0.15) / 0.18)))) - zj
                if xx < 0.022: jc.append((Vector((xx, s * 0.240, cam_in(xx, 0.24) + 0.0014)), dj, Vector((0, 0, 1)), 0.078, 0.0125, max(0.004, dz + 0.005), back_paint(R_.random())))
                jc.append((Vector((xx, s * 0.240, cam_in(xx, 0.24) - 0.0100 - 0.006 * max(0.0, 1.0 - (0.078 - xx) / 0.05))), dj, Vector((0, 0, -1)), 0.105, 0.0135, 0.0010, under_paint(R_.random())))   # roots inboard of the hand's root edge, tips past it
                xx -= 0.0165
            _fcoat(name + '_fcoat_joint_' + sd, jc, col, sh, nu=8, nv=4)
        wr = _empty(name + '_wrist_' + sd, sh, (0.0, s * 0.30, cam_in(0.0, 0.30)), col)
        wo = _panel(name + '_wing_out_' + sd, WO, 0.004 if LOOKB else 0.007, s, col_out, M, col, camber=lambda x, y: cam_out(x, y) - cam_in(0.0, 0.30) + 0.0, lead=0.006); wo.parent = wr
        if FC:                                      # r3: primaries as separate long feathers on both faces (dark above, white with dusky tips below) + primary coverts
            zo = lambda x, y: cam_out(x, y) - cam_in(0.0, 0.30)
            TP_, DK2 = _hexlin(p['tip']), _hexlin('#4a352a')
            def prim_top(u, v): return TP_ if u > 0.45 else (_mixc(DK2, BK, 0.5) if abs(v) > 0.5 else DK2)
            def prim_bot(u, v): return DU if u > 0.62 else WT
            pc = []
            for (x0, y0, yt) in [(0.0, 0.19, 0.37), (-0.028, 0.19, 0.36), (-0.056, 0.18, 0.345), (-0.084, 0.165, 0.32), (-0.110, 0.145, 0.29), (-0.132, 0.12, 0.25)]:
                xm = x0 - 0.006; dd = Vector((-0.12, s, 0)).normalized(); L_ = (yt - 0.06) + 0.004
                pc.append((Vector((xm + 0.008, s * 0.06, zo(xm, 0.06) + 0.0006)), dd, Vector((0, 0, 1)), L_, 0.0105, 0.002, prim_top))
                pc.append((Vector((xm + 0.008, s * 0.06, zo(xm, 0.06) - 0.0050)), dd, Vector((0, 0, -1)), L_, 0.0105, 0.002, prim_bot))
            xx = 0.006
            while xx > -0.12:                       # primary coverts over the hand: rust with dark centres
                yy = 0.01
                while yy < 0.17:
                    pc.append((Vector((xx, s * yy, zo(xx, yy) + 0.0008)), Vector((-0.6, s * 0.8, 0)).normalized(), Vector((0, 0, 1)), 0.040, 0.011, 0.003, back_paint(R_.random())))
                    yy += 0.022
                xx -= 0.024
            _fcoat(name + '_fcoat_primaries_' + sd, pc, col, wr, nu=8, nv=4)
    # ---- tail: a rounded fan, rufous above, pale below with a thin dark band near the tip ----
    tp = _empty(name + '_tailp', root, (-0.17, 0, 0.02), col)
    TL = [(0.0, -0.035), (-0.20, -0.075), (-0.225, -0.05), (-0.235, 0.0), (-0.225, 0.05), (-0.20, 0.075), (0.0, 0.035)]
    def col_tail(x, y): return ('tailu', 'tail' if FERR else ('bar' if -0.205 < x < -0.185 else 'tail'))   # red-tail: rufous with a thin dark band; ferruginous: pale
    tail = _panel(name + '_tail', [(x, y) for x, y in TL], 0.008, 1, col_tail, M, col, camber=lambda x, y: 0.006 * (1 - (y / 0.08) ** 2)); tail.parent = tp
    if FC:                                          # r2: 12 separate tail feathers fanned over both faces, pale with a rust wash and dark shafts, rounded tips past the edge
        TW, TR, TS = _hexlin(p['tail']), _hexlin('#d9b08a'), _hexlin('#6b4a34'); tcs = []
        for side_z in (1, -1):
            for k in range(12):
                a = (k - 5.5) / 5.5 * 0.30; d = Vector((-math.cos(a), math.sin(a), 0)); kk = R_.random()
                def tp_(u, v, kk=kk): return TS if abs(v) < 0.07 else (_mixc(TW, TR, 0.25 + 0.3 * kk * u) if u < 0.9 else _mixc(TW, TS, 0.15))
                tcs.append((Vector((0.0, 0.010 * math.sin(a) / 0.3, 0.0065 * (1 if side_z > 0 else -1) - (0.008 if side_z < 0 else 0.0))), d, Vector((0, 0, side_z)),
                            0.245 - 0.02 * abs(a) / 0.3, 0.019, 0.002, tp_))
        _fcoat(name + '_fcoat_tail', tcs, col, tp, nu=9, nv=4)
    # ---- legs: feathered thigh (in the body), yellow tarsus, 4 toes (3 forward, 1 back) with black talons ----
    for s, sd in ((1, 'L'), (-1, 'R')):
        hip = _empty(name + '_hip_' + sd, root, (0.02, s * 0.04, -0.06), col)
        if FERR:                                                                              # feathered rust 'trousers' down to the feet
            thigh = prim('uv_sphere', name + '_thigh_' + sd, (0.0, 0, -0.040 if R5 else -0.050), ((0.021, 0.018, 0.050) if R5 else (0.026, 0.022, 0.070) if FC else (0.034, 0.028, 0.072)), M['thigh'], segments=16, ring_count=12, col=col)
        else:
            thigh = prim('uv_sphere', name + '_thigh_' + sd, (0.0, 0, -0.025), (0.035, 0.028, 0.045), M['chest'], segments=14, ring_count=10, col=col)
        outline(thigh, 0.003); thigh.parent = hip; thigh['kind'] = 'char'
        if FC:                                      # shaggy barred feather 'trousers' over the thigh, down to the feet (photo)
            TB, TD, TP = _hexlin(p['thigh']), _hexlin('#5a2e1a'), _hexlin('#e9d2b4')
            def thigh_paint(k):
                def f(u, v):
                    c = _mixc(TB, TP, 0.12 * k)
                    if math.sin(u * math.pi * 5.5 + k * 2.0) > 0.80 and abs(v) < 0.75: c = _mixc(TB, TD, 0.65)   # fine broken dark bars
                    if abs(v) > 0.9: c = _mixc(c, TB, 0.5)
                    return c
                return f
            tc = []; cz, ax = (Vector((0.0, 0.0, -0.040)), (0.023, 0.020, 0.052)) if R5 else (Vector((0.0, 0.0, -0.050)), (0.028, 0.023, 0.072))   # r3: ~22% slimmer trousers (aadi); r5: slimmer + shorter so the yellow leg shows
            for row in range(9):
                ph = math.radians(16 + row * 14.5)
                for kk in range(14):
                    th = 2 * math.pi * (kk + 0.5 * (row % 2)) / 14 + R_.uniform(-0.12, 0.12)
                    q = Vector((ax[0] * math.cos(th) * math.sin(ph), ax[1] * math.sin(th) * math.sin(ph), ax[2] * math.cos(ph)))
                    nr = Vector((q.x / ax[0] ** 2, q.y / ax[1] ** 2, q.z / ax[2] ** 2)).normalized()
                    d = _tangent(Vector((0, 0, -1)) + nr * 0.25, nr)
                    Lc = min((0.026 if R5 else 0.036) * R_.uniform(0.8, 1.25), max(0.010, (cz + q).z + (0.085 if R5 else 0.112)))         # r2: feather tips stop above the toes (r5: above a visible yellow shank)
                    tc.append((cz + q - nr * 0.002, d, nr, Lc, 0.0060, 0.0024, thigh_paint(R_.random() * 3)))
            _fcoat(name + '_fcoat_thigh_' + sd, tc, col, hip)
        tar = prim('cylinder', name + '_tarsus_' + sd, (0.0, 0, -0.0855 if R5 else -0.085), (((0.0105, 0.0105, 0.0405) if R5 else (0.0082, 0.0082, 0.04) if FC else (0.0095, 0.0095, 0.04)) if LOOKB else (0.0068, 0.0068, 0.04)), M['leg'] if FC else M['thigh'] if FERR else M['leg'], vertices=16, col=col)
        outline(tar, 0.0025); tar.parent = hip; tar['kind'] = 'char'
        ank = _empty(name + '_ankle_' + sd, hip, (0.0, 0, -0.125), col)
        for k, (ang, L) in enumerate(((0.0, 0.045), (0.45, 0.04), (-0.45, 0.04), (math.pi, 0.032))):
            toe = _empty(name + '_toe%d_%s' % (k, sd), ank, (0, 0, 0), col); toe.rotation_euler = (0, 0, ang)
            if FC: L *= 1.25                                                                     # r2: bigger feet that read under the trousers
            t = prim('cylinder', name + '_toeseg_' + sd, (L / 2, 0, 0), ((L / 2, 0.0075, 0.0068) if FC else (L / 2, 0.0062, 0.0062) if LOOKB else (L / 2, 0.0045, 0.0045)), M['leg'], rot=(0, math.pi / 2, 0), vertices=12, col=col)
            outline(t, 0.002); t.parent = toe; t['kind'] = 'char'
            if FC:                                  # r2: curved dark talon, thick at the toe, hooking down to a sharp point
                tv = []; tf = []; R0 = 0.016
                for i in range(9):
                    a = math.radians(105) * i / 8; r = 0.0058 * (1 - i / 8) ** 0.9 + 0.0004
                    cx_, cz_ = L - 0.002 + R0 * math.sin(a), -R0 * (1 - math.cos(a)) + 0.002
                    tgx, tgz = math.cos(a), -math.sin(a)
                    for j in range(8):
                        ph = 2 * math.pi * j / 8; nx_, nz_ = -tgz, tgx
                        tv.append((cx_ + r * math.cos(ph) * nx_, r * math.sin(ph), cz_ + r * math.cos(ph) * nz_))
                for i in range(8):
                    for j in range(8): tf.append((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))
                tf.append(tuple(range(8))[::-1]); tf.append(tuple(64 + j for j in range(8)))
                cl = _mesh(name + '_talon_' + sd, tv, tf, [M['claw']], col, smooth=True, ink=0.0012); cl.parent = toe
            else:
                cl = prim('cone', name + '_talon_' + sd, (L + 0.008, 0, -0.004), ((0.0055, 0.0055, 0.015) if LOOKB else (0.004, 0.004, 0.011)), M['claw'], rot=(0, math.pi / 2 + 0.6, 0), vertices=8, col=col)
                outline(cl, 0.0015); cl.parent = toe; cl['kind'] = 'char'
    meta = dict(family='bird', preset=preset, wing=0.62, length=0.55)
    root['birdmeta'] = json.dumps(meta); root['kind'] = 'char'
    root.scale = (p['scale'],) * 3
    return root

def parts(bird):
    n = bird.name[:-5]; g = lambda k: bpy.data.objects[n + k]
    return dict(neck=g('_neck'), shL=g('_shoulder_L'), shR=g('_shoulder_R'), wrL=g('_wrist_L'), wrR=g('_wrist_R'), tail=g('_tailp'),
                hipL=g('_hip_L'), hipR=g('_hip_R'), ankL=g('_ankle_L'), ankR=g('_ankle_R'),
                toes=[g('_toe%d_%s' % (k, sd)) for sd in ('L', 'R') for k in range(4)])

R5 = os.environ.get('HAWK_R5') == '1'                 # v006 legs: slimmer shorter trousers, a visible yellow shank, flat toes when standing
ROLL, PITCH, LIFT = (-0.95, 0.10, -0.012) if LOOKB else (0.90, 0.10, 0.020)   # look B: folded wings drape down the flanks like a cloak, not a tent on the back   # r2: folded wings drape down over the flanks (was a V above the back)
def pose(bird, f, loc, heading=0.0, pitch=0.0, roll=0.0, flap=0.0, amp=0.0, spread=1.0, legs=0.0, grip=0.0, look=(0.0, 0.0), fan=0.5):
    """key one frame. flap: phase (cycles), amp: 0..1 flap size, spread: 0 folded .. 1 open (glide),
    legs: 0 tucked in flight .. 1 standing/perched .. 2 reaching forward to strike, grip: 0 open talons .. 1 closed,
    look: (yaw, pitch) of the head in rad, fan: tail spread 0..1. pitch: nose down positive."""
    P = parts(bird)
    up = 0.55 * max(0.0, 1.0 - abs(legs - 1.0)) * (1.0 - spread) if LOOKB else 0.0   # look B (aadi's photo): a perched/standing hawk sits UPRIGHT
    if up:                                          # tilt the body nose-up about the hips, keep the feet where they were and the head level
        hx, hz = 0.02, -0.06; c_, s_ = math.cos(-up), math.sin(-up); rx, rz = hx * c_ + hz * s_, -hx * s_ + hz * c_
        Rh = Matrix.Rotation(heading, 3, 'Z'); loc = tuple(Vector(loc) + Rh @ Vector((hx - rx, 0.0, hz - rz)))
    pitch_b = pitch - up
    bird.location = loc; bird.rotation_euler = (roll, pitch_b, heading); bird.keyframe_insert('location', frame=f); bird.keyframe_insert('rotation_euler', frame=f)
    w = math.sin(2 * math.pi * flap) * amp
    for s, sh, wr in ((1, P['shL'], P['wrL']), (-1, P['shR'], P['wrR'])):
        # folded: the arm swings back along the body and the hand folds back over it; open: straight out
        fold = 1.0 - spread
        sh.rotation_mode = 'ZXY'; sh.rotation_euler = (s * (-0.95 * w + 0.15 * spread - ROLL * fold ** 3), PITCH * fold, s * 1.45 * fold)   # roll down only at the end of the fold (no hanging half-folded wing)
        sh.location = (0.06 - 0.02 * fold, s * (0.065 + 0.012 * fold), 0.045 + LIFT * fold); sh.keyframe_insert('location', frame=f)   # folded: the wing lies ON the back
        sh.scale = (1.0 - 0.45 * fold, 1.0, 1.0); sh.keyframe_insert('scale', frame=f)          # folded feathers overlap: a narrow wing
        wr.rotation_euler = (s * (-0.45 * w - 0.1 * fold), 0.0, s * 0.12 * fold); wr.scale = (1.0, 1.0 - 0.62 * fold, 1.0)
        for o in (sh, wr): o.keyframe_insert('rotation_euler', frame=f)
        wr.keyframe_insert('scale', frame=f)
    P['neck'].rotation_euler = (0.0, -pitch * 0.7 + look[1] + up, look[0]); P['neck'].keyframe_insert('rotation_euler', frame=f)
    P['tail'].rotation_euler = (0.0, -0.1 + 0.15 * w, 0.0); P['tail'].scale = (1.0, 0.75 + 0.6 * fan, 1.0)
    P['tail'].keyframe_insert('rotation_euler', frame=f); P['tail'].keyframe_insert('scale', frame=f)
    for sg, hip in ((1, P['hipL']), (-1, P['hipR'])):
        sp = sg * 0.16 * max(0.0, 1.0 - abs(legs - 1.0))                       # r2: standing feet splay apart so both legs read from the side
        if legs <= 1.0: r = (sp, (1.0 - legs) * -1.35 + pitch * legs + up, 0.0)   # tucked back under the tail in flight .. straight down (look B: + upright tilt)
        else: r = (sp, pitch + (legs - 1.0) * 1.1, 0.0)                         # swung forward to strike
        hip.rotation_euler = r; hip.keyframe_insert('rotation_euler', frame=f)
    if R5 and spread < 0.5 and 0.6 < legs < 1.4: grip = min(grip, 0.08)     # r5: standing on the ground, toes lie flat on it (a curl pushed them into the sand)
    for k, t in enumerate(P['toes']):
        back = (k % 4) == 3; t.rotation_euler = (0.0, (1.9 if not back else -1.9) * grip + (0.0 if legs > 0.5 else 0.6), t.rotation_euler.z)   # r1: toes wrap the perch
        t.keyframe_insert('rotation_euler', frame=f)

def set_expression(bird, name, frame=None):
    n = bird.name[:-5]
    for o in bpy.data.objects:
        if o.name.startswith((n + '_lid', n + '_brow')) and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]:
                kb.value = 1.0 if kb.name == name else 0.0
                if frame is not None: kb.keyframe_insert('value', frame=frame)
