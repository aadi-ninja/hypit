# r7: consecutive motion segments repeat the joint pose for one frame (end of one = start of the next), so the body stops
# dead for 1 frame at every segment boundary of the chase / bound. Re-key that frame halfway between its neighbours.
#   blender -b film_p.blend --python hitch_r7.py -- [save]
import bpy, sys
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects
def F(t): return int(round(t * 60)) + 1
fixed = []
for rn in ('mum_rig', 'leopard_rig'):
    r = O[rn]; C = sorted([c for c in r.animation_data.action.fcurves if c.data_path == 'location'], key=lambda c: c.array_index)
    P = {f: [c.evaluate(f) for c in C] for f in range(F(1.1), F(5.6))}
    for f in range(F(1.15), F(5.5)):
        a = sum((P[f][i] - P[f - 1][i]) ** 2 for i in range(3)) ** 0.5; b = sum((P[f + 1][i] - P[f][i]) ** 2 for i in range(3)) ** 0.5
        a0 = sum((P[f - 1][i] - P[f - 2][i]) ** 2 for i in range(3)) ** 0.5
        if b > 0.03 and a0 > 0.03 and a < 0.25 * min(b, a0):
            for i, c in enumerate(C): c.keyframe_points.insert(f, (P[f - 1][i] + P[f + 1][i]) / 2, options={'REPLACE', 'FAST'})
            fixed.append((rn.split('_')[0], round((f - 1) / 60, 3)))
    for c in C: c.update()
print('HITCH frames re-keyed', fixed)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
