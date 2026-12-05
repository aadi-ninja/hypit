# Pistol shrimp film, gate: ~19 s motion test with the locked VO (two hardest stretches, one continuous camera each)
#   A  53.60-59.35 s  "The goby thrashes. She dives in first, he follows, and the eel bites an empty door."
#   B 126.45-139.75 s "Then she lets go. The claw snaps shut. A jet ... tears open a bubble ... It collapses in the eel's face"
#   blender -b --factory-startup --python motion.py -- OUT_DIR A|B [--res 1080] [--samples 16] [--frames a-b] [--save-blend]
# Frames go to OUT_DIR/<seg>/f_####.png (frame 1 = segment start time). post_motion.py adds captions/labels and the VO.
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'look'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d):
    if k in argv: i = argv.index(k); v = argv[i + 1]; del argv[i:i + 2]; return v
    return d
RES = int(opt('--res', '1080')); SAMPLES = int(opt('--samples', '16')); FR = opt('--frames', None)
SAVE = '--save-blend' in argv
if SAVE: argv.remove('--save-blend')
OUT, SEG = argv[0], argv[1]
FPS = 30
SEGS = {'A': (53.60, 59.35), 'B': (126.45, 139.75)}
T0, T1 = SEGS[SEG]; NF = int(round((T1 - T0) * FPS)) + 1
def F(t): return 1 + (t - T0) * FPS          # VO time -> frame (float)

# reuse the key-frame builders (world, cast placement, FX)
src = open(os.path.join(HERE, 'keyframes.py')).read().split('# ------------------------------------------------------------------ run')[0]
sys.argv = [sys.argv[0], '--', os.path.join(OUT, '_kf_unused')]
_keep = (OUT, SEG, RES, FR, SAVE, SAMPLES)
exec(compile(src, os.path.join(HERE, 'keyframes.py'), 'exec'))
OUT, SEG, RES, FR, SAVE, SAMPLES = _keep
sc_samples = None
from mathutils import Vector
import rig, world, common

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)

def key_cam(co, f, loc, target, lens=None):
    co.location = loc; d = Vector(target) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
    if lens: co.data.lens = lens; co.data.keyframe_insert('lens', frame=f)

def smooth_all():
    for o in bpy.data.objects:
        for ad in (o.animation_data, getattr(o.data, 'animation_data', None) if o.data else None):
            if ad and ad.action:
                for fc in ad.action.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

sc = fresh(); sc.eevee.taa_render_samples = SAMPLES; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
META = dict(seg=SEG, t0=T0, t1=T1, fps=FPS, nf=NF, labels=[])

