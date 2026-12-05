# Termite film, gate 3: 12 key-frame stills on the approved look, one per story beat of the locked script/VO.
#   blender -b --factory-startup --python keyframes.py -- OUT_DIR [samples] [only=K01,K05] [res=1080x1920]
# Writes OUT_DIR/Kxx_*.png + OUT_DIR/overlays.json (caption word, red or white, labels and signs projected to the frame);
# post_keys.py then draws the bru3D captions (68% height, problem words red) and the labels on each still.
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out_keys'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
ONLY = None; RES = (1080, 1920)
for a in argv[2:]:
    if a.startswith('only='): ONLY = set(a.split('=')[1].split(','))
    if a.startswith('res='): RES = tuple(int(v) for v in a.split('=')[1].split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True)
import world as Wd
from world import *
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc, SUN = Wd.scene_setup(SAMPLES, RES)
VO = json.load(open(os.path.join(HERE, 'vo_words.json')))

# which sets each key needs (build only those: fast cloud checks with only=)
KEYS = [('K01_hook_queen_digs', 'surf', 1.76), ('K02_blind_starve', 'farm2', 6.6), ('K03_fungus_farm', 'farm', 17.3),
        ('K04_stale_air', 'farm', 22.45), ('K05_mud_brick', 'wall', 37.1), ('K06_aardvark_rips', 'outside', 41.4),
        ('K07_soldier_squad', 'wall', 51.8), ('K08_breathing_tower', 'cut', 78.1), ('K09_storm', 'storm', 82.3),
        ('K10_royal_chamber', 'royal', 112.9), ('K11_the_well', 'cut', 124.8), ('K12_claws_cant_break', 'royal', 138.6)]
if ONLY: KEYS = [k for k in KEYS if k[0][:3] in ONLY]
NEED = {k[1] for k in KEYS}
def need(*s): return any(x in NEED for x in s)
X = SETX
OV = {}           # overlays per key
OBJ = {}          # per-key extra objects (shown only on that key)

def only_for(key, objs):
    OBJ.setdefault(key, []).extend(objs)

def fam(rig): return [rig] + list(rig.children_recursive)

# ================================================================ build
if need('outside'):
    CO, MO = build_outside(name='outside')
    AV = cast.aardvark('aardvark', col=CO); look.pass2(bodies=('aardvark_body',))
if need('storm'):
    mound.CHUNK = (math.radians(-60), 1.6, 4.3, 0.55)
    CS, MS = build_outside(name='storm')
    mound.CHUNK = None
    for o in CS.all_objects: o.location.x += 0.0
if need('cut'): CC = build_cut()
if need('farm', 'farm2'): CF, FW = build_farm()
if need('royal'): CR, Q, RW = build_royal()
if need('surf'): CSu = build_surf()
if need('wall'): CW, BX, BHZ, BHR = build_wall()

# ================================================================ K01 hook: "If a termite queen digs a tiny hole in the dirt"
if need('surf'):
    Xs = X['surf']; NQ = queen_dig(CSu, Xs, 0.0)
    set_rest(NQ, (Xs, 0.0, 0.0), 0.0)
    pose(NQ, chest=8, head=28, jaw=10)
    for ln, dx in (('FL', 0.42), ('FR', 0.42)):
        foot(NQ, ln, (Xs + dx, 0.17 if ln == 'FL' else -0.17, 0.01))
    set_expression(NQ, 'determined', weight=1.0)
    OV['K01'] = dict(signs=[dict(kind='measure', text='1 cm', a=(Xs - 0.7, -0.55, 0.02), b=(Xs + 0.75, -0.55, 0.02))])

