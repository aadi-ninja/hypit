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
import oldcast as OC
sr, sa, sm = OC.load_shrimp('shrimp', castc)          # sa = the rig dict R
gr, ga, gm = OC.load_goby('goby', castc)
er = ea = None; em = []
if SCENE == 'day':
    er, ea, em = OC.load_eel([(0.75, 1.0), (0.55, 0.75), (0.35, 0.72), (0.25, 0.5), (0.1, 0.38)], 'eel', castc)
elif SCENE == 'night':
    er, ea, em = OC.load_eel([(-0.85, 0.55), (-0.6, 0.3), (-0.35, 0.25), (-0.15, 0.08), (-0.045, 0.045)], 'eel', castc)
def clear_path(pts, r=0.05):
    """rocks must not pass through the eel"""
    if not pts: return
    seg = [Vector(pts[i]).lerp(Vector(pts[i + 1]), t / 10) for i in range(len(pts) - 1) for t in range(11)]
    for o in list(setc.objects):
        if o.name.startswith(('rubble', 'shell')) and min((Vector(o.location[:2]) - q).length for q in seg) < r: bpy.data.objects.remove(o, do_unlink=True)
EEL_PTS = {'day': [(0.75, 1.0), (0.55, 0.75), (0.35, 0.72), (0.25, 0.5), (0.1, 0.38)], 'night': [(-0.85, 0.55), (-0.6, 0.3), (-0.35, 0.25), (-0.15, 0.08), (-0.045, 0.045)]}
clear_path(EEL_PTS.get(SCENE))
SH = []
def turn(root, deg): root.rotation_euler[2] += math.radians(deg)
def far(*roots):
    for r in roots:
        if r: r.location = (5, 5, -5)
def head_shot(E):
    h, hd = OC.eel_head(E); ang = math.degrees(math.atan2(hd.y, hd.x))
    az = ang - 90 if math.sin(math.radians(ang - 90)) < 0 else ang + 90
    lo, hi = cast.bbox(em); return h, hd, az, lo, hi
if SCENE == 'day':
    turn(sr, 295); OC.shrimp_pose(sa, step=0.25, feel=1); turn(gr, 180); sc.frame_set(F)
    for o in list(setc.objects):   # C05: no rubble between the camera and the hero shrimp
        if o.name.startswith('rubble') and (Vector(o.location[:2]) - Vector((0.03, -0.045))).length < 0.16: bpy.data.objects.remove(o, do_unlink=True)
    cast.settle(sr, sm, (0.03, -0.045), reef.G(0.03, -0.045))
    cast.settle(gr, gm, (-0.012, 0.03), reef.G(-0.012, 0.03), 0.0)
    SH.append(('L01_map', sm + gm, dict(az=-70, el=45, fill=0.42, lens=30)))
    SH.append(('L02_shrimp_hero', sm, dict(az=-15, el=12, fill=1.25, lens=45, hide=gm)))
    SH.append(('L03_goby_door', gm, dict(az=-100, el=14, fill=0.9, lens=45, offset=(0.0, 0.0, -0.004), hide=em)))
    h, hd, az_e, lo, hi = head_shot(ea); size = max(hi - lo)
    SH.append(('L04_eel', em, dict(az=az_e, el=10, fill=size / 0.22, lens=40, offset=tuple(h - (lo + hi) / 2 - hd * 0.06), hide=gm)))
    lo, hi = cast.bbox(gm); size = max(hi - lo); gh = Vector((lo.x + 0.016, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))
    SH.append(('L09_goby_face', gm, dict(az=-140, el=10, fill=size / 0.06, lens=50, offset=tuple(gh - (lo + hi) / 2), hide=em)))
elif SCENE == 'cock':
    turn(sr, 270); OC.shrimp_pose(sa, cock=1.0, feel=0.5); far(gr); sc.frame_set(F)
    cast.settle(sr, sm, (0.10, -0.12), reef.G(0.10, -0.12))
    SH.append(('L05_claw_cocked', sm, dict(az=170, el=14, fill=0.9, lens=50, offset=(0.0, 0.008, 0.0))))
    bpy.context.view_layer.update(); cp = sa['bigclaw'].matrix_world.translation; lo, hi = cast.bbox(sm); size = max(hi - lo)
    SH.append(('L08_claw_close', sm, dict(az=150, el=14, fill=size / 0.05, lens=50, offset=tuple(cp - (lo + hi) / 2))))
elif SCENE == 'cut':
    OC.shrimp_pose(sa, step=0.4, feel=1); turn(sr, 180)
    sr.rotation_euler[1] += math.radians(12)     # nose down along the sloping tunnel floor (head is +x before the turn)
    from mathutils import Matrix
    turn(gr, 180); bpy.context.view_layer.update()
    gr.matrix_world = Matrix.Rotation(math.radians(90), 4, 'Y') @ gr.matrix_world     # head up in the shaft
    sc.frame_set(F)
    cast.settle(sr, sm, (-0.085, 0.012), -0.112)
    gr.scale = tuple(v * 0.85 for v in gr.scale)
    cast.settle(gr, gm, (-0.002, 0.013), -0.075)
    SH.append(('L06_cutaway', sm + gm, dict(az=-90, el=4, fill=0.85, lens=40, offset=(0.02, 0.0, 0.0))))
elif SCENE == 'night':
    reef.night(); far(sr, gr); sc.frame_set(F)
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
    SH.append(('L07_night_door', [cap], dict(az=-75, el=16, fill=0.55, lens=40, offset=(-0.02, 0.02, 0.012))))
toon2.ink(setc, thickness=max(1, round(2 * RES / 1080)), crease_deg=120, name='ink_set')
toon2.ink(castc, thickness=max(2, round(3 * RES / 1080)), crease_deg=None, name='ink_cast')
reef.water_fade(start=1.2, depth=12.0, amount=1.0)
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