if SEG == 'A':
    W = world.build('day', door='open'); z0 = W['z0']; H = W['H']
    # eel: comes in from far behind the door (the depth axis of the tall frame), S-curving over the sand to the door mouth
    pts = [(14, 96, 0), (-8, 76, 0), (8, 56, 0), (-5, 38, 0), (4, 22, 0), (-1, 11, 0)]
    pts = [(x, y, H(x, y) + 1.2) for x, y, _ in pts] + [(0.6, 3.4, z0 + 1.3), (0.2, 1.4, z0 + 0.8)]
    cv = rig.path_curve('eelpath', pts); bpy.context.view_layer.update(); L = cv.data.splines[0].calc_length()
    E = rig.eel('eel', cv, length=96.0, r=1.2)
    for t, s, j in ((53.6, L - 34, 0), (55.3, L - 19, 0), (57.0, L - 6.0, 0.2), (57.85, L - 0.6, 1.0), (58.2, L, 1.0), (58.32, L, 0.1), (58.8, L - 0.8, 0.0), (59.35, L - 1.6, 0.1)):
        rig.eel_pose(E, slide=s, jaw=j, f=F(t))
    # goby on the far rim facing the eel, tail on the door; thrash, then whips round and dives head first
    gx, gy = 0.3, 4.6; gz = H(gx, gy) - 0.2 + 1.3; g0 = (0, math.radians(-8), math.radians(90))
    G = rig.goby('goby', loc=(gx, gy, gz), rot=g0)
    R = G['root']
    def gkey(t, loc, rot):
        R.location = loc; R.rotation_euler = rot; R.keyframe_insert('location', frame=F(t)); R.keyframe_insert('rotation_euler', frame=F(t))
    gkey(53.6, (gx, gy, gz), g0); gkey(56.45, (gx, gy, gz), g0)
    gkey(56.62, (gx, gy - 0.6, gz + 0.6), (0, math.radians(-10), math.radians(-80)))       # whips round toward the door
    gkey(56.8, (0.1, 0.6, z0 - 0.2), (0, math.radians(60), math.radians(-90)))             # nose down into the hole
    gkey(57.05, (0.0, 0.2, z0 - 12.0), (0, math.radians(85), math.radians(-90)))            # gone
    rig.goby_bend(G, 0, f=F(53.6))
    t = 54.15; k = 0
    while t < 54.9:                                                                        # the thrash: big fast C-bends both ways
        rig.goby_bend(G, 55 if k % 2 == 0 else -55, f=F(t)); t += 0.085; k += 1
    rig.goby_bend(G, 0, f=F(55.1))
    for t, a in ((55.6, 16), (55.75, -16), (55.9, 10), (56.05, -10), (56.45, 0), (56.62, 30), (56.75, -25), (56.9, 20), (57.05, 0)):
        rig.goby_bend(G, a, f=F(t))
    # shrimp: outside digging with her feeler on his tail, then turns and dives in first
    p0 = (-1.0, -2.9, H(-1.0, -2.9) + 0.62)
    S = rig.shrimp('shrimp', loc=p0, rot=(0, 0, math.radians(75)))
    Rs = S['root']
    def skey(t, loc, yaw, pitch=0.0):
        Rs.location = loc; Rs.rotation_euler = (0, math.radians(pitch), math.radians(yaw))
        Rs.keyframe_insert('location', frame=F(t)); Rs.keyframe_insert('rotation_euler', frame=F(t))
    skey(53.6, p0, 75); skey(54.75, p0, 75)
    skey(55.05, (-0.9, -2.8, p0[2]), 105)                                    # flinches on the thrash
    skey(55.35, (-0.5, -1.4, z0 + 0.1), 95, pitch=25)                        # "dives"
    skey(55.62, (-0.1, -0.2, z0 - 1.8), 92, pitch=60)
    skey(55.95, (0.0, 0.2, z0 - 6.5), 90, pitch=72)
    for i, t in enumerate([53.6 + 0.1 * k for k in range(60)]):
        moving = 54.8 < t < 56.0
        rig.shrimp_pose(S, f=F(t), legs=(t - 53.6) * (26 if moving else 4), claw=0, arm=(-4 + 3 * math.sin(t * 9) if not moving else -20, 10), ant=(0, 0) if t < 54.75 else (25, 30))
    # her feeler rests on his tail (aimed once, keyed at the start; it lifts off when she spins)
    bpy.context.view_layer.update()
    aim_antenna(S, R.matrix_world @ Vector((-4.6, 0, 0.6))); S['ant'][1].keyframe_insert('rotation_euler', frame=1); S['ant'][1].keyframe_insert('rotation_euler', frame=F(54.7))
    
    # camera: high 3/4 on the pair with the eel coming in from the right; drifts in and follows the dive to the door
    co = cam((-11.0, -12.0, z0 + 10.0), (0.6, 3.0, z0 - 1.5), lens=30)
    key_cam(co, 1, (-15.0, -17.0, z0 + 17.0), (2.0, 13.0, z0 - 2.0), 30)
    key_cam(co, F(54.7), (-12.0, -13.0, z0 + 12.0), (1.0, 6.0, z0 - 1.5), 30)
    key_cam(co, F(55.3), (-10.0, -11.0, z0 + 9.5), (0.5, 3.0, z0 - 1.5), 30)
    key_cam(co, F(56.6), (-9.0, -10.0, z0 + 9.0), (0.4, 2.2, z0 - 1.5), 30)
    key_cam(co, F(58.1), (-8.5, -9.5, z0 + 9.0), (0.6, 1.8, z0 - 1.0), 30)
    key_cam(co, NF, (-8.4, -9.3, z0 + 9.0), (0.6, 1.7, z0 - 1.0), 30)
    META['labels'] = [dict(kind='danger', t0=54.1, t1=55.0, obj='goby', off=[-3.0, 0, 0.5]), dict(kind='cross', t0=58.3, t1=59.35, world=[0.0, 0.0, z0 + 0.5])]
