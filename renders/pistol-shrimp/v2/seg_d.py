# Animatic segment D (DAY surface) 44.00-69.67 s: "all that digging keeps her in the open" -> eel attack (the approved
# k4 motion test, 46.14-62.55, unchanged choreography) -> "fishes are rare" -> droppings -> stirs up food -> "That's the trade".
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ani
from ani import F, rad, key, key_vis, V
T0, T1 = 44.0, 69.67
K = ani.init('day', T0, T1)
sc = bpy.context.scene; reef = K.reef; rig = K.rig
M = reef.mound(0, 0)
def key_obj(o, t, loc=None, rot=None): key(o, F(t), loc, rot)

# ------------------------------------------------------------------ eel (k4 path)
pts = [(1.6, 1.9), (1.25, 1.35), (1.05, 1.15), (0.72, 1.02), (0.62, 0.72), (0.36, 0.66), (0.3, 0.4), (0.12, 0.24), (0.1, 0.09),
       (0.045, 0.03, reef.G(0.045, 0.03) + 0.012), (0.01, 0.006, M + 0.006)]
K.clear_path([p[:2] for p in pts], 0.06)
K.new_eel(pts)
E = K.ea; cu = E['curve']; bpy.context.view_layer.update(); Lc = cu.data.splines[0].calc_length()
def eel_back(t, d_m, jaw=None):
    rig.eel_pose(E, slide=Lc - 4.6 - d_m * 100, f=F(t))
    if jaw is not None: rig.eel_pose(E, jaw=jaw, f=F(t))
eel_back(T0, 1.6, 0.0); eel_back(45.2, 1.2)
eel_back(46.14, 0.62, 0.0); eel_back(47.4, 0.48); eel_back(47.9, 0.34); eel_back(48.7, 0.24); eel_back(50.6, 0.2); eel_back(51.6, 0.07, 0.0)
eel_back(52.05, 0.03, 0.9); eel_back(52.48, 0.0, 1.0); eel_back(52.62, 0.0, 0.05); eel_back(53.3, 0.02, 0.0)
eel_back(54.0, 0.12); eel_back(55.4, 0.3); eel_back(62.55, 0.42); eel_back(64.5, 0.9); eel_back(T1, 1.6)

# ------------------------------------------------------------------ goby
gr, ga = K.gr, K.ga
gyaw = math.degrees(math.atan2(0.6, 0.45))
gpos = V((-0.03, -0.012, 0)); K.place_goby(gpos[:2], gyaw); g0 = gr.location.copy()
key_obj(gr, T0, g0, rad(0, 0, gyaw - 25)); key_obj(gr, 45.3, g0, rad(0, 0, gyaw + 10)); key_obj(gr, 46.3, g0, rad(0, 0, gyaw))
key_obj(gr, 48.75, g0, rad(0, 0, gyaw))
for t_, a in [(T0, 0), (44.8, 5), (45.4, -4), (46.0, 0), (48.6, 0), (48.8, 9)]: rig.goby_bend(ga, a, f=F(t_))
t = 48.9; k = 0
while t < 51.15:
    rig.goby_bend(ga, 26 * (1 if k % 2 else -1), f=F(t)); t += 0.1; k += 1
rig.goby_bend(ga, 0, f=F(51.3))
into = math.degrees(math.atan2(-g0.y, -g0.x))
key_obj(gr, 51.15, g0, rad(0, 0, gyaw)); key_obj(gr, 51.35, g0 + V((0.004, 0.002, 0.003)), rad(0, 30, into))
key_obj(gr, 51.6, V((0.012, 0.004, M + 0.006)), rad(0, 75, into)); key_obj(gr, 51.9, V((0.03, 0.01, M - 0.06)), rad(0, 85, into))
key_obj(gr, 62.6, V((0.03, 0.01, M - 0.06)), rad(0, 85, into))
# he comes back out once the eel has gone (62.8) and settles on the rim again, facing the open sand
gyaw2 = 140
key_obj(gr, 63.2, V((0.004, 0.004, M - 0.004)), rad(0, -60, gyaw2)); key_obj(gr, 63.7, g0 + V((-0.004, 0, 0)), rad(0, -10, gyaw2))
key_obj(gr, 64.0, g0 + V((-0.006, 0, 0)), rad(0, 0, gyaw2)); key_obj(gr, 66.9, g0 + V((-0.006, 0, 0)), rad(0, 0, gyaw2))
# lunges for the stirred-up worm (67.9) and back: keyed after her scoop point is known (below)
for t_, a in [(62.9, 0), (63.3, 14), (63.6, -8), (64.0, 0), (67.8, 0), (67.95, -18), (68.2, 10), (68.5, 0)]: rig.goby_bend(ga, a, f=F(t_))

