# Gate 5 (30 s sample) on the render PC, one command (GPU viewport renders, never the cloud):
#   python run_film.py [--jobs 2]                 30 s sample, 60 fps
#   python run_film.py --full --fps30 [--jobs 2]  whole film (113.6 s) at 30 fps -> D:/renders/prairie-dogs/full, out_full
#   python run_film.py --full [--jobs 2]          whole film 60 fps (re-uses the 30 fps frames, renders the even ones)
# Builds D:/renders/prairie-dogs/gate5/film.blend, renders all frames (render_vp, N windows in parallel, restart-safe),
# runs the 2D post (captions, labels, audio mix) -> mp4, and copies the mp4 + key stills + review sheets to
# <repo>/renders/prairie-dogs/gate5/out (push that).
import os, sys, subprocess, time, glob, json, shutil
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
FULL = True; F30 = '--fps30' in sys.argv; STEP = 2 if F30 else 1
BL = r'D:\renders\blender\blender.exe'; WORK = 'D:/renders/prairie-dogs/' + ('full' if FULL else 'gate5'); FR = os.path.join(WORK, 'frames')
OUT = os.path.join(HERE, 'out_full' if FULL else 'out'); NAME = ('prairie_dogs_full' + ('30' if F30 else '60')) if FULL else 'prairie_dogs_sample30'
TOOLS = os.path.join(REPO, 'renders', 'beaver-v3', 'tools'); JOBS = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 2
for d in (WORK, FR, OUT, os.path.join(OUT, 'stills'), os.path.join(OUT, 'sheets')): os.makedirs(d, exist_ok=True)
os.environ['ETA_DIR'] = 'D:/renders/prairie-dogs'
PLAN = os.path.join(HERE, 'eta_plan_full.json' if FULL else 'eta_plan.json')
if FULL or not os.path.exists('D:/renders/prairie-dogs/eta_plan.json'): shutil.copy(PLAN, 'D:/renders/prairie-dogs/eta_plan.json')
RSTAGE = json.load(open(PLAN))['stages'][2]['name']
def stage(*x): subprocess.run([sys.executable, os.path.join(TOOLS, 'stage.py'), *x], check=False)
T = {}
stage(json.load(open(PLAN))['stages'][0]['name'], 'done')
BSTAGE = json.load(open(PLAN))['stages'][1]['name']; stage(BSTAGE); t = time.time()
with open(os.path.join(WORK, 'build.log'), 'w') as lg:
    subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_film.py'), '--', WORK] + (['--full'] if FULL else []), stdout=lg, stderr=subprocess.STDOUT, check=True)
T['build_s'] = round(time.time() - t, 1); stage(BSTAGE, 'done')
cues = json.load(open(os.path.join(WORK, 'cues.json'))); FPS = cues['fps']; NF = int(round(cues['end'] * FPS)) + 1
# motion-blur windows for render_vp (its own folder's shots.json): [centre, half-width, dist]
json.dump([dict(glide=[(g[0] + g[1]) / 2, (g[1] - g[0]) / 2, 2.0]) for g in cues['glides']], open(os.path.join(HERE, 'shots.json'), 'w'))
stage(RSTAGE); t = time.time()
cut = [1 + round(i * NF / JOBS) for i in range(JOBS)] + [NF + 1]; procs = []
for j in range(JOBS):
    lg = open(os.path.join(WORK, 'render_%d.log' % j), 'w')
    procs.append(subprocess.Popen([BL, os.path.join(WORK, 'film.blend'), '--python', os.path.join(HERE, 'render_vp.py'), '--',
                                   '--out', FR, '--range', str(cut[j] | 1 if STEP == 2 else cut[j]), str(cut[j + 1] - 1), '--step', str(STEP), '--samples', '12'], stdout=lg, stderr=subprocess.STDOUT))
    time.sleep(20)                                                     # stagger the window/GPU start-up
