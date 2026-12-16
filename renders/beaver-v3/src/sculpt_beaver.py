import numpy as np, sys
sys.path.insert(0, '/tmp/claude-0/v3')
from sdf import *
E, C = ellipsoid, cone
def sym(fn, *a, **kw):
    out = []
    for s in (-1, 1):
        aa = [tuple(v[i] * (s if i == 1 else 1) for i in range(3)) if isinstance(v, tuple) and len(v) == 3 and k < 1 else v for k, v in enumerate(a)]
        out.append(fn(*aa, **kw))
    return out
def symc(a, b, r1, r2):   # mirrored cone
    return [C((a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), r1, r2) for s in (-1, 1)]
def syme(c, r):
    return [E((c[0], s * c[1], c[2]), r) for s in (-1, 1)]

HS = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
TAG = sys.argv[2] if len(sys.argv) > 2 else 'beaver'
def H(c):  # scale a head point around the neck
    return (0.20 + (c[0] - 0.20) * HS, c[1] * HS, 0.19 + (c[2] - 0.19) * HS)
def HR(r): return tuple(v * HS for v in r)
body = [
    E((-0.12, 0, 0.20), (0.23, 0.17, 0.17)),        # big round hindquarters
    E((0.07, 0, 0.18), (0.18, 0.135, 0.135)),       # chest
    E((0.20, 0, 0.19), (0.10, 0.105, 0.10)),        # shoulders / neck
    E(H((0.31, 0, 0.215)), HR((0.105, 0.088, 0.085))),     # skull
    E(H((0.40, 0, 0.19)), HR((0.07, 0.068, 0.058))),       # muzzle
    *[E(H((0.37, sg * 0.048, 0.18)), HR((0.055, 0.045, 0.05))) for sg in (-1, 1)],   # cheeks
    E(H((0.452, 0, 0.205)), HR((0.025, 0.033, 0.022))),    # nose pad
    *[E(H((0.275, sg * 0.078, 0.285)), HR((0.022, 0.012, 0.022))) for sg in (-1, 1)],  # ears
    *symc((0.15, 0.085, 0.15), (0.20, 0.095, 0.05), 0.040, 0.026),   # front arms
    *syme((0.225, 0.095, 0.025), (0.038, 0.028, 0.018)),             # hands
    *syme((-0.14, 0.125, 0.14), (0.11, 0.065, 0.10)),               # thighs
    *symc((-0.10, 0.14, 0.09), (-0.06, 0.15, 0.03), 0.045, 0.032),  # shins
    *syme((0.0, 0.15, 0.014), (0.10, 0.05, 0.014)),                 # big webbed hind feet
    C((-0.30, 0, 0.15), (-0.37, 0, 0.09), 0.08, 0.045),             # tail root
]
parts = [(f, None, 'add') for f in body]
parts[6] = (parts[6][0], 0.012, 'add')     # crisp nose
v, f, n = build(parts, ((-0.42, -0.25, -0.01), (0.20 + 0.32 * HS, 0.25, 0.19 + 0.21 * HS)), 0.004, k=0.035)
# colour zones from position + normal: 0 fur, 1 light fur, 2 dark (hands/feet/ears), 3 nose
x, y, z = v[:, 0], v[:, 1], v[:, 2]
# zone tests are written for the adult head; map head-region points back
head = x > 0.2
x = np.where(head, 0.20 + (x - 0.20) / HS, x); y = np.where(head, y / HS, y); z = np.where(head, 0.19 + (z - 0.19) / HS, z); nz = n[:, 2]
col = np.zeros(len(v), np.int8)
col[(x > 0.34) & (z < 0.215) | ((x > 0.03) & (x < 0.30) & (n[:, 2] < -0.55))] = 1     # muzzle/chin + chest underside
col[(z < 0.045) | ((x > 0.25) & (x < 0.30) & (np.abs(y) > 0.065) & (z > 0.255))] = 2  # feet/hands + ears
col[(x > 0.445) & (z > 0.200) & (np.abs(y) < 0.028)] = 3
np.savez(f'/tmp/claude-0/v3/chars/{TAG}_body.npz', v=v.astype(np.float32), f=f.astype(np.int32), c=col)
# tail: separate flat scaly paddle
t = [(E((-0.50, 0, 0.055), (0.17, 0.085, 0.022)), None, 'add'), (C((-0.36, 0, 0.09), (-0.42, 0, 0.065), 0.04, 0.03), None, 'add')]
tv, tf, tn = build(t, ((-0.70, -0.12, 0.0), (-0.30, 0.12, 0.14)), 0.003, k=0.03)
np.savez(f'/tmp/claude-0/v3/chars/{TAG}_tail.npz', v=tv.astype(np.float32), f=tf.astype(np.int32))
print('body', len(v), 'tail', len(tv))
