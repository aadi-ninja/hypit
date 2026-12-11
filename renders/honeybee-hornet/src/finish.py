# Honeybee animatic finish: frames + VO + SFX stem + the usual music -> master mp4, phone preview, poster.
#   python finish.py FFMPEG FRAMES_DIR VO SFX MUSIC OUT_DIR [fps=30] [name=hb_animatic_v1] [music_under=11.5]
# Music: starts at its first audible sound (leading silence trimmed only), flat bed ~11.5 LU under the voice,
# looped in the middle with a 2 s crossfade if the track is shorter than the film (the loop time is printed).
import sys, os, re, subprocess, json
FF, FR, VO, SFX, MUS, OUT = sys.argv[1:7]
OPT = dict(a.split('=') for a in sys.argv[7:] if '=' in a)
FPS = int(OPT.get('fps', 30)); NAME = OPT.get('name', 'hb_animatic_v1'); UNDER = float(OPT.get('music_under', 11.5))
T_END = 130.82
os.makedirs(OUT, exist_ok=True)
def run(args, cap=True):
    r = subprocess.run([FF, '-hide_banner', '-y'] + args, capture_output=cap, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit('ffmpeg failed')
    return r.stderr
def lufs(path):
    e = run(['-i', path, '-af', 'ebur128', '-f', 'null', '-'])
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
def dur(path):
    e = run(['-i', path, '-f', 'null', '-']); h, m, s = re.findall(r'time=(\d+):(\d+):([\d.]+)', e)[-1]; return int(h) * 3600 + int(m) * 60 + float(s)
# 1. music: trim leading silence, loop if needed
e = run(['-i', MUS, '-af', 'silencedetect=noise=-45dB:d=0.05', '-f', 'null', '-'])
m = re.search(r'silence_start: (-?[\d.]+)\s.*?silence_end: ([\d.]+)', e, re.S)
start = float(m.group(2)) if (m and float(m.group(1)) <= 0.05) else 0.0
mdur = dur(MUS) - start
mus = os.path.join(OUT, 'music_bed.wav'); info = {'music_start_in_track_s': round(start, 2), 'music_len_s': round(mdur, 2)}
if mdur >= T_END + 0.5:
    run(['-ss', '%.3f' % start, '-i', MUS, '-t', '%.3f' % T_END, '-af', 'afade=t=out:st=%.2f:d=1.2' % (T_END - 1.2), '-ar', '48000', '-ac', '2', mus])
    info['loop'] = None
else:
    # loop in the middle: A = start .. start+mdur, B = from (loop_from) to fill, joined with a 2 s crossfade near the film's middle
    a_len = min(mdur, T_END / 2 + 8); need = T_END - a_len + 2.0; loop_from = start + max(0.0, mdur - need) / 2
    run(['-ss', '%.3f' % start, '-t', '%.3f' % a_len, '-i', MUS, '-ss', '%.3f' % loop_from, '-t', '%.3f' % need, '-i', MUS,
         '-filter_complex', '[0][1]acrossfade=d=2:c1=tri:c2=tri,atrim=0:%.3f,afade=t=out:st=%.2f:d=1.2[a]' % (T_END, T_END - 1.2), '-map', '[a]', '-ar', '48000', '-ac', '2', mus])
    info['loop'] = {'film_time_s': round(a_len - 2.0, 2), 'jumps_to_track_s': round(loop_from, 2)}
# 2. levels: music flat UNDER LU below the voice; SFX as authored; whole mix to -14 LUFS
lv, lm = lufs(VO), lufs(mus); g_m = (lv - UNDER) - lm; info.update(vo_lufs=lv, music_lufs_raw=lm, music_gain_db=round(g_m, 2))
mix = os.path.join(OUT, 'mix.wav')
run(['-i', VO, '-i', SFX, '-i', mus, '-filter_complex',
     '[0]aresample=48000,aformat=channel_layouts=stereo[v];[2]volume=%.2fdB[m];[v][1][m]amix=inputs=3:normalize=0:duration=first[a]' % g_m,
     '-map', '[a]', '-ar', '48000', mix])
lx = lufs(mix); g = -14.0 - lx
mix2 = os.path.join(OUT, 'mix_14.wav'); run(['-i', mix, '-af', 'volume=%.2fdB,alimiter=limit=0.89:level=false' % g, '-ar', '48000', mix2])
info.update(mix_lufs=lufs(mix2))
# 3. video
master = os.path.join(OUT, NAME + '.mp4'); phone = os.path.join(OUT, NAME + '_phone.mp4'); poster = os.path.join(OUT, NAME + '_poster.jpg')
run(['-framerate', str(FPS), '-i', os.path.join(FR, 'f_%05d.jpg'), '-i', mix2, '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', master])
run(['-i', master, '-vf', 'scale=720:-2', '-c:v', 'libx264', '-crf', '25', '-maxrate', '900k', '-bufsize', '1800k', '-preset', 'slow', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', phone])
run(['-ss', '1.0', '-i', master, '-frames:v', '1', '-vf', 'scale=720:-2', poster])
info.update(master_mb=round(os.path.getsize(master) / 1e6, 1), phone_mb=round(os.path.getsize(phone) / 1e6, 1))
json.dump(info, open(os.path.join(OUT, NAME + '_mix.json'), 'w'), indent=1); print('FINISH', json.dumps(info))
