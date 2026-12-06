# v6b patch on the BUILT + v6a-patched v6 film.blend (aadi 2026-12-06 5:49 PM, after the final):
#  A) "the teeth skidding sfx must be timed when the dingo actually bites the butt": print the jaw-shut moments 93-103.4 s
#     (the SFX cues themselves were retimed from the jaw curve + frames, see audio/sfx_cues.json).
#  B) "while the squashing the dingo's face and the wombat's butt are not in contact": 114.2-119.4 s.
#     Gap = per frame, over the dingo's head+jaw skin verts, the shortest straight-DOWN ray to her body skin (negative if a
#     vertex is inside her). (The first version used find_nearest's signed distance: verts behind her in depth read as
#     "pressed in" while the visible chin-to-back gap was 0.05-0.27 m.) Closed by a split: wombat_rig up 0.55 x gap
#     (her feet are IK targets, they stay planted) and the dingo's neck pitched down for the other 0.45 x gap.
#     Pass 1 is smoothed over 5 frames except +-2 frames around the 3 slams (114.3 / 114.95 / 115.6: contact on the exact
#     frame), eased in before 114.2 and out after 119.4 (0.25 s). Passes 2-3 correct per frame to a final gap of 0-0.01 m.
#     Existing per-frame keys are offset in place (wombat_rig location z, dingo neck rotation_euler).
# usage: blender -b film.blend --python patch_v6b.py -- [--save OUT.blend] [--dry]
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sc = bpy.context.scene; FPS = 30
def F(t): return int(round(t * FPS)) + 1
def T(f): return (f - 1) / FPS
wrig = bpy.data.objects['wombat_rig']; drig = bpy.data.objects['dingo_rig']
wb = bpy.data.objects['wombat_body']; db = bpy.data.objects['dingo_body']
glass = bpy.data.objects.get('wombat_glass')
print('wombat_glass parent:', glass.parent.name if glass and glass.parent else None, flush=True)

# ---- A) jaw shut moments (for the log)
jfc = [fc for fc in drig.animation_data.action.fcurves if fc.data_path == 'pose.bones["jaw"].rotation_euler']
ang = [(f, sum(abs(fc.evaluate(f)) for fc in jfc)) for f in range(F(93.0), F(103.4) + 1)]
amax = max(a for _, a in ang) or 1.0; shut = []; was_open = False
for f, a in ang:
    if a > 0.6 * amax: was_open = True
    elif was_open and a < 0.2 * amax: shut.append(round(T(f), 3)); was_open = False
print('PATCH v6b A: jaw SHUT at (s):', shut, flush=True)

