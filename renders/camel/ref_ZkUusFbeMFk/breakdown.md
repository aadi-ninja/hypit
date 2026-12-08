# Reference breakdown: "What If a Modern Elephant Had to Survive the Ice Age?"

Source: https://youtube.com/shorts/ZkUusFbeMFk (channel: RetroSilence-Chronicles of survival). aadi's reference for the camel film (2026-12-08): "no need for it to walk while upgrading … I want like this."

- **Video file:** 720×1280, 30 fps, 46.4 s, 1392 frames.
- **Analysis method:** ffmpeg scene detection (threshold 0.25), 4 fps contact sheets around every upgrade, YouTube word-level auto-captions for speech timing, and pixel measurement of captions and labels.
- **Local files:** the video, subtitles, info json and frames are in D:\renders\references\ZkUusFbeMFk. Only this file and the 2 contact sheets are in the repo.

## 1. The one big rule: the animal stands still while it upgrades

- **No walking during any upgrade.** The elephant only moves twice:
  - at 0–1 s, when it is dropped in (jumps or lands into frame);
  - at 35.5–41 s, the payoff, when it plows through snow.
- **Every upgrade happens on a planted, standing animal.** All 4 feet are down, the body does not move, and the part changes in place.
- **Acting is in the face, not the legs.** The brows and eyes react (worried or annoyed brow, red glowing eyes on "demon"), plus small head and trunk motion.
- **The camera does the moving, not the animal.** Each upgrade gets its own framing on the part that changes (hard cut or whip pan), then a slow push-in while it changes.

## 2. Shot timeline (hard cuts from scene detection, plus visible soft moves)

| # | In → out (s) | Len | Spoken words | Framing / camera | What happens |
|---|---|---|---|---|---|
| 1 | 0.00 → 7.47 | 7.5 | "If a fat-ass elephant got dropped into the freaking ice age, its big-ass ears would freeze and crack like a goddamn windshield" | Wide side, elephant mid-jump into frame. It lands and stands. Around 3.4 s it moves to a frontal medium (a fast orbit or soft cut that scene detection misses). Slow push-in. | "?" pops over its head on "into"/"freakin'" (1.8–2.1). Ears frost over, crack, then shatter into glass shards on "windshield". |
| 2 | 7.47 → 9.13 | 1.7 | "So them ears shrink to dinner plates" | Close 3/4 side on the head and ear | Ear shrinks with 4 red arrows pointing in. Leader-line label "DINNER PLATES". |
| 3 | 9.13 → 11.60 | 2.5 | "and your tail to a sad little rat stub" | Whip pan (motion blur at about 9.0–9.1) to a low rear 3/4 on the tail | Tail shrinks with 4 red arrows pointing in. Label "RAT STUB". |
| 4 | 11.60 → 18.23 | 6.6 | "But the rest of you is one gargantuan naked mole rat in a freezer. So you grow a coat. Thick wool underneath" | Side medium of the whole body. Slow push to a side close-up of the flank around 15.7 s (no hard cut). | Thermometer drains red to blue, "NAKED MOLE RAT" pill appears, snow patches build up. Then the coat grows in place and the "WOOL" label appears. |
| 5 | 18.23 → 19.97 | 1.7 | "3-ft hippie hair on top" | Macro side on the hanging hair | A white measuring bracket labelled "3 FT" runs along the hair. |
| 6 | 19.97 → 21.43 | 1.5 | "But snow melts into it" | Extreme close-up of the fur from above and behind | Snow sits in the fur, then melts or darkens it. |
| 7 | 21.43 → 24.33 | 2.9 | "and you're basically a 6-ton soggy gym sock" | 3/4 front medium, standing | Wet, dark, droopy fur and an unhappy face. The "SOGGY GYM SOCK" pill has a sock icon. |
| 8 | 24.33 → 26.10 | 1.8 | "So your skin oozes oil" | Side medium-close on the back | Orange-gold glitter particles spread over the fur. "OIL" pill with a drop icon. |
| 9 | 26.10 → 28.40 | 2.3 | "greasing every hair like a rain jacket" | 3/4 front medium-close | A light band sweeps across the fur (about 26.8), turning it dark brown to glossy gold. "RAIN JACKET" pill. |
| 10 | 28.40 → 30.33 | 1.9 | "Now water slides right off you" | 3/4 front medium, standing | Thermometer comes back and fills blue to warm. |
| 11 | 30.33 → 32.50 | 2.2 | "but your lunch is buried under snow" | Low close-up of the trunk sniffing the snow | Trunk curls down into the snow. |
| 12 | 32.50 → 35.50 | 3.0 | "So them tusks grow into 14-ft demon horns" | Dead-front, low, symmetrical | Tusks grow, with a "3 → 8 → 11 → 13 → 14 FT" counter above the head. Eyes glow red on "demon". |
| 13 | 35.50 → 40.83 | 5.3 | "you swing like snowplows. Now a blizzard can bury the whole dang valley and you just plow through" | 3/4 front wide, then the camera tracks back as it walks | The only walking: it plows forward with a big snow spray and blizzard particles, and grass appears under the cleared snow. |
| 14 | 40.83 → 43.57 | 2.7 | "and stuff your face" | Extreme close-up on tusks scraping snow off the grass, then a close-up on the munching face | Eating. |
| 15 | 43.57 → 46.40 | 2.8 | "Evolution complete. You're a woolly freaking mammoth" | 3/4 front medium hero shot, standing on a grass patch | Final pose and payoff, standing still. |

