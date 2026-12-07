# Camel film hero (gate 5, 2026-12-08): the first ancestor (Protylopus, approved look board model) upgraded one body part at
# a time, exactly as the script adds them. Each stage is its own rig build (the "pop" between stages swaps rigs behind a
# sand puff); the final camel (cast.camel) takes over inside the vein x-ray, where the swap can't be seen.
#   hero(name, stage, scale=None)
#     0 ancestor: four little toes, short legs, short neck, no hump          (hook, "0.8 metres long", burning feet)
#     1 + SAND SHOE   wide leather two-toed pads
#     2 + STILTS      long legs (body lifted into cooler air)
#     3 + KNEEPADS    thick leather pads on the chest and knees (script v2, 2026-12-08)
#     4 + HEAT STORAGE  thick wool on the back (wool now belongs to this beat)   5 WATER RECYCLING (inside the nose)
#     6 + SAND GUARD  slit nostrils, two rows of lashes
#     7 + HUMP        one fat hump (wool moves onto it)
#     8 + long neck   (the stretch itself is a pose-bone scale on 'neck', see stretch_neck)
#     9 + THORN-PROOF MOUTH  thick split lips
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (os.path.join(R, 'library'), os.path.join(R, 'library', 'rigs'), os.path.join(R, 'beaver-v3', 'src')):
    if p not in sys.path: sys.path.insert(0, p)
from rigbase import make_rig, tuft_mesh, blob_mesh
from common import toon, outline, prim
import cast

SCALE = [0.62, 0.66, 0.8, 0.8, 0.8, 0.8, 0.82, 0.9, 1.0, 1.0]
LEGTOP = 0.40; FOOT = 0.035

def _lerp_hex(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))

