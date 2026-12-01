# Mountain goat vs snow leopard: the characters, built fresh from the library base rigs (never a copied mesh).
#   ibex(name, kid=False) -> bovid rig: female Siberian ibex (the "mountain goat") or her kid
#   snow_leopard(name)    -> feline rig: smoky grey snow leopard with rosettes and a huge tail
# Style reference (production/style-reference/style.md): the hero is warm and saturated with a pale muzzle/belly and one
# small accent (amber eyes); the predator is cooler and greyer so the two read apart instantly.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import bovid, feline, canine

MUM = dict(scale=0.92)                       # female Siberian ibex, about 0.75-0.8 m at the shoulder
KID = dict(scale=0.92)                       # a newborn kid, about half her height
LEOPARD = dict(scale=1.0)                    # about 0.6 m at the shoulder, 1 m tail

def _tag(rig):
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def ibex(name='mum', kid=False, col=None, **over):
    p = dict(KID if kid else MUM); p.update(over)
    return _tag(bovid.build('ibex_kid' if kid else 'ibex', name=name, col=col, **p))

def snow_leopard(name='leopard', col=None, **over):
    p = dict(LEOPARD); p.update(over)
    return _tag(feline.build('snow_leopard', name=name, col=col, **p))

def wolf(name='wolf', col=None, **over):
    """grey wolf (library canine base rig): the second meadow predator"""
    p = dict(scale=0.9); p.update(over)
    return _tag(canine.build('wolf', name=name, col=col, **p))

def ibex2(name='goat2', col=None, **over):
    """a second adult ibex (meadow grazer), a touch darker so it reads as a different goat"""
    p = dict(MUM); p.update(dict(palette=['#b9783f', '#f1dfc2', '#5e3a22', '#2a1d16', '#2b221c'])); p.update(over)
    return _tag(bovid.build('ibex', name=name, col=col, **p))
