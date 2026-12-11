# check_all.py: one command for every film check

```
python renders/library/checks/check_all.py film.blend [--range A B] [--jobs 4] [--out DIR] [--blender PATH] [--step 1]
```

It runs parallel Blender workers over frame chunks. It writes `DIR/check_report.json` (every finding) and `DIR/check_report.txt` (a summary), and **exits non-zero on any failure**. It replaces `beaver-v3/final/check_continuity.py` and `check_clips.py`.

| check | fails when |
|---|---|
| continuity | A character point (root, head, paws) jumps more than 5 cm AND more than 2.5x its previous-frame motion while in view. Also when a character appears or vanishes in view. |
| collision | A character body penetrates the set (banks, trees, rocks), another character, or its own carried prop (BVH test, sampled vertices, every 6th frame). |
| boundary | A character body (or its carried prop) is in front of the cutaway's front cut face, `scene['front_y']` (half a body hanging in the air). Set `scene['front_y']` to the cut-face y in the build. |
| facing | At a beat with a `target`, the actor's heading is more than 60° off. |
| framing | A beat subject is out of frame or occluded by the set (in the beat's camera). |
| sky | The bottom corners of the active camera see sky (sky below the horizon). |
| assets | An old leaf-disc ("lollipop") branch or a helper object (cutter, level box) is rendered. |
| foot_slide | A paw touching the ground slides more than 6 mm per frame (front paws are exempt during dig, place, swim and hop beats). |

To make the checks precise, tag the scene:
- `obj['kind']` = `set`, `char`, `prop`, `water`, `fx` or `helper`
- `prop['carrier']` = the rig name
- `scene['beats']` = json list of `{actor, action, f0, f1, subject, target, camera}`
- `scene['front_y']` = y of the front cut face (enables the boundary check)

The motion preview (`motion/preview.py`) shows how. Untagged scenes fall back to name rules.
