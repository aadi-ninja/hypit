# Gate 3 on the render PC, one command (GPU viewport renders, never the cloud):
#   python run_gate3.py [--only build,turn,env,motion,sheet] [--still]
# Work dir D:/renders/prairie-dogs/gate3 (blends + frames); deliverables -> <repo>/renders/prairie-dogs/gate3/out (pushed).
# Updates the live ETA window (ETA_DIR = D:/renders/prairie-dogs) as it goes.
import os, sys, subprocess, time, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
BL = r'D:\renders\blender\blender.exe'; WORK = 'D:/renders/prairie-dogs/gate3'; OUT = os.path.join(HERE, 'out')
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py'); TOOLS = os.path.join(REPO, 'renders', 'beaver-v3', 'tools')
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
os.environ['ETA_DIR'] = 'D:/renders/prairie-dogs'
a = sys.argv[1:]; ONLY = set(a[a.index('--only') + 1].split(',')) if '--only' in a else {'build', 'turn', 'env', 'motion', 'sheet'}
STILL = '--still' in a

def stage(*x): subprocess.run([sys.executable, os.path.join(TOOLS, 'stage.py'), *x], check=False)
def vp(blend, out, extra):
    return subprocess.Popen([BL, os.path.join(WORK, blend), '--python', VP, '--', '--out', os.path.join(WORK, out), *extra],
                            stdout=open(os.path.join(WORK, out + '.log'), 'w'), stderr=subprocess.STDOUT)
def wipe(d):
    for p in glob.glob(os.path.join(WORK, d, 'f_*.jpg')): os.remove(p)
T = {}
if 'build' in ONLY:
    stage('Build scenes on PC'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_gate3.py'), '--', WORK], stdout=lg, stderr=subprocess.STDOUT, check=True)
    T['build_s'] = round(time.time() - t, 1); stage('Build scenes on PC', 'done')
stage('Render stills + clips'); t = time.time(); P = []
if 'turn' in ONLY: wipe('turn'); P.append(vp('turnaround.blend', 'turn', ['--frames', ','.join(str(f) for f in range(101, 127)), '--samples', '16']))
if 'env' in ONLY: wipe('env'); P.append(vp('environment.blend', 'env', ['--frames', '90,91', '--samples', '16']))
if 'motion' in ONLY:
    fr = ['--frames', '45,200,300,450,560,620'] if STILL else []
    for c in ('pd', 'coy'): wipe('m_' + c); P.append(vp('motion.blend', 'm_' + c, ['--camera', 'cam_' + c, '--samples', '8', *fr]))
for p in P: p.wait()
T['render_s'] = round(time.time() - t, 1); stage('Render stills + clips', 'done')
for lg in glob.glob(os.path.join(WORK, '*.log')):
    for line in open(lg, errors='ignore'):
        if line.startswith('DONE'): T[os.path.basename(lg)] = line.strip()
if 'sheet' in ONLY:
    stage('Sheets + push'); sys.path.insert(0, HERE); import make_sheets; make_sheets.main(WORK, OUT, STILL)
json.dump(T, open(os.path.join(OUT, 'times.json'), 'w'), indent=1); print('GATE3 TIMES', T)
