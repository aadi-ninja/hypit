# Animatic segment C (SIDE CUTAWAY) 34.30-44.00 s: sand caves in, by morning the door is buried -> she bulldozes it out
# (sand flies out of the door), tunnel kept 2.5 cm wide -> she climbs out into the open (dip to segment D).
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ani
from ani import F, rad, key, key_vis, V, ease
T0, T1 = 34.30, 44.00
K = ani.init('cut', T0, T1)
sc = bpy.context.scene; reef = K.reef; rig = K.rig; TY = K.TY
M = reef.mound(0, 0); DOOR = V((0, TY, M))
sr, sa, gr = K.sr, K.sa, K.gr
K.hide(K.em)
def lerp(a, b, u): return a + (b - a) * u
def seg(t, ta, tb): return ease((t - ta) / (tb - ta))

def her(s, step=0.0, dig=False):
    rig.shrimp_pose(sa, arm=(0, 0), sarm=(0, 0), claw=0, leftbig=False)
    K.tunnel_shrimp(s, step=step, dig=dig, big=True)
def pose(t):
    if t < 38.2: her(0.62 - 0.08 * seg(t, 34.3, 35.0), step=0.05 * math.sin(t * 2))          # just came down: resting below
    elif t < 39.2: her(lerp(0.54, 0.14, seg(t, 38.2, 39.2)), step=t * 2.6)
    elif t < 42.6:
        her(0.14 - 0.03 * seg(t, 39.2, 42.4) + 0.01 * math.sin(t * 7), step=t * 1.2, dig=True)
        rig.shrimp_pose(sa, arm=(-30 + 25 * math.sin(t * 8), 0), sarm=(-30 + 25 * math.sin(t * 8 + 1), 0))
    else: her(lerp(0.11, -0.06, seg(t, 42.6, 43.9)), step=t * 2.6)
    K.goby_in_tunnel(0.8, facing_up=True, bend=4 * math.sin(t * 1.3))
ani.bake(pose, T0, T1, every=2, who=('shrimp', 'goby'))

# cave-in: grains trickle into the shaft from the crater, then the packed plug fills the door (buried by morning)
ani.spray(34.4, 37.6, DOOR + V((0, 0, 0.03)), n=12, seed=2, up=0.004, side=0.012, period=0.6)
K.night_plug(1.0)
plug = [o for o in K.S['fx'] if o.name.startswith(('plug', 'rubble'))]
for o in plug:
    s1 = o.scale.copy(); l1 = o.location.copy(); base = V((l1.x, l1.y, M - 0.03))
    for t_, u in ((T0, 0.0), (34.6, 0.05), (37.6, 1.0), (39.4, 1.0), (42.4, 0.0)):
        o.scale = s1 * max(u, 0.001); o.location = base.lerp(l1, u); o.keyframe_insert('scale', frame=F(t_)); o.keyframe_insert('location', frame=F(t_))
    key_vis([o], F(T0), False); key_vis([o], F(34.6), True); key_vis([o], F(42.4), False)
ani.spray(39.4, 42.6, DOOR + V((0, 0, 0.012)), n=22, seed=6, up=0.05, side=0.06)
mk0 = len(K.S['fx']); K.width_marker(0.42); mk = K.S['fx'][mk0:]
key_vis(mk, F(T0), False); key_vis(mk, F(41.3), True); key_vis(mk, F(43.75), False)
ani.label(41.5, 43.7, '2.5 CM', lambda: K.path_pt(0.42) + V((-0.03, -0.012, -0.01)))

def sb(): return K.corners(K.body(K.sm))
ani.beat(T0, 'caves in, door buried', lambda f: (sb() + [DOOR + V((0.04, 0, 0.04)), DOOR + V((-0.04, 0, 0))], -90, 5, 40, 0.42))
ani.beat(38.26, 'bulldozes it out', lambda f: (sb() + [DOOR + V((0, 0, 0.05)), K.path_pt(0.45)], -90, 4, 40, 0.42))
ani.beat(41.3, '2.5 cm wide', lambda f: (sb() + [K.path_pt(0.5), DOOR + V((0, 0, 0.03))], -90, 4, 45, 0.42))
ani.beat(42.7, 'out into the open', lambda f: (sb() + [DOOR + V((0, 0, 0.04))], -90, 10, 45, 0.42), glide=0.3)
ani.finish('c')
