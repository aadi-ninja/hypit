# exec'd by build_film.py (--full) after the 30.6 s sample part: the rest of the film, 30.6 s -> 113.6 s, one continuous set.
#   B8  30.6 storm: rain pours down the hole into the nursery            B9  34.8 she builds the crater mound (CRATER MOUND 40.5)
#   B10 42.1 water runs round it, a tower to keep watch from            B11 46.0 stale air: the pups fart (PFFT!)
#   B12 50.6 she digs the back tunnel up to a low round mound           B13 55.6 wind pulls air through (NATURAL AIR CONDITIONING 61.3)
#   B14 63.4 she can't guard and feed                                   B15 66.8 her family moves in (COTERIE 71.1)
#   B16 72.4 the coyote comes back; she barks, everyone dives in        B17 86.2 ALARM CALL
#   B18 87.8 the coyote shoves its head in; she waits in the side room  B19 94.2 LISTENING POST
#   B20 96.2 it digs till exhausted, gives up, leaves                   B21 101.8 she pops out, yips the all-clear, the town yips back
#   B22 108.96 next spring: grown pups leave home, one digs its own hole
G1 = SET.height_fn(1.0, 0.0); G2 = SET.height_fn(1.0, 1.0)
TOP = (0.12, FY + 0.16, 0.25); DOME_TOP = (1.60, FY + 0.20, 0.08)
ADULT2 = ['#bd8c55', '#eed6a8', '#6f4a2c', '#3a2418', '#2e2219']; ADULT3 = ['#c98847', '#f1d3a2', '#80583a', '#3a2418', '#2e2219']
for nm, pal, scl in [('aunt', ADULT2, 0.48), ('uncle', ADULT3, 0.52), ('nb0', ADULT2, 0.5), ('nb1', ADULT3, 0.5), ('nb2', ADULT2, 0.5), ('nb3', ADULT3, 0.5),
                     ('young0', ADULT3, 0.44), ('young1', ADULT3, 0.44)]:
    CAST[nm] = chars.prairie_dog(nm, palette=pal, scale=scl); set_rest(CAST[nm], (0, 30, 0), 0)
    for o in [CAST[nm]] + list(CAST[nm].children_recursive): common.vis(o, 1, False)
def show(rig, t, on=True):
    for o in [rig] + list(rig.children_recursive):
        if o.name.startswith('coyote_redeye'): continue
        common.vis(o, F(t), on)
def go(rig, t0, t1, pts, act='walk', **kw):                       # in-place gait carried along a 3D path (tunnels, shafts)
    f0, f1 = F(t0) + 1, F(t1); st_ = json.loads(rig['_state']); p0 = st_['pos']
    apply(rig, act, (f0, f1), ground=const(p0[2]), path=[(p0[0] + 0.9, p0[1], p0[2])]); repath(rig, f0, f1, pts, **kw)
def hold(rig, t0, t1, act, ground, **kw): apply(rig, act, (F(t0) + 1, F(t1)), ground=ground, **kw)
def tf(x, z): return tunnel_floor(x, z)
SHAFT_DOWN = [tf(0.0, -0.06), tf(0.0, -0.36), tf(-0.06, -0.50), tf(-0.24, -1.05), tf(-0.14, -1.70), tf(0.12, -1.94), tf(0.30, -2.02)]
BACK_UP = [tf(0.92, -2.02), tf(1.22, -1.50), tf(1.40, -0.80), tf(1.43, -0.30), (1.45, Y_IN + 0.04, 0.06)]

# ---------------------------------------------------------------- set states
SET_ = dict(soil='deep_home', grass='lawn5', ring=True, crater=0.0, dome=0.0, straw=True)
def S(t, **kw): d = dict(SET_); d.update(kw); st(t, **d)
S(30.6, sky_state='storm', rain=True)
S(31.0, sky_state='storm', rain=True, stream=True)
S(32.5, sky_state='storm', rain=True, stream=True, puddle=False)
for k, t in [(0.15, 35.3), (0.3, 36.0), (0.45, 36.7), (0.6, 37.4), (0.75, 38.1), (0.9, 38.8), (1.0, 39.5)]:
    S(t, sky_state='storm', rain=True, stream=t < 37.0, puddle=False, ring=k < 0.3, crater=k)
