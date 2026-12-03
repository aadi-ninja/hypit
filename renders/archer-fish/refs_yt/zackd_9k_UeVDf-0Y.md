# Reference study: Zack D, "ducks sleep with half a brain" (YouTube Short 9k_UeVDf-0Y)

This study was measured frame by frame on Mohit's laptop on 2026-12-03. The video, frames and audio stay on that laptop, under `renders/archer-fish/refs_yt/`, and are not in the repo.

**What it is:** 1080x1920, 30 fps, 859 frames, 28.7 s, realistic 3D. Narration is word-synced to the burned-in captions.

## Method and limits

- **Frames:** every frame was extracted at 30 fps.
- **Cuts:** ffmpeg `scdet` gave a scene-change score for every frame.
- **Camera motion:** zoom (scale change per frame) and pan were measured between each pair of consecutive frames. I did this on 180x320 grey frames with the caption band masked out, using a brute-force scale search plus phase correlation.
  - The scale search stops at x1.12 per frame. Faster pushes read as 1.120, so their true speed is higher than shown.
  - "whip/blur" means frames too motion-blurred to track: a whip-pan or a very fast push.
- **Word timing:** the whisper word timestamps did not finish because the model download was too slow. Word timing below comes from the burned-in captions, which change on each spoken word or phrase, read frame by frame.

## Shot table (measured)

Frames are 1-based, at 30 fps. "Zoom" is how much bigger the subject gets over the event: x2 means twice as big. "Peak" is the fastest per-frame scale.

| Frames | Time (s) | Camera event | Zoom | Easing (where the peak speed is) | Transition | Caption at that moment |
|---|---|---|---|---|---|---|
| 1-62 | 0.0-2.1 | Slow drift over the line of ducks, top-down 3/4 view | ~x1.0, pan 0.5%/frame | constant | (start) | "As the ducks settle" / "into a line" |
| 63-67 | 2.10-2.23 | Whip push, forward and right (blurred) | x1.19 | - | **whip** (5 frames) | "to sleep" |
| 68-114 | 2.23-3.80 | Push from the line to 2 ducks under the moon, then sideways to one duck | **x3.4 over 47 frames** (peak 1.12/frame at the start) | ease-out | - | "to sleep", "the one on" |
| 118-163 | 3.90-5.43 | **Push-in from the duck's face to an extreme close-up of the eye** | **x10.6 over 46 frames** (1.035 → peak 1.075 at frame 140 → 1.035) | ease-in-out | - | "the right side", "keeps its", lands on "outer eye" |
| 164-179 | 5.43-5.97 | Hold on the eye ECU while the eyelid opens (the eye itself animates) | x1.0 | - | - | "outer eye", "open" |
| 180-202 | 6.00-6.73 | Hard cut, then whip to the front view of the duck's head, slight push | x1.16 | ease-out | **hard cut + whip** (~6 frames) | "open" / "and its inner eye" |
| 203-248 | 6.77-8.27 | Locked ECU of the other eye: the eye closes, then a tiny pull-back | x0.88 | - | - | "and its inner eye", "closed" |
| 249-272 | 8.30-9.07 | Hard cut, whip pull-back to the whole line of ducks, then whip into the left duck | x0.62 then x1.05-1.17 | - | **cut + 2 whips** (~23 frames) | "while the one", "on the left does" |
| 273-296 | 9.07-9.87 | Push-in on the left duck's eye (it closes) | **x1.57 over 24 frames** (peak 1.06) | ease-out | - | "on the left does" |
| 297-308 | 9.87-10.27 | Whip to a 3/4 head shot | x1.2 | - | **whip** (~12 frames) | "the opposite" |
| 309-330 | 10.27-11.00 | Push-in on the head (eye open) | **x1.8 over 17 frames** (1.06 → 1.005) | ease-out | - | "the opposite" |
| 331-345 | 11.00-11.50 | Hard cut, whip back to the group, fast push to one duck | x0.84 then x1.25-1.66 | - | **cut + whip** (~15 frames) | "And this is because" |
| 346-373 | 11.50-12.43 | **Push-in on the duck's head, and the head becomes the glass cutaway** (see below) | **x5.0 over 28 frames** (1.12+ → 1.01) | ease-out | the x-ray dissolve happens during the push | "And this is because" → "each duck's brain" |
| 374-444 | 12.4-14.8 | Very slow push on the brain (+0.5%/frame); the orange halves and the dashed split line draw on | ~x1.1 | constant | - | "each duck's brain", "is split in half" |
| 445-461 | 14.80-15.37 | Slow orbit/pan around the brain | x0.93, pan +19%w | ease-in-out | - | "with part of it" |
| 462-541 | 15.4-18.0 | Slow orbit continues; the green wash crosses one half, which turns dark navy | ~x1.0 | constant | - | "shutting off", "into a deep sleep" |
| 542-569 | 18.03-18.97 | Orbit to the other side of the brain | x1.10, pan -52%w | ease-out | - | "and the other", "staying" |
| 570-606 | 19.0-20.2 | Slow drift; green glow and sparks on the awake half | ~x1.0 | - | - | "wide awake" |
| 607-627 | 20.23-20.90 | **Exit:** pull back to the glass head, then whip into the eye while the glass turns back to feathers | x0.92, then x1.37 | ease-out | **whip** (~21 frames) | "so the open eye" |
| 628-657 | 20.93-21.90 | Locked ECU of the open eye | x1.0 | - | - | "can scan" |
| 658-675 | 21.90-22.50 | Hard cut, whip to a low shot of the ducks by the water, fast pull-back | x0.40 over 12 frames | ease-out | **cut + whip** | "for predators" |
| 676-858 | 22.5-28.6 | Story beat: a predator arrives and the ducks flee. Handheld-style pull-backs and pushes | x0.55-x1.42 | mixed | - | (no captions near the end) |

