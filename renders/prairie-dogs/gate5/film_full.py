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
def _inhole(g): return g                            # r5: back ON the crater rim (in-hole read as sunk into the mound)
HG1, HG2 = _inhole(G1), _inhole(G2)                # aadi r4: the sentinel stands IN the crater hole, half out, looking out
TOP = (0.12, FY + 0.16, 0.25); DOME_TOP = (1.60, FY + 0.20, 0.08)
ADULT2 = ['#bd8c55', '#eed6a8', '#6f4a2c', '#3a2418', '#2e2219']; ADULT3 = ['#c98847', '#f1d3a2', '#80583a', '#3a2418', '#2e2219']
for nm, pal, scl in [('aunt', ADULT2, 0.48), ('uncle', ADULT3, 0.52), ('nb0', ADULT2, 0.5), ('nb1', ADULT3, 0.5), ('nb2', ADULT2, 0.5), ('nb3', ADULT3, 0.5),
                     ('young0', ADULT3, 0.44), ('young1', ADULT3, 0.44)]:
    CAST[nm] = chars.prairie_dog(nm, palette=pal, scale=scl); set_rest(CAST[nm], (0, 30, 0), 0)
    for o in [CAST[nm]] + list(CAST[nm].children_recursive): common.vis(o, 1, False)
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
go(m, 32.8, 34.8, [None, (0.40, Y_IN, NURF(0.40, Y_IN))] + SHAFT_DOWN[::-1] + [(0.02, Y_IN + 0.06, 0.02), (0.30, FY + 0.30, 0.0), (0.70, FY + 0.16, 0.0)], act='trot', via=1)
set_expression(m, 'determined', frame=F(34.0))
hold(m, 34.8, 37.6, 'nose_tamp', const(0.0), target=(0.0, FY + 0.12, 0.10))
apply(m, 'walk', (F(37.6) + 1, F(38.3)), ground=const(0.0), path=[(0.64, FY + 0.34, 0.0)])
hold(m, 38.3, 40.4, 'nose_tamp', const(0.0), target=(0.0, FY + 0.12, 0.10))
apply(m, 'walk', (F(40.4) + 1, F(42.0)), ground=HG1, path=[(0.62, FY + 0.20, 0.0), TOP])
hold(m, 42.0, 45.0, 'stand_sentinel', HG1, head=-0.3); set_expression(m, 'calm', frame=F(42.0))
go(m, 45.0, 46.8, [None, (0.03, Y_IN + 0.04, 0.26)] + SHAFT_DOWN + [(0.60, Y_IN, NURF(0.60, Y_IN)), (0.98, Y_IN, NURF(0.98, Y_IN))], act='trot')
hold(m, 46.8, 50.6, 'idle_breathe', NURF); set_expression(m, 'sleepy', frame=F(46.9)); set_expression(m, 'scared', frame=F(48.6))
# the back tunnel, dug up from the nursery to a second door; it opens just ahead of her nose
VT0, VT1 = 50.6, 53.5; VPATH = [None] + BACK_UP
go(m, VT0, VT1, VPATH, act='dig_forward', ease=False, pitch_max=1.45, surge=7); dirt(m, VT0 + 0.1, VT1); set_expression(m, 'determined', frame=F(50.7))
from film_util import polyline as _pl
_VP, _VL, _VT = _pl([(0.98, Y_IN, NURF(0.98, Y_IN))] + BACK_UP); _L0 = _VL[0]; _Lc = sum(math.dist(a, b) for a, b in zip(SET.T_BACK[:-1], SET.T_BACK[1:]))
def vt_at(s_): return VT0 + (VT1 - VT0) * max(0.0, min(1.0, s_ / _VT))
for i, k in enumerate(SET.VENT_STEPS):
    t_ = VT0 + 0.2 if i == 0 else vt_at(_L0 + SET.VENT_STEPS[i - 1] * _Lc - 0.30)
    S(t_, soil='vent%d' % i, ring=False, crater=1.0)