# ================================================================ K02/K03/K04 farm (termite units)
if need('farm', 'farm2'):
    Xf = X['farm']
    # K02: young blind workers around a pile of dry grass stems they can't digest (far side of the farm, no combs in view)
    rnd = random.Random(4); straws = []
    for k in range(9):
        x = Xf - 7.5 + rnd.uniform(-1.0, 1.0); y = rnd.uniform(-0.4, 1.2); a = rnd.uniform(0, math.pi); L = rnd.uniform(1.6, 2.6)
        p0 = Vector((x, y, 0.09 + 0.15 * (k % 3))); d = Vector((math.cos(a), math.sin(a), 0.02)) * L
        straws.append(straw('k2straw%d' % k, [p0, p0 + d * 0.5, p0 + d], CF, r=0.085, colhex=GC[k % 4]))
    K2W = []
    for k, (x, y, hd, m) in enumerate(((-8.3, -0.9, 40, 'scared'), (-6.9, -1.2, 120, 'scared'), (-7.6, -0.4, 80, 'sleepy'))):
        w = cast.termite('worker', 'k2w%d' % k, col=CF); set_rest(w, (Xf + x, y, 0.0), math.radians(hd)); set_expression(w, m); K2W.append(w)
    pose(K2W[0], head=12)
    # the starving icon: a stomach-growl is done in post (sign 'hunger'); one worker chews a stem and spits it (can't digest)
    only_for('K02', straws + sum((fam(w) for w in K2W), []))
    # K03: workers chewing grass into the comb, white fungus on top
    for k, w in enumerate(FW): set_expression(w, ['happy', 'determined', 'happy', 'calm'][k])
    pose(FW[0], head=18); pose(FW[1], head=10)
    k3s = straw('k3straw', [Vector((Xf - 1.2, -0.75, 0.12)), Vector((Xf - 0.8, -0.6, 0.14)), Vector((Xf - 0.35, -0.45, 0.2))], CF, r=0.07)
    chewed = lumps('k3chew', [((Xf - 0.9 + 0.12 * i, -0.2 + 0.05 * (i % 2), 0.35 + 0.05 * i), (0.09, 0.08, 0.07)) for i in range(5)], '#cdb48a', CF, ink=0.006)
    only_for('K03', [k3s, chewed])
    # K04: millions -> a packed crowd + stale air (green haze puffs + stink lines in post)
    K4W = []
    rnd = random.Random(9)
    for k in range(16):
        x = rnd.uniform(-3.6, 5.0); y = rnd.uniform(-3.2, -0.6)
        if k < 4: x, y = [(-2.4, -1.0), (2.9, -0.9), (4.4, -1.8), (-3.2, -2.4)][k]
        w = cast.termite('worker', 'k4w%d' % k, col=CF); set_rest(w, (Xf + x, y, 0.0), math.radians(rnd.uniform(0, 360)))
        set_expression(w, rnd.choice(['scared', 'sleepy'])); K4W.append(w)
    HZ = bpy.data.materials.new('haze'); HZ.use_nodes = True; N = HZ.node_tree.nodes; L = HZ.node_tree.links
    for n in list(N): N.remove(n)
    o_ = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.62, 0.78, 0.25, 1); em.inputs[1].default_value = 1.0
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.7
    L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0]); HZ.surface_render_method = 'BLENDED'
    puffs = []
    for k in range(14):
        c = (Xf + rnd.uniform(-5, 6), rnd.uniform(-2.5, 2.5), rnd.uniform(0.6, 3.6)); r = rnd.uniform(0.5, 1.1)
        p = common.prim('uv_sphere', 'puff%d' % k, c, (r, r * 0.8, r * 0.6), HZ, segments=24, ring_count=12, col=CF); common.disp(p, 0.25, 0.6); puffs.append(p)
    only_for('K04', puffs + sum((fam(w) for w in K4W), []))
    OV['K03'] = dict(label=dict(text='FUNGUS FARM', at=(Xf, 1.4, 2.6)))
    OV['K04'] = dict(signs=[dict(kind='counter', text='1,000,000+', at=(Xf + 0.5, 0, 4.2)), dict(kind='stink', at=(Xf - 1.0, -1.0, 2.0))])
    OV['K02'] = dict(signs=[dict(kind='cross', at=(Xf - 7.4, 0.4, 0.9))])

