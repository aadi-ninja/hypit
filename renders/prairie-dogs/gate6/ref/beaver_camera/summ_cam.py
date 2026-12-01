# Summarise a camera dump into shots (cut = jump > 0.6 m between samples) + overall stats.
import json, sys, math, statistics as S
def load(d): return json.load(open(d + '/beaver_cam_frames.json')), json.load(open(d + '/beaver_cam_info.json'))
def summ(d, hero):
    rows, info = load(d); shots = []; cur = [rows[0]]
    for a, b in zip(rows, rows[1:]):
        jump = math.dist(a['loc'], b['loc']); dang = math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(a['fwd'], b['fwd']))))))
        if jump > 0.6 or dang > 20: shots.append(cur); cur = []
        cur.append(b)
    shots.append(cur); out = []
    for s in shots:
        t0, t1 = s[0]['t'], s[-1]['t']; dur = max(t1 - t0, 1e-3)
        path = sum(math.dist(a['loc'], b['loc']) for a, b in zip(s, s[1:]))
        hs = [v for r in s for v in r['in_view'] if v['name'] in hero]
        out.append(dict(t0=round(t0, 2), t1=round(t1, 2), dur=round(dur, 2), lens=s[0]['lens'],
                        tilt=round(S.mean(r['tilt_deg'] for r in s), 1), move_mps=round(path / dur, 3),
                        hero_dist=round(S.median(v['dist'] for v in hs), 2) if hs else None,
                        hero_h=round(S.median(v['h'] for v in hs), 3) if hs else None,
                        hero_seen=round(len({r['f'] for r in s if any(v['name'] in hero for v in r['in_view'])}) / len(s), 2),
                        cam_z=round(S.mean(r['loc'][2] for r in s), 2)))
    return out
def stats(sh):
    ds = [s['dur'] for s in sh]; mv = [s['move_mps'] for s in sh]; hh = [s['hero_h'] for s in sh if s['hero_h']]; dd = [s['hero_dist'] for s in sh if s['hero_dist']]
    tl = [s['tilt'] for s in sh]
    return dict(shots=len(sh), mean_shot_s=round(S.mean(ds), 2), median_shot_s=round(S.median(ds), 2),
                static_shots=sum(1 for m in mv if m < 0.02), median_move_mps=round(S.median(mv), 3),
                median_hero_dist_m=round(S.median(dd), 2) if dd else None, median_hero_screen_h=round(S.median(hh), 3) if hh else None,
                median_tilt_deg=round(S.median(tl), 1), lenses=sorted({s['lens'] for s in sh}))
B = summ(sys.argv[1], {'beaver_rig'}); P = summ(sys.argv[2], {'mum_rig'})
json.dump(dict(beaver=dict(stats=stats(B), shots=B), prairie=dict(stats=stats(P), shots=P)), open(sys.argv[3], 'w'), indent=1)
print('BEAVER ', stats(B)); print('PRAIRIE', stats(P))
for n, sh in (('BEAVER', B), ('PRAIRIE', P)):
    print('\n' + n, 't0-t1  dur lens tilt move hero_dist hero_h seen camz')
    for s in sh: print('%6.1f-%6.1f %5.1f %4.0f %5.0f %5.2f %6s %6s %4.2f %5.2f' % (s['t0'], s['t1'], s['dur'], s['lens'], s['tilt'], s['move_mps'], s['hero_dist'], s['hero_h'], s['hero_seen'], s['cam_z']))