S(42.1, sky_state='storm', rain=True, puddle=False, ring=False, crater=1.0, rivulets=True)
S(46.0, ring=False, crater=1.0)
S(48.3, ring=False, crater=1.0, stale=True)                       # the "stale air" gag: green puffs from the pups
S(50.5, ring=False, crater=1.0)

# ---------------------------------------------------------------- pups (in the nursery from here on)
for i in range(3):
    p = CAST['pup%d' % i]; hx = NUR_X[i][1]
    for (ta, tb, act, ex) in [(30.6, 42.0, 'shiver', 'scared'), (42.0, 48.2, 'idle_breathe', 'calm'), (48.2, 50.6, 'idle_breathe', 'happy'),
                              (50.6, 72.4, 'sleep', 'sleepy'), (72.4, 87.8, 'idle_breathe', 'calm'), (87.8, 96.2, 'shiver', 'scared'),
                              (96.2, END_T, 'sleep', 'sleepy')]:
        hold(p, ta, tb, act, NURF, head=hx); set_expression(p, ex, frame=F(ta) + 1)

# ---------------------------------------------------------------- mum
hold(m, 30.6, 32.8, 'shiver', NURF); set_expression(m, 'scared', frame=F(30.7))
go(m, 32.8, 34.8, [None, (0.40, Y_IN, NURF(0.40, Y_IN))] + SHAFT_DOWN[::-1] + [(0.02, Y_IN + 0.06, 0.02), (0.30, FY + 0.24, 0.0), (0.50, FY + 0.24, 0.0)], act='trot', via=1)
set_expression(m, 'determined', frame=F(34.0))
hold(m, 34.8, 40.4, 'nose_tamp', G1, target=(0.25, FY + 0.15, 0.10))
apply(m, 'walk', (F(40.4) + 1, F(42.0)), ground=G1, path=[(0.30, FY + 0.26, 0.0), TOP])
hold(m, 42.0, 45.0, 'stand_sentinel', G1, head=-0.3); set_expression(m, 'calm', frame=F(42.0))
go(m, 45.0, 46.8, [None, (0.03, Y_IN + 0.04, 0.26)] + SHAFT_DOWN + [(0.60, Y_IN, NURF(0.60, Y_IN)), (0.98, Y_IN, NURF(0.98, Y_IN))], act='trot')
hold(m, 46.8, 50.6, 'idle_breathe', NURF); set_expression(m, 'sleepy', frame=F(46.9)); set_expression(m, 'scared', frame=F(48.6))
# the back tunnel, dug up from the nursery to a second door; it opens just ahead of her nose
VT0, VT1 = 50.6, 55.0; VPATH = [None] + BACK_UP
go(m, VT0, VT1, VPATH, act='dig_forward', ease=False, pitch_max=1.45); set_expression(m, 'determined', frame=F(50.7))
from film_util import polyline as _pl
_VP, _VL, _VT = _pl([(0.98, Y_IN, NURF(0.98, Y_IN))] + BACK_UP); _L0 = _VL[0]; _Lc = sum(math.dist(a, b) for a, b in zip(SET.T_BACK[:-1], SET.T_BACK[1:]))
def vt_at(s_): return VT0 + (VT1 - VT0) * max(0.0, min(1.0, s_ / _VT))
for i, k in enumerate(SET.VENT_STEPS):
    t_ = VT0 + 0.2 if i == 0 else vt_at(_L0 + SET.VENT_STEPS[i - 1] * _Lc - 0.30)
    S(t_, soil='vent%d' % i, ring=False, crater=1.0)
