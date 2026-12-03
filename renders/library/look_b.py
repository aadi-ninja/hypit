"""Look B (aadi 2026-12-03, PETOPIA 3D reference): richer surfaces on top of the lib3 cel look.

Run on a built film.blend (or call apply() at the end of a build). It changes no animation:
  - every animal mesh: subdivision (smooth silhouette, no facets), inserted before the ink hull
  - ink: a dark navy-brown tint instead of near-black
  - character skin: painted markings layer (scale cells for reptiles, feather rows for birds, fur strokes for mammals)
    plus thin hand-drawn stroke lines inside the silhouette
  - ground, rock, foliage: mottled two-tone paint, speckle and leaf-cluster patterns (dense, not flat bands)
  - a soft 'top light' on every lit surface (third cel tone)
Colour grading per scene is done in post (post.py --grade), not here.

    blender -b film.blend --python look_b.py -- [--save out.blend]
"""
import bpy, sys

INK = (0.035, 0.035, 0.075)            # dark navy-brown line (linear), PETOPIA lines are never pure black


def _final_link(m):
    """(emission node, the socket currently feeding its colour) for a lib3 toon material, else (None, None)"""
    if not m.use_nodes: return None, None
    em = next((n for n in m.node_tree.nodes if n.type == 'EMISSION'), None)
    if not em or not em.inputs[0].links: return None, None
    return em, em.inputs[0].links[0].from_socket


def _mul(nt, a, b, fac=1.0):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs['Factor'].default_value = fac
    nt.links.new(a, n.inputs[6]); nt.links.new(b, n.inputs[7]); return n.outputs[2]


def _ramp(nt, src, stops, interp='LINEAR'):
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = interp; e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, v) in zip(e, stops):
        el.position = p; el.color = (*v, 1) if isinstance(v, tuple) else (v, v, v, 1)
    nt.links.new(src, r.inputs[0]); return r.outputs[0]


REST = {'on': False}                   # set by detail(): character kinds read the 'rest' attribute (write_rest) instead of Object coords


def _coords(nt, scale):
    """pattern coordinates: Object space for the set; for characters the rest-position attribute, so painted
    marks stick to the skin instead of swimming as the armature deforms the mesh (Object coords move with the pose)"""
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    if REST['on']:
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'GEOMETRY'; at.attribute_name = 'rest'; nt.links.new(at.outputs['Vector'], mp.inputs[0])
    else:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], mp.inputs[0])
    return mp.outputs[0]


def _strokes(nt, scale, width=0.012, dark=0.55):
    """thin wandering dark lines (hand-drawn fur / scale / bark strokes): iso-lines of a noise field"""
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 1.0
    nz.inputs['Distortion'].default_value = 0.6; nt.links.new(_coords(nt, 1.0), nz.inputs['Vector'])
    return _ramp(nt, nz.outputs['Fac'], [(0.5 - width, 1.0), (0.5, dark), (0.5 + width, 1.0)])


def _mottle(nt, scale, lo=0.86, hi=1.06):
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 4.0
    nt.links.new(_coords(nt, 1.0), nz.inputs['Vector'])
    return _ramp(nt, nz.outputs['Fac'], [(0.40, lo), (0.62, hi)])


def _cells(nt, scale, edge=0.08, dark=0.72, rnd=(0.92, 1.06)):
    """scale / leaf-cluster cells: each cell a slightly different value, with a dark rim"""
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; nt.links.new(_coords(nt, 1.0), v.inputs['Vector'])
    v2 = nt.nodes.new('ShaderNodeTexVoronoi'); v2.feature = 'DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value = scale
    nt.links.new(_coords(nt, 1.0), v2.inputs['Vector'])
    rim = _ramp(nt, v2.outputs['Distance'], [(0.0, dark), (edge, 1.0)])
    var = _ramp(nt, v.outputs['Color'], [(0.0, rnd[0]), (1.0, rnd[1])])
    return _mul(nt, rim, var)


def _toplight(nt, amount=0.10):
    """third cel tone: surfaces facing up/sun get a slightly brighter band"""
    g = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], sep.inputs[0])
    return _ramp(nt, sep.outputs['Z'], [(0.55, 1.0), (0.60, 1.0 + amount)], 'CONSTANT')


