# Usage: python stage.py "<stage name>" ["<stage>=<est_min>" ...]   (marks earlier stages done, starts this one, optional new minute estimates)
# python stage.py "<stage name>" [est_min overrides as name=min ...]  -> marks earlier stages done, starts this one
import json, sys, time
p = r'D:\renders\eta_stage.json'; s = json.load(open(p, encoding='utf-8-sig'))
cur = sys.argv[1]; hit = False
for st in s['stages']:
    if st['name'] == cur: hit = True; st['done'] = False
    elif not hit: st['done'] = True
for kv in sys.argv[2:]:
    k, v = kv.split('='); [st.update(est_min=float(v)) for st in s['stages'] if st['name'] == k]
s['stage'] = cur; s['stage_started'] = time.time(); json.dump(s, open(p, 'w'), indent=1); print('stage ->', cur)
