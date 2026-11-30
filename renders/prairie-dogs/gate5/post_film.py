# Gate 5 2D post pass over the rendered film frames (beaver-v3 post style): word-by-word captions (active word yellow),
# term labels that pop in with an arrow following their 3D anchor, then the audio mix (VO + Crystal Skies from its 10th second,
# sidechain-ducked, + SFX) and the mp4.
#   python post_film.py FRAMES_DIR cues.json OUT.mp4 [--still 1,200 --stills DIR]
import json, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
FR, CUES, OUTMP4 = sys.argv[1], sys.argv[2], sys.argv[3]; argv = sys.argv[4:]
W, H = 1080, 1920; CAP_Y = int(H * 0.80); BAND_TOP = CAP_Y - 100; INK = (30, 22, 16)
FB = next(p for p in (r'C:\Windows\Fonts\ariblk.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p))
cap_f = ImageFont.truetype(FB, 74)
cues = json.load(open(CUES)); FPS = cues['fps']; END = cues['end']; NF = int(round(END * FPS)) + 1
VO = next(p for p in (os.path.join(REPO, 'renders', 'prairie-dogs', 'vo', 'prairie_vo.flac'), '/mnt/project-files/prairie-dogs/vo/prairie_vo.wav',
                      'D:/renders/prairie-dogs/prairie_vo.wav') if os.path.exists(p))
AU = os.path.join(REPO, 'renders', 'beaver-v3', 'audio'); MUS = os.path.join(AU, 'crystal_skies_sped_up.mp3'); MUS_START = 10.0
words = [w for i, w in enumerate(json.load(open(os.path.join(HERE, '..', 'src', 'words.json')))) if not (i == 0 and w['e'] - w['s'] < 0.05)]
words = [w for w in words if w['s'] < END - 0.1]
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'no',
         'that', 'than', 'too', 'its', 'how', "that's", "she's", "it's", "can't", 'one'}
CH = []; cur = []
for w in words:
    cur.append(w); bare = w['w'].strip('.,!?"').lower()
    if bare in SMALL and len(cur) < 3 and w['w'][-1] not in '.,!?"': continue
    if len(cur) < 2 and w['w'][-1] not in '.,!?"' and len(bare) < 6: continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def caption(t):
    ci = None
    for i, c in enumerate(CH):
        if c[0]['s'] - 0.05 <= t: ci = i
    if ci is None: return None, None
    c = CH[ci]; nxt = CH[ci + 1][0]['s'] if ci + 1 < len(CH) else 1e9
    if t > c[-1]['e'] + 0.6 and t < nxt - 0.05: return None, None
    act = max([k for k, w in enumerate(c) if w['s'] - 0.03 <= t] or [0])
    return [w['w'].strip('.,!?"').upper() for w in c], act
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, a, b, col=(255, 255, 255)):
    for wd, c in ((14, INK), (7, col)): d.line([a, b], fill=c, width=wd)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for L, sp, c in ((34, 0.45, INK), (25, 0.38, col)):
        d.polygon([b, (b[0] - L * math.cos(ang - sp), b[1] - L * math.sin(ang - sp)), (b[0] - L * math.cos(ang + sp), b[1] - L * math.sin(ang + sp))], fill=c)
def bubble(d, xy, s, lt, dur, col):
    pop = min(1.0, lt / 0.12); sc_ = (0.5 + 0.5 * pop + 0.15 * math.sin(pop * math.pi)) * max(0.05, min(1.0, (dur - lt) / 0.12))
    x, y = xy; x = max(140, min(W - 140, x)); y = max(200, min(BAND_TOP - 140, y - 150))
    f_ = ImageFont.truetype(FB, max(10, int(64 * sc_))); tw = d.textlength(s, font=f_); hh = 50 * sc_
    d.polygon([(x - 22 * sc_, y + hh - 4), (x + 18 * sc_, y + hh - 4), (x - 30 * sc_, y + hh + 40 * sc_)], fill=INK)
    d.rounded_rectangle([x - tw / 2 - 30 * sc_, y - hh, x + tw / 2 + 30 * sc_, y + hh], radius=max(1, int(40 * sc_)), fill=col, outline=INK, width=6)
    text(d, (x, y), s, f_, INK, INK, 0)
def anchor(lab, f):
    ks = sorted(int(k) for k in lab['xy']); k = max([x for x in ks if x <= f] or [ks[0]]); return lab['xy'][str(k)]
