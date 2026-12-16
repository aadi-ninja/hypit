# Rabbit vs fox look board v6: beaver-film style meadow + burrow cutaway sets, approved look_v5 cast, frames L1-L6 + C1.
#   blender -b --factory-startup --python board.py -- OUT_DIR
#   env: SHOTS=L1,L2,...  SAMPLES (64)  RESX/RESY (1080x1920)  SETONLY=1 (no characters, fast set check)
# Layout (metres): x along the set, y depth (camera at -y), z up. The cut front face is at y = FY.
#   nest chamber: wide flat dome at x 0, floor ~ -0.82; hidden door (plugged tunnel) at x -1.0;
#   warren under a bramble bush at x +5.5 (surface only); far meadow, low-poly trees, hills, puffy clouds.
import bpy, sys, os, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (HERE, LIB):
    if p not in sys.path: sys.path.insert(0, p)
from mathutils import Vector, Matrix
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, prairie, ground as GR, trees, rocks_plants, sky
import chars6 as C, models, toon2
T0 = time.time()
sc = bpy.context.scene
SET = bpy.data.collections.new('set'); sc.collection.children.link(SET)
CH = bpy.data.collections.new('chars'); sc.collection.children.link(CH)
rnd = random.Random(11)

FY = -0.6
GRASS = '#8fcf5a'
NEST_C = (0.0, -0.6); NEST_S = (0.72, 0.42, 0.25)           # wide flat dome: 1.44 m wide, 0.5 m tall
NEST_FLOOR = NEST_C[1] - NEST_S[2] * 0.82
YC = FY + 0.25                                             # where the animals sit, behind the cut face
TY = FY + 0.55 * 0.085                                     # tunnel centre line (cuts the face)
DOOR_X = -1.05
TUNNEL = [(DOOR_X - 0.05, 0.12), (DOOR_X + 0.12, -0.12), (-0.72, -0.4), (-0.5, -0.62), (-0.3, -0.7)]
R_T = 0.085
WARREN = (5.6, 1.4)

# ---------------- sets ----------------
GR.STRATA[:] = [(-8.0, '#4e3220'), (-2.6, '#5b3a25'), (-2.1, '#6a4429'), (-1.6, '#5b3a25'), (-1.3, '#76502f'),
                (-1.0, '#62402a'), (-0.72, '#7d5433'), (-0.45, '#684429'), (-0.2, '#80583a'), (-0.08, '#5e3d27')]
GR.BUR = '#3d2617'
cut = [prairie.build('tube', path=TUNNEL, radius=R_T, face_y=FY, yc=TY, seed=3),
       prairie.build('room', centre=NEST_C, size=NEST_S, face_y=FY, yc=FY + 0.3, seed=8)]
soil = GR.build('cutaway', x0=-3.2, x1=2.6, y0=FY, y1=2.2, top=0.0, bottom=-3.0, color=GRASS, cutters=cut)
for c in cut: bpy.data.objects.remove(c)
soil.visible_shadow = False
soil.data.materials.append(common.toon('meadow_top', GRASS, emit=True))
for pg in soil.data.polygons:
    if pg.normal.z > 0.9 and pg.center.z > -0.01: pg.material_index = len(soil.data.materials) - 1
for o in list(bpy.data.objects):
    if o.name.startswith('soil_cutaway'): o.users_collection[0].objects.unlink(o); SET.objects.link(o)
MEADOW = common.toon('meadow', GRASS, emit=True)
for (x0, x1, y0, y1) in ((-60, -3.2, -20, 60), (2.6, 60, -20, 60), (-3.2, 2.6, 2.2, 60), (-3.2, 2.6, -20, FY)):
    z1 = 0.0 if not (x0 == -3.2 and y1 == FY) else -3.05
    common.box('meadow', x0, x1, y0, y1, -0.1 if z1 == 0 else -3.2, z1, [MEADOW], SET)
# nest lining: straw bed + fur puffs (pale grey-cream) on a flat floor
for i, (dx, r) in enumerate(((0.0, 0.62), (-0.25, 0.4), (0.3, 0.4))):
    prairie.build('straw_bed', loc=(NEST_C[0] + dx, YC + 0.06, NEST_FLOOR), radius=r, color=['#e3c46a', '#d6b25a', '#ecd37e'][i], seed=4 + i)
