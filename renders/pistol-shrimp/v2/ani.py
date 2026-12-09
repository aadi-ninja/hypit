"""Pistol shrimp ANIMATIC (Lockopia look, ONE continuous camera per set, planned dips only where the set changes).
Shared helpers for the segment scripts seg_a.py ... seg_e.py. Frames are numbered for the WHOLE film: F(t) = 1 + round(t*30).
   blender -b --factory-startup --python seg_X.py -- OUT [res=360] [samples=2] [frames=a-b] [step=n] [list=..] [blend=..]
Each rendered frame f_XXXX.png gets f_XXXX.json with its 2D label anchors (post_ani.py draws labels + captions + grades)."""
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector as V, Matrix
FPS = 30
def F(t): return int(round(1 + t * FPS))
def rad(*a): return tuple(math.radians(x) for x in a)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

A = {}
def init(scene, t0, t1):
    argv = sys.argv[sys.argv.index('--') + 1:]; A['OUT'] = argv[0]; os.makedirs(A['OUT'], exist_ok=True)
    A['OPT'] = dict(a.split('=') for a in argv[1:] if '=' in a)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import kbase as K
    K.setup(scene, int(A['OPT'].get('res', 360)), int(A['OPT'].get('samples', 2)))
    sc = bpy.context.scene; sc.render.fps = FPS
    A.update(K=K, sc=sc, t0=t0, t1=t1, f0=F(t0), f1=F(t1) - 1, labels=[], beats=[])
    sc.frame_start = A['f0']; sc.frame_end = A['f1']
    return K

# ------------------------------------------------------------------ keys
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=f)

def key_vis(objs, f, vis):
    for o in objs:
        o.hide_render = not vis; o.keyframe_insert('hide_render', frame=f)

_prev_rot = {}
def snap_root(o, f):
    """keyframe the current world transform of a root (location / rotation / scale), euler kept continuous"""
    r = o.rotation_euler.copy()
    if o.name in _prev_rot: r.make_compatible(_prev_rot[o.name]); o.rotation_euler = r
    _prev_rot[o.name] = r.copy()
    for p in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(p, frame=f)

def snap_shrimp(f):
    K = A['K']; sa = K.sa; snap_root(K.sr, f)
    for n in ('dactyl', 'dactylL', 'bigarm', 'bigarmL', 'smallarm', 'tail', 'dactyl2'):
        if n in sa: sa[n].keyframe_insert('rotation_euler', frame=f)
    sa['bigarmL'].keyframe_insert('scale', frame=f); sa['smallarm'].keyframe_insert('scale', frame=f)
    for a in sa['ant']: a.keyframe_insert('rotation_euler', frame=f)
    for l in sa['legs']: l.keyframe_insert('rotation_euler', frame=f)
    for arm in ('bigarm', 'bigarmL', 'smallarm'):
        for o in sa[arm].children_recursive: o.hide_viewport = False; o.keyframe_insert('hide_render', frame=f)   # viewport-hidden objects skip animation evaluation

def snap_goby(f):
    K = A['K']; snap_root(K.gr, f)
    for m in K.ga['bend']: m.keyframe_insert('angle', frame=f)

def bake(fn, t0, t1, every=2, who=('shrimp',)):
    """call fn(t) to pose the cast, then snapshot every `every` frames from t0 to t1 (inclusive)"""
    f = F(t0)
    while True:
        t = (f - 1) / FPS; fn(t); bpy.context.view_layer.update()
        if 'shrimp' in who: snap_shrimp(f)
        if 'goby' in who: snap_goby(f)
        if f >= F(t1): break
        f = min(f + every, F(t1))

def walk_pose(t, rate=2.2, feel=0.4, cock=0.0):
    A['K'].OC.shrimp_pose(A['K'].sa, cock=cock, step=t * rate, feel=feel)

def smooth_keys():
    for o in bpy.data.objects:
        ads = [o.animation_data]
        if o.data is not None and hasattr(o.data, 'animation_data') and o.data.animation_data: ads.append(o.data.animation_data)
        if o.data is not None and getattr(o.data, 'shape_keys', None) and o.data.shape_keys.animation_data: ads.append(o.data.shape_keys.animation_data)
        for ad in ads:
            if ad and ad.action:
                for fc in ad.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'CONSTANT' if fc.data_path in ('hide_render', 'hide_viewport') else 'BEZIER'
                        kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

