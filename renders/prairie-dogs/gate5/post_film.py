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
    f_ = ImageFont.truetype(FB, max(10, int(64 * sc_))); tw = d.textlength(s, font=f_); hh = 50 * sc_
    x, y = xy; mx_ = max(140, tw / 2 + 30 * sc_ + 20); x = max(mx_, min(W - mx_, x)); y = max(200, min(BAND_TOP - 140, y - 150))   # whole bubble on screen
    d.polygon([(x - 22 * sc_, y + hh - 4), (x + 18 * sc_, y + hh - 4), (x - 30 * sc_, y + hh + 40 * sc_)], fill=INK)
    d.rounded_rectangle([x - tw / 2 - 30 * sc_, y - hh, x + tw / 2 + 30 * sc_, y + hh], radius=max(1, int(40 * sc_)), fill=col, outline=INK, width=6)
    text(d, (x, y), s, f_, INK, INK, 0)
def anchor(lab, f):
    ks = sorted(int(k) for k in lab['xy']); k = max([x for x in ks if x <= f] or [ks[0]]); return lab['xy'][str(k)]
CLOUDDIR = os.path.join(os.path.dirname(os.path.normpath(FR)), 'frames_cloud')
def cloud(im, f, cl):
    """a thought cloud above her head showing the 'dream coyote' (cam_cloud render): what her bark means"""
    t = (f - 1) / FPS; lt = t - cl['t0']; out = min(1.0, (cl['t1'] - t) / 0.15); pop = min(1.0, lt / 0.2)
    k = (0.4 + 0.6 * pop + 0.1 * math.sin(pop * math.pi)) * max(0.05, out)
    ks = sorted(int(x) for x in cl['xy']); kk = max([x for x in ks if x <= f] or [ks[0]]); hx, hy = cl['xy'][str(kk)]
    cw, ch = int(700 * k), int(600 * k); cx = max(cw // 2 + 30, min(W - cw // 2 - 30, hx)); cy = max(ch // 2 + 120, min(hy - 340 - ch // 2, 900))
    d = ImageDraw.Draw(im)
    puffs = [(-0.36, -0.30, 0.26), (0.0, -0.40, 0.30), (0.36, -0.30, 0.26), (-0.46, 0.05, 0.24), (0.46, 0.05, 0.24), (-0.28, 0.36, 0.25), (0.08, 0.40, 0.27), (0.38, 0.32, 0.22)]
    m_ = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m_)
    for px, py, pr in puffs:
        x, y, r = cx + px * cw, cy + py * ch, pr * cw; d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=INK)
    for px, py, pr in puffs:
        x, y, r = cx + px * cw, cy + py * ch, pr * cw; d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    dm.ellipse([cx - cw * 0.48, cy - ch * 0.45, cx + cw * 0.48, cy + ch * 0.45], fill=255)
    if t < cl.get('clip0', cl['t0']):                                   # "barks a call that means DANGER": the word itself in the cloud
        fs_ = max(10, int(150 * k * (1 + 0.06 * math.sin(lt * 18)))); f_ = ImageFont.truetype(FB, fs_)
        text(d, (cx, cy), 'DANGER!', f_, (226, 38, 30), INK, max(2, int(10 * k)))
        p = None
    else: p = os.path.join(CLOUDDIR, 'f_%05d.jpg' % f)
    if p and not os.path.exists(p):
        alt = [os.path.join(CLOUDDIR, 'f_%05d.jpg' % (f + o)) for o in (-1, 1, -2, 2)]; p = next((a for a in alt if os.path.exists(a)), None)
    if p:
        src = Image.open(p).convert('RGB'); sw, sh = src.size; vw, vh = int(cw * 0.96), int(ch * 0.90)
        crop_h = min(sh, int(sw * vh / max(vw, 1))); cy_ = cl.get('cy', {}); ky = max([int(x) for x in cy_ if int(x) <= f] or [0])
        mid = cy_[str(ky)] * sh if ky else sh / 2; y0 = int(max(0, min(sh - crop_h, mid - crop_h / 2)))   # crop round the dream coyote, whole body in
        vid = src.crop((0, y0, sw, min(sh, y0 + crop_h))).resize((max(1, vw), max(1, vh)))
        if 81.28 <= t <= cl['t1']:                                       # "how fast": speed lines across the clip
            dv = ImageDraw.Draw(vid)
            for j in range(7):
                yy = int(vh * (0.15 + 0.11 * j)); xx = int((j * 97 + lt * 2600) % (vw + 300)) - 150
                dv.line([(xx, yy), (xx + int(vw * 0.35), yy)], fill=(255, 255, 255), width=max(2, int(6 * k)))
        msk = m_.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx - vw / 2) + vw, int(cy - vh / 2) + vh))
        im.paste(vid, (int(cx - vw / 2), int(cy - vh / 2)), msk)
        d.ellipse([cx - cw * 0.48, cy - ch * 0.45, cx + cw * 0.48, cy + ch * 0.45], outline=INK, width=6)
    for j, (u, r) in enumerate(((0.25, 16), (0.5, 24), (0.75, 34))):           # little thought bubbles from her head up to the cloud
        bx, by = hx + (cx - hx) * u * 0.6, hy - 70 - (hy - 70 - (cy + ch * 0.5 + 0.14 * cw)) * u; r = r * k
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 255, 255), outline=INK, width=5)
def overlay(im, f):
    t = (f - 1) / FPS
    cl = cues.get('cloud')
    if cl and cl['t0'] <= t <= cl['t1']: cloud(im, f, cl)
    d = ImageDraw.Draw(im)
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
    for b in cues.get('insults', []):                                   # aadi r4 gag: two neighbours yip rude things at the coyote
        lt = t - b['t0']
        if 0 <= lt <= b['t1'] - b['t0']: bubble(d, anchor(b, f), b['text'], lt, b['t1'] - b['t0'], (255, 255, 255))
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
PDS = os.path.join(HERE, '..', 'sfx')                                   # prairie-dog film's own sfx (fart, thunder)
SFX = [('mud.mp3', 0.28, 0.6)] + [('pop.mp3', 0.40 + 0.12 * i, 0.35) for i in range(3)]          # mum lands, the pups plop down
SFX += [('dig.mp3', t, 0.5) for t in (0.8, 1.55, 2.25)] + [('kits.mp3', 4.6, 0.4)]               # digging the hole + room; pups scamper in
SFX += [('gnaw.mp3', t - 0.16, 0.6) for t in cues.get('chomps', [])]                             # every bite ON its chomp
SFX += [('growl.mp3', 19.75, 0.75), ('kits.mp3', 19.9, 0.55)]                                    # the paw comes down the hole
SFX += [('dig.mp3', t, 0.55) for t in (22.1, 23.2, 24.3, 25.4)] + [('kits.mp3', 28.5, 0.5)]
SFX += [('pd:thunder2.mp3', t, 0.85) for t in cues.get('thunder', [])] + [('pd:rain_loop.mp3', 30.5, 0.55, 15.6)]   # real thunder + a rain bed under the storm
SFX += [('splash.mp3', 32.6, 0.5), ('leak.mp3', 33.0, 0.5)] + [('mud.mp3', t, 0.45) for t in (35.3, 36.5, 38.6, 39.8)]
SFX += [('pd:fart.mp3', b['t'] - 0.05, 0.55) for b in cues.get('pfft', [])]                      # stale and stuffy
SFX += [('dig.mp3', t, 0.45) for t in (51.0, 52.3, 53.6)] + [('chime.mp3', 61.4, 0.5)]
SFX += [('growl.mp3', 72.6, 0.6), ('growl.mp3', 87.85, 0.8), ('growl.mp3', 96.5, 0.6)] + [('dig.mp3', t, 0.5) for t in (96.5, 98.0, 99.5)]
SFX += [('kits.mp3', b['t'], 0.5) for b in cues.get('barks', [])] + [('kits.mp3', t, 0.5) for t in (102.9, 104.4, 106.0, 107.5)]
SFX += [('kits.mp3', t, 0.5) for t in cues.get('bark_snd', [])]
SFX += [('pop.mp3', 76.05, 0.5), ('whoosh.mp3', 81.3, 0.5)]                                    # thought cloud pops up; the coyote races past
for a, b, dist in cues['glides']:
    if dist >= 1.5: SFX.append(('whoosh.mp3', max(0.0, a - 0.05), 0.3))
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
    for k, sx in enumerate(SFX):
        name, t, gain = sx[:3]; dur = sx[3] if len(sx) > 3 else None; ms = int(t * 1000)
        args += (['-stream_loop', '-1'] if dur else []) + ['-i', os.path.join(PDS, name[3:]) if name.startswith('pd:') else os.path.join(AU, 'sfx', name)]
        lp = 'atrim=0:%.3f,asetpts=N/SR/TB,afade=t=in:d=0.8,afade=t=out:st=%.3f:d=1.5,' % (dur, dur - 1.5) if dur else ''
        fl.append('[%d:a]%svolume=%.3f,adelay=%d|%d[s%d]' % (k + 2, lp, gain * 0.55, ms, ms, k)); labs.append('[s%d]' % k)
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
