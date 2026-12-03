# Archer fish vs dragonfly: the two characters, built from scratch from real photos (refs/fish_*.jpg, refs/fly_*.jpg).
# No previous hero or base rig is used (aadi: no reuse of the old films' characters).
#   archer_fish(name)  -> banded archerfish (Toxotes jaculatrix), ~20 cm: silver, laterally compressed, STRAIGHT FLAT BACK
#                         from the snout to the dorsal fin, pointed head with a big upturned mouth (lower jaw juts), big eye
#                         high and forward, 5 black wedge bars hanging from the back, dorsal + anal fins far back, pale tail.
#   dragonfly(name)    -> fulvous forest skimmer (Neurothemis fulvia), matched to aadi's photo refs/user_dragonfly.jpg, ~4 cm:
#                         wings red-brown with a dense net of veins over most of their length and CLEAR tips, tan/pinkish
#                         thorax, red abdomen with dark segment rings, eyes red on top and silver-grey below, reddish legs.
#                         Perches with its wings raised and pushed forward.
# Both: one smooth sculpted body (metaballs -> one mesh), look-A toon shader + ink, expression brows, simple FK rigs.
import bpy, bmesh, math, json, os, sys
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs')):
    if p not in sys.path: sys.path.insert(0, p)
from common import toon, outline, srgb, prim, coll
from rigbase import blob_mesh, paint_zones          # generic sculpt + vertex-colour tools only (no character data)

MOODS = ('calm', 'determined', 'surprised', 'happy')

def _blob(name, parts, res, col, K=None):
    """metaball sculpt at a working scale (Blender clamps metaball resolution to >= 5 mm, too coarse for a 4 cm insect),
    then shrunk back: one smooth watertight mesh at the true size"""
    big = max(max(abs(c) for c in (p[2] if p[0] != 'cap' else (p[3],))) for p in parts)
    K = K or max(1.0, 0.012 / res)
    sp = []
    for p in parts:
        if p[0] == 'cap': sp.append(('cap', tuple(x * K for x in p[1]), tuple(x * K for x in p[2]), p[3] * K))
        else: sp.append((p[0], tuple(x * K for x in p[1]), tuple(x * K for x in p[2])))
    ob = blob_mesh(name, sp, res * K, col)
    for v in ob.data.vertices: v.co /= K
    return ob

def _armature(name, bones, col):
    arm = bpy.data.armatures.new(name + '_arm'); ao = bpy.data.objects.new(name + '_rig', arm); col.objects.link(ao)
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for b, h, t, p in bones:
        eb = arm.edit_bones.new(b); eb.head = h; eb.tail = t
        if p: eb.parent = arm.edit_bones[p]; eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT'); ao.data.display_type = 'STICK'
    for pb in ao.pose.bones: pb.rotation_mode = 'XYZ'
    return ao

def _skin(ao, mesh, groups):
    """smooth weights along x: groups = [(bone, x_centre, half_width)] -> normalised falloff weights (no bone-heat failures on thin bodies)"""
    for b, *_ in groups: mesh.vertex_groups.new(name=b)
    for v in mesh.data.vertices:
        ws = [(b, max(0.0, 1 - abs(v.co.x - xc) / hw)) for b, xc, hw in groups]; s = sum(w for _, w in ws) or 1.0
        for b, w in ws:
            if w > 0: mesh.vertex_groups[b].add([v.index], w / s, 'REPLACE')
    m = mesh.modifiers.new('arm', 'ARMATURE'); m.object = ao; mesh.parent = ao
    mesh.modifiers.move(len(mesh.modifiers) - 1, 0)

def _attach(o, ao, bone):
    mw = o.matrix_world.copy(); o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_world = mw

def _smooth(pts, n=6):
    """closed Catmull-Rom resample: a few control points -> a smooth outline (no faceted fins)"""
    P = [Vector(p) for p in pts]; out = []; m = len(P)
    for i in range(m):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return out

def _flat(name, outline_pts, mat, col, thick=0.0012, ink=0.0016, smooth=True):
    """a thin fin/wing plate from a closed outline (control points, smoothed) in a plane (fan from the centroid)"""
    if smooth: outline_pts = _smooth(outline_pts)
    c = sum((Vector(p) for p in outline_pts), Vector()) / len(outline_pts)
    me = bpy.data.meshes.new(name); bm = bmesh.new(); vc = bm.verts.new(c); vs = [bm.verts.new(p) for p in outline_pts]
    for i in range(len(vs)): bm.faces.new((vc, vs[i], vs[(i + 1) % len(vs)]))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(mat)
    s = o.modifiers.new('thick', 'SOLIDIFY'); s.thickness = thick; s.offset = 0.0
    if ink: outline(o, ink)
    return o

def _subdiv(ob, cuts=1):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
    for pl in ob.data.polygons: pl.use_smooth = True

def _pupil_moods(ob):
    """expressions in the eye itself (read at phone size): surprised = small pupil, happy = squint arc, determined = flat top"""
    ob.shape_key_add(name='calm')
    for ex in MOODS[1:]:
        sk = ob.shape_key_add(name=ex, from_mix=False)
        for v, d in zip(sk.data, ob.data.vertices):
            x, y, z = d.co
            if ex == 'surprised': v.co = d.co * 0.6
            elif ex == 'happy': v.co = (x, y, 0.15 + 0.35 * z - 0.35 * (1 - min(1.0, x * x)))
            elif ex == 'determined': v.co = (x, y, min(z, 0.15) if z > 0 else z)