# ------------------------------------------------------------------ shrimp (k4 choreography)
sr, sa = K.sr, K.sa
def place(xy, yaw, pitch=0.0, z=None, **pose):
    sr.rotation_euler = rad(0, pitch, yaw); K.OC.shrimp_pose(sa, **pose); bpy.context.view_layer.update()
    K.cast.settle(sr, K.sm, xy, reef.G(*xy) if z is None else z); return sr.location.copy()
out_xy = (0.055, -0.03); yaw_out = 160
P_out = place(out_xy, yaw_out, step=0.2, feel=0.6)
P_out0 = place((0.085, -0.05), yaw_out + 20, step=0.2, feel=0.6)
K.antenna_to(gr.matrix_world @ V((-4.4, 0, 0)))
ant = sa['ant'][1]
ant.keyframe_insert('rotation_euler', frame=F(T0)); ant.keyframe_insert('rotation_euler', frame=F(49.6))
for i, t in enumerate([T0 + x * 0.25 for x in range(int((50.0 - T0) / 0.25))]):
    rig.shrimp_pose(sa, f=F(t), legs=i * 1.2, arm=(-15 if i % 2 else 5, 0))
# 44-46: she shoves sand out across the open sand, then steps back to the rim (k4 start pose)
key_obj(sr, T0, P_out0, rad(0, 0, yaw_out + 20)); key_obj(sr, 45.2, P_out0 + V((0.012, -0.006, 0)), rad(0, 0, yaw_out + 30))
key_obj(sr, 46.14, P_out, rad(0, 0, yaw_out)); key_obj(sr, 50.05, P_out, rad(0, 0, yaw_out))
ani.spray(T0, 45.9, P_out0 + V((0.02, -0.01, -0.002)), n=12, seed=7, up=0.02, side=0.04, period=0.7)
yaw_in = math.degrees(math.atan2(-P_out.y, -P_out.x))
key_obj(sr, 50.4, V((0.026, -0.01, M + 0.006)), rad(0, 10, yaw_in)); rig.shrimp_pose(sa, f=F(50.4), legs=6.0, ant=(0, 0), arm=(0, 0))
key_obj(sr, 50.7, V((0.004, 0.0, M - 0.004)), rad(0, 60, yaw_in)); key_obj(sr, 51.05, V((-0.004, 0.0, M - 0.05)), rad(0, 80, yaw_in))
key_obj(sr, 54.5, V((-0.004, 0.0, M - 0.05)), rad(0, 80, yaw_in))
yaw_d = 180
P_door = V((-0.004, 0.0, M + 0.005)); P_peek = P_door + V((0.005, 0.0, -0.002))
key_obj(sr, 55.0, P_peek + V((0, 0, -0.02)), rad(0, -22, yaw_d - 30)); key_obj(sr, 55.45, P_peek, rad(0, -22, yaw_d - 25))
key_obj(sr, 55.95, P_peek, rad(0, -22, yaw_d + 20)); key_obj(sr, 56.45, P_peek, rad(0, -22, yaw_d - 15))
key_obj(sr, 57.1, P_door, rad(0, -22, yaw_d)); key_obj(sr, 61.55, P_door, rad(0, -22, yaw_d))
rig.shrimp_pose(sa, f=F(T0), claw=0); rig.shrimp_pose(sa, f=F(57.35), claw=0); rig.shrimp_pose(sa, f=F(57.85), claw=95)
rig.shrimp_pose(sa, f=F(60.17), claw=95); rig.shrimp_pose(sa, f=F(60.24), claw=0)
key_obj(sr, 61.85, P_door + V((-0.006, 0.0, 0.002)), rad(0, -18, yaw_d)); key_obj(sr, 62.55, P_door + V((0.01, 0.0, -0.02)), rad(0, -45, yaw_d))
# 62.8 "fishes are rare": she peeks out again and looks left / right over empty sand
key_obj(sr, 62.75, P_door + V((0.01, 0.0, -0.02)), rad(0, -45, yaw_d)); key_obj(sr, 63.2, P_peek, rad(0, -22, yaw_d - 30))
key_obj(sr, 63.8, P_peek, rad(0, -22, yaw_d + 30)); key_obj(sr, 64.4, P_peek, rad(0, -22, yaw_d - 10))
# 65.0 she walks out to the goby's droppings (behind his tail) and eats; 67.0 digs, stirring up worms for him
sc.frame_set(F(64.5)); bpy.context.view_layer.update()
tail = gr.matrix_world @ V((-4.4, 0, 0)); pp = tail + V((0.006, -0.01, 0)); pp.z = reef.G(pp.x, pp.y)
pel = K.pellets(pp, n=4)
for o in pel: o.scale = (1.8, 1.8, 1.8); o.location.z += 0.0012   # readable at phone size (checker ANI v1)
 key_vis(pel, F(T0), False); key_vis(pel, F(64.3), True); key_vis(pel, F(66.6), False)
