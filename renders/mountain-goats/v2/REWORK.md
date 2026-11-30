# Mountain goats v2 rework (owner notes 1 Dec, 5:27 AM IST)
The 30 fps v1 was rejected: camera, look, script/picture mismatch, missing graphics, leg glitches. This file is the spec for v2.

## A. What the beaver film does that v1 didn't (studied beaver_v3_final.mp4 + src/film_anim.py)
- 57 shots in 109 s (~1.9 s each), one per spoken phrase. v1 had 25 beats of ~3 s with long glides.
- Each shot = a held pose with a slow push (dolly ~12% toward target + tiny sideways drift), then a FAST 0.42 s eased glide (small upward arc) to the next shot. The camera is almost always still enough to read. Fixed ~30 mm lens. Motion blur ON.
- The subject is big and readable (animal >= 1/3 frame height in medium shots; macro shots fill 50-70%). Never a camera inside or grazing rock.
- Rich, saturated, layered world: dense grass with strokes, flowers, deciduous + pine tree lines, rolling hills, many ink-outlined cartoon clouds, clean soil/rock bands with cracks and pebbles, blue water with streaks. Clean shapes, not noisy facets.
- Every line is SHOWN literally (dig -> digging, knee-deep -> wolf wading knee-deep, air vent -> rising rings).

## B. Look rework (match the beaver richness)
- Rock: replace the noisy faceted tan wall with clean beaver-style strata: big smooth bands (warm tan / grey-pink / cream), crisp ink cracks, embedded pebbles and small ledges, a few clean big facets only on buttresses. Snow caps clean white with blue shadow side.
- Sky/background: beaver sky gradient, many outlined cartoon clouds, layered ranges (near ridges, far blue-grey peaks), pine forest band on the meadow and valley, rolling green hills far below.
- Meadow: beaver-density grass strokes, flower clusters, boulders with ink, pines + deciduous trees.
- Characters: richer detail like the beaver: fur tufts/strokes at chest, beard, cheeks, tail; soft shading bands; horn ridges more visible; bigger expressive eyes with lids; kid fluffier and cuter; leopard crisp rosettes, thick fluffy tail, whiskers. Mum's legs: hooves always planted on the surface (no floating, no front-leg glitches); legs straight under the body on thin lips.
- Add: WOLF (library canine 'wolf'), a second grazing ibex in the meadow (shot 26-27), a 3D low-poly skyscraper (50 storeys, grey with window grid, ink) for shot 6.

