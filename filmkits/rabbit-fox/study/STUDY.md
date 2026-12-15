# Rabbit-fox v2: frame study of the beaver film and Little Wild's rabbit film

**Sources:** `style_ref/beaver_master.mp4` (110 s) and its 37 frames (one every 3 s), plus the beaver contact sheet and palette. Little Wild's "mother rabbit vs fox" (nZXTPg7L4TM) came from the four contact sheets for 0-122 s and the frame-by-frame notes.

I didn't download the YouTube video. The coordinator note says YouTube's bot check blocks yt-dlp, so I worked from the sheets instead.

## Beaver film (ours, approved)
- **Characters:** low-poly toon with two tones (fur #98582c, shade #723918, muzzle #c88c5a). Big simple shapes, small dark eyes and no fur strands.
- **Outline:** dark ink #1d2226 on every silhouette (animals, trees, clouds, sun, soil steps, hole edges). It's about 3 px at 1080 wide, the same weight everywhere, and there are no inner detail lines.
- **Environment:**
  - Cutaway soil bank in three tan strata (#bf8a61, #a3724e, #d1aa77) with a thin pale stripe line. Tunnels and chambers are dark (#3b200e).
  - Bright flat grass (#9dcf68) with sparse 3D tufts and tiny flowers.
  - Round blob trees in two greens (#6cb252, #7bc45c), cone pines (#3e8d57) and white birch trunks.
  - A soft hill (#99cc89), white cartoon clouds with an ink line, and a yellow sun disc.
- **Depth:** no DOF. Depth comes from overlap, plus the hill and the pines turning paler.
- **Lighting:** a flat sun with one soft shadow tone and no strong rim. The night palette is navy sky #182447, with a sky pan for each season or time jump.
- **Camera:** one continuous camera that holds still, then glides 0.4-0.6 s to the next subject. Mostly side-on cutaways, with a few top-down or close shots. 9:16 at 1080x1920.
- **Captions:** yellow/white bold caps with a black outline, just below the middle of the frame.

## Little Wild rabbit film (competitor, 8M views)
- **Characters:** simple toon 3D at lower detail than ours.
  - Mother: warm brown with a cream belly, long ears with pink insides, big eyes with a highlight.
  - Kits: pink blobs that grow fur during the film, which works as the story clock.
  - Fox: orange with a white tail tip and black socks, built on a proper rig and walk cycle.
- **Outline:** dark ink around animals, trees, soil band edges and hole edges, about the same weight as ours.
- **Environment:**
  - Light tan soil strata with darker chambers. The chambers are **big**, 50-70% of the frame width.
  - The kits lie in one readable row.
  - Flat round blob trees with one shadow tone, a bright green field, and blue sky with white clouds.
  - The night version is desaturated blue-grey.
- **Lighting:** flat and bright, with very soft shadows.
- **Screenplay:** predator and babies share a frame from frame 1. There is one near-miss, then 3 named fixes ("the soil door", "the huddle", "the warren"), each followed by a proof beat where the fox is fooled right above the nest.
  - Icons (heart, !, ?, milk bar) stay up about 1 s each.
  - Time jumps happen with a sky pan.
  - The finale reveals a new big set.
- **Camera:** continuous, matching ours.

## What I copy into v2 (and the exact settings)
| Item | Setting |
|---|---|
| Animal build | Kept faithful to aadi's photos: 3D form and real hair-curve fur (rabbit about 420k strands, fox about 600k), glossy eyes with lids and catchlights, whiskers. **Neither film has this. It's our edge.** |
| Ink outline on animals | Post pass from the object-index mask (pass 1 = animal), with the fur fringe smoothed so the line follows the silhouette and not each hair. Colour #1d2226 at 85% opacity, about 3 px at 1080 (`v2_src/ink_post.py`). |
| Ink outline on the set | Blender Freestyle (silhouette and border) on the FILM_ENV collection only, as its own render pass. I lay it in under the animal because hair can't hide Freestyle lines. 2.4 px. |
| Sky | Gradient #a8dbfa to #b7e3fb, strength 1.7 (AgX). |
| Trees, hill, clouds | Round blob trees #6cb252/#7bc45c with brown or birch trunks, hill #99cc89, white clouds, all with diffuse shading (one soft shadow tone). Sizes scale with distance so they keep the beaver proportions in a 50 mm close-up. |
| Field | Flat #8cc25a beyond the 3D grass, so there's no grey edge. |
| Grass near the animal | Real 3D blades (the v2 brief), bright green like the beaver grass. |
| DOF | Rabbit close-up f/8 (soft grass only). Fox f/22, close to the sharp beaver look. |
| Lighting | Soft key sun, a rim area light (40-90 W) and a weak fill. Cycles GPU (OptiX) at 128 spp with denoise, AgX Medium High Contrast. |
| Soil cutaway | Next, for the board after the tests: three tan strata #bf8a61/#a3724e/#d1aa77 with ink edges, a big dark chamber (#3b200e) taking 50-70% of the frame width, and kits in one row. |
| Camera and screenplay | Next, for the board and animatic: one continuous camera with 0.4-0.6 s glides, predator and kits together from frame 1, a proof beat after each fix, a sky pan for time jumps, and a warren finale. |