eat_xy = (pp.x + 0.028, pp.y - 0.008); yaw_eat = math.degrees(math.atan2(pp.y - eat_xy[1], pp.x - eat_xy[0]))
P_eat = place(eat_xy, yaw_eat, step=0.0, feel=0.4)
mid_xy = ((P_door.x + eat_xy[0]) / 2 + 0.01, (P_door.y + eat_xy[1]) / 2 - 0.02)
P_mid = place(mid_xy, yaw_eat - 40, step=0.3, feel=0.4)
key_obj(sr, 64.9, P_peek + V((0, -0.004, 0.002)), rad(0, -10, yaw_eat - 70)); key_obj(sr, 65.35, P_mid, rad(0, 0, yaw_eat - 40))
key_obj(sr, 65.75, P_eat, rad(0, 0, yaw_eat)); key_obj(sr, 66.9, P_eat, rad(0, 0, yaw_eat))
dig_xy = (eat_xy[0] + 0.004, eat_xy[1] - 0.004); P_dig = place(dig_xy, yaw_eat + 15, step=0.0, feel=0.4)
key_obj(sr, 67.2, P_dig, rad(0, 4, yaw_eat + 15)); key_obj(sr, 68.6, P_dig, rad(0, 4, yaw_eat + 15))
# 68.9 back to the door, down the hole (camera follows her in before the dip)
key_obj(sr, 69.15, P_door + V((0.016, -0.012, 0.004)), rad(0, 15, yaw_eat + 160)); key_obj(sr, T1, P_door + V((0.0, 0.0, -0.02)), rad(0, 60, 200))
for i, t in enumerate([62.9 + x * 0.2 for x in range(int((T1 - 62.9) / 0.2))]):
    walking = 64.9 <= t <= 65.8 or t >= 68.85
    rig.shrimp_pose(sa, f=F(t), legs=i * (1.3 if walking else 0.3))
# eating: small claw to the mouth; digging: big claw scoops
for i, t in enumerate([65.8 + x * 0.27 for x in range(4)]): rig.shrimp_pose(sa, f=F(t), sarm=(-35 if i % 2 == 0 else 10, 0))
rig.shrimp_pose(sa, f=F(66.95), sarm=(0, 0))
for i, t in enumerate([67.05 + x * 0.25 for x in range(7)]): rig.shrimp_pose(sa, f=F(t), arm=(-30 if i % 2 == 0 else 15, 0))
rig.shrimp_pose(sa, f=F(68.9), arm=(0, 0))

