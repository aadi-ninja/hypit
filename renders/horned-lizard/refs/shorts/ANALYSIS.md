# Reference Shorts: camera, zoom-ins, captions, cutaways

Two Shorts aadi sent on 2026-12-03, measured frame by frame. The evidence is in `<video_id>/sheets_allframes` (every native frame, labelled with frame number and time) and `<video_id>/stills_0p5s` (1080 px tall, every 0.5 s).

| | Zack D. Films: Why Ducks Sleep With One Eye Open | bru3D: Never Skip this Rail in a Puppy Box |
|---|---|---|
| id | 9k_UeVDf-0Y | TZrML7oGRI4 |
| length, fps | 28.7 s, 30 fps, 720x1280 | 168.2 s, 60 fps, 720x1280 |
| look | photoreal 3D | flat 2D-look cel shading, isometric set |

## 1. Camera, and how they zoom in while explaining

**Zack D. puts the camera on the word.** Each time the voice names a body part, the camera is already pushing into it. The framing changes every 1-2 s:
- 0.0-2.0 s: high wide dolly over the line of ducks ("as the ducks settle into a line").
- 2.5-4.5 s: drops to duck-eye level, close on one duck ("the one on the right side").
- 4.5-6.0 s: macro push straight into the eye, which fills the frame exactly on "outer eye open". 7.5-9.5 s is the same for "inner eye closed" (the eyelid closes on the word).
- 8.5 s and 10.5-11.5 s: fast swish moves with motion blur, back out to the line and in again. The move itself is the transition, so there's no plain hard cut.
- 12.0-20.5 s: the cutaway (section 3). The camera orbits slowly around the organ while the voice explains.
- 20.5-21.5 s: pulls back out to the open eye on "so the open eye can scan", then goes wide for the payoff (predator, 22-28 s).

The pattern is wide, then in to the part on its word, a hold while the line explains it, then out to wide when the action starts again.

**bru3D glides around one set.** The whelping box is shot as one connected place with slow orbits, dollies and crane moves. Real cuts are rare. While explaining, it:
- dollies close to the thing named and holds there: the crawling puppy at 7-14 s, the heat lamp at 30-38 s, and a low dolly along the guard rail at 1:31-1:36 showing the puppy safe underneath;
- pulls back wide or top-down to show the fix as a whole (box size at 18-21 s, playpen layout at 1:47-1:50);
- pops in inset cards for details the set can't show: weight on a scale at 1:05-1:13, a puppy close-up at 2:23;
- puts labels and measurements right next to the object ("16 in / 41 cm", "3 ft / 90 cm", "heat lamp", "guard rail"), plus time tags ("day 1", "week 3") and progress bars.

## 2. Captions (aadi: copy bru3D's position)

| | bru3D (copy this) | Zack D. |
|---|---|---|
| words per caption | **1** (one word at a time, in time with the voice) | 2-3 |
| vertical position, centre of text | **~68% of frame height** (y ≈ 875 of 1280, see `bru3d_caption_grid_31s.jpg`, red lines every 5%) | ~77% (y ≈ 990 of 1280) |
| horizontal | centred | centred |
| style | white, bold rounded sans (Poppins-like), thin dark outline, small soft shadow, no box | white bold sans, soft shadow, no box |
| text height | ~53 px of 1280 (~4.1%) | ~45 px |

For our 1080x1920 film: one word, centred at x = 540, y ≈ 1305. Letters about 80 px tall (font size around 100 px), white, bold and rounded, with a 3-4 px dark outline. Object labels stay separate: coloured bold text next to the object, as bru3D does.

## 3. Cutaway / dissection (aadi: only where it is needed)

Zack D., 12.0-20.5 s, "each duck's brain is split in half ... wide awake":
1. The camera pushes into the head and the head turns into a **clear glassy shell** (blue fresnel edge). The real organ shows inside, with faint neighbouring anatomy (a red airway).
2. On "split in half", both halves light up orange with a dashed centre line.
3. On "shutting off into a deep sleep", one half turns dark blue-grey. On "wide awake", the other glows green, with small spark lines.
4. A slow orbit through the explanation, then back out to the real eye.

So the colour changes land exactly on the words, the cutaway lasts about 8 s of a 29 s film, and it is used once, only for the one thing you can't see from outside.

## 4. What this means for the horned lizard film (suggestions)

Word times are from `src/vo/words_locked.json`.

**Cutaway, needed:** the blood squirt, 57.7-66 s. "She squeezes the veins in her head shut, until the pressure bursts tiny vessels around her eyes, and a jet of blood shoots out of her eyelids."
- Push into her head while the hawk holds her, and turn the head into a glassy shell. The veins at the back of the head pinch shut on "squeezes the veins in her head shut".
- On "pressure", red builds up in the vessels around the eye. On "bursts tiny vessels", small bright bursts.
- Back to the real skin on "a jet of blood shoots out", so the squirt itself plays for real into the hawk's face.

**Cutaway, optional and short:** "gulps air and puffs herself up", 44.1-49 s. A 2 s glassy-body view showing air filling her chest as she swells. Leave it out if it slows that beat.

No cutaway anywhere else. Per aadi, only where it is needed.

**Zoom-ins on the words** (continuous glides, no hard cuts, per the wombat lesson):
- "a crown of sharp horns on her head" (10.5-12.1 s): macro push to the horns.
- "spikes down her back and sides" (12.1-13.5 s): glide along the spine.
- "her spotty brown back matches the dirt" (19-20.9 s): pull up to top-down so her back blends into the ground.
- "her colors don't match" (39.8-41 s): push in on her pale-sand mismatch.
- "puffs herself up, fat and spiky, horns out" (46-49 s): close as she swells.
- "squeezes ... jet of blood" (57.7-66.4 s): the cutaway above, then out to frame the hawk's face.

**Captions:** move to bru3D's spot and style from section 2.

Transcripts are in `<video_id>/<video_id>.whisper.en.vtt`, one cue per word, made with Whisper because YouTube refused the subtitle download (HTTP 429).
