# Trapdoor spider animatic SFX stem (numpy only): hillside bed + few soft, premium sounds on the animation timeline.
#   python sfx.py WASP_VIS.json OUT.flac [ffmpeg=PATH]
# Wasp buzz is synthesised and only plays while the wasp is on screen (frame gate from animatic.py's wasp_vis.json).
import sys, os, subprocess, numpy as np, wave, math, json
SR = 48000; T_END = 104.21
HERE = os.path.dirname(os.path.abspath(__file__))
VIS, OUT = sys.argv[1], sys.argv[2]
OPT = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
FF = OPT.get('ffmpeg', os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', 'ffmpeg', 'bin', 'ffmpeg.exe')))
if not os.path.exists(FF): FF = 'ffmpeg'
LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'audio', 'sfx_premium'))
N = int(T_END * SR) + 1
mix = np.zeros((N, 2)); wmix = np.zeros((N, 2))

def load(p):
    raw = subprocess.run([FF, '-v', 'error', '-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float64) / 32768.0
def db(x): return 10 ** (x / 20)
def fft_band(x, lo, hi):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); m = ((f >= lo) & (f <= hi)).astype(float)
    if x.ndim > 1: m = m[:, None]
    return np.fft.irfft(X * m, n=len(x), axis=0)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def put(sig, t, gain_db=0.0, pan=0.0, buf=None):
    buf = mix if buf is None else buf; i = int(t * SR)
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))], 1)
    j = min(N, i + len(sig))
    if j > i: buf[i:j] += sig[:j - i] * db(gain_db)
def env(n, a=0.02, r=0.1):
    e = np.ones(n); na = max(1, min(n, int(a * SR))); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def noise(dur, lo, hi, seed=0): return fft_band(np.random.default_rng(seed).normal(0, 1, int(dur * SR)), lo, hi)
def tick(seed, lo=1500, hi=6000, d=0.035): return norm(noise(d, lo, hi, seed)) * env(int(d * SR), 0.002, d * 0.8)
def thud(seed, d=0.35, lo=50, hi=420): return norm(noise(d, lo, hi, seed)) * np.exp(-np.arange(int(d * SR)) / SR / (d * 0.25))
def buzz(dur, f0, beat, bright=2600, jitter=0.03, n_h=24, seed=0):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    fm = f0 * (1 + jitter * np.cumsum(r.normal(0, 1, n)) / math.sqrt(n) * 3)
    ph = 2 * np.pi * np.cumsum(fm) / SR; s = np.zeros(n)
    for h in range(1, n_h + 1):
        if f0 * h > bright * 2.2: break
        s += np.sin(h * ph) / h * math.exp(-(f0 * h / bright) ** 2)
    s *= 0.75 + 0.25 * np.sin(2 * np.pi * beat * t)
    return s / (np.abs(s).max() + 1e-9)
def bed(src, n):
    out = np.zeros((n, 2)); L_ = len(src); xf = int(1.5 * SR); pos = 0
    while pos < n:
        seg = src.copy(); seg[:xf] *= np.linspace(0, 1, xf)[:, None]; seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
        j = min(n, pos + L_); out[pos:j] += seg[:j - pos]; pos += L_ - xf
    return out
L = lambda n: load(f'{LIB}/{n}.mp3')
amb_d, amb_n = L('amb_day'), L('amb_night'); label, whoosh, dig, pebble, pop, squeak, chime, patter = (L(n) for n in ('label_soft', 'whoosh', 'dig', 'pebble_fall', 'pop', 'squeak', 'chime', 'patter'))
soft_dig = norm(fft_band(dig, 80, 2200).mean(1))

# ---- bed: day / night / rain, same day level at 0 and the end so the loop joins
t = np.arange(N) / SR
def k_on(a, b, c, d): return np.clip((t - a) / (b - a), 0, 1) * (1 - np.clip((t - c) / (d - c), 0, 1))
kn = np.maximum(k_on(25.25, 25.6, 43.1, 43.45), k_on(59.95, 60.25, 64.85, 65.15))
kr = k_on(43.1, 43.6, 53.9, 54.4)
bd, bn = bed(amb_d, N), bed(amb_n, N)
mix += (bd * np.clip(1 - kn - kr, 0, 1)[:, None] + bn * kn[:, None]) * db(-22)
rain = norm(noise(T_END, 400, 7000, 5)) * 0.6 + norm(noise(T_END, 80, 600, 6)) * 0.4; rain = np.pad(rain, (0, N - len(rain)))
mix += np.stack([rain, np.roll(rain, 2400)], 1) * kr[:, None] * db(-27)

