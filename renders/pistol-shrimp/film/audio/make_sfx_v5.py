# v5 (aadi: "generate new SFX ... relative to the topic", no reused / ElevenLabs sounds): made in code
#   fin_thrash.wav : the goby's warning thrash = fast underwater tail-beats (band-passed water whooshes) + a bubble burst
#   stun_ring.wav  : stunned after the crack = a muffled underwater thud, then a wobbling ear-ring that fades with tiny bubbles
import numpy as np, wave, os
SR = 48000; rng = np.random.default_rng(11)
def save(name, x, wid=0.0):
    x = x / (np.abs(x).max() + 1e-9) * 0.95
    st = np.stack([x, np.roll(x, int(SR * 0.0006)) * (1 - wid) + x * wid], 1)
    with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def bubble(n, f0, tau):
    t = np.arange(n) / SR; f = f0 * (1 + 0.6 * (1 - np.exp(-t / 0.01)))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau)
T = 1.1; n = int(SR * T); out = np.zeros(n)
for k in range(7):                                   # 7 tail beats speeding up a little
    at = int(SR * (0.02 + k * (0.11 - 0.006 * k))); L = int(SR * 0.14); t = np.arange(L) / SR
    env = np.sin(np.pi * np.clip(t / 0.14, 0, 1)) ** 1.5
    sw = bp(rng.standard_normal(L), 180 + 40 * (k % 2), 1400) * env * (0.8 + 0.2 * rng.random())
    sw += 0.35 * np.sin(2 * np.pi * (65 + 10 * k) * t) * env
    out[at:at + L] += sw[:n - at]
for k in range(22):                                  # bubble burst off the fins
    at = int(SR * rng.uniform(0.15, 0.95)); L = int(SR * 0.05)
    out[at:at + L] += bubble(L, rng.uniform(600, 1700), rng.uniform(0.006, 0.014))[:n - at] * rng.uniform(0.15, 0.35)
rev = np.zeros_like(out)
for dly, g in ((0.023, 0.4), (0.041, 0.3), (0.067, 0.2), (0.11, 0.12)): k = int(SR * dly); rev[k:] += out[:-k] * g
save('fin_thrash.wav', bp(out + rev, 50, 6000), 0.3)
T = 2.2; n = int(SR * T); t = np.arange(n) / SR
thud = np.sin(2 * np.pi * (55 + 60 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.18)
ring = (np.sin(2 * np.pi * 2350 * t + 3 * np.sin(2 * np.pi * 5.5 * t)) * 0.5 + np.sin(2 * np.pi * 3130 * t) * 0.25) * np.minimum(1, t / 0.08) * np.exp(-t / 0.7) * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * t))
wob = np.sin(2 * np.pi * np.cumsum(420 - 180 * t / T + 60 * np.sin(2 * np.pi * 3 * t)) / SR) * np.exp(-t / 0.9) * 0.3
x = thud * 1.0 + bp(ring, 1500, 5000) * 0.28 + bp(wob, 200, 900)
for k in range(10):
    at = int(SR * rng.uniform(0.2, 1.6)); L = int(SR * 0.04); x[at:at + L] += bubble(L, rng.uniform(700, 1500), 0.008)[:n - at] * 0.12
save('stun_ring.wav', x, 0.2)
print('ok')
