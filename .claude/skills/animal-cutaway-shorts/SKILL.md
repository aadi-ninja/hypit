---
name: animal-cutaway-shorts
description: Make a bru3D-style 3D "how animals build their home" YouTube Short (cutaway diorama, toon shading, gliding camera, narration) in Blender code, through approval gates, rendered on the owner's GPU.
---

# Animal cutaway Shorts: the full reference

This is the playbook for making a 9:16 YouTube Short in the style of the channel **bru3D**: a cute 3D animal builds or fixes its home step by step, each step solves the problem the last one created, and the camera glides through one connected cutaway set while a narrator explains it.

Everything here comes from producing "How a beaver builds its home" (beaver v3, Nov 2026): what the owner (aadi) asked for, what was approved, and every mistake made along the way. Read the whole file before starting a new video. The never-again list at the end matters most.

---

## 1. Hard rules (non-negotiable)

1. **Visuals are made in code in Blender. They are never AI-generated** (no image or video models for frames, textures or characters). AI voice (ElevenLabs) and AI sound effects are fine.
2. **Reuse recurring environment models; build the rest fresh.** Trees, pines, bushes, rocks, flowers, grass, water, ground and soil cutaway, sky, clouds, hills and other recurring set pieces come from the asset library (section 6a). If a model fits the new video, use it directly. If it needs a change (season, species, scale, palette), modify it in the library or as a variant, then use it. Characters, story-specific props and the story's set layout are built new for each video. Lessons, tools and scripts always carry over.
3. **All renders and test frames run on the owner's GPU** (Remote Control session on their PC), never on a cloud CPU. A cloud frame takes 1.5–3 min, and the 4050 takes about 1 s. The cloud may only edit scripts and scene files.
4. **Gates are approved by the owner, in order.** Never start the next gate (and never start the 30 s sample or the final) without the owner's approval.
5. **standards.md only changes when the owner approves a lesson.** Record proposals elsewhere (lessons file or tech notes).
6. **"Stop" means stop everything immediately**, including the Remote Control session on the PC. Then confirm in one line. Don't start building until the owner has finished giving instructions. If they say "wait" or "don't build yet", wait.
7. **Look at every frame you send.** Never report "fixed" based on an automatic check alone. Automatic checks passed while visible faults still shipped.

---

## 2. Approval gates and workflow

| Gate | Deliverable | Approve before moving on |
|---|---|---|
| 1. Script | Locked script plus fact sources | Story logic, hook, payoff |
| 2. Voiceover | ElevenLabs VO plus word timings | Voice, pace, no hiss |
| 3. Characters + environment | Turnarounds, expressions, walk/swim cycles, environment stills, colour check | Look, proportions, clean motion |
| 4. Storyboard | One rendered frame per beat on the real set, plus an animatic with VO | Beats, framing, labels |
| 5. 30 s sample | First ~30 s fully animated, final quality | Motion, camera, audio |
| 6. Final | Full length at 60 fps, 1080x1920 | Everything |

Each gate has a checklist (section 10). Tick every item before sending and send the ticked list with the gate.

**Exception the owner granted once:** when time was short (a mentor demo the next morning), the owner said: "if the 30 s sample takes more than 1 h, do the full video instead." Give honest time estimates up front so the owner can make that call.

### Turnaround discipline (the owner is very sensitive to slowness)
- Give a **rough time estimate before starting** any long step, and run a **live ETA window** on the owner's desktop (section 8).
- **Batch** all of the owner's notes into one round. Don't fix one note per round trip.
- In fix rounds, **re-render only the frames at fault** and splice them into the existing frame sequence before the mux. A full re-render happens only when an environment or character change touches every shot.
- Small look tweaks (colour, brightness, outline width, camera nudges) are done directly on the PC, where a test frame takes seconds.
- Check the whole frame for side effects so a fix doesn't reopen an old complaint (removing the waterfall made the river look cut off).
- Use the GPU fully: the owner said "use 90% GPU or CPU, idc". Run checks in parallel processes and run 2–3 viewport render instances.

---

## 3. The bru3D style (target: match it 1:1)

Study material is in the project files under `bru3d-study/` (breakdowns of 11 shorts, frames and stats). Key findings:

### Story formula (script)
- **Hook:** "If a [animal] [does simple thing], it already has a [home]…". It opens on the animal *doing* the first action (digging), not on the finished result.
- **Problem → solution chain:** every beat is "But [new problem]… So [he builds X]."
- **Reveals:** "That's the ___." Each one names a part, and a yellow label pops in.
- **Real stakes:** babies or family, a predator (wolf), and a moment where it goes wrong (the wolf sticks its head in).
- **Payoff:** the predator fails on screen ("the wolf walks right over them and never knows they're there"), and the ending loops back to the first line.
- Pace about 170–180 wpm, with pauses trimmed. Beaver v3 ran 109 s, with the VO sped up so the result is 0.91 of the original length.
- Every sentence has to be showable on screen. Include fact sources.

### Camera (most important lesson)
- **bru3D never cuts.** One connected set, and the camera *glides* between beats: pans, push-ins, pull-backs and lifts. A cut detector found 0–1 cuts in 140 s of his videos.
- Inside each beat, the camera pushes in slowly with a little drift. Use a small lift arc and motion blur on the glides between beats.
- Time and season pass **in place, without cutting**:
  - Day to night: the camera tilts up to the sky, the sun sets (dusk orange, then night blue), the moon rises and stars fade in. Then it tilts back down to the action. Keep it **snappy, about 1 s**, because slow felt wrong.
  - Winter: leaves fall, snow starts, the grass and sky turn wintry, and ice spreads in from the banks. It must look like real ice forming.
- The high three-quarter cutaway view, with the subject filling the frame.
- **The key story action is always in frame.** The ending needed the wolf on the ice *and* the family below in the same frame.
- The sky never shows below the horizon. Extend the ground and backdrop under every camera.

