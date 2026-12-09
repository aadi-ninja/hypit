# Animatic segment E (SIDE CUTAWAY, day -> night grade -> sunrise in post) 69.67-138.90 s:
# "Now they have everything" -> night door -> sunrise dig-out, eel grabs + claw breaks at the joint -> new claw grows (the switch)
# -> eel head down the burrow -> she pushes past the goby, cocks, CRACK, bubble collapses in its face -> eel leaves -> back to digging
# (the last frames return to the film's first frame: loop).
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ani
from ani import F, rad, key, key_vis, V, ease
T0, T1 = 69.67, 138.90
K = ani.init('cut', T0, T1)
sc = bpy.context.scene; reef = K.reef; rig = K.rig; TY = K.TY
M = reef.mound(0, 0); DOOR = V((0, TY, M))
sr, sa, gr, ga = K.sr, K.sa, K.gr, K.ga

# ------------------------------------------------------------------ eel: lies on the sand right of the door, can go straight down the shaft
EP = [(1.4, 0.25, None), (1.0, 0.12, None), (0.75, TY, None), (0.45, TY, None), (0.2, TY, 0.016), (0.07, TY, 0.02), (0.02, TY, None), (0.0, TY, None), (0.0, TY, -0.06)]
pts = []
for x, y, lift in EP:
    if x == 0.02: pts.append((x, y, M + 0.02))
    elif x == 0.0 and lift is None: pts.append((x, y, M - 0.004))
    elif lift is not None and lift < 0: pts.append((x, y, lift))
    else: pts.append((x, y, reef.G(x, y) + (lift or 0.014)))
K.new_eel(pts)
E = K.ea; cu = E['curve']; bpy.context.view_layer.update(); Lc = cu.data.splines[0].calc_length()
def eel_at(t, d_m, jaw=None):
    """snout base d_m metres back from the bottom of the shaft path"""
    rig.eel_pose(E, slide=Lc - 4.6 - d_m * 100, f=F(t))
    if jaw is not None: rig.eel_pose(E, jaw=jaw, f=F(t))
def eel_head_at(d_m):
    rig.eel_pose(E, slide=Lc - 4.6 - d_m * 100); bpy.context.view_layer.update(); return K.snout(0.02)

# ------------------------------------------------------------------ cast posing helpers
def nrm(s):
    d = K.path_up(min(max(s, 0.0), 1.0)); return V((-d.z, 0, d.x))
def her(s, step=0.0, dig=False, big=True, newclaw=0.0, cockL=0.0, down=False, dy=0.0, dn=0.0):
    rig.shrimp_pose(sa, arm=(0, 0), sarm=(0, 0), clawL=0, claw=0)
    K.tunnel_shrimp(s, step=step, dig=dig, big=big, newclaw=newclaw, cockL=cockL, down=down)
    if dy: sr.location.y += dy
    if dn: sr.location += nrm(s) * dn
    if newclaw <= 0: rig.shrimp_pose(sa, leftbig=False)
def him(s, up=True, bend=0.0, dy=0.0, dn=0.0):
    K.goby_in_tunnel(s, facing_up=up, bend=bend)
    if dy: gr.location.y += dy
    if dn: gr.location += nrm(s) * dn

def lerp(a, b, u): return a + (b - a) * u
def seg(t, ta, tb): return ease((t - ta) / (tb - ta))

# claw-growth curve (the switch): appears 95.6 at 0.25, three molt steps to 1.0 by 101.2
def newclaw(t):
    if t < 95.6: return 0.0
    st = [(95.6, 0.25), (96.6, 0.42), (98.3, 0.62), (99.8, 0.82), (101.2, 1.0)]
    for (ta, a), (tb, b) in zip(st, st[1:]):
        if t <= tb: return lerp(a, b, seg(t, ta, tb))
    return 1.0

