# v5 rattlesnake (aadi 11 Dec: no blobs, smooth S-motion): ONE clean tube mesh (blunt viper head, thick body, tapering
# tail, segmented rattle) deformed by a Curve modifier. Every frame the curve is rebuilt from the ground track behind the
# head (lateral S-wave fixed to the ground, so the body slides through it like a real snake). Same toon look as the rigs.
import bpy, math
import gschars                                                              # noqa: F401 (library paths)
from mathutils import Vector
from common import toon, srgb, outline

PAL = ['#b49a6c', '#5e4028', '#efe2c4', '#2a1e16', '#cdb58a']      # base, diamond blotch, belly, eye/dark, rattle

def _wh(u, L):
    """half width and half height at u (0 = tail tip, 1 = snout), metres: round body, thin neck, flat triangular viper head"""
    R = 0.032 * L / 1.2
    def lerp_(a, b, k): return a + (b - a) * max(0.0, min(1.0, k))
    if u < 0.04: w = R * (0.42 + 0.1 * u / 0.04); return w, w * 0.9                                  # rattle
    if u < 0.3: w = R * (0.52 + 0.48 * math.sin(math.pi / 2 * (u - 0.04) / 0.26)); return w, w * 0.8
    if u < 0.87: return R, R * 0.8
    if u < 0.915: k = (u - 0.87) / 0.045; return R * lerp_(1.0, 0.72, k), R * lerp_(0.8, 0.62, k)        # neck
    if u < 0.932: k = (u - 0.915) / 0.017; return R * lerp_(0.72, 1.42, math.sin(k * math.pi / 2)), R * 0.64   # back of the jaws
    if u < 0.993: k = (u - 0.932) / 0.061; return R * lerp_(1.42, 0.62, k), R * lerp_(0.64, 0.42, k)    # tapering to the snout
    k = (u - 0.993) / 0.007; return R * lerp_(0.62, 0.3, k), R * lerp_(0.42, 0.25, k)

def _profile(u, L): return _wh(u, L)[0]

def build(name='snake', L=1.2, col=None):
    """tube along +x from 0 (tail tip) to L (snout); returns dict(body, curve, L)"""
    NR, NS = 360, 24                                                         # dense, so the pattern edges are crisp (aadi: "too blurry")
    me = bpy.data.meshes.new(name); vs = []; fs = []; fz = []
    def zf(u, a):
        x = u * L; top = math.sin(a) > -0.35; sd = abs(math.cos(a))
        if u < 0.04: return 4                                                # rattle
        if u < 0.1: return 3 if int((u - 0.04) / 0.012) % 2 == 0 else 2      # black and white "coon tail" bands before the rattle
        if not top: return 2
        if 0.948 < u < 0.962 and sd > 0.55 and math.sin(a) > 0.12: return 3   # eyes
        if u > 0.915: return 1 if (0.925 < u < 0.95 and sd > 0.62) else 0    # dark stripe behind the eye
        ph = (x / (0.075 * L / 1.2)) % 1.0; dm = abs(ph - 0.5) * 2 + sd * 0.8
        return 1 if dm < 0.62 else (2 if dm < 0.8 else 0)                   # dark diamonds with pale borders down the back
    for i in range(NR + 1):
        u = i / NR; x = u * L; w, h = _wh(u, L)
        for j in range(NS):
            a = 2 * math.pi * j / NS; y = w * math.cos(a); z = h * math.sin(a) + h
            if u < 0.04 and (i % 3 == 0): y *= 0.84; z = h * 0.84 * math.sin(a) + h                    # rattle segment grooves
            vs.append((x, y, z))
    for i in range(NR):
        for j in range(NS):
            a = i * NS + j; b = i * NS + (j + 1) % NS; fs.append((a, b, b + NS, a + NS))
            fz.append(zf((i + 0.5) / NR, 2 * math.pi * (j + 0.5) / NS))
    vs.append((0, 0, _wh(0, L)[1])); vs.append((L, 0, _wh(1, L)[1]))
    t0, t1 = len(vs) - 2, len(vs) - 1
    for j in range(NS): fs.append((t0, (j + 1) % NS, j)); fz.append(4); fs.append((t1, NR * NS + j, NR * NS + (j + 1) % NS)); fz.append(0)
    me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = True
    ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'CORNER'); cols = [(*srgb(c), 1) for c in PAL]    # per-face colour: sharp edges
    for poly in me.polygons:
        for li in poly.loop_indices: ca.data[li].color = cols[fz[poly.index]]
    body = bpy.data.objects.new(name, me); me.materials.append(toon('zone_' + name, use_attr=True))
    cu = bpy.data.curves.new(name + '_path', 'CURVE'); cu.dimensions = '3D'; cu.twist_mode = 'Z_UP'
    sp = cu.splines.new('POLY'); sp.points.add(63)
    cob = bpy.data.objects.new(name + '_path', cu)
    for o in (body, cob): (col or bpy.context.scene.collection).objects.link(o)
    m = body.modifiers.new('curve', 'CURVE'); m.object = cob; m.deform_axis = 'POS_X'
    outline(body, 0.004 * L / 1.2)
    return dict(body=body, curve=cob, L=L, spline=sp)

