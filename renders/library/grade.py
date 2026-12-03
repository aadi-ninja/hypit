"""Per-scene colour grade (look B, aadi 2026-12-03, PETOPIA 3D reference: one mood colour per scene, characters pop).

    from grade import Grader
    g = Grader(W, H, scenes)            # scenes: [(t0, name), ...] sorted; names from MOODS (or your own dicts)
    rgb_uint8_array = g(rgb_uint8_array, t)

Each mood: gain (r, g, b), saturation, contrast (around mid grey), vignette strength. Moods cross-fade over XF seconds.
"""
import numpy as np

MOODS = {
    'warm_day':  dict(gain=(1.05, 1.00, 0.90), sat=1.18, con=1.04, vig=0.16),   # calm golden afternoon
    'tense':     dict(gain=(1.00, 1.00, 0.98), sat=1.10, con=1.10, vig=0.22),   # a predator is near: crisper, darker edges
    'hot_noon':  dict(gain=(1.08, 1.00, 0.86), sat=1.22, con=1.05, vig=0.16),   # exposed on pale sand
    'attack':    dict(gain=(1.04, 0.98, 0.92), sat=1.16, con=1.12, vig=0.26),
    'inside':    dict(gain=(0.95, 1.00, 1.08), sat=1.08, con=1.04, vig=0.30),   # see-through cutaway: cool
    'blood':     dict(gain=(1.07, 0.97, 0.94), sat=1.18, con=1.10, vig=0.24),
    'evening':   dict(gain=(1.09, 1.00, 0.84), sat=1.22, con=1.04, vig=0.18),   # safe again, golden
    'night':     dict(gain=(0.70, 0.82, 1.15), sat=0.80, con=1.02, vig=0.30),
    'neutral':   dict(gain=(1.00, 1.00, 1.00), sat=1.00, con=1.00, vig=0.00),
}
XF = 0.5


class Grader:
    def __init__(self, W, H, scenes):
        self.sc = [(t, MOODS[m] if isinstance(m, str) else m) for t, m in scenes]
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 * 0.9 + ((y - H * 0.45) / (H / 2)) ** 2)
        self.vmask = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6                      # 0 in the middle, 1 in the corners

    def mood(self, t):
        i = max([k for k, (t0, _) in enumerate(self.sc) if t0 <= t] or [0]); m = self.sc[i][1]
        if i + 1 < len(self.sc):
            t1, m1 = self.sc[i + 1]
            if t > t1 - XF:
                u = (t - (t1 - XF)) / XF; u = u * u * (3 - 2 * u)
                return {k: (tuple(a + (b - a) * u for a, b in zip(m[k], m1[k])) if isinstance(m[k], tuple) else m[k] + (m1[k] - m[k]) * u) for k in m}
        return m

    def __call__(self, arr, t):
        m = self.mood(t); f = arr.astype(np.float32) / 255.0
        lum = (f * np.array([0.299, 0.587, 0.114], np.float32)).sum(2, keepdims=True)
        f = lum + (f - lum) * m['sat']
        f = 0.5 + (f - 0.5) * m['con']
        f = f * np.array(m['gain'], np.float32)
        f = f * (1.0 - m['vig'] * self.vmask)[..., None]
        return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)
