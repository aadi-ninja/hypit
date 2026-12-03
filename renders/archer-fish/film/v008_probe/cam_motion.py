import bpy, json, math
from mathutils import Euler, Vector
cam = bpy.data.objects['cam']
fc = {(c.data_path, c.array_index): c for c in cam.animation_data.action.fcurves}
lf = {(c.data_path, c.array_index): c for c in cam.data.animation_data.action.fcurves}
meta = json.load(open(r'D:\renders\archer-fish\film_v008\film_meta.json'))
def st(f):
    p = Vector([fc[('location', i)].evaluate(f) for i in range(3)])
    q = Euler([fc[('rotation_euler', i)].evaluate(f) for i in range(3)]).to_quaternion()
    return p, q, lf[('lens', 0)].evaluate(f)
def ct(f):
    p, q, _ = st(f); return p + q @ Vector((0, 0, -1)) * 1.0
S = {f: st(f) for f in range(1, meta['frames'] + 1)}
def still(f):
    a, b = S[f - 1], S[f]; d = (b[0] - a[0]).length / (fc[('["subj_dist"]', 0)].evaluate(f) if ('["subj_dist"]', 0) in fc else 1.0); r = math.degrees(a[1].rotation_difference(b[1]).angle); l = abs(b[2] - a[2]) / max(a[2], 1e-6)
    return d, r, l, (d < 0.0005 and r < 0.03 and l < 0.001)
rows = {f: still(f) for f in range(2, meta['frames'] + 1)}
tot = sum(1 for r in rows.values() if r[3])
print('CAM still frames %d of %d (%.0f%%)' % (tot, len(rows), 100 * tot / len(rows)))
for s in meta['shots']:
    rr = [rows[f] for f in range(max(2, s['f0']), s['f1'] + 1)]
    n = sum(1 for r in rr if r[3]); a, b = S[s['f0']], S[s['f1']]
    print('SHOT %2d %-34s %4d-%4d %4.1fs still %3d%%  travel %.1f%%  turn %.1fdeg  lens %.0f->%.0f' % (s['n'], s['name'][:34], s['f0'], s['f1'], (s['f1'] - s['f0'] + 1) / 30, 100 * n / len(rr), 100 * sum(r[0] for r in rr), sum(r[1] for r in rr), a[2], b[2]))
