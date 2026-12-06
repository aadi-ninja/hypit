"""Audio kit: VO + Crystal Skies (from 0:10, ducked under the voice) + SFX cues -> final mix.
Usage:
  python -I mix.py --vo vo.wav --cues cues.json --out mix.wav [--music D:/renders/library/audio/crystal_skies_sped_up.mp3] [--dur 109.4]
cues.json: {"cues": [{"sfx": "dig.mp3", "time": 1.2, "gain": 0.6}, ...]}  (time in seconds on the final timeline;
           sfx resolved against --sfxdir, default: the sfx/ folder next to this script)
Then mux: ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest final.mp4
Rules baked in: music starts at 10.0 s into the track (where the song really begins), sits about 8 LU under the voice,
sidechain-ducked under speech, 0.4 s fade-in, 2.2 s fade-out at the end; whole mix loudnorm -14 LUFS, true peak -1.5 dB.
The music file is commercial: put your copy at D:/renders/library/audio/crystal_skies_sped_up.mp3.
"""
import argparse, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC_START = 10.0
ap = argparse.ArgumentParser()
ap.add_argument('--vo', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--cues'); ap.add_argument('--sfxdir', default=os.path.join(HERE, 'sfx'))
ap.add_argument('--music', default=r'D:/renders/library/audio/crystal_skies_sped_up.mp3')
ap.add_argument('--music_start', type=float, default=MUSIC_START)
ap.add_argument('--under', type=float, default=8.0, help='music LU under the voice before ducking')
ap.add_argument('--dur', type=float)
ap.add_argument('--fadein', type=float, default=0.4, help='music fade-in s (0 = full level from the first frame, for a music_bed.py bed)')
ap.add_argument('--bed', help='music bed sections in track seconds, e.g. 10:54,72:148,20:60 (crossfaded)')
ap.add_argument('--no_music', action='store_true', help='VO + SFX only (no music file on this machine, e.g. a cloud animatic)')
a = ap.parse_args()
def loud(p, ss=0.0):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(ss), '-i', p, '-t', '110', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
T = a.dur or dur(a.vo)
if a.bed and not a.no_music:                 # a music bed spliced from track sections with 1.5 s crossfades (skips quiet breakdowns, covers the whole film)
    segs = [tuple(float(x) for x in s_.split(':')) for s_ in a.bed.split(',')]
    bed = os.path.splitext(a.out)[0] + '_musicbed.wav'; ins, fl = [], []
    for i, (s0, s1) in enumerate(segs): ins += ['-ss', str(s0), '-t', str(s1 - s0), '-i', a.music]
    prev = '[0:a]'
    for i in range(1, len(segs)):
        o = '[x%d]' % i; fl.append('%s[%d:a]acrossfade=d=1.5:c1=tri:c2=tri%s' % (prev, i, o)); prev = o
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + (['-filter_complex', ';'.join(fl), '-map', prev] if fl else []) + ['-ar', '48000', '-ac', '2', bed], check=True)
    a.music, a.music_start = bed, 0.0
    print('music bed', segs, '->', '%.1f s' % dur(bed))
lvo = loud(a.vo); lmu = 0.0 if a.no_music else loud(a.music, a.music_start)
mus_db = (lvo - a.under) - lmu
cues = json.load(open(a.cues))['cues'] if a.cues else []
args = ['ffmpeg', '-loglevel', 'error', '-y', '-i', a.vo] + (['-f', 'lavfi', '-t', '%.3f' % T, '-i', 'anullsrc=r=48000:cl=stereo'] if a.no_music else ['-ss', str(a.music_start), '-i', a.music])
fl = ['[1:a]atrim=0:%.3f,asetpts=N/SR/TB,volume=%.2fdB%s,afade=t=out:st=%.3f:d=2.2[mus]' % (T, mus_db, (',afade=t=in:d=%.2f' % a.fadein) if a.fadein > 0 else '', T - 2.2),
      '[0:a]apad=whole_dur=%.3f,asplit=2[vo][sc]' % T,
      '[mus][sc]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=400:knee=4[duck]']
labs = ['[vo]', '[duck]']
for k, c in enumerate(cues):
    args += ['-i', os.path.join(a.sfxdir, c['sfx'])]; ms = int(c['time'] * 1000)
    fl.append('[%d:a]volume=%.3f,adelay=%d|%d[s%d]' % (k + 2, c.get('gain', 0.6) * 0.55, ms, ms, k)); labs.append('[s%d]' % k)
fl.append('%samix=inputs=%d:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]' % (''.join(labs), len(labs)))
subprocess.run(args + ['-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000', '-ac', '2', a.out], check=True)
print('mix ->', a.out, '| vo %.1f LUFS, music %.1f LUFS -> %+.1f dB, from %.1fs, %d sfx cues, %.1fs' % (lvo, lmu, mus_db, a.music_start, len(cues), T))
