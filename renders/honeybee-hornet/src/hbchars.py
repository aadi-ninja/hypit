# Japanese honeybee vs giant hornet: procedural insects in the beaver look (lib3 cel toon + inverted-hull ink).
#  bee():    Apis cerana japonica worker, 1.2 cm. Darker than a European bee: black-brown abdomen with thin tan bands,
#            grey-brown furry thorax, dark legs, flattened hind tibia (pollen basket), clear wings (aadi refs 01-02, 06).
#  hornet(): Vespa mandarinia worker, 4.0 cm (~3.3x the bee). Big orange head, black eyes, black-brown thorax,
#            orange/dark-brown banded abdomen, smoky amber wings, dark legs with orange feet (aadi refs 10-12).
#  larva():  white C-shaped grub for open brood cells.
# Scale: 1 unit = 1 cm. Builders return a root empty: front = +y, up = +z, feet at z 0.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (R + '/library', R + '/beaver-v3/src', R + '/trapdoor-spider/src'):
    if p not in sys.path: sys.path.insert(0, p)
from lib3 import srgb, toon, outline, MATS
from tdchars import gloss_toon as _gt
def gloss_toon(name, base, hi='#ffffff', hi_k=0.25, cut=0.6, shade_mul=0.6, dark=0.8, eye=False, **kw):
    if not eye: hi_k = 0.0
    return _gt(name, base, hi=hi, hi_k=hi_k, cut=0.96, shade_mul=shade_mul, dark=dark)

INK = 1.0   # global ink multiplier (set per shot by the board)

def _frame(d):
    d = d.normalized(); up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((0, 1, 0))
    s = d.cross(up).normalized(); u = s.cross(d).normalized(); return d, s, u

def _obj(name, bm, mats, coll, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o

def revolve(name, p0, p1, prof, ell=(1.0, 1.0), zone=None, mats=None, coll=None, nu=28, nv=30, bend=0.0, ink=0.0):
    """closed body along p0->p1. prof(t)->radius; ell scales (side, up); zone(t)->material index; bend lifts the middle"""
    p0, p1 = Vector(p0), Vector(p1); d, s, u = _frame(p1 - p0); Lg = (p1 - p0).length
    bm = bmesh.new(); rings = []
    tip0 = bm.verts.new(p0); tip1 = bm.verts.new(p1)
    ts = [(1 - math.cos(math.pi * (i + 1) / (nv + 1))) / 2 for i in range(nv)]
    for t in ts:
        c = p0 + d * (Lg * t) + u * (bend * math.sin(math.pi * t)); r = prof(t)
        rings.append([bm.verts.new(c + s * (r * ell[0] * math.cos(a)) + u * (r * ell[1] * math.sin(a)))
                      for a in [2 * math.pi * k / nu for k in range(nu)]])
    def mi(t): return zone(t) if zone else 0
    for k in range(nu):
        f = bm.faces.new((tip0, rings[0][(k + 1) % nu], rings[0][k])); f.material_index = mi(0.0)
        f = bm.faces.new((tip1, rings[-1][k], rings[-1][(k + 1) % nu])); f.material_index = mi(1.0)
    for i in range(nv - 1):
        tm = (ts[i] + ts[i + 1]) / 2
        for k in range(nu):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % nu], rings[i + 1][(k + 1) % nu], rings[i + 1][k])); f.material_index = mi(tm)
    o = _obj(name, bm, mats, coll)
    if ink: outline(o, ink * INK)
    return o

