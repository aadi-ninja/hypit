# anchors.json + sfx_events.json for the v2 30 fps film (run inside Blender on film.blend):
#   blender -b film.blend --python anchors_v2.py -- OUT_DIR
# Per 30 fps frame of each labelled shot: 2D pixel positions (1080x1920, y down) of every arrow/label target named in REWORK.md.
# Off-screen points are kept (post clamps them).
import bpy, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = argv[0]; FPS60 = '--fps60' in argv
ONLY = [tuple(map(float, r.split('-'))) for r in argv[argv.index('--only') + 1].split(',')] if '--only' in argv else None
def keep(t): return ONLY is None or any(a <= t <= b for a, b in ONLY)
sc = bpy.context.scene; cam = sc.camera; WPX, HPX = 1080, 1920
meta = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))); TS = meta['shot_t']; AW = meta['anchor_world']
O = bpy.data.objects; mum = O['mum_rig']; cat = O['leopard_rig']; wolf = O['wolf_rig']; goat2 = O['goat2_rig']; kid = O['kid_rig']
def px(p): c = w2c(sc, cam, Vector(p)); return [round(c.x * WPX), round((1 - c.y) * HPX)]
def bw(r, b, at='head'): return r.matrix_world @ getattr(r.pose.bones[b], at)
def hoof(off): return bw(mum, 'fpR') + Vector((0.02, 0.0, -0.03)) + Vector(off)
def hoofobj(): return [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == 'fpR'][0]
def hoofbox():
    h = hoofobj()
    W = [h.matrix_world @ Vector(c) for c in h.bound_box]; lo = Vector([min(w[i] for w in W) for i in range(3)]); hi = Vector([max(w[i] for w in W) for i in range(3)]); return lo, hi
def hsplit(): lo, hi = hoofbox(); return Vector((hi.x - 0.004, (lo.y + hi.y) / 2, lo.z + 0.35 * (hi.z - lo.z)))
def hrim():                         # the dark hard rim exactly where it hooks the rock: the bottom edge at the toe tip
    h = hoofobj(); W = [h.matrix_world @ v.co for v in h.data.vertices]; lo = min(w.z for w in W)
    fw = (mum.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); low = [w for w in W if w.z < lo + 0.004]
    return max(low, key=lambda w: w.dot(fw)) + Vector((0, 0, 0.002))
def hpad():                         # centre of the soft pad (both toe cushions), on the sole
    po = bpy.data.objects[hoofobj()['pad']]; W = [po.matrix_world @ Vector(c) for c in po.bound_box]; c = sum(W, Vector()) / 8
    return Vector((c.x, c.y, min(w.z for w in W) + 0.001))
def eye(): return min((o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_eye')), key=lambda v: v.y)
def headc(r): return (bw(r, 'head') + bw(r, 'head', 'tail')) / 2
def snout(): return mum.matrix_world @ mum.pose.bones['jaw'].tail
def dews(bone='hmL'):               # the braking hind leg's two dewclaws (evaluated: shape keys included), one point per claw
    o = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == bone][0]
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear()
    sd = (mum.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized(); c = sum(P, Vector()) / len(P)
    out = []
    for k in (-1, 1):
        Q = [p for p in P if (p - c).dot(sd) * k >= 0] or P; out.append(sum(Q, Vector()) / len(Q))
    return out
def W_(k): return [AW[k]]
SPEC = {
 5: lambda: dict(lip_front=W_('lip_front'), lip_back=W_('lip_back'), lip_edge=W_('lip_edge')),
 6: lambda: dict(cliff_top=W_('cliff_top'), cliff_bottom=W_('cliff_bottom'), tower_top=W_('tower_top'), mum_head=[headc(mum)]),
 10: lambda: dict(hoof_split=[hsplit()]),
 11: lambda: dict(hard_rim=[hrim()]),
 12: lambda: dict(pad=[hpad()]),
 13: lambda: dict(hoof_split=[hsplit()], hard_rim=[hrim()], pad=[hpad()]),
 15: lambda: dict(dewclaws=dews()[:4]),
 16: lambda: dict(dewclaws=dews()[:4]),
 17: lambda: dict(dewclaws=dews('hmR')),
 19: lambda: dict(eye=[eye()]),
 20: lambda: dict(mum_head=[headc(mum)], snout=[snout()], eye=[eye()]),
 21: lambda: dict(pupils=[o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_pupil')], eye=[eye()], snout=[snout()]),
 22: lambda: dict(foothold_1=W_('foothold_1'), foothold_2=W_('foothold_2'), foothold_3=W_('foothold_3'), foothold_4=W_('foothold_4'), snout=[snout()]),
 23: lambda: dict(eye=[eye()], mum_head=[headc(mum)], snout=[snout()]),
 26: lambda: dict(goat=[headc(goat2)]),
 28: lambda: dict(goat=[headc(goat2)]),
 27: lambda: dict(meadow_n=W_('meadow_n'), meadow_s=W_('meadow_s'), meadow_w=W_('meadow_w'), meadow_e=W_('meadow_e'),
                  leopard=[headc(cat)], wolf=[headc(wolf)], goat=[headc(goat2)], goat_body=[(bw(goat2, 'chest') + bw(goat2, 'hips')) / 2]),
 29: lambda: dict(cliff_face=W_('cliff_face'), goat=[headc(goat2)], leopard=[headc(cat)]),
 30: lambda: dict(cliff_face=W_('cliff_face')),
 34: lambda: dict(nursery=W_('nursery'), kid=[headc(kid)]),
}
frames = {}
for s, fn in SPEC.items():
    t0, t1 = TS[s - 1], TS[s]
    if FPS60:
        for f60 in range(int(round(t0 * 60)) + 1, int(round(t1 * 60)) + 1):
            if not keep((f60 - 1) / 60): continue
            sc.frame_set(f60); frames[str(f60)] = dict(shot=s, **{k: [px(p) for p in v] for k, v in fn().items()})
        continue
    for f30 in range(int(round(t0 * 30)) + 1, int(round(t1 * 30)) + 1):
        if not keep((f30 - 1) / 30): continue
        sc.frame_set(2 * f30 - 1); frames[str(f30)] = dict(shot=s, **{k: [px(p) for p in v] for k, v in fn().items()})
if FPS60:
    json.dump(dict(fps=60, size=[WPX, HPX], note='per 60 fps frame (1-based, f60 = round(t*60)+1): shot number + named points [x, y] px, y down; may be off-screen',
                   shot_t=TS, frames=frames), open(os.path.join(OUT, 'anchors_60.json' if ONLY is None else 'anchors_60_part.json'), 'w'))
    print('ANCHORS60 DONE', len(frames), 'frames'); raise SystemExit
fn30 = 'anchors.json' if ONLY is None else 'anchors_part.json'
json.dump(dict(fps=30, size=[WPX, HPX], note='per 30 fps frame (1-based): shot number + named points [x, y] px, y down; may be off-screen',
               shot_t=TS, frames=frames), open(os.path.join(OUT, fn30), 'w'))
json.dump(dict(fps=30, events=meta['events']), open(os.path.join(OUT, 'sfx_events.json'), 'w'), indent=1)
print('ANCHORS DONE', len(frames), 'frames,', len(meta['events']), 'events')
