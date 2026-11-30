# anchors.json + sfx_events.json for the 30 fps film (run inside Blender on film.blend):
#   blender -b film.blend --python anchors.py -- OUT_DIR
# anchors: per 30 fps frame of the labelled beats, 2D pixel positions (1080x1920, y down) of every arrow/label target
# (names as in the storyboard shots.json, plus 'snout' in beats 14-17). Off-screen points are kept (the overlay clamps).
import bpy, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = argv[0]
sc = bpy.context.scene; cam = sc.camera; WPX, HPX = 1080, 1920
meta = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))); BT = meta['beat_t'] + [meta['vo_end']]
O = bpy.data.objects; mum = O['mum_rig']; cat = O['leopard_rig']
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', 'src')))
FACE = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'film_meta.json'))).get('anchor_world', {})
def px(p):
    c = w2c(sc, cam, Vector(p)); return [round(c.x * WPX), round((1 - c.y) * HPX)]
def bw(r, b, at='head'): return r.matrix_world @ getattr(r.pose.bones[b], at)
def hoof(off): return bw(mum, 'fpR') + Vector((0.025, 0.0, -0.03)) + Vector(off)
def eye(): return min((o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_eye')), key=lambda v: v.y)
def snout():
    hb = mum.pose.bones['jaw']; return mum.matrix_world @ hb.tail
SPEC = {
 3: lambda: dict(lip_edge=[FACE['lip_edge']]),
 4: lambda: dict(cliff_top=[FACE['cliff_top']], cliff_bottom=[FACE['cliff_bottom']], mum_head=[(bw(mum, 'head') + bw(mum, 'head', 'tail')) / 2]),
 7: lambda: dict(hoof_split=[hoof((0.045, 0, -0.02))], hard_rim=[hoof((0.02, -0.02, -0.03))]),
 8: lambda: dict(pad=[hoof((-0.005, 0, -0.045))]),
 9: lambda: dict(hoof_split=[hoof((0.045, 0, -0.02))], hard_rim=[hoof((0.02, -0.02, -0.03))]),
 11: lambda: dict(dewclaws=[o.matrix_world @ Vector(o.data.vertices[0].co) for o in mum.children_recursive if o.name.startswith('mum_dewclaw')][:2]),
 12: lambda: dict(dewclaws=[o.matrix_world @ Vector(o.data.vertices[0].co) for o in mum.children_recursive if o.name.startswith('mum_dewclaw')][:2]),
 14: lambda: dict(eye=[eye()], mum_head=[(bw(mum, 'head') + bw(mum, 'head', 'tail')) / 2], snout=[snout()]),
 15: lambda: dict(pupils=[o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_pupil')], eye=[eye()], snout=[snout()]),
 16: lambda: dict(foothold_1=[FACE['foothold_1']], foothold_2=[FACE['foothold_2']], foothold_3=[FACE['foothold_3']], foothold_4=[FACE['foothold_4']], snout=[snout()],
                  mum_head=[(bw(mum, 'head') + bw(mum, 'head', 'tail')) / 2]),
 17: lambda: dict(eye=[eye()], mum_head=[(bw(mum, 'head') + bw(mum, 'head', 'tail')) / 2], snout=[snout()]),
 19: lambda: dict(meadow_n=[FACE['meadow_n']], meadow_s=[FACE['meadow_s']], meadow_w=[FACE['meadow_w']], meadow_e=[FACE['meadow_e']],
                  leopard=[bw(cat, 'head', 'tail')]),
 21: lambda: dict(cliff_face=[FACE['cliff_face']]),
 24: lambda: dict(nursery=[FACE['nursery']]),
}
frames = {}
for b, fn in SPEC.items():
    t0, t1 = BT[b - 1], BT[b]
    for f30 in range(int(round(t0 * 30)) + 1, int(round(t1 * 30)) + 1):
        sc.frame_set(2 * f30 - 1); frames[str(f30)] = dict(beat=b, **{k: [px(p) for p in v] for k, v in fn().items()})
json.dump(dict(fps=30, size=[WPX, HPX], note='per 30 fps frame (1-based); points [x, y] in pixels, y down; may be off-screen', frames=frames),
          open(os.path.join(OUT, 'anchors.json'), 'w'))
ev = [dict(f30=e['f30'], t=e['t'], type=e['type'], detail=e['detail']) for e in meta['events']]
json.dump(dict(fps=30, events=ev), open(os.path.join(OUT, 'sfx_events.json'), 'w'), indent=1)
print('ANCHORS DONE', len(frames), 'frames,', len(ev), 'events')
