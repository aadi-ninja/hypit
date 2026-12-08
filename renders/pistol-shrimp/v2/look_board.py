# Look board v1 (Lockopia rebuild): blender -b --factory-startup --python look_board.py -- OUT scene=day|cut|night [res=1080] [only=L01,..]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 1080)); SCENE = OPT.get('scene', 'day')
bpy.ops.wm.read_factory_settings(use_empty=True)
import toon2, reef, cast
from mathutils import Vector
toon2.render_setup(res=(RES, RES * 16 // 9), samples=int(OPT.get('samples', 16))); sc = bpy.context.scene
reef.water_world(); reef.sun(); setc = reef.build(cut=(SCENE == 'cut'))
castc = bpy.data.collections.new('cast'); sc.collection.children.link(castc)
F = 12; sc.frame_set(1)
sr, sa, sm = cast.load_shrimp('shrimp', castc)
gr, ga, gm = cast.load_goby('goby', castc)
er, ea, em = cast.load_eel('eel', castc)
cast.play(ga, 'goby_GLTF_created_0', 1)
SH = []
def turn(root, deg): root.rotation_euler[2] += math.radians(deg)
def far(*roots):
    for r in roots: r.location = (5, 5, -5)
if SCENE == 'day':
    # shrimp at the door facing the camera side (-y), goby on the crater rim, eel gliding in behind
    turn(sr, 90 + 25); cast.shrimp_pose(sa, claw_raise=1, step=0.25, feel=1)
    turn(gr, float(OPT.get('goby_turn', 0))); turn(er, -30); cast.play(ea, '04_Move_Slow', 1)
    sc.frame_set(F)
    cast.settle(sr, [sm], (0.03, -0.045), reef.G(0.03, -0.045))
    cast.settle(gr, gm, (-0.012, 0.03), reef.G(-0.012, 0.03), 0.0)
    cast.settle(er, em, (0.12, 0.42), reef.G(0.12, 0.42)); cast.aim_eel(er, ea, em, (0.0, 0.0)); cast.settle(er, em, (0.12, 0.42), reef.G(0.12, 0.42))
    SH.append(('L01_map', [sm] + gm, dict(az=-70, el=45, fill=0.42, lens=30)))
    SH.append(('L02_shrimp_hero', [sm], dict(az=-15, el=12, fill=1.25, lens=45, hide=gm)))
    SH.append(('L03_goby_door', gm, dict(az=-100, el=14, fill=0.9, lens=45, offset=(0.0, 0.0, -0.004), hide=em)))
    # eel: head + eye side-on, close (checker: never a headless noodle)
    bpy.context.view_layer.update(); hb = ea.pose.bones['head_101']; HM = ea.matrix_world @ hb.matrix
    hpos = HM.to_translation(); hd = (HM.to_3x3() @ Vector((0, 1, 0))); ang = math.degrees(math.atan2(hd.y, hd.x))
    az_e = ang - 90 if math.sin(math.radians(ang - 90)) < 0 else ang + 90
    lo, hi = cast.bbox(em); size = max(hi - lo)
    SH.append(('L04_eel', em, dict(az=az_e, el=10, fill=size / 0.14, lens=40, offset=tuple(hpos - (lo + hi) / 2 - hd.normalized() * 0.025), hide=gm)))
    # goby face close-up (eye + fins), front 3/4
    gh = ga.matrix_world @ ga.pose.bones['spine.006_10'].head; lo, hi = cast.bbox(gm); size = max(hi - lo)
    SH.append(('L09_goby_face', gm, dict(az=-140, el=10, fill=size / 0.06, lens=50, offset=tuple(gh - (lo + hi) / 2), hide=em)))
elif SCENE == 'cock':
    turn(sr, 90); cast.shrimp_pose(sa, cock=1.0, claw_raise=1.0, step=0.0, feel=0.5); far(gr, er); sc.frame_set(F)
    cast.settle(sr, [sm], (0.10, -0.12), reef.G(0.10, -0.12))
    SH.append(('L05_claw_cocked', [sm], dict(az=170, el=14, fill=0.9, lens=50, offset=(0.0, 0.008, 0.0))))
    bpy.context.view_layer.update(); cp = sa.matrix_world @ sa.pose.bones['bigpalm'].tail; lo, hi = cast.bbox([sm]); size = max(hi - lo)
    SH.append(('L08_claw_close', [sm], dict(az=150, el=12, fill=size / 0.035, lens=50, offset=tuple(cp - (lo + hi) / 2))))
elif SCENE == 'cut':
    cast.shrimp_pose(sa, step=0.4, feel=1, claw_raise=1); far(er)
    sr.rotation_euler[1] += math.radians(-12)     # nose down along the sloping tunnel floor
    from mathutils import Matrix
    gr.matrix_world = Matrix.Rotation(math.radians(90), 4, 'Y') @ gr.matrix_world     # head up in the shaft
    sc.frame_set(F)
    cast.settle(sr, [sm], (-0.085, 0.012), -0.112)
    gr.scale = tuple(v * 0.85 for v in gr.scale)   # cutaway cheat so the goby fits the shaft
    cast.settle(gr, gm, (-0.002, 0.013), -0.075)
    SH.append(('L06_cutaway', [sm] + gm, dict(az=-90, el=4, fill=0.85, lens=40, offset=(0.02, 0.0, 0.0))))
elif SCENE == 'night':
    reef.night(); turn(er, 60); cast.play(ea, '04_Move_Slow', 1); far(sr, gr); sc.frame_set(F)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.034, location=(0, 0, reef.mound(0, 0) - 0.010))
    cap = bpy.context.object; cap.name = 'sealplug'; cap.scale = (1, 1, 1.15); bpy.ops.object.shade_smooth()
    cap.data.materials.append(cast._toon_mat('sealplug', (0.70, 0.55, 0.38), shadow=(0.55, 0.52, 0.72), spots=(60, 0.22, (0.90, 0.82, 0.70))))   # packed rubble grit
    for c in list(cap.users_collection): c.objects.unlink(cap)
    castc.objects.link(cap); bpy.data.objects['door'].hide_render = True
    import random as _r; rr = _r.Random(5)
    for i in range(34):   # grit pushed up the plug: inked pebbles so the dome reads as packed rubble, not a flat patch
        a = i * 2.39996 + rr.uniform(-0.2, 0.2); d = 0.031 * math.sqrt((i + 0.5) / 34)
        x, y = math.cos(a) * d, math.sin(a) * d; z = reef.mound(0, 0) - 0.010 + 0.039 * math.sqrt(max(0, 1 - (d / 0.034) ** 2))
        pb = reef.rock((x, y, z), rr.uniform(0.0022, 0.0045), 300 + i, [(0.86, 0.78, 0.66), (0.95, 0.90, 0.84), (0.74, 0.62, 0.50)][i % 3])
        for c in list(pb.users_collection): c.objects.unlink(pb)
        castc.objects.link(pb)
    cast.settle(er, em, (-0.3, 0.3), reef.G(-0.3, 0.3)); cast.aim_eel(er, ea, em, (0.0, 0.0))
    h = cast.head_pos(ea); er.location.x += -0.045 - h.x; er.location.y += 0.045 - h.y; bpy.context.view_layer.update()
    SH.append(('L07_night_door', [cap], dict(az=-75, el=16, fill=0.55, lens=40, offset=(-0.02, 0.02, 0.012))))
toon2.ink(setc, thickness=max(1, round(2 * RES / 1080)), crease_deg=120, name='ink_set')
toon2.ink(castc, thickness=max(2, round(3 * RES / 1080)), crease_deg=None, name='ink_cast')
reef.water_fade(start=1.2, depth=14.0, amount=0.65)
if SCENE == 'night':
    reef.night_grade()
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.002; cd.clip_end = 60; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
if OPT.get("probe"): exec(open(OPT["probe"]).read())
ONLY = OPT['only'].split(',') if 'only' in OPT else None
for k, subj, kw in SH:
    if ONLY and k[:3] not in ONLY: continue
    kw = dict(kw); hid = kw.pop('hide', [])
    for o in hid: o.hide_render = True
    sc.frame_set(F); cast.frame(cam, subj, **kw)
    sc.render.filepath = os.path.join(OUT, k + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', k, flush=True)
    for o in hid: o.hide_render = False
