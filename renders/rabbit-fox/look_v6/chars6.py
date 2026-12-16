# Rabbit vs fox look v6: the cartoon cast on the free rigs (look_v5/models.py pipeline).
#   fox(col)                      -> dict(root, arm, meshes)   orange fox, scary eye kit + big angry brow wedge, teeth
#   rabbit(col, kind)             kind 'mother' | 'newborn' | 'kit'
#   snarl(F, open_deg)            jaw open (teeth show)
# Units: metres. Fox fitted to 1.0 m nose-to-tail-tip, mother 0.42 m, kit 0.22 m, newborn 0.15 m.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
V5 = os.path.normpath(os.path.join(HERE, '..', 'look_v5'))
if V5 not in sys.path: sys.path.insert(0, V5)
import models, toon2

def _hex(h): return models._hex(h)

NEWBORN_PAL = {'brown': _hex('#f2aaa1'), 'cream': _hex('#f7c3ba'), 'pink': _hex('#e58f89'), 'nose': _hex('#d9817c'),
               'dark': _hex('#e9a097'), 'white': _hex('#f7c3ba')}
KIT_PAL = dict(models.RAB_PAL); KIT_PAL['brown'] = _hex('#9c6c44')

def _toon_meshes(meshes, sub=1):
    for m in meshes:
        if sub:
            sd = m.modifiers.new('sub', 'SUBSURF'); sd.levels = sub; sd.render_levels = sub
        for mt in m.data.materials:
            toon2.toonify(mt, shadow_tint=(0.72, 0.6, 0.7), mid=0.9, light=1.04, cuts=(0.3, 0.31), sat=1.0, val=1.0)   # exactly the approved look_v5 cartoon_test look

def _emat(n, hx): return models._emat(n, (*_hex(hx), 1))

def _bone_parent(o, arm, bone):
    mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone
    bpy.context.view_layer.update(); o.matrix_world = mw

