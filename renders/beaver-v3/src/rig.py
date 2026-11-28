# armature + automatic weights + IK legs + distance-driven gait (planted feet)
import bpy, math
USE_POLE = False
from mathutils import Vector, Matrix
def build_rig(name, mesh_objs, bones, legs, attach):
    """bones: list of (bname, head, tail, parent). legs: list of (leg_name, ik_bone, chain, foot_point, pole_point).
    attach: list of (obj, bone) to parent rigidly."""
    sc = bpy.context.scene
    arm = bpy.data.armatures.new(name + '_arm'); ao = bpy.data.objects.new(name + '_rig', arm); sc.collection.objects.link(ao)
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for (b, h, t, p) in bones:
        eb = arm.edit_bones.new(b); eb.head = h; eb.tail = t
        if p: eb.parent = arm.edit_bones[p]; eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in arm.bones:
        b.use_deform = not b.name.startswith('ctl')
    # skin with automatic weights
    for mo in mesh_objs:
        bpy.ops.object.select_all(action='DESELECT'); mo.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for (o, b) in attach:
        mw = o.matrix_world.copy(); o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = b
        o.matrix_world = mw
    targets = {}
    for (ln, ikb, chain, foot, pole) in legs:
        tg = bpy.data.objects.new(name + '_ik_' + ln, None); sc.collection.objects.link(tg); tg.location = foot; tg.empty_display_size = 0.03
        pl = bpy.data.objects.new(name + '_pole_' + ln, None); sc.collection.objects.link(pl); pl.location = pole; pl.parent = ao
        pb = ao.pose.bones[ikb]; c = pb.constraints.new('IK'); c.target = tg; c.chain_count = chain
        if pole is not None and USE_POLE: c.pole_target = pl; c.pole_angle = math.radians(-90)
        targets[ln] = (tg, Vector(foot))
    return ao, targets

def gait(ao, targets, path, fps, frames, stride, duty, phases, lift, body_bob=0.0, body_bone=None, extra=None, clear=0.0):
    """path(t) -> (pos Vector, heading rad, speed_scale). Feet: world-planted during stance."""
    dist = 0.0; prev = None
    rest = {k: (v[1].copy()) for k, v in targets.items()}   # rest foot pos in rig space
    plant = {}
    for f in frames:
        t = (f - 1) / fps
        pos, head = path(t)
        if prev is not None: dist += (pos - prev).length
        prev = pos.copy()
        ao.location = pos; ao.rotation_euler = (0, 0, head); ao.keyframe_insert('location', frame=f); ao.keyframe_insert('rotation_euler', frame=f)
        R = Matrix.Rotation(head, 3, 'Z')
        moving = True
        for ln, (tg, _) in targets.items():
            u = (dist / stride + phases[ln]) % 1.0
            r = rest[ln]
            D = duty * stride
            if u < duty:
                off = D / 2 - (u / duty) * D; up = 0.0
            else:
                s = (u - duty) / (1 - duty); off = -D / 2 + s * D; up = lift * math.sin(math.pi * s)
            local = Vector((r.x + off, r.y, r.z + up))
            w = pos + R @ local; w.z = r.z + up + clear          # feet stay on the ground, ignore body bob
            tg.location = w; tg.keyframe_insert('location', frame=f)
        if body_bone:
            pb = ao.pose.bones[body_bone]; pb.location = (0, body_bob * math.sin(4 * math.pi * dist / stride), 0)
            pb.keyframe_insert('location', frame=f)
        if extra: extra(f, t, dist)
