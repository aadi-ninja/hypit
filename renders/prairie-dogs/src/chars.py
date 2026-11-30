# Prairie dogs vs coyotes: the characters, built fresh from the library base rigs (never a copied mesh).
#   prairie_dog(name, pup=False)  -> rodent rig: black-tailed prairie dog (plump, short legs, tiny ears, short black-tipped tail)
#   coyote(name)                  -> canine rig: lean tan-grey coyote (thin legs, big ears, long snout, black-tipped bushy tail)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import rodent, canine

# Prairie dog, reworked to read as a prairie dog, not a beaver: lighter sandy coat, slim pear-shaped body that sits up,
# longer legs, big round head with a short muzzle and big eyes, tiny ears, no orange beaver teeth, short black-tipped tail.
PD = dict(length=0.7, girth=0.84, legs=1.0, head=1.2, snout=0.52, ear=0.34, tail='thin', tail_len=0.26,
          palette=['#dcb070', '#f7e9cc', '#9a7048', '#2a1a14', '#241812'], scale=0.5, teeth=False, eye=1.55)
PUP = dict(PD, head=1.38, length=0.64, girth=0.9, legs=0.9, snout=0.46, scale=0.28, eye=1.75,
           palette=['#e3bb80', '#faefd6', '#a57a52', '#2a1a14', '#2a1d16'])
# Coyote: cooler and greyer than the hero (style reference: predator reads apart instantly), cream underside, dark tail tip.
COYOTE = dict(height=0.92, length=0.95, girth=0.76, head=0.92, snout=1.2, ear=1.45, tail='bushy',
              palette=['#9a9086', '#efe7d6', '#5f5850', '#1c1c20', '#2b2622'], scale=0.86, eye=1.15)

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
