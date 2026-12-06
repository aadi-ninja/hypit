# 30 fps overlays json (signs projected per frame) -> 60 fps: frame n60 = 2*n30 - 1 keeps the projection, the in-between
# frame is the midpoint of its two neighbours (the camera moves smoothly between them), or a hold when they are far apart (a swap).
#   python overlays60.py anim_overlays.json anim60_overlays.json
import json, sys
OV = json.load(open(sys.argv[1]))
assert OV['fps'] == 30
def mid(a, b):
    out = {}
    for k in a:
        if k not in b: out[k] = a[k]; continue
        pa, pb = a[k], b[k]
        if abs(pa[0] - pb[0]) > 0.08 or abs(pa[1] - pb[1]) > 0.08 or (pa[2] > 0) != (pb[2] > 0): out[k] = pa
        else: out[k] = [round((x + y) / 2, 4) for x, y in zip(pa, pb)]
    return out
for sg in OV['signs']:
    fr = sg.get('frames') or {}
    new = {}
    for k, v in fr.items():
        f = int(k); new[str(2 * f - 1)] = v
        nx = fr.get(str(f + 1))
        new[str(2 * f)] = mid(v, nx) if nx is not None else v
    sg['frames'] = new
OV['fps'] = 60; OV['nf'] = 2 * OV['nf'] - 1
OV['swaps'] = {k: 2 * v - 1 for k, v in OV.get('swaps', {}).items()}
json.dump(OV, open(sys.argv[2], 'w'))
print('overlays -> 60 fps,', len(OV['signs']), 'signs, nf', OV['nf'])