def _frame(arm, body, p, side, r, fwd):
    """surface frame at the eye point (same maths as models.eye_kit): returns M (x fwd-ish, y up, z out of the face)"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg)
    inv = be.matrix_world.inverted(); p = Vector(p); side = Vector(side).normalized()
    ok, loc, nor, idx = be.ray_cast(inv @ (p - side * r * 3), inv.to_3x3() @ side)
    if not ok: return None
    s = be.matrix_world @ loc; n = (side * 0.6 + (be.matrix_world.to_3x3() @ nor).normalized() * 0.4).normalized()
    fv = Vector(fwd); xv = (fv - n * fv.dot(n)).normalized(); yv = n.cross(xv).normalized()
    if yv.z < 0: yv = -yv
    M = Matrix((xv, yv, n)).transposed().to_4x4(); M.translation = s
    return M

FOX_EYES = [((1.716, -0.037, 0.1935), (0.55, -0.8, 0.1)), ((1.716, 0.037, 0.1935), (0.55, 0.8, 0.1))]
RAB_EYES = [((-2.06, -14.24, 13.7), (-1, -0.3, 0.1)), ((2.06, -14.24, 13.7), (1, -0.3, 0.1))]

def fox_brow(arm, body, col, r):
    """big dark angry brow wedge over each eye, slanting DOWN toward the nose, standing a little off the fur so it is
    never swallowed by the head (v5's brow sat inside the fur)"""
    obs = []
    for p, side in FOX_EYES:
        M = _frame(arm, body, p, side, r, (1, 0, 0))
        if M is None: continue
        sgn = 1 if side[1] > 0 else -1
        k = float(os.environ.get('BROWK', 1.25))
        pts = [(-1.75, 0.5), (-1.6, 1.7), (0.3, 1.55), (1.95, 0.75), (2.1, -0.05), (0.9, 0.2), (-0.6, 0.45)]   # thick wedge, low at the nose end, eating the top of the eye
        me = bpy.data.meshes.new('fox_brow'); bm = bmesh.new()
        vs = [bm.verts.new((x * r * k, y * r * k, 0)) for x, y in pts]; bm.faces.new(vs)
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('fox_brow', me); col.objects.link(o)
        me.materials.append(_emat('fox_brow', '#1a0e09')); o['no_ink'] = True; o.lineart.usage = 'EXCLUDE'
        o.matrix_world = M @ Matrix.Translation((0, 0, r * float(os.environ.get('BROWOUT', 0.55))))
        obs.append(o)
    for o in obs: _bone_parent(o, arm, 'Bip01_Head_022')
    return obs

def fox_teeth(arm, col, fm):
    """two upper fangs + a row of small incisors on the upper jaw, two lower fangs on the jaw bone; white, no ink"""
    W = arm.matrix_world; H = arm.pose.bones['Bip01_Head_022']; J = arm.pose.bones.get('BN_Mouth_01_023')
    T = _emat('fox_teeth', '#fffaf0'); obs = []
    tip = Vector((float(os.environ.get('TX', 1.775)), 0, float(os.environ.get('TZ', 0.092))))   # front of the upper lip, load space
    sz = float(os.environ.get('TS', 0.010))
    for dy, L, up in ((0.022, 1.0, True), (-0.022, 1.0, True), (0.008, 0.45, True), (-0.008, 0.45, True), (0.0, 0.0, False)):
        if L == 0: continue
        c = models_cone(col, T, tip + Vector((-0.006 if abs(dy) > 0.015 else 0.0, dy, 0)), sz * L, down=True)
        obs.append((c, 'Bip01_Head_022'))
    for dy in (0.018, -0.018):
        c = models_cone(col, T, tip + Vector((-0.012, dy, -0.026)), sz * 0.8, down=False)
        obs.append((c, J.name if J else 'Bip01_Head_022'))
    for o, b in obs:
        o.matrix_world = W @ o.matrix_world; _bone_parent(o, arm, b)
    return [o for o, b in obs]

def models_cone(col, mat, p, h, down=True):
    me = bpy.data.meshes.new('tooth'); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=h * 0.32, radius2=0.0, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, -h / 2 if down else h / 2), verts=bm.verts)
    if down: bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, 'X'))
    bmesh.ops.translate(bm, vec=(0, 0, 0), verts=bm.verts)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tooth', me); col.objects.link(o); me.materials.append(mat)
    o.location = p; o['no_ink'] = True; o.lineart.usage = 'EXCLUDE'
    return o

def fox(col, length=1.0):
    root, arm, meshes = models.load_fox(col)
    acts = {}
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action: acts[o.name] = o.animation_data.action; o.animation_data.action = None
    bpy.context.scene.frame_set(0)
    models.cartoon_paint(meshes[0], models.fox_zone, models.FOX_PAL)
    if os.environ.get('BROW6', '0') == '1': fox_brow(arm, meshes[0], col, float(os.environ.get('FEYE', 0.0105)))
    teeth = fox_teeth(arm, col, meshes[0]) if os.environ.get('TEETH', '1') == '1' else []
    for n, a in acts.items(): bpy.data.objects[n].animation_data.action = a
    _toon_meshes(meshes)
    models.fit(root, meshes, length)
    return dict(root=root, arm=arm, meshes=meshes, teeth=teeth, kind='fox')

def snarl(F, deg):
    """open the jaw by deg (rotation of the mouth bone about the fox's side axis)"""
    arm = F['arm']; pb = arm.pose.bones.get('BN_Mouth_01_023')
    if pb is None or deg == 0: return
    h = F.get('hd', 0.0); side = Vector((-math.sin(h), math.cos(h), 0))     # the fox's side axis in world (it faces +x at heading 0)
    models.rot_world(arm, pb.name, tuple(side), deg)

