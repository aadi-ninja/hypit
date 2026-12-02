#!/usr/bin/env python3
"""colourcheck.py: colour against the house style (Gates 3, 4, 5). Needs numpy + ffmpeg.

    python colourcheck.py still1.png [still2.jpg ...] --ref production/style-reference/frames --out DIR
        [--contrast hero=x0,y0,x1,y1:soil=x0,y0,x1,y1@still1.png ...] [--sat-tol 0.08] [--val-tol 0.10]

Checks
  palette   Mean saturation and value of each still against the mean of the style-reference frames
            (beaver round 6: saturation about 0.47, value about 0.69). Fails when a still is more than
            --sat-tol below the reference saturation ("dull / muddy") or --val-tol away in value.
  contrast  Colour difference (CIELAB delta E) between two boxes in one still, e.g. the hero's fur and
            the soil behind it. Fails under --min-de (default 20). The first prairie dog and its soil
            were nearly the same colour.
A snowy or night film is meant to be paler or darker: pass a --ref folder of the approved Gate 3 stills
for that film instead, and say so in the report.
Output: DIR/colourcheck.json, DIR/colourcheck.txt. Exit code 1 on any failure.
"""
import argparse, glob, json, os, subprocess, sys
import numpy as np


def load(path, w=360):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    W, H = int(out[0]), int(out[1])
    h = int(round(H * w / W))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-frames:v', '1', '-vf', f'scale={w}:{h}:flags=area',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32) / 255, W / w


def sat_val(im):
    mx, mn = im.max(2), im.min(2)
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return float(s.mean()), float(mx.mean())


def lab(rgb):
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def box_mean(im, box, scale):
    x0, y0, x1, y1 = [int(round(v / scale)) for v in box]
    return im[y0:y1, x0:x1].reshape(-1, 3).mean(0)


def short(p):
    return '/'.join(os.path.normpath(p).replace('\\', '/').split('/')[-3:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stills', nargs='+')
    ap.add_argument('--ref', required=True, help='folder of style-reference frames')
    ap.add_argument('--out', default='colourcheck_out')
    ap.add_argument('--contrast', action='append', default=[],
                    help='nameA=x0,y0,x1,y1:nameB=x0,y0,x1,y1@still (full-resolution pixel boxes)')
    ap.add_argument('--sat-tol', type=float, default=0.08)
    ap.add_argument('--val-tol', type=float, default=0.10)
    ap.add_argument('--min-de', type=float, default=20)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    refs = sorted(glob.glob(os.path.join(a.ref, '*.png')) + glob.glob(os.path.join(a.ref, '*.jpg')))
    rs = [sat_val(load(p)[0]) for p in refs]
    rsat, rval = float(np.mean([r[0] for r in rs])), float(np.mean([r[1] for r in rs]))
    rows, fails = [], 0
    for p in a.stills:
        s, v = sat_val(load(p)[0])
        ok = s >= rsat - a.sat_tol and abs(v - rval) <= a.val_tol
        fails += not ok
        rows.append({'still': p, 'saturation': round(s, 3), 'value': round(v, 3), 'ok': ok})
    con = []
    for spec in a.contrast:
        pairs, still = spec.split('@')
        (na, ba), (nb, bb) = [x.split('=') for x in pairs.split(':')]
        im, sc = load(still)
        L = lab(im)
        ca, cb = box_mean(L, [float(t) for t in ba.split(',')], sc), box_mean(L, [float(t) for t in bb.split(',')], sc)
        de = float(np.linalg.norm(ca - cb))
        ok = de >= a.min_de
        fails += not ok
        con.append({'still': still, 'a': na, 'b': nb, 'delta_e': round(de, 1), 'ok': ok})
    res = {'reference': {'frames': len(refs), 'saturation': round(rsat, 3), 'value': round(rval, 3)},
           'stills': rows, 'contrast': con, 'pass': fails == 0}
    json.dump(res, open(os.path.join(a.out, 'colourcheck.json'), 'w'), indent=1)
    L = [f'COLOURCHECK  {"PASS" if res["pass"] else "FAIL"}   reference sat {rsat:.2f} value {rval:.2f} ({len(refs)} frames)']
    L += [f'  {"ok  " if r["ok"] else "FAIL"} {short(r["still"]):45s} sat {r["saturation"]:.2f}  value {r["value"]:.2f}' for r in rows]
    L += [f'  {"ok  " if c["ok"] else "FAIL"} contrast {c["a"]} vs {c["b"]} in {short(c["still"])}: delta E {c["delta_e"]} (min {a.min_de})' for c in con]
    txt = '\n'.join(L)
    open(os.path.join(a.out, 'colourcheck.txt'), 'w').write(txt + '\n')
    print(txt)
    sys.exit(0 if res['pass'] else 1)


if __name__ == '__main__':
    main()
