# Texas horned lizard vs red-tailed hawk: the full film (79.5 s, locked VO take 1), on the Gate 3 cast and set.
#   blender -b --factory-startup --python build_film.py -- OUT_DIR    -> OUT_DIR/film.blend, film_meta.json, anchors.json, sfx_events.json
# 30 fps timeline (F(t) = round(t*30)+1). One continuous performance per character, and ONE camera that glides between
# 33 beats locked to the VO word timings (no hard cuts: bru3D lesson). The last frame matches the first (the Short loops):
# the film opens on the hawk gliding in to land on its branch and ends on the same glide.
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC)
import chars                                                   # puts library, rigs and motion on sys.path
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); PI = math.pi; FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion, anim
motion.FPS = FPS
from motion import apply, set_rest
from rigbase import set_expression
from mathutils import Vector, Matrix, Euler
import set as S
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-30)); sc.collection.objects.link(so)
sky.build('world')
W = S.build(); G = W['ground']; AX, AY = W['ANTS']; BX, BY = W['BUSH']; GX, GY = W['GRASS_HIDE']
bx, by, bz = W['branch']; BR = Vector((bx, by, bz + chars.PERCH_H))
print('SET built %.1f s' % (time.time() - T0), flush=True)
VO_END = 79.5; NF = round(VO_END * FPS) + 1
# r2: the puddle moves: slow ripple rings spread from three points and thin out; a sparkle rides across the water
_RIP = common.toon('ripple', '#d9eef8', emit=True); _PX, _PY, _PW, _PD = W['PUDDLE']
for k, (ox, oy, ph) in enumerate(((-0.10, 0.03, 0.0), (0.08, -0.05, 0.9), (0.02, 0.07, 1.7))):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.012, major_segments=40, minor_segments=4); rg = bpy.context.active_object
    rg.name = 'puddle_ripple'; rg.data.materials.append(_RIP); rg['kind'] = 'water'; rg.location = (_PX + ox, _PY + oy, 0.0122)
    for f in range(1, NF + 1, 6):
        u = (((f - 1) / FPS + ph) % 2.6) / 2.6; r = 0.012 + 0.11 * u
        rg.scale = (r, r * _PD / _PW, max(0.02, 1.0 - u) * 0.5); rg.keyframe_insert('scale', frame=f)
def F(t): return int(round(t * FPS)) + 1
EVENTS = []                                                    # sfx: (t, type)
liz = chars.lizard('lizard'); hk = chars.hawk('hawk')
for o in [liz] + list(liz.children_recursive): o['kind'] = o.get('kind', 'char')

# ---------------------------------------------------------------- LIZARD (part 1: ants, the swoop, the bush)
L0 = (-0.50, -0.42, 0.0); TRAIL = (-0.80, -0.10, 0.0)   # g5 r2: her mouth sits ON the ant trail
set_rest(liz, L0, 2.37)
def run(plan):
    for t0, t1, act, kw in plan: apply(liz, act, (F(t0), F(t1) - 1), ground=G, **kw)
run([(0.0, 14.76, 'idle_breathe', dict(target=(-0.9, 0.0, 0.0))),
     (14.76, 17.20, 'walk', dict(path=[(-0.72, -0.24, 0.0), TRAIL])),
     (17.20, 25.50, 'idle_breathe', dict(target=(-0.80, 0.10, 0.0))),
     (25.50, 26.90, 'trot', dict(path=[(BX + 0.12, BY - 0.40, 0.0), (BX + 0.03, BY - 0.26, 0.0)])),   # head and body under the bush's front edge
     (26.90, 35.00, 'idle_breathe', {})])
EVENTS += [(14.9, 'scurry'), (25.55, 'scurry')]
for k in range(5):                                             # licking up harvester ants: tongue flicks on the ant trail
    t = 17.45 + k * 0.62; f = F(t); chars.lizard_tongue(liz, f, 0.0); chars.lizard_tongue(liz, f + 2, 1.0); chars.lizard_tongue(liz, f + 7, 1.0); chars.lizard_tongue(liz, f + 9, 0.0)   # g5 r2: held out 5 frames: reads on a phone
