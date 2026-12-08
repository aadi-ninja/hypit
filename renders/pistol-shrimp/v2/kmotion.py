# Pistol shrimp KEY gate motion test (Lockopia cuts): VO 46.14-62.55 s
#   "One day, a snake eel glides toward her. The goby thrashes. She dives in first, he follows, and the eel bites an empty door.
#    But with the eel still out there, she can't go far to eat. So she waits in the doorway. A fish drifts past. Crack!
#    It stops swimming, and she drags it in."
#   blender -b --factory-startup --python kmotion.py -- OUT [res=540] [samples=2] [frames=a-b] [step=1]
# Frame 1 = VO 46.14 s, 30 fps. Shots cut ~0.2 s before their word (shots.json is written for the post step).
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 540))
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector as V, Matrix
import kbase as K
K.setup('day', RES, int(OPT.get('samples', 2)))
sc = bpy.context.scene; cam = K.cam; reef = K.reef; rig = K.rig
FPS = 30; T0, T1 = 46.14, 62.55; NF = int(round((T1 - T0) * FPS)) + 1
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
def F(t): return int(round(1 + (t - T0) * FPS))
M = reef.mound(0, 0)

def key_obj(o, t, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=F(t))
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=F(t))

def key_vis(objs, t, vis):
    for o in objs:
        o.hide_render = not vis; o.keyframe_insert('hide_render', frame=F(t))

def rad(*a): return tuple(math.radians(x) for x in a)

# ------------------------------------------------------------------ eel: one S-curved path ending in the door
pts = [(1.6, 1.9), (1.25, 1.35), (1.05, 1.15), (0.72, 1.02), (0.62, 0.72), (0.36, 0.66), (0.3, 0.4), (0.12, 0.24), (0.1, 0.09),
       (0.045, 0.03, reef.G(0.045, 0.03) + 0.012), (0.01, 0.006, M + 0.006)]
K.clear_path([p[:2] for p in pts], 0.06)
K.new_eel(pts)
E = K.ea; cu = E['curve']; bpy.context.view_layer.update(); Lc = cu.data.splines[0].calc_length()
def eel_back(t, d_m, jaw=None):
    """key the eel with its snout d_m metres short of the door"""
    rig.eel_pose(E, slide=Lc - 4.6 - d_m * 100, f=F(t))
    if jaw is not None: rig.eel_pose(E, jaw=jaw, f=F(t))
eel_back(T0, 0.62, 0.0); eel_back(47.4, 0.48); eel_back(47.9, 0.34); eel_back(48.7, 0.24); eel_back(50.6, 0.2); eel_back(51.6, 0.07, 0.0)
eel_back(52.05, 0.03, 0.9); eel_back(52.48, 0.0, 1.0); eel_back(52.62, 0.0, 0.05); eel_back(53.3, 0.02, 0.0)
eel_back(54.0, 0.12); eel_back(55.4, 0.3); eel_back(62.55, 0.42)

# ------------------------------------------------------------------ goby: on the rim, alarm thrash, dives head first
gr, ga = K.gr, K.ga
gyaw = math.degrees(math.atan2(0.6, 0.45))      # looking up-path toward the eel
gpos = V((-0.03, -0.012, 0)); K.place_goby(gpos[:2], gyaw); g0 = gr.location.copy()
key_obj(gr, T0, g0, rad(0, 0, gyaw)); key_obj(gr, 48.75, g0, rad(0, 0, gyaw))
t = 48.75; k = 0
for t_, a in [(T0, 0), (48.6, 0), (48.8, 9)]: rig.goby_bend(ga, a, f=F(t_))
t = 48.9
while t < 51.15:                                  # hard thrash ~5 Hz
    rig.goby_bend(ga, 26 * (1 if k % 2 else -1), f=F(t)); t += 0.1; k += 1
rig.goby_bend(ga, 0, f=F(51.3))
# turn to the door, then dive head first (the door is open at the origin)
into = math.degrees(math.atan2(-g0.y, -g0.x))
key_obj(gr, 51.15, g0, rad(0, 0, gyaw)); key_obj(gr, 51.35, g0 + V((0.004, 0.002, 0.003)), rad(0, 30, into))
key_obj(gr, 51.6, V((0.012, 0.004, M + 0.006)), rad(0, 75, into)); key_obj(gr, 51.9, V((0.03, 0.01, M - 0.06)), rad(0, 85, into))
key_obj(gr, 62.55, V((0.03, 0.01, M - 0.06)), rad(0, 85, into))