for k, t in [(0.3, 52.9), (0.6, 53.2), (1.0, 53.5)]: S(t, soil='vent%d' % (len(SET.VENT_STEPS) - 1), ring=False, crater=1.0, dome=k)
SV = dict(soil='vent_home', ring=False, crater=1.0, dome=1.0)
S(53.5, **SV); S(55.6, wind=True, **SV); S(63.3, **SV); S(98.4, ruler=True, **SV); S(100.0, **SV); S(101.8, **SV)
SET.animate_gas(H, F(55.6), F(59.0))              # "sucks the stale air out": green gas leaves by the front door
apply(m, 'walk', (F(53.5) + 1, F(54.2)), ground=G2, path=[DOME_TOP])
hold(m, 54.2, 58.2, 'stand_sentinel', G2, head=2.0); set_expression(m, 'happy', frame=F(56.0))
apply(m, 'walk', (F(58.2) + 1, F(60.2)), ground=HG2, path=[(1.2, FY + 0.28, 0.0), (0.55, FY + 0.28, 0.0), TOP])
hold(m, 60.2, 66.8, 'stand_sentinel', HG2, head=-0.3); set_expression(m, 'scared', frame=F(63.4))
apply(m, 'walk', (F(66.8) + 1, F(68.4)), ground=G2, path=[(0.45, FY + 0.45, 0.0), (0.85, 0.25, 0.0)]); set_expression(m, 'happy', frame=F(67.0))
hold(m, 68.4, 72.4, 'bite_grass', G2)
apply(m, 'walk', (F(72.4) + 1, F(73.8)), ground=HG2, path=[(0.40, FY + 0.50, 0.0), TOP]); set_expression(m, 'scared', frame=F(72.5))
hold(m, 73.8, 86.6, 'stand_sentinel', HG2, head=0.9); set_expression(m, 'determined', frame=F(74.4))
go(m, 86.6, 87.6, [None, (0.03, Y_IN + 0.04, 0.26), tf(0.0, -0.06), tf(0.03, -0.26), (0.10, Y_IN, HF + 0.01), (0.34, Y_IN, HOMEF(0.34, Y_IN))], act='trot', head=PI)
hold(m, 87.6, 101.6, 'idle_breathe', HOMEF)                      # the listening post: just inside the door, facing it
go(m, 101.6, 102.6, [None, (0.10, Y_IN, HF + 0.01), tf(0.03, -0.26), tf(0.0, -0.06), (0.03, Y_IN + 0.04, 0.26), TOP], act='trot')
set_expression(m, 'happy', frame=F(101.8))
hold(m, 102.6, 105.8, 'jump_yip', HG2, head=0.6, yips=3)
hold(m, 105.8, END_T, 'stand_sentinel', HG2, head=0.3)

# ---------------------------------------------------------------- coyote: leaves after the first peek, comes back later
set_rest(c, (2.6, 3.0, 0.0), -2.3); show(c, 72.4); set_expression(c, 'determined', frame=F(72.4))
apply(c, 'walk', (F(72.4) + 1, F(74.4)), ground=G2, path=[(2.0, 1.9, 0.0)])
apply(c, 'trot', (F(74.4) + 1, F(80.0)), ground=G2, path=[(1.4, 1.2, 0.0)])
apply(c, 'walk', (F(80.0) + 1, F(84.0)), ground=G2, path=[(1.1, 1.7, 0.0)])                  # stays well behind her while she barks
apply(c, 'trot', (F(84.0) + 1, F(87.8)), ground=G2, path=[(0.5, 2.2, 0.0), (-1.0, 2.0, 0.0), (-1.5, 0.6, 0.0), (-1.4, 0.15, 0.0), (-0.30, FY + 0.13, 0.0)])   # side-on to the door, like the first visit
apply(c, 'poke_head', (F(87.8) + 1, F(96.2)), ground=G2, target=(0.05, FY - 0.15, 0.0), ramp=0.45, neck_add=30, head_add=20, chest_add=10, lean=0.05)   # r6: snout into the crater-top door, face + red eye stay visible
for o in REDEYES: common.vis(o, F(87.9), True); common.vis(o, F(96.2), False)
apply(c, 'walk', (F(96.2) + 1, F(96.7)), ground=G2, path=[(-0.42, FY + 0.12, 0.0)])          # r6: steps back off the crater so its head stays visible while it digs
apply(c, 'dig_forward', (F(96.7) + 1, F(100.0)), ground=G2, target=(-0.15, FY + 0.12, 0.10)); set_expression(c, 'sleepy', frame=F(98.4))
apply(c, 'walk', (F(100.0) + 1, F(103.6)), ground=G2, path=[(-1.3, 0.6, 0.0), (-2.7, 3.7, 0.0)])
show(c, 103.6, False)

