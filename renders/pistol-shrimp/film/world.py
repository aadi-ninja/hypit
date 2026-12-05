# Pistol shrimp film: the burrow set (units = cm), from the approved look board (look/setboard.py), as one reusable build.
#   build(mode='day'|'night', cut=False, door='open'|'buried'|'sealed'|'half')
#   door at (0,0); tunnel runs +y under the sand to the chamber; camera conventions in keyframes.py
# Fixes vs look board: the sealed night door is a raised sand plug with a pale pushed-sand fan and a rubble ring around it
# (reads as "closed" at phone size); the cutaway has darker walls and a lit tunnel so the residents read (see cut_pit()).
import bpy, math, random, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'look'))
import pslib as P, sets, common
from pslib import tube, rgb
from lib3 import toon, outline

SURF_Z = 115.0
XC = 0.2          # side cutaway plane (x) and tunnel centre plane
GLASS = (-5.5, 5.5, -3.0, 21.0)

def tunnel_pts(z0):
    return [(XC, 0, z0 - 1.8), (XC, 0.1, z0 - 2.6), (XC, 0.3, z0 - 3.2), (XC, 2.0, z0 - 4.8), (XC, 5.2, z0 - 7.6), (XC, 9.5, z0 - 9.6), (XC, 13.5, z0 - 10.4)]

XC_ = 0.2          # side cutaway plane (x): everything nearer the camera (x < XC) is cut away, beaver-style

