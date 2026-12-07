#!/usr/bin/env python3
"""shot_sheet.py: the SHOT gate. Before any full render, aadi approves the film shot by shot (video factory, 2026-12-07).

1) Make the sheet from cheap stills (one per shot) or from a quick low-res preview video:
    python shot_sheet.py make --shots shots.json --out DIR [--video quick_preview.mp4] [--per-page 12]
   shots.json: [{"id": 1, "t0": 0.0, "t1": 2.1, "line": "If a pistol shrimp digs a burrow", "still": "s01.png"}, ...]
   ("still" is optional when --video is given: the middle frame of each shot is used.)
   Writes DIR/shots_p1.jpg, shots_p2.jpg ... (phone-readable, numbered tiles with time + line) and DIR/shot_status.json.

2) Record aadi's answer in his own words:
    python shot_sheet.py answer DIR "ok except 12, 30: eel too small; 30 face hidden"
   Shots he names become "fix" (with his words); the rest become "approved". "all ok" approves everything.

3) Render only what's approved, then re-send only the fixed shots:
    python shot_sheet.py list DIR approved|fix|pending     -> prints ids and frame ranges
Full renders read DIR/shot_status.json and render the approved shots. Fixed shots go back on a small sheet.
"""
import argparse, json, os, re, subprocess, sys, textwrap

TW, TH = 270, 480


def grab(video, t, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1',
                    '-vf', f'scale={TW}:{TH}', out])


def make(a):
    from PIL import Image, ImageDraw, ImageFont
    shots = json.load(open(a.shots))
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, '_tiles'); os.makedirs(tmp, exist_ok=True)
    try:
        font = ImageFont.truetype('DejaVuSans-Bold.ttf', 20); small = ImageFont.truetype('DejaVuSans.ttf', 15)
    except OSError:
        try:
            font = ImageFont.truetype('arialbd.ttf', 20); small = ImageFont.truetype('arial.ttf', 15)
        except OSError:
            font = small = ImageFont.load_default()
    tiles = []
    for s in shots:
        p = s.get('still')
        if (not p or not os.path.exists(p)) and a.video:
            p = os.path.join(tmp, f"shot_{s['id']:03d}.jpg"); grab(a.video, (s['t0'] + s['t1']) / 2, p)
        img = Image.open(p).convert('RGB').resize((TW, TH)) if p and os.path.exists(p) else Image.new('RGB', (TW, TH), 'gray')
        tile = Image.new('RGB', (TW, TH + 92), (20, 20, 20))
        tile.paste(img, (0, 0))
        d = ImageDraw.Draw(tile)
        d.rectangle([0, 0, 64, 30], fill=(250, 210, 40))
        d.text((6, 4), f"#{s['id']}", fill='black', font=font)
        d.text((6, TH + 4), f"{s['t0']:.1f}-{s['t1']:.1f} s", fill=(250, 210, 40), font=small)
        for k, ln in enumerate(textwrap.wrap(s.get('line', ''), 32)[:4]):
            d.text((6, TH + 22 + k * 17), ln, fill='white', font=small)
        tiles.append(tile)
    per = a.per_page; cols = 4
    pages = []
    for pg in range(0, len(tiles), per):
        chunk = tiles[pg:pg + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * TW, rows * (TH + 92)), 'black')
        for k, t in enumerate(chunk):
            sheet.paste(t, ((k % cols) * TW, (k // cols) * (TH + 92)))
        fn = os.path.join(a.out, f'shots_p{pg // per + 1}.jpg'); sheet.save(fn, quality=82); pages.append(fn)
    status = {str(s['id']): {'t0': s['t0'], 't1': s['t1'], 'line': s.get('line', ''), 'status': 'pending', 'note': ''}
              for s in shots}
    sp = os.path.join(a.out, 'shot_status.json')
    if os.path.exists(sp):   # keep earlier answers
        old = json.load(open(sp))
        for k, v in old.items():
            if k in status and v['status'] == 'approved':
                status[k] = v
    json.dump(status, open(sp, 'w'), indent=1)
    print('\n'.join(pages)); print(sp)


def answer(a):
    sp = os.path.join(a.dir, 'shot_status.json'); st = json.load(open(sp))
    txt = a.text.strip()
    if re.fullmatch(r'(all\s+)?(ok|okay|good|approved|yes)\.?', txt, re.I):
        named = {}
    else:
        m = re.search(r'except\s+(.*)', txt, re.I)
        body = m.group(1) if m else txt
        head = re.split(r'[:\-–]', body, maxsplit=1)[0]
        ids = re.findall(r'\d+', head)
        named = {i: txt for i in ids}
    for k, v in st.items():
        if k in named:
            v['status'], v['note'] = 'fix', named[k]
        elif v['status'] != 'fix' or not named:
            v['status'] = 'approved'
    json.dump(st, open(sp, 'w'), indent=1)
    print({s: sum(1 for v in st.values() if v['status'] == s) for s in ('approved', 'fix', 'pending')})


def lst(a):
    st = json.load(open(os.path.join(a.dir, 'shot_status.json')))
    for k, v in st.items():
        if v['status'] == a.which:
            print(k, f"{v['t0']:.2f}-{v['t1']:.2f}", v['note'])


ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest='cmd', required=True)
m = sub.add_parser('make'); m.add_argument('--shots', required=True); m.add_argument('--out', required=True)
m.add_argument('--video'); m.add_argument('--per-page', type=int, default=12)
an = sub.add_parser('answer'); an.add_argument('dir'); an.add_argument('text')
li = sub.add_parser('list'); li.add_argument('dir'); li.add_argument('which', choices=['approved', 'fix', 'pending'])
a = ap.parse_args()
{'make': make, 'answer': answer, 'list': lst}[a.cmd](a)
