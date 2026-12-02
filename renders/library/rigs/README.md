# Base rigs

Parametric toon animals for the cutaway Shorts, generalised from beaver v3.
Each body is ONE smooth mesh built from Blender metaballs, so there are no external dependencies. Body parts are coloured with vertex-colour zones and shaded with the look-A toon shader plus ink outlines.

```python
import sys; sys.path[:0] = ['renders/library', 'renders/library/rigs']
import rodent, canine
from rigbase import set_expression
b = rodent.build('beaver')                      # or 'otter', 'squirrel'; any param: rodent.build('beaver', girth=1.1, tail='bushy')
w = canine.build('wolf', palette=[...])         # or 'fox', 'dog'
set_expression(b, 'determined', frame=120)     # calm | scared | determined | happy | sleepy
```

| family | presets | params |
|---|---|---|
| `rodent` | beaver, otter, squirrel | `length`, `girth`, `legs`, `head`, `snout`, `ear`, `tail` (`flat`/`bushy`/`thin`), `tail_len`, `palette` [fur, belly, dark, nose, tail], `scale`, `teeth` |
| `canine` | wolf, fox, dog | `height`, `length`, `girth`, `head`, `snout`, `ear`, `tail` (`bushy`/`thin`), `palette` [main, cream, saddle, nose, tail tip], `scale` |

- **Rig:** armature with automatic weights. Bones are hips, chest, (neck), head, **jaw** (carry props here) and a 2-bone tail, plus IK legs with pole-free 2- or 3-bone chains. The paws are **flat**: `use_inherit_rotation=False`, so feet keep their world orientation.
- **Expressions:** each eye has an upper and lower lid mesh with shape keys. Basis = `calm`; the other keys are `scared`, `determined`, `happy` and `sleepy`. `set_expression()` keys them all.
- **Metadata:** `rig['rigmeta']` (json) holds the family, preset, stride, lift, swim depth, rest foot points, IK target names and mouth point. The motion library reads it.
- **Build time on the RTX 4050 PC:** about 3 s per rodent and about 5 s per canine.
- **Rule:** characters are built fresh for each video from these bases, then tuned per story (palette, proportions). Never reuse the beaver v3 sculpt meshes directly.