# ================================================================ K05/K07 wall (termite units)
if need('wall'):
    Xw = X['wall']
    # K05: a worker at the top edge, brick in its jaws, feelers touching the edge, pressing it on
    bw = cast.termite('worker', 'bw', col=CW); set_rest(bw, (Xw - 0.02, 0.06, 0.0), math.radians(90))
    pose(bw, chest=-30, head=8, hips=4); set_expression(bw, 'determined')
    for ln, d in (('FL', (0.07, 0.33, 0.2)), ('FR', (-0.07, 0.33, 0.16))):
        foot(bw, ln, (Xw - 0.02 + d[0], d[1], d[2]))
    jt = bone_tail(bw, 'jaw'); br = common.prim('uv_sphere', 'brick', tuple(jt), (0.075, 0.07, 0.06), common.toon('brickm', '#7c3a1c'), segments=16, ring_count=10, col=CW)
    common.outline(br, 0.006); attach(br, bw, 'jaw', jt + Vector((0.0, 0.02, 0.0)))
    others = []
    for k, (x, y, hd) in enumerate(((-0.95, 0.0, 30), (-1.6, -0.25, 60), (-2.3, 0.05, 20))):
        w = cast.termite('worker', 'bw%d' % k, col=CW); set_rest(w, (Xw + x, y, 0.0), math.radians(hd)); set_expression(w, 'determined'); others.append(w)
        b2 = common.prim('uv_sphere', 'brick%d' % k, (0, 0, 0), (0.07, 0.065, 0.055), bpy.data.materials['brickm'], segments=16, ring_count=10, col=CW)
        common.outline(b2, 0.006); attach(b2, w, 'jaw', bone_tail(w, 'jaw') + Vector((0, 0, 0.0)))
    only_for('K05', fam(bw) + sum((fam(w) for w in others), []))
    OV['K05'] = dict(label=dict(text='MUD BRICK', at=(Xw - 0.1, 0.5, 1.55)), signs=[dict(kind='tag', text='1 mm', at=tuple(jt + Vector((0, 0, 0.12))))])
    # K07: the tongue through the breach; soldiers charge it with giant jaws, two bang their heads (alarm)
    tg = tongue('tongue', [Vector((BX + 0.2, 3.4, BHZ + 0.1)), Vector((BX + 0.1, 2.0, BHZ)), Vector((BX - 0.6, 0.4, 0.6)), Vector((BX - 1.8, -0.6, 0.4)), Vector((BX - 2.9, -0.9, 0.36))], CW)
    stuck = []
    SOL = []
    for k, (x, y, hd, ch, hdp) in enumerate(((-1.6, -2.0, 70, -18, -10), (-0.2, -1.8, 115, -14, -12), (0.9, -1.2, 160, -10, -8),
                                              (-3.4, -2.4, 20, -6, 0), (-4.4, -1.4, 0, 0, 28), (1.6, -2.6, 140, 0, 0))):
        s = cast.termite('soldier', 'ks%d' % k, col=CW); set_rest(s, (BX + x, y, 0.0), math.radians(hd)); pose(s, chest=ch, head=hdp)
        set_expression(s, 'determined'); SOL.append(s)
    for k, (x, y, hd) in enumerate(((-5.4, 0.6, -20), (-6.2, -0.3, 10))):
        w = cast.termite('worker', 'kw7%d' % k, col=CW); set_rest(w, (BX + x, y, 0.0), math.radians(hd)); set_expression(w, 'scared'); stuck.append(w)
    only_for('K07', [tg] + sum((fam(s) for s in SOL + stuck), []))
    OV['K07'] = dict(label=dict(text='SOLDIER SQUAD', at=(BX - 0.8, -1.8, 2.4)), signs=[dict(kind='bang', at=tuple(bone_tail(SOL[4], 'head')))])