# ------------------------------------------------------------------ sand grains that fly OUT of the door (arcs), animated
def spray(t0, t1, origin, n=24, seed=5, up=0.05, side=0.06, dir_x=None, period=0.9, size=(0.0012, 0.0024)):
    """grains leave `origin` in arcs (up and to the sides) and vanish where they land; staggered loop between t0 and t1"""
    K = A['K']; rnd = random.Random(seed); m = K._mat_sand(); o0 = V(origin); out = []
    for i in range(n):
        g = K._grain(o0, rnd.uniform(*size), m); out.append(g)
        sx = (dir_x if dir_x is not None else rnd.choice((-1, 1))) * rnd.uniform(0.3, 1.0) * side
        sy = rnd.uniform(-0.3, 0.3) * side * (0 if dir_x is not None else 1); h = rnd.uniform(0.5, 1.0) * up
        ph = rnd.uniform(0, period); key_vis([g], A['f0'], False)
        t = t0 + ph; first = True
        while t < t1:
            f = F(t); key_vis([g], f, True); per = period * rnd.uniform(0.8, 1.1)
            for k in range(0, 7):
                u = k / 6; tt = t + u * per
                if F(tt) > F(t1): break
                g.location = o0 + V((sx * u, sy * u, h * 4 * u * (1 - u) - 0.004 * u)); g.keyframe_insert('location', frame=F(tt))
            key_vis([g], F(t + per) - 1 if F(t + per) - 1 > f else f + 1, False)
            g.location = o0; g.keyframe_insert('location', frame=F(t + per))
            t += per + rnd.uniform(0.0, 0.3)
        g['spray'] = True
    for g in out:
        for fc in g.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if fc.data_path == 'hide_render' else 'LINEAR'
    return out

# ------------------------------------------------------------------ labels (3D anchored, drawn by post)
def label(t0, t1, text, fn):
    A['labels'].append((t0, t1, text, fn))

# ------------------------------------------------------------------ camera: beats framed with fit(), eased glides between them
def beat(t, name, fn, static=None, glide=0.4, hold=False):
    """fn(f) -> (points, az, el, lens, cy) or dict(loc=, target=, lens=) for a direct camera"""
    A['beats'].append(dict(t=t, name=name, fn=fn, static=static, glide=glide, hold=hold))