# soft fur lining (v6b): a flat unshaded cream bed + wispy strand tufts (cream / pale grey), no outline, so it never reads as pebbles
FURB = [common.toon('fur_bed', '#efe5d6', emit=True), common.toon('fur_bed2', '#e2d8ca', emit=True)]
FURS = [common.toon('fur_s1', '#f4ece0'), common.toon('fur_s2', '#d9d0c4'), common.toon('fur_s3', '#c9c0b4')]
for i in range(30):
    a = rnd.uniform(-1, 1); x = NEST_C[0] + a * NEST_S[0] * 0.7; r = rnd.uniform(0.05, 0.09)
    z = NEST_FLOOR + 0.012 + 0.03 * (1 - a * a)
    o = common.prim('ico_sphere', 'fur_bed', (x, YC + rnd.uniform(-0.12, 0.22), z), (r * 1.7, r * 1.3, r * 0.28), FURB[i % 2], subdivisions=3, col=SET)
    common.disp(o, 0.25 * r, 0.25 * r)
for i in range(90):
    a = rnd.uniform(-1, 1); c = Vector((NEST_C[0] + a * NEST_S[0] * 0.72, YC + rnd.uniform(-0.14, 0.24), NEST_FLOOR + 0.03 + 0.035 * (1 - a * a)))
    m = FURS[i % 3]
    for k in range(7):                           # a tuft: thin tapering strands fanning out and up
        az = rnd.uniform(0, 6.283); el = rnd.uniform(0.15, 0.9); L = rnd.uniform(0.03, 0.06)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        st = common.prim('cone', 'fur_strand', tuple(c + d * L / 2), (0.006, 0.006, L / 2), m, vertices=5, col=SET)
        st.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
# hidden door: loose-soil plug filling the top of the tunnel, a scuffed soil patch with grass thrown on top
PLUG = common.toon('plug', '#b0845a')
for k in range(9):                                      # loose soil kicked in and pressed down: fills the tunnel from the surface to the first bend
    t = k / 8; x = DOOR_X - 0.02 + t * 0.32; z = -0.085 - t * 0.31
    o = common.prim('uv_sphere', 'plug', (x, FY + 0.068, z), (R_T * 1.2, 0.07, R_T * 1.15), PLUG, segments=16, ring_count=10, col=SET)
patch = common.prim('uv_sphere', 'door_patch', (DOOR_X, FY + 0.17, 0.0), (0.2, 0.17, 0.012), common.toon('patch', '#7d5636'), segments=24, ring_count=8, col=SET)
common.disp(patch, 0.01, 0.06)
HAY = common.toon('hay', '#b9cf5a')
for i in range(26):
    a = rnd.uniform(0, 6.283); d = rnd.uniform(0, 0.18); L = rnd.uniform(0.06, 0.13)
    o = common.prim('cube', 'thrown_grass', (DOOR_X + d * math.cos(a), FY + 0.17 + d * math.sin(a) * 0.8, 0.012), (L, 0.004, 0.003), HAY, rot=(0, 0, rnd.uniform(0, 3.14)), col=SET)
for i in range(6):
    rocks_plants.build('tuft', loc=(DOOR_X + rnd.uniform(-0.2, 0.2), FY + 0.2 + rnd.uniform(-0.1, 0.12), 0.0), size=1.4, color='#5aa83f', seed=i, col=SET)
# roots + stones in the cut face (kept away from the chamber and tunnel)
def near(x, z):
    if math.hypot((x - NEST_C[0]) / (NEST_S[0] + 0.12), (z - NEST_C[1]) / (NEST_S[2] + 0.12)) < 1: return True
    return any(math.hypot(x - tx, z - tz) < R_T + 0.12 for tx, tz in TUNNEL) or z > -0.06
for i in range(40):
    x, z = rnd.uniform(-3.0, 2.4), -rnd.uniform(0.1, 2.6)
    if near(x, z): continue
    r = rnd.uniform(0.025, 0.07)
    st = common.prim('uv_sphere', 'stone', (x, FY + r * 0.3, z), (r, r * 0.8, r * 0.65), common.toon('stone%d' % (i % 3), ['#9a8f84', '#7f766c', '#b08a62'][i % 3]), segments=12, ring_count=8, col=SET)
    common.outline(st, 0.004)
