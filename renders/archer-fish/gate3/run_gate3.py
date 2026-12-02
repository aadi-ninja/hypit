# Gate 3 on the render laptop, one command (GPU viewport renders, never the cloud):
#   python run_gate3.py [--only build,turn,env,motion,sheet] [--still]
# Layout on the laptop (paths are relative to the repo clone, so it works on any drive/user folder):
#   <renders>\blender\blender.exe, <renders>\ffmpeg\bin\ffmpeg.exe, <renders>\hypit (this repo), work -> <renders>\archer-fish\gates\g3_vNNN (G3_WORK)
# Deliverables -> <repo>/renders/archer-fish/gate3/out (pushed).
import os, sys, subprocess, time, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.dirname(REPO)                          # the renders root: the first folder up that holds blender\blender.exe
while not os.path.exists(os.path.join(ROOT, 'blender', 'blender.exe')) and os.path.dirname(ROOT) != ROOT: ROOT = os.path.dirname(ROOT)
BL = os.path.join(ROOT, 'blender', 'blender.exe'); FF = os.path.join(ROOT, 'ffmpeg', 'bin', 'ffmpeg.exe')
WORK = os.environ.get('G3_WORK') or os.path.join(ROOT, 'archer-fish', 'gates', 'g3_work')   # set G3_WORK to a new version folder (gates/g3_vNNN)
OUT = os.environ.get('G3_OUT') or os.path.join(HERE, 'out')
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py')
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
a = sys.argv[1:]; ONLY = set(a[a.index('--only') + 1].split(',')) if '--only' in a else {'build', 'turn', 'env', 'motion', 'sheet'}
STILL = '--still' in a; JOBS = 2                      # 6 GB card: two viewport instances at a time

def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
def vp(blend, out, extra):
    return subprocess.Popen([BL, os.path.join(WORK, blend), '--python', VP, '--', '--out', os.path.join(WORK, out), *extra],
                            stdout=open(os.path.join(WORK, out + '.log'), 'w'), stderr=subprocess.STDOUT)
def wipe(d):
    for p in glob.glob(os.path.join(WORK, d, 'f_*.jpg')): os.remove(p)
T = {}
if 'build' in ONLY:
    log('build scenes'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_gate3.py'), '--', WORK], stdout=lg, stderr=subprocess.STDOUT, check=True)
    if 'GATE3 BUILD DONE' not in open(os.path.join(WORK, 'build.log'), errors='ignore').read():   # Blender exits 0 on a Python error
        sys.exit('BUILD FAILED, see ' + os.path.join(WORK, 'build.log'))
    T['build_s'] = round(time.time() - t, 1); log('built in', T['build_s'], 's')
log('render'); t = time.time(); Q = []
if 'turn' in ONLY: wipe('turn'); Q.append(('turnaround.blend', 'turn', ['--frames', ','.join(str(f) for f in range(101, 124)), '--samples', '16']))
if 'env' in ONLY: wipe('env'); Q.append(('environment.blend', 'env', ['--frames', '90,91,92,93', '--samples', '16']))
if 'motion' in ONLY:
    fr = ['--frames', '60,112,119,200,290,301,305,312,321'] if STILL else []
    for c, blend in (('wide', 'motion.blend'), ('fish', 'motion_fish.blend'), ('fly', 'motion_fly.blend')):
        wipe('m_' + c); Q.append((blend, 'm_' + c, ['--camera', 'cam_' + c, '--samples', '8', *fr]))
running = []
while Q or running:
    while Q and len(running) < JOBS: job = Q.pop(0); running.append((job[1], vp(*job))); log('start', job[1])
    for nm, p in list(running):
        if p.poll() is not None: running.remove((nm, p)); log('done', nm, 'frames', len(glob.glob(os.path.join(WORK, nm, 'f_*.jpg'))))
    time.sleep(2)
T['render_s'] = round(time.time() - t, 1); log('rendered in', T['render_s'], 's')
for lg in glob.glob(os.path.join(WORK, '*.log')):
    for line in open(lg, errors='ignore'):
        if line.startswith('DONE'): T[os.path.basename(lg)] = line.strip()
if 'sheet' in ONLY:
    sys.path.insert(0, HERE); import make_sheets; make_sheets.main(WORK, OUT, STILL, FF)
json.dump(T, open(os.path.join(OUT, 'times.json'), 'w'), indent=1); log('GATE3 TIMES', T)