def closed_eyes(arm, body, col, r):
    obs = []
    for p, side in RAB_EYES:
        M = _frame(arm, body, p, side, r, (0, -1, 0))
        if M is None: continue
        me = bpy.data.meshes.new('eye_shut'); bm = bmesh.new(); pts = []
        for i in range(13):                                   # thin crescent, curving down (sleeping)
            t = -1 + 2 * i / 12; pts.append((t * r, -0.35 * r * (1 - t * t)))
        top = [bm.verts.new((x, y + 0.09 * r, 0)) for x, y in pts]; bot = [bm.verts.new((x, y - 0.09 * r, 0)) for x, y in pts]
        for i in range(12): bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('eye_shut', me); col.objects.link(o)
        me.materials.append(_emat('eye_shut', '#5a2a26')); o['no_ink'] = True; o.lineart.usage = 'EXCLUDE'
        o.matrix_world = M @ Matrix.Translation((0, 0, 0.12 * r)); obs.append(o)
    for o in obs: _bone_parent(o, arm, 'Head_M_020')
    return obs

def rabbit(col, kind='mother', length=None, eyes_open=True):
    os.environ['EYES'] = '1' if (kind != 'newborn' and eyes_open) else '0'
    root, arm, meshes = models.load_rabbit(col)
    act = arm.animation_data.action; arm.animation_data.action = None
    bpy.context.scene.frame_set(0)
    pal = {'mother': models.RAB_PAL, 'kit': KIT_PAL, 'newborn': NEWBORN_PAL}[kind]
    models.cartoon_paint(meshes[0], models.rabbit_zone, pal)
    if kind == 'newborn' or not eyes_open: closed_eyes(arm, meshes[0], col, float(os.environ.get('REYE', 0.72)))
    arm.animation_data.action = act
    _toon_meshes(meshes, sub=1 if kind == 'mother' else 0)
    R = dict(root=root, arm=arm, meshes=meshes, kind=kind)
    R['length'] = length or {'mother': 0.42, 'kit': 0.22, 'newborn': 0.15}[kind]
    return R

def bone_scale(arm, bone, s):
    pb = arm.pose.bones.get(bone)
    if pb: pb.scale = (s, s, s) if isinstance(s, (int, float)) else s

def pose_rabbit(R, pose, base=8.0, extra=()):
    """FK pose from the hop clip (base frame), then world-axis rotations; babies get big heads / small ears"""
    arm = R['arm']; models.rabbit_pose(arm, pose, base_frame=base)
    for b, ax, d in extra:
        if b in arm.pose.bones: models.rot_world(arm, b, ax, d)
    if R['kind'] == 'newborn':
        bone_scale(arm, 'Head_M_020', 1.25)
        for b in arm.pose.bones:
            if b.name.startswith('Ear') and b.parent and not b.parent.name.startswith('Ear'): b.scale = (0.55, 0.55, 0.55)
    elif R['kind'] == 'kit':
        bone_scale(arm, 'Head_M_020', 1.3)
        for b in arm.pose.bones:
            if b.name.startswith('Ear') and b.parent and not b.parent.name.startswith('Ear'): b.scale = (0.8, 0.8, 0.8)
    bpy.context.view_layer.update()
    if R['kind'] == 'mother' and os.environ.get('PLANT', '0') == '1': plant_front(arm)
    models.fit(R['root'], R['meshes'], R['length'])

def _tipz(arm, names):
    W = arm.matrix_world; zs = [(W @ arm.pose.bones[n].tail).z for n in names if n in arm.pose.bones]
    return min(zs) if zs else None

def plant_front(arm, step=2.0, it=40):
    """swing the front legs (shoulder FK, world x axis) until the front paws reach the hind-paw floor"""
    names = [b.name for b in arm.pose.bones]
    fr = [n for n in names if n.startswith('front') and ('Toe' in n or 'Ankle' in n)]
    bk = [n for n in names if n.startswith('back') and ('Toe' in n or 'Ankle' in n)]
    sh = [n for n in names if n.startswith('frontRump')]
    kn = [n for n in names if n.startswith('frontKnee')]
    floor = _tipz(arm, bk)
    for i in range(it):
        gap = _tipz(arm, fr) - floor
        if abs(gap) < 0.15: break
        # straighten the knee first, then swing the shoulder forward-down (negative x = paw goes forward and down when upright)
        for n in kn: models.rot_world(arm, n, (1, 0, 0), -step if gap > 0 else step)
        for n in sh: models.rot_world(arm, n, (1, 0, 0), -step if gap > 0 else step)
    print('PLANT gap', round(_tipz(arm, fr) - floor, 3), 'fr', fr, 'bk', bk)

