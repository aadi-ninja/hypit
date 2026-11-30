# The film on the render laptop (GPU viewport renders, never the cloud):
#   python run_film.py build | check | render [--jobs 2] | encode | all
# Work dir <renders>/mountain-goats/final (film.blend, frames60/, film30/); deliverables -> <repo>/renders/mountain-goats/final/out.
# 30 fps = every other 60 fps frame (f30 = (f60+1)/2). Rendering skips frames already on disk, so it is safe to restart.
# While rendering, a keep-awake helper (SetThreadExecutionState, ends with this process) stops the laptop sleeping; power
# settings are not touched.
import os, sys, subprocess, time, glob, json, shutil, ctypes, threading
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..')); ROOT = os.path.dirname(REPO)
BL = os.path.join(ROOT, 'blender', 'blender.exe'); FF = os.path.join(ROOT, 'ffmpeg', 'bin', 'ffmpeg.exe')
WORK = os.path.join(ROOT, 'mountain-goats', 'final'); OUT = os.path.join(HERE, 'out')
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py'); CHK = os.path.join(REPO, 'renders', 'library', 'checks', 'check_all.py')
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
a = sys.argv[1:] or ['all']; JOBS = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
TF = os.path.join(OUT, 'times.json'); T = json.load(open(TF)) if os.path.exists(TF) else {}
def awake(on):
    if os.name == 'nt': ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if on else 0))   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
if 'build' in a or 'all' in a:
    log('build'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_film.py'), '--', WORK], stdout=lg, stderr=subprocess.STDOUT)
    if 'FILM BUILD DONE' not in open(os.path.join(WORK, 'build.log'), errors='ignore').read(): sys.exit('BUILD FAILED, see build.log')
    T['build_s'] = round(time.time() - t, 1)
if 'check' in a or 'all' in a:
    log('check_all (whole film)'); t = time.time()
    subprocess.run([sys.executable, CHK, os.path.join(WORK, 'film.blend'), '--jobs', '4', '--out', os.path.join(WORK, 'chk'), '--blender', BL])
    T['check_s'] = round(time.time() - t, 1); shutil.copy(os.path.join(WORK, 'chk', 'check_report.txt'), os.path.join(OUT, 'check_report.txt'))
if 'render' in a or 'all' in a:
    meta = json.load(open(os.path.join(WORK, 'film_meta.json'))); NF = round(meta['vo_end'] * 60) + 1
    fr = [f for f in range(1, NF + 1, 2) if not os.path.exists(os.path.join(WORK, 'frames60', 'f_%05d.jpg' % f))]
    log('render', len(fr), 'frames'); t = time.time(); awake(True)
    try:
        parts = [fr[i::JOBS] for i in range(JOBS)]; procs = []
        for k, p in enumerate(parts):
            if not p: continue
            procs.append(subprocess.Popen([BL, os.path.join(WORK, 'film.blend'), '--python', VP, '--', '--out', os.path.join(WORK, 'frames60'),
                                           '--frames', ','.join(map(str, p)), '--samples', '12'], stdout=open(os.path.join(WORK, 'render_%d.log' % k), 'w'), stderr=subprocess.STDOUT))
        for p in procs: p.wait()
    finally: awake(False)
    T['render_s'] = round(time.time() - t, 1); T['frames_rendered'] = len(fr)
    if fr: T['s_per_frame_wall'] = round(T['render_s'] / len(fr), 2)
if 'encode' in a or 'all' in a:
    meta = json.load(open(os.path.join(WORK, 'film_meta.json'))); NF = round(meta['vo_end'] * 60) + 1
    d30 = os.path.join(WORK, 'film30'); os.makedirs(d30, exist_ok=True)
    for f in range(1, NF + 1, 2):
        src = os.path.join(WORK, 'frames60', 'f_%05d.jpg' % f); dst = os.path.join(d30, 'f_%05d.jpg' % ((f + 1) // 2))
        if os.path.exists(src): shutil.copyfile(src, dst)
    subprocess.run([FF, '-loglevel', 'error', '-y', '-framerate', '30', '-i', os.path.join(d30, 'f_%05d.jpg'), '-c:v', 'libx264', '-crf', '16',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(OUT, 'film_30fps.mp4')], check=True)
    log('encoded', os.path.join(OUT, 'film_30fps.mp4'))
json.dump(T, open(TF, 'w'), indent=1); log('FILM TIMES', T)
