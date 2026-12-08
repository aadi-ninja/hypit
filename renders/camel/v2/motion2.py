# Camel v2 (Lockopia rebuild), gate KEY motion test: VO 14.90-30.10 s ("and they start to burn ... That's the stilts."),
# 9 hard cuts (~1.7 s avg), real WalkCycle on the rig with root motion matched to the planted foot, sand-shoe pop (feet grow),
# stilts growth (legs grow, body rises out of the hot layer). Same set/look as keys.py.
#   blender -b --factory-startup --python motion2.py -- OUT [res=720] [samples=8] [frames=1-456] [fps=30]
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'keys.py')).read().split('KEYS = {}')[0]
argv = sys.argv[sys.argv.index('--') + 1:]; OUTM = argv[0]; os.makedirs(OUTM, exist_ok=True)
OPTM = dict(a.split('=') for a in argv[1:] if '=' in a)
sys.argv = [sys.argv[0], '--', os.path.join(OUTM, '_unused'), 'res=%s' % OPTM.get('res', 720), 'samples=%s' % OPTM.get('samples', 8)]
__file__ = os.path.join(HERE, 'keys.py'); exec(src)
from mathutils import Vector
FPS = int(OPTM.get('fps', 30)); T0 = 14.90; DUR = 15.2; N = int(round(DUR * FPS))
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
def F(t): return int(round(t * FPS)) + 1
sky.set_state('day')
col = bpy.data.collections.new('cast_M'); sc.collection.children.link(col)

# ---- the hero: ancestor rig (legs 0.6, feet 0.6) that grows sand shoes then stilts
SIZE = 0.5
root, arm, meshes = camel2.load_camel('hero', col)
camel2.eye_kit(arm, meshes[0], 'hero', col)
root.scale = tuple(v * SIZE for v in root.scale); camel2.turn(root, math.radians(-90)); root.location = Vector((-4.0, 0.0, 0.0))
camel2.set_stage(root, arm, meshes[0], **ANC)
arm.animation_data.action = None
st = camel2.play(arm, 'WalkCycle', offset=1); st.scale = FPS / 24.0; st.repeat = math.ceil(N / (40 * st.scale)) + 1
grow = bpy.data.actions.new('grow'); arm.animation_data.action = grow
def key_stage(f, leg, foot):
    for n in camel2.LEGS:
        arm.pose.bones[n].scale = (1, leg, 1); arm.pose.bones[n].keyframe_insert('scale', frame=f)
    for n in camel2.FEET:
        arm.pose.bones[n].scale = (foot, foot, foot); arm.pose.bones[n].keyframe_insert('scale', frame=f)
T_SHOE = 2.25; T_STILT = 11.75
key_stage(1, 0.6, 0.6); key_stage(F(T_SHOE), 0.6, 0.6); key_stage(F(T_SHOE) + 4, 0.6, 1.12); key_stage(F(T_SHOE) + 8, 0.6, 0.96); key_stage(F(T_SHOE) + 11, 0.6, 1.0)
key_stage(F(T_STILT), 0.6, 1.0); key_stage(F(T_STILT) + 12, 1.08, 1.0); key_stage(F(T_STILT) + 17, 0.97, 1.0); key_stage(F(T_STILT) + 21, 1.0, 1.0)
for fc in grow.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'AUTO'

# ---- root motion: forward speed = how fast the planted foot slides back in the in-place clip (no foot sliding)
def foot_speed():
    ys = []
    for f in range(1, 1 + int(40 * st.scale)):
        sc.frame_set(f); bpy.context.view_layer.update(); p = arm.matrix_world @ arm.pose.bones['FrontFoot_R_07'].head; ys.append((p.z, p.x))
    zmin = min(z for z, x in ys); stance = [i for i, (z, x) in enumerate(ys) if z < zmin + 0.004 * SIZE / 0.5]
    d = [ys[i][1] - ys[i + 1][1] for i in stance if i + 1 < len(ys) and i + 1 in stance]
    return sum(d) / max(1, len(d))