**Shot length stats (15 hard-cut shots):**
- Median shot length is about 2.5 s. Mean is about 3.1 s. Range is 1.5 to 7.5 s.
- The 2 long shots (1 and 4) contain a camera push or orbit instead of a cut.
- Upgrade shots run 1.5–3 s. Each upgrade gets exactly one shot (sometimes 2 for a 2-beat upgrade, like oil then gloss).

## 3. How each upgrade is animated

The pattern is the same every time.

1. **A problem beat first.**
   - Show the old part failing on the problem word: ears freeze, crack, shatter; snow builds up; fur gets soggy.
   - Or show a status UI going bad: the thermometer drains to blue.
2. **Cut or whip pan to a close framing of that part.**
3. **The part changes in place over about 0.5–1.25 s, starting on the verb.** The verbs are shrink, grow, oozes, greasing, grow.
   - The change is a smooth scale or grow, ease-in-out, with no visible overshoot or squash.
   - The old part is transformed, never swapped by a cut.
4. **The label lands on the noun that names the result.** It appears 0.3–0.6 s after the change starts and fades out after about 0.6–1.0 s, sometimes when the shot cuts.

**Per upgrade, with measured times:**

- **Ears (problem, 4.2–7.4 s).**
  - About 4.75 s ("freeze"): a white frost texture creeps over both ears in about 0.5 s.
  - About 5.5 s ("crack"): a Voronoi crack pattern appears.
  - 6.5 s ("windshield"): the ears burst into flat glass-like shards that fly out and fall to the snow over about 0.75 s. Debris stays on the ground. This is the funny "problem" beat.
- **Ears (fix, 7.9–9.0 s).**
  - A new close shot shows the big ears again.
  - "shrink" (8.1): the ear scales down smoothly from about 100% to about 25% over about 0.5 s (8.0 → 8.5).
  - 4 red arrows point in at the ear from the corners. They pop in at about 8.0 and pulse while it shrinks.
  - The "DINNER PLATES" label with a thin white leader line to the ear appears on "plates" (8.8) and has faded by about 9.0, when the whip pan starts.
- **Tail (9.5–11.0 s).**
  - Same kit: 4 red arrows, and the tail shortens and curls up from a long rope to a nub over about 0.75 s (9.5 "tail" → 10.25 "sad").
  - The "RAT STUB" leader label fades in at about 10.5 and is solid on "rat" (10.7).
- **Body heat (11.6–15.0 s).**
  - A thermometer icon sits top-left, labelled "Body Heat". Its fill drains red → purple → blue over about 1 s, starting on "gargantuan".
  - "NAKED MOLE RAT" pill: snowflake icon, black pill, yellow outline, top-right, fades in on "naked" (13.8).
  - On "freezer" (14.9), white snow patches spread over the skin in about 0.5 s.
  - The pill and thermometer fade at about 15.5.
- **Coat (16.0–17.6 s).**
  - The camera pushes in to the flank.
  - Starting on "grow"/"coat" (16.1–16.4), fur grows out of the skin: the hair length scales up and the colour shifts grey → tan over about 1 s, with the snow patches melting away first.
  - "WOOL" leader label on "wool" (17.3).
  - Then a hard cut to a macro with a white "3 FT" measuring bracket on "3-ft" (18.2).