ROOT = common.toon('root', '#8a5a34')
for i in range(14):
    x0 = rnd.uniform(-3.0, 2.4); pts = [(x0, -0.02)]
    for k in range(6): pts.append((pts[-1][0] + rnd.uniform(-0.08, 0.08), pts[-1][1] - rnd.uniform(0.05, 0.11)))
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        if near(bx, bz): break
        L = math.hypot(bx - ax, bz - az)
        common.prim('cylinder', 'root', ((ax + bx) / 2, FY + 0.004, (az + bz) / 2), (0.011, 0.011, L / 2), ROOT, rot=(0, math.atan2(bx - ax, bz - az), 0), vertices=6, col=SET)

# meadow dressing: beaver-film greens, daisies, tufts, low-poly trees and bushes, hills, puffy clouds
prairie.GRASS_COLS[:] = ['#7fc24e', '#8ccc58', '#72b646']
prairie.build('tallgrass', x0=-12, x1=12, y0=FY + 0.9, y1=12, z=0.0, height=0.16, density=6, seed=2, color='#7fc24e', clip=(WARREN[0], WARREN[1], 1.3), col=SET)
for i in range(160):
    x, y = rnd.uniform(-9, 11), rnd.uniform(FY + 0.08, 9)
    if abs(x - DOOR_X) < 0.35 and abs(y - YC) < 0.4: continue
    rocks_plants.build('flower', loc=(x, y, 0.0), size=rnd.uniform(0.8, 1.2), color=rnd.choice(['#ffffff', '#ffffff', '#ffd23f', '#ff9fc0']), seed=i, col=SET)
for i in range(70):
    x, y = rnd.uniform(-9, 11), rnd.uniform(FY + 0.05, 8)
    rocks_plants.build('tuft', loc=(x, y, 0.0), size=1.3, seed=100 + i, col=SET)
for i, (x, y, h, v) in enumerate(((-3.8, 4.5, 2.4, 'deciduous'), (-1.2, 7.5, 2.8, 'deciduous'), (2.6, 5.5, 2.2, 'deciduous'), (8.5, 6.5, 2.6, 'deciduous'),
                                   (-6.5, 9, 3.0, 'pine'), (11, 10, 3.2, 'pine'), (0.8, 12, 2.6, 'pine'), (-2.4, 2.6, 0.5, 'bush'), (1.6, 2.2, 0.45, 'bush'),
                                   (-5.0, 2.0, 0.55, 'bush'), (3.6, 3.4, 0.5, 'bush'), (9.0, 3.0, 0.5, 'bush'))):
    if v == 'bush': trees.build('bush', loc=(x, y, 0.0), radius=h, leaf=rnd.choice(['#4fa244', '#5bb04c']), seed=i, col=SET)
    else: trees.build(v, loc=(x, y, 0.0), height=h, radius=h * 0.4, leaf=rnd.choice(['#6dbb4f', '#5fae4c', '#79c45a']) if v != 'pine' else '#2f8a4a', seed=i, col=SET)
for i in range(30):
    x, y = rnd.uniform(-30, 30), rnd.uniform(14, 34)
    trees.build(rnd.choice(['deciduous', 'pine']), loc=(x, y, 0.0), height=rnd.uniform(2.5, 4.0), leaf=rnd.choice(['#6aa95a', '#5b9e52', '#2f8a4a']), seed=200 + i, col=SET)
sky.build('world')
sky.build('hills', loc=(0, 60, -1.0), size=3.0)
for loc, sz in (((-6, 40, 9), 2.0), ((7, 44, 11), 2.4), ((0, 48, 15), 1.8), ((-14, 46, 13), 2.2), ((15, 50, 8), 2.0)):
    g_ = sky.build('clouds', loc=loc, size=sz)
    for c in g_.children: c.visible_shadow = False

# warren under a bramble bush: big dark mounded bush, arching thorny canes, white flowers, berries, 4 doors in dome mounds
WX, WY = WARREN
BR = common.toon('bramble', '#3f8a3a'); BR2 = common.toon('bramble2', '#4c9a42'); CANE = common.toon('cane', '#6b3a3a')
for i in range(11):
    a = i / 11 * 6.283; r = rnd.uniform(0.5, 0.75); d = rnd.uniform(0.3, 0.75)
    o = common.prim('ico_sphere', 'bramble', (WX + math.cos(a) * d, WY + math.sin(a) * d * 0.7 + 0.25, r * 0.55), (r, r * 0.85, r * 0.62), BR if i % 2 else BR2, subdivisions=3, col=SET)
    common.disp(o, 0.08 * r, 0.3 * r); common.outline(o, 0.008)
