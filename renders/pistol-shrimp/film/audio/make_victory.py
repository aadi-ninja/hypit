# v4 note 11: a short bright "victory" fanfare after the crack (made in code: brassy saw stack + bell sparkle + soft timpani roll)
import numpy as np, wave, os
SR = 48000
def save(name, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.95; st = np.stack([x, x * 0.97], 1)
    with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
def brass(f, dur, amp=1.0):
    t = np.arange(int(SR * dur)) / SR; env = np.minimum(1, t / 0.025) * np.exp(-t / (dur * 0.9))
    v = sum(np.sin(2 * np.pi * f * h * t * (1 + 0.002 * np.sin(2 * np.pi * 5.5 * t))) / h ** 1.15 for h in range(1, 9))
    return v * env * amp
def bell(f, dur):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / 0.5) * 0.35
N = lambda m: 440 * 2 ** ((m - 69) / 12)
out = np.zeros(int(SR * 2.6))
def add(x, at):
    i = int(SR * at); out[i:i + len(x)] += x[:len(out) - i]
# ta-ta-ta-TAAA: G4 C5 E5 then a held C major chord (C5 E5 G5 C6)
for k, (m, at, d) in enumerate(((67, 0.0, 0.16), (72, 0.15, 0.16), (76, 0.30, 0.16))): add(brass(N(m), d), at); add(bell(N(m + 12), 0.4), at)
for m in (72, 76, 79, 84): add(brass(N(m), 1.9, 0.8), 0.46)
for m in (84, 88, 91, 96): add(bell(N(m), 1.6), 0.46 + 0.05 * (m - 84) / 4)
t = np.arange(int(SR * 0.5)) / SR; roll = np.sin(2 * np.pi * 75 * t) * np.exp(-t / 0.25) * 0.9; add(roll, 0.44)
save('victory.wav', out)
print('ok')