def _brow(name, centre, r, side, col, color, shapes, along=Vector((1, 0, 0))):
    """dark cartoon brow arc above a side-facing eye with mood shape keys; shapes[mood] = (height, front_raise, arch) in eye radii"""
    def pts(h, raise_, arch, n=8):
        out = []
        for i in range(n):
            u = i / (n - 1); x = (u - 0.5) * 2.2 * r
            out.append(Vector((x, side * 0.25 * r, h * r + raise_ * r * (u - 0.5) * 2 + arch * r * (1 - (2 * u - 1) ** 2))))
        return out
    ring = 6; tr = 0.2 * r
    def tube(c):
        vs = []
        for i, p in enumerate(c):
            t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); n1 = Vector((0, 1, 0)); n2 = t.cross(n1).normalized()
            w = tr * (0.55 + 0.45 * math.sin(math.pi * i / (len(c) - 1)))
            vs += [p + (n1 * math.cos(2 * math.pi * j / ring) + n2 * math.sin(2 * math.pi * j / ring)) * w for j in range(ring)]
        return vs
    base = tube(pts(*shapes['calm'])); me = bpy.data.meshes.new(name); bm = bmesh.new(); V = [bm.verts.new(p) for p in base]; n = len(base) // ring
    for i in range(n - 1):
        for j in range(ring): bm.faces.new((V[i * ring + j], V[i * ring + (j + 1) % ring], V[(i + 1) * ring + (j + 1) % ring], V[(i + 1) * ring + j]))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); me.materials.append(toon('brow' + color, color)); ob.location = centre
    ob.shape_key_add(name='calm')
    for ex in MOODS[1:]:
        sk = ob.shape_key_add(name=ex, from_mix=False)
        for v, p in zip(sk.data, tube(pts(*shapes[ex]))): v.co = p
    return ob

def set_mood(rig, mood, frame=None):
    for o in rig.children_recursive:
        if o.type == 'MESH' and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]:
                if kb.name.startswith('m_'): continue                  # mouth/gill keys are driven separately
                kb.value = 1.0 if kb.name == mood else 0.0
                if frame is not None: kb.keyframe_insert('value', frame=frame)

def set_key(rig, key, value, frame=None):
    """drive a non-mood shape key on any part (fish: m_open = mouth open, m_gill = gill covers flared)"""
    for o in rig.children_recursive:
        if o.type == 'MESH' and o.data.shape_keys and key in o.data.shape_keys.key_blocks:
            kb = o.data.shape_keys.key_blocks[key]; kb.value = value
            if frame is not None: kb.keyframe_insert('value', frame=frame)

# ------------------------------------------------------------------------------------------------ archer fish
# colours sampled from aadi's reference photo (refs/user_fish.jpg)
FISH = dict(L=0.20, silver='#e4e9e6', back='#b9bfa6', belly='#f7f8f2', bar='#22202a', scale='#bcc6cf', fin='#dfe2d4', fin_dark='#2f3a2c',
            tail='#b8cc3c', tail_base='#dfe6b0', dorsal='#c6d44e', pect='#dde3dc', iris='#c4d2dc', ring='#5f7486', mouth='#3a2a26')

def _fish_top(x, L):
    """the straight dorsal line: from the snout tip up to the dorsal-fin origin, then the back curves down to the tail"""
    xs, zs = 0.50 * L, 0.035 * L                 # snout tip (top lip)
    xd, zd = -0.12 * L, 0.235 * L                # dorsal fin origin (highest point of the back)
    if x >= xd: return zs + (zd - zs) * (xs - x) / (xs - xd)
    u = (xd - x) / (xd + 0.45 * L); return zd - (zd - 0.07 * L) * u ** 1.6

