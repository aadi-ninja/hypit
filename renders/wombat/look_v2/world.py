# Wombat film v2: the locked outback world (look board approved by aadi 2026-12-04 3:52 PM IST).
#   import world; Wd = world.build()  -> dict(W=set dict, mound, BX, BY (standalone mossy burrow door), HOLES)
import bpy, math, random
import common, sky, look, trees, prairie
import set as S, burrow
WP = ['#8b7d6e', '#ab9d8c', '#4b4038', '#26211f', '#7b6d60']        # wombat palette (aadi refs)

def build(F=None, outside=None, sink_at=None, bx=-14.5):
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

    # mossy burrow mounds like aadi's photo (refs/aadi/visual_v3/burrow_ref_v3.png, 2026-12-04 8:36 PM): a low earth hump with a
    # grey-green lichen crust and bright moss patches, an arched hole flush in its front with a flat dirt floor (no ring), a worn
    # red-dirt apron in front. The hero door is at BX, BY; more of them across her land (BURROWS).
    BX, BY = bx, YC + 2.4
    HR, HZ, MOUTH = 0.27, 0.3, 0.47                              # hole radius/centre height (aadi v4 note 19: snug round her butt); the mouth is at y = BY - MOUTH
    BURROWS = [(BX, BY, 1.0, 0.0), (-10.6, YC + 4.2, 0.85, 0.5), (-19.2, YC + 3.6, 0.9, -0.4), (-16.8, YC + 6.8, 0.8, 0.25), (-12.2, YC + 8.0, 0.75, -0.2)]
    HERO = None
    for i, (x, y, s, rz) in enumerate(BURROWS):
        r_ = mossy_burrow(x, y, s, rz, HR, HZ, MOUTH, deep=(i == 0), tag='' if i == 0 else str(i))
        if i == 0: HERO = r_

    return dict(W=W, YC=YC, FY=FY, mound=mound, BX=BX, BY=BY, HR=HR, HZ=HZ, MOUTH=MOUTH, BURROWS=BURROWS, HERO=HERO, HOLES=((-0.3, 2.5, 1.0), (1.1, 3.5, 0.85), (-1.2, 4.3, 0.9)))


def mossy_burrow(x, y, s, rz, HR, HZ, MOUTH, deep=False, tag=''):
    """one burrow mound (aadi's photo). Built at the origin facing -y, then moved/rotated; deep=True: a long level tunnel
    (she plugs it and the camera looks in from inside)"""
    from mathutils import Matrix, Vector
    CRUST = common.toon('moss_crust', '#6f7d5e'); MOSS = common.toon('moss_bright', '#7fae48'); SOIL = common.toon('hole_soil', '#3a2419')
    DRT = common.toon('mound_dirt', '#c57a52'); FLOOR = common.toon('hole_floor', '#5a3424')
    look.speckle(CRUST, scale=9.0, dark=(0.8, 0.82, 0.78), light=(1.12, 1.12, 1.06)) if not CRUST.get('_sp') else None; CRUST['_sp'] = 1
    nm = 'bmound' + tag
    hy, hry = (0.75, 1.55) if deep else (0.35, 1.05)
    hump = common.prim('uv_sphere', nm, (0, hy, -0.25), (1.3, hry, 1.05), CRUST, segments=64, ring_count=32)
    common.disp(hump, 0.05, 0.22)
    L = 2.3 if deep else 1.2                                         # tunnel length from the mouth inwards
    import bmesh
    bm = bmesh.new(); prof = [(-HR, -0.3), (-HR, HZ)] + [(HR * math.cos(math.pi - math.pi * k / 16), HZ + HR * math.sin(math.pi - math.pi * k / 16)) for k in range(1, 16)] + [(HR, HZ), (HR, -0.3)]
    y0, y1 = -MOUTH - 0.5, -MOUTH + L
    f0 = [bm.verts.new((px_, y0, pz_)) for px_, pz_ in prof]; f1 = [bm.verts.new((px_, y1, pz_)) for px_, pz_ in prof]
    bm.faces.new(f0); bm.faces.new(list(reversed(f1)))
    for k in range(len(prof)): bm.faces.new((f0[k], f1[k], f1[(k + 1) % len(prof)], f0[(k + 1) % len(prof)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mc = bpy.data.meshes.new('bcut'); bm.to_mesh(mc); bm.free(); mc.materials.append(SOIL)
    cut = bpy.data.objects.new('bcut', mc); bpy.context.scene.collection.objects.link(cut)
    bo = hump.modifiers.new('bore', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'; bo.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(hump.evaluated_get(dg))
    hump.modifiers.clear(); hump.data = me; bpy.data.objects.remove(cut)
    common.outline(hump, 0.006)
    parts = [hump]
    # bright moss patches on the flanks and lower front (they hug the hump: flattened blobs pushed into its surface)
    rnd = random.Random(31 + len(tag))
    for k in range(9):
        a = rnd.uniform(-2.6, 2.6) + (math.pi if k % 3 == 0 else 0)
        px, py = 1.1 * math.sin(a), hy - 0.85 * hry * math.cos(a)
        if abs(px) < 0.45 and py < 0: continue                        # keep the hole and its rim clear
        p = common.prim('uv_sphere', 'mosspatch', (px, py, rnd.uniform(0.05, 0.35)), (rnd.uniform(0.25, 0.4), rnd.uniform(0.2, 0.32), 0.12), MOSS, segments=32, ring_count=16)
        common.disp(p, 0.03, 0.1); parts.append(p)
    back = common.prim('uv_sphere', 'bmouth', (0, -MOUTH + L, HZ - 0.05), (HR * 1.05, 0.06, HR * 1.1), SOIL, segments=32, ring_count=16)   # dark end of the hole
    fl = common.box('bfloor', -HR, HR, -MOUTH - 0.05, -MOUTH + L, -0.04, 0.004, [FLOOR])     # packed dirt floor running into the hole
    apron = common.prim('uv_sphere', 'bapron', (0, -MOUTH - 0.55, -0.035), (0.62, 0.62, 0.06), DRT, segments=32, ring_count=12)    # worn dirt kicked out of the door
    common.disp(apron, 0.015, 0.1); parts += [back, fl, apron]
    for k in range(4):                                                # grass tussocks on top and at the back corners (never in front)
        a = [(-0.75, 0.75), (0.8, 0.6), (-0.2, 1.05), (0.4, 0.95)][k]
        for j in range(9):
            b_ = common.prim('cone', 'tussock', (a[0] + 0.05 * math.cos(j), hy + (a[1] - 0.35) * hry, 0.5 + 0.15 * (k > 1)), (0.012, 0.012, 0.14 + 0.04 * (j % 3)), common.toon('tussock', '#a9b46a'),
                             rot=(0.35 * math.cos(j * 1.7), 0.35 * math.sin(j * 1.7), 0), vertices=5)
            parts.append(b_)
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1))
    bpy.context.view_layer.update()
    for o in parts:
        o.matrix_world = M @ o.matrix_world; o['kind'] = 'set'
    return dict(hump=hump, dress=[o for o in parts if o.name.startswith(('mosspatch', 'tussock'))])