def build(mode='day', cut=False, door='open', seed=5, far=True):
    """cut: False | 'side' (beaver-style side cutaway: the camera looks along +x at the cut face x = XC)"""
    night = mode == 'night'
    ST = sets.NIGHT if night else sets.DAY
    sets.look(ST, 300.0 if not night else 170.0)
    mounds = [(-5.0, -5.6, 3.0, 0.9), (6.5, 1.5, 3.5, 0.6)]
    dips = [(0, 0, 3.2, 1.0), (0, 0, 1.25, 5.0)]
    if door == 'buried': dips = [(0, 0, 3.0, 0.4)]; mounds = mounds + [(0.3, 0.2, 2.6, 0.7)]
    if door == 'sealed': dips = [(0, 0, 3.4, 0.9)]; mounds = mounds + [(0.0, 0.0, 1.9, 1.6)]
    if door == 'half': dips = [(0, 0, 3.2, 1.0), (0.5, 0.2, 1.0, 4.0)]; mounds = mounds + [(-1.1, -0.4, 1.2, 1.3)]
    sand, H = sets.sand_floor(R=1200, step=0.5, ripple=0.4, wave=10.0, dips=dips, mounds=mounds,
                              mat=sets.sand_mat('sand', caustics=0.35 if night else 1.0), cut=(-1200, XC, -1200, 1200) if cut else None, core=55.0)
    from mathutils import noise as _n
    z0 = 0.4 * math.sin(2 * math.pi * (_n.noise(Vector((0, 0, 0.3))) * 18) / 10.0) * (0.7 + 0.3 * _n.noise(Vector((0, 0, 1.7)))) + 3.0 * _n.noise(Vector((0, 0, 5.0)))
    if door in ('open', 'half'): sand.data.materials[0] = sets.sand_mat('sand_h', caustics=0.35 if night else 1.0, hole=(0, 0, z0 - 1.6))
    sets.sun(ST['sun'], rot=(16, 6, -28))
    surf = sets.surface(SURF_Z, ST); surf['_skipfog'] = 1
    sets.shafts(n=10, z=SURF_Z, spread=220, alpha=0.08 if not night else 0.05, col='#effcff' if not night else '#9fc0ff', center=(0, 60))
    TUN = tunnel_pts(z0)
    def _tm(nt):
        u = P._sep(nt, P._uv(nt))[0]
        return P._mix(nt, P._step(nt, P._math(nt, 'MULTIPLY', u, -1.0), -1.6, 0.6), rgb('#2c1b10'), rgb('#cfae76'))
    tun = tube('tunnel', TUN, [1.25] * len(TUN), P.pattern('tunnelmat', _tm), ring=24, cap=(False, True), round_ends=False, subsurf=1)
    m = tun.modifiers.new('fl', 'SOLIDIFY'); m.thickness = 0.12
    for p in tun.data.polygons: p.flip()
    ch = P.ball('chamber', (XC, 16.0, z0 - 10.2), (2.6, 3.4, 1.9), toon('tunnel', '#3a2616'))
    if door in ('buried', 'sealed') and not cut:
        tun.hide_render = True; ch.hide_render = True
    rnd = random.Random(seed)
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(1.9, 6.0); x, y = r * math.cos(a), r * math.sin(a)
        if cut and x < XC + 1.0: continue
        if door == 'sealed' and r < 3.2: r = 3.2 + rnd.uniform(0, 1.5); x, y = r * math.cos(a), r * math.sin(a)
        if rnd.random() < 0.3: sets.shell('shell%d' % i, (x, y, H(x, y) + 0.2), rnd.uniform(0.5, 0.9), rot=rnd.uniform(0, 6.3), col=rnd.choice(['#f3e6d4', '#efe0f0', '#f5eadc']), band=rnd.choice(['#c98a5a', '#9b6fa5', '#d07a5a']))
        else: sets.rubble('rub%d' % i, (x, y, H(x, y) + 0.05), rnd.uniform(0.6, 1.2), col=rnd.choice(['#d9cbb4', '#e3b9a8', '#c9bfd6', '#bfae92', '#e8dcc6']))
    for i in range(30):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(8, 60); x, y = r * math.cos(a), r * math.sin(a)
        if -25 < x < 25 and -60 < y < 0: continue
        if cut and x < XC + 2: continue      # keep the camera side clear (nothing between camera and action)
        sets.rock('peb%d' % i, (x, y, H(x, y)), rnd.uniform(0.4, 1.4), col=rnd.choice(['#c9bca4', '#b8a993', '#d8ccb6']), seed=i)
    if far:
        for i, (x, y) in enumerate(((-38, 40), (-55, 70), (30, 75), (52, 52), (-20, 110), (70, 120), (-80, 130), (15, 140))):
            sets.seagrass('sg%d' % i, (x, y, H(x, y)), n=14, h=rnd.uniform(18, 30), seed=i, col=rnd.choice(['#4fae4c', '#5dbb52', '#3f9c48']))
        for i, (x, y, s, c, k) in enumerate(((-90, 170, 26, '#e7867b', 'blob'), (-60, 210, 34, '#b386d6', 'blob'), (80, 190, 30, '#f2a35c', 'blob'), (120, 240, 40, '#e7867b', 'blob'),
                                              (-130, 230, 30, '#f07a8e', 'branch'), (40, 230, 26, '#c4639b', 'fan'), (-20, 260, 36, '#6fc2b0', 'blob'), (160, 160, 28, '#f6c64d', 'branch'),
                                              (-170, 150, 30, '#9b7fd8', 'fan'), (10, 330, 50, '#e7867b', 'blob'))):
            sets.coral_head('coral%d' % i, (x, y, H(x, y)), s, col=c, seed=i, kind=k)
        sets.fish_school((60, 300, 60), n=12, col='#3a7fb0')
    W = dict(H=H, z0=z0, tunnel=tun, chamber=ch, TUN=TUN, sand=sand, night=night)
    if door == 'sealed': W['plug'] = sealed_plug(H)
    if cut: side_cut(W, night)
    return W

def sealed_plug(H):
    """night door: a pale, freshly pushed sand fan over the hole + a small dimple, inked edge (reads as 'closed' at phone size)"""
    pts = []
    for k in range(25):
        a = 2 * math.pi * k / 24; r = 1.9 + 0.25 * math.sin(3 * a)
        pts.append((r * math.cos(a), r * math.sin(a), H(r * math.cos(a), r * math.sin(a)) + 0.08))
    tube('plug_edge', pts, [0.09] * len(pts), toon('plugedge', '#a88956'), ring=8, sub=2, subsurf=0, round_ends=False, ink=0.03)
    o = P.ball('plug', (0, 0, H(0, 0) - 0.25), (1.95, 1.95, 0.75), toon('plugsand', '#f7e7bf'), ink=0.02)
    # scoop marks on top (the claw strokes that pushed it shut)
    for i, a in enumerate((-0.5, 0.0, 0.5)):
        tube('plug_stroke%d' % i, [(-1.2, a * 1.6, H(0, 0) + 0.42), (0.0, a * 1.9, H(0, 0) + 0.5), (1.2, a * 1.6, H(0, 0) + 0.42)], [0.05, 0.06, 0.05], toon('plugstroke', '#d2b47e'), ring=6, subsurf=0)
    return o

