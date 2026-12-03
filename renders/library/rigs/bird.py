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

def _panel(name, pts, thick, side, colfn, M, col, camber=None, lead=0.0, ink=0.004):
    """a curved feather panel from a 2D outline (x forward, y out along the span): a finely triangulated upper surface,
    arched by camber(x, y) (an airfoil, not a flat slab), a thicker leading edge (lead m extra at the front), and a closed
    underside. colfn(x, y) -> (under_key, top_key) paints each face from the palette dict M (markings painted, not decals)."""
    bm = bmesh.new(); vs = [bm.verts.new((x, side * y, 0.0)) for x, y in pts]
    f0 = bm.faces.new(vs if side > 0 else vs[::-1])
    bmesh.ops.triangulate(bm, faces=[f0]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=14 if LOOKB else 5, use_grid_fill=True)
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

def build(preset='red_tailed_hawk', name=None, col=None, **params):
    p = dict(PRESETS[preset]); p.update(params); name = name or preset
    from common import coll
    col = col or coll(name)
    M = {k: toon('%s_%s' % (name, k), p[k]) for k in ('back', 'head', 'chest', 'streak', 'tail', 'under', 'bar', 'tip', 'leg', 'beak', 'cere', 'claw', 'mottle', 'barl', 'tailu')}
    root = _empty(name + '_root', None, (0, 0, 0), col)
    # ---- body: chest forward and deep, back flat, tapering rump into the tail (one smooth mesh) ----
    parts = [('ell', (0.02, 0, 0.0), (0.150, 0.085, 0.090)), ('ell', (0.09, 0, 0.012), (0.090, 0.075, 0.085)),
             ('ell', (-0.10, 0, 0.012), (0.110, 0.062, 0.060)), ('ell', (-0.17, 0, 0.022), (0.06, 0.04, 0.03)),
             ('ell', (0.155, 0, 0.065), (0.055, 0.050, 0.060))]                                       # lower neck into the head
    body = blob_mesh(name + '_body', parts, 0.0035 if LOOKB else 0.006, col)
    pal = [p['back'], p['chest'], p['streak'], p['head'], p['mottle']]
    def bzone(x, y, z, nz):
        if nz > 0.25 or (z > 0.03 and abs(y) > 0.05):
            if x < 0.11 and (_rows(-x, y, 0.028, 0.18, 0.005, 140.0) if LOOKB else _spots(x, y)): return 4   # pale-edged back feathers (look B: scalloped rows)
            return 0 if x < 0.11 else 3                                                          # back and upper sides brown
        if LOOKB and -0.10 < x < 0.04 and nz < 0.1:                                             # look B: belly band of dark teardrop streaks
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
    cere = prim('uv_sphere', name + '_cere', (0.079, 0, 0.033), (0.015, 0.0195, 0.0105), M['cere'], segments=12, ring_count=8, col=col)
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
    if LOOKB:                                       # rounded leading edge and shoulder, scalloped trailing edge (feather tips), not a slab
        WI = [(0.060, 0.0), (0.078, 0.04), (0.074, 0.12), (0.062, 0.22), (0.045, 0.28), (0.02, 0.305), (-0.03, 0.305)]
        for k in range(9):                          # trailing edge: secondaries' rounded tips
            t = k / 8.0; y = 0.30 - 0.30 * t; x = -0.06 - 0.09 * math.sin(math.pi * min(1.0, t * 1.2) * 0.5) - (0.012 if k % 2 else 0.0)
            WI.append((x, y))
        WI.append((-0.12, 0.0))
    WO = [(0.03, 0.0), (0.02, 0.10), (0.0, 0.20)]
    fing = [(0.0, 0.20, 0.36), (-0.03, 0.20, 0.35), (-0.06, 0.19, 0.33), (-0.09, 0.17, 0.30), (-0.115, 0.14, 0.26)]   # (x root, y root, tip y)
    for (x0, y0, yt) in fing:
        WO += [(x0 + 0.006, y0 + 0.02), (x0 - 0.004, yt), (x0 - 0.022, yt - 0.015)]
    WO += [(-0.15, 0.10), (-0.14, 0.0)]
    def cam_in(x, y): return 0.026 * math.sin(math.pi * max(0.0, min(1.0, (x + 0.15) / 0.225))) * (1.0 - 0.45 * y / 0.30) + 0.012 * math.sin(math.pi * min(1.0, y / 0.30))
    def cam_out(x, y): return 0.016 * math.sin(math.pi * max(0.0, min(1.0, (x + 0.15) / 0.18))) * (1.0 - 0.6 * min(1.0, y / 0.36)) + 0.012
    def col_in(x, y):
        u = 'bar' if (x > 0.035 and y < 0.24) else ('barl' if (x < -0.11 and math.sin(y * 90) > 0.6) else 'under')   # dark patagial bar on the leading edge
        t = ('mottle' if _rows(x, y) else 'back') if LOOKB else ('mottle' if _spots(x, y, 0.4) else 'back')
        return u, t
    def col_out(x, y):
        if y > 0.29: return 'tip', 'tip'                                                  # dark wingtips
        u = 'barl' if (math.sin(y * 110) > 0.55 and y > 0.14) else ('bar' if (x > 0.01 and y < 0.08) else 'under')   # barred primaries, dark wrist (comma)
        if LOOKB: return u, ('mottle' if (_rows(y, x, 0.030, 0.12, 0.0, 1.0) and y < 0.25) else 'back')   # primaries: long feathers with pale edges
        return u, ('mottle' if _spots(x, y, 0.4) else 'back')
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = _empty(name + '_shoulder_' + sd, root, (0.06, s * 0.065, 0.045), col)
        wi = _panel(name + '_wing_in_' + sd, WI, 0.005 if LOOKB else 0.010, s, col_in, M, col, camber=cam_in, lead=0.006 if LOOKB else 0.012); wi.parent = sh
        wr = _empty(name + '_wrist_' + sd, sh, (0.0, s * 0.30, cam_in(0.0, 0.30)), col)
        wo = _panel(name + '_wing_out_' + sd, WO, 0.004 if LOOKB else 0.007, s, col_out, M, col, camber=lambda x, y: cam_out(x, y) - cam_in(0.0, 0.30) + 0.0, lead=0.006); wo.parent = wr
    # ---- tail: a rounded fan, rufous above, pale below with a thin dark band near the tip ----
    tp = _empty(name + '_tailp', root, (-0.17, 0, 0.02), col)
    TL = [(0.0, -0.035), (-0.20, -0.075), (-0.225, -0.05), (-0.235, 0.0), (-0.225, 0.05), (-0.20, 0.075), (0.0, 0.035)]
    def col_tail(x, y): return ('tailu', 'bar' if -0.205 < x < -0.185 else 'tail')          # rufous above with a thin dark subterminal band
    tail = _panel(name + '_tail', [(x, y) for x, y in TL], 0.008, 1, col_tail, M, col, camber=lambda x, y: 0.006 * (1 - (y / 0.08) ** 2)); tail.parent = tp
    # ---- legs: feathered thigh (in the body), yellow tarsus, 4 toes (3 forward, 1 back) with black talons ----
    for s, sd in ((1, 'L'), (-1, 'R')):
        hip = _empty(name + '_hip_' + sd, root, (0.02, s * 0.04, -0.06), col)
        thigh = prim('uv_sphere', name + '_thigh_' + sd, (0.0, 0, -0.025), (0.035, 0.028, 0.045), M['chest'], segments=14, ring_count=10, col=col)
        outline(thigh, 0.003); thigh.parent = hip; thigh['kind'] = 'char'
        tar = prim('cylinder', name + '_tarsus_' + sd, (0.0, 0, -0.085), ((0.0095, 0.0095, 0.04) if LOOKB else (0.0068, 0.0068, 0.04)), M['leg'], vertices=16, col=col)
        outline(tar, 0.0025); tar.parent = hip; tar['kind'] = 'char'
        ank = _empty(name + '_ankle_' + sd, hip, (0.0, 0, -0.125), col)
        for k, (ang, L) in enumerate(((0.0, 0.045), (0.45, 0.04), (-0.45, 0.04), (math.pi, 0.032))):
            toe = _empty(name + '_toe%d_%s' % (k, sd), ank, (0, 0, 0), col); toe.rotation_euler = (0, 0, ang)
            t = prim('cylinder', name + '_toeseg_' + sd, (L / 2, 0, 0), ((L / 2, 0.0062, 0.0062) if LOOKB else (L / 2, 0.0045, 0.0045)), M['leg'], rot=(0, math.pi / 2, 0), vertices=12, col=col)
            outline(t, 0.002); t.parent = toe; t['kind'] = 'char'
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

