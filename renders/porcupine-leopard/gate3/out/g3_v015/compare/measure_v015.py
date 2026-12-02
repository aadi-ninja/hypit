# v015 env-still measurements.
#  1. near grass vs far plain ON the boundary line: per column, find where the far plain (a* ~ 0) turns into green grass (a* < -8),
#     then compare a strip just above (far) with a strip just below (near). Columns hit by trees/termites/animals are skipped.
#  2. night value, ground hue angle (CIE LCh h = atan2(b*, a*)) for near grass, far plain and the whole ground band, sunset vs night.
# usage: python measure_v015.py <env_dir> <out_json> [tag]
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw

def lab(rgb):
    c = np.asarray(rgb, float) / 255.0; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883]); f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def hue(l): return round(math.degrees(math.atan2(l[2], l[1])) % 360, 1)
def de(a, b): return round(float(np.linalg.norm(np.asarray(a) - np.asarray(b))), 1)

# search window for the boundary (y range) and columns to use, per still; boxes for the ground-hue reading (same as v013/v014)
CFG = {
    'f_00090': dict(y=(450, 900), x=(100, 1060), near=(60, 1120, 1040, 1270), far=(260, 520, 560, 740), land=(0, 800, 1080, 1300)),
    'f_00091': dict(y=(450, 900), x=(100, 1060), near=(60, 1120, 1040, 1270), far=(260, 520, 560, 740), land=(0, 800, 1080, 1300)),
    'f_00092': dict(y=(600, 1000), x=(20, 820), near=(40, 1450, 1040, 1880), far=(40, 630, 320, 740), land=(0, 800, 1080, 1300)),
    'f_00093': dict(y=(600, 1000), x=(100, 1060), near=(40, 1450, 1040, 1880), far=(340, 670, 780, 745), land=(0, 800, 1080, 1300)),
}
GAP, BAND = 6, 16          # skip 6 px either side of the line (blade tips), then a 16 px strip
env, outp = sys.argv[1], sys.argv[2]; tag = sys.argv[3] if len(sys.argv) > 3 else ''
R = {}
for f, c in CFG.items():
    im = Image.open(f'{env}/{f}.jpg').convert('RGB'); L = lab(np.asarray(im)); H, W = L.shape[:2]
    y0, y1 = c['y']; above, below, ys = [], [], []
    for x in range(c['x'][0], c['x'][1], 4):
        col = L[y0:y1, max(0, x - 2):x + 3].mean(1)                      # 5 px wide column
        a = np.convolve(col[:, 1], np.ones(9) / 9, 'same')
        far_like = (a > -6) & (col[:, 0] > 30)
        idx = None
        for i in range(12, len(a) - 30):
            if far_like[i - 12:i].all() and (a[i:i + 24] < -8).mean() > 0.8: idx = i; break
        if idx is None: continue
        yb = y0 + idx
        fa = L[yb - GAP - BAND:yb - GAP, max(0, x - 2):x + 3].reshape(-1, 3); nb = L[yb + GAP:yb + GAP + BAND, max(0, x - 2):x + 3].reshape(-1, 3)
        if fa[:, 0].std() > 8 or fa[:, 0].mean() < 30: continue          # trunk, termite or animal in the far strip
        above.append(fa.mean(0)); below.append(nb.mean(0)); ys.append((x, yb))
    r = {}
    if above:
        A, B = np.array(above), np.array(below); per = np.linalg.norm(A - B, axis=1)
        r['boundary'] = dict(columns=len(ys), dE_mean=round(float(per.mean()), 1), dE_median=round(float(np.median(per)), 1),
                             dE_p10=round(float(np.percentile(per, 10)), 1), dE_of_means=de(A.mean(0), B.mean(0)),
                             far_lab=[round(v, 1) for v in A.mean(0)], near_lab=[round(v, 1) for v in B.mean(0)],
                             line_y_min=int(min(y for _, y in ys)), line_y_max=int(max(y for _, y in ys)))
    m = lambda b: L[b[1]:b[3], b[0]:b[2]].reshape(-1, 3).mean(0)
    for k in ('near', 'far', 'land'):
        v = m(c[k]); r[k + '_lab'] = [round(x, 1) for x in v]; r[k + '_hue_deg'] = hue(v); r[k + '_chroma'] = round(float(math.hypot(v[1], v[2])), 1)
    r['dE_near_far_boxes'] = de(m(c['near']), m(c['far']))
    hsv = np.asarray(im.convert('HSV'), float) / 255.0; r['value_frame'] = round(float(hsv[..., 2].mean()), 3)
    R[f] = r
    d = ImageDraw.Draw(im)
    for x, yb in ys:
        d.line((x, yb - GAP - BAND, x, yb - GAP), fill=(0, 255, 255), width=3); d.line((x, yb + GAP, x, yb + GAP + BAND), fill=(255, 0, 255), width=3)
    im.crop((0, c['y'][0] - 50, 1080, c['y'][1] + 50)).resize((540, (c['y'][1] - c['y'][0] + 100) // 2)).save(f'{env}/../boundary_{f}.jpg', quality=88)
for n, (night, sun) in (('wide', ('f_00091', 'f_00090')), ('close', ('f_00092', 'f_00093'))):
    a, b = R[night], R[sun]
    R['night_vs_sunset_' + n] = {k + '_hue_sunset_night': [b[k + '_hue_deg'], a[k + '_hue_deg']] for k in ('near', 'far', 'land')}
    R['night_vs_sunset_' + n]['value_sunset_night'] = [b['value_frame'], a['value_frame']]
json.dump(R, open(outp, 'w'), indent=1); print(json.dumps(R, indent=1))
