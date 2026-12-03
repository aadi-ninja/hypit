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


def _coords(nt, scale):
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); return mp.outputs[0]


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


def kind(m):
    n = m.name.lower()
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
    nt = m.node_tree; out = src
    if k == 'reptile':
        out = _mul(nt, out, _cells(nt, 140.0, edge=0.10, dark=0.70))          # small scales with dark rims
        out = _mul(nt, out, _strokes(nt, 18.0, 0.010, 0.62))
    elif k == 'bird':
        w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 26.0; w.inputs['Distortion'].default_value = 3.0
        w.inputs['Detail'].default_value = 1.0; nt.links.new(_coords(nt, 1.0), w.inputs['Vector'])
        out = _mul(nt, out, _ramp(nt, w.outputs['Fac'], [(0.0, 0.80), (0.18, 1.0)]))     # feather rows: a thin darker edge per row
        out = _mul(nt, out, _strokes(nt, 22.0, 0.008, 0.60))
    elif k == 'fur':
        out = _mul(nt, out, _strokes(nt, 30.0, 0.012, 0.62)); out = _mul(nt, out, _mottle(nt, 8.0, 0.92, 1.04))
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
    if k not in ('ground',): out = _mul(nt, out, _toplight(nt))
    nt.links.new(out, em.inputs[0]); return True


def smooth_characters(roots=('lizard_rig', 'hawk_root'), min_verts=8):
    n = 0
    for r in roots:
        R = bpy.data.objects.get(r)
        if not R: continue
        for o in R.children_recursive:
            if o.type != 'MESH' or len(o.data.vertices) < min_verts or o.name.startswith(('cut_', 'blood')): continue
            if any(md.type == 'SUBSURF' for md in o.modifiers): continue
            for p in o.data.polygons: p.use_smooth = True
            s = o.modifiers.new('look_b_sub', 'SUBSURF'); s.levels = 1; s.render_levels = 1 if len(o.data.vertices) > 4000 else 2
            ink = next((i for i, md in enumerate(o.modifiers) if md.type == 'SOLIDIFY'), None)
            if ink is not None: _move(o, s.name, ink)
            n += 1
    return n


def _move(o, name, idx):
    with bpy.context.temp_override(object=o): bpy.ops.object.modifier_move_to_index(modifier=name, index=idx)


def apply():
    ink = bpy.data.materials.get('ink')
    if ink:
        e = next((n for n in ink.node_tree.nodes if n.type == 'EMISSION'), None)
        if e: e.inputs[0].default_value = (*INK, 1)
    done = {}
    for m in list(bpy.data.materials):
        k = kind(m)
        if k and detail(m, k): done[k] = done.get(k, 0) + 1
    n = smooth_characters()
    print('look B: materials', done, 'smoothed meshes', n, flush=True)


if __name__ == '__main__':
    apply()
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--save' in a: bpy.ops.wm.save_as_mainfile(filepath=a[a.index('--save') + 1])
