# Environment asset library

These are reusable, look-A (toon shading plus ink outline) environment models for the animal cutaway Shorts.
They were extracted from beaver v3 (`renders/beaver-v3/src`).
Characters and story-specific set layouts are built fresh for each video. Recurring set pieces come from here.

![contact sheet](library_sheet.jpg)

## Build

```
D:\renders\blender\blender.exe -b --factory-startup --python renders/library/build_library.py -- D:/renders/library
python renders/library/make_sheet.py D:/renders/library
```

- `library.blend` is written to `D:/renders/library/` (about 2 s; the sheet takes about 6 s more). It is gitignored. Regenerate it on any laptop.
- `library_sheet.jpg` is the labelled contact sheet in this folder.
- In `library.blend`, every asset and variant is in its own collection, `LIBRARY/<family>__<variant>`.

## Use in a new video

- **Append or link:** File > Append (or Link) > `library.blend` > Collection > `trees__pine`, and so on. Or do it from Python with `bpy.ops.wm.append(...)` or `bpy.data.libraries.load(path, link=True)`.
- **Call the builders directly** (best for scripted films):
  ```python
  sys.path.insert(0, 'renders/library'); import trees, water
  trees.build('pine', loc=(2.0, 3.0, 0.08), height=1.5, seed=4)
  w = water.build('river', x0=-0.45, x1=1.15, y0=-1.4, y1=12, bed=-1.15, level=-0.8)
  water.animate_ripples(bpy.data.objects[w['ripples']], range(1, NF + 1), speed=lambda t: 0.35)
  ```
- Builders return a group empty, or the object for boxes and water. Move, rotate or scale the group.

## Assets

| module | variants | notes |
|---|---|---|
| `trees.py` | `deciduous`, `pine`, `aspen`, `bush` | `height`, `radius`, `leaf`, `trunk`, `seed`. Leaf materials are named `leaf#rrggbb`, so seasons recolour them all together. |
| `rocks_plants.py` | `rock`, `flower`, `cattail`, `tuft`, `reeds` | `size`, `color`, `height` |
| `props.py` | `branch`, `branch_fall`, `branch_bare`, `stick`, `log`, `mud_blob` | The real branch: a brown stick, side twigs, small leaves along the twigs. The butt end is at the origin, along +x. Grip it by parenting to the head bone. `outer_only=True` keeps the twigs on one side, away from the body. **Never use leaf-disc "lollipop" branches.** |
| `water.py` | `river`, `pond`, `pool` | Opaque-ish top, see-through multiply-tint sides, **no outline**. Change the level with `obj.scale.z = level - bed`. Ripples are a periodic, y-masked field: `animate_ripples()` on ONE global clock, so nothing resets between beats. |
| `ground.py` | `ground`, `cutaway`, `tunnel`, `den` | Cutaway strata are z-bands on ONE object, with **no ink on cut faces**. `tunnel`/`den` are noise-wobbled cutter prisms; pass them as `cutters=[...]` to `cutaway` (EXACT boolean, baked). For digging, bake one state per progress step and switch states by visibility. |
| `sky.py` | `world`, `clouds`, `hills`, `sun`, `moon`, `stars` | World gradient `#cdeeff` → `#a9dcfb`. `set_state('day'|'dusk'|'night'|'dawn'|'winter', frame=f)`, and blends with `set_state('day', to='dusk', k=0.4, frame=f)`. `skypos(az, el)` places the sun and moon for sky-tilt transitions. |
| `seasons.py` | `snowcap`, `frost`, `ice_spread`, `falling_leaves`, `snowfall` | `ice_spread` is hinged at the bank: key `scale.x` from 0 to 1 so the ice grows from both banks inward. Leaves and snow are keyed particles on the global clock. |
| `prairie.py` | `tube`, `room`, `crater_mound`, `dome_mound`, `tallgrass`, `stubble`, `straw_bed` | Round, noise-wobbled tunnel and room cutters for `ground.build('cutaway', cutters=...)` (surface openings come out as round irregular holes). Mounds can be cut in half at the front face (`cut_y`). Grass patches are ONE mesh each (fast); `clip=(cx, cy, r)` leaves a clipped lawn. |
| `mountain.py` | `cliff`, `ledge`, `meadow`, `peaks`, `boulder`, `valley` | Faceted rock wall with grey strata and snow above `snowline`; narrow ledges stuck to the wall face (`face(x, z) -> y`); an alpine meadow with a rocky lip over a gorge; backdrop peaks; low-poly boulders; a far valley floor (river, tiny pines) so drops read. |
| `common.py` | — | Fast bmesh primitives, collections, boxes, groups, `toon_base` for computed colours. It reuses `toon`/`outline` from `beaver-v3/src/lib3.py`. |

## Rules (from the owner's reviews)

- Every asset follows look A: the toon ramp, ink outline, palette and `#cdeeff` sky.
- Before adding anything, check this library. If an asset fits, use it. If it needs a change (season, species, scale, palette), add a variant here. If it's missing, build it here in this format.
- Push library changes with a line in this README so other laptops get them.

## Changelog

- 2026-11-29: seeded from beaver v3. The contact sheet was checked by eye. Fixes made then: branch leaves now sit along the twigs (no ball-on-a-stalk look), and the row framing on the sheet.
- 2026-11-30: `prairie.py` added for the prairie dog video (burrow cutters, crater/dome mounds, tall grass, stubble, straw bed). Motion: `stand_sentinel`, `jump_yip`, `bite_grass`, `nose_tamp`, `poke_head`. ETA tools take a per-video folder (`ETA_DIR`, `eta_window.ps1 -Dir -Title`) so two videos can run at once.
- 2026-11-30: `mountain.py` (cliff, ledges, meadow lip, peaks, boulders, valley) and base rigs `rigs/bovid.py` (ibex, ibex_kid, goat: cloven hooves, dewclaws, horns, horizontal-pupil eyes) and `rigs/feline.py` (snow_leopard, leopard, cougar: rosettes, long thick tail) for the mountain goat video. Motion: `stalk`, `crouch_lash`, `gallop`; `climb_down_bank` lifts the head when going up. rigbase: optional coloured iris + pupil. check_all: walking through grass/flower dressing is not a collision.

## Added for "porcupine vs leopard" (2026-12-02)
- `savanna.py`: acacia (with a low leopard-perch branch, `g['branch']`), termite_mound, kopje (granite rock pile), drygrass (one mesh, gold), cutaway (red laterite strata), hills (olive/gold).
- `rigs/hystrix.py`: Cape crested porcupine = rodent 'porcupine' preset + skinned quills / crest / rattle meshes, `set_quills(rig, k, frame)` (shape key `q_raise`).
- `rigs/rodent.py`: `hz` (body height) and `tail_z` (thin-tail carriage) params; 'porcupine' preset. `rigs/feline.py`: 'leopard' = African leopard, open rosettes.
- `motion/motion.py`: `rattle` action (tail shake + hind stamps), `backward=True` for walk/trot (rump leads, gait reversed, feet stay planted), rigmeta `clear` (sole clearance), crouch_lash a little higher with the tail off the ground.
- `checks/check_all.py`: `drygrass` counts as dressing (rays look through it to the soil).
