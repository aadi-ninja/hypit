# Animatic segment B (DAY surface) 12.60-34.30 s: the goby moves in -> sharp eyes / lookout -> she can't see his warning ->
# feeler on his tail -> little flick / hard thrash -> she dives in ("That's the alarm line"), camera follows her into the door.
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ani
from ani import F, rad, key, key_vis, V
T0, T1 = 12.60, 34.30
K = ani.init('day', T0, T1)
sc = bpy.context.scene; reef = K.reef; rig = K.rig
M = reef.mound(0, 0)
def key_obj(o, t, loc=None, rot=None): key(o, F(t), loc, rot)
K.hide(K.em)

# ------------------------------------------------------------------ door rim (as segment D)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0165, minor_radius=0.0045, location=(0, 0, M + 0.0012))
rim = bpy.context.object; rim.name = 'door_rim'; rim.scale.z = 0.55; bpy.ops.object.shade_smooth(); rim.data.materials.append(K._mat_sand()); K._track(rim, ink=True)
_rr = random.Random(21)
for i in range(14):
    a_ = i * 6.283 / 14 + _rr.uniform(-0.15, 0.15); r_ = 0.021 + _rr.uniform(0, 0.004)
    pb = reef.rock((math.cos(a_) * r_, math.sin(a_) * r_, M + 0.0015), _rr.uniform(0.0018, 0.003), 400 + i, [(0.86, 0.78, 0.66), (0.95, 0.90, 0.84), (0.74, 0.62, 0.50)][i % 3]); K._track(pb, ink=True)

# ------------------------------------------------------------------ goby: swims in, settles on the rim, watches; flick; thrash; dives
gr, ga = K.gr, K.ga
gyaw = math.degrees(math.atan2(0.6, 0.45))
K.place_goby((-0.03, -0.012), gyaw); g0 = gr.location.copy()
gA = V((-0.32, -0.16, g0.z + 0.05)); gB = V((-0.12, -0.06, g0.z + 0.025)); yin = math.degrees(math.atan2(0.1, 0.2))
key_obj(gr, T0, gA, rad(0, 0, yin)); key_obj(gr, 13.6, gB, rad(0, 0, yin + 5)); key_obj(gr, 14.3, g0 + V((-0.01, -0.004, 0.006)), rad(0, 0, gyaw - 20))
key_obj(gr, 14.7, g0, rad(0, 0, gyaw - 10))
# watching: head turns left / right
for t_, d in ((15.4, 0), (17.6, -25), (18.4, 20), (19.2, 0), (20.6, 0), (21.4, 15), (22.6, 15), (23.4, 0), (28.9, 0)): key_obj(gr, t_, g0, rad(0, 0, gyaw + d))
bend = [(T0, 0)] + [(T0 + 0.18 * k, 16 * (1 if k % 2 else -1)) for k in range(1, 11)] + [(14.7, 0), (21.5, 0), (21.8, 7), (22.1, -7), (22.4, 0),
        (29.4, 0), (29.6, 9), (29.85, -9), (30.1, 0)]
t = 31.0; k = 0
while t < 32.7: bend.append((t, 26 * (1 if k % 2 else -1))); t += 0.1; k += 1
bend.append((32.85, 0))
for t_, a in bend: rig.goby_bend(ga, a, f=F(t_))
into = math.degrees(math.atan2(-g0.y, -g0.x))
key_obj(gr, 33.25, g0, rad(0, 0, gyaw)); key_obj(gr, 33.45, g0 + V((0.004, 0.002, 0.003)), rad(0, 30, into))
key_obj(gr, 33.7, V((0.012, 0.004, M + 0.006)), rad(0, 75, into)); key_obj(gr, 34.0, V((0.03, 0.01, M - 0.06)), rad(0, 85, into))

# ------------------------------------------------------------------ shrimp: in the doorway -> out digging -> feeler on his tail -> dives in
sr, sa = K.sr, K.sa
def place(xy, yaw, pitch=0.0, **pose):
    sr.rotation_euler = rad(0, pitch, yaw); K.OC.shrimp_pose(sa, **pose); bpy.context.view_layer.update()
    K.cast.settle(sr, K.sm, xy, reef.G(*xy)); return sr.location.copy()
yaw_out = 160
P_out = place((0.055, -0.03), yaw_out, step=0.2, feel=0.6)
P_dig1 = place((0.075, -0.045), yaw_out + 25, step=0.2, feel=0.6)
P_door = V((-0.004, 0.0, M + 0.005)); P_peek = P_door + V((0.005, 0.0, -0.002))
key_obj(sr, T0, P_peek, rad(0, -22, 180)); key_obj(sr, 13.6, P_peek, rad(0, -22, 210)); key_obj(sr, 14.5, P_peek, rad(0, -22, 170))
key_obj(sr, 14.95, P_peek + V((0.01, -0.004, 0.004)), rad(0, -8, 120)); key_obj(sr, 15.5, P_dig1, rad(0, 0, yaw_out + 25))
key_obj(sr, 20.6, P_dig1, rad(0, 0, yaw_out + 25)); key_obj(sr, 21.4, P_dig1 + V((0.006, -0.004, 0)), rad(0, 0, yaw_out + 40))
key_obj(sr, 24.6, P_dig1 + V((0.006, -0.004, 0)), rad(0, 0, yaw_out + 40))
key_obj(sr, 25.8, P_out, rad(0, 0, yaw_out)); key_obj(sr, 32.2, P_out, rad(0, 0, yaw_out))
yaw_in = math.degrees(math.atan2(-P_out.y, -P_out.x))
key_obj(sr, 32.55, V((0.026, -0.01, M + 0.006)), rad(0, 10, yaw_in))
key_obj(sr, 32.85, V((0.004, 0.0, M - 0.004)), rad(0, 60, yaw_in)); key_obj(sr, 33.2, V((-0.004, 0.0, M - 0.05)), rad(0, 80, yaw_in))
# legs / claw: walking when moving, digging pats when out
for i, t in enumerate([T0 + x * 0.2 for x in range(int((T1 - T0) / 0.2) + 1)]):
    moving = 14.9 <= t <= 15.6 or 20.6 <= t <= 21.5 or 24.6 <= t <= 25.9 or t >= 32.2
    digging = (15.6 < t < 20.6) or (21.5 < t < 24.6) or (25.9 < t < 32.2)
    rig.shrimp_pose(sa, f=F(t), legs=i * (1.4 if moving else 0.4), arm=((-18 if i % 2 else 6) if digging else 0, 0), sarm=((-20 if i % 2 == 0 else 4) if digging else 0, 0))
