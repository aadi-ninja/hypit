# Honeybee animatic SFX stem: forest bed + insect sounds placed on the animation timeline (numpy only).
#   python3 sfx.py OUT.wav LIBDIR GSDIR
# Bees/hornets are synthesised (buzz = band-limited saw with wingbeat AM); hiss/whoosh/thud/heat come from the premium library.
import sys, subprocess, numpy as np, wave, math, json
SR = 48000; T_END = 130.82
OUT, LIB, GS = sys.argv[1], sys.argv[2], sys.argv[3]
N = int(T_END * SR) + 1
mix = np.zeros((N, 2)); hmix = np.zeros((N, 2))   # hornet buzz goes to hmix and is gated by on-screen visibility (aadi v4)
HVIS = sys.argv[4] if len(sys.argv) > 4 else None
rng = np.random.default_rng(7)

def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float64) / 32768.0
def db(x): return 10 ** (x / 20)
def lp(x, fc):   # one-pole low pass, per channel
    a = math.exp(-2 * math.pi * fc / SR); y = np.empty_like(x); s = np.zeros(x.shape[1]) if x.ndim > 1 else 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def fft_band(x, lo, hi):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); m = ((f >= lo) & (f <= hi)).astype(float)
    if x.ndim > 1: m = m[:, None]
    return np.fft.irfft(X * m, n=len(x), axis=0)
def put(sig, t, gain_db=0.0, pan=0.0, buf=None):
    buf = mix if buf is None else buf; i = int(t * SR)
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))], 1)
    j = min(N, i + len(sig))
    if j > i: buf[i:j] += sig[:j - i] * db(gain_db)
def env(n, a=0.02, r=0.1):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def buzz(dur, f0, beat, bright=3000, jitter=0.03, n_h=24, seed=0):
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    fm = f0 * (1 + jitter * np.cumsum(r.normal(0, 1, n)) / math.sqrt(n) * 3)
    ph = 2 * np.pi * np.cumsum(fm) / SR; s = np.zeros(n)
    for h in range(1, n_h + 1):
        if f0 * h > bright * 2.2: break
        s += np.sin(h * ph) / h * math.exp(-(f0 * h / bright) ** 2)
    s *= 0.75 + 0.25 * np.sin(2 * np.pi * beat * t)
    return s / (np.abs(s).max() + 1e-9)
def swarm(dur, f0, n=14, seed=0, bright=2500):
    s = sum(buzz(dur, f0 * (1 + 0.06 * np.random.default_rng(seed + k).normal()), 7 + k, bright, seed=seed + k) for k in range(n))
    return s / (np.abs(s).max() + 1e-9)
def noise(dur, lo, hi, seed=0):
    return fft_band(np.random.default_rng(seed).normal(0, 1, int(dur * SR)), lo, hi)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def flyby(dur, f0, seed=0, bright=3200):   # doppler-ish pass: pitch + level swell
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    s = buzz(dur, f0, 9, bright, seed=seed) * np.exp(-((k - 0.5) / 0.22) ** 2)
    return s

L = lambda n: load(f'{LIB}/{n}.mp3')
amb_d, amb_n = L('amb_day'), L('amb_night'); hiss, whoosh, label = L('hiss'), L('whoosh'), L('label_soft')
heat, strike, crumble, chew, pack = (load(f'{GS}/{n}.mp3') for n in ('heat', 'strike', 'crumble', 'chew', 'pack'))

# ---- forest bed: day loop under the whole film (same level at 0 and the end so the loop joins), night 23.8-34.6
def bed(src, n):
    out = np.zeros((n, 2)); L_ = len(src); xf = int(1.5 * SR); pos = 0
    while pos < n:
        seg = src.copy(); seg[:xf] *= np.linspace(0, 1, xf)[:, None]; seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
        j = min(n, pos + L_); out[pos:j] += seg[:j - pos]; pos += L_ - xf
    return out
bd, bn = bed(amb_d, N), bed(amb_n, N)
t = np.arange(N) / SR
kn = np.clip((t - 23.8) / 1.2, 0, 1) * (1 - np.clip((t - 33.8) / 0.8, 0, 1))
mix += (bd * (1 - kn)[:, None] + bn * kn[:, None]) * db(-21)

