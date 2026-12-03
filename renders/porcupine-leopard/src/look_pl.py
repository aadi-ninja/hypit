# Look B for porcupine vs leopard (aadi 2026-12-03: "the environment and the animals are not as good as this guy's,
# the model quality, the details and the colors", PETOPIA 3D ref VT4hPztu_H8; production/lessons-look-quality.md).
#   apply(W=None)        at the end of build_film.py (env LOOK=1), or on a built film.blend:
#   blender -b film.blend --python look_pl.py -- --save film_look.blend [--retrofit]
# --retrofit: the blend was built before shader_coat existed; repaint the leopard's coat regions from a throwaway build.
import bpy, os, sys, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import chars                                        # library, rigs and motion on sys.path
import look_b

KINDS = {'quill': 'plain', 'crest': 'plain', 'rattle': 'plain', 'claw': 'plain', 'lid': 'plain', 'brow': 'plain', 'catnose': 'plain',
         'tooth': 'plain', 'bulb': 'plain', 'root': 'bark', 'cutroot': 'bark', 'tuft': 'fur', 'whisker': None, 'sun': None, 'moon': None,
         'crater': None, 'star': None, 'cloud': None, 'hl': None, 'pupil': None, 'eye': None, 'kopje': 'rock', 'termite': 'rock',
         'turf': 'ground_soft', 'grass_floor': 'ground_soft', 'savbands': 'ground_soft', 'plain': None, 'savhill': 'ground_soft', 'hill': 'ground_soft',
         'bare': 'ground_soft', 'loose_soil': 'ground_soft', 'pit': 'ground_soft', 'rim': 'ground_soft', 'peb': 'plain'}   # laptop test r1: squiggle lines on the dirt, tiled cells on the grass floor, a dirty far plain
INKS = {'leopard_rig': '#3b2414', 'porcupine_rig': '#1d1f35'}      # dark brown on the gold cat, navy on the dark porcupine (never #000)
COOL = (0.86, 0.90, 1.10)                                    # shadow shapes lean blue-violet, the lit side stays warm
SKIP = ('quill', 'crest', 'rattle', 'whisk', 'tuft', 'ruff', 'tailfluff', 'claw')   # spikes and strands stay sharp


def retrofit_coat(real='leopard'):
    """copy shader-coat regions and spot-free zone colours from a throwaway leopard onto the built one (same mesh)"""
    R = bpy.data.objects.get(real + '_rig')
    if R is None or 'coat' in R: return False
    tmp = chars.leopard('coatprobe', shader_coat=True)
    body = lambda r, n: next(o for o in r.children_recursive if o.type == 'MESH' and o.name.startswith(n + '_body'))
    tb, rb = body(tmp, 'coatprobe'), body(R, real); ok = len(tb.data.vertices) == len(rb.data.vertices)
    if ok:
        for nm in ('zone', 'coat'):
            src = tb.data.color_attributes[nm]; buf = [0.0] * (len(src.data) * 4); src.data.foreach_get('color', buf)
            dst = rb.data.color_attributes.get(nm) or rb.data.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT'); dst.data.foreach_set('color', buf)
        R['coat'] = tmp['coat']
    c = bpy.data.collections.get('coatprobe')
    names = {o.name for o in list(tmp.children_recursive) + [tmp] + (list(c.objects) if c else [])}
    for nm in names:
        if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
    if c: bpy.data.collections.remove(c)
    print('look B: leopard coat retrofit', 'ok' if ok else 'FAILED (vertex counts differ)', flush=True); return ok


def pebbles(seed=5):
    """dense small stuff on the ground (PETOPIA: pebbles, tufts, soil dots): pale flat stones on the arena and round the dig"""
    import common, set as S
    rnd = random.Random(seed); col = common.coll('pebbles'); mats = [common.toon('peb' + c, c) for c in ('#e3d6bc', '#cbb999', '#b5a487', '#d8c7a6')]
    ax, ay, ar = S.ARENA; n = 0
    for i in range(160):
        a = rnd.uniform(0, 2 * math.pi); r = ar * 1.15 * math.sqrt(rnd.random())
        x, y = ax + r * math.cos(a), ay + r * math.sin(a) * 0.85
        if math.hypot(x - S.DIG[0], y - S.DIG[1]) < 0.22 or y < S.FRONT_Y + 0.3: continue
        s = rnd.uniform(0.008, 0.026) * (1.6 if rnd.random() < 0.1 else 1.0)
        o = common.prim('ico_sphere', 'peb', (x, y, -0.004), (s, s * rnd.uniform(0.6, 0.9), s * 0.45), mats[i % 4], rot=(0, 0, rnd.uniform(0, 3.1)), subdivisions=2, col=col)
        common.outline(o, 0.0015); o['kind'] = 'fx'; o['ink_px'] = 1.0; n += 1
    S._tod_nodes()                                  # night tint: the same keyed TOD multiply as the arena ground
    src = bpy.data.materials.get('bare'); ad = src and src.node_tree.animation_data
    if ad and ad.action:
        for m in mats: m.node_tree.animation_data_create().action = ad.action
    print('look B: pebbles', n, flush=True)


def apply(W=None, retro=False):
    if retro: retrofit_coat()
    if W is not None or retro: pebbles()
    look_b.apply(roots=('porcupine_rig', 'leopard_rig'), kinds=KINDS, rest=True, cool=COOL, inner=0.9, inks=INKS, smooth_skip=SKIP, smooth_max=20000)
    # relax('leopard_rig')   # v2 turnaround: the Laplacian relax melted brow, cheeks and muzzle into a plush blob; the SDF sculpt replaces it


def relax(rig):
    """aadi 2026-12-03: leopard face and body 'too low poly'. The metaball sculpt left lumps and facets: relax the surface
    (Laplacian smooth before the armature, volume kept) and subdivide it after the pose, before the ink hull."""
    R = bpy.data.objects.get(rig)
    body = R and next((o for o in R.children_recursive if o.type == 'MESH' and '_body' in o.name), None)
    if body is None: return
    for p in body.data.polygons: p.use_smooth = True
    ls = body.modifiers.new('relax', 'LAPLACIANSMOOTH'); ls.iterations = 6; ls.lambda_factor = 0.6; ls.lambda_border = 0.0; ls.use_volume_preserve = True
    with bpy.context.temp_override(object=body): bpy.ops.object.modifier_move_to_index(modifier='relax', index=0)
    sub = body.modifiers.new('relax_sub', 'SUBSURF'); sub.levels = sub.render_levels = 1
    ink = next((i for i, m in enumerate(body.modifiers) if m.type == 'SOLIDIFY'), None)
    if ink is not None:
        with bpy.context.temp_override(object=body): bpy.ops.object.modifier_move_to_index(modifier='relax_sub', index=ink)
    print('look B: relaxed', body.name, len(body.data.vertices), [m.type for m in body.modifiers], flush=True)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    apply(retro='--retrofit' in a)
    if '--save' in a: bpy.ops.wm.save_as_mainfile(filepath=a[a.index('--save') + 1])
    print('LOOK DONE', flush=True)
