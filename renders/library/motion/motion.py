# Motion library for the base rigs (rigs/rodent.py, rigs/canine.py). Works on both families.
#   apply(rig, action, frames, path=None, **params) -> state      keys every frame in `frames` (range or (f0, f1))
#   blend_between(rig, (action_a, kw_a), (action_b, kw_b), f0, f_switch, f1, blend=18)
# Actions: walk, trot, swim (surface=True|False), dig_forward, dig_up, carry_drag, place_and_wedge,
#          climb_down_bank, hop, turn_in_place, idle_breathe, sleep,
#          stand_sentinel, jump_yip (yips=n), bite_grass, nose_tamp, poke_head    (added for prairie dogs, 2026-11-30)
# Rules baked in (from the beaver v3 reviews): feet planted during contact (gait phase = distance travelled), feet follow the
# ground height, capped turn speed, every pose channel low-passed on one continuous clock (no snapping between actions),
# dig_forward keeps the body level with the head DOWN (never nose-up sliding), props are gripped by the jaw bone.
import bpy, math, json
from mathutils import Vector, Matrix, Euler
FPS = 60
SPLASH = []      # (frame, point) where a swimmer entered the water: feed your splash fx from this
ACTIONS = ('walk', 'trot', 'swim', 'dig_forward', 'dig_up', 'carry_drag', 'place_and_wedge', 'climb_down_bank', 'hop', 'turn_in_place', 'idle_breathe', 'sleep',
           'stand_sentinel', 'jump_yip', 'bite_grass', 'nose_tamp', 'poke_head', 'stalk', 'paw_reach')
PHASES = {'walk': {'HL': 0.0, 'FL': 0.25, 'HR': 0.5, 'FR': 0.75}, 'trot': {'HL': 0.0, 'FR': 0.0, 'HR': 0.5, 'FL': 0.5}}
TURN_CAP = {'rodent': 2.6, 'canine': 1.6}            # rad/s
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
    return m

def get_state(rig):
    return json.loads(rig['_state']) if '_state' in rig else None

_REAR = {}
def _rear(rig, M, bp):
    """sitting up on the haunches: offset (heading frame, metres) that puts the lowest body point on the ground
    and keeps the hind paws where they stand, for a body pitch bp (< 0 = nose up)"""
    if rig.name not in _REAR:
        body = [c for c in rig.children if c.type == 'MESH' and c.name.endswith('_body')][0]
        hx_ = json.loads(rig['rigmeta'])['legs']['HL'][0]                  # haunches only: the tail must not prop her up
        _REAR[rig.name] = [Vector(v.co) for v in list(body.data.vertices)[::7] if v.co.x >= hx_ - 0.07]
    s = M['s']; R = Euler((0, bp, 0)).to_matrix(); hl = Vector(M['legs']['HL']) * s
    zmin = min((R @ (v * s)).z for v in _REAR[rig.name])
    return Vector((hl.x - (R @ hl).x, 0.0, -zmin + 0.004))