CH, LO, HI = 0.97, -0.011, 0.011        # chamber: she lies low, he hovers high, so they never pass through each other (checker ANI v1 M02)
def pose_her(t):
    big = t < 91.0
    nc = newclaw(t)
    if t < 79.2:   # resting low in the chamber, small claw picks at food; he comes down above her at 78.3
        her(CH, step=0.05 * math.sin(t * 2), big=big, dn=LO)
        rig.shrimp_pose(sa, sarm=(-25 * (0.5 + 0.5 * math.sin(t * 5)), 0))
    elif t < 80.0:  # up the tunnel to the door
        u = seg(t, 79.2, 80.0); her(lerp(CH, 0.2, u), step=t * 2.4, big=big, dn=LO * (1 - u))
    elif t < 83.9:  # shoves sand up into the doorway: claws working, in view under the plug
        her(0.2 + 0.01 * math.sin(t * 7), step=t * 1.2, dig=True, big=big)
        rig.shrimp_pose(sa, arm=(-30 + 25 * math.sin(t * 7), 0), sarm=(-30 + 25 * math.sin(t * 7 + 1), 0))
    elif t < 86.6:  # sunrise: digs the plug out again
        her(0.2 + 0.01 * math.sin(t * 7), step=t * 1.2, dig=True, big=big)
        rig.shrimp_pose(sa, arm=(-30 + 25 * math.sin(t * 8), 0), sarm=(-30 + 25 * math.sin(t * 8 + 1), 0))
    elif t < 88.0:
        her(lerp(0.2, -0.02, seg(t, 86.6, 88.0)), step=t * 1.5, big=big)
    elif t < 91.0:   # head and big claw out of the door; the eel grabs the claw
        her(-0.02, step=0.0, big=big)
        rig.shrimp_pose(sa, arm=(lerp(0, -25, seg(t, 88.6, 89.0)) + (8 * math.sin(t * 20) if t > 89.0 else 0), 0))
    elif t < 93.0:   # claw breaks off: she drops down the tunnel (he is up in the chamber, out of her way)
        her(lerp(-0.02, 0.6, seg(t, 91.0, 92.8)), step=t * 3, big=False)
    elif t < 99.8:   # no gun, then the new claw grows over the molts
        her(0.6, step=0.03 * math.sin(t), big=False, newclaw=nc)
        rig.shrimp_pose(sa, clawL=(25 * max(0, math.sin(t * 3)) if t > 99.0 else 0))
    elif t < 102.6:  # backs into the chamber, low, so he can swim out above her
        u = seg(t, 99.8, 100.8); her(lerp(0.6, CH, u), step=0.03 * math.sin(t) + (t * 2 if t < 100.8 else 0), big=False, newclaw=nc, dn=LO * u)
        rig.shrimp_pose(sa, clawL=(25 * max(0, math.sin(t * 3)) if t > 101.4 else 0))
    elif t < 110.06:
        u = seg(t, 102.6, 103.6); her(lerp(CH, 0.78, u), step=0.03 * math.sin(t) + (t * 2 if t < 103.6 else 0), big=False, newclaw=1.0, dn=LO * (1 - u))
    elif t < 111.6:  # pushes past the goby: she squeezes low, he lifts high
        u = seg(t, 110.06, 111.6); her(lerp(0.78, 0.4, u), step=t * 2.6, big=False, newclaw=1.0, dn=-0.007 * math.sin(math.pi * u))
    elif t < 126.0:
        c = seg(t, 112.3, 113.3) if t < 116.42 else 0.0
        her(0.4, step=0.0, big=False, newclaw=1.0, cockL=c)
    elif t < 134.6:
        her(0.4 + 0.02 * seg(t, 126.0, 127.0), step=0.0, big=False, newclaw=1.0)
    else:            # back to digging at the opening spot (matches frame 1 at 138.9); he squeezes past above her on his way up
        u = seg(t, 134.6, 136.0); w = seg(t, 134.6, 136.4)
        her(lerp(0.42, 0.5, u), step=t * 2.2 if u < 1 else 0.6 + 0.5 * math.sin(t * 6), dig=u >= 1, big=False, newclaw=1.0, dn=-0.007 * math.sin(math.pi * w))
        if u >= 1: rig.shrimp_pose(sa, arm=(-25 + 15 * math.sin(t * 6), 0), sarm=(-25 + 15 * math.sin(t * 6 + 1.5), 0))

