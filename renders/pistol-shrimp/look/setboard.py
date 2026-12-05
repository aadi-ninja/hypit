# Look board step 1b: the sand flat and burrow, 9:16 film frames.
#   blender -b --factory-startup --python setboard.py -- OUT_DIR day|night [tile ...]
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]; MODE = argv[1]; ONLY = set(argv[2:]); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import pslib as P, chars, sets, common
from pslib import tube, rgb
from lib3 import toon, outline
from mathutils import Vector

sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 16
ST = sets.NIGHT if MODE == 'night' else sets.DAY
CUT = MODE == 'cut'
if CUT: MODE = 'day'
GLASS = (-5.5, 5.5, -4.0, 21.0)
sets.look(ST, 300.0 if MODE == 'day' else 170.0)
SURF_Z = 115.0
HOLE = (0.0, 0.0, 1.35)                    # burrow door: 2.7 cm mouth over a 2.5 cm tunnel (script)
sand, H = sets.sand_floor(R=1200, step=0.5, core=40.0, ripple=0.4, wave=10.0,
                          dips=[(0, 0, 3.2, 1.0), (0, 0, 1.25, 5.0)] if MODE == 'day' else [(0, 0, 0.9, 0.5)], mounds=[(-5.0, -5.6, 3.0, 0.9), (6.5, 1.5, 3.5, 0.6)] if MODE == 'day' else [(4.5, -1.5, 4.5, 1.1), (0, 0, 3.0, 2.2)],
                          holes=[], mat=sets.sand_mat('sand', caustics=1.0 if MODE == 'day' else 0.35, hole=None), cut=GLASS if CUT else None)
if CUT: sets.glass_patch(H, GLASS)
z0 = H(0, 0) + (6.0 if MODE == 'day' else -1.6)
if MODE == 'day': sand.data.materials[0] = sets.sand_mat('sand_h', hole=(0, 0, z0 - 1.6))
sets.sun(ST['sun'], rot=(16, 6, -28))
surf = sets.surface(SURF_Z, ST); surf['_skipfog'] = 1
sets.shafts(n=10, z=SURF_Z, spread=220, alpha=0.08 if MODE == 'day' else 0.05, col='#effcff' if MODE == 'day' else '#9fc0ff', center=(0, 60))

# burrow tunnel (dark mouth from above; lining shows in the see-through cutaway)
TUN = [(0, 0, z0 - 1.8), (0, 0.1, z0 - 2.6), (0, 0.3, z0 - 3.2), (0.4, 2.0, z0 - 4.8), (0.8, 5.2, z0 - 7.6), (0.2, 9.5, z0 - 9.6), (-0.4, 13.5, z0 - 10.4)]
if MODE == 'day':
    def _tm(nt):
        u = P._sep(nt, P._uv(nt))[0]
        return P._mix(nt, P._step(nt, P._math(nt, 'MULTIPLY', u, -1.0), -1.6, 0.6), rgb('#2c1b10'), rgb('#cfae76'))
    tun = tube('tunnel', TUN, [1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25], P.pattern('tunnelmat', _tm), ring=24, cap=(False, True), round_ends=False, subsurf=1)
    m = tun.modifiers.new('fl', 'SOLIDIFY'); m.thickness = 0.12
    for p in tun.data.polygons: p.flip()
    ch = P.ball('chamber', (-0.6, 16.0, z0 - 10.2), (2.6, 3.4, 1.9), toon('tunnel', '#3a2616'))
# rubble and shells around the door (real burrows are lined with shell bits)
rnd = random.Random(5)
for i in range(26):
    a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(1.9, 6.0); x, y = r * math.cos(a), r * math.sin(a)
    if MODE == 'night' and r < 2.0: continue
    if CUT and -5.5 < x < 5.5 and y > -4: continue
    if rnd.random() < 0.3: sets.shell('shell%d' % i, (x, y, H(x, y) + 0.2), rnd.uniform(0.5, 0.9), rot=rnd.uniform(0, 6.3), col=rnd.choice(['#f3e6d4', '#efe0f0', '#f5eadc']), band=rnd.choice(['#c98a5a', '#9b6fa5', '#d07a5a']))
    else: sets.rubble('rub%d' % i, (x, y, H(x, y) + 0.05), rnd.uniform(0.6, 1.2), col=rnd.choice(['#d9cbb4', '#e3b9a8', '#c9bfd6', '#bfae92', '#e8dcc6']))
for i in range(30):
    a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(8, 60); x, y = r * math.cos(a), r * math.sin(a)
    sets.rock('peb%d' % i, (x, y, H(x, y)), rnd.uniform(0.4, 1.4), col=rnd.choice(['#c9bca4', '#b8a993', '#d8ccb6']), seed=i)
# seagrass patches and coral heads further off (ref 12), kept out of the line of sight to the door
for i, (x, y) in enumerate(((-38, 40), (-55, 70), (30, 75), (52, 52), (-20, 110), (70, 120), (-80, 130), (15, 140))):
    sets.seagrass('sg%d' % i, (x, y, H(x, y)), n=14, h=rnd.uniform(18, 30), seed=i, col=rnd.choice(['#4fae4c', '#5dbb52', '#3f9c48']))
