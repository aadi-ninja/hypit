# r5d: re-key the outline width for the re-done chase camera (1.0-5.6 s), same settings as polish_r5.py
#   blender -b film_p.blend --python ink_r5d.py -- [save]
import bpy, sys
SAVE = 'save' in sys.argv
O = bpy.data.objects
def F(t): return int(round(t * 60)) + 1
sys.path.insert(0, r'C:/Users/Mohith Raj/Downloads/renders/hypit/renders/beaver-v3/src')
from lib3 import key_outlines
fr = list(range(F(1.0), F(5.6), 2)); key_outlines(fr, px=3.6)
key_outlines(fr, px=4.4, only=set(o for n in ('mum', 'kid', 'leopard', 'wolf', 'goat2') for o in O[n + '_rig'].children_recursive))
print('INK re-keyed', len(fr))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