def cut_pit(W):
    """see-through sand over the tunnel: glass sheet + darker pit walls behind + warm lit lining so the residents read"""
    H, z0 = W['H'], W['z0']; sc = bpy.context.scene
    sets.glass_patch(H, GLASS)
    lin = bpy.data.materials.new('lining'); lin.use_nodes = True; nt = lin.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb('#e8a65a'); t = nt.nodes.new('ShaderNodeBsdfTransparent')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.55
    f = P._math(nt, 'ADD', P._math(nt, 'MULTIPLY', lw.outputs['Facing'], 0.7), 0.05)
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o_.inputs[0]); P.blended(lin); lin['_fog'] = 1
    W['tunnel'].data.materials[0] = lin; W['chamber'].data.materials[0] = lin
    # warm glow inside the tunnel: a soft back plate under it (dark sand behind = contrast for the yellow goby / cream shrimp)
    x0, x1, y0, y1 = GLASS; zb = z0 - 16.0; zt = z0 + 3.0
    V = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb), (x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)]
    F = [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new('pit'); me.from_pydata(V, [], F); me.update()
    pit = bpy.data.objects.new('pit', me); sc.collection.objects.link(pit)
    def mk(nt):
        S = P._sep(nt, P._uv(nt, 'Object'))
        b = P._math(nt, 'FRACT', P._math(nt, 'DIVIDE', P._math(nt, 'ADD', S[2], P._math(nt, 'MULTIPLY', P._noise(nt, P._uv(nt, 'Object'), 0.2), 2.0)), 4.0))
        return P._mix(nt, P._math(nt, 'LESS_THAN', b, 0.5), rgb('#8a6438'), rgb('#7a5630'))
    pm = P.pattern('pitwall', mk); pm.use_backface_culling = True; me.materials.append(pm)
    for i, (xa, ya, xb, yb) in enumerate(((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0))):
        pts = [(xa + (xb - xa) * k / 12, ya + (yb - ya) * k / 12, 0) for k in range(13)]
        pts = [(x, y, H(x, y) + 0.05) for x, y, _ in pts]
        tube('rim%d' % i, pts, [0.12] * len(pts), toon('rimglow', '#fff4c8', emit=True), ring=8, sub=2, subsurf=0, round_ends=False, ink=0.05)
    W['pit'] = pit

def side_cut(W, night=False):
    """cut face at x = XC: sand strata wall with the tunnel + chamber open, the far half of the tunnel lining behind it"""
    import bmesh
    H, z0, TUN = W['H'], W['z0'], W['TUN']
    tun = W['tunnel']; bm = bmesh.new(); bm.from_mesh(tun.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < XC + 0.06], context='VERTS'); bm.to_mesh(tun.data); bm.free()
    ch = W['chamber']; bm = bmesh.new(); bm.from_mesh(ch.data)
    lim = (XC + 0.06 - ch.location.x) / ch.scale.x
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < lim], context='VERTS'); bm.to_mesh(ch.data); bm.free()
    # tunnel centre line in (y, z)
    C = P._catmull(TUN, 8)
    cy, cz, cr = -0.6 + 0.0, z0 - 10.2, (3.4, 1.9)
    C3 = [Vector(p) for p in C]; chc = Vector((XC, 16.0, z0 - 10.2))
    def inside(y, z):
        q = Vector((XC, y, z))
        d = (q - chc); 
        if (d.x / 2.6) ** 2 + (d.y / 3.4) ** 2 + (d.z / 1.9) ** 2 < 0.96: return True
        for a, b in zip(C3, C3[1:]):
            ab = b - a; t = max(0.0, min(1.0, (q - a).dot(ab) / (ab.length_squared or 1e-9)))
            if (q - (a + ab * t)).length < 1.2: return True
        return False
    ys = sorted(set([round(-55 + 0.5 * i, 3) for i in range(221)] + [round(-6 + 0.1 * i, 3) for i in range(301)]))
    zf = z0 - 14.0; zb = z0 - 60.0
    bm = bmesh.new(); cols = []
    for y in ys:
        top = H(XC, y)
        zs = [zb + (zf - zb) * k / 46 for k in range(46)] + [zf + (top - zf) * k / 200 for k in range(201)]
        cols.append((y, zs, top))
    V = {}
    def vert(i, j):
        if (i, j) not in V:
            y, zs, top = cols[i]; V[i, j] = bm.verts.new((XC, y, zs[j]))
        return V[i, j]
    for i in range(len(cols) - 1):
        ya, za, ta = cols[i]; yb, zb_, tb = cols[i + 1]
        for j in range(len(za) - 1):
            zc = (za[j] + za[j + 1] + zb_[j] + zb_[j + 1]) / 4; yc = (ya + yb) / 2
            if inside(yc, zc): continue
            bm.faces.new((vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
    me = bpy.data.meshes.new('cutface'); bm.to_mesh(me); bm.free()
    def mk(nt):
        S = P._sep(nt, P._uv(nt, 'Object'))
        zz = P._math(nt, 'ADD', S[2], P._math(nt, 'MULTIPLY', P._noise(nt, P._uv(nt, 'Object'), 0.25), 2.5))
        b = P._math(nt, 'FRACT', P._math(nt, 'DIVIDE', zz, 5.0))
        c = P._mix(nt, P._math(nt, 'LESS_THAN', b, 0.5), rgb('#e2c48a'), rgb('#d4b277'))
        c = P._mix(nt, P._step(nt, P._vor(nt, P.vscale(nt, P._uv(nt, 'Object'), (1.2, 1.2, 1.2)), 1.0), 0.06, 0.01), c, rgb('#b99a64'))
        return c
    o = bpy.data.objects.new('cutface', me); bpy.context.scene.collection.objects.link(o); me.materials.append(P.pattern('cutface', mk))
    for p in me.polygons: p.use_smooth = False
    # inked top edge of the cut (reads as the sand surface line, like the beaver den cutaway)
    pts = [(XC - 0.05, y, H(XC, y) + 0.04) for y in [-55 + k * 0.5 for k in range(221)]]
    tube('cut_edge', pts, [0.09] * len(pts), toon('cutedge', '#8a6a3c'), ring=6, sub=1, subsurf=0, round_ends=False)
    # tunnel lining: warm dark so the cream shrimp and yellow goby pop; tunnel rim line on the cut
    W['tunnel'].data.materials[0] = toon('lining_side', '#7a4f2a'); W['chamber'].data.materials[0] = toon('lining_side', '#7a4f2a')
    W['tunnel'].hide_render = False; W['chamber'].hide_render = False
    # inked rim around the opening (hides grid steps, reads like the beaver den cut edge)
    RIM = toon('cutrim', '#5a3a1c')
    for sgn in (1, -1):
        pts = []
        for i in range(len(C3)):
            a = C3[max(i - 1, 0)]; b = C3[min(i + 1, len(C3) - 1)]; t = (b - a); t.x = 0; t.normalize()
            nrm = Vector((0, -t.z, t.y)) * sgn
            p = C3[i] + nrm * 1.2; pts.append((XC - 0.03, p.y, p.z))
        pts = [p for p in pts if p[2] < H(XC, p[1]) - 0.1]
        if len(pts) > 2: tube('cutrim%d' % sgn, pts[::2], [0.1] * len(pts[::2]), RIM, ring=8, sub=3, subsurf=0)
    import math as _m
    ce = [(XC - 0.03, 16.0 + 3.4 * 0.98 * _m.cos(a), z0 - 10.2 + 1.9 * 0.98 * _m.sin(a)) for a in [k / 48 * 2 * _m.pi for k in range(49)]]
    tube('cutrim_ch', ce, [0.1] * len(ce), RIM, ring=8, sub=2, subsurf=0, round_ends=False)
    W['cutface'] = o