for i, (x, y, s, c, k) in enumerate(((-90, 170, 26, '#e7867b', 'blob'), (-60, 210, 34, '#b386d6', 'blob'), (80, 190, 30, '#f2a35c', 'blob'), (120, 240, 40, '#e7867b', 'blob'),
                                      (-130, 230, 30, '#f07a8e', 'branch'), (40, 230, 26, '#c4639b', 'fan'), (-20, 260, 36, '#6fc2b0', 'blob'), (160, 160, 28, '#f6c64d', 'branch'),
                                      (-170, 150, 30, '#9b7fd8', 'fan'), (10, 330, 50, '#e7867b', 'blob'))):
    sets.coral_head('coral%d' % i, (x, y, H(x, y)), s, col=c, seed=i, kind=k)
sets.fish_school((60, 300, 60), n=12, col='#3a7fb0')

# cast
CAST = {}
if MODE == 'day':
    if not CUT:
        CAST['g'] = chars.goby('goby', loc=(3.6, 1.2, H(3.6, 1.2) + 1.3), rot=(0, 0, math.radians(-125)))
        CAST['s'] = chars.shrimp('shrimp', loc=(-3.4, -0.6, H(-3.4, -0.6) + 0.62), rot=(0, 0, math.radians(-118)), claw_open=0)
        sets.rock('push0', (-5.4, -5.0, H(-6.6, -3.3) + 0.1), 0.9, col='#e6cd98'); sets.rock('push1', (-4.4, -5.6, H(-4.4, -5.6)), 0.7, col='#dcc08a')
    else:
        lin = P.blended(bpy.data.materials.new('lining'))
        nt = lin.node_tree if lin.use_nodes else None
        lin.use_nodes = True; nt = lin.node_tree
        for x in list(nt.nodes): nt.nodes.remove(x)
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb('#b87a3c'); t = nt.nodes.new('ShaderNodeBsdfTransparent')
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.7
        mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
        o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o_.inputs[0])
        tun.data.materials[0] = lin; ch.data.materials[0] = lin
        # open pit under the glass: back wall + floor seen through, near wall culled (no cut-face box in front of the camera)
        x0, x1, y0, y1 = GLASS; zb = z0 - 16.0; zt = z0 + 3.0
        V = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb), (x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)]
        F = [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        me = bpy.data.meshes.new('pit'); me.from_pydata(V, [], F); me.update()
        pit = bpy.data.objects.new('pit', me); sc.collection.objects.link(pit)
        def mk(nt):
            S = P._sep(nt, P._uv(nt, 'Object'))
            b = P._math(nt, 'FRACT', P._math(nt, 'DIVIDE', P._math(nt, 'ADD', S[2], P._math(nt, 'MULTIPLY', P._noise(nt, P._uv(nt, 'Object'), 0.2), 2.0)), 4.0))
            return P._mix(nt, P._math(nt, 'LESS_THAN', b, 0.5), rgb('#c99f62'), rgb('#b98d52'))
        pm = P.pattern('pitwall', mk); pm.use_backface_culling = True; me.materials.append(pm)
        for i, (xa, ya, xb, yb) in enumerate(((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0))):
            pts = [(xa + (xb - xa) * k / 12, ya + (yb - ya) * k / 12, 0) for k in range(13)]
            pts = [(x, y, H(x, y) + 0.05) for x, y, _ in pts]
            tube('rim%d' % i, pts, [0.12] * len(pts), toon('rimglow', '#fff4c8', emit=True), ring=8, sub=2, subsurf=0, round_ends=False, ink=0.05)
        CAST['s'] = chars.shrimp('shrimp_in', loc=(-0.3, 12.5, z0 - 10.3 - 1.25 + 0.62 * 0.85), rot=(0, math.radians(-8), math.radians(-95)), scale=0.85)
        CAST['g'] = chars.goby('goby_in', loc=(0.3, 2.6, z0 - 4.9), rot=(0, math.radians(-40), math.radians(-90)), scale=0.55)
else:
    pass
P.apply_fog(skip=('surface', 'lining'))

def cam(name, loc, target, lens=35):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_start = 0.05; c.clip_end = 8000
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o

TILES = []
if CUT:
    TILES.append(('set_cutaway', cam('x', (0, -11, 25), (0, 7.0, z0 - 7.0), lens=28)))
elif MODE == 'day':
    TILES.append(('set_wide_day', cam('w', (-4, -70, 7), (0, 40, 32), lens=22)))
    TILES.append(('set_door_close', cam('d', (-2.0, -18.0, 9.0), (0.0, -0.8, z0 + 0.8), lens=36)))
    TILES.append(('set_look_up', cam('u', (0, -20, 5), (0, 80, 75), lens=18)))
else:
    TILES.append(('set_night_sealed', cam('n', (-1.5, -12, 6), (0.3, 0.5, z0 + 1.2), lens=40)))
    TILES.append(('set_night_wide', cam('nw', (-6, -58, 16), (2, 20, 14), lens=24)))

for key, co in TILES:
    if ONLY and key not in ONLY: continue
    sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.filepath = os.path.join(OUT, key + '.png'); bpy.ops.render.render(write_still=True); print('TILE', key)