def pose_him(t):
    if t < 78.3: him(0.08, bend=6 * math.sin(t * 1.6))
    elif t < 79.2: u = seg(t, 78.3, 79.2); him(lerp(0.08, CH, u), bend=10 * math.sin(t * 12), dn=HI * u)       # down into the chamber, above her
    elif t < 101.0: him(CH, up=True, bend=4 * math.sin(t * 1.3), dn=HI)
    elif t < 102.5: u = seg(t, 101.0, 102.5); him(lerp(CH, 0.36, u), up=True, bend=8 * math.sin(t * 10), dn=HI * (1 - u))
    elif t < 105.6: him(0.36, bend=4 * math.sin(t * 1.3))
    elif t < 110.06: him(0.36 + 0.05 * seg(t, 105.6, 106.4), bend=18 * math.sin(t * 9) * (1 if t < 108 else 0.4))   # flinches from the jaws
    elif t < 111.6: u = seg(t, 110.06, 111.6); him(lerp(0.41, 0.66, u), up=True, dn=0.008 * math.sin(math.pi * u))
    elif t < 134.6: him(0.66, bend=4 * math.sin(t * 1.3))
    else: w = seg(t, 134.6, 136.4); him(lerp(0.66, 0.03, w), bend=8 * math.sin(t * 10) * (1 - seg(t, 136.0, 136.6)), dn=0.008 * math.sin(math.pi * w))

ani.bake(lambda t: (pose_her(t), pose_him(t)), T0, T1, every=2, who=('shrimp', 'goby'))

# ------------------------------------------------------------------ eel timing
eel_at(T0, 1.5, 0.0); eel_at(84.3, 1.5); eel_at(86.4, 0.13, 0.0); eel_at(88.4, 0.14)
# the grab: find the eel distance whose snout sits on her claw tip at 88.9
sc.frame_set(F(88.9)); bpy.context.view_layer.update(); ct = K.claw_tip()
best = min((d / 1000 for d in range(40, 200)), key=lambda d: (eel_head_at(d)[0] - ct).length)
eel_at(88.4, 0.14, 0.0); eel_at(88.7, best + 0.012, 0.9); eel_at(88.9, best, 0.2); eel_at(90.44, best, 0.2)
eel_at(91.0, best + 0.012, 0.2); eel_at(91.7, best + 0.04, 0.2); eel_at(93.0, best + 0.3, 0.2); eel_at(94.5, 1.5, 0.0)
eel_at(102.6, 1.5); eel_at(104.9, 0.14, 0.0); eel_at(105.4, 0.07, 0.3); eel_at(106.3, 0.02, 0.8); eel_at(109.6, 0.0, 0.6); eel_at(110.4, 0.006, 0.9)
eel_at(125.7, 0.006, 0.6); eel_at(125.85, 0.03, 1.0); eel_at(126.3, 0.045, 1.0); eel_at(130.8, 0.05, 0.3)
eel_at(131.6, 0.15, 0.0); eel_at(134.2, 0.7); eel_at(T1, 1.5)

# the broken claw rides away in the eel's jaws: copies of her claw meshes baked onto the snout
sc.frame_set(F(90.98)); bpy.context.view_layer.update()
claw_src = [o for o in sa['bigarm'].children_recursive if o.type == 'MESH']
sn0, hd0 = K.snout(0.0); R0 = hd0.to_track_quat('X', 'Z').to_matrix().to_4x4(); B0 = Matrix_T = None
from mathutils import Matrix
B0 = Matrix.Translation(sn0) @ R0
copies = []
for o in claw_src:
    c = o.copy(); c.data = o.data.copy(); c.animation_data_clear(); c.parent = None; c.matrix_world = o.matrix_world.copy(); c.hide_render = False
    K.S['castc'].objects.link(c); c['rel'] = None; copies.append((c, B0.inverted() @ o.matrix_world))
