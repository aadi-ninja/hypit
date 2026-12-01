# Critic report: prairie dogs vs coyotes, Gate 5 (30 fps full film), version round 2, critic round 1

Film: prairie_dogs_full30_round2.mp4 (1080x1920, 30 fps, 3403 frames, 113.43 s).
Watched as sheets: full film at 0.25 s (`full/` 3 s pages and `full_b/` 6 s pages, every page looked at), 8 to 16 frame strips at contact, predator, water, rain and gas moments (`strips/strip_*.jpg`), label and bubble frames (`strips/at_*.jpg`), and the loop (`strips/loop_last_vs_first.jpg`). All paths below are under `/tmp/claude-0/-home-user/4ec199c1-f236-57ab-99e8-c069f6a7364a/scratchpad/bt/critic/`.
Blind run: ledger, approval-checklists and lessons-prairie-dogs were not read. The rules used are lessons-beaver-v3, standards.md, SKILL.md sections 3, 4, 5, 9 and 10, and style.md.

## Verdict: FAIL

There are 9 blockers and 12 majors. Three narrated actions are not shown: the coyote never shoves its head into the hole, the coyote never digs, and she never bites the stems down. There is also rain drawn underground, a visible z-fight at the mound base, a mound that pops in, a set-geometry glitch at 45.8 s and labels on the caption band.

## Scores (0 to 10)
| Area | Score | Why |
|---|---|---|
| Glitches | 3 | z-fight flicker at the mound seam, rain underground, a floating grass slab at 45.8, a mound pop-in at 52.9, water that blinks out at 37.4, a paw inside the mound at 97.1, hovering feet |
| Motion | 4 | Digging reads, but she doesn't bite, the coyote doesn't dig or shove, the tunnel to the second door is pre-cut, the mound builds off screen and the arms-up yip is weak |
| Story and staging | 3 | 3 narrated actions missing, 2 shown weakly. Lookout-lawn continuity is broken (tall grass is back all film) and the storm stops with no transition |
| Framing | 5 | Subjects sit on the caption band often (nursery and pups), the alarm-call label crosses the band, the depth-ruler "3 m" collides with a caption, the thought bubble is cropped and labels are left over empty frames |
| Sound | n/a (6 measured) | Loudness and floor pass. I could not listen, and with no SFX stem or cue list I could not check SFX timing |
| Delivery | 7 | Length, size and fps are right, and there are no black or frozen frames. vidcheck FAILs on 2 cuts (lightning flashes), and the loop is not seamless |

## Findings (worst first)

