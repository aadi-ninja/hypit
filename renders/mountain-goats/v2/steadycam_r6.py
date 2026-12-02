# r6 (owner: "the camera is shaking too much" in the hoof + dewclaw explanation, 12.18-35.22 s): every shot there becomes a
# steady hold or ONE smooth move per axis (low-passed, then made one-directional; per-frame tracking wobble gone);
# the glides between these shots are re-made from the new end/start poses (same eased glide + small arc as the build).
# The glide into 12.18 and out of 35.22 are kept as they are (frames outside the range stay identical).
#   blender -b X.blend --python steadycam_r6.py -- [--range 12.18-28.16] [save]
# (12.18-28.16 is rendered from v3b/film_r.blend, 28.16-35.22 from v3c/film_q.blend: the blends the approved frames came from)
import bpy, sys, math, json, os
from mathutils import Vector as V3
from bpy_extras.object_utils import world_to_camera_view as w2c
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera; tgt = cam.constraints[0].target; mum = O['mum_rig']
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def fcs(a): return sorted([c for c in a.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
CC, TC = fcs(cam.animation_data.action), fcs(tgt.animation_data.action)
for c in CC + TC:
    for m in list(c.modifiers): c.modifiers.remove(m)          # no noise/handheld modifiers
def ev(C, f): return V3([c.evaluate(f) for c in C])
meta = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))); TS = meta['shot_t']; GL = meta['glide']
RA, RB = (map(float, sys.argv[sys.argv.index('--range') + 1].split('-')) if '--range' in sys.argv else (12.18, 35.22))
S0 = [i for i, t in enumerate(TS) if abs(t - RA) < 0.02][0]; S1 = [i for i, t in enumerate(TS) if abs(t - RB) < 0.02][0]   # shots S0..S1-1
def subj():
    return [mum.matrix_world @ mum.pose.bones[b].head for b in ('fpR', 'fpL', 'hpR')]
orig = {}
for f in range(F(RA), F(RB) + 1, 6): sc.frame_set(f); orig[f] = [w2c(sc, cam, p) for p in subj()]
def steady(seq):
    # one direction per axis: gaussian low-pass (sigma 0.25 s), then each axis made monotonic along its net direction
    # (or held at its median if it barely moves), then a light box blur (keeps it monotonic, softens the corners)
    n = len(seq); sg = 15.0; ker = [math.exp(-0.5 * (k / sg) ** 2) for k in range(-45, 46)]
    lp = []
    for i in range(n):
        acc = V3(); ws = 0.0
        for k, w in zip(range(-45, 46), ker):
            j = min(n - 1, max(0, i + k)); acc += seq[j] * w; ws += w
        lp.append(acc / ws)
    out = [V3(p) for p in lp]
    for ax in range(3):
        v = [p[ax] for p in lp]; net = v[-1] - v[0]
        if max(v) - min(v) < 0.01: med = sorted(v)[n // 2]; v = [med] * n
        elif net >= 0: v = [max(v[:i + 1]) for i in range(n)]
        else: v = [min(v[:i + 1]) for i in range(n)]
        for i in range(n): out[i][ax] = v[i]
    fin = []
    for i in range(n):
        k = min(5, i, n - 1 - i); fin.append(sum(out[i - k:i + k + 1], V3()) / (2 * k + 1))
    return fin
win = []; new = {}
for si in range(S0, S1):
    a = F(TS[si] + GL[si - 1]); b = F(TS[si + 1] - GL[si])
    C = steady([ev(CC, f) for f in range(a, b + 1)]); T = steady([ev(TC, f) for f in range(a, b + 1)])
    n = b - a + 1
    if si == S0:                       # the kept glide in: start exactly on the old pose, blend into the steady path
        d0c, d0t = ev(CC, a) - C[0], ev(TC, a) - T[0]
        for k in range(min(24, n)): w = 1 - sm(k / 24); C[k] = C[k] + d0c * w; T[k] = T[k] + d0t * w
    if si == S1 - 1:                   # the kept glide out: end exactly on the old pose
        dEc, dEt = ev(CC, b) - C[-1], ev(TC, b) - T[-1]
        for k in range(max(0, n - 24), n): w = sm((k - (n - 24)) / 24); C[k] = C[k] + dEc * w; T[k] = T[k] + dEt * w
        print('EDGE out blend cam %.3f m aim %.3f m' % (dEc.length, dEt.length))
    if si == S0: print('EDGE in blend cam %.3f m aim %.3f m' % (d0c.length, d0t.length))
    for k, f in enumerate(range(a, b + 1)): new[f] = (C[k], T[k])
    win.append((si, a, b, C[0], T[0], C[-1], T[-1]))
for (si, a, b, cs, ts, ce, te), (sj, a2, b2, cs2, ts2, ce2, te2) in zip(win, win[1:]):      # glides between them
    for f in range(b + 1, a2):
        w = sm((f - b) / (a2 - b)); dist = (cs2 - ce).length
        new[f] = (ce.lerp(cs2, w) + V3((0, 0, 1)) * 0.06 * min(dist, 20) * math.sin(math.pi * w), te.lerp(ts2, w))
for f, (c, g) in new.items():
    for i, cc in enumerate(CC): cc.keyframe_points.insert(f, c[i], options={'REPLACE', 'FAST'})
    for i, cc in enumerate(TC): cc.keyframe_points.insert(f, g[i], options={'REPLACE', 'FAST'})
for c in CC + TC:
    for k in c.keyframe_points:
        if F(RA) <= k.co.x <= F(RB): k.interpolation = 'LINEAR'
    c.update()
# checks: per shot, direction reversals of camera position and aim (yaw/pitch) inside each hold/move, and how far the
# hooves moved on screen vs the old camera (framing kept)
def rev(seq):
    n = 0; prev = 0
    for x, y in zip(seq, seq[1:]):
        d = y - x
        if abs(d) < 1e-5: continue
        s = 1 if d > 0 else -1
        if prev and s != prev: n += 1
        prev = s
    return n
for si, a, b, *_ in win:
    P = []; Y = []; Pi = []
    for f in range(a, b + 1):
        sc.frame_set(f); m = cam.matrix_world; d = m.to_3x3() @ V3((0, 0, -1)); P.append(m.translation.copy()); Y.append(math.atan2(d.y, d.x)); Pi.append(d.z)
    dv = max((max(abs(o.x - n_.x), abs(o.y - n_.y)) for f in orig if a <= f <= b for o, n_ in zip(orig[f], [w2c(sc, cam, p) for p in (sc.frame_set(f) or subj())]) if o.z > 0.2 and 0 <= o.x <= 1 and 0 <= o.y <= 1), default=0)
    print('STEADY shot %d %.2f-%.2f  %s  reversals pos %d/%d/%d yaw %d pitch %d  hooves moved on screen vs old camera max %.0f%% of frame' % (
        si + 1, TS[si], TS[si + 1], 'hold' if (P[-1] - P[0]).length < 1e-3 else 'one move %.2f m' % (P[-1] - P[0]).length,
        rev([p.x for p in P]), rev([p.y for p in P]), rev([p.z for p in P]), rev(Y), rev(Pi), dv * 100))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
