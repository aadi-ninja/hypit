# Motion test post: captions (68% height, problem words red) + tracked labels on every frame, then each segment is muxed
# with its slice of the locked VO and the two are joined with a 0.4 s white-free dip (no flash), + a phone copy.
#   python post_motion.py MT_DIR VO_MP3 WORDS_JSON OUT_MP4 [--ffmpeg ffmpeg] [--font path.ttf]
import sys, os, json, glob, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import post_keys as PK
MT, VO, WJ, OUTV = sys.argv[1:5]
FF = sys.argv[sys.argv.index('--ffmpeg') + 1] if '--ffmpeg' in sys.argv else 'ffmpeg'
PK.load_words(WJ)
def track(lb, f):
    tr = lb['track']
    for row in tr:
        if row[0] == f: return row[1:]
    return tr[0][1:] if f < tr[0][0] else tr[-1][1:]
parts = []
for seg in ('A', 'B'):
    D = os.path.join(MT, seg); M = json.load(open(os.path.join(D, 'meta.json')))
    out = os.path.join(D, 'post'); os.makedirs(out, exist_ok=True)
    for f in range(1, M['nf'] + 1):
        src = os.path.join(D, 'f_%04d.png' % f)
        if not os.path.exists(src): continue
        t = M['t0'] + (f - 1) / M['fps']
        im = Image.open(src).convert('RGB').resize((PK.W, PK.H), Image.LANCZOS)
        for lb in M['labels']:
            if lb['t0'] <= t <= lb['t1']:
                L = dict(lb); L['xy'] = track(lb, f); PK.overlay(im, L)
        PK.draw_caption(im, t)
        im.save(os.path.join(out, 'p_%04d.jpg' % f), quality=93)
    seg_mp4 = os.path.join(MT, 'seg_%s.mp4' % seg)
    subprocess.run([FF, '-y', '-framerate', str(M['fps']), '-i', os.path.join(out, 'p_%04d.jpg'), '-ss', '%.3f' % M['t0'], '-t', '%.3f' % (M['nf'] / M['fps']), '-i', VO,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-shortest', seg_mp4], check=True)
    parts.append(seg_mp4)
lst = os.path.join(MT, 'concat.txt'); open(lst, 'w').write(''.join("file '%s'\n" % os.path.abspath(p).replace('\\', '/') for p in parts))
subprocess.run([FF, '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', OUTV], check=True)
phone = OUTV.replace('.mp4', '_phone.mp4')
subprocess.run([FF, '-y', '-i', OUTV, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-c:a', 'aac', '-b:a', '128k', phone], check=True)
print('done', OUTV, phone)
