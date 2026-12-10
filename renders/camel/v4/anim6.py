# Camel v3 ANIMATIC (aadi 2026-12-08: "no need for it to walk while upgrading", ref Short ZkUusFbeMFk, see ../ref_ZkUusFbeMFk/breakdown.md).
# The whole 122 s VO (take 3) on ONE planted camel: it never walks while it upgrades; each part grows in place on its verb
# (0.6-1.2 s ease), one shot per beat framed on that part with a slow push, hard cuts between beats, a problem beat before every
# fix. It walks only at the very end ("walks back into the dunes"). Labels/captions/thermometer/counters are drawn by post_anim3.py
# from anim_meta.json.
#   blender -b --factory-startup --python anim3.py -- OUT [res=720] [samples=4] [frames=1-3663] [step=2] [skip=1 keeps existing frames, still writes label meta] [only=shots:1,5,9 (1 mid-frame each)]
import bpy, sys, os, math, json, random
V2 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v2'))
src = open(os.path.join(V2, 'keys.py')).read().split('KEYS = {}')[0]
argv = sys.argv[sys.argv.index('--') + 1:]; OUTM = argv[0]; os.makedirs(OUTM, exist_ok=True)
OPTM = dict(a.split('=', 1) for a in argv[1:] if '=' in a)
sys.argv = [sys.argv[0], '--', os.path.join(OUTM, '_unused'), 'res=%s' % OPTM.get('res', 720), 'samples=%s' % OPTM.get('samples', 4)]
# v6: real dunes (dunes6) replace the flat 24 m pad; the keys.py waterhole is dropped (the film builds its own)
src = src.replace("desert.SAND = '#f6dcb0'; desert.SAND_FAR = '#f9e6c6'", "desert.SAND = '#dcae74'; desert.SAND_FAR = '#e6c08c'; desert.SAND_D = '#c4864a'")   # v6 (aadi: "the desert sand is too bright"): deeper golden sand
assert "#dcae74" in src
src = src.replace("import desert, toon2, camel2, pose2, fx, sky", "import desert, toon2, camel2, pose2, fx, sky\nsys.path.insert(0, %r); import dunes6; dunes6.apply(desert, [float(v) for v in %r.split(',')])" % (os.path.dirname(os.path.abspath(__file__)), OPTM.get('path', '-3,9')))
src = src.replace("desert.waterhole((7.5, 6.0, 0.0), rx=2.2, ry=1.4)", "")
__file__ = os.path.join(V2, 'keys.py'); exec(src)
import pose2
from mathutils import Vector, Matrix, Euler, Quaternion

FPS = int(OPTM.get('fps', 60)); DUR = 122.1; N = int(round(DUR * FPS)); FR = FPS / 30.0   # v4: 60 fps final, every frame rendered
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
# v5 (aadi 2026-12-09 9:11 AM, 17 notes on F1): premium night = luminous blue horizon under a deep navy zenith, not a flat dark wash
sky.STATES['night'] = ('#141c30', '#03050b', -0.8)     # v6 (aadi: "the night sky is not dark enough, and it's like a blue sky"): near-black navy, only a faint glow at the horizon
def F(t): return int(round(t * FPS)) + 1
def T(f): return (f - 1) / FPS
def sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def rp(t, t0, d): return sm((t - t0) / d)
def win(t, a, b): return a <= t < b

# ------------------------------------------------------------------ growth plan (VO verb times from camel_vo_take3_words.json)
T_SHOE, T_STILT, T_PADS, T_WOOL, T_LASH, T_HUMP = 16.52, 26.52, 33.52, 44.46, 71.26, 78.32
T_LAND, H_DROP = 0.60, 9.0        # "dropped" = 0.40-0.62 s in the words json: touch-down at 0.60 s
def stage(t):
    s = rp(t, T_STILT, 1.1)
    return dict(foot=0.6 + 0.4 * rp(t, T_SHOE, 0.8), leg=0.6 + 0.4 * s, neck=0.5 + 0.5 * s, muzzle=0.8 + 0.2 * s,
                hump=rp(t, T_HUMP, 1.1), size=0.5 + 0.35 * s + 0.15 * rp(t, T_HUMP, 1.1),
                wool=rp(t, T_WOOL, 1.1), pads=rp(t, T_PADS, 0.7), lash=rp(t, T_LASH, 0.7))
UPGRADES = [T_SHOE, T_STILT, T_PADS, T_WOOL, 58.54, T_LASH, T_HUMP, 90.4, 104.3]
def coat_prog(t):   # v5 note 17: the ancestor starts very dark brown and lightens one step per upgrade to today's colour
    return sum(rp(t, u, 1.0) for u in UPGRADES) / len(UPGRADES)
def K(t): return stage(t)['size'] / 0.5         # camera offsets are written for the ancestor; scale with the body
WOOL = [None]

# ------------------------------------------------------------------ the one hero camel, planted at the origin, facing +x
col = bpy.data.collections.new('cast_hero'); sc.collection.children.link(col)
root, arm, meshes = camel2.load_camel('hero', col)
EYES = camel2.eye_kit(arm, meshes[0], 'hero', col)
BASE_SCALE = root.scale.copy()
camel2.turn(root, math.radians(-90)); root.location = Vector((0, 0, 0))
camel2.set_stage(root, arm, meshes[0], **ANC)
HK = meshes[0].data.shape_keys.key_blocks['nohump']

# ------------------------------------------------------------------ v4 FACE KIT: brows (the reference's emotion carrier), blink lids, pupils that look
bpy.context.view_layer.update()
FACE = []        # per eye: dict(iris, pupil, glint, lid, base matrices, fs = +1 if local +x points to the nose, side y)
_mats = {}
for o in EYES:
    nm = o.name.split('.')[0].split('_', 1)[1]; _mats.setdefault(nm, []).append(o)
BROW_M = camel2._mat('brow_ink', (0.045, 0.022, 0.012, 1)); SKIN = toon('blinklid', '#c58a52')
_dg = bpy.context.evaluated_depsgraph_get(); _be = meshes[0].evaluated_get(_dg); _inv = _be.matrix_world.inverted()
EXPR = {'neutral': (0.004, 0.0, 0.0, 0.0), 'up': (0.007, 0.004, 0.004, 0.009), 'worried': (0.003, 0.011, -0.002, 0.002),
        'angry': (0.0, -0.011, 0.005, -0.002), 'sad': (0.002, 0.010, -0.007, 0.0), 'content': (0.002, -0.002, -0.003, -0.004),
        'annoyed': (0.001, -0.006, 0.002, -0.001)}
ENAMES = list(EXPR)
def _surf(p, n):
    ok, loc, nor, idx = _be.ray_cast(_inv @ (p + n * 0.06), _inv.to_3x3() @ (-n))
    return (_be.matrix_world @ loc) + n * 0.003 if ok else p - n * 0.004
for k in range(len(_mats['iris'])):
    iris, pup, gl, lid = _mats['iris'][k], _mats['pupil'][k], _mats['glint'][k], _mats['lid'][k]
    Mw = iris.matrix_world.copy(); R3 = Mw.to_3x3().normalized(); n = R3 @ Vector((0, 0, 1)); c = Mw.translation.copy()
    fs = 1.0 if (R3 @ Vector((1, 0, 0))).x > 0 else -1.0
    shapes = []
    for e in ENAMES:
        arch, inner, outer, lift = EXPR[e]; pts = []
        for j in range(11):
            u = -1 + 2 * j / 10
            ly = 0.026 + 0.7 * (arch * (1 - u * u) + inner * (u + 1) / 2 + outer * (1 - u) / 2 + lift)
            pts.append(_surf(c + R3 @ Vector((fs * u * 0.027, ly, 0.0)), n))
        shapes.append(pts)
    rad = [0.0012 + 0.0021 * math.sin(math.pi * (j + 0.5) / 11) for j in range(11)]
    brow = fx._tube('hero_brow', shapes[0], rad, BROW_M, sides=8)
    tmp = [fx._tube('browtmp', s, rad, BROW_M, sides=8) for s in shapes[1:]]
    brow.shape_key_add(name='Basis')
    for e, tb in zip(ENAMES[1:], tmp):
        kb = brow.shape_key_add(name=e, from_mix=False)
        for i_, v in enumerate(tb.data.vertices): kb.data[i_].co = v.co
        bpy.data.objects.remove(tb, do_unlink=True)
    for cc in list(brow.users_collection): cc.objects.unlink(brow)
    col.objects.link(brow); brow['no_ink'] = True; camel2._bone_parent(brow, arm, 'Head_018')
    # blink lid: skin disc hinged at the top of the eye, scaled down over it
    import bmesh as _bm
    me = bpy.data.meshes.new('hero_blink'); bm = _bm.new(); r_ = 0.0255
    vs = [bm.verts.new((r_ * math.cos(2 * math.pi * j / 24), r_ * math.sin(2 * math.pi * j / 24) - r_, 0.0)) for j in range(24)]
    bm.faces.new(vs); bm.to_mesh(me); bm.free(); blink = bpy.data.objects.new('hero_blink', me); me.materials.append(SKIN); col.objects.link(blink)
    blink.matrix_world = Matrix.Translation(c + n * 0.0052) @ R3.to_4x4() @ Matrix.Translation((0, r_, 0))
    camel2._bone_parent(blink, arm, 'Head_018'); blink['no_ink'] = True
    FACE.append(dict(iris=iris, pup=pup, gl=gl, lid=lid, brow=brow, blink=blink, fs=fs, y=c.y,
                     base={o.name: o.matrix_basis.copy() for o in (iris, pup, gl, lid, blink)}))
print('FACE', [(round(f_['y'], 3), f_['fs']) for f_ in FACE])
FACE_EXPR = [(0, 'up'), (0.95, 'annoyed'), (3.3, 'worried'), (5.05, 'neutral'), (6.9, 'up'), (7.75, 'neutral'), (11.3, 'sad'), (12.5, 'worried'),
             (15.76, 'angry'), (16.55, 'up'), (18.84, 'content'), (20.6, 'worried'), (24.66, 'angry'), (25.5, 'worried'), (26.5, 'up'), (28.32, 'content'),
             (30.35, 'worried'), (32.44, 'angry'), (33.0, 'worried'), (33.52, 'up'), (35.6, 'content'), (38.96, 'worried'), (40.02, 'angry'),
             (41.34, 'worried'), (42.8, 'sad'), (44.46, 'up'), (45.6, 'content'), (48.9, 'neutral'), (50.66, 'worried'), (52.28, 'content'),
             (55.76, 'worried'), (58.54, 'up'), (60.0, 'content'), (63.86, 'up'), (65.6, 'angry'), (69.04, 'worried'), (71.26, 'up'),
             (72.2, 'content'), (75.1, 'sad'), (78.32, 'up'), (79.6, 'neutral'), (81.2, 'annoyed'), (82.06, 'up'), (83.5, 'content'), (85.32, 'up'),
             (86.3, 'worried'), (88.92, 'angry'), (90.4, 'up'), (91.7, 'content'), (97.35, 'sad'), (100.3, 'worried'), (107.3, 'content'),
             (109.2, 'up'), (110.3, 'content'), (120.0, 'neutral')]
# lid closure held per line: 0 open, ~0.35 content/tired, ~0.55 squint (heat/sun/storm), ~0.95 squeezed shut
LIDK = [(0, 0.0), (0.95, 0.15), (3.3, 0.1), (3.75, 0.4), (4.0, 0.95), (4.7, 0.95), (4.96, 0.05), (5.05, 0.0), (12.5, 0.12), (14.54, 0.45), (15.76, 0.95), (16.3, 0.1), (18.84, 0.35), (19.9, 0.15),
        (20.6, 0.4), (23.42, 0.55), (24.66, 0.95), (25.2, 0.55), (26.5, 0.05), (28.32, 0.38), (29.6, 0.15), (30.35, 0.1), (32.44, 0.9), (32.9, 0.2),
        (35.6, 0.38), (36.9, 0.2), (38.96, 0.3), (39.8, 0.6), (40.02, 0.95), (40.5, 0.55), (42.8, 0.55), (44.46, 0.05), (45.6, 0.38), (47.0, 0.25),
        (50.66, 0.4), (52.28, 0.45), (53.6, 0.2), (55.76, 0.1), (58.54, 0.0), (60.0, 0.3), (63.86, 0.0), (65.6, 0.6), (67.75, 0.95), (68.4, 0.7),
        (71.26, 0.15), (72.6, 0.35), (75.1, 0.4), (78.32, 0.05), (79.6, 0.2), (82.06, 0.0), (83.5, 0.35), (85.32, 0.0), (86.3, 0.2), (88.92, 0.95),
        (89.4, 0.35), (90.4, 0.1), (91.7, 0.35), (95.9, 0.45), (97.35, 0.45), (100.3, 0.45), (107.3, 0.35), (109.2, 0.0), (110.3, 0.5),
        (112.5, 0.3), (116.9, 0.25), (120.0, 0.1)]
# where the pupils look: 'cam' (into the lens), 'fwd' (nose), 'down', 'back' (toward the hump/tail), 'up', 'mid'
LOOKK = [(0, 'mid'), (1.0, 'cam'), (2.0, 'fwd'), (3.3, 'cam'), (5.1, 'fwd'), (6.9, 'cam'), (9.3, 'down'), (11.2, 'back'), (11.8, 'down'),
         (16.0, 'cam'), (16.5, 'down'), (19.3, 'cam'), (20.6, 'down'), (22.4, 'cam'), (24.6, 'down'), (26.5, 'down'), (28.3, 'up'), (29.0, 'cam'),
         (30.4, 'down'), (33.5, 'down'), (36.0, 'cam'), (39.7, 'up'), (40.3, 'cam'), (41.3, 'down'), (42.8, 'cam'), (44.5, 'back'), (45.8, 'cam'),
         (48.9, 'fwd'), (50.7, 'cam'), (53.7, 'cam'), (55.8, 'fwd'), (57.0, 'down'), (58.5, 'fwd'), (62.4, 'cam'), (63.9, 'fwd'), (65.6, 'down'),
         (71.3, 'cam'), (73.9, 'cam'), (75.1, 'down'), (78.4, 'back'), (79.6, 'cam'), (82.06, 'back'), (83.9, 'cam'), (84.8, 'fwd'), (86.3, 'up'),
         (88.9, 'down'), (90.4, 'down'), (91.7, 'cam'), (97.35, 'down'), (107.3, 'cam'), (109.2, 'fwd'), (110.3, 'down'), (116.9, 'fwd'),
         (119.4, 'cam'), (121.0, 'mid')]
_BL = random.Random(5); BLINKS = []; _tb = 1.3
while _tb < DUR: BLINKS.append(_tb); _tb += _BL.uniform(2.6, 4.2)
def face_update(t, cam_loc, lash=1.0):
    w = {e: 0.0 for e in ENAMES}
    i = max(k for k in range(len(FACE_EXPR)) if FACE_EXPR[k][0] <= t) if t >= FACE_EXPR[0][0] else 0
    u = sm((t - FACE_EXPR[i][0]) / 0.25) if i > 0 else 1.0
    w[FACE_EXPR[i][1]] += u
    if i > 0: w[FACE_EXPR[i - 1][1]] += 1 - u
    lid = _trk(LIDK, t, 0.2)
    for b in BLINKS:
        if b <= t < b + 0.17 and lid < 0.7: lid = max(lid, math.sin(math.pi * (t - b) / 0.17))
    for e_ in FACE:
        kb = e_['brow'].data.shape_keys.key_blocks
        for e in ENAMES[1:]: kb[e].value = w[e]
        R0 = e_['base'][e_['iris'].name].to_3x3()
        def vec(name):
            if name == 'fwd': return Vector((e_['fs'] * 0.0065, 0.0005))
            if name == 'back': return Vector((-e_['fs'] * 0.0065, 0.001))
            if name == 'down': return Vector((0.0015 * e_['fs'], -0.006))
            if name == 'up': return Vector((0.0, 0.0065))
            if name == 'cam':
                Mw = e_['iris'].matrix_world; d = Mw.to_3x3().normalized().inverted() @ (cam_loc - Mw.translation)
                v = Vector((d.x, d.y)); return v.normalized() * min(0.006, 0.006 * v.length / max(1e-6, abs(d.z) + v.length)) if v.length > 1e-6 else Vector((0, 0))
            return Vector((0, 0))
        ia = max(k for k in range(len(LOOKK)) if LOOKK[k][0] <= t); uu = sm((t - LOOKK[ia][0]) / 0.18) if ia > 0 else 1.0
        off = vec(LOOKK[ia - 1][1]).lerp(vec(LOOKK[ia][1]), uu) if ia > 0 else vec(LOOKK[0][1])
        for o in (e_['iris'], e_['pup'], e_['gl']):
            B = e_['base'][o.name]; o.matrix_basis = Matrix.Translation(B.to_3x3() @ Vector((off.x, off.y, 0.0))) @ B
        Bl = e_['base'][e_['lid'].name]; e_['lid'].matrix_basis = Matrix.Translation(Bl.to_3x3() @ Vector((0, -0.046 * lid, 0.0003))) @ Bl @ Matrix.Diagonal((lash, lash, lash, 1.0))
        bb = e_['base'][e_['blink'].name]; e_['blink'].matrix_basis = bb @ Matrix.Diagonal((1.0, max(0.001, lid), 1.0, 1.0))
        HR(e_['blink'], lid < 0.02)
        Mi_ = e_['iris'].matrix_world; nn = (Mi_.to_3x3() @ Vector((0, 0, 1))).normalized()
        HR(e_['brow'], nn.dot((cam_loc - Mi_.translation).normalized()) < 0.05)     # the far eye's brow would float over the head outline
arm.animation_data.action = None
idle = camel2.play(arm, 'Idle_01', offset=1); idle.scale = FR; L_ = (idle.action_frame_end - idle.action_frame_start) * FR; idle.repeat = math.ceil(N / L_) + 1
walk = camel2.play(arm, 'WalkCycle', offset=F(116.9)); walk.scale = FPS / 24.0; walk.repeat = 6
TR_IDLE, TR_WALK = arm.animation_data.nla_tracks[0], arm.animation_data.nla_tracks[1]
T_WALK = 116.95
# v5 notes 13 + 16: it WALKS on "walks for weeks" and travels to the water (it is not planted the whole film any more)
WALKS = [(75.25, 78.0), (96.25, 97.45), (108.8, 109.8), (T_WALK, 999.0)]   # v6: arrives at the dry hole BEFORE the 'no water' line
_wact = walk.action; WSTRIPS = [walk]
for (a_, b_) in WALKS[:-1]:
    st_ = TR_WALK.strips.new('walk%d' % int(a_), F(a_ - 0.4), _wact); st_.scale = FPS / 24.0; st_.repeat = max(1.0, math.ceil((b_ - a_ + 0.8) * 24 / 40.0))
    st_.extrapolation = 'NOTHING'; WSTRIPS.append(st_)