def archer_fish(name='archer_fish', col=None, **over):
    P = dict(FISH); P.update(over); L = P['L']; col = col or coll(name)
    s = L / 0.20
    parts = [('ell', (0.00 * L, 0, 0.0), (0.33 * L, 0.085 * L, 0.235 * L)),          # deep compressed body
             ('ell', (0.27 * L, 0, -0.01 * L), (0.24 * L, 0.075 * L, 0.17 * L)),        # head
             ('ell', (0.42 * L, 0, -0.005 * L), (0.10 * L, 0.040 * L, 0.055 * L)),      # snout (pointed)
             ('ell', (0.47 * L, 0, -0.03 * L), (0.06 * L, 0.035 * L, 0.035 * L)),       # lower jaw (juts forward, upturned mouth)
             ('ell', (-0.30 * L, 0, 0.03 * L), (0.16 * L, 0.05 * L, 0.11 * L)),         # rear body
             ('cap', (-0.30 * L, 0, 0.03 * L), (-0.45 * L, 0, 0.035 * L), 0.045 * L)]   # caudal peduncle
    body = _blob(name + '_body', parts, 0.0009 * s, col)
    # sculpt: flatten the back to the straight dorsal line, flatten the sides (compressed), round the belly
    for v in body.data.vertices:
        t = _fish_top(v.co.x, L)
        if v.co.z > t: v.co.z = t + (v.co.z - t) * 0.15
        if v.co.x > 0.22 * L:                                             # pointed head: the throat line rises to the mouth tip
            u = min(1.0, (v.co.x - 0.22 * L) / (0.30 * L)); bot = -0.16 * L + 0.17 * L * u ** 1.3
            if v.co.z < bot: v.co.z = bot + (v.co.z - bot) * 0.2
            v.co.y *= 1.0 - 0.35 * u ** 1.5                               # and narrows to a point seen from above
        v.co.y *= 0.92
    # blotches (aadi's photo): 4 big rounded dark blotches high on the flank, a thin silver strip left above them, the first
    # (behind the gill) smaller; plus a small round spot on the caudal peduncle. (x centre, half-width, top gap, half-height)
    BLOTS = [(0.180, 0.030, 0.030, 0.062), (0.095, 0.054, 0.016, 0.088), (-0.085, 0.060, 0.014, 0.092), (-0.265, 0.052, 0.018, 0.082)]
    PED = (-0.405, 0.030, 0.035, 0.032)
    def zone(x, y, z, nz):
        xr, zr = x / L, z / L; top = _fish_top(x, L) / L; d = top - zr
        for (xc, w, gap, h) in BLOTS:
            k = min(1.0, max(0.0, (d - gap) / (2 * h)))                  # v9 (critic r4 B4): wedge bands - broad at the back, narrowing down the flank (photo)
            u = (xr - xc) / (w * (1.25 - 0.55 * k)); v = (d - gap - h) / h
            if abs(u) ** 2.6 + abs(v) ** 2.6 < 1.0: return 3
        xc, w, zc, h = PED
        if ((xr - xc) / w) ** 2 + ((zr - zc) / h) ** 2 < 1.0: return 3
        if d < 0.035: return 1                                            # olive-grey back
        if zr < -0.13: return 2                                           # white belly
        # lower flank: rows of blue-grey scale dots (photo), a diamond lattice
        if -0.13 < zr < -0.01 and -0.30 < xr < 0.12:
            a, b = (xr / 0.028), (zr / 0.024)
            if (abs(a - round(a)) < 0.22 and abs(b - round(b)) < 0.22 and (round(a) + round(b)) % 2 == 0): return 4
        return 0
    _subdiv(body, 3)                                                  # finer mesh first: smooth blotch edges, no sawtooth
    paint_zones(body, zone, [P['silver'], P['back'], P['belly'], P['bar'], P['scale']]); outline(body, 0.0016 * s)
    # mouth: a dark upturned gape line on each side + mouth open shape key on the jaw
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [tuple(pl.vertices) for pl in body.data.polygons])   # mesh only, not the ink shell
    mm = toon('fishmouth', P['mouth'])
    eye_c = Vector((0.32 * L, 0.048 * L, 0.06 * L)); er = 0.056 * L           # BIG eye, high and forward
    EW = toon('fisheye_iris', P['iris']); PU = toon('fisheye_pupil', '#0d0d10', emit=True); HL = toon('hl', '#ffffff', emit=True)
    RG = toon('fisheye_ring', P['ring'])
    extras = []
    for sd in (-1, 1):
        c = Vector((eye_c.x, sd * eye_c.y, eye_c.z))
        e = prim('uv_sphere', name + '_eye', c, (er, er * 0.55, er), EW, segments=20, ring_count=12, col=col); outline(e, 0.0012 * s)
        # photo: a big black pupil filling most of the eye, a thin blue-grey ring, then a pale silver iris rim
        rg = prim('uv_sphere', name + '_ring', c + Vector((0.003 * L, sd * er * 0.40, 0)), (er * 0.80, er * 0.2, er * 0.80), RG, segments=20, ring_count=10, col=col)
        pu = prim('uv_sphere', name + '_pupil', c + Vector((0.003 * L, sd * er * 0.50, 0)), (er * 0.68, er * 0.2, er * 0.68), PU, segments=20, ring_count=10, col=col)
        extras.append((rg, 'head')); _pupil_moods(pu)
        hl = prim('uv_sphere', name + '_hl', c + Vector((0.014 * L, sd * er * 0.55, er * 0.3)), (er * 0.2,) * 3, HL, segments=8, ring_count=6, col=col)
        br = _brow(name + '_brow', c + Vector((0, -sd * 0.006 * L, 0)), er, sd, col, '#2b2c30',   # r3: hugs the head
                   {'calm': (0.92, 0.0, 0.10), 'determined': (0.85, -0.45, 0.0), 'surprised': (1.02, 0.2, 0.22), 'happy': (0.92, 0.0, 0.22)})   # r2: kept low, on the head
        # gape: a curve from the snout tip back and UP (upturned mouth); mood keys so the mouth acts too (critic r2)
        def gpts(lift=0.0, ln=1.0):
            return [Vector((0.505 * L - 0.026 * L * k * ln, sd * (0.016 * L + 0.007 * L * k), 0.020 * L - 0.016 * L * k + lift * L * (k / 4) ** 2)) for k in range(5)]
        g = _tube(name + '_gape', gpts(), 0.009 * L, mm, col)
        g.shape_key_add(name='calm')
        for mood, (lift, ln) in (('determined', (-0.004, 1.15)), ('surprised', (-0.018, 0.8)), ('happy', (0.022, 1.1))):
            tmp = _tube('_tmp', gpts(lift, ln), 0.009 * L, mm, col); sk = g.shape_key_add(name=mood, from_mix=False)
            for v, w in zip(sk.data, tmp.data.vertices): v.co = w.co
            bpy.data.objects.remove(tmp)
        # r4: open mouth = a dark wedge between the lips on each side (zero area when shut), the lower jaw hinges down
        Hx, Hz, Tx, Tz = 0.40 * L, -0.030 * L, 0.512 * L, 0.018 * L
        _h = bvh.ray_cast(Vector((0.46 * L, sd * 0.3 * L, -0.005 * L)), Vector((0, -sd, 0))); yb = (_h[0].y if _h[0] is not None else sd * 0.03 * L) + sd * 0.0025 * L
        def jaw_rot(x, z, a=0.65):
            dx, dz = x - Hx, z - Hz; return Hx + dx * math.cos(a) + dz * math.sin(a), Hz - dx * math.sin(a) + dz * math.cos(a)
        lx, lz = jaw_rot(Tx, Tz - 0.004 * L)
        wme = bpy.data.meshes.new(name + '_mouthgap'); bm_ = bmesh.new()
        wv = [bm_.verts.new(q) for q in ((Hx, yb, Hz), (Tx, yb, Tz), (Tx, yb, Tz - 0.001 * L))]; bm_.faces.new(wv); bm_.to_mesh(wme); bm_.free()
        wg = bpy.data.objects.new(name + '_mouthgap', wme); col.objects.link(wg); wme.materials.append(toon('mouthin', '#4a1518'))
        wg.shape_key_add(name='basis'); kk = wg.shape_key_add(name='m_open', from_mix=False); kk.data[2].co = Vector((lx, yb, lz))
        extras.append((wg, 'head'))
        # gill cover (operculum): a clear dark crescent from the nape to the throat, bulging back, ON the body surface;
        # plus the lower-jaw line from the gape down and back under the eye (critic r1/r2: no jaw, no gill cover)
        def onbody(x, z):
            hit = bvh.ray_cast(Vector((x, sd * 0.3 * L, z)), Vector((0, -sd, 0)))
            return (hit[0] + Vector((0, sd * 0.006 * L, 0))) if hit[0] is not None else Vector((x, sd * 0.07 * L, z))   # v9 (critic r4 M5): sits clear of the subdivided skin, no gaps
        gp = [onbody(0.262 * L - 0.052 * L * math.sin(a), 0.110 * L * math.cos(a) - 0.035 * L) for a in [0.25 + (math.pi - 0.45) * k / 24 for k in range(25)]]
        gl = _tube(name + '_gill', gp, 0.0085 * L, toon('gill', '#2c3634'), col, ring=10)   # v6: smooth in close-up
        gl.shape_key_add(name='basis'); sk = gl.shape_key_add(name='m_gill', from_mix=False)
        for v in sk.data: v.co.y += sd * 0.030 * L; v.co.x -= 0.045 * L           # v5: a flare you can see (was 2 mm)
        # v5: red gill tissue revealed behind the flared cover (zero width when shut), so "slam shut" reads in close-up
        gme = bpy.data.meshes.new(name + '_gillred'); bm_ = bmesh.new()
        fr = [bm_.verts.new(q - Vector((0, sd * 0.001 * L, 0))) for q in gp]; bk = [bm_.verts.new(q - Vector((0, sd * 0.001 * L, 0))) for q in gp]
        for k in range(len(gp) - 1): bm_.faces.new((fr[k], fr[k + 1], bk[k + 1], bk[k]))
        bm_.to_mesh(gme); bm_.free(); gr = bpy.data.objects.new(name + '_gillred', gme); col.objects.link(gr); gme.materials.append(toon('gillred', '#b5423c'))
        gr.shape_key_add(name='basis'); sk = gr.shape_key_add(name='m_gill', from_mix=False)
        for k in range(len(gp), 2 * len(gp)): sk.data[k].co.y += sd * 0.030 * L; sk.data[k].co.x -= 0.045 * L
        extras.append((gr, 'head'))
        jp = [onbody(x * L, z * L) for x, z in ((0.47, -0.012), (0.44, -0.034), (0.40, -0.056), (0.36, -0.072), (0.33, -0.080))]
        jw = _tube(name + '_jaw', jp, 0.0045 * L, toon('gill', '#2c3634'), col)
        jw.shape_key_add(name='basis'); sk = jw.shape_key_add(name='m_open', from_mix=False)
        for v in sk.data:
            if v.co.x > 0.40 * L:
                a = 0.65 * min(1.0, (v.co.x - 0.40 * L) / (0.03 * L)); dx, dz = v.co.x - 0.40 * L, v.co.z + 0.030 * L
                v.co.x, v.co.z = 0.40 * L + dx * math.cos(a) + dz * math.sin(a), -0.030 * L - dx * math.sin(a) + dz * math.cos(a)
        extras += [(e, 'head'), (pu, 'head'), (hl, 'head'), (br, 'head'), (g, 'head'), (gl, 'head'), (jw, 'head')]
    # fins (thin plates, toon + ink): dorsal and anal far back; pale tail; yellow pectorals; small pelvics
    FM = toon('fin', P['fin']); FD = toon('fin_dark', P['fin_dark']); TM = toon('tail', P['tail']); PM = toon('pect', P['pect'])
    DM = toon('dorsal', P['dorsal']); TB = toon('tail_base', P['tail_base'])
    def arc(p0, p1, h, n=9, sag=0.0):
        a, b = Vector(p0), Vector(p1); out = []
        for k in range(n):
            u = k / (n - 1); q = a.lerp(b, u); q.z += h * math.sin(math.pi * u) ** 0.8 + sag * u; out.append(q)
        return out
    zt = lambda x: _fish_top(x, L)
    dors = [Vector((-0.13 * L, 0, zt(-0.13 * L) - 0.015 * L))] + [Vector((x * L, 0, z * L)) for x, z in ((-0.18, 0.31), (-0.25, 0.33), (-0.32, 0.27), (-0.37, 0.15))] + [Vector((-0.33 * L, 0, zt(-0.33 * L) - 0.015 * L))]
    dor = _flat(name + '_dorsal', dors, DM, col)                       # photo: yellow-green dorsal with a dark patch at its base
    patch = _flat(name + '_dpatch', [Vector((x * L, 0, z * L)) for x, z in ((-0.20, 0.215), (-0.23, 0.27), (-0.29, 0.255), (-0.32, 0.20), (-0.27, 0.17))], FD, col, ink=0)
    for q in (patch,): q.scale.y = 3.5
    anal = [Vector((x * L, 0, z * L)) for x, z in ((-0.06, -0.17), (-0.14, -0.27), (-0.25, -0.30), (-0.34, -0.22), (-0.38, -0.08), (-0.31, -0.06), (-0.16, -0.13))]
    an = _flat(name + '_anal', anal, FM, col)
    tl = [Vector((x * L, 0, z * L)) for x, z in ((-0.44, 0.03), (-0.52, 0.17), (-0.60, 0.20), (-0.63, 0.10), (-0.615, 0.03), (-0.63, -0.05), (-0.60, -0.14), (-0.52, -0.12))]
    tail = _flat(name + '_tail', tl, TM, col)                          # photo: yellow-green tail, paler at the base
    tbase = _flat(name + '_tailbase', [Vector((x * L, 0, z * L)) for x, z in ((-0.44, 0.03), (-0.49, 0.10), (-0.52, 0.03), (-0.49, -0.06))], TB, col, ink=0)
    tbase.scale.y = 3.5
    pects = []
    for sd in (-1, 1):
        pc = [Vector((x * L, sd * (0.072 + 0.10 * (0.12 - x)) * L, z * L)) for x, z in ((0.12, -0.05), (0.05, -0.03), (0.00, -0.06), (0.03, -0.09), (0.10, -0.08))]
        pects.append(_flat(name + '_pect', pc, PM, col, ink=0))     # photo: pale, nearly see-through (no ink: read as a smile)
        pv = [Vector((x * L, sd * 0.03 * L, z * L)) for x, z in ((0.12, -0.17), (0.04, -0.25), (0.02, -0.21), (0.08, -0.17))]
        pects.append(_flat(name + '_pelvic', pv, FM, col, ink=0.0012 * s))
    # rig: an FK spine for the swim wave; head bone carries eyes, mouth, gills
    bones = [('root', (0.0, 0, 0), (0.0, 0, 0.05 * L), None),
             ('head', (0.12 * L, 0, 0), (0.50 * L, 0, 0), 'root'),
             ('b1', (0.12 * L, 0, 0), (-0.10 * L, 0, 0), 'root'),
             ('b2', (-0.10 * L, 0, 0), (-0.30 * L, 0, 0), 'b1'),
             ('b3', (-0.30 * L, 0, 0), (-0.45 * L, 0, 0), 'b2'),
             ('tail', (-0.45 * L, 0, 0), (-0.62 * L, 0, 0), 'b3')]
    ao = _armature(name, bones, col)
    _skin(ao, body, [('head', 0.30 * L, 0.22 * L), ('b1', 0.02 * L, 0.20 * L), ('b2', -0.20 * L, 0.16 * L), ('b3', -0.37 * L, 0.12 * L), ('tail', -0.52 * L, 0.10 * L)])
    for o, b in extras: _attach(o, ao, b)
    _attach(dor, ao, 'b2'); _attach(patch, ao, 'b2'); _attach(an, ao, 'b2'); _attach(tail, ao, 'tail'); _attach(tbase, ao, 'tail')
    # v8 (look quality, PETOPIA): inner lines. Fin rays fan from each fin base to its edge, on both faces, in a darker tint of the fin
    def rays(base, edge_pts, colhex, bone, nm):
        for sd in (-1, 1):
            for q in edge_pts[1:-1]:
                b0 = Vector(base) + Vector((0, sd * 0.0035 * L, 0)); q1 = Vector(q).lerp(Vector(base), 0.08) + Vector((0, sd * 0.0035 * L, 0))
                r_ = _tube(name + '_ray' + nm, [b0.lerp(q1, k / 5) for k in range(6)], 0.0028 * L, toon('ray' + colhex, colhex), col, ring=5)
                _attach(r_, ao, bone)
    rays((-0.44 * L, 0, -0.01 * L), tl[1:], '#7d9420', 'tail', 't')
    rays((-0.25 * L, 0, zt(-0.25 * L) - 0.01 * L), dors[1:-1] + [dors[-1]], '#8a9b2c', 'b2', 'd')
    rays((-0.22 * L, 0, -0.14 * L), anal[1:5], '#a9ae9a', 'b2', 'a')
    for o in pects: _attach(o, ao, 'b1')
    # mouth open (gulp) shape key: the jaw tip drops a little
    body.shape_key_add(name='basis'); sk = body.shape_key_add(name='m_open', from_mix=False)
    for v, d in zip(sk.data, body.data.vertices):                       # r4: the lower jaw hinges down below the lip line
        Hx, Hz = 0.40 * L, -0.030 * L; lip = Hz + (0.018 * L - Hz) * (d.co.x - Hx) / (0.112 * L)
        if d.co.x > Hx and d.co.z < lip:
            a = 0.65 * min(1.0, (d.co.x - Hx) / (0.03 * L)); dx, dz = d.co.x - Hx, d.co.z - Hz
            v.co.x, v.co.z = Hx + dx * math.cos(a) + dz * math.sin(a), Hz - dx * math.sin(a) + dz * math.cos(a)
    ao['rigmeta'] = json.dumps(dict(kind='fish', L=L, mouth=[0.52 * L, 0, 0.0], eye=list(eye_c)))
    ao['kind'] = 'char'
    for c in ao.children_recursive: c['kind'] = 'char'
    set_mood(ao, 'calm', frame=1)
    return ao

