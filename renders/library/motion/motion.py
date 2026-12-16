# Motion library for the base rigs (rigs/rodent.py, rigs/canine.py). Works on both families.
#   apply(rig, action, frames, path=None, **params) -> state      keys every frame in `frames` (range or (f0, f1))
#   blend_between(rig, (action_a, kw_a), (action_b, kw_b), f0, f_switch, f1, blend=18)
# Actions: walk, trot, swim (surface=True|False), dig_forward, dig_up, carry_drag, place_and_wedge,
#          climb_down_bank, hop, turn_in_place, idle_breathe, sleep,
#          stand_sentinel, jump_yip (yips=n), bite_grass, nose_tamp, poke_head    (added for prairie dogs, 2026-11-30)
#          rattle (porcupine tail shake + stamps), backward=True on walk/trot (rump leads, gait reversed)   (porcupine, 2026-12-02)
# Rules baked in (from the beaver v3 reviews): feet planted during contact (gait phase = distance travelled), feet follow the
# ground height, capped turn speed, every pose channel low-passed on one continuous clock (no snapping between actions),
# dig_forward keeps the body level with the head DOWN (never nose-up sliding), props are gripped by the jaw bone.
import bpy, math, json
from mathutils import Vector, Matrix, Euler
FPS = 60
SPLASH = []      # (frame, point) where a swimmer entered the water: feed your splash fx from this
ACTIONS = ('walk', 'trot', 'swim', 'dig_forward', 'dig_up', 'carry_drag', 'place_and_wedge', 'climb_down_bank', 'hop', 'turn_in_place', 'idle_breathe', 'sleep',
           'stand_sentinel', 'jump_yip', 'bite_grass', 'nose_tamp', 'poke_head',
           'stalk', 'crouch_lash', 'gallop', 'slide', 'lick', 'lean_in', 'chomp')
PHASES = {'walk': {'HL': 0.0, 'FL': 0.25, 'HR': 0.5, 'FR': 0.75}, 'trot': {'HL': 0.0, 'FR': 0.0, 'HR': 0.5, 'FL': 0.5},
          'gallop': {'HL': 0.0, 'HR': 0.1, 'FL': 0.5, 'FR': 0.6}}       # rotary gallop / bounding: hinds then fronts
TURN_CAP = {'rodent': 2.6, 'canine': 1.6, 'bovid': 2.2, 'feline': 1.8}            # rad/s
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def angwrap(a): return (a + math.pi) % (2 * math.pi) - math.pi

def info(rig):
    m = json.loads(rig['rigmeta'])
    if '_pitch' not in rig:            # sign of local-x rotation that pitches each bone's tail DOWN (calibrated once)
        sg = {}
        for pb in rig.pose.bones:
            bpy.context.view_layer.update(); z0 = (rig.matrix_world @ pb.tail).z; pb.rotation_euler.x = 0.3
            bpy.context.view_layer.update(); z1 = (rig.matrix_world @ pb.tail).z; pb.rotation_euler.x = 0.0
            sg[pb.name] = 1 if z1 < z0 else -1
        bpy.context.view_layer.update(); rig['_pitch'] = json.dumps(sg)
    m['pitch'] = json.loads(rig['_pitch']); m['s'] = rig.scale[0]
    m['ikobj'] = {ln: bpy.data.objects[n] for ln, n in m['ik'].items()}
    if '_ikbend' not in rig:
        # The legacy IK solver starts from the pose rotation. From a dead-straight start it sometimes lands one frame on a bad
        # solution (a paw 12-15 cm off its target, seen as a one-frame pop). A small starting bend toward the leg's own natural
        # bend removes that. Calibrate the bend direction once per leg: raise the target, solve, keep the sign that matches.
        bend = {}
        for pb in rig.pose.bones:
            c = [c for c in pb.constraints if c.type == 'IK']
            if not c or c[0].target is None: continue
            tg = c[0].target; loc0 = tg.location.copy(); ln = [k for k, n in m['ik'].items() if n == tg.name]
            if not ln: continue
            bpy.context.view_layer.update(); tg.location = rig.matrix_world @ Vector(m['legs'][ln[0]]) + Vector((0, 0, 0.06 * m['s']))
            def knee(v):
                pb.rotation_euler = (v, 0, 0); bpy.context.view_layer.update(); return rig.matrix_world @ pb.head
            k0 = knee(0.0); kp = knee(0.15); km = knee(-0.15)
            if m.get('family') == 'bovid':     # a goat's knee (carpus) and stifle point FORWARD; never let the solver fold them backwards
                inv = rig.matrix_world.inverted(); bend[pb.name] = 0.15 if (inv @ kp).x >= (inv @ km).x else -0.15
            else:
                bend[pb.name] = 0.15 if (kp - k0).length <= (km - k0).length else -0.15
            pb.rotation_euler = (0, 0, 0); tg.location = loc0
        if m.get('family') == 'bovid':         # hinge joint limits: the lower leg bends only the natural way
            for bn, bv in bend.items():
                if not bn.startswith('fl'): continue          # front legs (near-straight at rest); hind legs keep their natural rest angle
                pb = rig.pose.bones[bn]; pb.lock_ik_y = pb.lock_ik_z = True; pb.use_ik_limit_x = True
                pb.ik_min_x, pb.ik_max_x = (math.radians(-3), math.radians(150)) if bv > 0 else (-math.radians(150), math.radians(3))
        bpy.context.view_layer.update(); rig['_ikbend'] = json.dumps(bend)
    m['ikbend'] = json.loads(rig['_ikbend'])
    ch = {}                                     # per leg: rest root of the IK chain (shoulder / hip, rig space) and its reach
    for pb in rig.pose.bones:
        c = [c for c in pb.constraints if c.type == 'IK' and c.target is not None]
        if not c: continue
        ln = [k for k, n in m['ik'].items() if n == c[0].target.name]
        if not ln: continue
        b = rig.data.bones[pb.name]; top = b.parent if b.parent is not None else b
        ch[ln[0]] = (list(top.head_local), b.length + (top.length if top is not b else 0.0))
    m['chain'] = ch
    return m