for k, t in [(0.3, 54.0), (0.6, 54.5), (1.0, 55.0)]: S(t, soil='vent%d' % (len(SET.VENT_STEPS) - 1), ring=False, crater=1.0, dome=k)
SV = dict(soil='vent_home', ring=False, crater=1.0, dome=1.0)
S(55.0, **SV); S(55.6, wind=True, **SV); S(63.3, **SV); S(96.2, ruler=True, **SV); S(101.8, **SV)
apply(m, 'walk', (F(55.0) + 1, F(55.8)), ground=G2, path=[DOME_TOP])
hold(m, 55.8, 58.2, 'stand_sentinel', G2, head=2.0); set_expression(m, 'happy', frame=F(56.0))
apply(m, 'walk', (F(58.2) + 1, F(60.2)), ground=G2, path=[(1.2, FY + 0.28, 0.0), (0.55, FY + 0.28, 0.0), TOP])
hold(m, 60.2, 66.8, 'stand_sentinel', G2, head=-0.3); set_expression(m, 'scared', frame=F(63.4))
apply(m, 'walk', (F(66.8) + 1, F(68.4)), ground=G2, path=[(0.45, FY + 0.45, 0.0), (0.85, 0.25, 0.0)]); set_expression(m, 'happy', frame=F(67.0))
hold(m, 68.4, 72.4, 'bite_grass', G2)
apply(m, 'walk', (F(72.4) + 1, F(73.8)), ground=G2, path=[(0.40, FY + 0.50, 0.0), TOP]); set_expression(m, 'scared', frame=F(72.5))
hold(m, 73.8, 86.6, 'stand_sentinel', G2, head=0.9); set_expression(m, 'determined', frame=F(74.4))
go(m, 86.6, 87.6, [None, (0.03, Y_IN + 0.04, 0.26), tf(0.0, -0.06), tf(0.03, -0.26), (0.10, Y_IN, HF + 0.01), (0.34, Y_IN, HOMEF(0.34, Y_IN))], act='trot', head=PI)
hold(m, 87.6, 101.6, 'idle_breathe', HOMEF)                      # the listening post: just inside the door, facing it
go(m, 101.6, 102.6, [None, (0.10, Y_IN, HF + 0.01), tf(0.03, -0.26), tf(0.0, -0.06), (0.03, Y_IN + 0.04, 0.26), TOP], act='trot')
set_expression(m, 'happy', frame=F(101.8))
hold(m, 102.6, 105.8, 'jump_yip', G2, head=0.6, yips=3)
hold(m, 105.8, END_T, 'stand_sentinel', G2, head=0.3)

# ---------------------------------------------------------------- coyote: leaves after the first peek, comes back later
apply(c, 'walk', (F(24.0) + 1, F(27.5)), ground=CG, path=[(-1.2, 0.2, 0.0), (-2.8, 1.5, 0.0)])
show(c, 27.5, False)
for o in REDEYES: common.vis(o, F(27.5), False)
set_rest(c, (2.6, 3.0, 0.0), -2.3); show(c, 72.4); set_expression(c, 'determined', frame=F(72.4))
apply(c, 'walk', (F(72.4) + 1, F(74.4)), ground=G2, path=[(2.0, 1.9, 0.0)])
apply(c, 'trot', (F(74.4) + 1, F(80.0)), ground=G2, path=[(1.4, 1.2, 0.0)])
apply(c, 'walk', (F(80.0) + 1, F(84.0)), ground=G2, path=[(1.1, 1.7, 0.0)])                  # stays well behind her while she barks
apply(c, 'trot', (F(84.0) + 1, F(87.8)), ground=G2, path=[(0.5, 2.2, 0.0), (-1.0, 2.0, 0.0), (-1.5, 0.6, 0.0), (-1.4, 0.15, 0.0), (-0.45, FY + 0.30, 0.0)])   # side-on to the door, like the first visit
apply(c, 'poke_head', (F(87.8) + 1, F(96.2)), ground=G2, target=(0.0, FY + 0.1, 0.28))
for o in REDEYES: common.vis(o, F(87.9), True); common.vis(o, F(96.2), False)
apply(c, 'dig_forward', (F(96.2) + 1, F(100.0)), ground=G2, target=(-0.2, FY + 0.15, 0.15)); set_expression(c, 'sleepy', frame=F(98.4))
apply(c, 'walk', (F(100.0) + 1, F(103.6)), ground=G2, path=[(-1.3, 0.6, 0.0), (-2.7, 3.7, 0.0)])
show(c, 103.6, False)