KINDS = {}                             # per-film overrides: material-name prefix -> kind (or None to leave it alone), checked first
CHAR_KINDS = ('reptile', 'bird', 'fur', 'claw', 'plain')


def kind(m):
    n = m.name.lower()
    for pre, k in KINDS.items():
        if n.startswith(pre): return k
    if n.startswith(('ghost', 'cut_', 'ink', 'cloud', 'sky', 'puddle', 'ripple', 'blood', 'eye', 'pupil', 'hawk_iris', 'hawk_pupil', 'lidline', 'lidedge')) or n in ('hl',):
        return None
    if 'zone_lizard' in n or n.startswith(('horn_', 'spine_', 'fringe_', 'toe_', 'lid')): return 'reptile'
    if n.startswith('zone_hawk') or n.startswith('hawk_'): return 'claw' if n in ('hawk_leg', 'hawk_claw', 'hawk_beak', 'hawk_cere') else 'bird'
    if n.startswith('zone_'): return 'fur'
    if any(k in n for k in ('leaf', 'pad', 'blade', 'yucca', 'grass', 'bush', 'shrub')): return 'leaf'
    if any(k in n for k in ('rock', 'peb', 'stone', 'cutstone')) or n in ('gr0', 'gr1'): return 'rock'
    if any(k in n for k in ('bark', 'stem', 'wood', 'branch', 'trunk')): return 'bark'
    return 'ground'


def detail(m, k):
    em, src = _final_link(m)
    if em is None: return False
    nt = m.node_tree; out = src; REST['on'] = REST.get('use', True) and k in CHAR_KINDS
    if k == 'plain': pass                                                         # eyes lids, quills, noses: only the top-light tone
    elif k == 'reptile':
        out = _mul(nt, out, _cells(nt, 140.0, edge=0.10, dark=0.70))          # small scales with dark rims
        out = _mul(nt, out, _strokes(nt, 18.0, 0.010, 0.62))
    elif k == 'bird':
        w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 26.0; w.inputs['Distortion'].default_value = 3.0
        w.inputs['Detail'].default_value = 1.0; nt.links.new(_coords(nt, 1.0), w.inputs['Vector'])
        out = _mul(nt, out, _ramp(nt, w.outputs['Fac'], [(0.0, 0.80), (0.18, 1.0)]))     # feather rows: a thin darker edge per row
        out = _mul(nt, out, _strokes(nt, 22.0, 0.008, 0.60))
    elif k == 'fur':                                  # (noise iso-line strokes read as veins on the leopard, laptop test 2026-12-03: mottle only)
        out = _mul(nt, out, _mottle(nt, 8.0, 0.93, 1.04))
    elif k == 'ground_soft':                          # flat soil and turf seen close: soft two-tone paint and dots, no squiggle lines or cells
        out = _mul(nt, out, _mottle(nt, 1.2, 0.90, 1.04)); out = _mul(nt, out, _mottle(nt, 9.0, 0.95, 1.03))
        sp = nt.nodes.new('ShaderNodeTexVoronoi'); sp.inputs['Scale'].default_value = 40.0; nt.links.new(_coords(nt, 1.0), sp.inputs['Vector'])
        out = _mul(nt, out, _ramp(nt, sp.outputs['Distance'], [(0.0, 0.80), (0.05, 1.0)], 'CONSTANT'))
    elif k == 'claw':
        out = _mul(nt, out, _cells(nt, 90.0, edge=0.06, dark=0.80, rnd=(0.96, 1.02)))   # scutes on the hawk's feet and beak
    elif k == 'leaf':
        out = _mul(nt, out, _cells(nt, 22.0, edge=0.12, dark=0.74, rnd=(0.84, 1.12)))  # leaf clusters
    elif k == 'rock':
        out = _mul(nt, out, _mottle(nt, 5.0, 0.84, 1.06)); out = _mul(nt, out, _strokes(nt, 6.0, 0.010, 0.55))
    elif k == 'bark':
        out = _mul(nt, out, _strokes(nt, 14.0, 0.016, 0.55))
    else:   # ground: two-tone paint mottling, fine speckle, the odd crack line
        out = _mul(nt, out, _mottle(nt, 1.2, 0.80, 1.06)); out = _mul(nt, out, _mottle(nt, 9.0, 0.90, 1.04))
        sp = nt.nodes.new('ShaderNodeTexVoronoi'); sp.inputs['Scale'].default_value = 60.0; nt.links.new(_coords(nt, 1.0), sp.inputs['Vector'])
        out = _mul(nt, out, _ramp(nt, sp.outputs['Distance'], [(0.0, 0.70), (0.06, 1.0)], 'CONSTANT'))
        out = _mul(nt, out, _strokes(nt, 2.5, 0.006, 0.70))
    if k not in ('ground', 'ground_soft'): out = _mul(nt, out, _toplight(nt))
    nt.links.new(out, em.inputs[0]); return True