def pose(S, track, d_head, amp=0.035, lam=0.42, lift=0.0, coil=False, up=Vector((0, 0, 1)), rattle=0.0):
    """lay the body along track (rigs.Track-like: .at(d) -> (point, tangent)) with the snout exactly at arc distance d_head.
    lift raises the head/neck (strike, alert); coil=True means the track itself is a coil (no extra wave); rattle raises the tail.
    The wave makes the body path longer than the track, so the path is sampled long and trimmed to exactly L from the snout."""
    L = S['L']; pts = S['spline'].points; n = len(pts); NB = 140; span = 1.4 * L
    Q = []
    for i in range(NB):
        back = span * (1 - i / (NB - 1)); d = d_head - back               # i = NB-1 is the snout
        p, t = track.at(d); side = t.cross(up); side = side.normalized() if side.length > 1e-5 else Vector((0, 1, 0))
        ramp = min(1.0, max(0.0, back / 0.25))                              # the head steers straighter
        sk = max(0.0, min(1.0, (p.z + 0.1) / 0.08)); w = 0.0 if coil else amp * (1.0 + 2.6 * sk) * (0.35 + 0.65 * ramp) * math.sin(2 * math.pi * d / lam)
        q = p + side * w + up * (lift * max(0.0, 1 - back / 0.3) ** 1.5)
        Q.append((q, side))
    acc = [0.0]                                                             # arc length measured back from the snout
    for i in range(NB - 1, 0, -1): acc.append(acc[-1] + (Q[i][0] - Q[i - 1][0]).length)
    def at_back(sb):
        for j in range(1, len(acc)):
            if acc[j] >= sb or j == len(acc) - 1:
                a, b = Q[NB - j], Q[NB - j - 1]; k = (sb - acc[j - 1]) / max(1e-9, acc[j] - acc[j - 1]); k = max(0.0, min(1.0, k)) if j < len(acc) - 1 else k
                return a[0].lerp(b[0], k), a[1]
    for i in range(n):
        u = i / (n - 1); q, side = at_back(L * (1 - u) * 1.003)
        if rattle and u < 0.1:                                              # rattle raised and buzzing
            k = (0.1 - u) / 0.1; q = q + up * (rattle * 0.09 * L / 2.4 * k ** 1.3) + side * (0.006 * math.sin(S.get('_t', 0.0) * 160.0) * k)
        pts[i].co = (q.x, q.y, q.z, 1.0)
    S['body'].hide_render = False
    return S

def head_pos(S, track, d_head, lift=0.0):
    p, _ = track.at(d_head); return p + Vector((0, 0, 0.03 + lift))