# ================================================================ K06 aardvark rips into the wall (metres)
if need('outside'):
    cols = mound._cols(5.5, 3); kk = 1.0
    th = math.radians(-35); r_at = lambda z: mound._rfull(th, z, 5.5, cols, kk, 3)
    px = (r_at(0.15) + 0.95) * math.cos(th); py = (r_at(0.15) + 0.95) * math.sin(th)
    set_rest(AV, (px, py, 0.0), th + math.pi)
    pose(AV, chest=-14, neck=-6, head=10, hips=-4)
    for ln, z in (('FL', 0.55), ('FR', 0.38)):
        rz = r_at(z) - 0.02; side = 0.13 if ln == 'FL' else -0.13
        n = Vector((math.cos(th), math.sin(th), 0)); t_ = Vector((-math.sin(th), math.cos(th), 0))
        foot(AV, ln, n * rz + t_ * side + Vector((0, 0, z)))
    set_expression(AV, 'determined')
    n = Vector((math.cos(th), math.sin(th), 0))
    gash = disc('gash', n * (r_at(0.5) + 0.01) + Vector((0, 0, 0.5)), 0.2, '#3a1a0e', CO, normal=tuple(n), rx=0.14)
    rnd = random.Random(6)
    chunks = [(tuple(n * (r_at(0.5) + rnd.uniform(0.2, 0.9)) + Vector((rnd.uniform(-0.4, 0.4) * -n.y, rnd.uniform(-0.4, 0.4) * n.x, rnd.uniform(0.3, 1.1)))),
               (rnd.uniform(0.03, 0.07),) * 3) for _ in range(16)]
    dbr = lumps('debris', chunks, '#b8552c', CO, ink=0.004)
    only_for('K06', [gash, dbr])
    OV['K06'] = dict(signs=[dict(kind='danger', at=tuple(n * (r_at(0.5) + 0.1) + Vector((0, 0, 0.9))))])

# ================================================================ K08 + K11 cutaway (metres)
if need('cut'):
    Xc = X['cut']
    def arrow(name, pts, colhex, r=0.06):
        P = [Vector(p) + Vector((Xc, 0, 0)) for p in pts]
        a = tube(name, P, r, r, colhex, CC, sides=12, steps=6, ink=0.012, emit=True)
        d = (P[-1] - P[-2]).normalized(); h = common.prim('cone', name + '_h', tuple(P[-1] + d * 0.12), (r * 2.4, r * 2.4, 0.16), common.toon(name + '_hm', colhex, emit=True), vertices=24, col=CC)
        h.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); common.outline(h, 0.012); return [a, h]
    A8 = []
    A8 += arrow('hot', [(0.05, -0.06, 1.2), (0.05, -0.06, 2.4), (0.06, -0.06, 3.6), (0.05, -0.06, 4.6)], '#ff8a3a', 0.08)
    for i, (z, sx) in enumerate(((1.7, 1), (2.3, -1), (2.9, 1), (3.5, -1))):
        A8 += arrow('cool%d' % i, [(sx * 0.62, -0.06, z - 0.45), (sx * 0.38, -0.06, z - 0.22), (sx * 0.1, -0.06, z - 0.05)], '#5ab4ff', 0.045)
    only_for('K08', A8)
    OV['K08'] = dict(label=dict(text='BREATHING TOWER', at=(Xc, 0, 5.6)), signs=[dict(kind='thermo', text='30°', at=(Xc + 0.85, 0, 0.6))])
    # K11: dry-season cracks on the ground, workers carrying water up the wells (blue drops along the tunnels)
    rnd = random.Random(12); cracks = []
    for k in range(10):
        x0 = rnd.uniform(-7, 7); pts = [Vector((Xc + x0, 0.3, 0.004))]
        for j in range(6): pts.append(pts[-1] + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(0.2, 0.7), 0)))
        cracks.append(tube('crack%d' % k, pts, 0.03, 0.01, '#5a3220', CC, sides=6, steps=3))
    drops = []
    for i, (x0, x1) in enumerate(((-0.4, -1.3), (0.35, 1.1), (0.0, 0.2))):
        for t in [0.15, 0.35, 0.55, 0.75, 0.92]:
            x = (x0 + (x1 - x0) * t + 0.18 * math.sin(t * 9 + i)); z = -0.6 - 3.5 * t
            drops.append(((Xc + x, -0.03, z), (0.05, 0.02, 0.065)))
    dr = lumps('drops', drops, '#59b2ff', CC, ink=0.006)
    only_for('K11', cracks + [dr])
    OV['K11'] = dict(label=dict(text='WELL', at=(Xc - 1.4, 0, -1.0)), signs=[dict(kind='measure', text='tens of meters', a=(Xc + 1.9, -0.05, -0.1), b=(Xc + 1.9, -0.05, -4.1), vertical=True)])

