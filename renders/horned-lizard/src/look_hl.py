# Horned lizard film: look B call (aadi 2026-12-03, PETOPIA 3D reference). Run on a film.blend built with LOOK_B=1.
#   blender -b film.blend --python look_hl.py -- [--save out.blend]
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'library')))
import bpy, look_b
SHARP = ('_spine', '_horn', '_fringe', '_toe', '_jawspike', '_talon', '_claw', '_beak')    # spikes, horns and claws stay sharp
def apply():
    roots = tuple(r for r in ('lizard_rig', 'hawk_root', 'lizard', 'hawk') if r in bpy.data.objects)
    look_b.apply(roots=roots, cool=(0.88, 0.92, 1.08), inner=0.9, smooth_skip=SHARP)
if __name__ == '__main__':
    apply(); a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--save' in a: bpy.ops.wm.save_as_mainfile(filepath=a[a.index('--save') + 1])