def _tube(name, pts, r, mat, col, ring=6, ink=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); V = []
    n1 = None
    for i, p in enumerate(pts):                                           # v9: parallel-transport frame (no flip/twist kinks along curves)
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if n1 is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)); n1 = t.cross(up).normalized()
        else:
            n1 = (n1 - t * n1.dot(t)).normalized()
        n2 = t.cross(n1).normalized()
        V += [bm.verts.new(p + (n1 * math.cos(2 * math.pi * j / ring) + n2 * math.sin(2 * math.pi * j / ring)) * r) for j in range(ring)]
    for i in range(len(pts) - 1):
        for j in range(ring): bm.faces.new((V[i * ring + j], V[i * ring + (j + 1) % ring], V[(i + 1) * ring + (j + 1) % ring], V[(i + 1) * ring + j]))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(mat)
    if ink: outline(o, ink)
    return o

# ------------------------------------------------------------------------------------------------ fish motion (FK, one global clock)
def fish_pose(ao, f, amp=1.0, phase=0.0, bend=0.0, pitch=0.0, roll=0.0):
    """swim wave: yaw sine travelling back along the spine (amplitude grows to the tail); bend = extra C-curve (turns, jumps)"""
    for i, b in enumerate(('b1', 'b2', 'b3', 'tail')):
        k = (0.10, 0.22, 0.38, 0.55)[i] * amp
        ang = k * math.sin(phase - 1.1 * i) + bend * (0.2 + 0.25 * i)
        pb = ao.pose.bones[b]; pb.rotation_euler = (0, 0, ang); pb.keyframe_insert('rotation_euler', frame=f)
    hb = ao.pose.bones['head']; hb.rotation_euler = (0, 0, -0.08 * amp * math.sin(phase + 0.6)); hb.keyframe_insert('rotation_euler', frame=f)