# ================================================================ K09 storm (metres)
if need('storm'):
    RN = common.toon('rain', '#cfe3f2', emit=True); rnd = random.Random(3); rain = []
    bm = __import__('bmesh').new()
    for k in range(900):
        x, y, z = rnd.uniform(-7, 7), rnd.uniform(-9, 8), rnd.uniform(0.0, 9.0)
        g = __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.008, radius2=0.008, depth=0.55)
        __import__('bmesh').ops.transform(bm, verts=g['verts'], matrix=__import__('mathutils').Matrix.Translation((x, y, z)) @ __import__('mathutils').Matrix.Rotation(0.18, 4, 'Y'))
    me = bpy.data.meshes.new('rain'); bm.to_mesh(me); bm.free(); ro = bpy.data.objects.new('rain', me); CS.objects.link(ro); me.materials.append(RN)
    th = math.radians(-60); cols = mound._cols(5.5, 3)
    rnd = random.Random(8); mud = []
    for k in range(60):
        z = rnd.uniform(0.0, 1.6); rr = mound._rfull(th + rnd.uniform(-0.5, 0.5), max(z, 0.05), 5.5, cols, 1.0, 3) + 0.05
        a = th + rnd.uniform(-0.55, 0.55); mud.append(((rr * math.cos(a), rr * math.sin(a), z * 0.7), (rnd.uniform(0.08, 0.2), rnd.uniform(0.08, 0.2), 0.05)))
    for k in range(30):
        d = rnd.uniform(2.0, 3.6); a = th + rnd.uniform(-0.6, 0.6); mud.append(((d * math.cos(a), d * math.sin(a), 0.01), (rnd.uniform(0.2, 0.45), rnd.uniform(0.15, 0.3), 0.03)))
    ml = lumps('mudslide', mud, '#7a3a1e', CS, ink=0.006)
    OV['K09'] = dict(signs=[dict(kind='danger', at=(2.2 * math.cos(th), 2.2 * math.sin(th), 3.4))])

