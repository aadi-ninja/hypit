"""Render the missing animatic frames in 100-frame chunks (a fresh Blender per chunk: EEVEE leaks ~20 MB/frame and 4 long-lived
copies ran out of memory in the cloud). Frames already in OUT are skipped, so it resumes anywhere.
   python ani_queue.py BLENDER OUT [workers=2] [chunk=100]
Writes OUT/queue_status.json (done/total) after every chunk."""
import os, sys, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
BL, OUT = sys.argv[1], sys.argv[2]; OPT = dict(a.split('=') for a in sys.argv[3:] if '=' in a)
WORK = int(OPT.get('workers', 2)); CH = int(OPT.get('chunk', 100))
SEGS = [('e', 2091, 4167), ('d', 1321, 2090), ('b', 379, 1029), ('a', 1, 378), ('c', 1030, 1320)]
os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(OUT, 'logs'), exist_ok=True)
def have(): return set(int(f[2:6]) for f in os.listdir(OUT) if f.startswith('f_') and f.endswith('.json'))
if 'redo' in OPT:      # delete these frames first so they render again (fix rounds): redo=1-378,721-949
    for rg in OPT['redo'].split(','):
        a, b = map(int, rg.split('-'))
        for f in range(a, b + 1):
            for ext in ('.png', '.json'):
                p = os.path.join(OUT, 'f_%04d%s' % (f, ext))
                if os.path.exists(p): os.remove(p)
h = have(); jobs = []
for s, a, b in SEGS:
    miss = [f for f in range(a, b + 1) if f not in h]; i = 0
    while i < len(miss):
        st = miss[i]; j = i
        while j + 1 < len(miss) and miss[j + 1] == miss[j] + 1 and miss[j + 1] - st < CH - 1: j += 1
        jobs.append((s, st, miss[j])); i = j + 1
print('chunks', len(jobs), 'frames missing', 4167 - len(h), flush=True)
def run(job):
    s, a, b = job
    for attempt in range(3):
        with open(os.path.join(OUT, 'logs', 'seg_%s_%d-%d.txt' % (s, a, b)), 'w') as lg:
            r = subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'seg_%s.py' % s), '--', OUT, 'res=360', 'samples=2', 'frames=%d-%d' % (a, b)], stdout=lg, stderr=subprocess.STDOUT)
        if all(f in have() for f in range(a, b + 1)): break
    n = len(have()); json.dump(dict(done=n, total=4167, t=time.strftime('%H:%M:%S')), open(os.path.join(OUT, 'queue_status.json'), 'w'))
    print('chunk', s, a, b, 'exit', r.returncode, 'done', n, flush=True)
with ThreadPoolExecutor(WORK) as ex: list(ex.map(run, jobs))
print('ALL DONE', len(have()), flush=True)