else:
    W = world.build('day', cut='side', door='open'); z0 = W['z0']; T = W['TUN']
    pts = eel_down(W, 2); cv = rig.path_curve('eelpath', pts); bpy.context.view_layer.update(); L = cv.data.splines[0].calc_length()
    E = rig.eel('eel', cv, length=96.0, r=1.2)
    for t, s, j in ((126.45, L, 0.55), (128.5, L, 0.6), (138.2, L, 0.6), (138.45, L - 3.5, 0.0), (139.0, L - 9.0, 0.0), (139.75, L - 13.0, 0.05)):
        rig.eel_pose(E, slide=s, jaw=j, f=F(t))
    p = tun_at(W, 4).lerp(tun_at(W, 5), 0.4); S = rig.shrimp('shrimp', loc=(p.x, p.y, p.z + 0.62 * 0.9), rot=(0, math.radians(-22), math.radians(-90)), scale=0.9)
    rig.shrimp_pose(S, leftbig=True, bigvis=False, armL=(-8, 0), legs=0.0)
    for t, c in ((126.45, 88), (127.3, 95), (128.5, 95), (128.57, 0), (139.75, 0)):            # held cocked, pulled to the latch, SNAP in 2 frames
        rig.shrimp_pose(S, clawL=c, f=F(t))
    for t, a in ((126.45, -8), (128.5, -8), (128.6, -3), (129.0, -8)):                          # snap recoil
        rig.shrimp_pose(S, armL=(a, 0), f=F(t))
    q = tun_at(W, 5); G = rig.goby('goby', loc=(q.x, q.y + 1.0, q.z - 0.2 + 1.3 * 0.7), rot=(0, 0, math.radians(80)), scale=0.7, dorsal_up=0.2)
    sc.frame_set(int(F(128.5))); bpy.context.view_layer.update()
    tip = S['bigclawL'].matrix_world @ Vector((2.5, 0, -0.1)); face = snout_pos(E)
    mid = tip.lerp(face, 0.55)
    B = bubble(tuple(mid), 1.0, jet_from=tuple(tip))
    glint = bpy.data.objects['bubble_glint']; glint.parent = B; glint.matrix_parent_inverse = B.matrix_world.inverted()
    for t, r in ((126.45, 0.001), (128.55, 0.001), (128.62, 0.08), (129.9, 0.22), (133.4, 0.4), (135.15, 0.72), (137.6, 0.74), (138.18, 0.74), (138.32, 0.001), (139.75, 0.001)):
        B.scale = (r, r, r); B.keyframe_insert('scale', frame=F(t))
    for o in [o for o in bpy.data.objects if o.name.startswith('jet')]: bpy.data.objects.remove(o, do_unlink=True)
    # the jet: a white cone from the claw tip to the bubble, grows out of the claw in 3 frames
    d = (mid - tip); Lj = d.length
    jm = P.blended(bpy.data.materials.new('jetm')); jm.use_nodes = True; nt = jm.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value = rgb('#f2fdff'); tr_ = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx_ = nt.nodes.new('ShaderNodeMixShader'); mx_.inputs[0].default_value = 0.8; nt.links.new(tr_.outputs[0], mx_.inputs[1]); nt.links.new(e_.outputs[0], mx_.inputs[2])
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx_.outputs[0], o_.inputs[0]); jm['_fog'] = 1
    jet = common.prim('cone', 'jetcone', (0, 0, 0), (1, 1, 1), jm, vertices=24)
    jet.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 1)))        # base at origin, tip at z=2
    jet.data.transform(__import__('mathutils').Matrix.Diagonal((0.45, 0.45, 0.5, 1.0)))   # radius 0.28, length 1
    jet.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler(); jet.location = mid       # wide end at the bubble, point at the claw
    for t, s in ((126.45, 0.001), (128.56, 0.001), (128.66, Lj), (135.3, Lj), (135.6, 0.001), (139.75, 0.001)):
        jet.scale = (1, 1, s); jet.keyframe_insert('scale', frame=F(t))
    fl = flash_ring(tuple(mid), 1.0)
    for t, r in ((126.45, 0.001), (138.25, 0.001), (138.32, 1.4), (138.45, 2.4), (138.65, 0.001), (139.75, 0.001)):
        fl.scale = (r, r, r); fl.keyframe_insert('scale', frame=F(t))
    # camera: side-on in the cutaway, pushes in on the claw for "snaps shut", rides the jet to the bubble, pulls back for the collapse
    hinge = S['dactylL'].matrix_world.translation.copy()
    body = S['root'].matrix_world.translation.copy(); c0 = (body + face) / 2 + Vector((0, 1.0, 2.2))
    co = cam(tuple(c0 + Vector((-34, 0, 2.5))), tuple(c0), lens=24)
    key_cam(co, 1, c0 + Vector((-34, 0.3, 2.5)), c0 + Vector((0, 0.3, 0.3)), 24)
    cb = (body * 0.55 + face * 0.45) + Vector((0, 0, 2.2))                                            # both heroes in frame
    key_cam(co, F(127.9), cb + Vector((-28, 0.0, 2.0)), cb + Vector((0, 0.0, 0.3)), 24)             # push in on "the claw"
    key_cam(co, F(129.4), cb + Vector((-26, -0.3, 2.0)), cb + Vector((0, -0.3, 0.3)), 24)
    key_cam(co, F(133.3), (mid + Vector((0, 0, 2.2))).lerp(cb, 0.5) + Vector((-24, 0, 1.8)), (mid + Vector((0, 0, 2.2))).lerp(cb, 0.5) + Vector((0, 0, 0.3)), 24)   # the bubble = the weapon
    key_cam(co, F(135.4), (mid + Vector((0, 0, 2.2))).lerp(cb, 0.4) + Vector((-23, 0, 1.6)), (mid + Vector((0, 0, 2.2))).lerp(cb, 0.4) + Vector((0, 0, 0.3)), 24)
    key_cam(co, F(137.9), (mid + Vector((0, 0, 2.2))).lerp(cb, 0.4) + Vector((-24, 0, 1.8)), (mid + Vector((0, 0, 2.2))).lerp(cb, 0.4) + Vector((0, 0, 0.4)), 24)
    key_cam(co, NF, c0 + Vector((-36, -2.0, 2.5)), c0 + Vector((0, -2.0, 0.6)), 24)                   # pull back: the eel recoils up the shaft
    META['labels'] = [dict(kind='sign', t0=129.9, t1=133.3, world=list(mid + Vector((0, 0, 2.6))), text='90 km/h'),
                      dict(kind='burst', t0=138.25, t1=139.4, world=list(mid + Vector((0, 0, 1.8))), text='CRACK!')]
