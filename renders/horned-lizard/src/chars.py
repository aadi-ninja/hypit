# Texas horned lizard vs red-tailed hawk: the characters, built fresh from the library base rigs (never a copied mesh).
#   lizard(name) -> Texas horned lizard (rigs/lizard.py: sprawled legs, flat round body, crown of horns, fringe, q_puff)
#   hawk(name)   -> red-tailed hawk (rigs/bird.py: hinged wing panels, rufous tail, yellow legs and talons)
# Real sizes: horned lizard 9-13 cm long (TPWD); red-tailed hawk 45-65 cm long, wingspan 1.1-1.4 m (Cornell).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import lizard as _lz, bird as _bd, rodent

def lizard(name='lizard', col=None, **over):
    return _lz.build('horned_lizard', name=name, col=col, **over)

def hawk(name='hawk', col=None, **over):
    return _bd.build('ferruginous_hawk' if os.environ.get('LOOK_B') else 'red_tailed_hawk', name=name, col=col, **over)   # look B: aadi's ferruginous reference

def old_porcupine(name='old_porc', col=None):
    """the previous hero's base (rodent 'porcupine' body), only for the old-vs-new comparison sheet"""
    r = rodent.build('porcupine', name=name, col=col); r['kind'] = 'char'
    for c in r.children_recursive: c['kind'] = 'char'
    return r

set_puff = _lz.set_puff
hawk_pose = _bd.pose
hawk_expression = _bd.set_expression
set_flat = _lz.set_flat
lizard_tongue = _lz.tongue
PERCH_H = 0.189                     # hawk root above the perch top when standing (hip 0.06 + tarsus 0.125 + toe radius)