### Look
- Toon shading, "look A" (owner's pick): soft bru3D colours, a flat base plus one shadow tone with a constant ramp, and ink outlines from an inverted-hull Solidify (about 3.6–4 px).
- Palette: sky `#cdeeff` (soft gradient), grass `#9fd16b`, soils `#c08b62`, `#a5734f`, `#d8ab7e`.
- Measured saturation was about 0.44 for ours against 0.30–0.37 for bru3D. Keep it bright but not neon.
- Characters are sculpted and organic (SDF sculpt meshed into one continuous surface), never assembled from primitive shapes. Use realistic proportions, not chibi blobs.
- A fully dressed environment: trees, pines, bushes, rocks, flowers, cattails, clouds and hills. Never a bare stage.
- Cutaway: the soil is cut open to show tunnels and dens. The cut faces have **no ink lines** (they make stray seam lines). Tunnels are **irregular and organic** (noise-displaced), never bevelled boxes.
- Water: a semi-transparent tint (multiply), with no outline on water and ripples flowing in the correct direction.

### Captions, labels and graphics (2D post pass)
- Captions sit in a fixed band at about 80% of the frame height. They show 1–3 words, uppercase, white with a dark stroke, and the spoken word is highlighted yellow. Small words like "a", "the" and "to" attach to the next word.
- Labels are yellow boxes with arrows that pop in on each "That's the ___" beat, with a pop SFX. They **never overlap the caption band**.
- Use a waterline marker (dashes) where water level matters.

### Audio
- Narration: ElevenLabs (beaver used the voice "Anass", model eleven_v4), warm, quick and curious, with no hiss. Check the noise floor.
- Music: bru3D uses **"Crystal Skies (Sped Up)" by VXLLAIN, iGRES & ENXK** in every short checked (found with Shazam). The owner supplies the file. **Start it from 0:10 of the track**; `audio/mix.py` does this. Mix it about 8 LU under the voice, with sidechain ducking under speech, a fade-in and a 2 s fade-out. It's a commercial track, so warn that YouTube may claim it, and suggest adding it from the Shorts sound library at upload.
- SFX: generate with ElevenLabs (eleven_text_to_sound_v3, 1 take each). The set used was: dig, splash, bubbles, tree_fall, gnaw, sticks, mud, pop (labels), whoosh (big camera glides), growl, kits, leak, chime (sky transitions) and ice_crackle. Keep a cue sheet (`sfx_cues.json`) keyed to beats. Put a sound effect on every action.
- The final mix lands at about −16 to −14 LUFS. You can't listen to audio, so tell the owner the levels were set by measurement and ask them to listen.

---

## 4. Animation and continuity rules

These are the owner's corrections, and every one was a real failure:

1. **No sliding.** Every move uses real leg cycles with planted feet: walk, trot, swim, climb or jump. Gait phase is tied to distance travelled. A height change (the wolf going down the bank into the river) is a step-by-step descent or a hop, with the body pitched down-slope.
2. **Digging pose:** head down and forward into the soil, front paws scraping, body pushing forward in small surges, and dirt clods flying out behind. Never nose-up and gliding.
3. **Facing:** a character faces what it works on (plugging the door means facing the door).
4. **Building must look like building.** He carries each stick (in his teeth), places it, wedges it and adjusts it, and the structure visibly grows with each placement. Sticks never appear on their own.
5. **Nothing passes into the ground** unless it is visibly digging a hole first. To get up to the surface he digs upward (rears up on his hind legs, paws overhead, crumbs falling) and then climbs out.
6. **One continuous performance per character for the whole film.** At every beat boundary, the pose and position at the end of beat N equal the start of beat N+1. If a character has to be somewhere else, it walks or swims there on screen. **Never vanish, pop in or teleport.** Babies are already present when the camera first sees them.
7. **Every animated system runs on one global clock** (water ripples, flow, particles). Never use per-shot local time, because the water visibly reset at every shot change.
8. **No interpenetration:**
   - character vs set (tunnel walls, banks, trees, rocks)
   - character vs character (the beaver's head kept going over the kits)
   - props vs bodies (the branch through the beaver)
9. **Smooth motion:** cap the turn speed. No pose snaps, and no head jerks on fast turns or squeezes.
10. Feet never sink below the ground. Use flat feet (`use_inherit_rotation=False` on paw bones), world-space foot height and a small clearance.
11. Props are real objects:
    - **One stick asset everywhere: a brown stick with twigs.** Before every render, search every scene and helper for the old round leaf-disc ("lollipop") branch. It came back three times.
    - Carried branches are held in the teeth (parented to the head or jaw bone) and drag on the grass or trail underwater.
12. Expressions for every beat: calm, scared, determined, happy and sleepy.
13. **Stay behind the front cut face.** No character, paw, head or carried prop ever hangs past the front edge or side edges of the diorama (half a body in the air). Keep every path at least a body-width behind `scene['front_y']`, including turns, swims, hops and landings, where bodies swing out.
14. **Show the materials.** If the VO says "mud and stones", the viewer must see a stone pile and mud, see him fetch them (stone in the teeth, mud scraped from the bank or riverbed) and press them in, with the pile getting used up. Underwater work gets an underwater view through the front glass, never hidden behind the dam.
15. **Show the physical consequence.** Water that gets in also has to leave: plugging a flooded tunnel means the water drains slowly afterwards. Rising water visibly enters an old door before he reacts. Things he moves to pass (the vent sticks) get lifted aside and settle back after him.
16. **Openings are organic.** Doors, tunnels and vents are round, irregular holes with dirt spills, never rectangles or perfect tubes. An air vent is small and covered by a dome of many sticks (about 20) packed with mud.
17. **Predators read as a threat:** a natural gait with planted paws, stride bob, head nod and spine and tail sway. When the wolf sticks his head in, his face is level and stares straight at the family, with red eyes and a growl.
18. **Jumps and landings:** release every paw IK pin from the take-off spot during a jump, and re-plant the paws where they land (in water, on the riverbed). Pinned paws stretched the wolf's front leg back to the bank.

---

## 5. Automatic checks (run before any render; must pass)

Run them in parallel processes on the PC. Then **still look at the frames yourself**.

- **Continuity:** every frame, for every visible character, flag a jump in world position or pose (more than 5 cm, and more than 2.5x the previous frame's motion). This catches pops and teleports.
- **Collision (BVH or ray-cast):**
  - character vs set, **including trees and props**
  - character vs character
  - carried prop vs carrier
- **Facing:** at each action beat, the character's forward vector points at its work target.
- **Framing:** each beat's key subjects project inside the 9:16 frame (`world_to_camera_view`) and aren't hidden behind walls (ray-cast from the camera).
- **Sky leak:** no sky pixels below the horizon line at the bottom of any frame.
- **Scene changes:** run a scene-change detector on the finished mp4. The only jumps allowed are intentional ones.
- **Boundary (front and side edges):** no character or carried prop in front of the cutaway face (`scene['front_y']`) or past the side edges. Run it on the **whole film after the very last build**, not only the fixed ranges.
- **Asset sweep:** no leftover old prop assets (lollipop branches), and no hidden helper objects visible in viewport renders.
- **Check stills:** push 3–5 stills of the risky moments, look at them yourself, and fix what you see before the full render.

---

## 6. Technical pipeline

### Machines
- **Render PC (owner):** Windows laptop "Doflamingo", RTX 4050 Laptop GPU (6 GB). Blender 4.2.3 portable at `D:\renders\blender\blender.exe`, work folder `D:\renders`. Keep everything on D: because C: is low on space.
- **Cloud session:** scripting, file edits, ElevenLabs, research and git. It never renders frames.
- **Link:** the GitHub repo `aadi-ninja/hypit`. Build kits go to `renders/<video>/` on the working branch, and outputs are pushed back the same way. Videos over 50 MB push with a warning.

### Code layout (beaver v3 is the reference implementation; copy patterns, not scenes)
`renders/beaver-v3/src/`:
- `sdf.py`, `sculpt_beaver.py`, `sculpt_wolf.py`: SDF sculpt to mesh (`chars/*.npz`).
- `build_beaver.py`, `build_wolf.py`: mesh, materials, rig.
- `rig.py`: IK rigs and `gait()` with clearance.
- `lib3.py`: toon shader (`SHADE`), ink material, outlines, scene setup, camera and `key_outlines`.
- `env.py`: environment (river, banks, trees, sky, clouds, ripples).
- `story.py`: storyboard builder (beats from word timings, cavities as Boolean modifiers, water levels, props, moods, and the auto camera check).
- `film.py`, `film_anim.py`: the full film build and animation.
- `sb_overlay.py`: storyboard sheets and animatic.
- `words_raw.json`: ElevenLabs word timings.

`renders/beaver-v3/final/`:
- `render_vp.py`: **the fast renderer**. It skips frames already on disk, takes a frame range, and turns on motion blur only during glides.
- `post.py`: the caption, label and waterline pass, then the mux with VO, music and SFX.
- `check_continuity.py`, `check_clips.py`: the checks.
- `shots.json`: the beat list.

`renders/beaver-v3/audio/`: the music and `sfx/` with `sfx_cues.json`.

`renders/beaver-v3/tools/`: the live ETA timer and the Shazam music-ID helper.

### 6a. Reusable asset library (recurring environment models)
- **Scripts in the repo, blend on the PC.** The builder scripts live in `renders/library/` in the repo: one module per asset family (`trees.py`, `rocks_plants.py`, `water.py`, `ground.py`, `sky.py`, `seasons.py`, `props.py`), each with `build(variant=..., **params)`. There's also `build_library.py` and a `README.md` listing every asset and variant, plus a contact sheet.
- The built `library.blend` lives **locally on the render PC** at `D:\renders\library\library.blend`, which is fastest because renders run there. It's gitignored, since it's large and binary. On a new laptop, run `blender -b --python renders/library/build_library.py` once to regenerate it.
- In a new video, append or link assets from `D:\renders\library\library.blend` (or call the builders directly).
- Seed it from beaver v3 `src/env.py`, `lib3.py` and the film build: deciduous and pine trees, bushes, rocks, flowers, cattails, grass tufts, river and pond water with global-clock ripples and the multiply tint, cutaway ground and soil layers (no ink on cut faces), sky gradient `#cdeeff`, clouds, hills, the snow, ice and frost states, and the real stick-with-twigs asset.
- At the start of every video, check the library first:
  1. **Fits as-is:** link or append it directly.
  2. **Needs a change:** make a variant (new param or `variant=` name). Don't fork a one-off copy. Only overwrite the base asset if the change is an improvement for every video.
  3. **Missing:** build it in the library format, so the next video can reuse it.
- Every library asset follows the look rules (toon ramp, outlines, palette) and the never-again list (for example, no lollipop branches).
- Push library changes to the repo with a line in its README, so other laptops get them.

### 6b. Character, motion, check and audio kits (in `renders/library/`)
- **Base rigs** (`rigs/`): `rodent.build('beaver'|'otter'|'squirrel', **params)` and `canine.build('wolf'|'fox'|'dog', **params)`. Each is one smooth mesh with IK legs, flat paws, a jaw bone for carrying, and the expressions calm, scared, determined, happy and sleepy. Build each new animal fresh from a base (tune proportions, tail and palette). Never copy an old video's character mesh.
- **Motion library** (`motion/`): `apply(rig, action, frames, path=..., target=..., ground=...)` with walk, trot, swim, dig_forward, dig_up, carry_drag + `carry()`, place_and_wedge + `wedge()`, climb_down_bank, hop, turn_in_place, idle_breathe and sleep. Feet stay planted, nothing snaps, and each action continues from the last one. **Always animate with these instead of hand-moving characters along paths.**
- **Auto-check** (`checks/check_all.py film.blend --jobs 4`): continuity, collision (set, trees, characters, props), boundary (front cut face, set `scene['front_y']`), facing, framing, sky, assets (lollipops or helpers) and foot slide. It must exit 0 before any render reaches the owner. Tag scenes (`kind`, `carrier`, `scene['beats']`) so the checks are precise.
- **Audio kit** (`audio/mix.py --vo vo.wav --cues cues.json --out mix.wav`): Crystal Skies **from 0:10 of the track** (where the song begins), about 8 LU under the voice and ducked, with fades, plus SFX cues, giving about −14 to −16 LUFS. The SFX set and its prompts are in `audio/SFX_LIST.md`. The music file is kept at `D:\renders\library\audio\crystal_skies_sped_up.mp3`.

### Rendering: use the viewport method
- `blender -b … render.render()` uses the GPU, but rebuilds the whole scene on the CPU every frame. That was about 1.5 s of a 2.2 s frame (5k objects plus a live boolean), with the GPU at 3–8%. A full film took about 4 h.
- **Viewport (OpenGL) render** keeps the scene on the GPU: 0.77 s per frame with the GPU at about 85%. A full 109 s film at 60 fps (6,576 frames) takes about 1.5 h, and faster with 2–3 instances on interleaved frame ranges.
- Before using it, set `hide_viewport` on helper objects. Compare one test frame against a normal F12 render.
- Command: `D:\renders\blender\blender.exe film.blend --python render_vp.py -- --out frames --range a-b`
- **Fix rounds:** re-render only the changed frame ranges and splice them into the previous round's frames, then mux. Only a change to the environment or a character design forces a full render. List the ranges up front, and widen them by about 0.5 s on each side so splices are invisible.
- **Plan all scans before the render starts.** Run every check (including the full-film boundary scan) on the final build first, fix everything it finds, then render once. In round 6, scans run mid-way forced two rebuilds and a render restart, adding an hour.
- Work at 30 fps until the final. The final is 60 fps, 1080x1920, H.264, plus AAC audio.

### Storyboard (Gate 4), fast
- Render one frame per beat on the real set with the approved characters, at half resolution on the GPU, never drawings.
- Add the 2D overlay (captions band, labels and arrows) in PIL, and make the animatic with ffmpeg (frames held per beat with the VO).
- It should take about 20–30 min. Beaver v3 took 2 h and 7 round trips, which is unacceptable.

---

## 7. Communication

- Lead with the result or the ask. Short, plain sentences. The owner skims.
- Give **honest time estimates** before long work, and keep an updated ETA.
- Report honest remaining issues with every delivery, and never claim something is fixed without looking.
- Don't ask questions you can answer yourself. If the owner gives a rule ("under 1 h do X, else Y"), follow it.
- Attach deliverables (mp4, sheets). Keep files in `D:\renders\` and the repo.

---

## 8. Live ETA timer

Keep an always-on-top PowerShell window on the owner's desktop titled "<video> ETA", showing the finish time in the owner's time zone (IST).

**One loading bar per step** (build, scans, checks, stills, render, final check, splice and mux, push), each driven by real progress (frames on disk, the mux frame counter, files scanned), not by a guessed timer. The owner was annoyed when one total ETA kept rising.
- Give the estimate per step, add a margin for checks that may find new problems, and say so up front.
- If the finish time moves, the window shows the old time, the new time and the reason, and tell the owner in one line.
- Use plain step names. Internal labels like "r6c" confused the owner; if a version label is shown, explain it ("build 3: after the last 4 fixes").
- Keep the PC awake during long jobs (the laptop slept mid-mux once). Ask the owner before changing power settings.

The window reads `D:\renders\eta.json`. The scripts are in `renders/beaver-v3/tools/`. Start it for every long job, and switch it to DONE at the end.

- **Plan file:** `D:/renders/eta_plan.json` lists the steps. Each has a name, `status`, a padded `est_min` and how progress is measured: `kind: frames` (files `f_NNNNN.jpg` inside `ranges` in `dir`), `kind: log` (regex matches or the last number in a log, out of `total`) or `kind: time`. `parallel: true` steps aren't added to the total. The header of `eta_daemon.py` shows the full format.
- `pythonw -I D:/renders/hypit/renders/beaver-v3/tools/eta_daemon.py` runs in the background and writes `eta.json` every 5 s (remaining time = measured rate x work left).
- `python stage.py "Patch render"` starts a step, `python stage.py "Patch render" done` finishes it, and `python stage.py "Final check" est=12` re-estimates one.
- `python stage.py --why "+6 min: 22 boundary spots re-pathed" --old 09:30 --new 09:36` logs why the finish time moved; the window shows it.
- `Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-NoExit','-File','D:/renders/hypit/renders/beaver-v3/tools/eta_window.ps1'` opens the always-on-top window (one bar per step, each step's time left, the total and the finish time in IST). Set the plan's `title` per video.

Music ID helper: `python -I shz.py <folder_of_wav>` runs Shazam (`pip install shazamio`) on 12 s windows and writes `shazam.json`. It rate-limits after about 6 clips. Get the audio with `python -m yt_dlp -f bestaudio -x --audio-format wav -o "%(id)s.%(ext)s" <url>`, from the PC, because YouTube blocks the cloud.

---

## 9. Never-again list (every mistake from beaver v3)

**Process**
1. Rendered previews on a cloud CPU instead of the owner's 4050.
2. A simple fix took 45 min. The storyboard took 2 h and 7 round trips, 4 of them on water colour.
3. Used `blender -b` rendering, so the GPU sat at 10% and the film took 4 h. Use viewport rendering.
4. Re-rendered whole clips or the whole film for small fixes.
5. Didn't stop instantly on "stop". Started building before the owner finished instructing.
6. Fixes reopened old complaints (removing the waterfall made the river look cut off).
7. Reported "fixed" from automatic checks while visible faults shipped. The checks only caught jumps, not collisions, facing, framing or assets.
8. Lost time to own bugs, like a ghost outline layer that turned the ground black.

**Story, camera and look**
9. Hard cuts everywhere, and "frequent cuts" was even written into the standards. bru3D never cuts.
10. The hook opened on the finished den instead of the beaver digging, and it was framed small and off-centre.
11. Night and ice flipped instantly, and later the day-to-night change was too slow.
12. The water animation reset at every shot change.
13. The river sat too low and narrow, like a well. Banks too high.
14. Wrong tunnel logic: the first door must stay above water, then get sealed, and the new tunnel is dug below the waterline.
15. The den was too flat and small, the tunnels too perfect, and the shaft straight vertical with stray lines.
16. Wrong sky colour, and sky visible below the banks.
17. A waterfall the owner didn't want, and the river flowed the wrong way.
18. Water looked like a navy slab, then lilac, then too dark (an outline on the water and alpha emission). Use a multiply tint with no outline.
19. Thin outlines in the turnaround (outlines keyed with the camera at the origin).
20. An unrealistic pond freeze (white slabs sliding in).
21. At night only the sky darkened, not the ground.
22. The ending's key action (the wolf over the family) was out of frame.

**Characters**
23. A twisted wolf walk, and feet sinking into the grass.
24. Characters vanished and reappeared between beats, the wolf disappeared mid-beat, and the kits popped in.
25. The wolf slid into the river and looked like it floated on the water.
26. The wolf walked through a tree.
27. The beaver's head went into tunnel walls and over the kits, over and over.
28. He dug nose-up while sliding.
29. He stood backwards at the mud plug.
30. Air vent: first dug sideways, then the shaft showed as a column of dark dots, and he sank through the ground.
31. Head jerks on fast turns and squeezes.

**Props**
32. Lollipop branches three times. Only the autumn one was replaced, and the dam and vent ones were missed.
33. The carried branch floated beside him, passed through his body and lay flat instead of upright.
34. Nothing looked built: sticks appeared while he stood still.
35. Branch-gathering wasn't understandable. Show the purpose, such as dragging branches to a labelled food cache and eating from it in winter.

**Audio**
36. Levels were set only by measurement. Always ask the owner to listen.

**Rounds 5 and 6**
37. The wolf's walk looked stiff and unnatural. Use the natural gait from section 4, rule 17.
38. Doors and the vent were rectangles, the vent was too big and had too few sticks.
39. "Mud and stones" were said but not seen. The packing happened behind the dam.
40. The old door was plugged, but the water behind it stayed. Nothing drained.
41. The beaver passed through the vent sticks on his way down instead of moving them.
42. The wolf's front leg glitched after landing in the water (paws still pinned to the bank).
43. The wolf's head pointed down into the tunnel instead of staring level at the family.
44. The beaver and wolf hung half out of the front of the diorama on turns, swims and hops.
45. Checks were run in pieces during the render, so new problems kept appearing, the film was rebuilt twice and the ETA rose twice. Run every check on the final build before rendering.
46. The last boundary scan covered only the fixed ranges, not the whole film.

---

## 10. Gate checklists

### Gate 1: Script
- [ ] The hook follows the formula ("If a [animal] [does X], it already has a [home]…") and opens on the action.
- [ ] Real stakes: babies, a clear threat, and a moment where it goes wrong.
- [ ] Each step solves the problem the last one created ("But… So…").
- [ ] "That's the ___" reveals, each with an on-screen label.
- [ ] Payoff: the babies are safe and the threat fails on screen. The ending loops to the first line.
- [ ] Facts are accurate, with sources listed. Every sentence is showable.
- [ ] About 170–180 wpm, with the target duration stated.

### Gate 2: Voiceover
- [ ] Word-for-word match with the locked script.
- [ ] Warm, quick and curious, with emphasis on the stakes lines.
- [ ] Pace about 170–180 wpm after trimming, with no dead pauses.
- [ ] No hiss, clicks or room noise (noise floor checked).
- [ ] Pronunciation right, and word timings exported.

### Gate 3: Characters + environment
- [ ] A turnaround for each character (front, side, three-quarter, back) next to a real reference photo.
- [ ] Realistic proportions, a single sculpted surface, no seams or poke-through.
- [ ] Ink outlines and interior detail lines, toon shading with one shadow tone, and soft cast shadows.
- [ ] An expression set for each beat.
- [ ] Walk, trot and swim cycles: no sliding, no sinking, no limbs through the body.
- [ ] A fully dressed environment at the right scale, sky colour right, no sky below the horizon.
- [ ] Colour check next to a bru3D frame (saturation and value measured).
- [ ] GPU render test with seconds per frame stated.

### Gate 4: Storyboard
- [ ] A beat list locked to the VO word timings.
- [ ] One rendered frame per beat on the approved set with the approved characters.
- [ ] The camera path is planned as **one continuous glide** (no cuts), with sky transitions in place.
- [ ] Threat and babies share the frame at key beats, and the ending action is in frame.
- [ ] Label, arrow and caption positions are shown, with nothing over the caption band.
- [ ] Every contact point and character path is planned (no pops, no passing through anything).

### Gate 5: 30 s sample
- [ ] Built from all the approved gates.
- [ ] All the section 5 checks pass, and stills of every contact moment have been looked at by eye.
- [ ] Captions and labels are correct. The audio is the VO plus ducked music plus SFX on every action.
- [ ] The look matches Gate 4. The known weak spots are listed honestly.

### Gate 6: Final
- [ ] Full length at 60 fps, 1080x1920, rendered with the viewport method on the GPU.
- [ ] Every Gate 5 note fixed, with only the faulty frames re-rendered.
- [ ] check_all (including boundary) passes on the **whole film** from the last build, not only the fixed ranges.
- [ ] Loudness about −14 to −16 LUFS, and a seamless loop point.
- [ ] The never-again list (section 9) swept.
- [ ] Cover frame, title and description ready.
