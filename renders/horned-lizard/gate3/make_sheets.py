# Gate 3 sheets from the rendered frames (frame numbers: see build_gate3.py):
#   characters_turnaround.jpg (lizard / lizard puffed / hawk perched / hawk wings open, each row ends with a real photo),
#   expressions.jpg, closeups.jpg, old_vs_new.jpg (scale + old hero), environment_*.jpg, motion_test.mp4 (two lanes stacked)
import os, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REFS = os.path.join(HERE, 'refs')

def font(n):
    for f in ('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()

def label(im, text, xy, n=34):
    d = ImageDraw.Draw(im); d.text(xy, text, font=font(n), fill='white', stroke_width=4, stroke_fill='black')

def fit(path, w, h, text=None):
    im = Image.open(path).convert('RGB'); s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)))
    l, t = (im.width - w) // 2, (im.height - h) // 2; im = im.crop((l, t, l + w, t + h))
    if text: label(im, text, (10, 6), 22)
    return im

def main(work, out, still=False, ff='ffmpeg', mfr=()):
    T = lambda d, f: os.path.join(work, d, 'f_%05d.jpg' % f)
    R = lambda n: os.path.join(REFS, n + '.jpg')
    if os.path.exists(T('turn', 101)):
        rows = [('lizard', 101, 'lizard2_threequarter', ['side', 'front', 'three q', 'back']), ('lizard PUFFED', 105, 'lizard3_top_side', ['side', 'front', 'three q', 'back']),
                ('hawk perched', 109, 'hawk2_ferruginous_perched', ['side', 'front', 'three q', 'back']), ('hawk wings open', 113, 'hawk1_redtailed_flight', ['top', 'below', 'front', 'side'])]
        g = Image.new('RGB', (5 * 480, 4 * 270))
        for r, (who, f0, ref, views) in enumerate(rows):
            for c, v in enumerate(views):
                if os.path.exists(T('turn', f0 + c)): g.paste(fit(T('turn', f0 + c), 480, 270, ('%s  %s' % (who, v)).upper()), (c * 480, r * 270))
            if os.path.exists(R(ref)): g.paste(fit(R(ref), 480, 270, 'REAL PHOTO'), (4 * 480, r * 270))
        g.save(os.path.join(out, 'characters_turnaround.jpg'), quality=90)
        EX = ['calm', 'scared', 'determined', 'happy', 'sleepy']; s = Image.new('RGB', (5 * 360, 2 * 360))
        for r, f0 in enumerate((117, 122)):
            for j, ex in enumerate(EX):
                if os.path.exists(T('turn', f0 + j)): s.paste(fit(T('turn', f0 + j), 360, 360, ex.upper()), (j * 360, r * 360))
        s.save(os.path.join(out, 'expressions.jpg'), quality=90)
        c = Image.new('RGB', (5 * 400, 2 * 400))
        items = ((127, 'CROWN OF HORNS', 'lizard1_head'), (128, 'SPOTS, SPINES, SIDE FRINGE', 'lizard3_top_side'), (132, 'FLATTENED (HIDING)', None),
                 (129, 'HAWK: HOOKED BEAK, CERE, BROW', 'hawk3_head_closeup'), (130, 'YELLOW FEET, BLACK TALONS', 'hawk1_redtailed_flight'))
        for i, (f, t, ref) in enumerate(items):
            if os.path.exists(T('turn', f)): c.paste(fit(T('turn', f), 400, 400, t), (i * 400, 0))
            if ref and os.path.exists(R(ref)): c.paste(fit(R(ref), 400, 400, 'REAL PHOTO'), (i * 400, 400))
        c.save(os.path.join(out, 'closeups.jpg'), quality=90)
        if os.path.exists(T('turn', 131)):
            o = Image.new('RGB', (2 * 800, 450))
            o.paste(fit(T('turn', 131), 800, 450, 'SCALE (same camera): LIZARD ~12 cm | HAWK ~55 cm'), (0, 0))
            if os.path.exists(T('turn', 133)): o.paste(fit(T('turn', 133), 800, 450, 'OLD HERO (PORCUPINE BASE) | NEW HERO'), (800, 0))
            o.save(os.path.join(out, 'old_vs_new.jpg'), quality=90)
    for f, nm in ((90, 'environment_wide.jpg'), (91, 'environment_ant_nest.jpg'), (92, 'environment_puddle.jpg'), (93, 'environment_bush_hide.jpg')):
        if os.path.exists(T('env', f)): shutil.copy(T('env', f), os.path.join(out, nm))
    if still:
        fr = [40, 120, 180, 230, 350, 440]; g = Image.new('RGB', (len(fr) * 360, 640))
        for i, f in enumerate(fr):
            for r, c in enumerate(('liz', 'hawk')):
                if os.path.exists(T('m_' + c, f)): g.paste(Image.open(T('m_' + c, f)).resize((360, 320)), (i * 360, r * 320))
        g.save(os.path.join(out, 'motion_stills.jpg'), quality=90)
    elif glob.glob(os.path.join(work, 'mfilm', 'f_*.jpg')):          # v002: the film's action beats, in order, at 30 fps
        sq = os.path.join(work, 'mseq'); shutil.rmtree(sq, ignore_errors=True); os.makedirs(sq)
        fs = [f for f in mfr if os.path.exists(T('mfilm', f))]
        for i, f in enumerate(fs): shutil.copyfile(T('mfilm', f), os.path.join(sq, 'f_%05d.jpg' % (i + 1)))
        subprocess.run([ff, '-loglevel', 'error', '-y', '-framerate', '30', '-i', os.path.join(sq, 'f_%05d.jpg'), '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p',
                        '-movflags', '+faststart', os.path.join(out, 'motion_test.mp4')], check=True)
        open(os.path.join(out, 'motion_test_frames.txt'), 'w').write('film frames (30 fps) in order: ' + ','.join(map(str, fs)))
    print('SHEETS ->', out, sorted(os.listdir(out)))