# ---------------------------------------------------------------- the family (coterie), the neighbours, next spring
au, un = CAST['aunt'], CAST['uncle']
set_rest(au, (2.7, 0.7, 0.0), PI); set_rest(un, (3.0, 1.0, 0.0), PI); show(au, 66.8); show(un, 66.8)
apply(au, 'walk', (F(66.8) + 1, F(69.0)), ground=G2, path=[(1.62, FY + 0.30, 0.0)]); set_expression(au, 'happy', frame=F(66.8))
go(au, 69.0, 71.0, [None] + BACK_UP[::-1] + [(1.16, Y_IN, NURF(1.16, Y_IN))], act='trot')   # clear of pup0
hold(au, 71.0, END_T, 'idle_breathe', NURF, head=PI)             # babysitting the pups
apply(un, 'walk', (F(66.8) + 1, F(69.2)), ground=G2, path=[DOME_TOP]); set_expression(un, 'calm', frame=F(66.8))
hold(un, 69.2, 74.6, 'stand_sentinel', G2, head=1.2)
go(un, 74.6, 75.4, [None, (1.45, Y_IN + 0.04, 0.06), tf(1.43, -0.30)], act='trot'); show(un, 75.4, False)
set_rest(un, DOME_TOP, 0.6); show(un, 102.0); set_expression(un, 'happy', frame=F(102.0))
hold(un, 102.0, 102.8, 'idle_breathe', G2); hold(un, 102.8, 105.8, 'jump_yip', G2, yips=3); hold(un, 105.8, 108.96, 'stand_sentinel', G2)
show(un, 108.96, False)
NBM = H['neighbour_mounds']
for i, (mx, my) in enumerate(NBM):
    nb = CAST['nb%d' % i]; set_rest(nb, (mx + 0.45, my - 0.1, 0.0), 0.0); show(nb, 72.4)
    hold(nb, 72.4, 75.0 + 0.2 * i, 'bite_grass', G2)
    apply(nb, 'trot', (F(75.0 + 0.2 * i) + 1, F(76.4 + 0.2 * i)), ground=G2, path=[(mx + 0.08, my - 0.05, 0.0)]); show(nb, 76.4 + 0.2 * i, False)
    set_rest(nb, (mx + 0.14, my - 0.14, 0.0), -1.2); show(nb, 105.9 + 0.4 * i); set_expression(nb, 'happy', frame=F(105.9))
    hold(nb, 105.9 + 0.4 * i, 108.96, 'jump_yip', G2, head=-1.2, yips=3); show(nb, 108.96, False)
y0_, y1_ = CAST['young0'], CAST['young1']
set_rest(y0_, (1.75, 0.65, 0.0), 0.3); set_rest(y1_, (2.55, 0.25, 0.0), 0.0); show(y0_, 108.96); show(y1_, 108.96)
apply(y0_, 'walk', (F(108.96) + 1, NF), ground=G2, path=[(2.15, 0.85, 0.0)]); set_expression(y0_, 'happy', frame=F(109.0))
apply(y1_, 'dig_forward', (F(108.96) + 1, NF), ground=G2, target=(2.75, 0.25, 0.0)); set_expression(y1_, 'determined', frame=F(109.0))