def camera():
    K = A['K']; sc = A['sc']; cam = K.cam; cam.animation_data_clear()
    B = A['beats']; starts = [max(A['f0'], F(b['t']) - 6) for b in B] + [A['f1'] + 1]; starts[0] = A['f0']
    prev_az = None; prev_rot = None; meta = []
    def put(f, loc_rot_lens):
        nonlocal prev_rot
        if prev_rot is not None: cam.rotation_euler.make_compatible(prev_rot)
        prev_rot = cam.rotation_euler.copy()
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
    for i, b in enumerate(B):
        a, e = starts[i], starts[i + 1] - 1; mid = (a + e) // 2; GL = int(b['glide'] * FPS)
        def ev(f):
            sc.frame_set(f); bpy.context.view_layer.update(); return b['fn'](f)
        r = ev(mid)
        ka = a + (GL if i > 0 else 0); kb = e - (int(B[i + 1]['glide'] * FPS) if i < len(B) - 1 else 0)
        if kb <= ka: ka = kb = (a + e) // 2
        if isinstance(r, dict):
            for f in ((ka, kb) if kb > ka else (ka,)):
                rr = ev(f); K.aim(rr['target'], 0, 0, 1, rr.get('lens', 35))
                cam.location = V(rr['loc']); cam.rotation_euler = (V(rr['target']) - cam.location).to_track_quat('-Z', 'Y').to_euler()
                cam.data.lens = rr.get('lens', 35); put(f, None)
            prev_az = None
        else:
            pts, az, el, lens, cy = r
            if prev_az is not None:
                az += 360 * round((prev_az - az) / 360); az = prev_az + max(-75, min(75, az - prev_az))
            if b['hold']:
                sc.frame_set(mid); c, d = K.fit(pts, az, el, lens=lens, cy=cy); ends = [(c, d), (c, d)]
            elif b['static']:
                for f in (a, (a + mid) // 2, (mid + e) // 2, e): pts = pts + ev(f)[0]
                sc.frame_set(mid); c, d, az = K.fit_clear(pts, az, el, lens=lens, cy=cy, mx=b['static'], my=0.55)
                ends = [(c, d * 1.04), (c, d)]
            else:
                sc.frame_set(mid); c, d, az = K.fit_clear(pts, az, el, lens=lens, cy=cy)
                ends = []
                for f in (ka, kb):
                    p2 = ev(f)[0]; c2, d2 = K.fit(p2, az, el, lens=lens, cy=cy); ends.append((c2, max(d, d2)))
                ends = [(ends[0][0], ends[0][1] * 1.06), (ends[1][0], ends[1][1] * 0.97)]
            prev_az = az
            for f, (cc, dd), daz in ((ka, ends[0], 0 if b['hold'] else -1.5), (kb, ends[1], 0 if b['hold'] else 1.5)):
                K.aim(cc, az + daz, el, dd, lens); put(f, None)
                if kb == ka: break
        meta.append(dict(name=b['name'], f0=a, f1=e, t=b['t']))
    for fc in list(cam.animation_data.action.fcurves) + list(cam.data.animation_data.action.fcurves):
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    return meta

# ------------------------------------------------------------------ render
def finish(name):
    K = A['K']; sc = A['sc']; OPT = A['OPT']
    smooth_keys()
    meta = camera()
    json.dump(dict(seg=name, f0=A['f0'], f1=A['f1'], beats=meta), open(os.path.join(A['OUT'], 'seg_%s.json' % name), 'w'), indent=1)
    K.finish_scene()
    if OPT.get('blend'): bpy.ops.wm.save_as_mainfile(filepath=OPT['blend'])
    fr = OPT.get('frames'); step = int(OPT.get('step', 1)); lst = OPT['list'].split(',') if 'list' in OPT else None
    a, b = (map(int, fr.split('-')) if fr else (A['f0'], A['f1']))
    a = max(a, A['f0']); b = min(b, A['f1'])
    for f in ([int(x) for x in lst] if lst else range(a, b + 1, step)):
        p = os.path.join(A['OUT'], 'f_%04d.png' % f)
        if os.path.exists(p) and 'force' not in OPT: continue
        sc.frame_set(f); bpy.context.view_layer.update(); t = (f - 1) / FPS
        labs = []
        for t0, t1, text, fn in A['labels']:
            if t0 <= t < t1: labs.append((text, K.to2d(fn()), round(t - t0, 3), round(t1 - t, 3)))
        sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        json.dump(dict(f=f, t=round(t, 3), seg=name, labels=labs), open(p[:-4] + '.json', 'w'))
        print('FRAME', f, flush=True)

# ------------------------------------------------------------------ loose sand plug in the door shaft (checker ANI v1: no solid cylinder)
def loose_plug(fill, clear, from_below=True, n=70, seed=8):
    """grains matching the cut-face sand fill the door shaft during fill=(t0, t1) and are shoved up and out of the door during
    clear=(t0, t1), bottom grains first (she digs from inside). Cave-in (from_below=False): grains fall in from above the door."""
    K = A['K']; TY = K.TY; M = K.reef.mound(0, 0); rnd = random.Random(seed)
    mats = [K.toon('plugsand_a', '#a8824f', emit=True), K.toon('plugsand_b', '#b89161', emit=True), K.toon('plugsand_c', '#8a6a40', emit=True)]
    zb, zt = M - 0.02, M + 0.003
    tg = []
    for i in range(n):
        u = (i + 0.5) / n
        tg.append(V((rnd.uniform(-0.0105, 0.0105), rnd.uniform(0.003, 0.022), zb + (zt - zb) * u)))
    out = []
    order_fill = list(range(n)) if not from_below else list(range(n))[::-1]     # cave-in piles up from the bottom; sealing packs the top first
    for k, i in enumerate(order_fill):
        g = K._grain(tg[i], rnd.uniform(0.0022, 0.0034), mats[i % 3]); out.append(g)
        ta = fill[0] + (fill[1] - fill[0] - 0.4) * k / n; tb = ta + 0.4
        src = V((rnd.uniform(-0.006, 0.006), TY, zb - 0.012)) if from_below else V((tg[i].x + rnd.uniform(-0.02, 0.02), tg[i].y, zt + 0.035))
        key_vis([g], A['f0'], False); key_vis([g], F(ta), True)
        g.location = src; g.keyframe_insert('location', frame=F(ta)); g.location = tg[i]; g.keyframe_insert('location', frame=F(tb))
        g['i'] = i
    for k, g in enumerate(sorted(out, key=lambda g: tg[g['i']].z)):          # bottom first on the way out
        i = g['i']; ta = clear[0] + (clear[1] - clear[0] - 0.5) * k / n; side = rnd.choice((-1, 1))
        g.location = tg[i]; g.keyframe_insert('location', frame=F(ta))
        g.location = V((tg[i].x * 0.3, tg[i].y, zt + 0.02)); g.keyframe_insert('location', frame=F(ta + 0.25))
        g.location = V((side * rnd.uniform(0.03, 0.06), tg[i].y, zt + rnd.uniform(0.01, 0.03))); g.keyframe_insert('location', frame=F(ta + 0.5))
        key_vis([g], F(ta + 0.5), False)
    return out