for i in range(7):                                      # arching bramble canes: rise out of the bush top, curve over, tip down beyond the edge
    a = i / 7 * 6.283 + rnd.uniform(-0.2, 0.2); ca, sa = math.cos(a), math.sin(a) * 0.7
    P = [Vector((WX + ca * 0.5, WY + 0.25 + sa * 0.5, 0.6)), Vector((WX + ca * 0.85, WY + 0.25 + sa * 0.85, 0.78)),
         Vector((WX + ca * 1.1, WY + 0.25 + sa * 1.1, 0.6)), Vector((WX + ca * 1.2, WY + 0.25 + sa * 1.2, 0.25))]
    for q0, q1 in zip(P[:-1], P[1:]):
        L = (q1 - q0).length; mid = (q0 + q1) / 2; d = (q1 - q0).normalized()
        c = common.prim('cylinder', 'cane', tuple(mid), (0.009, 0.009, L / 2), CANE, vertices=6, col=SET); c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        for k in range(2):                                  # leaf pairs along the cane
            q = q0.lerp(q1, 0.3 + 0.4 * k); lf = common.prim('ico_sphere', 'cane_leaf', tuple(q), (0.085, 0.06, 0.02), BR2, subdivisions=2, rot=(0, 0, a + k), col=SET); common.outline(lf, 0.003)
for i in range(40):
    a = rnd.uniform(0, 6.283); d = rnd.uniform(0.5, 1.05); z = rnd.uniform(0.3, 0.8)
    p = (WX + math.cos(a) * d, WY + 0.25 + math.sin(a) * d * 0.65, z)
    kind = rnd.random()
    m = common.toon('bflower', '#ffffff') if kind < 0.55 else common.toon('berry', '#2a1630' if kind < 0.8 else '#c2364a')
    o = common.prim('uv_sphere', 'bb', p, (0.03, 0.03, 0.02) if kind < 0.55 else (0.022,) * 3, m, segments=10, ring_count=6, col=SET); common.outline(o, 0.003)
DOORS = [(WX - 0.85, WY - 0.55), (WX + 0.45, WY - 0.75), (WX + 1.25, WY - 0.25), (WX - 0.2, WY - 0.85), (WX - 1.35, WY + 0.05)]
for i, (x, y) in enumerate(DOORS):
    m = prairie.build('dome_mound', loc=(x, y, 0.0), radius=0.26, height=0.07, hole=0.085, seed=30 + i, col=SET)
    hole = common.prim('uv_sphere', 'door_hole', (x, y, 0.035), (0.09, 0.075, 0.03), common.toon('hole', '#24150c', emit=True), segments=16, ring_count=8, col=SET)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and 'ink' in o.modifiers and o.data.users == 1 and (max(o.scale) - min(o.scale)) > 1e-3:
        o.data.transform(Matrix.Diagonal(tuple(o.scale)).to_4x4()); o.scale = (1, 1, 1)
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.lineart.usage = 'OCCLUSION_ONLY' if o.name.startswith(('soil_cutaway', 'meadow', 'plug', 'bramble', 'door_patch')) else 'EXCLUDE'
for o in list(SET.objects):                     # bedding + soil also occlude the cast's line art (else hidden legs still get ink)
    if o.type == 'MESH' and o.name.startswith(('fur_bed', 'fur_strand', 'straw', 'soil_cutaway', 'plug')):
        CH.objects.link(o); o.lineart.usage = 'OCCLUSION_ONLY'
print('SET built', round(time.time() - T0, 1), 's', flush=True)

# ---------------- render setup ----------------
toon2.render_setup(res=(int(os.environ.get('RESX', 1080)), int(os.environ.get('RESY', 1920))), samples=int(os.environ.get('SAMPLES', 64)), sky_col=(0.66, 0.82, 0.95))
sky.build('world')
sun = toon2.hard_sun(rot=(math.radians(48), 0, math.radians(-32)), energy=4.0)
sc.render.film_transparent = False
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_start = 0.02; cam.data.clip_end = 300
gp = toon2.ink(CH, thickness=int(os.environ.get('INK', 4)))
la = gp.grease_pencil_modifiers[0]; la.silhouette_filtering = 'INDIVIDUAL'; la.use_crease = False

