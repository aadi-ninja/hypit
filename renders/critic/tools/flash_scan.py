# Scan raw frames for 1-3 frame flashes: brightness dips/peaks and frame-difference spikes.
# python flash_scan.py FRAMES_DIR OUT.json [--margin 2] [--th 4]
import sys, os, glob, json
import numpy as np
from PIL import Image
D, OUT = sys.argv[1], sys.argv[2]
a = sys.argv[3:]; M = int(a[a.index('--margin') + 1]) if '--margin' in a else 2; TH = float(a[a.index('--th') + 1]) if '--th' in a else 4.0
fs = sorted(glob.glob(os.path.join(D, 'f_*.jpg'))); num = lambda p: int(os.path.basename(p)[2:7])
if '--range' in a: r0, r1 = int(a[a.index('--range') + 1]), int(a[a.index('--range') + 2]); fs = [p for p in fs if r0 <= num(p) <= r1]
N = [num(p) for p in fs]
G = np.stack([np.asarray(Image.open(p).convert('L').resize((45, 80)), dtype=np.float32) for p in fs])
mean = G.reshape(len(G), -1).mean(1)
diff = np.r_[0, np.abs(G[1:] - G[:-1]).reshape(len(G) - 1, -1).mean(1)]
bad = set()
for i in range(1, len(N) - 1):
    # brightness: frame i (or i..i+2) off from the frames around it that agree with each other
    for w in (1, 2, 3):
        if i + w >= len(N): break
        l, r = mean[i - 1], mean[i + w]; seg = mean[i:i + w]
        if abs(l - r) < TH * 0.5 and np.all(np.abs(seg - (l + r) / 2) > TH): bad.update(range(i, i + w)); break
    # difference spike: much bigger than its neighbourhood (excluding itself), on both sides of a frame
    nb = np.r_[diff[max(1, i - 6):i], diff[i + 1:i + 7]]
    if len(nb) and diff[i] > 10 and diff[i] > 2.2 * max(np.median(nb), 2.0): bad.add(i); bad.add(i - 1)
fr = sorted({N[j] for i in bad for j in range(max(0, i - M), min(len(N), i + M + 1))})
ev = sorted({N[i] for i in bad})
json.dump({'events': ev, 'frames': fr}, open(OUT, 'w'))
print('%d frames scanned; %d flagged frames; %d to re-render' % (len(N), len(ev), len(fr)))
print('flagged (s):', ' '.join('%.2f' % ((n - 2) / 60) for n in ev))
