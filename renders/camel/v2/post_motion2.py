# Camel motion test 2D + audio pass: Lockopia captions (1-4 words, lowercase white Poppins, 1-frame scale pop, centre 72%),
# problem words red, red ALL-CAPS labels from motion_meta.json, VO slice + SFX on every action + optional music bed,
# bed held flat ~17-18 dB under the voice.
#   python3 post_motion2.py FRAMES_DIR_or_MP4 META.json OUT.mp4 --vo VO.wav --words WORDS.json --sfx SFX_DIR [--lib LIB_SFX_DIR] [--music M.mp3]
import sys, os, json, glob, argparse, subprocess, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('meta'); ap.add_argument('out')
ap.add_argument('--vo'); ap.add_argument('--words'); ap.add_argument('--sfx'); ap.add_argument('--lib'); ap.add_argument('--music'); ap.add_argument('--music_db', type=float, default=-30.0); ap.add_argument('--audio_only', action='store_true'); ap.add_argument('--target_gap', type=float, default=17.5)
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
for i, p in enumerate(frames if not A.audio_only else []):
    f = i + 1; t = (f - 1) / FPS
    im = Image.open(p).convert('RGB')
    if im.width != 1080: im = im.resize((1080, 1920), Image.LANCZOS)
    W, H = im.size
    if f in LAB:
        txt, (x, y) = LAB[f]; first = (f - 1) not in LAB
        d = ImageDraw.Draw(im); tw = d.textlength(txt, font=fl); x = min(max(x * W, tw / 2 + 40), W - tw / 2 - 40); y = min(max(y * H, 150), H * 0.64)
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
DUR = (len(frames) if not A.audio_only else N) / FPS
# ---- audio
S = lambda n: os.path.join(A.sfx, n)
L_ = lambda n: os.path.join(A.lib, n) if A.lib else None
cues = [(0.35, S('05_sizzle.mp3'), -14), (0.95, S('06_yelp.mp3'), -16), (2.25, S('02_pop.mp3'), -10), (2.3, L_('whoosh.mp3'), -18), (3.0, L_('hoof_land.mp3'), -16),
        (4.35, S('03_ding.mp3'), -18), (6.6, S('05_sizzle.mp3'), -22), (9.2, S('05_sizzle.mp3'), -13), (11.75, S('02_pop.mp3'), -10), (11.8, L_('whoosh.mp3'), -14), (12.3, S('03_ding.mp3'), -18)]
cues += [(0.2 + k * 0.42, L_('hoof_land.mp3'), -26) for k in range(int(DUR / 0.42))]
cues = [c for c in cues if c[1] and os.path.exists(c[1])]
files = sorted(set(p for t, p, db in cues))
inp = ['-ss', str(T0), '-t', str(DUR), '-i', A.vo, '-stream_loop', '-1', '-t', str(DUR), '-i', S('01_desert_wind.mp3')]
flt = ['[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0dB[vo]', '[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-27dB[wind]']; mix = ['[vo]', '[wind]']
for i, p in enumerate(files):
    inp += ['-i', p]; uses = [c for c in cues if c[1] == p]
    flt.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,asplit=%d%s' % (3 + i, len(uses), ''.join('[f%d_%d]' % (i, j) for j in range(len(uses)))) if len(uses) > 1 else '[%d:a]aresample=48000,aformat=channel_layouts=stereo,anull[f%d_0]' % (3 + i, i))
    for j, (t, _, db) in enumerate(uses):
        flt.append('[f%d_%d]volume=%ddB,adelay=%d:all=1[c%d_%d]' % (i, j, db, int(t * 1000), i, j)); mix.append('[c%d_%d]' % (i, j))
k = 3 + len(files)
if A.music:
    inp += ['-stream_loop', '-1', '-t', str(DUR), '-i', A.music]; flt.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=%sdB[mu]' % (k, A.music_db)); mix.append('[mu]')
# two buses: MUSIC (music + wind, carries the flat bed) and SFX (every pop/step, limited so peaks never poke out)
sfx_l = [m_ for m_ in mix[2:] if m_ != '[mu]']; mus_l = ['[wind]'] + (['[mu]'] if A.music else [])
busdefs = {'mus': '%samix=inputs=%d:normalize=0:duration=first[mus]' % (''.join(mus_l), len(mus_l)) if len(mus_l) > 1 else '[wind]anull[mus]',
           'sfx': '%samix=inputs=%d:normalize=0:duration=first,alimiter=limit=0.2:attack=2:release=60:level=0[sfx]' % (''.join(sfx_l), len(sfx_l))}
import re as _re, numpy as np, wave
flt_shift = [_re.sub(r'\[(\d+):a\]', lambda mm: '[%d:a]' % (int(mm.group(1)) - 1), x) for x in flt]
def stem(nm):
    p = os.path.join(tmp, nm + '.wav'); fc_ = flt_shift[0] if nm == 'vo' else ';'.join(flt_shift[1:] + [busdefs['mus'], busdefs['sfx']] + ['[%s]anullsink' % o for o in ('mus', 'sfx') if o != nm])
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', fc_, '-map', '[%s]' % nm, '-ac', '1', '-ar', '16000', p], check=True)
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; hop = 800; n = len(x) // hop
    return (x[:n * hop].reshape(n, hop) ** 2).mean(1)            # power per 50 ms
V, Mu, Sf = stem('vo'), stem('mus'), stem('sfx'); n = min(len(V), len(Mu), len(Sf)); V, Mu, Sf = V[:n], Mu[:n], Sf[:n]
db = lambda p: 10 * np.log10(p + 1e-12); sp = db(V) > np.percentile(db(V), 40)
def gaps(gm, gs):
    bed = Mu * 10 ** (gm / 10) + Sf * 10 ** (gs / 10)
    return float(np.median(db(V)[sp]) - np.median(db(bed)[sp])), float(np.percentile(db(V)[sp], 95) - np.percentile(db(bed)[sp], 95))
best = None
for gm in np.arange(-20, 15.1, 0.5):           # music gain for p50 ~ target; SFX gain as high as p95 >= 16.5 allows (max +0)
    for gs in np.arange(0, -20.1, -1):
        g50_, g95_ = gaps(gm, gs)
        if g95_ >= 16.5:
            sc_ = abs(g50_ - A.target_gap)
            if best is None or sc_ < best[0] - 1e-6: best = (sc_, gm, gs, g50_, g95_)
            break
_, GM, GS, G50, G95 = best
print('BED GAP before %.1f %.1f -> music bus %+.1f dB, sfx bus %+.1f dB -> p50 %.1f p95 %.1f' % (*gaps(0, 0), GM, GS, G50, G95))
flt += [busdefs['mus'], busdefs['sfx'], '[mus]volume=%.1fdB[musg]' % GM, '[sfx]volume=%.1fdB[sfxg]' % GS,
        '[vo][musg][sfxg]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=7[a]']
vin = ['-framerate', str(FPS), '-i', os.path.join(fo, 'f_%04d.png')] if not A.audio_only else ['-f', 'lavfi', '-i', 'color=c=black:s=1080x1920:r=%d:d=%s' % (FPS, DUR)]
cmd = ['ffmpeg', '-y', '-v', 'error'] + vin + [x if x != str(T0) else x for x in []] + inp + ['-filter_complex', ';'.join(flt), '-map', '0:v', '-map', '[a]',
       '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', A.out]
subprocess.run(cmd, check=True); shutil.rmtree(tmp); print('MOTION OUT', A.out, round(DUR, 2), 's')