def smooth_characters(roots=('lizard_rig', 'hawk_root'), min_verts=8, skip=(), max_verts=None):
    n = 0
    for r in roots:
        R = bpy.data.objects.get(r)
        if not R: continue
        for o in R.children_recursive:
            if o.type != 'MESH' or len(o.data.vertices) < min_verts or o.name.startswith(('cut_', 'blood')): continue
            if any(k in o.name for k in skip) or (max_verts and len(o.data.vertices) > max_verts): continue   # spikes (quills) stay sharp; dense sculpts are smooth already
            if any(md.type == 'SUBSURF' for md in o.modifiers): continue
            for p in o.data.polygons: p.use_smooth = True
            s = o.modifiers.new('look_b_sub', 'SUBSURF'); s.levels = 1; s.render_levels = 1 if len(o.data.vertices) > 4000 else 2
            ink = next((i for i, md in enumerate(o.modifiers) if md.type == 'SOLIDIFY'), None)
            if ink is not None: _move(o, s.name, ink)
            n += 1
    return n


def _move(o, name, idx):
    with bpy.context.temp_override(object=o): bpy.ops.object.modifier_move_to_index(modifier=name, index=idx)


def _srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def write_rest(roots):
    """store every character mesh's rest vertex positions as a 'rest' attribute (read by _coords)"""
    n = 0
    for r in roots:
        R = bpy.data.objects.get(r)
        if not R: continue
        for o in R.children_recursive:
            if o.type != 'MESH' or 'rest' in o.data.attributes: continue
            a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for v in o.data.vertices for c in v.co]); n += 1
    return n


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _vmath(nt, op, a, b=None, scale=None):
    n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = op
    nt.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, tuple): n.inputs[1].default_value = b
        else: nt.links.new(b, n.inputs[1])
    if scale is not None: n.inputs['Scale'].default_value = scale
    return n.outputs[0] if op != 'DOT_PRODUCT' else n.outputs['Value']


def _vor(nt, vec, scale):
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'F1'; v.distance = 'EUCLIDEAN'; v.inputs['Scale'].default_value = scale
    nt.links.new(vec, v.inputs['Vector']); return v


