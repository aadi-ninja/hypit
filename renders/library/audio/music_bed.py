"""Full-energy music bed: no quiet intro, sections chained on bar starts so the beat never stutters (aadi, wombat v6 final).
Finds the beat grid (librosa), snaps each section start to the nearest onset peak (the downbeat transient), then chains sections:
the next section enters at full level 10 ms before its downbeat, the previous one keeps playing past the join and fades out
(equal-power cosine, --xf s), so every join lands exactly on the grid with the downbeat at full punch.
After the last section the track plays on naturally to the film end, with a --fade_out s fade.
  python -I music_bed.py --music track.mp3 --dur 152.4 --sections 37.20:74.33,92.30:129.40 --order 0,1,0,1 --out bed.wav [--check]
--sections: track seconds of the full-energy sections (start = downbeat, end = the next section's downbeat in the original).
Prints the join times on the film timeline and, with --check, the beat intervals 2 s either side of each join.
"""
import argparse, subprocess, numpy as np, os
ap = argparse.ArgumentParser()
ap.add_argument('--music', default=r'D:/renders/library/audio/crystal_skies_sped_up.mp3')
ap.add_argument('--ffmpeg', default='ffmpeg'); ap.add_argument('--out', required=True)
ap.add_argument('--dur', type=float, required=True); ap.add_argument('--sections')
ap.add_argument('--from_start', action='store_true', help='play the track from its first sound (no fade-in), repeating whole bars ONCE mid-track to fill --dur')
ap.add_argument('--bpm', type=float, default=103.36); ap.add_argument('--grid', type=float, default=37.20, help='a known downbeat (track s)')
ap.add_argument('--loop_win', default='60:95', help='track seconds where the loop may sit'); ap.add_argument('--loop_xf', type=float, default=0.025)
ap.add_argument('--order', default=None, help='section indices in play order, repeated as needed (default 0,1,0,1,...)')
ap.add_argument('--xf', type=float, default=0.4); ap.add_argument('--fade_out', type=float, default=2.2)
ap.add_argument('--check', action='store_true')
a = ap.parse_args()
SR = 48000
raw = subprocess.run([a.ffmpeg, '-v', 'error', '-i', a.music, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
Y = np.frombuffer(raw, np.float32).reshape(-1, 2)
import librosa
mono = librosa.resample(Y.mean(1), orig_sr=SR, target_sr=22050)
oenv = librosa.onset.onset_strength(y=mono, sr=22050, hop_length=256)
def snap(t, w=0.06):                          # nearest onset-strength peak to t (the downbeat transient)
    f0, f1 = librosa.time_to_frames([t - w, t + w], sr=22050, hop_length=256)
    return float(librosa.frames_to_time(f0 + int(np.argmax(oenv[f0:f1 + 1])), sr=22050, hop_length=256))
if a.from_start:                             # aadi (wombat v6b): the song from its very first sound, ONE short bar loop in the middle
    thr = 10 ** (-40 / 20); i0 = int(np.argmax(np.abs(Y).max(1) > thr)); t0 = i0 / SR
    BAR = 4 * 60.0 / a.bpm; extra = a.dur - (len(Y) / SR - t0); kb = max(0, int(np.ceil(extra / BAR - 1e-9)))
    lo, hi = (float(x) for x in a.loop_win.split(':'))
    S = librosa.feature.melspectrogram(y=mono, sr=22050, hop_length=256, n_mels=64); S = np.log1p(S)
    NB = int(librosa.time_to_frames(kb * BAR, sr=22050, hop_length=256))
    def bar_vec(t): f0 = int(librosa.time_to_frames(t, sr=22050, hop_length=256)); v = S[:, f0:f0 + NB].ravel(); return (v - v.mean()) / (v.std() + 1e-9)
    cands = []
    n = int(np.ceil((lo - a.grid) / BAR))
    while a.grid + n * BAR <= hi:
        d = snap(a.grid + n * BAR)
        if kb and d - kb * BAR > 0: c = float(np.dot(bar_vec(d), bar_vec(d - kb * BAR)) / len(bar_vec(d)))   # what should follow d vs what plays again
        else: c = -1
        cands.append((c, d)); n += 1
    c, d = max(cands) if kb else (0, None)
    back = snap(d - kb * BAR) if kb else None
    xf = int(a.loop_xf * SR); N = int(round(a.dur * SR))
    if kb:
        A_ = Y[i0:int(d * SR) + xf // 2].copy(); B_ = Y[int(back * SR) - xf // 2:].copy()
        g = np.linspace(0, np.pi / 2, xf)[:, None]; A_[-xf:] *= np.cos(g); B_[:xf] *= np.sin(g)
        bed = np.concatenate([A_[:-xf], A_[-xf:] + B_[:xf], B_[xf:]])
    else: bed = Y[i0:].copy()
    if len(bed) >= N: bed = bed[:N].copy(); fo = int(1.5 * SR); bed[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None]
    else: bed = np.concatenate([bed, np.zeros((N - len(bed), 2), np.float32)])
    subprocess.run([a.ffmpeg, '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', a.out], input=bed.astype(np.float32).tobytes(), check=True)
    print('first sound in the track: %.3f s; track left %.3f s; film %.3f s -> %d bar(s) of %.4f s repeated' % (t0, len(Y) / SR - t0, a.dur, kb, BAR))
    if kb:
        print('bar candidates (similarity, track downbeat):', ', '.join('%.3f@%.2f' % x for x in cands))
        jf, bf = d - t0, back - t0
        mmss = lambda x: '%d:%05.2f' % (int(x // 60), x % 60)
        print('LOOP: track %.2f jumps back to %.2f; film: jumps at %s back to track %s, so film %s-%s replays track %.2f-%.2f (%.2f s), xfade %.0f ms equal power on the downbeat'
              % (d, back, mmss(jf), mmss(bf), mmss(bf), mmss(jf), back, d, d - back, a.loop_xf * 1000))
        print('track end reached at film %.3f s (film %.3f s)%s' % ((len(Y) / SR - t0) + (d - back), a.dur, '; trimmed, 1.5 s fade' if (len(Y) / SR - t0) + (d - back) >= a.dur else '; ends before the film, silence after'))
        if a.check:
            m = librosa.resample(bed.mean(1), orig_sr=SR, target_sr=22050)
            _, bf_ = librosa.beat.beat_track(y=m, sr=22050, hop_length=256); bt = librosa.frames_to_time(bf_, sr=22050, hop_length=256)
            T_ = float(np.median(np.diff(bt))); w = bt[(bt > jf - 2.2) & (bt < jf + 2.2)]
            print('beat intervals 2 s around the loop: %s (median %.4f, max off %.3f s)' % (' '.join('%.3f' % x for x in np.diff(w)), T_, np.abs(np.diff(w) - T_).max()))
    raise SystemExit
secs = []
for s in a.sections.split(','):
    s0, s1 = (float(x) for x in s.split(':')); secs.append((snap(s0), snap(s1)))
order = [int(x) for x in a.order.split(',')] if a.order else []
N = int(round(a.dur * SR)); bed = np.zeros((N, 2), np.float32)
pos, i, joins, plan = 0, 0, [], []
xf = int(a.xf * SR); pre = int(0.010 * SR)
while pos < N:
    k = order[i] if i < len(order) else i % len(secs); s0, s1 = secs[k]
    last = (pos + int((s1 - s0) * SR)) >= N or (order and i == len(order) - 1)
    a0 = int(s0 * SR); a1 = len(Y) if last else int(s1 * SR) + xf      # play on past the section end: tail for the fade (or to the end)
    seg = Y[max(0, a0 - (pre if pos else 0)):a1].copy()
    off = pos - (pre if pos else 0)
    if pos:                                                            # 10 ms fade-in just before the downbeat (no click), full level on it
        seg[:pre] *= np.linspace(0, 1, pre)[:, None]
    if not last:                                                       # tail past the section end fades out (equal power cosine)
        n_tail = a1 - int(s1 * SR); seg[len(seg) - n_tail:] *= np.cos(np.linspace(0, np.pi / 2, n_tail))[:, None]
    n = min(len(seg), N - off); bed[off:off + n] += seg[:n]
    plan.append((k, s0, s1 if not last else s0 + (N - pos) / SR, pos / SR))
    if last: break
    pos += int((s1 - s0) * SR); joins.append(pos / SR); i += 1
fo = int(a.fade_out * SR); bed[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None]
subprocess.run([a.ffmpeg, '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', a.out], input=bed.tobytes(), check=True)
for k, s0, s1, t in plan: print('section %d: track %.2f-%.2f s -> film %.2f s' % (k, s0, s1, t))
print('joins on the film timeline (s):', ', '.join('%.2f' % j for j in joins))
if a.check:
    m = librosa.resample(bed.mean(1), orig_sr=SR, target_sr=22050)
    _, bf = librosa.beat.beat_track(y=m, sr=22050, hop_length=256); bt = librosa.frames_to_time(bf, sr=22050, hop_length=256)
    T = float(np.median(np.diff(bt))); print('bed tempo %.2f bpm (beat %.4f s)' % (60 / T, T))
    for j in joins:
        w = bt[(bt > j - 2.2) & (bt < j + 2.2)]; d = np.diff(w)
        print('join %.2f: beat intervals %s  (max off-grid %.3f s)' % (j, ' '.join('%.3f' % x for x in d), np.abs(d - T).max() if len(d) else -1))