def fish_path(ao, frames, pos_fn, fps=30, beat=3.0, amp_fn=lambda t: 1.0, bend_fn=lambda t: 0.0):
    """pos_fn(t) -> (Vector, heading, pitch); tail-beat frequency scales with speed so the body never 'slides' through the water"""
    ph = 0.0; prev = None
    for f in frames:
        t = (f - 1) / fps; p, hd, pt = pos_fn(t)
        sp = 0.0 if prev is None else (p - prev).length * fps; prev = p.copy()
        ph += 2 * math.pi * (1.2 + 9.0 * sp) / fps          # idle fin-ripple ~1.2 Hz, faster when moving (~1 tail beat per 0.11 m)
        ao.location = p; ao.rotation_euler = (0, -pt, hd); ao.keyframe_insert('location', frame=f); ao.keyframe_insert('rotation_euler', frame=f)
        fish_pose(ao, f, amp=amp_fn(t) * (0.35 + min(1.0, sp / 0.25)), phase=ph, bend=bend_fn(t))

# ------------------------------------------------------------------------------------------------ dragonfly
FLY = dict(L=0.042, red='#a93a28', red_dark='#4a140c', thorax='#b08870', eye='#e2352a', eye_low='#b9b4b6', leg='#b0503c',
           wing='#eef4f6', wing_red='#a0301e', vein='#5c1a12', stigma='#6a2016')

