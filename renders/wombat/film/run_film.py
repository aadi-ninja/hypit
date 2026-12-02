# The wombat vs dingo film on the render laptop, one command (GPU viewport renders, never the cloud):
#   python run_film.py [--only build,board,animatic,film,post] [--step 2]
# FILM_WORK = work folder on D: (default <renders>\porcupine-leopard\film\work), FILM_OUT = deliverables (pushed).
# --step 2 renders every 2nd frame of the 60 fps timeline = the 30 fps cut. Frames are kept, so a restart resumes.
import os, sys, subprocess, time, glob, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.dirname(REPO)
while not os.path.exists(os.path.join(ROOT, 'blender', 'blender.exe')) and os.path.dirname(ROOT) != ROOT: ROOT = os.path.dirname(ROOT)
BL = os.path.join(ROOT, 'blender', 'blender.exe'); FF = os.path.join(ROOT, 'ffmpeg', 'bin', 'ffmpeg.exe')
if not os.path.exists(FF): FF = 'ffmpeg'
WORK = os.environ.get('FILM_WORK') or os.path.join(ROOT, 'wombat', 'film', 'work')
OUT = os.environ.get('FILM_OUT') or os.path.join(HERE, 'out')
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
a = sys.argv[1:]; ONLY = set(a[a.index('--only') + 1].split(',')) if '--only' in a else {'build', 'board', 'animatic', 'film', 'post'}
STEP = int(a[a.index('--step') + 1]) if '--step' in a else 2; JOBS = 2
VP = os.path.join(HERE, 'render_vp.py'); BLEND = os.path.join(WORK, 'film.blend')
def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
def vp(out, extra, tag):
    return subprocess.Popen([BL, BLEND, '--python', VP, '--', '--out', os.path.join(WORK, out), *extra],
                            stdout=open(os.path.join(WORK, tag + '.log'), 'w'), stderr=subprocess.STDOUT)
T = {}
if 'build' in ONLY:
    log('build film.blend'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_film.py'), '--', WORK], stdout=lg, stderr=subprocess.STDOUT, check=True)
    if 'FILM BUILD DONE' not in open(os.path.join(WORK, 'build.log'), errors='ignore').read(): sys.exit('BUILD FAILED, see ' + os.path.join(WORK, 'build.log'))
    T['build_s'] = round(time.time() - t, 1); log('built in', T['build_s'], 's')
SH = json.load(open(os.path.join(WORK, 'shots.json'))); NF = SH['nf']
if 'board' in ONLY:
    log('storyboard frames'); t = time.time()
    p = vp('board', ['--frames', ','.join(str(f) for f in SH['board']), '--samples', '16'], 'board'); p.wait()
    T['board_s'] = round(time.time() - t, 1)
    os.makedirs(os.path.join(OUT, 'board'), exist_ok=True)
    for f in SH['board']:
        src = os.path.join(WORK, 'board', 'f_%05d.jpg' % f)
        if os.path.exists(src): shutil.copy(src, os.path.join(OUT, 'board', 'board_%05d_t%05.1f.jpg' % (f, (f - 1) / 60)))
    log('board done', T['board_s'], 's')
if 'animatic' in ONLY:
    log('animatic'); subprocess.run([sys.executable, os.path.join(HERE, 'post_film.py'), '--work', WORK, '--frames', os.path.join(WORK, 'board'), '--animatic',
                                     '--ffmpeg', FF, '--out', os.path.join(OUT, 'animatic.mp4')], check=True)
if 'film' in ONLY:
    log('render film, every %d frame(s), %d frames' % (STEP, len(range(1, NF + 1, STEP)))); t = time.time()
    half = (NF // 2) | 1                                  # odd split point keeps both halves on the same every-2nd-frame grid
    if int(os.environ.get('FILM_JOBS', '2')) == 1:      # low-RAM rule: one Blender at a time
        jobs = [vp('frames', ['--range', '1', str(NF), '--step', str(STEP), '--samples', '12'], 'film_a')]
    else:
        jobs = [vp('frames', ['--range', '1', str(half - 1), '--step', str(STEP), '--samples', '12'], 'film_a'),
                vp('frames', ['--range', str(half), str(NF), '--step', str(STEP), '--samples', '12'], 'film_b')]
    while any(j.poll() is None for j in jobs):
        time.sleep(30); n = len(glob.glob(os.path.join(WORK, 'frames', 'f_*.jpg'))); el = time.time() - t
        log('frames %d / %d  (%.0f s)' % (n, len(range(1, NF + 1, STEP)), el))
    T['film_render_s'] = round(time.time() - t, 1); log('film rendered in', T['film_render_s'], 's')
if 'post' in ONLY:
    log('post + mix'); t = time.time()
    subprocess.run([sys.executable, os.path.join(HERE, 'post_film.py'), '--work', WORK, '--frames', os.path.join(WORK, 'frames'), '--ffmpeg', FF,
                    '--fps', str(60 // STEP), '--out', os.path.join(OUT, 'wombat_dingo_%dfps.mp4' % (60 // STEP))], check=True)
    T['post_s'] = round(time.time() - t, 1)
    subprocess.run([sys.executable, os.path.join(HERE, 'post_film.py'), '--work', WORK, '--frames', os.path.join(WORK, 'frames'),
                    '--still', ','.join(str(f) for f in SH['board'] if (f - 1) % STEP == 0)], check=False)
json.dump(T, open(os.path.join(OUT, 'times.json'), 'w'), indent=1); log('FILM TIMES', T)