# ================================================================ K10 / K12 royal (termite units)
if need('royal'):
    Xr = X['royal']
    set_expression(Q, 'happy', weight=1.0)
    for k, w in enumerate(RW): set_expression(w, ['happy', 'determined', 'calm', 'determined', 'happy', 'calm'][k])
    pose(RW[0], head=-10, chest=-6)
    food = lumps('qfood', [((Xr + 2.55, -0.15, 0.32), (0.07, 0.06, 0.06))], '#d9c79a', CR, ink=0.005)
    only_for('K10', [food])
    OV['K10'] = dict(label=dict(text='ROYAL CHAMBER', at=(Xr, 0.6, 4.6)), signs=[dict(kind='measure', text='14 cm', a=(Xr - 2.5, 0.5, 0.05), b=(Xr + 2.2, 0.5, 0.05))])
    # K12: aardvark claws punch through the BACK of the vault but the thick clay holds (cracks, crumbs, soldiers in front)
    CL = common.toon('bigclaw', '#ddd0b6'); claws = []
    for k in range(4):
        base = Vector((Xr - 1.5 + k * 0.85, 3.3 + 0.15 * math.sin(k * 1.7), 3.05))
        dirv = Vector((0.08 * (k - 1.5), -0.55, -1.0)).normalized()
        c = common.prim('cone', 'bigclaw%d' % k, tuple(base + dirv * 0.6), (0.36, 0.36, 1.25), CL, vertices=24, col=CR)
        c.rotation_euler = (-dirv).to_track_quat('Z', 'Y').to_euler()
        common.outline(c, 0.03); claws.append(c)
    rnd = random.Random(5); cr_ = []
    for k in range(7):
        p0 = Vector((Xr - 1.7 + rnd.uniform(0, 3.2), 3.6 + rnd.uniform(-0.4, 0.4), 3.05)); pts = [p0]
        for j in range(4): pts.append(pts[-1] + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.4), -0.02)))
        cr_.append(tube('vcrack%d' % k, pts, 0.05, 0.02, '#4a1c0c', CR, sides=6, steps=3))
    crumbs = lumps('vcrumbs', [((Xr + rnd.uniform(-2, 2), rnd.uniform(2.5, 4.3), rnd.uniform(0.05, 1.2)), (rnd.uniform(0.08, 0.16),) * 3) for _ in range(24)], '#a24a26', CR, ink=0.01)
    S12 = []
    for k, (x, y, hd) in enumerate(((-2.8, -1.0, 60), (-3.8, 0.4, 20), (4.1, -0.6, 140))):
        s = cast.termite('soldier', 'k12s%d' % k, col=CR); set_rest(s, (Xr + x, y, 0.0), math.radians(hd)); set_expression(s, 'determined'); pose(s, chest=-10); S12.append(s)
    only_for('K12', claws + cr_ + [crumbs] + sum((fam(s) for s in S12), []))
    OV['K12'] = dict(signs=[dict(kind='tick', at=(Xr - 0.4, 3.0, 4.3))])

look.pass2(bodies=tuple(o.name for o in bpy.data.objects if o.name.endswith('_body')))

# ================================================================ cameras (9:16), one per key
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 900; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
CAPY = 0.42          # subject centre sits at 42% of the height: always above the caption band at 68% (lessons: subject above 0.70)
def frame(subj, S, az, el, lens):
    """camera that puts subj at mid-width, CAPY height, with S (units) filling ~half the frame width (explaining shots)"""
    subj = Vector(subj); d = S * lens / 10.1
    loc = subj + Vector((math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el)))) * d
    drop = d * (0.5 - CAPY) * 36.0 / lens
    return (tuple(loc), tuple(subj - Vector((0, 0, drop / max(0.3, math.cos(math.radians(el)))))), lens)
CAM = {}
if need('surf'): CAM['K01'] = frame((X['surf'] + 0.35, 0.0, 0.12), 1.2, -48, 20, 35)
if need('farm2'): CAM['K02'] = frame((X['farm'] - 7.5, -0.3, 0.3), 2.3, -82, 24, 28)
if need('farm'):
    CAM['K03'] = frame((X['farm'] - 0.6, -0.5, 0.7), 3.0, -68, 24, 26)
    CAM['K04'] = frame((X['farm'] + 0.7, -1.6, 0.8), 6.0, -92, 32, 22)
if need('wall'):
    CAM['K05'] = frame((X['wall'] - 0.02, 0.24, 0.22), 0.75, -32, 16, 35)
    CAM['K07'] = frame((BX - 1.4, -1.3, 0.45), 2.7, -72, 20, 28)
if need('outside'):
    n = Vector((math.cos(math.radians(-35)), math.sin(math.radians(-35)), 0))
    CAM['K06'] = frame(tuple(AV.location + Vector((0, 0, 0.6)) - n * 0.25), 1.5, -100, 14, 32)
if need('cut'):
    CAM['K08'] = ((X['cut'] + 0.0, -9.6, 2.4), (X['cut'], 0, 2.3), 34)
    CAM['K11'] = ((X['cut'] + 0.1, -8.6, -1.9), (X['cut'] + 0.1, 0, -1.9), 30)
