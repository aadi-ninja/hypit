# Archer fish vs dragonfly, Gate 3 build: turnarounds next to aadi's photos, expressions, close-ups, scale, the mangrove creek
# set, and a motion test of the whole hunt (swim in, leap at the reed, the backward escape, aim, shot, fall, gulp).
#   blender -b --factory-startup --python build_gate3.py -- OUT_DIR [turn,motion,env]
# Writes OUT_DIR/turnaround.blend, motion.blend, environment.blend. Rendering happens on the GPU (run_gate3.py, viewport method).
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
BEAVER = os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))
for p in (SRC, BEAVER):
    if p not in sys.path: sys.path.insert(0, p)
import chars                                     # puts library and rigs on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
PARTS = set(argv[1].split(',')) if len(argv) > 1 else {'turn', 'motion', 'env'}
FPS = 30
T0 = time.time()
from mathutils import Vector, Euler

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import common, sky
    for m in ('common', 'lib3'):
        mod = sys.modules.get(m)
        if mod and hasattr(mod, 'MATS'): mod.MATS.clear()
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
    sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
    sky.build('world')
    return sc

def look(co, loc, target):
    d = Vector(target) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(name, loc, target, lens=40, clip=0.005):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = clip; cd.clip_end = 1000
    co = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(co); co.location = loc; look(co, loc, target); return co

def key_cam(co, f, loc, target):
    co.location = loc; look(co, loc, target); co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)

