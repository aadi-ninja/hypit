# Porcupine vs leopard: the characters, built fresh from the library base rigs (never a copied mesh).
#   porcupine(name) -> Cape crested porcupine (rigs/hystrix.py: rodent base + quills, crest, rattle; set_quills to raise them)
#   leopard(name)   -> African leopard (rigs/feline.py 'leopard': golden coat, OPEN rosettes, spotted face and legs)
# Sizes (real): Cape porcupine head+body 63-81 cm, tail 10-15 cm, quills up to ~50 cm; leopard head+body 1.0-1.6 m, tail
# 0.6-1.1 m, ~0.6-0.7 m at the shoulder. The hero is warm and dark with black-and-white quills (reads against the red soil
# and gold grass); the leopard is golden with dark rosettes.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import hystrix, feline, rodent

PORC = dict(scale=0.9)                      # ~0.85 m nose to tail at 0.9
LEOP = dict(scale=1.0,
            # aadi 2026-12-03: "leopards color is dull and has less spots, refer real life animal, front limbs too fat"
            # real African leopard: warm golden-tawny back, paler gold flanks, cream belly, dense black rosettes with a darker gold centre
            palette=['#d9a04f', '#f6ead2', '#1a120b', '#b97a6e', '#b8702c', '#e8c27f'],
            rosette_k=14.5, leg_spot=0.34, fore=0.9,
            shader_coat=os.environ.get('LOOK') == '1')   # look B: rosettes painted per pixel by look_b.coat (vertex colours came out blocky)
if os.environ.get('LOOK') == '1':                 # aadi 2026-12-03 (photo, "face and body too low poly"): longer body and neck, head carried forward,
    LEOP.update(v2=True, length=1.0, head_x=0.6, head_z=0.65, snout=1.05, look=0.7, iris='#c9c690', nose_scale=1.35, nose_color='#a0625a',
                sdf=True, sdf_k=0.8, chest_w=0.72, brows=False, hl=0.18, pale_flanks=False, eye=1.0,
                v2d=True, head=1.5, face_k=80.0, face_spot=0.3, lid_rings=9, lid_line='#3a2618')   # v2d (v2c turnaround vs aadi photo): triangle ears, no eye goggles, thin liner, muzzle blended into the cheeks, bigger head, tiny dense head spots   # v2b: softer blends (lumps, creases), smaller set-in eyes   # v2 turnaround: crisp sculpt, no cartoon brows, small catchlight, no hard flank band   # longer muzzle, forward almond pale eyes, bigger nose, white whiskers

def _tag(rig, clear=None, stride=1.0):
    if clear is not None or stride != 1.0:      # the paw pads of these two dip ~1.5 cm below their IK targets: lift them (motion 'clear');
        import json; m = json.loads(rig['rigmeta'])          # stride < 1: shorter steps (the leopard's gallop reached past its legs)
        if clear is not None: m['clear'] = clear
        m['stride'] = m['stride'] * stride; rig['rigmeta'] = json.dumps(m)
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def porcupine(name='porcupine', col=None, **over):
    p = dict(PORC); p.update(over)
    return _tag(hystrix.build(name=name, col=col, **p), clear=0.016)

def leopard(name='leopard', col=None, **over):
    p = dict(LEOP); p.update(over)
    return _tag(feline.build('leopard', name=name, col=col, **p), clear=0.016, stride=0.82)

def old_beaver(name='old_beaver', col=None):
    """the previous hero's base (library rodent 'beaver'), only for the old-vs-new comparison sheet"""
    return _tag(rodent.build('beaver', name=name, col=col))

def old_snow_leopard(name='old_snow', col=None):
    """the previous film's predator (snow leopard), only for the old-vs-new comparison sheet"""
    return _tag(feline.build('snow_leopard', name=name, col=col))

set_quills = hystrix.set_quills
