# Motion library

Reusable actions for both base rigs (`rigs/rodent.py`, `rigs/canine.py`).

```python
import sys; sys.path[:0] = ['renders/library', 'renders/library/rigs', 'renders/library/motion']
from motion import apply, blend_between, set_rest, carry, wedge
set_rest(rig, (0, 0, 0.25), heading)
apply(rig, 'walk', (1, 72), path=[(0.6, 0, 0.25)], ground=my_ground)        # ground(x, y) -> z
apply(rig, 'dig_forward', (73, 144), path=[(0.8, 0, 0.25)], target=(1.0, 0, 0.3), particles=clods)
carry(rig, branch, 145, 260); wedge(rig, branch, target, 260, 330)          # after the rig is keyed
```

| action | what it does |
|---|---|
| `walk`, `trot` | Gait phase driven by **distance travelled**, so feet stay planted during contact. The swing is eased. Trot uses diagonal pairs and a longer stride. |
| `swim` | `surface=True`: head above the water level `water`. `surface=False`: underwater. Hind paws paddle, the tail undulates. |
| `dig_forward` | Body **level**, head DOWN, front paws scraping ±9 cm, small forward surges, dirt clods flung back (`particles=[...]`). |
| `dig_up` | Rears onto the hind legs (body about 43° up), paws overhead, crumbs falling. |
| `carry_drag` | Walk with the head low. Use `carry()` to bake a prop gripped by the jaw so it trails back, to the side and down. |
| `place_and_wedge` | A building step: pushes forward and down at `target`. `wedge()` swings the prop upright and sinks its butt into the ground. |
| `climb_down_bank` | Feet follow `ground()` independently. The body pitches to the slope, head down. |
| `hop` | Crouch (anticipation), a parabola with legs tucked, then a landing squash. |
| `turn_in_place` | `angle` in radians. Capped turn speed (rodent 2.6 rad/s, canine 1.6 rad/s), and the feet step while turning. |
| `stand_sentinel` | Sits up on the haunches (body about 69° up), rump on the ground, hind paws planted, front paws tucked at the chest, head level. |
| `jump_yip` | From the sentinel pose: stretches up and arches back, front paws flung overhead, head thrown back, mouth open (`yips=n`). |
| `bite_grass` | Head down at the stems, quick nibbles with the jaw, paws planted. |
| `nose_tamp` | Packing soil with the nose: forward-down butts at `target`. |
| `shiver` | Frightened: hunched, head low, fast small trembles (hide-and-wait shots). |
| `poke_head` | Shoves the head forward and down into a hole and holds it there (predator at a burrow door). |
| `idle_breathe`, `sleep` | Feet stay where they planted. Breathing on one global clock. |

- **Continuity:** each call starts from where the rig is (`rig['_state']`). If the path starts elsewhere, the rig walks there; it never teleports.
- **Smoothing:** every pose channel (bone pitches, foot offsets, body pitch, offsets) is low-passed, and the first `blend` frames ease out of the previous action. `blend_between(rig, (a, kw), (b, kw), f0, f_switch, f1)` does both actions in one call.
- **Heading:** follows the path, a `target` or an explicit `head`, always rate-limited. The character faces what it works on.
- **Preview:** `preview.py` builds every preset doing every action on two courses. `make_preview.py` renders it (GPU viewport method) into `motion_preview.mp4` plus a contact sheet.
