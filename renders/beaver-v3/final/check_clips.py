# blender -b film_r3.blend -P check_clips.py  -> head-in-wall / hidden-head ray casts at 3 frames per beat
import bpy, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sc = bpy.context.scene; co = sc.camera
INFO = json.load(open(os.path.join(HERE, 'shots.json')))
BA = bpy.data.objects['beaver_rig']; WA = bpy.data.objects['wolf_rig']; KR = [bpy.data.objects['kitroot%d' % i] for i in range(3)]
SEE = ('pond', 'down', 'wnet', 'wold', 'ripple', 'leak', 'wisp', 'cav_', 'bubble', 'flake', 'stalewisp', 'drip', 'clod', 'flychip', 'iceslab', 'icespread', 'crack', 'fallingleaf', 'star', 'sun_disc', 'moon_disc', 'crater')
def first_hit(a, b):
    dg = bpy.context.evaluated_depsgraph_get(); d = (b - a); L = d.length; d.normalize(); o = a.copy(); tr = 0.0
    for _ in range(20):
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o, d, distance=L - tr)
        if not ok: return None, None
        tr += (loc - o).length
        if not ob.name.startswith(SEE) and not ob.hide_render: return ob, tr
        o = loc + d * 0.002; tr += 0.002
    return None, None
def owner(ob):
    p = ob
    while p:
        for k in ('beaver', 'wolf', 'kit'):
            if p.name.startswith(k): return k[:4]
        p = p.parent
    return None
for inf in INFO:
    probs = []
    if inf.get('skytilt'): pass
    for fr in sorted(set((min(inf['f0'] + 30, (inf['f0'] + inf['f1']) // 2), (inf['f0'] + inf['f1']) // 2, max(inf['f1'] - 30, (inf['f0'] + inf['f1']) // 2)))):
        sc.frame_set(fr); cam = co.matrix_world.translation.copy(); pts = []
        if not BA.hide_render: pts.append(('beaver head', BA.matrix_world @ BA.pose.bones['head'].tail, 'beav'))
        if not WA.hide_render: pts.append(('wolf head', WA.matrix_world @ WA.pose.bones['head'].tail, 'wolf'))
        for i, k in enumerate(KR):
            if not bpy.data.objects['kit%d_body' % i].hide_render: pts.append(('kit%d' % i, k.matrix_world.translation + Vector((0, 0, 0.06)), 'kit'))
        for name, P_, who in pts:
            v = world_to_camera_view(sc, co, P_)
            if not (0.0 < v.x < 1.0 and 0.0 < v.y < 1.0 and v.z > 0): continue        # off screen is fine now (characters persist)
            ob, dist = first_hit(cam, P_)
            if ob is not None and (P_ - cam).length - dist > 0.06 and owner(ob) != who: probs.append('f%d %s hidden behind %s' % (fr, name, ob.name))
    inf['checks'] = sorted(set(probs))
    print('CLIP %02d %s' % (inf['n'], '; '.join(inf['checks']) if inf['checks'] else 'ok'))
