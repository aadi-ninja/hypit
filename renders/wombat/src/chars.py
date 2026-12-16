# Wombat vs dingo: the characters, built fresh (never a copied mesh).
#   wombat(name)  -> common wombat (rigs/vombatus.py, built from scratch from photos; rodent-family bones so motion/ works)
#   joey(name)    -> her joey (same species builder, smaller, bigger head)
#   dingo(name)   -> dingo (canine base 'dingo' preset: lean, ginger, white socks/chest/tail tip, big erect ears, amber eyes)
# Real sizes: wombat head+body ~1.0 m, ~0.38 m at the shoulder; dingo ~0.55 m at the shoulder, head+body ~1.0 m + 0.3 m tail.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import vombatus, canine, rodent

def _tag(rig, clear=None, stride=1.0):
    import json
    if clear is not None or stride != 1.0:
        m = json.loads(rig['rigmeta'])
        if clear is not None: m['clear'] = clear
        m['stride'] = m['stride'] * stride; rig['rigmeta'] = json.dumps(m)
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def wombat(name='wombat', col=None, **over):
    return _tag(vombatus.build('wombat', name=name, col=col, **over), clear=0.004)

def joey(name='joey', col=None, **over):
    return _tag(vombatus.build('joey', name=name, col=col, **over), clear=0.004)

def dingo(name='dingo', col=None, **over):
    return _tag(canine.build('dingo', name=name, col=col, **over), clear=0.006)

def old_beaver(name='old_beaver', col=None):
    """the previous hero's base (library rodent 'beaver'), only for the old-vs-new comparison sheet"""
    return _tag(rodent.build('beaver', name=name, col=col))

def old_wolf(name='old_wolf', col=None):
    """the beaver film's predator (canine 'wolf'), only for the old-vs-new comparison sheet"""
    return _tag(canine.build('wolf', name=name, col=col))
