# Motion-test mix: VO 46.14-62.55 of the tight VO + the usual music bed held FLAT ~17.5 dB under the voice (A02 Lockopia)
# + one SFX per physical action, landed on the animation frames of kmotion.py.   python3 mix_kmotion.py OUT.wav
import sys, os, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
SR = 48000; T0, T1 = 46.14, 62.55; N = int((T1 - T0 + 1 / 30) * SR)
VO = '/mnt/project-files/pistol-shrimp/vo/v2/pistol_vo_v2_tight.wav'
WORDS = '/mnt/project-files/pistol-shrimp/vo/v2/pistol_vo_v2_tight_words.json'
MUSIC = os.path.join(R, 'beaver-v3', 'audio', 'crystal_skies_sped_up.mp3'); MUSIC_START = 0.08   # first audible sound
LIB = os.path.join(R, 'library', 'audio', 'sfx'); OWN = os.path.join(HERE, 'audio')
def load(p, ss=0.0, dur=None, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', p] + (['-t', str(dur)] if dur else []) + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2) + 1e-12))
vo = load(VO, T0, T1 - T0 + 0.05)[:N]; vo = np.pad(vo, (0, N - len(vo)))
mus = load(MUSIC, MUSIC_START, T1 - T0 + 0.1, 'dynaudnorm=f=200:g=21:p=0.9')[:N]; mus = np.pad(mus, (0, N - len(mus)))
# (time, file, gain dB, ffmpeg filter)   one cue per action
CUES = [(46.20, f'{LIB}/bubbles.mp3', -14, None), (47.45, f'{LIB}/whoosh.mp3', -16, 'atempo=0.8'),       # eel glides in
        (48.78, f'{OWN}/fin_thrash.wav', -6, None), (49.85, f'{LIB}/whoosh.mp3', -10, None),               # goby thrash, she dives
        (50.45, f'{LIB}/pebble_fall.mp3', -14, None), (51.25, f'{LIB}/whoosh.mp3', -11, 'asetrate=40000,aresample=48000'),  # sand, he dives
        (52.58, f'{OWN}/snap_click.wav', -4, 'asetrate=30000,aresample=48000'), (52.60, f'{LIB}/pebble_fall.mp3', -12, None),  # jaws snap on the empty door
        (53.95, f'{LIB}/growl.mp3', -16, 'lowpass=f=900'), (55.10, f'{LIB}/dig.mp3', -14, None),                # eel out there, she peeks
        (57.40, f'{OWN}/claw_cock.wav', -6, None), (58.60, f'{LIB}/bubbles.mp3', -16, None),                    # claw cocks, fish drifts
        (60.20, f'{OWN}/snap_crack.wav', -2, None), (60.32, f'{OWN}/stun_ring.wav', -10, None),                 # CRACK, fish stunned
        (61.90, f'{LIB}/mud.mp3', -14, None)]                                                                     # drags it in
sfx = np.zeros(N, np.float32)
for t, p, g, af in CUES:
    x = load(p, 0, 1.6, af) * 10 ** (g / 20); i = int((t - T0) * SR); n = min(len(x), N - i)
    if n > 0:
        fade = np.minimum(1, np.arange(n)[::-1] / (0.15 * SR)); sfx[i:i + n] += x[:n] * fade
w = json.load(open(WORDS)); w = [d for d in w if T0 - 0.01 <= d['s'] < T1]
def gap(mix):
    hop = int(0.05 * SR); nw = len(mix) // hop; r = 20 * np.log10(np.sqrt((mix[:nw * hop].reshape(nw, hop) ** 2).mean(1) + 1e-12)); t = (np.arange(nw) + 0.5) * 0.05
    sp = np.zeros(nw, bool); gp = np.zeros(nw, bool)
    for d in w: sp |= (t >= d['s'] - T0) & (t <= d['e'] - T0)
    for a, b in zip(w[:-1], w[1:]):
        g0, g1 = a['e'] - T0 + 0.08, b['s'] - T0 - 0.08
        if g1 - g0 >= 0.15: gp |= (t >= g0) & (t <= g1)
    return np.median(r[sp]) - np.median(r[gp]), np.percentile(r[sp], 95) - np.percentile(r[gp], 95)
voice = vo / (np.sqrt(np.mean(vo[np.abs(vo) > 0.01] ** 2)) + 1e-9) * 0.12
SFXK = float(os.environ.get('SFXK', '0.6'))
mus_n = mus / (np.sqrt(np.mean(mus ** 2)) + 1e-9); sfx_n = sfx / (np.sqrt(np.mean(mus ** 2)) + 1e-9) * 0.25 / 0.6
bedsrc = mus_n + sfx_n * SFXK      # SFX ride on the bed (Lockopia: music+SFX bed is the thing held flat)
def wins(x):
    hop = int(0.05 * SR); nw = len(x) // hop; return 20 * np.log10(np.sqrt((x[:nw * hop].reshape(nw, hop) ** 2).mean(1) + 1e-12)), (np.arange(nw) + 0.5) * 0.05
rv, t = wins(voice); sp = np.zeros(len(t), bool)
for d in w: sp |= (t >= d['s'] - T0) & (t <= d['e'] - T0)
rb, _ = wins(bedsrc)
mg = 10 ** ((np.median(rv[sp]) - 17.5 - np.median(rb)) / 20)    # bed (music + SFX) median sits 17.5 dB under the speech median
bed = bedsrc * mg; mix = voice + bed; rb2, _ = wins(bed)
g50 = np.median(rv[sp]) - np.median(rb2); g95 = np.percentile(rv[sp], 95) - np.percentile(rb2, 95)
g50m, g95m = gap(mix)
print('direct bed gap p50 %.1f p95 %.1f | word-gap metric p50 %.1f p95 %.1f (VO alone measures %.1f: its tight cuts leave breath in the gaps)' % (g50, g95, g50m, g95m, gap(voice + 1e-6 * np.random.randn(N))[0]))
peak = np.max(np.abs(mix)); mix = mix / peak * 0.85
out = sys.argv[1]; tmp = out + '.raw.f32'; mix.astype(np.float32).tofile(tmp)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af', 'loudnorm=I=-14.5:TP=-1.2:LRA=11', '-ar', str(SR), '-ac', '2', out]); os.remove(tmp)
