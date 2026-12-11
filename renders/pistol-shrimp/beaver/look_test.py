import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import base as B, psdio as D, lib3
sc, cam = B.setup(540, 8)
D.build(fast=True); D.state('full')
C = B.load_cast()
# shrimp in the chamber facing the door side (-x), goby at the door looking out
C['ws'].location = (1.25, D.Y_IN, D.room_floor(D.R_HOME, 1.25) + 0.62 * B.CS); C['ws'].rotation_euler = (0, 0, math.radians(180 - 15))
C['wg'].location = (0.02, D.FY + 0.12, 0.02 + 1.3 * B.CS); C['wg'].rotation_euler = (0, math.radians(-8), math.radians(-100))
shots = {'wide': ((0.5, D.FY, -0.15), 0, 4, 3.4), 'door': ((0.1, D.FY, 0.0), 10, 12, 1.6), 'cham': ((1.15, D.FY, -0.5), -5, 5, 1.4), 'over': ((0.3, D.FY + 0.6, 0.0), 20, 47, 2.8)}
lib3.key_outlines([1], px=2.2)
for n, (t, az, el, d) in shots.items():
    B.aim(cam, t, az, el, d); lib3.key_outlines([1], px=2.2)
    sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)
