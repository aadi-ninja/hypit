# Gate 4 on the render PC, one command (GPU viewport renders, never the cloud):
#   python run_story.py
# Builds D:/renders/prairie-dogs/gate4/storyboard.blend, renders the 27 beat frames, copies them + shots.json
# to <repo>/renders/prairie-dogs/gate4/out (push that). Overlay/animatic is done in the cloud from those files.
import os, sys, subprocess, time, glob, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
BL = r'D:\renders\blender\blender.exe'; WORK = 'D:/renders/prairie-dogs/gate4'; OUT = os.path.join(HERE, 'out')
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py'); TOOLS = os.path.join(REPO, 'renders', 'beaver-v3', 'tools')
os.makedirs(WORK, exist_ok=True); os.makedirs(os.path.join(OUT, 'sb'), exist_ok=True)
os.environ['ETA_DIR'] = 'D:/renders/prairie-dogs'
def stage(*x): subprocess.run([sys.executable, os.path.join(TOOLS, 'stage.py'), *x], check=False)
T = {}
stage('Write storyboard kit (cloud)', 'done')
stage('Build storyboard on PC'); t = time.time()
with open(os.path.join(WORK, 'build.log'), 'w') as lg:
    subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_story.py'), '--', WORK], stdout=lg, stderr=subprocess.STDOUT, check=True)
T['build_s'] = round(time.time() - t, 1); stage('Build storyboard on PC', 'done')
shots = json.load(open(os.path.join(WORK, 'shots.json'))); RF = [s['frame'] for s in shots]
stage('Render 27 beat frames'); t = time.time()
for p in glob.glob(os.path.join(WORK, 'sb', 'f_*.jpg')): os.remove(p)
with open(os.path.join(WORK, 'sb.log'), 'w') as lg:
    subprocess.run([BL, os.path.join(WORK, 'storyboard.blend'), '--python', VP, '--', '--out', os.path.join(WORK, 'sb'),
                    '--frames', ','.join(map(str, RF)), '--samples', '16'], stdout=lg, stderr=subprocess.STDOUT, check=True)
T['render_s'] = round(time.time() - t, 1); stage('Render 27 beat frames', 'done')
for s in shots:
    shutil.copy(os.path.join(WORK, 'sb', 'f_%05d.jpg' % s['frame']), os.path.join(OUT, 'sb', 'beat_%02d.jpg' % s['n']))
shutil.copy(os.path.join(WORK, 'shots.json'), os.path.join(OUT, 'shots.json'))
stage('Overlay + animatic + review')
json.dump(T, open(os.path.join(OUT, 'times.json'), 'w'), indent=1); print('GATE4 TIMES', T)
