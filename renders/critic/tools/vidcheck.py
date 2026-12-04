#!/usr/bin/env python3
"""vidcheck.py: picture checks on a finished film or clip (Gate 3 clips, Gate 4 animatic, Gate 5/6 films).

Needs only numpy and ffmpeg/ffprobe on PATH. Runs on the render PC or in the cloud.

    python vidcheck.py film.mp4 --out DIR [--allow-cuts 29.9 ...] [--hold-s 0.6] [--max-hold-pct 15]

Checks
  cuts      Hard cuts (frame difference spike). bru3D never cuts, so any cut not listed in --allow-cuts fails.
  holds     Stretches where the camera and picture are nearly still for longer than --hold-s; fails when
            they add up to more than --max-hold-pct of the film. (The first prairie-dog camera held still 42%.)
  black     Black or near-black frames (dropped renders).
  frozen    Exact duplicate frames in a run of 3+ (render gaps spliced badly).
  jumps     1-7 frame glitches the cut test is too coarse for (added 2026-12-04 after the horned lizard v007
            'weird cuts': a wing through the lens, an outline blob, a 360-degree flip on a 60 fps in-between frame).
            A frame whose difference to the previous one is over --jump-x times the local median (+-6 frames, itself
            excluded) and over --jump-min. Spikes closer than 0.15 s are one event. Any event not in --allow-jumps fails.
Flicker is NOT detected here: a pixel test on the prairie-dog films could not tell z-fighting from grass
shimmer (tested 2026-12-01). Use scenecheck.py (coplanar faces in the .blend) and motion strips
(sheets.py --strip) that the critic looks at.
Output: DIR/vidcheck.json, DIR/vidcheck.txt. Exit code 1 when any check fails.
"""
import argparse, json, os, subprocess, sys
import numpy as np


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height,r_frame_rate:format=duration', '-of', 'json', path])
    j = json.loads(out)
    s = j['streams'][0]
    n, d = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(n) / float(d), float(j['format']['duration'])


def frames(path, w, h):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo',
           '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
    size = w * h * 3
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--out', default='vidcheck_out')
    ap.add_argument('--scale', type=int, default=180, help='analysis width in px (height keeps aspect)')
    ap.add_argument('--hold-s', type=float, default=0.6)
    ap.add_argument('--hold-thr', type=float, default=0.6, help='mean abs frame diff below this = still')
    ap.add_argument('--allow-cuts', type=float, nargs='*', default=[], help='times (s) where a cut is intended')
    ap.add_argument('--max-hold-pct', type=float, default=15.0)
    ap.add_argument('--jump-x', type=float, default=2.2, help='jump: diff over this many times the local median')
    ap.add_argument('--jump-min', type=float, default=10.0, help='jump: and a diff over this (mean abs, 0-255)')
    ap.add_argument('--allow-jumps', type=float, nargs='*', default=[], help='times (s) where a jump is intended')
    a = ap.parse_args()

    W, H, fps, dur = probe(a.video)
    w = a.scale
    h = int(round(H * w / W / 2)) * 2
    os.makedirs(a.out, exist_ok=True)

    prev = None
    diffs, blacks, dup_run, frozen = [], [], 0, []

    i = -1
    for f in frames(a.video, w, h):
        i += 1
        fi = f.astype(np.int16)
        if f.mean() < 8:
            blacks.append(i)
        if prev is not None:
            d = np.abs(fi - prev).mean()
            diffs.append(d)
            if d == 0:
                dup_run += 1
                if dup_run == 2:
                    frozen.append(i - 2)
            else:
                dup_run = 0
        prev = fi

    n = i + 1
    diffs = np.array(diffs) if diffs else np.zeros(1)

    # cuts: spike well above the local median
    cuts = []
    for k in range(len(diffs)):
        lo, hi = max(0, k - 8), min(len(diffs), k + 9)
        loc = np.median(np.r_[diffs[lo:k], diffs[k + 1:hi]]) if hi - lo > 1 else 0
        if diffs[k] > 18 and diffs[k] > 6 * max(loc, 1.0):
            t = (k + 1) / fps
            if not any(abs(t - c) < 0.2 for c in a.allow_cuts):
                cuts.append(round(t, 3))

    # jumps: short glitches (1-7 frames) -- every spike over jump_x x the local median, grouped into events
    spk = []
    for k in range(len(diffs)):
        lo, hi = max(0, k - 6), min(len(diffs), k + 7)
        loc = np.median(np.r_[diffs[lo:k], diffs[k + 1:hi]]) if hi - lo > 1 else 0
        if diffs[k] > a.jump_min and diffs[k] > a.jump_x * max(loc, 2.0):
            spk.append(((k + 1) / fps, float(diffs[k]), float(loc)))
    jumps = []
    for t, d, loc in spk:
        if jumps and t - jumps[-1]['t1'] < 0.15:
            jumps[-1]['t1'] = round(t, 3); jumps[-1]['n'] += 1; jumps[-1]['peak'] = round(max(jumps[-1]['peak'], d), 1)
        else:
            jumps.append({'t0': round(t, 3), 't1': round(t, 3), 'n': 1, 'peak': round(d, 1), 'local': round(loc, 1)})
    jumps = [j for j in jumps if not any(j['t0'] - 0.2 <= x <= j['t1'] + 0.2 for x in a.allow_jumps)]

    # holds
    still = diffs < a.hold_thr
    holds, run = [], 0
    for k, s in enumerate(np.r_[still, False]):
        if s:
            run += 1
        else:
            if run / fps >= a.hold_s:
                holds.append({'t0': round((k - run + 1) / fps, 2), 't1': round((k + 1) / fps, 2), 's': round(run / fps, 2)})
            run = 0
    hold_pct = 100 * sum(x['s'] for x in holds) / max(dur, 1e-6)

    res = {
        'video': a.video, 'fps': fps, 'frames': n, 'duration_s': round(dur, 2), 'analysis_size': [w, h],
        'cuts': cuts,
        'holds': holds, 'hold_pct': round(hold_pct, 1),
        'black_frames': blacks[:50], 'frozen_runs_start': frozen[:50], 'jumps': jumps,
    }
    fails = {
        'cuts': len(cuts),
        'holds': int(hold_pct > a.max_hold_pct),
        'black': len(blacks),
        'frozen': len(frozen),
        'jumps': len(jumps),
    }
    res['fails'] = fails
    res['pass'] = not any(fails.values())
    with open(os.path.join(a.out, 'vidcheck.json'), 'w') as fh:
        json.dump(res, fh, indent=1)
    lines = [f'VIDCHECK {os.path.basename(a.video)}  {n} frames @ {fps:g} fps  {"PASS" if res["pass"] else "FAIL"}']
    lines.append(f'  cuts     {len(cuts)}  {cuts[:20]}')
    lines.append(f'  holds    {hold_pct:.1f}% of the film still (limit {a.max_hold_pct}%)  ' +
                 ', '.join(f'{x["t0"]}-{x["t1"]}s' for x in holds[:20]))
    lines.append(f'  black    {len(blacks)}   frozen runs {len(frozen)}')
    lines.append(f'  jumps    {len(jumps)}  ' + ', '.join(f'{j["t0"]}-{j["t1"]}s ({j["n"]} fr, {j["peak"]} vs {j["local"]})' for j in jumps[:20]))
    txt = '\n'.join(lines)
    open(os.path.join(a.out, 'vidcheck.txt'), 'w').write(txt + '\n')
    print(txt)
    sys.exit(0 if res['pass'] else 1)


if __name__ == '__main__':
    main()