# ---------------------------------------------------------------- the family (coterie), the neighbours, next spring
au, un = CAST['aunt'], CAST['uncle']
set_rest(au, (2.7, 0.7, 0.0), PI); set_rest(un, (3.0, 1.0, 0.0), PI); show(au, 66.8); show(un, 66.8)
apply(au, 'walk', (F(66.8) + 1, F(69.0)), ground=G2, path=[(1.62, FY + 0.30, 0.0)]); set_expression(au, 'happy', frame=F(66.8))
go(au, 69.0, 71.0, [None] + BACK_UP[::-1] + [(1.16, Y_IN, NURF(1.16, Y_IN))], act='trot')   # clear of pup0
hold(au, 71.0, END_T, 'idle_breathe', NURF, head=PI)             # babysitting the pups
apply(un, 'walk', (F(66.8) + 1, F(69.2)), ground=G2, path=[DOME_TOP]); set_expression(un, 'calm', frame=F(66.8))
hold(un, 69.2, 83.4, 'stand_sentinel', G2, head=1.2)
go(un, 83.4, 84.1, [None, (1.45, Y_IN + 0.04, 0.06), tf(1.43, -0.30)], act='trot'); show(un, 84.1, False)
set_rest(un, DOME_TOP, 0.6); show(un, 102.0); set_expression(un, 'happy', frame=F(102.0))
hold(un, 102.0, 102.8, 'idle_breathe', G2); hold(un, 102.8, 105.8, 'jump_yip', G2, yips=3); hold(un, 105.8, 108.96, 'stand_sentinel', G2)
show(un, 108.96, False)
NBM = H['neighbour_mounds']
NB_GRAZE = [(-1.0, 1.3), (2.0, 1.7), (-0.9, 0.4), (2.4, 0.5)]; NB_HOLE = [(-1.72, 2.12), (2.52, 2.52), (-1.72, 2.12), (2.52, 2.52)]
for i, (mx, my) in enumerate(NBM):
    nb = CAST['nb%d' % i]; gx, gy = NB_GRAZE[i]; hx_, hy_ = NB_HOLE[i]; set_rest(nb, (gx, gy, 0.0), 0.0); show(nb, 72.4)
    hold(nb, 72.4, 82.9 + 0.25 * i, 'bite_grass', G2)
    apply(nb, 'trot', (F(82.9 + 0.25 * i) + 1, F(84.4 + 0.25 * i)), ground=G2, path=[(hx_, hy_, 0.0)]); show(nb, 84.4 + 0.25 * i, False)
    set_rest(nb, (mx + 0.14, my - 0.14, 0.0), -1.2); show(nb, 105.9 + 0.4 * i); set_expression(nb, 'happy', frame=F(105.9))
    hold(nb, 105.9 + 0.4 * i, 108.96, 'jump_yip', G2, head=-1.2, yips=3); show(nb, 108.96, False)
y0_, y1_ = CAST['young0'], CAST['young1']
set_rest(y0_, (0.45, FY + 0.14, 0.0), 0.0); set_rest(y1_, (0.85, FY + 0.14, 0.0), 0.0); show(y0_, 108.96); show(y1_, 108.96)   # near the opening's landing spot (loop)
apply(y0_, 'walk', (F(108.96) + 1, NF), ground=G2, path=[(0.62, FY + 0.16, 0.0)]); set_expression(y0_, 'happy', frame=F(109.0))
apply(y1_, 'dig_forward', (F(108.96) + 1, NF), ground=G2, target=(1.05, FY + 0.14, 0.0)); set_expression(y1_, 'determined', frame=F(109.0))

# ---------------------------------------------------------------- moving weather + water + air (aadi: rain, water and wind must ANIMATE; lightning for the storm)
SET.animate_rain(H, F(30.6), F(46.0), speed=5.5)
SET.animate_flow(H, 'stream', F(31.0), F(37.2), 0.9)
for k_ in range(3): SET.animate_flow(H, 'rivulet%d' % k_, F(42.0), F(46.2), 0.55)
for k_, sp_ in (('wind_in', 0.7), ('wind_mid', 0.7), ('wind_out', 0.7), ('wind_top', 0.9)): SET.animate_flow(H, k_, F(55.5), F(63.5), sp_)
THUNDER = [30.9, 37.95]                            # aadi r4: two thunderclaps are enough
for i_, t_ in enumerate(THUNDER): SET.lightning(H, F(t_), i_)