root.location.x = 0.0
sc.frame_set(F(T_SHOE) - 6); v_anc = foot_speed(); print('SPEED anc', v_anc)
sc.frame_set(F(T_STILT) + 30)
v_tall = v_anc
x = -4.0; z_keys = []
for f in range(1, N + 1):
    sc.frame_set(f); bpy.context.view_layer.update()
    leg = arm.pose.bones[camel2.LEGS[0]].scale[1]
    v = v_anc * (leg / 0.6) if leg > 0.6 else v_anc
    root.location.x = x; root.keyframe_insert('location', index=0, frame=f)
    x += abs(v)
X_OF = {}
for f in range(1, N + 1):
    sc.frame_set(f); root.location.z = 0.0; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); be = meshes[0].evaluated_get(dg)
    zmin = min((be.matrix_world @ v.co).z for v in be.data.vertices)
    root.location.z = -zmin; root.keyframe_insert('location', index=2, frame=f)
    X_OF[f] = root.location.x
for fc in root.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
print('PATH x', X_OF[1], X_OF[N])

# ---- fx: heat shimmer on the sand along the path, the hottest-air layer, sand puffs at the shoe pop
fx_col(fx.heat_wisps([Vector((X_OF[1] + 0.35 * i, 0.05 + 0.2 * (i % 2), 0.0)) for i in range(14)], height=0.1), col)
# (no haze slab: from low cameras it tinted whole frames; the shimmer lines carry the hottest-air layer)
import random as _r
_rr = _r.Random(11); WM = toon('heatwisp2', '#ff8a3d', emit=True)
for k in range(40):          # wavy shimmer lines in the hot layer, beside and behind the legs (never between camera and camel)
    x0 = _rr.uniform(X_OF[1] - 1.0, X_OF[N] + 1.0); y0 = _rr.uniform(-0.12, 0.6); z0 = _rr.uniform(0.03, 0.17); ph = _rr.uniform(0, 6)
    pts = [Vector((x0 + 0.04 * j, y0, z0 + 0.008 * math.sin(ph + j * 1.6))) for j in range(9)]
    fx_col([fx._tube('shimmer', pts, [0.0018 * math.sin(math.pi * (j + 0.5) / 9) + 0.0004 for j in range(9)], WM)], col)
def puff(c, f, size=0.22, n=5):
    """small see-through sand kicks behind and beside the foot, below hoof height, gone in ~0.3 s (never over the feet)"""
    M = desert._soft('puffkick', '#e8cc98', 0.45); out = []
    for k in range(n):
        a = math.pi * (0.6 + 0.8 * k / max(1, n - 1)); d = Vector((math.cos(a), math.sin(a) * 1.2, 0.05))   # backward arc (-x), both sides
        o = prim('uv_sphere', 'puff', Vector(c), (1, 1, 1), M, segments=12, ring_count=8)
        for fr, dist, s in ((f - 1, 0.3, 0.001), (f, 0.5, 0.5), (f + 4, 0.9, 1.0), (f + 9, 1.15, 0.001)):
            o.location = Vector(c) + d * size * dist; o.scale = (size * 0.16 * s, size * 0.16 * s, size * 0.07 * s)
            o.keyframe_insert('location', frame=fr); o.keyframe_insert('scale', frame=fr)
        out.append(o)
    return fx_col(out, col)
sc.frame_set(F(T_SHOE)); bpy.context.view_layer.update()
for bn in camel2.FEET:
    p = arm.matrix_world @ arm.pose.bones[bn].tail; puff((p.x, p.y, 0.02), F(T_SHOE))
sc.frame_set(F(T_STILT)); bpy.context.view_layer.update()
for bn in camel2.FEET:
    p = arm.matrix_world @ arm.pose.bones[bn].tail; puff((p.x, p.y, 0.01), F(T_STILT) + 2, size=0.24)

# nothing between camera and camel: clear grass tufts / pebbles from the camera side of the path
import bmesh as _bm
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('tuft', 'speck'))]:
    b = _bm.new(); b.from_mesh(o.data); mw = o.matrix_world
    dead = [v for v in b.verts if X_OF[1] - 2.5 < (mw @ v.co).x < X_OF[N] + 2.5 and -3.6 < (mw @ v.co).y < -0.15]
    if o.name.startswith('tuft'): _bm.ops.delete(b, geom=dead, context='VERTS'); b.to_mesh(o.data)
    b.free()