# sand she shoves out flies away from the door (up and to the sides)
ani.spray(15.8, 20.5, P_dig1 + V((0.03, -0.012, -0.004)), n=14, seed=11, up=0.02, side=0.035, period=0.7)
ani.spray(21.6, 24.5, P_dig1 + V((0.035, -0.02, -0.004)), n=10, seed=12, up=0.02, side=0.035, period=0.7)
ani.spray(26.0, 32.1, P_out + V((0.03, -0.015, -0.004)), n=14, seed=13, up=0.02, side=0.035, period=0.7)
# feeler: free until 26.3, then laid on his tail (follows the flick / thrash), lifted as she runs
ant = sa['ant'][1]
for f in range(F(T0), F(T1) + 1, 2):
    t = (f - 1) / 30; sc.frame_set(f); bpy.context.view_layer.update()
    if 26.4 <= t <= 32.3:
        K.antenna_to(gr.matrix_world @ V((-4.4, 0, 0.0)))
    else:
        ant.rotation_euler = (0, -math.radians(6 + 4 * math.sin(t * 3)), math.radians(10 + 8 * math.sin(t * 2)))
    ant.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ labels
ani.label(13.4, 14.7, 'GOBY', lambda: K.center(K.gm) + V((0, 0, 0.025)))
ani.label(16.0, 17.5, 'SHARP EYES', lambda: gr.matrix_world @ V((2.6, 0, 1.4)) + V((0, 0, 0.012)))
ani.label(19.71, 20.5, 'LOOKOUT', lambda: K.center(K.gm) + V((0, 0, 0.025)))
ani.label(27.4, 28.8, 'ONE FEELER', lambda: (gr.matrix_world @ V((-4.4, 0, 0))).lerp(K.shrimp_head(), 0.45) + V((0, 0, 0.02)))
ani.label(33.17, 34.2, 'ALARM LINE', lambda: V((0, 0, M + 0.03)))

# ------------------------------------------------------------------ camera
for o in [o for o in bpy.data.objects if o.name.startswith('rubble')]:
    if math.hypot(o.location.x, o.location.y) < 0.16 and o.location.y < 0.02 and not o.hide_render: o.hide_render = True; K.S['hidden'].append(o)
door = V((0, 0, M)); RIM = [V((dx, dy, reef.G(dx, dy) + 0.002)) for dx, dy in ((-0.036, 0), (0.03, 0))]
def gc(): return K.corners(K.gm)
def sb(): return K.corners(K.body(K.sm))
def geye(): e = gr.matrix_world @ V((2.6, 0, 1.0)); return [e + V((d, d2, z)) for d in (-0.02, 0.02) for d2 in (-0.015, 0.015) for z in (-0.008, 0.012)]
ani.beat(T0, 'goby moves in', lambda f: (gc() + sb() + [door], -100, 16, 35, 0.45))
ani.beat(14.89, "he doesn't dig", lambda f: (gc() + sb(), -90, 20, 40, 0.45))
ani.beat(15.9, 'sharp eyes', lambda f: (geye(), -60, 12, 50, 0.42))
ani.beat(17.5, 'sits at the door, watching', lambda f: (gc() + sb() + RIM, -80, 24, 40, 0.45))
ani.beat(20.61, "can't see him warn her", lambda f: (gc() + sb(), -110, 18, 40, 0.45))
def tailzone(): tl = gr.matrix_world @ V((-4.4, 0, 0)); return [tl + V((dx, dy, dz)) for dx in (-0.02, 0.02) for dy in (-0.015, 0.015) for dz in (-0.004, 0.014)]
ani.beat(24.6, 'she steps outside', lambda f: (gc() + sb(), -70, 24, 45, 0.45))
ani.beat(26.2, 'feeler on his tail (push in)', lambda f: (tailzone(), -75, 24, 55, 0.45), glide=0.5)
ani.beat(28.99, 'little flick (close on the tail)', lambda f: (tailzone() + [K.shrimp_head()], -80, 22, 50, 0.45))
ani.beat(30.83, 'hard thrash', lambda f: (gc() + sb(), -80, 16, 40, 0.45), static=0.85)
ani.beat(32.4, 'she dives, he follows', lambda f: ([p for p in sb() if p.z > M - 0.005] + [p for p in gc() if p.z > M - 0.005] + RIM, -85, 32, 40, 0.45), static=0.9)
ani.beat(33.6, 'into the door', lambda f: ([door + V((0.02, 0.02, 0.01)), door - V((0.02, 0.02, 0.0))], -85, 55, 35, 0.42), glide=0.3)
ani.finish('b')
