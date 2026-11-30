# exec'd by build_film.py (--full) in place of mum's first dig. bru3D-style opening (aadi's reference short): the hero DROPS IN
# from above onto the set, lands with a puff of dirt, the pups drop in after her one by one, then they all pop down the hole
# (pups first, mum last) and she digs the room. Camera: high and wide, pushing in and down to the den (INTRO_CAMS).
from film_util import fc_val
def lift(rig, f0, f1, dz):
    """add a fall offset dz(k), k 0..1 over f0..f1, to the rig AND its IK feet (keys already baked by apply)"""
    M = json.loads(rig['rigmeta']); objs = [rig] + [bpy.data.objects[n] for n in M['ik'].values()]
    for f in range(f0, f1 + 1):
        k = (f - f0) / max(f1 - f0, 1); h = dz(k)
        for o in objs:
            z = fc_val(o, 'location', 2, f, o.location[2]); o.location = (fc_val(o, 'location', 0, f, o.location[0]), fc_val(o, 'location', 1, f, o.location[1]), z + h)
            o.keyframe_insert('location', frame=f)
def drop(rig, t0, t1, h=1.3):                                   # free fall (accelerating) onto the ground at t1
    lift(rig, F(t0), F(t1), lambda k: h * (1 - k * k))
    lift(rig, F(t1) + 1, F(t1) + 6, lambda k: -0.025 * math.sin(math.pi * k))     # tiny squash on landing
def show_from(rig, t):
    for o in [rig] + list(rig.children_recursive): common.vis(o, 1, False); common.vis(o, F(t), True)
DIRT = common.toon('clodsoil', '#9a5f34')
def puff(x, y, t, n=7, r=0.16):                                  # dirt bits flung out on impact
    rr = random.Random(int(t * 100))
    for i in range(n):
        a = 2 * math.pi * i / n + rr.uniform(-0.3, 0.3); d = r * rr.uniform(0.6, 1.0)
        b = common.prim('ico_sphere', 'landbit', (x, y, 0.02), (0.014,) * 3, DIRT, subdivisions=1); b['kind'] = 'fx'; common.outline(b, 0.002)
        for k in range(7):
            u = k / 6; b.location = (x + math.cos(a) * d * u, y + math.sin(a) * d * 0.5 * u, 0.02 + 0.12 * math.sin(math.pi * u)); b.keyframe_insert('location', frame=F(t) + k * 3)
        common.vis(b, 1, False); common.vis(b, F(t), True); common.vis(b, F(t) + 19, False)
import random
SPOT = (0.72, FY + 0.14)                                         # where she lands, beside the door, side-on to the camera
set_rest(m, (SPOT[0], SPOT[1], 0.0), PI); show_from(m, 0.0)
apply(m, 'idle_breathe', (1, F(2.3)), ground=SURF); drop(m, 0.0, 0.4); puff(SPOT[0], SPOT[1], 0.4)
set_expression(m, 'happy', frame=1)
PUP_LAND = [(0.50, FY + 0.16, 0.55), (0.38, FY + 0.12, 0.75), (0.26, FY + 0.17, 0.95)]   # between her and the door
PUP_GO = [(1.85, 2.75), (1.65, 2.55), (1.45, 2.35)]                # furthest spot goes first
for i, (x, y, tl) in enumerate(PUP_LAND):
    p = CAST['pup%d' % i]; set_rest(p, (x, y, 0.0), PI); show_from(p, tl - 0.3)
    ta, tb = PUP_GO[i]
    apply(p, 'idle_breathe', (1, F(ta)), ground=SURF); drop(p, tl - 0.3, tl, h=0.9); puff(x, y, tl, n=4, r=0.09)
    hx, hh = PUPS_HOME[i]
    path = [None, (0.05, Y_IN + 0.04, 0.02), tunnel_floor(0.0, -0.06), tunnel_floor(0.03, -0.26), (0.10, Y_IN, HF + 0.01), (hx - 0.06, Y_IN, HOMEF(hx - 0.06, Y_IN)), (hx, Y_P, HOMEF(hx, Y_P))]
    f0, f1 = F(ta) + 1, F(tb); apply(p, 'walk', (f0, f1), ground=const(0.0), path=[(x - 0.9, y, 0.0)]); repath(p, f0, f1, path, via=1)
    apply(p, 'idle_breathe', (f1 + 1, F(6.2)), ground=HOMEF, head=hh)
# mum last: down the hole, backs into the room facing the shaft wall, digs it bigger
IN = [None, (0.05, Y_IN + 0.04, 0.02), tunnel_floor(0.0, -0.06), tunnel_floor(0.03, -0.26), (0.10, Y_IN, HF + 0.01), (0.20, Y_IN, HOMEF(0.20, Y_IN))]
f0, f1 = F(2.3) + 1, F(3.2); apply(m, 'trot', (f0, f1), ground=const(0.0), path=[(SPOT[0] - 1.0, SPOT[1], 0.0)]); repath(m, f0, f1, IN, head=PI)
apply(m, 'dig_forward', (F(3.2) + 1, F(6.2)), ground=HOMEF, target=(0.0, Y_IN, HF), particles=None)
INTRO_CAMS = [(0.0, 0.9, (0.95, -3.3, 1.45), (0.50, -0.20, 0.05), 30),      # high 3/4 over the door: she drops in
              (3.0, 5.7, (0.58, -2.48, 0.42), (0.50, -0.55, -0.42), 32)]     # pushed in and down to the den