if need('storm'): CAM['K09'] = ((5.6, -7.8, 2.6), (0.0, 0.0, 2.6), 28)
if need('royal'):
    CAM['K10'] = frame((X['royal'] + 0.2, 1.2, 0.8), 4.3, -78, 26, 28)
    CAM['K12'] = frame((X['royal'] - 0.2, 2.0, 1.7), 4.2, -76, 14, 28)

def clear_sightlines(cams, r=0.35, upto=0.85):
    """nothing blocks the action (aadi 2026-12-03): delete grass blades between each camera and its subject"""
    import bmesh
    segs = [(Vector((l[0], l[1])), Vector((l[0], l[1])).lerp(Vector((t[0], t[1])), upto)) for (l, t, _ln) in cams]
    for o in [o for o in bpy.data.objects if o.name.startswith(('drygrass', 'outside', 'storm')) and o.type == 'MESH' and 'drygrass' in o.data.name]:
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; kill = []
        for fa in bm.faces:
            c = mw @ fa.calc_center_median(); p = Vector((c.x, c.y))
            for a_, b_ in segs:
                dd = b_ - a_; u = max(0.0, min(1.0, (p - a_).dot(dd) / max(dd.length_squared, 1e-9)))
                if (a_ + dd * u - p).length < r: kill.append(fa); break
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
clear_sightlines([CAM[k] for k in ('K06', 'K09') if k in CAM])

def setcam(key):
    loc, tgt, lens = CAM[key]; loc, tgt = Vector(loc), Vector(tgt)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    bpy.context.view_layer.update()

def proj(p):
    v = world_to_camera_view(sc, cam, Vector(p)); return [round(v.x, 4), round(1 - v.y, 4)]

def word_at(t):
    for w in VO:
        if w['start'] <= t < w['end'] + 0.25: return w['word'].strip('.,…').strip()
    return ''

SETOF = {'surf': 'surf', 'farm': 'farm', 'farm2': 'farm', 'wall': 'wall', 'outside': 'outside', 'cut': 'cut', 'storm': 'storm', 'royal': 'royal'}
ALLX = set(o for objs in OBJ.values() for o in objs)
CAPW = dict(K01='hole', K02='starve', K03='farm', K04='stale', K05='brick', K06='rips', K07='squad', K08='tower', K09='storm', K10='chamber', K11='well', K12="can't")
RED = set('blind starve stale rips claws tongue bakes cold rains storm washes dry cracks deep digs no'.split())
from lib3 import key_outlines
for key, setn, t in KEYS:
    k3 = key[:3]; grp = SETOF[setn]
    for nm, C in Wd.GROUPS.items():
        for o in C.all_objects: o.hide_render = (nm != grp)
    for o in ALLX | Wd.HIDE: o.hide_render = True
    for o in OBJ.get(k3, []): o.hide_render = o in Wd.HIDE
    sky.set_state({'storm': 'storm', 'outside': 'savanna', 'surf': 'savanna', 'cut': 'savanna'}.get(grp, 'tunnel'))
    SUN.data.energy = 1.6 if grp == 'storm' else 3.6
    setcam(k3); sc.frame_set(1); key_outlines([1], px=2.6 * RES[0] / 900)
    ov = OV.get(k3, {}); ov = json.loads(json.dumps(ov, default=list))
    if 'label' in ov: ov['label']['xy'] = proj(ov['label']['at'])
    for s in ov.get('signs', []):
        for kk in ('at', 'a', 'b'):
            if kk in s: s[kk + '_xy'] = proj(s[kk])
    w = CAPW[k3]; ov['caption'] = w; ov['red'] = w in RED; ov['t'] = t
    OV[k3] = ov
    sc.render.filepath = os.path.join(OUT, key + '.png'); bpy.ops.render.render(write_still=True); print('KEY', key, flush=True)
json.dump({k: v for k, v in OV.items() if 'caption' in v}, open(os.path.join(OUT, 'overlays_%s.json' % ('all' if not ONLY else '_'.join(sorted(ONLY)))), 'w'), indent=1)
print('KEYS DONE', flush=True)