# ---- digging (soft scoops, never loud), dirt flicks out
# one scrape per rake stroke of her front legs (rake period 2*pi/14 s), only while she digs (0-2.25 s) (aadi v2)
scr = norm(fft_band(dig, 300, 5000).mean(1))[:int(0.22 * SR)]; scr = scr * env(len(scr), 0.005, 0.12)
for k in range(5): put(scr, 0.02 + (2 * math.pi / 14) * k, -24, 0.15 * ((k % 2) * 2 - 1))
for k in range(9): put(tick(10 + k, 1200, 6000, 0.025), 0.1 + 0.23 * k, -30, (k % 3 - 1) * 0.5)
for k in range(6): put(scr * 0.5, 16.05 + 0.24 * k, -32)                        # pats the new lid into shape
# ---- labels (soft tick)
for tl in (2.6, 4.4, 9.8, 11.1, 17.0, 19.56, 32.34, 41.38, 52.86, 57.4, 63.18, 75.6, 92.0, 94.78): put(label, tl, -15)
# ---- wasp: synth buzz, gated to on-screen; footsteps + antenna taps are soft ticks
def wbuzz(dur, seed): return buzz(dur, 128, 13, 2300, seed=seed) * env(int(dur * SR), 0.25, 0.35)
for (a, b, s) in ((6.0, 9.0, 1), (10.6, 12.5, 2), (66.4, 69.6, 3), (76.1, 78.5, 4), (98.3, 99.4, 5)):
    put(wbuzz(b - a, s), a, -26, 0, wmix)        # final v3: synth buzz only as a low body under the premium wasp
for k in range(18): put(tick(40 + k, 2500, 8000, 0.02), 74.0 + 0.08 * k, -33, -0.2)
for k in range(14): put(tick(60 + k, 3000, 9000, 0.015), 81.2 + 0.125 * k, -30, 0.2)
for k in range(10): put(tick(80 + k, 2500, 8000, 0.02), 79.6 + 0.35 * k, -34)
scr = norm(noise(1.8, 900, 4500, 90)) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.0 * np.arange(int(1.8 * SR)) / SR))); put(scr * env(len(scr), 0.1, 0.4), 84.4, -27)   # spiny legs scrape the lid edge
# ---- silk spinning: soft swish
for (a, d) in ((13.4, 1.9), (38.3, 2.1)):
    sw = norm(noise(d, 2000, 9000, int(a))) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * np.arange(int(d * SR)) / SR)); put(sw * env(len(sw), 0.3, 0.5), a, -33)
# ---- lid: muffled thuds, grabs whoosh
for (tt, g) in ((19.05, -19), (31.45, -16), (50.1, -18), (61.08, -18), (73.6, -21), (87.2, -19)): put(thud(int(tt * 10)), tt, g)
put(whoosh, 30.55, -16); put(whoosh, 60.28, -17)
# ---- beetle kicks, walls crumble
for k in range(16): put(tick(100 + k, 1000, 5000, 0.03), 33.8 + 0.14 * k, -29, (k % 2) * 0.4 - 0.2)
for tc in (35.9, 36.6, 37.3): put(norm(fft_band(pebble, 150, 5000)), tc, -24)
# ---- rain: drips into the shaft, water runs over the cork lid
for k in range(9): put(tick(120 + k, 600, 3000, 0.06) * 0.8, 45.95 + 0.17 * k, -27)
trk = norm(noise(2.4, 700, 3500, 130)) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * np.arange(int(2.4 * SR)) / SR))); put(trk * env(len(trk), 0.4, 0.8), 51.1, -26)
# ---- hatch: tiny pops, cute squeaks, hungry chatter
for k in range(12): put(norm(fft_band(pop, 400, 8000)), 54.2 + 0.18 * k + 0.04 * math.sin(k * 3), -30 - (k % 3), (k % 3 - 1) * 0.5)
put(squeak, 56.6, -25); put(squeak, 58.45, -24, 0.3); put(squeak, 58.8, -26, -0.3)
for k in range(10): put(norm(fft_band(pop, 1000, 8000)), 63.0 + 0.09 * k, -31)
# ---- camouflage: soft pats of soil
put(scr, 71.28, -27)                                                           # scoops mud
for k in range(5): put(soft_dig * env(len(soft_dig), 0.01, 0.1), 72.08 + 0.18 * k, -29)   # pats it down on the lid
# ---- death grip: low tug rumble at the tug rate
tg = norm(noise(3.6, 40, 240, 140)) * np.abs(np.sin(2 * np.pi * 2.2 * (np.arange(int(3.6 * SR)) / SR + 91.0))); put(tg * env(len(tg), 0.3, 0.5), 91.0, -19)
# ---- victory: the wasp gives up
put(chime, 98.1, -17)
# ---- spiderlings walk off
pt = norm(fft_band(patter, 1500, 9000).mean(1)); put(pt * env(len(pt), 0.3, 0.8), 99.9, -30)
# ---- final v3 (aadi: more, premium sound effects): ElevenLabs sounds in ../sfx3, RMS-matched, on every action beat
P3 = os.path.normpath(os.path.join(HERE, '..', 'sfx3'))
def P(n):
    x = load(f'{P3}/{n}.mp3'); a = np.abs(x).mean(1); act = x[a > a.max() * 0.05] if (a > a.max() * 0.05).any() else x
    return x * (db(-14) / (np.sqrt((act ** 2).mean()) + 1e-9))
