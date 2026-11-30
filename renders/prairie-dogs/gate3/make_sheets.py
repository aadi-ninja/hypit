# Gate 3 sheets from the rendered frames: turnaround grid, expression strip, environment still, motion clip (or stills grid).
import os, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

def font(n):
    for f in ('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()

def label(im, text, xy, n=34):
    d = ImageDraw.Draw(im); F = font(n); d.text(xy, text, font=F, fill='white', stroke_width=4, stroke_fill='black')

def main(work, out, still=False):
    T = lambda d, f: os.path.join(work, d, 'f_%05d.jpg' % f)
    if os.path.exists(T('turn', 101)):
        rows = ['mum on all fours', 'mum sitting up', 'pup sitting up', 'coyote']; views = ['side', 'front', 'three_q', 'back']
        g = Image.new('RGB', (4 * 480, 4 * 270))
        for r, who in enumerate(rows):
            for c, v in enumerate(views):
                im = Image.open(T('turn', 101 + r * 4 + c)).resize((480, 270))
                label(im, ('%s  %s' % (who, v.replace('_', ' '))).upper(), (10, 6), 24); g.paste(im, (c * 480, r * 270))
        g.save(os.path.join(out, 'characters_turnaround.jpg'), quality=90)
        EX = ['calm', 'scared', 'determined', 'happy', 'sleepy']; s = Image.new('RGB', (5 * 360, 2 * 360))
        for r, who in enumerate(('mum', 'coyote')):
            for j, ex in enumerate(EX):
                im = Image.open(T('turn', 117 + r * 5 + j)); w, h = im.size; im = im.crop(((w - h) // 2, 0, (w + h) // 2, h)).resize((360, 360))
                label(im, ex.upper(), (10, 8), 30); s.paste(im, (j * 360, r * 360))
        s.save(os.path.join(out, 'expressions.jpg'), quality=90)
    if os.path.exists(T('env', 90)): shutil.copy(T('env', 90), os.path.join(out, 'environment.jpg'))
    if os.path.exists(T('env', 91)): shutil.copy(T('env', 91), os.path.join(out, 'environment_storm.jpg'))
    if still:
        fr = [45, 200, 300, 450, 560, 620]; g = Image.new('RGB', (len(fr) * 360, 640))
        for i, f in enumerate(fr):
            for r, c in enumerate(('pd', 'coy')):
                if os.path.exists(T('m_' + c, f)): g.paste(Image.open(T('m_' + c, f)).resize((360, 320)), (i * 360, r * 320))
        g.save(os.path.join(out, 'motion_stills.jpg'), quality=90)
    elif glob.glob(os.path.join(work, 'm_pd', 'f_*.jpg')):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '60', '-i', os.path.join(work, 'm_pd', 'f_%05d.jpg'),
                        '-framerate', '60', '-i', os.path.join(work, 'm_coy', 'f_%05d.jpg'), '-filter_complex', '[0:v][1:v]vstack=inputs=2',
                        '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'motion_test.mp4')], check=True)
    print('SHEETS ->', out, sorted(os.listdir(out)))
