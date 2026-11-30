# Gate 4 on the render laptop, one command (GPU viewport renders, never the cloud):
#   python run_story.py [--no-build] [--no-check]
# Builds <renders>/mountain-goats/gate4/storyboard.blend, renders the 25 beat frames (1080x1920), runs check_all on each
# beat's posed window, copies beat_NN.jpg + shots.json + times.json + check report to <repo>/renders/mountain-goats/gate4/out.
# The 2D overlay and the animatic are done in the cloud from those files.
import os, sys, subprocess, time, glob, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..')); ROOT = os.path.dirname(REPO)
BL = os.path.join(ROOT, 'blender', 'blender.exe'); WORK = os.path.join(ROOT, 'mountain-goats', 'gate4'); OUT = os.path.join(HERE, 'out')
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py'); CHK = os.path.join(REPO, 'renders', 'library', 'checks', 'check_all.py')
os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(OUT, 'sb'), exist_ok=True)
a = sys.argv[1:]; T = {}
def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
if '--no-build' not in a:
    log('build'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_story.py'), '--', WORK], stdout=lg, stderr=subprocess.STDOUT)
    if 'STORY BUILD DONE' not in open(os.path.join(WORK, 'build.log'), errors='ignore').read(): sys.exit('BUILD FAILED, see build.log')
    T['build_s'] = round(time.time() - t, 1)
sj = json.load(open(os.path.join(WORK, 'shots.json'))); RF = [s['frame'] for s in sj['beats']]
log('render'); t = time.time()
for p in glob.glob(os.path.join(WORK, 'sb', 'f_*.jpg')): os.remove(p)
with open(os.path.join(WORK, 'sb.log'), 'w') as lg:
    subprocess.run([BL, os.path.join(WORK, 'storyboard.blend'), '--python', VP, '--', '--out', os.path.join(WORK, 'sb'),
                    '--frames', ','.join(map(str, RF)), '--samples', '16'], stdout=lg, stderr=subprocess.STDOUT)
T['render_s'] = round(time.time() - t, 1)
for line in open(os.path.join(WORK, 'sb.log'), errors='ignore'):
    if line.startswith('DONE'): T['render'] = line.strip()
for s in sj['beats']:
    shutil.copy(os.path.join(WORK, 'sb', 'f_%05d.jpg' % s['frame']), os.path.join(OUT, 'sb', 'beat_%02d.jpg' % s['n']))
shutil.copy(os.path.join(WORK, 'shots.json'), os.path.join(OUT, 'shots.json'))
if '--no-check' not in a:
    log('check_all per beat'); t = time.time(); rep = {}
    for s in sj['beats']:
        d = os.path.join(WORK, 'chk', '%02d' % s['n']); os.makedirs(d, exist_ok=True)
        subprocess.run([sys.executable, CHK, os.path.join(WORK, 'storyboard.blend'), '--range', str(s['frame'] - 29), str(s['frame']), '--jobs', '1',
                        '--out', d, '--blender', BL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        r = json.load(open(os.path.join(d, 'check_report.json'))); rep[s['n']] = dict(ok=r['ok'], counts={k: v for k, v in r['counts'].items() if v}, fails={k: v[:4] for k, v in r['fails'].items() if v})
        log('beat', s['n'], 'PASS' if r['ok'] else 'FAIL %s' % rep[s['n']]['counts'])
    T['check_s'] = round(time.time() - t, 1); json.dump(rep, open(os.path.join(OUT, 'check_report.json'), 'w'), indent=1)
json.dump(T, open(os.path.join(OUT, 'times.json'), 'w'), indent=1); log('GATE4 TIMES', T)
