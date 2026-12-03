# Reference study: Bru3D, "raising newborn puppies / the whelping box" (YouTube Short TZrML7oGRI4)

This study was measured frame by frame on Mohit's laptop on 2026-12-03. The video, frames and audio stay on that laptop and are not in the repo. YouTube only allowed a 480x854 copy at 30 fps; the original is 1080x1920 at 60 fps.

**What it is:** 5044 frames, 168.2 s, toon/line-art 3D (flat colours, black outlines). It is one continuous set: a laundry room with a whelping box and a playpen.

## Method and limits

- Same method as the Zack D report: every frame extracted, an ffmpeg `scdet` score per frame, and per-frame zoom and pan from a scale search plus phase correlation.
  - Flat toon colours make the tracking noisier than on realistic footage. Treat a single-frame value as rough and the run totals as reliable.
  - Scale per frame is capped at x1.12 in the search.
- The whisper word timings did not finish (the model download was too slow), so word placement comes from the captions.
- **Session cut short:** the motion table below lists the measured camera events. A shot-by-shot line for every caption was not finished.

## Cut rhythm

- The highest `scdet` scores across all 5044 frames are low: under 4 everywhere except frames 4460-4496 (148.7-149.9 s, 5-9) and frame 5031 (167.7 s, 6.8).
- For comparison, Zack D's hard cuts score 7-12.
- **So Bru3D has essentially no hard cuts.** The whole 168 s is one continuous camera with about 69 measured moves. Two short motion-blur transitions sit around 148.6 s and 167.6 s.

## Measured camera events (a selection; 69 in total)

| Frames | Time (s) | Move | Zoom | Pan (whole run) | Easing |
|---|---|---|---|---|---|
| 434-444 | 14.4-14.8 | Pull-back | x0.85 | -6%w | ease-out |
| 2524-2538 | 84.1-84.6 | Push-in | x1.29 | +8%w | ease-out |
| 2624-2664 | 87.4-88.8 | Slide across with pull-back | x0.51 | -65%w | ease-in-out |
| 2687-2717 | 89.5-90.6 | Slide back with push-in | x1.59 | +59%w | ease-out |
| 2870-2913 | 95.6-97.1 | Big crane-out (whole room) | x0.27 | -96%w, +32%h | ease-out |
| 2958-2989 | 98.6-99.6 | Push-in to a detail | **x3.1 over 32 frames** | -32%w, +27%h | ease-in |
| 3067-3101 | 102.2-103.4 | Pull-back | x0.41 | +34%w | ease-in-out |
| 3317-3376 | 110.5-112.5 | Long push-in to a detail | **x4.5 over 60 frames** | +26%w, -36%h | ease-in |
| 3381-3418 | 112.7-113.9 | Pull-out and travel | x0.47 | +93%w, +62%h | ease-in-out |
| 3679-3728 | 122.6-124.3 | Travel with push | x1.62 | -108%w, -73%h | ease-in-out |
| 3869-3933 | 128.9-131.1 | Crane-out to the whole playpen | x0.34 | -72%w, +51%h | ease-in-out |
| 4444-4457 | 148.1-148.6 | Fast slide | x1.54 | -104%w | ease-in-out |
| 4613-4645 | 153.7-154.8 | Travel and push-in | x1.85 | +96%w, +34%h | ease-in |
| 4989-5021 | 166.3-167.4 | Final pull-back | x0.47 | +3%w | ease-in-out |

**Pattern:**
- The camera moves from one object to the next (the dog, the box wall, the floor, the heat lamp, a puppy, the scale, the bowl, the playpen) with travelling dolly or crane moves of 1-2 s.
- Each move ends with a gentle settle, then a slow drift while the line about that object is spoken.
- A push-in to a detail is x1.3-x4.5 over 15-60 frames (0.5-2 s). A pull-out to re-establish the room is x0.3-x0.5 over 35-65 frames.

## When it zooms and when it cuts

- **It almost never cuts.** A new idea means the camera **travels** to the object the narration is about. Time jumps are shown with labels ("day 1", "week 3", "day 10", with a ▶▶ fast-forward icon), not with cuts.
- **Push in** when the narration points at a small thing: the heat lamp, the rail, the water bowl, the scale.
- **Pull out** to re-establish the whole room before the next topic. A pull-out happens about every 20-30 s.

## Captions (style read on full frames, position measured on several frames)

| | Value |
|---|---|
| Vertical position | Text centre at **~68% of frame height from the top** (y ≈ 584 of 854 on the 480x854 copy), i.e. ~32% up from the bottom. Automatic detection across 1009 frames gave a median of 67.6%. That detection is noisy because the white line-art confuses it, but it agrees. |
| Horizontal position | Centred |
| Text height | Ascender height ~32 px of 854 = **~3.7% of frame height**; x-height ~22 px = ~2.6% |
| Width | One word ≈ 18-21% of frame width ("floor" 85 px, "often" 95 px, on a 480-wide frame) |
| Words per caption | **1 word** (karaoke-style, one at a time); occasionally 2 short words ("the cold", "and cry") |
| Style | Lowercase. White fill with a **thick black outline** (~3 px at 480 wide, i.e. ~7 px at 1080). Bold rounded geometric sans (Poppins-like). No shadow box, no background. |
| Motion | None. The word swaps in place on each spoken word; no pop, bounce or colour highlight. |

**Other on-screen text:** separate from the captions, placed next to the object it names.
- Labels: bold **yellow text with a black outline**, a little bigger than the captions ("day 1", "whelping box", "16 in / 41 cm", "85 °F / 29 °C", "heat lamp", "guard rail").
- Colour-coded variants: red ("heat lamp", "puppy mush"), green ("washable bedding"), cyan ("potty area").
- Pop-up cards: a weighing scale showing "1.1 lb / 500 g".
- A progress bar with a label ("3-12 weeks", "with mom").
- Small icons: red X, red "!" rings, a "?" bubble, a green check, a no-sitting sign.

## Rules to copy, only where they are needed

1. **Caption placement:** centre the caption line at ~68% of frame height from the top. Use one word at a time, lowercase, white with a thick black outline, a bold rounded sans, cap height ~3.7% of frame height, centred, and no animation.
2. Keep the camera continuous and **travel** to what is being explained instead of cutting. Use a push of x1.3-x3 over 0.5-1 s to land on a small detail, and an ease-out at the end of each move.
3. Re-establish with a pull-out (x0.3-x0.5 over ~1.5-2 s) when the topic changes.
4. Put labels next to the thing in yellow with a black outline, separate from the captions; keep them short (1-3 words or a number with units).
