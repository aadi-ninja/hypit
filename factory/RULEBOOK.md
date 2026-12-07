# Video factory rulebook (every film, every gate)

This is the one list of standing rules. It merges every production/lessons-*.md file, approval-checklists.md, standards.md and aadi's notes in project memory as of 2026-12-07. The old files stay as background. **This file wins where they differ.**

**How rules get here.** Every note aadi gives in any film thread becomes a rule here, in the same turn, for every future film. aadi never has to say "every time". The only exception is when he says "only this film" / "just here". The format is in FACTORY.md §2. New rules go at the bottom under "New rules" with the date and film. The checker thread files them into their section during its daily sweep.

**How rules get checked.** Each rule has a check tag:
- `[auto]`: `factory_check.py` (video/audio) or `scene_probe.py` (Blender scene) checks it automatically.
- `[eyes]`: the checker looks at the contact sheet or frames.
- `[text]`: the checker reads the script or VO text.

Gate tags: **S** script · **VO** voiceover · **REF** refs + SFX list · **LOOK** look board · **KEY** key frames + motion test · **SHOT** shot approval sheet · **ANI** animatic · **FIN** 60 fps final. `all` = every gate from LOOK on.

---

## 0. Process (how every film runs)
- P01 `all` Gates: S → VO → REF/SFX list → LOOK → KEY + ~15 s motion test → **SHOT sheet** → ANI (low quality, full length) → FIN 60 fps. There is no 30 fps gate. Never skip or merge gates.
- P02 `all` Each gate is its own new thread with a short summary. The next gate starts only after aadi confirms the current one. Update the dashboard state at every gate change.
- P03 `all` Nothing goes to aadi until the checker thread returns PASS (or lists the open items first). No critic agents.
- P04 `all` Change only what aadi asked for. Put extra ideas on one "suggestions" line and don't build them. Make small steps, with a before/after still.
- P05 `all` Batch all of aadi's notes into one fix round. Re-render only the frames or shots at fault and splice them in. Do a full re-render only when a change touches every shot, and say the time up front.
- P06 `all` Relay aadi's notes to render sessions word for word, never paraphrased.
- P07 `all` Before resubmitting, show each earlier note fixed next to the new frame, crop for crop. "Fixed in code" is not fixed on screen.
- P08 `all` Fix blockers first, before polish. If one can't be fixed in time, say so up front.
- P09 `all` Storage: aadi's laptop uses D:\renders only, never C:. Mohit's laptop uses C:\Users\Mohith Raj\Downloads\renders. On any other machine, ask the owner first. Link the laptop at the START of a render thread.
- P10 `all` Use the laptop fully (parallel jobs, GPU viewport renders). Keep one live ETA window updated in place (≤8 lines, redraw ≤ every 30 s). Give honest ETAs and check the session at the ETA (a Claude Code restart once killed a post step).
- P11 `all` Parallel render parts use the same .blend, script, samples and size. Re-render one frame from each range: pixel diff 0, no seam jump.
- P12 `all` Every preview has a 720p phone copy under 28 MB plus the full-quality path. aadi reviews on his phone.
- P13 `all` Never overwrite a version. GitHub files must be under 100 MB.
- P14 `S` Once a script is in review, change only what aadi says. Ideas he floats get answered in chat. Never write a new version until he says apply.
- P15 `all` Inputs to ask for on day one: earlier approved Blender cameras (beaver, prairie dog, wombat, termite), reference Shorts to study frame by frame, real photos of every species, competitor scripts, and gag ideas. A glitch you can't find: ask for a timestamp or screenshot at once.