AIR = toon('coolair', '#e6f6ff', emit=True)
for k in range(14):
    x0 = _rr.uniform(X_OF[F(12.0)], X_OF[N] + 1.2); y0 = _rr.uniform(0.1, 0.7); z0 = _rr.uniform(0.45, 0.75); ph = _rr.uniform(0, 6)
    pts = [Vector((x0 + 0.06 * j, y0, z0 + 0.025 * math.sin(ph + j * 0.9))) for j in range(10)]
    fx_col([fx._tube('coolair', pts, [0.0022 * math.sin(math.pi * (j + 0.5) / 10) + 0.0004 for j in range(10)], AIR)], col)
toon_objs = meshes; finish(col, toon_objs)

# ---- cameras: one per shot, each with a small eased move; hard cuts ~0.2 s before the word
def bodyp(f, dz=0.0, dx=0.0):
    sc.frame_set(f); bpy.context.view_layer.update(); b = arm.matrix_world @ arm.pose.bones['Belly.002_08'].head; return b + Vector((dx, 0, dz))
def footp(f, bn='FrontFoot_R_07'):
    sc.frame_set(f); bpy.context.view_layer.update(); return arm.matrix_world @ arm.pose.bones[bn].tail
def C(f, dx=0.0, dy=0.0, dz=0.0): return Vector((X_OF[f] + dx, dy, dz))
def BZ(f):
    sc.frame_set(f); bpy.context.view_layer.update(); return (arm.matrix_world @ arm.pose.bones['Belly.002_08'].head).z
def ramp(f, a, b):
    return min(1.0, max(0.0, (f - F(a)) / max(1, F(b) - F(a))))
SHOTS = [
    (0.0, 1.2, lambda f: (C(f, 0.6, -1.1, 0.18), C(f, 0.25, 0, 0.12)), 30, 34),
    (1.2, 2.4, lambda f: (C(f, 0.45, -0.62, 0.09), C(f, 0.28, 0, 0.08)), 34, 38),
    (2.4, 4.2, lambda f: (C(f, 0.32, -0.85, 0.06), C(f, 0.18, 0, 0.09)), 30, 32),
    (4.2, 5.5, lambda f: (C(f, 1.4, -0.9, 0.14), C(f, 0.2, 0, 0.22)), 28, 30),
    (5.5, 6.5, lambda f: (C(f, 0.1, -1.9, 0.2), C(f, 0.0, 0, 0.25)), 30, 32),
    (6.5, 9.0, lambda f: (C(f, 0.6, -2.0, 0.08), C(f, 0.0, 0, 0.22)), 28, 32),
    (9.0, 11.2, lambda f: (C(f, 0.15, -0.75, 0.1), C(f, 0.0, 0, BZ(f) - 0.02)), 24, 27),
    (11.2, 13.1, lambda f: (C(f, 1.0, -1.7, 0.12 + 0.55 * ramp(f, 11.2, 13.1)), C(f, 0.0, 0, BZ(f))), 26, 26),
    (13.1, 15.2, lambda f: (C(f, 0.15, -1.75, 0.3), C(f, 0.05, 0, 0.42)), 28, 30),
]
SHOTS_OLD = [  # (t0, t1, fn(f) -> (loc, tgt), lens0, lens1, red/caption hint)
    (0.0, 1.2, lambda f: (footp(f) + Vector((0.5, -1.05, 0.12)), footp(f) + Vector((-0.2, 0.1, 0.12))), 34, 38),
    (1.2, 2.4, lambda f: (footp(f) + Vector((0.18, -0.55, 0.06)), footp(f) + Vector((-0.02, 0.0, 0.06))), 36, 40),
    (2.4, 4.2, lambda f: (footp(f) + Vector((0.1, -0.9, 0.03)), footp(f) + Vector((-0.15, 0.0, 0.07))), 32, 34),
    (4.2, 5.5, lambda f: (bodyp(f, -0.15, 1.3) + Vector((0, -1.0, -0.05)), bodyp(f, -0.1, 0.1)), 28, 31),
    (5.5, 6.5, lambda f: (bodyp(f, -0.2) + Vector((0.1, -1.9, -0.05)), bodyp(f, -0.15)), 30, 32),
    (6.5, 9.0, lambda f: (bodyp(f, 0.0, 0.6) + Vector((0, -2.2, -0.3 + 0.0)), bodyp(f, -0.15, 0.2)), 26, 30),
    (9.0, 11.2, lambda f: (bodyp(f, -0.32, 0.25) + Vector((0, -0.75, 0)), bodyp(f, -0.05, 0.0)), 24, 28),
    (11.2, 13.1, lambda f: (bodyp(f, 0.0, 1.1) + Vector((0, -1.7, -0.35 + 0.45 * min(1, max(0, (f - F(11.2)) / (F(13.1) - F(11.2)))))), bodyp(f, 0.0, 0.1)), 26, 26),
    (13.1, 15.2, lambda f: (bodyp(f, 0.1, 0.4) + Vector((0, -3.4, 0.0)), bodyp(f, -0.05, 0.25)), 26, 28),
]
for i, (t0, t1, fn, l0, l1) in enumerate(SHOTS):
    f0, f1 = F(t0), F(t1) - 1
    for f in range(f0, f1 + 1, 3 if f1 - f0 > 6 else 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u)
        l, t = fn(f)
        drift = Vector((0.0, 0.08 * e, 0.0))             # every shot keeps a small eased push-in
        cam.location = l + (t - l).normalized() * 0.12 * e * (1 if i % 2 else -0.4)
        cam.location.z = max(cam.location.z, desert.G(cam.location.x, cam.location.y) + 0.05)
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.lens = l0 + (l1 - l0) * e
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    l, t = fn(f1); cam.location = l + (t - l).normalized() * 0.12 * (1 if i % 2 else -0.4); cam.location.z = max(cam.location.z, desert.G(cam.location.x, cam.location.y) + 0.05); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.lens = l1
    cam.keyframe_insert('location', frame=f1); cam.keyframe_insert('rotation_euler', frame=f1); cd.keyframe_insert('lens', frame=f1)