def coat(m, spec):
    """leopard coat painted per pixel (look B): open rosettes (a broken dark ring round a darker gold centre) on the body,
    solid spots on legs and face, rings on the tail. Regions come from the mesh's 'coat' attribute (feline shader_coat),
    positions from 'rest'. Replaces the vertex-colour spots, which came out blocky and smeared at the mesh resolution."""
    if not m.use_nodes: return False
    nt = m.node_tree; vc = next((n for n in nt.nodes if n.type == 'VERTEX_COLOR' and n.layer_name == 'zone'), None)
    if vc is None: return False
    targets = [l.to_socket for l in vc.outputs[0].links]
    rest = nt.nodes.new('ShaderNodeAttribute'); rest.attribute_type = 'GEOMETRY'; rest.attribute_name = 'rest'
    reg = nt.nodes.new('ShaderNodeAttribute'); reg.attribute_type = 'GEOMETRY'; reg.attribute_name = 'coat'
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(reg.outputs['Color'], sep.inputs[0])
    # a rosette = a dark ring of uneven thickness that pinches off into 2-5 rounded C-shaped pieces round a tan centre
    # (laptop tests: angular gaps gave pinwheels, cell gaps gave hard-cut C shapes; this was checked as a 2D pattern preview first)
    k = spec['k'] * spec.get('dense', 1.35)   # r3 1.2 left bare patches, r4 1.6 broke into flecks
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5 * k; nz.inputs['Detail'].default_value = 0.0; nt.links.new(rest.outputs['Vector'], nz.inputs['Vector'])
    wob = _vmath(nt, 'SCALE', _vmath(nt, 'SUBTRACT', nz.outputs['Color'], (0.5, 0.5, 0.5)), scale=0.6 / k)
    rd = _vmath(nt, 'ADD', rest.outputs['Vector'], wob)                                       # organic, not round rosettes
    vb = _vor(nt, rd, k); D = vb.outputs['Distance']
    th = nt.nodes.new('ShaderNodeTexNoise'); th.inputs['Scale'].default_value = 4.0 * k; th.inputs['Detail'].default_value = 0.0; nt.links.new(rd, th.inputs['Vector'])
    w = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', _math(nt, 'MULTIPLY', th.outputs['Fac'], 2.2), 0.6), 0.15)   # r5: thin rings vanished at mid distance: bolder, fewer gaps   # half-width, < 0 = a gap
    w = _math(nt, 'MINIMUM', w, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 0.62, D), 0.5))     # thin out where two cells meet: no shard ends
    ring = _math(nt, 'LESS_THAN', _math(nt, 'ABSOLUTE', _math(nt, 'SUBTRACT', D, 0.32)), w)
    centre = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'LESS_THAN', D, 0.24), sep.outputs[0]), 0.45)   # only a little darker than the coat inside the ring
    sv = _vor(nt, rd, k * 2.3).outputs['Distance']                                            # small solid spots in the gaps between rosettes
    ring = _math(nt, 'MAXIMUM', ring, _math(nt, 'MULTIPLY', _math(nt, 'LESS_THAN', sv, 0.2), _math(nt, 'GREATER_THAN', D, 0.5)))
    leg = _math(nt, 'LESS_THAN', _vor(nt, rd, 18.0).outputs['Distance'], spec['leg'])
    face = _math(nt, 'LESS_THAN', _vor(nt, rest.outputs['Vector'], spec['face_k']).outputs['Distance'], spec['face'])
    td = _vor(nt, rd, 18.0).outputs['Distance']; tail = _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', td, 0.2), _math(nt, 'LESS_THAN', td, 0.38))
    dark = _math(nt, 'ADD', _math(nt, 'ADD', _math(nt, 'MULTIPLY', ring, sep.outputs[0]), _math(nt, 'MULTIPLY', leg, sep.outputs[1])),
                 _math(nt, 'ADD', _math(nt, 'MULTIPLY', face, sep.outputs[2]), _math(nt, 'MULTIPLY', tail, reg.outputs['Alpha'])), clamp=True)
    c1 = nt.nodes.new('ShaderNodeMix'); c1.data_type = 'RGBA'; nt.links.new(centre, c1.inputs['Factor']); nt.links.new(vc.outputs[0], c1.inputs[6]); c1.inputs[7].default_value = (*_srgb(spec['centre']), 1)
    c2 = nt.nodes.new('ShaderNodeMix'); c2.data_type = 'RGBA'; nt.links.new(dark, c2.inputs['Factor']); nt.links.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (*_srgb(spec['dark']), 1)
    for t in targets: nt.links.new(c2.outputs[2], t)
    return True


def cool_shadows(tint):
    """three tones: the lib3 'hue' shadow (base * base * 0.85 grey) becomes a cool shadow (PETOPIA: blue-violet shadow shapes)"""
    n = 0
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None: continue
        for x in m.node_tree.nodes:
            if x.type == 'MIX' and x.data_type == 'RGBA' and x.blend_type == 'MULTIPLY' and not x.inputs[7].is_linked and x.name != 'TOD':
                c = x.inputs[7].default_value
                if abs(c[0] - c[1]) < 1e-4 and abs(c[1] - c[2]) < 1e-4 and 0.8 < c[0] < 0.9 and x.inputs[6].is_linked and x.inputs[6].links[0].from_node.type == 'MIX':
                    x.inputs[7].default_value = (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2], 1); n += 1
    return n


