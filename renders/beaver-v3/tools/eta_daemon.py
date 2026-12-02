# ETA daemon: one row per step, each driven by REAL progress, written to D:/renders/eta.json every 5 s.
# Usage (on the render PC, in the background):
#   pythonw -I D:/renders/hypit/renders/beaver-v3/tools/eta_daemon.py
# It reads the plan D:/renders/eta_plan.json; edit it with stage.py (or by hand) as steps start and finish:
#   {"title": "BEAVER ROUND 6", "stages": [
#      {"name": "Build", "status": "running", "est_min": 10, "kind": "log", "log": "D:/.../build.log", "pattern": "FILM\s+[\d.]+s", "total": 24, "unit": "steps"},
#      {"name": "Patch render", "status": "todo", "est_min": 25, "kind": "frames", "dir": "D:/.../frames6p", "ranges": [[640, 1298], [2113, 2926]]},
#      {"name": "Final check", "status": "todo", "est_min": 12, "parallel": true},
#      {"name": "Splice+mux", "status": "todo", "est_min": 10, "kind": "log", "log": "D:/.../post.log", "pattern": "post (\d+) /", "last_number": true, "total": 6576}],
#    "history": [{"at": "09:40", "old": "09:45", "new": "10:35", "why": "+50 min: 32 more crossings found, rebuild"}]}
# kind: frames = files f_NNNNN.jpg on disk inside the ranges; log = regex matches (or the last number) in a log; time = elapsed vs est_min.
# Remaining = measured rate x work left. "parallel" steps are not added to the total. Future steps keep their padded est_min.
import json, os, re, time, datetime, glob
import sys
D_ = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('ETA_DIR', r'D:\renders')     # per-video folder, so two videos can run at once
PLAN = os.path.join(D_, 'eta_plan.json'); OUT = os.path.join(D_, 'eta.json')
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
def progress(s):
    k = s.get('kind', 'time')
    if k == 'frames':
        k_ = s.get('step', 1); tot = sum(len(range(a, b + 1, k_)) for a, b in s['ranges']); have = set(int(os.path.basename(p)[2:7]) for p in glob.glob(os.path.join(s['dir'], 'f_*.jpg')))
        done = sum(1 for a, b in s['ranges'] for f in range(a, b + 1, k_) if f in have); s['_done'] = done; return done / max(tot, 1), '%d/%d frames' % (done, tot)
    if k == 'log' and os.path.exists(s['log']):
        txt = open(s['log'], errors='ignore').read(); n = len(re.findall(s['pattern'], txt))
        if s.get('last_number'):
            m = re.findall(s['pattern'], txt); n = int(m[-1]) if m else 0
        return min(1.0, n / s['total']), '%d/%d %s' % (n, s['total'], s.get('unit', 'steps'))
    return None, ''
while True:
    try:
        P = json.load(open(PLAN, encoding='utf-8-sig')); now = time.time(); rows = []; rem_total = 0.0
        for s in P['stages']:
            st = s.get('status', 'todo'); row = dict(name=s['name'], status=st, pct=0.0, detail='', elapsed_s=0, remaining_s=0)
            if st == 'done':
                row['pct'] = 1.0; row['elapsed_s'] = int(s.get('finished', now) - s.get('started', now))
            elif st == 'running':
                el = now - s.get('started', now); p, det = progress(s); row['detail'] = det; row['elapsed_s'] = int(el)
                if p is None: p = min(0.95, el / (s['est_min'] * 60))
                row['pct'] = p
                rem = el * (1 - p) / p if p > 0.04 and el > 20 else max(0.0, s['est_min'] * 60 - el)
                if s.get('_done'): row['detail'] += '  %.1f s/frame' % (el / s['_done'])
                row['remaining_s'] = int(rem); rem_total += 0 if s.get('parallel') else rem
            else:
                row['remaining_s'] = int(s['est_min'] * 60); rem_total += s['est_min'] * 60
            if st == 'todo' and s.get('parallel'): row['detail'] = 'runs alongside the render'
            elif st != 'done':
                row['detail'] = (row['detail'] + '   ' if row['detail'] else '') + 'done ~' + (datetime.datetime.now(IST) + datetime.timedelta(seconds=row['remaining_s'] if s.get('parallel') else rem_total)).strftime('%H:%M IST')
            rows.append(row)
        fin = datetime.datetime.now(IST) + datetime.timedelta(seconds=rem_total)
        out = dict(title=P.get('title', 'ETA'), rows=rows, total_remaining_s=int(rem_total), finish_ist=fin.strftime('%H:%M IST'),
                   history=P.get('history', [])[-3:], updated=datetime.datetime.now(IST).strftime('%H:%M:%S'))
        json.dump(out, open(OUT + '.tmp', 'w'), indent=1); os.replace(OUT + '.tmp', OUT)
    except Exception as e:
        open(OUT + '.err', 'w').write(repr(e))
    time.sleep(5)
