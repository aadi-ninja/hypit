# Prairie dogs vs coyotes: the characters, built fresh from the library base rigs (never a copied mesh).
#   prairie_dog(name, pup=False)  -> rodent rig: black-tailed prairie dog (plump, short legs, tiny ears, short black-tipped tail)
#   coyote(name)                  -> canine rig: lean tan-grey coyote (thin legs, big ears, long snout, black-tipped bushy tail)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import rodent, canine

PD = dict(length=0.82, girth=0.98, legs=0.72, head=1.08, snout=0.68, ear=0.42, tail='thin', tail_len=0.32,
          palette=['#c9975c', '#f1dcb2', '#7a5232', '#3a2418', '#2e2219'], scale=0.5, teeth=True, eye=1.4)
PUP = dict(PD, head=1.3, length=0.72, girth=1.02, legs=0.66, snout=0.6, scale=0.28, teeth=False, eye=1.6,
           palette=['#d4a670', '#f5e4c2', '#8a6040', '#3a2418', '#33261c'])
COYOTE = dict(height=0.92, length=0.95, girth=0.76, head=0.92, snout=1.2, ear=1.45, tail='bushy',
              palette=['#b38f66', '#f1e6d2', '#7a6450', '#1c1c20', '#2b2622'], scale=0.86, eye=1.15)

def _tag(rig):
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def prairie_dog(name='mum', pup=False, col=None, **over):
    p = dict(PUP if pup else PD); p.update(over)
    return _tag(rodent.build('squirrel', name=name, col=col, **p))

def coyote(name='coyote', col=None, **over):
    p = dict(COYOTE); p.update(over)
    return _tag(canine.build('wolf', name=name, col=col, **p))