def get_state(rig):
    return json.loads(rig['_state']) if '_state' in rig else None

_REAR = {}
def _rear(rig, M, bp):
    """sitting up on the haunches: offset (heading frame, metres) that puts the lowest body point on the ground
    and keeps the hind paws where they stand, for a body pitch bp (< 0 = nose up)"""
    if rig.name not in _REAR:
        body = [c for c in rig.children if c.type == 'MESH' and c.name.endswith('_body')][0]
        _REAR[rig.name] = [Vector(v.co) for v in list(body.data.vertices)[::7]]
    s = M['s']; R = Euler((0, bp, 0)).to_matrix(); hl = Vector(M['legs']['HL']) * s
    zmin = min((R @ (v * s)).z for v in _REAR[rig.name])
    return Vector((hl.x - (R @ hl).x, 0.0, -zmin + 0.004))

_IKPREV = {}
SNAP_GROUND = False
_SETTLE = {}     # rig name -> last frame of the settle after a jump (paws re-plant in small lifted steps, never snap or slide)
def _pose(rig, M, f, pos, head, bp, u, stride, lift, pitch, feet, ground, duty=0.55, phases=None, airborne=0.0, gbody=None):
    rig.location = pos; rig.rotation_euler = (0, bp, head); rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
    for pb in rig.pose.bones:
        d = pitch.get(pb.name, 0.0) + M.get('pose_add', {}).get(pb.name, 0.0); pb.rotation_euler = (math.radians(d) * M['pitch'].get(pb.name, 1) + M['ikbend'].get(pb.name, 0.0), 0, math.radians(pitch.get('~' + pb.name, 0.0))); pb.keyframe_insert('rotation_euler', frame=f)
    R = Euler((0, bp, head)).to_matrix(); s = M['s']; phases = phases or PHASES['walk']
    for ln, rest in M['legs'].items():
        off = up = 0.0
        if u is not None:
            uu = (u + phases.get(ln, 0.0)) % 1.0; D = duty * stride / s
            if uu < duty: off = D / 2 - (uu / duty) * D
            else:   # swing: the paw's WORLD speed rises from zero at lift-off and falls to zero at landing (raised cosine), so a planted
                    # paw never jumps to body speed in one frame (that read as a pop); it still lands exactly where the stance starts
                k = (uu - duty) / (1 - duty); r_ = (1 - duty) / duty
                off = -D / 2 + D * (k - (1 + r_) * math.sin(2 * math.pi * k) / (2 * math.pi)); up = lift / s * math.sin(math.pi * k)
        dx, dy, dz = feet.get(ln, (0, 0, 0))
        loc = Vector((rest[0] + off + dx, rest[1] + dy, rest[2] + up + dz)) * s
        w = Vector(pos) + R @ loc
        if bp and not airborne:     # body pitch must not drag planted paws: their ground position follows the heading only
            wh = Vector(pos) + Euler((0, 0, head)).to_matrix() @ loc; w = Vector((wh.x, wh.y, w.z))
        if ground is not None and not airborne:
            gz = ground(w.x, w.y)
            if gbody is not None and gz < gbody - 0.5: gz = gbody - 0.03     # a paw over a gap/drop stays at the stance height, never dives
            cl_ = M.get('clear', 0.0)        # per-rig sole clearance (rigmeta 'clear'): the skinned paw pad sits this far below its IK target
            w.z = (gz + rest[2] * s * 0.95 + 0.004 + cl_ + dz * s if SNAP_GROUND else max(w.z, gz + rest[2] * s * 0.95 + 0.004 + cl_)) if bp else gz + loc.z + 0.004 + cl_
        if ln in M['chain'] and not airborne:   # never ask for more leg than there is: at the end of a long stance the paw would
            # be out of reach, the leg locks straight and the paw lags, then snaps forward at lift-off (a pop). Instead the
            # heel lifts (toe-off): the target rises until it is within reach; it moves up, not sideways, so the paw doesn't slide
            r0, reach = M['chain'][ln]; root = Vector(pos) + R @ (Vector(r0) * s); dv = w - root; hz = dv.xy.length; rr = 0.975 * reach * s
            if dv.length > rr and hz < rr: w.z = max(w.z, root.z - math.sqrt(rr * rr - hz * hz))
        t = M['ikobj'][ln]; prv = _IKPREV.get((rig.name, ln))
        if prv is not None and prv[2] == f - 1:
            dv = w - prv[0]; settling = f <= _SETTLE.get(rig.name, -1) and not airborne
            lim = 0.028 if settling else max(0.045, 2.2 * prv[1])
            if dv.length > lim: w = prv[0] + dv.normalized() * lim
            if settling and (w - prv[0]).xy.length > 0.004: w.z += min(0.035, max(0.018, 1.4 * (w - prv[0]).xy.length))   # a little step, not a slide
            if settling and (w - prv[0]).length > 0.042: w = prv[0] + (w - prv[0]).normalized() * 0.042      # the step itself stays gentle
        _IKPREV[(rig.name, ln)] = (w.copy(), (w - prv[0]).length if prv is not None else 0.0, f)
        t.location = w; t.keyframe_insert('location', frame=f)

