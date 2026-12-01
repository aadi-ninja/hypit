# Mountain set pieces (added for "mountain goat vs snow leopard", 2026-11-30). Look A: toon + ink, flat-shaded rock facets.
#   build('cliff', x0,x1, z0,z1, face=fn(x,z)->y, ledges=[...], seed)  -> ONE faceted rock wall mesh (grey strata, snow on top)
#   build('ledge', path=[(x,z),...], width=0.36, face=fn, thick=0.16, seed) -> a narrow rock shelf stuck to the wall face
#   build('meadow', x0,x1,y0,y1, z=0, edge=None, seed)               -> alpine meadow slab (grass top, rock sides), with a rocky lip
#   build('peaks', loc, size, seed)                                   -> a backdrop range of faceted snowy peaks
#   build('boulder', loc, size, seed)                                 -> a low-poly rock gem (bigger cousin of rocks_plants.rock)
#   build('valley', x0,x1,y0,y1, z, seed)                             -> far valley floor below the gorge: pale green, tiny pines, a river
#   build('overhang', x0,x1, z, face, size=reach, thick, seed)         -> a faceted rock roof growing out of the wall (rooted in it, tapers at both ends)
#   build('buttress', loc=(x, ztop), width, z0=bottom, face, size=reach) -> a tall faceted rock rib on the wall face, dropping into the gorge mist
#   build('mountainside', x0,x1, z0,z1, face, seed)                    -> a natural, broken mountain face: ribs and gullies, blocky jointed
#                                                                        steps, tilted strata, lichen, snow in hollows, a jagged ridgeline
#   build('cracks', x0,x1, z0,z1, face, seed)                          -> vertical cracks and shadowed joint facets on the wall (breaks the 'layer cake')
# Rocks are low-poly grey gems with ink (style reference), the wall is flat-shaded so the facets read, cut faces have no ink.
import math, random, bmesh, bpy
from mathutils import Vector, noise
from common import toon, toon_base, outline, prim, srgb, group, parent_all, disp
from ground import bands_mat
VARIANTS = ('mountainside', 'scree', 'cliff', 'ledge', 'meadow', 'peaks', 'boulder', 'valley', 'overhang', 'buttress', 'cracks')
SUN_EULER = (math.radians(42), math.radians(12), math.radians(-28))      # the set's sun (build scripts use the same)

