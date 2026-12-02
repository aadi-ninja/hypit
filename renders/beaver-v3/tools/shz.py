# Usage: python -I shz.py <folder_of_wav>   (Shazam-identifies the music in each .wav at several 12 s windows, writes shazam.json; Shazam rate-limits after ~6 clips, so space out runs)
import asyncio, glob, json, os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
from shazamio import Shazam
D = sys.argv[1]
async def main():
    sh = Shazam(); out = {}
    for w in sorted(glob.glob(os.path.join(D, '*.wav'))):
        vid = os.path.basename(w)[:-4]
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', w]).decode())
        res = []
        for st in [dur * 0.5, dur * 0.8]:
            await asyncio.sleep(20)
            seg = os.path.join(D, 'seg.mp3')
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(st), '-t', '12', '-i', w, '-ac', '1', '-ar', '44100', seg], check=True)
            try:
                r = await sh.recognize(seg); t = r.get('track')
                res.append((round(st), (t['title'], t['subtitle']) if t else None))
            except Exception as e: res.append((round(st), 'err %s' % e))
        out[vid] = res; print(vid, res, flush=True)
    json.dump(out, open(os.path.join(D, 'shazam.json'), 'w'), indent=1)
asyncio.run(main())
