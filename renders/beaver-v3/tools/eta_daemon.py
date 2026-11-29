# Usage: pythonw -I eta_daemon.py   (background; every 10 s writes D:enders\eta.json from D:enders\eta_stage.json + the frame count in the render folder FR)
# Writes D:\renders\eta.json every 10 s from D:\renders\eta_stage.json (stage + per-stage minute estimates)
# and the rendered-frame count in the round-3 frames folder.
import json, os, time, datetime, glob
ST = r'D:\renders\eta_stage.json'; OUT = r'D:\renders\eta.json'
FR = r'D:\renders\hypit\renders\beaver-v3\final\frames3'; TOTAL = 6576
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
hist = []
while True:
    try:
        st = json.load(open(ST))
        stages = st['stages']                  # [{name, est_min, done}]
        cur = st['stage']; started = st['stage_started']
        n = len(glob.glob(os.path.join(FR, 'f_*.jpg'))) if os.path.isdir(FR) else 0
        now = time.time(); hist.append((now, n)); hist[:] = [h for h in hist if now - h[0] < 300]
        spf = None
        if len(hist) > 2 and hist[-1][1] > hist[0][1]: spf = (hist[-1][0] - hist[0][0]) / (hist[-1][1] - hist[0][1])
        rem = 0.0; seen = False
        for s_ in stages:
            if s_['name'] == cur:
                seen = True
                if s_['name'].startswith('Render') and spf: rem += (TOTAL - n) * spf
                else: rem += max(60.0, s_['est_min'] * 60 - (now - started))
            elif seen and not s_.get('done'): rem += s_['est_min'] * 60
        fin = datetime.datetime.now(IST) + datetime.timedelta(seconds=rem)
        out = dict(stage=cur, stage_list=[dict(name=s_['name'], done=bool(s_.get('done')), est_min=s_['est_min']) for s_ in stages],
                   frames_done=n, frames_total=TOTAL, sec_per_frame=round(spf, 2) if spf else None, eta_seconds=int(rem),
                   eta_finish_local=fin.strftime('%H:%M IST'), started_at=st.get('job_started'), updated_at=datetime.datetime.now(IST).strftime('%H:%M:%S'))
        json.dump(out, open(OUT + '.tmp', 'w'), indent=1); os.replace(OUT + '.tmp', OUT)
    except Exception as e:
        pass
    time.sleep(10)
