# Beaver v3 camera study (aadi's reference for the wombat; study it, don't copy)

Source: `renders/beaver-v3/final/beaver_v3_round6.mp4` (latest round, 109.6 s, 1080x1920, 60 fps).

- `beaver_cam_sheet_1..4_*.jpg`: one frame every 0.5 s with the source time on each tile, 30 s per sheet.
- `beaver_night_transition_14.5-20.5s_5fps.jpg`: the sunset-to-moon beat ("One night"), 5 frames a second.
- `beaver_winter_transition_84-92s_4fps.jpg`: the season change ("But then winter comes"), 4 frames a second.

Note: round6 runs about 1.4 s (at "one night") to about 7 s (late film) later than `src/words_raw.json`, so go by the captions on the tiles, not by words_raw times.

## Hard cuts
**None.** I ran `scdet` at threshold 8 over the whole film and found zero cuts. Every change of place or time is a camera move: a tilt, crane or orbit, sometimes with a world change happening while the camera moves.

## Sunset to moon ("One night", about 16.9-18.5 s): what to copy as an idea
1. **16.9 s:** on "inside", the camera starts craning up out of the den cutaway. The sun comes into the top of frame and the ground slides down out of frame.
2. **17.1-17.3 s:** the camera is now on the sky, in a wide view with treeline hills at the bottom. It is still day blue, and the sun is high and centre-left.
3. **17.5 s, "one":** the sky gradient goes to dusk (purple on top, pink at the horizon) while the sun sinks toward the treeline.
4. **17.7-17.9 s, "night":** the sun is gone and the sky is darker purple. The moon comes up from behind the clouds on the right and the first stars appear.
5. **18.1-18.3 s:** deep navy with stars and the moon up in the sky. The camera starts tilting down to the stream at night.
6. **18.5 s, "the wolf":** the camera lands on the wolf at the stream, now in night light.
- **Total:** the camera holds the sky for about 1.4 s, and the whole day-to-night colour change plays inside that hold. The sun sets and the moon rises in the same frame. The colours are three clean flat gradients (day blue, then purple/pink dusk, then navy with stars), each lasting about 0.4 s.
- **Night to day** is the same trick in reverse at 21.0-21.5 s: the camera is on the sky (navy, moon), it turns pale morning blue and the sun reappears, then the camera tilts down to the beaver cutting the tree.
- **Why it works:** there's no cut and no fade. The camera physically looks up, the sky changes while we look at it, and the camera looks back down. The viewer stays in one continuous space, and the sky is the "clock".

## Season change ("But then winter comes", about 86-90 s)
- 85.7-86.0 s: the camera rises from the den cutaway to a high 3/4 aerial over the stream and dam.
- 86.5-88.2 s: the camera stays aerial and drifts slowly. The grass bleaches to snow from the edges inward while we watch, over about 1.5 s.
- 88.5-89.7 s, "freezes": ice plates spread from both banks to the middle until the pond is white.
- 90.0-90.2 s: the camera dips down through the ice into a side cutaway under the ice, with the surface still in frame.
- **Same principle:** hold one camera on the place and let the world change on screen, then move on.
- **"So in the fall" (92.5-93.5 s) and back to winter (98.5-99.0 s)** reuse the sky look-up: the camera tilts up to a plain sky with the sun, the trees below turn orange (fall) or white (winter) while we look up, and then the camera tilts back down. The sky look-up is the film's single device for every time jump: night, morning, fall and winter.

## General camera habits (all 4 sheets)
- **One continuous camera.** It glides during each line and makes a fast 0.3-0.5 s move to the next subject.
- **The animal is whole in frame,** usually 15-35% of the height. Close-ups (the beaver's teeth on the tree at 22-23 s, the wolf's head at 84 s) are reached by pushing in during the line, not by starting cropped.
- **Den and underwater action is a side-on cutaway** with the surface strip and sky at the top, so inside always reads as inside (21, 30-70, 90+ s).
- **Camera heights:**
  - About 0.5-1.5 m at animal level, looking 10-25° down.
  - High 3/4 aerial (about 4-6 m, 35-50° down) for the stream and dam work (24-30 s, 86-90 s).
- **The wolf beats:** the wolf is full body walking through the stream, kept in the middle third (7-12 s, 18.5-20.5 s). The camera trucks alongside it, and when the wolf sticks its head in, the cutaway shows the den and the wolf together in one frame.

## For the wombat (aadi's v3.1 notes 3, 7, 8, 17, 24)
- **Note 7 (sun goes down):**
  - Use the beaver's look-up trick: crane up to the sky on the line before, then play day blue to pink/purple dusk to navy with stars and the moon, about 0.4 s each, about 1.4 s in total.
  - The sun sinks behind the treeline as the moon rises from the other side, in the same frame.
  - Then tilt down onto the wombat at night.
  - Use a round, smooth sun disc (aadi called ours "too low poly").
- **Note 3 (midday "looks like a cut"):** the same idea in reverse. Tilt up to the sky, let the sun climb to overhead and the light harden, then tilt down.
- **Notes 15, 16 and 17:** keep the animals whole in frame and push in during lines, rather than cropping.