# ---------------------------------------------------------------- thought cloud (79.0-82.8): what her bark MEANS, played by a "dream" coyote off to the side
# rendered by a second camera (cam_cloud) into frames_cloud and pasted into a cloud above her head in post
DC = chars.coyote('dreamcoy'); set_rest(DC, (4.5, 1.25, 0.0), 0.0); show(DC, 0.0, False); show(DC, 78.9); show(DC, 82.9, False)
set_expression(DC, 'determined', frame=1)
apply(DC, 'stalk', (F(78.9) + 1, F(80.3)), ground=const(0.0), path=[(5.35, 1.1, 0.0)])                   # "it means a coyote": creeping
hold(DC, 80.3, 81.25, 'idle_breathe', const(0.0), head=-PI / 2 + 0.25)                                  # "how big it is": towering over the lens
apply(DC, 'trot', (F(81.25) + 1, F(82.9)), ground=const(0.0), path=[(5.6, 1.0, 0.0), (8.2, 0.95, 0.0)])  # "how fast it's coming": racing past
CC = bpy.data.objects.new('cam_cloud', bpy.data.cameras.new('cam_cloud')); sc.collection.objects.link(CC); CC.data.lens = 30
from film_util import look_euler
for f in range(F(78.9), F(82.9) + 1):
    t_ = (f - 1) / FPS; p_ = Vector([fc_val(DC, 'location', k, f, DC.location[k]) for k in range(3)])
    if t_ < 80.3: loc, tg = (p_.x - 0.1, p_.y - 3.4, 0.45), (p_.x + 0.1, p_.y, 0.28)
    elif t_ < 81.25: w_ = sm((t_ - 80.3) / 0.6); loc, tg = (p_.x + 0.05, p_.y - 2.9 + 0.4 * w_, 0.12), (p_.x, p_.y, 0.40 + 0.04 * w_)
    else: loc, tg = (p_.x - 0.6, p_.y - 3.2, 0.42), (p_.x + 0.2, p_.y, 0.3)
    CC.location = loc; CC.rotation_euler = look_euler(loc, tg); CC.keyframe_insert('location', frame=f); CC.keyframe_insert('rotation_euler', frame=f)
CLOUD = (76.0, 82.75); CLIP0 = 79.0                 # 76-79: red DANGER! in the cloud, then the dream coyote
def mum_head(): return tuple(m.matrix_world @ m.pose.bones['head'].tail)
FULL_LABELS = [('CRATER MOUND', 40.5, 42.0, (-0.28, FY, 0.18)), ('NATURAL AIR CONDITIONING', 61.3, 63.0, (0.62, FY, -1.55)),
               ('COTERIE', 71.1, 72.4, (1.45, FY + 0.2, 0.40)), ('ALARM CALL', 86.2, 87.6, mum_head), ('LISTENING POST', 94.2, 96.0, (0.42, FY, -0.38))]
BARKS = [74.8, 75.7, 83.0, 84.1, 85.2]            # speech-bubble barks; none while the thought cloud is up
BARK_SND = [76.6, 77.6, 78.6]                      # bark sounds only, under the DANGER cloud
def FULL_CUES():
    out = dict(barks=[], pfft=[], thunder=THUNDER, chomps=CHOMPS, cloud=dict(t0=CLOUD[0], t1=CLOUD[1], clip0=CLIP0, xy={}), bark_snd=BARK_SND)
    for f in range(F(CLOUD[0]), F(CLOUD[1]) + 1, 2):
        sc.frame_set(f); c_ = w2c(sc, cam, Vector(mum_head())); out['cloud']['xy'][f] = [round(c_.x * 1080), round((1 - c_.y) * 1920)]
        if f >= F(CLIP0):                                       # where the dream coyote sits in the cam_cloud frame, so post crops round it
            r_ = DC.matrix_world.translation + Vector((0, 0, 0.12)); h_ = DC.matrix_world @ DC.pose.bones['head'].tail
            out['cloud'].setdefault('cy', {})[f] = round(1 - w2c(sc, CC, (r_ + h_) / 2).y, 3)
    out['insults'] = []
    for i, (txt, t0_) in enumerate((('#### COYOTE!', 106.1), ('L COYOTE', 107.0))):
        nb_ = CAST['nb%d' % i]; d_ = dict(text=txt, t0=t0_, t1=t0_ + 1.6, xy={})
        for f in range(F(t0_), F(t0_ + 1.6) + 1, 2):
            sc.frame_set(f); c_ = w2c(sc, cam, nb_.matrix_world @ nb_.pose.bones['head'].tail); d_['xy'][f] = [round(c_.x * 1080), round((1 - c_.y) * 1920)]
        out['insults'].append(d_)
    for t in BARKS:
        sc.frame_set(F(t)); c_ = w2c(sc, cam, Vector(mum_head())); out['barks'].append(dict(t=t, xy=[round(c_.x * 1080), round((1 - c_.y) * 1920)]))
    for i, t in enumerate([48.4, 49.0, 49.6]):
        sc.frame_set(F(t)); x = NUR_X[i][0]; c_ = w2c(sc, cam, Vector((x, Y_P, NF_ + 0.08)))
        out['pfft'].append(dict(t=t, xy=[round(c_.x * 1080), round((1 - c_.y) * 1920)]))
    return out
