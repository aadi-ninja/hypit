# Mark ETA steps in D:/renders/eta_plan.json (read by eta_daemon.py).
# Usage:
#   python D:/renders/hypit/renders/beaver-v3/tools/stage.py "<step>"            start a step: earlier steps become done, this one running (timer starts now)
#   python D:/renders/hypit/renders/beaver-v3/tools/stage.py "<step>" done       finish a step
#   python D:/renders/hypit/renders/beaver-v3/tools/stage.py "<step>" est=15     re-estimate a step (padded minutes)
#   python D:/renders/hypit/renders/beaver-v3/tools/stage.py --why "+6 min: 22 boundary spots re-pathed" --old 09:30 --new 09:36
#                                                                                 log why the ETA moved (shown in the window)
import json, sys, time, os
P = os.path.join(os.environ.get('ETA_DIR', 'D:/renders'), 'eta_plan.json')   # set ETA_DIR per video (two videos can run at once); plan = json.load(open(P, encoding='utf-8-sig')); a = sys.argv[1:]
if a and a[0] == '--why':
    g = lambda k: a[a.index(k) + 1] if k in a else ''
    plan.setdefault('history', []).append(dict(at=time.strftime('%H:%M'), old=g('--old'), new=g('--new'), why=a[1]))
else:
    name, opts = a[0], a[1:]; est = [x for x in opts if x.startswith('est=')]; hit = False
    for st in plan['stages']:
        if st['name'] == name:
            hit = True
            if est: st['est_min'] = float(est[0][4:])
            if 'done' in opts: st['status'] = 'done'; st['finished'] = time.time()
            elif not est: st['status'] = 'running'; st['started'] = time.time()
        elif not hit and not opts and st.get('status') != 'done':
            st['status'] = 'done'; st['finished'] = time.time()      # starting a step closes the earlier ones
    if not hit: sys.exit('no step named %r in the plan' % name)
json.dump(plan, open(P, 'w'), indent=1); print('plan updated:', ' '.join(a))