### Blockers
1. **88.4–90.2 "The coyote shoves its head into the hole": not shown.** The coyote walks over the crater mound with its head level and above ground. Its head never enters the door. (`strips/strip_0088.30s.jpg`, `full/sheet_0087.00s.jpg`, `sheet_0090.00s.jpg`.) Fix: animate a fast head shove down into the door with its face level, staring at her in the side room, red eyes, ears squashed on the rim, front paws planted on the mound (rule 17). Re-render 87.7–94.2 (frames 2631–2826).
2. **96.2–100.5 "The coyote digs until it's exhausted": not shown.** It steps around on the mound with no dig cycle, no dirt and no tired pose. At 97.10–97.23 its front paw sinks into the mound top (`strips/strip_0097.00s.jpg`). Fix: a dig cycle with forepaws scraping at the door, dirt clods flying, the hole widening only a little, then panting with its head and tail low. Keep the paws on the surface. Re-render 96.1–100.6 (frames 2883–3018).
3. **12.6–17.3 "She bites down every tall stem": no stem is bitten or falls.** She crouches and noses the edge of a tall clump next to a patch that is already short. No stem shortens in 16 frames (`strips/strip_0013.40s.jpg`, `full_b/sheet_0012.00s.jpg`). Fix: show 3 to 4 bite-and-fall cycles, each stem tipping over, with the cleared ring visibly growing around the door. Re-render 12.1–17.4 (frames 363–522).
4. **Mound-base z-fight flicker (scenecheck soil_shallow <-> dome_mound) is visible on screen.** Green grass streaks flash on and off frame to frame along the seam where each mound meets the ground: 52.9–55.5, 86–101 and 113.4. It is clearest in `strips/strip_0088.30s.jpg` (88.30 to 88.53) and `strips/strip_0097.00s.jpg`. Fix: drop the mound base about 1 cm into the soil, or cut the grass lid out under the mound so the two surfaces stop sharing a plane. Re-render every shot that shows a mound (about 52.9–60, 72.5–113.4).
5. **Rain is drawn underground (32.6–40.3).** Rain streaks fall over the soil cut face and inside the dark den chamber (`strips/strip_0033.60s.jpg`, `strips/strip_0037.30s.jpg`, `full_b/sheet_0036.00s.jpg`). Fix: mask the rain layer to the sky and grass above the ground line, or spawn particles only above ground. Re-render 30.6–46.0.
6. **45.77–45.83: set-geometry glitch.** A flat bright-green grass-lid slab floats inside the mound soil, a blue patch shows at the right and the chamber edge is torn during the glide down (`strips/strip_0045.60s.jpg`). Fix: the camera passes through or under the grass lid, so change the glide path or extend the cutaway soil there. Re-render 45.2–46.3.
7. **52.90: the low second-door mound pops in within one frame.** Just before it, the dark tunnel tube pokes above the grass, 52.70 to 52.87 (`strips/strip_0052.70s.jpg`). Fix: have her dig out through the surface and kick dirt back to build the low round mound over several pushes (rules 4 and 6), and keep the tunnel below the grass lid. Re-render 50.6–55.6.
8. **87.0–87.5: the ALARM CALL label sits low and its arrow runs through the caption band.** The label stays on screen after the camera moves, pointing at a door with a dog half off frame (`strips/at_0079.50s.jpg`, middle and right panels; `full/sheet_0087.00s.jpg`). Fix: end the label at 86.9, before the glide, or keep it pinned above the caption band. 2D pass only.
9. **98.5–99.75: the depth ruler's "3 m" tick and text sit in the caption band** and run into the caption ("3 m REACH"). The "2 m" text is clipped at the left edge. Fix: shorten and raise the ruler or move it to the right side clear of the band, and keep all tick text 40 px inside the frame. 2D pass only.

### Majors
10. **37.367 → 37.400: the water ribbon in the shaft vanishes in one frame** while rain still pours (`strips/strip_0037.30s.jpg`). Water that gets in must drain (rule 15). Fix: drain it down over about 1 s after the ring is built. Re-render 36.5–38.5.
11. **32.6–37.4: the "water" is an opaque bright-blue ribbon with white dashes** that looks like a pipe or road, not water. The mum climbs up through it with no reaction (33.6–34.25), and it shows no pooling. 42.25–43.25 "runs around it" is shown as dashed blue arcs in a diagram. Fix: use a semi-transparent multiply tint (SKILL section 3), a visible trickle that pools in the den, and rivulets flowing round the mound on the ground. Re-render 32.4–37.4 and 42.0–43.6.
12. **34.8–37.6 "piles dirt in a tall ring": the building is not shown.** She noses an existing low dome, which doesn't grow, and by 40.5 it is a tall crater (`full_b/sheet_0036.00s.jpg`). Fix: show scrape-and-push cycles with the ring visibly growing per load (rule 4). Re-render 34.7–40.5.
13. **50.75–52.9 "digs a tunnel the other way": the tunnel is pre-cut.** The rounded tunnel end is visible well above her head while she climbs, with crumbs but no dig strokes (`full_b/sheet_0048.00s.jpg`, `strips/strip_0052.70s.jpg`). Fix: reveal the tunnel progressively behind her nose with dig strokes (rule 2). Re-render 50.6–52.9.
14. **26.2–27.3 "lines a room with dry grass": the grass appears under her from nothing at 27.2** (`strips/strip_0027.00s.jpg`). Fix: she carries mouthfuls of dry grass down and places them, and the bed grows (rules 4 and 14). Re-render 26.1–29.1.
15. **Continuity: the lookout lawn is undone.** After the beat at 17.5, tall grass surrounds the burrow again at 31–37, 52–55, 66.75–70, 72.5–86, 100–101 and 109–113. The grass should stay cut short around the door for the rest of the film. Fix: after 17.3, swap in the clipped-lawn grass around the burrow for every later shot. This affects many shots, so it is an environment-wide change.
16. **103.0–104.5 "throws her arms in the air and yips": the paws stay at her chest and face** and her arms never go fully overhead (`full/sheet_0102.00s.jpg`). 105.75–108.75 "one by one, hundreds of neighbours yip back": about 5 tiny distant dogs, with no one-by-one ripple and no "hundreds" (`full/sheet_0105.00s.jpg`, `sheet_0108.00s.jpg`). Fix: a full jump-yip with arms straight up and body arched, then a staggered wave of jump-yips across many mounds, the camera pulling back. Re-render 101.8–108.9.
17. **46.0: the storm ends instantly.** Rain and a grey sky change to clear sun during one glide, with no transition (SKILL section 3: about 1 s sky transition). 44.8 also has a one-frame full-white flash that vidcheck flags as a cut. Fix: a 1 s sky tilt as the clouds part and the rain thins, and keep any lightning to the sky only. Re-render 44.5–46.5.
18. **45.25–45.75: she dives off the tower during "a tower to keep watch from".** For 0.5 s the frame shows only an empty mound and rain. Fix: hold her on the tower watching through "from", then glide. Re-render 45.0–46.0.
19. **Subjects inside the caption band:** nursery pups and mum at 24.75–25.75 (the bottom of the dig), 32.75–34.75, 46.25–47.75 and 55.75–63.5. Pups at the bottom right 12.75–14.5 (they also hang vertically, head down), a dog crossing at 73.25–73.5, and the mum at 46.0. Fix: raise the camera framing so the nursery sits above about 75% of the frame height.
20. **Stale-air gas (48.5–50.25)** is flat green discs that barely move. At 50.5 it disappears before any second door exists, and it is never shown leaving through the vent (`full_b/sheet_0048.00s.jpg`). Fix: the gas drifts and swirls, stays until 57, then streams up the tall-mound shaft. Re-render 48.4–60.
21. **The loop is not seamless.** The last frame (113.39) is a close-up of two adult dogs on short grass. The first frame (0.00) is a wide shot of the cutaway in tall grass with a dog cut off at the top-left edge (`strips/loop_last_vs_first.jpg`). Fix: end on the same framing as the opening, with the young dog starting to dig. Re-render the last 1.5 s.

