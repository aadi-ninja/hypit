# Gate 3 on the render laptop, one command (GPU viewport renders, never the cloud):
#   python run_gate3.py [--only build,turn,env,motion,sheet] [--still]
# Layout on the laptop (paths are relative to the repo clone, so it works on any drive/user folder):
#   <renders>\blender\blender.exe, <renders>\ffmpeg\bin\ffmpeg.exe, <renders>\hypit (this repo), work -> <renders>\horned-lizard\gate3
# Deliverables -> <repo>/renders/horned-lizard/gate3/out (pushed).
import os, sys, subprocess, time, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.dirname(REPO)                          # the renders root: the first folder up that holds blender\blender.exe
while not os.path.exists(os.path.join(ROOT, 'blender', 'blender.exe')) and os.path.dirname(ROOT) != ROOT: ROOT = os.path.dirname(ROOT)
BL = os.path.join(ROOT, 'blender', 'blender.exe'); FF = os.path.join(ROOT, 'ffmpeg', 'bin', 'ffmpeg.exe')
WORK = os.environ.get('G3_WORK') or os.path.join(ROOT, 'horned-lizard', 'gate3')   # set G3_WORK to a new version folder (gates/g3_vNNN)
OUT = os.environ.get('G3_OUT') or os.path.join(HERE, 'out')
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py')
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
a = sys.argv[1:]; ONLY = set(a[a.index('--only') + 1].split(',')) if '--only' in a else {'build', 'turn', 'env', 'motion', 'sheet'}
STILL = '--still' in a; JOBS = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2                      # 6 GB card: two viewport instances at a time

def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
_NL = [0]
def vp(blend, out, extra):
    _NL[0] += 1
    return subprocess.Popen([BL, os.path.join(WORK, blend), '--python', VP, '--', '--out', os.path.join(WORK, out), *extra],
                            stdout=open(os.path.join(WORK, '%s_%d.log' % (out, _NL[0])), 'w'), stderr=subprocess.STDOUT)
def wipe(d):   # (the film motion test is never wiped: rendering skips frames already on disk)
    for p in glob.glob(os.path.join(WORK, d, 'f_*.jpg')): os.remove(p)
T = {}
if 'build' in ONLY:
    log('build scenes'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_gate3.py'), '--', WORK, 'turn,env'], stdout=lg, stderr=subprocess.STDOUT, check=True)
    if 'GATE3 BUILD DONE' not in open(os.path.join(WORK, 'build.log'), errors='ignore').read():   # Blender exits 0 on a Python error
        sys.exit('BUILD FAILED, see ' + os.path.join(WORK, 'build.log'))
    T['build_s'] = round(time.time() - t, 1); log('built in', T['build_s'], 's')
log('render'); t = time.time(); Q = []
if 'turn' in ONLY: wipe('turn'); Q.append(('turnaround.blend', 'turn', ['--frames', ','.join(str(f) for f in range(101, 134)), '--samples', '16']))
if 'env' in ONLY: wipe('env'); Q.append(('environment.blend', 'env', ['--frames', '90,91,92,93', '--samples', '16']))
SEG = [(14.6, 17.3), (17.3, 19.0), (22.6, 25.7), (25.7, 28.0), (30.8, 32.2), (43.0, 48.0), (52.3, 55.0), (60.0, 67.5), (72.8, 76.8)]   # v002: motion test = the film's action beats
MFR = sorted({f for a_, b_ in SEG for f in range(int(round(a_ * 30)) + 1, int(round(b_ * 30)) + 1)})
if 'motion' in ONLY:
    fd = os.path.join(WORK, 'film'); os.makedirs(fd, exist_ok=True)
    if not os.path.exists(os.path.join(fd, 'film.blend')):
        log('build film scene for the motion test'); t = time.time()
        with open(os.path.join(fd, 'build.log'), 'w') as lg:
            subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(REPO, 'renders', 'horned-lizard', 'final', 'build_film.py'), '--', fd], stdout=lg, stderr=subprocess.STDOUT)
        if 'FILM BUILD DONE' not in open(os.path.join(fd, 'build.log'), errors='ignore').read(): sys.exit('FILM BUILD FAILED, see ' + os.path.join(fd, 'build.log'))
        T['film_build_s'] = round(time.time() - t, 1)
    fr = MFR[::40] if STILL else MFR
    for k in range(JOBS): Q.append((os.path.join('film', 'film.blend'), 'mfilm', ['--samples', '8', '--pct', '50', '--frames', ','.join(map(str, fr[k::JOBS]))]))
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
    sys.path.insert(0, HERE); import make_sheets; make_sheets.main(WORK, OUT, STILL, FF, MFR)
json.dump(T, open(os.path.join(OUT, 'times.json'), 'w'), indent=1); log('GATE3 TIMES', T)