set_expression(liz, 'calm', frame=1); set_expression(liz, 'scared', frame=F(2.3)); set_expression(liz, 'calm', frame=F(6.0))
set_expression(liz, 'happy', frame=F(17.3)); set_expression(liz, 'scared', frame=F(24.6))
chars.set_flat(liz, 0.0, frame=F(27.05)); chars.set_flat(liz, 1.0, frame=F(27.5)); chars.set_flat(liz, 1.0, frame=F(34.6)); chars.set_flat(liz, 0.0, frame=F(35.0))
chars.set_puff(liz, 0.0, frame=1)
print('lizard part 1 %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- LIZARD (part 2: "one day", the pale sand)
P1 = (0.30, -0.22, 0.0); P2 = (0.98, -0.08, 0.0)
set_rest(liz, P1, 0.2)                                         # off screen: the camera is up in the sky (34.4-35.4 s)
apply(liz, 'walk', (F(35.0), F(41.2) - 1), ground=G, path=[(0.62, -0.17, 0.0), P2])
apply(liz, 'idle_breathe', (F(41.2), F(53.9) - 1), ground=G, target=(1.4, -0.08, 0.0))
set_expression(liz, 'calm', frame=F(35.0)); set_expression(liz, 'scared', frame=F(42.2)); set_expression(liz, 'determined', frame=F(46.1))
chars.set_puff(liz, 0.0, frame=F(46.2)); chars.set_puff(liz, 1.0, frame=F(47.6))        # gulps air and puffs up
EVENTS += [(46.35, 'gulp'), (47.3, 'puff')]

# ---------------------------------------------------------------- HAWK: one flight path for the whole film
# key positions (t, xyz); ctrl(t) gives the wing/leg/head state. The hawk is on screen only after it is named (0.34 s).
dirL = (Vector(L0) - BR).xy.normalized(); H0 = math.atan2(dirL.y, dirL.x)
S0 = BR + Vector((0.70, 0.05, 0.25))                                   # the opening glide comes in along the branch from open air (and the film ends on it)
HL = Vector((-0.92, -0.02, 0.195)); HP = Vector((1.24, -0.07, 0.195)); HP2 = Vector((1.12, -0.08, 0.195))   # g5 r2: feet ON the sand (0.155 buried the legs: 'stub')   # r2: close enough that the beak reaches her
KEYS = [(0.0, S0), (0.45, BR), (21.0, BR), (21.6, BR + Vector((0.45, -0.45, 0.45))), (22.64, Vector((-0.45, 0.30, 1.45))),
        (23.40, Vector((0.15, -0.15, 1.35))), (24.10, Vector((-0.20, -0.55, 1.05))), (25.10, Vector((-0.74, -0.16, 0.30))),
        (25.55, Vector((-0.86, -0.06, 0.22))), (26.30, Vector((-1.10, 0.45, 0.70))), (27.50, Vector((-1.70, 0.25, 1.15))),
        (28.80, Vector((-1.35, -0.40, 1.00))), (30.00, Vector((-0.70, -0.30, 0.60))), (30.80, Vector((-0.85, -0.06, 0.28))),
        (31.25, HL), (34.30, HL), (34.70, HL + Vector((0.25, -0.05, 0.45))), (35.30, Vector((0.10, 0.25, 1.80))),
        (36.10, Vector((0.85, 0.55, 2.00))), (37.40, Vector((1.35, 0.40, 1.70))), (38.60, Vector((1.65, -0.20, 1.60))),
        (39.80, Vector((1.20, -0.60, 1.50))), (41.00, Vector((0.60, -0.30, 1.40))), (42.20, Vector((0.95, 0.30, 1.20))),
        (43.10, Vector((1.55, 0.20, 0.60))), (43.60, Vector((1.38, -0.04, 0.26))), (43.95, HP), (44.10, HP), (44.70, HP2), (52.40, HP2)]
GRIP_T = 53.9; REL_T = 73.45
def ctrl(t):
    f = F(t)
    if t < 0.45: return dict(amp=0.5, rate=4.0, spread=1.0, legs=1.0 + t / 0.45 * 0.6, grip=0.0, fan=1.0, pitch=-0.35, heading=PI)
    if t < 1.4: k = (t - 0.45) / 0.95; return dict(amp=0.0, spread=max(0.0, 1.0 - 2 * k), legs=1.0, grip=min(1.0, 2 * k) * 0.7, fan=0.8 - 0.5 * k, heading=2 * PI + H0, look=(0.0, 0.3 * k))   # lands, folds, turns on the branch to face her
    if t < 21.0: return dict(amp=0.0, spread=0.0, legs=1.0, grip=0.7, fan=0.3, heading=2 * PI + H0,
                             look=((0.35 * math.sin(t * 0.9)) if t > 6.0 else 0.1 * math.sin(t * 1.3), 0.45 if t < 6.0 else 0.2))
    if t < 21.6: return dict(amp=0.9, rate=3.6, spread=1.0, legs=max(0.0, 1.0 - (t - 21.0) / 0.4), fan=0.6)
    if t < 24.1: return dict(amp=0.3 if t < 22.4 else 0.0, rate=2.8, spread=1.0, fan=0.5, look=(0.0, 0.5))
    if t < 25.6: return dict(amp=0.0, spread=0.7, legs=min(2.0, (t - 24.1) / 0.6 * 2.0), grip=0.0, fan=0.9, pitch=0.2, look=(0.0, 0.4))
    if t < 26.6: return dict(amp=0.9, rate=4.0, spread=1.0, legs=max(0.0, 2.0 - (t - 25.6) * 2.5), fan=0.8)
    if t < 30.8: return dict(amp=0.15, rate=2.6, spread=1.0, fan=0.5, look=(0.0, 0.45))
    if t < 31.25: return dict(amp=0.7, rate=4.0, spread=1.0, legs=1.6, grip=0.2, fan=1.0, pitch=-0.45)
    if t < 34.3:
        k = min(1.0, (t - 31.25) / 0.35); kk = min(1.0, (t - 31.25) / 0.25)
        return dict(amp=0.0, spread=1.0 - k, legs=1.6 - 0.6 * kk, pitch=-0.45 * (1 - kk), grip=0.5, heading=2.45, look=(0.75 * math.sin((t - 31.6) * 1.9), 0.3), fan=0.4)
    if t < 35.3: return dict(amp=0.9, rate=3.8, spread=1.0, legs=max(0.0, 1.0 - (t - 34.3) / 0.4), fan=0.6)
    if t < 43.1: return dict(amp=0.12 if t < 36.5 else 0.0, rate=2.6, spread=1.0, fan=0.5, look=(0.0, 0.55))
    if t < 43.95: return dict(amp=0.6 if t > 43.6 else 0.0, rate=4.0, spread=1.0 if t > 43.4 else 0.8, legs=1.6, grip=0.1, fan=1.0, pitch=-0.45 if t > 43.6 else 0.15)
    if t < 44.3: k = (t - 43.95) / 0.35; return dict(amp=0.0, spread=1.0 - k, legs=1.6 - 0.6 * min(1.0, k * 1.4), pitch=-0.45 * (1 - min(1.0, k * 1.4)), grip=0.4, fan=0.6, heading=PI)   # g5 r2: blend the landing (no 1-frame snap)
    if t < 46.0: k = min(1.0, (t - 44.3) / 0.5); return dict(amp=0.0, spread=0.0, legs=1.0, grip=0.4, heading=PI, pitch=0.55 * k, look=(0.0, 1.05 * k), fan=0.4)   # neck down: tries to swallow (g5 r2: beak reaches her)
    if t < 52.4:                                                # she puffs: it pulls back, cocks its head left and right (too wide)
        k = min(1.0, (t - 46.0) / 1.2)
        return dict(amp=0.0, spread=0.15, legs=1.0, grip=0.4, heading=PI, pitch=0.35 * (1 - k), look=(0.45 * math.sin((t - 47.5) * 2.4) * k, 0.75 - 0.35 * k), fan=0.5)
    return None                                                 # 52.4 on: keyed by the grab/carry block below
st = anim.fly(hk, 1, F(52.4), [(F(t), tuple(p)) for t, p in KEYS], lambda f: ctrl((f - 1) / FPS), chars.hawk_pose, heading0=PI, fps=FPS)
chars.hawk_expression(hk, 'calm', frame=1); chars.hawk_expression(hk, 'determined', frame=F(1.0)); chars.hawk_expression(hk, 'determined', frame=F(44.0))
chars.hawk_expression(hk, 'scared', frame=F(47.4)); chars.hawk_expression(hk, 'determined', frame=F(52.4))
EVENTS += [(0.05, 'wings'), (0.42, 'land_soft'), (21.05, 'wings'), (24.2, 'swoop'), (25.6, 'wings'), (30.9, 'wings'), (31.2, 'land_soft'),
           (34.35, 'wings'), (43.15, 'swoop'), (43.7, 'wings'), (43.95, 'land_soft'), (52.45, 'wings'), (73.5, 'wings')]
print('hawk part 1 %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- the grab, the carry, the blood, the release
import bird; P = bird.parts(hk)
def ankles(f):
    sc.frame_set(f); return (P['ankL'].matrix_world.translation + P['ankR'].matrix_world.translation) / 2
def hover_pose(f, loc, hd, legs, grip, amp=0.85, look=(0.0, 0.6), pitch=-0.55, ph=None):
    chars.hawk_pose(hk, f, tuple(loc), heading=hd, pitch=pitch, flap=ph, amp=amp, spread=1.0, legs=legs, grip=grip, look=look, fan=0.9)
# lizard position at the grab = end of her idle (she stays put)
liz_at = Vector(json.loads(liz['_state'])['pos']); liz_hd = json.loads(liz['_state'])['head']
phase = st['phase']; f0 = F(52.4); fg = F(GRIP_T); fr = F(REL_T)
# 52.4 -> 53.9: flaps up off the sand and over her, talons swinging forward
UP = Vector((HP2.x - 0.05, HP2.y, 0.42)); OVER = Vector((liz_at.x + 0.01, liz_at.y, 0.0))
for f in range(f0, fg + 1):
    u = (f - f0) / (fg - f0); s_ = u * u * (3 - 2 * u); phase += 4.2 / FPS
    pos = HP2.lerp(UP, min(1.0, math.sqrt(max(u, 0.0) / 0.6))) if u < 0.6 else UP.lerp(Vector((OVER.x, OVER.y, 0.30)), (u - 0.6) / 0.4)
    hover_pose(f, pos, PI, legs=1.0 + min(1.0, u * 1.4), grip=0.0, amp=0.2 + 0.7 * min(1.0, u * 1.3), look=(0.0, 0.7), pitch=-0.4 - 0.2 * u, ph=phase)
# solve the grab height: ankles 0.022 m above her back at the grip frame
hover_pose(fg, (OVER.x, OVER.y, 0.30), PI, legs=1.7, grip=1.0, ph=phase)
for _ in range(3):
    a = ankles(fg); pos = Vector((OVER.x, OVER.y, 0.30)) + Vector((liz_at.x - a.x, liz_at.y - a.y, (liz_at.z + 0.055) - a.z))
    OVER = Vector((pos.x, pos.y, 0.0)); hover_pose(fg, pos, PI, legs=1.7, grip=1.0, ph=phase)
GZ = pos.z; GP = pos.copy()
EVENTS += [(GRIP_T, 'grab')]
# carry: lift to ~0.30 m over the sand, wheel round to face +x (toward the grass), drift slowly east while it hovers
CARRY = [(GRIP_T, GP), (GRIP_T + 1.4, GP + Vector((0.08, 0.0, 0.30))), (60.0, GP + Vector((0.20, 0.02, 0.33))), (66.0, GP + Vector((0.34, 0.03, 0.31))),
         (70.0, GP + Vector((0.45, 0.02, 0.33))), (REL_T, GP + Vector((0.55, 0.0, 0.32)))]
def carry_hd(t): u = max(0.0, min(1.0, (t - (GRIP_T + 0.4)) / 1.8)); return PI + (2 * PI - PI) * (u * u * (3 - 2 * u))
def shake(t):                                                    # face full of blood: head shakes hard, then keeps flicking
    if t < 64.6: return 0.0
    k = min(1.0, (t - 64.6) / 0.3); return k * (0.55 * math.sin((t - 64.6) * 17.0) if t < 69.7 else 0.4 * math.sin((t - 64.6) * 14.0))
for f in range(fg + 1, fr + 1):
    t = (f - 1) / FPS; phase += 4.0 / FPS; pos = anim.catmull([(F(a), tuple(b)) for a, b in CARRY], f)
    hover_pose(f, pos, carry_hd(t), legs=1.7 - 0.4 * min(1.0, (t - GRIP_T) / 1.0), grip=1.0, amp=0.55 if 63.3 < t < 66.8 else 0.85, look=(shake(t), 0.75 if t < 64.6 else 0.35), ph=phase)
chars.hawk_expression(hk, 'determined', frame=fg); chars.hawk_expression(hk, 'scared', frame=F(64.5)); chars.hawk_expression(hk, 'sleepy', frame=F(67.6))
EVENTS += [(64.5, 'shake'), (69.9, 'shake')]
# the lizard rides in the talons: her body centre under the ankle midpoint, heading with the hawk; legs dangle
M_ = motion.info(liz)
def key_liz(f, loc, hd, dz_feet=-0.004):
    liz.location = loc; liz.rotation_euler = (0.0, 0.0, hd); liz.keyframe_insert('location', frame=f); liz.keyframe_insert('rotation_euler', frame=f)
    R = Euler((0, 0, hd)).to_matrix()
    for ln, rest in M_['legs'].items():
        ik = M_['ikobj'][ln]; ik.location = Vector(loc) + R @ (Vector(rest) * M_['s']) + Vector((0, 0, dz_feet)); ik.keyframe_insert('location', frame=f)
key_liz(fg - 1, liz_at, liz_hd, 0.0)
for f in range(fg, fr + 1):
    t = (f - 1) / FPS; a = ankles(f); hd = carry_hd(t); hd_l = liz_hd + (hd - PI) + (0.05 * math.sin(t * 38.0) if 57.8 < t < 63.5 else 0.0)   # squeezing: a fine tremble
    key_liz(f, (a.x, a.y, max(G(a.x, a.y), a.z - 0.030)), hd_l, dz_feet=-0.004 - 0.008 * min(1.0, (t - GRIP_T) / 0.6))
chars.set_puff(liz, 1.0, frame=F(56.0)); chars.set_puff(liz, 0.55, frame=F(58.5))
set_expression(liz, 'determined', frame=fg); set_expression(liz, 'sleepy', frame=F(57.8)); set_expression(liz, 'determined', frame=F(63.5))
# blood ring round her eyes (tiny vessels bursting), then the jet out of the eyelid straight into the hawk's face
EYES = [o for o in liz.children_recursive if o.type == 'MESH' and o.name.startswith('lizard_eye')] or \
       [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('lizard_eye')]
RED = common.toon('eye_blood', '#c4161c')
for e in EYES:
    r_ = max(e.dimensions) / max(max(e.matrix_world.to_scale()), 1e-6) * 0.62
    bpy.ops.mesh.primitive_torus_add(major_radius=r_, minor_radius=r_ * 0.28, major_segments=20, minor_segments=6); ring = bpy.context.active_object
    ring.name = 'lizard_eyeblood'; ring.data.materials.append(RED); ring['kind'] = 'fx'
    for c_ in ring.users_collection: c_.objects.unlink(ring)
    sc.collection.objects.link(ring)
    ring.parent = e; ring.location = (0, 0, 0); ring.rotation_euler = (PI / 2, 0, 0)
    for f, s_ in ((1, 0.0), (F(60.9), 0.0), (F(62.6), 1.0), (F(73.0), 1.0), (F(73.6), 0.0)):
        ring.scale = (s_ + 1e-4,) * 3; ring.keyframe_insert('scale', frame=f)
# ---------------------------------------------------------------- dissection cutaway (reference: Zack D, used ONCE, only here)
# 57.7-63.5 s: her skin turns to clear glass with a blue rim; inside, the two head veins run from the neck to sinuses ringing
# her eyes. On "squeezes the veins in her head shut" muscle bands pinch the veins at the neck; on "pressure" the sinuses swell
# and glow; on "bursts tiny vessels" little red bursts pop round the eyes. Then the skin comes back for the real squirt.
T_IN, T_OUT = 57.75, 63.35
GH = []
for o in [liz] + list(liz.children_recursive):
    if o.type != 'MESH' or o.name.startswith('lizard_eye') or 'tongue' in o.name or 'pupil' in o.name: continue
    for i, ms in enumerate(o.material_slots):
        if not ms.material: continue
        if not ms.material.name.startswith('ghost_'):
            m2 = ms.material.copy(); m2.name = 'ghost_' + ms.material.name; ms.material = m2
            nt = m2.node_tree; N = nt.nodes; Lk = nt.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
            if not out.inputs['Surface'].links: continue
            src = out.inputs['Surface'].links[0].from_socket
            tr = N.new('ShaderNodeBsdfTransparent'); lw_ = N.new('ShaderNodeLayerWeight'); lw_.inputs[0].default_value = 0.35
            em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.45, 0.80, 1.0, 1); em.inputs[1].default_value = 1.6
            rim = N.new('ShaderNodeMixShader'); Lk.new(lw_.outputs['Facing'], rim.inputs[0]); Lk.new(tr.outputs[0], rim.inputs[1]); Lk.new(em.outputs[0], rim.inputs[2])
            mx = N.new('ShaderNodeMixShader'); mx.name = 'ghost'; mx.inputs[0].default_value = 0.0
            Lk.new(src, mx.inputs[1]); Lk.new(rim.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs['Surface'])
            GH.append(mx)
    if 'ink' in o.modifiers:
        md = o.modifiers['ink']
        for f_, on in ((1, True), (F(T_IN + 0.2), True), (F(T_IN + 0.25), False), (F(T_OUT - 0.25), False), (F(T_OUT - 0.2), True)):
            md.show_render = on; md.show_viewport = on; md.keyframe_insert('show_render', frame=f_); md.keyframe_insert('show_viewport', frame=f_)
for mx in GH:
    for f_, v in ((1, 0.0), (F(T_IN), 0.0), (F(T_IN + 0.45), 0.92), (F(T_OUT - 0.4), 0.92), (F(T_OUT), 0.0)):
        mx.inputs[0].default_value = v; mx.inputs[0].keyframe_insert('default_value', frame=f_)
# the veins: built in world space at the cutaway's middle frame, then parented to her head bone
fc_ = F(60.0); sc.frame_set(fc_)
HB = liz.pose.bones['head']; HW = liz.matrix_world @ HB.matrix
_ep = [e.matrix_world.translation.copy() for e in EYES]
eyes_w = list(max(((p_, q_) for p_ in _ep for q_ in _ep), key=lambda pq: (pq[0] - pq[1]).length)) if len(_ep) >= 2 else []   # the two eyes farthest apart
VEIN = common.toon('cut_vein', '#b0182a', emit=True); SINUS = common.toon('cut_sinus', '#ff2a3a', emit=True); BAND = common.toon('cut_band', '#f2a0b0', emit=True)
def tube_w(name, pts, r, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p_ in enumerate(pts): sp.points[i].co = (p_.x, p_.y, p_.z, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(mat); o['kind'] = 'fx'; return o
def to_head(o):
    mw = o.matrix_world.copy(); o.parent = liz; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_world = mw
CUT = []
if len(eyes_w) == 2:
    ec = (eyes_w[0] + eyes_w[1]) / 2; er = max((eyes_w[0] - eyes_w[1]).length * 0.18, 0.002)
    neck = HW.translation.copy(); fwd = (ec - neck).normalized(); up = (HW.to_3x3() @ Vector((0, 0, 1))).normalized()
    for e in eyes_w:
        side = (e - ec).normalized()
        n0 = neck - fwd * er * 2.5 + side * er * 1.2 - up * er * 0.6; m0 = neck.lerp(e, 0.5) + side * er * 0.6 - up * er * 0.4; e0 = e - fwd * er * 1.3
        v = tube_w('cut_vein', [n0, m0, e0], er * 0.20, VEIN); CUT.append(v)
        for k in range(3):                                                  # small branches over the skull
            b0 = neck.lerp(e, 0.3 + 0.2 * k) + side * er * 0.5; CUT.append(tube_w('cut_vein', [b0, b0 + up * er * 0.9 + side * er * 0.5 * (k - 1)], er * 0.09, VEIN))
        bpy.ops.mesh.primitive_torus_add(major_radius=er * 1.25, minor_radius=er * 0.22, major_segments=24, minor_segments=8); ring = bpy.context.active_object
        ring.name = 'cut_sinus'; ring.data.materials.append(SINUS); ring['kind'] = 'fx'; ring.location = e
        ring.rotation_euler = side.to_track_quat('Z', 'Y').to_euler(); CUT.append(ring)
        for f_, sv in ((1, 1.0), (F(60.6), 1.0), (F(61.3), 1.55), (F(62.2), 1.75)):                     # pressure: the sinus swells
            ring.scale = (sv, sv, sv); ring.keyframe_insert('scale', frame=f_)
        bpy.ops.mesh.primitive_torus_add(major_radius=er * 0.42, minor_radius=er * 0.14, major_segments=16, minor_segments=6); band = bpy.context.active_object
        band.name = 'cut_band'; band.data.materials.append(BAND); band['kind'] = 'fx'; band.location = n0.lerp(m0, 0.45)
        band.rotation_euler = (m0 - n0).to_track_quat('Z', 'Y').to_euler(); CUT.append(band)
        for f_, sv in ((1, 1.0), (F(58.05), 1.0), (F(58.6), 0.45), (F(63.4), 0.45)):                   # "squeezes the veins shut"
            band.scale = (sv, sv, 1.0); band.keyframe_insert('scale', frame=f_)
        for j in range(7):                                                  # "bursts tiny vessels": little red pops round the eye
            a_ = j * 0.9; p_ = e + (side.cross(up).normalized() * math.cos(a_) + up * math.sin(a_)) * er * 1.6
            d_ = common.prim('uv_sphere', 'cut_burst', tuple(p_), (er * 0.28,) * 3, SINUS, segments=10, ring_count=6, col=sc.collection); d_['kind'] = 'fx'
            t0_ = 61.12 + 0.11 * j
            for f_, sv in ((1, 0.0), (F(t0_), 0.0), (F(t0_ + 0.12), 1.4), (F(t0_ + 0.3), 1.0)):
                d_.scale = (er * 0.28 * sv + 1e-5,) * 3; d_.keyframe_insert('scale', frame=f_)
            CUT.append(d_)
    for o in CUT:
        to_head(o); common.vis(o, 1, False); common.vis(o, F(T_IN + 0.25), True); common.vis(o, F(T_OUT - 0.2), False)
print('cutaway: %d parts, %d ghost materials' % (len(CUT), len(GH)), flush=True)
def eye_src(f):
    sc.frame_set(f); face_ = hk_face(f)
    return min((e.matrix_world.translation for e in EYES), key=lambda p: (p - face_).length) if EYES else liz.matrix_world.translation + Vector((0, 0, 0.03))
def hk_face(f):
    sc.frame_set(f); return P['neck'].matrix_world @ Vector((0.075, 0.0, 0.035))
anim.blood('blood', eye_src, hk_face, F(63.95), F(66.4), n=120, r0=0.013, r1=0.008)
EVENTS += [(63.9, 'squirt'), (64.15, 'splat')]   # g5 r2: splat on the first contact frame
SPL = common.toon('blood_splat', '#b3121b')
for i, (x, y, z, r) in enumerate(((0.085, 0.020, 0.040, 0.010), (0.080, -0.022, 0.044, 0.009), (0.105, 0.004, 0.030, 0.008), (0.070, 0.030, 0.020, 0.008),
                                  (0.072, -0.030, 0.024, 0.007), (0.095, -0.010, 0.050, 0.006), (0.060, 0.000, 0.058, 0.009))):
    r *= 1.7; d = common.prim('uv_sphere', 'blood_splat', (x, y, z), (r, r, r * 0.45), SPL, segments=10, ring_count=6, col=sc.collection); d['kind'] = 'fx'
    d.parent = P['neck']; d.location = (x, y, z)
    common.vis(d, 1, False); common.vis(d, F(64.4 + 0.08 * i), True); common.vis(d, F(76.0), False)
# release: talons open, she drops ~0.3 m to the sand (gravity), lands, deflates, scurries into the grass and freezes
ph_ = phase; fl = None
sc.frame_set(fr); a_rel = Vector(liz.location); hd_rel = liz.rotation_euler.z; z0 = a_rel.z; g = 9.8   # g5 r2: read her pose AT the release frame (blood keying had moved the scene to 66 s: 0.2 m jump)
for f in range(fr + 1, F(76.0)):
    t = (f - fr) / FPS; z = z0 - 0.5 * g * t * t; gz = G(a_rel.x, a_rel.y)
    if z <= gz: fl = f; break
    key_liz(f, (a_rel.x, a_rel.y, z), hd_rel, dz_feet=-0.012)
fl = fl or fr + 8; LAND = Vector((a_rel.x, a_rel.y, G(a_rel.x, a_rel.y)))
EVENTS += [((fl - 1) / FPS, 'thud')]
set_rest(liz, tuple(LAND), hd_rel)
apply(liz, 'idle_breathe', (fl, F(75.1) - 1), ground=G, target=(GX, GY, 0.0))
apply(liz, 'trot', (F(75.1), F(76.15) - 1), ground=G, path=[(GX - 0.18, GY - 0.06, 0.0), (GX - 0.02, GY, 0.0)])
apply(liz, 'idle_breathe', (F(76.15), NF), ground=G)
EVENTS += [(75.15, 'scurry')]
chars.set_puff(liz, 0.55, frame=fl); chars.set_puff(liz, 0.0, frame=fl + 10)
set_expression(liz, 'scared', frame=fl); set_expression(liz, 'determined', frame=F(75.1)); set_expression(liz, 'calm', frame=F(77.0))
chars.set_flat(liz, 0.0, frame=F(76.2)); chars.set_flat(liz, 1.0, frame=F(76.6))
# the hawk: shakes, flies off and back to its tree, arriving on the opening glide (loop)
END = [(REL_T, CARRY[-1][1]), (74.2, CARRY[-1][1] + Vector((0.15, 0.15, 0.40))), (75.5, Vector((1.00, 0.60, 1.40))), (77.3, Vector((0.30, 0.95, 1.65))),
       (78.4, Vector((-0.45, 1.55, 1.80))), (79.0, S0 + Vector((0.40, 0.0, 0.07))), (VO_END, S0)]
def ctrl2(t):
    if t < 74.2: return dict(amp=0.9, rate=4.2, spread=1.0, legs=1.0, grip=0.0, fan=0.9, look=(shake(t), 0.3), pitch=-0.3)
    if t < 78.0: return dict(amp=0.6 if t < 76.0 else 0.25, rate=3.6, spread=1.0, legs=0.0, fan=0.6)
    k = (t - 78.0) / (VO_END - 78.0); return dict(amp=0.5 * k, rate=4.0, spread=1.0, legs=1.0 * k, grip=0.0, fan=0.6 + 0.4 * k, pitch=-0.35 * k)
st2 = anim.fly(hk, fr + 1, NF, [(F(t), tuple(p)) for t, p in END], lambda f: ctrl2((f - 1) / FPS), chars.hawk_pose, heading0=2 * PI, fps=FPS,
               state=dict(phase=ph_, heading=2 * PI))
chars.hawk_expression(hk, 'calm', frame=F(77.0))
# loop seam: the last frame takes the first frame's exact hawk pose
ctrl0 = ctrl(0.0); chars.hawk_pose(hk, NF, tuple(S0), heading=PI, pitch=ctrl0['pitch'], flap=0.0, amp=ctrl0['amp'], spread=1.0, legs=ctrl0['legs'],
                                   grip=0.0, look=(0.0, 0.0), fan=1.0)
chars.hawk_pose(hk, 1, tuple(S0), heading=PI, pitch=ctrl0['pitch'], flap=0.0, amp=ctrl0['amp'], spread=1.0, legs=ctrl0['legs'], grip=0.0, look=(0.0, 0.0), fan=1.0)
chars.hawk_expression(hk, 'calm', frame=NF)
S.make_ants(f1=NF + 2)
print('performances %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- the camera: one continuous glide through 33 beats
def fc_vec(obj, path, f, n=3):
    ad = obj.animation_data; out = []
    for i in range(n):
        fc = ad.action.fcurves.find(path, index=i); out.append(fc.evaluate(f) if fc else getattr(obj, path)[i])
    return Vector(out)
POS = {}; HD = {}
for f in range(1, NF + 1):
    POS[('L', f)] = fc_vec(liz, 'location', f); HD[('L', f)] = fc_vec(liz, 'rotation_euler', f).z
    POS[('H', f)] = fc_vec(hk, 'location', f); HD[('H', f)] = fc_vec(hk, 'rotation_euler', f).z
def smooth(key, f, r):
    if r <= 0: return POS[(key, f)]
    fs = [min(NF, max(1, f + d)) for d in range(-r, r + 1)]; return sum((POS[(key, x)] for x in fs), Vector()) / len(fs)
def smooth_hd(key, f, r=10):
    fs = [min(NF, max(1, f + d)) for d in range(-r, r + 1)]; return math.atan2(sum(math.sin(HD[(key, x)]) for x in fs), sum(math.cos(HD[(key, x)]) for x in fs))
HEADP = {}                                                     # her head (bone) in world space through the blood cutaway: the lens aims AT it
for f in range(F(57.3), F(63.8) + 1):
    sc.frame_set(f); HEADP[f] = (liz.matrix_world @ liz.pose.bones['head'].matrix).translation.copy()
def subj(s, f):
    if s == 'Hd': return sum((HEADP.get(min(max(f + d, F(57.3)), F(63.8)), Vector()) for d in range(-4, 5)), Vector()) / 9
    if s == 'L': return smooth('L', f, 6) + Vector((0, 0, 0.012))
    if s == 'H': return smooth('H', f, 0)
    if s == 'M': return (smooth('L', f, 6) + smooth('H', f, 4)) / 2
    return Vector(s)
# (t0, subject, camera offset, aim offset, lens, push from->to, local (offsets turn with the subject's heading), glide s)
BEATS = [(0.00, (-1.594, 1.582, 1.32), (1.10, -0.50, 0.25), (0, 0, 0.0), 30, (1.00, 0.86), False, 0.0),   # If a hawk decides to hunt a lizard (lands)
         (2.24, 'L', (0.30, -0.45, 0.14), (0, 0, 0.02), 32, (1.00, 0.85), False, 0.7),   # it's about to find out... (she looks up)
         (5.96, 'L', (0.02, -0.42, 0.07), (0, 0, 0.01), 35, (1.00, 0.85), False, 0.5),  # smaller than your hand
         (8.82, 'L', (0.04, -0.10, 0.46), (0, 0, 0.00), 35, (1.00, 0.88), False, 1.1),  # flat, round body (from above)
         (10.56, 'L', (0.30, -0.12, 0.10), (0.05, 0, 0.012), 40, (1.00, 0.55), True, 0.5),   # crown of sharp horns
         (12.56, 'L', (-0.26, -0.22, 0.16), (0, 0, 0.01), 38, (1.00, 0.60), True, 0.5),   # spikes down her back and sides
         (14.76, 'L', (0.30, -0.95, 0.45), (0, 0.10, 0.0), 26, (1.00, 0.90), False, 0.6), # hot sunny days out in the open
         (17.30, 'L', (0.28, -0.16, 0.06), (0.07, 0, 0.0), 32, (1.00, 0.88), True, 0.5),  # licking up harvester ants
         (18.82, 'L', (0.00, -0.15, 0.32), (0, 0, 0.0), 35, (0.90, 1.35), False, 0.5),   # back matches the dirt and pebbles
         (22.64, 'M', (0.20, -2.30, 0.30), (0, 0, 0.0), 24, (1.00, 0.85), False, 0.6),   # a flying hawk watching swoops down
         (25.50, 'L', (0.25, -0.75, 0.30), (0, 0, 0.0), 30, (1.00, 0.90), False, 0.4),   # she darts under a bush
         (27.04, 'L', (0.25, -0.50, 0.12), (0, 0, 0.0), 35, (1.00, 0.85), False, 0.5),   # flattens and freezes
         (29.30, 'L', (0.08, -0.42, 0.14), (0, 0, 0.0), 35, (1.00, 0.88), False, 0.5),   # That's her camouflage (label)
         (30.96, 'M', (0.25, -1.30, 0.45), (0, 0, 0.0), 30, (1.00, 0.90), False, 0.5),   # the hawk lands, looks around
         (32.90, 'H', (0.85, -0.75, 0.35), (-0.30, 0.25, -0.10), 30, (1.00, 0.90), False, 0.5),   # sees nothing but desert sand
         (34.30, 'H', (0.40, -1.70, -0.10), (0, 0, 0.25), 26, (1.00, 1.00), False, 0.5),   # (time passes: tilt up into the sky with the hawk)
         (35.06, (1.00, 0.05, 0.0), (0.20, -1.55, 0.75), (0, 0, 0.0), 26, (1.00, 0.90), False, 0.9),   # but one day, near a water puddle
         (37.04, 'M', (0.30, -2.50, 0.30), (0, 0, 0.0), 24, (1.00, 0.92), False, 0.6),   # the hawk spots her on pale open sand
         (39.84, 'L', (0.00, -0.12, 0.40), (0, 0, 0.0), 35, (0.90, 1.55), False, 0.6),   # colours don't match, nowhere to hide
         (43.08, 'M', (0.10, -1.00, 0.25), (0, 0, 0.0), 30, (1.00, 0.90), False, 0.5),   # it drops down, tries to swallow her
         (45.92, 'L', (-0.42, -0.30, 0.10), (0, 0, 0.03), 34, (1.00, 0.70), False, 0.5),  # gulps air, puffs up (lens on her far side from the hawk: she fills the front, the hawk looms behind)
         (49.76, 'M', (0.15, -1.05, 0.14), (0, 0, 0.02), 30, (1.00, 0.90), False, 0.5),   # horns out, too wide for its throat
         (52.38, 'M', (0.30, -1.60, 0.30), (0, 0, 0.0), 28, (1.00, 0.92), False, 0.5),   # grabs her in its talons
         (55.06, 'L', (0.15, -0.55, 0.00), (0, 0, 0.04), 35, (1.00, 0.88), False, 0.5),  # her strangest power
         (57.70, 'Hd', (0.12, -0.21, 0.03), (0.0, 0, -0.005), 45, (1.00, 0.72), True, 0.3),    # squeezes the veins in her head
         (60.12, 'Hd', (0.12, -0.16, 0.03), (0.0, 0, -0.005), 50, (1.00, 0.85), True, 0.5),   # bursts tiny vessels round her eyes
         (63.62, 'M', (0.80, -0.50, -0.02), (0, 0, 0.06), 32, (1.00, 0.92), True, 0.5),  # a jet of blood out of her eyelids
         (66.28, 'H', (0.55, -0.30, 0.12), (0.10, 0, -0.03), 35, (1.00, 0.88), True, 0.5),    # straight into the hawk's face
         (67.72, 'H', (0.45, 0.45, 0.05), (0.10, 0, -0.05), 35, (1.00, 0.90), True, 0.6),    # a face full of blood
         (69.72, 'M', (0.90, -0.40, 0.05), (0, 0, 0.0), 30, (1.00, 0.92), True, 0.5),   # so nasty... lets go of her
         (73.70, 'L', (0.10, -0.45, 0.16), (0, 0, 0.0), 35, (1.00, 0.90), False, 0.4),   # she drops to the sand
         (75.10, 'L', (0.22, -0.60, 0.20), (0, 0, 0.0), 32, (1.00, 0.92), False, 0.4),   # scurries into the grass
         (76.16, 'L', (0.05, -0.40, 0.18), (0, 0, 0.0), 35, (1.00, 0.90), False, 0.4),   # and freezes again
         (77.34, (-1.594, 1.582, 1.32), (1.10, -0.50, 0.25), (0, 0, 0.0), 30, (1.00, 1.00), False, 1.1)]  # the hawk has learned the hard way that... (loop)
def frame_of(b, f):
    t0, s, off, aim, lens, push, local, _ = BEATS[b]; t1 = BEATS[b + 1][0] if b + 1 < len(BEATS) else VO_END
    u = max(0.0, min(1.0, ((f - 1) / FPS - t0) / max(1e-3, t1 - t0))); k = push[0] + (push[1] - push[0]) * (u * u * (3 - 2 * u))
    c = subj(s, f); o = Vector(off) * k; a = Vector(aim)
    if local:
        key = 'L' if s in ('L', 'Hd') else 'H'; R = Euler((0, 0, smooth_hd(key, f))).to_matrix(); o = R @ o; a = R @ a
    if b == 0 or b == len(BEATS) - 1: c = POS[('H', f)].lerp(BR, 0.5) if s == 'H' else c     # loop beats frame the branch + the hawk
    return c + o, c + a, lens
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.clip_start = 0.01; cam.data.clip_end = 1000
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0                       # portrait: lens maps to the 1920 px height
BT = [b[0] for b in BEATS]
def cam_at(f):
    t = (f - 1) / FPS; b = max(i for i, t0 in enumerate(BT) if t0 <= t + 1e-6); L1, A1, l1 = frame_of(b, f)
    g = BEATS[b][7]
    if b > 0 and g > 0 and t < BT[b] + g:                     # glide in from the previous beat's framing (eased, with a small lift arc)
        L0_, A0_, l0 = frame_of(b - 1, f); u = (t - BT[b]) / g; s_ = u * u * (3 - 2 * u)
        lift = 0.12 * math.sin(PI * s_) * max(0.2, (L1 - L0_).length)
        return L0_.lerp(L1, s_) + Vector((0, 0, lift)), A0_.lerp(A1, s_), l0 + (l1 - l0) * s_
    return L1, A1, l1
GL = []
# g5 r2: clear the hawk's MESH (wings, tail, head), not its centre. Sample every hawk part's bounding box in world space on the frames
# where the hawk is near the lens, then push the lens out until the closest hawk point is CLEAR m away.
HMESH = [o for o in hk.children_recursive if o.type == 'MESH' and not o.hide_render]
CLEAR = 0.70; RAW = {f: cam_at(f) for f in range(1, NF + 1)}; HPTS = {}
for f in range(1, NF + 1, 2):                                # every 2nd frame (the clamp reads the nearest sample)
    if min((RAW[g][0] - POS[('H', g)]).length for g in (f, min(NF, f + 1))) < 1.5:
        sc.frame_set(f); pts = []
        for o in HMESH:
            mw = o.matrix_world; bb = [mw @ Vector(c) for c in o.bound_box]; pts += bb + [sum(bb, Vector()) / 8]
        HPTS[f] = pts; HPTS[min(NF, f + 1)] = pts
print('hawk mesh samples on %d frames %.1f s' % (len(HPTS), time.time() - T0), flush=True)
def clear_hawk(f, loc):
    for _ in range(4):
        if not HPTS.get(f): return loc
        p = min(HPTS[f], key=lambda q: (q - loc).length); d = (loc - p).length
        if d >= (0.30 if 43.0 < (f - 1) / FPS < 57.0 else CLEAR): return loc     # hawk standing, wings folded: the lens may come close to her
        n = (loc - p).normalized() if d > 1e-6 else (loc - POS[('H', f)]).normalized(); loc = p + n * (0.30 if 43.0 < (f - 1) / FPS < 57.0 else CLEAR)
    return loc
PUSHED = {f: clear_hawk(f, RAW[f][0].copy()) for f in range(1, NF + 1)}
# smooth the pushes so the camera eases out of the way (g5 r3: the old window-max popped = 14 'cuts'): window max of the push
# length, then two +-10 frame box passes on the push vectors. No clamp inside the blood cutaway (the lens is at her head).
DEL = {f: (PUSHED[f] - RAW[f][0]) * (0.0 if 57.4 < (f - 1) / FPS < 63.5 else 1.0) for f in PUSHED}
MX_ = {f: max(DEL[min(NF, max(1, f + d))].length for d in range(-8, 9)) for f in DEL}
DEL = {f: (DEL[f].normalized() if DEL[f].length > 1e-6 else Vector()) * MX_[f] if DEL[f].length > 1e-6 else Vector() for f in DEL}
for _ in range(2):
    DEL = {f: sum((DEL[min(NF, max(1, f + d))] for d in range(-10, 11)), Vector()) / 21 for f in DEL}
for f in range(1, NF + 1): PUSHED[f] = RAW[f][0] + DEL[f]
for f in range(1, NF + 1):
    loc, aim, lens = RAW[f]; loc = PUSHED[f].copy()
    if not (57.4 < (f - 1) / FPS < 63.6): aim = aim - Vector((0, 0, (loc - aim).length * (18.0 / lens) * 0.20))   # (cutaway: head centred)   # g5 r3: subject ~40% from the top, clear of the 68% caption
    gz = G(loc.x, max(loc.y, S.FRONT_Y + 0.01))                # in front of the soil cut face too (g5 v004: dipped into it at 48.3 s)
    loc.z = max(loc.z, gz + 0.03, RAW[f][0].z - 0.03)          # never under the ground; the hawk clearance may not push the lens down
    anim.key_cam(cam, f, tuple(loc), tuple(aim), lens)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for fc in cam.data.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# euler flips between frames make the camera spin: unwrap rotation keys
rz = cam.animation_data.action.fcurves.find('rotation_euler', index=2); prev = None
for kp in rz.keyframe_points:
    if prev is not None:
        while kp.co[1] - prev > PI: kp.co[1] -= 2 * PI
        while kp.co[1] - prev < -PI: kp.co[1] += 2 * PI
    prev = kp.co[1]
sc.camera = cam; sc.frame_start, sc.frame_end = 1, NF
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
print('camera %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- beats for check_all, overlays (label anchor), sfx, outlines
from bpy_extras.object_utils import world_to_camera_view as w2c
CB = []
for i, b in enumerate(BEATS):
    t0 = b[0]; t1 = BEATS[i + 1][0] if i + 1 < len(BEATS) else VO_END; f0_, f1_ = F(t0 + b[7]), F(t1) - 1
    actors = {'L': [liz.name], 'Hd': [liz.name], 'H': [hk.name], 'M': [liz.name, hk.name]}.get(b[1] if isinstance(b[1], str) else '', [liz.name] if 35.0 < t0 < 43 else [hk.name] if (t0 < 1 or t0 > 77) else [])
    for a_ in actors: CB.append(dict(actor=a_, action='beat%02d' % (i + 1), f0=f0_, f1=max(f0_, f1_), subject=True, target=None, camera='cam'))
sc['beats'] = json.dumps(CB)
AN = {}
for f in range(F(29.30), F(30.96) + 1):                         # the CAMOUFLAGE label points at her (2D anchor, 1080x1920)
    sc.frame_set(f); p = w2c(sc, cam, liz.matrix_world.translation + Vector((0, 0, 0.01)))
    AN[str(f)] = {'lizard': [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)]}
json.dump(AN, open(os.path.join(OUT, 'anchors.json'), 'w'))
json.dump([dict(t=round(t, 3), type=k) for t, k in sorted(EVENTS)], open(os.path.join(OUT, 'sfx_events.json'), 'w'), indent=0)
json.dump(dict(vo_end=VO_END, fps=FPS, nf=NF, beats=[dict(n=i + 1, t=b[0], frame=F(b[0] + max(b[7], 0.0) + 0.5 * ((BEATS[i + 1][0] if i + 1 < len(BEATS) else VO_END) - b[0] - b[7])))
                                                    for i, b in enumerate(BEATS)]), open(os.path.join(OUT, 'film_meta.json'), 'w'), indent=1)
LZ = set(liz.children_recursive) | {liz}
anim.key_outlines(list(range(1, NF + 1, 6)) + [NF], px=3.6, only={o for o in sc.objects if o not in LZ})
anim.key_outlines(list(range(1, NF + 1, 6)) + [NF], px=2.2, only=LZ)          # her own thinner ink (Gate 3 r1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %.1f s  frames %d' % (time.time() - T0, NF), flush=True)