# ---- sounds
sw_hum = swarm(5.0, 235, seed=1)
hum_e = np.interp(np.arange(len(sw_hum)) / SR, [0, 1.0, 3.4, 4.4, 5.0], [0.55, 1, 0.9, 0.3, 0])
put(sw_hum * hum_e, 0.0, -17, 0.1)
put(norm(noise(0.35, 200, 1200, 3)) * env(int(0.35 * SR), 0.005, 0.25), 3.85, -26)            # soft wood knock at the front door
h_deep = lambda d, s: buzz(d, 108, 11, 1600, seed=s)
put(flyby(3.0, 110, 21, 1700), 7.0, -13, -0.3, hmix)                                                    # hornet passes the camera (first reveal)
put(h_deep(2.2, 22) * env(int(2.2 * SR), 0.3, 0.6), 9.0, -18, 0, hmix)                                     # hover by the scale bar
put(flyby(1.4, 112, 23, 1700), 10.6, -17, 0.4, hmix)                                                    # she dives into her nest hole
for k in range(2): put(crumble, 12.3 + 0.55 * k, -19)                                             # feeds the meatball to a grub
put(label, 5.1, -14); put(label, 12.4, -14); put(label, 14.0, -14); put(label, 15.5, -14); put(label, 67.4, -14); put(label, 9.7, -14); put(label, 22.3, -14); put(label, 26.6, -14); put(label, 33.0, -14); put(label, 42.6, -14); put(label, 58.2, -14)
put(label, 82.2, -14); put(label, 86.1, -14); put(label, 88.1, -14); put(label, 112.1, -14); put(label, 114.3, -14); put(label, 116.2, -14); put(label, 118.0, -14)
put(swarm(6.0, 240, 8, 4) * env(int(6 * SR), 1.0, 1.5), 13.8, -24)                              # colony hum inside the tree
put(norm(fft_band(pack, 300, 6000)), 17.4, -16)                                                   # wax squeeze
for k in range(3): put(chew, 19.2 + 0.45 * k, -15)                                                # chewing the wax
for k in range(10): put(norm(noise(0.04, 2000, 7000, 30 + k)) * env(int(0.04 * SR), 0.002, 0.03), 19.6 + 0.26 * k, -30)   # cells click into place
put(norm(noise(1.6, 80, 600, 40)) * env(int(1.6 * SR), 0.5, 0.8), 24.0, -24)                      # cold night wind gust
shiv = swarm(4.6, 250, 10, 50, 3500); shiv *= np.linspace(0.35, 1, len(shiv)); put(shiv * env(len(shiv), 0.3, 0.6), 29.9, -19)   # shivering heaters
put(swarm(3.0, 236, 10, 60) * env(int(3 * SR), 0.8, 1.0), 36.0, -20)                             # ten thousand
for k in range(8): put(flyby(1.1, 225 + 8 * k, 70 + k), 38.7 + 0.42 * k, -22, (k % 3 - 1) * 0.4)  # foragers out / in
put(norm(fft_band(pack, 100, 3000)), 40.3, -22)                                                   # sticky nectar
put(swarm(3.0, 245, 8, 80) * env(int(3 * SR), 0.5, 1.0), 44.0, -19)                              # buzzing at the door
put(h_deep(12.5, 90) * env(int(12.5 * SR), 0.6, 1.0), 46.9, -17, -0.2, hmix)                           # scout hovering outside
put(whoosh, 49.15, -12)                                                                           # snatch
for k in range(3): put(crumble, 51.0 + 0.5 * k, -17)                                              # chewing the bee
for k in range(6): put(norm(noise(0.05, 1500, 6000, 100 + k)) * env(int(0.05 * SR), 0.003, 0.04), 52.9 + 0.22 * k, -30)  # guards step out
rip = norm(noise(1.7, 300, 5000, 110)) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.7 * np.arange(int(1.7 * SR)) / SR)); put(rip * env(len(rip), 0.2, 0.4), 54.6, -21)   # shimmer wave
put(hiss, 56.4, -10)                                                                              # all hiss at once
put(h_deep(3.0, 120) * env(int(3 * SR), 0.4, 0.5), 61.3, -15, 0, hmix)                                    # she comes back
put(norm(fft_band(strike, 60, 1500)), 64.3, -20)                                                  # lands on the bark
scr = norm(noise(1.8, 600, 4000, 130)) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.2 * np.arange(int(1.8 * SR)) / SR))); put(scr * env(len(scr), 0.1, 0.3), 65.5, -22)   # belly rub on bark
put(norm(noise(1.2, 400, 2500, 140)) * env(int(1.2 * SR), 0.5, 0.6), 67.6, -27)                   # scent
for k in range(6): put(flyby(0.8, 250 + 10 * k, 150 + k), 70.2 + 0.08 * k, -19, (k % 2) * 0.6 - 0.3)   # guards rush out
for k in range(4): put(norm(noise(0.03, 2500, 9000, 160 + k)) * env(int(0.03 * SR), 0.002, 0.025), 71.7 + 0.35 * k, -18)   # stings tick off armour
put(norm(fft_band(strike, 800, 6000)) , 74.75, -16)                                               # bite snap (soft)
put(flyby(2.0, 108, 170, 1600), 76.9, -15, -0.5, hmix)                                                  # flies home
put(norm(noise(1.5, 50, 220, 180)) * env(int(1.5 * SR), 0.05, 1.2), 80.1, -14)                    # low lift: she comes back
army = sum(buzz(8.5, 100 + 9 * k, 9 + k, 1500, seed=200 + k) for k in range(10)); army = norm(army) * np.linspace(0.15, 1, len(army)) ** 1.5
put(army * env(len(army), 0.5, 0.8), 81.7, -14, 0, hmix)
put(norm(noise(1.4, 40, 160, 190)) * env(int(1.4 * SR), 0.01, 1.2), 85.1, -12)                    # threat hit
put(swarm(5.5, 238, 14, 210) * env(int(5.5 * SR), 1.5, 1.0), 91.8, -17)                          # a thousand guards
put(h_deep(2.6, 220) * env(int(2.6 * SR), 0.3, 0.3), 95.0, -14, 0, hmix)                                  # first hornet flies in
put(norm(fft_band(strike, 60, 1500)), 97.1, -20)                                                  # lands
put(norm(noise(0.8, 500, 5000, 230)) * env(int(0.8 * SR), 0.05, 0.5), 97.8, -26)                  # guards step back
rush = norm(noise(2.0, 200, 6000, 240)) * np.linspace(0.4, 1, int(2.0 * SR)); put(rush * env(len(rush), 0.05, 0.6), 100.3, -16)   # pile on
put(norm(fft_band(strike, 40, 400)), 103.4, -12)                                                  # muffled ball thud
put(norm(fft_band(sum(norm(chew) for _ in range(1)), 100, 1200)), 104.6, -18); put(norm(fft_band(chew, 100, 1200)), 105.6, -18)   # biting inside
bh = swarm(13.0, 255, 14, 260, 3200); bh *= np.interp(np.arange(len(bh)) / SR, [0, 2.5, 5.0, 12, 13], [0.3, 0.8, 1, 1, 0]); put(bh, 107.3, -15)   # ball shivers
for k in range(5): put(heat, 110.2 + 1.4 * k, -20)                                                # heat sizzle under it
put(norm(noise(1.2, 150, 3000, 270)) * env(int(1.2 * SR), 0.01, 1.0), 120.6, -15)                 # ball bursts open
put(norm(fft_band(strike, 40, 600)), 121.7, -19)                                                  # hornet drops
retreat = norm(sum(buzz(3.5, 104 + 11 * k, 9, 1500, seed=280 + k) for k in range(8))) * np.linspace(1, 0, int(3.5 * SR)); put(retreat, 122.6, -16, 0, hmix)
put(swarm(5.2, 240, 14, 300) * env(int(5.2 * SR), 0.8, 0.0), 125.62, -19, 0.1)                    # half the colony swarms out
# hornet buzz only while a hornet is on screen: frame gate from animatic.py's hornet_vis.json, 0.15 s fades
if HVIS:
    hv = json.load(open(HVIS)); fps = hv['fps']; v = np.array(hv['vis'], float)
    k = max(1, int(0.15 * fps)); v = np.convolve(v, np.ones(2 * k + 1) / (2 * k + 1), mode='same'); v = np.clip(v * 1.6, 0, 1)
    g = np.interp(np.arange(N) / SR, np.arange(len(v)) / fps, v); hmix *= g[:, None]
    print('hornet gate on', round(float((g > 0.5).mean() * T_END), 1), 's')
mix += hmix
# loop join: the swarm hum that ends the film continues straight into frame 0's hum (both start/end at the same level)
peak = np.abs(mix).max(); mix *= 0.89 / max(peak, 0.89)
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); print('SFX', OUT, round(peak, 3))