def hero(name='hero', stage=0, scale=None, col=None, couch=False):
    col = col or bpy.data.collections.new(name)
    if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
    LEG = 1.85 if stage >= 2 else 1.0
    NECK = 1.9 if stage >= 8 else 1.0
    dz = (LEG - 1.0) * (LEGTOP - FOOT)
    HX0, HZ0 = 0.56, 0.60
    nvec = Vector((0.16, 0, 0.12)); noff = nvec * (NECK - 1.0) + Vector((0, 0, 0.06 * (NECK - 1.0)))
    def zmap(z): return FOOT + (z - FOOT) * (LEGTOP + dz - FOOT) / (LEGTOP - FOOT) if z < LEGTOP else z + dz
    bz = dz if not couch else 0.06 - 0.28        # couched: the chest pad (bottom at 0.28) rests on the sand
    def B_(p, leg=False):
        x, y, z = p
        if leg: return (x, y, zmap(z))
        q = Vector((x, y, z + bz))
        if x >= 0.455: q += noff
        return tuple(q)
    HX, HZ = HX0 + noff.x, HZ0 + bz + noff.z
    parts = []
    def P(kind, a, b, r=None, leg=False):
        if leg and couch: return
        if kind == 'cap': parts.append(('cap', B_(a, leg), B_(b, leg), r))
        else: parts.append((kind, B_(a, leg), b))
    P('ell', (0.20, 0, 0.42), (0.17, 0.11, 0.13)); P('ell', (-0.02, 0, 0.45), (0.22, 0.11, 0.12)); P('ell', (-0.22, 0, 0.47), (0.15, 0.11, 0.12))
    if NECK > 1.0:    # long neck: two segments, slimmer, the S-curve of a camel
        a = Vector(B_((0.30, 0, 0.46))); e = Vector(B_((0.46, 0, 0.58))); m = a.lerp(e, 0.5) + Vector((0.03, 0, -0.02))
        parts += [('cap', tuple(a), tuple(m), 0.055), ('cap', tuple(m), tuple(e), 0.045)]
    else:
        P('cap', (0.30, 0, 0.46), (0.46, 0, 0.58), 0.06)
    P('ell', (HX0, 0, HZ0), (0.09, 0.064, 0.072)); P('cap', (HX0 + 0.03, 0, HZ0 - 0.005), (HX0 + 0.13, 0, HZ0 - 0.04), 0.03)
    P('ell', (HX0 + 0.135, 0, HZ0 - 0.04), (0.02, 0.022, 0.02))
    if stage >= 9:    # thorn-proof mouth: thick, tough, split upper lip and a heavy lower lip
        P('ell', (HX0 + 0.15, 0, HZ0 - 0.05), (0.045, 0.04, 0.035)); P('ell', (HX0 + 0.135, 0, HZ0 - 0.085), (0.04, 0.032, 0.025))
        P('sub', (HX0 + 0.196, 0, HZ0 - 0.045), (0.022, 0.005, 0.025))
    P('cap', (-0.34, 0, 0.50), (-0.47, 0, 0.42), 0.024); P('cap', (-0.47, 0, 0.42), (-0.53, 0, 0.26), 0.018)
    if stage >= 7:    # the hump: one big rounded mound of fat over the middle of the back
        P('ell', (-0.03, 0, 0.58), (0.2, 0.1, 0.12)); P('ell', (-0.02, 0, 0.66), (0.13, 0.075, 0.08)); P('ell', (-0.01, 0, 0.71), (0.07, 0.05, 0.035))
    if stage >= 4:    # HEAT STORAGE wool: a thick mat of shaggy wool over the back (and over the hump once it exists): bumpy, darker
        import random as _r
        rw = _r.Random(11)
        for k in range(15):
            x = -0.28 + 0.54 * k / 14 + rw.uniform(-0.015, 0.015)
            top = 0.565 - 0.25 * (x / 0.4) ** 2
            if stage >= 7: top = max(top, 0.58 + 0.16 * max(0.0, 1 - (x / 0.2) ** 2) ** 0.8)
            P('ell', (x, rw.uniform(-0.015, 0.015), top + 0.012), (0.052, 0.092, 0.06))
    if stage >= 3: P('ell', (0.24, 0, 0.32), (0.08, 0.055, 0.04))         # KNEEPADS: the chest pad (sternal callus) under the chest
    FX, BX, Y = 0.20, -0.24, 0.065
    lr = 0.92 if LEG > 1 else 1.0          # long legs stay slim
    for s in (-1, 1):
        y = Y * s
        P('cap', (HX0 - 0.03, s * 0.035, HZ0 + 0.05), (HX0 - 0.07, s * 0.06, HZ0 + 0.11), 0.018)
        P('cap', (FX, y, 0.38), (FX + 0.01, y, 0.18), 0.04 * lr, leg=True); P('cap', (FX + 0.01, y, 0.18), (FX + 0.02, y, 0.04), 0.026 * lr, leg=True)
        if stage >= 3:                                                              # KNEEPADS: thick leathery callus on the front knee
            P('ell', (FX + 0.03, y, 0.18), (0.03, 0.036, 0.04), leg=True)
        if LEG > 1:
            P('ell', (FX + 0.012, y, 0.18), (0.032, 0.032, 0.034), leg=True)       # knobby knee
            P('ell', (FX - 0.005, y * 1.05, 0.33), (0.06, 0.045, 0.1), leg=True)    # muscled upper foreleg
        P('ell', (BX, y * 1.1, 0.42), (0.11, 0.055, 0.13))
        P('cap', (BX + 0.02, y, 0.34), (BX - 0.06, y, 0.18), 0.038 * lr, leg=True); P('cap', (BX - 0.06, y, 0.18), (BX - 0.04, y, 0.04), 0.025 * lr, leg=True)
        if LEG > 1:
            P('ell', (BX - 0.06, y, 0.18), (0.032, 0.032, 0.034), leg=True)        # hock
            P('ell', (BX + 0.0, y * 1.05, 0.31), (0.065, 0.045, 0.1), leg=True)     # long thigh / gaskin
    if couch:     # legs folded under the body: front knees on the sand (pads), cannons folded back; hind legs tucked beside
        for s_ in (-1, 1):
            y = Y * s_
            sh = (FX, y, 0.36 + bz); kn = (FX + 0.13, y, 0.035); ft = (FX - 0.12, y * 1.1, 0.03)
            parts.extend([('cap', sh, kn, 0.04), ('cap', kn, ft, 0.028), ('ell', kn, (0.035, 0.038, 0.035))])
            hp = (BX, y * 1.2, 0.40 + bz); st_ = (BX + 0.17, y * 1.9, 0.05); hk = (BX - 0.08, y * 1.9, 0.035)
            parts.extend([('cap', hp, st_, 0.05), ('cap', st_, hk, 0.03), ('ell', st_, (0.04, 0.04, 0.035))])
    t = min(1.0, stage / 9.0)
    pal = [_lerp_hex(cast.APAL[0], cast.CPAL[0], t), _lerp_hex(cast.APAL[1], cast.CPAL[1], t), _lerp_hex(cast.APAL[2], cast.CPAL[2], t),
           cast.APAL[3], '#5e4433', _lerp_hex(cast.APAL[5], cast.CPAL[5], t), '#6f4126']
    zpad = zmap(0.16) if not couch else -1.0
    kz = zmap(0.18) if not couch else 0.035; cz = 0.32 + bz
    def zone(x, y, z, nz):
        if z < 0.035 and stage < 1: return 3
        if couch and z < 0.07 and ((abs(x - (FX + 0.13)) < 0.045) or (abs(x - (BX + 0.17)) < 0.05)): return 4      # knee pads on the sand
        if stage >= 3 and ((abs(x - (FX + 0.045)) < 0.03 and abs(z - kz) < 0.045 and nz > -0.5) or (abs(x - 0.24) < 0.08 and z < cz - 0.005 and nz < -0.3)): return 4   # leather pads
        if x > HX + 0.12 and nz > -0.2 and stage < 9: return 3 if x > HX + 0.145 else 1
        if nz < -0.4 and -0.3 < x < 0.5 and z > zpad: return 1
        if x > HX - 0.02 and z < HZ - 0.03: return 1
        if stage >= 4 and nz > 0.3 and z > 0.52 + bz - 0.22 * (x / 0.4) ** 2 and -0.3 < x < 0.28: return 6      # dark shaggy wool mat
        if stage >= 7 and z > 0.62 + bz and -0.2 < x < 0.17: return 6               # darker wool on the hump top
        if nz > 0.8 and -0.35 < x < 0.3 and abs(y) < 0.03: return 2
        if x < -0.45 and z < 0.36 + bz: return 2
        if z < zpad: return 5
        return 0
    bones = [('hips', B_((-0.26, 0, 0.47)), B_((0.02, 0, 0.45)), None), ('chest', B_((0.02, 0, 0.45)), B_((0.30, 0, 0.46)), 'hips'),
             ('neck', B_((0.30, 0, 0.46)), B_((0.48, 0, 0.58)), 'chest'), ('head', B_((0.48, 0, 0.58)), B_((HX0 + 0.15, 0, HZ0 - 0.04)), 'neck'),
             ('jaw', B_((HX0, 0, HZ0 - 0.04)), B_((HX0 + 0.13, 0, HZ0 - 0.055)), 'head'),
             ('tail1', B_((-0.34, 0, 0.50)), B_((-0.47, 0, 0.42)), 'hips'), ('tail2', B_((-0.47, 0, 0.42)), B_((-0.53, 0, 0.26)), 'tail1')]
    Lg = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = Y * s; L = lambda p: B_(p, True)
        bones += [('fu' + sd, L((FX, y, 0.38)), L((FX + 0.01, y, 0.18)), 'chest'), ('fl' + sd, L((FX + 0.01, y, 0.18)), L((FX + 0.02, y, 0.035)), 'fu' + sd),
                  ('fp' + sd, L((FX + 0.02, y, 0.035)), L((FX + 0.06, y, 0.01)), 'fl' + sd),
                  ('hu' + sd, B_((BX, y, 0.44)), L((BX + 0.02, y, 0.34)), 'hips'), ('hl' + sd, L((BX + 0.02, y, 0.34)), L((BX - 0.06, y, 0.18)), 'hu' + sd),
                  ('hm' + sd, L((BX - 0.06, y, 0.18)), L((BX - 0.04, y, 0.035)), 'hl' + sd), ('hp' + sd, L((BX - 0.04, y, 0.035)), L((BX, y, 0.01)), 'hm' + sd)]
        Lg += [('F' + sd, 'fl' + sd, 2, L((FX + 0.02, y, 0.035)), L((0.0, y, 0.18))), ('H' + sd, 'hl' + sd, 2, L((BX - 0.06, y, 0.18)), L((0.0, y, 0.34)))]
    extra = []
    if stage >= 1 and not couch:    # SAND SHOE: two toes on a wide leather pad (camel_foot from the approved camel model)
        for s, sd in ((1, 'L'), (-1, 'R')):
            y = Y * s
            ff, fn = cast.camel_foot(name + '_ffoot', (FX + 0.03, y), 0.95, col, pad=cast.CPAL[4], skin=pal[5])
            hf, hn = cast.camel_foot(name + '_hfoot', (BX - 0.03, y), 0.9, col, pad=cast.CPAL[4], skin=pal[5])
            extra += [(ff, 'fp' + sd), (hf, 'hp' + sd)] + [(n, 'fp' + sd) for n in fn] + [(n, 'hp' + sd) for n in hn]
    elif not couch:
        HO = toon('protohoof', cast.APAL[3])
        for s, sd in ((1, 'L'), (-1, 'R')):
            y = Y * s
            for (fx, bone) in ((FX + 0.022, 'fp' + sd), (BX - 0.04, 'hp' + sd)):
                for k, (dx, dy) in enumerate(((0.028, -0.012), (0.03, 0.006), (0.024, 0.022), (0.016, -0.026))):
                    tt = prim('uv_sphere', name + '_toe', (fx + dx * 1.2, y + dy * 1.3, 0.011), (0.02, 0.0105, 0.012), HO, rot=(0, 0, dy * 9), segments=12, ring_count=8, col=col)
                    outline(tt, 0.0015); extra.append((tt, bone))
    NO = toon(name + '_nostril', '#2a1d16')
    for s in (-1, 1):   # nostrils: round and open until the SAND GUARD, then thin slits
        c = (HX + 0.14 + (0.02 if stage >= 9 else 0.0), s * 0.016, HZ - 0.03)
        if stage >= 6: n = prim('uv_sphere', name + '_nostril', c, (0.014, 0.004, 0.0045), NO, rot=(s * 0.5, 0.3, s * -0.5), segments=12, ring_count=8, col=col)
        else: n = prim('uv_sphere', name + '_nostril', c, (0.009, 0.007, 0.008), NO, segments=12, ring_count=8, col=col)
        extra.append((n, 'head'))
    eye = (HX + 0.03, 0.052, HZ + 0.02)
    if stage >= 6:      # SAND GUARD: two rows of long lashes
        for s in (-1, 1): extra.append((cast.lash_mesh(name + '_lash', (eye[0], s * eye[1], eye[2]), 0.026, s, col, length=1.1), 'head'))
    if stage >= 4:    # HEAT STORAGE wool: a raised, fluffy, inked fleece over the back (one bumpy blanket of overlapping puffs)
        import random as _r
        rw2 = _r.Random(5); wp = []
        for k in range(22):
            x = -0.28 + 0.56 * k / 21 + rw2.uniform(-0.01, 0.01)
            top = 0.565 - 0.25 * (x / 0.4) ** 2
            if stage >= 7: top = max(top, 0.58 + 0.16 * max(0.0, 1 - (x / 0.2) ** 2) ** 0.8)
            for yy in (-0.05, 0.0, 0.05):
                rr = rw2.uniform(0.034, 0.054); wp.append(('ell', (x, yy * 1.3 + rw2.uniform(-0.015, 0.015), top + bz + 0.16 + rw2.uniform(-0.012, 0.022) - 0.035 * abs(yy) / 0.05), (rr, rr * 1.1, rr * 0.95)))
        wo = blob_mesh(name + '_fleece', wp, 0.004, col)
        from common import toon as _t, outline as _o
        wo.data.materials.append(_t(name + '_fleece', '#6f4126')); _o(wo, 0.003)
        import look as _look
        _look.fur(wo.data.materials[0], along=60, across=60, dark=(0.75, 0.72, 0.78), light=(1.18, 1.12, 1.05))
        extra.append((wo, 'hips'))
    mouth = (HX + 0.13, 0, HZ - 0.055)
    meta = dict(family='camel', preset='hero%d' % stage, stride=0.3 * (1.0 + 0.9 * (LEG - 1)), lift=0.04 * LEG, tail='long', stage=stage)
    ao = make_rig(name, parts, zone, pal, bones, Lg,
                  dict(eye=eye, eye_r=0.026, brows=True, mouth=mouth, iris='#3a2418', pupil='round', look=0.1, lid_line='#2a1d16'),
                  extra, col=col, res=0.0045, meta=meta)
    cast._pupils(ao); _mouths(ao, name, col, HX, HZ, stage)
    ao.scale = ((scale or SCALE[min(stage, 9)]),) * 3
    ao['stage'] = stage
    cast.set_mood(ao, 'calm')
    return ao

