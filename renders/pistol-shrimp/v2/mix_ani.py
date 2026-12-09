# Animatic mix (whole film 0-138.9 s): tight VO v2 (gated + compressed) + the usual track held FLAT under the voice (A02 Lockopia,
# same static-gain method as mix_kmotion.py that passed at KEY) + one SFX per physical action, on the animation frames of seg_a..seg_e.
#   python3 mix_ani.py OUT.wav
import sys, os, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
SR = 48000; T0, T1 = 0.0, 138.9; N = int((T1 - T0) * SR)
VO = '/mnt/project-files/pistol-shrimp/vo/v2/pistol_vo_v2_tight.wav'
WORDS = '/mnt/project-files/pistol-shrimp/vo/v2/pistol_vo_v2_tight_words.json'
MUSIC = os.path.join(R, 'beaver-v3', 'audio', 'crystal_skies_sped_up.mp3'); MUSIC_START = 0.08   # first audible sound; 151 s track covers the film, no loop
L = os.path.join(R, 'library', 'audio', 'sfx') + '/'; O = os.path.join(HERE, 'audio') + '/'
def load(p, ss=0.0, dur=None, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', p] + (['-t', str(dur)] if dur else []) + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
def fit(x): x = x[:N]; return np.pad(x, (0, N - len(x)))
vo = fit(load(VO, 0, T1 + 0.05)); mus = fit(load(MUSIC, MUSIC_START, T1 + 0.1))
LOW = 'asetrate=36000,aresample=48000'; DEEP = 'lowpass=f=900'
D = lambda *ts: [(t, L + 'dig.mp3', -15, None) for t in ts]
CUES = (
    # A hook: digging, up to the door, her blurry view, something hungry
    D(0.2, 0.9, 1.6, 2.3, 3.0) + [(4.0, L + 'whoosh.mp3', -18, None), (5.3, L + 'pop.mp3', -16, None), (6.1, L + 'bubbles.mp3', -16, None),
    (10.2, L + 'whoosh.mp3', -14, 'atempo=0.8'), (11.6, L + 'growl.mp3', -18, DEEP), (12.45, L + 'whoosh.mp3', -18, None)]
    # B goby moves in, lookout, alarm line
    + [(12.8, L + 'bubbles.mp3', -14, None), (13.4, L + 'pop.mp3', -16, None), (16.0, L + 'pop.mp3', -16, None), (19.71, L + 'chime.mp3', -12, None)]
    + D(16.0, 17.4, 18.8, 22.0, 23.5, 26.5, 28.0)
    + [(29.6, O + 'fin_thrash.wav', -14, None), (31.0, O + 'fin_thrash.wav', -6, None), (32.3, L + 'whoosh.mp3', -10, None),
       (32.9, L + 'pebble_fall.mp3', -14, None), (33.17, L + 'chime.mp3', -12, None)]
    # C cave-in, bulldozing
    + [(34.5, L + 'pebble_fall.mp3', -14, None), (35.6, L + 'pebble_fall.mp3', -14, None), (36.8, L + 'pebble_fall.mp3', -14, None), (37.4, L + 'mud.mp3', -14, None)]
    + D(39.4, 40.2, 41.0, 41.8) + [(41.5, L + 'pop.mp3', -16, None), (43.3, L + 'whoosh.mp3', -16, None)]
    # D in the open, eel attack (k4 cues), rare fish, droppings, trade
    + D(44.2, 45.0) + [(46.20, L + 'bubbles.mp3', -14, None), (47.45, L + 'whoosh.mp3', -16, 'atempo=0.8'),
       (48.78, O + 'fin_thrash.wav', -6, None), (50.05, L + 'whoosh.mp3', -10, None), (50.7, L + 'pebble_fall.mp3', -14, None),
       (51.32, L + 'whoosh.mp3', -11, 'asetrate=40000,aresample=48000'), (52.58, O + 'snap_click.wav', -4, 'asetrate=30000,aresample=48000'),
       (52.60, L + 'pebble_fall.mp3', -12, None), (53.95, L + 'growl.mp3', -16, DEEP), (55.10, L + 'dig.mp3', -14, None),
       (57.40, O + 'claw_cock.wav', -6, None), (58.60, L + 'bubbles.mp3', -16, None), (60.20, O + 'snap_crack.wav', -2, None),
       (60.32, O + 'stun_ring.wav', -10, None), (61.90, L + 'mud.mp3', -14, None),
       (63.0, L + 'bubbles.mp3', -16, None), (64.4, L + 'pop.mp3', -14, None), (65.85, L + 'gnaw.mp3', -14, None)]
    + D(67.1, 67.6, 68.1) + [(67.95, L + 'pop.mp3', -14, None), (68.83, L + 'chime.mp3', -12, None), (69.3, L + 'whoosh.mp3', -16, None)]
    # E night, night door, sunrise, the grab, the switch, the bubble gun, back to digging
    + [(71.3, L + 'whoosh.mp3', -16, LOW), (73.0, L + 'growl.mp3', -18, DEEP), (74.5, L + 'bubbles.mp3', -16, None)]
    + D(79.4, 80.3, 81.2, 82.0) + [(82.3, L + 'mud.mp3', -14, None), (83.0, L + 'chime.mp3', -12, None), (84.1, L + 'chime.mp3', -18, None)]
    + D(84.7, 85.5, 86.3) + [(86.0, L + 'whoosh.mp3', -16, None), (88.85, O + 'snap_click.wav', -4, 'asetrate=30000,aresample=48000'),
       (89.0, L + 'gnaw.mp3', -12, None), (89.6, L + 'snarl.mp3', -16, None), (91.0, O + 'snap_click.wav', -6, None), (91.2, L + 'whoosh.mp3', -12, None),
       (93.3, L + 'pop.mp3', -16, None), (96.6, L + 'pop.mp3', -14, None), (98.3, L + 'pop.mp3', -14, None), (99.8, L + 'pop.mp3', -14, None),
       (102.06, L + 'chime.mp3', -12, None), (103.2, L + 'whoosh.mp3', -14, 'atempo=0.8'), (105.4, L + 'growl.mp3', -14, DEEP),
       (105.8, O + 'fin_thrash.wav', -8, None), (110.1, L + 'whoosh.mp3', -12, None), (112.4, O + 'claw_cock.wav', -4, None),
       (116.42, O + 'snap_click.wav', -4, None), (117.93, L + 'whoosh.mp3', -10, None), (121.2, L + 'bubbles.mp3', -12, None),
       (125.9, O + 'snap_crack.wav', -2, None), (126.0, O + 'stun_ring.wav', -10, None), (129.66, O + 'victory.wav', -10, None),
       (130.9, L + 'whoosh.mp3', -12, None), (134.6, L + 'bubbles.mp3', -16, None)]
    + D(136.1, 136.8, 137.5, 138.2))
sfx = np.zeros(N, np.float32)
for t, p, g, af in CUES:
    x = load(p, 0, 2.6 if 'victory' in p else 1.6, af) * 10 ** (g / 20); i = int((t - T0) * SR); n = min(len(x), N - i)
    if n > 0:
        fade = np.minimum(1, np.arange(n)[::-1] / (0.15 * SR)); sfx[i:i + n] += x[:n] * fade
w = [d for d in json.load(open(WORDS)) if d['s'] < T1]
def gap(mix):
    hop = int(0.05 * SR); nw = len(mix) // hop; r = 20 * np.log10(np.sqrt((mix[:nw * hop].reshape(nw, hop) ** 2).mean(1) + 1e-12)); t = (np.arange(nw) + 0.5) * 0.05
    sp = np.zeros(nw, bool); gp = np.zeros(nw, bool)
    for d in w: sp |= (t >= d['s']) & (t <= d['e'])
    for a, b in zip(w[:-1], w[1:]):
        g0, g1 = a['e'] + 0.08, b['s'] - 0.08
        if g1 - g0 >= 0.15: gp |= (t >= g0) & (t <= g1)
    return np.median(r[sp]) - np.median(r[gp]), np.percentile(r[sp], 95) - np.percentile(r[gp], 95)
gate = np.zeros(N, np.float32)
for d in w:
    i0 = max(0, int((d['s'] - 0.05) * SR)); i1 = min(N, int((d['e'] + 0.06) * SR)); gate[i0:i1] = 1
k = int(0.03 * SR); gate = np.convolve(gate, np.ones(k) / k, 'same')
def ff(x, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    y = np.frombuffer(r.stdout, np.float32)[:len(x)]; return np.pad(y, (0, len(x) - len(y)))
def norm(v): return v / (np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2)) + 1e-9) * 0.12
voice = norm(ff(norm(vo * gate), 'acompressor=threshold=0.08:ratio=2.5:attack=5:release=80:knee=4'))
def limit(x, ceil):
    a = np.abs(x); hop = int(0.01 * SR); nw = len(x) // hop + 1
    pk = np.array([a[i * hop:(i + 1) * hop].max() if a[i * hop:(i + 1) * hop].size else 0 for i in range(nw)])
    g = np.minimum(1, ceil / (pk + 1e-9)); g = np.minimum.reduce([np.roll(g, j) for j in range(-3, 4)])
    g = np.convolve(g, np.ones(5) / 5, 'same'); return x * np.repeat(g, hop)[:len(x)]