for st_ in WSTRIPS:
    st_.use_animated_influence = True; a_ = st_.frame_start - 30; b_ = min(st_.frame_end + 30, F(T_WALK + 1.0) if st_ is walk else st_.frame_end + 30)
    for f_ in range(int(a_), int(b_) + 1, 3): st_.influence = max(min(rp(T(f_), a, 0.4), 1.0 - rp(T(f_), b - 0.4, 0.4)) for a, b in WALKS); st_.keyframe_insert('influence', frame=f_)
def walk_w(t):
    return max(min(rp(t, a, 0.4), 1.0 - rp(t, b - 0.4, 0.4)) for a, b in WALKS)
DIST = [0.0]
for f_ in range(2, N + 2): t_ = T(f_); DIST.append(DIST[-1] + walk_w(t_ - 0.5 / FPS) * K(t_) / 2.0)   # stride grows with the body

def bonep(n, tail=False):
    pb = arm.pose.bones[n]; return arm.matrix_world @ (pb.tail if tail else pb.head)

POSES = []
import couch6
couch6.P['sink'] = float(OPTM.get('sink', -0.035)); couch6.P['spread'] = float(OPTM.get('spread', 0.07)); couch6.P['kz'] = 0.06
def couch_w(t):
    return rp(t, 30.85, 1.0) * (1 - rp(t, 39.25, 0.9)), rp(t, 31.35, 1.0) * (1 - rp(t, 38.9, 0.9))
DRINK_K = [120.0]
def splay_front(deg):
    """A-frame drinking stance: both front legs swing out sideways about the body's forward axis"""
    bpy.context.view_layer.update(); fwd = (arm.matrix_world.to_3x3().inverted() @ Vector((1, 0, 0))).normalized()
    for n in ('FrontLeg.001_L_05', 'FrontLeg.001_R_010'):
        pb = arm.pose.bones[n]; y0 = abs((arm.matrix_world @ pb.tail).y - root.location.y)
        for sg in (1, -1):
            h = pb.head.copy(); M0 = pb.matrix.copy()
            pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg * sg), 4, fwd) @ Matrix.Translation(-h) @ M0; bpy.context.view_layer.update()
            if abs((arm.matrix_world @ pb.tail).y - root.location.y) > y0: break
            pb.matrix = M0; bpy.context.view_layer.update()
COUCH = [float(v) for v in OPTM.get('couch', '70,-165,60,-150').split(',')]
LIFT = [float(v) for v in OPTM.get('lift', '15,-105,-40').split(',')]
def HR(o, v):
    if o.hide_render != bool(v): o.hide_render = bool(v)     # v4 speed: only touch hide_render when it changes
_AX = {'X': Vector((1, 0, 0)), 'Y': Vector((0, 1, 0)), 'Z': Vector((0, 0, 1))}
def _fast_rot(arm_, name, deg, axis='X'):
    # pose2._rot without two scene updates per bone: same armature-space turn about the bone head, written into its quaternion
    pb = arm_.pose.bones[name]; Mi = pb.matrix.to_3x3().normalized().inverted()
    pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((Mi @ _AX[axis]).normalized(), math.radians(deg))
def apply_pose(t):
    lf = rp(t, 15.95, 0.4) * (1 - rp(t, 19.0, 0.45))                     # v5 note 6: lifts the front foot and shows its sole
    if lf > 0.001:
        lo_ = arm.pose.bones[foot_side].parent.name; up_ = arm.pose.bones[lo_].parent.name   # the rig's L/R names are crossed: follow the real chain
        _z0 = bonep(foot_side, True).z; pose2._rot(arm, up_, LIFT[0] * lf); pose2._rot(arm, lo_, LIFT[1] * lf); pose2._rot(arm, foot_side, LIFT[2] * lf)
        if OPTM.get('dbg'): print('LIFTDBG', round(t, 2), foot_side, up_, lo_, round(_z0, 3), round(bonep(foot_side, True).z, 3), arm.pose.bones[foot_side].parent.name, arm.pose.bones[foot_side].parent.parent.name)
    # v6 (aadi, asked twice: "why is its front leg levitating in the air"; ref photo of a couched camel): a REAL kush. couch6 aims every
    # leg bone at targets on the sand: front knees + forearms flat on the sand in front, cannons folded back under, hind hocks at the
    # rear, belly and chest pad on the sand. A camel kneels front first and rises hind first.
    cf, ch = couch_w(t)
    fb_ = faint_buckle(t)
    if fb_ > 0.001: couch6.couch(arm, 0.3 * fb_, 0.3 * fb_)
    if cf > 0.001 or ch > 0.001: couch6.couch(arm, cf, ch)
    if cf > 0.001: pose2.neck(arm, [16 * cf, 11 * cf, 7 * cf, 4 * cf, 0, 0], head=-12 * cf)   # v6: a couched camel holds its head UP (ref photo), not nose in the sand
    if OPTM.get('dbg') and c > 0.9: print('COUCHDBG', round(t, 2), [(n, round(bonep(n, True).z, 3)) for n in camel2.FEET], [(b.name, round(bonep(b.name, True).z, 3)) for b in arm.pose.bones if b.name.startswith(('BackLeg.002', 'FrontLeg.002', 'Belly'))])
    hl = rp(t, 42.7, 0.8) * (1 - rp(t, 44.3, 0.5))                       # "drying out": head low
    if hl > 0.001: pose2.neck(arm, [-8 * hl] * 6, head=10 * hl)
    r = rp(t, 87.7, 0.6) * (1 - rp(t, 88.95, 0.35))                        # reach up into the thorny branch, flinch on "stabs"
    if r > 0.001: pose2.neck(arm, [14 * r, 10 * r, 6 * r, 0, 0, 0], head=-8 * r)
    if win(t, 88.95, 89.9): pose2.neck(arm, [0, 0, 0, 0, -6 * math.sin(math.pi * (t - 88.95) / 0.95), 0], head=-14 * math.sin(math.pi * (t - 88.95) / 0.95))
    if win(t, 95.9, 97.3): pose2.neck(arm, [0] * 6, head=4 * math.sin((t - 95.9) * 14))   # chewing
    d = rp(t, 109.5, 0.9) * (1 - rp(t, 112.45, 0.6))                       # drink
    # v6 (aadi: "It's standing on the water, and the neck is weird"): a real camel drinking from a ground pool: front legs splayed
    # out in an A-frame, the neck reaches DOWN and FORWARD in one smooth arc (most bend at the base), head tipped down, lips in the
    # water ahead of the hooves (the hooves stay on the bank). plant_feet tips the body so the splayed front hooves touch the sand.
    if d > 0.001:
        splay_front(26.0 * d); pose2.neck(arm, [-DRINK_K[0] * d * w for w in (0.34, 0.26, 0.18, 0.12, 0.06, 0.04)], head=0.45 * DRINK_K[0] * d)
    sn = rp(t, 97.55, 0.5) * (1 - rp(t, 98.45, 0.45))                     # v6 "no water": head down to sniff the dry, cracked hole
    if sn > 0.001: pose2.neck(arm, [-0.85 * DRINK_K[0] * sn * w for w in (0.34, 0.26, 0.18, 0.12, 0.06, 0.04)], head=0.3 * DRINK_K[0] * sn)
    if REACT_ON[0]: react_pose(t)

# ------------------------------------------------------------------ v4 REACTIONS (aadi: "Why is the camel like standing still with no reaction at all";
# study: ../ref_ZkUusFbeMFk/reactions.md). Never dead still: breathing, head sway, ear flicks, tail swish, blinks. Every problem and fix gets
# notice -> pain/annoyance -> change -> relief/pride, landing on the word (0-0.25 s after it), each expression held for the line.
REACT_ON = [False]
def _trk(keys, t, blend=0.25):
    """step track with eased cross-fades: keys = [(t, value)], value float or tuple"""
    if t <= keys[0][0]: return keys[0][1]
    i = max(k for k in range(len(keys)) if keys[k][0] <= t)
    v1 = keys[i][1]
    if i == 0: return v1
    v0 = keys[i - 1][1]; u = sm((t - keys[i][0]) / blend)
    if isinstance(v1, tuple): return tuple(a + (b - a) * u for a, b in zip(v0, v1))
    return v0 + (v1 - v0) * u
def _pulse(t, t0, d):           # 0 -> 1 -> 0 over d seconds (sine)
    return math.sin(math.pi * (t - t0) / d) if t0 <= t < t0 + d else 0.0
# head offsets (nod +up, yaw +toward -y, roll) in degrees, held per line
HEADK = [(0, (8, 0, 0)), (0.62, (-10, 0, 0)), (0.95, (0, 0, 0)), (3.3, (-4, 0, 0)), (5.05, (2, 0, 0)), (7.14, (2, 0, 12)), (7.75, (0, 0, 0)),
         (9.3, (-12, 0, 0)), (10.9, (0, 0, 0)), (11.3, (2, -10, 0)), (11.75, (0, 0, 0)), (12.5, (-14, 0, 0)), (15.9, (12, 0, 0)), (16.45, (-14, 0, 0)),
         (18.84, (2, 0, 0)), (19.32, (8, 0, 0)), (20.6, (0, 0, 0)), (21.6, (-6, 0, 0)), (26.5, (-12, 0, 0)), (28.32, (8, 0, 0)), (29.7, (4, 0, 0)),
         (30.35, (0, 0, 0)), (31.5, (-8, 0, 0)), (32.6, (6, 0, 0)), (33.52, (-10, 12, 0)), (35.6, (2, 0, 0)), (37.66, (8, 0, 0)), (38.96, (0, 0, 0)),
         (39.7, (16, 0, 0)), (40.4, (4, 0, 0)), (41.34, (-2, 0, 0)), (44.5, (4, 28, 0)), (45.8, (2, 0, 0)), (48.9, (0, 0, 0)), (50.66, (4, 0, 0)),
         (52.28, (-8, 0, 0)), (52.9, (6, 0, 0)), (53.74, (4, 0, 0)), (54.46, (8, 0, 0)), (55.74, (0, 0, 0)), (63.9, (6, 22, 0)), (64.9, (0, 10, 0)),
         (65.6, (-6, 0, 0)), (68.3, (-10, 0, 0)), (71.26, (0, 0, 0)), (73.9, (8, 0, 0)), (75.1, (-10, 0, 0)), (77.7, (-12, 0, 0)), (78.4, (6, 30, 0)),
         (79.6, (2, 0, 0)), (82.06, (10, 0, 0)), (83.98, (8, 0, 0)), (84.8, (8, -14, 0)), (86.1, (0, 0, 0)), (97.35, (-12, 0, 0)), (101.0, (-12, 0, 0)),
         (107.26, (8, 0, 0)), (108.9, (4, -6, 0)), (109.6, (0, 0, 0)), (116.9, (4, 0, 0)), (120.0, (2, 0, 0))]
# ears: (pitch +back, splay +out)
EAR = {'neu': (0, 0), 'flat': (55, 5), 'pin': (40, 8), 'perk': (-18, -6), 'droop': (12, 28)}
EARK = [(0, 'flat'), (0.62, 'droop'), (1.0, 'neu'), (15.76, 'pin'), (16.5, 'neu'), (19.32, 'perk'), (20.6, 'neu'), (24.66, 'pin'), (25.4, 'droop'),
        (26.5, 'neu'), (29.0, 'perk'), (30.32, 'neu'), (32.44, 'pin'), (33.1, 'neu'), (37.66, 'perk'), (38.96, 'neu'), (40.02, 'pin'), (40.8, 'neu'),
        (42.8, 'droop'), (44.46, 'neu'), (45.6, 'perk'), (46.5, 'neu'), (52.28, 'perk'), (53.0, 'neu'), (54.46, 'perk'), (55.74, 'neu'), (62.44, 'perk'),
        (63.3, 'neu'), (64.34, 'flat'), (74.34, 'perk'), (75.1, 'droop'), (78.32, 'neu'), (82.06, 'perk'), (85.32, 'perk'), (86.3, 'neu'),
        (88.92, 'pin'), (89.7, 'neu'), (95.82, 'perk'), (97.35, 'droop'), (107.26, 'perk'), (108.3, 'neu'), (109.3, 'perk'), (110.3, 'neu'),
        (116.9, 'neu')]
EARK = [(a, EAR[b]) for a, b in EARK]
# one-shot moves: (kind, t0, dur)
EVENTS = [('land', 0.60, 0.45), ('look', 1.05, 1.9), ('flinch', 15.76, 0.55), ('nod', 19.95, 0.6), ('pant', 21.0, 5.2), ('flinch', 24.66, 0.45),
          ('nod', 29.45, 0.6), ('flinch', 32.44, 0.4), ('nod', 38.0, 0.6), ('flinch', 40.02, 0.45), ('pant', 41.4, 2.6), ('exhale', 52.28, 0.9),
          ('shiver', 52.9, 0.65), ('nod', 53.8, 0.5), ('nod', 54.9, 0.6), ('snort', 56.5, 0.4), ('nod', 62.8, 0.6), ('shake', 66.0, 0.9),
          ('shake', 67.85, 0.6), ('nod', 74.4, 0.6), ('growl', 75.3, 0.5), ('no', 81.2, 0.75), ('nod', 84.4, 0.6), ('nod', 96.3, 0.6),
          ('nod', 107.6, 0.6), ('tilt_end', 120.6, 1.4)]
def react_pose(t):
    R = {}
    def add(b, ax, d):
        if abs(d) > 1e-4: R.setdefault(b, []).append((ax, d))
    nod, yaw, roll = _trk(HEADK, t, 0.3)
    # ambient: breathing, head sway, tail swish, ear flicks (never dead still)
    pant = any(k == 'pant' and a <= t < a + d for k, a, d in EVENTS)
    br = math.sin(2 * math.pi * t / (0.42 if pant else 3.1))
    add('Belly.001_057', 'X', (0.9 if pant else 1.1) * br)
    nod += 1.4 * math.sin(2 * math.pi * t / 3.9 + 0.7); yaw += 2.6 * math.sin(2 * math.pi * t / 5.3); roll += 1.2 * math.sin(2 * math.pi * t / 4.4 + 1.9)
    add('Tail.001_067', 'Z', 14 * math.sin(2 * math.pi * t / 2.3)); add('Tail.002_068', 'Z', 10 * math.sin(2 * math.pi * t / 2.3 - 0.9))
    ep, es = _trk(EARK, t, 0.22)
    fl = 2.7; k_ = int(t / fl); ph = t - k_ * fl; flick = _pulse(ph, 1.3, 0.28)
    for e_, sgn in (('L_026', 1), ('R_036', -1)):
        f_ = flick if (k_ % 2 == (0 if sgn > 0 else 1)) else 0.0
        add('Ear.001_' + e_, 'X', ep - 22 * f_); add('Ear.001_' + e_, 'Z', sgn * (es + 8 * f_))
    if not (win(t, 11.6, 19.6) or win(t, 30.4, 40.4) or win(t, 108.6, 112.6) or walk_w(t) > 0.01 or t < 1.4):
        per = 3.3; kk = int(t / per); ph = t - kk * per; pu = _pulse(ph, 0.4, 0.62)
        legs_ = [('FrontLeg.001_L_05', 'FrontLeg.002_L_06'), ('BackLeg.001_R_064', 'BackLeg.002_R_065'), ('FrontLeg.001_R_010', 'FrontLeg.002_R_011'), ('BackLeg.001_L_060', 'BackLeg.002_L_061')][kk % 4]
        fw = 1 if kk % 2 == 0 else -1
        if pu > 0: add(legs_[0], 'X', fw * 9 * pu); add(legs_[1], 'X', -26 * pu)
        sway = math.sin(2 * math.pi * t / 6.1); add('Back.001_02', 'Y', 1.6 * sway); add('Belly.001_057', 'Y', -1.2 * sway)
    jaw = 0.0
    for kind, a, d in EVENTS:
        if not (a <= t < a + d): continue
        u = (t - a) / d; p = math.sin(math.pi * u)
        if kind == 'land': nod -= 6 * p
        elif kind == 'look': yaw += 20 * math.sin(2 * math.pi * u); nod += 3 * p
        elif kind == 'flinch': nod += 10 * p * (1 - u); roll += 4 * p; jaw -= 7 * p
        elif kind == 'nod': nod -= 9 * math.sin(2 * math.pi * u) * (1 - u)
        elif kind == 'pant': jaw -= 3.5 + 3.5 * math.sin(2 * math.pi * (t - a) / 0.42)
        elif kind == 'exhale': nod -= 6 * p
        elif kind == 'shiver': add('Back.001_02', 'Z', 1.2 * math.sin(2 * math.pi * 14 * (t - a)) * p); roll += 2.5 * math.sin(2 * math.pi * 11 * (t - a)) * p
        elif kind == 'snort': nod -= 5 * p * (1 - u)
        elif kind == 'shake': yaw += 13 * math.sin(2 * math.pi * 4.5 * (t - a)) * p; roll += 4 * math.sin(2 * math.pi * 4.5 * (t - a) + 1) * p
        elif kind == 'growl': nod -= 4 * p; add('Belly.001_057', 'X', 2.0 * math.sin(2 * math.pi * 8 * (t - a)) * p)
        elif kind == 'no': yaw += 11 * math.sin(2 * math.pi * 2.6 * (t - a)) * p
        elif kind == 'tilt_end': roll += 6 * p
    if win(t, 15.76, 16.15) or win(t, 88.92, 89.3) or win(t, 64.34, 64.8): jaw -= 6 * _pulse(t, 15.76 if t < 20 else (88.92 if t > 80 else 64.34), 0.4)
    add('Neck.006_017', 'X', 0.6 * nod); add('Head_018', 'X', 0.4 * nod)
    add('Neck.006_017', 'Y', 0.6 * yaw); add('Neck.005_016', 'Y', 0.4 * yaw)
    add('Head_018', 'Z', roll)
    jaw -= jaw_open6(t)
    add('Jaw_019', 'X', jaw)
    # every turn is written straight into the bone's local quaternion from the pose frame_set already evaluated (no update per bone)
    AX = {'X': Vector((1, 0, 0)), 'Y': Vector((0, 1, 0)), 'Z': Vector((0, 0, 1))}
    for bn, lst in R.items():
        pb = arm.pose.bones[bn]; Mi = pb.matrix.to_3x3().normalized().inverted(); q = pb.rotation_quaternion.copy()
        for ax, dg in lst: q = q @ Quaternion((Mi @ AX[ax]).normalized(), math.radians(dg))
        pb.rotation_quaternion = q