# ------------------------------------------------------------------ shrimp: out digging -> dives in -> peeks -> waits cocked -> crack -> drags fish in
sr, sa = K.sr, K.sa
def place(xy, yaw, pitch=0.0, z=None, **pose):
    """compute a root location for a settled pose (no keys)"""
    sr.rotation_euler = rad(0, pitch, yaw); K.OC.shrimp_pose(sa, **pose); bpy.context.view_layer.update()
    K.cast.settle(sr, K.sm, xy, reef.G(*xy) if z is None else z); return sr.location.copy()
out_xy = (0.055, -0.03); yaw_out = 160
P_out = place(out_xy, yaw_out, step=0.2, feel=0.6)
# her right feeler rests on the goby's tail while she is out
K.antenna_to(gr.matrix_world @ V((-4.4, 0, 0)))
ant = sa['ant'][1]; ant_rot = tuple(ant.rotation_euler)
ant.keyframe_insert('rotation_euler', frame=F(T0)); ant.keyframe_insert('rotation_euler', frame=F(49.6))
# digging steps while out (legs) + claw pats
for i, t in enumerate([T0 + x * 0.25 for x in range(15)]):
    rig.shrimp_pose(sa, f=F(t), legs=i * 1.2, arm=(-15 if i % 2 else 5, 0))
key_obj(sr, T0, P_out, rad(0, 0, yaw_out)); key_obj(sr, 50.05, P_out, rad(0, 0, yaw_out))
# dive: run to the door and down
yaw_in = math.degrees(math.atan2(-P_out.y, -P_out.x))
key_obj(sr, 50.4, V((0.026, -0.01, M + 0.006)), rad(0, 10, yaw_in)); rig.shrimp_pose(sa, f=F(50.4), legs=6.0, ant=(0, 0), arm=(0, 0))
key_obj(sr, 50.7, V((0.004, 0.0, M - 0.004)), rad(0, 60, yaw_in)); key_obj(sr, 51.05, V((-0.004, 0.0, M - 0.05)), rad(0, 80, yaw_in))
key_obj(sr, 54.5, V((-0.004, 0.0, M - 0.05)), rad(0, 80, yaw_in))
# peek / wait in the doorway, facing where the fish will come from
yaw_d = 180
sr.rotation_euler = rad(0, -22, yaw_d); K.OC.shrimp_pose(sa, feel=0.3); P_door = V((-0.004, 0.0, M + 0.005))   # root over the hole, abdomen down the shaft
P_peek = P_door + V((0.005, 0.0, -0.002))
key_obj(sr, 55.0, P_peek + V((0, 0, -0.02)), rad(0, -22, yaw_d - 30)); key_obj(sr, 55.45, P_peek, rad(0, -22, yaw_d - 25))
key_obj(sr, 55.95, P_peek, rad(0, -22, yaw_d + 20)); key_obj(sr, 56.45, P_peek, rad(0, -22, yaw_d - 15))
key_obj(sr, 57.1, P_door, rad(0, -22, yaw_d)); key_obj(sr, 61.55, P_door, rad(0, -22, yaw_d))
rig.shrimp_pose(sa, f=F(T0), claw=0); rig.shrimp_pose(sa, f=F(57.35), claw=0); rig.shrimp_pose(sa, f=F(57.85), claw=95)
rig.shrimp_pose(sa, f=F(60.17), claw=95); rig.shrimp_pose(sa, f=F(60.24), claw=0)
# drag in: claw to the fish, back down the hole
key_obj(sr, 61.85, P_door + V((-0.006, 0.0, 0.002)), rad(0, -18, yaw_d)); key_obj(sr, 62.55, P_door + V((0.01, 0.0, -0.02)), rad(0, -45, yaw_d))