ROLL, PITCH, LIFT = (-0.95, 0.10, -0.012) if LOOKB else (0.90, 0.10, 0.020)   # look B: folded wings drape down the flanks like a cloak, not a tent on the back   # r2: folded wings drape down over the flanks (was a V above the back)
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
        sh.rotation_mode = 'ZXY'; sh.rotation_euler = (s * (-0.95 * w + 0.15 * spread - ROLL * fold ** 3), PITCH * fold, s * 1.45 * fold)   # roll down only at the end of the fold (no hanging half-folded wing)
        sh.location = (0.06 - 0.02 * fold, s * (0.065 + 0.012 * fold), 0.045 + LIFT * fold); sh.keyframe_insert('location', frame=f)   # folded: the wing lies ON the back
        sh.scale = (1.0 - 0.45 * fold, 1.0, 1.0); sh.keyframe_insert('scale', frame=f)          # folded feathers overlap: a narrow wing
        wr.rotation_euler = (s * (-0.45 * w - 0.1 * fold), 0.0, s * 0.12 * fold); wr.scale = (1.0, 1.0 - 0.62 * fold, 1.0)
        for o in (sh, wr): o.keyframe_insert('rotation_euler', frame=f)
        wr.keyframe_insert('scale', frame=f)
    P['neck'].rotation_euler = (0.0, -pitch * 0.7 + look[1], look[0]); P['neck'].keyframe_insert('rotation_euler', frame=f)
    P['tail'].rotation_euler = (0.0, -0.1 + 0.15 * w, 0.0); P['tail'].scale = (1.0, 0.75 + 0.6 * fan, 1.0)
    P['tail'].keyframe_insert('rotation_euler', frame=f); P['tail'].keyframe_insert('scale', frame=f)
    for sg, hip in ((1, P['hipL']), (-1, P['hipR'])):
        sp = sg * 0.16 * max(0.0, 1.0 - abs(legs - 1.0))                       # r2: standing feet splay apart so both legs read from the side
        if legs <= 1.0: r = (sp, (1.0 - legs) * -1.35 + pitch * legs, 0.0)       # tucked back under the tail in flight .. straight down
        else: r = (sp, pitch + (legs - 1.0) * 1.1, 0.0)                         # swung forward to strike
        hip.rotation_euler = r; hip.keyframe_insert('rotation_euler', frame=f)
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