def carry(rig, prop, f0, f1, along=None):
    """bake a prop gripped in the jaw (butt end at its origin, extending +x; held crosswise like a real beaver, out to one side and a little back) over f0..f1.
    Call AFTER the rig's actions are keyed. Parenting is not animatable, so the grip is baked to world keys per frame."""
    M = info(rig); sc = bpy.context.scene; prop.rotation_mode = 'QUATERNION'
    along = along or ((-0.35, -1.0, -0.08) if M['family'] == 'rodent' else (0.05, -1.0, 0.1))   # canines: level, clear of the front legs
    d = Vector(along).normalized()
    sc.frame_set(f0); jaw0 = rig.matrix_world @ rig.pose.bones['jaw'].matrix
    mouth0 = rig.matrix_world @ (Vector(M['mouth']) + Vector((0.035 / max(M['s'], 1e-6), 0, 0))); rot0 = Vector((1, 0, 0)).rotation_difference(rig.matrix_world.to_3x3() @ d).to_matrix().to_4x4()
    grip = jaw0.inverted() @ (Matrix.Translation(mouth0) @ rot0)                 # prop pose in jaw-bone space
    for f in range(f0, f1 + 1):
        sc.frame_set(f); W = rig.matrix_world @ rig.pose.bones['jaw'].matrix @ grip; l, q, _ = W.decompose()
        prop.location = l; prop.rotation_quaternion = q; prop.keyframe_insert('location', frame=f); prop.keyframe_insert('rotation_quaternion', frame=f)
    return prop