bpy.ops.mesh.primitive_torus_add(major_radius=0.0165, minor_radius=0.0045, location=(0, 0, M + 0.0012))
rim = bpy.context.object; rim.name = 'door_rim'; rim.scale.z = 0.55; bpy.ops.object.shade_smooth(); rim.data.materials.append(K._mat_sand()); K._track(rim, ink=True)
_rr = random.Random(21)
for i in range(14):
    a_ = i * 6.283 / 14 + _rr.uniform(-0.15, 0.15); r_ = 0.021 + _rr.uniform(0, 0.004)
    pb = reef.rock((math.cos(a_) * r_, math.sin(a_) * r_, M + 0.0015), _rr.uniform(0.0018, 0.003), 400 + i, [(0.86, 0.78, 0.66), (0.95, 0.90, 0.84), (0.74, 0.62, 0.50)][i % 3]); K._track(pb, ink=True)
dr = bpy.data.objects.get('door')
# ------------------------------------------------------------------ fish: drifts past, stunned by the crack, sinks, dragged in
fish = K.fish(V((0, 0, 0)), yaw=0)
fA = V((-0.159, 0.054, 0.03)); fB = V((-0.072, 0.004, 0.022)); yaw_f = math.degrees(math.atan2(fB.y - fA.y, fB.x - fA.x))
key_vis([fish] + list(fish.children), T0, False); key_vis([fish] + list(fish.children), 57.0, True)
key_obj(fish, 58.4, fA, rad(0, 0, yaw_f))
t = 58.4; k = 0
while t < 60.2:
    u = (t - 58.4) / 1.8; p = fA.lerp(fB, u)
    key_obj(fish, t, p, rad(0, 0, yaw_f + 8 * (1 if k % 2 else -1))); t += 0.2; k += 1
key_obj(fish, 60.2, fB, rad(0, 0, yaw_f))
key_obj(fish, 60.4, fB + V((-0.006, -0.004, 0.006)), rad(120, 0, yaw_f + 25))
f_rest = V((-0.058, 0.0, reef.G(-0.058, 0.0) + 0.008))
key_obj(fish, 61.3, f_rest, rad(165, 0, yaw_f + 30)); key_obj(fish, 61.85, f_rest, rad(165, 0, yaw_f + 30))

# ------------------------------------------------------------------ crack FX (60.2): jet streaks + bubble pop + puff
sc.frame_set(F(60.2)); bpy.context.view_layer.update()
tip = K.claw_tip(); jet = K.jet(tip, fB + V((0.012, 0.009, -0.002)), r_bub=0.009)
key_vis(jet, T0, False); key_vis(jet, 60.2, True); key_vis(jet, 60.62, False)
bub = [o for o in jet if o.name.startswith('bubble') and 'glint' not in o.name][0]
bs0 = bub.scale.copy()
for t_, s_ in ((60.2, 0.5), (60.33, 1.15), (60.45, 1.0), (60.6, 0.15)): bub.scale = bs0 * s_; bub.keyframe_insert('scale', frame=F(t_))
ring_m = bpy.data.materials.new('shock'); ring_m.use_nodes = True; _n = ring_m.node_tree.nodes; _n.clear()
_e = _n.new('ShaderNodeEmission'); _e.inputs[0].default_value = (1, 1, 1, 1); _e.inputs[1].default_value = 3.0
_o = _n.new('ShaderNodeOutputMaterial'); ring_m.node_tree.links.new(_e.outputs[0], _o.inputs[0])
bc = bub.matrix_world.translation.copy()
bpy.ops.mesh.primitive_torus_add(major_radius=0.01, minor_radius=0.0009, location=bc)
ring = bpy.context.object; ring.name = 'shock_ring'; ring.data.materials.append(ring_m)
ring.rotation_euler = rad(90, 0, 90)
key_vis([ring], T0, False); key_vis([ring], 60.22, True); key_vis([ring], 60.5, False)
for t_, s_ in ((60.22, 0.4), (60.5, 2.6)): ring.scale = (s_, s_, s_); ring.keyframe_insert('scale', frame=F(t_))
puff = []
rnd = random.Random(9); m = K._mat_sand()
for i in range(10):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0.004, 0.02)
    puff.append(K._grain((tip.x + math.cos(a) * r, tip.y + math.sin(a) * r, reef.G(tip.x, tip.y) + 0.003), rnd.uniform(0.0012, 0.0022), m))