for c, _ in copies: key_vis([c], F(T0), False); key_vis([c], F(91.0), True); key_vis([c], F(93.2), False)
for f in range(F(91.0), F(93.2) + 1, 2):
    sc.frame_set(f); bpy.context.view_layer.update(); sn, hd = K.snout(0.0)
    Bf = Matrix.Translation(sn) @ hd.to_track_quat('X', 'Z').to_matrix().to_4x4()
    for c, rel in copies:
        c.matrix_world = Bf @ rel; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f); c.keyframe_insert('scale', frame=f)

# ------------------------------------------------------------------ the night door plug: grows 79.3-82.4, dug out 84.6-86.5
ani.loose_plug(fill=(79.6, 82.6), clear=(84.6, 86.5), from_below=True)
door_obj = bpy.data.objects.get('door')
# sand flying OUT of the door while she digs (sunrise dig-out, and the closing dig = film loop)
ani.spray(84.6, 86.6, DOOR + V((0, 0, 0.012)), n=18, seed=3, up=0.05, side=0.06)
ani.spray(136.0, T1, DOOR + V((0, 0, 0.012)), n=24, seed=5, up=0.05, side=0.06)
# grains pushed up the shaft while she seals it (stay inside the door)

# ------------------------------------------------------------------ night prowler: a big fish cruises over the open door (72-78)
pf = K.fish(V((0, 0, 0)), yaw=0); pfo = [pf] + list(pf.children); pf.scale = (0.02,) * 3
key_vis(pfo, F(T0), False); key_vis(pfo, F(72.2), True); key_vis(pfo, F(78.4), False)
for t_, x in ((72.2, 0.45), (75.3, 0.06), (76.2, 0.0), (78.4, -0.42)):
    key(pf, F(t_), V((x, 0.09, M + 0.05 + (0.01 if x > 0.03 else 0))), rad(0, 0 if t_ < 75 else 8, 180)); pf.keyframe_insert('scale', frame=F(t_))

# ------------------------------------------------------------------ the shot: claw snaps shut (116.42) -> jet -> bubble -> collapse (125.65)
sc.frame_set(F(116.5)); bpy.context.view_layer.update()
tip = K.claw_tip(left=True); sn, hd = K.snout(0.03); bpos = tip.lerp(sn, 0.72)
jet = K.jet(tip, bpos, r_bub=0.008)
core = K._track(K.P.tube('jet_core', [tuple(tip), tuple(tip.lerp(bpos, 0.5)), tuple(bpos)], [0.0016, 0.0024, 0.0012], K.toon('jetcore', '#dff8ff', emit=True), ring=10, subsurf=0)); jet.append(core)
streaks = [o for o in jet if o.name.startswith('jet')]; bub = [o for o in jet if o.name == 'bubble' or (o.name.startswith('bubble') and 'glint' not in o.name)][0]
glint = [o for o in jet if 'glint' in o.name]
key_vis(jet, F(T0), False); key_vis(streaks, F(116.45), True); key_vis(streaks, F(121.3), False)
key_vis([bub] + glint, F(121.2), True); key_vis([bub] + glint, F(126.0), False)
bs0 = bub.scale.copy()
for t_, s_ in ((121.2, 0.2), (122.0, 0.8), (123.2, 1.25), (125.5, 1.3), (125.65, 1.4), (125.95, 0.05)):
    bub.scale = bs0 * s_; bub.keyframe_insert('scale', frame=F(t_))
