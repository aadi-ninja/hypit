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
__file__ = os.path.join(V2, 'keys.py'); exec(src)
import pose2
from mathutils import Vector, Matrix

FPS = 30; DUR = 122.1; N = int(round(DUR * FPS))
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
def F(t): return int(round(t * FPS)) + 1
def T(f): return (f - 1) / FPS
def sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def rp(t, t0, d): return sm((t - t0) / d)
def win(t, a, b): return a <= t < b

# ------------------------------------------------------------------ growth plan (VO verb times from camel_vo_take3_words.json)
T_SHOE, T_STILT, T_PADS, T_WOOL, T_LASH, T_HUMP = 16.52, 26.52, 33.52, 44.46, 71.26, 78.32
def stage(t):
    s = rp(t, T_STILT, 1.1)
    return dict(foot=0.6 + 0.4 * rp(t, T_SHOE, 0.8), leg=0.6 + 0.4 * s, neck=0.5 + 0.5 * s, muzzle=0.8 + 0.2 * s,
                hump=rp(t, T_HUMP, 1.1), size=0.5 + 0.35 * s + 0.15 * rp(t, T_HUMP, 1.1),
                wool=rp(t, T_WOOL, 1.1), pads=rp(t, T_PADS, 0.7), lash=rp(t, T_LASH, 0.7))
def K(t): return stage(t)['size'] / 0.5          # camera offsets are written for the ancestor; scale with the body
WOOL = [None]

# ------------------------------------------------------------------ the one hero camel, planted at the origin, facing +x
col = bpy.data.collections.new('cast_hero'); sc.collection.children.link(col)
root, arm, meshes = camel2.load_camel('hero', col)
EYES = camel2.eye_kit(arm, meshes[0], 'hero', col)
BASE_SCALE = root.scale.copy()
camel2.turn(root, math.radians(-90)); root.location = Vector((0, 0, 0))
camel2.set_stage(root, arm, meshes[0], **ANC)
HK = meshes[0].data.shape_keys.key_blocks['nohump']
arm.animation_data.action = None
idle = camel2.play(arm, 'Idle_01', offset=1); L_ = idle.action_frame_end - idle.action_frame_start; idle.repeat = math.ceil(N / L_) + 1
walk = camel2.play(arm, 'WalkCycle', offset=F(116.9)); walk.scale = FPS / 24.0; walk.repeat = 6
TR_IDLE, TR_WALK = arm.animation_data.nla_tracks[0], arm.animation_data.nla_tracks[1]
T_WALK = 116.95

def bonep(n, tail=False):
    pb = arm.pose.bones[n]; return arm.matrix_world @ (pb.tail if tail else pb.head)

POSES = []
def apply_pose(t):
    c = rp(t, 30.9, 1.4) * (1 - rp(t, 38.96, 1.0))                       # lie down for the night, stand up at "by day"
    if c > 0.001: pose2.couch(arm, dict(f1=70 * c, f2=-165 * c, b1=-60 * c, b2=150 * c))
    hl = rp(t, 42.7, 0.8) * (1 - rp(t, 44.3, 0.5))                       # "drying out": head low
    if hl > 0.001: pose2.neck(arm, [-8 * hl] * 6, head=10 * hl)
    r = rp(t, 87.7, 0.6) * (1 - rp(t, 88.95, 0.35))                        # reach up into the thorny branch, flinch on "stabs"
    if r > 0.001: pose2.neck(arm, [14 * r, 10 * r, 6 * r, 0, 0, 0], head=-8 * r)
    if win(t, 88.95, 89.9): pose2.neck(arm, [0, 0, 0, 0, -6 * math.sin(math.pi * (t - 88.95) / 0.95), 0], head=-14 * math.sin(math.pi * (t - 88.95) / 0.95))
    if win(t, 95.9, 97.3): pose2.neck(arm, [0] * 6, head=4 * math.sin((t - 95.9) * 14))   # chewing
    d = rp(t, 109.5, 0.9) * (1 - rp(t, 112.45, 0.6))                       # drink
    if d > 0.001: pose2.neck(arm, [v * d for v in (-48, -30, -18, -8, 8, 16)], head=30 * d)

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

V_WALK = [0.0]
def root_x(t): return 0.0 if t < T_WALK else V_WALK[0] * (t - T_WALK) * FPS

def set_state(f):
    """pose + grow + ground the hero for frame f"""
    t = T(f)
    pose2.clear(arm)
    TR_IDLE.mute = t >= T_WALK; TR_WALK.mute = t < T_WALK
    sc.frame_set(f)
    apply_stage(t); bpy.context.view_layer.update(); apply_pose(t)
    root.location = Vector((root_x(t), 0.0, 0.0)); bpy.context.view_layer.update()
    camel2.ground(root, meshes)
    z = 0.0
    if t < 2.45: z += 40.0 if t < 1.55 else 3.2 * (1 - ((t - 1.55) / 0.9) ** 2)     # dropped in from the sky, lands on "Sahara"
    if win(t, 12.5, 16.5): z -= 0.03 * rp(t, 12.5, 0.6)                           # soft feet sink into the hot sand
    if win(t, 15.75, 16.2): z += 0.05 * math.sin(math.pi * (t - 15.75) / 0.45)    # "burn": a little hop
    root.location.z += z * K(t) / 1.0
    bpy.context.view_layer.update()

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

# 1 m stick (S07)
W_ = toon('stick_w', '#fbf6ea'); Rd = toon('stick_r', '#d83a2e'); stick = []
for i in range(10):
    s = prim('cube', 'stick', (-0.5 + 0.1 * i + 0.05, -0.32, 0.015), (0.05, 0.02, 0.012), Rd if i % 2 else W_); outline(s, 0.003); stick.append(s)