def look(t, d, lens):
    t = Vector(t); d = Vector(d); cam.location = t + d; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens

def shoot(name):
    sc.render.filepath = os.path.join(OUT, name + '.png'); t = time.time()
    bpy.ops.render.render(write_still=True); print('SHOT', name, round(time.time() - t, 1), 's', flush=True)

SHOTS = os.environ.get('SHOTS', 'L1,L2,L3,L4,L5,L6,C1').split(',')
if os.environ.get('SETONLY') == '1':
    look((0, YC, -0.15), (0, -3.4, 0.25), 35); shoot('set_L1')
    look((DOOR_X, YC, -0.15), (0.3, -1.9, 0.5), 35); shoot('set_L4')
    look((WX, WY, 0.4), (0.4, -4.0, 0.9), 35); shoot('set_L6')
    print('BOARD DONE', round(time.time() - T0, 1), flush=True); raise SystemExit

# ---------------- cast ----------------
def members(Ch): return [Ch['root']] + list(Ch['root'].children_recursive)
def show(Ch, on):
    for o in members(Ch):
        o.hide_render = not on
        if o.type == 'MESH' and not o.get('no_ink') and not o.name.startswith(('eye', 'tooth', 'fox_brow')): o.lineart.usage = 'INCLUDE' if on else 'EXCLUDE'
def put(Ch, x, y, z=0.0):
    lo, hi = models.bbox(Ch['meshes']); c = (lo + hi) / 2
    Ch['root'].location += Vector((x - c.x, y - c.y, z - lo.z)); bpy.context.view_layer.update()
def head(Ch, bone): return Ch['arm'].matrix_world @ Ch['arm'].pose.bones[bone].head

F = C.fox(CH)
M = C.rabbit(CH, 'mother'); C.pose_rabbit(M, C.MOTHER_SIT); C.place(M, 0.12, YC + 0.12, NEST_FLOOR + 0.02, math.radians(-20))
BABIES = []
for i in range(5):
    N = C.rabbit(CH, 'newborn'); C.pose_rabbit(N, C.CURL); BABIES.append(N)
KITS = []
for i in range(5):
    K = C.rabbit(CH, 'kit', eyes_open=(i in (0, 3))); C.pose_rabbit(K, C.KIT_PILE if i in (0, 3) else C.CURL); KITS.append(K)
PILE = [(-0.12, -0.1, 0.0, 30), (0.02, -0.08, 0.0, -40), (-0.05, -0.16, 0.03, 160), (0.12, -0.12, 0.0, 80), (-0.2, -0.05, 0.02, -120)]
for B_, (dx, dy, dz, h) in zip(BABIES, PILE): C.place(B_, NEST_C[0] + dx, YC + 0.08 + dy, NEST_FLOOR - 0.03 + dz, math.radians(h))   # NEST_FLOOR (not +0.02): legs sink into the fur
KPILE = [(-0.09, -0.06, 0.0, 25), (0.02, 0.02, 0.0, 75), (-0.12, 0.05, 0.0, -110), (0.08, -0.05, 0.0, -35), (-0.02, -0.01, 0.07, 160)]
for K, (dx, dy, dz, h) in zip(KITS, KPILE): C.place(K, NEST_C[0] + dx, YC + 0.08 + dy, NEST_FLOOR + 0.02 + dz, math.radians(h))
ALL = [F, M] + BABIES + KITS
print('CAST built', round(time.time() - T0, 1), 's', flush=True)

def only(*cs):
    for Ch in ALL: show(Ch, Ch in cs)

def fox_at(frame, x, y, heading_deg, jaw=0.0):
    sc.frame_set(frame); arm = F['arm']
    for pb in arm.pose.bones: pb.matrix_basis = pb.matrix_basis   # (action drives the pose; snarl adds on top)
    models.turn(F['root'], math.radians(heading_deg) - F.get('hd', 0.0)); F['hd'] = math.radians(heading_deg)
    bpy.context.view_layer.update(); C.snarl(F, jaw); put(F, x, y, 0.0)

