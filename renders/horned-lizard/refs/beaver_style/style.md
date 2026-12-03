# Style reference: beaver v3 (round 6 render)

The visual target for every new animal short (prairie dogs, mountain goats, and later ones). Match this look; build the content fresh.

- Source: `beaver-pilot/v3/round6/beaver_v3_round6.mp4` (1080x1920, 60 fps, 1:49)
- `contact_sheet.jpg`: 12 frames across the film plus the palette swatches
- `frames/`: the same 12 frames at full resolution (named by timestamp), for side-by-side colour checks
- Read with `production/standards.md` (quality bar) and `production/skill/SKILL.md` section 3 "Look" (shader settings). This file adds what the render actually looks like, measured from it; it doesn't repeat those rules.

## Art style
- **Stylised 3D toon (cel) render.** Flat base colour plus one darker shadow tone per material, hard-ish terminator, soft cast shadows. No textures, no gradients on objects; the sky is the only gradient.
- **Ink outlines everywhere except water and soil cut faces.** Near-black `#1d2226`, about 3.6 to 4 px at 1080 wide. Clouds, sun, trees, characters, stones and sticks all carry the line. Interior detail lines on characters (mouth, eyes, toes).
- **Shapes are simple, chunky and rounded, but sculpted.** Deciduous trees are lumpy cloud-shaped canopies on thin pale birch trunks; pines are stacked faceted cones; clouds are cartoon puffs with outlines; the sun is a flat yellow disc with an outline. Stones are small low-poly grey gems.
- **Characters: realistic animal proportions in a cute toon finish.** One smooth continuous mesh, warm two-tone fur (lit tone and shadow tone), a lighter muzzle/belly, small dark eyes, orange incisors as the colour accent. Babies are scaled-down copies with bigger heads. The predator is cooler and greyer than the hero so the two read apart instantly (warm brown hero, cool grey wolf with cream underside).
- **Low detail, high readability.** Grass is scattered blade tufts and tiny flowers on a flat green top, not a dense carpet. Props are few and large enough to read on a phone.

## Design style (layout and staging)
- **Cutaway diorama.** The ground is a block sliced open: a thin bright grass lid, then warm soil with horizontal strata (a darker band near the top, a pale stripe lower down), scattered stones and roots. Burrows and dens are irregular dark-brown cavities cut into that face. Water is shown in cross-section beside the soil with a visible waterline.
- **Frame split, top to bottom:** sky and treeline in roughly the top quarter, the action band (grass line, tunnel, water) in the middle, plain soil in the lower third, which also hosts the caption band at about 80% height. Keep the lower soil clear of busy detail so captions read.
- **Camera:** high three-quarter view or straight-on side view of the cutaway, subject fills about a third to half of the frame width. Close-ups go top-down or into the water for build steps (dam, leaks). Sky-only shots (tilt up) mark time and season changes.
- **Depth:** foreground cutaway, mid-ground trees and bank, background pale-green rolling hills, then sky with clouds. Background is lighter and less saturated than the foreground (atmospheric fade by colour, not fog).
- **Captions:** 1 to 3 words, uppercase heavy sans, white with a dark stroke and drop shadow, the spoken word in yellow `#fed43a`. Labels are yellow boxes with arrows on "That's the ___" beats, never on the caption band.

## Lighting and mood
- Bright midday daylight from above front; shadows are soft and short. Overall the image is light and airy (measured mean value 0.69).
- Mood shifts are done by recolouring the sky, not by darkening everything:
  - Night: deep navy sky `#182447` with small white stars; the set dims and cools but stays readable.
  - Autumn: orange canopies `#f29b3a` mixed into the green pines.
  - Winter: grey-blue sky `#cad9e9`, snow caps on trees and banks `#f5f8ff`, pale crackled ice `#dae6ef` on the pond.
- Transitions are about 1 s, the camera tilting to the sky and back.

## Colour palette (sampled from the render)
Measured mean saturation across the 12 frames is 0.47 (bru3D measured 0.30 to 0.37). Keep subject colours this rich; aadi wants bright, never dull.

| Role | Hex |
|---|---|
| Sky, day (top / horizon) | `#b7e3fb` / `#a8dbfa` |
| Cloud | `#ffffff` |
| Sun | `#fed23d` |
| Distant hills | `#99cc89` |
| Grass top | `#9dcf68` |
| Leaf (base / light) | `#6cb252` / `#7bc45c` |
| Pine (base / shadow) | `#3e8d57` / `#246437` |
| Birch trunk | `#e5e0d4` |
| Stone | `#979fa6` |
| Soil (main / dark band / pale stripe) | `#bf8a61` / `#a3724e` / `#d1aa77` |
| Tunnel and den interior | `#3b200e` |
| Stream surface | `#5397d9` |
| Deep water / water side | `#2c4765` |
| Beaver fur (lit / shadow) | `#98582c` / `#723918` |
| Beaver muzzle | `#c88c5a` |
| Incisors (accent) | `#de8c2f` |
| Wolf (body / underside) | `#8b8e97` / `#eae2d0` |
| Cattail | `#432411` |
| Autumn foliage | `#f29b3a` |
| Night sky | `#182447` |
| Ice / snow / winter sky | `#dae6ef` / `#f5f8ff` / `#cad9e9` |
| Caption highlight yellow | `#fed43a` |
| Ink outline | `#1d2226` |

## Adapting to a new animal
- Keep the shared world colours (sky, clouds, sun, hills, foliage, ink, caption yellow) identical so the channel looks consistent.
- Change the ground to fit the habitat but keep the strata idea and similar value steps (for example, prairie dogs: paler, yellower prairie soil and dry-grass tops; mountain goats: grey rock faces with the same cutaway treatment).
- Give the hero a warm, saturated main colour with a lighter muzzle and one small accent; make the predator cooler and greyer than the hero.
- Check the Gate 3 colour still next to `frames/03_0m15.png` (den) and `frames/01_0m00.png` (establishing shot).