def dragonfly(name='dragonfly', col=None, **over):
    P = dict(FLY); P.update(over); L = P['L']; col = col or coll(name); s = L / 0.045
    # body along +x: head at +x. Thorax at the origin (wings and legs attach there).
    parts = [('ell', (0.0, 0, 0), (0.11 * L, 0.085 * L, 0.10 * L)),                         # thorax
             ('ell', (0.16 * L, 0, 0.01 * L), (0.07 * L, 0.10 * L, 0.08 * L)),               # head (between the eyes)
             ('cap', (-0.08 * L, 0, 0.0), (-0.22 * L, 0, 0.005 * L), 0.052 * L),            # abdomen base (photo: slender)
             ('cap', (-0.22 * L, 0, 0.005 * L), (-0.66 * L, 0, 0.0), 0.036 * L),
             ('cap', (-0.66 * L, 0, 0.0), (-0.86 * L, 0, -0.01 * L), 0.032 * L)]
    body = _blob(name + '_body', parts, 0.00035 * s, col)
    for v in body.data.vertices:
        if v.co.x < -0.08 * L: v.co.z *= 0.78                                               # flattened abdomen (skimmer)
    def zone(x, y, z, nz):
        xr = x / L
        if xr < -0.10 and int((xr + 0.10) / -0.085) != int((xr + 0.10 + 0.010) / -0.085): return 1   # dark segment rings
        if xr < -0.70: return 1                                                              # dark tail tip
        if xr > -0.09: return 2                                                              # tan thorax
        return 0
    paint_zones(body, zone, [P['red'], P['red_dark'], P['thorax']]); outline(body, 0.0009 * s)
    EM = toon('fly_eye', P['eye']); HL = toon('hl', '#ffffff', emit=True)
    extras = []
    for sd in (-1, 1):                                                                       # the two big eyes meet on top
        c = Vector((0.20 * L, sd * 0.075 * L, 0.06 * L))
        e = prim('uv_sphere', name + '_eye', c, (0.10 * L, 0.10 * L, 0.11 * L), EM, segments=20, ring_count=12, col=col)
        e.data.materials.clear(); cz = c.z                                                   # red on top, silver-grey below
        paint_zones(e, lambda x, y, z, nz: 0 if z > -0.15 else 1, [P['eye'], P['eye_low']]); outline(e, 0.0008 * s)
        hl = prim('uv_sphere', name + '_hl', c + Vector((0.05 * L, sd * 0.05 * L, 0.06 * L)), (0.025 * L,) * 3, HL, segments=8, ring_count=6, col=col)
        pu = prim('uv_sphere', name + '_pupil', c + Vector((0.06 * L, sd * 0.07 * L, 0.0)), (0.03 * L, 0.02 * L, 0.035 * L), toon('flypupil', '#3a0606', emit=True), segments=10, ring_count=6, col=col); _pupil_moods(pu)
        br = _brow(name + '_brow', c + Vector((0.01 * L, 0, -0.012 * L)), 0.10 * L, sd, col, '#4a0c0c',
                   {'calm': (1.05, 0.0, 0.15), 'determined': (0.95, -0.5, 0.0), 'surprised': (1.35, 0.35, 0.5), 'happy': (1.15, 0.0, 0.45)})
        extras += [(e, 'head'), (hl, 'head'), (pu, 'head'), (br, 'head')]
        # 3 legs per side: thin dark tubes from the thorax underside, bent at the knee, feet below the body
        for k, (ax, fx) in enumerate(((0.06, 0.16), (0.0, 0.02), (-0.06, -0.14))):
            pts = [Vector((ax * L, sd * 0.04 * L, -0.07 * L)), Vector(((ax + fx) * 0.5 * L, sd * 0.16 * L, -0.06 * L)), Vector((fx * L, sd * 0.20 * L, -0.20 * L))]
            extras.append((_tube(name + '_leg', pts, 0.008 * L, toon('flyleg', P['leg']), col, ring=4), 'thorax'))
    # wings (photo): red-brown over the inner ~70% with a net of dark veins, then clear glassy tips; small dark pterostigma
    WM = _wingmat(P['wing']); RM = _wingmat(P['wing_red'], 'flywing_red', 0.88); SM = toon('stigma', P['stigma'])
    wings = []
    for fore, x0, ln, ch in ((True, 0.05, 0.82, 0.17), (False, -0.04, 0.78, 0.22)):
        for sd in (-1, 1):
            n = 14; pts = []
            for k in range(n + 1):                                   # leading edge (straight-ish) then trailing edge (curved)
                u = k / n; pts.append(Vector((x0 * L + 0.03 * L * u, sd * ln * L * u, 0.0)))
            for k in range(n, -1, -1):
                u = k / n; w = ch * L * _wp(u) * (1.25 if (not fore and u < 0.3) else 1.0)
                pts.append(Vector((x0 * L + 0.03 * L * u - w, sd * ln * L * u, 0.0)))
            wg = _flat(name + ('_fwing' if fore else '_hwing'), pts[1:-1], WM, col, thick=0.0002 * s, ink=0, smooth=False)
            VM = toon('vein', P['vein'], emit=True); edge = pts[1:-1] + [pts[1]]
            UR = 0.70 if fore else 0.74                                  # where the red ends and the clear tip begins
            red = [Vector((p.x, p.y, 0.0003 * s)) for p in pts[1:-1] if abs(p.y) <= UR * ln * L]
            red.insert(0, Vector((x0 * L, sd * 0.004 * L, 0.0003 * s)))
            rp = _flat(name + '_wred', red, RM, col, thick=0.0003 * s, ink=0, smooth=False)
            veins = [_tube(name + '_wedge', [Vector(p) + Vector((0, 0, 0.0004 * s)) for p in edge], 0.00016 * s, VM, col, ring=4)]
            for f in (0.15, 0.35, 0.55, 0.78):                            # longitudinal veins
                veins.append(_tube(name + '_vein', [Vector((x0 * L + 0.03 * L * u - f * ch * L * _wp(u) * (1.25 if (not fore and u < 0.3) else 1.0),
                                                            sd * ln * L * u * 0.98, 0.0004 * s)) for u in [k / 12 for k in range(1, 12)]], 0.00008 * s, VM, col, ring=3))
            for k in range(3, 22):                                       # cross veins (the net), denser in the red part
                u = k / 23; w = ch * L * _wp(u) * (1.25 if (not fore and u < 0.3) else 1.0)
                veins.append(_tube(name + '_xvein', [Vector((x0 * L + 0.03 * L * u, sd * ln * L * u, 0.0004 * s)), Vector((x0 * L + 0.03 * L * u - w, sd * ln * L * (u - 0.01), 0.0004 * s))], 0.00006 * s, VM, col, ring=3))
            # the clear-tip boundary is darkest (photo): a slightly thicker vein along it
            ub = UR; wb = ch * L * _wp(ub)
            veins.append(_tube(name + '_bvein', [Vector((x0 * L + 0.03 * L * ub - wb * t, sd * ln * L * (ub - 0.02 * t), 0.0005 * s)) for t in (0, 0.5, 1)], 0.00014 * s, VM, col, ring=3))
            for vv in [rp] + veins:
                vv.parent = wg; vv.matrix_parent_inverse = wg.matrix_world.inverted()
            st = prim('cube', name + '_stigma', (x0 * L + 0.01 * L, sd * (ln - 0.08) * L, 0.0003 * s), (0.008 * L, 0.03 * L, 0.0003 * s), SM, col=col)
            st.parent = wg; st.matrix_parent_inverse = wg.matrix_world.inverted()
            parts_ = [st]
            wings.append((wg, ('fw_' if fore else 'hw_') + ('l' if sd > 0 else 'r'), parts_))
    bones = [('thorax', (0, 0, 0), (0, 0, 0.1 * L), None), ('head', (0.10 * L, 0, 0), (0.26 * L, 0, 0), 'thorax'),
             ('ab1', (-0.08 * L, 0, 0), (-0.40 * L, 0, 0), 'thorax'), ('ab2', (-0.40 * L, 0, 0), (-0.80 * L, 0, 0), 'ab1'),
             ('fw_l', (0.05 * L, 0, 0.06 * L), (0.05 * L, 0.3 * L, 0.06 * L), 'thorax'), ('fw_r', (0.05 * L, 0, 0.06 * L), (0.05 * L, -0.3 * L, 0.06 * L), 'thorax'),
             ('hw_l', (-0.04 * L, 0, 0.06 * L), (-0.04 * L, 0.3 * L, 0.06 * L), 'thorax'), ('hw_r', (-0.04 * L, 0, 0.06 * L), (-0.04 * L, -0.3 * L, 0.06 * L), 'thorax')]
    for wg, b, ps in wings: wg.location.z += 0.06 * L
    ao = _armature(name, bones, col)
    _skin(ao, body, [('head', 0.18 * L, 0.12 * L), ('thorax', 0.0 * L, 0.14 * L), ('ab1', -0.26 * L, 0.24 * L), ('ab2', -0.62 * L, 0.26 * L)])
    for o, b in extras: _attach(o, ao, b)
    for wg, b, ps in wings: _attach(wg, ao, b)
    ao['rigmeta'] = json.dumps(dict(kind='insect', L=L)); ao['kind'] = 'char'
    for c in ao.children_recursive: c['kind'] = 'char'
    set_mood(ao, 'calm', frame=1)
    return ao

