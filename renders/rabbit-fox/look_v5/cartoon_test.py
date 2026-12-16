import bpy,sys,os,math
sys.path.insert(0,'/home/user/hypit/renders/rabbit-fox/look_v5')
import models, toon2
from mathutils import Vector
from collections import Counter
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
chars=bpy.data.collections.new('chars'); sc.collection.children.link(chars)
fr,fa,fm=models.load_fox(chars)
for o in bpy.data.objects:
    if o.animation_data: o['_a']=o.animation_data.action.name if o.animation_data.action else ''; o.animation_data.action=None
sc.frame_set(0)
print('fox', Counter(models.cartoon_paint(fm[0], models.fox_zone, models.FOX_PAL)))
for o in bpy.data.objects:
    if o.get('_a'): o.animation_data.action=bpy.data.actions[o['_a']]
sc.frame_set(int(os.environ.get('FF',900))); models.fit(fr,fm,1.0)
rr,ra,rm=models.load_rabbit(chars)
_ra=ra.animation_data.action; ra.animation_data.action=None
print('rab', Counter(models.cartoon_paint(rm[0], models.rabbit_zone, models.RAB_PAL)))
ra.animation_data.action=_ra
models.rabbit_pose(ra, models.RABBIT_SIT); models.fit(rr,rm,0.42); models.turn(rr,math.radians(90)); models.ground(rr,rm); rr.location.x+=1.6
for m in fm+rm:
    sd=m.modifiers.new('sub','SUBSURF'); sd.levels=1; sd.render_levels=1
    for mt in m.data.materials: toon2.toonify(mt, shadow_tint=(0.72,0.6,0.7), mid=0.9, light=1.04, cuts=(0.3,0.31), sat=1.0, val=1.0)
toon2.render_setup(res=(int(os.environ.get('RES',500)),)*2, samples=16, sky_col=(0.66,0.82,0.95)); toon2.hard_sun(rot=(math.radians(50),0,math.radians(-30)))
bpy.ops.mesh.primitive_plane_add(size=20); g=bpy.context.object
gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.3,0.6,0.12,1); toon2.toonify(gm); g.data.materials.append(gm)
gp=toon2.ink(chars, thickness=3); la=gp.grease_pencil_modifiers[0]; la.silhouette_filtering='INDIVIDUAL'; la.use_crease=False
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
def shoot(n,t,d,lens=50):
    t=Vector(t); d=Vector(d); cam.location=t+d; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    sc.render.filepath=f'/tmp/cart/{n}.png'; bpy.ops.render.render(write_still=True)
lo,hi=models.bbox(fm); c=(lo+hi)/2; shoot('fox_side',c,(0.15,-2.4,0.35))
hd=fa.matrix_world@fa.pose.bones['Bip01_Head_022'].head; shoot('fox_face',hd,(0.55,-0.5,0.12),70)
lo,hi=models.bbox(rm); c=(lo+hi)/2; shoot('rab_side',c,(0.1,-1.1,0.2))
hd=ra.matrix_world@ra.pose.bones['Head_M_020'].head; shoot('rab_face',hd,(0.35,-0.35,0.08),70)
