# Gate 3 sheets from the rendered frames (frame numbers: see build_gate3.py):
#   characters_turnaround.jpg (wombat / joey / dingo, each row ends with a real photo)
#   expressions.jpg, closeups.jpg (claws, face, rump shield, dingo eye), old_vs_new.jpg (old hero/predator | new | photo + scale),
#   environment_dusk.jpg, environment_night.jpg, environment_tunnel_dusk.jpg, environment_chamber_night.jpg, motion_test.mp4 (or stills)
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

def main(work, out, still=False, ff='ffmpeg'):
    T = lambda d, f: os.path.join(work, d, 'f_%05d.jpg' % f)
    R = lambda n: os.path.join(REFS, n + '.jpg')
    if os.path.exists(T('turn', 101)):
        rows = [('wombat', 101, 'wombat_1'), ('joey', 105, 'wombat_1'), ('dingo', 109, 'dingo_1')]
        views = ['side', 'front', 'three_q', 'back']; g = Image.new('RGB', (5 * 480, 3 * 270))
        for r, (who, f0, ref) in enumerate(rows):
            for c, v in enumerate(views):
                g.paste(fit(T('turn', f0 + c), 480, 270, ('%s  %s' % (who, v.replace('_', ' '))).upper()), (c * 480, r * 270))
            if os.path.exists(R(ref)): g.paste(fit(R(ref), 480, 270, 'REAL PHOTO'), (4 * 480, r * 270))
        g.save(os.path.join(out, 'characters_turnaround.jpg'), quality=90)
        EX = ['calm', 'scared', 'determined', 'happy', 'sleepy']; s = Image.new('RGB', (5 * 360, 2 * 360))
        for r, f0 in enumerate((113, 118)):
            for j, ex in enumerate(EX):
                if os.path.exists(T('turn', f0 + j)): s.paste(fit(T('turn', f0 + j), 360, 360, ex.upper()), (j * 360, r * 360))
        s.save(os.path.join(out, 'expressions.jpg'), quality=90)
        c = Image.new('RGB', (4 * 480, 480))
        for i, (f, t) in enumerate(((123, 'DIGGING CLAWS'), (124, 'FACE: WIDE BARE NOSE, SMALL EYES'), (125, 'RUMP SHIELD (FLAT BACK END)'), (126, 'DINGO EYE'))):
            if os.path.exists(T('turn', f)): c.paste(fit(T('turn', f), 480, 480, t), (i * 480, 0))
        c.save(os.path.join(out, 'closeups.jpg'), quality=90)
        if all(os.path.exists(T('turn', f)) for f in (127, 128, 129, 130)):
            o = Image.new('RGB', (3 * 560, 2 * 400 + 420))
            for r, (old, new, ref, lab_old, lab_new) in enumerate(((129, 127, 'wombat_1', 'OLD HERO (BEAVER)', 'NEW: COMMON WOMBAT'), (130, 128, 'dingo_2', 'OLD PREDATOR (WOLF)', 'NEW: DINGO'))):
                o.paste(fit(T('turn', old), 560, 400, lab_old), (0, r * 400))
                o.paste(fit(T('turn', new), 560, 400, lab_new), (560, r * 400))
                if os.path.exists(R(ref)): o.paste(fit(R(ref), 560, 400, 'REAL PHOTO'), (1120, r * 400))
            ims = [Image.open(T('turn', f)) for f in (127, 128, 131)]; w, h = ims[0].size     # same camera + lens: true relative size
            sc = Image.new('RGB', (3 * 560, h))
            for i, im in enumerate(ims): sc.paste(im.crop((w // 2 - 280, 0, w // 2 + 280, h)), (i * 560, 0))
            sc = sc.crop((0, int(h * 0.3), 1680, int(h * 0.3) + 420))
            label(sc, 'SCALE (same camera): WOMBAT | DINGO | JOEY', (10, 8), 28); o.paste(sc, (0, 800))
            o.save(os.path.join(out, 'old_vs_new.jpg'), quality=90)
    for f, nm in ((90, 'environment_dusk.jpg'), (91, 'environment_night.jpg'), (92, 'environment_tunnel_dusk.jpg'), (93, 'environment_chamber_night.jpg')):
        if os.path.exists(T('env', f)): shutil.copy(T('env', f), os.path.join(out, nm))
    if still:
        fr = [60, 250, 420, 500, 570, 620, 800, 920]; g = Image.new('RGB', (len(fr) * 360, 640))
        for i, f in enumerate(fr):
            for r, c in enumerate(('wom', 'din')):
                if os.path.exists(T('m_' + c, f)): g.paste(Image.open(T('m_' + c, f)).resize((360, 320)), (i * 360, r * 320))
        g.save(os.path.join(out, 'motion_stills.jpg'), quality=90)
    elif glob.glob(os.path.join(work, 'm_wom', 'f_*.jpg')):
        subprocess.run([ff, '-loglevel', 'error', '-y', '-framerate', '60', '-i', os.path.join(work, 'm_wom', 'f_%05d.jpg'),
                        '-framerate', '60', '-i', os.path.join(work, 'm_din', 'f_%05d.jpg'), '-filter_complex', '[0:v][1:v]vstack=inputs=2',
                        '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'motion_test.mp4')], check=True)
    print('SHEETS ->', out, sorted(os.listdir(out)))
