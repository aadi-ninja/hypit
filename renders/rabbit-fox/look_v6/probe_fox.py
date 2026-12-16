import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['EYES'] = '0'
import chars6, models
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
root, arm, meshes = models.load_fox()
W = arm.matrix_world; P = arm.pose.bones
for f in range(0, 1035, 6):
    sc.frame_set(f)
    h = W @ P['Bip01_Head_022'].head; pel = W @ P['Bip01_Pelvis_01'].head if 'Bip01_Pelvis_01' in P else None
    nub = W @ P['Bip01_HeadNub_026'].head
    print('PF', f, round(h.z, 3), round(nub.z, 3), round(pel.z, 3) if pel else '', round(nub.x - h.x, 3))