def apply(rig, action, frames, path=None, ground=None, speed=None, head=None, prop=None, target=None, water=0.0, surface=True,
          angle=None, height=0.25, blend=30, particles=None, **kw):
    """key `action` on `rig` over `frames`. path: list of points (locomotion actions); head: fixed heading (rad);
    ground(x, y) -> z (default flat 0); target: point the character works on (faces it). Returns the end state."""
    M = info(rig); fam = M['family']; s = M['s']; stride_t = M['stride'] * {'trot': 1.45, 'gallop': 2.3, 'stalk': 0.7}.get(action, 1.0)
    ground = ground or (lambda x, y: 0.0)
    f0, f1 = (frames.start, frames.stop - 1) if isinstance(frames, range) else frames
    st = get_state(rig) or dict(pos=list(rig.location), head=rig.rotation_euler.z, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0])
    pos0 = Vector(st['pos']); hd = st['head']; dist = st['dist']
    pts = [Vector(p) for p in (path or [pos0])]
    if (pts[0] - pos0).length > 0.02: pts = [pos0] + pts           # never teleport: travel from where the rig is
    if action == 'hop':
        if not kw.get('flow'): _SETTLE[rig.name] = f1 + 24          # a running leap lands into the next stride, no settle steps
        if st.get('lastz') is not None: pos0 = Vector((pos0.x, pos0.y, st['lastz'])); pts[0] = pos0     # take off from where the body really is
    Ls = [(b - a).length for a, b in zip(pts[:-1], pts[1:])]; tot = sum(Ls)
    def along(k):
        d_ = k * tot
        for (a, b), L in zip(zip(pts[:-1], pts[1:]), Ls):
            if d_ <= L or L == Ls[-1]: return a.lerp(b, min(1.0, d_ / max(L, 1e-6))), (b - a)
            d_ -= L
        return pts[-1], Vector((1, 0, 0))
    last = dict(pitch=st['pitch'], feet={k: Vector(v) for k, v in st['feet'].items()}, bp=st['bp'], poff=Vector(st['poff']))
    prev = pos0.copy(); n = f1 - f0 + 1
    for i, f in enumerate(range(f0, f1 + 1)):
        t = (f - 1) / FPS; k = i / max(n - 1, 1); w2 = 2 * math.pi
        stride = st.get('stride', stride_t) + (stride_t - st.get('stride', stride_t)) * sm(i / max(blend, 1))
        # --- body path ---
        FLOW = kw.get('flow', False)          # running chain: constant speed through the segment, running leaps (no stop, no wind-up)
        if action in ('walk', 'trot', 'carry_drag', 'swim', 'climb_down_bank', 'stalk', 'gallop', 'slide') and tot > 1e-4: m = sm(k) if action not in ('walk', 'stalk') and not FLOW else k; pos, d = along(m)
        elif action == 'hop' and tot > 1e-4 and FLOW:
            m = k; pos, d = along(m); pos = pos.copy(); pos.z += 4 * height * m * (1 - m)
        elif action == 'hop' and tot > 1e-4:
            m = sm((k - 0.25) / 0.5); pos, d = along(m); pos = pos.copy(); pos.z += 4 * height * m * (1 - m) * (0.25 < k < 0.75)
        elif action == 'dig_forward' and tot > 1e-4:
            m = k + 0.03 * math.sin(w2 * kw.get('hz', 2.4) * t) * (k * (1 - k) * 4); pos, d = along(max(0, min(1, m)))   # small forward surges
        else: pos, d = pts[-1].copy(), None
        step_ = (pos - prev).length; dist += step_; prev = pos.copy(); st['phase'] = st.get('phase', dist / stride) + (-1 if kw.get('backward') else 1) * step_ / stride   # backward: the gait plays in reverse, planted feet stay put
        # --- heading: path direction / target / explicit, with a capped turn speed ---
        want = hd
        if head is not None: want = head
        elif target is not None: dv = Vector(target) - pos; want = math.atan2(dv.y, dv.x) if dv.xy.length > 0.02 else hd
        elif d is not None and d.xy.length > 1e-4 and tot > 0.08: want = math.atan2(-d.y, -d.x) if kw.get('backward') else math.atan2(d.y, d.x)   # backing up: rump leads
        if action == 'turn_in_place' and angle is not None: want = st['head'] + angle * sm(k)
        cap = TURN_CAP.get(fam, 1.8) * (3.0 if kw.get('flow') else 1.0) / FPS; dh = max(-cap, min(cap, angwrap(want - hd) * (0.35 if kw.get('flow') else 0.2))); hd += dh     # a sprinting animal cuts hard
        if action == 'turn_in_place': dist += abs(dh) * 0.2; st['phase'] = st.get('phase', 0.0) + abs(dh) * 0.2 / stride      # feet step while turning
        # --- ground under front and back feet -> body height + pitch (climb_down_bank, uneven ground) ---
        R0 = Euler((0, 0, hd)).to_matrix(); fx = R0 @ Vector((0.3 * s, 0, 0))
        g_here = ground(pos.x, pos.y)
        gs = lambda x, y: sum((lambda g_: g_ if g_ > g_here - 0.3 else g_here)(ground(x + fx.x * o_, y + fx.y * o_)) for o_ in (-0.3, -0.15, 0, 0.15, 0.3)) / 5     # sampled: steps read as slopes; never sample down a drop
        gf = gs(pos.x + fx.x, pos.y + fx.y); gb = gs(pos.x - fx.x, pos.y - fx.y)
        climbing = action in ('climb_down_bank', 'slide') or (kw.get('follow_slope') and action in ('walk', 'trot'))   # trot up a slanted slab with the body pitched
        bp = math.atan2(gb - gf, 0.6 * s) if climbing else 0.0
        if kw.get('tilt') is not None: bp = kw['tilt']                # posed body pitch (+ = nose down), e.g. leaning down into a burrow mouth
        base_z = (gf + gb) / 2 + 0.12 * abs(gb - gf) if climbing else ground(pos.x, pos.y)   # straddling an edge: hips stay above the upper ground
        base_z -= kw.get('lower', 0.0) * s                     # crouch the body a little (thin lips: legs bent, every hoof reaches the rock)
        P = Vector((pos.x, pos.y, base_z if action not in ('swim', 'hop') else pos.z))
        pitch, feet, u = {}, {}, st.get('phase', dist / stride); duty, phases, air, lift = 0.55, PHASES['walk'], 0.0, M['lift']
        a = w2 * t
        pitch['tail'] = pitch['tail1'] = -8 + 5 * math.sin(a * 0.35); pitch['chest'] = 2 * math.sin(a * 0.45)     # tails carried a little up: never dragged into the ground
        if action == 'trot': duty, phases, lift = 0.5, PHASES['trot'], M['lift'] * 1.4
        if action == 'gallop': duty, phases, lift = 0.38, PHASES['gallop'], M['lift'] * 1.8
        pp = st.get('phases', phases); kb = sm(i / max(blend, 1))
        phases = {ln: pp.get(ln, v) + (((v - pp.get(ln, v)) + 0.5) % 1.0 - 0.5) * kb for ln, v in phases.items()}
        if action in ('walk', 'trot', 'carry_drag', 'climb_down_bank', 'gallop'):
            pitch['chest'] += 2 * math.sin(w2 * u * 2); pitch['head'] = 2 * math.sin(w2 * u); pitch['neck'] = 4 * math.sin(w2 * u)
            if action == 'gallop': pitch['chest'] += 5 * math.sin(w2 * u); pitch['neck'] += 6 * math.sin(w2 * u + 1.0); P.z += 0.03 * s * max(0.0, math.sin(w2 * u))
            if action == 'carry_drag': pitch['head'] -= 8; pitch['neck'] = pitch.get('neck', 0) - 6
            if action == 'climb_down_bank':                     # head down going down a slope, up and forward going up it
                up_ = gf > gb + 0.02 * s; pitch['head'] = -10 if up_ else 12; pitch['neck'] = -8 if up_ else 15
        elif action == 'stalk':                                 # big cat creeping: body low, head low and level, eyes on the target, tail low
            P.z -= 0.09 * s; pitch['neck'] = 16 + 2 * math.sin(w2 * u); pitch['head'] = -14; pitch['chest'] = 3; lift = M['lift'] * 1.1
            pitch['tail1'] = -4; pitch['tail2'] = -12 + 6 * math.sin(a * 0.5); pitch['tail3'] = -10 + 10 * math.sin(a * 0.5 + 1)
        elif action == 'crouch_lash':                           # crouched at an edge, staring, tail tip lashing side to side
            u = None; P.z -= kw.get('crouch', 0.08) * s; pitch['neck'] = 12; pitch['head'] = -10; pitch['chest'] = 4 + 2 * math.sin(a * 0.45)
            pitch['tail1'] = 2; pitch['tail3'] = 16 * math.sin(w2 * 1.4 * t); pitch['tail4'] = -22 * math.sin(w2 * 1.4 * t + 0.6)
        elif action == 'lick':                                  # mother licking the kid's forehead: head down and forward, 3 strokes
            u = None; ph = w2 * 1.7 * t; st_ = max(0.0, math.sin(ph))
            pitch['neck'] = 14 + 6 * st_; pitch['head'] = 16 + 12 * st_; pitch['jaw'] = 8 * st_; pitch['chest'] = 3
        elif action == 'lean_in':                               # the kid leans into it, head up, eyes closing
            u = None; pitch['neck'] = -10; pitch['head'] = -12; pitch['chest'] = -3
        elif action == 'slide':                                 # sliding down a slab: hooves skate with the body, hinds braced back
            u = None; pitch['chest'] = -4; pitch['head'] = 6; pitch['neck'] = 6; feet = {'HL': (-0.05, 0, 0), 'HR': (-0.05, 0, 0), 'FL': (0.03, 0, 0), 'FR': (0.03, 0, 0)}
        elif action == 'idle_breathe':
            u = None; pitch['chest'] = 3 * math.sin(a * 0.45); pitch['head'] = 4 * math.sin(a * 0.3 + 1); pitch['neck'] = 3 * math.sin(a * 0.3)
        elif action == 'shiver':                                # frightened: hunched, head low, fast small trembles
            u = None; j1, j2 = math.sin(w2 * 11 * t), math.sin(w2 * 13.7 * t + 1.3)
            pitch['head'] = 14 + 5 * j1; pitch['neck'] = 12; pitch['chest'] = 6 + 3 * j2; pitch['tail'] = -14
            P = P + Vector((0.006 * s * j1, 0.006 * s * j2, 0)); P.z -= 0.02 * s
            feet = {'FL': (0.02, 0, 0), 'FR': (0.02, 0, 0)}
        elif action == 'sleep':
            u = None; P.z -= kw.get('drop', 0.035) * s; pitch['head'] = 25; pitch['neck'] = 30; pitch['chest'] = 2 * math.sin(a * 0.28)
            feet = {'FL': (0.05, 0, 0), 'FR': (0.05, 0, 0), 'HL': (0.04, 0, 0), 'HR': (0.04, 0, 0)}
        elif action == 'dig_forward':
            ph = w2 * kw.get('hz', 2.4) * t; pitch['head'] = 28 + 8 * math.sin(ph); pitch['neck'] = 26; pitch['chest'] = 6 + 4 * math.sin(ph + 0.6)
            sk_ = kw.get('stroke', 1.0)                                   # stroke size (wombat film: big, readable claw strokes)
            feet = {'FL': (0.09 * sk_ * math.sin(ph), 0.01, 0.06 * sk_ * max(0, math.sin(ph))), 'FR': (0.09 * sk_ * math.sin(ph + math.pi), -0.01, 0.06 * sk_ * max(0, math.sin(ph + math.pi)))}
            if kw.get('rake'):                                        # wombat dig ref: slow lifted reach forward, then a fast rake down and back
                def _rk(p_):                                          # along the ground (3-4 frames), elbows out; paws alternate
                    u_ = (p_ / (2 * math.pi)) % 1.0
                    if u_ < 0.62: k_ = sm(u_ / 0.62); return -1 + 2 * k_, math.sin(math.pi * k_)
                    k_ = (u_ - 0.62) / 0.38; return 1 - 2 * k_, 0.0
                (xl, zl), (xr, zr) = _rk(ph), _rk(ph + math.pi)
                feet = {'FL': (0.1 * sk_ * xl, 0.025, 0.07 * sk_ * zl), 'FR': (0.1 * sk_ * xr, -0.025, 0.07 * sk_ * zr)}
                pitch['~chest'] = 6 * (zl - zr); pitch['head'] = 30 + 4 * math.sin(2 * ph)
            pitch['tail'] = 8 * math.sin(ph * 0.5)
        elif action == 'dig_up':
            ph = w2 * 2.6 * t; bp = -0.75; P.z += 0.12 * s; pitch['chest'] = -4 + 3 * math.sin(ph + 0.6); pitch['head'] = -22 + 7 * math.sin(ph); pitch['neck'] = -10
            feet = {'FL': (0.06, 0.03, 0.15 + 0.07 * math.sin(ph)), 'FR': (0.06, -0.03, 0.15 + 0.07 * math.sin(ph + math.pi)), 'HL': (0.03, 0, 0), 'HR': (0.03, 0, 0)}
            pitch['tail'] = 18; u = None
        elif action == 'place_and_wedge':
            ph = w2 * 1.6 * t; push = max(0, math.sin(ph)); u = None
            pitch['chest'] = 8 * push; pitch['head'] = 14 * push; pitch['neck'] = 12 * push
            feet = {'FL': (0.03 + 0.06 * push, 0, 0.04), 'FR': (0.03 + 0.06 * max(0, math.sin(ph + 0.4)), 0, 0.04)}
            P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.02 * push
        elif action == 'hop':
            crouch = sm(k / 0.25) * (1 - sm((k - 0.2) / 0.08)) + sm((k - 0.75) / 0.08) * (1 - sm((k - 0.9) / 0.1))
            if kw.get('flow'): crouch = 0.0; air = 1.0 if 0.04 < k < 0.96 else 0.0
            else: air = 1.0 if 0.27 < k < 0.73 else 0.0
            P.z -= 0.04 * s * crouch; u = None
            if kw.get('flow') and air: k_ = 0.27 + 0.46 * (k - 0.04) / 0.92
            else: k_ = k
            if air:     # take-off: hinds push back, fronts fold; mid-air: all four tucked; landing: fronts reach forward
                if k_ < 0.4: feet = {'FL': (0.03, 0, 0.13), 'FR': (0.03, 0, 0.13), 'HL': (-0.12, 0, 0.03), 'HR': (-0.12, 0, 0.03)}; pitch['chest'] = -5
                elif k_ < 0.62: feet = {'FL': (0.0, 0, 0.17), 'FR': (0.0, 0, 0.17), 'HL': (-0.02, 0, 0.13), 'HR': (-0.02, 0, 0.13)}; pitch['chest'] = -3
                else: feet = {'FL': (0.09, 0, 0.04), 'FR': (0.09, 0, 0.04), 'HL': (0.0, 0, 0.09), 'HR': (0.0, 0, 0.09)}; pitch['chest'] = 4
                pitch['head'] = -8
        elif action in ('stand_sentinel', 'jump_yip'):
            u = None; ph = w2 * t; bp = -kw.get('rear', 1.2); e = 0.0          # rear: body pitch up (rad); prairie dog 1.2, rabbit ~0.75
            if action == 'jump_yip':                            # stretch up, paws flung overhead, head thrown back, then settle
                cyc = 0.85; nn = kw.get('yips', 2); kk_ = (f - f0) / FPS / cyc
                e = math.sin(math.pi * min(1.0, kk_ % 1.0)) ** 2 if kk_ < nn else 0.0; bp = -kw.get('rear', 1.2) - 0.32 * e
            pitch['chest'] = 14 - 10 * e + 2 * math.sin(a * 0.45); pitch['head'] = 42 - 70 * e + 3 * math.sin(a * 0.3 + 1); pitch['jaw'] = 18 * e
            pitch['tail'] = pitch['tail1'] = 10
            R_ = Euler((0, bp, 0)).to_matrix(); off_ = _rear(rig, M, bp); sc_ = M['s']
            for ln in ('HL', 'HR'):                             # hind paws flat on the ground, under the haunches
                r_ = Vector(M['legs'][ln]); want = Vector((r_.x * sc_ + 0.02 * sc_, r_.y * sc_, 0.006)) - off_
                feet[ln] = tuple(R_.inverted() @ want / sc_ - r_)
            for ln, sg in (('FL', 1), ('FR', -1)):              # front paws tucked at the chest (or flung up on a yip)
                r_ = Vector(M['legs'][ln]); tuck = Vector((r_.x - 0.02, r_.y * 0.55, r_.z + 0.045)); fling = Vector((r_.x + 0.17, r_.y * 1.6 + 0.03 * sg, r_.z + 0.07))
                feet[ln] = tuple(tuck.lerp(fling, e) - r_)
            st['rearw'] = 1.0
        elif action == 'bite_grass':                            # head down at the stems, quick nibbles, paws planted
            u = None; ph = w2 * kw.get('hz', 3.2) * t; nib = max(0.0, math.sin(ph))
            pitch['head'] = 30 + 8 * nib; pitch['neck'] = 22; pitch['chest'] = 10; pitch['jaw'] = 16 * nib
            feet = {'FL': (0.02, 0, 0), 'FR': (0.02, 0, 0)}
        elif action == 'nose_tamp':                             # packing soil with the nose: forward-down butts at `target`
            u = None; ph = w2 * 1.8 * t; push = max(0.0, math.sin(ph)) ** 2
            pitch['head'] = 26 + 16 * push; pitch['neck'] = 24 + 8 * push; pitch['chest'] = 8 + 6 * push
            feet = {'FL': (0.03, 0.01, 0), 'FR': (0.03, -0.01, 0)}
            P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.025 * s * push
        elif action == 'poke_head':                             # shove the head forward and down into a hole, then hold and stare
            u = None; k2 = sm(k / 0.3); pitch['neck'] = 30 * k2; pitch['head'] = -14 * k2; pitch['chest'] = 10 * k2
            feet = {'FL': (0.06 * k2, 0, 0), 'FR': (0.05 * k2, 0, 0), 'HL': (0.02 * k2, 0, 0), 'HR': (0.02 * k2, 0, 0)}
            P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.06 * s * k2
        elif action == 'swim' and ground(pos.x, pos.y) > water - 0.2:      # still on the bank/ledge: walk to the water first, never sink into the ground
            P.z = ground(pos.x, pos.y); st['dry'] = True
        elif action == 'swim':
            ph = w2 * 1.7 * t; u = None; air = 1.0
            P.z = water - M['swim_depth'] * (0.75 if surface else 1.6)
            if st.pop('dry', False): st['dive'] = (f, st.get('lastz', P.z), P.z)          # first frame over the water: dive in
            if 'dive' in st:
                fd, z0_, z1_ = st['dive']; kd = (f - fd) / (0.38 * FPS)
                if kd >= 1.0: st.pop('dive')
                else:
                    P.z = z0_ + (z1_ - z0_) * kd * kd + 0.06 * s * 4 * kd * (1 - kd); bp = 0.55 * math.sin(math.pi * kd); st['lastz'] = P.z
                    if abs(kd - 0.85) < 0.5 / (0.38 * FPS): SPLASH.append((f, Vector((pos.x, pos.y, water))))
            feet = {'HL': (-0.12 + 0.06 * math.sin(ph), 0.02, 0.07 + 0.03 * math.cos(ph)), 'HR': (-0.12 + 0.06 * math.sin(ph + math.pi), -0.02, 0.07 + 0.03 * math.cos(ph + math.pi)),
                    'FL': (-0.06 + 0.03 * math.sin(ph + 1), 0, 0.06), 'FR': (-0.06 + 0.03 * math.sin(ph + 1 + math.pi), 0, 0.06)}
            pitch['tail'] = 14 * math.sin(ph); pitch['tail1'] = 10 * math.sin(ph); pitch['chest'] = 3 * math.sin(ph + 1); P.z += 0.012 * math.sin(ph)
            if not surface: pitch['head'] = -6
        elif action == 'turn_in_place':
            pitch['head'] = 3 * math.sin(w2 * u)
        elif action == 'rattle':                                # porcupine warning: rump to the threat, tail quills shaken fast, a hind-foot stamp
            u = None; ph = w2 * 7.0 * t; pitch['tail'] = -22 + 20 * math.sin(ph); pitch['tail2'] = 20 * math.sin(ph + 0.8)   # tail held up, shaken
            pitch['chest'] = 2 * math.sin(ph * 0.5); P.z += 0.004 * s * math.sin(ph)
            sp = (t * 1.6) % 1.0; up_ = max(0.0, math.sin(math.pi * min(1.0, sp / 0.35)))   # a stamp every ~0.6 s, alternating hind feet
            feet = {('HL' if int(t * 1.6) % 2 else 'HR'): (0.0, 0.0, 0.05 * s * up_)}
        elif action == 'brace':                                 # wombat plugging a tunnel: rump back, head low, legs planted wide
            u = None; pitch['head'] = 20 + 2 * math.sin(a * 0.5); pitch['neck'] = 10; pitch['chest'] = -5; P.z -= 0.025 * s
            feet = {'FL': (0.03, 0.01, 0), 'FR': (0.03, -0.01, 0), 'HL': (-0.02, 0.01, 0), 'HR': (-0.02, -0.01, 0)}
        elif action == 'twerk':                                 # wombat film gag (visual only): rump wiggles side to side, feet planted
            u = None; ph = w2 * kw.get('hz', 2.6) * t; e = math.sin(ph)
            pitch['~hips'] = 22 * e; pitch['~chest'] = -10 * e; pitch['head'] = -4; pitch['chest'] = 6; pitch['tail'] = 25 * e
            P = P + Euler((0, 0, hd)).to_matrix() @ Vector((0, 0.032 * s * e, 0.008 * s * abs(e)))
        elif action == 'shove_up':                              # wombat crush: legs straighten, the whole body slams UP (feet stay planted)
            u = None; k2 = sm(k / max(0.05, kw.get('snap', 0.12))); P.z += kw.get('rise', 0.07) * s * k2
            pitch['head'] = 14 * k2; pitch['chest'] = -3 * k2
        elif action == 'bite':                                  # canine lunge-and-snap at `target`, repeated
            u = None; ph = w2 * kw.get('hz', 1.3) * t; lunge = max(0.0, math.sin(ph)) ** 2; opn = max(0.0, math.sin(ph - 0.9))
            pitch['neck'] = 10 + 14 * lunge; pitch['head'] = 8 * lunge; pitch['jaw'] = kw.get('jaw', 30) * opn * (1 - lunge) + 4; pitch['chest'] = 4 * lunge
            P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.07 * s * lunge
            feet = {'FL': (0.03 * lunge, 0, 0), 'FR': (0.03 * lunge, 0, 0)}
        elif action == 'chomp':                                 # a real bite (wombat film v3): wind up with the mouth opening, lunge with it
            u = None; cyc = (t * kw.get('hz', 0.9)) % 1.0       # wide, SNAP shut on contact, hold and tug, let go. skid=True: the teeth slide
            pk = kw.get('peak', {'chest': 10, 'neck': 30, 'head': 10})   # off (head jerks sideways/up, jaws clack on nothing)
            if cyc < 0.3: k_ = sm(cyc / 0.3); lunge = -0.25 * k_; opn = k_
            elif cyc < 0.48: k_ = sm((cyc - 0.3) / 0.18); lunge = -0.25 + 1.25 * k_; opn = 1.0
            elif cyc < 0.54: lunge = 1.0; opn = 1.0 - (cyc - 0.48) / 0.06
            elif cyc < 0.8: lunge = 1.0; opn = 0.0
            else: k_ = sm((cyc - 0.8) / 0.2); lunge = 1.0 - k_; opn = 0.0
            dip = max(0.0, lunge)
            for n_, v_ in pk.items(): pitch[n_] = v_ * dip + (10 if n_ == 'neck' else 0) * (1 - dip)
            pitch['jaw'] = kw.get('jaw', 48) * opn + 2
            tug = 0.0
            if 0.54 <= cyc < 0.8:
                ph2 = (cyc - 0.54) / 0.26
                if kw.get('skid'): tug = sm(ph2 / 0.5); pitch['~head'] = 28 * tug; pitch['head'] = pitch.get('head', 0) - 18 * tug; pitch['jaw'] = 18 * max(0.0, math.sin(ph2 * 3 * math.pi)) + 2
                else: pitch['~head'] = 9 * math.sin(ph2 * 4 * math.pi); pitch['~neck'] = 5 * math.sin(ph2 * 4 * math.pi + 1)
            P = P + Vector((math.cos(hd), math.sin(hd), 0)) * kw.get('reach', 0.1) * lunge
            feet = {'FL': (0.05 * dip, 0, 0), 'FR': (0.05 * dip, 0, 0)}
        elif action == 'wrench':                                # head stuck: the canine pulls back hard, shaking, then frees itself
            u = None; ph = w2 * 4.5 * t; j = math.sin(ph)
            pitch['neck'] = 18 + 6 * j; pitch['head'] = 6 * j; pitch['~neck'] = 10 * math.sin(ph * 0.5); pitch['chest'] = -4
            P = P - Vector((math.cos(hd), math.sin(hd), 0)) * 0.05 * s * (0.6 + 0.4 * j); P.z -= 0.03 * s
            feet = {'FL': (0.08, 0, 0), 'FR': (0.08, 0, 0), 'HL': (-0.04, 0, 0), 'HR': (-0.04, 0, 0)}
        elif action == 'lie_down':                              # canine lying down to wait: body sinks, front legs forward, head up
            u = None; k2 = sm(k / 0.25); P.z -= kw.get('drop', 0.22) * s * k2; pitch['neck'] = -6 * k2; pitch['head'] = 4 + 3 * math.sin(a * 0.3)
            pitch['chest'] = 2 * math.sin(a * 0.4)
            feet = {'FL': (0.14 * k2, 0, 0), 'FR': (0.14 * k2, 0, 0), 'HL': (0.06 * k2, 0.03, 0), 'HR': (0.06 * k2, -0.03, 0)}
        for b_, v_ in (kw.get('pitch_add') or {}).items(): pitch[b_] = pitch.get(b_, 0.0) + v_   # per-call posing offsets (deg)
        if kw.get('lower'): P = P - Vector((0, 0, kw['lower'] * s))                 # crouch: body lowered, IK feet stay planted
        # narrow stance (thin ledges): hooves pulled sideways under the body; eased in slowly so a planted hoof never slides
        tgt_ = kw.get('stance') or (0.0, 0.0); cur_ = st.get('stance_cur', [0.0, 0.0])
        cur_ = [c0 + max(-0.004, min(0.004, t0 - c0)) for c0, t0 in zip(cur_, tgt_)]; st['stance_cur'] = cur_
        for ln, (ax_, ay_, az_) in (kw.get('feet_add') or {}).items():      # posing extras (storyboard: a lifted hoof)
            f_ = feet.get(ln, (0.0, 0.0, 0.0)); feet[ln] = (f_[0] + ax_, f_[1] + ay_, f_[2] + az_)
        if any(cur_):
            for ln in M['legs']:
                f_ = feet.get(ln, (0.0, 0.0, 0.0)); feet[ln] = (f_[0], f_[1] + (cur_[0] if ln[1] == 'L' else cur_[1]) / s, f_[2])
        if u is None and not air: u = st.get('u_frozen')            # standing still: feet stay exactly where they last planted
        elif u is not None: st['u_frozen'] = u
        # --- low-pass every channel (continuous across actions; first `blend` frames ease from the previous action) ---
        al = kw.get('snap_al', 0.3) if i >= blend else 0.04 + 0.26 * sm(i / max(blend, 1))
        for kk in set(pitch) | set(last['pitch']): pitch[kk] = last['pitch'].get(kk, 0) + (pitch.get(kk, 0) - last['pitch'].get(kk, 0)) * al
        fv = {}
        for kk in set(feet) | set(last['feet']):
            a0 = Vector(last['feet'].get(kk, (0, 0, 0))); dv = (Vector(feet.get(kk, (0, 0, 0))) - a0) * al
            cap_ = 0.03 if action == 'hop' else kw.get('footcap', 0.01)   # a jump tucks the legs quickly; a digging rake is fast (footcap)
            fv[kk] = a0 + (dv.normalized() * cap_ if dv.length > cap_ else dv)
        bp = last['bp'] + (bp - last['bp']) * (0.35 if 'dive' in st else min(al, 0.1))
        rw_t = 1.0 if action in ('stand_sentinel', 'jump_yip') else 0.0; rw = st.get('rw', 0.0); rw += (rw_t - rw) * min(al, 0.1); st['rw'] = rw
        poff = last['poff'].lerp(P - Vector((pos.x, pos.y, P.z if action in ('swim', 'hop') else base_z)), al)
        Pf = Vector((pos.x, pos.y, base_z if action not in ('swim', 'hop') else pos.z)) + poff
        if action == 'swim': Pf.z = P.z
        if action == 'hop': Pf.z = P.z
        if rw > 1e-3:                                           # sitting up: haunches on the ground, hind paws stay put
            Pf = Pf + Euler((0, 0, hd)).to_matrix() @ (_rear(rig, M, bp) * rw)
        if action != 'hop' and rw < 1e-3 and 'lastz' in st and 'dive' not in st:
            dz_ = (Pf.z - st['lastz']) * (0.18 if action == 'swim' else 0.35); Pf.z = st['lastz'] + max(-0.02, min(0.02, dz_))   # body height never jumps (entering water, edges)
        st['lastz'] = Pf.z
        global SNAP_GROUND; SNAP_GROUND = action == 'slide'      # sliding/braking: every hoof stays ON the slab (pitched body must not lift them)
        if M.get('tail') == 'long':                             # big cats (aadi r5: the leopard's tail was dead still): a slow travelling S-sway + soft curl, always alive
            amp = {'gallop': 10, 'trot': 8, 'stalk': 5, 'crouch_lash': 3}.get(action, 7)
            for k_, bn in enumerate(('tail1', 'tail2', 'tail3', 'tail4')):
                pitch['~' + bn] = pitch.get('~' + bn, 0.0) + amp * (0.5 + 0.35 * k_) * math.sin(w2 * t * 0.55 - k_ * 0.8)
                if bn in ('tail3', 'tail4'): pitch[bn] = pitch.get(bn, 0.0) + 4 * (k_ - 1) * math.sin(w2 * t * 0.4 - k_ * 0.6)
            if action in ('stalk', 'gallop', 'trot'): pitch['tail2'] = pitch.get('tail2', 0.0) - 10; pitch['tail3'] = pitch.get('tail3', 0.0) - 8   # r7: carried clear of the ground and hind legs
        _pose(rig, M, f, Pf, hd, bp, u, stride, lift, pitch, {k_: tuple(v) for k_, v in fv.items()}, ground, duty, phases, air, gbody=g_here)
        last = dict(pitch=pitch, feet=fv, bp=bp, poff=poff)
        if particles and action in ('dig_forward', 'dig_up'): _particles(particles, f, Pf, hd, t, up=(action == 'dig_up'), s=s)
    st = dict(stance_cur=st.get('stance_cur', [0.0, 0.0]), pos=list(prev), head=hd, dist=dist, pitch=last['pitch'], feet={k: list(v) for k, v in last['feet'].items()}, bp=last['bp'], poff=list(last['poff']), u_frozen=st.get('u_frozen'), phase=st.get('phase'), stride=stride_t, rw=st.get('rw', 0.0), lastz=st.get('lastz'), phases=PHASES.get(action, PHASES['walk']))
    rig['_state'] = json.dumps(st)
    return st

