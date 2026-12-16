# aadi 2026-12-03 notes (refs: /mnt/project-files/wombat/refs/aadi/burrow_ref.png):
#  - "i dont like how the screen is split even before the wombat is going inside its house": a solid ground slab with grass
#    covers the cut face whenever the story is outside; it sinks away (the cutaway opens) just after she goes in.
#  - "wombat burrow looks more like the image i shared": a mossy earth mound over the tunnel mouth, a thick mossy rim
#    round a dark hole, bare red-brown dirt ramp in front (the open door ramp the dingo stands in).
import bpy, bmesh, math
from mathutils import Vector, Matrix
import common, prairie

def _grid(name, x0, x1, y0, y1, n, fz, mat, col=None):
    bm = bmesh.new(); nx, ny = n
    V = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx + 1):
        for j in range(ny + 1): v = V[i][j]; v.co.z = fz(v.co.x, v.co.y)
    for i in range(nx):
        for j in range(ny): bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); o['kind'] = 'set'; return o

def _split(o, FY):
    """split an object at the cut plane y = FY: returns (front part y < FY, back part y >= FY)"""
    me2 = o.data.copy(); o2 = o.copy(); o2.data = me2; o.users_collection[0].objects.link(o2); o2.name = o.name + '_front'
    for ob, keep_front in ((o2, True), (o, False)):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        pl = ob.matrix_world.inverted() @ Vector((0, FY, 0)); nrm = (ob.matrix_world.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=pl, plane_no=nrm, clear_outer=keep_front, clear_inner=not keep_front)
        bm.to_mesh(ob.data); bm.free()
    return o2, o

def front_slab(W, F, windows, sink_at, col=None):
    """ground continuing in front of the cut face (y < FY), with grass; visible in the outdoor windows. At sink_at it sinks
    away in 0.45 s so the cutaway opens once she is inside. Returns the objects (so look passes can reach them)."""
    FY = W['FY']; G = W['ground']
    floor = bpy.data.materials.get('wood_floor')
    def fz(x, y):                                    # meet the ground behind the cut (z 0) at the seam, else a thin step line showed
        zg = G(x, min(y, FY - 0.01))
        if zg > -0.06 and y > FY - 0.3: zg += (0.0 - zg) * min(1.0, (y - (FY - 0.3)) / 0.3)
        return zg + 0.002
    slab = _grid('front_ground', -22.0, 9.0, -16.0, FY + 0.004, (62, 40), fz, floor, col)
    prairie.GRASS_COLS[:] = ['#a3a868', '#b2b276', '#959b5c']
    g1 = prairie.build('tallgrass', x0=-20, x1=8, y0=FY - 2.2, y1=FY - 0.05, z=0.0, height=0.3, density=6, seed=41, clip=(-0.6, FY - 0.3, 0.55), col=col)
    g2 = prairie.build('tallgrass', x0=-20, x1=8, y0=-9.0, y1=FY - 2.2, z=0.0, height=0.34, density=1.6, seed=42, col=col)
    objs = [slab, g1, g2]
    for o in objs:
        common.vis(o, 1, False)
        for a, b in windows: common.vis(o, F(a), True); common.vis(o, F(b), False)
        o.location.z = 0.0; o.keyframe_insert('location', index=2, frame=1)
        for a, b in windows:
            o.location.z = 0.0; o.keyframe_insert('location', index=2, frame=F(a))
        if sink_at:
            o.location.z = 0.0; o.keyframe_insert('location', index=2, frame=F(sink_at))
            o.location.z = -1.6; o.keyframe_insert('location', index=2, frame=F(sink_at + 0.45))
            for a, b in windows:
                if a > sink_at:                     # hold flat for the whole window (the keys used to ease it slowly down: a seam line showed)
                    o.location.z = -1.6; o.keyframe_insert('location', index=2, frame=F(a) - 1); o.location.z = 0.0; o.keyframe_insert('location', index=2, frame=F(a))
                    o.keyframe_insert('location', index=2, frame=F(b)); o.location.z = -1.6; o.keyframe_insert('location', index=2, frame=F(b) + 1)
    return objs

def mound(W, F, windows, col=None):
    """mossy mound over the tunnel mouth (like aadi's photo). The near half (y < FY) shows only in the outdoor windows,
    the far half always (it is the hill the cutaway is cut through)."""
    FY, YC, R = W['FY'], W['YC'], W['R']; TF = W['tunnel_floor']
    hx = 0.42                                                    # the hole: where the tunnel roof meets the ground
    hz = TF(hx) + R; a0 = Vector((hx - 0.6, YC, TF(hx - 0.6) + R)); a1 = Vector((hx + 0.9, YC, TF(hx + 0.9) + R))
    moss = common.toon('moss', '#86a35a'); moss_d = common.toon('moss_dark', '#55703a'); dirt = common.toon('burrow_dirt', '#a8664a')
    m = common.prim('uv_sphere', 'mound', (hx + 0.55, YC + 0.12, -0.1), (0.72, 0.7, 0.5), moss, segments=48, ring_count=24, col=col)   # taller hump, like the photo
    common.disp(m, 0.06, 0.14)
    # bore the tunnel through it (evaluated boolean, applied by hand)
    cut = common.prim('cylinder', 'mound_cutter', tuple((a0 + a1) / 2), (R * 1.02, R * 1.02, (a1 - a0).length / 2 + 0.2), moss, vertices=40, col=col)
    cut.rotation_euler = (a1 - a0).to_track_quat('Z', 'Y').to_euler()
    bo = m.modifiers.new('bore', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(m.evaluated_get(dg))
    m.modifiers.remove(bo); m.data = me; bpy.data.objects.remove(cut)
    # drop everything below the ground (a sliver of the sphere was left lying in the open door pit)
    bm = bmesh.new(); bm.from_mesh(m.data); mw = m.matrix_world
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).z < -0.035], context='VERTS'); bm.to_mesh(m.data); bm.free()
    # (no separate rim torus: in the siege it stood between the camera and her rump; the mound itself frames the hole)
    common.outline(m, 0.006); m['kind'] = 'set'
    common.vis(m, 1, False)                                  # the whole mound shows only while outside (the cutaway shots go inside it)
    for a, b in windows: common.vis(m, F(a), True); common.vis(m, F(b), False)
    return m