def sweep(name, pts, radii, mat, coll=None, n=8, ink=0.0, flat=1.0):
    """tapered tube through pts (closed ends); flat<1 squashes it (flattened leg segments)"""
    pts = [Vector(p) for p in pts]; bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); d, s, u = _frame(d); r = radii[i]
        rings.append([bm.verts.new(p + s * (r * math.cos(a)) + u * (r * flat * math.sin(a))) for a in [2 * math.pi * k / n for k in range(n)]])
    for i in range(len(rings) - 1):
        for k in range(n): bm.faces.new((rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    o = _obj(name, bm, [mat], coll)
    if ink: outline(o, ink * INK)
    return o

def wing(name, base, d, side, L, W, mat, coll=None, th=0.006, ink=0.0, back=0.35):
    """thin closed wing blade: rounded tip, leading edge straight-ish"""
    base, d, side = Vector(base), Vector(d).normalized(), Vector(side).normalized(); up = d.cross(side).normalized()
    if up.z < 0: up = -up
    n = 14; top = []
    for i in range(n + 1):
        t = i / n; w = W * (math.sin(math.pi * min(1.0, t * 1.05)) ** 0.7) if t > 0 else W * 0.15
        lead = base + d * (L * t) + side * (W * 0.12 * math.sin(math.pi * t))
        trail = lead - side * w * (1 if t < 0.97 else 0.5)
        top += [lead, trail]
    bm = bmesh.new(); T = [bm.verts.new(p + up * th) for p in top]; B = [bm.verts.new(p - up * th) for p in top]
    for i in range(n):
        a, b, c, e = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        bm.faces.new((T[a], T[e], T[c], T[b])); bm.faces.new((B[a], B[b], B[c], B[e]))
        bm.faces.new((T[a], B[a], B[e], T[e])); bm.faces.new((T[b], T[c], B[c], B[b]))
    bm.faces.new((T[0], T[1], B[1], B[0])); bm.faces.new((T[-2], B[-2], B[-1], T[-1]))
    o = _obj(name, bm, [mat], coll, smooth=False)
    if ink: outline(o, ink * INK)
    return o

def wing_mat(name, col, alpha):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for x in list(N): N.remove(x)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(col), 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.4
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = alpha; mr.inputs['To Max'].default_value = min(1.0, alpha + 0.18)
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    L.new(lw.outputs['Facing'], mr.inputs[0]); L.new(mr.outputs[0], ms.inputs[0])
    L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
    m.blend_method = 'BLEND'; m.use_backface_culling = False
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    MATS[name] = m; return m

# ---------------------------------------------------------------- shared insect body
def _insect(name, S, P, coll=None):
    """S = proportions (in body lengths), P = palette. Returns root empty."""
    Lb = S['L']; k = Lb
    root = bpy.data.objects.new(name, None); (coll or bpy.context.scene.collection).objects.link(root)
    parts = []
    def V(x, y, z): return Vector((x * k, y * k, z * k))
    zc = S['zc']                                         # body axis height (feet on z 0)
    m_body = [gloss_toon(name + 'c0', P['abd_dark'], hi_k=P.get('hi', 0.12), cut=0.6, dark=0.75),
              gloss_toon(name + 'c1', P['abd_light'], hi_k=P.get('hi', 0.12) * 0.6, cut=0.6, dark=0.8)]
    # abdomen: segmented (radius dips at segment joints), bands from the zone fn
    segs = S['segs']
    def aprof(t):
        base = S['abd_r'] * k * (math.sin(math.pi * min(1, t / S['abd_peak'] * 0.5)) if t < S['abd_peak'] else
                                  (1 - ((t - S['abd_peak']) / (1 - S['abd_peak'])) ** 1.8) ** 0.75)
        base = max(base, 0.002 * k)
        ph = (t * segs) % 1.0; dip = 1 - S.get('groove', 0.06) * math.exp(-((ph - 0.02) / 0.06) ** 2)
        return base * dip
    def azone(t):   # t=0 waist .. 1 tip. Each segment: front part light band, rest dark
        if t < S.get('first_light', 0.0): return 1
        ph = (t * segs) % 1.0; return 1 if ph < S['band'] and t < 0.93 else 0
    a0 = V(0, S['abd'][0], zc + S['abd_tilt'][0]); a1 = V(0, S['abd'][1], zc + S['abd_tilt'][1])
    parts.append(revolve(name + '_abd', a0, a1, aprof, ell=(1.0, S.get('abd_ell', 0.92)), zone=azone, mats=m_body, coll=coll, ink=S['ink'] * k))
    # waist / petiole
    w0 = V(0, S['th'][0] + 0.01, zc + 0.01); w1 = V(0, S['abd'][0] - 0.02, zc + S['abd_tilt'][0])
    parts.append(sweep(name + '_waist', [w0, (w0 + w1) / 2, w1], [S['waist'] * k] * 3, toon(name + 'th', P['thorax']), coll))
    # thorax
    t0 = V(0, S['th'][0], zc + 0.0); t1 = V(0, S['th'][1], zc + 0.02)
    th_m = gloss_toon(name + 'thx', P['thorax'], hi_k=P.get('th_hi', 0.2), cut=0.62, dark=0.75)
    parts.append(revolve(name + '_thorax', t0, t1, lambda t: S['th_r'] * k * math.sin(math.pi * t) ** 0.55,
                         ell=(0.95, 1.0), mats=[th_m], coll=coll, ink=S['ink'] * k, bend=S.get('th_hump', 0.0) * k))
    # fuzz collar (bee) / scutellum ridge
    if P.get('fuzz'):
        fz = toon(name + 'fz', P['fuzz'])
        rr = random.Random(3)
        for i in range(420):   # thin hairs all round the thorax (read as fur on the silhouette)
            a = rr.uniform(-1.0, 1.0) * math.pi * 0.8; tt = rr.uniform(0.05, 0.95)
            c = t0 + (t1 - t0) * tt; r = S['th_r'] * k * math.sin(math.pi * tt) ** 0.55
            n = Vector((math.sin(a) * 0.95, 0, math.cos(a))).normalized()
            if n.z < -0.3: continue
            base = c + Vector((n.x * r * 0.92, 0, n.z * r * 0.92)); tip = base + (n + Vector((0, rr.uniform(-0.4, 0.2), 0))).normalized() * (rr.uniform(0.022, 0.04) * k)
            parts.append(sweep(name + '_fur', [base, tip], [0.006 * k, 0.0015 * k], fz, coll, n=4))
    # head
    hc = V(0, S['head'][0], zc + S['head'][1])
    hd_m = gloss_toon(name + 'hd', P['head'], hi_k=P.get('head_hi', 0.25), cut=0.6, dark=0.78)
    hl = S['head_len'] * k
    parts.append(revolve(name + '_head', hc - Vector((0, hl * 0.45, -hl * 0.1)), hc + Vector((0, hl * 0.55, -hl * 0.25)),
                         lambda t: S['head_r'] * k * math.sin(math.pi * t) ** 0.38, ell=S['head_ell'], mats=[hd_m], coll=coll, ink=S['ink'] * k))
    # compound eyes (kidney ellipsoids on the sides) + 3 ocelli
    ey_m = gloss_toon(name + 'eye', P['eye'], hi='#ffffff', hi_k=0.45, cut=0.75, eye=True, dark=0.7)
    for sx in (-1, 1):
        e = S['eye']
        ec = hc + Vector((sx * S['head_r'] * S['head_ell'][0] * e[0] * k, e[1] * k, e[2] * k))
        parts.append(revolve(name + '_eye', ec - Vector((0, -e[4] * k * 0.3, e[4] * k)), ec + Vector((0, e[4] * k * 0.3, e[4] * k)),
                             lambda t: e[3] * k * math.sin(math.pi * t) ** 0.6, ell=(0.55, 1.0), mats=[ey_m], coll=coll, ink=S['ink'] * k * 0.8, nu=16, nv=14))
    for (ox, oy) in ((0, 0.0), (-0.025, -0.02), (0.025, -0.02)):
        oc = hc + Vector((ox * k, (S['oc'][0] + oy) * k, S['oc'][1] * k))
        parts.append(revolve(name + '_oc', oc - Vector((0, 0, 0.008 * k)), oc + Vector((0, 0, 0.008 * k)), lambda t: 0.011 * k * math.sin(math.pi * t) ** 0.5,
                             mats=[ey_m], coll=coll, nu=8, nv=6))
    # clypeus: lighter plate on the lower face (hornet)
    if P.get('clyp'):
        cc = hc + Vector((0, hl * 0.42, -S['head_r'] * k * 0.35))
        parts.append(revolve(name + '_clyp', cc - Vector((0, 0.02 * k, 0)), cc + Vector((0, 0.03 * k, -0.01 * k)),
                             lambda t: 0.07 * k * math.sin(math.pi * t) ** 0.5, ell=(1.0, 0.8), mats=[toon(name + 'cl', P['clyp'])], coll=coll, nu=16, nv=10))
    # mandibles
    md_m = toon(name + 'md', P['mand'])
    for sx in (-1, 1):
        m0 = hc + Vector((sx * 0.045 * k, S['mand'][0] * k, S['mand'][1] * k))
        pts = [m0, m0 + Vector((sx * 0.01 * k, 0.035 * k, -0.02 * k)), m0 + Vector((-sx * 0.03 * k, 0.06 * k, -0.03 * k))]
        parts.append(sweep(name + '_mand', pts, [S['mand'][2] * k, S['mand'][2] * k * 0.8, 0.004 * k], md_m, coll, ink=S['ink'] * k * 0.6, flat=0.6))
    # antennae: scape forward-up, elbow, flagellum curving out/forward
    an_m = toon(name + 'an', P['ant']); an_b = toon(name + 'anb', P.get('ant_base', P['ant']))
    for sx in (-1, 1):
        a0 = hc + Vector((sx * 0.03 * k, S['ant'][0] * k, S['ant'][1] * k))
        el = a0 + Vector((sx * 0.04 * k, S['ant'][2] * k * 0.6, S['ant'][2] * k * 0.8))
        pts = [el]; d = Vector((sx * 0.55, 0.75, 0.25)).normalized()
        for i in range(1, 8):
            d = (d + Vector((sx * 0.07, 0.03, -0.05))).normalized(); pts.append(pts[-1] + d * (S['ant'][3] * k / 7))
        parts.append(sweep(name + '_scape', [a0, el], [S['ant_r'] * k, S['ant_r'] * k], an_b, coll, n=6, ink=S['ink'] * k * 0.5))
        parts.append(sweep(name + '_flag', pts, [S['ant_r'] * k * (1.0 - 0.3 * i / 7) for i in range(8)], an_m, coll, n=6, ink=S['ink'] * k * 0.5))
    # wings (folded back over the abdomen at rest; spread for flight)
    wm = wing_mat(name + 'wing', P['wing'], P['wing_a'])
    H['wings'] = []
    for sx in (-1, 1):
        for (fw, Lw, Ww, oy) in ((1, S['fw'][0], S['fw'][1], 0.0), (0, S['hw'][0], S['hw'][1], -0.06)):
            base = V(sx * 0.04, S['th'][1] * 0.35 + S['th'][0] * 0.65 + oy, zc + S['th_r'] * 0.85)
            ang = math.radians(S['fold'] if fw else S['fold'] + 4)
            d = Vector((sx * math.sin(ang), -math.cos(ang), -0.06)); side = Vector((-sx * math.cos(ang), -sx * math.sin(ang), 0)) * -1
            side = Vector((sx * math.cos(ang), sx * math.sin(ang), 0)) * -1 if False else Vector((-sx * math.cos(ang), -math.sin(ang) * 0, 0))
            side = d.cross(Vector((0, 0, 1))) * (-sx)
            w = wing(name + '_wing', base + Vector((0, 0, 0.012 * k * fw)), d, side, Lw * k, Ww * k, wm, coll, th=0.004 * k, ink=S['ink'] * k * 0.35)
            parts.append(w)
    # legs: coxa on the thorax underside -> femur out/up -> tibia down -> tarsus on the ground
    lg_m = gloss_toon(name + 'leg', P['leg'], hi_k=0.25, cut=0.6, dark=0.8); ft_m = toon(name + 'ft', P.get('foot', P['leg']))
    for i, (ly, spread, reach) in enumerate(S['legs']):
        for sx in (-1, 1):
            c0 = V(sx * 0.05, ly, zc - S['th_r'] * 0.6)
            knee = c0 + Vector((sx * spread * k * 0.6, reach * k * 0.25, S['knee_up'] * k))
            foot = Vector((c0.x + sx * spread * k, c0.y + reach * k, 0.012 * k))
            ankle = foot + Vector((0, 0, 0.03 * k)) - Vector((sx * 0.02 * k, reach * 0.05 * k, 0))
            r = S['leg_r'] * k
            parts.append(sweep(name + '_fem', [c0, (c0 + knee) / 2, knee], [r * 1.2, r * 1.15, r * 0.95], lg_m, coll, ink=S['ink'] * k * 0.5))
            tb = r * (1.9 if (i == 2 and S.get('basket')) else 1.0)
            parts.append(sweep(name + '_tib', [knee, (knee + ankle) / 2 + Vector((0, 0, 0.01 * k)), ankle], [r * 0.95, tb, tb * 0.8], lg_m, coll,
                               ink=S['ink'] * k * 0.5, flat=0.55 if (i == 2 and S.get('basket')) else 1.0))
            tdir = Vector((sx * 0.35, 1.0 if i < 2 else 0.2, 0)).normalized() if i < 2 else Vector((sx * 0.5, -0.8, 0)).normalized()
            parts.append(sweep(name + '_tar', [ankle, foot, foot + tdir * 0.07 * k + Vector((0, 0, -0.005 * k))], [r * 0.7, r * 0.55, r * 0.35], ft_m, coll,
                               ink=S['ink'] * k * 0.4))
    # sting tip (bee)
    for o in parts: o.parent = root
    root['parts'] = [o.name for o in parts]
    return root
H = {}

BEE_S = dict(L=1.2, zc=0.26, ink=0.012,
             abd=(0.05, -0.56), abd_tilt=(0.0, -0.10), abd_r=0.165, abd_peak=0.42, segs=5.3, band=0.30, first_light=0.13, groove=0.08,
             waist=0.04, th=(0.06, 0.34), th_r=0.15, th_hump=0.02,
             head=(0.43, 0.01), head_len=0.15, head_r=0.135, head_ell=(1.05, 1.12), eye=(0.9, -0.01, 0.03, 0.05, 0.09), oc=(0.01, 0.125),
             mand=(0.1, -0.1, 0.012), ant=(0.08, 0.03, 0.12, 0.30), ant_r=0.011,
             fw=(0.62, 0.19), hw=(0.42, 0.12), fold=16,
             legs=[(0.27, 0.32, 0.18), (0.20, 0.36, 0.02), (0.11, 0.33, -0.3)], knee_up=0.1, leg_r=0.017, basket=True)
BEE_P = dict(abd_dark='#2a2019', abd_light='#a87a43', thorax='#6c5638', fuzz='#b49c78', head='#2c241d', eye='#4a423c',
             mand='#5a3b22', ant='#241c16', ant_base='#3a2a1c', wing='#c4cfd6', wing_a=0.05, leg='#2a211b', foot='#4a3626', hi=0.12, th_hi=0.0, head_hi=0.15)
HORNET_S = dict(L=4.0, zc=0.25, ink=0.006,
                abd=(-0.02, -0.56), abd_tilt=(0.0, -0.05), abd_r=0.135, abd_peak=0.40, segs=5.6, band=0.42, first_light=0.0, groove=0.07,
                waist=0.025, th=(0.02, 0.27), th_r=0.10, th_hump=0.02,
                head=(0.38, 0.0), head_len=0.22, head_r=0.14, head_ell=(1.22, 1.05), eye=(0.93, -0.01, 0.02, 0.045, 0.085), oc=(0.02, 0.112),
                mand=(0.09, -0.095, 0.016), ant=(0.075, 0.03, 0.08, 0.28), ant_r=0.008,
                fw=(0.68, 0.15), hw=(0.46, 0.1), fold=6,
                legs=[(0.22, 0.24, 0.16), (0.15, 0.28, 0.0), (0.08, 0.27, -0.26)], knee_up=0.08, leg_r=0.016, basket=False)
HORNET_P = dict(clyp='#f3a845', abd_dark='#3a2215', abd_light='#e39a2c', thorax='#2a1b13', head='#e8892a', eye='#2a1e16', mand='#3a2414',
                ant='#3a2618', ant_base='#d07a28', wing='#b8823e', wing_a=0.32, leg='#3a2618', foot='#d68a30', hi=0.15, th_hi=0.15, head_hi=0.15)

def bee(name='bee', coll=None, palette=None):
    P = dict(BEE_P); P.update(palette or {}); return _insect(name, BEE_S, P, coll)

def hornet(name='hornet', coll=None):
    return _insect(name, HORNET_S, HORNET_P, coll)

def larva(name='larva', size=0.45, coll=None):
    """C-shaped white grub lying curled in its cell (axis = local z out of the cell)"""
    pts = []
    for i in range(13):
        a = math.radians(-150 + 300 * i / 12); pts.append(Vector((math.cos(a) * size * 0.28, math.sin(a) * size * 0.28, 0.0)))
    rad = [size * 0.13 * (0.6 + 0.4 * math.sin(math.pi * i / 12)) for i in range(13)]
    o = sweep(name, pts, rad, gloss_toon('larva', '#fbf4e4', hi_k=0.35, cut=0.55, dark=0.88), coll, n=10, ink=0.01)
    return o

def as_collection(root, cname):
    """move an insect (root + parts) into its own collection so it can be instanced cheaply many times"""
    c = bpy.data.collections.new(cname)
    for o in [root] + [bpy.data.objects[n] for n in root['parts']]:
        for uc in list(o.users_collection): uc.objects.unlink(o)
        c.objects.link(o)
    root.location = (0, 0, 0)
    return c

def instance(cname, mw, name='inst'):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = bpy.data.collections[cname]
    bpy.context.scene.collection.objects.link(e); e.matrix_world = mw; return e

def place(pos, normal, spin, scale=1.0, lift=0.0):
    """matrix that stands an insect on a surface: its up (+z) along normal, spun about it"""
    n = Vector(normal).normalized(); q = Vector((0, 0, 1)).rotation_difference(n)
    return Matrix.Translation(Vector(pos) + n * lift) @ q.to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Z') @ Matrix.Scale(scale, 4)

def ink_px(cam, px, target=None, res=None):
    """ink lines ~px pixels wide: scene objects use their own camera distance, instanced insects use the target's"""
    sc = bpy.context.scene; cw = cam.matrix_world.translation; lens = cam.data.lens; sw = cam.data.sensor_width
    resx = res or max(sc.render.resolution_x, sc.render.resolution_y)
    insc = set(o.name for o in sc.objects)
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'ink' not in o.modifiers: continue
        if o.name in insc and target is None or (o.name in insc and o.get('own_ink')):
            d = (o.matrix_world.translation - cw).length
        elif o.name in insc and not o.parent:
            d = (o.matrix_world.translation - cw).length
        else:
            d = (Vector(target) - cw).length if target is not None else (o.matrix_world.translation - cw).length
        w = px * d * sw / lens / resx * o.get('inkk', 1.0)
        o.modifiers['ink'].thickness = w / max(max(o.matrix_world.to_scale()), 1e-6)

def bake(root, ink=None):
    """merge an insect's parts into 2 meshes (inked body + un-inked fur) so it can be instanced hundreds of times"""
    parts = [bpy.data.objects[n] for n in root['parts']]
    groups = {'body': [p for p in parts if '_fur' not in p.name], 'fur': [p for p in parts if '_fur' in p.name]}
    inv = root.matrix_world.inverted(); out = []
    bpy.context.view_layer.update()
    for g, objs in groups.items():
        if not objs: continue
        bm = bmesh.new(); mats = []
        for p in objs:
            me = p.data; slots = [m for m in me.materials if m and m.name != 'ink']
            remap = []
            for m in slots:
                if m not in mats: mats.append(m)
                remap.append(mats.index(m))
            tmp = me.copy(); tmp.transform(inv @ p.matrix_world)
            off = len(bm.verts); bm.verts.ensure_lookup_table()
            vmap = [bm.verts.new(v.co) for v in tmp.vertices]
            for f in tmp.polygons:
                try:
                    nf = bm.faces.new([vmap[i] for i in f.vertices]); nf.material_index = remap[min(f.material_index, len(remap) - 1)]; nf.smooth = f.use_smooth
                except ValueError: pass
            bpy.data.meshes.remove(tmp)
        me = bpy.data.meshes.new(root.name + '_' + g); bm.to_mesh(me); bm.free()
        for m in mats: me.materials.append(m)
        o = bpy.data.objects.new(root.name + '_' + g, me)
        for c in root.users_collection: c.objects.link(o)
        o.parent = root
        if g == 'body': outline(o, ink if ink else 0.01)
        out.append(o)
    for p in parts: bpy.data.objects.remove(p)
    root['parts'] = [o.name for o in out]
    return root