# ---- B) contact in the squash
gi = {g.name: g.index for g in db.vertex_groups}; want = {gi[n] for n in ('head', 'jaw') if n in gi}
HEADV = [v.index for v in db.data.vertices if any(g.group in want and g.weight > 0.5 for g in v.groups)]
DN, UP = Vector((0, 0, -1)), Vector((0, 0, 1))
def measure(f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    we = wb.evaluated_get(dg); wm = we.to_mesh(); M = we.matrix_world
    bvh = BVHTree.FromPolygons([M @ v.co for v in wm.vertices], [tuple(p.vertices) for p in wm.polygons])
    de = db.evaluated_get(dg); dm = de.to_mesh(); Md = de.matrix_world
    g = None; nin = 0
    for i in HEADV:
        p = Md @ dm.vertices[i].co; h = bvh.ray_cast(p, DN)
        if h[0] is None: continue
        u = bvh.ray_cast(p, UP)                                        # (face normals are not consistent: use the rays, not the normal)
        if u[0] is None: d = h[3]                                      # her skin only below: gap down to it
        else: d = -u[3]; nin += 1                                      # her skin below AND above: inside her, this deep
        g = d if g is None else min(g, d)
    we.to_mesh_clear(); de.to_mesh_clear()
    return (g if g is not None else 0.0), nin
fcw = [fc for fc in wrig.animation_data.action.fcurves if fc.data_path == 'location' and fc.array_index == 2][0]
NECK = 'pose.bones["neck"].rotation_euler'
fcn = [fc for fc in drig.animation_data.action.fcurves if fc.data_path == NECK and fc.array_index == 0][0]
def keyat(fc, f):
    for k in fc.keyframe_points:
        if abs(k.co[0] - f) < 1e-3: return k
    return fc.keyframe_points.insert(f, fc.evaluate(f), options={'FAST'})
def bump(fc, f, d):
    k = keyat(fc, f); k.co[1] += d; k.handle_left[1] += d; k.handle_right[1] += d
T0, T1, ED = 114.2, 119.4, 0.25
fr = list(range(F(T0), F(T1) + 1)); ramp = list(range(F(T0 - ED), F(T0))) + list(range(F(T1) + 1, F(T1 + ED) + 1))
SLAM = [F(t) for t in (114.3, 114.95, 115.6)]
lift = {f: 0.0 for f in fr + ramp}; pit = {f: 0.0 for f in fr + ramp}
def apply(dl, dp):
    for f in dl:
        if dl[f]: bump(fcw, f, dl[f]); lift[f] += dl[f]
        if dp[f]: bump(fcn, f, dp[f]); pit[f] += dp[f]
    fcw.update(); fcn.update()
# calibrate the neck: metres of gap closed per radian (sign found by test)
fc_ = F(116.6); g0, _ = measure(fc_)
apply({fc_: 0.0}, {fc_: 0.1}); g1, _ = measure(fc_); apply({fc_: 0.0}, {fc_: -0.1})
KN = (g1 - g0) / 0.1                                                    # d gap / d rad (negative = pitching this way closes it)
print('PATCH v6b B: neck calibration: +0.1 rad x -> gap %.3f -> %.3f m (%.3f m/rad)' % (g0, g1, KN), flush=True)
if abs(KN) < 0.05: raise SystemExit('neck pitch does not move the head toward her: stop')
before = {f: measure(f) for f in fr}
for f in fr: print('  before f %d t %.2f gap %+.3f m (verts inside %d)' % (f, T(f), *before[f]), flush=True)
sm = {}
for f in fr:
    if any(abs(f - s) <= 2 for s in SLAM): sm[f] = before[f][0]
    else: nb = [before[g][0] for g in range(f - 2, f + 3) if g in before]; sm[f] = sum(nb) / len(nb)
for f in ramp:                                                          # ease into / out of the range
    if f < fr[0]: sm[f] = sm[fr[0]] * (f - (fr[0] - len([r for r in ramp if r < fr[0]]) - 1)) / (len([r for r in ramp if r < fr[0]]) + 1)
    else: n_ = len([r for r in ramp if r > fr[-1]]); sm[f] = sm[fr[-1]] * (fr[-1] + n_ + 1 - f) / (n_ + 1)
TARGET = 0.005
if '--dry' in argv: raise SystemExit
apply({f: 0.55 * (sm[f] - TARGET) for f in sm}, {f: 0.45 * (sm[f] - TARGET) / -KN for f in sm})
for it in (2, 3):
    now = {f: measure(f)[0] for f in fr}
    fix = {f: (now[f] - TARGET) if (now[f] < 0 or now[f] > 0.01) else 0.0 for f in fr}
    apply({f: 0.55 * fix[f] for f in fr}, {f: 0.45 * fix[f] / -KN for f in fr})
    print('PATCH v6b B pass %d: %d frames corrected' % (it, sum(1 for v in fix.values() if v)), flush=True)
after = {f: measure(f) for f in fr}
for f in fr: print('  f %d t %.2f gap before %+.3f after %+.3f m | inside %d | wombat lift %+.3f m | neck pitch %+.1f deg' % (f, T(f), before[f][0], after[f][0], after[f][1], lift[f], pit[f] * 57.2958), flush=True)
ga = [after[f][0] for f in fr]
print('PATCH v6b B: max wombat lift %.3f m, max neck pitch %.1f deg; after: gap max %.3f m, min %.3f m, frames outside 0-0.01: %d, verts inside max %d'
      % (max(abs(v) for v in lift.values()), max(abs(v) for v in pit.values()) * 57.2958, max(ga), min(ga), sum(1 for g in ga if g < -0.002 or g > 0.012), max(after[f][1] for f in fr)), flush=True)
sc.frame_set(F(117.5)); print('wombat_glass z at 117.5 s %.3f, wombat_body z %.3f (glass follows the rig)' % (glass.matrix_world.translation.z, wb.matrix_world.translation.z), flush=True)
sc.frame_set(1)
out = argv[argv.index('--save') + 1] if '--save' in argv else None
if out: bpy.ops.wm.save_as_mainfile(filepath=out, copy=False)
else: bpy.ops.wm.save_mainfile()
print('PATCH v6b done', flush=True)