def fox_nose_at(frame, x, y, heading_deg, sniff=0.0):
    fox_at(frame, 0, 0, heading_deg)
    if sniff:                                   # lower the neck + head (FK about the fox's side axis): nose to the ground
        h = math.radians(heading_deg); side = (-math.sin(h), math.cos(h), 0)
        bs = [b.name for b in F['arm'].pose.bones if 'Neck' in b.name] + ['Bip01_Head_022']
        for b in bs: models.rot_world(F['arm'], b, side, sniff / len(bs))
        put(F, 0, 0, 0.0)
    n = head(F, 'Bip01_HeadNub_026')
    F['root'].location += Vector((x - n.x, y - n.y, 0)); bpy.context.view_layer.update()

for s in SHOTS:
    if s == 'L1':      # 0:01 split frame: fox walks the meadow above, mother + 5 sleeping newborns in the nest below
        only(F, M, *BABIES); fox_at(int(os.environ.get('F_WALK', 900)), 0.15, YC + 0.35, 0)
        look((0.0, YC, -0.22), (0, -2.7, 0.12), 35); shoot('L1_split')
    elif s == 'L2':    # fox face close-up, scary (low 3/4, jaw a little open)
        only(F); fox_at(int(os.environ.get('F_FACE3Q', 900)), -0.8, 1.2, 0, float(os.environ.get('JAW', 8)))
        h = head(F, 'Bip01_Head_022'); look(h + Vector((0.02, 0, 0.0)), Vector((float(os.environ.get('L2X', 0.3)), -0.8, float(os.environ.get('L2Z', 0.05)))), 70); shoot('L2_fox_face')   # look_v5 fox_face angle, a touch lower
    elif s == 'L3':    # mother sitting over the babies in the wide nest
        only(M, *BABIES); look((NEST_C[0], YC, NEST_FLOOR + 0.18), (0.05, -1.55, 0.12), 40); shoot('L3_nest')
    elif s == 'L4':    # the hidden door: plugged hole with grass on top, fox sniffing over it
        only(F); fox_nose_at(int(os.environ.get('F_SNIFF', 420)), DOOR_X + 0.03, FY + 0.2, 180, float(os.environ.get('SNIFF', 55)))
        look((DOOR_X + 0.5, YC, 0.02), (0.1, -2.7, 0.32), 35); shoot('L4_hidden_door')
    elif s == 'L5':    # cuddle pile of furred brown kits
        only(*KITS); look((NEST_C[0] - 0.03, YC, NEST_FLOOR + 0.1), (0.05, -0.95, 0.24), 45); shoot('L5_cuddle_pile')
    elif s == 'L6':    # warren under the bramble bush, several doors, rabbits at two of them
        only(F, M, KITS[0], KITS[3])
        C.place(M, DOORS[3][0] + 0.02, DOORS[3][1] - 0.16, 0.0, math.radians(10))
        C.place(KITS[0], DOORS[1][0] - 0.02, DOORS[1][1] - 0.12, 0.0, math.radians(35)); C.place(KITS[3], DOORS[0][0] + 0.08, DOORS[0][1] - 0.12, 0.0, math.radians(-25))
        fox_at(int(os.environ.get('F_WALK', 900)), WX + 1.7, WY - 1.25, 200)
        look((WX - 0.2, WY - 0.75, 0.3), (0.25, -2.3, 0.32), 35); shoot('L6_warren')
    elif s == 'C1':    # cast line-up on the meadow (landscape)
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
        only(F, M, BABIES[0], KITS[3]); SET.hide_render = True
        stage = common.box('stage', -30, 30, -10, 40, -0.1, 0.0, [common.toon('stage', '#9fd16b', emit=True)], sc.collection)
        fox_at(int(os.environ.get('F_FACE', 500)), -1.05, 0.0, 30)
        C.place(M, 0.05, 0.0, 0.0, math.radians(-35)); C.place(KITS[3], 0.55, -0.02, 0.0, math.radians(-30)); C.place(BABIES[0], 0.9, -0.02, 0.0, math.radians(-60))
        look((-0.1, 0.0, 0.25), (0, -3.0, 0.35), 40); shoot('C1_cast')
print('BOARD DONE', round(time.time() - T0, 1), flush=True)