# ------------------------------------------------------------------ door rim (k4), fish, crack FX (k4)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0165, minor_radius=0.0045, location=(0, 0, M + 0.0012))
rim = bpy.context.object; rim.name = 'door_rim'; rim.scale.z = 0.55; bpy.ops.object.shade_smooth(); rim.data.materials.append(K._mat_sand()); K._track(rim, ink=True)
_rr = random.Random(21)
for i in range(14):
    a_ = i * 6.283 / 14 + _rr.uniform(-0.15, 0.15); r_ = 0.021 + _rr.uniform(0, 0.004)
    pb = reef.rock((math.cos(a_) * r_, math.sin(a_) * r_, M + 0.0015), _rr.uniform(0.0018, 0.003), 400 + i, [(0.86, 0.78, 0.66), (0.95, 0.90, 0.84), (0.74, 0.62, 0.50)][i % 3]); K._track(pb, ink=True)
fish = K.fish(V((0, 0, 0)), yaw=0); fo = [fish] + list(fish.children)
fA = V((-0.159, 0.054, 0.03)); fB = V((-0.072, 0.004, 0.022)); yaw_f = math.degrees(math.atan2(fB.y - fA.y, fB.x - fA.x))
key_vis(fo, F(T0), False); key_vis(fo, F(57.0), True); key_vis(fo, F(62.7), False)
key_obj(fish, 58.4, fA, rad(0, 0, yaw_f))
t = 58.4; k = 0
while t < 60.2:
    p = fA.lerp(fB, (t - 58.4) / 1.8); key_obj(fish, t, p, rad(0, 0, yaw_f + 8 * (1 if k % 2 else -1))); t += 0.2; k += 1
key_obj(fish, 60.2, fB, rad(0, 0, yaw_f)); key_obj(fish, 60.4, fB + V((-0.006, -0.004, 0.006)), rad(120, 0, yaw_f + 25))
f_rest = V((-0.058, 0.0, reef.G(-0.058, 0.0) + 0.008))
key_obj(fish, 61.3, f_rest, rad(165, 0, yaw_f + 30)); key_obj(fish, 61.85, f_rest, rad(165, 0, yaw_f + 30))
sc.frame_set(F(60.2)); bpy.context.view_layer.update()
tip = K.claw_tip(); jet = K.jet(tip, fB + V((0.012, 0.009, -0.002)), r_bub=0.009)
key_vis(jet, F(T0), False); key_vis(jet, F(60.2), True); key_vis(jet, F(60.62), False)
bub = [o for o in jet if o.name.startswith('bubble') and 'glint' not in o.name][0]; bs0 = bub.scale.copy()
for t_, s_ in ((60.2, 0.5), (60.33, 1.15), (60.45, 1.0), (60.6, 0.15)): bub.scale = bs0 * s_; bub.keyframe_insert('scale', frame=F(t_))
ring_m = bpy.data.materials.new('shock'); ring_m.use_nodes = True; _n = ring_m.node_tree.nodes; _n.clear()
_e = _n.new('ShaderNodeEmission'); _e.inputs[0].default_value = (1, 1, 1, 1); _e.inputs[1].default_value = 3.0
_o = _n.new('ShaderNodeOutputMaterial'); ring_m.node_tree.links.new(_e.outputs[0], _o.inputs[0])
bpy.ops.mesh.primitive_torus_add(major_radius=0.01, minor_radius=0.0009, location=bub.matrix_world.translation.copy())
ring = bpy.context.object; ring.name = 'shock_ring'; ring.data.materials.append(ring_m); ring.rotation_euler = rad(90, 0, 90)
key_vis([ring], F(T0), False); key_vis([ring], F(60.22), True); key_vis([ring], F(60.5), False)
for t_, s_ in ((60.22, 0.4), (60.5, 2.6)): ring.scale = (s_,) * 3; ring.keyframe_insert('scale', frame=F(t_))
rnd = random.Random(9); m = K._mat_sand(); puff = []
for i in range(10):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0.004, 0.02)
    puff.append(K._grain((tip.x + math.cos(a) * r, tip.y + math.sin(a) * r, reef.G(tip.x, tip.y) + 0.003), rnd.uniform(0.0012, 0.0022), m))