def _particles(pool, f, P, hd, t, up=False, s=1.0):
    """dirt clods flung back from the paws (dig_forward) or crumbs falling from overhead (dig_up)"""
    R = Euler((0, 0, hd)).to_matrix()
    for i, p in enumerate(pool):
        ph = (t * 2.6 + i / len(pool)) % 1.0
        if up: loc = P + R @ Vector((0.3 * s + 0.05 * math.sin(i * 2.1), 0.05 * math.cos(i * 1.7), 0.45 * s - 0.4 * ph * ph))
        else: loc = P + R @ Vector((0.28 * s - 0.6 * ph, 0.06 * math.sin(i * 2.3), 0.06 + 0.3 * math.sin(math.pi * ph)))
        p.location = loc; p.rotation_euler = (t * 7 + i, t * 5, i); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)

def wedge(rig, prop, target, fs, fe):
    """hand a gripped prop to the world at its current pose, swing it upright and push its butt into the ground at target"""
    bpy.context.scene.frame_set(fs); Mw = prop.matrix_world.copy()
    l0, q0, _ = Mw.decompose(); q1 = Euler((0, -math.pi / 2, 0.3)).to_quaternion()
    prop.rotation_mode = 'QUATERNION'; T = Vector(target)
    for f in range(fs, fe + 1):
        k = sm((f - fs) / max(1, min(fe - fs, int(0.8 * FPS)))); sink = 0.05 * sm((f - fs - 0.8 * FPS) / (0.3 * FPS))
        prop.location = l0.lerp(T, k) + Vector((0, 0, 0.1 * math.sin(math.pi * k) - sink)); prop.rotation_quaternion = q0.slerp(q1, k)
        prop.keyframe_insert('location', frame=f); prop.keyframe_insert('rotation_quaternion', frame=f)

def blend_between(rig, a, b, f0, f_switch, f1, blend=18):
    """run action a until f_switch, then action b, easing every pose channel over `blend` frames"""
    (act_a, kw_a), (act_b, kw_b) = a, b
    apply(rig, act_a, (f0, f_switch - 1), **kw_a); return apply(rig, act_b, (f_switch, f1), blend=blend, **kw_b)

def set_rest(rig, pos, head=0.0):
    """place a rig (and its IK feet) before the first action"""
    rig.location = pos; rig.rotation_euler = (0, 0, head); rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
    M = info(rig); R = Euler((0, 0, head)).to_matrix()
    for ln, rest in M['legs'].items(): M['ikobj'][ln].location = Vector(pos) + R @ (Vector(rest) * M['s'])