- **Oil (25.0–26.0 s).** Orange-gold sparkle particles bloom across the back on "oozes" (25.2), building over about 0.75 s. The "OIL" pill (drop icon) fades in on "oil" (25.6).
- **Gloss (26.6–27.3 s).** A highlight band sweeps along the fur on "every hair". The fur goes from wet dark brown to dry glossy gold and gets fluffier. "RAIN JACKET" pill on "rain jacket" (27.5).
- **Tusks (33.3–34.7 s).**
  - Dead-front framing.
  - The tusks grow and curve outward from short elephant tusks over about 1.25 s, starting on "grow" (33.3).
  - A big white "N FT" counter above the head ticks 3 → 8 → 11 → 13 → 14, finishing exactly on "14-ft".
  - Then the eyes glow red with a soft red bloom on "demon" (34.7).

## 4. On-screen text and graphics

- **Captions:**
  - Exactly 1 word at a time, all caps, bold rounded sans (Poppins/Nunito-like), white with a black outline and a soft shadow.
  - They swap on the word with no scale pop (measured: the bounding box only changes at word boundaries).
  - Baseline at about 0.62 of frame height (rows 746–802 of 1280, so the centre is about 0.605). Cap height is about 28 px of 1280 (about 2.2% of frame height, about 42 px at 1080×1920).
  - Centred horizontally. They stay on top of everything, even the shard burst.
- **Leader-line labels** (DINNER PLATES, RAT STUB, WOOL):
  - White all-caps text with a black outline, about the caption size, above the part, with a thin white vertical line ending on the part.
  - Fade in about 0.2 s, fade out about 0.3 s.
- **Pills** (NAKED MOLE RAT, SOGGY GYM SOCK, OIL, RAIN JACKET): a small black rounded pill with a yellow outline and a yellow icon, top-centre or top-right at about y 0.1–0.2. Fade in and out.
- **Red arrows:** 4 chunky red arrows from the 4 corners pointing at the part that shrinks. Used only for shrink upgrades.
- **Measurements:** a "3 FT" bracket beside the hair, and an "N FT" counter over the head for the tusks, counting live with the growth.
- **Status icons:** the "Body Heat" thermometer (top-left), whose fill animates.
- **"?"** icon pops over the head at the start, when it is confused.

## 5. Look and background

- **3D look:** stylised 3D cartoon with realistic fur shading (not toon ink). Soft sun from camera-left-back and cool blue shadows.
- **Setting:** an endless flat snow plain with a light-blue sky and faint distant mountains. Snow falls all the time, with small grass tufts and snow chunks. There is no set to speak of, so the animal is always the subject.
- **Payoff:** a grass patch shows through where the snow has been plowed away.

## 6. Rules to copy for the camel film

1. **The camel does not walk while upgrading.** It stands planted, all 4 feet down, and each part changes in place. Walking is allowed only at the open (being dropped in) and at the final payoff beat (showing off the finished camel moving through the desert).
2. **One upgrade = one shot** framed on that body part (feet, knees, nose, hump, eyelashes, and so on). Get there with a hard cut or a fast whip pan, then a slow push-in during the change.
3. **Problem beat before every fix:** show the old part failing on the problem words (sand burns the feet, the nose fills with sand, …), then change it.
4. **The change starts on the verb.** It is a smooth 0.5–1.25 s grow or shrink in place, never a swap or cut. The old part transforms, with no overshoot or squash.
5. **The label lands on the result noun**, 0.3–0.6 s after the change starts:
   - a leader-line label for body parts;
   - a pill with an icon for metaphors (like "SOGGY GYM SOCK");
   - a red-arrow ring for shrinking;
   - a live counter or bracket for sizes;
   - a thermometer-style meter for heat or water.
6. **Acting is in the face:** brows and eyes react to each problem and fix.
7. **Captions:** one word, white with a black outline, about 0.6 of frame height, no pop.
8. **Shots last about 1.5–3 s.** Longer shots need a camera move.
9. **End on a standing hero shot of the finished animal**, with the title line as the last caption.

Contact sheets in the repo:
- `contact_cuts.jpg`: the first frame after each hard cut, with its time.
- `contact_upgrades_4fps.jpg`: 4 fps from 3.5 s to 11.5 s, covering the ears freeze, crack, shatter and shrink, and the tail shrink. The stamped times are relative, so add 3.5 s.