_IKPREV = {}
def _pose(rig, M, f, pos, head, bp, u, stride, lift, pitch, feet, ground, duty=0.55, phases=None, airborne=0.0):
    rig.location = pos; rig.rotation_euler = (0, bp, head); rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
    for pb in rig.pose.bones:
        d = pitch.get(pb.name, 0.0); pb.rotation_euler = (math.radians(d) * M['pitch'].get(pb.name, 1), 0, 0); pb.keyframe_insert('rotation_euler', frame=f)
    R = Euler((0, bp, head)).to_matrix(); s = M['s']; phases = phases or PHASES['walk']
    for ln, rest in M['legs'].items():
        off = up = 0.0
        if u is not None:
            uu = (u + phases.get(ln, 0.0)) % 1.0; D = duty * stride / s
            if uu < duty: off = D / 2 - (uu / duty) * D
            else: k = (uu - duty) / (1 - duty); off = -D / 2 + sm(k) * D; up = lift / s * math.sin(math.pi * k)   # eased swing: no velocity jump at lift-off/landing
        dx, dy, dz = feet.get(ln, (0, 0, 0))
        loc = Vector((rest[0] + off + dx, rest[1] + dy, rest[2] + up + dz)) * s
        w = Vector(pos) + R @ loc
        if ground is not None and not airborne:
            gz = ground(w.x, w.y); w.z = max(w.z, gz + rest[2] * s * 0.6 + 0.004) if bp else gz + loc.z + 0.004
        t = M['ikobj'][ln]; prv = _IKPREV.get((rig.name, ln))
        if prv is not None and prv[2] == f - 1:
            dv = w - prv[0]; lim = max(0.045, 2.2 * prv[1])
            if dv.length > lim: w = prv[0] + dv.normalized() * lim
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
    M = info(rig); fam = M['family']; s = M['s']; stride_t = M['stride'] * (1.45 if action == 'trot' else 1.0)
    ground = ground or (lambda x, y: 0.0)
    f0, f1 = (frames.start, frames.stop - 1) if isinstance(frames, range) else frames
    st = get_state(rig) or dict(pos=list(rig.location), head=rig.rotation_euler.z, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0])
    pos0 = Vector(st['pos']); hd = st['head']; dist = st['dist']
    pts = [Vector(p) for p in (path or [pos0])]
    if (pts[0] - pos0).length > 0.02: pts = [pos0] + pts           # never teleport: travel from where the rig is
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
        if 'prog' in kw and tot > 1e-4: pos, d = along(max(0.0, min(1.0, kw['prog'][i])))                  # explicit per-frame progress (baked from a choreography)
        elif action in ('walk', 'trot', 'carry_drag', 'swim', 'climb_down_bank', 'stalk') and tot > 1e-4: m = sm(k) if action != 'walk' else k; pos, d = along(m)
        elif action == 'hop' and tot > 1e-4:
            m = sm((k - 0.25) / 0.5); pos, d = along(m); pos = pos.copy(); pos.z += 4 * height * m * (1 - m) * (0.25 < k < 0.75)
        elif action == 'dig_forward' and tot > 1e-4:
            m = k + 0.03 * math.sin(w2 * 2.4 * t) * (k * (1 - k) * 4); pos, d = along(max(0, min(1, m)))   # small forward surges
        else: pos, d = pts[-1].copy(), None
        step_ = (pos - prev).length; dist += step_; prev = pos.copy(); st['phase'] = st.get('phase', dist / stride) + step_ / stride
        # --- heading: path direction / target / explicit, with a capped turn speed ---
        want = hd
        if head is not None: want = head
        elif target is not None: dv = Vector(target) - pos; want = math.atan2(dv.y, dv.x) if dv.xy.length > 0.02 else hd
        elif d is not None and d.xy.length > 1e-4 and tot > 0.08: want = math.atan2(d.y, d.x)
        if action == 'turn_in_place' and angle is not None: want = st['head'] + angle * sm(k)
        cap = TURN_CAP[fam] / FPS; dh = max(-cap, min(cap, angwrap(want - hd) * 0.2)); hd += dh
        if action == 'turn_in_place': dist += abs(dh) * 0.2; st['phase'] = st.get('phase', 0.0) + abs(dh) * 0.2 / stride      # feet step while turning
        # --- ground under front and back feet -> body height + pitch (climb_down_bank, uneven ground) ---
        R0 = Euler((0, 0, hd)).to_matrix(); fx = R0 @ Vector((0.3 * s, 0, 0))
        gs = lambda x, y: sum(ground(x + fx.x * o_, y + fx.y * o_) for o_ in (-0.3, -0.15, 0, 0.15, 0.3)) / 5     # sampled: steps read as slopes
        gf = gs(pos.x + fx.x, pos.y + fx.y); gb = gs(pos.x - fx.x, pos.y - fx.y)
        climbing = action == 'climb_down_bank'
        bp = math.atan2(gb - gf, 0.6 * s) if climbing else 0.0
        base_z = (gf + gb) / 2 + 0.35 * abs(gb - gf) if climbing else ground(pos.x, pos.y)   # straddling an edge: hips stay above the upper ground
        P = Vector((pos.x, pos.y, base_z if action not in ('swim', 'hop') else pos.z))
        pitch, feet, u = {}, {}, st.get('phase', dist / stride); duty, phases, air, lift = 0.55, PHASES['walk'], 0.0, M['lift']
        a = w2 * t
        pitch['tail'] = pitch['tail1'] = -8 + 5 * math.sin(a * 0.35); pitch['chest'] = 2 * math.sin(a * 0.45)     # tails carried a little up: never dragged into the ground
        if action == 'trot': duty, phases, lift = 0.5, PHASES['trot'], M['lift'] * 1.4
        pp = st.get('phases', phases); kb = sm(i / max(blend, 1))
        phases = {ln: pp.get(ln, v) + (((v - pp.get(ln, v)) + 0.5) % 1.0 - 0.5) * kb for ln, v in phases.items()}
        if action == 'stalk':                                   # creeping low through cover: belly near the ground, head level and forward, tail down
            P.z -= 0.2 * s; pitch['chest'] = 4 + 1.5 * math.sin(w2 * u * 2); pitch['neck'] = -16; pitch['head'] = 14 + 2 * math.sin(w2 * u); pitch['tail'] = pitch['tail1'] = 12
            lift = M['lift'] * 0.7
        elif action == 'paw_reach':                             # lie at the hole and fish a front paw down into it, swiping
            u = None; k2 = sm((f - f0) / (kw.get('ramp', 0.35) * FPS)); sw = math.sin(w2 * 1.6 * t)
            P.z -= 0.09 * s * k2; pitch['chest'] = 16 * k2; pitch['neck'] = 34 * k2; pitch['head'] = -6 * k2 + 4 * sw
            dn = kw.get('depth', 0.28) / s
            feet = {'FR': (0.16 * k2 + 0.03 * sw, -0.01, -dn * k2 * (0.8 + 0.2 * sw)), 'FL': (0.05 * k2, 0, 0), 'HL': (0.02, 0, 0), 'HR': (0.02, 0, 0)}
            P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.05 * s * k2
        elif action in ('walk', 'trot', 'carry_drag', 'climb_down_bank'):
            pitch['chest'] += 2 * math.sin(w2 * u * 2); pitch['head'] = 2 * math.sin(w2 * u); pitch['neck'] = 4 * math.sin(w2 * u)
            if action == 'carry_drag': pitch['head'] -= 8; pitch['neck'] = pitch.get('neck', 0) - 6
            if action == 'climb_down_bank': pitch['head'] = 12; pitch['neck'] = 15
        elif action == 'idle_breathe':
            u = None; pitch['chest'] = 3 * math.sin(a * 0.45); pitch['head'] = 4 * math.sin(a * 0.3 + 1); pitch['neck'] = 3 * math.sin(a * 0.3)
        elif action == 'shiver':                                # frightened: hunched, head low, fast small trembles
            u = None; j1, j2 = math.sin(w2 * 11 * t), math.sin(w2 * 13.7 * t + 1.3)
            pitch['head'] = 14 + 5 * j1; pitch['neck'] = 12; pitch['chest'] = 6 + 3 * j2; pitch['tail'] = -14
            P = P + Vector((0.006 * s * j1, 0.006 * s * j2, 0)); P.z -= 0.02 * s
            feet = {'FL': (0.02, 0, 0), 'FR': (0.02, 0, 0)}
        elif action == 'sleep':
            u = None; P.z -= 0.035 * s; pitch['head'] = 25; pitch['neck'] = 30; pitch['chest'] = 2 * math.sin(a * 0.28)
            feet = {'FL': (0.05, 0, 0), 'FR': (0.05, 0, 0), 'HL': (0.04, 0, 0), 'HR': (0.04, 0, 0)}
        elif action == 'dig_forward':
            ph = w2 * 2.4 * t; pitch['head'] = 18 + 6 * math.sin(ph); pitch['neck'] = 20; pitch['chest'] = 6 + 4 * math.sin(ph + 0.6)
            feet = {'FL': (0.09 * math.sin(ph), 0.01, 0.06 * max(0, math.sin(ph))), 'FR': (0.09 * math.sin(ph + math.pi), -0.01, 0.06 * max(0, math.sin(ph + math.pi)))}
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
            P.z -= 0.04 * s * crouch; air = 1.0 if 0.27 < k < 0.73 else 0.0; u = None
            if air: feet = {'FL': (0.06, 0, 0.06), 'FR': (0.06, 0, 0.06), 'HL': (-0.06, 0, 0.05), 'HR': (-0.06, 0, 0.05)}; pitch['chest'] = -6; pitch['head'] = -8
        elif action in ('stand_sentinel', 'jump_yip'):
            u = None; ph = w2 * t; B0 = kw.get('sit_bp', -1.45); bp = B0; e = 0.0
            if action == 'jump_yip':                            # stretch up, paws flung overhead, head thrown back, then settle
                cyc = 0.85; nn = kw.get('yips', 2); kk_ = (f - f0) / FPS / cyc
                e = math.sin(math.pi * min(1.0, kk_ % 1.0)) ** 2 if kk_ < nn else 0.0; bp = B0 - 0.2 * e
            pitch['chest'] = kw.get('chest', -8) - 10 * e + 2 * math.sin(a * 0.45); pitch['head'] = kw.get('headp', 68) - 70 * e + 3 * math.sin(a * 0.3 + 1); pitch['jaw'] = 18 * e
            pitch['tail'] = kw.get('tail', -48); pitch['tail1'] = kw.get('tail1', -22)    # tail laid back along the ground behind her
            R_ = Euler((0, bp, 0)).to_matrix(); off_ = _rear(rig, M, bp); sc_ = M['s']
            for ln in ('HL', 'HR'):                             # hind paws flat on the ground, under the haunches
                r_ = Vector(M['legs'][ln]); want = Vector((r_.x * sc_ + 0.02 * sc_, r_.y * sc_, 0.006)) - off_
                feet[ln] = tuple(R_.inverted() @ want / sc_ - r_)
            for ln, sg in (('FL', 1), ('FR', -1)):              # front paws tucked at the chest (or flung up on a yip)
                r_ = Vector(M['legs'][ln]); tuck = Vector((r_.x - 0.02, r_.y * 0.55, r_.z + 0.045)); fling = Vector((r_.x + 0.17, r_.y * 1.6 + 0.03 * sg, r_.z + 0.07))
                feet[ln] = tuple(tuck.lerp(fling, e) - r_)
            st['rearw'] = 1.0
        elif action == 'bite_grass':                            # head down at the stems, quick nibbles, paws planted
            u = None; ph = w2 * 3.2 * t; nib = max(0.0, math.sin(ph))
            if 'chomps' in kw: nib = 0.25 * nib + max([math.exp(-((t - tc) / 0.07) ** 2) for tc in kw['chomps']] or [0.0])   # big bites exactly on the cue times
            pitch['head'] = 30 + 8 * nib; pitch['neck'] = 22; pitch['chest'] = 10; pitch['jaw'] = 16 * nib
            feet = {'FL': (0.02, 0, 0), 'FR': (0.02, 0, 0)}
        elif action == 'nose_tamp':                             # packing soil with the nose: forward-down butts at `target`
            u = None; ph = w2 * 1.8 * t; push = max(0.0, math.sin(ph)) ** 2
            pitch['head'] = 26 + 16 * push; pitch['neck'] = 24 + 8 * push; pitch['chest'] = 8 + 6 * push
            feet = {'FL': (0.03, 0.01, 0), 'FR': (0.03, -0.01, 0)}
            P = P + Vector((math.cos(hd), math.sin(hd), 0)) * 0.025 * s * push
        elif action == 'poke_head':                             # shove the head forward and down into a hole, then hold and stare
            u = None; k2 = sm((f - f0) / (kw['ramp'] * FPS)) if 'ramp' in kw else sm(k / 0.3); pitch['neck'] = 30 * k2; pitch['head'] = -14 * k2; pitch['chest'] = 10 * k2
            pitch['chest'] += kw.get('chest_add', 0) * k2; pitch['neck'] += kw.get('neck_add', 0) * k2; pitch['head'] += kw.get('head_add', 0) * k2
            P.x += math.cos(hd) * kw.get('lean', 0.0) * s * k2; P.y += math.sin(hd) * kw.get('lean', 0.0) * s * k2
            dip = kw.get('dip', 0.0)                            # shove right down INTO the hole: crouch, chest and neck plunge
            feet = {'FL': (0.06 * k2, 0, 0), 'FR': (0.05 * k2, 0, 0), 'HL': (0.02 * k2, 0, 0), 'HR': (0.02 * k2, 0, 0)}
            if dip:                                             # the whole body sinks into the hole (legs go down with it, hidden in the soil): no folded legs
                bp = bp + kw.get('tilt', 0.0) * k2                     # nose-down tilt: rear stays up like a dog at a hole
                P.z -= dip * s * k2; pitch['chest'] += 8 * k2; pitch['neck'] += 24 * k2; pitch['head'] += 8 * k2
                feet = {ln: (v[0], v[1], v[2] - dip * k2 * (1.0 if ln[0] == 'F' else kw.get('hind', 0.6))) for ln, v in feet.items()}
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
        if u is None and not air: u = st.get('u_frozen')            # standing still: feet stay exactly where they last planted
        elif u is not None: st['u_frozen'] = u
        # --- low-pass every channel (continuous across actions; first `blend` frames ease from the previous action) ---
        al = 0.3 if i >= blend else 0.04 + 0.26 * sm(i / max(blend, 1))
        for kk in set(pitch) | set(last['pitch']): pitch[kk] = last['pitch'].get(kk, 0) + (pitch.get(kk, 0) - last['pitch'].get(kk, 0)) * al
        fv = {}
        for kk in set(feet) | set(last['feet']):
            a0 = Vector(last['feet'].get(kk, (0, 0, 0))); dv = (Vector(feet.get(kk, (0, 0, 0))) - a0) * al
            fv[kk] = a0 + (dv.normalized() * 0.01 if dv.length > 0.01 else dv)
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
        _pose(rig, M, f, Pf, hd, bp, u, stride, lift, pitch, {k_: tuple(v) for k_, v in fv.items()}, ground, duty, phases, air)
        last = dict(pitch=pitch, feet=fv, bp=bp, poff=poff)
        if particles and action in ('dig_forward', 'dig_up'): _particles(particles, f, Pf, hd, t, up=(action == 'dig_up'), s=s)
    st = dict(pos=list(prev), head=hd, dist=dist, pitch=last['pitch'], feet={k: list(v) for k, v in last['feet'].items()}, bp=last['bp'], poff=list(last['poff']), u_frozen=st.get('u_frozen'), phase=st.get('phase'), stride=stride_t, rw=st.get('rw', 0.0), lastz=st.get('lastz'), phases=PHASES['trot'] if action == 'trot' else PHASES['walk'])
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
