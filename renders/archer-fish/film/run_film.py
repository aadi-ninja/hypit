# Archer fish film on the render laptop (GPU viewport renders; the cloud only builds and checks):
#   python run_film.py build | check | render [--jobs 2] [--chunk 150] [--frames A-B] [--samples 12] | encode | all
# Work dir: FILM_WORK or <renders>\archer-fish\film (film.blend, frames30\). Deliverables -> <repo>\renders\archer-fish\film\out.
# The laptop is shared with other films: renders go in small chunks, and before each chunk the GPU memory and RAM are checked;
# a chunk starts only with ~15% headroom (else it waits). Rendering skips frames already on disk, so it is safe to stop and restart.
import os, sys, subprocess, time, glob, json, shutil, ctypes
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.dirname(REPO)
while not os.path.exists(os.path.join(ROOT, 'blender', 'blender.exe')) and os.path.dirname(ROOT) != ROOT: ROOT = os.path.dirname(ROOT)
BL = os.path.join(ROOT, 'blender', 'blender.exe'); FF = os.path.join(ROOT, 'ffmpeg', 'bin', 'ffmpeg.exe')
WORK = os.environ.get('FILM_WORK') or os.path.join(ROOT, 'archer-fish', 'film'); OUT = os.environ.get('FILM_OUT') or os.path.join(HERE, 'out')
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py'); CHK = os.path.join(REPO, 'renders', 'library', 'checks', 'check_all.py')
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
a = sys.argv[1:] or ['all']
def opt(k, d): return type(d)(a[a.index(k) + 1]) if k in a else d
JOBS = opt('--jobs', 2); CHUNK = opt('--chunk', 150); SAMPLES = opt('--samples', 12); HEAD = opt('--headroom', 0.15)
def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
TF = os.path.join(OUT, 'times.json'); T = json.load(open(TF)) if os.path.exists(TF) else {}
def awake(on):
    if os.name == 'nt': ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if on else 0))
def headroom():
    """(gpu_free_frac, ram_free_frac); 1.0 when it cannot be read"""
    g = r = 1.0
    try:
        o = subprocess.run(['nvidia-smi', '--query-gpu=memory.used,memory.total', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout
        u, t = [float(x) for x in o.strip().splitlines()[0].split(',')]; g = 1 - u / t
    except Exception: pass
    try:
        class MS(ctypes.Structure):
            _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong)] + [('x%d' % i, ctypes.c_ulonglong) for i in range(5)]
        m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); r = m.avail / m.tot
    except Exception: pass
    return g, r
def wait_room(need_gpu):
    t0 = time.time()
    while True:
        g, r = headroom()
        if g >= need_gpu and r >= HEAD: return g, r
        if time.time() - t0 > 1800: log('still no headroom after 30 min (gpu %.0f%% ram %.0f%% free), starting one job anyway' % (g * 100, r * 100)); return g, r
        log('waiting for headroom: gpu %.0f%% ram %.0f%% free' % (g * 100, r * 100)); time.sleep(60)
if 'build' in a or 'all' in a:
    log('build'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'build_film.py'), '--', WORK], stdout=lg, stderr=subprocess.STDOUT)
    if 'FILM BUILD DONE' not in open(os.path.join(WORK, 'build.log'), errors='ignore').read(): sys.exit('BUILD FAILED, see build.log')
    T['build_s'] = round(time.time() - t, 1)
    for f in ('film_meta.json', 'anchors.json', 'sfx_events.json'): shutil.copy(os.path.join(WORK, f), os.path.join(OUT, f))
if 'check' in a:
    log('check_all'); t = time.time()
    subprocess.run([sys.executable, CHK, os.path.join(WORK, 'film.blend'), '--jobs', '2', '--out', os.path.join(WORK, 'chk'), '--blender', BL])
    T['check_s'] = round(time.time() - t, 1); shutil.copy(os.path.join(WORK, 'chk', 'check_report.txt'), os.path.join(OUT, 'check_report.txt'))
if 'render' in a or 'all' in a:
    meta = json.load(open(os.path.join(WORK, 'film_meta.json'))); NF = meta['frames']
    lo, hi = (int(x) for x in opt('--frames', '1-%d' % NF).split('-'))
    want = [s['mid'] for s in meta['shots']] if '--storyboard' in a else range(lo, hi + 1)   # Gate 4: one frame per shot
    D = os.path.join(WORK, 'storyboard' if '--storyboard' in a else 'frames30'); os.makedirs(D, exist_ok=True)
    todo = [f for f in want if not os.path.exists(os.path.join(D, 'f_%05d.jpg' % f))]
    chunks = [todo[i:i + CHUNK] for i in range(0, len(todo), CHUNK)]
    log('render', len(todo), 'frames in', len(chunks), 'chunks'); t = time.time(); awake(True); running = []
    try:
        while chunks or running:
            for c in list(running):
                if c[1].poll() is not None: running.remove(c); log('chunk done', c[0], 'frames on disk', len(glob.glob(os.path.join(D, 'f_*.jpg'))))
            if chunks and len(running) < JOBS:
                g, r = wait_room(HEAD + 0.12 if running else HEAD)      # a second instance needs ~0.7 GB more VRAM
                ch = chunks.pop(0); nm = '%05d-%05d' % (ch[0], ch[-1])
                running.append((nm, subprocess.Popen([BL, os.path.join(WORK, 'film.blend'), '--python', VP, '--', '--out', D, '--frames', ','.join(map(str, ch)),
                                '--samples', str(SAMPLES)], stdout=open(os.path.join(WORK, 'render_%s.log' % nm), 'w'), stderr=subprocess.STDOUT)))
                log('start chunk', nm, '(gpu %.0f%% ram %.0f%% free)' % (g * 100, r * 100)); time.sleep(20)
            time.sleep(3)
    finally: awake(False)
    T['render_s'] = round(time.time() - t, 1); T['frames_rendered'] = len(todo)
    if todo: T['s_per_frame_wall'] = round(T['render_s'] / len(todo), 2)
if '--storyboard' in a:
    sb = os.path.join(OUT, 'storyboard'); os.makedirs(sb, exist_ok=True)
    for f in glob.glob(os.path.join(WORK, 'storyboard', 'f_*.jpg')): shutil.copy(f, sb)
if ('encode' in a or 'all' in a) and '--storyboard' not in a:
    D = os.path.join(WORK, 'frames30'); meta = json.load(open(os.path.join(WORK, 'film_meta.json')))
    miss = [f for f in range(1, meta['frames'] + 1) if not os.path.exists(os.path.join(D, 'f_%05d.jpg' % f))]
    if miss: sys.exit('MISSING %d frames, e.g. %s' % (len(miss), miss[:10]))
    subprocess.run([FF, '-loglevel', 'error', '-y', '-framerate', '30', '-i', os.path.join(D, 'f_%05d.jpg'), '-c:v', 'libx264', '-crf', '19',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(OUT, 'film_30fps.mp4')], check=True)
    log('encoded', os.path.join(OUT, 'film_30fps.mp4'))
json.dump(T, open(TF, 'w'), indent=1); log('FILM TIMES', T)
