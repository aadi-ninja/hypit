import bpy, sys, math
sys.path.insert(0, '/tmp/claude-0/v3')
from lib3 import *
from rig import *
from mathutils import Vector
exec(open('/tmp/claude-0/v3/build_beaver.py').read().split("if __name__")[0])
exec(open('/tmp/claude-0/v3/build_wolf.py').read())
def decimate(o, r):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = r
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0); bpy.ops.object.modifier_apply(modifier='dec')
FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = scene_setup(res=(960, 540), samples=8, sky='#cdeeff'); sc.render.fps = FPS
prim('plane', 'ground', (0, 0, 0), (8, 8, 1), toon('ground', '#9fd16b'))
# stripes on ground to judge sliding
for i in range(-12, 13):
    prim('plane', 'mark', (i * 0.3, 0, 0.001), (0.01, 4, 1), toon('mark', '#7fb552'))
def rig_wolf():
    P = make_wolf(); body = P[0]; decimate(body, 0.35)
    B = [('hips', (-0.28, 0, 0.62), (0.02, 0, 0.62), None), ('chest', (0.02, 0, 0.62), (0.38, 0, 0.64), 'hips'),
         ('neck', (0.38, 0, 0.66), (0.58, 0, 0.82), 'chest'), ('head', (0.58, 0, 0.82), (0.84, 0, 0.79), 'neck'),
         ('tail1', (-0.42, 0, 0.66), (-0.55, 0, 0.52), 'hips'), ('tail2', (-0.55, 0, 0.52), (-0.72, 0, 0.30), 'tail1')]
    L = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        y = 0.10 * s
        B += [('fu' + sd, (0.33, y, 0.60), (0.31, y, 0.33), 'chest'), ('fl' + sd, (0.31, y, 0.33), (0.35, y, 0.07), 'fu' + sd), ('fp' + sd, (0.35, y, 0.07), (0.41, y, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.27, y, 0.60), (-0.22, y, 0.40), 'hips'), ('hl' + sd, (-0.22, y, 0.40), (-0.36, y, 0.20), 'hu' + sd),
              ('hm' + sd, (-0.36, y, 0.20), (-0.33, y, 0.05), 'hl' + sd), ('hp' + sd, (-0.33, y, 0.05), (-0.27, y, 0.02), 'hm' + sd)]
        L += [('F' + sd, 'fl' + sd, 2, (0.35, y, 0.07), (0.0, y, 0.33)), ('H' + sd, 'hl' + sd, 2, (-0.36, y, 0.20), (0.3, y, 0.40))]
    ao, tg = build_rig('wolf', [body], B, L, [(o, 'head') for o in P[1:]])
    return ao, tg
def rig_beaver(name='beaver', tag='beaver', hs=1.0):
    P = make_beaver(name, tag=tag, hs=hs); body, tail = P[0], P[1]; decimate(body, 0.4)
    B = [('hips', (-0.22, 0, 0.20), (0.02, 0, 0.19), None), ('chest', (0.02, 0, 0.19), (0.20, 0, 0.19), 'hips'),
         ('head', (0.22, 0, 0.20), (0.20 + 0.26 * hs, 0, 0.19), 'chest'), ('tail', (-0.30, 0, 0.14), (-0.66, 0, 0.05), 'hips')]
    L = []
    for s, sd in ((1, 'L'), (-1, 'R')):
        yf, yh = 0.09 * s, 0.14 * s
        B += [('fu' + sd, (0.15, yf, 0.15), (0.18, yf, 0.08), 'chest'), ('fl' + sd, (0.18, yf, 0.08), (0.20, yf, 0.035), 'fu' + sd), ('fh' + sd, (0.20, yf, 0.035), (0.25, yf, 0.02), 'fl' + sd),
              ('hu' + sd, (-0.14, yh, 0.16), (-0.09, yh, 0.085), 'hips'), ('hl' + sd, (-0.09, yh, 0.085), (-0.06, yh, 0.03), 'hu' + sd), ('hf' + sd, (-0.06, yh, 0.03), (0.08, yh, 0.012), 'hl' + sd)]
        L += [('F' + sd, 'fl' + sd, 2, (0.20, yf, 0.035), (-0.1, yf, 0.10)), ('H' + sd, 'hl' + sd, 2, (-0.06, yh, 0.03), (0.2, yh, 0.10))]
    ao, tg = build_rig(name, [body], B, L, [(tail, 'tail')] + [(o, 'head') for o in P[2:]])
    return ao, tg
wa, wt = rig_wolf(); ba, bt = rig_beaver()
def flat_feet(ao, names):   # paws keep their rest angle so toes never dig into the ground
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for b in ao.data.edit_bones:
        if b.name[:-1] in names: b.use_inherit_rotation = False
    bpy.ops.object.mode_set(mode='OBJECT')
flat_feet(wa, ('fp', 'hp')); flat_feet(ba, ('fh', 'hf'))
N = 90; frames = range(1, N + 1)
WALK = {'HL': 0.0, 'FL': 0.25, 'HR': 0.5, 'FR': 0.75}
gait(wa, wt, lambda t: (Vector((-1.6 + 0.55 * t, 0.7, 0.004 + 0.012 * math.sin(t * 12))), 0.0), FPS, frames, stride=0.72, duty=0.62, phases=WALK, lift=0.06, clear=0.004)
gait(ba, bt, lambda t: (Vector((1.0 + 0.30 * t, 0.7, 0.011 + 0.006 * math.sin(t * 20))), 0.0), FPS, frames, stride=0.24, duty=0.62, phases=WALK, lift=0.03, clear=0.011)
sc.frame_start, sc.frame_end = 1, N
co, t = camera((0, 0, 0), (-0.4, 0.7, 0.3), lens=30)
for f in (1, N):   # camera glides with the pair so both stay in frame
    tt_ = (f - 1) / FPS; x = -0.4 + 0.43 * tt_
    co.location = (x, -3.9, 1.0); co.keyframe_insert('location', frame=f); t.location = (x, 0.7, 0.3); t.keyframe_insert('location', frame=f)
for ob in (co, t):
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
key_outlines(frames)
sc.render.filepath = '/tmp/claude-0/v3/walk/f_'; sc.render.image_settings.file_format = 'PNG'
bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/v3/walktest.blend')
