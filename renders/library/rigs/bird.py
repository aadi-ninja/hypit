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
import bpy, bmesh, math, json
from mathutils import Vector, Matrix, Euler
from rigbase import blob_mesh, paint_zones, lid_mesh, brow_mesh, EXPRESSIONS
from common import toon, outline, prim

PRESETS = {
    'red_tailed_hawk': dict(scale=1.0, back='#7a4f30', head='#8c5b36', chest='#f3e9d8', streak='#6e4429', tail='#c25a2c',
                            under='#efe5d4', bar='#4a3020', tip='#2e221b', leg='#e6b83a', beak='#3a3a40', cere='#e9c64a',
                            iris='#b8742c', claw='#1c1816'),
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

def _panel(name, outline_pts, thick, mats, col, top_fn, side, ink=0.004):
    """a thin closed feather panel from a 2D outline (x forward, y out along the span), top and bottom faces coloured
    separately (top_fn(u, v) -> material index for the upper surface; the underside uses the 'under' palette)"""
    n = len(outline_pts); V = []
    for (x, y) in outline_pts: V.append((x, side * y, thick / 2))
    for (x, y) in outline_pts: V.append((x, side * y, -thick / 2))
    cx = sum(p[0] for p in outline_pts) / n; cy = sum(p[1] for p in outline_pts) / n
    V.append((cx, side * cy, thick / 2)); V.append((cx, side * cy, -thick / 2)); ct, cb = 2 * n, 2 * n + 1
    F = []; MI = []
    for i in range(n):
        j = (i + 1) % n; x, y = outline_pts[i]; x2, y2 = outline_pts[j]
        t = (ct, i, j) if side > 0 else (ct, j, i); F.append(t); MI.append(top_fn(x, y, x2, y2, True))
        b = (cb, n + j, n + i) if side > 0 else (cb, n + i, n + j); F.append(b); MI.append(top_fn(x, y, x2, y2, False))
        q = (i, n + i, n + j, j) if side > 0 else (j, n + j, n + i, i); F.append(q); MI.append(top_fn(x, y, x2, y2, None))
    o = _mesh(name, V, F, mats, col, mat_idx=lambda k, p: MI[k], ink=ink)
    return o

def build(preset='red_tailed_hawk', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    from common import coll
    col = col or coll(name)
    M = {k: toon('%s_%s' % (name, k), p[k]) for k in ('back', 'head', 'chest', 'streak', 'tail', 'under', 'bar', 'tip', 'leg', 'beak', 'cere', 'claw')}
    root = _empty(name + '_root', None, (0, 0, 0), col)
    # ---- body: chest forward and deep, back flat, tapering rump into the tail (one smooth mesh) ----
    parts = [('ell', (0.02, 0, 0.0), (0.150, 0.085, 0.090)), ('ell', (0.09, 0, 0.012), (0.090, 0.075, 0.085)),
             ('ell', (-0.10, 0, 0.012), (0.110, 0.062, 0.060)), ('ell', (-0.17, 0, 0.022), (0.06, 0.04, 0.03)),
             ('ell', (0.155, 0, 0.065), (0.055, 0.050, 0.060))]                                       # lower neck into the head
    body = blob_mesh(name + '_body', parts, 0.006, col)
    pal = [p['back'], p['chest'], p['streak'], p['head']]
    def bzone(x, y, z, nz):
        if nz > 0.25 or (z > 0.03 and abs(y) > 0.05): return 0 if x < 0.11 else 3               # back and upper sides brown
        if -0.07 < x < 0.03 and nz < -0.2 and (math.sin(x * 190) + math.sin(y * 230)) > 0.6: return 2   # streaked belly band
        return 1                                                                                 # white chest
    paint_zones(body, bzone, pal); outline(body, 0.005); body.parent = root; body['kind'] = 'char'
    # ---- head (turns on the neck) ----
    neck = _empty(name + '_neck', root, (0.16, 0, 0.07), col)
    hparts = [('ell', (0.035, 0, 0.03), (0.062, 0.050, 0.052)), ('ell', (0.0, 0, 0.0), (0.05, 0.046, 0.05)),
              ('ell', (0.072, 0, 0.022), (0.032, 0.030, 0.026))]
    head = blob_mesh(name + '_head', hparts, 0.004, col)
    def hzone(x, y, z, nz):
        if x > 0.02 and z < 0.012 and nz < 0.2: return 1                                         # white throat
        return 0
    paint_zones(head, hzone, [p['head'], p['chest']]); outline(head, 0.0035); head.parent = neck; head['kind'] = 'char'
    # beak: a short deep hooked bill (dark), yellow cere at its base
    bv = []; bf = []
    for i in range(9):
        u = i / 8.0; x = 0.085 + 0.055 * u; zc = 0.022 - 0.030 * u ** 2.2; h = 0.020 * (1 - u) ** 0.8 + 0.002; w = 0.016 * (1 - u) ** 0.9 + 0.0015
        for j in range(8):
            a = 2 * math.pi * j / 8; bv.append((x, w * math.sin(a), zc + h * math.cos(a)))
    for i in range(8):
        for j in range(8): bf.append((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))
    bf.append(tuple(range(8))[::-1]); bf.append(tuple(64 + j for j in range(8)))
    beak = _mesh(name + '_beak', bv, bf, [M['beak']], col, smooth=True, ink=0.0025); beak.parent = neck
    cere = prim('uv_sphere', name + '_cere', (0.086, 0, 0.026), (0.012, 0.0175, 0.012), M['cere'], segments=12, ring_count=8, col=col)
    outline(cere, 0.002); cere.parent = neck; cere['kind'] = 'char'
    er = 0.0115; ec = (0.058, 0.040, 0.040)
    EYE = toon(name + '_iris', p['iris'], emit=True); PUP = toon(name + '_pupil', '#120c08', emit=True); HL = toon('hl', '#ffffff', emit=True)
    for s in (-1, 1):
        c = (ec[0], s * ec[1], ec[2])
        e = prim('uv_sphere', name + '_eye', c, (er, er, er * 1.05), EYE, segments=16, ring_count=10, col=col); e.parent = neck
        pu = prim('uv_sphere', name + '_pupil', (c[0] + er * 0.62, c[1] + s * er * 0.72, c[2] + er * 0.05), (er * 0.42, er * 0.2, er * 0.42), PUP,
                  rot=(0, 0, -s * 0.85), segments=12, ring_count=8, col=col); pu.parent = neck
        h = prim('uv_sphere', name + '_hl', (c[0] + er * 0.75, c[1] + s * er * 0.55, c[2] + er * 0.45), (er * 0.24,) * 3, HL, segments=8, ring_count=6, col=col); h.parent = neck
        lid = lid_mesh(name + '_lid', c, er, col=col, color=p['head'], side=s, line='#2a1c12'); lid.parent = neck
        br = brow_mesh(name + '_brow', (c[0] - 0.002, c[1], c[2] + 0.003), er, col=col, color='#4a2e1a', side=s, gain=1.2, thick=0.34,
                       shapes={'calm': (1.0, -0.35, 0.05)}); br.parent = neck
        for o in (e, pu, h, lid, br): o['kind'] = 'char'
    # ---- wings: inner (arm) panel hinged at the shoulder, outer (hand) panel hinged at the wrist, primaries as fingers ----
    WI = [(0.075, 0.0), (0.065, 0.12), (0.055, 0.26), (0.03, 0.30), (-0.06, 0.30), (-0.12, 0.26), (-0.15, 0.14), (-0.13, 0.0)]
    WO = [(0.03, 0.0), (0.02, 0.10), (0.0, 0.20)]
    fing = [(0.0, 0.20, 0.36), (-0.03, 0.20, 0.35), (-0.06, 0.19, 0.33), (-0.09, 0.17, 0.30), (-0.115, 0.14, 0.26)]   # (x root, y root, tip y)
    for (x0, y0, yt) in fing:
        WO += [(x0 + 0.006, y0 + 0.02), (x0 - 0.004, yt), (x0 - 0.022, yt - 0.015)]
    WO += [(-0.15, 0.10), (-0.14, 0.0)]
    mats = [M['back'], M['under'], M['bar'], M['tip'], M['back']]
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = _empty(name + '_shoulder_' + sd, root, (0.06, s * 0.065, 0.045), col)
        def tin(x, y, x2, y2, top):
            if top is None: return 0
            if top: return 0
            return 2 if (x > 0.035 and y < 0.22) else 1                      # underside: dark leading-edge bar, pale rest
        wi = _panel(name + '_wing_in_' + sd, WI, 0.012, mats, col, tin, s); wi.parent = sh
        wr = _empty(name + '_wrist_' + sd, sh, (0.0, s * 0.30, 0.0), col)
        def tout(x, y, x2, y2, top):
            if top is None: return 0
            if y > 0.27 or (y2 > 0.27): return 3                               # dark wingtips, top and under
            if top: return 0
            return 1
        wo = _panel(name + '_wing_out_' + sd, WO, 0.008, mats, col, tout, s); wo.parent = wr
    # ---- tail: a rounded fan, rufous above, pale below with a thin dark band near the tip ----
    tp = _empty(name + '_tailp', root, (-0.17, 0, 0.02), col)
    TL = [(0.0, -0.035), (-0.20, -0.075), (-0.225, -0.05), (-0.235, 0.0), (-0.225, 0.05), (-0.20, 0.075), (0.0, 0.035)]
    def ttop(x, y, x2, y2, top):
        if top is None: return 0
        if top: return 0
        return 2 if x < -0.19 else 1
    tail = _panel(name + '_tail', [(x, y) for x, y in TL], 0.010, [M['tail'], M['under'], M['bar']], col, ttop, 1); tail.parent = tp
    # ---- legs: feathered thigh (in the body), yellow tarsus, 4 toes (3 forward, 1 back) with black talons ----
    for s, sd in ((1, 'L'), (-1, 'R')):
        hip = _empty(name + '_hip_' + sd, root, (0.02, s * 0.04, -0.06), col)
        thigh = prim('uv_sphere', name + '_thigh_' + sd, (0.0, 0, -0.025), (0.035, 0.028, 0.045), M['chest'], segments=14, ring_count=10, col=col)
        outline(thigh, 0.003); thigh.parent = hip; thigh['kind'] = 'char'
        tar = prim('cylinder', name + '_tarsus_' + sd, (0.0, 0, -0.085), (0.0085, 0.0085, 0.04), M['leg'], vertices=10, col=col)
        outline(tar, 0.0025); tar.parent = hip; tar['kind'] = 'char'
        ank = _empty(name + '_ankle_' + sd, hip, (0.0, 0, -0.125), col)
        for k, (ang, L) in enumerate(((0.0, 0.045), (0.45, 0.04), (-0.45, 0.04), (math.pi, 0.032))):
            toe = _empty(name + '_toe%d_%s' % (k, sd), ank, (0, 0, 0), col); toe.rotation_euler = (0, 0, ang)
            t = prim('cylinder', name + '_toeseg_' + sd, (L / 2, 0, 0), (L / 2, 0.0055, 0.0055), M['leg'], rot=(0, math.pi / 2, 0), vertices=8, col=col)
            outline(t, 0.002); t.parent = toe; t['kind'] = 'char'
            cl = prim('cone', name + '_talon_' + sd, (L + 0.008, 0, -0.004), (0.004, 0.004, 0.011), M['claw'], rot=(0, math.pi / 2 + 0.6, 0), vertices=8, col=col)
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

def pose(bird, f, loc, heading=0.0, pitch=0.0, roll=0.0, flap=0.0, amp=0.0, spread=1.0, legs=0.0, grip=0.0, look=(0.0, 0.0), fan=0.5):
    """key one frame. flap: phase (cycles), amp: 0..1 flap size, spread: 0 folded .. 1 open (glide),
    legs: 0 tucked in flight .. 1 standing/perched .. 2 reaching forward to strike, grip: 0 open talons .. 1 closed,
    look: (yaw, pitch) of the head in rad, fan: tail spread 0..1. pitch: nose down positive."""
    P = parts(bird)
    bird.location = loc; bird.rotation_euler = (roll, pitch, heading); bird.keyframe_insert('location', frame=f); bird.keyframe_insert('rotation_euler', frame=f)
    w = math.sin(2 * math.pi * flap) * amp
    for s, sh, wr in ((1, P['shL'], P['wrL']), (-1, P['shR'], P['wrR'])):
        # folded: the arm swings back along the body and the hand folds back over it; open: straight out
        fold = 1.0 - spread
        sh.rotation_mode = 'ZXY'; sh.rotation_euler = (s * (-0.95 * w + 0.15 * spread - 1.25 * fold), 0.0, s * 1.45 * fold)
        wr.rotation_euler = (s * (-0.45 * w - 0.1 * fold), 0.0, s * 0.12 * fold); wr.scale = (1.0, 1.0 - 0.5 * fold, 1.0)
        for o in (sh, wr): o.keyframe_insert('rotation_euler', frame=f)
        wr.keyframe_insert('scale', frame=f)
    P['neck'].rotation_euler = (0.0, -pitch * 0.7 + look[1], look[0]); P['neck'].keyframe_insert('rotation_euler', frame=f)
    P['tail'].rotation_euler = (0.0, -0.1 + 0.15 * w, 0.0); P['tail'].scale = (1.0, 0.75 + 0.6 * fan, 1.0)
    P['tail'].keyframe_insert('rotation_euler', frame=f); P['tail'].keyframe_insert('scale', frame=f)
    for hip in (P['hipL'], P['hipR']):
        if legs <= 1.0: r = (0.0, (1.0 - legs) * -1.35 + pitch * legs, 0.0)       # tucked back under the tail in flight .. straight down
        else: r = (0.0, pitch + (legs - 1.0) * 1.1, 0.0)                         # swung forward to strike
        hip.rotation_euler = r; hip.keyframe_insert('rotation_euler', frame=f)
    for k, t in enumerate(P['toes']):
        back = (k % 4) == 3; t.rotation_euler = (0.0, (0.9 if not back else -0.9) * grip + (0.0 if legs > 0.5 else 0.6), t.rotation_euler.z)
        t.keyframe_insert('rotation_euler', frame=f)

def set_expression(bird, name, frame=None):
    n = bird.name[:-5]
    for o in bpy.data.objects:
        if o.name.startswith((n + '_lid', n + '_brow')) and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]:
                kb.value = 1.0 if kb.name == name else 0.0
                if frame is not None: kb.keyframe_insert('value', frame=frame)
