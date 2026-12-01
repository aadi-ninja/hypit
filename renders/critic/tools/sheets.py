#!/usr/bin/env python3
"""sheets.py: turn a video into image sheets a critic can actually look at. Needs numpy + ffmpeg.

A critic cannot watch an mp4. It looks at these sheets instead, so they decide what it can catch.

    # every beat, start to finish: N frames per second, 4x3 tiles per sheet, timestamp on each tile
    python sheets.py film.mp4 --out DIR --every 0.25 [--from 12.0 --to 30.0]

    # frames at given times (contact frames, label pops, beat starts) + guides for the caption band
    python sheets.py film.mp4 --out DIR --at 13.15 17.4 30.9 --guides

    # motion strip: 8 consecutive frames, cropped, for flicker / foot slide / clipping at one moment
    python sheets.py film.mp4 --out DIR --strip 48.4 --frames 8 [--box x0,y0,x1,y1]

    # loop seam: last frame next to first frame
    python sheets.py film.mp4 --out DIR --loop

--guides draws the caption band (76-84% of height) in red and the YouTube Shorts UI zones
(bottom 18% and right 12%, where the title and buttons sit on a phone) in blue, so the critic can see
any label, bubble or subject that sits under them.
"""
import argparse, json, os, subprocess
import numpy as np

FONT = None  # timestamps are drawn as simple blocks + digits from a tiny built-in bitmap font

DIG = {  # 3x5 bitmap digits
    '0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111',
    '4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001001001001',
    '8': '111101111101111', '9': '111101111001111', '.': '000000000000010', 's': '000011010001110',
    ':': '000010000010000', '-': '000000111000000', ' ': '000000000000000'}


def stamp(im, text, scale=3):
    h = 5 * scale + 4 * 2
    w = len(text) * 4 * scale + 4
    im[:h, :w] = (0, 0, 0)
    for k, ch in enumerate(text):
        bits = DIG.get(ch, DIG[' '])
        for i, b in enumerate(bits):
            if b == '1':
                r, c = divmod(i, 3)
                y, x = 4 + r * scale, 2 + k * 4 * scale + c * scale
                im[y:y + scale, x:x + scale] = (255, 255, 0)
    return im


def probe(p):
    j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                            'stream=width,height,r_frame_rate:format=duration', '-of', 'json', p]))
    s = j['streams'][0]
    n, d = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(n) / float(d), float(j['format']['duration'])


def grab(p, t, w, h, n=1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', p, '-frames:v', str(n),
                          '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    k = len(raw) // (w * h * 3)
    return [np.frombuffer(raw[i * w * h * 3:(i + 1) * w * h * 3], np.uint8).reshape(h, w, 3).copy() for i in range(k)]


def guides(im):
    h, w = im.shape[:2]
    for y in (int(0.76 * h), int(0.84 * h)):
        im[y:y + 2] = (255, 40, 40)
    y = int(0.82 * h)
    im[y:y + 1, ::4] = (60, 120, 255)
    x = int(0.88 * w)
    im[::4, x:x + 1] = (60, 120, 255)
    return im


def save(im, path):
    h, w = im.shape[:2]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-',
                    '-q:v', '3', path], input=np.ascontiguousarray(im).tobytes(), check=True)
    return path


def tile(ims, cols):
    h, w = ims[0].shape[:2]
    rows = (len(ims) + cols - 1) // cols
    out = np.full((rows * (h + 4), cols * (w + 4), 3), 255, np.uint8)
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        out[r * (h + 4):r * (h + 4) + h, c * (w + 4):c * (w + 4) + w] = im
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--out', default='sheets')
    ap.add_argument('--every', type=float)
    ap.add_argument('--from', dest='t0', type=float, default=0)
    ap.add_argument('--to', dest='t1', type=float)
    ap.add_argument('--at', type=float, nargs='*')
    ap.add_argument('--strip', type=float)
    ap.add_argument('--frames', type=int, default=8)
    ap.add_argument('--box')
    ap.add_argument('--loop', action='store_true')
    ap.add_argument('--guides', action='store_true')
    ap.add_argument('--tile-w', type=int, default=270, help='tile width in px (270 = phone-ish size)')
    ap.add_argument('--cols', type=int, default=4)
    ap.add_argument('--rows', type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    W, H, fps, dur = probe(a.video)
    tw = a.tile_w
    th = int(round(H * tw / W / 2)) * 2
    made = []

    def frame_at(t, w=tw, h=th):
        f = grab(a.video, t, w, h)
        if not f:
            return None
        im = f[0]
        if a.guides:
            guides(im)
        return stamp(im, f'{t:.2f}s')

    if a.every:
        t1 = a.t1 if a.t1 is not None else dur
        ts = list(np.arange(a.t0, t1, a.every))
        per = a.cols * a.rows
        for k in range(0, len(ts), per):
            ims = [im for im in (frame_at(t) for t in ts[k:k + per]) if im is not None]
            if ims:
                made.append(save(tile(ims, a.cols), os.path.join(a.out, f'sheet_{ts[k]:07.2f}s.jpg')))
    if a.at:
        ims = [im for im in (frame_at(t, 540, int(round(H * 540 / W / 2)) * 2) for t in a.at) if im is not None]
        for k in range(0, len(ims), 3):
            made.append(save(tile(ims[k:k + 3], 3), os.path.join(a.out, f'at_{a.at[k]:07.2f}s.jpg')))
    if a.strip is not None:
        fr = grab(a.video, a.strip, W, H, a.frames)
        if a.box:
            x0, y0, x1, y1 = [int(v) for v in a.box.split(',')]
            fr = [f[y0:y1, x0:x1] for f in fr]
        fr = [stamp(f.copy(), f'{a.strip + i / fps:.3f}') for i, f in enumerate(fr)]
        made.append(save(tile(fr, min(4, len(fr))), os.path.join(a.out, f'strip_{a.strip:07.2f}s.jpg')))
    if a.loop:
        last = None
        for back in (1.5, 3, 6, 12):  # seeking right at the end can return nothing; step back until a frame decodes
            last = frame_at(max(0, dur - back / fps), 540, int(round(H * 540 / W / 2)) * 2)
            if last is not None:
                break
        first = frame_at(0, 540, int(round(H * 540 / W / 2)) * 2)
        if last is not None and first is not None:
            made.append(save(tile([last, first], 2), os.path.join(a.out, 'loop_last_vs_first.jpg')))
    print('\n'.join(made))


if __name__ == '__main__':
    main()
