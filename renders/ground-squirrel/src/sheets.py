# build look board sheets: python3 src/sheets.py FRAMES_DIR OUT_DIR VERSION
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, O, V = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(O, exist_ok=True)
REF = '/mnt/project-files/production/factory/reference/lockopia_v3WXL9ANqIU/'
REFS = '/home/user/gs/refs/'
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
except Exception: font = ImageFont.load_default()
W, H = 360, 640
def tile(p, w=W, h=H):
    im = Image.open(p).convert('RGB'); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1))); x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))
names = ['L01_map', 'L02_hero', 'L03_face', 'L04_alert', 'L05_ambush', 'L06_snakehead', 'L07_cut_entrance', 'L08_pups', 'L09_cut_nest']
S = Image.new('RGB', (W * 5, 60 + (H + 40) * 2), 'white'); d = ImageDraw.Draw(S)
d.text((10, 14), 'Ground squirrel look board %s (9 frames)' % V, fill='black', font=font)
for i, n in enumerate(names):
    x = (i % 5) * W; y = 60 + (i // 5) * (H + 40); S.paste(tile(os.path.join(F, n + '.png')), (x, y)); d.text((x + 8, y + H + 6), n, fill='black', font=font)
S.save(os.path.join(O, 'lookboard_%s_sheet.jpg' % V), quality=90)
pairs = [('key_01_t0.2.jpg', 'L01_map', 'wide'), ('key_04_t15.6.jpg', 'L02_hero', 'action'), ('key_05_t17.6.jpg', 'L08_pups', 'action 2'),
         ('key_10_t56.1.jpg', 'L03_face', 'close-up'), ('key_12_t70.6.jpg', 'L06_snakehead', 'close-up 2')]
S = Image.new('RGB', (W * 5, 50 + H * 2 + 50), 'white'); d = ImageDraw.Draw(S)
d.text((10, 12), 'Lockopia reference (top) vs ours %s (bottom)' % V, fill='black', font=font)
for i, (r, n, lab) in enumerate(pairs):
    S.paste(tile(REF + r), (i * W, 50)); S.paste(tile(os.path.join(F, n + '.png')), (i * W, 50 + H + 4)); d.text((i * W + 8, 50 + 2 * H + 12), lab, fill='black', font=font)
S.save(os.path.join(O, 'lookboard_%s_vs_lockopia.jpg' % V), quality=90)
ph = ['sq1.jpg', 'sq2.jpg', 'sn_c.jpg', 'sn_Crotalus_oreganus_oreganus_448009896.jpg']; ours = ['L02_hero', 'L03_face', 'L05_ambush', 'L06_snakehead']
S = Image.new('RGB', (W * 4, 50 + H * 2 + 4), 'white'); d = ImageDraw.Draw(S)
d.text((10, 12), 'Real photos (top, Wikimedia CC) vs ours %s (bottom)' % V, fill='black', font=font)
for i in range(4):
    S.paste(tile(REFS + ph[i]), (i * W, 50)); S.paste(tile(os.path.join(F, ours[i] + '.png')), (i * W, 54 + H))
S.save(os.path.join(O, 'lookboard_%s_vs_photos.jpg' % V), quality=90)