## C. Shot list (times = VO seconds, words.json take 2). Camera ~30 mm, held + slow push, 0.42 s glides.
| # | t | VO | Picture (show it literally) | Camera |
|---|---|----|------|------|
| 1 | 0.00 | When a snow leopard | Mum grazing in flowers, head down; leopard creeping low behind the rock pile | Medium 3/4, both in frame |
| 2 | 0.86 | attacks, | Leopard bursts out mouth open (snarl), Mum's head snaps up, scared | Same, quick push |
| 3 | 1.70 | the mountain goat does the one thing that should kill her. | Mum sprints to the cliff lip, leopard chasing, she leaps onto the thin lip | Side tracking with them |
| 4 | 4.66 | She runs out along a ledge | Mum running along a thin lip across the sheer face; leopard skids to a stop at the lip | Side, medium-wide |
| 5 | 5.88 | just two fingers wide, | EXTREME CLOSE-UP: hoof on the lip; MEASURE graphic: white dimension arrows across the ledge top + "2 FINGERS" with a two-finger icon | Macro, ledge edge across frame |
| 6 | 7.24 | on a cliff taller than a 50-storey building. | Pull back + down: whole face to the gorge floor; a 3D 50-storey skyscraper rises beside the face to the same height; "50 STOREYS" | Wide, slow pull-back |
| 7 | 10.14 | And the leopard can't follow her up. | Leopard reaches onto the lip, paw slips, pebbles fall, it backs off and lashes; Mum above looking down | Low at the lip looking up |
| 8 | 12.18 | That's because her whole body is built for cliffs, | Mum standing full-body on a lip, proud | Medium side, slow push |
| 9 | 14.86 | starting with her hooves. | Glide down the leg to the hooves | Push to hooves |
| 10 | 16.36 | Each one splits in two, | MACRO hoof filling the frame: the two toes visibly SPREAD apart as it lands | Macro front 3/4; arrows "split" |
| 11 | 17.78 | with a hard rim that hooks onto tiny edges, | Hoof lands on a tiny rock edge, the hard rim catches it | Macro side; arrow "hard rim" |
| 12 | 20.16 | and a soft, rubbery pad that grips like a climbing shoe. | Hoof lifts showing the sole; the pale pad squashes as it presses down | Macro low; arrow "soft pad" |
| 13 | 23.72 | That's the climbing hoof. | Hold macro | LABEL CLIMBING HOOF + pop |
| 14 | 25.40 | But grip alone won't stop her sliding down a steep slope. | Mum on a steep slab going DOWN, starts sliding, grit and pebbles skitter | Side, slab steep across frame |
| 15 | 28.16 | So on the back of each leg, | Close on the back of the hind leg, dewclaws highlighted | Close behind |
| 16 | 30.32 | she has two little extra toes that dig into the rock like brakes. | IN ACTION: she slides, dewclaws dig in, scrape lines + grit spray trail, she stops | Close side tracking the slide |
| 17 | 33.78 | That's the dewclaw. | Hold on the dug-in dewclaws | LABEL DEWCLAW |
| 18 | 35.22 | But on a cliff, one wrong step is the end. | Looking straight down a VERTICAL face past Mum on the narrowest lip, mist far below; a rock chunk breaks under one hoof and falls away; she rebalances (legs planted, straight) | High, steep top-down past her |
| 19 | 37.98 | So her eyes have wide, sideways pupils | Eye macro, bar pupil | Macro; arrow |
| 20 | 40.20 | that see almost all the way around her, | Top view above her head: the yellow VIEW CIRCLE (320 deg, blind spot behind) sweeps open around her | Overhead |
| 21 | 42.48 | and they stay level even when she bends down, | Head lowers to sniff a foothold; pupils rotate to stay horizontal; level dashed line | Close side |
| 22 | 44.88 | so she spots every foothold without turning her head. | Footholds ahead light up one by one (rings) | Over her shoulder along the route |
| 23 | 47.92 | That's the panorama eye. | Back to eye close-up with the view circle | LABEL PANORAMA EYE |
| 24 | 49.76 | And as dangerous as it looks, | Mum bounding up the face | Wide |
| 25 | 52.02 | the cliff is the safest place for her and her newborn kid. | Nursery: kid runs to Mum, nuzzle, bleat | Medium |
| 26 | 54.72 | Because down in the meadow, | Glide down to the meadow, CLOSE: an ibex grazing in flowers | Medium, meadow level |
| 27 | 55.84 | leopards and wolves can sneak up from any side. | Leopard creeps from the rocks (left), WOLF from the trees (right), both pounce; red arrows from the sides | Medium wide, both predators in frame |
| 28 | 58.86 | But she can run up cliffs so steep, | Mum bounding UP a steep face | Low looking up |
| 29 | 61.00 | and along ledges so narrow, that nothing can chase her there. | Mum running a thin lip; leopard stuck at the lip below | Side wide |
| 30 | 64.26 | That's the escape terrain. | Hold wide | LABEL ESCAPE TERRAIN |
| 31 | 66.10 | Her kid is too small to outrun anything, | Kid close: tiny, wobbly legs; it tries a run and stumbles | Kid eye level |
| 32 | 68.20 | so she keeps it on a ledge so high and so narrow | Camera rises up the face to the nursery, kid on it under the overhang | Rising |
| 33 | 71.14 | that no leopard can reach it. | Leopard at the bottom looks up, jumps, falls back | Low wide, kid above in frame |
| 34 | 72.96 | That's the nursery ledge. | Hold | LABEL NURSERY LEDGE |
| 35 | 74.72 | And one day, her kid will learn that... | Kid peers over, takes its first step out onto a thin lip; camera glides toward the meadow (loop to shot 1) | Medium, glide out |

## D. Checks to add
- hoof contact: a planted hoof's sole within 1 cm of the surface (no levitation); no leg-bone flips frame to frame.
- camera clearance: camera >= 0.5 m from rock, subject in frame every frame, subject height >= 1/3 frame in medium shots.
- every graphic in post must draw (post pass asserts each beat's anchors were found).