def const_all():
    """camera, visibility, expression keys step instead of blending (turnaround / env stills)"""
    ads = [o.animation_data for o in bpy.data.objects] + [o.data.animation_data for o in bpy.data.objects if o.data and hasattr(o.data, 'animation_data')]
    ads += [o.data.shape_keys.animation_data for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
    for ad in ads:
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path.startswith('pose.'): continue
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def save(name):
    p = os.path.join(OUT, name); bpy.ops.wm.save_as_mainfile(filepath=p); print('SAVED', p, '%.1f s' % (time.time() - T0), flush=True)

def show_only(rig, f0, f1):
    import common
    for o in [rig] + list(rig.children_recursive):
        common.vis(o, f0, True); common.vis(o, f1 + 1, False)

def head_world(rig):
    return rig.matrix_world @ ((rig.pose.bones['head'].head + rig.pose.bones['head'].tail) / 2)

def mouth_world(fish):
    """the snout tip as rendered: first ring of the gape tube, evaluated (r3: the swallowed fly landed on the forehead)"""
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in fish.children_recursive:
        if o.name.startswith(fish.name.replace('_rig', '') + '_gape'):
            ev = o.evaluated_get(dg); me = ev.to_mesh(); pts += [ev.matrix_world @ v.co for v in list(me.vertices)[:6]]; ev.to_mesh_clear()
    if not pts: return fish.matrix_world @ Vector(json.loads(fish['rigmeta'])['mouth'])
    return sum(pts, Vector()) / len(pts)

def eye_world(rig):
    eyes = [o for o in rig.children_recursive if o.name.startswith(rig.name.replace('_rig', '') + '_eye')]
    return min((o.matrix_world.translation for o in eyes), key=lambda v: v.y)

def fish_idle(fish, f0, f1, amp=0.35):
    ph = 0.0
    for f in range(f0, f1 + 1): ph += 2 * math.pi * 1.2 / FPS; chars.fish_pose(fish, f, amp=amp, phase=ph)

def fly_idle(fly, f0, f1, seed=0):
    """perched: wings held raised-forward; a quick wing flick and an abdomen bob now and then"""
    for f in range(f0, f1 + 1, 2):
        k = (f + seed * 17) % 48; flick = k < 6
        chars.fly_pose(fly, f, flap=(1.2 + 0.9 * math.sin(k * 1.1)) if flick else None, ab_lift=0.05 * math.sin(f * 0.13))

# ------------------------------------------------------------------------------------------------ turnaround, expressions, close-ups, scale
# 101-104 fish side/front/three_q/back   105-108 dragonfly (perched) side/front/three_q/back   109-112 fish moods
# 113-116 dragonfly moods   117 fish face (eye, pointed snout, gape)   118 fish aiming: mouth tip open, gill covers flared
# 119 dragonfly face (eyes red on top, grey below)   120 dragonfly wing (red-brown net, clear tip)   121 dragonfly in flight
# 122 scale: fish   123 scale: dragonfly (same camera + lens)
if 'turn' in PARTS:
    sc = fresh(); import common, sky
    from lib3 import key_outlines
    sky.set_state('day')
    fish = chars.archer_fish('fish'); fly = chars.dragonfly('fly')
    fish.location = (0, 0, 0.25); fly.location = (10.0, 0, 0.25)
    for o in [fish, fly] + list(fish.children_recursive) + list(fly.children_recursive): common.vis(o, 1, False)
    fish_idle(fish, 1, 140, amp=0.15); chars.set_mood(fish, 'calm', frame=1)
    for f in range(1, 141): chars.fly_pose(fly, f)
    chars.set_mood(fly, 'calm', frame=1)
    cam = camera('cam', (0, -1, 0), (0, 0, 0), lens=40); VIEWS = []; f = 101
    VW = (('side', (0.02, -1, 0.10)), ('front', (1, -0.02, 0.12)), ('three_q', (0.72, -0.72, 0.35)), ('back', (-1, -0.12, 0.2)))
    def turn(nm, rig, d, cx, tz):
        global f
        show_only(rig, f, f + 3)
        for vn, (dx, dy, dz) in VW:
            key_cam(cam, f, (cx + dx * d, dy * d, tz + dz * d), (cx, 0.0, tz)); VIEWS.append(nm + ' ' + vn); f += 1
    turn('archer fish', fish, 0.46, -0.01, 0.25)                         # 101-104
    turn('dragonfly', fly, 0.105, 10.0 - 0.012, 0.25)                     # 105-108
    for nm, rig, off in (('archer fish', fish, (0.14, -0.26, 0.03)), ('dragonfly', fly, (0.05, -0.075, 0.012))):
        show_only(rig, f, f + 3)
        for md in chars.MOODS:
            sc.frame_set(f); hp = head_world(rig)
            key_cam(cam, f, (hp.x + off[0], hp.y + off[1], hp.z + off[2]), (hp.x, hp.y, hp.z)); chars.set_mood(rig, md, frame=f)
            VIEWS.append(nm + ' ' + md); f += 1
    for rig in (fish, fly): chars.set_mood(rig, 'calm', frame=f)
    # 117 fish face
    show_only(fish, f, f + 1); sc.frame_set(f); e = eye_world(fish)
    key_cam(cam, f, (e.x + 0.10, e.y - 0.17, e.z + 0.02), (e.x + 0.06, 0.0, e.z - 0.01)); VIEWS.append('fish face'); f += 1
    # 118 aiming: mouth tip open a little, gill covers flared, determined
    chars.set_key(fish, 'm_open', 0.0, frame=f - 1); chars.set_key(fish, 'm_gill', 0.0, frame=f - 1)
    chars.set_key(fish, 'm_open', 0.35, frame=f); chars.set_key(fish, 'm_gill', 1.0, frame=f); chars.set_mood(fish, 'determined', frame=f)
    key_cam(cam, f, (e.x + 0.02, e.y - 0.22, e.z + 0.03), (e.x + 0.05, 0.0, e.z - 0.01)); VIEWS.append('fish shooting: gill covers snap shut'); f += 1
    chars.set_key(fish, 'm_open', 0.0, frame=f); chars.set_key(fish, 'm_gill', 0.0, frame=f); chars.set_mood(fish, 'calm', frame=f)
    # 119 dragonfly face, 120 wing, 121 in flight
    show_only(fly, f, f + 2); sc.frame_set(f); hp = head_world(fly)
    key_cam(cam, f, (hp.x + 0.045, hp.y - 0.035, hp.z + 0.012), (hp.x, hp.y, hp.z)); VIEWS.append('dragonfly face'); f += 1
    for b in ('fw_l', 'fw_r', 'hw_l', 'hw_r'):                           # wings laid flat for the wing close-up
        pb = fly.pose.bones[b]; pb.rotation_euler = (0, 0, 0); pb.keyframe_insert('rotation_euler', frame=f)
    key_cam(cam, f, (10.0 - 0.01, -0.035, 0.25 + 0.09), (10.0 - 0.01, -0.02, 0.25)); VIEWS.append('dragonfly wing from above'); f += 1
    chars.fly_pose(fly, f - 1); chars.fly_pose(fly, f, flap=0.9); chars.fly_pose(fly, f + 1)
    key_cam(cam, f, (10.0 + 0.09, -0.10, 0.25 + 0.05), (10.0 - 0.01, 0.0, 0.25)); VIEWS.append('dragonfly in flight'); f += 1
    # 122-123 scale: same camera and lens for both
    for nm, rig, cx in (('fish', fish, 0.0), ('dragonfly', fly, 10.0)):
        show_only(rig, f, f); key_cam(cam, f, (cx - 0.02, -0.55, 0.27), (cx - 0.02, 0.0, 0.25)); VIEWS.append('scale ' + nm); f += 1
    sc.frame_start, sc.frame_end = 101, f - 1; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    cam['views'] = json.dumps(VIEWS)
    const_all()
    key_outlines(range(101, f), px=3.6)
    save('turnaround.blend')

# ------------------------------------------------------------------------------------------------ hunt timeline (shared by motion + env)
# frames at 30 fps. Fish faces +x (heading 0); pitch > 0 = nose up. Positions are the fish rig origin (mid-body).
FISH_KEYS = [  # frame, (x, y, z), pitch
    (1, (-0.95, 0.30, -0.25), 0.0), (45, (-0.30, 0.22, -0.22), 0.0), (90, (0.32, -0.12, -0.24), 0.0), (100, (0.42, -0.20, -0.22), 0.6),
] + [  # r3: the leap is ONE parabolic arc of the body centre, pitched along the velocity, left of and in front of the reeds
    (106 + k, (0.46 + 0.30 * (k / 30), -0.20, -0.20 + 1.36 * (k / 30) * (1 - k / 30)), math.atan2(1.36 * (1 - 2 * k / 30), 0.30)) for k in range(0, 31, 3)
] + [
    (145, (0.70, 0.10, -0.26), -0.15), (172, (0.62, 0.56, -0.28), 0.0), (205, (0.0, 0.62, -0.28), 0.0),   # r4: swims off away from the reeds, loops back behind
    (230, (-0.40, 0.48, -0.24), 0.0), (247, (-0.10, 0.32, -0.20), 0.1), (262, (0.06, 0.30, -0.14), 0.7),
    (276, (0.111, 0.30, -0.105), 1.35), (290, (0.111, 0.30, -0.105), 1.35), (296, (0.113, 0.30, -0.104), 1.33),   # aim right UNDER the twig
    (302, (0.125, 0.30, -0.10), 1.2), (310, (0.21, 0.31, -0.085), 0.55), (316, (0.245, 0.31, -0.07), 0.6),       # reads the fall, waits
    (322, (0.25, 0.31, -0.066), 0.6), (330, (0.30, 0.31, -0.10), 0.1), (360, (0.62, 0.28, -0.22), 0.0)]          # mouth open, gulp, swims off
SHOT, HIT, SPLASH = 300, 308, 320
REED_LEAVE = 104                                    # the dragonfly is gone before she breaks the surface (~f111)

def herm(keys, f, idx):
    """cubic Hermite through (frame, value) keys with finite-difference tangents"""
    fr = [k[0] for k in keys]
    def val(j): v = keys[j][idx]; return Vector(v) if isinstance(v, (tuple, Vector)) else v
    if f <= fr[0]: return val(0)
    if f >= fr[-1]: return val(len(fr) - 1)
    i = max(j for j in range(len(fr)) if fr[j] <= f); i = min(i, len(fr) - 2)
    def tan(j):
        a, b = max(0, j - 1), min(len(fr) - 1, j + 1)
        if val(a) == val(j) or val(b) == val(j): return val(j) * 0.0      # holds stay holds
        return (val(b) - val(a)) / (fr[b] - fr[a])
    t0, t1 = fr[i], fr[i + 1]; u = (f - t0) / (t1 - t0); dt = t1 - t0
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return val(i) * h00 + tan(i) * (h10 * dt) + val(i + 1) * h01 + tan(i + 1) * (h11 * dt)

def fish_track(N):
    P = {f: herm(FISH_KEYS, f, 1) for f in range(1, N + 2)}; PT = {f: herm(FISH_KEYS, f, 2) for f in range(1, N + 2)}
    HD = {}; hd = 0.0
    for f in range(1, N + 1):
        v = P[f + 1] - P[f]; sp = math.hypot(v.x, v.y) * FPS
        if sp > 0.06:
            want = math.atan2(v.y, v.x)
            while want - hd > math.pi: want -= 2 * math.pi
            while want - hd < -math.pi: want += 2 * math.pi
            hd += (want - hd) * 0.25
        if 262 <= f <= 330:                                              # the aim and the dart point straight along +x
            hd = math.atan2(math.sin(hd), math.cos(hd)) * 0.8             # wrap first: never spin a full turn back
        HD[f] = hd
    return P, PT, HD

FLY_KEYS = [  # frame, (x, y, z), heading (0 = faces +x), flying?
    (1, None, math.pi, False), (REED_LEAVE, None, math.pi, False),
    (114, (1.06, 0.15, 0.30), math.pi, True), (122, (1.18, 0.16, 0.44), math.pi, True),      # BACKWARDS: up and away, still facing her
    (140, (0.95, 0.24, 0.62), math.pi, True), (158, (0.55, 0.30, 0.80), math.pi, True),
    (170, (0.34, 0.30, 0.78), math.pi, True), (176, None, math.pi, False)]                   # lands on the twig

def build_hunt(sc, W, N):
    """keys the fish, the dragonfly, the jet, the splashes and the ripples on the set; returns (fish, fly, beats)"""
    import common
    from common import toon, prim, outline
    fish = chars.archer_fish('fish'); fly = chars.dragonfly('fly')
    RT = Vector(W['REED_TIP']) + Vector((0, 0, 0.012)); PR = Vector(W['PERCH']) + Vector((0, 0, 0.009))
    # ---- fish
    P, PT, HD = fish_track(N)
    def pos_fn(t):
        f = int(round(t * FPS)) + 1; return P[f], HD[f], PT[f]
    def amp_fn(t):
        f = int(round(t * FPS)) + 1
        if 106 <= f <= 136: return 0.25                                  # in the air: body stiff
        if 268 <= f <= 299: return 0.18                                  # aiming, still: no ripple
        return 1.0
    chars.fish_path(fish, range(1, N + 1), pos_fn, fps=FPS, amp_fn=amp_fn)
    for f, m in ((1, 'calm'), (92, 'determined'), (126, 'surprised'), (150, 'calm'), (240, 'determined'), (326, 'happy')): chars.set_mood(fish, m, frame=f)
    for f, k, v in ((116, 'm_open', 0.0), (120, 'm_open', 1.0), (124, 'm_open', 0.0),        # snaps at the empty reed
                    (297, 'm_open', 0.0), (299, 'm_open', 0.3), (306, 'm_open', 0.0),
                    (SHOT - 1, 'm_gill', 0.0), (SHOT, 'm_gill', 1.0), (SHOT + 5, 'm_gill', 1.0), (SHOT + 10, 'm_gill', 0.0),
                    (SPLASH - 5, 'm_open', 0.0), (SPLASH - 2, 'm_open', 1.0), (SPLASH + 2, 'm_open', 1.0), (SPLASH + 4, 'm_open', 0.0)):   # open BEFORE the prey lands
        chars.set_key(fish, k, v, frame=f)
    # ---- dragonfly
    fly.rotation_euler = (0, 0, math.pi)
    def fly_pos(f):
        fl = [k for k in FLY_KEYS if k[1] is not None]
        if f <= REED_LEAVE: return RT, math.pi, False
        if f >= 176: return PR, math.pi, False
        ks = [(REED_LEAVE, tuple(RT))] + [(k[0], k[1]) for k in fl] + [(176, tuple(PR))]
        return herm(ks, f, 1), math.pi, True
    ph = 0.0
    for f in range(1, HIT + 1):
        p, hd, flying = fly_pos(f); fly.location = p; fly.rotation_euler = (0, 0, hd)
        if REED_LEAVE <= f < 122: fly.rotation_euler = (0.0, -0.35, hd)            # backwards: tail low, body tipped back
        fly.keyframe_insert('location', frame=f); fly.keyframe_insert('rotation_euler', frame=f)
        if flying: ph += 2.3; chars.fly_pose(fly, f, flap=ph, ab_lift=0.1)
        elif f % 2 == 1:
            k = f % 48; chars.fly_pose(fly, f, flap=(1.2 + 0.9 * math.sin(k * 1.1)) if k < 6 else None, ab_lift=0.05 * math.sin(f * 0.13))
    # hit: knocked off, tumbles down (free fall), wings flailing, lands right on her open mouth; pulled in; hidden once it closes
    g = 9.81
    sc.frame_set(SPLASH); M = mouth_world(fish)
    for f in range(HIT, SPLASH + 1):
        t = (f - HIT) / FPS; u = (f - HIT) / (SPLASH - HIT); z = max(W['level'] + 0.004, PR.z + 0.6 * t - 0.5 * g * t * t)
        fly.location = (PR.x + (M.x - PR.x) * u, PR.y + (M.y - PR.y) * u, z); fly.rotation_euler = (2.6 * t * 6, 0.8 * t * 5, math.pi + t * 3)
        fly.keyframe_insert('location', frame=f); fly.keyframe_insert('rotation_euler', frame=f)
        chars.fly_pose(fly, f, flap=(f - HIT) * 1.7 if f < SPLASH else None)
    for k in (1, 2, 3):
        sc.frame_set(SPLASH + k); Mk = mouth_world(fish); a = k / 3.0
        fly.location = Vector((M.x, M.y, W['level'] + 0.004)).lerp(Mk + Vector((0, 0, -0.004)), a); fly.rotation_euler = (0.2, 0.1, math.pi + 1.2)
        fly.scale = (1 - 0.3 * a,) * 3
        fly.keyframe_insert('location', frame=SPLASH + k); fly.keyframe_insert('rotation_euler', frame=SPLASH + k); fly.keyframe_insert('scale', frame=SPLASH + k)
    fly.scale = (1, 1, 1); fly.keyframe_insert('scale', frame=SPLASH)
    GULP_XY = (M.x, M.y)
    for f, m in ((1, 'calm'), (REED_LEAVE - 6, 'surprised'), (180, 'calm'), (HIT, 'surprised')): chars.set_mood(fly, m, frame=f)
    for o in [fly] + list(fly.children_recursive): common.vis(o, 1, True); common.vis(o, SPLASH + 4, False)   # swallowed: hidden once the mouth has closed
    # ---- the jet: water leaves the mouth as a stretched stream; its tail catches its tip; one heavy blob hits the dragonfly
    sc.frame_set(SHOT); m0 = mouth_world(fish); tgt = PR + Vector((0, 0, 0.01)); D = tgt - m0; L = D.length; d = D.normalized()
    WM = toon('jet', '#dff6ff', emit=True)
    jet = prim('cylinder', 'jet', (0, 0, 0), (1, 1, 1), WM, vertices=12); jet['kind'] = 'fx'; outline(jet, 0.002)
    for v in jet.data.vertices:
        v.co.z = (v.co.z + 1) / 2; k = 0.45 + 0.9 * v.co.z; v.co.x *= k; v.co.y *= k             # origin at the tail; thin tail, fat head (r2)
    jet.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    blob = prim('uv_sphere', 'jet_blob', (0, 0, 0), (1, 1, 1), WM, segments=14, ring_count=8); blob['kind'] = 'fx'; outline(blob, 0.002)
    for o in (jet, blob): common.vis(o, 1, False); common.vis(o, SHOT, True); common.vis(o, HIT + 1, False)
    for f, tail, tip, r in ((SHOT, 0.0, 0.03, 0.004), (SHOT + 3, 0.0, 0.42, 0.004), (SHOT + 5, 0.22, 0.72, 0.005), (SHOT + 7, 0.80, 0.97, 0.008), (HIT, 0.97, 1.0, 0.010)):
        jet.location = m0 + d * (tail * L); jet.scale = (0.0045, 0.0045, max(0.004, (tip - tail) * L))
        blob.location = m0 + d * (tip * L); blob.scale = (r, r, r * 1.3); blob.rotation_euler = jet.rotation_euler
        for o in (jet, blob): o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    # the blob bursts into spray on the dragonfly (r2: no spray before)
    rnd = __import__('random').Random(3)
    for i in range(10):
        a = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(-0.2, 1.0); sp = rnd.uniform(0.5, 1.1)
        v0 = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * 0.6, math.sin(el))) * sp + d * 0.5
        dr = prim('uv_sphere', 'spray_drop', tgt, (rnd.uniform(0.0025, 0.0045),) * 3, WM, segments=8, ring_count=5); dr['kind'] = 'fx'; outline(dr, 0.0012)
        common.vis(dr, 1, False); common.vis(dr, HIT, True); common.vis(dr, HIT + 12, False)
        for k in range(0, 12):
            t = k / FPS; dr.location = tgt + v0 * t + Vector((0, 0, -0.5 * 9.81 * t * t)); dr.keyframe_insert('location', frame=HIT + k)
    # ---- splashes: a ring + droplets where something breaks the surface
    def splash(name, f0, x, y, size, drops=7, up=0.9):
        rm = toon('splash', '#eefcff', emit=True)
        ring = prim('torus', name + '_ring', (x, y, W['level'] + 0.004), (1, 1, 1), rm, major_radius=1.0, minor_radius=0.12, major_segments=28, minor_segments=6)
        ring['kind'] = 'fx'; outline(ring, 0.002); common.vis(ring, 1, False); common.vis(ring, f0, True); common.vis(ring, f0 + 18, False)
        for f, s in ((f0, 0.15), (f0 + 6, 0.7), (f0 + 17, 1.15)):
            ring.scale = (size * s, size * s, size * s * 0.5); ring.keyframe_insert('scale', frame=f)
        for i in range(drops):
            a = 2 * math.pi * i / drops + 0.3; v0 = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, up)) * (size * 3.2)
            dr = prim('uv_sphere', name + '_drop', (x, y, 0), (size * 0.09,) * 3, rm, segments=8, ring_count=5); dr['kind'] = 'fx'; outline(dr, 0.0015)
            common.vis(dr, 1, False); common.vis(dr, f0, True)
            tl = 0
            for k in range(0, 20):
                t = k / FPS; z = W['level'] + v0.z * t - 0.5 * 9.81 * t * t
                if z < W['level'] and k > 1: tl = k; break
                dr.location = (x + v0.x * t, y + v0.y * t, z); dr.keyframe_insert('location', frame=f0 + k)
            common.vis(dr, f0 + max(tl, 2), False)
    sc.frame_set(108); mf = mouth_world(fish); splash('leap', 108, mf.x, mf.y, 0.08)
    splash('dive', 132, P[132].x, P[132].y, 0.07)
    splash('fall', SPLASH, GULP_XY[0], GULP_XY[1], 0.04, drops=6, up=0.6)
    splash('gulp', SPLASH + 3, GULP_XY[0], GULP_XY[1], 0.035, drops=5, up=0.5)
    BEATS = [dict(actor='fish', action='swim in', f0=1, f1=100), dict(actor='fish', action='leap at the reed (misses)', f0=100, f1=133),
             dict(actor='fly', action='backward escape', f0=REED_LEAVE, f1=122), dict(actor='fly', action='flies to the twig, lands', f0=122, f1=176),
             dict(actor='fish', action='loops back, slides in beneath', f0=133, f1=276), dict(actor='fish', action='aims (eyes underwater)', f0=276, f1=SHOT),
             dict(actor='fish', action='shoots: gill covers snap, jet becomes one blob', f0=SHOT, f1=HIT), dict(actor='fly', action='knocked off, falls', f0=HIT, f1=SPLASH),
             dict(actor='fish', action='waits at the splash point, gulps', f0=311, f1=SPLASH + 6)]
    return fish, fly, BEATS