def overlay(im, f):
    t = (f - 1) / FPS; d = ImageDraw.Draw(im)
    for lab in cues['labels']:
        if not (lab['t0'] <= t <= lab['t1']): continue
        lt = t - lab['t0']; pop = min(1.0, lt / 0.18); sc_ = 0.6 + 0.4 * pop + 0.12 * math.sin(pop * math.pi)
        out = min(1.0, (lab['t1'] - t) / 0.12)                           # quick shrink-out on the last frames
        sc_ *= max(0.05, out)
        ax, ay = anchor(lab, f)
        ly = ay - 330 if ay > 700 else ay + 330; ly = max(170, min(ly, BAND_TOP - 120))
        fs_ = 54
        while fs_ > 30 and ImageFont.truetype(FB, fs_).getlength(lab['text']) > W - 170: fs_ -= 2   # long labels shrink to fit
        f_ = ImageFont.truetype(FB, max(10, int(fs_ * sc_))); tw = d.textlength(lab['text'], font=f_); hh = 46 * sc_ * fs_ / 54
        lx = max(tw / 2 + 50, min(W - tw / 2 - 50, ax))
        d.rounded_rectangle([lx - tw / 2 - 28 * sc_, ly - hh, lx + tw / 2 + 28 * sc_, ly + hh], radius=max(1, int(26 * sc_)), fill=(255, 205, 60), outline=INK, width=6)
        text(d, (lx, ly), lab['text'], f_, INK, INK, 0)
        if pop >= 1.0 and out >= 1.0: arrow(d, (ax + (lx - ax) * 0.15, ly + (52 if ay > ly else -52)), (ax, ay - (24 if ay > ly else -24)))
    for b in cues.get('barks', []):                                     # BARK! bubbles by her mouth
        lt = t - b['t']
        if 0 <= lt <= 0.7: bubble(d, b['xy'], 'BARK!', lt, 0.7, (255, 255, 255))
    for b in cues.get('pfft', []):                                      # PFFT! with stink lines
        lt = t - b['t']
        if 0 <= lt <= 0.9:
            x, y = b['xy']
            for k in (-1, 0, 1):
                xs = x + k * 34; pts = [(xs + 12 * math.sin(j * 1.3 + lt * 9), y - 40 - j * 18 - lt * 60) for j in range(6)]
                d.line(pts, fill=INK, width=11); d.line(pts, fill=(150, 200, 70), width=6)
            bubble(d, (x, y - 40), 'PFFT!', lt, 0.9, (190, 235, 110))
    ws, act = caption(t)
    if ws:
        full = ' '.join(ws); f_ = cap_f
        while d.textlength(full, font=f_) > W - 80: f_ = ImageFont.truetype(FB, f_.size - 4)
        x = W / 2 - d.textlength(full, font=f_) / 2
        for k, wd in enumerate(ws):
            wl = d.textlength(wd, font=f_); col = (255, 214, 60) if k == act else (255, 255, 255)
            text(d, (x + wl / 2 + 4, CAP_Y + 6), wd, f_, INK, INK, 7)
            text(d, (x + wl / 2, CAP_Y), wd, f_, col, INK, 6)
            x += wl + d.textlength(' ', font=f_)
    return im

# ---------------------------------------------------------------- audio
SFX = [('dig.mp3', 0.3, 0.6), ('dig.mp3', 2.0, 0.45), ('dig.mp3', 4.0, 0.45),                     # mum digging the home room
       ('gnaw.mp3', 13.7, 0.5), ('gnaw.mp3', 14.9, 0.5), ('gnaw.mp3', 15.9, 0.5), ('gnaw.mp3', 16.95, 0.5),   # four bites of the lawn
       ('kits.mp3', 20.3, 0.55), ('growl.mp3', 20.6, 0.75),                                     # coyote at the door, pups squeak
       ('dig.mp3', 22.5, 0.6), ('dig.mp3', 24.0, 0.5), ('dig.mp3', 25.5, 0.5), ('dig.mp3', 27.0, 0.5),
       ('kits.mp3', 28.5, 0.5)]
