# Wombat film v2: the locked outback world (look board approved by aadi 2026-12-04 3:52 PM IST).
#   import world; Wd = world.build()  -> dict(W=set dict, mound, BX, BY (standalone mossy burrow door), HOLES)
import bpy, math, random
import common, sky, look, trees, prairie
import set as S, burrow
WP = ['#8b7d6e', '#ab9d8c', '#4b4038', '#26211f', '#7b6d60']        # wombat palette (aadi refs)

def build(F=None, outside=None, sink_at=None):
    """F(t) -> frame and outside=[(t0, t1)]: solid ground covers the cut face in those windows (no split screen outdoors)"""
    sky.STATES['outback'] = ('#a9d6f6', '#2f78cf', 0.0)
    sky.build('world')

    # outback recolour of the woodland set (refs 12-15): red dirt floor and strata, sparse dry grass, white-trunk gums
    S.FLOOR = '#c8744a'
    S.STRATA = [(-8.0, '#9c4a2c'), (-2.6, '#b0583a'), (-2.2, '#c46a45'), (-1.55, '#b35d3c'), (-1.42, '#d9895c'), (-1.3, '#c26843'),
                (-0.92, '#d27a50'), (-0.5, '#bf6742'), (-0.42, '#dc8e60'), (-0.12, '#a85536')]
    _pb = prairie.build
    def _sparse(variant, *a, **k):                                   # red dirt shows through: far thinner, drier grass
        if variant == 'tallgrass':
            prairie.GRASS_COLS[:] = ['#b9a35e', '#a99a55', '#c8b26c']; k['density'] = k.get('density', 1) * 0.22
        return _pb(variant, *a, **k)
    prairie.build = _sparse
    W = S.build(dress=True); YC, FY = W['YC'], W['FY']
    if outside:
        fs_ = burrow.front_slab(W, F, outside, sink_at=sink_at)
        for o in [fs_[1]] + list(fs_[1].children_recursive):        # no grass right in front of the camera (nothing blocks the action)
            bpy.data.objects.remove(o)
    prairie.build = _pb
    def recol(m, c):
        for n in m.node_tree.nodes:
            if n.type == 'RGB': n.outputs[0].default_value = (*common.srgb(c), 1)
    RECOL = {'far_floor': '#cf8455', 'under': '#7d3a24', 'spoil': '#d3865a', 'spoil_l': '#b8673f', 'hill#a6d796': '#d9a271', 'hill#98cd8a': '#cf9364', 'burrow': '#9a5a3a'}   # tunnel lining lighter: the cutaway read as a black hole at night
    for m in bpy.data.materials:
        if m.name in RECOL: recol(m, RECOL[m.name])
        elif m.name.startswith('gumbark'): recol(m, '#f2eee6')            # white gum trunks (ref 13)
    look.apply(chars=(), soils=('soilbands_0.00', 'wood_floor', 'spoil', 'spoil_l', 'under', 'far_floor'))

    # the mossy burrow arch (ref 14) over her door
    mound = burrow.mound(W, F or (lambda x: x), outside or [(1, 500)])
    # saltbush / mallee shrubs and a small termite mound (ref 13), several more burrow holes in the scrub (ref 15)
    rnd = random.Random(7)
    for i, (x, y) in enumerate(((-3.2, 1.2), (-6.0, 2.6), (3.2, 3.4), (-9.5, 1.8), (4.4, 2.0), (-2.0, 3.6), (-7.6, 0.9))):
        trees.build('bush', loc=(x, YC + y, 0.0), radius=rnd.uniform(0.28, 0.45), leaf=rnd.choice(['#8a9a6a', '#7d8f62', '#98a676']), seed=i)
    tm = common.prim('uv_sphere', 'termite', (-8.6, YC + 3.4, 0.0), (0.26, 0.24, 0.55), common.toon('termite', '#b5603a'), segments=32, ring_count=16)
    for v in tm.data.vertices:                                       # one knobbly cone, no chimneys (the chimneys read as ears)
        if v.co.z < 0: v.co.z *= 0.3
        else: k = 1 - 0.45 * v.co.z; v.co.x *= k; v.co.y *= k
    common.disp(tm, 0.03, 0.12); common.outline(tm, 0.004); tm['kind'] = 'set'
    HOLE = common.toon('hole', '#2a1712'); RIM = common.toon('hole_rim', '#b5623d')
    for i, (x, y, s) in enumerate(((-0.3, 2.5, 1.0), (1.1, 3.5, 0.85), (-1.2, 4.3, 0.9))):
        rim = common.prim('uv_sphere', 'hole_mound', (x, YC + y, -0.02), (0.42 * s, 0.34 * s, 0.14 * s), RIM, segments=32, ring_count=12)
        common.disp(rim, 0.02, 0.1); common.outline(rim, 0.004)
        h = common.prim('uv_sphere', 'hole', (x, YC + y - 0.29 * s, 0.03 * s), (0.2 * s, 0.05 * s, 0.13 * s), HOLE, segments=24, ring_count=12)
        for o in (rim, h): o['kind'] = 'set'

    # a standalone mossy burrow mound on solid ground, like aadi's ref 14 (the film's outside door)
    BX, BY = -14.5, YC + 2.4
    HR, HZ, MOUTH = 0.3, 0.27, 0.47                              # hole radius/centre height; the mouth is at y = BY - MOUTH
    MOSS = common.toon('moss2', '#7f9c55'); MOSD = common.toon('moss2_dark', '#5d7a3e'); DRT = common.toon('mound_dirt', '#c57a52')
    hump = common.prim('uv_sphere', 'bmound', (BX, BY + 0.3, -0.1), (1.15, 0.85, 0.85), MOSS, segments=48, ring_count=24)   # tall enough for her + a gap over her back
    common.disp(hump, 0.05, 0.18)
    for v in hump.data.vertices:                                     # bare red dirt on the lower flanks, moss on top
        pass
    cut = common.prim('cylinder', 'bcut', (BX, BY - 0.2, HZ), (HR, HR, 1.1), MOSS, rot=(math.radians(90), 0, 0), vertices=40)   # level tunnel, just her width
    bo = hump.modifiers.new('bore', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(hump.evaluated_get(dg)); hump.modifiers.remove(bo); hump.data = me
    bpy.data.objects.remove(cut); common.outline(hump, 0.006)
    back = common.prim('uv_sphere', 'bmouth', (BX, BY + 0.95, HZ), (HR, 0.05, HR), HOLE, segments=32, ring_count=16)   # the dark inside of the mouth
    lipm = common.prim('torus', 'blip', (BX, BY - MOUTH, HZ), (1, 1, 1), MOSD, rot=(math.radians(90), 0, 0), major_radius=HR + 0.01, minor_radius=0.03, major_segments=40, minor_segments=10)
    common.disp(lipm, 0.03, 0.08); common.outline(lipm, 0.003)
    apron = common.prim('uv_sphere', 'bapron', (BX, BY - 0.85, -0.03), (0.55, 0.4, 0.06), DRT, segments=32, ring_count=12)    # worn dirt path out of the door
    common.disp(apron, 0.015, 0.1)
    for o in (hump, back, lipm, apron): o['kind'] = 'set'

    return dict(W=W, YC=YC, FY=FY, mound=mound, BX=BX, BY=BY, HR=HR, HZ=HZ, MOUTH=MOUTH, HOLES=((-0.3, 2.5, 1.0), (1.1, 3.5, 0.85), (-1.2, 4.3, 0.9)))