# hard cuts: constant between the last key of a shot and the first of the next
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    cuts = [F(s[0]) for s in SHOTS[1:]]
    for k in fc.keyframe_points:
        if int(k.co.x) + 1 in cuts: k.interpolation = 'CONSTANT'
# euler flips between keys
for fc in cam.animation_data.action.fcurves:
    if fc.data_path == 'rotation_euler':
        prev = None
        for k in fc.keyframe_points:
            if prev is not None:
                while k.co.y - prev > math.pi: k.co.y -= 2 * math.pi
                while k.co.y - prev < -math.pi: k.co.y += 2 * math.pi
            prev = k.co.y

# ---- labels: 3D anchors for the 2D pass (red ALL-CAPS beside the object for ~1 s)
L = []
for txt, t0, t1, fn in (('SAND SHOE', 4.35, 5.45, lambda f: footp(f) + Vector((0.12, -0.05, 0.1))), ('STILTS', 13.95, 15.15, lambda f: footp(f, 'FrontFoot_R_07') + Vector((0.18, -0.05, 0.3)))):
    for f in range(F(t0), F(t1)):
        sc.frame_set(f); bpy.context.view_layer.update(); L.append((f, txt, p2d(fn(f))))
json.dump(dict(fps=FPS, t0=T0, n=N, cuts=[F(s[0]) for s in SHOTS[1:]], labels=L), open(os.path.join(OUTM, 'motion_meta.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTM, 'motion2.blend'))
fr = OPTM.get('frames')
a, b = (int(v) for v in fr.split('-')) if fr else (1, N)
step = int(OPTM.get('step', 1))
for f in range(a, b + 1, step):
    sc.frame_set(f); key_outlines([f], px=2.0)
    sc.render.filepath = os.path.join(OUTM, 'f_%04d.png' % f); bpy.ops.render.render(write_still=True)
    print('FRAME', f, flush=True)