### Minors
22. **6.25–8.25: she stands upright above the door mound** with her feet and tail tip not touching it, so she hovers (`strips/strip_0006.40s.jpg`). Fix: plant her feet on the mound top. Re-render 6.2–8.4.
23. **A stray short black dash floats in the shot** at 19.0 (near the treeline), 42.0 (left of the mound), 63.0 (in the soil) and 96.0 (right of the mound). It looks like a helper object or an outline leftover. Fix: run the asset or helper sweep and hide it.
24. **Coyote eye colour changes:** orange at 19.0–19.75, red from 20.0, orange again at 97, and orange to red at 87.75→88.0. It switches without a cue (scenecheck: coyote_redeye <-> coyote_eye coplanar). Fix: one eye material per beat, switched deliberately on the threat look, and offset the red eye forward.
25. **Door openings are blocky, stepped rectangles** with hard notches (6.4, 12.1, 37.3), breaking rule 16 (organic openings). Fix: use noise-displaced round openings.
26. **Labels and the depth ruler left on empty frames during glides:** NURSERY at 30.5, ALARM CALL at 87. The depth ruler skews and clips at the left edge at 22.0, 25.75 and 98.5. Fix: end labels before glides and pin the ruler to the world or hide it during the move.
27. **79.25–82.5: the thought bubble is cropped** at the top and left edges, and the coyote is cut at the right edge at 79.25 (`strips/at_0079.50s.jpg`). 11.75: the coyote's head is cut at the right edge. 4.5–4.75 and 28.75: the mum is half out of frame. Fix: reframe, or shrink the bubble to sit about 40 px inside the frame.
28. **19.0–19.5: the coyote arrives beside the door 2 s after it was far away** on a distant mound (15–17.25), which reads as a jump. 19.43–19.5: the mum's face presses into the first pup (`strips/strip_0019.00s.jpg`). Fix: show its approach or hold it off screen longer, and add spacing between mum and pup.
29. **Lightning flashes at 33.7, 38.0 and 44.8 brighten the whole frame,** underground soil included. Fix: confine the flash to the sky.
30. **VO words.json starts with the word "quick," at 0.062–0.086 s.** It may be a leftover voice tag. I could not listen, so aadi should confirm no stray word is heard at 0:00.