**Rhythm:** about 5 hard cuts in 28.7 s (at 6.0, 8.3, 11.0 and 21.9 s, plus the start). Every hard cut is hidden inside a whip of 5-23 frames. There is a camera change or push about every 1.0-1.5 s, and the camera is never locked for more than ~1.5 s, except the eye ECU holds (~1 s each).

## When it zooms and when it cuts

- **Zoom in** to reveal a detail that the narration names next (the eye, the eyelid, the brain). The push starts 0.5-1.5 s before the word and settles as the word lands.
  - Examples: the push from frame 118 lands at frame ~160 on "outer eye"; the brain push lands at frame ~360 on "brain".
  - Big reveal pushes go x5-x10 over 28-46 frames, with peak speed 6-12% per frame.
  - Settling pushes go x1.5-x1.8 over 17-24 frames and ease out.
- **Whip** to change subject or side (left eye to right eye, ducks to brain). A whip is 5-23 frames and hides the hard cut inside it.
- **Slow constant drift** (0.5% per frame) during explanation holds, so the frame is never static.

## Captions (measured on 347 frames)

| | Value |
|---|---|
| Vertical position | Centre of the text line at **77.5% of frame height from the top** (p10-p90 77.1-77.6%), i.e. 22.5% up from the bottom |
| Text height | ~2.5% of frame height for the measured core (x-height); cap height ~3% |
| Width | 27-60% of frame width (median 46%) |
| Words per caption | 2-3 (e.g. "into a line", "the right side", "each duck's brain") |
| Style | White, bold rounded sans, soft dark drop-shadow, no outline box, no background |
| Motion | None. Each caption swaps when its phrase is spoken; no pop or scale animation |

## The cutaway (x-ray/dissection) step by step

The cutaway runs from frame 331 to 627, 11.0-20.9 s.

1. **Lead-in (frames 331-345, ~0.5 s):** on "And this is because", a hard cut inside a whip goes to the group of ducks, then a fast push to one duck.
2. **Reveal (frames 346-360, ~0.5 s):** the push continues into the head at x5 over 28 frames, easing out. During frames ~352-358 (6 frames, 0.2 s) the head's feathers and skin dissolve into a **clear blue glass shell**:
   - The rest of the body stays real: feathers, bill and neck.
   - The **brain inside is fully opaque, lit and textured**, with dark tissue around it.
   - The reveal finishes on "each duck's brain".
3. **Explain with colour, not labels (frames 360-606, ~8 s):**
   - **"is split in half":** both hemispheres glow **orange** with a rim light, and a **dashed white line** draws down the midline over ~0.7 s.
   - **"shutting off":** a **green wash** sweeps across one hemisphere over ~0.5 s, which then turns **dark navy** ("into a deep sleep").
   - **"staying wide awake":** the other hemisphere gets a green glow plus small **white electric sparks**.
   - The camera never stops: there is a very slow push (+0.5%/frame), then orbits of about -50% of frame width over 25 frames.
   - **There are no text labels and no arrows.**
4. **Exit (frames 607-627, 0.7 s):** a short pull-back shows the glass head (x0.92), then a whip into the eye (x1.37, ease-out). The glass turns back to feathers during the whip, landing on "so the open eye".

**Total time inside the cutaway:** ~8.7 s of a 28.7 s film, the longest single beat.

## Rules to copy, only where they are needed

1. Push in to the detail **before** the narration names it, and land on the word. For a reveal, use x5-x10 over 1-1.5 s with an ease-in-out curve. For a settle, use x1.5-x1.8 over 0.6-0.8 s with an ease-out.
2. Hide a cut inside a 5-12 frame whip with motion blur. Do not use plain hard cuts.
3. For an inside view: push into the body part and dissolve its skin to clear tinted glass over ~6 frames while still pushing. Keep the organ opaque and lit, and keep the surroundings real. Explain with colour changes and one simple graphic (a dashed line). No text labels. Hold ~5-9 s with a slow orbit, then exit with a pull-back plus whip while the skin comes back.
4. Never fully lock the camera during explanation; keep a 0.3-0.5% per frame drift.