TARGET = float(os.environ.get('GAP', '19.2'))   # KEY's 20.2 sat ~4 dB under the beaver baseline by ear-metric; 1 dB louder here (handoff note)
SFXK = float(os.environ.get('SFXK', '0.6'))
mus = ff(mus / (np.max(np.abs(mus)) + 1e-9) * 0.9, os.environ.get('MCOMP', 'acompressor=threshold=0.05:ratio=4:attack=30:release=400:knee=6'))   # flatten the track's own swells (A02 p95)
mrms = np.sqrt(np.mean(mus ** 2)) + 1e-9; mus_n = mus / mrms; sfx_n = limit(sfx / mrms, np.percentile(np.abs(mus_n), 99.9) * 1.6)
bedsrc = mus_n + sfx_n * SFXK
lo, hi = -80.0, 0.0
for _ in range(30):
    gdb = (lo + hi) / 2; mix = voice + bedsrc * 10 ** (gdb / 20); g50m, g95m = gap(mix)
    if g50m > TARGET: lo = gdb
    else: hi = gdb
print('static bed gain %.1f dB | word-gap metric p50 %.1f p95 %.1f' % (gdb, g50m, g95m))
mix = mix / np.max(np.abs(mix)) * 0.85
out = sys.argv[1]; tmp = out + '.raw.f32'; mix.astype(np.float32).tofile(tmp)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af', 'volume=0dB', '-ar', str(SR), '-ac', '2', out]); os.remove(tmp)
json.dump([dict(t=t, sfx=os.path.basename(p), db=g, af=af) for t, p, g, af in CUES], open(os.path.splitext(out)[0] + '_cues.json', 'w'), indent=0)
