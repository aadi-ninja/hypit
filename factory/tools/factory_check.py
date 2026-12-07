#!/usr/bin/env python3
"""factory_check.py: the automatic checks on any preview, animatic or final (video factory, 2026-12-07).

Needs only numpy + ffmpeg/ffprobe on PATH (Pillow optional, for the flag sheet). Runs on the laptop or in the cloud.

    python factory_check.py FILM.mp4 --out DIR [--words words.json] [--vo-offset 0]
        [--problem-words "flood,sinks,eel"] [--baseline production/factory/baseline_beaver.json]
        [--allow 12.4,40.1] [--kind animatic|final|still-clip] [--fast]

Rule IDs are from production/factory/RULEBOOK.md.
  G01 flash     single-frame flash/dim or pop that returns (frame i differs from both neighbours, i-1 ~ i+1)
  M03 snap      a 1-frame jump in otherwise smooth motion (cut or pose/camera snap)
  C02 cut       same detector: any jump not in --allow is a hard cut
  G02 black     black/near-black frames: runs of 1-5 frames fail (glitch); runs >= 6 are listed as planned dips
  G02 frozen    3+ identical frames in a row
  C01 hold      picture nearly still for more than 2 s
  C09 loop      first frame vs last frame
  T01 caption   caption centre height (target 0.68 H +-0.03)
  T02 red       red problem words: with --problem-words + --words, each such word must show red caption pixels
  A01 loudness  -16.5..-13.5 LUFS integrated, true peak < -1 dBTP
  A02 music     voice-minus-music gap (dB) vs the beaver baseline, +-3 dB
  S02 length    final films 2:15-2:40 (warning only)
Exit code 1 if any check FAILS. Writes DIR/factory_check.json, DIR/factory_check.md and DIR/flags_sheet.jpg.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

SW, SH = 72, 128          # small frame size for motion scans


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                   'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', path])
    j = json.loads(out)
    v = [s for s in j['streams'] if s.get('codec_type') == 'video'][0]
    n, d = v['r_frame_rate'].split('/')
    has_audio = any(s.get('codec_type') == 'audio' for s in j['streams'])
    return int(v['width']), int(v['height']), float(n) / float(d), float(j['format']['duration']), has_audio


def frames(path, w, h, vf_extra='', pix='gray'):
    vf = f'scale={w}:{h}:flags=area' + (',' + vf_extra if vf_extra else '')
    ch = 1 if pix == 'gray' else 3
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', pix, '-'],
                         stdout=subprocess.PIPE)
    size = w * h * ch
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        a = np.frombuffer(b, np.uint8).astype(np.float32) / 255.0
        yield a.reshape(h, w) if ch == 1 else a.reshape(h, w, 3)
    p.wait()


def fmt(t):
    return f'{int(t // 60)}:{t % 60:05.2f}'


def runs(mask):
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None:
            start = i
        if not m and start is not None:
            out.append((start, i - 1)); start = None
    if start is not None:
        out.append((start, len(mask) - 1))
    return out


# ---------------------------------------------------------------- picture
def motion_scan(path, fps, allow, hold_s=2.0):
    luma, d, d2, first, last = [], [], [], None, None
    prev2 = prev = None
    for f in frames(path, SW, SH):
        if first is None:
            first = f
        luma.append(float(f.mean()))
        d.append(float(np.abs(f - prev).mean()) if prev is not None else 0.0)
        d2.append(float(np.abs(f - prev2).mean()) if prev2 is not None else 0.0)   # i vs i-2
        prev2, prev = prev, f
        last = f
    luma, d, d2 = np.array(luma), np.array(d), np.array(d2)
    n = len(luma)
    res = {'frames': n}
    black = luma < 0.035
    allowed = lambda i: any(abs(i / fps - t) <= 2.5 / fps + 0.02 for t in allow)
    # black runs
    glitch_black, dips = [], []
    for a, b in runs(black):
        (dips if b - a + 1 >= 6 or allowed(a) or allowed(b) else glitch_black).append((a, b))
    res['black'] = {'fail': [fmt(a / fps) + f' ({b - a + 1} fr)' for a, b in glitch_black],
                    'planned_dips': [f'{fmt(a / fps)}-{fmt(b / fps)}' for a, b in dips]}
    near_dip = np.zeros(n, bool)
    for a, b in dips:
        near_dip[max(0, a - 12):min(n, b + 13)] = True
    # flash / pop-and-return: frame i unlike both neighbours, but i-1 ~ i+1
    flashes = []
    for i in range(1, n - 1):
        di, dn, skip = d[i], d[i + 1], d2[i + 1]   # d2[i+1] = |f(i+1) - f(i-1)|
        if min(di, dn) > 0.03 and skip < 0.35 * min(di, dn) and not near_dip[i] and not allowed(i):
            flashes.append(i)
    res['flash'] = [fmt(i / fps) + f' (fr {i})' for i in flashes]
    # jumps: one frame diff far above the local motion
    jumps = []
    fl = set(flashes) | {i + 1 for i in flashes}
    for i in range(2, n):
        lo, hi = max(1, i - 8), min(n, i + 9)
        local = np.median(np.r_[d[lo:i], d[i + 1:hi]]) if hi - lo > 2 else 0
        if d[i] > max(0.045, 6 * local) and i not in fl and not near_dip[i] and not black[i] and not black[i - 1]:
            jumps.append(i)
    res['jump'] = {'fail': [fmt(i / fps) + f' (fr {i})' for i in jumps if not allowed(i)],
                   'allowed': [fmt(i / fps) for i in jumps if allowed(i)]}
    # frozen: 3+ identical frames (d == 0 twice running). 60 fps from 30 fps doubles are pairs, not flagged.
    frozen = [(a, b) for a, b in runs(d < 1e-5) if b - a + 1 >= 2 and not black[a]]
    res['frozen'] = [f'{fmt(a / fps)} ({b - a + 2} fr)' for a, b in frozen]
    # holds
    still = d < 0.0015 * (30.0 / fps) ** 0.5
    holds = [(a, b) for a, b in runs(still & ~black) if (b - a + 1) / fps > hold_s]
    res['hold'] = [f'{fmt(a / fps)} ({(b - a + 1) / fps:.1f} s)' for a, b in holds]
    res['loop_diff'] = float(np.abs(first - last).mean()) if first is not None else None
    res['_flag_times'] = sorted({i / fps for i in flashes + jumps if not allowed(i)} |
                                {a / fps for a, b in glitch_black})
    return res


def caption_scan(path, W, H, sample_fps=2.0):
    """Find caption text: white pixels with a dark outline right next to them, in the lower-middle band."""
    w, h = 270, 480
    y0, y1 = int(0.50 * h), int(0.88 * h)
    out = []
    for k, f in enumerate(frames(path, w, h, f'fps={sample_fps}', pix='rgb24')):
        band = f[y0:y1]
        mn, mx = band.min(2), band.max(2)
        white = mn > 0.85
        dark = mx < 0.30
        r, g, b = band[..., 0], band[..., 1], band[..., 2]
        red = (r > 0.62) & (g < 0.38) & (b < 0.38)
        near_dark = np.zeros_like(dark)
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                near_dark |= np.roll(np.roll(dark, dy, 0), dx, 1)
        cap = (white | red) & near_dark
        rows = cap.sum(1).astype(float)
        if rows.sum() < 25:
            out.append((k / sample_fps, None, 0, 0)); continue
        # densest strip ~ caption height (letters ~4% H = ~19 px here, strip 28 px)
        win = 28
        cs = np.convolve(rows, np.ones(win), 'valid')
        s = int(cs.argmax())
        strip = rows[s:s + win]
        if strip.sum() < 25:
            out.append((k / sample_fps, None, 0, 0)); continue
        cy = (np.arange(s, s + win) * strip).sum() / strip.sum()
        nred = int((red & near_dark)[s:s + win].sum())
        out.append((k / sample_fps, (y0 + cy) / h, int(strip.sum()), nred))
    return out


def red_at_words(path, words, problem, offset, h_frac=(0.55, 0.85)):
    res = []
    for wd in words:
        clean = re.sub(r'[^a-z0-9\-]', '', wd['w'].lower())
        if clean not in problem:
            continue
        t = (wd['s'] + wd['e']) / 2 + offset
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1', '-vf', 'scale=270:480',
               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        b = subprocess.run(cmd, capture_output=True).stdout
        if len(b) < 270 * 480 * 3:
            continue
        f = np.frombuffer(b, np.uint8).reshape(480, 270, 3).astype(np.float32) / 255
        band = f[int(h_frac[0] * 480):int(h_frac[1] * 480)]
        r, g, bb = band[..., 0], band[..., 1], band[..., 2]
        n = int(((r > 0.62) & (g < 0.38) & (bb < 0.38)).sum())
        res.append({'word': clean, 't': round(t, 2), 'red_px': n, 'ok': n >= 15})
    return res


# ---------------------------------------------------------------- sound
def loudness(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary:'):]
    I = re.search(r'I:\s+(-?[\d.]+) LUFS', tail)
    P = re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail)
    return (float(I.group(1)) if I else None), (float(P.group(1)) if P else None)


def audio(path, sr=16000):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                       capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768.0, sr


def music_gap(path, words=None, offset=0.0):
    """Voice level minus music level, in dB. With words: speech windows vs >=0.3 s gaps between words.
    Without: 90th vs 12th percentile of 50 ms windows above -70 dBFS (same method on the baseline)."""
    x, sr = audio(path)
    if len(x) == 0:
        return None
    hop = int(0.05 * sr)
    nwin = len(x) // hop
    rms = np.sqrt((x[:nwin * hop].reshape(nwin, hop) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    t = (np.arange(nwin) + 0.5) * 0.05
    if words:
        sp = np.zeros(nwin, bool); gp = np.zeros(nwin, bool)
        for wd in words:
            sp |= (t >= wd['s'] + offset) & (t <= wd['e'] + offset)
        for a, b in zip(words[:-1], words[1:]):
            g0, g1 = a['e'] + offset + 0.08, b['s'] + offset - 0.08
            if g1 - g0 >= 0.15:
                gp |= (t >= g0) & (t <= g1)
        if sp.sum() > 20 and gp.sum() > 10:
            return {'method': 'words', 'voice_db': round(float(np.median(db[sp])), 1),
                    'music_db': round(float(np.median(db[gp])), 1),
                    'gap_db': round(float(np.median(db[sp]) - np.median(db[gp])), 1)}
    live = db[db > -70]
    if len(live) < 40:
        return None
    v, m = np.percentile(live, 90), np.percentile(live, 12)
    return {'method': 'percentile', 'voice_db': round(float(v), 1), 'music_db': round(float(m), 1),
            'gap_db': round(float(v - m), 1)}


# ---------------------------------------------------------------- report
def flag_sheet(path, times, out, W, H):
    if not times:
        return None
    times = times[:24]
    tmp = os.path.join(out, '_flag_frames'); os.makedirs(tmp, exist_ok=True)
    files = []
    for k, t in enumerate(times):
        fn = os.path.join(tmp, f'{k:02d}.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t):.3f}', '-i', path, '-frames:v', '1',
                        '-vf', f"scale=270:480,drawtext=text='{fmt(t).replace(':', '-')}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black",
                        fn])
        if not os.path.exists(fn):   # drawtext missing in some builds
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t):.3f}', '-i', path, '-frames:v', '1',
                            '-vf', 'scale=270:480', fn])
        if os.path.exists(fn):
            files.append(fn)
    try:
        from PIL import Image
        cols = 6
        rows = (len(files) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 270, rows * 480), 'black')
        for k, fn in enumerate(files):
            sheet.paste(Image.open(fn), ((k % cols) * 270, (k // cols) * 480))
        p = os.path.join(out, 'flags_sheet.jpg'); sheet.save(p, quality=85)
        return p
    except ImportError:
        return tmp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('film')
    ap.add_argument('--out', required=True)
    ap.add_argument('--words')
    ap.add_argument('--vo-offset', type=float, default=0.0)
    ap.add_argument('--problem-words', default='')
    ap.add_argument('--baseline')
    ap.add_argument('--allow', default='', help='comma list of seconds where a jump/flash is intended')
    ap.add_argument('--kind', default='animatic', choices=['animatic', 'final', 'still-clip'])
    ap.add_argument('--fast', action='store_true', help='skip the caption scan')
    ap.add_argument('--write-baseline', help='save this film\'s numbers as a baseline json')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    W, H, fps, dur, has_audio = probe(a.film)
    allow = [float(x) for x in a.allow.split(',') if x.strip()]
    words = json.load(open(a.words)) if a.words else None
    base = json.load(open(a.baseline)) if a.baseline and os.path.exists(a.baseline) else None
    R = {'film': a.film, 'size': f'{W}x{H}', 'fps': fps, 'duration': round(dur, 2), 'checks': []}

    def add(rule, name, status, detail):
        R['checks'].append({'rule': rule, 'check': name, 'status': status, 'detail': detail})

    m = motion_scan(a.film, fps, allow)
    add('G01', 'flash', 'FAIL' if m['flash'] else 'PASS', m['flash'] or 'none')
    add('M03/C02', 'jump (cut or 1-frame snap)', 'FAIL' if m['jump']['fail'] else 'PASS',
        {'flagged': m['jump']['fail'], 'allowed': m['jump']['allowed']})
    add('G02', 'black frames', 'FAIL' if m['black']['fail'] else 'PASS', m['black'])
    add('G02', 'frozen frames', 'FAIL' if m['frozen'] else 'PASS', m['frozen'] or 'none')
    add('C01', 'camera holds > 2 s', 'WARN' if m['hold'] else 'PASS', m['hold'] or 'none')
    if a.kind != 'still-clip':
        ld = m['loop_diff']
        add('C09', 'loop: first vs last frame', 'PASS' if ld is not None and ld < 0.04 else 'WARN',
            f'mean diff {ld:.3f} (pass < 0.040)')
    if not a.fast:
        cs = caption_scan(a.film, W, H)
        ys = [c[1] for c in cs if c[1] is not None]
        if ys:
            med = float(np.median(ys))
            off = [fmt(c[0]) for c in cs if c[1] is not None and abs(c[1] - 0.68) > 0.03]
            st = 'PASS' if abs(med - 0.68) <= 0.03 and len(off) <= max(2, 0.05 * len(ys)) else 'FAIL'
            add('T01', 'caption height', st, {'median_y': round(med, 3), 'samples_with_caption': len(ys),
                                             'samples': len(cs), 'off_68_at': off[:20]})
            reds = [fmt(c[0]) for c in cs if c[3] >= 15]
            add('T02', 'red problem words seen', 'PASS' if reds else 'WARN', reds[:30] or 'no red caption seen')
        else:
            add('T01', 'caption height', 'WARN' if a.kind == 'still-clip' else 'FAIL', 'no captions found')
        if words and a.problem_words:
            pw = {p.strip().lower() for p in a.problem_words.split(',') if p.strip()}
            rr = red_at_words(a.film, words, pw, a.vo_offset)
            bad = [r for r in rr if not r['ok']]
            add('T02', 'problem words are red', 'FAIL' if bad else 'PASS', bad or f'{len(rr)} words red')
    if has_audio:
        I, P = loudness(a.film)
        ok = I is not None and -16.5 <= I <= -13.5 and (P is None or P < -1.0)
        add('A01', 'loudness', 'PASS' if ok else 'FAIL', f'{I} LUFS, peak {P} dBFS (target -16.5..-13.5, < -1)')
        mg = music_gap(a.film)   # percentile method: the same method the baseline was measured with
        R['music'] = {'percentile': mg, 'words': music_gap(a.film, words, a.vo_offset) if words else None}
        if mg and base and base.get('music'):
            bm = base['music'].get(mg['method'])
            if bm is not None:
                diff = mg['gap_db'] - bm
                st = 'PASS' if abs(diff) <= 3 else 'FAIL'
                word = 'quieter' if diff > 0 else 'louder'
                add('A02', 'music level vs beaver', st,
                    f"voice-music gap {mg['gap_db']} dB vs beaver {bm} dB ({mg['method']}): music {abs(diff):.1f} dB {word} than beaver")
            else:
                add('A02', 'music level vs beaver', 'WARN', f'no {mg["method"]} baseline; gap {mg["gap_db"]} dB')
        elif mg:
            add('A02', 'music level vs beaver', 'WARN', f"no baseline given; gap {mg['gap_db']} dB")
    else:
        add('A01', 'audio present', 'WARN' if a.kind == 'still-clip' else 'FAIL', 'no audio stream')
    if a.kind == 'final':
        add('S02', 'length 2:15-2:40', 'PASS' if 135 <= dur <= 160 else 'WARN', fmt(dur))
    R['flags_sheet'] = flag_sheet(a.film, m['_flag_times'], a.out, W, H)
    R['verdict'] = 'FAIL' if any(c['status'] == 'FAIL' for c in R['checks']) else 'PASS'
    if a.write_baseline:
        bl = {'film': a.film, 'music': {}}
        bl['music']['percentile'] = music_gap(a.film)['gap_db']
        if words:
            g = music_gap(a.film, words, a.vo_offset)
            if g and g['method'] == 'words':
                bl['music']['words'] = g['gap_db']
        I, _ = loudness(a.film); bl['lufs'] = I
        bl['caption_y'] = next((c['detail']['median_y'] for c in R['checks'] if c['check'] == 'caption height'
                                and isinstance(c['detail'], dict)), None)
        json.dump(bl, open(a.write_baseline, 'w'), indent=1)
    json.dump(R, open(os.path.join(a.out, 'factory_check.json'), 'w'), indent=1)
    with open(os.path.join(a.out, 'factory_check.md'), 'w') as f:
        f.write(f"# factory_check: {os.path.basename(a.film)}: **{R['verdict']}**\n\n{R['size']} {fps:g} fps {fmt(dur)}\n\n")
        f.write('| rule | check | result | detail |\n|---|---|---|---|\n')
        for c in R['checks']:
            det = json.dumps(c['detail']) if not isinstance(c['detail'], str) else c['detail']
            f.write(f"| {c['rule']} | {c['check']} | {c['status']} | {det[:400]} |\n")
        if R['flags_sheet']:
            f.write(f"\nFlagged frames: {R['flags_sheet']}\n")
    print(open(os.path.join(a.out, 'factory_check.md')).read())
    sys.exit(1 if R['verdict'] == 'FAIL' else 0)


if __name__ == '__main__':
    main()
