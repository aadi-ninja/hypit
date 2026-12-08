"""hand poses on the real camel rig (no clip has them): couch (kneel on chest + knee pads), drink (legs straight, neck curved
down), reach (neck up to a branch). Angles are applied in armature space about the camel's side axis (X), parent to child."""
import bpy, math
from mathutils import Matrix, Vector

def _rot(arm, name, deg, axis='X'):
    pb = arm.pose.bones[name]; bpy.context.view_layer.update()
    h = pb.head.copy()
    R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h)
    pb.matrix = R @ pb.matrix; bpy.context.view_layer.update()

def clear(arm):
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)

NECK = ['Neck.001_00', 'Neck.002_013', 'Neck.003_014', 'Neck.004_015', 'Neck.005_016', 'Neck.006_017']

def neck(arm, degs, head=0.0):
    """-deg bends the neck DOWN (toward the ground, forward = +y)"""
    for n, d in zip(NECK, degs):
        if d: _rot(arm, n, d)
    if head: _rot(arm, 'Head_018', head)

def drink(arm):
    neck(arm, (-48, -30, -18, -8, 8, 16), head=30)

def reach(arm):
    neck(arm, (14, 10, 6, 0, 0, 0), head=-8)

def couch(arm, P=None):
    """camel lying couched: front legs folded at the knee under the chest, hind legs folded under the belly"""
    P = P or {}
    f1, f2, b1, b2 = P.get('f1', 70), P.get('f2', -165), P.get('b1', -60), P.get('b2', 150)
    for s in ('L_05', 'R_010'): _rot(arm, 'FrontLeg.001_' + s, f1)
    for s in ('L_06', 'R_011'): _rot(arm, 'FrontLeg.002_' + s, f2)
    for s in ('L_060', 'R_064'): _rot(arm, 'BackLeg.001_' + s, b1)
    for s in ('L_061', 'R_065'): _rot(arm, 'BackLeg.002_' + s, b2)
