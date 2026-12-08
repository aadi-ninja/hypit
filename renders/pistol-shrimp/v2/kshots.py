# Pistol shrimp KEY gate (Lockopia rebuild): 16 key-frame stills on the approved v4 look (old cast in the new reef).
#   blender -b --factory-startup --python kshots.py -- OUT scene=day|cut|cutnight [res=1080] [samples=6] [only=K02,K03]
# Writes OUT/Kxx.png + OUT/Kxx.json (2D label anchors, caption, VO time). post_kshots.py adds captions + labels.
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 1080)); SCENE = OPT.get('scene', 'day')
ONLY = OPT['only'].split(',') if 'only' in OPT else None
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix
import kbase as K
K.setup(SCENE, RES, int(OPT.get('samples', 6)))
sc = bpy.context.scene; cam = K.cam

SH = []      # (id, fn)
def shot(fn): SH.append((fn.__name__[:3], fn)); return fn

# ------------------------------------------------------------------ DAY (surface) shots
V = Vector
def rel(root, deg, local=(1, 0, 0)): return K.heading(root, local) + deg
if SCENE == 'day':
    @shot
    def K02_tiny_eyes():
        K.place_shrimp(xy=(0.05, -0.02), yaw=200, step=0.2, feel=0.6, clear=0.02)
        K.hide(K.gm, K.em)
        h = K.shrimp_head(); K.fit([h + V((dx, dy, dz)) for dx in (-0.02, 0.02) for dy in (-0.02, 0.02) for dz in (-0.006, 0.01)], rel(K.sr, 35), 10, lens=50, cy=0.4)
        return dict(t=4.98, cap='she can barely see', red=['barely', 'see'], labels=[('TINY EYES', h + V((0, 0, 0.007)))])

    @shot
    def K03_goby_moves_in():
        K.place_goby(xy=(-0.045, 0.0), yaw=-30)
        K.place_shrimp(xy=(0.05, 0.035), yaw=200, step=0.3, feel=0.8, clear=0.015)
        K.hide(K.em)
        K.fit(K.corners(K.gm) + K.corners(K.sm) + [V((0, 0, 0))], -105, 18, lens=40, cy=0.45)
        return dict(t=13.62, cap='a goby fish', red=[], labels=[('GOBY', K.center(K.gm) + V((0, 0, 0.025)))])

    @shot
    def K04_feeler_on_tail():
        K.place_goby(xy=(-0.04, -0.005), yaw=180)
        K.place_shrimp(xy=(0.075, -0.02), yaw=175, step=0.4, feel=0.0, clear=0.015)
        tail = K.goby_tail(); K.antenna_to(tail)
        K.hide(K.em)
        K.fit(K.corners(K.gm) + K.corners(K.body(K.sm)), -70, 24, lens=45, cy=0.45)
        return dict(t=27.55, cap='one feeler', red=[], labels=[('ALARM LINE', tail.lerp(K.shrimp_head(), 0.45) + V((0, 0, 0.02)))])

    @shot
    def K06_snake_eel():
        K.hide(K.gm, K.sm)
        h, hd = K.eel_head()
        K.fit([h + hd * 0.03, h - hd * 0.09, h + V((0, 0, 0.015)), h - V((0, 0, 0.01))], math.degrees(math.atan2(hd.y, hd.x)) - 70, 10, lens=40, cy=0.42)
        return dict(t=46.82, cap='a snake eel', red=['snake', 'eel'], labels=[])

    @shot
    def K07_empty_door():
        K.eel_to_door(jaw=1.0)
        K.hide(K.gm, K.sm)
        h, hd = K.eel_head()
        K.puffs(V((0, 0, K.reef.mound(0, 0) + 0.004)), n=14, r=0.03, seed=3)
        K.fit([h + hd * 0.03, h - hd * 0.08, V((0, 0, K.reef.mound(0, 0)))], math.degrees(math.atan2(hd.y, hd.x)) - 80, 10, lens=40, cy=0.42)
        return dict(t=52.48, cap='an empty door', red=['empty', 'door'], labels=[])

    def _wait(cock):
        # the tail fan must not rest on a pebble (look-board minor): clear_around keeps 2.5 cm of bare sand round her
        K.place_shrimp(xy=(0.045, 0.005), yaw=180, cock=cock, feel=0.4, clear=0.025)
        K.hide(K.em, K.gm)

    @shot
    def K08_waits_cocked():
        _wait(1.0); cp = K.claw_pos(); f = K.shrimp_head() + V((-0.05, -0.012, 0.022))
        K.fish(f, yaw=180)
        K.fit(K.corners(K.body(K.sm)) + [f + V((0.015, 0, 0.01)), f - V((0.015, 0, 0.01))], -100, 14, lens=45, cy=0.45)
        return dict(t=57.48, cap='waits in the doorway', red=[], labels=[('COCKED', cp + V((0.02, -0.02, -0.012)))])

    @shot
    def K09_crack():
        _wait(0.0); cp = K.claw_tip(); f = K.shrimp_head() + V((-0.05, -0.012, 0.022))
        K.fish(f, yaw=180, stunned=True)
        K.jet(cp, f + V((0.012, 0.004, -0.004)), r_bub=0.005)
        K.fit(K.corners(K.body(K.sm)) + [f + V((0.03, 0, 0.015)), f - V((0.03, 0, 0.01))], -100, 14, lens=45, cy=0.45)
        return dict(t=60.2, cap='crack!', red=['crack!'], labels=[])

    @shot
    def K10_droppings():
        K.place_goby(xy=(-0.06, -0.005), yaw=180)
        rear = K.goby_tail(); pp = rear + V((0.012, -0.014, 0))
        K.pellets(pp)
        K.place_shrimp(xy=(0.04, -0.035), yaw=165, step=0.3, feel=0.6, clear=0.015)
        K.hide(K.em)
        K.fit(K.corners(K.gm) + K.corners(K.body(K.sm)), -80, 30, lens=45, cy=0.45)
        return dict(t=65.75, cap="goby's droppings", red=[], labels=[('THE TRADE', pp + V((0, 0, 0.025)))])

    @shot
    def K12_eel_grabs_claw():
        _wait(0.0); K.hide(K.gm)
        cl = K.claw_pos(); K.eel_bite(cl)
        h, hd = K.eel_head()
        K.fit(K.corners(K.body(K.sm)) + [h - hd * 0.06], -100, 16, lens=45, cy=0.45)
        return dict(t=89.39, cap='her big claw', red=['big', 'claw'], labels=[])