def _shade_mat(name, rgb_hex, alpha):
    """semi-transparent flat colour (no ink, no shadow): darkens the wall behind it (cracks, joint shadows, mist)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for x in list(N): N.remove(x)
    o = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    em.inputs[0].default_value = (*srgb(rgb_hex), 1); mx.inputs[0].default_value = alpha
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    return m

def _h(i, j, seed=0):
    """deterministic hash of a grid cell -> 0..1"""
    v = math.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453; return v - math.floor(v)

def side_relief(seed=0, calm=None):
    """relief(x, z) -> metres the rock stands OUT of the base face (toward the camera, -y): diagonal ribs and gullies plus
    blocky jointed steps (vertical joints, staggered bedding), the way a real broken mountainside looks; calm(x, z) -> 0..1
    flattens it where ledges are cut into the face"""
    def rel(x, z):
        u = x * 0.30 + z * 0.12                                     # ribs lean a little, like tilted bedding
        rib = 1.0 - abs(_nz(u, 0.37 * seed, 1.3)); rib = rib ** 3
        gul = abs(_nz(x * 0.11 + 3.0, z * 0.05, seed + 5.0))
        band = 0.55 if -2.5 < z < 8.0 else 1.0
        j = math.floor(z / 1.1); i = math.floor((x + (j % 2) * 0.8 + 0.3 * _nz(z * 0.4, seed)) / 1.6)
        r = band * (1.6 * rib - 0.9 * gul)                          # (per-block offsets made sawtooth slivers; joints are drawn as cracks)
        if calm is not None: r *= 1.0 - calm(x, z)
        return r
    return rel

def _fix_normals(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

def _tri(F):
    """quads -> triangles, so flat-shaded rock shows crisp facets"""
    out = []
    for f in F:
        if len(f) == 4: out += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
        else: out.append(f)
    return out
# rock strata (z, colour): light and mid greys with a warm band, value steps like the soil strata
ROCK_BANDS = [(-200, '#7d858e'), (-60, '#8b939b'), (-30, '#9aa1a8'), (-12, '#868e97'), (-4, '#a3a9af'), (0.6, '#8e959d'),
              (2.4, '#a7a29a'), (3.4, '#959ca4'), (6.5, '#adb3b9'), (8.0, '#8f979f'), (12.0, '#a2a8ae'), (17.0, '#c9ced3'), (21.0, '#f5f8ff')]
# warm alpine variant (mountain goat Gate 3 notes: the grey wall read dull): sandy/ochre strata with cool grey breaks, more saturation
WARM_BANDS = [(-200, '#8f8a8c'), (-60, '#a08f84'), (-30, '#b49c84'), (-12, '#9c8a7c'), (-4, '#c2a382'), (0.6, '#a88f78'),
              (2.4, '#d0ad80'), (3.4, '#b39478'), (5.2, '#c8a07a'), (6.6, '#e9eef6'), (8.0, '#f5f8ff')]
ROCK = '#979fa6'; ROCK_DARK = '#6f7780'; GRASS = '#9dcf68'; SNOW = '#f5f8ff'

def _nz(x, y, z=0.0): return noise.noise(Vector((x, y, z)))
def _fbm(x, y, z=0.0, o=3):
    a, f, s = 1.0, 1.0, 0.0
    for _ in range(o): s += a * _nz(x * f, y * f, z * f); a *= 0.5; f *= 2.03
    return s

def face_fn(base_y=3.0, lean=0.06, amp=0.35, seed=0):
    """the wall surface y(x, z): leans back a little with height, big soft bulges plus small facets"""
    def f(x, z):
        return base_y + lean * z + amp * _fbm(x * 0.18 + seed, z * 0.18, 0.3) + 0.08 * _nz(x * 0.9, z * 0.9, seed + 2.0)
    return f

def _mesh(name, verts, faces, mats, col=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
    for m in mats: me.materials.append(m)
    return o

def build(variant='cliff', x0=-16.0, x1=16.0, z0=-90.0, z1=26.0, y0=-8.0, y1=3.0, z=0.0, face=None, path=None, width=0.36, thick=0.16,
          loc=(0, 0, 0), size=1.0, step=0.7, back=12.0, seed=0, col=None, edge=None, snowline=19.0, bands=None, ledge_color='#a2a8ae',
          detail=1, color=None, avoid=None, rocky=False, clean=False, top_cap=None):
    rnd = random.Random(seed); face = face or face_fn(seed=seed)
    if variant == 'mountainside':
        # face(x, z) is the FULL surface (base + relief) the ledges also use. Grid finer in the action band; triangles + per-face
        # colours (flat facets): strata tilted ~20 deg, three shades per stratum, lichen/grass in cracks, snow on up-facing facets
        # high up, and a jagged ridgeline (top(x)) instead of a flat top edge.
        top0 = lambda x: max(snowline - 5.7, snowline - 5.0 + 2.6 * _fbm(x * 0.07, seed, 1.0) + 7.0 * max(0.0, 1.0 - abs(_nz(x * 0.16, seed + 2.0))) ** 4)
        top = (lambda x: min(top0(x), top_cap(x))) if top_cap else top0
        xs = [x0 + i * step for i in range(int((x1 - x0) / step) + 1)]
        zs = []; zz = z0
        while zz < z1:
            zs.append(zz); zz += step if -6 < zz < 13 else step * 2.5
        zs.append(z1)
        V = []
        for zv in zs:
            for x in xs:
                t = top(x); zq = min(zv, t); back = max(0.0, zv - t) * 0.9       # above the ridge: fold back behind it
                xj = x + 0.22 * step * _nz(x * 0.9, zv * 0.9, 5.0); zj = zq + (0.22 * step * _nz(zv * 0.9, x * 0.9, 7.0) if zv < t else 0.0)
                V.append((xj, face(xj, zj) + back, zj))
        nx = len(xs); F = []
        for j in range(len(zs) - 1):
            for i in range(nx - 1):
                a = j * nx + i
                if (i + j) % 2: F += [(a, a + 1, a + nx + 1), (a, a + nx + 1, a + nx)]      # alternate the diagonal: no long sliver rows
                else: F += [(a, a + 1, a + nx), (a + 1, a + nx + 1, a + nx)]
        nb = len(V); V += [(x, face(x, zv) + back_, zv) for zv in (z0, z1) for x in (x0, x1) for back_ in (12.0,)]
        F += [(0, nx - 1, nb + 1, nb)]                                                   # bottom skin only (a top skin showed above the ridge)
        me = bpy.data.meshes.new('mountainside'); me.from_pydata(V, [], F); me.update()
        ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'CORNER')
        STRATA = bands or ['#c99674', '#b5826c', '#d6ad88', '#a98d80', '#c3a48a', '#9d8a86', '#cf9f7c']
        LICHEN = ['#8fae6a', '#7d9f5f', '#a3b978']; SNOW_ = ['#f4f8fd', '#c9d8ec']
        for pl in me.polygons:
            c = pl.center; nrm = pl.normal; hh = _h(int(math.floor(c.x / 1.6)), int(math.floor(c.z / 1.1)), seed); hf = _h(pl.index, 3, seed)     # block tone + a little per facet
            if pl.index >= len(F) - 1: col_ = '#8f8580'
            elif c.z > snowline - 3.5 + 2.5 * _nz(c.x * 0.2, seed + 1.0) and nrm.z > 0.28: col_ = SNOW_[0] if nrm.x * 0.5 + nrm.z > 0.55 else SNOW_[1]
            elif c.z > top(c.x) - 0.6 and c.z > snowline - 2.0: col_ = SNOW_[0]
            elif False: pass                                                       # (lichen facets read as confetti: shrub clumps carry the green)
            else:
                k = int(math.floor((c.z + 0.36 * c.x + 0.8 * _nz(c.x * 0.15, c.z * 0.15, seed)) / 2.2)) % len(STRATA)
                base_ = Vector(srgb(STRATA[k])); f_ = 0.93 + 0.08 * hh + 0.06 * hf
                col_ = base_ * f_
            rgb = col_ if isinstance(col_, Vector) else Vector(srgb(col_))
            for li in pl.loop_indices: ca.data[li].color = (*rgb, 1)
            pl.use_smooth = False
        if clean:      # beaver look: big smooth strata (shader bands, warped), smooth shading, clean white snow on top
            CB = ['#d98f6a', '#c6cdd6', '#f0dcbc', '#c0705a', '#e3b88c', '#b5bfcb', '#ecd0a8']; BB = []; zb = -200.0      # warm red, cream, cool grey-blue (reads as distant haze behind close-ups)
            while zb < snowline - 2.2:
                BB.append((zb, CB[len(BB) % len(CB)])); zb += 2.4 if zb > -40 else 26.0          # (a colour ramp holds 32 stops)
            BB += [(snowline - 2.2, '#e9eef6'), (snowline - 1.6, '#f6f9fd')]               # snow only on the top: rock shows below it
            me.materials.clear(); me.materials.append(bands_mat('mtn_clean_bands', BB, -200.0, z1, warp=0.9))
            for pl in me.polygons: pl.use_smooth = True; pl.material_index = 0
        else: me.materials.append(toon('mountainside_zone', use_attr=True))
        o = bpy.data.objects.new('mountainside', me); (col or bpy.context.scene.collection).objects.link(o); outline(o, 0.03); o['kind'] = 'set'
        o['top'] = [top(x) for x in xs[::4]]
        return o
    if variant == 'cliff':
        # grid in (x, z), finer near the action band (z -3..10), coarse far below and above
        xs = [x0 + i * step for i in range(int((x1 - x0) / step) + 1)]
        zs = []; zz = z0
        while zz < z1:
            zs.append(zz); zz += step if -4 < zz < 12 else step * 3
        zs.append(z1)
        V = [(x + 0.18 * step * _nz(x, zv, 5.0), face(x, zv), zv + 0.18 * step * _nz(zv, x, 7.0)) for zv in zs for x in xs]
        nx = len(xs); F = []
        for j in range(len(zs) - 1):
            for i in range(nx - 1):
                a = j * nx + i; F += [(a, a + 1, a + nx + 1), (a, a + nx + 1, a + nx)]       # triangles: crisp facets
        # back skin so the wall is a closed slab (shadows, no see-through at grazing angles)
        nb = len(V); V += [(x, face(x, zv) + back, zv) for zv in (z0, z1) for x in (x0, x1)]
        F += [(0, nx - 1, nb + 1, nb), ((len(zs) - 1) * nx, nb + 2, nb + 3, len(zs) * nx - 1)]
        bb = bands or (ROCK_BANDS + [(snowline, SNOW)])
        o = _mesh('cliff', V, F, [bands_mat('rockbands' + ('_v' if bands else ''), bb, z0, z1, warp=0.7 if bands else 0.0)], col)
        outline(o, 0.03); o['kind'] = 'set'; return o
    if variant == 'ledge' and rocky:
        # a ROCK shelf, not a plank: rooted deep in the face (top rises into the wall, underside tapers back into it), a flat
        # walkable top, a chipped irregular lip, flat-shaded facets, tapered ends, and a soft contact shadow on the face below
        P = []
        for (ax, az), (bx, bz) in zip(path[:-1], path[1:]):
            n = max(2, int(math.hypot(bx - ax, bz - az) / 0.17))
            P += [(ax + (bx - ax) * k / n, az + (bz - az) * k / n) for k in range(n)]
        P.append(path[-1])
        (x0_, z0_), (x1_, z1_) = P[0], P[-1]
        P = [(x0_ - 0.16, z0_ - 0.07)] + P + [(x1_ + 0.16, z1_ - 0.07)]               # tapered ends, not box ends
        prof = [(0.7, 0.0), (0.0, 0.0), (-0.55, 0.0), (-0.9, -0.005), (-1.0, -0.13), (-0.82, -0.5), (-0.5, -0.95), (-0.15, -1.5), (0.6, -2.3)]
        V = []; F = []; m = len(prof)
        for i, (x, zt) in enumerate(P):
            end = i in (0, len(P) - 1); fy = face(x, zt) + 0.06
            w = width * (0.35 if end else 1 + 0.1 * _nz(x * 1.7, seed)); th = thick * (0.55 if end else 1 + 0.2 * _nz(x * 1.3, seed + 3))
            for k, (o_, d_) in enumerate(prof):
                chip_o = 0.13 * _nz(x * 6.1, k, seed + 9) if k >= 4 else 0.0                   # chipped lip and underside
                chip_z = 0.05 * _nz(x * 5.3, k, seed + 11) if k >= 4 else (0.006 * _nz(x * 4, k, seed) if k else 0.0)
                V.append((x + (0.03 * _nz(k, x * 3, seed) if k >= 4 else 0.0), fy + (o_ + chip_o) * w, zt + d_ * th + chip_z))
        for i in range(len(P) - 1):
            for k in range(m - 1): a_ = i * m + k; F += [(a_, a_ + 1, a_ + m + 1), (a_, a_ + m + 1, a_ + m)]
        F.append(tuple(range(m))[::-1]); F.append(tuple((len(P) - 1) * m + k for k in range(m)))
        c_ = ledge_color
        o = _mesh('ledge', V, F, [toon('ledgerock' + c_, c_)], col); _fix_normals(o); outline(o, 0.012); o['kind'] = 'set'
        o['ledge_path'] = [list(p) for p in path]; o['ledge_width'] = width
        V2 = []; F2 = []                                       # contact shadow: a soft dark band on the face just under the shelf
        for i, (x, zt) in enumerate(P):
            for dz_ in (-thick * 1.2, -thick * 1.2 - 0.45):
                V2.append((x, face(x, zt + dz_) - 0.02, zt + dz_))
        for i in range(len(P) - 1): a_ = 2 * i; F2.append((a_, a_ + 2, a_ + 3, a_ + 1))
        me2 = bpy.data.meshes.new('ledge_shadow'); me2.from_pydata(V2, [], F2); me2.update(); me2.materials.append(_shade_mat('contact_shadow', '#3a2a22', 0.22))
        o2 = bpy.data.objects.new('ledge_shadow', me2); (col or bpy.context.scene.collection).objects.link(o2); o2['kind'] = 'fx'; o2.visible_shadow = False
        return o
    if variant == 'ledge':
        # a shelf along a polyline on the wall: flat walkable top (slight outward tilt), rounded lip, tapering underside
        P = []
        for (ax, az), (bx, bz) in zip(path[:-1], path[1:]):
            n = max(2, int(math.hypot(bx - ax, bz - az) / 0.12))
            P += [(ax + (bx - ax) * k / n, az + (bz - az) * k / n) for k in range(n)]
        P.append(path[-1]); V = []; F = []
        prof = [(0.0, 0.02, 0.0), (0.0, 0.0, 0.25), (-1.0, 0.0, 0.5), (-1.0, -0.35, 0.65), (-0.45, -1.0, 0.8), (0.0, -1.6, 1.0)]   # (out, down, -) in (width, thick)
        for i, (x, zt) in enumerate(P):
            fy = face(x, zt) + 0.06; w = width * (1 + 0.12 * _nz(x * 1.7, seed)); th = thick * (1 + 0.2 * _nz(x * 1.3, seed + 3))
            for (o_, d_, _) in prof: V.append((x, fy + o_ * w, zt + d_ * th + 0.01 * _nz(x * 4, o_, seed)))
        m = len(prof)
        for i in range(len(P) - 1):
            for k in range(m - 1): a = i * m + k; F.append((a, a + 1, a + m + 1, a + m))
        F.append(tuple(range(m))[::-1]); F.append(tuple((len(P) - 1) * m + k for k in range(m)))
        o = _mesh('ledge', V, F, [toon('ledgerock' + ledge_color, ledge_color)], col); outline(o, 0.012); o['kind'] = 'set'
        o['ledge_path'] = [list(p) for p in path]; o['ledge_width'] = width; return o
    if variant == 'meadow':
        # grassy slab; the edge (fn(y) -> x of the drop) is a rocky lip with a cut rock face below (no ink on the cut)
        edge = edge or (lambda y: x1)
        ys = [y0 + i * 0.5 for i in range(int((y1 - y0) / 0.5) + 1)]; xs = [x0 + i * 0.5 for i in range(int((x1 - x0) / 0.5) + 1)]
        top = lambda x, y: z + 0.06 * _fbm(x * 0.4, y * 0.4, seed) - 0.12 * max(0.0, x - (edge(y) - 0.35)) ** 2     # lip rounds off only in the last 35 cm
        V = []; F = []
        for y in ys:
            for x in xs: V.append((min(x, edge(y)), y, top(min(x, edge(y)), y)))
        nx = len(xs)
        for j in range(len(ys) - 1):
            for i in range(nx - 1): a = j * nx + i; F.append((a, a + 1, a + nx + 1, a + nx))
        g = _mesh('meadow', V, F, [toon('grass', GRASS)], col, smooth=True); g['kind'] = 'set'
        # the rock face under the lip, down into the gorge
        V2 = []; F2 = []
        for j, y in enumerate(ys):
            ex = edge(y); zt = top(ex, y)
            for k, dz in enumerate((0.0, -0.4, -2.0, -6.0, -20.0, -60.0, -180.0)):
                V2.append((ex + 0.25 * _nz(y, dz, seed) - 0.02 * dz, y, zt + dz))
        for j in range(len(ys) - 1):
            for k in range(6): a = j * 7 + k; F2.append((a, a + 7, a + 8, a + 1))
        r = _mesh('meadow_lip', V2, F2, [bands_mat('rockbands_lip' + ('_v' if bands else ''), bands or ROCK_BANDS, -95, 3)], col); r['kind'] = 'set'
        return g
    if variant == 'scree':
        # loose rock chips: low-poly gems over a list of (x, y, z) spots (one mesh, flat-shaded, thin ink)
        V = []; F = []
        for (x, y, z_) in path:
            r_ = rnd.uniform(0.04, 0.13) * size; b0 = len(V); n_ = 5
            top = (x + rnd.uniform(-0.02, 0.02), y, z_ + r_ * rnd.uniform(0.6, 1.0))
            for k in range(n_):
                a_ = 2 * math.pi * k / n_ + rnd.uniform(-0.3, 0.3); rr = r_ * rnd.uniform(0.7, 1.2)
                V.append((x + rr * math.cos(a_), y + rr * math.sin(a_) * 0.8, z_ + rnd.uniform(-0.01, 0.02)))
            V.append(top)
            for k in range(n_): F.append((b0 + k, b0 + (k + 1) % n_, b0 + n_))
            F.append(tuple(b0 + k for k in range(n_))[::-1])
        c_ = color or '#a8907e'
        o = _mesh('scree', V, F, [toon('scree' + c_, c_)], col); _fix_normals(o); outline(o, 0.006); o['kind'] = 'set'
        return o
    if variant == 'boulder':
        s = 0.5 * size
        c_ = color or rnd.choice(['#979fa6', '#8c95a3', '#a3a9af'])
        b = prim('ico_sphere', 'boulder', loc, (s, s * rnd.uniform(0.7, 1.0), s * rnd.uniform(0.5, 0.8)), toon('boulder' + c_, c_), subdivisions=detail, col=col)
        disp(b, 0.25 * s, 0.6 * s); outline(b, 0.012 * size); b['kind'] = 'set'
        for p in b.data.polygons: p.use_smooth = False
        return b
    if variant == 'peaks':
        # faceted snowy peaks: jagged rings narrowing to a summit; every facet gets a flat colour from its slope to the sun
        # (lit snow / blue shadow snow / lit rock / shadow rock), so they read as carved mountains, not flat white triangles
        from mathutils import Euler
        Ls = Euler(SUN_EULER).to_matrix() @ Vector((0, 0, 1)); Ls = Vector((math.copysign(1.0, Ls.x), 0.0, 0.45)).normalized()   # side light: one flank lit, one in shade
        MAT = [toon('peak_snow_lit', '#f6f9fd', emit=True), toon('peak_snow_shade', '#8aa1c6', emit=True),
               toon('peak_rock_lit', '#a3a0a8', emit=True), toon('peak_rock_shade', '#646f86', emit=True)]
        parts = []; V = []; F = []; K = []
        RANGE = [(-34, 30, 20), (-12, 44, 24), (10, 36, 21), (32, 48, 26), (52, 28, 18), (-24, 24, 16), (21, 27, 15), (43, 22, 14)]
        for i, (dx, h, w) in enumerate(RANGE):
            h *= size; w *= size; dx *= size; cy = rnd.uniform(-4, 4) + (12 * size if i >= 5 else 0.0); n = 9; rot = rnd.uniform(0, 6.3)
            rings = [(0.0, 1.0), (0.3, 0.74), (0.55, 0.5), (0.75, 0.3), (0.9, 0.13)]; base = len(V)
            for (hz, rr) in rings:
                for k in range(n):
                    a = rot + 2 * math.pi * k / n + rnd.uniform(-0.18, 0.18); r_ = w * rr * rnd.uniform(0.8, 1.15) * (1.15 if k % 3 == 0 else 1.0)   # ridges
                    V.append((loc[0] + dx + r_ * math.cos(a), loc[1] + cy + 0.8 * r_ * math.sin(a), loc[2] + h * hz + rnd.uniform(-0.04, 0.04) * h * (hz > 0)))
            top = len(V); V.append((loc[0] + dx + rnd.uniform(-0.05, 0.05) * w, loc[1] + cy, loc[2] + h))
            for j in range(len(rings) - 1):
                for k in range(n):
                    a_ = base + j * n + k; b_ = base + j * n + (k + 1) % n
                    F += [(a_, b_, b_ + n), (a_, b_ + n, a_ + n)]
            for k in range(n): F.append((base + (len(rings) - 1) * n + k, base + (len(rings) - 1) * n + (k + 1) % n, top))
            snowline = loc[2] + h * rnd.uniform(0.6, 0.7)          # rock bands show under the snow
            fn = F[len(K):]; nr = lambda f: (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]])).normalized()
            dots = sorted(nr(f).dot(Ls) for f in fn if nr(f).y < 0)         # facets that face the camera (-y)
            med = dots[len(dots) // 2]                                   # half of what the camera sees in light, half in shade
            for f in fn:
                P = [Vector(V[q]) for q in f]; nrm = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); cz = sum(p.z for p in P) / 3
                snow = cz > snowline + 0.08 * h * _nz(P[0].x * 0.07, P[0].z * 0.07, i) and not (nrm.z < 0.35 and _nz(P[0].x * 0.2, cz * 0.2, i + 9) > 0.32)
                lit = nrm.dot(Ls) > med
                K.append((0 if lit else 1) if snow else (2 if lit else 3))
        me = bpy.data.meshes.new('peaks'); me.from_pydata(V, [], F); me.update()
        for m_ in MAT: me.materials.append(m_)
        for pl, k in zip(me.polygons, K): pl.material_index = k; pl.use_smooth = False
        o = bpy.data.objects.new('peaks', me); (col or bpy.context.scene.collection).objects.link(o); outline(o, 0.15 * size); o['kind'] = 'set'
        return o
    if variant == 'overhang':
        # a rock roof that GROWS OUT of the wall: its root is buried in the face, it bulges out to a lip and tapers into the wall
        # at both ends; jittered vertices + triangles + flat shading = facets; rock colour with ink
        R = size; T = thick; xs = [x0 + (x1 - x0) * i / max(2, int((x1 - x0) / 0.32)) for i in range(max(2, int((x1 - x0) / 0.32)) + 1)]
        prof = [(-0.5, 1.35), (0.35, 0.75), (1.0, 0.12), (0.88, -0.22), (0.45, -0.5), (-0.1, -0.85), (-0.5, -1.0)]   # angular roof
        V = []; F = []; m = len(prof)
        for i, x in enumerate(xs):
            u = (x - x0) / (x1 - x0); e = min(1.0, 3.5 * min(u, 1 - u)) * (0.8 + 0.35 * (0.5 + 0.5 * _nz(x * 1.6, seed + 3.0)))   # uneven reach along the roof, not stepped columns
            for k, (o_, d_) in enumerate(prof):
                lip = k in (2, 3)
                oo = (o_ * R * e if o_ > 0 else o_ * R) + (0.16 if lip else 0.06) * _nz(x * 3.1, k * 0.7, seed); dd = d_ * T * (0.5 + 0.5 * e) + (0.14 if lip else 0.05) * _nz(x * 2.9, k * 1.3, seed + 4)
                zz = z + dd; V.append((x + 0.03 * _nz(k, x * 3, seed), face(x, zz) - oo, zz))
        for i in range(len(xs) - 1):
            for k in range(m - 1): a = i * m + k; F.append((a, a + m, a + m + 1, a + 1))
        F.append(tuple(range(m))); F.append(tuple((len(xs) - 1) * m + k for k in range(m))[::-1])
        o = _mesh('overhang', V, _tri(F), [toon('overhangrock' + (color or '#b08f72'), color or '#b08f72')], col); _fix_normals(o); outline(o, 0.02); o['kind'] = 'set'
        return o
    if variant == 'buttress':
        # a tall rock rib standing out from the wall, top a little shelf, widening as it drops into the mist
        x, zt = loc[0], loc[1]; w = width; R = size; zb = z0
        zs = [zt, zt - 0.4] + [zt - 0.4 - k * 2.2 for k in range(1, int((zt - zb) / 2.2))] + [zb]
        prof = [(-0.5, -0.6), (-0.52, 0.35), (-0.3, 0.85), (0.05, 1.0), (0.32, 0.8), (0.5, 0.3), (0.5, -0.6)]
        V = []; F = []; m = len(prof)
        for j, zz in enumerate(zs):
            g_ = 1 + 0.5 * min(1.0, (zt - zz) / 30.0); cap = 0.8 if j == 0 else 1.0
            for k, (px, po) in enumerate(prof):
                xx = x + px * w * g_ * cap + 0.12 * w * _nz(zz * 0.3, k, seed); oo = po * R * g_ * cap + 0.1 * R * _nz(k, zz * 0.35, seed + 2)
                V.append((xx, face(xx, zz) - oo, zz + (0.12 * _nz(k, seed) if j == 0 else 0.0)))
        for j in range(len(zs) - 1):
            for k in range(m - 1): a = j * m + k; F.append((a, a + 1, a + m + 1, a + m))
        F.append(tuple(range(m))[::-1]); F.append(tuple((len(zs) - 1) * m + k for k in range(m)))
        c_ = color or rnd.choice(['#a88f78', '#b39478', '#9c8572'])
        o = _mesh('buttress', V, _tri(F), [toon('buttress' + c_, c_)], col); _fix_normals(o); outline(o, 0.03); o['kind'] = 'set'
        return o
    if variant == 'cracks':
        # thin dark vertical cracks (some forked) plus soft shadowed joint facets beside a few of them
        V = []; F = []; K = []
        for i in range(int(size)):
            x = rnd.uniform(x0, x1); zt_ = rnd.uniform(z0 + 3, z1); L_ = rnd.uniform(1.8, 5.5); zb_ = max(z0, zt_ - L_); n = max(4, int((zt_ - zb_) / 0.35))
            if avoid and any(ax0 <= x <= ax1 and zb_ < az1 and zt_ > az0 for ax0, ax1, az0, az1 in avoid): continue
            P = []; xx = x
            for k in range(n + 1):
                zz = zt_ - (zt_ - zb_) * k / n; xx += rnd.uniform(-0.09, 0.09); P.append((xx, zz))
            for (ww, sh, kk) in ((rnd.uniform(0.035, 0.06), 0.0, 0),) + (((rnd.uniform(0.25, 0.5), 1.0, 1),) if i % 2 == 0 else ()):
                b0 = len(V)
                for k, (xx, zz) in enumerate(P):
                    t = max(0.0, math.sin(math.pi * k / n)) ** 0.5 * ww + 0.004
                    xa, xb = (xx - t, xx + t) if not sh else (xx + 0.02, xx + 0.02 + t)
                    V += [(xa, face(xa, zz) - 0.035 - 0.01 * kk, zz), (xb, face(xb, zz) - 0.035 - 0.01 * kk, zz)]
                for k in range(n): a = b0 + 2 * k; F.append((a, a + 1, a + 3, a + 2)); K.append(kk)
            if i % 3 == 1:                                                  # a short fork
                k0 = n // 3; xx, zz = P[k0]; b0 = len(V)
                for k in range(5):
                    t = 0.025 * (1 - k / 5) + 0.003; px = xx + 0.12 * k; pz = zz - 0.3 * k
                    V += [(px - t, face(px - t, pz) - 0.035, pz), (px + t, face(px + t, pz) - 0.035, pz)]
                for k in range(4): a = b0 + 2 * k; F.append((a, a + 1, a + 3, a + 2)); K.append(0)
        me = bpy.data.meshes.new('cracks'); me.from_pydata(V, [], F); me.update()
        me.materials.append(_shade_mat('crack_ink', '#3e3029', 0.8)); me.materials.append(_shade_mat('joint_shadow', '#4a3a30', 0.2))
        for pl, k in zip(me.polygons, K): pl.material_index = k
        o = bpy.data.objects.new('cracks', me); (col or bpy.context.scene.collection).objects.link(o); o['kind'] = 'fx'; o.visible_shadow = False
        return o
    if variant == 'valley':
        v = _mesh('valley', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], [toon('valleygrass', '#a9d48a')], col); v['kind'] = 'set'
        rv = _mesh('valley_river', [(x0, y0 + 0.45 * (y1 - y0), z + 0.05), (x1, y0 + 0.55 * (y1 - y0), z + 0.05), (x1, y0 + 0.62 * (y1 - y0), z + 0.05), (x0, y0 + 0.52 * (y1 - y0), z + 0.05)],
                   [(0, 1, 2, 3)], [toon('valleyriver', '#7fb8e6')], col); rv['kind'] = 'set'
        import trees
        for i in range(40):
            x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
            if abs((y - y0) / (y1 - y0) - 0.53) < 0.08: continue
            trees.build('pine', loc=(x, y, z), height=rnd.uniform(5, 8), leaf='#5fa577', seed=i, col=col)
        return v
    raise ValueError(variant)