# ------------------------------------------------------------------------------------------------ motion test on the set
# cam_wide: the whole hunt in one 9:16 frame (static). cam_fish: follows the fish. cam_fly: follows the dragonfly.
if 'motion' in PARTS:
    sc = fresh(); import common, sky, set as S
    from lib3 import key_outlines
    sky.set_state('day')
    W = S.build(); N = 360
    S.animate(W['ripples'], range(1, N + 1), fps=FPS)
    fish, fly, BEATS = build_hunt(sc, W, N)
    sc.frame_start, sc.frame_end = 1, N
    camera('cam_wide', (0.42, -1.85, 0.28), (0.45, 0.25, 0.25), lens=30)
    for name, rig, off, aim, lens in (('cam_fish', fish, (0.05, -0.95, 0.08), (0.0, 0.0, 0.05), 30), ('cam_fly', fly, (0.02, -0.24, 0.045), (0.0, 0.0, -0.01), 40)):
        cam = camera(name, (0, -1, 0), (0, 0, 0), lens=lens); sm = None
        for fr in range(1, N + 1):
            sc.frame_set(fr); p = rig.matrix_world.translation.copy()
            if rig is fly and fr > SPLASH + 2: p = Vector(W['PERCH']) + Vector((0.03, 0.01, -0.74))
            sm = p if sm is None else sm.lerp(p, 0.35 if rig is fly else 0.15)
            cy = sm.y + off[1]
            if sm.z + off[2] < W['level'] + 0.03: cy = min(cy, W['front_y'] - 0.12)   # below the surface: stay outside the cut face
            key_cam(cam, fr, (sm.x + off[0], cy, sm.z + off[2]), (sm.x + aim[0], sm.y + aim[1], sm.z + aim[2]))
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280; sc.eevee.taa_render_samples = 8
    sc['beats'] = json.dumps(BEATS)
    # ink widths are keyed per camera, so each camera gets its own file (same scene, re-keyed lines)
    for c, fn in (('cam_wide', 'motion.blend'), ('cam_fish', 'motion_fish.blend'), ('cam_fly', 'motion_fly.blend')):
        sc.camera = bpy.data.objects[c]; key_outlines(range(1, N + 1, 3), px=3.6); save(fn)

