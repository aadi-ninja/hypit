import numpy as np, sys
sys.path.insert(0, '/tmp/claude-0/v3')
from sdf import *
E, C = ellipsoid, cone
def sy(p, s): return (p[0], s * p[1], p[2])
parts = []
def add(fn, k=None): parts.append((fn, k, 'add'))
add(E((0.30, 0, 0.60), (0.24, 0.15, 0.20)))          # deep chest
add(E((0.02, 0, 0.62), (0.26, 0.115, 0.13)))         # waist
add(E((-0.28, 0, 0.62), (0.17, 0.125, 0.15)))        # hips
add(C((0.40, 0, 0.66), (0.56, 0, 0.80), 0.135, 0.095))   # thick neck ruff
add(E((0.62, 0, 0.84), (0.115, 0.092, 0.092)))       # skull
add(C((0.66, 0, 0.81), (0.83, 0, 0.785), 0.058, 0.032))  # muzzle
add(E((0.72, 0, 0.765), (0.08, 0.04, 0.025)))        # jaw
add(E((0.845, 0, 0.792), (0.02, 0.024, 0.018)), 0.01)  # nose
for s in (-1, 1):
    add(E(sy((0.66, 0.07, 0.80), s), (0.06, 0.04, 0.05)))      # cheek fluff
    add(C(sy((0.60, 0.058, 0.91), s), sy((0.585, 0.072, 1.00), s), 0.035, 0.006), 0.012)  # ears
    # front leg: shoulder -> elbow -> wrist -> paw
    add(C(sy((0.33, 0.10, 0.56), s), sy((0.34, 0.10, 0.33), s), 0.065, 0.042))
    add(C(sy((0.34, 0.10, 0.33), s), sy((0.35, 0.10, 0.07), s), 0.040, 0.030))
    add(E(sy((0.375, 0.10, 0.03), s), (0.055, 0.038, 0.03)), 0.02)
    # hind leg: hip -> knee -> hock -> paw
    add(E(sy((-0.27, 0.10, 0.50), s), (0.13, 0.065, 0.16)))
    add(C(sy((-0.22, 0.10, 0.40), s), sy((-0.36, 0.10, 0.20), s), 0.050, 0.035))
    add(C(sy((-0.36, 0.10, 0.20), s), sy((-0.33, 0.10, 0.05), s), 0.033, 0.028))
    add(E(sy((-0.30, 0.10, 0.03), s), (0.055, 0.038, 0.03)), 0.02)
add(C((-0.42, 0, 0.66), (-0.62, 0, 0.42), 0.055, 0.075), 0.05)   # bushy tail
add(E((-0.68, 0, 0.33), (0.06, 0.06, 0.09)), 0.05)
v, f, n = build(parts, ((-0.80, -0.25, -0.01), (0.90, 0.25, 1.05)), 0.005, k=0.045)
x, y, z = v[:, 0], v[:, 1], v[:, 2]; nz = n[:, 2]
# zones: 0 grey, 1 cream, 2 dark saddle, 3 nose/black, 4 tail tip dark
col = np.zeros(len(v), np.int8)
cream = (nz < -0.25) & (x > -0.5) | ((x > 0.55) & (z < 0.80)) | ((z < 0.32) & (x > -0.5)) | ((x > 0.62) & (x < 0.78) & (np.abs(y) > 0.05))
col[cream] = 1
col[(nz > 0.55) & (x > -0.45) & (x < 0.45) & (z > 0.70)] = 2
col[(x > 0.83) & (z > 0.775)] = 3
col[(x < -0.66)] = 4
col[(x > 0.57) & (x < 0.62) & (z > 0.95)] = 2   # ear tips
np.savez('/tmp/claude-0/v3/chars/wolf_body.npz', v=v.astype(np.float32), f=f.astype(np.int32), c=col)
print('wolf', len(v))
