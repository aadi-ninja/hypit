#!/usr/bin/env python3
"""avcheck.py: sound checks on a film or a VO file (Gates 2, 5, 6). Needs numpy + ffmpeg.

    python avcheck.py film.mp4 --out DIR [--events events.json] [--stem sfx.wav] [--fps 30] [--vo vo.wav]
        [--lufs -14] [--lufs-tol 2] [--floor -60] [--sync-frames 2] [--video-check]

Checks
  loudness   Integrated loudness (EBU R128) and true peak. Default target -15 ±1.5 LUFS (-16.5 to -13.5),
             true peak under -1 dBTP.
  floor      Noise floor of the VO (--vo, or the input when it has no video): RMS of the quietest 0.2 s stretches (clean ElevenLabs VO measures about -86 dBFS). Hiss shows up as a floor above --floor dBFS.
  sync       Every expected sound (events.json: [{"name": "bite", "t": 13.15}, ...] or a film cues.json
             with lists of times) must have an onset within --sync-frames frames of its contact time.
             Uses --stem (the SFX-only mix) when given; on the full mix speech onsets can hide a missing SFX,
             so the result is marked "weak" without a stem.
  length     Audio and video durations match within one frame (when the input has video).
Output: DIR/avcheck.json, DIR/avcheck.txt. Exit code 1 on any failure.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

SR = 16000


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def loudness(path):
    r = run(['ffmpeg', '-nostats', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    txt = r.stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', txt)
    tp = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', txt)
    lra = re.findall(r'LRA:\s+(-?[\d.]+) LU', txt)
    return (float(i[-1]) if i else None, float(tp[-1]) if tp and tp[-1] != '-inf' else None,
            float(lra[-1]) if lra else None)


def pcm(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


def durations(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration', '-of', 'json', path])
    d = {}
    for s in json.loads(r.stdout).get('streams', []):
        if 'duration' in s:
            d[s['codec_type']] = float(s['duration'])
    return d


def onsets(x, hop=160, win=512):
    """Spectral-flux onset times (s)."""
    n = (len(x) - win) // hop
    if n <= 2:
        return np.array([])
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    fr = x[idx] * np.hanning(win)[None, :]
    mag = np.abs(np.fft.rfft(fr, axis=1))
    mag = np.log1p(100 * mag)
    flux = np.maximum(mag[1:] - mag[:-1], 0).sum(1)
    flux = np.r_[0, flux]
    k = 25
    med = np.array([np.median(flux[max(0, i - k):i + k]) for i in range(len(flux))])
    thr = med + 1.5 * flux.std() * 0.5
    peaks = [i for i in range(1, len(flux) - 1) if flux[i] > thr[i] and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1]]
    return np.array(peaks) * hop / SR


def load_events(path):
    j = json.load(open(path))
    ev = []
    if isinstance(j, list):
        for e in j:
            ev.append((e.get('name', 'event'), float(e['t'])))
        return ev
    # film cues.json: any list of numbers, or of dicts with 't'/'t0', counts as sound events
    skip = {'labels', 'glides', 'cloud', 'insults'}  # visual cues, not sounds
    for k, v in j.items():
        if k in skip or not isinstance(v, list):
            continue
        for e in v:
            if isinstance(e, (int, float)):
                ev.append((k, float(e)))
            elif isinstance(e, dict) and ('t' in e or 't0' in e):
                ev.append((k, float(e.get('t', e.get('t0')))))
    return sorted(ev, key=lambda x: x[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('media')
    ap.add_argument('--out', default='avcheck_out')
    ap.add_argument('--events')
    ap.add_argument('--stem')
    ap.add_argument('--vo', help='VO-only file for the hiss / noise-floor check (a full mix has music under it)')
    ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--lufs', type=float, default=-15)
    ap.add_argument('--lufs-tol', type=float, default=1.5)
    ap.add_argument('--floor', type=float, default=-60)
    ap.add_argument('--sync-frames', type=float, default=2)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    res, fails = {'media': a.media}, {}
    I, TP, LRA = loudness(a.media)
    res['loudness'] = {'integrated_lufs': I, 'true_peak_dbtp': TP, 'lra': LRA}
    if 'video' in durations(a.media):  # a raw VO file is mixed later, so only report its level
        fails['loudness'] = int(I is None or abs(I - a.lufs) > a.lufs_tol or (TP is not None and TP > -1.0))

    x = pcm(a.media)
    has_video = 'video' in durations(a.media)
    fx = pcm(a.vo) if a.vo else (None if has_video else x)   # music hides the floor in a full mix
    w = int(0.2 * SR)
    if fx is not None and len(fx) > w:
        rms = np.sqrt(np.convolve(fx * fx, np.ones(w) / w, 'valid')[::w // 4] + 1e-12)
        db = 20 * np.log10(rms)
        floor = float(np.percentile(db, 1))
    else:
        floor = None
    res['noise_floor_dbfs'] = round(floor, 1) if floor is not None else None
    fails['floor'] = int(floor is not None and floor > a.floor)

    if a.events:
        ev = load_events(a.events)
        src = pcm(a.stem) if a.stem else x
        on = onsets(src)
        tol = a.sync_frames / a.fps
        rows = []
        for name, t in ev:
            if len(on) == 0:
                rows.append({'name': name, 't': t, 'onset': None, 'off_frames': None, 'ok': False}); continue
            j = int(np.argmin(np.abs(on - t)))
            off = float(on[j] - t)
            rows.append({'name': name, 't': round(t, 3), 'onset': round(float(on[j]), 3),
                         'off_frames': round(off * a.fps, 1), 'ok': abs(off) <= tol})
        res['sync'] = {'source': 'stem' if a.stem else 'full mix (weak: speech can hide a missing sound)',
                       'tolerance_frames': a.sync_frames, 'events': rows}
        fails['sync'] = sum(1 for r in rows if not r['ok'])

    d = durations(a.media)
    if 'video' in d and 'audio' in d:
        res['durations'] = d
        fails['length'] = int(abs(d['video'] - d['audio']) > 1.0 / a.fps + 0.02)

    res['fails'] = fails
    res['pass'] = not any(fails.values())
    json.dump(res, open(os.path.join(a.out, 'avcheck.json'), 'w'), indent=1)
    L = [f'AVCHECK {os.path.basename(a.media)}  {"PASS" if res["pass"] else "FAIL"}',
         f'  loudness  {I} LUFS (target {a.lufs}±{a.lufs_tol}), true peak {TP} dBTP, LRA {LRA}',
         f'  floor     {res["noise_floor_dbfs"]} dBFS (limit {a.floor})' + ('' if res['noise_floor_dbfs'] is not None else '  (skipped: pass --vo)')]
    if 'sync' in res:
        bad = [r for r in res['sync']['events'] if not r['ok']]
        L.append(f'  sync      {len(bad)} of {len(res["sync"]["events"])} sounds off by more than {a.sync_frames} frames  [{res["sync"]["source"]}]')
        L += [f'     {r["name"]:10s} at {r["t"]:7.2f}s  nearest onset {r["onset"]}  ({r["off_frames"]} frames)' for r in bad[:40]]
    if 'durations' in res:
        L.append(f'  length    video {d["video"]:.3f}s audio {d["audio"]:.3f}s')
    txt = '\n'.join(L)
    open(os.path.join(a.out, 'avcheck.txt'), 'w').write(txt + '\n')
    print(txt)
    sys.exit(0 if res['pass'] else 1)


if __name__ == '__main__':
    main()