# ------------------------------------------------------------------------------------------------ the set, 9:16 stills with the cast in place
# 90: wide high three-quarter (the creek, the hero mangrove, the branch and twig over the water, the fish under it)
# 91: at the waterline: the fish aiming (mouth tip at the surface, eyes underwater), the dragonfly on the twig above
# 92: low, at the reed: the dragonfly perched on the reed tip, the fish below
# 93: underwater cutaway, the prop roots going into the water and the creek bed
if 'env' in PARTS:
    sc = fresh(); import common, sky, set as S
    from lib3 import key_outlines
    sky.set_state('day')
    W = S.build(); S.animate(W['ripples'], range(1, 120), fps=FPS)
    fish = chars.archer_fish('fish'); fly = chars.dragonfly('fly'); P, PT, HD = fish_track(360)
    RT = Vector(W['REED_TIP']) + Vector((0, 0, 0.012)); PR = Vector(W['PERCH']) + Vector((0, 0, 0.009))
    # each still takes the cast from a moment of the hunt: 90/91 <- f290 (aiming under the twig), 92 <- f100 (under the reed), 93 <- f205
    for dst, src, flyp, mood in ((90, 290, PR, 'determined'), (91, 290, PR, 'determined'), (92, 100, RT, 'determined'), (93, 205, PR, 'calm')):
        fish.location = P[src]; fish.rotation_euler = (0, -PT[src], HD[src]); fish.keyframe_insert('location', frame=dst); fish.keyframe_insert('rotation_euler', frame=dst)
        chars.fish_pose(fish, dst, amp=0.15 if src == 290 else 0.8, phase=dst * 1.3); chars.set_mood(fish, mood, frame=dst)
        fly.location = flyp; fly.rotation_euler = (0, 0, math.pi); fly.keyframe_insert('location', frame=dst); fly.keyframe_insert('rotation_euler', frame=dst)
        chars.fly_pose(fly, dst); chars.set_mood(fly, 'calm', frame=dst)
    sc.frame_start, sc.frame_end = 90, 93
    cam = camera('cam', (0.3, -2.6, 1.3), (0.3, 0.6, 0.1), lens=24)
    key_cam(cam, 90, (0.40, -1.55, 0.62), (0.12, 0.3, 0.22))
    key_cam(cam, 91, (0.05, -0.95, 0.12), (0.10, 0.3, 0.32))
    key_cam(cam, 92, (0.86, -0.22, 0.13), (0.93, 0.15, 0.06))
    key_cam(cam, 93, (-0.35, -1.20, -0.25), (0.0, 0.5, -0.30))
    const_all()
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
    key_outlines([90, 91, 92, 93], px=3.6)
    save('environment.blend')
print('GATE3 BUILD DONE %.1f s' % (time.time() - T0))