# ------------------------------------------------------------------ CUTAWAY shots (side view, camera at -y)
if SCENE in ('cut', 'cutnight'):
    door = V((0, K.TY, K.reef.mound(0, 0)))
    if SCENE == 'cut':
        @shot
        def K01_digs_burrow():
            K.tunnel_shrimp(s=0.5, step=0.5, dig=True)
            K.hide(K.gm, K.em)
            K.sand_spray(at_door=True)
            K.fit(K.corners(K.sm) + [door + V((0, 0, 0.05)), door + V((0.05, 0, 0)), door - V((0.05, 0, 0))], -90, 3, lens=40, cy=0.42)
            return dict(t=0.9, cap='digs a burrow', red=[], labels=[])

        @shot
        def K05_bulldozes():
            K.tunnel_shrimp(s=0.22, step=0.6, dig=True)
            K.hide(K.gm, K.em)
            K.sand_spray(at_door=True, n=40)
            K.width_marker(0.42)
            K.fit(K.corners(K.sm) + [door + V((0, 0, 0.04)), K.path_pt(0.45)], -90, 3, lens=40, cy=0.42)
            return dict(t=38.66, cap='bulldozes it out', red=[], labels=[('2.5 CM', K.path_pt(0.42) + V((-0.03, -0.012, -0.01)))])

        @shot
        def K13_new_claw():
            K.tunnel_shrimp(s=0.8, step=0.1, big=False, newclaw=0.7)
            K.hide(K.em, K.gm)
            print('DBG13', K.center(K.sm), K.path_pt(0.8))
            K.fit(K.corners(K.sm), -90, 4, lens=45, cy=0.42)
            return dict(t=96.4, cap='starts to grow', red=[], labels=[('NEW CLAW', K.claw_pos(left=True) + V((0, -0.01, 0.02)))])

        @shot
        def K14_eel_down_burrow():
            K.eel_in_shaft(depth=0.05, jaw=0.4)
            K.goby_in_tunnel(0.36, facing_up=True)
            K.tunnel_shrimp(s=0.72, step=0.3, big=False, newclaw=1.0)
            h, hd = K.eel_head()
            K.fit(K.corners(K.body(K.sm)) + K.corners(K.gm) + [h + V((0.02, 0, 0.05)), h + V((-0.02, 0, 0))], -90, 3, lens=40, cy=0.42)
            return dict(t=105.79, cap='down the burrow', red=['down', 'the', 'burrow'], labels=[])

        @shot
        def K15_claw_wide_open():
            K.eel_in_shaft(depth=0.05, jaw=0.3)
            K.goby_in_tunnel(0.66, facing_up=True)
            K.tunnel_shrimp(s=0.4, step=0.2, big=False, newclaw=1.0, cockL=1.0)
            cl = K.claw_pos(left=True); h, hd = K.eel_head()
            K.fit(K.corners(K.body(K.sm)) + [h + V((0, 0, 0.01))], -90, 4, lens=45, cy=0.45)
            return dict(t=112.7, cap='wide open', red=[], labels=[('HAMMER', cl + V((0.0, -0.01, 0.022)))])

        @shot
        def K16_bubble_gun():
            K.eel_in_shaft(depth=0.05, jaw=0.6)
            K.tunnel_shrimp(s=0.4, step=0.2, big=False, newclaw=1.0, cockL=0.0)
            K.goby_in_tunnel(0.66, facing_up=True)
            sn, hd = K.snout(0.03); tip = K.claw_tip(left=True); b = sn + (tip - sn) * 0.25
            K.jet(tip, b, r_bub=0.008)
            h, _ = K.eel_head()
            K.fit(K.corners(K.body(K.sm)) + [h + V((0, 0, 0.01)), b + V((0.01, 0, 0.01))], -90, 3, lens=45, cy=0.45)
            return dict(t=123.75, cap='bubble', red=[], labels=[('BUBBLE', b + V((0.025, -0.012, 0.0)))])

    else:
        @shot
        def K11_night_door():
            K.tunnel_shrimp(s=0.2, step=0.5, dig=True)
            K.goby_in_tunnel(0.6)
            K.night_plug(0.6)
            K.hide(K.em)
            K.fit(K.corners(K.body(K.sm)) + [door + V((0.03, 0, 0.035)), door + V((-0.03, 0, 0))], -90, 3, lens=40, cy=0.45)
            return dict(t=81.19, cap='seals them both inside', red=[], labels=[('NIGHT DOOR', door + V((0.0, -0.012, 0.03)))])

K.finish_scene()
for k, fn in SH:
    if ONLY and k not in ONLY: continue
    K.reset()
    meta = fn(); bpy.context.view_layer.update()
    meta['labels'] = [(t, K.to2d(p)) for t, p in meta['labels']]
    meta['id'] = fn.__name__; meta['scene'] = SCENE
    sc.render.filepath = os.path.join(OUT, k + '.png'); bpy.ops.render.render(write_still=True)
    json.dump(meta, open(os.path.join(OUT, k + '.json'), 'w'), indent=1)
    print('SHOT', k, flush=True)