def _wp(u):
    """wing chord profile along the span: swells from the base, ROUNDED tip (ellipse end, like a real dragonfly wing)"""
    u = max(0.0, min(1.0, u)); return math.sin(math.pi * u) ** 0.6 if u < 0.5 else (1 - (2 * u - 1) ** 2) ** 0.5

def _wingmat(col, name='flywing', alpha=0.30):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = (*srgb(col), 1); mx.inputs[0].default_value = alpha
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_transparent_shadow = True; return m

WSIGN = {'fw_l': 1, 'hw_l': 1, 'fw_r': 1, 'hw_r': 1}     # calibrated so +a lifts each wing tip

def fly_pose(ao, f, flap=None, spread=1.0, ab_lift=0.0):
    """flap: None = perched (wings flat out, slightly forward); else wing phase in radians (fore and hind wings out of phase)"""
    for b, off in (('fw_l', 0.0), ('fw_r', 0.0), ('hw_l', math.pi * 0.5), ('hw_r', math.pi * 0.5)):
        pb = ao.pose.bones[b]; a = 0.12 if flap is None else 0.25 + 0.6 * math.sin(flap + off)   # stroke biased up: never a cape
        pb.rotation_euler = Euler((WSIGN[b] * a, 0, 0)); pb.keyframe_insert('rotation_euler', frame=f)
    pb = ao.pose.bones['ab1']; pb.rotation_euler = (0, 0, 0); pb.rotation_euler = Euler((0, -ab_lift, 0)); pb.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------------------------------------ v9 (aadi #1): prey for the "deadliest sniper" montage
# Real archerfish prey (Schuster 2018; Rüschenbaum & Schlegel): spiders, grasshoppers, beetles and other insects on leaves and roots above the water.
def _group(name, col):
    g = bpy.data.objects.new(name, None); col.objects.link(g); return g

def _legs(name, g, col, mat, roots, spans, r, lift):
    for k, (a, b) in enumerate(zip(roots, spans)):
        a = Vector(a); b = Vector(b); knee = (a + b) / 2 + Vector((0, 0, lift))
        o = _tube(name + '_leg', [a, a.lerp(knee, 0.5), knee, knee.lerp(b, 0.5), b], r, mat, col, ring=6); o.parent = g

def spider(name='spider', col=None, L=0.030):
    col = col or coll(name); g = _group(name, col); BD = toon(name + '_b', '#5a3f2c'); DK = toon(name + '_d', '#33241a')
    ab = prim('uv_sphere', name + '_abd', (-0.30 * L, 0, 0.10 * L), (0.32 * L, 0.24 * L, 0.20 * L), BD, segments=16, ring_count=10, col=col); outline(ab, 0.0008)
    ce = prim('uv_sphere', name + '_ceph', (0.12 * L, 0, 0.09 * L), (0.20 * L, 0.17 * L, 0.11 * L), DK, segments=14, ring_count=8, col=col); outline(ce, 0.0008)
    for o in (ab, ce): o.parent = g
    roots, spans = [], []
    for sd in (-1, 1):
        for k, ang in enumerate((0.55, 0.20, -0.20, -0.60)):
            roots.append((0.12 * L, sd * 0.10 * L, 0.08 * L)); spans.append((0.12 * L + math.cos(ang) * 0.70 * L * (1 if k < 2 else 0.9), sd * (0.25 + 0.45 * math.sin(abs(ang) + 0.5)) * L, 0.0))
    _legs(name, g, col, DK, roots, spans, 0.022 * L, 0.20 * L)
    return g

def grasshopper(name='grasshopper', col=None, L=0.040):
    col = col or coll(name); g = _group(name, col); GR = toon(name + '_g', '#7fa83c'); GD = toon(name + '_gd', '#557a2a'); EY = toon(name + '_e', '#3a2c1e')
    b = _tube(name + '_body', [Vector((x * L, 0, (0.10 + 0.04 * math.sin(x * 3)) * L)) for x in (-0.50, -0.30, -0.10, 0.10, 0.25)], 0.09 * L, GR, col, ring=10); outline(b, 0.0008); b.parent = g
    h = prim('uv_sphere', name + '_head', (0.32 * L, 0, 0.14 * L), (0.10 * L, 0.08 * L, 0.11 * L), GR, segments=14, ring_count=8, col=col); outline(h, 0.0008); h.parent = g
    for sd in (-1, 1):
        e = prim('uv_sphere', name + '_eye', (0.36 * L, sd * 0.06 * L, 0.18 * L), (0.035 * L,) * 3, EY, segments=8, ring_count=6, col=col); e.parent = g
        th = _tube(name + '_hind', [Vector((-0.05 * L, sd * 0.07 * L, 0.10 * L)), Vector((-0.25 * L, sd * 0.12 * L, 0.32 * L)), Vector((-0.45 * L, sd * 0.13 * L, 0.02 * L))], 0.035 * L, GD, col, ring=6); th.parent = g
        an = _tube(name + '_ant', [Vector((0.38 * L, sd * 0.03 * L, 0.22 * L)), Vector((0.55 * L, sd * 0.10 * L, 0.38 * L)), Vector((0.70 * L, sd * 0.16 * L, 0.42 * L))], 0.008 * L, GD, col, ring=5); an.parent = g
    _legs(name, g, col, GD, [(0.15 * L, s_ * 0.06 * L, 0.06 * L) for s_ in (-1, 1)] + [(0.0, s_ * 0.06 * L, 0.06 * L) for s_ in (-1, 1)],
          [(0.28 * L, s_ * 0.18 * L, 0) for s_ in (-1, 1)] + [(0.02 * L, s_ * 0.20 * L, 0) for s_ in (-1, 1)], 0.018 * L, 0.06 * L)
    return g

def beetle(name='beetle', col=None, L=0.022):
    col = col or coll(name); g = _group(name, col); SH = toon(name + '_s', '#2f6b4a'); DK = toon(name + '_d', '#1c2a22')
    s_ = prim('uv_sphere', name + '_shell', (-0.05 * L, 0, 0.16 * L), (0.42 * L, 0.30 * L, 0.18 * L), SH, segments=16, ring_count=10, col=col); outline(s_, 0.0007); s_.parent = g
    h = prim('uv_sphere', name + '_head', (0.38 * L, 0, 0.12 * L), (0.12 * L, 0.14 * L, 0.09 * L), DK, segments=12, ring_count=8, col=col); outline(h, 0.0007); h.parent = g
    hl = prim('uv_sphere', name + '_hl', (0.0, -0.10 * L, 0.30 * L), (0.10 * L, 0.05 * L, 0.02 * L), toon('hl', '#ffffff', emit=True), segments=8, ring_count=5, col=col); hl.parent = g
    _legs(name, g, col, DK, [(x * L, s * 0.15 * L, 0.08 * L) for x in (0.2, 0.0, -0.2) for s in (-1, 1)], [(x * L + 0.08 * L, s * 0.42 * L, 0) for x in (0.25, 0.0, -0.3) for s in (-1, 1)], 0.03 * L, 0.10 * L)
    return g

def caterpillar(name='caterpillar', col=None, L=0.035, n=9):
    """a green caterpillar: a chain of segments (each its own object so it can crawl in a wave); returns (group, segments)"""
    col = col or coll(name); g = _group(name, col); GR = toon(name + '_g', '#8cc04a'); DK = toon(name + '_d', '#4d7a2a'); segs = []
    for i in range(n):
        r = 0.075 * L * (1.15 if i == 0 else 1.0)
        o = prim('uv_sphere', name + '_seg', (L * (0.5 - i / (n - 1)), 0, r), (r * 1.2, r, r), GR if i % 3 else DK, segments=12, ring_count=8, col=col); outline(o, 0.0006); o.parent = g; segs.append(o)
    return g, segs

def moth(name='moth', col=None, L=0.028):
    col = col or coll(name); g = _group(name, col); BR = toon(name + '_b', '#9a8062'); WG = toon(name + '_w', '#b79d78'); DK = toon(name + '_d', '#5e4a36')
    b = prim('uv_sphere', name + '_body', (0, 0, 0.05 * L), (0.30 * L, 0.07 * L, 0.06 * L), BR, segments=12, ring_count=8, col=col); outline(b, 0.0006); b.parent = g
    for sd in (-1, 1):                                                 # resting moth: wings folded back in a flat triangle over the body
        me = bpy.data.meshes.new(name + '_wing'); bm = bmesh.new()
        vs = [bm.verts.new(v) for v in ((0.18 * L, 0, 0.09 * L), (-0.42 * L, sd * 0.34 * L, 0.03 * L), (-0.30 * L, 0, 0.08 * L))]; bm.faces.new(vs); bm.to_mesh(me); bm.free()
        w = bpy.data.objects.new(name + '_wing', me); col.objects.link(w); me.materials.append(WG); outline(w, 0.0006); w.parent = g
        s_ = prim('uv_sphere', name + '_spot', (-0.12 * L, sd * 0.12 * L, 0.075 * L), (0.05 * L, 0.035 * L, 0.004 * L), DK, segments=8, ring_count=4, col=col); s_.parent = g
    return g