def _mouths(ao, name, col, HX, HZ, stage):
    """mouth seam on each side of the snout for each mood (happy pushed up hard: it read subtle at phone size)"""
    body = bpy.data.objects[name + '_body']; bpy.context.view_layer.update()
    mz = HZ - (0.075 if stage >= 9 else 0.058)
    shapes = {'calm': 0.0, 'happy': 0.03, 'determined': -0.012, 'scared': 0.0}
    for mood, corner in shapes.items():
        for s in (-1, 1):
            P = []; T = []
            for j in range(7):
                u = j / 6; x = HX + 0.06 + 0.11 * u; z = mz + corner * (1 - u) ** 2
                P.append((x, s * 0.3, z)); T.append((x, 0, z))
            cast._sline(ao, body, name + '_mouth_' + mood, P, T, 'jaw', 0.004 if mood != 'determined' else 0.005, '#2a1410', col, tag='mood_' + mood)
    MO = toon('mouthin', '#6a1f22', emit=True)
    o = prim('uv_sphere', name + '_mouth_open', (HX + 0.15 + (0.04 if stage >= 9 else 0.0), 0, mz - 0.005), (0.012, 0.022, 0.01), MO, segments=16, ring_count=8, col=col)
    outline(o, 0.002); o['mood_scared'] = 1; bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = 'jaw'; o.matrix_world = mw

def stretch_neck(ao, amount, frame=None):
    """thorn beat: the neck grows (pose-bone length scale on 'neck'), head carried up with it"""
    pb = ao.pose.bones['neck']; pb.scale = (1.0, 1.0 + amount, 1.0)
    if frame is not None: pb.keyframe_insert('scale', frame=frame)
