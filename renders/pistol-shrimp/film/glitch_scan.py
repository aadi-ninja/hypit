# Full-frame glitch scan (horned lizard lesson): flags frames whose change from the previous frame is > 3x the local median
# (flashes, one-frame snaps, camera pops, objects through the lens). Writes a strip of 6 frames around every spike.
#   python glitch_scan.py FRAMES_DIR [pattern] [--allow f1,f2]   (allow = frames with an intended flash, e.g. the bubble collapse)
import sys, os, glob, json
import numpy as np
from PIL import Image
D = sys.argv[1]; PAT = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'f_*.png'
ALLOW = set(int(x) for x in sys.argv[sys.argv.index('--allow') + 1].split(',')) if '--allow' in sys.argv else set()
fs = sorted(glob.glob(os.path.join(D, PAT)))
prev = None; diffs = []
for f in fs:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    diffs.append(0.0 if prev is None else float(np.abs(a - prev).mean())); prev = a
flags = []
for i in range(1, len(diffs)):
    lo, hi = max(1, i - 8), min(len(diffs), i + 9)
    med = float(np.median(diffs[lo:hi])) + 0.4
    if diffs[i] > 3 * med and diffs[i] > 2.0:
        n = int(os.path.basename(fs[i]).split('_')[-1].split('.')[0])
        flags.append(dict(frame=n, diff=round(diffs[i], 2), median=round(med, 2), allowed=n in ALLOW))
for fl in flags:
    i = [k for k, f in enumerate(fs) if f.endswith('%04d.png' % fl['frame']) or f.endswith('%04d.jpg' % fl['frame'])][0]
    strip = [Image.open(fs[j]).convert('RGB').resize((180, 320)) for j in range(max(0, i - 3), min(len(fs), i + 3))]
    s = Image.new('RGB', (180 * len(strip), 320))
    for k, im in enumerate(strip): s.paste(im, (180 * k, 0))
    s.save(os.path.join(D, 'spike_%04d.jpg' % fl['frame']))
json.dump(dict(frames=len(fs), flags=flags, max_diff=max(diffs) if diffs else 0), open(os.path.join(D, 'glitch_scan.json'), 'w'), indent=1)
print('frames', len(fs), 'spikes', len(flags), 'unexpected', len([f for f in flags if not f['allowed']]))
for f in flags: print(f)
