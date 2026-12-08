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
mus = load(MUSIC, MUSIC_START, T1 - T0 + 0.1)[:N]   # static gain music bus (no dynaudnorm: it pumped the bed up in every pause); mus = np.pad(mus, (0, N - len(mus)))
# (time, file, gain dB, ffmpeg filter)   one cue per action
CUES = [(46.20, f'{LIB}/bubbles.mp3', -14, None), (47.45, f'{LIB}/whoosh.mp3', -16, 'atempo=0.8'),       # eel glides in
        (48.78, f'{OWN}/fin_thrash.wav', -6, None), (50.05, f'{LIB}/whoosh.mp3', -10, None),               # goby thrash, she dives
        (50.7, f'{LIB}/pebble_fall.mp3', -14, None), (51.32, f'{LIB}/whoosh.mp3', -11, 'asetrate=40000,aresample=48000'),  # sand, he dives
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
# VO gate: silence breath/room tone outside the word spans (30 ms fades), so pauses hold only the bed
gate = np.zeros(N, np.float32)
for d in w:
    i0 = max(0, int((d['s'] - T0 - 0.05) * SR)); i1 = min(N, int((d['e'] - T0 + 0.06) * SR)); gate[i0:i1] = 1
k = int(0.03 * SR); gate = np.convolve(gate, np.ones(k) / k, 'same')
voice = vo * gate; voice = voice / (np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)) + 1e-9) * 0.12
def ff(x, af):   # run a numpy signal through an ffmpeg filter
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    y = np.frombuffer(r.stdout, np.float32)[:len(x)]; return np.pad(y, (0, len(x) - len(y)))
# voice bus: firm compression (Lockopia VO is dense and even) so speech p95 sits close to its p50 over a flat bed
voice = ff(voice, os.environ.get('VCOMP', 'acompressor=threshold=0.08:ratio=2.5:attack=5:release=80:knee=4'))
voice = voice / (np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)) + 1e-9) * 0.12
# SFX bus: own peak limiter so a crack can't spike the bed
def limit(x, ceil):
    env = np.maximum.accumulate(np.zeros(1)) if False else None
    a = np.abs(x); hop = int(0.01 * SR); nw = len(x) // hop + 1
    pk = np.array([a[i * hop:(i + 1) * hop].max() if a[i * hop:(i + 1) * hop].size else 0 for i in range(nw)])
    g = np.minimum(1, ceil / (pk + 1e-9)); g = np.minimum.reduce([np.roll(g, j) for j in range(-3, 4)])
    g = np.convolve(g, np.ones(5) / 5, 'same'); return x * np.repeat(g, hop)[:len(x)]
TARGET = float(os.environ.get('GAP', '20.2'))   # the master step (gain to -14.8 LUFS + alimiter 0.78) takes ~1.9 dB off: lands at factory_check p50 18.3 / p95 18.8; SFXK = float(os.environ.get('SFXK', '0.5'))
mus_n = mus / (np.sqrt(np.mean(mus ** 2)) + 1e-9); sfx_n = sfx / (np.sqrt(np.mean(mus ** 2)) + 1e-9)
sfx_n = limit(sfx_n, np.percentile(np.abs(mus_n), 99.9) * 1.6)
bedsrc = mus_n + sfx_n * SFXK
lo, hi = -80.0, 0.0
for _ in range(30):                         # solve ONE static bed gain so the word-gap metric p50 = TARGET
    gdb = (lo + hi) / 2; mix = voice + bedsrc * 10 ** (gdb / 20); g50m, g95m = gap(mix)
    if g50m > TARGET: lo = gdb
    else: hi = gdb
print('static bed gain %.1f dB | word-gap metric p50 %.1f p95 %.1f | VO alone (gated) %.1f' % (gdb, g50m, g95m, gap(voice + 1e-7 * np.random.randn(N))[0]))
peak = np.max(np.abs(mix)); mix = mix / peak * 0.85
out = sys.argv[1]; tmp = out + '.raw.f32'; mix.astype(np.float32).tofile(tmp)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-ar', str(SR), '-ac', '2', out]); os.remove(tmp)
