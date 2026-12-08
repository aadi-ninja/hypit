# Camel motion test 2D + audio pass: Lockopia captions (1-4 words, lowercase white Poppins, 1-frame scale pop, centre 72%),
# problem words red, red ALL-CAPS labels from motion_meta.json, VO slice + SFX on every action + optional music bed,
# bed held flat ~17-18 dB under the voice.
#   python3 post_motion2.py FRAMES_DIR_or_MP4 META.json OUT.mp4 --vo VO.wav --words WORDS.json --sfx SFX_DIR [--lib LIB_SFX_DIR] [--music M.mp3]
import sys, os, json, glob, argparse, subprocess, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('meta'); ap.add_argument('out')
ap.add_argument('--vo'); ap.add_argument('--words'); ap.add_argument('--sfx'); ap.add_argument('--lib'); ap.add_argument('--music'); ap.add_argument('--music_db', type=float, default=-30.0)
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); BOLD = os.path.join(HERE, 'assets', 'Poppins-Bold.ttf')
M = json.load(open(A.meta)); FPS = M['fps']; T0 = M['t0']; N = M['n']
RED_WORDS = {'burn', 'hottest', 'bakes', 'stove'}
W_ = [w for w in json.load(open(A.words))['words'] if w['start'] >= T0 - 0.05 and w['start'] < T0 + N / FPS]
# 1-4 word caption chunks, split at punctuation
chunks, cur = [], []
for w in W_:
    cur.append(w)
    if w['word'][-1] in ',.!?' or len(cur) >= 3: chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAP = [(c[0]['start'] - T0, (chunks[i + 1][0]['start'] - T0) if i + 1 < len(chunks) else N / FPS, c) for i, c in enumerate(chunks)]
LAB = {}
for f, txt, xy in M['labels']: LAB[f] = (txt, xy)
tmp = tempfile.mkdtemp(); fr_in = os.path.join(tmp, 'in'); os.makedirs(fr_in)
if os.path.isdir(A.src):
    frames = sorted(glob.glob(os.path.join(A.src, 'f_*.png')))
else:
    subprocess.run(['ffmpeg', '-v', 'error', '-i', A.src, os.path.join(fr_in, 'f_%04d.png')], check=True); frames = sorted(glob.glob(os.path.join(fr_in, 'f_*.png')))
fo = os.path.join(tmp, 'out'); os.makedirs(fo)
fc = ImageFont.truetype(BOLD, 80); fl = ImageFont.truetype(BOLD, 76)
def shadow(im, fn, blur=7, off=(0, 6), alpha=140):
    sh = Image.new('L', im.size, 0); fn(ImageDraw.Draw(sh), True); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.new('RGB', im.size, (0, 0, 0)), off, sh.point(lambda v: v * alpha // 255)); fn(ImageDraw.Draw(im), False)
for i, p in enumerate(frames):
    f = i + 1; t = (f - 1) / FPS
    im = Image.open(p).convert('RGB')
    if im.width != 1080: im = im.resize((1080, 1920), Image.LANCZOS)
    W, H = im.size
    if f in LAB:
        txt, (x, y) = LAB[f]; first = (f - 1) not in LAB
        d = ImageDraw.Draw(im); tw = d.textlength(txt, font=fl); x = min(max(x * W, tw / 2 + 40), W - tw / 2 - 40); y = min(max(y * H, 150), H * 0.6)
        def lab(dd, mk): dd.text((x, y), txt, font=fl, fill=255 if mk else (232, 44, 36), stroke_width=9, stroke_fill=255 if mk else (255, 255, 255), anchor='mm')
        shadow(im, lab, 5, (0, 6), 110)
    for c0, c1, ws in CAP:
        if c0 - 0.03 <= t < c1:
            pop = t - c0 < 1.0 / FPS          # 1-frame scale pop
            font = ImageFont.truetype(BOLD, 88) if pop else fc
            parts = [((w['word'].lower().strip(',.!?') + ' '), w['word'].lower().strip(',.!?') in RED_WORDS) for w in ws]
            d = ImageDraw.Draw(im); tot = sum(d.textlength(s, font=font) for s, r in parts) - d.textlength(' ', font=font); x0 = W / 2 - tot / 2; y = H * 0.72
            def cap(dd, mk):
                x = x0
                for s, r in parts:
                    dd.text((x, y), s, font=font, fill=255 if mk else ((232, 44, 36) if r else (255, 255, 255)), stroke_width=5, stroke_fill=255 if mk else (20, 14, 10), anchor='lm'); x += dd.textlength(s, font=font)
            shadow(im, cap); break
    im.save(os.path.join(fo, 'f_%04d.png' % f))
DUR = len(frames) / FPS
# ---- audio
S = lambda n: os.path.join(A.sfx, n)
L_ = lambda n: os.path.join(A.lib, n) if A.lib else None
cues = [(0.35, S('05_sizzle.mp3'), -14), (0.95, S('06_yelp.mp3'), -16), (2.25, S('02_pop.mp3'), -10), (2.3, L_('whoosh.mp3'), -18), (3.0, L_('hoof_land.mp3'), -16),
        (4.35, S('03_ding.mp3'), -18), (6.6, S('05_sizzle.mp3'), -22), (9.2, S('05_sizzle.mp3'), -13), (11.75, S('02_pop.mp3'), -10), (11.8, L_('whoosh.mp3'), -14), (12.3, S('03_ding.mp3'), -18)]
cues += [(0.2 + k * 0.42, L_('hoof_land.mp3'), -26) for k in range(int(DUR / 0.42)) if 2.0 < 0.2 + k * 0.42 or (0.2 + k * 0.42) < 2.0]
cues = [c for c in cues if c[1] and os.path.exists(c[1])]
inp = ['-ss', str(T0), '-t', str(DUR), '-i', A.vo, '-stream_loop', '-1', '-t', str(DUR), '-i', S('01_desert_wind.mp3')]
flt = ['[0:a]aresample=48000,volume=0dB[vo]', '[1:a]aresample=48000,volume=-27dB[wind]']; mix = ['[vo]', '[wind]']; k = 2
for t, p, db in cues:
    inp += ['-i', p]; flt.append('[%d:a]aresample=48000,volume=%ddB,adelay=%d|%d[s%d]' % (k, db, int(t * 1000), int(t * 1000), k)); mix.append('[s%d]' % k); k += 1
if A.music:
    inp += ['-stream_loop', '-1', '-t', str(DUR), '-i', A.music]; flt.append('[%d:a]aresample=48000,volume=%sdB[mu]' % (k, A.music_db)); mix.append('[mu]'); k += 1
flt.append('%samix=inputs=%d:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=7[a]' % (''.join(mix), len(mix)))
cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', os.path.join(fo, 'f_%04d.png')] + inp + ['-filter_complex', ';'.join(flt), '-map', '0:v', '-map', '[a]',
       '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', A.out]
subprocess.run(cmd, check=True); shutil.rmtree(tmp); print('MOTION OUT', A.out, round(DUR, 2), 's')
