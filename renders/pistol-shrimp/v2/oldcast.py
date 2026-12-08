"""aadi 8 Dec 12:32 PM IST: use the OLD (approved look board / animatic) characters, slightly modified, in the new Lockopia set.
Builds them with film/rig.py (units = cm) and hangs each under a world empty scaled 0.01, so the new metre scene can
place them with cast.settle / turn. Returns (world_root, mesh_list, R) like cast.load_*."""
import bpy, os, sys, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'film')); sys.path.insert(0, os.path.join(HERE, '..', 'look'))
import rig
import reef

def _adopt(before, coll):
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)
    return new

def _world(name, coll):
    w = bpy.data.objects.new(name + '_w', None); coll.objects.link(w); w.scale = (0.01,) * 3; return w

def _meshes(objs):
    return [o for o in objs if o.type == 'MESH' and not o.hide_render]

def load_shrimp(name='shrimp', coll=None):
    coll = coll or bpy.context.scene.collection; before = set(bpy.data.objects)
    R = rig.shrimp(name); w = _world(name, coll); R['root'].parent = w
    _adopt(before, coll)
    return w, R, _meshes(R['objs'])

def shrimp_pose(R, cock=0.0, step=0.0, feel=0.0, **_):
    rig.shrimp_pose(R, claw=95 * cock, legs=step * 6.283, ant=(10 * feel, 4 * feel), leftbig=False)

def load_goby(name='goby', coll=None):
    coll = coll or bpy.context.scene.collection; before = set(bpy.data.objects)
    G = rig.goby(name); w = _world(name, coll); G['root'].parent = w
    _adopt(before, coll)
    return w, G, _meshes(G['objs'])

def load_eel(pts_m, name='eel', coll=None, lift=0.012):
    """pts_m: [(x, y)] in metres, tail -> head. The eel lies on the sand along it, head at the last point."""
    coll = coll or bpy.context.scene.collection; before = set(bpy.data.objects)
    pts = [(x * 100, y * 100, (reef.G(x, y) + lift) * 100) for x, y in pts_m]
    cu = rig.path_curve(name + '_path', pts)
    E = rig.eel(name, cu, length=80.0)
    w = _world(name, coll); E['root'].parent = w; cu.parent = w
    _adopt(before, coll)
    L = sum((Vector(pts[i + 1]) - Vector(pts[i])).length for i in range(len(pts) - 1))
    rig.eel_pose(E, slide=L - 5.0)
    return w, E, _meshes(E['objs'])

def eel_head(E):
    """world position + heading of the eel head (from its eye objects)"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in E['objs']:
        if 'eye' in o.name and o.type == 'MESH':
            e = o.evaluated_get(dg); me = e.to_mesh(); P += [o.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
    c = sum(P, Vector()) / len(P)
    cu = E['curve']; sp = cu.data.splines[0].bezier_points
    a = cu.matrix_world @ sp[-2].co; b = cu.matrix_world @ sp[-1].co
    return c, (b - a).normalized()
