"""Procedural motion on the approved rigs (the prairie-dog rig only ships 3 static poses, so every move is keyed
here; the snake travels by real lateral undulation: every body point follows the same S-track on the ground).
All functions are pure per-frame setters: call them for the frame being rendered."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
import squirrel, snake

def _sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ---------------- squirrel ----------------
LIMBS = ['DEF-thigh.L', 'DEF-thigh.R', 'DEF-front_thigh.L', 'DEF-front_thigh.R', 'DEF-shin.L', 'DEF-shin.R',
         'DEF-front_shin.L', 'DEF-front_shin.R', 'DEF-foot.L', 'DEF-foot.R', 'DEF-front_foot.L', 'DEF-front_foot.R']
SPINE = ['DEF-spine.005', 'DEF-spine.006', 'DEF-spine.007', 'DEF-spine.008', 'DEF-spine.009', 'DEF-spine.010', 'DEF-spine.011']

def sq_setup(sq):
    """read the three static poses into dicts, then drive the bones directly (no action)"""
    arm = sq['arm']; ad = arm.animation_data; poses = {}
    for nm, act in (('base', 'base'), ('alert', 'alert'), ('screech', 'Angry screech')):
        ad.action = squirrel._act(act); bpy.context.scene.frame_set(1)
        poses[nm] = {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in arm.pose.bones}
    ad.action = None
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    # swing signs: + angle on 'back' swings the limb tip backward (+Y, the rig faces -Y); 'down' bends the spine nose-down
    bpy.context.scene.frame_set(1); sgn = {}
    for b in LIMBS + SPINE + ['jaw']:
        if b not in arm.pose.bones: continue
        bb = arm.data.bones[b]; ax = bb.matrix_local.col[0].xyz; v = bb.matrix_local.col[1].xyz
        d = ax.cross(v)
        sgn[b] = (1 if d.y > 0 else -1) if b in LIMBS else (1 if d.z < 0 else -1)
    # side-turn axis for the head/neck: local z
    sq['poses'] = poses; sq['sgn'] = sgn
    return sq

def sq_pose(sq, base='base', blend=None, rot=None):
    """base pose (optionally blended toward another pose by (name, w)), then local rotations rot = {bone: (x, y, z)}"""
    arm = sq['arm']; P = sq['poses'][base]; Q = sq['poses'][blend[0]] if blend else None; w = blend[1] if blend else 0
    rot = rot or {}
    for pb in arm.pose.bones:
        l, q, s = P[pb.name]
        if Q:
            l2, q2, s2 = Q[pb.name]; l = l.lerp(l2, w); q = q.slerp(q2, w); s = s.lerp(s2, w)
        r = rot.get(pb.name)
        if r: q = q @ Quaternion((1, 0, 0), r[0]) @ Quaternion((0, 1, 0), r[1]) @ Quaternion((0, 0, 1), r[2])
        pb.location = l; pb.rotation_quaternion = q; pb.scale = s

def sq_place(sq, pos, heading, scale, pitch=0.0, roll=0.0):
    """heading: direction the squirrel faces, radians from +X (world). The rig faces -Y at rest."""
    a = sq['arm']; a.rotation_mode = 'XYZ'
    a.rotation_euler = (pitch, roll, heading + math.pi / 2)
    a.scale = (scale,) * 3; a.location = pos

def _add(rot, b, x=0.0, y=0.0, z=0.0):
    o = rot.get(b, (0, 0, 0)); rot[b] = (o[0] + x, o[1] + y, o[2] + z)

def gait(sq, rot, t, freq, amp, bound=False, lift=0.5):
    """limb swings (walk = lateral sequence, run = half-bound)"""
    S = sq['sgn']
    ph = {'L_h': 0.0, 'R_h': 0.5, 'L_f': 0.25, 'R_f': 0.75} if not bound else {'L_h': 0.0, 'R_h': 0.08, 'L_f': 0.5, 'R_f': 0.58}
    for side in 'LR':
        for kind, th, sh, ft in (('h', 'DEF-thigh.', 'DEF-shin.', 'DEF-foot.'), ('f', 'DEF-front_thigh.', 'DEF-front_shin.', 'DEF-front_foot.')):
            p = 2 * math.pi * (freq * t + ph[side + '_' + kind])
            sw = amp * math.sin(p)
            fl = lift * max(0.0, math.cos(p)) ** 1.5    # knee flex while the foot swings forward
            _add(rot, th + side, x=S[th + side] * sw)
            _add(rot, sh + side, x=S[sh + side] * (-fl if kind == 'h' else fl) * 0.9)
            _add(rot, ft + side, x=S[ft + side] * (fl * 0.6 if kind == 'h' else -fl * 0.5))

def spine_bend(sq, rot, down=0.0, turn=0.0, roll=0.0, neck_only=False):
    S = sq['sgn']; bones = SPINE[-3:] if neck_only else SPINE
    for i, b in enumerate(bones):
        w = (i + 1) / len(bones)
        _add(rot, b, x=S[b] * down / len(bones) * 1.6 * w, z=turn / len(bones) * 1.5 * w, y=roll / len(bones))

def act(sq, kind, t, base_z=0.0, **kw):
    """one call per frame: returns (rot dict, base pose, blend, z_offset, pitch) for a named action at time t (s)"""
    rot = {}; base = 'base'; blend = None; dz = 0.0; pitch = 0.0; roll = 0.0; S = sq['sgn']
    tail = dict(curl_up=0.1, wave=0.0, droop=0.0, flare=1.0)
    if kind == 'stand':
        spine_bend(sq, rot, down=0.05 * math.sin(t * 1.7), turn=kw.get('look', 0.0) + 0.08 * math.sin(t * 0.9), neck_only=True)
        tail.update(curl_up=0.12 + 0.03 * math.sin(t * 2))
    elif kind == 'alert':        # upright sentinel pose
        base = 'alert'; spine_bend(sq, rot, turn=kw.get('look', 0.0) + 0.12 * math.sin(t * 1.3), neck_only=True)
        tail.update(curl_up=0.35, flare=1.1)
    elif kind in ('walk', 'run'):
        f, a = (2.6, 0.42) if kind == 'walk' else (5.2, 0.62)
        gait(sq, rot, t, f, a, bound=(kind == 'run'))
        dz = (0.004 if kind == 'walk' else 0.012) * abs(math.sin(2 * math.pi * f * t))
        spine_bend(sq, rot, down=(0.06 if kind == 'walk' else 0.12) * math.sin(4 * math.pi * f * t), neck_only=False)
        tail.update(curl_up=0.18 if kind == 'run' else 0.12, wave=0.15 * math.sin(2 * math.pi * f * t))
    elif kind == 'dig':          # v4e: real ground-squirrel digging: front paws scrape in turn under the chest, every
        f = 5.5; pitch = 0.1     # ~0.55 s the hind feet kick the loose dirt back out behind; body stays ON the floor
        for side, ph in (('L', 0.0), ('R', 0.5)):
            p = 2 * math.pi * (f * t + ph)
            _add(rot, 'DEF-front_thigh.' + side, x=S['DEF-front_thigh.' + side] * (0.5 * math.sin(p) + 0.2))
            _add(rot, 'DEF-front_shin.' + side, x=S['DEF-front_shin.' + side] * 0.5 * max(0, math.cos(p)))
            kk = max(0.0, math.sin(2 * math.pi * (1.8 * t) + (0.3 if side == 'R' else 0.0))) ** 3      # hind kick
            _add(rot, 'DEF-thigh.' + side, x=S['DEF-thigh.' + side] * (0.15 + 0.55 * kk))
            _add(rot, 'DEF-shin.' + side, x=-S['DEF-shin.' + side] * 0.35 * kk)
        spine_bend(sq, rot, down=0.18 + 0.05 * math.sin(2 * math.pi * f * t), neck_only=True)
        spine_bend(sq, rot, down=0.04 * math.sin(2 * math.pi * 1.8 * t))
        dz = 0.002; tail.update(curl_up=0.28, wave=0.1 * math.sin(t * 2 * math.pi * 1.8))
    elif kind == 'pack':         # both front paws push forward together, head shoves
        f = 3.0; p = 2 * math.pi * f * t; s_ = math.sin(p)
        for side in 'LR':
            _add(rot, 'DEF-front_thigh.' + side, x=-S['DEF-front_thigh.' + side] * (0.5 + 0.35 * s_))
            _add(rot, 'DEF-front_shin.' + side, x=S['DEF-front_shin.' + side] * 0.3 * (1 - s_))
        spine_bend(sq, rot, down=0.12 - 0.1 * s_, neck_only=True); pitch = 0.08
    elif kind == 'chew':         # v4e: sitting up, paws to mouth, the whole head nibbles (no jaw bone: it tore the face)
        base = 'base'; blend = ('alert', 0.55)
        for side in 'LR':
            _add(rot, 'DEF-front_thigh.' + side, x=-S['DEF-front_thigh.' + side] * 0.6)
        spine_bend(sq, rot, down=0.22 + 0.035 * math.sin(t * 2 * math.pi * 5), turn=0.04 * math.sin(t * 2 * math.pi * 1.3), neck_only=True)
    elif kind == 'lick':         # v4e: the whole body curls round to the flank (spread over the spine, face stays intact)
        sd = kw.get('side', 1); st = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.0)
        spine_bend(sq, rot, turn=sd * (0.55 + 0.08 * st), down=0.1)
        spine_bend(sq, rot, turn=sd * 0.12, down=0.08 + 0.08 * st, neck_only=True)
        tail.update(curl_up=0.15)
    elif kind == 'bite':         # lunge forward, mouth open (screech pose), snap
        k = math.sin(min(1.0, t / 0.18) * math.pi / 2) if t < 0.18 else max(0.0, 1 - (t - 0.18) / 0.3)
        base = 'screech'; blend = ('base', 1 - k); pitch = 0.12 * k
        spine_bend(sq, rot, down=0.1 * k, neck_only=True); tail.update(curl_up=0.5, flare=1.35)
    elif kind == 'kick':         # facing the snake, front paws flick sand forward, body rocks
        f = 4.5
        for side, ph in (('L', 0.0), ('R', 0.5)):
            p = 2 * math.pi * (f * t + ph)
            _add(rot, 'DEF-front_thigh.' + side, x=-S['DEF-front_thigh.' + side] * (0.6 * max(0, math.sin(p)) - 0.1))
            _add(rot, 'DEF-front_shin.' + side, x=S['DEF-front_shin.' + side] * 0.4 * max(0, -math.sin(p)))
        pitch = 0.1 + 0.06 * math.sin(2 * math.pi * f * t * 2)
        spine_bend(sq, rot, down=0.1, neck_only=True); tail.update(curl_up=0.45, wave=0.35 * math.sin(t * 14), flare=1.35)
    elif kind == 'flag':         # sentinel on the mound waving the tail (tail flagging)
        base = 'alert'; blend = ('base', 0.35)
        tail.update(curl_up=0.42 + 0.1 * math.sin(t * 2 * math.pi * 2.4), wave=0.55 * math.sin(t * 2 * math.pi * 2.4), flare=1.35)
        spine_bend(sq, rot, turn=kw.get('look', 0.0), neck_only=True)
    elif kind == 'screech':
        base = 'screech'; k = 0.5 + 0.5 * math.sin(min(1, t * 6) * math.pi / 2)
        blend = ('base', 1 - k); dz = 0.01 * max(0, math.sin(t * 20)) * math.exp(-t * 3)
        tail.update(curl_up=0.5, flare=1.3, wave=0.3 * math.sin(t * 18))
    elif kind == 'shake':        # wet-dog style body shake (decays)
        e = math.exp(-t * 1.6); roll = 0.35 * e * math.sin(t * 2 * math.pi * 7)
        spine_bend(sq, rot, roll=roll * 2.5, turn=roll * 0.8)
        tail.update(curl_up=0.2, wave=-roll * 2, flare=1.2)
    elif kind == 'hurt':         # flinch after the bite
        e = math.exp(-t * 3); spine_bend(sq, rot, turn=-0.5 * e, down=-0.2 * e, neck_only=True); dz = 0.02 * e
        base = 'screech'; blend = ('base', 1 - e)
    elif kind == 'peek':         # head and shoulders out of a hole
        base = 'alert'; spine_bend(sq, rot, turn=kw.get('look', 0.0) + 0.15 * math.sin(t * 1.5), neck_only=True)
    if kw.get('turn'): spine_bend(sq, rot, turn=kw['turn'], neck_only=True)
    if kw.get('tailcap') is not None:                          # in a tunnel: tail kept low and slim so it never pokes into the soil
        tail['curl_up'] = min(tail['curl_up'], kw['tailcap']); tail['flare'] = min(tail['flare'], 1.0); tail['wave'] *= 0.5
    sq_pose(sq, base, blend, rot)
    squirrel.tail_pose(sq, **tail)
    return dz, pitch, roll

def squirrel_at(sq, kind, t, pos, heading, scale, **kw):
    dz, pitch, roll = act(sq, kind, t, **kw)
    sq_place(sq, (pos[0], pos[1], pos[2] + dz * scale / 0.19), heading, scale, pitch=pitch + kw.get('pitch', 0.0), roll=roll)

def show(objs, on):
    for o in objs:
        o.hide_render = not on; o.hide_viewport = not on

# ---------------- snake ----------------
def sn_setup(sn):
    arm = sn['arm']; ch = sn['chain']
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    # rest arc length (armature units) of every chain bone head, from the head end
    bpy.context.view_layer.update()
    heads = [arm.data.bones[n].head_local for n in ch]; acc = [0.0]
    for i in range(1, len(heads)): acc.append(acc[-1] + (heads[i] - heads[i - 1]).length)
    sn['s_rest'] = acc
    sn['mode'] = 'clip'
    return sn

def sn_clip(sn, clip, start_frame, speed=1.0):
    """play a real clip (coiled, strike, idle) with its first frame at start_frame"""
    arm = sn['arm']; ad = arm.animation_data
    key = (clip, start_frame, speed)
    if sn.get('clipkey') != key:
        snake.play(sn, clip, offset=start_frame, speed=speed); sn['clipkey'] = key
    for tr in ad.nla_tracks: tr.mute = False
    if sn['mode'] != 'clip':
        for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    sn['mode'] = 'clip'

class Track:
    """a ground track: polyline of world points; position by arc length d (extends straight past both ends)"""
    def __init__(self, pts, d0=0.0):
        self.d0 = d0; q = []
        for p in pts:
            p = Vector(p)
            if not q or (p - q[-1]).length > 1e-5: q.append(p)
        self.p = q; self.acc = [0.0]
        for i in range(1, len(self.p)): self.acc.append(self.acc[-1] + (self.p[i] - self.p[i - 1]).length)
        self.L = self.acc[-1]
    def at(self, d):
        d = d + self.d0; p, acc = self.p, self.acc
        if d <= 0: t = (p[1] - p[0]).normalized(); return p[0] + t * d, t
        if d >= self.L: t = (p[-1] - p[-2]).normalized(); return p[-1] + t * (d - self.L), t
        lo, hi = 0, len(acc) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if acc[m] <= d: lo = m
            else: hi = m
        t = (p[hi] - p[lo]); seg = t.length; t = t / seg
        return p[lo] + t * (d - acc[lo]), t

def sn_follow(sn, track, d_head, amp=0.03, lam=0.34, scale=0.43, up=Vector((0, 0, 1)), lift=0.0, side_axis=None, surf_boost=1.0, surf_only=False):
    """lateral undulation: body point at arc distance s behind the head sits on track(d_head - s) + S-wave offset
    (the wave is fixed to the ground, so the body slides through it like a real snake). Head lifted by 'lift' m."""
    arm = sn['arm']; ch = sn['chain']; S = sn['s_rest']
    snake.place(sn, track.at(d_head)[0], 0.0, scale)
    ad = arm.animation_data
    for tr in ad.nla_tracks: tr.mute = True
    if sn['mode'] != 'follow':
        for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    sn['mode'] = 'follow'
    bpy.context.view_layer.update()
    mw = arm.matrix_world; mwi = mw.inverted(); rinv = mwi.to_3x3().normalized()
    def wave_pt(d):
        p, t = track.at(d)
        side = side_axis if side_axis is not None else t.cross(up).normalized()
        ramp = _sm(-0.05, 0.25, d_head - d)            # the head itself steers straighter
        w = amp * (0.35 + 0.65 * ramp) * math.sin(2 * math.pi * d / lam)
        if surf_boost != 1.0: w *= 1.0 + (surf_boost - 1.0) * _sm(-0.16, -0.06, p.z)      # wide S on the surface, small in tunnels
        if surf_only: w *= _sm(-0.12, -0.04, p.z)                    # 14 Dec (aadi): S only on the ground, none in the shaft (no flips)
        q = p + side * w
        hl = lift * max(0.0, 1 - (d_head - d) / 0.25)
        return q + up * hl
    world_s = [s * scale for s in S]
    pts = [wave_pt(d_head - s) for s in world_s]
    pose_m = {}
    upa = (rinv @ up).normalized()
    for i, n in enumerate(ch):
        pb = arm.pose.bones[n]; bone = pb.bone
        nxt = pts[i + 1] if i + 1 < len(pts) else pts[i] + (pts[i] - pts[i - 1])
        y = (rinv @ (nxt - pts[i])).normalized()
        z = (upa - y * upa.dot(y)).normalized(); x = y.cross(z)
        M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = mwi @ pts[i]
        par = bone.parent
        prest = par.matrix_local; ppose = pose_m.get(par.name, arm.pose.bones[par.name].matrix)
        basis = (prest.inverted() @ bone.matrix_local).inverted() @ ppose.inverted() @ M
        pb.matrix_basis = basis; pose_m[n] = M
    return pts

def rattle(sn, up=0.0):
    snake.lift_rattle(sn, up=up)