for p in procs: p.wait()
miss = [f for f in range(1, NF + 1, STEP) if not os.path.exists(os.path.join(FR, 'f_%05d.jpg' % f))]
if miss:                                                               # one retry pass for anything a window dropped
    print('re-rendering', len(miss), 'missing frames', flush=True)
    subprocess.run([BL, os.path.join(WORK, 'film.blend'), '--python', os.path.join(HERE, 'render_vp.py'), '--', '--out', FR,
                    '--frames', ','.join(map(str, miss)), '--samples', '12'], check=False)
if 'cloud' in cues:                                                    # the thought-cloud clip (dream coyote, second camera, half size)
    c0, c1 = int(round(cues['cloud'].get('clip0', cues['cloud']['t0']) * FPS)) + 1, int(round(cues['cloud']['t1'] * FPS)) + 1
    subprocess.run([BL, os.path.join(WORK, 'film.blend'), '--python', os.path.join(HERE, 'render_vp.py'), '--', '--out', os.path.join(WORK, 'frames_cloud'),
                    '--range', str(c0 | 1 if STEP == 2 else c0), str(c1), '--step', str(STEP), '--samples', '12', '--pct', '50', '--camera', 'cam_cloud'], check=False)
T['render_s'] = round(time.time() - t, 1); stage(RSTAGE, 'done')
stage('Captions + audio mix + mp4'); t = time.time()
MP4 = os.path.join(WORK, NAME + '.mp4')
subprocess.run([sys.executable, os.path.join(HERE, 'post_film.py'), FR, os.path.join(WORK, 'cues.json'), MP4] + (['--fps30'] if F30 else []), check=True)
KEY = [int(s * FPS) + 1 for s in (1.0, 4.0, 9.0, 12.7, 14.0, 15.9, 18.0, 19.2, 20.5, 21.25, 21.9, 23.0, 25.0, 27.8, 28.6, 29.8)]
if FULL: KEY = [int(s * FPS) + 1 for s in (0.2, 0.5, 1.2, 2.0, 3.5, 5.0, 7.0, 10.0, 12.5, 13.4, 15.8, 16.6, 18.0, 20.5, 23.0, 25.0, 27.8, 29.8, 31.0, 33.5, 36.0, 37.8, 39.0, 41.5,
                                           42.5, 44.0, 48.5, 53.0, 58.0, 61.8, 65.0, 69.0, 71.8, 75.0, 79.5, 80.8, 82.0, 84.0, 86.8, 88.2, 93.0, 95.0, 98.0,
                                           103.0, 107.0, 111.0, 113.2)]
KEY = [k | 1 if STEP == 2 else k for k in KEY]
subprocess.run([sys.executable, os.path.join(HERE, 'post_film.py'), FR, os.path.join(WORK, 'cues.json'), MP4,
                '--still', ','.join(map(str, KEY)), '--stills', os.path.join(OUT, 'stills')], check=True)
# review sheets: every 10th frame, 6x4 per sheet (raw renders, no overlay)
FS = list(range(1, NF + 1, 10)); per = 24; tw, th = 216, 384                  # all odd: fine for the 30 fps run too
for s in range(0, len(FS), per):
    sh = Image.new('RGB', (6 * tw, 4 * th), (0, 0, 0))
    for k, f in enumerate(FS[s:s + per]):
        sh.paste(Image.open(os.path.join(FR, 'f_%05d.jpg' % f)).convert('RGB').resize((tw, th)), ((k % 6) * tw, (k // 6) * th))
    sh.save(os.path.join(OUT, 'sheets', 'sheet_%02d_f%05d.jpg' % (s // per, FS[s])), quality=80)
shutil.copy(MP4, os.path.join(OUT, NAME + '.mp4')); shutil.copy(os.path.join(WORK, 'cues.json'), os.path.join(OUT, 'cues.json'))
T['post_s'] = round(time.time() - t, 1); stage('Captions + audio mix + mp4', 'done'); stage('Frame check + send')
json.dump(T, open(os.path.join(OUT, 'times.json'), 'w'), indent=1); print('GATE5 TIMES', T)
