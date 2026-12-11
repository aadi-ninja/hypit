"""Scene + cast for the beaver-look pistol shrimp film. Cast = the approved old characters (film/rig.py, cm) hung under
world empties at CS (cm -> film metres)."""
import bpy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import psdio as D
import lib3, sky, common
import importlib.util as _iu
_sp = _iu.spec_from_file_location('psrig', os.path.join(HERE, '..', 'film', 'rig.py')); rig = _iu.module_from_spec(_sp); _sp.loader.exec_module(rig)
from mathutils import Vector as V
CS = 0.1            # shrimp cast scale (body ~0.45 m in film metres)
GS = 0.06           # goby scale (~0.64 m long, about 1.4x her body)

def setup(res=540, samples=8):
    sc = lib3.scene_setup(res=(res, int(res * 16 / 9)), samples=samples, sky='#a6e6f0')
    sc.render.film_transparent = False; sc.render.fps = 30
    sun = bpy.data.objects['sun']; sun.rotation_euler = (math.radians(38), math.radians(-12), math.radians(-25)); sun.data.energy = 3.4
    sky.build('world', state='day')
    sc.eevee.shadow_resolution_scale = 1.0
    cd = bpy.data.cameras.new('cam'); cd.lens = 30; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = 0.05; cd.clip_end = 200
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam

def _world(name, s):
    w = bpy.data.objects.new(name + '_w', None); bpy.context.scene.collection.objects.link(w); w.scale = (s,) * 3; return w

def load_cast(eel=False):
    S = rig.shrimp('shrimp'); ws = _world('shrimp', CS); S['root'].parent = ws
    G = rig.goby('goby'); wg = _world('goby', GS); G['root'].parent = wg
    out = dict(S=S, ws=ws, G=G, wg=wg)
    return out

def aim(cam, target, az, el, dist, lens=30):
    """camera orbit: az 0 = looking +y at the cut face, el degrees down"""
    a, e = math.radians(az), math.radians(el)
    d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = V(target) + d * dist; cam.data.lens = lens
    cam.rotation_euler = (V(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