def apply_stage(t):
    s = stage(t)
    for b in arm.data.bones: b.inherit_scale = 'NONE'
    for n in camel2.LEGS: arm.pose.bones[n].scale = (1, s['leg'], 1)
    for n in camel2.NECK: arm.pose.bones[n].scale = (1, s['neck'], 1)
    arm.pose.bones['Head_018'].scale = (1, s['muzzle'], 1)
    for n in camel2.FEET: arm.pose.bones[n].scale = (s['foot'],) * 3
    HK.value = 1.0 - s['hump']
    if WOOL[0] is not None: WOOL[0].data.shape_keys.key_blocks['nohump'].value = 1.0 - s['hump']
    root.scale = BASE_SCALE * s['size']

ROOT_Q0 = [None]
def faint_deg(t):
    """v6.7 (aadi: "it wouldn't last a single day: make the ancestor faint and fall"): wobble, knees buckle, it keels over onto its
    side (legs toward the camera), a little bounce, then a fast rewind back up before the next line."""
    if not (3.25 <= t < 5.04): return 0.0
    wob = 5.0 * math.sin(2 * math.pi * (t - 3.3) / 0.38) * rp(t, 3.3, 0.25) * (1 - rp(t, 3.9, 0.12))
    fall = 84.0 * sm((t - 3.95) / 0.42) ** 1.6
    bnc = -7.0 * math.sin(math.pi * (t - 4.37) / 0.2) if 4.37 <= t < 4.57 else 0.0
    return (wob + fall + bnc) * (1 - rp(t, 4.72, 0.3))
def faint_buckle(t): return rp(t, 3.72, 0.3) * (1 - rp(t, 4.7, 0.3))
def plant_feet(t):
    """v6 (aadi: "the front legs of the camel are slightly above the sand"): a standing camel has all four feet ON the sand. If the
    clip leaves the front (or hind) hooves hovering, pitch the body about the planted pair until both pairs touch, then re-ground."""
    dg_ = bpy.context.evaluated_depsgraph_get(); be_ = meshes[0].evaluated_get(dg_); M_ = be_.matrix_world
    cx = bonep('Belly.002_08').x; lo_ = (0.2 + 0.8 * max(couch_w(t))) * K(t); F_ = []; H_ = []   # v6.6: while kneeling the folded knees rise above 0.2: the plant bailed out and the body popped level (1891, 2374)
    xf_ = max([bonep(n, True).x for n in camel2.FEET[:2]] + [bonep(n, True).x for n in ('FrontLeg.001_L_05', 'FrontLeg.001_R_010')]) + 0.08 * K(t)   # hooves/knees only: the drinking head is not a foot
    for v in be_.data.vertices:
        p_ = M_ @ v.co
        if p_.z < lo_ and p_.x < xf_: (F_ if p_.x > cx else H_).append(p_)
    if not F_ or not H_: return
    pf = min(F_, key=lambda q: q.z); ph = min(H_, key=lambda q: q.z); dz = pf.z - ph.z
    if abs(dz) < 0.002 or abs(pf.x - ph.x) < 0.05: return
    piv = ph if dz > 0 else pf; ang = math.atan2(dz, pf.x - ph.x)
    root.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, 'Y') @ Matrix.Translation(-piv) @ root.matrix_world
    bpy.context.view_layer.update(); camel2.ground(root, meshes)
V_WALK = [0.0]
def root_x(t):
    f = min(len(DIST) - 1, max(0, int((t * FPS))))
    return V_WALK[0] * DIST[f]

def set_state(f):
    """pose + grow + ground the hero for frame f"""
    t = T(f)
    if ROOT_Q0[0] is None: ROOT_Q0[0] = root.matrix_world.to_quaternion().copy()
    _l, _r, _s = root.matrix_world.decompose(); root.matrix_world = Matrix.LocRotScale(_l, ROOT_Q0[0], _s)     # undo last frame's foot-plant pitch
    pose2.clear(arm); arm.animation_data.use_nla = True
    w_ = walk_w(t); TR_IDLE.mute = w_ > 0.999 or bool(OPTM.get('nonla')); TR_WALK.mute = w_ < 0.001 or bool(OPTM.get('nonla'))
    for st_ in WSTRIPS: st_.influence = w_
    sc.frame_set(f)
    apply_stage(t)
    if not REACT_ON[0]: bpy.context.view_layer.update()     # v4 speed: frame_set already evaluated the pose; fast rots read it
    apply_pose(t)
    root.location = Vector((root_x(t), 0.0, 0.0))
    if not REACT_ON[0]: bpy.context.view_layer.update()     # ground() updates by itself
    camel2.ground(root, meshes)
    cf_, ch_ = couch_w(t)
    if walk_w(t) < 0.01 and not win(t, 15.8, 19.5) and t > T_LAND and faint_deg(t) == 0.0 and faint_buckle(t) < 0.001: plant_feet(t)
    z = 0.0
    if t < T_LAND: z += H_DROP * (1 - (t / T_LAND) ** 2)       # v4 (aadi: "it's dropping late"): falls in from above frame and LANDS ON "dropped"
    if win(t, 12.2, 16.5): z -= 0.085 * rp(t, 12.2, 1.4) * (1 - rp(t, 15.75, 0.35))   # v5 note 4: the soft feet visibly sink DOWN into the hot sand
    if win(t, 15.75, 16.2): z += 0.05 * math.sin(math.pi * (t - 15.75) / 0.45)    # "burn": a little hop
    root.location.z += z * K(t) / 1.0
    bpy.context.view_layer.update()
    fd_ = faint_deg(t)
    if abs(fd_) > 0.01:
        c_ = (bonep('Belly.002_08') + bonep('Back.001_02')) / 2; c_.z = 0.0
        root.matrix_world = Matrix.Translation(c_) @ Matrix.Rotation(math.radians(fd_), 4, 'X') @ Matrix.Translation(-c_) @ root.matrix_world
        bpy.context.view_layer.update(); camel2.ground(root, meshes)

# ------------------------------------------------------------------ props and fx (all made once, switched by time windows)
WIN = []        # (objs, t0, t1)
GROWS = []      # (objs, t0, dur, base_scales, kind)
def fxw(objs, t0, t1, grow=None, kind='scale'):
    objs = [o for o in objs if o is not None]
    fx_col(objs, col); WIN.append((objs, t0, t1))
    if grow: GROWS.append((objs, grow[0], grow[1], [o.scale.copy() for o in objs], kind))
    return objs
def solidw(objs, t0, t1, grow=None):
    """inked props (in the hero collection, Line Art draws them)"""
    objs = [o for o in objs if o is not None]
    for o in objs:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        col.objects.link(o)
    WIN.append((objs, t0, t1))
    if grow: GROWS.append((objs, grow[0], grow[1], [o.scale.copy() for o in objs], 'scale'))
    return objs
def new_since(before): return [o for o in bpy.data.objects if o not in before]

set_state(F(3.0))
foot_side = min(camel2.FEET[:2], key=lambda n: bonep(n, True).y)         # front foot on the camera (-y) side
knee_side = 'FrontLeg.002_R_011' if foot_side.endswith('R_07') else 'FrontLeg.002_L_06'
eye_side = min(('Eye_L_051', 'Eye_R_046'), key=lambda n: bonep(n).y)
print('SIDE', foot_side, knee_side, eye_side)
foot_far = [n for n in camel2.FEET[:2] if n != foot_side][0]
knee_far = 'FrontLeg.002_L_06' if knee_side.endswith('R_011') else 'FrontLeg.002_R_011'
eye_far = 'Eye_R_046' if eye_side == 'Eye_L_051' else 'Eye_L_051'
# the walk at the end: forward speed from the planted foot in the clip (no foot sliding)
def foot_speed():
    ys = []; f0 = F(T_WALK + 0.6) + 1
    for f in range(f0, f0 + int(40 * walk.scale)):
        set_state(f); p = bonep(foot_side); ys.append((p.z, p.x))
    zmin = min(z for z, x in ys); st = [i for i, (z, x) in enumerate(ys) if z < zmin + 0.008]
    d = [ys[i][1] - ys[i + 1][1] for i in st if i + 1 < len(ys) and i + 1 in st]
    return sum(d) / max(1, len(d))
V_WALK[0] = abs(foot_speed()); print('WALK v', V_WALK[0]); print('PATHX', round(root_x(0.0), 2), round(root_x(121.9), 2))

# 1 m stick (S07)
W_ = toon('stick_w', '#fbf6ea'); Rd = toon('stick_r', '#d83a2e'); stick = []
for i in range(10):
    s = prim('cube', 'stick', (-0.5 + 0.1 * i + 0.05, -0.32, 0.015), (0.05, 0.02, 0.012), Rd if i % 2 else W_); outline(s, 0.003); stick.append(s)