ring_m = bpy.data.materials.new('shock'); ring_m.use_nodes = True; _n = ring_m.node_tree.nodes; _n.clear()
_e = _n.new('ShaderNodeEmission'); _e.inputs[0].default_value = (1, 1, 1, 1); _e.inputs[1].default_value = 3.0
_o = _n.new('ShaderNodeOutputMaterial'); ring_m.node_tree.links.new(_e.outputs[0], _o.inputs[0])
rings = []
for k in range(2):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0006, location=bpos)
    ring = bpy.context.object; ring.name = 'shock_ring%d' % k; ring.data.materials.append(ring_m); ring.rotation_euler = rad(90, 0, 0)
    key_vis([ring], F(T0), False); t0r = 125.9 + 0.12 * k; key_vis([ring], F(t0r), True); key_vis([ring], F(t0r + 0.45), False)
    for t_, s_ in ((t0r, 0.3), (t0r + 0.45, 2.0)): ring.scale = (s_,) * 3; ring.keyframe_insert('scale', frame=F(t_))
    rings.append(ring)
rnd = random.Random(4); m = K._mat_sand(); grit = []
for i in range(14):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0.004, 0.02)
    g = K._grain(bpos + V((math.cos(a) * r, 0.004, math.sin(a) * r)), rnd.uniform(0.0008, 0.0016), m); grit.append(g)
    key_vis([g], F(T0), False); key_vis([g], F(125.95), True); key_vis([g], F(126.7), False)
    g.keyframe_insert('location', frame=F(125.95)); g.location = bpos + V((math.cos(a) * r * 2.6, 0.004, math.sin(a) * r * 2.6)); g.keyframe_insert('location', frame=F(126.7))

# ------------------------------------------------------------------ labels
def joint():
    bpy.context.view_layer.update(); return sa['bigarm'].matrix_world.translation.copy() if t_now() < 91.0 else K.snout(0.0)[0]
def t_now(): return (sc.frame_current - 1) / 30
ani.label(83.0, 83.9, 'NIGHT DOOR', lambda: DOOR + V((0, 0, 0.03)))
ani.label(90.5, 91.9, 'JOINT', lambda: sa['bigarm'].matrix_world.translation + V((0, 0, 0.012)))
ani.label(93.3, 95.3, 'NO GUN', lambda: K.shrimp_head() + V((0.0, 0, 0.02)))
ani.label(95.8, 101.6, 'NEW CLAW', lambda: K.claw_pos(left=True) + V((0, 0, 0.02)))
ani.label(102.06, 102.9, 'THE SWITCH', lambda: K.shrimp_head() + V((0.0, 0, 0.025)))
ani.label(113.0, 114.8, 'HAMMER', lambda: K.claw_pos(left=True) + V((0, 0, 0.022)))
ani.label(118.6, 121.1, '90 KM/H', lambda: tip.lerp(bpos, 0.5) + V((0, 0, 0.018)))
ani.label(121.6, 125.4, 'BUBBLE', lambda: bpos + V((0, 0, 0.02)))
ani.label(129.66, 130.6, 'BUBBLE GUN', lambda: bpos + V((0, 0, 0.03)))

# ------------------------------------------------------------------ camera (side view, az -90; one continuous move)
def sb(): return K.corners(K.body(K.sm))
def gb(): return K.corners(K.gm)
def eh():
    h, hd = K.eel_head(); return [h + hd * 0.03, h - hd * 0.08, h + V((0, 0, 0.012))]
def ehc(maxd=0.22):
    out = []
    for p in eh():
        v = p - DOOR
        if v.length > maxd: v = v.normalized() * maxd
        out.append(DOOR + v)
    return out
