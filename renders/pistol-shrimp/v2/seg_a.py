# Animatic segment A (SIDE CUTAWAY) 0.00-12.60 s: hook. She digs (frame 1 = the film's last frame: loop) -> pull back on the burrow
# -> up to the door, "barely see" close on her tiny eyes -> her POV out of the door (blurred in post: "100X BLURRIER")
# -> something hungry slides up to her door. Ends on the POV (dip to segment B).
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ani
from ani import F, rad, key, key_vis, V, ease
T0, T1 = 0.0, 12.60
K = ani.init('cut', T0, T1)
sc = bpy.context.scene; reef = K.reef; rig = K.rig; TY = K.TY
M = reef.mound(0, 0); DOOR = V((0, TY, M))
sr, sa = K.sr, K.sa
K.hide(K.gm, K.em)
def lerp(a, b, u): return a + (b - a) * u
def seg(t, ta, tb): return ease((t - ta) / (tb - ta))

def her(s, step=0.0, dig=False):
    rig.shrimp_pose(sa, arm=(0, 0), sarm=(0, 0), claw=0, leftbig=False)
    K.tunnel_shrimp(s, step=step, dig=dig, big=True)
def pose(t):
    tt = t + 138.9                      # same dig cycle as the last seconds of segment E (loop)
    if t < 3.9:
        her(0.5, step=0.6 + 0.5 * math.sin(tt * 6), dig=True)
        rig.shrimp_pose(sa, arm=(-25 + 15 * math.sin(tt * 6), 0), sarm=(-25 + 15 * math.sin(tt * 6 + 1.5), 0))
    elif t < 5.3:
        her(lerp(0.5, -0.01, seg(t, 3.9, 5.3)), step=t * 2.6)
    else:
        her(-0.01, step=0.0)
        rig.shrimp_pose(sa, ant=(10 + 12 * math.sin(t * 2.2), 4 + 3 * math.sin(t * 1.7)))
ani.bake(pose, T0, T1, every=2)
ani.spray(0.0, 3.9, DOOR + V((0, 0, 0.012)), n=24, seed=5, up=0.05, side=0.06)

# hungry fish slides up to her door in the POV (10.0-12.5)
pf = K.fish(V((0, 0, 0)), yaw=0); pfo = [pf] + list(pf.children); pf.scale = (0.02,) * 3
key_vis(pfo, F(T0), False); key_vis(pfo, F(9.6), True)
pf.scale = (0.03,) * 3; key(pf, F(9.6), V((0.12, 0.55, M + 0.07)), rad(0, 0, -100), scale=pf.scale.copy()); key(pf, F(11.0), V((0.04, 0.28, M + 0.055)), rad(0, 0, -95)); key(pf, F(12.6), V((0.0, 0.16, M + 0.045)), rad(0, 0, -90))
for o in pfo: pass

# labels
ani.label(5.3, 6.1, 'TINY EYES', lambda: K.shrimp_head() + V((0, 0, 0.012)))
eye0 = {}
def pov(f):
    h = K.shrimp_head(); eye0.setdefault('h', h.copy()); e = eye0['h']
    return dict(loc=e + V((0.0, 0.004, 0.012)), target=e + V((0.0, 1.0, 0.06)), lens=24)
ani.label(7.0, 9.7, '100X BLURRIER', lambda: (eye0.get('h', DOOR) + V((0.0, 0.5, 0.12))))

def sb(): return K.corners(K.body(K.sm))
def burrow(): return [DOOR + V((0.03, 0, 0.03)), DOOR + V((-0.03, 0, 0.0)), K.path_pt(0.85)]
def dig_close(f): return (sb() + [K.path_pt(0.3)], -90, 4, 40, 0.42)
ani.beat(T0, 'digs a burrow (loop frame)', dig_close, hold=True)
ani.beat(1.6, 'a place to hide', lambda f: (sb() + burrow(), -90, 6, 35, 0.42), glide=0.6)
ani.beat(4.0, 'up to the door', lambda f: (sb() + [DOOR + V((0, 0, 0.03))], -90, 6, 45, 0.45))
ani.beat(5.2, 'barely see: tiny eyes', lambda f: ([K.shrimp_head() + V((dx, dy, dz)) for dx in (-0.016, 0.016) for dy in (-0.01, 0.01) for dz in (-0.01, 0.012)], -60, 18, 50, 0.42))
ani.beat(6.07, 'her view (blurred)', pov, glide=0.35)
ani.finish('a')
