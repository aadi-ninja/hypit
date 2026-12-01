# anchors.json + sfx_events.json for the v2 30 fps film (run inside Blender on film.blend):
#   blender -b film.blend --python anchors_v2.py -- OUT_DIR
# Per 30 fps frame of each labelled shot: 2D pixel positions (1080x1920, y down) of every arrow/label target named in REWORK.md.
# Off-screen points are kept (post clamps them).
import bpy, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = argv[0]
sc = bpy.context.scene; cam = sc.camera; WPX, HPX = 1080, 1920
meta = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))); TS = meta['shot_t']; AW = meta['anchor_world']
O = bpy.data.objects; mum = O['mum_rig']; cat = O['leopard_rig']; wolf = O['wolf_rig']; goat2 = O['goat2_rig']; kid = O['kid_rig']
def px(p): c = w2c(sc, cam, Vector(p)); return [round(c.x * WPX), round((1 - c.y) * HPX)]
def bw(r, b, at='head'): return r.matrix_world @ getattr(r.pose.bones[b], at)
def hoof(off): return bw(mum, 'fpR') + Vector((0.02, 0.0, -0.03)) + Vector(off)
def hoofbox():
    h = [o for o in mum.children if o.name.startswith('mum_hoof') and o.parent_bone == 'fpR'][0]
    W = [h.matrix_world @ Vector(c) for c in h.bound_box]; lo = Vector([min(w[i] for w in W) for i in range(3)]); hi = Vector([max(w[i] for w in W) for i in range(3)]); return lo, hi
def hsplit(): lo, hi = hoofbox(); return Vector((hi.x - 0.004, (lo.y + hi.y) / 2, lo.z + 0.35 * (hi.z - lo.z)))
def hrim(): lo, hi = hoofbox(); return Vector(((lo.x + hi.x) / 2 + 0.01, lo.y + 0.002, lo.z + 0.3 * (hi.z - lo.z)))
def hpad(): lo, hi = hoofbox(); return Vector(((lo.x + hi.x) / 2 - 0.008, (lo.y + hi.y) / 2, lo.z + 0.002))
def eye(): return min((o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_eye')), key=lambda v: v.y)
def headc(r): return (bw(r, 'head') + bw(r, 'head', 'tail')) / 2
def snout(): return mum.matrix_world @ mum.pose.bones['jaw'].tail
def dews(): return [o.matrix_world @ Vector(o.data.vertices[0].co) for o in mum.children_recursive if o.name.startswith('mum_dewclaw')]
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
 17: lambda: dict(dewclaws=dews()[:4]),
 19: lambda: dict(eye=[eye()]),
 20: lambda: dict(mum_head=[headc(mum)], snout=[snout()], eye=[eye()]),
 21: lambda: dict(pupils=[o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_pupil')], eye=[eye()], snout=[snout()]),
 22: lambda: dict(foothold_1=W_('foothold_1'), foothold_2=W_('foothold_2'), foothold_3=W_('foothold_3'), foothold_4=W_('foothold_4'), snout=[snout()]),
 23: lambda: dict(eye=[eye()], mum_head=[headc(mum)], snout=[snout()]),
 26: lambda: dict(goat=[headc(goat2)]),
 28: lambda: dict(goat=[headc(goat2)]),
 27: lambda: dict(meadow_n=W_('meadow_n'), meadow_s=W_('meadow_s'), meadow_w=W_('meadow_w'), meadow_e=W_('meadow_e'),
                  leopard=[headc(cat)], wolf=[headc(wolf)], goat=[headc(goat2)]),
 29: lambda: dict(cliff_face=W_('cliff_face'), goat=[headc(goat2)], leopard=[headc(cat)]),
 30: lambda: dict(cliff_face=W_('cliff_face')),
 34: lambda: dict(nursery=W_('nursery'), kid=[headc(kid)]),
}
frames = {}
for s, fn in SPEC.items():
    t0, t1 = TS[s - 1], TS[s]
    for f30 in range(int(round(t0 * 30)) + 1, int(round(t1 * 30)) + 1):
        sc.frame_set(2 * f30 - 1); frames[str(f30)] = dict(shot=s, **{k: [px(p) for p in v] for k, v in fn().items()})
json.dump(dict(fps=30, size=[WPX, HPX], note='per 30 fps frame (1-based): shot number + named points [x, y] px, y down; may be off-screen',
               shot_t=TS, frames=frames), open(os.path.join(OUT, 'anchors.json'), 'w'))
json.dump(dict(fps=30, events=meta['events']), open(os.path.join(OUT, 'sfx_events.json'), 'w'), indent=1)
print('ANCHORS DONE', len(frames), 'frames,', len(meta['events']), 'events')
