import bpy, sys, math
sys.path.insert(0, '/tmp/claude-0/v3')
from lib3 import *
exec(open('/tmp/claude-0/v3/build_beaver.py').read().split("if __name__")[0])
exec(open('/tmp/claude-0/v3/build_wolf.py').read())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = scene_setup(res=(1600, 900), samples=16, sky='#cdeeff')
prim('plane', 'ground', (0, 0, 0), (400, 400, 1), toon('ground', '#9fd16b'))
make_beaver()
k = make_beaver('kit', tag='kit', hs=1.3); kr = bpy.data.objects.new('kr', None); sc.collection.objects.link(kr)
for o in k: o.parent = kr
kr.scale = (0.45,) * 3; kr.location = (0.30, 0.40, 0)
w = make_wolf(); wr = bpy.data.objects.new('wr', None); sc.collection.objects.link(wr)
for o in w: o.parent = wr
wr.location = (0.1, 1.4, 0)
co, t = camera((0, 0, 0), (0.05, 0.75, 0.35), lens=40)
views = {'side': (0.1, -3.4, 0.75), 'front': (3.6, 0.75, 0.8), 'three_q': (2.5, -1.9, 1.1), 'back': (-3.4, 1.2, 0.9)}
import json
co['views'] = json.dumps(views)
for i, loc in enumerate(views.values()):
    co.location = loc; co.keyframe_insert('location', frame=i + 1)
for fc in co.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.frame_start, sc.frame_end = 1, 4
key_outlines([1, 2, 3, 4], px=4.0)
bpy.ops.wm.save_as_mainfile(filepath='/home/user/hypit/renders/beaver-v3/gate3/turnaround.blend')
