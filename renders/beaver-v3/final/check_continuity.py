# blender -b film_r3.blend -P check_continuity.py -- [step]
# Every frame (or every `step`), every visible character: world position of root, head and feet must not jump > 5 cm
# between consecutive frames while that character is in the camera's view (sky tilts excluded: nobody is in view).
import bpy, sys, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sc = bpy.context.scene; cam = sc.camera
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
LIM = 0.05
BA = bpy.data.objects['beaver_rig']; WA = bpy.data.objects['wolf_rig']
KR = [bpy.data.objects['kitroot%d' % i] for i in range(3)]
def pts(o):
    if o.type == 'ARMATURE':
        mw = o.matrix_world; out = {'root': mw.translation.copy(), 'head': mw @ o.pose.bones['head'].tail}
        for b in o.pose.bones:
            if b.name[:-1] in ('fh', 'hf', 'fp', 'hp'): out[b.name] = mw @ b.tail
        return out
    return {'root': o.matrix_world.translation.copy()}
def visible(o):
    if o.hide_render: return False
    if o.type == 'EMPTY': return not bpy.data.objects[o.name.replace('kitroot', 'kit') + '_body'].hide_render
    return True
def in_view(p):
    v = world_to_camera_view(sc, cam, p); return -0.05 < v.x < 1.05 and -0.05 < v.y < 1.05 and v.z > 0
fails = []; prev = {}; lastj = {}
FA = int(argv[0]) if argv else sc.frame_start; FB = int(argv[1]) if len(argv) > 1 else sc.frame_end
for f in range(FA, FB + 1):
    sc.frame_set(f); cur = {}
    for o in [BA, WA] + KR:
        if visible(o): cur[o.name] = pts(o)
    for name, P in cur.items():
        if name in prev:
            for k, p in P.items():
                q = prev[name].get(k)
                if q is None: continue
                j = (p - q).length; key = (name, k); pj = lastj.get(key)
                # a POP = a jump > 5 cm that is also far bigger than the motion on the frame before (velocity discontinuity)
                if j > LIM and (pj is None or j > 2.5 * max(pj, 0.01)) and (in_view(p) or in_view(q)): fails.append((f, name, k, round(j, 3)))
                lastj[key] = j
        elif f > FA and in_view(P['root']):
            fails.append((f, name, 'appears in view', 0))
    for name in prev:
        if name not in cur and in_view(prev[name]['root']): fails.append((f, name, 'vanishes in view', 0))
    prev = cur
# collapse runs
out = {}
for f, n, k, j in fails: out.setdefault((n, k), []).append((f, j))
print('CONTINUITY fails: %d' % len(fails))
for (n, k), L in sorted(out.items(), key=lambda x: x[1][0][0]):
    print('CONT %s %s frames %s' % (n, k, ', '.join('%d(%.3f)' % fj for fj in L[:12]) + (' ...' if len(L) > 12 else '')))
json.dump([list(map(str, x)) for x in fails], open(os.path.join(HERE, 'continuity_report_%d.json' % FA), 'w'))