key_vis(puff, T0, False); key_vis(puff, 60.2, True); key_vis(puff, 60.7, False)
# eel's empty-door bite: sand puff on the snap
sc.frame_set(F(52.6)); bite = []
for i in range(12):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0.008, 0.03)
    bite.append(K._grain((math.cos(a) * r, math.sin(a) * r, reef.G(math.cos(a) * r, math.sin(a) * r) + rnd.uniform(0.002, 0.012)), rnd.uniform(0.0012, 0.0025), m))
key_vis(bite, T0, False); key_vis(bite, 52.55, True); key_vis(bite, 53.2, False)

# ------------------------------------------------------------------ drag: bake the fish onto her claw
for t in [61.85 + i / FPS for i in range(int((T1 - 61.85) * FPS) + 1)]:
    sc.frame_set(F(t)); bpy.context.view_layer.update()
    c = K.claw_tip(); fish.location = c + V((-0.004, -0.004, 0.0)); fish.keyframe_insert('location', frame=F(t))

# ------------------------------------------------------------------ smooth keys (pose blends over >= 3 frames), constant vis
for o in bpy.data.objects:
    ads = [o.animation_data] + ([o.data.animation_data] if o.data is not None and hasattr(o.data, 'animation_data') and o.data.animation_data else [])
    if o.data is not None and getattr(o.data, 'shape_keys', None) and o.data.shape_keys.animation_data: ads.append(o.data.shape_keys.animation_data)
    for ad in ads:
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT' if fc.data_path == 'hide_render' else 'BEZIER'
                    kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

# ------------------------------------------------------------------ shots (hard cuts, each with a small eased push)
SHOTS = [  # (start time, name)
    (45.94, 'eel close'), (47.30, 'eel glides toward her'), (48.55, 'goby thrashes'), (49.80, 'she dives in'),
    (51.10, 'he follows'), (51.95, 'eel bites empty door'), (53.80, 'map: eel still out there'), (54.85, "can't go far"),
    (56.90, 'waits in the doorway'), (58.55, 'fish drifts past'), (60.02, 'crack'), (60.70, 'stops swimming, drags it in')]
# static shots: one fit over the union of the subjects at several frames, so nothing leaves the frame (goby thrash, dives)
STATIC = {'goby thrashes': 0.8, 'she dives in': 0.9, 'he follows': 0.9}
starts = [max(1, F(s)) for s, _ in SHOTS] + [NF + 1]
def eelhead(): return K.eel_head()
RIM = [V((dx, dy, reef.G(dx, dy) + 0.002)) for dx, dy in ((-0.036, 0), (0.03, 0), (0, -0.036), (0, 0.03))]   # crater lip around the door
_live = set(bpy.data.objects.keys())
for o in [o for o in bpy.data.objects if o.name.startswith('rubble')]:   # keep the camera side of the crater clear of pebbles (C05)
    if math.hypot(o.location.x, o.location.y) < 0.16 and o.location.y < 0.02 and not o.hide_render: o.hide_render = True; K.S['hidden'].append(o)
def frame_for(i, f):
    sc.frame_set(f); bpy.context.view_layer.update(); n = SHOTS[i][1]
    gc = K.corners(K.gm); sb = K.corners(K.body(K.sm)); h, hd = eelhead()
    door = V((0, 0, M)); cl = K.corners(K._claw_meshes())
    eh = [h + hd * 0.03, h - hd * 0.1, h + V((0, 0, 0.015))]
    side = lambda dv: math.degrees(math.atan2(dv.y, dv.x))
    if n == 'eel close': return eh, -60, 8, 40, 0.42
    if n == 'eel glides toward her': return gc + sb + [V((0.17, 0.16, M + 0.01))], -70, 14, 40, 0.45   # leave room on the eel's side; it slides into frame
    if n == 'goby thrashes': return gc + [gr.matrix_world @ V((-4.4, 0, 0))], -75, 14, 45, 0.42
    if n == 'she dives in': return [p for p in sb if p.z > M - 0.005] + gc + RIM[:1] + eh, -80, 30, 40, 0.45
    if n == 'he follows': return [p for p in gc if p.z > M - 0.005] + RIM[:2] + eh, -80, 30, 40, 0.45
    if n == 'eel bites empty door': return eh + [door, door + V((-0.02, -0.02, 0))], -70, 14, 40, 0.42
    if n == 'map: eel still out there': return [door + V((-0.03, -0.03, 0)), h - hd * 0.12, h + V((0.02, 0.02, 0))], -70, 62, 35, 0.4
    hc = [K.shrimp_head() + V((0, 0, 0.008)), V((0, 0, M)), RIM[1]] + cl + RIM[:1]
    if n == "can't go far": return hc, -60, 26, 50, 0.4
    if n == 'waits in the doorway': return hc, -90, 22, 50, 0.4
    if n == 'fish drifts past': return hc + [fB + V((-0.01, 0, 0))], -95, 20, 50, 0.4
    if n == 'crack': return cl + [fB + V((-0.012, 0, 0.01)), fB - V((0.0, 0, 0.008))], -90, 18, 55, 0.4
    return hc + [f_rest + V((-0.012, 0, 0))], -90, 22, 50, 0.4
