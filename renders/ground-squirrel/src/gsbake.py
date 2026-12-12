# v5 (aadi 11 Dec: "everything like the beaver film"): the film's choreography (dio_film actor functions, evaluated per
# frame) is RECORDED, then baked onto the library rodent rigs with motion.apply, the beaver/prairie motion system:
# real gaits with planted feet (phase driven by distance travelled), dig/sit/nibble/tamp actions, every channel low-passed so
# actions blend instead of snapping. Each run of one action is keyed in a private "dummy" lane (straight line, heading 0)
# and then carried rigidly onto the recorded world path (position, heading, pitch), IK feet included, like prairie repath().
# Heading/pitch are smoothed with a capped turn speed, 180-degree turns go through +y (into the set, never out of the cut face).
import bpy, math, json
from mathutils import Vector, Matrix, Euler
import motion
from motion import apply

# v5d (aadi: on the mound she must NOT sit straight, tail up where the snake sees it): 'watch' + 'flag' stand on all fours
KIND = {'stand': 'idle_breathe', 'alert': 'stand_sentinel', 'peek': 'stand_sentinel', 'flag': 'idle_breathe', 'watch': 'idle_breathe',
        'chew': 'stand_sentinel', 'lick': 'idle_breathe', 'bite': 'poke_head', 'kick': 'dig_forward', 'pack': 'dig_forward',
        'dig': 'dig_forward', 'walk': 'trot', 'run': 'trot', 'screech': 'jump_yip', 'shake': 'shiver', 'hurt': 'shiver'}
FLAG_UP = 0.6
LICK_DOWN = -0.6
MOVING = ('walk', 'trot', 'dig_forward')
EXTRA = {'chew': dict(headp=34, chest=-2), 'peek': dict(headp=60), 'screech': dict(yips=2)}

def angwrap(a): return (a + math.pi) % (2 * math.pi) - math.pi

class Rec:
    def __init__(self): self.fr = {}
    def put(self, f, kind, pos, hd, pitch=0.0, **kw):
        self.fr[f] = (kind, Vector(pos), hd, pitch, kw)

def _smooth_heading(frames, fr, fps):
    """capped-speed, low-passed heading/pitch; ~180 deg flips turn through +y (sin > 0 midway)"""
    cap = 7.0 / fps; out = {}; h = p = None; prev_f = None
    for f in frames:
        kind, pos, hd, pitch, kw = fr[f]
        if h is None or prev_f != f - 1: h, p = hd, pitch           # first frame / after a gap: start exactly
        else:
            d = angwrap(hd - h)
            if abs(d) > 2.6:                                        # near-reverse: go the +y way
                d = abs(d) if math.sin(h + 0.5 * abs(d)) >= math.sin(h - 0.5 * abs(d)) else -abs(d)
            h += max(-cap, min(cap, d * 0.35)); p += max(-cap, min(cap, (pitch - p) * 0.3))
        out[f] = (h, p); prev_f = f
    return out

