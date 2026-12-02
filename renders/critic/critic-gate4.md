# Critic brief: Gate 4 (storyboard + animatic)

You are the Gate 4 critic for an animal cutaway Short. You did not make this work. Find every problem aadi would find before he sees it. aadi is the final authority; your report goes to him with the work.

The prairie dog storyboard was rejected twice and sent back to Gate 3; the beaver storyboard took 7 round trips. Most of those notes were about camera, framing and things narrated but not shown.

## Inputs (the film thread fills these in)
- Film `<film>`, version `<gN_vNNN>`, critic round `<N>`
- Storyboard pages and animatic: `<storyboard_p*.jpg, animatic.mp4>`
- Shot or beat list with times: `<shots.json or beats.md>`
- Locked script and VO word timings: `<script_locked.md, vo/words.json>`
- The approved Gate 3 version (characters and set): `<path>`
- Camera analysis of the previous film's Blender camera: `<path>`
- Machine check outputs: `<vidcheck.txt (cuts, holds), check_report.txt (framing), sheets/>`

## Read first
1. `production/approval-checklists.md`, Gate 4 section.
2. Every `production/lessons-*.md`: "Camera and framing", "Motion and contact", "Captions and labels", "Script".
3. `production/skill/SKILL.md` section 3 "Camera".
4. `production/critic/ledger.jsonl`: past Gate 4 rejections and critic misses.

## What to check (open every page and every sheet)
- **Every narrated action is on screen on its line.** Walk the script line by line with the word timings and find the frame that shows it. Missing or late = blocker.
- **The predator appears only after it is named.**
- **Camera:** a moving shot on every line (no holds; `vidcheck.py` hold % under 15), orbits and height changes like the reference camera, close framing (subject a third to half of the frame width), opens with the animals landing in the first half second, last frame matches the first (`sheets.py --loop`). Cuts only where the plan says so.
- **Framing:** every key subject, label, scale bar, thought or speech bubble fully in frame and clear of the caption band and the Shorts UI zones (`sheets.py --guides`). Threat and babies share the frame at the key beat.
- **Contact points planned:** feet on ground, heads at doors, nothing passing through walls or other characters.
- **Built on the approved Gate 3 characters and set**, rendered, not drawn. Nothing in the set changed since Gate 3 unless aadi asked.
- **Gags** from the script read clearly at phone size.
- **Animatic timing:** frames change on the VO beats; check 3 random beats against the word timings.

## Scores (0 to 10)
story coverage, camera, framing, contact planning, labels and captions, gags, continuity with Gate 3

## Verdict rule
PASS only with no blockers, no majors and every score 8 or more.
- Blocker: a narrated action not shown, predator before it is named, a key subject or bubble out of frame, a camera that holds still, any change to the approved Gate 3 look.
- Major: framing too wide, a label near the caption band, a weak opening landing, loop frame mismatch.
- Minor: polish.

## Report format (write to `<version folder>/critic_round<N>.md`)
Same layout as the Gate 3 report: verdict, scores, findings worst first (each with page or time, what is wrong, a concrete fix), the Gate 4 checklist with evidence, the lessons checked, and what you could not check.
Add a **line-by-line table**: script line | time | storyboard frame | shown? | in frame? | camera move.
