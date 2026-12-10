# v6 (aadi 2026-12-09: "The desert is almost flat. I sent you dunes-type desert"): a real Sahara erg. The flat action strip is only
# as big as the camel's path; around it big crescent (barchan) and linear (seif) dunes with sharp crests and steep slip faces stand
# on EVERY side (the 360 camera sees all of them), stacked in rows to the horizon. Applied to the desert module before the set is built.
import math, random
from mathutils import Vector, noise

PATH = [-3.0, 9.0]        # x range the camel walks along y = 0 (set from the film before building)
FLAT = 2.6                # half-width of the flat strip around the path (m)
RISE = 7.0                # metres over which the ground rises from the strip into the dune field

def _dunes(seed=61):
    rnd = random.Random(seed); D = []
    # near ring: medium barchans 7-18 m from the path, all round (camera sees them over the camel's back from any flank)
    for k in range(16):
        a = 2 * math.pi * k / 16 + rnd.uniform(-0.15, 0.15); r = rnd.uniform(11, 19)
        D.append((3.0 + math.cos(a) * r * 1.3, math.sin(a) * r, rnd.uniform(-0.5, 0.5), rnd.uniform(6, 11), rnd.uniform(2.2, 4.2), rnd.uniform(3.0, 4.5)))
    # middle ring: big dunes 25-45 m
    for k in range(14):
        a = 2 * math.pi * k / 14 + rnd.uniform(-0.2, 0.2); r = rnd.uniform(26, 44)
        D.append((3.0 + math.cos(a) * r * 1.25, math.sin(a) * r, rnd.uniform(-0.6, 0.6), rnd.uniform(14, 24), rnd.uniform(6, 11), rnd.uniform(7, 10)))
    # far ring: dune ranges 55-90 m
    for k in range(12):
        a = 2 * math.pi * k / 12 + rnd.uniform(-0.2, 0.2); r = rnd.uniform(58, 90)
        D.append((3.0 + math.cos(a) * r * 1.2, math.sin(a) * r, rnd.uniform(-0.5, 0.5), rnd.uniform(30, 48), rnd.uniform(12, 22), rnd.uniform(12, 18)))
    return D

def apply(desert, path=None):
    if path: PATH[:] = path
    D = _dunes()
    ridge = desert._ridge
    def G(x, y):
        dx = 0.0 if PATH[0] <= x <= PATH[1] else min(abs(x - PATH[0]), abs(x - PATH[1]))
        d = math.hypot(dx, y)
        pad = min(1.0, max(0.0, (d - FLAT) / RISE)); pad = pad * pad * (3 - 2 * pad)
        h = 0.45 * noise.noise(Vector((x * 0.07, y * 0.07, 0.3))) + 0.18 * noise.noise(Vector((x * 0.19, y * 0.19, 1.7))) + 0.35
        dd = 0.0
        for c in D:
            if abs(x - c[0]) < c[3] * 1.3 + c[5] * 2 and abs(y - c[1]) < c[3] * 1.3 + c[5] * 2:
                v = ridge(x, y, *c)
                if v > dd: dd = v
        return pad * (h + dd)
    desert.G = G
    def build_dunes(plain=False, extent=110):
        SM = desert.toon('sand', desert.SAND); desert._ripples(SM)
        near = desert._grid('dunes', -36, 44, -40, 40, 400, 400, G, SM); near['ink_px'] = 1.6; desert.outline(near, 0.02)
        # the outer field: a ring of quads that skips the near square (one mesh per side)
        for nm, (x0, x1, y0, y1, nx, ny) in {'dunes_n': (-150, 160, 40, 150, 440, 160), 'dunes_s': (-150, 160, -150, -40, 440, 160),
                                             'dunes_w': (-150, -36, -40, 40, 160, 112), 'dunes_e': (44, 160, -40, 40, 164, 112)}.items():
            g = desert._grid(nm, x0, x1, y0, y1, nx, ny, G, SM); g['ink_px'] = 1.5; desert.outline(g, 0.03)
        FM = desert.toon('sandfar', desert.SAND_FAR)
        for nm, (x0, x1, y0, y1) in {'dunes_far_n': (-420, 420, 150, 330), 'dunes_far_s': (-420, 420, -330, -150),
                                     'dunes_far_w': (-420, -150, -150, 150), 'dunes_far_e': (160, 420, -150, 150)}.items():
            far = desert._grid(nm, x0, x1, y0, y1, 120, 40, lambda x, y: 22 * max(0.0, math.sin(x * 0.03 + y * 0.021 + 1.3 * math.sin(x * 0.011))) ** 2 + 10 * noise.noise(Vector((x * 0.02, y * 0.02, 2.0))) + 8, FM)
            far['ink_px'] = 1.4; desert.outline(far, 0.05)
        desert.pebbles(); desert.foreground()
        if not plain: desert.dry_shrubs()
        return G
    desert.build_dunes = build_dunes