# ---------------------------------------------------------------- cameras (closer framing, high 3/4, slow push-in), labels, gag cues
FULL_CAMS = [
    (31.2, 32.9, (0.62, -3.6, -0.85), (0.50, -0.60, -1.45), 32),     # rain pours down the shaft into the nursery
    (34.0, 40.3, (0.55, -1.9, 0.75), (0.25, -0.40, 0.10), 32),       # building the crater mound, close
    (41.0, 45.2, (0.75, -2.1, 1.00), (0.15, -0.30, 0.18), 32),       # the tower, water running round it
    (46.3, 50.2, (0.75, -2.40, -1.70), (0.68, -0.60, -2.12), 32),    # nursery: stale air, PFFT
    (51.0, 55.3, (1.10, -3.80, -0.55), (1.00, -0.60, -1.05), 32),    # digging the back tunnel up to the low door
    (56.2, 62.9, (0.78, -4.90, -0.25), (0.70, -0.60, -1.05), 32),    # the airflow (wide: both doors)
    (63.6, 66.4, (0.35, -4.90, -0.25), (0.32, -0.60, -1.05), 32),    # guard on top, pups far below
    (67.2, 70.6, (1.25, -2.40, 0.75), (1.10, 0.20, 0.10), 32),       # the family moves in
    (71.1, 72.3, (0.78, -4.90, -0.15), (0.70, -0.60, -1.00), 32),     # coterie: guard, eater, babysitter
    (73.0, 79.6, (0.55, -2.60, 0.95), (0.55, 0.90, 0.25), 30),       # the coyote comes back; she barks; everyone dives
    (80.3, 87.2, (0.35, -1.50, 0.55), (0.12, -0.40, 0.40), 32),      # close on her barking (ALARM CALL)
    (88.0, 90.0, (0.05, -2.30, 0.45), (-0.10, -0.50, 0.00), 32),     # the coyote's head in the hole, red eyes
    (90.8, 95.9, (0.35, -2.30, -0.05), (0.20, -0.60, -0.30), 32),    # she waits in the side room (LISTENING POST)
    (96.8, 101.2, (0.30, -4.90, -0.15), (0.15, -0.60, -1.00), 32),    # it digs, can't reach the pups 3 m down
    (102.0, 108.5, (0.60, -3.20, 1.30), (0.50, 1.60, 0.20), 32),     # all-clear: the whole town yips
    (109.4, END_T, (2.00, -2.40, 0.80), (2.00, 0.30, 0.12), 32)]     # next spring
def mum_head(): return tuple(m.matrix_world @ m.pose.bones['head'].tail)
FULL_LABELS = [('CRATER MOUND', 40.5, 42.0, (-0.28, FY, 0.18)), ('NATURAL AIR CONDITIONING', 61.3, 63.0, (0.62, FY, -1.55)),
               ('COTERIE', 71.1, 72.4, (1.45, FY + 0.2, 0.40)), ('ALARM CALL', 86.2, 87.6, mum_head), ('LISTENING POST', 94.2, 96.0, (0.42, FY, -0.38))]
BARKS = [74.8, 76.0, 77.2, 78.4, 79.6, 80.8, 82.0, 83.2, 84.4, 85.6]
def FULL_CUES():
    out = dict(barks=[], pfft=[])
    for t in BARKS:
        sc.frame_set(F(t)); c_ = w2c(sc, cam, Vector(mum_head())); out['barks'].append(dict(t=t, xy=[round(c_.x * 1080), round((1 - c_.y) * 1920)]))
    for i, t in enumerate([48.4, 49.0, 49.6]):
        sc.frame_set(F(t)); x = NUR_X[i][0]; c_ = w2c(sc, cam, Vector((x, Y_P, NF_ + 0.08)))
        out['pfft'].append(dict(t=t, xy=[round(c_.x * 1080), round((1 - c_.y) * 1920)]))
    return out
