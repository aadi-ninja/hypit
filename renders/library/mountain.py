# Mountain set pieces (added for "mountain goat vs snow leopard", 2026-11-30). Look A: toon + ink, flat-shaded rock facets.
#   build('cliff', x0,x1, z0,z1, face=fn(x,z)->y, ledges=[...], seed)  -> ONE faceted rock wall mesh (grey strata, snow on top)
#   build('ledge', path=[(x,z),...], width=0.36, face=fn, thick=0.16, seed) -> a narrow rock shelf stuck to the wall face
#   build('meadow', x0,x1,y0,y1, z=0, edge=None, seed)               -> alpine meadow slab (grass top, rock sides), with a rocky lip
#   build('peaks', loc, size, seed)                                   -> a backdrop range of faceted snowy peaks
#   build('boulder', loc, size, seed)                                 -> a low-poly rock gem (bigger cousin of rocks_plants.rock)
#   build('valley', x0,x1,y0,y1, z, seed)                             -> far valley floor below the gorge: pale green, tiny pines, a river
# Rocks are low-poly grey gems with ink (style reference), the wall is flat-shaded so the facets read, cut faces have no ink.
import math, random, bmesh, bpy
from mathutils import Vector, noise
from common import toon, toon_base, outline, prim, srgb, group, parent_all, disp
from ground import bands_mat
VARIANTS = ('cliff', 'ledge', 'meadow', 'peaks', 'boulder', 'valley')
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
          detail=1, color=None):
    rnd = random.Random(seed); face = face or face_fn(seed=seed)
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
            for k, dz in enumerate((0.0, -0.4, -2.0, -6.0, -20.0, -60.0, -95.0)):
                V2.append((ex + 0.25 * _nz(y, dz, seed) - 0.02 * dz, y, zt + dz))
        for j in range(len(ys) - 1):
            for k in range(6): a = j * 7 + k; F2.append((a, a + 7, a + 8, a + 1))
        r = _mesh('meadow_lip', V2, F2, [bands_mat('rockbands_lip' + ('_v' if bands else ''), bands or ROCK_BANDS, -95, 3)], col); r['kind'] = 'set'
        return g
    if variant == 'boulder':
        s = 0.5 * size
        c_ = color or rnd.choice(['#979fa6', '#8c95a3', '#a3a9af'])
        b = prim('ico_sphere', 'boulder', loc, (s, s * rnd.uniform(0.7, 1.0), s * rnd.uniform(0.5, 0.8)), toon('boulder' + c_, c_), subdivisions=detail, col=col)
        disp(b, 0.25 * s, 0.6 * s); outline(b, 0.012 * size); b['kind'] = 'set'
        for p in b.data.polygons: p.use_smooth = False
        return b
    if variant == 'peaks':
        g = group('peaks', loc, col); parts = []
        for i, (dx, h, w) in enumerate([(-34, 30, 20), (-12, 44, 24), (10, 36, 21), (32, 48, 26), (52, 28, 18)]):
            h *= size; w *= size; dx *= size
            c = prim('cone', 'peak', (dx, rnd.uniform(-4, 4), h / 2), (w, w * 0.8, h / 2), toon('peakrock', '#a9b6c6'), vertices=7, col=col)
            c.rotation_euler.z = rnd.uniform(0, 1); outline(c, 0.25 * size); parts.append(c)
            cap = prim('cone', 'peakcap', (dx, c.location.y, h * 0.78), (w * 0.47, w * 0.47 * 0.8, h * 0.23), toon('snowcap', SNOW), vertices=7, col=col)
            cap.rotation_euler.z = c.rotation_euler.z; cap.scale.x *= 1.04; cap.scale.y *= 1.04; parts.append(cap)
            for p in c.data.polygons: p.use_smooth = False
            for p in cap.data.polygons: p.use_smooth = False
        for o in parts: o['kind'] = 'set'
        return parent_all(parts, g)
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