solidw(stick, 7.6, 9.0)
# landing puff (S01)
PM = desert._soft('puffdust', '#e8cc98', 0.55)
fxw([prim('uv_sphere', 'puff', (math.cos(a) * 0.42, math.sin(a) * 0.3, 0.05), (0.16, 0.13, 0.07), PM, segments=16, ring_count=8) for a in [i * 0.75 for i in range(9)]], 2.4, 3.3, grow=(2.4, 0.25))
# hot sand: heat wisps + glowing patches + sand mounds round the sinking feet (S10-S12)
set_state(F(13.0)); FP = [bonep(n, True) for n in camel2.FEET]
for p in FP: p.z = 0.0
fxw(fx.heat_wisps([p + Vector((0.03, -0.05, 0)) for p in FP], height=0.1), 11.7, 16.3)
fxw(fx.heat_patches_at(FP, r=0.08), 14.4, 16.4, grow=(14.4, 0.6))
fxw(fx.sand_mounds(FP, r=0.05), 12.6, 16.5, grow=(12.6, 0.5))
# sand-shoe pop: sand kicks at each foot (S13)
def puffs(c, t, size=0.22, n=5):
    M = desert._soft('puffkick', '#e8cc98', 0.45); out = []
    for k in range(n):
        a = math.pi * (0.6 + 0.8 * k / max(1, n - 1)); d = Vector((math.cos(a), math.sin(a) * 1.2, 0.05))
        o = prim('uv_sphere', 'puff', Vector(c), (1, 1, 1), M, segments=12, ring_count=8); f = F(t)
        for fr, dist, s in ((f - 1, 0.3, 0.001), (f, 0.5, 0.5), (f + 4, 0.9, 1.0), (f + 9, 1.15, 0.001)):
            o.location = Vector(c) + d * size * dist; o.scale = (size * 0.16 * s,) * 2 + (size * 0.07 * s,)
            o.keyframe_insert('location', frame=fr); o.keyframe_insert('scale', frame=fr)
        out.append(o)
    return out
set_state(F(T_SHOE))
for n in camel2.FEET:
    p = bonep(n, True); fxw(puffs((p.x, p.y, 0.02), T_SHOE), T_SHOE - 0.1, T_SHOE + 0.5)
# the hottest air: wavy orange shimmer lines hugging the sand beside and behind the legs (S16-S18), cool-air streaks up top (S20)
_rr = random.Random(11); WM = toon('heatwisp2', '#ff8a3d', emit=True); shim = []
for k in range(36):
    x0 = _rr.uniform(-1.2, 1.0); y0 = _rr.uniform(-0.1, 0.7); z0 = _rr.uniform(0.03, 0.17); ph = _rr.uniform(0, 6)
    pts = [Vector((x0 + 0.04 * j, y0, z0 + 0.008 * math.sin(ph + j * 1.6))) for j in range(9)]
    shim.append(fx._tube('shimmer', pts, [0.0018 * math.sin(math.pi * (j + 0.5) / 9) + 0.0004 for j in range(9)], WM))
fxw(shim, 20.5, 29.0)
AIR = toon('coolair', '#e6f6ff', emit=True); air = []
for k in range(14):
    x0 = _rr.uniform(-1.0, 0.8); y0 = _rr.uniform(0.1, 0.7); z0 = _rr.uniform(0.6, 0.95); ph = _rr.uniform(0, 6)
    pts = [Vector((x0 + 0.06 * j, y0, z0 + 0.025 * math.sin(ph + j * 0.9))) for j in range(10)]
    air.append(fx._tube('coolair', pts, [0.0022 * math.sin(math.pi * (j + 0.5) / 10) + 0.0004 for j in range(10)], AIR))
fxw(air, 27.6, 30.4)
# night: moon + stars; knee + chest pads grow (S24-S27)
night_objs = []
b4 = set(bpy.data.objects)
sky.build('moon', loc=sky.skypos(-20, 24), size=1.4); sky.build('stars', loc=(0, 52, 22), size=1.4, n=70)
night_objs = new_since(b4)
set_state(F(34.5))
PADS = []
for bn in (knee_side, 'FrontLeg.002_L_06' if knee_side.endswith('R_011') else 'FrontLeg.002_R_011'):
    p = blob('kneepad', bonep(bn), (0.055, 0.06, 0.035), '#8a6a52', col); camel2._bone_parent(p, arm, bn); PADS.append(p)
bp = bonep('Belly.002_08'); p = blob('chestpad', Vector((bp.x + 0.18, bp.y, bp.z - 0.06)), (0.07, 0.06, 0.03), '#8a6a52', col); camel2._bone_parent(p, arm, 'Belly.002_08'); PADS.append(p)
PAD_SC = [p.scale.copy() for p in PADS]
glow = fxw(fx.heat_patches_at([Vector((0.0, 0.0, 0.0))], r=0.45), 30.3, 33.4)
# day: sun beating on the back, sweat beads, then heat leaving the body at night (S28-S36)
set_state(F(40.0)); bk = bonep('Back.001_02')
WMb = toon('heatwisp3', '#ff8a3d', emit=True); hb = []
for k in range(10):
    x0 = bk.x - 0.35 + 0.08 * k; ph = _rr.uniform(0, 6)
    pts = [Vector((x0 + 0.015 * math.sin(ph + j), bk.y - 0.05, bk.z + 0.06 + 0.035 * j)) for j in range(8)]
    hb.append(fx._tube('backheat', pts, [0.004 * (1 - 0.8 * j / 7) for j in range(8)], WMb))