key_vis(puff, F(T0), False); key_vis(puff, F(60.2), True); key_vis(puff, F(60.7), False)
bite = []
for i in range(12):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0.008, 0.03)
    bite.append(K._grain((math.cos(a) * r, math.sin(a) * r, reef.G(math.cos(a) * r, math.sin(a) * r) + rnd.uniform(0.002, 0.012)), rnd.uniform(0.0012, 0.0025), m))
key_vis(bite, F(T0), False); key_vis(bite, F(52.55), True); key_vis(bite, F(53.2), False)
# stirred-up food: sand puff + little pink worms rising off her scoop toward the goby
sc.frame_set(F(67.3)); bpy.context.view_layer.update(); sp = K.claw_tip()
ani.spray(67.1, 68.7, (sp.x, sp.y, reef.G(sp.x, sp.y) + 0.002), n=14, seed=12, up=0.025, side=0.03, period=0.6)
WM = K.toon('worm', '#f08aa0'); worms = []
gdir = V((sp.x, sp.y, 0)) - V((g0.x, g0.y, 0)); gyl = math.degrees(math.atan2(gdir.y, gdir.x)); gdir.normalize(); gyl += 360 * round((gyaw2 - gyl) / 360)
gp = g0 + gdir * 0.04 + V((0, 0, 0.008))
key_obj(gr, 67.1, g0 + V((-0.006, 0, 0)), rad(0, 0, gyaw2)); key_obj(gr, 67.6, g0 + V((-0.006, 0, 0)), rad(0, 0, gyl)); key_obj(gr, 67.95, g0 + gdir * 0.014, rad(0, -8, gyl))
key_obj(gr, 68.5, g0 + gdir * 0.008, rad(0, 0, gyl)); key_obj(gr, T1, g0 + gdir * 0.006, rad(0, 0, gyl + 10))
for i in range(3):
    w = K._track(K.P.tube('worm%d' % i, [(0, 0, 0), (0.003, 0.001, 0.001), (0.006, 0, 0)], [0.0009, 0.0011, 0.0008], WM, ring=8, subsurf=0), ink=True)
    a0 = V((sp.x + 0.004 * i, sp.y - 0.003 * i, reef.G(sp.x, sp.y) + 0.002)); worms.append(w)
    key_vis([w], F(T0), False); key_vis([w], F(67.2 + 0.15 * i), True)
    key(w, F(67.2 + 0.15 * i), a0, rad(0, 0, 40 * i)); key(w, F(67.85 + 0.1 * i), a0.lerp(gp, 0.6) + V((0, 0, 0.012)), rad(30, 20, 90 + 40 * i))
    if i == 0: key_vis([w], F(67.95), False)
    else: key(w, F(68.7), a0.lerp(gp, 0.8) + V((0, 0, 0.004)), rad(0, 40, 180 + 40 * i))
sc.frame_set(F(62.0))
# drag: bake the fish onto her claw
for f in range(F(61.85), F(62.7) + 1):
    sc.frame_set(f); bpy.context.view_layer.update(); c = K.claw_tip(); fish.location = c + V((-0.004, -0.004, 0.0)); fish.keyframe_insert('location', frame=f)

# ------------------------------------------------------------------ labels
ani.label(68.83, 69.6, 'THE TRADE', lambda: (K.center(K.gm) + K.center(K.body(K.sm))) / 2 + V((0, 0, 0.03)))

# ------------------------------------------------------------------ camera beats (k4 framings + new ones)
for o in [o for o in bpy.data.objects if o.name.startswith('rubble')]:
    if math.hypot(o.location.x, o.location.y) < 0.16 and o.location.y < 0.02 and not o.hide_render: o.hide_render = True; K.S['hidden'].append(o)
