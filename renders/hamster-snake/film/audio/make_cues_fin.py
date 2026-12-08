# FIN (aadi on v020: "Too fast, adjust to 2 mins"): the film goes back onto the natural locked read (vo_v4_locked.mp3, 121.5 s).
# sfx_cues.json is on the trimmed 1.035x take (film time of v014-v020); map every cue back to script time with the inverse of
# vo_warp.json (same knot merge as build.py) -> sfx_cues_fin.json.   python make_cues_fin.py
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
WP = json.load(open(os.path.join(HERE, 'vo_warp.json'))); WK = []
for o_, n_ in WP['knots']:
    if WK and abs(n_ - WK[-1][1]) < 1e-9: WK[-1] = ((WK[-1][0] + o_) / 2, n_)
    else: WK.append((o_, n_))
def unwarp(tn):
    for (o0, n0), (o1, n1) in zip(WK, WK[1:]):
        if tn <= n1: return o1 if n1 - n0 < 1e-9 else o0 + (o1 - o0) * (tn - n0) / (n1 - n0)
    return WK[-1][0] + (tn - WK[-1][1]) * WP['tempo']
C = json.load(open(os.path.join(HERE, 'sfx_cues.json')))
for c in C['cues']:
    t0 = c['time']; c['time'] = round(unwarp(t0), 3)
    if 'dur' in c: c['dur'] = round(unwarp(t0 + c['dur']) - c['time'], 3)
json.dump(C, open(os.path.join(HERE, 'sfx_cues_fin.json'), 'w'), indent=1)
print(len(C['cues']), 'cues ->', C['cues'][-1]['time'])
