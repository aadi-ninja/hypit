# v013 measurements on the env stills: near grass band vs far plain delta E (CIE76, box means), night value, night hue vs sunset.
# usage: python measure_v013.py <env_dir> [out_json]
import sys, json, colorsys
from PIL import Image
import numpy as np

def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def box(a, b):
    x0, y0, x1, y1 = b; return a[y0:y1, x0:x1].reshape(-1, 3)

# boxes picked from the v013 stills (1080x1920); re-checked by eye in boxes_*.jpg
BOX = {
    'f_00090': {'near': (60, 1120, 1040, 1270), 'far': (260, 520, 560, 740)},
    'f_00091': {'near': (60, 1120, 1040, 1270), 'far': (260, 520, 560, 740)},
    'f_00092': {'near': (40, 1450, 1040, 1880), 'far': (40, 630, 320, 740)},   # close night uses its own camera
    'f_00093': {'near': (40, 1450, 1040, 1880), 'far': (340, 670, 780, 745)},
}
LAND = (0, 800, 1080, 1300)   # ground region for hue (sky and soil cross-section excluded)
env = sys.argv[1]; R = {}
for f, bx in BOX.items():
    im = Image.open(f'{env}/{f}.jpg').convert('RGB'); a = np.asarray(im)
    L = lab(a); r = {}
    for k, b in bx.items():
        r[k + '_lab'] = [round(v, 1) for v in box(L, b).mean(0)]
        r[k + '_std_L'] = round(float(box(L, b)[:, 0].std()), 1)
    r['dE_near_far'] = round(float(np.linalg.norm(np.array(r['near_lab']) - np.array(r['far_lab']))), 1)
    hsv = np.asarray(im.convert('HSV'), float) / 255.0
    r['value_frame'] = round(float(hsv[..., 2].mean()), 3)
    land = box(a.astype(float), LAND); r['value_land'] = round(float(land.max(1).mean() / 255), 3)
    lm = box(L, LAND).mean(0); r['land_lab'] = [round(v, 1) for v in lm]
    m = land.mean(0); r['land_B_minus_R'] = round(float(m[2] - m[0]), 1)
    h, s, v = colorsys.rgb_to_hsv(*(m / 255)); r['land_hue_deg'] = round(h * 360, 1)
    R[f] = r
    # box overlay for checking what each box holds
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for k, b in bx.items(): d.rectangle(b, outline=(255, 0, 255) if k == 'near' else (0, 255, 255), width=5)
    im.resize((540, 960)).save(f'{env}/../boxes_{f}.jpg', quality=85)
for n, s in (('wide', ('f_00091', 'f_00090')), ('close', ('f_00092', 'f_00093'))):
    a, b = R[s[0]], R[s[1]]
    R['night_vs_sunset_' + n] = {'d_b*': round(a['land_lab'][2] - b['land_lab'][2], 1), 'd_a*': round(a['land_lab'][1] - b['land_lab'][1], 1),
                                 'd_B_minus_R': round(a['land_B_minus_R'] - b['land_B_minus_R'], 1),
                                 'near_d_b*': round(a['near_lab'][2] - b['near_lab'][2], 1), 'far_d_b*': round(a['far_lab'][2] - b['far_lab'][2], 1),
                                 'cooler': a['land_lab'][2] < b['land_lab'][2] and a['land_B_minus_R'] > b['land_B_minus_R']}
print(json.dumps(R, indent=1))
if len(sys.argv) > 2: json.dump(R, open(sys.argv[2], 'w'), indent=1)
