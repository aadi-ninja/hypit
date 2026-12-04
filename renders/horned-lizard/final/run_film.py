# Horned lizard film on the render laptop (GPU viewport renders; the cloud only builds and checks).
#   set FILM_WORK=D:\renders\horned-lizard\gates\g4_v001        (a new version folder per gate version; never reused)
#   python run_film.py build | story | draft | full | post | preview | check     (any order/combination; e.g. "build story draft post preview")
#     build   -> WORK/film.blend (+ film_meta.json, anchors.json, sfx_events.json)
#     story   -> one full-res frame per beat (33) -> out/<tag>/sb/beat_NN.jpg          (Gate 4 storyboard)
#     draft   -> every frame at 50% size, 4 samples -> WORK/draft30 -> WORK/draft_30fps.mp4   (Gate 4 animatic)
#     full    -> every frame 1080x1920, 12 samples -> WORK/frames30 -> WORK/film_30fps.mp4    (Gate 5)
#     post    -> captions + CAMOUFLAGE label + VO/music/SFX on the newest of film/draft -> WORK/<name>_final.mp4
#     preview -> 720p phone copy under 28 MB -> out/<tag>/preview.mp4 (pushed), plus times.json
#     check   -> check_all.py over the whole film -> out/<tag>/check_report.txt
#   --jobs N  viewport instances at once (default 2; check GPU memory first when other films are rendering)
# Rendering skips frames already on disk, so it is safe to stop and restart.
import os, sys, subprocess, time, glob, json, shutil, ctypes
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.dirname(REPO)
while not os.path.exists(os.path.join(ROOT, 'blender', 'blender.exe')) and os.path.dirname(ROOT) != ROOT: ROOT = os.path.dirname(ROOT)
BL = os.path.join(ROOT, 'blender', 'blender.exe'); FF = os.path.join(ROOT, 'ffmpeg', 'bin', 'ffmpeg.exe')
WORK = os.environ.get('FILM_WORK') or sys.exit('set FILM_WORK to this version folder, e.g. D:\\renders\\horned-lizard\\gates\\g4_v001')
TAG = os.path.basename(os.path.normpath(WORK)); OUT = os.path.join(HERE, 'out', TAG)
VP = os.path.join(REPO, 'renders', 'beaver-v3', 'final', 'render_vp.py'); CHK = os.path.join(REPO, 'renders', 'library', 'checks', 'check_all.py')
MUSIC = os.path.join(ROOT, 'library', 'audio', 'crystal_skies_sped_up.mp3')
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
BUILD = os.environ.get('FILM_BUILD', 'build_film.py'); POST = os.environ.get('FILM_POST', 'post.py')   # v005: FILM_BUILD=build_v005.py FILM_POST=post_v005.py
POST_ARGS = os.environ.get('FILM_POST_ARGS', '').split('|') if os.environ.get('FILM_POST_ARGS') else []      # extra post args, '|'-separated (e.g. --tease|DIR)
a = sys.argv[1:]; JOBS = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
TF = os.path.join(OUT, 'times.json'); T = json.load(open(TF)) if os.path.exists(TF) else {}
def save_t(): json.dump(T, open(TF, 'w'), indent=1)
def awake(on):
    if os.name == 'nt': ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if on else 0))
def meta(): return json.load(open(os.path.join(WORK, 'film_meta.json')))
def render(frames, out, samples, pct, tag):
    fr = [f for f in frames if not os.path.exists(os.path.join(WORK, out, 'f_%05d.jpg' % f))]
    log('render', tag, len(fr), 'frames,', JOBS, 'jobs'); t = time.time(); awake(True)
    try:
        procs = []
        for k in range(JOBS):
            p = fr[k::JOBS]
            if p: procs.append(subprocess.Popen([BL, os.path.join(WORK, 'film.blend'), '--python', VP, '--', '--out', os.path.join(WORK, out), '--frames', ','.join(map(str, p)),
                                                 '--samples', str(samples), '--pct', str(pct)], stdout=open(os.path.join(WORK, '%s_%d.log' % (out, k)), 'w'), stderr=subprocess.STDOUT))
        for p in procs: p.wait()
    finally: awake(False)
    T[tag + '_s'] = round(time.time() - t, 1); T[tag + '_frames'] = len(fr)
    if fr: T[tag + '_s_per_frame_wall'] = round(T[tag + '_s'] / len(fr), 2)
    miss = [f for f in frames if not os.path.exists(os.path.join(WORK, out, 'f_%05d.jpg' % f))]
    if miss: sys.exit('%d frames missing in %s (first %s): see %s_*.log' % (len(miss), out, miss[:5], out))
    save_t()
