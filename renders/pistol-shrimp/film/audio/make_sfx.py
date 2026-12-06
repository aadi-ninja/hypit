# Pistol shrimp SFX made in code (none in the library fit): the cavitation CRACK, the claw SNAP click, the claw cocking click.
import numpy as np, wave, os
SR = 48000; rng = np.random.default_rng(3)
def lp(x, a):                                   # one-pole low-pass
    y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
def save(name, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.95; st = np.stack([x, x * 0.97], 1)
    with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
t = np.arange(int(SR * 1.6)) / SR
# CRACK: a hard broadband transient + a chest-thump body + a fizzing bubble tail with underwater (muffled) reverb
crack = rng.standard_normal(len(t)) * np.exp(-t / 0.004)
crack += 0.9 * np.sin(2 * np.pi * (70 + 120 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.09)
fizz = rng.standard_normal(len(t)) * np.exp(-t / 0.35) * 0.35; fizz = fizz - lp(fizz, 0.08)
pops = np.zeros_like(t)
for k in range(28):
    i = int(SR * rng.uniform(0.03, 0.9)); n = int(SR * 0.012); f0 = rng.uniform(500, 1800)
    seg = np.sin(2 * np.pi * f0 * np.arange(n) / SR) * np.exp(-np.arange(n) / (SR * 0.003)) * rng.uniform(0.1, 0.3) * np.exp(-i / SR / 0.5)
    pops[i:i + n] += seg[:len(pops) - i]
x = crack + fizz + pops
ver = np.zeros_like(x)
for d, g in ((0.031, 0.45), (0.047, 0.35), (0.071, 0.28), (0.113, 0.2), (0.17, 0.12)):
    k = int(SR * d); ver[k:] += x[:-k] * g
x = lp(x + ver, 0.45) * 0.6 + x * 0.4
save('snap_crack.wav', x)
# SNAP: the claw slamming shut, a short sharp knock
t2 = np.arange(int(SR * 0.25)) / SR
k = rng.standard_normal(len(t2)) * np.exp(-t2 / 0.0025) + 0.6 * np.sin(2 * np.pi * 1900 * t2) * np.exp(-t2 / 0.012) + 0.5 * np.sin(2 * np.pi * 420 * t2) * np.exp(-t2 / 0.03)
save('snap_click.wav', k)
# COCK: the claw latching open, two ratchet clicks
t3 = np.arange(int(SR * 0.35)) / SR; c = np.zeros_like(t3)
for st_, f0 in ((0.0, 2600), (0.085, 2100)):
    i = int(SR * st_); n = len(t3) - i; tt = np.arange(n) / SR
    c[i:] += rng.standard_normal(n) * np.exp(-tt / 0.0015) * 0.8 + np.sin(2 * np.pi * f0 * tt) * np.exp(-tt / 0.008)
save('claw_cock.wav', c)
print('ok')