fxw(hb, 39.6, 41.3)
set_state(F(41.8)); bl = bonep('Belly.002_08'); SW = toon('sweat', '#7fd0ff', emit=True); sweat = []
for k in range(9):
    o = prim('uv_sphere', 'sweat', (bl.x - 0.25 + 0.06 * k, bl.y - 0.13 * K(41.8), bl.z + 0.02 + 0.03 * (k % 3)), (0.012, 0.012, 0.016), SW, segments=10, ring_count=6)
    sweat.append(o)
fxw(sweat, 41.3, 42.6, grow=(41.3, 0.4))
set_state(F(52.5)); bk = bonep('Back.001_02'); bl = bonep('Belly.002_08'); hout = []
for k in range(16):
    x0 = bl.x - 0.8 + 0.1 * k; ph = _rr.uniform(0, 6); z0 = bk.z + 0.05
    pts = [Vector((x0 + 0.03 * math.sin(ph + j * 0.8), bl.y + _rr.uniform(-0.2, 0.2), z0 + 0.09 * j)) for j in range(9)]
    hout.append(fx._tube('heatout', pts, [0.006 * (1 - 0.8 * j / 8) for j in range(9)], WMb))
fxw(hout, 52.1, 53.6, grow=(52.1, 0.8))
# wool coat that keeps the hump shape key (mask modifier instead of deleting faces)
def make_wool(hexcol='#a8743f', z_frac=0.5, depth=0.045):
    body = meshes[0]; w = body.copy(); w.data = body.data.copy(); w.name = 'woolcoat'; col.objects.link(w)
    # keeps the body's own skin materials: the coat is the camel's colour in every shot
    zs = [v.co for v in w.data.vertices]; up = lambda co: camel2.GROUND_Y - co.y
    hmax = max(up(c) for c in zs); zmax = max(c.z for c in zs)
    keep = w.vertex_groups.new(name='keep'); vg = w.vertex_groups.new(name='shag')
    for v in w.data.vertices:
        if up(v.co) >= hmax * z_frac and v.co.z <= zmax - 0.42: keep.add([v.index], 1.0, 'REPLACE')
        tt = min(1.0, max(0.0, (up(v.co) - hmax * z_frac) / (hmax * 0.25))) * min(1.0, max(0.0, (zmax - 0.42 - v.co.z) / 0.3))
        vg.add([v.index], tt, 'REPLACE')
    mk = w.modifiers.new('mask', 'MASK'); mk.vertex_group = 'keep'
    tex = bpy.data.textures.new('woolnoise', 'CLOUDS'); tex.noise_scale = 0.035; tex.noise_depth = 2
    d = w.modifiers.new('lumps', 'DISPLACE'); d.texture = tex; d.strength = depth; d.mid_level = 0.15; d.texture_coords = 'LOCAL'; d.vertex_group = 'shag'
    sm_ = w.modifiers.new('soft', 'SMOOTH'); sm_.factor = 0.6; sm_.iterations = 4; sm_.vertex_group = 'shag'; sm_.invert_vertex_group = True
    return w