## Line-by-line: script vs picture
| # | VO line (start–end s) | Shown? | Notes |
|---|---|---|---|
| 1 | If a prairie dog decides to dig a hole… front door, safe place for her pups (0.1–6.2) | Yes | She digs at 0.75–2.75, and the pups enter the den at 4.8–5.75. Fast but readable |
| 2 | …but the grass is too tall, a coyote can creep right up… (6.2–12.1) | Yes | Tall grass, and the coyote stalks at 9.5–12. Head cut off at 11.75 |
| 3 | So she bites down every tall stem… see it coming from far away (12.2–17.3) | **No / partial** | No stem bitten (finding 3). She sees the coyote far away at 15–17.25 |
| 4 | That's the lookout lawn (17.4–19.0) | Yes | Label fine. The lawn is later undone (finding 15) |
| 5 | But a hole one paw deep is no place to hide (19.0–21.9) | Yes | The coyote reaches a paw into the shallow den. Good |
| 6 | So she digs three more meters down… lines a room with dry grass (22.0–29.1) | Partial | The dig is good. The ruler reaches about 2 m in view. The grass pops in (finding 14) |
| 7 | That's the nursery (29.2–30.6) | Yes | Label is fine but left floating at 30.5 |
| 8 | But then a storm rolls in, and rain pours straight down the hole (30.6–34.7) | Partial | The storm is shown. The water ribbon is weak and rain is drawn underground (findings 5, 11) |
| 9 | So she piles dirt in a tall ring… like a volcano, packs it with her nose (34.8–40.4) | Partial | The ring is not built on screen (finding 12). Nose packing at 38.5–40.25 is OK |
| 10 | That's the crater mound (40.5–42.0) | Yes | Label fine |
| 11 | The water runs around it, and now she has a tower to keep watch from (42.1–45.9) | Partial | Diagram arcs, and she dives off at 45.25 (findings 11, 18) |
| 12 | But deep down, with only one door, the air turns stale and stuffy (46.0–50.6) | Yes | Gas discs and PFFT bubbles. The gas vanishes early (finding 20) |
| 13 | So she digs a tunnel the other way, opens a second door with a low, round mound (50.6–55.5) | Partial | The tunnel is pre-cut and the mound pops in (findings 7, 13) |
| 14 | The wind blowing over the tall mound sucks the stale air out… (55.6–61.0) | Yes | Arrows are clear and in the right direction. The nursery sits on the caption band |
| 15 | That's natural air conditioning (61.3–63.0) | Yes | Label fine |
| 16 | But she can't stand guard and feed her pups at the same time (63.4–66.7) | Partial | She is on the mound and the pups are below, but no feeding is shown. The pups are in the caption band |
| 17 | So her family moves in… guarding, eating and babysitting (66.8–71.0) | Mostly | Family walks in. "Eating" is weak (a dog lying down). Two heads overlap at 69.0 |
| 18 | That's the coterie (71.1–72.0) | Yes | Label fine |
| 19 | But the coyote comes back (72.5–73.9) | Yes | Small, far off |
| 20 | Now she stands tall on the mound and barks… runs for the holes (74.4–86.0) | Mostly | BARK bubbles and thought bubble (cropped). The family run at 82.75–86 is tiny and hard to read |
| 21 | That's the alarm call (86.2–87.7) | Yes, flawed | The label crosses the caption band at 87 (finding 8) |
| 22 | The coyote shoves its head into the hole (87.8–90.2) | **No** | Finding 1 |
| 23 | …but just inside, she's waiting in a little side room, listening (90.3–94.2) | Yes | The coyote's face is mostly above the frame top at 90.5–94 |
| 24 | That's the listening post (94.2–96.1) | Yes | Label fine |
| 25 | The coyote digs until it's exhausted… gives up and leaves (96.2–101.8) | **No** (dig) / yes (leaves) | Finding 2. The leave at 100–101.75 is OK |
| 26 | She pops out, throws her arms in the air and yips… hundreds of neighbours yip back (101.8–108.9) | Partial | She is barely visible at 102.25. Arms weak, neighbours few (finding 16) |
| 27 | Next spring, her pups grow up, leave home, and find out… (109.0–113.5) | Yes | Grown pups walk off. The loop is not seamless (finding 21) |

