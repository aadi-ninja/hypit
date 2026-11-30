# Gate 3 sheets from the rendered frames: turnaround grid, expressions + close-ups, environment stills, motion clip (or stills grid).
import os, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

def font(n):
    for f in ('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()

def label(im, text, xy, n=34):
    d = ImageDraw.Draw(im); d.text(xy, text, font=font(n), fill='white', stroke_width=4, stroke_fill='black')

def main(work, out, still=False, ff='ffmpeg'):
    T = lambda d, f: os.path.join(work, d, 'f_%05d.jpg' % f)
    if os.path.exists(T('turn', 101)):
        rows = ['mum (ibex)', 'kid', 'snow leopard']; views = ['side', 'front', 'three_q', 'back']
        g = Image.new('RGB', (4 * 480, 3 * 270))
        for r, who in enumerate(rows):
            for c, v in enumerate(views):
                im = Image.open(T('turn', 101 + r * 4 + c)).resize((480, 270))
                label(im, ('%s  %s' % (who, v.replace('_', ' '))).upper(), (10, 6), 22); g.paste(im, (c * 480, r * 270))
        g.save(os.path.join(out, 'characters_turnaround.jpg'), quality=90)
        EX = ['calm', 'scared', 'determined', 'happy', 'sleepy']; s = Image.new('RGB', (5 * 360, 2 * 360))
        for r, who in enumerate(('mum', 'leopard')):
            for j, ex in enumerate(EX):
                im = Image.open(T('turn', 113 + r * 5 + j)); w, h = im.size; im = im.crop(((w - h) // 2, 0, (w + h) // 2, h)).resize((360, 360))
                label(im, ex.upper(), (10, 8), 30); s.paste(im, (j * 360, r * 360))
        s.save(os.path.join(out, 'expressions.jpg'), quality=90)
        c = Image.new('RGB', (3 * 640, 360))
        def sq(f):                                      # centre square crop of a 16:9 close-up
            im = Image.open(T('turn', f)); w, h = im.size; return im.crop(((w - h) // 2, 0, (w + h) // 2, h)).resize((320, 360))
        if os.path.exists(T('turn', 123)):              # hoof: from behind (pads, dewclaws) | from the front (the V between the toes)
            c.paste(sq(123), (0, 0))
            if os.path.exists(T('turn', 128)): c.paste(sq(128), (320, 0))
            label(c, 'HOOF: SPLIT TOES, PADS, DEWCLAWS', (10, 8), 26)
        if os.path.exists(T('turn', 124)): im = Image.open(T('turn', 124)).resize((640, 360)); label(im, 'EYE: SIDEWAYS BAR PUPIL', (10, 8), 26); c.paste(im, (640, 0))
        if all(os.path.exists(T('turn', f)) for f in (125, 126, 127)):      # same camera distance + lens per character -> true relative scale
            WS = (440, 300, 720); sc_ = Image.new('RGB', (sum(WS), 900)); x_ = 0
            for k, f in enumerate((125, 126, 127)):
                im = Image.open(T('turn', f)); w, h = im.size; sc_.paste(im.crop((w // 2 - WS[k] // 2, 0, w // 2 + WS[k] // 2, h)), (x_, 0)); x_ += WS[k]
            sc_ = sc_.crop((0, 190, sum(WS), 700)).resize((640, round(640 * 510 / sum(WS))))
            pad = Image.new('RGB', (640, 360), sc_.getpixel((5, 5))); pad.paste(sc_, (0, 360 - sc_.height))
            label(pad, 'SCALE: MUM, KID, LEOPARD', (10, 8), 26); c.paste(pad, (1280, 0))
        c.save(os.path.join(out, 'closeups.jpg'), quality=90)
    for f, nm in ((90, 'environment.jpg'), (91, 'environment_close.jpg')):
        if os.path.exists(T('env', f)): shutil.copy(T('env', f), os.path.join(out, nm))
    if still:
        fr = [60, 240, 420, 560, 690, 800]; g = Image.new('RGB', (len(fr) * 360, 640))
        for i, f in enumerate(fr):
            for r, c in enumerate(('goat', 'cat')):
                if os.path.exists(T('m_' + c, f)): g.paste(Image.open(T('m_' + c, f)).resize((360, 320)), (i * 360, r * 320))
        g.save(os.path.join(out, 'motion_stills.jpg'), quality=90)
    elif glob.glob(os.path.join(work, 'm_goat', 'f_*.jpg')):
        subprocess.run([ff, '-loglevel', 'error', '-y', '-framerate', '60', '-i', os.path.join(work, 'm_goat', 'f_%05d.jpg'),
                        '-framerate', '60', '-i', os.path.join(work, 'm_cat', 'f_%05d.jpg'), '-filter_complex', '[0:v][1:v]vstack=inputs=2',
                        '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'motion_test.mp4')], check=True)
    print('SHEETS ->', out, sorted(os.listdir(out)))