def bake(rig, rec, fps, fmax=None, lane=0):
    """key rig over every recorded frame (<= fmax)"""
    motion.FPS = fps
    frames = sorted(f for f in rec.fr if fmax is None or f <= fmax)
    if not frames: return
    HP = _smooth_heading(frames, rec.fr, fps)
    D0 = Vector((0.0, 200.0 + 3.0 * lane, 0.0))
    motion.set_rest(rig, D0, 0.0)
    # runs of the same action, contiguous frames
    runs = []; cur = None
    for f in frames:
        kind = rec.fr[f][0]; act = KIND.get(kind, 'idle_breathe')
        if cur and cur['act'] == act and f == cur['f1'] + 1: cur['f1'] = f
        else: cur = dict(act=act, kind=kind, f0=f, f1=f); runs.append(cur)
    # per-frame dummy distance = real distance moved (+ a little for turning on the spot)
    dist = {}; acc = 0.0; pf = None
    for f in frames:
        _, pos, _, _, _ = rec.fr[f]; h = HP[f][0]
        if pf is not None and f == pf[0] + 1:
            step = (pos - pf[1]).length
            if step > 0.25: step = 0.0                              # a cut/jump in the choreography: no gait burst
            acc += step + abs(angwrap(h - pf[2])) * 0.06
        dist[f] = acc; pf = (f, pos, h)
    D = {}
    xd = 0.0                                                        # dummy x (lane position) at the end of the previous run
    for r in runs:
        f0, f1, act = r['f0'], r['f1'], r['act']
        base = dist[f0 - 1] if (f0 - 1) in dist else dist[f0]
        tot = dist[f1] - base
        kw = dict(EXTRA.get(r['kind'], {}))
        if act in MOVING and tot > 1e-4:
            prog = [(dist[f] - base) / tot for f in range(f0, f1 + 1)]
            apply(rig, act, (f0, f1), ground=lambda x, y: 0.0, path=[D0 + Vector((xd + tot, 0, 0))], head=0.0, blend=12, prog=prog, **kw)
            for f in range(f0, f1 + 1): D[f] = D0 + Vector((xd + dist[f] - base, 0, 0))
            xd += tot
        else:
            apply(rig, act, (f0, f1), ground=lambda x, y: 0.0, path=None, head=0.0, blend=12, **kw)
            for f in range(f0, f1 + 1): D[f] = D0 + Vector((xd, 0, 0))
        st = json.loads(rig['_state']); st['pos'] = list(D0 + Vector((xd, 0, 0))); st['head'] = 0.0; rig['_state'] = json.dumps(st)
    # carry every frame from the dummy lane onto the recorded world pose
    M = json.loads(rig['rigmeta']); iks = [bpy.data.objects[n] for n in M['ik'].values()]
    ad = rig.animation_data.action
    def fv(obj, path, i, f):
        fc = obj.animation_data.action.fcurves.find(path, index=i); return fc.evaluate(f)
    hb = rig.pose.bones.get('head'); tb = rig.pose.bones.get('tail'); tb2 = rig.pose.bones.get('tail2')
    look_s = 0.0; prev_e = None; side_s = 0.0; prev_kind = None; cb = rig.pose.bones.get('chest')
    for f in frames:
        kind, pos, _, _, kw = rec.fr[f]; h, p = HP[f]
        Fr = Matrix.Translation(pos) @ Euler((0, p, h)).to_matrix().to_4x4()
        Dm = Fr @ Matrix.Translation(-D[f])
        loc = Vector([fv(rig, 'location', i, f) for i in range(3)]); rot = Euler([fv(rig, 'rotation_euler', i, f) for i in range(3)])
        W = Dm @ (Matrix.Translation(loc) @ rot.to_matrix().to_4x4())
        l, q, _ = W.decompose(); e = q.to_euler('XYZ', prev_e) if prev_e is not None else q.to_euler('XYZ'); prev_e = e
        rig.location = l; rig.rotation_euler = e; rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
        for o in iks:
            lo = Vector([fv(o, 'location', i, f) for i in range(3)]); o.location = Dm @ lo; o.keyframe_insert('location', frame=f)
        look_s += (kw.get('look', 0.0) - look_s) * 0.25
        if hb is not None:
            if kind == 'lick':                                          # v5c grooming (aadi: no licking animation): head swung round to the flank, quick licks
                side_s += (kw.get('side', 1) - side_s) * 0.18; lk = math.sin(f / fps * 2 * math.pi * 3.2)
                hb.rotation_euler = (fv_b(rig, 'head', 0, f) + LICK_DOWN + 0.12 * lk, 0.0, 1.25 * side_s); hb.keyframe_insert('rotation_euler', frame=f)
                if cb is not None:
                    cb.rotation_euler = (fv_b(rig, 'chest', 0, f), 0.0, 0.45 * side_s); cb.keyframe_insert('rotation_euler', frame=f)
            else:
                hb.rotation_euler = (fv_b(rig, 'head', 0, f), 0.0, 0.45 * look_s); hb.keyframe_insert('rotation_euler', frame=f)
                if cb is not None and prev_kind == 'lick':
                    cb.rotation_euler = (fv_b(rig, 'chest', 0, f), 0.0, 0.0); cb.keyframe_insert('rotation_euler', frame=f)
        prev_kind = kind
        if tb is not None:                                          # v5c2: a shorter tail in tunnels, so it never pokes out through the soil
            k_ = 0.58 if pos.z < -0.12 else 1.0                      # lookbook v5e: tail tip stayed in the shaft wall at 0.72
            tb.scale = (k_, k_, k_); tb.keyframe_insert('scale', frame=f)
        if pos.z < -0.12 and kind not in ('flag', 'watch'):                         # in a tunnel: tail laid straight back, never up into the roof
            sg = json.loads(rig['_pitch'])
            up_ = KIND.get(kind) in ('stand_sentinel', 'jump_yip')        # v5c: sitting up in a tunnel: swing the tail back along the floor, not down into the soil
            for b, a in ((tb, 0.2), (tb2, 0.1)):
                if b is None: continue
                da = (0.55 if b is tb else 0.3) if up_ else a * sg.get(b.name, 1)
                b.rotation_euler = (fv_b(rig, b.name, 0, f) + da, 0.0, 0.0); b.keyframe_insert('rotation_euler', frame=f)
        if kind in ('flag', 'watch') and tb is not None:            # tail flagging: big side-to-side waves ('watch': raised, slow sway)
            w = math.sin(f / fps * 2 * math.pi * 2.4) if kind == 'flag' else 0.25 * math.sin(f / fps * 2 * math.pi * 0.6)
            for b, a in ((tb, 0.5), (tb2, 0.7)):
                if b is None: continue
                b.rotation_euler = (fv_b(rig, b.name, 0, f) + FLAG_UP, 0.0, a * w); b.keyframe_insert('rotation_euler', frame=f)

def fv_b(rig, bone, i, f):
    fc = rig.animation_data.action.fcurves.find('pose.bones["%s"].rotation_euler' % bone, index=i)
    return fc.evaluate(f) if fc else 0.0