def pfp(): return [pf.matrix_world.translation + V((0.03, 0, 0.02)), pf.matrix_world.translation - V((0.03, 0, 0.0))] if abs(pf.matrix_world.translation.x) < 0.2 else []
def burrow(): return [DOOR + V((0.05, 0, 0.04)), DOOR + V((-0.05, 0, 0.0)), V((-0.2, TY, -0.15)), V((0.02, TY, -0.15))]
def dig_close(f): return (sb() + [K.path_pt(0.3)], -90, 4, 40, 0.42)
ani.beat(T0, 'they have everything', lambda f: (sb() + gb() + burrow(), -90, 6, 35, 0.42))
ani.beat(72.06, 'dark, door wide open', lambda f: (gb() + pfp() + [DOOR + V((0.07, 0, 0.07)), DOOR + V((-0.07, 0, 0.0))], -90, 6, 40, 0.42))
ani.beat(78.31, 'seals them inside', lambda f: (sb() + gb() + [DOOR + V((0.03, 0, 0.02)), DOOR + V((-0.03, 0, 0))], -90, 5, 45, 0.45))
ani.beat(80.1, 'claws pack the sand', lambda f: (sb() + [DOOR + V((0.025, 0, 0.012)), DOOR + V((-0.025, 0, -0.01))], -90, 5, 50, 0.45))
ani.beat(84.06, 'sunrise', lambda f: dict(loc=DOOR + V((0.0, -0.32, 0.03)), target=DOOR + V((0.0, 0.5, 0.32)), lens=30), glide=0.5)
ani.beat(85.4, 'digs it open, eel waiting', lambda f: (sb() + ehc() + [DOOR + V((0, 0, 0.04))], -90, 8, 40, 0.42), glide=0.6)
ani.beat(88.88, 'grabs her big claw', lambda f: (sb() + eh() + [DOOR + V((0, 0, 0.03))], -100, 10, 50, 0.42))
ani.beat(90.44, 'breaks at the joint', lambda f: (K.corners(K._claw_meshes()) + eh() + [K.shrimp_head()], -95, 8, 60, 0.42) if t_now() < 91.0 else (eh() + [K.shrimp_head(), DOOR], -95, 8, 50, 0.42))
ani.beat(92.0, 'escapes inside', lambda f: (sb() + [DOOR, K.path_pt(0.9)], -90, 5, 40, 0.42), static=0.85)
ani.beat(93.2, 'no gun', lambda f: (sb(), -85, 4, 50, 0.42))
ani.beat(95.66, 'small claw grows', lambda f: (sb(), -80, 6, 50, 0.42))
ani.beat(102.06, 'the switch', lambda f: (sb() + gb(), -90, 5, 45, 0.42))
ani.beat(103.06, 'eel comes back', lambda f: (sb() + gb() + ehc() + [DOOR + V((0, 0, 0.03))], -90, 8, 35, 0.42))
ani.beat(105.34, 'down the burrow', lambda f: (gb() + ehc() + [DOOR + V((0, 0, 0.03))], -90, 5, 40, 0.42))
ani.beat(108.0, 'goby closest to its jaws', lambda f: (gb() + eh(), -95, 5, 50, 0.42))
ani.beat(110.06, 'she pushes past him', lambda f: (sb() + gb() + eh(), -90, 5, 40, 0.42), static=0.85)
ani.beat(112.2, 'claw wide open', lambda f: (K.corners(K._claw_meshes(left=True)) + eh() + [K.shrimp_head()], -90, 5, 50, 0.45))
ani.beat(116.2, 'snaps shut, jet', lambda f: ([tip, bpos + V((0.01, 0, 0.01)), bpos - V((0.01, 0, 0.01))] + eh() + K.corners(K._claw_meshes(left=True)), -90, 4, 45, 0.42))
ani.beat(121.2, 'bubble', lambda f: ([bpos + V((0.015, 0, 0.015)), bpos - V((0.015, 0, 0.015)), tip, K.snout(0.0)[0]], -90, 4, 55, 0.42))
ani.beat(125.4, 'collapses in its face', lambda f: ([bpos + V((0.02, 0, 0.02)), bpos - V((0.02, 0, 0.02)), tip] + eh(), -90, 4, 50, 0.42))
ani.beat(129.5, 'bubble gun', lambda f: (sb() + eh() + [bpos], -90, 5, 40, 0.42))
ani.beat(130.85, 'eel jerks out, slides away', lambda f: (ehc(0.2) + [DOOR, DOOR + V((0.15, 0, 0.04)), DOOR + V((-0.03, 0, -0.06))], -90, 10, 35, 0.42), static=0.85)
ani.beat(134.59, 'goby back at the door, she digs', lambda f: (sb() + gb() + burrow(), -90, 6, 35, 0.42))
ani.beat(137.9, 'loop: back to the first frame', dig_close, hold=True)
ani.finish('e')