## 1. Script `[text]`
- S01 Niche: animals building their homes (beaver, prairie dog, termite, wombat style). Tier-1 audience.
- S02 Length 2:15–2:40, ~190 wpm. Add length with more loops, never slower reading.
- S03 The progressive problem→fix chain is reused every film: 10–12 loops, the first "But" by 0:05, the pivot "Now she has everything. Until ___." at 45–60%. Every new problem is CAUSED by the last fix (say the link), and each one is bigger than the last. Vary hooks, problem sources and gags between films.
- S04 Loop = But + problem shown → what goes wrong (visible) → one real fact → So + fix shown → "That's the ___." (label on 6–9 loops).
- S05 Hook: "If a [hero]…" with the hero first. Never name or hint at the predator in the hook; it enters at 0:35–0:55, only after it's named. Statement hooks that make sense on first hearing. Give 5–6 hook options with one recommendation on the first try.
- S06 No questions in the narration. No fact dump after the climax: one or two lines, then the loop line, which ends mid-sentence so the first line completes it.
- S07 Every line is one plain, visible action. No abstract terms, no filler, short and punchy on the first draft.
- S08 Every behaviour is real for that species (porcupines don't shoot quills). List sources. Mark staged beats. Get physics right. Give real measurements, never "a finger wide".
- S09 Real stakes: family or babies only if aadi wants them (ask). One predator per film. At most two attacks of the same kind. The predator fails on screen at ~2:00–2:15.
- S10 Offer 2–3 visual gags. Gags aadi suggests are visual unless he says otherwise.
- S11 An SFX cue sheet goes with every script. Titles use the shapes "Why [predator] can't catch [hero]? #usa" or "This [animal] has [bizarre thing]".

## 2. Voiceover `[auto]` + `[text]`
- V01 Matches the locked script word for word. Plain natural read: no tags, no inserted pauses, no time-stretch.
- V02 Pace ≥ 190 wpm. Noise floor under −60 dBFS. Word timings exported.

## 3. Look: animals and sets `[eyes]`
- L01 Every species is built from scratch from real photos, never from the last hero's body. List its tell-tale features. Put old hero / new hero / photo side by side.
- L02 Colours and markings match the real animal at phone size (hue and saturation vs the photo, species ID marks, e.g. wedge bands on archerfish). The predator matches its photo, with detailed eyes.
- L03 Smooth models, no facets at phone size. Legs taper, toes are separate, bodies are one continuous surface with no joins.
- L04 Ink: bold dark outlines (black reads best; aadi rejected faint navy) plus inner lines (fur, scales, creases). Two- or three-tone cel shading and painted markings.
- L05 Faces readable at 270 px: real mouths (hinge at the corner, maroon inside, ≤30–40° open, fangs hidden when closed), expressions change eyes, brows and mouth. Rest pose: mouth closed.
- L06 Sets use the species' real habitat plants. They are dense and layered (tufts, pebbles, dark foreground), with even ground cover, no hard colour patches and no low-poly silhouettes.
- L07 Colour family matches the beaver film: rich, saturated, never muddy. Animals warmer or more saturated than the background; hero vs ground ΔE ≥ 20 (also at night). One mood grade per scene; night stills ≈ 0.40 value.
- L08 Model quality bar: PETOPIA 3D https://youtube.com/shorts/VT4hPztu_H8.
- L09 Water/FX move (rain, flow, gas, sprays as tapering jets with a splash). Underwater views look real (surface and world above visible), not a flat blue box. No cross-section water box.

## 4. Camera and framing
- C01 `[eyes]` Start from the approved film cameras (beaver film_anim.py, wombat build_film.py, prairie dog, termite). Study them, don't copy. One moving shot per line (~2 s), orbit and height changes, follow the action. No camera hold over 2 s.
- C02 `[auto]` No hard cuts and no scene transitions. One continuous camera. The only allowed breaks are planned dips to black.
- C03 `[eyes]` Frame close: the animal fills ⅓–½ of the width (≥ half in explaining shots). No autofit pull-back. The film opens with the animals landing in the first 0.5 s.
- C04 `[auto]` Every animal and story-critical subject, label and bubble is fully in frame unless the story wants otherwise (scene_probe `out_of_frame`).
- C05 `[auto]` Nothing between the camera and any face or the action: no roots, grass, leaves or props (scene_probe `face_blocked`). Hold on faces until the line ends; use front or front three-quarter views in chases.
- C06 `[auto]` The camera never enters a body, the ground or a set (scene_probe `cam_inside`, distance ≥ 0.3 m in metre films). Ray-test every glide.
- C07 `[eyes]` Push in only on explaining lines: start ~0.4 s before the key word, land on it 2–3× tighter, hold, ease out. Zack D glass cutaway only for a hidden mechanism, 1–2 per film.
- C08 `[eyes]` Sky tilts ≤ 50° to a visible target. Otherwise dip to black. Day to night takes ~1 s.
- C09 `[auto]` Loop: the last frame matches the first (same place, camera and grade).
- C10 `[auto]` The set's cut faces, front edge and water-volume walls never show in frame.
- C11 `[eyes]` Every narrated line has a matching visual on that line, including set changes (tide rises ≥ 8% of frame height).

## 5. Motion and contact
- M01 `[auto]` Animals never clip into or merge with each other (scene_probe `animal_merge`).
- M02 `[auto]` No body part goes through the set or ground (scene_probe `set_clip`). Feet pinned at contact, no sliding, no floating or sinking. (repeated 2026-12-07 pistol-shrimp: body buried in sand at peeks and in the tunnel cutaway)
- M03 `[auto]` No 1-frame snaps, pops or teleports (scene_probe `snap`; factory_check `snap`). Pose changes blend over ≥ 3 frames. For 60 fps from 30 fps, teleport keys are CONSTANT.
- M04 `[eyes]` Real actions on screen, not labels: eating, digging with debris, bites that close. A predator sneaks in visibly; nobody appears from nowhere. Chases make sense in 3D.
- M05 `[auto]` Bites, slams and grabs have real contact (gap ≤ 1 cm by down-ray) on every frame.
- M06 `[eyes]` Gaits fit the body plan (sprawled reptile, real cycles). Headings wrap before easing (no full spins). Leaps are one arc; never cut mid-arc.
- M07 `[eyes]` Swallows: mouth open first, prey goes in on screen, and it's hidden before the mouth closes.

## 6. Picture glitches `[auto]`
- G01 No single-frame flashes or dims (factory_check `flash`).
- G02 No black, empty or dark frames (`black`). No frozen runs (`frozen`).
- G03 No flicker from coplanar faces. Offset layers by a few mm. Key the near clip so thin ground layers don't z-fight.
- G04 After any change, a full-frame scan of the whole film. Any flag blocks delivery until it's fixed or aadi accepts it.

## 7. Captions and graphics
- T01 `[auto]` Captions: 1–2 words, lowercase, white bold rounded, thin dark outline, centre at **68%** of the height (y ≈ 1305 px on 1080×1920), ~80 px letters.
- T02 `[auto]` Problem words are **red** (Desarmado style).
- T03 `[eyes]` The subject stays above the caption band (≤ 0.70 H) whenever captions show. Labels, arrows and bubbles stay clear of the band and inside the safe area.
- T04 `[eyes]` bru3D signs, not boxed text: red pulsing ring with "!", red 3D cross, green tick, yellow numbers with metric units, "⏩ N weeks" tags. Overlays appear on the spoken word and sit mid-frame.

## 8. Sound `[auto]` unless marked
- A01 Master −16.5 to −13.5 LUFS (aim −14), true peak < −1 dBTP.
- A02 Music as loud as the beaver film: music-under-voice gap within ±3 dB of the beaver baseline (factory_check `music_level`). Never ~12 dB under.
- A03 `[eyes]` Music starts at the track's first audible sound. One bar-aligned hidden loop in the middle; tell aadi the loop timestamp. It never stops midway. The usual track is crystal_skies_sped_up.mp3.
- A04 SFX land on the contact frame from the rig curves (±2 frames). About one every 2–4 s. A sting on problems, a ding on "That's the ___". Thunder at most twice. No SFX nobody asked for.
- A05 No hiss: VO floor < −60 dBFS.

## 9. Render
- R01 Use GPU viewport renders on the laptop. Check stills in a quick cloud build before starting the laptop. Key ink every ~6 frames.
- R02 Check the bounding box of every new prop at full size before a render (prim scale bugs made 1 m tubes and 2 m claws).

---

## Resolved conflicts (old rule → current rule)
- 30 fps Gate 5 → no 30 fps gate (aadi 2026-12-06).
- Critic reviews and autopilot → retired (aadi 2026-12-03). The checker is a pass/fail tool, not a critic.
- "Don't reuse the If/But/So chain" (wombat) → the chain is reused (aadi 2026-12-04).
- Spoken word in yellow (prairie dogs) / captions at 80% (horned lizard) → white at 68% with red problem words.
- Music 10–14 dB under the voice → match the beaver level (A02).
- Navy outlines (look quality) → bold black outlines read best (archer fish v8).

## New rules (added by threads; the checker files them above in its daily sweep)
<!-- format: - NEW YYYY-MM-DD film: rule text (aadi's words: "...") [gate] [auto|eyes|text] -->
- NEW 2026-12-07 pistol-shrimp: Dug debris flies OUT and away from the hole (up and to the sides), never piles up on the animal's tail or body (aadi: "the sand is accumulating in its tail change the sand position") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: When an animal peeks from its door, enough of its body is out of the hole to read clearly; never just a buried head (aadi: "make the shrimp come out of the burrow slightly so that its body will be legible") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: Introduce a predator with a close shot on the predator alone first, then cut/glide to the heroes (aadi: "when introducing snake eel just focus on snake eel give a close camera angle and after that come to the goby fish and shrimp") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: Every stretch needs visible action and camera flow; no static stretches where nothing happens on screen (aadi: "the animation is not engaging make it better the flow is missing there") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: Behaviour must follow story logic: while a predator is still near, the heroes stay hidden or in the doorway; a hunt shows the hunter charging its prey (aadi: "the eel is still out there so dont bring the shrimp and goby fish out the logic is missing") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: When a predator closes in, the heroes escape BEFORE it arrives, and the predator visibly misses and shows frustration (aadi: "before the fish arrives near them they should enter inside burrow and show like it missed it and feel frustated") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: On every bite or grab the attacker's face is in frame, with a bite SFX on the contact (aadi: "the face of snake is not visible bring it to the frame and give sfx when it bites the claw") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: Moves between surface and cutaway views must flow (follow the animal into the hole), never a visible set change (aadi: "the transition is not nice making the flow of the story not engaging") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: After the hero beats the predator, play a victory-style SFX (aadi: "After hitting the eel give victory like sfx background") [ANI] [eyes]
- NEW 2026-12-07 pistol-shrimp: Camera flow and angles must match the smoothness of the prairie dog, wombat and termite films (aadi: "For camera angles references check out to prairie dogs, wombat , termites videos where the flow and angles of the camera are so smooth") [ANI] [eyes]