WOOL[0] = make_wool('#7f4f1f'); WOOL_DEPTH = 0.045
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
solidw(TM, 58.0, 63.06, grow=(58.54, 1.0)); solidw(DROPS, 61.0, 63.06)
NOSE_AX = (eye.copy(), ax.copy(), NL)
# sandstorm wall + sand streams at nose and eye (S44-S50); third eyelid
b4 = set(bpy.data.objects); desert.sandstorm(y=12.0, height=30.0, width=120.0); storm = new_since(b4); fx_col(storm, col); WIN.append((storm, 63.78, 75.08))
set_state(F(66.0)); e = bonep(eye_side); nz = nose_pt()
fxw(fx.sand_stream(nz + Vector((0.02, -0.04, 0.0)), wind=(1.0, 0.3, 0.05), n=500), 65.5, 70.3)
fxw(fx.sand_stream(e + Vector((0.05, -0.08, 0.0)), wind=(1.0, 0.3, 0.05), n=500), 67.3, 70.8)
fxw(fx.sand_stream(e + Vector((0.05, -0.08, 0.0)), wind=(1.0, 0.3, 0.05), n=700, bounce=True, seed=3), 70.8, 75.1)
lid3 = camel2._disc('lid3', 0.026, 1.0, 1.0, desert._soft('lid3m', '#dff4ff', 0.45), col)
lid3.matrix_world = Matrix.Translation(e + Vector((0, -0.006, 0))) @ Vector((0, -1, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
camel2._bone_parent(lid3, arm, 'Head_018'); fx_col([lid3], col); WIN.append(([lid3], 72.6, 73.9)); GROWS.append(([lid3], 72.68, 0.5, [lid3.scale.copy()], 'scale'))
LIDS = [o for o in EYES if o.name.startswith('hero_lid')]; LID_SC = [o.scale.copy() for o in LIDS]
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
b4 = set(bpy.data.objects); desert.acacia((6.5, 2.5, desert.G(6.5, 2.5)), h=4.2, R_=3.0, seed=7); tree2 = new_since(b4); WIN.append((tree2, 84.7, 90.3))
set_state(F(88.6)); mz = nose_pt()
b4 = set(bpy.data.objects); desert.thorn_branch(mz + Vector((-0.06, 0.08, 0.02)), length=0.9, seed=8); branch = new_since(b4); WIN.append((branch, 84.7, 92.3))
mouth = fx.mouth_cones((-60.0, 0.0, 40.0)); solidw(mouth, 92.2, 95.85)
TWIG = [o for o in mouth if o.name.startswith(('mtwig', 'mthorn'))]; TWIG_LOC = [o.location.copy() for o in TWIG]
# vein set far away (S67-S70, S74-S75)
vein = fx.vein((60.0, 0.0, 40.0)); solidw(vein, 100.3, 116.9)
OVALS = [o for o in vein if o.name.startswith('rbc_oval')]; OV_LOC = [o.location.copy() for o in OVALS]; OV_SC = [o.scale.copy() for o in OVALS]
ROUNDS = [o for o in vein if o.name.startswith('rbc_round')]
BURST = min(ROUNDS, key=lambda o: abs(o.location.x - 58.0)); BURST_SC = BURST.scale.copy()
# a small waterhole right in front of it: dry (S65) and full (S72-S73)
set_state(F(111.0)); md = muzzle((root, arm, meshes), (1, 0, -0.6)); WC = Vector((md.x + 0.25, 0.0, 0.0))
b4 = set(bpy.data.objects); desert.waterhole((WC.x, WC.y, 0.0), rx=0.75, ry=0.55); hole = new_since(b4)
HOLE_WATER = [o for o in hole if o.name.startswith('water')]
WIN.append(([o for o in hole if o not in HOLE_WATER], 97.3, 112.5)); WIN.append((HOLE_WATER, 108.78, 112.5))
set_state(F(111.0)); md = muzzle((root, arm, meshes), (1, 0, -0.6))
fxw(fx.ripples(Vector((md.x, md.y, 0.0)), n=3, r0=0.08), 110.2, 112.5, grow=(110.2, 0.6))
# the walk at the end: forward speed from the planted foot in the clip (no foot sliding)
def foot_speed():
    ys = []; f0 = F(T_WALK) + 1
    for f in range(f0, f0 + int(40 * walk.scale)):
        set_state(f); p = bonep(foot_side); ys.append((p.z, p.x))
    zmin = min(z for z, x in ys); st = [i for i, (z, x) in enumerate(ys) if z < zmin + 0.008]
    d = [ys[i][1] - ys[i + 1][1] for i in st if i + 1 < len(ys) and i + 1 in st]
    return sum(d) / max(1, len(d))
V_WALK[0] = abs(foot_speed()); print('WALK v', V_WALK[0])

toon_objs = meshes + [WOOL[0]]; finish(col, toon_objs)
for o in [o for o in bpy.data.objects if o.name.startswith('tuft')]: o.hide_render = True      # nothing between the camera and the camel

# ------------------------------------------------------------------ light / sky per shot
LIGHT = {'day': (4.2, (1.0, 0.97, 0.9), 0.0), 'night': (3.0, (0.7, 0.78, 1.0), -0.35), 'dawn': (3.6, (1.0, 0.86, 0.68), 0.0),
         'dusk': (3.4, (1.0, 0.72, 0.5), -0.1), 'storm': (3.2, (1.0, 0.8, 0.6), -0.05)}
def light(state):
    e, c, ex = LIGHT[state]; so.data.energy = e; so.data.color = c; sc.view_settings.exposure = ex
    sky.set_state({'storm': 'dawn'}.get(state, state))

# ------------------------------------------------------------------ anchors for the camera and the labels
def A(name, t):
    if name == 'o': return Vector((root_x(t), 0, 0))
    if name == 'o0': return Vector((0, 0, 0))
    if name == 'foot': p = bonep(foot_side, True); return Vector((p.x, p.y, max(0.0, p.z)))
    if name == 'belly': return bonep('Belly.002_08')
    if name == 'back': return bonep('Back.001_02')
    if name == 'body': return (bonep('Belly.002_08') + bonep('Back.001_02')) / 2
    if name == 'knee': return bonep(knee_side)
    if name == 'eye': return bonep(eye_side)
    if name == 'nose': return nose_pt()
    if name == 'snout': e_, a_, l_ = NOSE_AX; return e_ + a_ * 0.5 * l_
    if name == 'hump': return PK.copy()
    if name == 'mouthset': return Vector((-60.0, 0, 40.0))
    if name == 'vein': return Vector((60.0, 0, 40.0))
    if name == 'hole': return WC.copy()
    if name == 'branch': return mz.copy()
    if name == 'shrub': return Vector((1.2, -1.6, 0.15))
    raise KeyError(name)
FIXED = {'o0', 'mouthset', 'vein', 'hole', 'branch', 'shrub', 'hump'}

# (t0, t1, anchor, cam offset start, end, aim offset start, end, lens0, lens1, light)   offsets in ancestor units (x K for the grown camel)
S = [
 (0.00, 2.60, 'o', (1.5, -3.0, 7.5), (1.0, -2.2, 4.8), (0, 0.3, 0), (0, 0.3, 0), 30, 30, 'day'),
 (2.60, 5.04, 'o', (2.6, -7.5, 0.45), (3.2, -8.6, 0.55), (0, 0, 0.5), (0, 0, 0.45), 24, 24, 'day'),
 (5.04, 7.72, 'eye', (0.55, -1.0, 0.05), (0.42, -0.78, 0.04), (-0.1, 0, -0.06), (-0.1, 0, -0.06), 32, 36, 'day'),
 (7.72, 8.96, 'body', (0.1, -2.6, 0.12), (0.1, -2.25, 0.1), (0.05, 0, 0.0), (0.05, 0, 0.0), 34, 34, 'day'),
 (8.96, 10.90, 'foot', (0.45, -1.1, 0.12), (0.3, -0.85, 0.1), (-0.25, 0, 0.15), (-0.25, 0, 0.15), 32, 32, 'day'),
 (10.90, 11.74, 'back', (0.35, -0.55, 1.9), (0.3, -0.45, 1.6), (0.3, 0, 0), (0.3, 0, 0), 30, 30, 'day'),
 (11.74, 15.10, 'foot', (0.5, -1.2, 0.1), (0.35, -0.9, 0.08), (-0.2, 0, 0.12), (-0.2, 0, 0.12), 34, 34, 'day'),
 (15.10, 16.30, 'foot', (0.25, -0.7, 0.06), (0.18, -0.55, 0.05), (-0.05, 0, 0.08), (-0.05, 0, 0.08), 36, 38, 'day'),
 (16.30, 19.30, 'foot', (0.15, -0.62, 0.07), (0.12, -0.5, 0.06), (0, 0, 0.09), (0, 0, 0.09), 36, 36, 'day'),
 (19.30, 20.58, 'foot', (0.6, -1.4, 0.08), (0.5, -1.2, 0.08), (-0.1, 0, 0.15), (-0.1, 0, 0.15), 32, 32, 'day'),
 (20.58, 24.06, 'belly', (0.3, -2.2, -0.15), (0.25, -1.9, -0.15), (0, 0, -0.12), (0, 0, -0.12), 28, 28, 'day'),
 (24.06, 26.26, 'belly', (0.2, -0.9, -0.18), (0.15, -0.75, -0.18), (0, 0, -0.08), (0, 0, -0.08), 26, 26, 'day'),
 (26.26, 29.00, 'belly', (1.0, -1.8, -0.1), (0.9, -1.6, 0.05), (0, 0, 0), (0, 0, 0), 26, 26, 'day'),
 (29.00, 30.32, 'body', (0.15, -3.2, 0.1), (0.15, -2.9, 0.1), (0.05, 0, 0.05), (0.05, 0, 0.05), 28, 28, 'day'),
 (30.32, 33.42, 'body', (1.2, -3.0, 0.3), (1.0, -2.6, 0.2), (0, 0, -0.05), (0, 0, -0.05), 28, 28, 'night'),
 (33.42, 35.90, 'knee', (0.55, -1.25, 0.06), (0.45, -1.0, 0.06), (-0.2, 0, 0.12), (-0.2, 0, 0.12), 30, 30, 'night'),
 (35.90, 37.66, 'belly', (0.2, -1.8, -0.05), (0.15, -1.6, -0.05), (0, 0, -0.05), (0, 0, -0.05), 30, 30, 'night'),
 (37.66, 38.90, 'body', (0.8, -2.4, 0.3), (0.7, -2.2, 0.25), (0, 0, 0), (0, 0, 0), 30, 30, 'night'),
 (38.90, 41.22, 'back', (0.9, -1.8, 1.4), (0.8, -1.6, 1.2), (0, 0, 0), (0, 0, 0), 30, 30, 'day'),
 (41.22, 42.52, 'belly', (0.1, -0.9, 0.15), (0.08, -0.75, 0.12), (0, 0, 0.1), (0, 0, 0.1), 32, 32, 'day'),
 (42.52, 44.26, 'body', (1.2, -2.4, 0.2), (1.0, -2.0, 0.2), (0.3, 0, 0), (0.3, 0, 0), 30, 30, 'day'),
 (44.26, 46.46, 'back', (0.7, -1.4, 0.3), (0.55, -1.15, 0.25), (0, 0, -0.05), (0, 0, -0.05), 30, 30, 'day'),
 (46.46, 48.90, 'body', (0.2, -2.6, 0.1), (0.2, -2.3, 0.1), (0, 0, 0), (0, 0, 0), 28, 28, 'day'),
 (48.90, 50.36, 'body', (2.0, -4.5, 0.3), (1.8, -4.2, 0.3), (0, 0, 0.1), (0, 0, 0.1), 26, 26, 'dawn'),
 (50.36, 52.12, 'body', (-1.5, -4.4, 0.3), (-1.3, -4.0, 0.3), (0, 0, 0.1), (0, 0, 0.1), 26, 26, 'dusk'),
 (52.12, 53.58, 'body', (0.6, -2.6, 0.2), (0.8, -3.0, 0.2), (0, 0, 0.1), (0, 0, 0.1), 28, 28, 'night'),
 (53.58, 54.46, 'belly', (0.05, -0.8, 0.2), (0.04, -0.7, 0.18), (0, 0, 0.12), (0, 0, 0.12), 32, 32, 'day'),
 (54.46, 55.74, 'body', (1.6, -2.2, -0.2), (1.3, -1.8, -0.15), (0, 0, 0.1), (0, 0, 0.1), 28, 28, 'dawn'),
 (55.74, 58.04, 'nose', (-0.05, -0.6, 0.02), (-0.04, -0.5, 0.02), (0.05, 0, 0), (0.05, 0, 0), 40, 40, 'day'),
 (58.04, 63.06, 'snout', (0, -0.38, 0.03), (0, -0.3, 0.02), (-0.01, 0, 0), (-0.01, 0, 0), 45, 45, 'day'),
 (63.06, 63.78, 'nose', (-0.05, -0.55, 0.02), (-0.04, -0.5, 0.02), (0.05, 0, 0), (0.05, 0, 0), 40, 40, 'day'),
 (63.78, 65.54, 'body', (2.5, -4.0, 0.1), (2.3, -3.8, 0.15), (0, 6, 1.0), (0, 6, 1.2), 24, 24, 'storm'),
 (65.54, 67.30, 'nose', (0.05, -0.28, 0.01), (0.04, -0.24, 0.01), (0, 0, 0), (0, 0, 0), 42, 42, 'storm'),
 (67.30, 68.32, 'eye', (0.12, -0.42, 0.025), (0.1, -0.36, 0.02), (0.06, 0, -0.03), (0.06, 0, -0.03), 42, 42, 'storm'),
 (68.32, 70.78, 'nose', (0.04, -0.26, 0.01), (0.03, -0.22, 0.01), (0, 0, 0), (0, 0, 0), 42, 44, 'storm'),
 (70.78, 72.54, 'eye', (0.12, -0.42, 0.025), (0.1, -0.36, 0.02), (0.06, 0, -0.03), (0.06, 0, -0.03), 42, 42, 'storm'),
 (72.54, 73.90, 'eye', (0.06, -0.24, 0.01), (0.05, -0.2, 0.01), (0.02, 0, -0.01), (0.02, 0, -0.01), 45, 45, 'storm'),
 (73.90, 75.08, 'body', (0.6, -2.0, 0.2), (0.5, -1.8, 0.2), (0, 0, 0), (0, 0, 0), 28, 28, 'storm'),
 (75.08, 76.22, 'shrub', (0.3, -1.1, 0.15), (0.25, -0.9, 0.12), (0, 0, 0), (0, 0, 0), 32, 32, 'day'),
 (76.22, 78.10, 'body', (1.5, -4.0, 0.5), (1.3, -3.6, 0.45), (0, 0, 0), (0, 0, 0), 26, 26, 'day'),
 (78.10, 79.60, 'back', (0.6, -1.5, 0.4), (0.5, -1.25, 0.35), (0, 0, 0), (0, 0, 0), 30, 30, 'day'),
 (79.60, 83.98, 'hump', (0.5, -3.3, 0.0), (0.4, -2.9, 0.0), (0.15, 0, 0), (0.15, 0, 0), 32, 32, 'day'),
 (83.98, 84.72, 'body', (1.2, -3.0, 0.3), (1.1, -2.8, 0.3), (0, 0, 0), (0, 0, 0), 28, 28, 'day'),
 (84.72, 86.18, 'eye', (-0.6, -0.35, 0.15), (-0.5, -0.3, 0.12), (6.0, 2.0, 0.6), (6.0, 2.0, 0.6), 30, 30, 'day'),
 (86.18, 88.18, 'branch', (-0.05, -1.45, 0.0), (-0.05, -1.25, 0.0), (-0.05, 0, -0.12), (-0.05, 0, -0.12), 38, 38, 'day'),
 (88.18, 90.28, 'nose', (-0.03, -0.36, 0.0), (-0.03, -0.32, 0.0), (-0.03, 0, -0.03), (-0.03, 0, -0.03), 38, 38, 'day'),
 (90.28, 92.24, 'nose', (0.03, -0.24, 0.0), (0.02, -0.2, 0.0), (0, 0, -0.01), (0, 0, -0.01), 42, 42, 'day'),
 (92.24, 95.82, 'mouthset', (0, -6.0, 0), (0, -5.2, 0), (0, 0, 0), (0, 0, 0), 30, 30, 'day'),
 (95.82, 97.30, 'nose', (0.05, -0.4, 0.03), (0.04, -0.35, 0.03), (0, 0, 0), (0, 0, 0), 34, 34, 'day'),
 (97.30, 98.64, 'hole', (0.8, -2.0, 3.0), (0.7, -1.8, 2.7), (0, 0, 0), (0, 0, 0), 30, 30, 'day'),
 (98.64, 100.32, 'body', (0.2, -2.8, 0.1), (0.2, -2.5, 0.1), (0, 0, 0), (0, 0, 0), 28, 28, 'day'),
 (100.32, 104.04, 'vein', (-1.4, -4.0, 0), (-1.6, -3.6, 0), (-1.4, 0, 0), (-1.6, 0, 0), 32, 32, 'day'),
 (104.04, 107.26, 'vein', (0.4, -3.8, 0), (1.4, -3.6, 0), (0.4, 0, 0), (1.4, 0, 0), 32, 32, 'day'),
 (107.26, 108.78, 'body', (0.8, -2.4, 0.2), (0.7, -2.2, 0.2), (0, 0, 0), (0, 0, 0), 30, 30, 'day'),
 (108.78, 110.10, 'body', (1.5, -3.5, 0.6), (1.3, -3.2, 0.5), (0.5, 0, -0.2), (0.5, 0, -0.2), 26, 26, 'day'),
 (110.10, 112.50, 'nose', (0.05, -0.3, 0.03), (0.04, -0.26, 0.03), (0, 0, -0.01), (0, 0, -0.01), 34, 34, 'day'),
 (112.50, 114.36, 'vein', (-2.0, -2.2, 0), (-2.0, -1.8, 0), (-2.0, 0, 0), (-2.0, 0, 0), 32, 32, 'day'),
 (114.36, 116.86, 'vein', (1.2, -2.4, 0), (1.4, -2.0, 0), (1.2, 0, 0), (1.4, 0, 0), 32, 32, 'day'),
 (116.86, 118.72, 'body', (-1.6, -2.2, 0.0), (-1.4, -2.6, 0.1), (0.4, 0, 0.1), (0.6, 0, 0.1), 26, 26, 'day'),
 (118.72, 120.52, 'foot', (0.0, -0.9, 0.05), (0.0, -0.8, 0.05), (0, 0, 0.1), (0, 0, 0.1), 32, 32, 'day'),
 (120.52, 122.10, 'o0', (3.6, -4.2, 6.0), (1.5, -3.0, 7.5), (2.6, 0, 0), (0, 0.3, 0), 30, 30, 'day'),
]
def shot_of(t):
    for i, s in enumerate(S):
        if s[0] <= t < s[1]: return i
    return len(S) - 1


# ------------------------------------------------------------------ ONE CONTINUOUS CAMERA (aadi 2026-12-08 7:27 PM IST: "revert the camera back
# to the previous camera, like how Beaver and Prairie dogs were done"; beaver-v3/src/film_anim.py): every beat keeps its framing on that body
# part with a slow move, and the camera GLIDES (eased, arcing up by its travel) from one beat's framing into the next instead of cutting.
# Light/sky changes blend during the glide (time-lapse). The only breaks are planned dips to black where the camera dives into the
# mouth / the blood vessel sets and back out (allowed by C02).
FAR = ('mouthset', 'vein')
def spose(i, t):
    t0, t1, an, o0, o1, a0, a1, l0, l1 = S[i][:9]
    e = sm((t - t0) / max(1e-3, t1 - t0)); k = 1.0 if an in FIXED else K(t)
    base = A(an, t); loc = base + Vector(o0).lerp(Vector(o1), e) * k; tgt = base + Vector(a0).lerp(Vector(a1), e) * k
    if i == 31: loc = loc + Vector((0.02 * math.sin(t * 37), 0, 0.02 * math.sin(t * 29)))    # storm shake
    return loc, tgt, l0 + (l1 - l0) * e
DIPS = []; GL = []
for i in range(len(S) - 1):
    b = S[i + 1][0]
    if (S[i][2] in FAR) != (S[i + 1][2] in FAR): DIPS.append(b); GL.append(None); continue
    GL.append(min(0.55, 0.42 * (S[i][1] - S[i][0]), 0.42 * (S[i + 1][1] - S[i + 1][0])))
def _blend(pa, pb, w):
    d = (pa[0] - pb[0]).length
    return pa[0].lerp(pb[0], w) + Vector((0, 0, 1)) * min(0.6, 0.12 * d) * math.sin(math.pi * w), pa[1].lerp(pb[1], w), pa[2] + (pb[2] - pa[2]) * w
def cam_at(t):
    i = shot_of(t); p = spose(i, t)
    if i + 1 < len(S) and GL[i] is not None and t > S[i + 1][0] - GL[i]:
        g = GL[i]; w = sm((t - (S[i + 1][0] - g)) / (2 * g)); p = _blend(p, spose(i + 1, t), w)
    if i > 0 and GL[i - 1] is not None and t < S[i][0] + GL[i - 1]:
        g = GL[i - 1]; w = sm((t - (S[i][0] - g)) / (2 * g)); p = _blend(spose(i - 1, t), p, w)
    loc, tgt, lens = p
    for b in DIPS:                                   # dive in toward the subject before a dip, ease back out after it
        if b - 0.45 < t < b: loc = loc.lerp(tgt, 0.55 * sm((t - (b - 0.45)) / 0.45))
        elif b <= t < b + 0.45: loc = loc.lerp(tgt, 0.55 * (1 - sm((t - b) / 0.45)))
    if S[i][2] not in FAR: loc.z = max(loc.z, desert.G(loc.x, loc.y) + 0.04)
    return loc, tgt, lens
SKYMAP = {'storm': 'dawn'}
NIGHT_W = [0.0]
def light_at(t):
    i = shot_of(t); sa = S[i][9]; sb = sa; k = 0.0; W_ = 0.35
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
 ('arrows_in', '', 12.2, 13.2, lambda t: A('foot', t)),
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
 ('pill', 'DESERT-PROOF BLOOD', 107.5, 108.78, None),
 ('count', '100 LITRES', 110.5, 112.45, lambda t: A('nose', t) + Vector((0, 0, 0.16)) * K(t)),
]
SFX = [(2.4, 'lib:whoosh.mp3', -16), (2.45, 'lib:hoof_land.mp3', -12), (15.3, 'sfx:05_sizzle.mp3', -14), (15.8, 'sfx:06_yelp.mp3', -16),
       (16.52, 'sfx:02_pop.mp3', -10), (16.55, 'lib:whoosh.mp3', -18), (19.5, 'sfx:03_ding.mp3', -18), (21.8, 'sfx:05_sizzle.mp3', -22),
       (24.6, 'sfx:05_sizzle.mp3', -14), (26.52, 'sfx:02_pop.mp3', -10), (26.6, 'lib:whoosh.mp3', -14), (29.5, 'sfx:03_ding.mp3', -18),
       (33.52, 'sfx:02_pop.mp3', -10), (38.0, 'sfx:03_ding.mp3', -18), (40.0, 'sfx:05_sizzle.mp3', -16), (44.46, 'sfx:02_pop.mp3', -10),
       (52.2, 'lib:whoosh.mp3', -16), (54.86, 'sfx:03_ding.mp3', -18), (58.54, 'sfx:02_pop.mp3', -10), (61.4, 'lib:leak.mp3', -18),
       (62.74, 'sfx:03_ding.mp3', -18), (63.9, 'sfx:07_sandstorm.mp3', -12), (69.04, 'sfx:02_pop.mp3', -12), (71.26, 'sfx:02_pop.mp3', -10),
       (72.7, 'lib:whoosh.mp3', -20), (74.3, 'sfx:03_ding.mp3', -18), (75.3, 'sfx:08_stomach_growl.mp3', -14), (78.32, 'sfx:02_pop.mp3', -9),
       (81.2, 'sfx:09_record_scratch.mp3', -14), (82.1, 'lib:mud.mp3', -16), (84.34, 'sfx:03_ding.mp3', -18), (88.92, 'sfx:10_thorn_poke.mp3', -12),
       (90.4, 'sfx:02_pop.mp3', -10), (94.2, 'sfx:11_blood_squish_slide.mp3', -14), (96.2, 'sfx:03_ding.mp3', -18), (104.3, 'sfx:11_blood_squish_slide.mp3', -12),
       (107.6, 'sfx:03_ding.mp3', -18), (110.3, 'sfx:12_drinking.mp3', -10), (112.85, 'lib:pop.mp3', -10), (117.1, 'lib:hoof_land.mp3', -22)]
SFX += [(117.1 + 0.45 * k, 'lib:hoof_land.mp3', -24) for k in range(10)]

# ------------------------------------------------------------------ per-frame update
GLASS_STATE = [None]
def glass(which):
    if GLASS_STATE[0] == which: return
    mi = list(ORIG_MI)
    for i in {'nose': GLASS_NOSE, 'hump': GLASS_HUMP}.get(which, []): mi[i] = GI
    body.data.polygons.foreach_set('material_index', mi); body.data.update(); GLASS_STATE[0] = which
LIGHT_STATE = [None]
def update(f):
    t = T(f); set_state(f); s = stage(t)
    for objs, a, b in WIN:
        for o in objs: o.hide_render = not (a <= t < b)
    for objs, a, d, sc0, kind in GROWS:
        u = rp(t, a, d)
        for o, s0 in zip(objs, sc0):
            if kind == 'crumble': o.scale = s0 * (1.0 - 0.85 * u)
            else: o.scale = s0 * max(0.001, u)
    i = shot_of(t); s_ = S[i]
    glass('nose' if win(t, 58.04, 63.06) else 'hump' if win(t, 79.6, 83.98) else None)
    for p, s0 in zip(PADS, PAD_SC): p.scale = s0 * max(0.001, s['pads']); p.hide_render = s['pads'] < 0.01
    w = WOOL[0]; w.hide_render = s['wool'] < 0.05 or GLASS_STATE[0] == 'hump'; w.modifiers['lumps'].strength = WOOL_DEPTH * s['wool']
    for o, s0 in zip(LIDS, LID_SC): o.scale = s0 * (1.0 + 0.55 * s['lash'])
    for o, l0 in zip(TWIG, TWIG_LOC): o.location = l0 + Vector((0, 0, -0.7 * rp(t, 94.18, 1.1)))
    for k, (o, l0, s0) in enumerate(zip(OVALS, OV_LOC, OV_SC)):
        o.location = l0 + Vector((0.55 * max(0.0, t - 104.3) if t < 112.5 else 0.0, 0, 0))
        o.scale = Vector((s0.x, s0.y * (1.0 + 0.8 * rp(t, 115.5, 0.8)), s0.z)) if t > 114 else s0
    BURST.scale = BURST_SC * (1.0 + 0.6 * rp(t, 112.6, 0.4)); BURST.hide_render = t >= 112.85 and t < 116.9
    light_at(t)
    for o in night_objs: o.hide_render = NIGHT_W[0] < 0.5
    for objs, a, b, sc0 in POPS:                      # props ease in/out instead of popping inside the continuous shot
        u = min(rp(t, a, 0.3), 1.0 - rp(t, b - 0.25, 0.25))
        for o, s0 in zip(objs, sc0): o.scale = s0 * max(0.001, u)
    for o, l0 in zip(storm, STORM_LOC): o.location = l0 + Vector((0, 26.0 * (1.0 - rp(t, 63.5, 1.0)), 0))
    loc, tgt, lens = cam_at(t); k = K(t)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    for o in bpy.data.objects:
        if o.name.startswith(('pebble', 'rock')): o.hide_render = (o.matrix_world.translation - loc).length < 1.2 * k
    bpy.context.view_layer.update()
    return i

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
meta = dict(fps=FPS, n=N, step=step, cuts=[], dips=DIPS, sfx=SFX, labels=[], shots=[[s[0], s[1], s[2]] for s in S])
for f in frames:
    t = T(f)
    if OPTM.get('skip') == '1' and os.path.exists(os.path.join(OUTM, 'f_%04d.png' % f)) and not any(l0 <= t < l1 for _, _, l0, l1, _ in LABELS):
        print('SKIP', f, flush=True); continue
    i = update(f)
    if OPTM.get('dbg'):
        dgp = lambda v: tuple(round(c, 3) for c in v)
        print('DBG', f, 't=%.2f' % t, 'cam', dgp(sc.camera.location), 'back', dgp(bonep('Back.001_02')), 'belly', dgp(bonep('Belly.002_08')), 'PK', dgp(PK), 'root', dgp(root.location), 'K', round(K(t), 3), flush=True)
        print('DBG2D back', p2d(bonep('Back.001_02')), 'belly', p2d(bonep('Belly.002_08')), 'PK', p2d(PK), flush=True)
    for kind, txt, l0, l1, fn in LABELS:
        if l0 <= t < l1:
            xy = p2d(fn(t)) if fn else None
            for ff in range(f, f + step): meta['labels'].append([ff, kind, txt, xy])
    if OPTM.get('skip') == '1' and os.path.exists(os.path.join(OUTM, 'f_%04d.png' % f)):
        print('SKIP', f, flush=True); continue
    key_outlines([f], px=2.0)
    sc.render.filepath = os.path.join(OUTM, 'f_%04d.png' % f); bpy.ops.render.render(write_still=True)
    print('FRAME', f, 'shot', i + 1, flush=True)
mp = os.path.join(OUTM, 'anim_meta_%d_%d.json' % (frames[0], frames[-1]))
json.dump(meta, open(mp, 'w')); print('META', mp)