## Gate 5 checklist (SKILL section 10)
- [ ] Built from all approved gates. Mostly. The cutaway, characters and labels match the storyboard style, but the lookout lawn is not carried through.
- [ ] Section 5 checks pass, and contact stills were looked at. No check_all report was supplied for this round. scenecheck FAILs (8 coplanar pairs, and the mound pair is visible on screen) and vidcheck FAILs (2 cuts).
- [~] Captions and labels are correct. Captions are correct and in the band. Labels: ALARM CALL and the ruler hit the band, and labels are orphaned during glides.
- [?] Audio is VO, ducked music and SFX on every action. The levels pass. I could not verify SFX coverage or timing (no stem or cue list).
- [ ] Look matches Gate 4, and weak spots are listed honestly. The look is consistent. The weak spots are listed above.

## Lessons and never-again sweep (beaver v3 and SKILL section 9)
- No sliding / real cycles: the coyote stalks with a gait and the dogs hop. **Fail** for the coyote "dig" (no cycle) and for her climbing a pre-cut tunnel.
- Digging pose head-down: **pass** at 22–25. **Fail** at 50.75–52.9.
- Facing the work: pass (she faces the mound when packing).
- Building visibly grows: **fail** (crater ring, low mound, grass bedding).
- Nothing passes into the ground: **fail** (coyote paw in the mound at 97.1, the tunnel top through the grass at 52.7).
- Collisions char vs char and char vs set: mum and pup touch at 19.45. Two adult heads overlap at 69.0 (needs a strip; I only saw it on the sheet).
- One stick asset: not applicable (no sticks).
- Day-night or season transitions about 1 s: **fail** (the storm ends instantly at 46.0).
- Story action in frame: **fail** in places (bubble cropped, the coyote's face off the top at 90.5–94).
- Never-again #9, hard cuts: no hard scene cuts. The 2 vidcheck cuts are lightning flashes (33.7, 44.8).
- #12, water reset: the water blinks out at 37.4.
- #16, sky below the horizon: none seen.
- #18, water looks wrong: **fail** (opaque ribbon).
- #24, pops: **fail** (low mound at 52.9, grass bedding at 27.2).
- #38, rectangular doors: **fail** (stepped rectangular door shafts).
- #40, water stays or doesn't drain: the opposite problem, it vanishes.
- #43, predator head not level into the tunnel: the head doesn't go in at all.
- #44, hanging off the front edge: none seen.
- Rule 17, predator face visible in its beats: mostly. At 90.5–94 only the muzzle tip shows.

## Machine checks summary
- vidcheck: **FAIL**. 2 cuts at 33.7 and 44.8. Both are lightning or white flash frames, not camera cuts. 33.7 is acceptable as lightning. 44.8 is a full-white frame during "keep watch from" with no lightning bolt visible: treat it as a fault. Holds 0%, 0 black frames, 0 frozen.
- avcheck: PASS. −16.3 LUFS (in range), true peak −4.3 dBTP, floor −86 dBFS, video and audio lengths match (113.433 s against 113.440 s).
- scenecheck (one build earlier): **FAIL**. 8 coplanar pairs. soil_shallow <-> dome_mound is **visible** as seam flicker (finding 4). coyote_redeye <-> coyote_eye may explain the eye-colour switching (finding 24). The leaf pairs are distant canopy and no flicker was seen at sheet resolution. 0 helpers flagged, yet a stray black dash is visible (finding 23).
- Format: 1080x1920, 30 fps, 3403 frames, 113.43 s. OK.

## What I could not check
- **Audio by ear:** I can't hear. Loudness and noise floor were measured only, so aadi needs to listen. The VO may start with a stray word "quick," (finding 30).
- **SFX timing:** no SFX stem or cue list this round, so I could not check SFX within 2 frames of the contact frames. Contact frames to check when a stem exists: dig at 0.75 and 22.3, bites at 12.6–15, door shove at 88.4, coyote dig at 96.8, bark at 76.4, yips at 104.2 and 106.9–108, lightning at 33.7, 38.0 and 44.8.
- **Phone preview:** not supplied for round 2 (I didn't open the later FINAL phone file, per the blind rules).
- **check_all report** (collision, boundary, foot slide): not supplied. Collision between characters was judged by eye only.
- **Strips at every contact:** I made strips at the main contacts and suspect spots. Family walk-in at 66.75–71, the family run at 82.75–86, the coyote leaving at 100–101.75 and the neighbours at 105–109 were judged from the 0.25 s sheets only.