FULLF = END > 40
if FULLF:                                                               # full film: landing opening + the rest of the story
    SFX = [('mud.mp3', 0.4, 0.6), ('pop.mp3', 0.55, 0.35), ('pop.mp3', 0.75, 0.35), ('pop.mp3', 0.95, 0.35), ('dig.mp3', 3.4, 0.45), ('dig.mp3', 4.9, 0.45)] + SFX[3:]
    SFX += [('splash.mp3', 31.0, 0.5), ('leak.mp3', 33.0, 0.5)] + [('mud.mp3', t, 0.45) for t in (35.5, 37.0, 38.5, 40.0)]
    SFX += [('bubbles.mp3', 48.4, 0.6), ('dig.mp3', 51.5, 0.45), ('dig.mp3', 53.2, 0.45), ('chime.mp3', 61.4, 0.5),
            ('growl.mp3', 72.6, 0.6), ('growl.mp3', 88.0, 0.75), ('growl.mp3', 96.5, 0.6)] + [('dig.mp3', t, 0.5) for t in (96.5, 98.0, 99.5)]
    SFX += [('kits.mp3', b['t'], 0.5) for b in cues.get('barks', [])] + [('kits.mp3', t, 0.5) for t in (102.9, 104.4, 106.0, 107.5)]
for a, b in cues['glides']:
    if b - a >= 0.6: SFX.append(('whoosh.mp3', max(0.0, a - 0.05), 0.35))
for lab in cues['labels']: SFX.append(('pop.mp3', lab['t0'] + 0.05, 0.55))
def loud(path, ss=0.0):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(ss), '-i', path, '-t', str(END), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
def build_audio(dst):
    lvo, lmu = loud(VO), loud(MUS, MUS_START); mus_db = (lvo - 8.0) - lmu; T = END
    args = ['ffmpeg', '-loglevel', 'error', '-y', '-i', VO, '-i', MUS]
    fl = ['[0:a]atrim=0:%.3f,asetpts=N/SR/TB,afade=t=out:st=%.3f:d=0.25,asplit=2[vo][sc]' % (T, T - 0.25),
          '[1:a]atrim=start=%.3f:end=%.3f,asetpts=N/SR/TB,volume=%.2fdB,afade=t=in:d=0.3,afade=t=out:st=%.3f:d=1.2[mus]' % (MUS_START, MUS_START + T, mus_db, T - 1.2),
          '[mus][sc]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=400:knee=4[duck]']
    labs = ['[vo]', '[duck]']
    for k, (name, t, gain) in enumerate(SFX):
        args += ['-i', os.path.join(AU, 'sfx', name)]; ms = int(t * 1000)
        fl.append('[%d:a]volume=%.3f,adelay=%d|%d[s%d]' % (k + 2, gain * 0.55, ms, ms, k)); labs.append('[s%d]' % k)
    fl.append('%samix=inputs=%d:normalize=0:duration=longest,atrim=0:%.3f,loudnorm=I=-14:TP=-1.5:LRA=11[a]' % (''.join(labs), len(labs), T))
    subprocess.run(args + ['-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000', '-ac', '2', dst], check=True)
    print('AUDIO', dst, 'vo %.1f LUFS, music %.1f -> %+.1f dB, %d sfx' % (lvo, lmu, mus_db, len(SFX)), flush=True)

if '--still' in argv:
    SD = argv[argv.index('--stills') + 1]; os.makedirs(SD, exist_ok=True)
    for f in [int(x) for x in argv[argv.index('--still') + 1].split(',')]:
        overlay(Image.open(os.path.join(FR, 'f_%05d.jpg' % f)).convert('RGB').resize((W, H)), f).save(os.path.join(SD, 'still_%05d.jpg' % f), quality=88)
    sys.exit()
MIX = os.path.splitext(OUTMP4)[0] + '_mix.wav'; build_audio(MIX)
STEP = 2 if '--fps30' in argv else 1                                   # --fps30: every other 60 fps frame (odd ones), 30 fps out
ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS // STEP), '-i', '-',
                       '-i', MIX, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUTMP4], stdin=subprocess.PIPE)
last = None; miss = 0
for f in range(1, NF + 1, STEP):
    p = os.path.join(FR, 'f_%05d.jpg' % f)
    if os.path.exists(p): im = Image.open(p).convert('RGB').resize((W, H))
    else: im = last.copy(); miss += 1
    last = im.copy(); ff.stdin.write(overlay(im, f).tobytes())
    if f % 600 == 1: print('post', f, '/', NF, flush=True)
ff.stdin.close(); ff.wait(); print('WROTE', OUTMP4, 'missing frames held:', miss, flush=True)
