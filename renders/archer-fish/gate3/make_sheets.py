# Gate 3 sheets from the rendered frames (frame numbers: see build_gate3.py):
#   characters_turnaround.jpg (fish row, dragonfly row, each ending with aadi's reference photo), expressions.jpg,
#   closeups.jpg, scale.jpg, environment_1..4.jpg, motion_test.mp4 (wide | fish cam | dragonfly cam) or motion_stills.jpg
import os, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REFS = os.path.join(HERE, 'refs')

def font(n):
    for f in ('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default()

def label(im, text, xy, n=34):
    d = ImageDraw.Draw(im); d.text(xy, text, font=font(n), fill='white', stroke_width=4, stroke_fill='black')

def fit(path, w, h, text=None, contain=False):
    im = Image.open(path).convert('RGB')
    if contain:
        s = min(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)))
        c = Image.new('RGB', (w, h), (20, 24, 28)); c.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); im = c
    else:
        s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)))
        l, t = (im.width - w) // 2, (im.height - h) // 2; im = im.crop((l, t, l + w, t + h))
    if text: label(im, text, (10, 6), 22)
    return im

def main(work, out, still=False, ff='ffmpeg'):
    T = lambda d, f: os.path.join(work, d, 'f_%05d.jpg' % f)
    R = lambda n: os.path.join(REFS, n + '.jpg')
    if os.path.exists(T('turn', 101)):
        views = ['side', 'front', 'three-quarter', 'back']; g = Image.new('RGB', (5 * 480, 2 * 270))
        for r, (who, f0, ref) in enumerate((('archer fish', 101, 'user_fish'), ('dragonfly', 105, 'user_dragonfly'))):
            for c, v in enumerate(views): g.paste(fit(T('turn', f0 + c), 480, 270, ('%s  %s' % (who, v)).upper()), (c * 480, r * 270))
            if os.path.exists(R(ref)): g.paste(fit(R(ref), 480, 270, "AADI'S REFERENCE", contain=True), (4 * 480, r * 270))
        g.save(os.path.join(out, 'characters_turnaround.jpg'), quality=90)
        EX = ['calm', 'determined', 'surprised', 'happy']; s = Image.new('RGB', (4 * 400, 2 * 300))
        for r, f0 in enumerate((109, 113)):
            for j, ex in enumerate(EX):
                if os.path.exists(T('turn', f0 + j)): s.paste(fit(T('turn', f0 + j), 400, 300, ex.upper()), (j * 400, r * 300))
        s.save(os.path.join(out, 'expressions.jpg'), quality=90)
        c = Image.new('RGB', (3 * 480, 2 * 400))
        for i, (f, t) in enumerate(((117, 'FISH: BIG EYE, POINTED SNOUT'), (118, 'SHOOTING: GILL COVERS SNAP'), (119, 'DRAGONFLY: RED/GREY EYES'),
                                     (120, 'WING: RED-BROWN NET, CLEAR TIP'), (121, 'DRAGONFLY IN FLIGHT'))):
            if os.path.exists(T('turn', f)): c.paste(fit(T('turn', f), 480, 400, t), ((i % 3) * 480, (i // 3) * 400))
        c.save(os.path.join(out, 'closeups.jpg'), quality=90)
        if all(os.path.exists(T('turn', f)) for f in (122, 123)):
            a, b = Image.open(T('turn', 122)), Image.open(T('turn', 123)); w, h = a.size
            sc = Image.new('RGB', (2 * 800, h)); sc.paste(a.crop((w // 2 - 400, 0, w // 2 + 400, h)), (0, 0)); sc.paste(b.crop((w // 2 - 400, 0, w // 2 + 400, h)), (800, 0))
            label(sc, 'SCALE, SAME CAMERA: FISH ~20 CM | DRAGONFLY ~4 CM', (10, 8), 30); sc.save(os.path.join(out, 'scale.jpg'), quality=90)
    for i, f in enumerate((90, 91, 92, 93)):
        if os.path.exists(T('env', f)): shutil.copy(T('env', f), os.path.join(out, 'environment_%d.jpg' % (i + 1)))
    cams = ('wide', 'fish', 'fly')
    if still:
        fr = [60, 112, 119, 200, 290, 301, 305, 312, 321]; g = Image.new('RGB', (len(fr) * 240, 3 * 427))
        for i, f in enumerate(fr):
            for r, c in enumerate(cams):
                if os.path.exists(T('m_' + c, f)): g.paste(Image.open(T('m_' + c, f)).resize((240, 427)), (i * 240, r * 427))
        g.save(os.path.join(out, 'motion_stills.jpg'), quality=90)
    elif glob.glob(os.path.join(work, 'm_wide', 'f_*.jpg')):
        args = [ff, '-loglevel', 'error', '-y']
        for c in cams: args += ['-framerate', '30', '-i', os.path.join(work, 'm_' + c, 'f_%05d.jpg')]
        subprocess.run(args + ['-filter_complex', '[0:v][1:v][2:v]hstack=inputs=3', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p',
                               '-movflags', '+faststart', os.path.join(out, 'motion_test.mp4')], check=True)
    print('SHEETS ->', out, sorted(os.listdir(out)))