def inner_lines(m, thr=0.88, col=None):
    """thin lines inside the silhouette where the surface turns away (cheek, ear rim, leg over body): Layer Weight facing"""
    em, src = _final_link(m)
    if em is None: return False
    nt = m.node_tree; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    f = _ramp(nt, lw.outputs['Facing'], [(0.0, 0.0), (thr, 1.0)], 'CONSTANT')
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(f, mx.inputs['Factor']); nt.links.new(src, mx.inputs[6])
    mx.inputs[7].default_value = (*(col or INK), 1); nt.links.new(mx.outputs[2], em.inputs[0]); return True


def ink_tint(root, hexcol):
    """per-character outline colour: a dark tint of the animal's own colour instead of one shared ink"""
    R = bpy.data.objects.get(root); base = bpy.data.materials.get('ink')
    if not R or not base: return 0
    nm = 'ink_' + hexcol.lstrip('#'); m = bpy.data.materials.get(nm)
    if m is None:
        m = base.copy(); m.name = nm; e = next(n for n in m.node_tree.nodes if n.type == 'EMISSION'); e.inputs[0].default_value = (*_srgb(hexcol), 1)
    n = 0
    for o in R.children_recursive:
        if o.type != 'MESH': continue
        for i, sl in enumerate(o.material_slots):
            if sl.material == base: o.material_slots[i].material = m; n += 1
    return n


def apply(roots=None, kinds=None, rest=True, cool=None, inner=None, inks=None, smooth_skip=(), smooth_max=None, coats=True):
    """roots: character armatures/empties (default: the horned lizard film's); kinds: KINDS overrides;
    cool: shadow tint (r, g, b) multiplier; inner: Layer-Weight inner line threshold for character materials;
    inks: {root: '#hex'} per-character outline colours; coats: paint 'coat' rosettes where a rig carries a coat spec"""
    roots = tuple(roots or ('lizard_rig', 'hawk_root')); KINDS.update(kinds or {}); REST['use'] = rest
    if rest: write_rest(roots)
    if coats:
        import json
        for r in roots:
            R = bpy.data.objects.get(r)
            if not R or 'coat' not in R: continue
            spec = json.loads(R['coat'])
            for o in R.children_recursive:
                if o.type == 'MESH' and 'coat' in o.data.color_attributes:
                    for sl in o.material_slots:
                        if sl.material and coat(sl.material, spec): print('look B: coat on', o.name, flush=True)
    if cool: print('look B: cool shadows', cool_shadows(cool), flush=True)
    for r, h in (inks or {}).items(): print('look B: ink', r, h, ink_tint(r, h), flush=True)
    _apply_rest(roots, smooth_skip, smooth_max)
    if inner:                                      # last, so the painted layers never dim the lines
        cm = {sl.material for r in roots if bpy.data.objects.get(r) for o in bpy.data.objects[r].children_recursive if o.type == 'MESH' for sl in o.material_slots if sl.material}
        print('look B: inner lines', sum(inner_lines(m, inner) for m in cm if kind(m) in ('fur', 'bird', 'reptile')), flush=True)


def _apply_rest(roots, smooth_skip, smooth_max):
    ink = bpy.data.materials.get('ink')
    if ink:
        e = next((n for n in ink.node_tree.nodes if n.type == 'EMISSION'), None)
        if e: e.inputs[0].default_value = (*INK, 1)
    done = {}
    for m in list(bpy.data.materials):
        k = kind(m)
        if k and detail(m, k): done[k] = done.get(k, 0) + 1
    n = smooth_characters(roots, skip=smooth_skip, max_verts=smooth_max)
    print('look B: materials', done, 'smoothed meshes', n, flush=True)


if __name__ == '__main__':
    apply()
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--save' in a: bpy.ops.wm.save_as_mainfile(filepath=a[a.index('--save') + 1])
