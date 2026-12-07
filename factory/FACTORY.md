# Video factory: how every film thread works (from 2026-12-07)

Set up at aadi's request (thread "Set up video factory system"). Every film thread, the coordinator and the checker follow this. All factory sessions run on **Opus 5.5 at medium effort**.

Files here: `RULEBOOK.md` (the rules) · `baseline.json` (standard numbers) · `tools/factory_check.py` (video/audio checks) · `tools/scene_probe.py` (Blender checks) · `tools/shot_sheet.py` (shot approval) · `checker/STATE.md` (the checker's running memory) · `checker/requests/` (check requests) · `checker/reports/` (check results).
Laptop copy: `D:\renders\factory\` on aadi's laptop. On Mohit's laptop: `C:\Users\Mohith Raj\Downloads\renders\factory\`.
Dashboard: https://claude.ai/artifact/JaUrE6yJpmqt2rbXGZWvLe (artifact slug 8e581063-483b-406a-af00-516302e4d14f).

## 1. At the start of every gate thread
1. Read `RULEBOOK.md`. That replaces reading every lessons file; the lessons files are only background now. Also read the film's memory file.
2. Update the film's dashboard row (§4).
3. Ask aadi up front for any inputs P15 lists that the gate needs.

## 2. When aadi gives a note: save it as a rule in the same turn
Every note is a rule for **all future films** unless aadi says "only this film" / "just here". Don't ask him whether it should be permanent.
- Append one line under "New rules" at the bottom of `RULEBOOK.md` (re-read the file just before writing; others write it too):
  `- NEW 2026-12-07 pistol-shrimp: <the rule, general wording> (aadi: "<his exact words>") [ANI] [eyes]`
- If the note repeats an existing rule, don't add a line. Add `(repeated <date> <film>)` to that rule instead. Repeats tell the checker which rules need an automatic check.
- Fix the film as usual. Don't post about saving the rule unless he asks.

## 3. Before showing aadi ANY still, sheet, animatic or render: the checker
1. Run the automatic checks yourself on the render machine (seconds to minutes, no credits):
   - Blender scene, before rendering: `blender -b film.blend --python scene_probe.py -- --out probe.json --animals "<regex>" --set "<regex>" --faces "<regex>" --step 3 [--allow <planned-cut frames>]`
   - The finished video: `python factory_check.py film.mp4 --out check_dir --words <vo_words.json> --problem-words "<red words>" --baseline baseline.json --allow <planned cut/flash seconds> [--kind final]`
   - Fix every FAIL that isn't planned. Put planned cuts, dips and flash frames in `--allow`, and list them in the request.
2. Write a request: `checker/requests/<film>_<gate>_<version>.md` containing the paths (phone video, contact or flag sheets, probe.json, factory_check.md), the gate, the planned-cut list, and what changed since the last version.
3. Message the checker thread (message_thread). It answers PASS or FAIL with rule IDs. Fix the FAILs. Then send aadi the work, with one line: "Checker: PASS (rules checked: …)". If anything is still open, list it first.

## 4. Dashboard: update in place, one call
At every gate change, send, render start (with ETA), delivery and approval, make one `db_write` on the dashboard artifact (slug above) with `op: merge` on `data/factory/films/<film-id>`. Fields: `stage`, `gate_no` (1 S · 2 VO · 3 REF · 4 LOOK · 5 KEY · 6 SHOT · 7 ANI · 8 FIN), `state` (active/done/hold), `waiting_on` (start with "aadi:" when it's on him, or "Render" when the laptop is busy), `eta`, `last_check`, `next`, `updated` (IST time), and optionally `preview` (an upload_asset url of a 216x384 jpg). Read the doc first with db_get to get `ifVersion`. A new film gets `op: set`.
**Every version you send aadi** also gets a row: `op: set` on `data/factory/versions/<film-id>__<n>` (n counts up per film) with `film`, `v`, `label` (V1, V2… or K1 for key frames), `title`, `made` ("7 Dec, 4:30 PM"), `sort` (ISO time, newest on top), `status` (approved / "N notes" / waiting on you / rendering), `changes` (one plain change per line, joined with \n), `notes` (aadi's verdict in his words, merged in later) and `video`: upload the phone mp4 with upload_asset (one file per call, under ~30 MB, copied to /home/user first) and store its `/_blob/...` url.

## 5. Shot sheet before any full render (gate SHOT)
Before an animatic or final full render:
1. Render one cheap still per shot at the GPU viewport's quick settings, or use a fast low-res preview. Then: `python shot_sheet.py make --shots shots.json --out <film>/shots_v1 [--video quick.mp4]`.
2. Send aadi the page images: "Reply ok, or ok except 12, 30".
3. Record his answer word for word: `python shot_sheet.py answer <dir> "<his words>"`. Render the full film only from approved shots. Re-sheet only the shots marked fix.
4. In fix rounds, re-render only the shots or frames at fault and splice them in (P05).

## 6. The checker thread (one at a time, Opus 5.5 medium)
- Started by the coordinator. It does nothing until a film thread messages it. **No polling, no timers.**
- For each request: read the request file, `factory_check.md`, `probe.json` and the flag/contact sheets (images). Judge every `[eyes]` rule for that gate, plus the film's memory notes on what aadi already accepted. Reply to the film thread with PASS or FAIL, each FAIL with its rule ID, time and a fix hint. Write the reply to `checker/reports/<request name>`. Update the dashboard `last_check`.
- Keeps no long memory in the chat. Everything it needs between checks goes in `checker/STATE.md` (open items per film, accepted exceptions, rules that keep failing → candidates for a new automatic check).
- **Rotation:** after 10 checks or 24 hours, whichever comes first, it updates STATE.md, asks the coordinator for a fresh checker thread, and resolves itself. The new one starts by reading this file and STATE.md.
- **Weekly sweep** (Mondays, in a short separate thread that resolves when done): read aadi's messages in the film threads active that week (list_threads since last sweep, read_thread), add any note missing from "New rules", file the "New rules" lines into their sections of RULEBOOK.md, and report in one message what was added.

## 7. Unchanged house rules
A new thread for each gate, starting only after aadi confirms the current one. No critic agents. D: drive only on aadi's laptop. Ask the owner of any other machine first. No 30 fps gate. Change only what aadi asks.