RIM = [V((dx, dy, reef.G(dx, dy) + 0.002)) for dx, dy in ((-0.036, 0), (0.03, 0), (0, -0.036), (0, 0.03))]
door = V((0, 0, M))
def eh():
    h, hd = K.eel_head(); return [h + hd * 0.03, h - hd * 0.1, h + V((0, 0, 0.015))]
def gc(): return K.corners(K.gm)
def sb(): return K.corners(K.body(K.sm))
def hc(): return [K.shrimp_head() + V((0, 0, 0.008)), door, RIM[1]] + K.corners(K._claw_meshes()) + RIM[:1]
ani.beat(T0, 'in the open', lambda f: (sb() + gc() + [P_out0 + V((0.06, -0.03, 0))], -60, 34, 35, 0.45))
ani.beat(46.14, 'eel close', lambda f: (eh(), -60, 8, 40, 0.42))
ani.beat(47.30, 'eel glides toward her', lambda f: (gc() + sb() + [V((0.17, 0.16, M + 0.01))], -70, 14, 40, 0.45))
ani.beat(48.55, 'goby thrashes', lambda f: (gc() + [gr.matrix_world @ V((-4.4, 0, 0))], -75, 14, 45, 0.42), static=0.8)
ani.beat(49.80, 'she dives in', lambda f: ([p for p in sb() if p.z > M - 0.005] + gc() + RIM[:1] + eh(), -80, 30, 40, 0.45), static=0.9)
ani.beat(51.10, 'he follows', lambda f: ([p for p in gc() if p.z > M - 0.005] + RIM[:2] + eh(), -80, 30, 40, 0.45), static=0.9)
ani.beat(51.95, 'eel bites empty door', lambda f: (eh() + [door, door + V((-0.02, -0.02, 0))], -70, 14, 40, 0.42))
ani.beat(53.80, 'eel still out there', lambda f: ([door + V((-0.03, -0.03, 0)), K.eel_head()[0] - K.eel_head()[1] * 0.12, K.eel_head()[0] + V((0.02, 0.02, 0))], -70, 62, 35, 0.4))
ani.beat(54.85, "can't go far", lambda f: (hc(), -60, 26, 50, 0.4))
ani.beat(56.90, 'waits in the doorway', lambda f: (hc(), -90, 22, 50, 0.4))
ani.beat(58.55, 'fish drifts past', lambda f: (hc() + [fB + V((-0.01, 0, 0))], -95, 20, 50, 0.4))
ani.beat(60.02, 'crack', lambda f: (K.corners(K._claw_meshes()) + [fB + V((-0.012, 0, 0.01)), fB - V((0.0, 0, 0.008))], -90, 18, 55, 0.4))
ani.beat(60.70, 'drags it in', lambda f: (hc() + [f_rest + V((-0.012, 0, 0))], -90, 22, 50, 0.4))
ani.beat(62.80, 'fishes are rare', lambda f: (hc() + [V((-0.12, 0.02, M)), V((0.06, -0.02, M))], -95, 18, 40, 0.42))
ani.beat(64.96, 'the goby's droppings (close)', lambda f: ([pp + V((dx, dy, dz)) for dx in (-0.018, 0.018) for dy in (-0.012, 0.012) for dz in (0, 0.012)] + [gr.matrix_world @ V((-4.4, 0, 0))], -75, 32, 55, 0.45))
ani.beat(65.85, 'she eats them', lambda f: (sb() + [pp + V((0.012, 0, 0.008)), pp - V((0.012, 0, 0))], -70, 26, 50, 0.45))
ani.beat(66.95, 'stirs up food', lambda f: (sb() + gc(), -60, 22, 45, 0.45))
ani.beat(68.95, 'back down the hole', lambda f: (sb() + gc() + [door], -100, 45, 40, 0.45), static=0.85, glide=0.3)
ani.finish('d')