def place(C, x, y, z=0.0, heading=0.0):
    """move a fitted character (centred at origin, feet on z=0) to (x,y,z) facing `heading` (radians about z)"""
    root = C['root']
    models.turn(root, heading - C.get('hd', 0.0)); C['hd'] = heading
    lo, hi = models.bbox(C['meshes']); c = (lo + hi) / 2
    root.location += Vector((x - c.x, y - c.y, z - lo.z)); bpy.context.view_layer.update()

# rabbit faces -y at load; x is its side axis. Positive x rotation tips the nose down.
MOTHER_SIT = models.RABBIT_SIT   # approved v5 sit
MOTHER_SIT_V6 = [
    ('Root_M_02', (1, 0, 0), float(os.environ.get('M_ROOT', -26))),
    ('backHip_R_03', (1, 0, 0), 14), ('backHip_L_038', (1, 0, 0), 14),
    ('Spine2_M_012', (1, 0, 0), -4), ('Chest_M_013', (1, 0, 0), float(os.environ.get('M_CHEST', -6))),
    ('Neck_M_019', (1, 0, 0), float(os.environ.get('M_NECK', 14))), ('Head_M_020', (1, 0, 0), float(os.environ.get('M_HEAD', 12))),
    ('frontRump_R_014', (1, 0, 0), float(os.environ.get('M_FRONT', 34))), ('frontRump_L_032', (1, 0, 0), float(os.environ.get('M_FRONT', 34))),
    ('frontKnee_R_00', (1, 0, 0), float(os.environ.get('M_KNEE', -10))), ('frontKnee_L_034', (1, 0, 0), float(os.environ.get('M_KNEE', -10))),
    ('frontAnkle_R_016', (1, 0, 0), float(os.environ.get('M_ANK', -8))), ('frontAnkle_L_035', (1, 0, 0), float(os.environ.get('M_ANK', -8))),
    ('Ear_R_023', (1, 0, 0), 8), ('Ear_L_028', (1, 0, 0), 8),
]
CURL = [   # sleeping baby: back hunched, head tucked down, ears flat back
    ('Root_M_02', (1, 0, 0), 4), ('Spine2_M_012', (1, 0, 0), 10), ('Chest_M_013', (1, 0, 0), 10),
    ('Neck_M_019', (1, 0, 0), 26), ('Head_M_020', (1, 0, 0), 18),
    ('frontRump_R_014', (1, 0, 0), 10), ('frontRump_L_032', (1, 0, 0), 10),
    ('Ear_R_023', (1, 0, 0), -55), ('Ear_L_028', (1, 0, 0), -55),
]
KIT_REST = [
    ('Root_M_02', (1, 0, 0), -6), ('Neck_M_019', (1, 0, 0), 8), ('Head_M_020', (1, 0, 0), 4),
    ('frontRump_R_014', (1, 0, 0), 18), ('frontRump_L_032', (1, 0, 0), 18),
    ('Ear_R_023', (1, 0, 0), -20), ('Ear_L_028', (1, 0, 0), -20),
]
KIT_PILE = [   # snuggled: lying low, chin down on its paws, ears laid back
    ('Root_M_02', (1, 0, 0), 2), ('Spine2_M_012', (1, 0, 0), 6), ('Chest_M_013', (1, 0, 0), 4),
    ('Neck_M_019', (1, 0, 0), 14), ('Head_M_020', (1, 0, 0), 6),
    ('frontRump_R_014', (1, 0, 0), -12), ('frontRump_L_032', (1, 0, 0), -12),
    ('Ear_R_023', (1, 0, 0), -60), ('Ear_L_028', (1, 0, 0), -60),
]
