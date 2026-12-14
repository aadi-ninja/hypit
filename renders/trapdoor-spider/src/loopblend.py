# final v4 (aadi: "the end is not looping correctly, the visuals"): dissolve the last N frames into frame 1,
# so the last frame IS the first frame and the Short loops seamlessly. Run on raw frames, before the overlay.
import sys, os, math
from PIL import Image
d = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 36
fs = sorted(f for f in os.listdir(d) if f.startswith('f_') and f.endswith('.jpg'))
first = Image.open(os.path.join(d, fs[0])).convert('RGB'); first.load()
for i, f in enumerate(fs[-N:]):
    u = (i + 1) / N; a = u * u * (3 - 2 * u)
    p = os.path.join(d, f); im = Image.open(p).convert('RGB')
    Image.blend(im, first, a).save(p, quality=95)
print('LOOPBLEND', N, 'frames into', fs[0], 'last', fs[-1])