solidw(stick, 7.6, 9.0)
# landing puff (S01): bursts ON the touch-down ("dropped")
PM = desert._soft('puffdust', '#e8cc98', 0.55)
fxw([prim('uv_sphere', 'puff', (math.cos(a) * 0.42, math.sin(a) * 0.3, 0.05), (0.16, 0.13, 0.07), PM, segments=16, ring_count=8) for a in [i * 0.75 for i in range(9)]], T_LAND - 0.02, T_LAND + 0.9, grow=(T_LAND - 0.02, 0.22))
# v4 HEAT (aadi: "the heat animation. I want some good quality"): no more thin orange lines. Real heat = (1) the sand itself glowing hot under
# the camel (soft radial emissive decal that breathes), (2) refraction shimmer of the air (drawn in post as a moving displacement field over the
# hot zones, anchored to these points; see HAZE + post_anim4.py), (3) warm bloom on the hottest beats.
GLOWS = []      # (obj, value node, t0, t1, peak)
def glow_disc(c, r, hexcol, t0, t1, peak=1.0, name='hotsand'):
    import bmesh as _bm
    me = bpy.data.meshes.new(name); bm = _bm.new(); _bm.ops.create_circle(bm, cap_ends=True, radius=1.0, segments=48); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = Vector((c[0], c[1], 0.008)); o.scale = (r, r * 0.8, 1)
    m = bpy.data.materials.new(name); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
    for nn in list(N_): N_.remove(nn)
    out = N_.new('ShaderNodeOutputMaterial'); mix = N_.new('ShaderNodeMixShader'); tr = N_.new('ShaderNodeBsdfTransparent'); em = N_.new('ShaderNodeEmission')
    col_ = tuple(int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)); em.inputs[0].default_value = col_ + (1,); em.inputs[1].default_value = 2.2
    tc = N_.new('ShaderNodeTexCoord'); ln = N_.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L_.new(tc.outputs['Object'], ln.inputs[0])
    mr = N_.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1.0; mr.inputs['From Max'].default_value = 0.0; L_.new(ln.outputs['Value'], mr.inputs['Value'])
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.8; L_.new(mr.outputs['Result'], pw.inputs[0])
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; L_.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N_.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; L_.new(pw.outputs[0], mx.inputs[0]); L_.new(nz.outputs['Fac'], mx.inputs[1])
    val = N_.new('ShaderNodeValue'); val.outputs[0].default_value = 0.0
    m2 = N_.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L_.new(mx.outputs[0], m2.inputs[0]); L_.new(val.outputs[0], m2.inputs[1])
    L_.new(m2.outputs[0], mix.inputs[0]); L_.new(tr.outputs[0], mix.inputs[1]); L_.new(em.outputs[0], mix.inputs[2]); L_.new(mix.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    me.materials.append(m); fx_col([o], col); GLOWS.append((o, val, t0, t1, peak, nz)); return o
set_state(F(13.0)); FP = [bonep(n, True) for n in camel2.FEET]
for p in FP: p.z = 0.0
FPC = sum(FP, Vector()) / 4
glow_disc(FPC, 0.95, '#ff3a10', 13.6, 16.4, 1.35)
fxw(fx.sand_mounds(FP, r=0.05), 12.6, 16.5, grow=(12.6, 0.5))
# sand-shoe pop: sand kicks at each foot (S13)
def puffs(c, t, size=0.22, n=5):
    M = desert._soft('puffkick', '#e8cc98', 0.45); out = []
    for k in range(n):
        a = math.pi * (0.6 + 0.8 * k / max(1, n - 1)); d = Vector((math.cos(a), math.sin(a) * 1.2, 0.05))
        o = prim('uv_sphere', 'puff', Vector(c), (1, 1, 1), M, segments=12, ring_count=8); f = F(t)
        for fr, dist, s in ((f - 1, 0.3, 0.001), (f, 0.5, 0.5), (f + round(4 * FR), 0.9, 1.0), (f + round(9 * FR), 1.15, 0.001)):
            o.location = Vector(c) + d * size * dist; o.scale = (size * 0.16 * s,) * 2 + (size * 0.07 * s,)
            o.keyframe_insert('location', frame=fr); o.keyframe_insert('scale', frame=fr)
        out.append(o)
    return out
set_state(F(3.0)); bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get(); _be = meshes[0].evaluated_get(_dg)
_ft = bonep(foot_side, True); _sv = [_be.matrix_world @ v.co for v in _be.data.vertices]
_sole = [v for v in _sv if v.z < 0.025 and (Vector((v.x, v.y)) - Vector((_ft.x, _ft.y))).length < 0.09]
SC = sum(_sole, Vector()) / max(1, len(_sole)); SX = max(v.x for v in _sole) - min(v.x for v in _sole); SY = max(v.y for v in _sole) - min(v.y for v in _sole)
print('SOLE', len(_sole), tuple(round(c, 3) for c in SC), round(SX, 3), round(SY, 3))
_TOE = toon('toe4', '#3b2418'); _PAD = toon('pad2', '#5b3a28'); _TOE2 = toon('toe2', '#2e1c12')
def _sdisc(name, c, rx, ry, m):
    o = camel2._disc(name, 1.0, rx, ry, m, col); o.location = Vector((c.x, c.y, -0.003)); outline(o, 0.002); return o
toes4 = [_sdisc('toe4', SC + Vector((SX * (0.22 - 0.1 * abs(j - 1.5)), SY * (-0.33 + 0.22 * j), 0)), SX * 0.12, SY * 0.09, _TOE) for j in range(4)]
pad2 = [_sdisc('pad2', SC + Vector((-SX * 0.06, 0, 0)), SX * 0.5, SY * 0.48, _PAD)]
toes2 = [_sdisc('toe2', SC + Vector((SX * 0.3, SY * sg * 0.2, 0)), SX * 0.18, SY * 0.17, _TOE2) for sg in (-1, 1)]
bpy.context.view_layer.update()
for o in toes4 + pad2 + toes2: camel2._bone_parent(o, arm, foot_side)
solidw(toes4, 0.0, T_SHOE + 0.12, grow=None); solidw(pad2 + toes2, T_SHOE, 20.6, grow=(T_SHOE, 0.45))
set_state(F(T_SHOE))
for n in camel2.FEET:
    p = bonep(n, True); fxw(puffs((p.x, p.y, 0.02), T_SHOE), T_SHOE - 0.1, T_SHOE + 0.5)
glow_disc(Vector((0.05, 0, 0)), 1.6, '#ff7424', 20.6, 26.4, 1.0, 'hotsand2')          # "the air right above the sand is the hottest"
# night: moon + stars; knee + chest pads grow (S24-S27)
night_objs = []
b4 = set(bpy.data.objects)
sky.build('moon', loc=sky.skypos(-20, 24), size=1.8)
_srnd = random.Random(31); _STM = toon('star5', '#fffbe6', emit=True)            # v5 premium night: stars all round the dome (the 360 camera sees every side), a few big ones
for _k in range(260):
    _az, _el = _srnd.uniform(0, 360), 8 + 70 * _srnd.random() ** 1.4; _r = 0.09 + 0.22 * _srnd.random() ** 3
    prim('ico_sphere', 'star', sky.skypos(_az, _el), (_r,) * 3, _STM, subdivisions=1)
moonlight = bpy.data.lights.new('moonrim', 'SUN'); moonlight.color = (0.55, 0.7, 1.0); moonlight.angle = math.radians(1.5); moonlight.energy = 0.0
MOONRIM = bpy.data.objects.new('moonrim', moonlight); sc.collection.objects.link(MOONRIM); MOONRIM.rotation_euler = (math.radians(62), 0, math.radians(150))
night_objs = new_since(b4)
set_state(F(34.5))
PADS = []
for bn in (knee_side, 'FrontLeg.002_L_06' if knee_side.endswith('R_011') else 'FrontLeg.002_R_011'):
    p = blob('kneepad', bonep(bn), (0.055, 0.06, 0.035), '#8a6a52', col); camel2._bone_parent(p, arm, bn); PADS.append(p)
bp = bonep('Belly.002_08'); p = blob('chestpad', Vector((bp.x + 0.18, bp.y, bp.z - 0.06)), (0.07, 0.06, 0.03), '#8a6a52', col); camel2._bone_parent(p, arm, 'Belly.002_08'); PADS.append(p)
PAD_SC = [p.scale.copy() for p in PADS]
glow_disc(Vector((0.1, 0, 0)), 1.7, '#ff5a1a', 30.4, 33.5, 0.85, 'hotsand3')         # "that same hot sand" at night: glowing under the lying camel
# day: sweat beads on BOTH flanks (the 360 camera sees either side)
set_state(F(41.8)); bl = bonep('Belly.002_08'); SW = toon('sweat', '#7fd0ff', emit=True); sweat = []
for sy in (-1, 1):
    for k in range(9):
        o = prim('uv_sphere', 'sweat', (bl.x - 0.25 + 0.06 * k, bl.y + sy * 0.13 * K(41.8), bl.z + 0.02 + 0.03 * (k % 3)), (0.012, 0.012, 0.016), SW, segments=10, ring_count=6)
        sweat.append(o)
fxw(sweat, 41.3, 42.6, grow=(41.3, 0.4))
# wool coat that keeps the hump shape key (mask modifier instead of deleting faces)
def make_wool(hexcol='#b4613d', depth=0.05):
    """v6 (aadi: "make sure all the body parts of it have wool... dark peach, to differentiate from the sand"): the fleece covers the
    WHOLE body: neck, head (not the face), legs down to the pasterns, tail; dark peach so it never blends into the sand."""
    body = meshes[0]; w = body.copy(); w.data = body.data.copy(); w.name = 'woolcoat'; col.objects.link(w)
    WM_ = bpy.data.materials.new('fleece6'); WM_.use_nodes = True   # v6 fix: a Principled base so toon2.toonify KEEPS the hex (a lib3 toon has none and fell back to sand-yellow 0.7,0.5,0.3)
    _h = hexcol.lstrip('#'); _c = [int(_h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; _c = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in _c]
    next(n for n in WM_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*_c, 1.0)
    for i_ in range(len(w.data.materials)): w.data.materials[i_] = WM_
    bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); be_ = body.evaluated_get(dg_)
    P_ = [be_.matrix_world @ v.co for v in be_.data.vertices]
    e_ = (bonep('Eye_L_051') + bonep('Eye_R_046')) / 2; tip_ = muzzle((root, arm, meshes), (1, 0, 0)); ax_ = (tip_ - e_).normalized()
    zf_ = max(bonep(n, True).z for n in camel2.FEET) + 0.05 * K(41.8)          # bare hooves/pads below the pasterns
    keep = w.vertex_groups.new(name='keep'); vg = w.vertex_groups.new(name='shag')
    bb = (bonep('Belly.002_08') + bonep('Back.001_02')) / 2
    for v, p_ in zip(w.data.vertices, P_):
        face = (p_ - e_).dot(ax_) > -0.035 * K(41.8) and (p_ - e_).length < 2.0 * (tip_ - e_).length   # eyes, muzzle, lips stay skin (the face acts)
        if face or p_.z < zf_: continue
        keep.add([v.index], 1.0, 'REPLACE')
        trunk = min(1.0, max(0.0, 1.0 - ((p_ - bb).length - 0.25 * K(41.8)) / (0.35 * K(41.8))))   # shaggier on the trunk, short on legs/neck
        vg.add([v.index], 0.35 + 0.65 * trunk, 'REPLACE')
    mk = w.modifiers.new('mask', 'MASK'); mk.vertex_group = 'keep'
    tex = bpy.data.textures.new('woolnoise', 'CLOUDS'); tex.noise_scale = 0.035; tex.noise_depth = 2
    d = w.modifiers.new('lumps', 'DISPLACE'); d.texture = tex; d.strength = depth; d.mid_level = 0.15; d.texture_coords = 'LOCAL'; d.vertex_group = 'shag'
    lf_ = w.modifiers.new('lift', 'DISPLACE'); lf_.strength = 0.012; lf_.mid_level = 0.0      # sits clear of the skin: no flicker at the fleece edge
    return w
WOOL_HEX = '#7d6359'; _h6 = WOOL_HEX.lstrip('#'); WOOL_LIN = tuple([(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in [int(_h6[i:i + 2], 16) / 255 for i in (0, 2, 4)]] + [1.0])
WOOL[0] = make_wool(WOOL_HEX, depth=0.06); WOOL_DEPTH = 0.06
# breath puff with water (S39)
set_state(F(56.5))
def nose_pt():
    return muzzle((root, arm, meshes), (1, 0, 0))
nz = nose_pt(); breath = fxw(fx.breath_fog(nz, 0.0), 56.3, 58.0, grow=(56.3, 0.5))
# see-through nose: tunnels + drops (S40-S43); glass faces swapped in only for those shots
GL = fx._glass_mat(); body = meshes[0]; body.data.materials.append(GL); GI = len(body.data.materials) - 1
ORIG_MI = [0] * len(body.data.polygons); body.data.polygons.foreach_get('material_index', ORIG_MI)
def glass_set(test, cam_side):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg); mw = be.matrix_world
    return [pl.index for pl in be.data.polygons if test(mw @ pl.center) and ((mw @ pl.center) - cam_side[0]).dot(cam_side[1]) > 0]
set_state(F(59.5))
eye = (bonep('Eye_L_051') + bonep('Eye_R_046')) / 2; tip = nose_pt(); ax = tip - eye; NL = ax.length; ax.normalize()
GLASS_NOSE = glass_set(lambda c: (c - eye).dot(ax) > 0.3 * NL, (eye, Vector((0, -1, 0))))
TM = []
for kk, dz in enumerate((-0.02, -0.045, -0.07)):
    pts = []
    for j in range(30):
        u = j / 29; base = eye + ax * (0.35 + 0.55 * u) * NL; a_ = u * 7 * math.pi + kk * 2.1
        pts.append(base + Vector((0.0, -0.02 + 0.012 * math.cos(a_), 0.01 + dz * 0.6 + 0.016 * math.sin(a_))))
    TM.append(tube('noseturb', pts, 0.008, '#f2b6b0', col))
DROPS = [blob('drop', eye + ax * (0.5 + 0.07 * kk) * NL + Vector((0, -0.03, -0.01 - 0.015 * (kk % 3))), (0.01, 0.01, 0.013), '#4fb2ff', col) for kk in range(6)]
def recenter(o):                                   # grow from the tube's own middle, not from the world origin
    c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    o.data.transform(Matrix.Translation(-c)); o.matrix_world = o.matrix_world @ Matrix.Translation(c)
for o in TM: recenter(o)
bpy.context.view_layer.update()
for o in TM + DROPS: camel2._bone_parent(o, arm, 'Head_018')
solidw(TM, 58.0, 63.06, grow=(58.54, 1.0)); solidw(DROPS, -2.0, -1.0)
NOSE_AX = (eye.copy(), ax.copy(), NL)
bpy.context.view_layer.update(); _dgh = bpy.context.evaluated_depsgraph_get(); _beh = body.evaluated_get(_dgh)
HEAD_IDX = [i for i, v in enumerate(_beh.data.vertices) if ((_beh.matrix_world @ v.co) - eye).dot(ax) > -0.02 and ((_beh.matrix_world @ v.co) - eye).length < 1.5 * NL]
print('HEAD_IDX', len(HEAD_IDX))
# v4 SANDSTORM (aadi: "The sandstorm animation too. Make it like a real world animation"): a VOLUMETRIC dust wall (EEVEE volume, animated 4D
# noise, dense rolling front, thinner dust once it has swallowed the camel) rolls in from the front (+x) on "sandstorm hits", then
# sand sheets race along the ground, grit streaks fly past in the wind (-x), and streams of grains blast INTO the nose and eyes
# (they bounce off once the nostrils shut and the lashes grow). Post adds the dust grade and fine flying grit (post_anim4.py, meta 'storm').
sc.eevee.volumetric_end = 140.0; sc.eevee.volumetric_samples = 64
try: sc.eevee.use_volumetric_shadows = True
except Exception: pass
T_STORM0, T_STORM1 = 63.7, 75.08
def _vol_mat():
    m = bpy.data.materials.new('stormvol'); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
    for nn in list(N_): N_.remove(nn)
    out = N_.new('ShaderNodeOutputMaterial'); pv = N_.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (0.95, 0.66, 0.38, 1); pv.inputs['Anisotropy'].default_value = 0.35
    pv.inputs['Emission Color'].default_value = (0.95, 0.62, 0.33, 1); pv.inputs['Emission Strength'].default_value = 0.0
    tc = N_.new('ShaderNodeTexCoord'); mp = N_.new('ShaderNodeMapping'); L_.new(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (9.0, 7.0, 3.5)
    nz = N_.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Roughness'].default_value = 0.62; L_.new(mp.outputs[0], nz.inputs['Vector'])
    cr = N_.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.38; cr.inputs['From Max'].default_value = 0.72; L_.new(nz.outputs['Fac'], cr.inputs['Value'])
    sp = N_.new('ShaderNodeSeparateXYZ'); L_.new(tc.outputs['Object'], sp.inputs[0])
    fr = N_.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = -1.0; fr.inputs['From Max'].default_value = -0.78
    fr.inputs['To Min'].default_value = 1.0; fr.inputs['To Max'].default_value = 0.16; L_.new(sp.outputs['X'], fr.inputs['Value'])          # dense rolling front face
    hz = N_.new('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = -1.0; hz.inputs['From Max'].default_value = 1.0
    hz.inputs['To Min'].default_value = 1.0; hz.inputs['To Max'].default_value = 0.25; L_.new(sp.outputs['Z'], hz.inputs['Value'])          # denser at the base
    m1 = N_.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L_.new(cr.outputs['Result'], m1.inputs[0]); L_.new(fr.outputs['Result'], m1.inputs[1])
    m2 = N_.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L_.new(m1.outputs[0], m2.inputs[0]); L_.new(hz.outputs['Result'], m2.inputs[1])
    dv = N_.new('ShaderNodeValue'); dv.outputs[0].default_value = 0.0
    m3 = N_.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; L_.new(m2.outputs[0], m3.inputs[0]); L_.new(dv.outputs[0], m3.inputs[1])
    L_.new(m3.outputs[0], pv.inputs['Density']); L_.new(pv.outputs[0], out.inputs['Volume'])
    return m, dv, nz, mp
VM, VDENS, VNZ, VMAP = _vol_mat()
VOL = prim('cube', 'stormvol', (0, 0, 11.0), (40.0, 30.0, 12.0), VM); VOL['no_ink'] = True
try: VOL.lineart.usage = 'EXCLUDE'
except Exception: pass
def storm_front(t):
    if t < 65.5: return 34.0 - 33.0 * sm((t - T_STORM0) / (65.5 - T_STORM0))
    return 1.0 - 18.0 * (t - 65.5) / (T_STORM1 - 65.5)
# dynamic particle meshes: grit streaks, ground sand sheets, nose/eye streams
_pr = random.Random(77)
def _dyn_mesh(name, n, mat, uv=False):
    import bmesh as _bm
    me = bpy.data.meshes.new(name); bm = _bm.new()
    for k in range(n): bm.faces.new([bm.verts.new((0, 0, 0)) for _ in range(4)])
    bm.to_mesh(me); bm.free()
    if uv:
        uvl = me.uv_layers.new(name='UVMap')
        for k in range(n):
            for j, (u_, v_) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uvl.data[4 * k + j].uv = (u_, v_)
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(mat); o['no_ink'] = True
    try: o.lineart.usage = 'EXCLUDE'
    except Exception: pass
    return o
def _alpha_mat(name, hexcol, alpha, streak=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
    for nn in list(N_): N_.remove(nn)
    out = N_.new('ShaderNodeOutputMaterial'); mix = N_.new('ShaderNodeMixShader'); tr = N_.new('ShaderNodeBsdfTransparent'); em = N_.new('ShaderNodeEmission')
    em.inputs[0].default_value = tuple(int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,); em.inputs[1].default_value = 1.0
    a = N_.new('ShaderNodeValue'); a.outputs[0].default_value = alpha
    if streak:                    # soft ends along the streak, soft edges across it
        tc = N_.new('ShaderNodeTexCoord'); sp = N_.new('ShaderNodeSeparateXYZ'); L_.new(tc.outputs['UV'], sp.inputs[0])
        s1 = N_.new('ShaderNodeMath'); s1.operation = 'MULTIPLY'; s1.inputs[1].default_value = math.pi; L_.new(sp.outputs['X'], s1.inputs[0])
        s2 = N_.new('ShaderNodeMath'); s2.operation = 'SINE'; L_.new(s1.outputs[0], s2.inputs[0])
        s3 = N_.new('ShaderNodeMath'); s3.operation = 'MULTIPLY'; s3.inputs[1].default_value = math.pi; L_.new(sp.outputs['Y'], s3.inputs[0])
        s4 = N_.new('ShaderNodeMath'); s4.operation = 'SINE'; L_.new(s3.outputs[0], s4.inputs[0])
        s5 = N_.new('ShaderNodeMath'); s5.operation = 'MULTIPLY'; L_.new(s2.outputs[0], s5.inputs[0]); L_.new(s4.outputs[0], s5.inputs[1])
        s6 = N_.new('ShaderNodeMath'); s6.operation = 'MULTIPLY'; L_.new(s5.outputs[0], s6.inputs[0]); L_.new(a.outputs[0], s6.inputs[1]); fac = s6.outputs[0]
    else: fac = a.outputs[0]
    L_.new(fac, mix.inputs[0]); L_.new(tr.outputs[0], mix.inputs[1]); L_.new(em.outputs[0], mix.inputs[2]); L_.new(mix.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    m.use_backface_culling = False; return m
NG, NR, NS = 900, 260, 420
GRIT = _dyn_mesh('stormgrit', NG, _alpha_mat('gritm', '#e8bd84', 0.9, streak=True), uv=True)
SHEET = _dyn_mesh('sandsheet', NR, _alpha_mat('sheetm', '#e2b57e', 0.22, streak=True), uv=True)
STREAM = _dyn_mesh('sandstreams', NS, _alpha_mat('streamm', '#f0c890', 0.95, streak=True), uv=True)
GRIT_P = [(_pr.uniform(0, 1), _pr.uniform(-4.5, 4.5), _pr.uniform(0.0, 2.6) ** 1.6 / 2.6 ** 0.6, _pr.uniform(7, 13), _pr.uniform(0.05, 0.16), _pr.uniform(0.004, 0.009), _pr.random()) for k in range(NG)]
SHEET_P = [(_pr.uniform(0, 1), _pr.uniform(-4.0, 4.0), _pr.uniform(0.0, 0.32), _pr.uniform(4, 7), _pr.uniform(0.5, 1.6), _pr.uniform(0.05, 0.16), _pr.random()) for k in range(NR)]
STREAM_P = [(_pr.random(), k % 3, Vector((_pr.uniform(-0.25, 0.25), _pr.uniform(-0.25, 0.25), _pr.uniform(-0.2, 0.2))), _pr.uniform(0.02, 0.05), _pr.random()) for k in range(NS)]
def storm_amount(t): return min(sm((t - 64.3) / 1.2), 1.0 - sm((t - 74.45) / 0.6))
def _quad(a, b, side):
    return (a + side, a - side, b - side, b + side)
def storm_update(t, camloc):
    on = T_STORM0 <= t < T_STORM1
    for o in (VOL, GRIT, SHEET, STREAM): HR(o, not on)
    if not on:                         # hidden is not enough for EEVEE volumes: park it far below the world with no density
        VOL.location = Vector((0.0, 0.0, -5000.0)); VDENS.outputs[0].default_value = 0.0; return
    k = K(t); amt = storm_amount(t)
    fx_ = storm_front(t); VOL.location = Vector((fx_ + 40.0, 0.0, 11.0)); VDENS.outputs[0].default_value = 0.55 * (1.0 - sm((t - 74.4) / 0.65))
    VNZ.inputs['W'].default_value = t * 0.22; VMAP.inputs['Location'].default_value = (t * 0.06, 0.0, -t * 0.02)     # boils and rolls while it moves
    C = Vector((root_x(t) + 0.2 * k, 0.0, 0.0)); co = []
    def cam_safe(p): return (p - camloc).length > 0.32 * k
    for (ph, y, z, v, L, w, th) in GRIT_P:
        x = 6.0 - ((ph * 12.0 + v * (t - T_STORM0)) % 12.0); p = C + Vector((x * k, y * k, z * k))
        if th > amt or not cam_safe(p): co += [0.0] * 12; continue
        d = Vector((-1.0, 0.04, -0.03)); b = p - d * L * k; vc = camloc - p
        side = d.cross(vc).normalized() * w * k
        for q in _quad(p, b, side): co += [q.x, q.y, q.z]
    GRIT.data.vertices.foreach_set('co', co); GRIT.data.update(); co = []
    for (ph, y, z, v, L, w, th) in SHEET_P:
        x = 6.0 - ((ph * 12.0 + v * (t - T_STORM0)) % 12.0); p = C + Vector((x * k, y * k, (0.01 + z) * k))
        if th > amt or (p - camloc).length < 1.1 * k: co += [0.0] * 12; continue
        b = p + Vector((L * k, 0, 0)); side = Vector((0, w * k, 0.004))
        for q in _quad(p, b, side): co += [q.x, q.y, q.z]
    SHEET.data.vertices.foreach_set('co', co); SHEET.data.update(); co = []
    tg = [bonep('UpperNose.001_L_029').lerp(bonep('UpperNose.001_R_039'), 0.5), bonep('Eye_L_051'), bonep('Eye_R_046')]
    win_ = [(65.5, 70.3), (67.3, 75.0), (67.3, 75.0)]; shut = [69.3, 71.3, 71.3]
    for (ph, g, jit, L, th) in STREAM_P:
        a0, a1 = win_[g]
        if not (a0 <= t < a1) or th > min(1.0, (t - a0) / 0.5) * (1 - sm((t - (a1 - 0.5)) / 0.5)): co += [0.0] * 12; continue
        u = (ph + (t - a0) * 2.4) % 1.0; tgt = tg[g]; up = Vector((1.0, 0.15 * (1 if tgt.y > 0 else -1) if g else 0.0, 0.12)).normalized()
        if t < shut[g] or u < 0.8: p = tgt + (up * (0.9 * (1 - u) * k + 0.01)) + jit * (1 - u) * k * 0.6; d = -up
        else:                                                     # shut nostrils / lashes: grains bounce off and fly away
            uu = (u - 0.8) / 0.2; dfl = Vector((0.6, 0.9 * (1 if tgt.y >= 0 else -1), 0.7)).normalized(); p = tgt + up * 0.02 * k + dfl * uu * 0.35 * k; d = dfl
        b = p - d * L * k; vc = camloc - p; side = d.cross(vc).normalized() * 0.0065 * k
        if not cam_safe(p): co += [0.0] * 12; continue
        for q in _quad(p, b, side): co += [q.x, q.y, q.z]
    STREAM.data.vertices.foreach_set('co', co); STREAM.data.update()
storm = []
lid3s = []
for en in (eye_side, eye_far):
    e = bonep(en); sgn = 1 if e.y > 0 else -1
    l3 = camel2._disc('lid3', 0.026, 1.0, 1.0, desert._soft('lid3m', '#dff4ff', 0.45), col)
    l3.matrix_world = Matrix.Translation(e + Vector((0, sgn * 0.006, 0))) @ Vector((0, sgn, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    camel2._bone_parent(l3, arm, 'Head_018'); fx_col([l3], col); WIN.append(([l3], 72.6, 73.9)); GROWS.append(([l3], 72.68, 0.5, [l3.scale.copy()], 'scale')); lid3s.append(l3)
LIDS = [o for o in EYES if o.name.startswith('hero_lid')]; LID_SC = [o.scale.copy() for o in LIDS]
set_state(F(66.0)); _hc = bonep('Head_018'); NOSTR = []
_NM = toon('nostril', '#24140d')
for bn_ in ('UpperNose.001_L_029', 'UpperNose.001_R_039'):
    q_ = bonep(bn_); nrm = (q_ - _hc); nrm.z = 0; nrm.x *= 0.3; nrm = (nrm.normalized() + Vector((0.6, 0, 0.35))).normalized()
    o = camel2._disc('nostril', 1.0, 0.016, 0.006, _NM, col); outline(o, 0.0015)
    o.matrix_world = Matrix.Translation(q_ + nrm * 0.004) @ nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    camel2._bone_parent(o, arm, 'Head_018'); NOSTR.append((o, o.scale.copy()))
def nostril_open(t):     # 1 normal, 1.6 flared wide, 0.15 slit
    if t < 63.8: return 1.0
    if t < 68.6: return 1.0 + 0.6 * rp(t, 63.9, 0.5)
    if t < 75.6: return 1.6 - 1.45 * rp(t, 68.6, 0.45)
    return 0.15 + 0.85 * rp(t, 75.6, 0.8)
# dead plants crumbling (S51-S52)
b4 = set(bpy.data.objects); desert.dry_shrubs(n=10, seed=21, dead=True, ring=(1.4, 4.5)); dead = new_since(b4)
WIN.append((dead, 75.08, 78.2)); GROWS.append((dead, 75.3, 1.2, [o.scale.copy() for o in dead], 'crumble'))
# hump x-ray: water myth then fat (S54-S56)
set_state(F(80.5))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg)
vs = [be.matrix_world @ v.co for v in be.data.vertices]; zmax = max(v.z for v in vs); bk_ = bonep('Back.001_02'); vs = [v for v in vs if abs(v.x - bk_.x) < 0.6]; zmax = max(v.z for v in vs); top = [v for v in vs if v.z > zmax - 0.08]; PK = sum(top, Vector()) / len(top)
GLASS_HUMP = glass_set(lambda c: c.z > PK.z - 0.42 and abs(c.x - PK.x) < 0.55, (PK - Vector((0, 0.02, 0)), Vector((0, -1, 0))))
water = [blob('humpwater', PK + Vector((dx, -0.02, dz)), (0.16, 0.1, 0.1), '#4fb2ff', col) for dx, dz in ((-0.12, -0.24), (0.1, -0.2), (0.0, -0.32))]
fat = [blob('humpfat', PK + Vector((0.0, 0, -0.24)), (0.34, 0.13, 0.15), '#f5cf6a', col), blob('humpfat', PK + Vector((0.04, 0, -0.14)), (0.22, 0.1, 0.09), '#f8dc85', col),
       blob('humpfat', PK + Vector((-0.1, 0, -0.32)), (0.26, 0.12, 0.08), '#efc357', col)]
for o in water + fat: camel2._bone_parent(o, arm, 'Back.001_02')
solidw(water, 79.6, 81.4, grow=(79.6, 0.4)); solidw(fat, 82.0, 84.0, grow=(82.06, 0.9))
# thorny tree ahead + the branch it bites (S58-S64); inside-mouth set far away
set_state(F(88.6)); mz = nose_pt()
TREE = Vector((mz.x + 1.55, mz.y + 0.95, 0.0)); TREE.z = desert.G(TREE.x, TREE.y)
b4 = set(bpy.data.objects); desert.acacia((TREE.x, TREE.y, TREE.z), h=4.2, R_=3.0, seed=7); tree2 = new_since(b4)   # v5 note 14/15: the tree the camel walks up to
bl0 = mz + Vector((0.085 * K(88.6), 0.02, 0.0)); BL = 0.9      # v6: the branch starts just AHEAD of the lips (v5 ran it through the face)
b4 = set(bpy.data.objects); desert.thorn_branch(bl0, length=BL, seed=8); branch = new_since(b4)
_be = bl0 + Vector((BL, 0.03 * math.sin(5), 0.06 * math.sin(3))); _tk = Vector((TREE.x - 0.05, TREE.y - 0.05, TREE.z + mz.z + 0.75))
branch.append(tube('limb5', [_tk, _tk.lerp(_be, 0.35) + Vector((0, 0, 0.12)), _tk.lerp(_be, 0.7) + Vector((0, 0, 0.06)), _be], 0.026, '#6b4a33', col))
THORN_PTS = [bl0 + Vector((0.04, 0.0, 0.01)), bl0 + Vector((0.09, 0.01, 0.03))]
WIN.append((tree2 + branch, 75.1, 92.3))
mouth = fx.mouth_cones((-60.0, 0.0, 40.0)); solidw(mouth, -2.0, -1.0)     # v6: the far mouth set is retired (x-ray of the real head instead)
exec(open('D:/renders/camel/repo/renders/camel/v4/xray6.py').read())
TWIG = [o for o in mouth if o.name.startswith(('mtwig', 'mthorn'))]; TWIG_LOC = [o.location.copy() for o in TWIG]
# vein set far away (S67-S70, S74-S75)
vein = fx.vein((60.0, 0.0, 40.0)); solidw(vein, 100.3, 116.9)
OVALS = [o for o in vein if o.name.startswith('rbc_oval')]; OV_LOC = [o.location.copy() for o in OVALS]; OV_SC = [o.scale.copy() for o in OVALS]
ROUNDS = [o for o in vein if o.name.startswith('rbc_round')]
BURST = min(ROUNDS, key=lambda o: abs(o.location.x - 58.0)); BURST_SC = BURST.scale.copy()
# a small waterhole right in front of it: dry (S65) and full (S72-S73)
def head_low():
    bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); be_ = body.evaluated_get(dg_); M_ = be_.matrix_world; vv = be_.data.vertices
    return min((M_ @ vv[i].co for i in HEAD_IDX), key=lambda q: q.z)
for _dk in range(40, 200, 4):
    DRINK_K[0] = float(_dk); set_state(F(111.0)); md = head_low(); _fx6 = max(bonep(n, True).x for n in camel2.FEET[:2])
    print('DRINKTRY', _dk, tuple(round(c, 3) for c in md), 'hooves', round(_fx6, 3))
    if md.z < 0.05: break
_fx6 = max(bonep(n, True).x for n in camel2.FEET[:2])
print('DRINK_K', DRINK_K[0], 'muzzle', tuple(round(c, 3) for c in md), 'front hooves x', round(_fx6, 3))
HRX = 0.62 * K(111.0); WC = Vector((max(md.x + HRX - 0.045 * K(111.0), _fx6 + HRX + 0.02 * K(111.0)), md.y, 0.0))   # v6.5: lips just INSIDE the near edge (v6 rippled on the sand), hooves still on the bank
MD5 = md.copy(); MD5 = md.copy()   # v6: lips at the NEAR edge, hooves on the bank
b4 = set(bpy.data.objects); desert.waterhole((WC.x, WC.y, 0.0), rx=HRX, ry=0.5 * K(111.0)); hole = new_since(b4)
_reeds = [o for o in hole if o.name.startswith('reed')]; hole = [o for o in hole if not o.name.startswith('reed')]   # v6: no reeds (a dry hole has none; v5's stood in front of the lens)
for o in _reeds: bpy.data.objects.remove(o, do_unlink=True)
for o in hole:
    if o.name.startswith('water'): o.location.z += 0.035 * K(111.0)   # v6.5: the water sits a touch ABOVE the sand so its whole surface shows (the sand covered its near edge and the lips seemed to drink from sand)
print('WATERPOOL', tuple(round(c, 3) for c in WC), 'rx', round(HRX, 3), 'muzzle x', round(md.x, 3), 'hooves x', round(_fx6, 3))
# v6 "no water" cue (aadi: "There is no good visual cue for no water"): the hole is a dry, CRACKED mud bed (polygon cracks, curled
# plates), the camel walks up, lowers its head to sniff it and finds nothing; a red "WATER" strike-through floats over it.
_cr = random.Random(17); _CRM = toon('crack6', '#5a3a22'); _PLM = toon('mudplate6', '#c08a58'); CRACKS = []
_ra, _rb = HRX * 1.15, 0.5 * K(111.0) * 1.15
def _rimz(x, y):
    u = ((x - WC.x) / (_ra * 1.0)) ** 2 + ((y - WC.y) / (_rb * 1.0)) ** 2
    return -0.05 + 0.08 * math.sqrt(max(0.0, 1 - u)) + 0.003
_seeds = [Vector((WC.x + _ra * 0.85 * r_ * math.cos(a_), WC.y + _rb * 0.85 * r_ * math.sin(a_), 0)) for r_, a_ in ((math.sqrt(_cr.random()), _cr.uniform(0, 2 * math.pi)) for _ in range(26))]
for i_, p_ in enumerate(_seeds):                       # each crack joins a seed to its two nearest neighbours (a mud-tile web)
    for q_ in sorted(_seeds, key=lambda q: (q - p_).length)[1:3]:
        if id(q_) < id(p_): continue
        pts_ = []
        for j_ in range(5):
            w_ = p_.lerp(q_, j_ / 4) + Vector((_cr.uniform(-1, 1), _cr.uniform(-1, 1), 0)) * 0.012 * K(111.0) * (0 < j_ < 4)
            w_.z = _rimz(w_.x, w_.y); pts_.append(w_)
        CRACKS.append(tube('crack6', pts_, 0.0045 * K(111.0), '#5a3a22', col, sides=5))
for p_ in _seeds:                                       # a few curled mud plates catch the light
    o_ = prim('uv_sphere', 'mudplate6', (p_.x, p_.y, _rimz(p_.x, p_.y) + 0.004), (0.06 * K(111.0), 0.045 * K(111.0), 0.006), _PLM, rot=(0, 0, _cr.uniform(0, 3)), segments=12, ring_count=6)
    outline(o_, 0.002); CRACKS.append(o_)
solidw(CRACKS, 96.6, 108.78)
HOLE_WATER = [o for o in hole if o.name.startswith('water')]
WIN.append(([o for o in hole if o not in HOLE_WATER], 96.6, 112.5)); WIN.append((HOLE_WATER, 108.78, 112.5))
set_state(F(111.0)); md = muzzle((root, arm, meshes), (1, 0, -0.6))
fxw(fx.ripples(Vector((md.x, md.y, 0.036 * K(111.0))), n=3, r0=0.08), 110.2, 112.5, grow=(110.2, 0.6))


SUN5 = prim('uv_sphere', 'sun5', (0, 0, -5000), (4.6, 4.6, 4.6), toon('sun5', '#ffe066', emit=True))   # v5 note 10: the sun itself, behind the back (no black outline)
_sh5 = prim('uv_sphere', 'sun5halo', (0, 0, 0), (2.0, 2.0, 2.0), desert._soft('sunhalo5', '#fff4b0', 0.3)); _sh5.parent = SUN5; fx_col([SUN5, _sh5], col)   # v5 note 10: the sun itself, behind the back
_STM5 = desert._soft('steam5', '#fbf3e6', 0.22)
STEAM = [prim('uv_sphere', 'steam', (0, 0, -5000), (1, 1, 1), _STM5, segments=12, ring_count=8) for _ in range(14)]; fx_col(STEAM, col)
toon_objs = meshes + [WOOL[0]]; finish(col, toon_objs)
# v5: coat colour ramp (note 17) + red-hot zones on the body itself (note 5 burning feet, note 10 the sun frying the back)
COAT = []
for _m in {m.name: m for o in meshes for m in o.data.materials if m and 'glass' not in m.name.lower()}.values():
    _N = _m.node_tree.nodes; _L = _m.node_tree.links
    hsv_ = next((n for n in _N if n.type == 'HUE_SAT'), None); em_ = next((n for n in _N if n.type == 'EMISSION'), None)
    if hsv_ is None or em_ is None or not em_.inputs[0].links: continue
    src_ = em_.inputs[0].links[0].from_socket
    geo = _N.new('ShaderNodeNewGeometry'); sxyz = _N.new('ShaderNodeSeparateXYZ'); _L.new(geo.outputs['Position'], sxyz.inputs[0])
    vals = {}
    for k_ in ('LH', 'LV', 'UZ', 'UV'): vals[k_] = _N.new('ShaderNodeValue'); vals[k_].outputs[0].default_value = 0.0 if k_ in ('LV', 'UV') else 1.0
    lo = _N.new('ShaderNodeMapRange'); _L.new(sxyz.outputs['Z'], lo.inputs['Value']); lo.inputs['From Min'].default_value = 0.0; _L.new(vals['LH'].outputs[0], lo.inputs['From Max']); lo.inputs['To Min'].default_value = 1.0; lo.inputs['To Max'].default_value = 0.0
    up_ = _N.new('ShaderNodeMapRange'); _L.new(sxyz.outputs['Z'], up_.inputs['Value']); sub_ = _N.new('ShaderNodeMath'); sub_.operation = 'SUBTRACT'; _L.new(vals['UZ'].outputs[0], sub_.inputs[0]); sub_.inputs[1].default_value = 0.22
    _L.new(sub_.outputs[0], up_.inputs['From Min']); _L.new(vals['UZ'].outputs[0], up_.inputs['From Max'])
    m1_ = _N.new('ShaderNodeMath'); m1_.operation = 'MULTIPLY'; _L.new(lo.outputs['Result'], m1_.inputs[0]); _L.new(vals['LV'].outputs[0], m1_.inputs[1])
    m2_ = _N.new('ShaderNodeMath'); m2_.operation = 'MULTIPLY'; _L.new(up_.outputs['Result'], m2_.inputs[0]); _L.new(vals['UV'].outputs[0], m2_.inputs[1])
    ad_ = _N.new('ShaderNodeMath'); ad_.operation = 'ADD'; ad_.use_clamp = True; _L.new(m1_.outputs[0], ad_.inputs[0]); _L.new(m2_.outputs[0], ad_.inputs[1])
    nz_ = _N.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 9.0; _L.new(geo.outputs['Position'], nz_.inputs['Vector'])
    hot = _N.new('ShaderNodeMix'); hot.data_type = 'RGBA'; hot.inputs['A'].default_value = (1.0, 0.16, 0.03, 1); hot.inputs['B'].default_value = (1.0, 0.55, 0.12, 1); _L.new(nz_.outputs['Fac'], hot.inputs['Factor'])
    mx_ = _N.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; _L.new(ad_.outputs[0], mx_.inputs['Factor']); _L.new(src_, mx_.inputs['A']); _L.new(hot.outputs['Result'], mx_.inputs['B'])
    _L.new(mx_.outputs['Result'], em_.inputs[0])
    # v6.4 (aadi: "why is the face a different color ... make sure the color remains consistent over all of its body"): once the
    # wool grows, the bare skin (face, lips, lower legs) blends to the SAME dusty peach as the fleece
    _wf = None
    if not any(x in _m.name.lower() for x in ('eye', 'teeth', 'tooth', 'tongue', 'lash', 'pupil', 'iris')):
        _lk = [l_ for l_ in _L if l_.from_node == hsv_]
        if _lk:
            _ts = _lk[0].to_socket; _L.remove(_lk[0])
            _rgbw = _N.new('ShaderNodeRGB'); _rgbw.outputs[0].default_value = WOOL_LIN
            _hw = _N.new('ShaderNodeHueSaturation'); _hw.inputs['Saturation'].default_value = hsv_.inputs['Saturation'].default_value; _hw.inputs['Value'].default_value = hsv_.inputs['Value'].default_value; _hw.inputs['Hue'].default_value = hsv_.inputs['Hue'].default_value
            _L.new(_rgbw.outputs[0], _hw.inputs['Color'])
            _wm = _N.new('ShaderNodeMix'); _wm.data_type = 'RGBA'; _wf = _N.new('ShaderNodeValue'); _wf.outputs[0].default_value = 0.0
            _L.new(_wf.outputs[0], _wm.inputs['Factor']); _L.new(hsv_.outputs[0], _wm.inputs['A']); _L.new(_hw.outputs[0], _wm.inputs['B']); _L.new(_wm.outputs['Result'], _ts)
    print('COATMAT', _m.name, 'skin->wool' if _wf else 'kept')
    COAT.append(dict(hsv=hsv_, v0=hsv_.inputs['Value'].default_value, s0=hsv_.inputs['Saturation'].default_value, WF=_wf, **vals))
print('COAT mats', len(COAT))
def coat_update(t):
    k = K(t); p = coat_prog(t)
    lv = rp(t, 13.4, 0.8) * (1 - rp(t, 16.35, 0.5))                       # feet glow red-hot in the 70-degree sand, cool on the sand shoes
    uv = 0.85 * rp(t, 39.3, 0.7) * (1 - rp(t, 44.6, 0.8))                  # "the sun fries its back"
    zb = bonep('Back.001_02').z + 0.16 * k
    for c in COAT:
        dry = rp(t, 42.35, 0.6) * (1 - rp(t, 44.4, 0.5))                     # "drying out": the coat goes dull and grey for the line
        c['hsv'].inputs['Value'].default_value = c['v0'] * (0.5 + 0.5 * p) * (1 - 0.12 * dry); c['hsv'].inputs['Saturation'].default_value = c['s0'] * (0.85 + 0.15 * p) * (1 - 0.45 * dry)
        c['LH'].outputs[0].default_value = 0.16 * k; c['LV'].outputs[0].default_value = 0.9 * lv
        c['UZ'].outputs[0].default_value = zb; c['UV'].outputs[0].default_value = uv
        if c['WF'] is not None: c['WF'].outputs[0].default_value = 0.88 * stage(t)['wool']
for o in [o for o in bpy.data.objects if o.name.startswith('tuft')]: o.hide_render = True      # nothing between the camera and the camel

# ------------------------------------------------------------------ light / sky per shot
LIGHT = {'day': (4.2, (1.0, 0.97, 0.9), 0.0), 'night': (1.7, (0.55, 0.66, 0.95), -0.45), 'dawn': (3.6, (1.0, 0.86, 0.68), 0.0),
         'dusk': (3.4, (1.0, 0.72, 0.5), -0.1), 'storm': (2.5, (1.0, 0.72, 0.48), -0.1)}
def light(state):
    e, c, ex = LIGHT[state]; so.data.energy = e; so.data.color = c; sc.view_settings.exposure = ex
    sky.set_state({'storm': 'dawn'}.get(state, state))

# ------------------------------------------------------------------ anchors for the camera and the labels
CUR_SIDE = ['-']
def A(name, t, side=None):
    far = (side or CUR_SIDE[0]) == '+'
    if name == 'o': return Vector((root_x(t), 0, 0))
    if name == 'o0': return Vector((0, 0, 0))
    if name == 'foot': p = bonep(foot_far if far else foot_side, True); return Vector((p.x, p.y, max(0.0, p.z)))
    if name == 'sole': return bonep(foot_side, True)
    if name == 'drinkm': return MD5.copy()          # v5: the muzzle where it meets the water (the nose bone anchor ignored the drinking neck)
    if name == 'belly': return bonep('Belly.002_08')
    if name == 'back': return bonep('Back.001_02')
    if name == 'body': return (bonep('Belly.002_08') + bonep('Back.001_02')) / 2
    if name == 'knee': return bonep(knee_far if far else knee_side)
    if name == 'eye': return bonep(eye_far if far else eye_side)
    if name == 'nose': return nose_pt()
    if name == 'snout': e_, a_, l_ = NOSE_AX; return e_ + a_ * 0.5 * l_
    if name == 'hump': return PK.copy()
    if name == 'throat': return bonep('Head_018').lerp(bonep('Neck.003_014'), 0.5)
    if name == 'mouthset': return Vector((-60.0, 0, 40.0))
    if name == 'vein': return Vector((60.0, 0, 40.0))
    if name == 'hole': return WC.copy()
    if name == 'branch': return mz.copy()
    if name == 'shrub': return Vector((1.2, -1.6, 0.15))
    raise KeyError(name)
FIXED = {'o0', 'mouthset', 'vein', 'hole', 'branch', 'shrub', 'hump'}

# (t0, t1, anchor, cam offset start, end, aim offset start, end, lens0, lens1, light)   offsets in ancestor units (x K for the grown camel)
S = [
 (0.00, 2.60, 'o', (1.75, -1.35, 0.1), (1.45, -1.1, 0.12), (0.15, 0, 0.42), (0.15, 0, 0.36), 22, 22, 'day'),   # v5 note 1: low on the sand, diagonal-forward at the face
 (2.60, 5.04, 'o', (1.55, -3.2, 0.3), (1.4, -2.9, 0.28), (0.1, 0, 0.42), (0.1, 0, 0.4), 26, 26, 'day'),   # v6 (aadi: "zooming out too much"): a medium-wide, the camel stays big
 (5.04, 7.72, 'eye', (0.55, -1.0, 0.05), (0.42, -0.78, 0.04), (-0.1, 0, -0.06), (-0.1, 0, -0.06), 32, 36, 'day'),
 (7.72, 8.96, 'body', (0.1, -2.6, 0.12), (0.1, -2.25, 0.1), (0.05, 0, 0.0), (0.05, 0, 0.0), 34, 34, 'day'),
 (8.96, 10.90, 'foot', (0.45, -1.1, 0.12), (0.3, -0.85, 0.1), (-0.25, 0, 0.15), (-0.25, 0, 0.15), 32, 32, 'day'),
 (10.90, 11.74, 'back', (0.1, -1.7, 0.2), (0.08, -1.45, 0.17), (0.05, 0, 0.02), (0.05, 0, 0.02), 30, 30, 'day'),   # v5 note 2: side profile, the flat back line
 (11.74, 15.10, 'foot', (0.5, -1.2, 0.1), (0.35, -0.9, 0.08), (-0.2, 0, 0.12), (-0.2, 0, 0.12), 34, 34, 'day'),
 (15.10, 16.30, 'foot', (0.25, -0.7, 0.06), (0.18, -0.55, 0.05), (-0.05, 0, 0.08), (-0.05, 0, 0.08), 36, 38, 'day'),
 (16.30, 19.30, 'sole', (-0.34, -0.22, 0.03), (-0.24, -0.16, 0.04), (0, 0, 0), (0, 0, 0), 30, 32, 'day'),   # v5 note 6: looking into the sole of the lifted foot
 (19.30, 20.58, 'foot', (0.6, -1.4, 0.08), (0.5, -1.2, 0.08), (-0.1, 0, 0.15), (-0.1, 0, 0.15), 32, 32, 'day'),
 (20.58, 24.06, 'belly', (0.3, -2.2, -0.15), (0.25, -1.9, -0.15), (0, 0, -0.12), (0, 0, -0.12), 28, 28, 'day'),
 (24.06, 26.26, 'belly', (0.2, -0.9, -0.18), (0.15, -0.75, -0.18), (0, 0, -0.08), (0, 0, -0.08), 26, 26, 'day'),
 (26.26, 29.00, 'belly', (1.0, -1.8, -0.1), (0.9, -1.6, 0.05), (0, 0, 0), (0, 0, 0), 26, 26, 'day'),
 (29.00, 30.32, 'body', (0.15, -3.2, 0.1), (0.15, -2.9, 0.1), (0.05, 0, 0.05), (0.05, 0, 0.05), 28, 28, 'day'),
 (30.32, 33.42, 'body', (1.2, -3.0, 0.3), (0.35, -1.15, -0.12), (0, 0, -0.05), (0, 0, -0.14), 28, 28, 'night'),   # v5 note 8: pushes in to the belly on the hot sand
 (33.42, 35.90, 'knee', (0.55, -1.25, 0.06), (0.45, -1.0, 0.06), (-0.2, 0, 0.12), (-0.2, 0, 0.12), 30, 30, 'night'),
 (35.90, 37.66, 'belly', (0.2, -1.8, -0.05), (0.15, -1.6, -0.05), (0, 0, -0.05), (0, 0, -0.05), 30, 30, 'night'),
 (37.66, 38.90, 'body', (0.8, -2.4, 0.3), (0.7, -2.2, 0.25), (0, 0, 0), (0, 0, 0), 30, 30, 'night'),
 (38.90, 41.22, 'back', (0.75, -1.7, -0.25), (0.6, -1.45, -0.2), (-0.2, 0, 0.5), (-0.2, 0, 0.45), 24, 24, 'day'),   # v5 note 10: up past the back to the sun
 (41.22, 42.52, 'belly', (0.1, -0.9, 0.15), (0.08, -0.75, 0.12), (0, 0, 0.1), (0, 0, 0.1), 32, 32, 'day'),
 (42.52, 44.26, 'nose', (0.3, -0.75, 0.06), (0.24, -0.6, 0.05), (-0.08, 0, 0.0), (-0.08, 0, 0.0), 34, 34, 'day'),   # v5 note 11: drying out on the face
 (44.26, 46.46, 'back', (0.7, -1.4, 0.3), (0.55, -1.15, 0.25), (0, 0, -0.05), (0, 0, -0.05), 30, 30, 'day'),
 (46.46, 48.90, 'body', (0.2, -2.6, 0.1), (0.2, -2.3, 0.1), (0, 0, 0), (0, 0, 0), 28, 28, 'day'),
 (48.90, 50.36, 'body', (2.0, -4.5, 0.3), (1.8, -4.2, 0.3), (0, 0, 0.1), (0, 0, 0.1), 26, 26, 'dawn'),
 (50.36, 52.12, 'body', (-1.5, -4.4, 0.3), (-1.3, -4.0, 0.3), (0, 0, 0.1), (0, 0, 0.1), 26, 26, 'dusk'),
 (52.12, 53.58, 'body', (0.6, -2.6, 0.2), (0.8, -3.0, 0.2), (0, 0, 0.1), (0, 0, 0.1), 28, 28, 'night'),
 (53.58, 54.46, 'belly', (0.05, -0.8, 0.2), (0.04, -0.7, 0.18), (0, 0, 0.12), (0, 0, 0.12), 32, 32, 'day'),
 (54.46, 55.74, 'body', (1.6, -2.2, -0.2), (1.3, -1.8, -0.15), (0, 0, 0.1), (0, 0, 0.1), 28, 28, 'dawn'),
 (55.74, 58.04, 'nose', (-0.05, -0.6, 0.02), (-0.04, -0.5, 0.02), (0.05, 0, 0), (0.05, 0, 0), 40, 40, 'day'),
 (58.04, 63.06, 'throat', (0.3, -0.8, 0.1), (0.05, -1.25, 0.02), (0.3, 0, 0.05), (0.0, 0, -0.04), 32, 30, 'day'),   # v6.5 (aadi: zoom into the mouth for water recycling): close on the nose/mouth, then follow the drips down the throat   # v6: x-ray of the whole head + neck: tunnels, tongue, drips down the esophagus
 (63.06, 63.78, 'nose', (-0.05, -0.55, 0.02), (-0.04, -0.5, 0.02), (0.05, 0, 0), (0.05, 0, 0), 40, 40, 'day'),
 (63.78, 65.54, 'body', (-2.2, -3.0, 0.3), (-1.9, -2.7, 0.35), (1.6, 0, 0.55), (1.3, 0, 0.5), 22, 22, 'storm'),   # v4: looks past the camel at the wall rolling in from the front (+x)
 (65.54, 67.30, 'nose', (0.24, -0.28, 0.05), (0.2, -0.24, 0.04), (-0.02, 0, 0), (-0.02, 0, 0), 40, 40, 'storm'),   # v5: nostrils wide open, grains blasting in
 (67.30, 68.32, 'eye', (0.1, -0.3, 0.02), (0.08, -0.25, 0.02), (0.02, 0, -0.01), (0.02, 0, -0.01), 42, 42, 'storm'),   # v5 note 12: grains hitting the eye, close
 (68.32, 70.78, 'nose', (0.22, -0.2, 0.05), (0.19, -0.17, 0.04), (0, 0, 0), (0, 0, 0), 42, 44, 'storm'),
 (70.78, 72.54, 'eye', (0.12, -0.42, 0.025), (0.1, -0.36, 0.02), (0.06, 0, -0.03), (0.06, 0, -0.03), 42, 42, 'storm'),
 (72.54, 73.90, 'eye', (0.06, -0.24, 0.01), (0.05, -0.2, 0.01), (0.02, 0, -0.01), (0.02, 0, -0.01), 45, 45, 'storm'),
 (73.90, 75.08, 'body', (0.6, -2.0, 0.2), (0.5, -1.8, 0.2), (0, 0, 0), (0, 0, 0), 28, 28, 'storm'),
 (75.08, 76.22, 'shrub', (0.3, -1.1, 0.15), (0.25, -0.9, 0.12), (0, 0, 0), (0, 0, 0), 32, 32, 'day'),
 (76.22, 78.10, 'body', (2.4, -4.2, 0.6), (2.6, -3.8, 0.5), (0, 0, 0), (0, 0, 0), 24, 24, 'day'),   # v5 note 13: it walks on, the camera tracks with it
 (78.10, 79.60, 'back', (0.6, -1.5, 0.4), (0.5, -1.25, 0.35), (0, 0, 0), (0, 0, 0), 30, 30, 'day'),
 (79.60, 83.98, 'hump', (0.5, -3.3, 0.0), (0.4, -2.9, 0.0), (0.15, 0, 0), (0.15, 0, 0), 32, 32, 'day'),
 (83.98, 84.72, 'body', (1.2, -3.0, 0.3), (1.1, -2.8, 0.3), (0, 0, 0), (0, 0, 0), 28, 28, 'day'),
 (84.72, 86.18, 'o', (-1.6, -2.6, 0.5), (-1.2, -2.2, 0.55), (3.2, 0.8, 1.2), (3.2, 0.8, 1.3), 22, 22, 'day'),   # v5 note 15: over the camel's shoulder to the whole tree
 (86.18, 88.18, 'branch', (0.45, -1.2, 0.12), (0.35, -0.95, 0.1), (0.35, 0.05, 0.04), (0.3, 0.05, 0.04), 26, 30, 'day'),   # v5 note 15: push into the thorns on the branch
 (88.18, 90.28, 'nose', (-0.08, -1.05, 0.1), (-0.06, -0.92, 0.08), (0.12, 0, -0.02), (0.1, 0, -0.02), 30, 30, 'day'),   # v6: mouth, tongue, branch and the pained eye all in frame
 (90.28, 92.24, 'nose', (0.03, -0.24, 0.0), (0.02, -0.2, 0.0), (0, 0, -0.01), (0, 0, -0.01), 42, 42, 'day'),
 (92.24, 95.82, 'throat', (0.45, -1.2, 0.12), (0.15, -1.45, 0.0), (0.3, 0, 0.06), (0.0, 0, -0.08), 30, 30, 'day'),   # v6: x-ray mouth: cones fold the thorns flat, twig goes down the throat
 (95.82, 97.30, 'nose', (0.05, -0.4, 0.03), (0.04, -0.35, 0.03), (0, 0, 0), (0, 0, 0), 34, 34, 'day'),
 (97.30, 98.64, 'hole', (-0.35, -2.7, 1.0), (-0.4, -2.4, 0.9), (-0.7, 0, 0.2), (-0.7, 0, 0.18), 26, 26, 'day'),   # v6 'no water': the camel's head down at a dry, cracked hole
 (98.64, 100.32, 'body', (0.2, -2.8, 0.1), (0.2, -2.5, 0.1), (0, 0, 0), (0, 0, 0), 28, 28, 'day'),
 (100.32, 104.04, 'vein', (-1.4, -4.0, 0), (-1.6, -3.6, 0), (-1.4, 0, 0), (-1.6, 0, 0), 32, 32, 'day'),
 (104.04, 107.26, 'vein', (0.4, -3.8, 0), (1.4, -3.6, 0), (0.4, 0, 0), (1.4, 0, 0), 32, 32, 'day'),
 (107.26, 108.78, 'body', (0.8, -2.4, 0.2), (0.7, -2.2, 0.2), (0, 0, 0), (0, 0, 0), 30, 30, 'day'),
 (108.78, 110.10, 'body', (1.8, -3.6, 0.6), (1.6, -3.0, 0.5), (0.9, 0, -0.2), (0.9, 0, -0.25), 24, 24, 'day'),   # v5 note 16: it walks up to the water
 (110.10, 112.50, 'drinkm', (0.05, -2.3, 0.45), (0.12, -0.85, 0.1), (-0.05, 0, 0.25), (0.06, 0, 0.03), 26, 30, 'day'),   # v6.5 (aadi: zoom in when it drinks): pushes in from the whole camel to the lips in the water   # v6: side view: splayed legs on the bank, neck down, lips in the water   # v5 note 16: lips in the water
 (112.50, 114.36, 'vein', (-2.0, -2.2, 0), (-2.0, -1.8, 0), (-2.0, 0, 0), (-2.0, 0, 0), 32, 32, 'day'),
 (114.36, 116.86, 'vein', (1.2, -2.4, 0), (1.4, -2.0, 0), (1.2, 0, 0), (1.4, 0, 0), 32, 32, 'day'),
 (116.86, 118.72, 'body', (-1.6, -2.2, 0.0), (-1.4, -2.6, 0.1), (0.4, 0, 0.1), (0.6, 0, 0.1), 26, 26, 'day'),
 (118.72, 120.52, 'foot', (0.0, -0.9, 0.05), (0.0, -0.8, 0.05), (0, 0, 0.1), (0, 0, 0.1), 32, 32, 'day'),
 (120.52, 122.10, 'o0', (3.6, -4.2, 6.0), (1.5, -3.0, 7.5), (2.6, 0, 0), (0, 0.3, 0), 30, 30, 'day'),
]
_it = [i for i, s_ in enumerate(S) if abs(s_[0] - 84.72) < 1e-3][0]; _k = K(85.4); _rx = root_x(85.4)       # v5: 'finds a tree' aims at the real tree
_av = ((TREE.x - _rx) / _k, TREE.y / _k, 1.5 / _k); S[_it] = S[_it][:5] + (_av, _av) + S[_it][7:]
def shot_of(t):
    for i, s in enumerate(S):
        if s[0] <= t < s[1]: return i
    return len(S) - 1


# ------------------------------------------------------------------ ONE CONTINUOUS CAMERA (aadi 2026-12-08 7:27 PM IST: "revert the camera back
# to the previous camera, like how Beaver and Prairie dogs were done"; beaver-v3/src/film_anim.py): every beat keeps its framing on that body
# part with a slow move, and the camera GLIDES (eased, arcing up by its travel) from one beat's framing into the next instead of cutting.
# Light/sky changes blend during the glide (time-lapse). The only breaks are planned dips to black where the camera dives into the
# mouth / the blood vessel sets and back out (allowed by C02).
FAR = ('vein',)
# v4 360 ORBIT (aadi: "Make sure you do 360 too coz if u are in same side too long viewers will skip"; reference changes side every ~2.5 s,
# never > ~6 s on one side). Per beat: side '-' (camera on the -y flank, as v002) or '+' (mirrored onto the other flank, far-side bones as
# anchors) and an in-beat orbit yaw0 -> yaw1 (degrees about the anchor). Glides between flanks arc AROUND the camel (cylinder about its body
# centre, kept outside the body ellipse) instead of cutting through it. Glass x-ray shots and the 1-metre stick stay on the '-' flank.
SIDE = {0: ('-', -15, 20), 1: ('+', 10, -10), 2: ('+', 25, -5), 4: ('-', -10, 10), 6: ('+', -15, 15), 7: ('+', 0, 0), 8: ('-', 15, -5),
        10: ('+', -20, 20), 11: ('+', 10, -15), 12: ('-', 20, -10), 14: ('+', -25, 15), 15: ('+', 0, 0), 17: ('-', -10, 10), 19: ('+', 0, 0),
        20: ('+', 15, -15), 21: ('+', 0, 0), 22: ('-', -20, 15), 25: ('+', 15, -10), 26: ('+', 0, 0), 27: ('+', 0, 0), 28: ('+', 0, 0),
        31: ('+', -10, 15), 34: ('+', 0, 0), 35: ('+', 0, 0), 36: ('+', 0, 0), 37: ('-', -15, 15), 39: ('+', -20, 10), 40: ('+', 0, 0),
        43: ('-', 0, 25), 44: ('+', 0, 0), 45: ('+', 0, 0), 49: ('+', -20, 20), 50: ('+', 0, 0), 53: ('-', 10, -10), 55: ('+', 0, 0),
        59: ('+', 0, 0), 60: ('-', 0, -15)}
def side_of(i): return SIDE.get(i, ('-', 0, 0))[0]
ORBIT_BEATS = {0, 10, 14, 22, 31, 39, 60}     # opening, belly heat, night, after the wool, storm wide, after the storm, ending: the only in-beat orbits
_sf = -(Matrix(Euler(SUN_ROT).to_matrix()) @ Vector((0, 0, -1)))       # direction the v002 sun comes FROM
SUN_OFF = math.atan2(_sf.y, _sf.x) - math.radians(-83.0)            # relative to the usual -y flank camera
def _yaw(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return Vector((c * v.x - s * v.y, s * v.x + c * v.y, v.z))
# v6.7 (aadi: "zoom in on the mouth and then zoom out so viewers can understand", water recycling + thorn-proof mouth): key paths
# (t, anchor, cam offset, aim offset, lens) eased key to key, so the camera pushes in close on the x-ray mouth/nose and then backs off
# to show the drips / the thorns going down the throat.
CKEYS = {58.04: [(58.04, 'throat', (0.3, -0.8, 0.1), (0.3, 0, 0.05), 32), (59.55, 'nose', (-0.02, -0.42, 0.03), (-0.07, 0, 0.0), 38),
                 (60.75, 'nose', (-0.02, -0.38, 0.03), (-0.07, 0, 0.0), 38), (62.35, 'throat', (0.05, -1.35, 0.04), (0.0, 0, -0.06), 30),
                 (63.06, 'throat', (0.05, -1.3, 0.04), (0.0, 0, -0.06), 30)],
         92.24: [(92.24, 'nose', (-0.02, -0.5, 0.02), (-0.06, 0, -0.01), 38), (93.75, 'nose', (-0.02, -0.42, 0.02), (-0.06, 0, -0.01), 38),
                 (95.15, 'throat', (0.25, -0.95, 0.04), (0.12, 0, -0.04), 32), (95.82, 'throat', (0.25, -0.92, 0.04), (0.12, 0, -0.04), 32)],
         # the faint: the camera leans in on the fallen ancestor, then backs off as it rewinds up
         2.60: [(2.60, 'o', (1.55, -3.2, 0.3), (0.1, 0, 0.42), 26), (3.75, 'o', (1.45, -2.95, 0.28), (0.1, 0, 0.38), 26),
                (4.42, 'o', (0.95, -1.75, 0.16), (0.15, 0, 0.12), 30), (4.72, 'o', (0.9, -1.65, 0.15), (0.15, 0, 0.12), 30),
                (5.04, 'o', (1.4, -2.9, 0.28), (0.1, 0, 0.4), 26)]}
def spose(i, t):
    t0, t1, an, o0, o1, a0, a1, l0, l1 = S[i][:9]
    sd, y0, y1 = SIDE.get(i, ('-', 0, 0)); mir = Vector((1, -1, 1)) if sd == '+' else Vector((1, 1, 1))
    ck_ = [v for k, v in CKEYS.items() if abs(k - t0) < 1e-3]
    if ck_:
        ks = ck_[0]; j = max(0, min(len(ks) - 2, max(q for q in range(len(ks)) if ks[q][0] <= t) if t >= ks[0][0] else 0))
        e = sm((t - ks[j][0]) / max(1e-3, ks[j + 1][0] - ks[j][0])); out = []
        for kt, ka, ko, kaim, kl in (ks[j], ks[j + 1]):
            b_ = A(ka, t, sd); kk = 1.0 if ka in FIXED else K(t)
            out.append((b_ + (Vector(ko) * mir) * kk, b_ + (Vector(kaim) * mir) * kk, kl))
        return out[0][0].lerp(out[1][0], e), out[0][1].lerp(out[1][1], e), out[0][2] + (out[1][2] - out[0][2]) * e, sd
    e = sm((t - t0) / max(1e-3, t1 - t0)); k = 1.0 if an in FIXED else K(t)
    # aadi 2026-12-08 11:12 PM: "Hope u don't just keep circling." The flank still changes every ~2.5 s (the glides between beats go round
    # the camel), but inside a beat the camera only orbits on a few hero beats; every other beat is a push-in on the part being explained
    if i not in ORBIT_BEATS: y0 = y1 = 0
    if an not in FAR:
        v0, v1 = Vector(o0), Vector(o1)
        if v0.length > 1e-3 and v1.length > 1e-3 and v0.angle(v1) < math.radians(15) and v1.length > 0.84 * v0.length:
            o1 = tuple(v0 * 0.84)                                                     # a real push-in, not a drift
    yaw = (y0 + (y1 - y0) * e) * (-1 if sd == '+' else 1)
    base = A(an, t, sd); off = _yaw(Vector(o0).lerp(Vector(o1), e) * mir, yaw); loc = base + off * k; tgt = base + (Vector(a0).lerp(Vector(a1), e) * mir) * k
    if i == 31: loc = loc + Vector((0.02 * math.sin(t * 37), 0, 0.02 * math.sin(t * 29)))    # storm shake
    return loc, tgt, l0 + (l1 - l0) * e, sd
DIPS = []; GL = []
for i in range(len(S) - 1):
    b = S[i + 1][0]
    if (S[i][2] in FAR) != (S[i + 1][2] in FAR): DIPS.append(b); GL.append(None); continue
    sw = side_of(i) != side_of(i + 1)
    GL.append(min(0.6 if sw else 0.55, 0.45 * (S[i][1] - S[i][0]), 0.45 * (S[i + 1][1] - S[i + 1][0])))
def body_ell(t):
    """the camel's footprint as an ellipse (centre, semi-axes along x and y) for orbit clearance"""
    c = (bonep('Belly.002_08') + bonep('Back.001_02')) / 2; fr = bonep('Jaw_019').x + 0.12 * K(t); bk = bonep('Tail.001_067').x - 0.08 * K(t)
    return Vector(((fr + bk) / 2, c.y, c.z)), (fr - bk) / 2, 0.24 * K(t)
def _blend(pa, pb, w, t):
    if pa[3] == pb[3]:
        d = (pa[0] - pb[0]).length
        loc = pa[0].lerp(pb[0], w) + Vector((0, 0, 1)) * min(0.6, 0.12 * d) * math.sin(math.pi * w)
    else:                                                     # flank change: orbit round the body on a cylinder
        C, ea, eb = body_ell(t); va, vb = pa[0] - C, pb[0] - C
        aa, ab = math.atan2(va.y, va.x), math.atan2(vb.y, vb.x); da = (ab - aa + math.pi) % (2 * math.pi) - math.pi
        ra, rb = Vector((va.x, va.y)).length, Vector((vb.x, vb.y)).length
        ang = aa + da * w; r = ra + (rb - ra) * w
        need = 1.0 / math.sqrt((math.cos(ang) / (ea * 1.35)) ** 2 + (math.sin(ang) / (eb * 1.8 + 0.25 * K(t))) ** 2)
        r = r + max(0.0, need - r) * math.sin(math.pi * w)   # v4 fix: clearance eases in/out (a hard max() snapped the camera on the first/last glide frame)
        z = va.z + (vb.z - va.z) * w + 0.15 * K(t) * math.sin(math.pi * w)
        loc = C + Vector((r * math.cos(ang), r * math.sin(ang), z))
    return loc, pa[1].lerp(pb[1], w), pa[2] + (pb[2] - pa[2]) * w, pa[3] if w < 0.5 else pb[3]
def cam_at(t):
    i = shot_of(t); p = spose(i, t)
    if i + 1 < len(S) and GL[i] is not None and t > S[i + 1][0] - GL[i]:
        g = GL[i]; w = sm((t - (S[i + 1][0] - g)) / (2 * g)); p = _blend(p, spose(i + 1, t), w, t)
    if i > 0 and GL[i - 1] is not None and t < S[i][0] + GL[i - 1]:
        g = GL[i - 1]; w = sm((t - (S[i][0] - g)) / (2 * g)); p = _blend(spose(i - 1, t), p, w, t)
    p = p[:3]
    loc, tgt, lens = p
    for b in DIPS:                                   # dive in toward the subject before a dip, ease back out after it
        if b - 0.45 < t < b: loc = loc.lerp(tgt, 0.55 * sm((t - (b - 0.45)) / 0.45))
        elif b <= t < b + 0.45: loc = loc.lerp(tgt, 0.55 * (1 - sm((t - b) / 0.45)))
    if S[i][2] not in FAR: loc.z = max(loc.z, desert.G(loc.x, loc.y) + 0.04)
    return loc, tgt, lens
SKYMAP = {'storm': 'dawn'}
NIGHT_W = [0.0]
RAMPS33 = None
def _collect_ramps():
    global RAMPS33
    RAMPS33 = [n.color_ramp.elements[0] for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes
               if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 2 and abs(n.color_ramp.elements[0].position - 0.33) < 1e-4]
    print('RAMPS33', len(RAMPS33))
def light_at(t):
    i = shot_of(t); sa = S[i][9]; sb = sa; k = 0.0; W_ = 0.9      # v5: slower time-lapse light change (the 0.35 s switch read as a pop)
    if i + 1 < len(S) and S[i + 1][9] != sa and S[i + 1][0] not in DIPS and t > S[i + 1][0] - W_:
        sb = S[i + 1][9]; k = 0.5 * sm((t - (S[i + 1][0] - W_)) / W_)
    elif i > 0 and S[i - 1][9] != sa and S[i][0] not in DIPS and t < S[i][0] + W_:
        sb = S[i - 1][9]; k = 0.5 * (1 - sm((t - S[i][0]) / W_))
    ea, ca, _ = LIGHT[sa]; eb, cb, _ = LIGHT[sb]
    so.data.energy = ea + (eb - ea) * k; so.data.color = tuple(x + (y - x) * k for x, y in zip(ca, cb))
    A_, B_ = SKYMAP.get(sa, sa), SKYMAP.get(sb, sb)
    if A_ == B_: sky.set_state(A_)
    else: sky.set_state(A_, to=B_, k=k)
    NIGHT_W[0] = (1 - k) * (sa == 'night') + k * (sb == 'night')
# props that would pop inside a continuous shot: scale in/out from their own centre
def _own_centre(o):
    if o.type != 'MESH' or not o.data.vertices: return
    if o.data.users > 1: o.data = o.data.copy()
    c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    o.data.transform(Matrix.Translation(-c)); o.matrix_world = o.matrix_world @ Matrix.Translation(c)
POPS = []
for objs, a, b in WIN:
    names = {o.name.split('.')[0] for o in objs}
    if any(o in storm for o in objs) or any(o.name.startswith(('rbc', 'vein', 'mcone', 'mtwig', 'mthorn', 'mouth')) for o in objs): continue
    if any(objs is g[0] for g in GROWS): continue
    if any(o.parent and o.parent.type == 'ARMATURE' for o in objs): continue
    for o in objs: _own_centre(o)
    POPS.append((objs, a, b, [o.scale.copy() for o in objs]))
STORM_LOC = [o.location.copy() for o in storm]
bpy.context.view_layer.update()

# ------------------------------------------------------------------ labels for the 2D pass: (kind, text, t0, t1, anchor fn)
LABELS = [
 ('lead', '1 METRE', 7.9, 8.96, lambda t: Vector((0.0, -0.32, 0.05))),
 ('hand', '11.0', 11.0, 11.72, lambda t: A('back', t) + Vector((0, 0, 0.08)) * K(t)),            # v5 note 3: a pointing hand, only on named parts
 ('hand', '12.3', 12.3, 13.4, lambda t: A('foot', t) + Vector((0, 0, 0.03)) * K(t)),
 ('hand', '39.5', 39.5, 40.6, lambda t: A('back', t) + Vector((0, 0, 0.1)) * K(t)),
 ('hand', '56.0', 56.0, 57.2, lambda t: nose_pt()),
 ('hand', '67.4', 67.4, 68.2, lambda t: A('eye', t)),
 ('lead', 'SAND SHOE', 19.4, 20.55, lambda t: A('foot', t) + Vector((0.03, 0, 0.1)) * K(t)),
 ('arrows_out', '', 26.5, 27.6, lambda t: A('belly', t) - Vector((0, 0, 0.25)) * K(t)),
 ('lead', 'STILTS', 29.42, 30.3, lambda t: bonep(knee_side)),
 ('lead', 'KNEE PADS', 37.94, 38.9, lambda t: bonep(knee_side)),
 ('lead', 'WOOL', 45.0, 46.4, lambda t: A('back', t) + Vector((0.1, -0.05, -0.04)) * K(t)),
 ('thermo', '34', 48.9, 50.36, None), ('thermo', '41', 50.36, 52.12, None), ('thermo', 'dump', 52.12, 53.58, None),
 ('pill', 'HEAT STORAGE', 54.8, 55.74, None),
 ('lead', 'WATER RECYCLING', 62.5, 63.75, lambda t: A('snout', t) + Vector((0, 0, 0.08)) * K(t)),
 ('arrows_in', '', 69.0, 70.4, lambda t: A('nose', t)),
 ('lead', 'SAND GUARD', 74.1, 75.05, lambda t: A('eye', t) + Vector((0, 0, 0.06)) * K(t)),
 ('strike', 'WATER', 80.4, 81.4, lambda t: PK + Vector((0.2, 0, 0.25))),
 ('count', '36 KG FAT', 82.06, 83.95, lambda t: PK + Vector((0, 0, 0.25))),
 ('lead', 'HUMP', 84.2, 84.72, lambda t: PK + Vector((0, 0, 0.05))),
 ('pill', 'THORN-PROOF MOUTH', 96.1, 97.3, None),
 ('strike', 'WATER', 97.75, 98.62, lambda t: WC + Vector((0, 0, 0.3)) * K(t)),     # v6: no-water cue
 ('pill', 'DESERT-PROOF BLOOD', 107.5, 108.78, None),
 ('count', '100 LITRES', 110.5, 112.45, lambda t: A('nose', t) + Vector((0, 0, 0.16)) * K(t)),
]
# v4 premium SFX (aadi: "add good sfx. High quality premium instead shit"): new ElevenLabs takes in v4/sfx (generated for each moment, soft and
# warm), an SFX on every physical action and reaction, layered with ambience beds; (t, file, dB, fallback if the new take is missing)
SFX = [(4.42, 'v6:faint_thud', -11, 'lib:hoof_land.mp3'), (4.7, 'v6:rewind', -15, 'sfx:09_record_scratch.mp3'), (0.0, 'v4:fall_whoosh', -15, 'lib:whoosh.mp3'), (0.58, 'v4:land_sand', -9, 'lib:hoof_land.mp3'), (1.05, 'v4:grunt_confused', -15, None),
       (12.52, 'v4:sizzle', -18, 'sfx:05_sizzle.mp3'), (14.5, 'v4:sizzle', -14, 'sfx:05_sizzle.mp3'), (15.76, 'v4:yelp', -13, 'sfx:06_yelp.mp3'),
       (16.52, 'v4:grow', -11, 'sfx:02_pop.mp3'), (19.36, 'v4:chime', -14, 'sfx:03_ding.mp3'), (20.7, 'v4:heat_drone', -16, None),
       (21.1, 'v4:pant', -17, None), (24.66, 'v4:sizzle', -13, 'sfx:05_sizzle.mp3'), (24.7, 'v4:yelp', -19, None),
       (26.52, 'v4:grow', -11, 'sfx:02_pop.mp3'), (29.04, 'v4:chime', -14, 'sfx:03_ding.mp3'), (30.4, 'v4:night', -17, None),
       (32.44, 'v4:sizzle', -16, 'sfx:05_sizzle.mp3'), (33.52, 'v4:grow', -11, 'sfx:02_pop.mp3'), (37.7, 'v4:chime', -14, 'sfx:03_ding.mp3'),
       (39.0, 'v4:heat_drone', -17, None), (40.02, 'v4:sizzle', -13, 'sfx:05_sizzle.mp3'), (41.4, 'v4:pant', -18, None),
       (44.46, 'v4:wool', -11, 'sfx:02_pop.mp3'), (52.2, 'v4:night', -19, None), (52.28, 'v4:snort', -17, 'lib:whoosh.mp3'),
       (54.5, 'v4:chime', -14, 'sfx:03_ding.mp3'), (56.5, 'v4:snort', -12, None), (58.54, 'v4:grow', -11, 'sfx:02_pop.mp3'),
       (61.44, 'v4:drip', -14, 'lib:leak.mp3'), (62.48, 'v4:chime', -14, 'sfx:03_ding.mp3'), (63.8, 'v4:storm_roar', -9, 'sfx:07_sandstorm.mp3'),
       (66.0, 'v4:grit', -13, None), (66.0, 'v4:headshake', -15, None), (67.85, 'v4:headshake', -17, None), (69.04, 'v4:snort', -14, 'sfx:02_pop.mp3'),
       (71.26, 'v4:grow', -12, 'sfx:02_pop.mp3'), (72.96, 'v4:grow', -16, 'lib:whoosh.mp3'), (73.94, 'v4:chime', -14, 'sfx:03_ding.mp3'),
       (75.3, 'v4:crumble', -13, None), (75.4, 'sfx:08_stomach_growl.mp3', -14, None), (78.32, 'v4:grow', -10, 'sfx:02_pop.mp3'),
       (81.2, 'sfx:09_record_scratch.mp3', -15, None), (82.1, 'v4:swell', -13, 'lib:mud.mp3'), (84.0, 'v4:chime', -14, 'sfx:03_ding.mp3'),
       (88.92, 'v4:thorn_grunt', -11, 'sfx:10_thorn_poke.mp3'), (90.4, 'v4:grow', -11, 'sfx:02_pop.mp3'), (94.2, 'sfx:11_blood_squish_slide.mp3', -14, None),
       (95.9, 'v4:chew', -13, None), (95.86, 'v4:chime', -14, 'sfx:03_ding.mp3'), (100.3, 'v4:heartbeat', -13, None),
       (104.3, 'sfx:11_blood_squish_slide.mp3', -12, None), (107.3, 'v4:chime', -14, 'sfx:03_ding.mp3'), (110.2, 'v4:gulp', -10, 'sfx:12_drinking.mp3'),
       (112.6, 'v4:heartbeat', -15, None), (112.85, 'lib:pop.mp3', -12, None), (115.5, 'v4:swell', -12, None), (117.1, 'v4:footsteps', -15, None)]
# v5 (aadi: "try adding premium sound effects too"): new ElevenLabs takes in v5/sfx5 on every new v5 action
SFX += [(12.3, 'v5:sand_sink', -12, None), (13.6, 'v5:sun_sizzle', -15, None), (16.0, 'v5:leather_morph', -11, None),
        (11.0, 'v5:hand_pop', -16, None), (12.3, 'v5:hand_pop', -16, None), (39.5, 'v5:hand_pop', -16, None), (56.0, 'v5:hand_pop', -16, None), (67.4, 'v5:hand_pop', -16, None),
        (30.6, 'v5:night_amb', -15, None), (31.7, 'v5:kneel_thump', -10, None), (36.0, 'v5:night_amb', -17, None),
        (39.4, 'v5:sun_sizzle', -11, None), (39.9, 'v5:steam_hiss', -13, None), (41.6, 'v5:steam_hiss', -16, None),
        (66.3, 'v5:sand_pelt', -11, None), (67.6, 'v5:sand_pelt', -12, None), (68.65, 'v5:nostril_shut', -9, None),
        (75.3, 'v5:walk_sand', -12, None), (97.3, 'v5:walk_sand', -13, None), (108.8, 'v5:walk_sand', -13, None), (116.95, 'v5:walk_sand', -14, None),
        (88.9, 'v5:thorn_crunch', -9, None), (95.9, 'v5:thorn_crunch', -12, None), (110.3, 'v5:lap_water', -9, None)]
SFX = [(round(a, 3), b, c, d) for a, b, c, d in SFX]

# ------------------------------------------------------------------ per-frame update
GLASS_STATE = [None]
def glass(which):
    if GLASS_STATE[0] == which: return
    mi = list(ORIG_MI)
    for i in {'nose': GLASS_NOSE, 'hump': GLASS_HUMP, 'head': GLASS_HEAD}.get(which, []): mi[i] = GI
    body.data.polygons.foreach_set('material_index', mi); body.data.update(); GLASS_STATE[0] = which
LIGHT_STATE = [None]
def keep_out(loc, mg):
    dg_ = bpy.context.evaluated_depsgraph_get()
    for m_ in meshes:
        be_ = m_.evaluated_get(dg_); Mw_ = be_.matrix_world
        lc_ = Mw_.inverted() @ loc; bb_ = [Vector(c) for c in be_.bound_box]; pad_ = mg / max(1e-6, max(Mw_.to_scale()))
        if any(lc_[j] < min(v[j] for v in bb_) - pad_ or lc_[j] > max(v[j] for v in bb_) + pad_ for j in range(3)): continue     # far from this mesh: skip the costly lookup
        ok_, p_, n_, _ = be_.closest_point_on_mesh(Mw_.inverted() @ loc)
        if not ok_: continue
        pw = Mw_ @ p_; nw = (Mw_.to_3x3() @ n_).normalized(); d_ = loc - pw
        if d_.dot(nw) < 0 or d_.length < mg: loc = pw + nw * mg
    return loc
def update(f):
    t = T(f); set_state(f); s = stage(t)
    for objs, a, b in WIN:
        for o in objs: HR(o, not (a <= t < b))
    for o in tree2: o.visible_camera = not (79.2 <= t < 79.7)   # v5: the side-switch glide at 79.4 swept the lens through the tree trunk; hide it from the lens only, keep its shadow
    for objs, a, d, sc0, kind in GROWS:
        u = rp(t, a, d)
        for o, s0 in zip(objs, sc0):
            if kind == 'crumble': o.scale = s0 * (1.0 - 0.85 * u)
            else: o.scale = s0 * max(0.001, u)
    i = shot_of(t); s_ = S[i]
    glass('head' if (win(t, 58.04, 63.06) or win(t, 92.24, 95.82)) else 'hump' if win(t, 79.6, 83.98) else None)
    for p, s0 in zip(PADS, PAD_SC): p.scale = s0 * max(0.001, s['pads']); HR(p, s['pads'] < 0.01)
    w = WOOL[0]; HR(w, s['wool'] < 0.05 or GLASS_STATE[0] in ('hump', 'head')); w.modifiers['lumps'].strength = WOOL_DEPTH * s['wool']
    if OPTM.get('dbg'): print('WOOLDBG', round(t,2), round(s['wool'],2), w.hide_render, GLASS_STATE[0], [m.name for m in w.data.materials][:2], [ (m.name, m.show_render) for m in w.modifiers])
    for o, l0 in zip(TWIG, TWIG_LOC): o.location = l0 + Vector((0, 0, -0.7 * rp(t, 94.18, 1.1)))
    for k, (o, l0, s0) in enumerate(zip(OVALS, OV_LOC, OV_SC)):
        o.location = l0 + Vector((0.55 * max(0.0, t - 104.3) if t < 112.5 else 0.0, 0, 0))
        o.scale = Vector((s0.x, s0.y * (1.0 + 0.8 * rp(t, 115.5, 0.8)), s0.z)) if t > 114 else s0
    BURST.scale = BURST_SC * (1.0 + 0.6 * rp(t, 112.6, 0.4)); HR(BURST, t >= 112.85 and t < 116.9)
    light_at(t)
    for o in night_objs: HR(o, NIGHT_W[0] < 0.5)
    MOONRIM.data.energy = 4.0 * NIGHT_W[0]
    for objs, a, b, sc0 in POPS:                      # props ease in/out instead of popping inside the continuous shot
        u = min(rp(t, a, 0.3), 1.0 - rp(t, b - 0.25, 0.25)) if b != 112.5 else rp(t, a, 0.3)   # v6.6: the pool stays full to the cut (its shrink pulled the water out from under the drinking lips)
        for o, s0 in zip(objs, sc0): o.scale = s0 * max(0.001, u)
    loc, tgt, lens = cam_at(t); k = K(t); CUR_SIDE[0] = side_of(i)
    if S[i][2] not in FAR: loc = keep_out(loc, 0.06 * k)     # v4: the lens never ends up inside the camel (reaction turns, glides past the neck)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    # key light travels with the orbit (studio cheat): the sun keeps the approved v002 angle to the camera on either flank
    if S[i][2] in FAR: so.rotation_euler = SUN_ROT
    else:
        C_ = body_ell(t)[0]; az = math.atan2(loc.y - C_.y, loc.x - C_.x) + SUN_OFF; el = math.radians(40)
        d_ = -Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
        so.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
    for o, val, a, b, pk, nz in GLOWS:
        on = a <= t < b; HR(o, not on)
        if on: val.outputs[0].default_value = pk * min(sm((t - a) / 0.6), 1 - sm((t - (b - 0.4)) / 0.4)) * (0.86 + 0.14 * math.sin(t * 4.3))
    face_update(t, loc, 1.0 + 0.55 * s['lash']); coat_update(t)
    for o_, s0_ in NOSTR: o_.scale = Vector((s0_.x, s0_.y * nostril_open(t), s0_.z))
    if 38.4 <= t < 41.8:
        bk_ = bonep('Back.001_02') + Vector((0, 0, 1.25 * k)); dv_ = (bk_ - loc).normalized(); SUN5.location = loc + dv_ * 70.0
        SUN5.rotation_euler = (-dv_).to_track_quat('-Y', 'Z').to_euler()
    else: SUN5.location = Vector((0, 0, -5000))
    stm = rp(t, 39.6, 0.6) * (1 - rp(t, 40.9, 0.4)); bk2 = bonep('Back.001_02')   # v5: steam only in the sun shot; in the close shots after it the wisps filled the sky
    for j_, o_ in enumerate(STEAM):
        u_ = ((t * 0.55 + j_ / len(STEAM)) % 1.0); ph_ = j_ * 2.399
        o_.location = bk2 + Vector(((-0.3 + 0.6 * ((j_ * 0.37) % 1.0)) * k, 0.08 * math.sin(ph_) * k, (0.01 + 0.08 * u_) * k))
        o_.scale = Vector((0.7, 0.7, 1.6)) * max(0.001, stm * (0.012 + 0.02 * u_) * k * math.sin(math.pi * u_))
    storm_update(t, loc); xray6_update(t, loc)
    for o in bpy.data.objects:
        if o.name.startswith(('pebble', 'rock')): HR(o, (o.matrix_world.translation - loc).length < 1.2 * k)
        elif o.name.startswith(('shrub', 'bush', 'dryshrub', 'drybush')) and o.parent is None and o not in dead: HR(o, (o.matrix_world.translation - loc).length < 3.0 * k)
    return i

INK_OBJS = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers]
INK_BB = {o.name: None for o in INK_OBJS}
def ink_px(px=2.0):
    cw = cam.matrix_world.translation; lens = cam.data.lens; sw = cam.data.sensor_width; resx = max(sc.render.resolution_x, sc.render.resolution_y)
    for o in INK_OBJS:
        if o.parent is not None and o.parent.type == 'ARMATURE': d = (o.parent.matrix_world.translation - cw).length
        else:
            W = [o.matrix_world @ Vector(c) for c in o.bound_box]
            q = Vector([min(max(cw[i], min(v[i] for v in W)), max(v[i] for v in W)) for i in range(3)]); d = max((q - cw).length, 1.0)
        w = o.get('ink_px', px) * d * sw / lens / resx; s_ = max(o.matrix_world.to_scale()); o.modifiers['ink'].thickness = w / max(s_, 1e-6)
# ------------------------------------------------------------------ render
fr = OPTM.get('frames'); a_, b_ = (int(v) for v in fr.split('-')) if fr else (1, N)
step = int(OPTM.get('step', 2))
only = OPTM.get('only')
if only and only.startswith('shots:'):
    idx = [int(v) for v in only[6:].split(',')] if only[6:] != 'all' else list(range(len(S)))
    frames = [F((S[i][0] + S[i][1]) / 2) for i in idx]
elif OPTM.get('list'):
    frames = [int(v) for v in OPTM['list'].split(',')]
else:
    frames = list(range(a_, b_ + 1, step))
LAB = []
meta = dict(fps=FPS, n=N, step=step, cuts=[], dips=DIPS, sfx=SFX, labels=[], shots=[[s[0], s[1], s[2]] for s in S], haze=[], storm=[], sides=[[s[0], side_of(i)] for i, s in enumerate(S)])
REACT_ON[0] = True
# heat-haze zones for the post pass: (t0, t1, anchor, radius in m, strength)
HAZE = [(11.9, 16.4, lambda t: FPC + Vector((0, 0, 0.06)), lambda t: 0.75, 1.0),
        (20.6, 26.3, lambda t: Vector((0.05, 0, 0.08 * K(t))), lambda t: 1.1 * K(t), 1.2),
        (26.3, 29.2, lambda t: Vector((0.05, 0, 0.05 * K(t))), lambda t: 1.1 * K(t), 0.45),
        (30.4, 33.4, lambda t: Vector((0.1, 0, 0.05)), lambda t: 1.2 * K(t), 0.8),
        (38.9, 44.3, lambda t: A('back', t) + Vector((0, 0, 0.12 * K(t))), lambda t: 0.6 * K(t), 0.9),
        (48.9, 52.1, lambda t: A('body', t), lambda t: 0.7 * K(t), 0.4),
        (52.12, 53.6, lambda t: A('back', t) + Vector((0, 0, 0.15 * K(t))), lambda t: 0.8 * K(t), 0.9)]
def haze_meta(f, t):
    out = []; rgt = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for a, b, fn, rf, st in HAZE:
        if a <= t < b:
            p = fn(t); x0 = p2d(p); x1 = p2d(p + rgt * rf(t)); env = min(sm((t - a) / 0.5), 1 - sm((t - (b - 0.5)) / 0.5))
            out.append([f, x0[0], x0[1], round(math.hypot(x1[0] - x0[0], (x1[1] - x0[1]) * 16 / 9), 4), round(st * env, 3)])
    return out
import cProfile as _cp, pstats as _ps; _PR = _cp.Profile() if OPTM.get('prof') else None
if _PR: _PR.enable()
pose2._rot = _fast_rot
for o in (bpy.data.objects if not OPTM.get('nomodoff') else []):                 # v4 speed: modifiers the renderer needs but the per-frame scene updates do not
    for m in getattr(o, 'grease_pencil_modifiers', []): m.show_viewport = False
    for m in o.modifiers:
        if (m.type == 'SOLIDIFY' and m.name == 'ink') or (o == WOOL[0] and m.type in ('DISPLACE', 'SMOOTH', 'MASK')): m.show_viewport = False   # NOT the ground/backdrop modifiers: off in the viewport they broke the render (dark sky patches)
for f in frames:
    t = T(f)
    if OPTM.get('skip') == '1' and os.path.exists(os.path.join(OUTM, 'f_%04d.png' % f)) and not any(l0 <= t < l1 for _, _, l0, l1, _ in LABELS) and not any(a <= t < b for a, b, *_ in HAZE) and not (T_STORM0 <= t < T_STORM1):
        print('SKIP', f, flush=True); continue          # frames with labels / haze / storm still re-run the scene so their 2D meta is kept
    i = update(f)
    if OPTM.get('camlog'):             # debug: camera before / after keep_out
        _l0 = cam_at(t)[0]; _an = S[i][2]; print('CAMA', f, 'K', round(K(t), 3), 'A', tuple(round(c, 3) for c in A(_an, t, side_of(i))), 'sp', tuple(round(c, 3) for c in spose(i, t)[0]), flush=True); print('CAMLOG', f, 'shot', i, S[i][2], 'raw', tuple(round(c, 3) for c in _l0), 'final', tuple(round(c, 3) for c in cam.location), 'push', round((cam.location - _l0).length, 3), flush=True); continue
    if OPTM.get('dbg'):
        dgp = lambda v: tuple(round(c, 3) for c in v)
        print('DBG', f, 't=%.2f' % t, 'cam', dgp(sc.camera.location), 'back', dgp(bonep('Back.001_02')), 'belly', dgp(bonep('Belly.002_08')), 'PK', dgp(PK), 'root', dgp(root.location), 'K', round(K(t), 3), flush=True)
        for bn_ in ('FrontLeg.001_L_05', 'FrontLeg.002_L_06', 'BackLeg.002_L_061'): pb_ = arm.pose.bones[bn_]; print('DBGB', bn_, pb_.rotation_mode, tuple(round(c, 3) for c in pb_.rotation_quaternion), dgp(bonep(bn_)), dgp(bonep(bn_, True)), flush=True)
        print('DBG2D back', p2d(bonep('Back.001_02')), 'belly', p2d(bonep('Belly.002_08')), 'PK', p2d(PK), flush=True)
    for kind, txt, l0, l1, fn in LABELS:
        if l0 <= t < l1:
            xy = p2d(fn(t)) if fn else None
            for ff in range(f, f + step): meta['labels'].append([ff, kind, txt, xy])
    meta['haze'] += haze_meta(f, t)
    if T_STORM0 <= t < T_STORM1 and S[i][2] not in FAR:
        C_ = body_ell(t)[0]; a2 = p2d(C_); b2 = p2d(C_ + Vector((-1, 0, 0)))
        meta['storm'].append([f, round(storm_amount(t), 3), round(b2[0] - a2[0], 4), round(b2[1] - a2[1], 4)])
    if OPTM.get('skip') == '1' and os.path.exists(os.path.join(OUTM, 'f_%04d.png' % f)):
        print('SKIP', f, flush=True); continue
    if OPTM.get('probe'):              # debug: name what the camera sees at given screen points (u,v in 0..1, v up)
        from bpy_extras.view3d_utils import region_2d_to_vector_3d
        print('PROBE-WORLD', sc.world.name, [n.name for n in sc.world.node_tree.nodes], [l.to_socket.name for l in sc.world.node_tree.links], flush=True)
        for o in bpy.data.objects:
            for ms in getattr(o, 'material_slots', []):
                m_ = ms.material
                if m_ and m_.use_nodes and any(l.to_socket.name == 'Volume' for l in m_.node_tree.links) and not o.hide_render:
                    print('PROBE-VOLOBJ', o.name, m_.name, tuple(round(c, 1) for c in o.matrix_world.translation), tuple(round(c, 1) for c in o.dimensions), flush=True)
        for o in bpy.data.objects:
            if not o.hide_render and (o.hide_viewport or o.hide_get() or o.type not in ('MESH', 'ARMATURE', 'CAMERA', 'LIGHT', 'EMPTY')):
                print('PROBE-VIS', f, o.name, o.type, tuple(round(c, 1) for c in o.matrix_world.translation), tuple(round(c, 1) for c in o.dimensions), flush=True)
        dg_ = bpy.context.evaluated_depsgraph_get(); fr_ = cam.data.view_frame(scene=sc); M_ = cam.matrix_world
        for uv in OPTM['probe'].split(';'):
            u_, v_ = (float(c) for c in uv.split(':'))
            pt = fr_[2].lerp(fr_[1], u_).lerp(fr_[3].lerp(fr_[0], u_), v_)
            d_ = (M_.to_3x3() @ pt).normalized(); hit = sc.ray_cast(dg_, M_.translation, d_)
            print('PROBE', f, uv, hit[0], hit[4].name if hit[4] else None, tuple(round(c, 2) for c in hit[1]), flush=True)
        continue
    arm.animation_data.use_nla = False   # v4: freeze the hand-set pose; otherwise the render re-runs the clips and wipes couch/reactions
    ink_px(px=2.0)                     # v4: no frame_set here (lib3.key_outlines re-ran frame_set and wiped every hand pose and reaction)
    if OPTM.get('turn'):       # v6.4 check stills: whole-body views around the camel (not film shots)
        C_ = body_ell(t)[0]; k_ = K(t); C_.z = max(C_.z, 0.75 * k_) * 0.8
        for az in [float(v) for v in OPTM['turn'].split(',')]:
            a_ = math.radians(az); loc = C_ + Vector((math.cos(a_), math.sin(a_), 0.0)) * 3.6 * k_ + Vector((0, 0, 0.35 * k_))
            cam.location = loc; cam.rotation_euler = (C_ - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 24
            el = math.radians(40); azs = math.atan2(loc.y - C_.y, loc.x - C_.x) + SUN_OFF
            so.rotation_euler = (-Vector((math.cos(el) * math.cos(azs), math.cos(el) * math.sin(azs), math.sin(el)))).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(OUTM, 'f_%04d_az%d.png' % (f, int(az))); bpy.ops.render.render(write_still=True)
        continue
    sc.render.filepath = os.path.join(OUTM, 'f_%04d.png' % f); bpy.ops.render.render(write_still=True)
    print('FRAME', f, 'shot', i + 1, flush=True)
if _PR: _PR.disable(); _ps.Stats(_PR).sort_stats('cumtime').print_stats(40)
mp = os.path.join(OUTM, 'anim_meta_%d_%d.json' % (frames[0], frames[-1]))
json.dump(meta, open(mp, 'w')); print('META', mp)