FPS_OUT = int(os.environ.get('FILM_FPS', '30'))                 # v007: FILM_FPS=60 renders the time-remapped blend (frames 2 .. 2*NF+1) into frames60
def encode(src, mp4, start=1):
    subprocess.run([FF, '-loglevel', 'error', '-y', '-framerate', str(FPS_OUT if src == 'frames60' else 30), '-start_number', str(start), '-i', os.path.join(WORK, src, 'f_%05d.jpg'), '-c:v', 'libx264', '-crf', '16',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(WORK, mp4)], check=True); log('encoded', mp4)
if 'build' in a:
    log('build'); t = time.time()
    with open(os.path.join(WORK, 'build.log'), 'w') as lg:
        subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, BUILD), '--', WORK], stdout=lg, stderr=subprocess.STDOUT)
    if 'FILM BUILD DONE' not in open(os.path.join(WORK, 'build.log'), errors='ignore').read(): sys.exit('BUILD FAILED, see ' + os.path.join(WORK, 'build.log'))
    T['build_s'] = round(time.time() - t, 1); save_t()
    for n in ('film_meta.json', 'anchors.json', 'sfx_events.json'): shutil.copy(os.path.join(WORK, n), os.path.join(OUT, n))
if 'story' in a:
    m = meta(); render([b['frame'] for b in m['beats']], 'sb', 16, 100, 'story'); os.makedirs(os.path.join(OUT, 'sb'), exist_ok=True)
    for b in m['beats']: shutil.copy(os.path.join(WORK, 'sb', 'f_%05d.jpg' % b['frame']), os.path.join(OUT, 'sb', 'beat_%02d.jpg' % b['n']))
if 'draft' in a:
    m = meta(); render(list(range(1, m['nf'] + 1)), 'draft30', 4, 50, 'draft'); encode('draft30', 'draft_30fps.mp4')
if 'full' in a:
    m = meta()
    if FPS_OUT == 60: a0, a1 = m['f60']; render(list(range(a0, a1 + 1)), 'frames60', 12, 100, 'full'); encode('frames60', 'film_60fps.mp4', start=a0)
    else: render(list(range(1, m['nf'] + 1)), 'frames30', 12, 100, 'full'); encode('frames30', 'film_30fps.mp4')
if 'post' in a:
    src = next(n for n in (('film_60fps.mp4',) if FPS_OUT == 60 else ()) + ('film_30fps.mp4', 'draft_30fps.mp4') if os.path.exists(os.path.join(WORK, n)))
    dst = os.path.join(WORK, src.split('_')[0] + '_final.mp4'); log('post', src, '->', dst); t = time.time()
    subprocess.run([sys.executable, os.path.join(HERE, POST), os.path.join(WORK, src), dst, '--meta', WORK, '--ffmpeg', FF, '--music', MUSIC, '--fps', '60' if '60fps' in src else '30'] + POST_ARGS, check=True)
    T['post_s'] = round(time.time() - t, 1); T['music'] = os.path.exists(MUSIC); save_t()
if 'preview' in a:
    fin = [p for p in (os.path.join(WORK, 'film_final.mp4'), os.path.join(WORK, 'draft_final.mp4')) if os.path.exists(p)][0]
    pv = os.path.join(OUT, 'preview.mp4')
    subprocess.run([FF, '-loglevel', 'error', '-y', '-i', fin, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-maxrate', '2400k', '-bufsize', '4800k',
                    '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', pv], check=True)
    T['preview_mb'] = round(os.path.getsize(pv) / 1e6, 1); T['preview_from'] = fin; save_t(); log('preview', pv, T['preview_mb'], 'MB')
if 'check' in a:
    log('check_all (whole film)'); t = time.time()
    subprocess.run([sys.executable, CHK, os.path.join(WORK, 'film.blend'), '--jobs', '4', '--out', os.path.join(WORK, 'chk'), '--blender', BL])
    T['check_s'] = round(time.time() - t, 1); save_t()
    for n in ('check_report.txt', 'check_report.json'):
        if os.path.exists(os.path.join(WORK, 'chk', n)): shutil.copy(os.path.join(WORK, 'chk', n), os.path.join(OUT, n))
log('FILM TIMES', T)