cam.animation_data_clear()
# ONE CONTINUOUS CAMERA (aadi 2026-12-08 4:21 PM: no hard cuts, like the beaver / prairie dog films; C02 restored).
# Each beat keeps its framing + slow push; between beats the camera GLIDES (eased, ~0.8 s) to the next framing, headings unwrapped
GL = int(0.4 * FPS)   # half a glide: the camera leaves a beat GL frames before the next beat starts and lands GL frames after
meta = []; prev_az = None; prev_rot = None
for i in range(len(SHOTS)):
    a, b = starts[i], starts[i + 1] - 1; mid = (a + b) // 2; n = SHOTS[i][1]
    pts_, az, el, lens, cy = frame_for(i, mid)
    if prev_az is not None:
        az += 360 * round((prev_az - az) / 360)
        az = prev_az + max(-75, min(75, az - prev_az))      # never orbit more than 75 deg in one glide
    if n in STATIC:
        for f in (a, (a + mid) // 2, (mid + b) // 2, b): pts_ = pts_ + frame_for(i, f)[0]
        c, d, az = K.fit_clear(pts_, az, el, lens=lens, cy=cy, mx=STATIC[n], my=0.55)
        ends = [(c, d * 1.04), (c, d * 1.0)]
    else:
        c, d, az = K.fit_clear(pts_, az, el, lens=lens, cy=cy)
        ends = []
        for f in (a, b):
            p2, _, _, _, _ = frame_for(i, f); c2, d2 = K.fit(p2, az, el, lens=lens, cy=cy); ends.append((c2, max(d, d2)))
        ends = [(ends[0][0], ends[0][1] * 1.06), (ends[1][0], ends[1][1] * 0.97)]
    prev_az = az
    ka = a + (GL if i > 0 else 0); kb = b - (GL if i < len(SHOTS) - 1 else 0)
    if kb <= ka: ka = kb = (a + b) // 2
    for f, (cc, dd0), daz in ((ka, ends[0], -1.5), (kb, ends[1], 1.5)):
        K.aim(cc, az + daz, el, dd0, lens)
        if prev_rot is not None: cam.rotation_euler.make_compatible(prev_rot)
        prev_rot = cam.rotation_euler.copy()
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
        if kb == ka: break
    meta.append(dict(shot=i + 1, name=n, f0=a, f1=b, t0=round(T0 + (a - 1) / FPS, 3)))
for fc in list(cam.animation_data.action.fcurves) + list(cam.data.animation_data.action.fcurves):
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
json.dump(dict(t0=T0, t1=T1, fps=FPS, nf=NF, shots=meta), open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)

if OPT.get('dbg'):
    for o in bpy.data.objects:
        if o.name.startswith(OPT['dbg']): o.hide_render = True; o.animation_data_clear()
K.finish_scene()
if OPT.get('blend'): bpy.ops.wm.save_as_mainfile(filepath=OPT['blend'])
fr = OPT.get('frames'); step = int(OPT.get('step', 1))
lst = OPT['list'].split(',') if 'list' in OPT else None
a, b = (map(int, fr.split('-')) if fr else (1, NF))
for f in ([int(x) for x in lst] if lst else range(a, b + 1, step)):
    p = os.path.join(OUT, 'f_%04d.png' % f)
    if os.path.exists(p) and 'force' not in OPT: continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', f, flush=True)