smooth_all()
# claw snap / jaw snap must stay sharp: constant interpolation on the snap keys
for o in bpy.data.objects:
    if o.name.startswith('shrimp_dactyl') and o.animation_data:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
P.apply_fog(skip=('surface', 'hood', 'bubble'))
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9
# per-frame label anchors in pixels (1080x1920 space)
for lb in META['labels']:
    tr = []
    for f in range(int(F(lb['t0'])), int(F(lb['t1'])) + 1):
        sc.frame_set(f)
        if 'obj' in lb: w = bpy.data.objects[lb['obj']].matrix_world @ Vector(lb['off'])
        else: w = Vector(lb['world'])
        tr.append([f] + px(w))
    lb['track'] = tr
os.makedirs(os.path.join(OUT, SEG), exist_ok=True)
json.dump(META, open(os.path.join(OUT, SEG, 'meta.json'), 'w'))
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, SEG, 'motion_%s.blend' % SEG))
exec(open('/tmp/mdbg.py').read()) if os.environ.get('MDBG') else None
STEP = int(os.environ.get('MSTEP', '1'))
a, b = (1, NF) if not FR else map(int, FR.split('-'))
for f in range(a, b + 1, STEP):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, SEG, 'f_%04d.png' % f); bpy.ops.render.render(write_still=True)
    print('FRAME', SEG, f, NF, flush=True)
