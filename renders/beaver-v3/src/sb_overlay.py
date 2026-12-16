# 2D overlay (no 3D rendering): captions band, labels + arrows, waterline; storyboard sheets; animatic with the VO
import json, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
K = '/home/user/hypit/renders/beaver-v3/gate4'; OUT = '/mnt/project-files/beaver-pilot/v3/gate4'; TMP = '/tmp/claude-0/v3/sbo'; os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1920; CAP_Y = int(H * 0.80); BAND = (CAP_Y - 90, CAP_Y + 90)
FB = '/tmp/claude-0/fonts/Poppins-Bold.ttf'
cap_f = ImageFont.truetype(FB, 78); lab_f = ImageFont.truetype(FB, 54); sm = ImageFont.truetype(FB, 22); md = ImageFont.truetype(FB, 26)
shots = json.load(open(f'{K}/shots.json'))
words = json.load(open('/tmp/claude-0/v3/words_raw.json'))
for w in words: w['s'] /= 0.91; w['e'] /= 0.91
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'his', 'he', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from'}
CH = []; cur = []
for w in words:
    cur.append(w)
    bare = w['w'].strip('.,!?').lower()
    if bare in SMALL and len(cur) < 3 and not w['w'][-1] in '.,!?': continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def caption_at(t0, t1):
    tm = min(t0 + 0.35, (t0 + t1) / 2)
    best = min(CH, key=lambda c: 0 if c[0]['s'] <= tm <= c[-1]['e'] + 0.15 else min(abs(c[0]['s'] - tm), abs(c[-1]['e'] - tm)))
    return ' '.join(w['w'].strip('.,!?') for w in best).upper()
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, a, b, col=(255, 255, 255), outline=(30, 22, 16)):
    for wdt, c in ((14, outline), (7, col)):
        d.line([a, b], fill=c, width=wdt)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = 34
    pts = [b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)), (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))]
    d.polygon(pts, fill=outline); 
    pts2 = [b, (b[0] - (L - 9) * math.cos(ang - 0.38), b[1] - (L - 9) * math.sin(ang - 0.38)), (b[0] - (L - 9) * math.cos(ang + 0.38), b[1] - (L - 9) * math.sin(ang + 0.38))]
    d.polygon(pts2, fill=col)
frames = []
for s in shots:
    n = s['n']; im = Image.open(f'{K}/out/sb_{n:04d}.png').convert('RGBA').resize((W, H)); d = ImageDraw.Draw(im)
    if s.get('waterline_xy'):
        (a, b) = s['waterline_xy']; x0, y0 = a; x1, y1 = b; steps = 24
        for i in range(0, steps, 2):
            p = (x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); q = (x0 + (x1 - x0) * (i + 1) / steps, y0 + (y1 - y0) * (i + 1) / steps)
            d.line([p, q], fill=(255, 255, 255), width=8)
        text(d, ((x0 + x1) / 2, min(y0, y1) - 40), 'WATERLINE', md, (255, 255, 255), (30, 22, 16), 4)
    if s.get('label'):
        ax, ay = s['label_xy']
        ly = ay - 330 if ay > 700 else ay + 330
        ly = max(160, min(ly, BAND[0] - 120)); lx = max(260, min(W - 260, ax + (120 if ax < W / 2 else -120)))
        tw = d.textlength(s['label'], font=lab_f)
        d.rounded_rectangle([lx - tw / 2 - 28, ly - 48, lx + tw / 2 + 28, ly + 48], radius=26, fill=(255, 205, 60), outline=(30, 22, 16), width=6)
        text(d, (lx, ly), s['label'], lab_f, (30, 22, 16), (30, 22, 16), 0)
        arrow(d, (lx, ly + (52 if ay > ly else -52)), (ax, ay - (20 if ay > ly else -20)))
    cap = caption_at(s['t'], s['end'])
    text(d, (W / 2 + 4, CAP_Y + 6), cap, cap_f, (30, 22, 16, 150), (30, 22, 16, 150), 7)
    text(d, (W / 2, CAP_Y), cap, cap_f, (255, 255, 255), (30, 22, 16), 6)
    p = f'{TMP}/o_{n:04d}.png'; im.convert('RGB').save(p); frames.append((p, s))
# sheets: 6 x 2 per page
TW, TH = 300, 533; cols, rows = 6, 2; per = cols * rows
pages = []
for pi in range(0, len(frames), per):
    sheet = Image.new('RGB', (cols * (TW + 20) + 20, rows * (TH + 150) + 70), (250, 247, 240)); d = ImageDraw.Draw(sheet)
    d.text((20, 18), 'Beaver v3 storyboard, page %d of %d (times = voiceover seconds)' % (pi // per + 1, math.ceil(len(frames) / per)), font=md, fill=(30, 22, 16))
    for k, (p, s) in enumerate(frames[pi:pi + per]):
        x = 20 + (k % cols) * (TW + 20); y = 64 + (k // cols) * (TH + 150)
        sheet.paste(Image.open(p).resize((TW, TH)), (x, y))
        d.text((x, y + TH + 6), '#%d  %.1f-%.1f s (%.1f s)' % (s['n'], s['t'], s['end'], s['end'] - s['t']), font=sm, fill=(30, 22, 16))
        # wrap description
        words_ = s['txt'].split(); line = ''; ly = y + TH + 34
        for w in words_:
            if d.textlength(line + ' ' + w, font=sm) > TW: d.text((x, ly), line.strip(), font=sm, fill=(80, 64, 52)); ly += 26; line = ''
            line += ' ' + w
        d.text((x, ly), line.strip(), font=sm, fill=(80, 64, 52))
    pp = f'{OUT}/storyboard_p{pi // per + 1}.jpg'; sheet.save(pp, quality=88); pages.append(pp)
# animatic: each frame held for its shot length, with the approved VO
lst = f'{TMP}/list.txt'
with open(lst, 'w') as fh:
    for p, s in frames: fh.write(f"file '{p}'\nduration {s['end'] - s['t'] if s['n'] > 1 else s['end']:.3f}\n")
    fh.write(f"file '{frames[-1][0]}'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', '/mnt/project-files/beaver-pilot/v3/vo/beaver_vo.wav',
                '-vf', 'fps=30,scale=720:1280', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '22', '-c:a', 'aac', '-b:a', '160k', '-shortest', f'{OUT}/animatic.mp4'], check=True)
print('pages', pages)