def loopd(x, dur):
    n = int(dur * SR); out = np.zeros((n, 2)); xf = int(0.4 * SR); pos = 0
    while pos < n:
        seg = x.copy(); seg[:xf] *= np.linspace(0, 1, xf)[:, None]; seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
        j = min(n, pos + len(seg)); out[pos:j] += seg[:j - pos]; pos += len(seg) - xf
    return out * env(n, 0.25, 0.4)[:, None]
S = {n: P(n) for n in ('wasp_fly', 'wasp_land', 'takeoff', 'wasp_steps', 'sting', 'dig', 'crumble', 'whoosh', 'strike', 'lid_thud', 'creak',
                       'beetle', 'silk', 'crickets', 'rain', 'hatch', 'tug', 'scurry')}
# dig: claws scraping the hole (smooth descent 0.95-2.3 s), soil spilling
put(S['dig'], 0.05, -9); put(S['crumble'], 1.3, -14)
# wasp: premium wings while flying, landings, footsteps and take-offs (all gated to on-screen)
for (a, b) in ((5.5, 8.9), (11.0, 12.45), (66.4, 69.5), (76.25, 78.45), (98.35, 99.35)): put(loopd(S['wasp_fly'], b - a), a, -7, 0, wmix)
for tl in (8.55, 69.1, 78.05): put(S['wasp_land'], tl, -9, 0, wmix)
for tt in (10.9, 76.15, 98.25): put(S['takeoff'], tt, -9, 0, wmix)
for (tt, d) in ((70.1, 1.2), (73.3, 2.1), (79.5, 3.0), (82.5, 1.6), (96.9, 1.2)): put(S['wasp_steps'][:int(d * SR)] * env(int(d * SR), 0.05, 0.3)[:, None], tt, -15, 0, wmix)
put(S['sting'], 9.75, -8)
# camera moves and time changes: soft whooshes
for tw in (5.3, 24.5, 42.5, 58.8, 64.0, 98.6): put(S['whoosh'], tw, -17)
# lid: premium thuds on every shut, a silk creak on every opening, strikes on the grabs
for tt in (19.05, 31.45, 50.1, 61.08, 73.6, 87.2): put(S['lid_thud'], tt - 0.05, -9)
for tt in (26.3, 30.6, 49.45, 60.15, 70.0, 73.0, 84.95, 99.3): put(S['creak'], tt, -16)
for tt in (30.62, 60.2): put(S['strike'], tt - 0.08, -7)
put(S['strike'], 86.75, -11)                                                        # she bites the lid's underside
# beetle kicks and the crumbling walls
put(S['beetle'], 33.8, -11); put(S['beetle'][:int(1.5 * SR)] * env(int(1.5 * SR), 0.02, 0.5)[:, None], 36.8, -15)
for tc in (35.9, 36.9): put(S['crumble'], tc, -10)
# silk spinning
for (tt, g_) in ((13.4, -14), (38.3, -13), (39.8, -15)): put(S['silk'], tt, g_)
# night crickets and winter rain beds (follow the night / rain light)
put(loopd(S['crickets'], N / SR) * kn[:int(N / SR * SR), None], 0.0, -21)
put(loopd(S['rain'], N / SR) * kr[:int(N / SR * SR), None], 0.0, -15)
# hatching, the death-grip tug, spiderlings scurrying off
put(S['hatch'], 54.2, -11); put(S['hatch'][:int(1.5 * SR)], 63.0, -16)
put(S['tug'], 90.9, -8); put(S['tug'][:int(2.5 * SR)] * env(int(2.5 * SR), 0.05, 0.8)[:, None], 92.9, -10)
put(S['scurry'], 99.9, -13); put(S['scurry'], 101.2, -15, 0.3)
# ---- wasp gate
hv = json.load(open(VIS)); fps = hv['fps']; v = np.array(hv['vis'], float)
k = max(1, int(0.15 * fps)); v = np.convolve(v, np.ones(2 * k + 1) / (2 * k + 1), mode='same'); v = np.clip(v * 1.6, 0, 1)
g = np.interp(t, np.arange(len(v)) / fps, v); wmix *= g[:, None]; print('wasp gate on', round(float((g > 0.5).mean() * T_END), 1), 's')
mix += wmix
peak = np.abs(mix).max(); mix *= 0.89 / max(peak, 0.89)
tmpw = OUT + '.wav'
w = wave.open(tmpw, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run([FF, '-y', '-v', 'error', '-i', tmpw, '-c:a', 'flac', OUT], check=True); os.remove(tmpw)
print('SFX', OUT, round(peak, 3))
