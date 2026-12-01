# Critic system: how every gate from 3 onward gets checked

aadi is the final authority on every gate. Before he sees anything from Gate 3 on, an independent critic tears it apart, the maker fixes it, and only then does it go to aadi with the critic's report. Every rejection, by aadi or a critic, becomes a rule so the next film starts stricter.

Files here:
- `critic-gate3.md`, `critic-gate4.md`, `critic-gate5-6.md`: the briefs a critic is started with.
- `tools/`: the check scripts (below) and `gates.py`, the per-film ledger of versions and approvals.
- `ledger.jsonl`: every rejection and critic miss across all films. `gates.py stats` counts them.
- `../machines.md`: which computer stores files where.

## 0. Before anything: where files go
Read `production/machines.md`. If the computer the film will render on is not listed, **ask its owner where to keep files before writing anything there** ("Where should I keep this film's renders and saved versions on this computer? Pick a drive and folder with plenty of space.") and add the answer to machines.md. aadi's laptop (Doflamingo) always uses `D:\renders`, never C:. Never write to another person's computer without that answer.

Then start the film's ledger:
```
python production/critic/tools/gates.py --state /mnt/project-files/<film>/gates/state.json init <film> --machine <name> --root "<root from machines.md>"
```

## 1. The loop at each gate (3, 4, 5, 6)
1. **Make** the gate's work. Reserve a new version first (`gates.py ... newver 3`), and put everything for it in that folder (`<root>/<film>/gates/g3_v002/`). Versions are never overwritten or reused, so any earlier one can be brought back.
2. **Run the machine checks** for the gate (table below) on the render computer. Their reports go in the version folder.
3. **Start the critic** with the Agent tool as a fresh agent (not a fork, so it has not seen how the work was made). Its prompt is the gate's brief with the inputs filled in. Give it paths and check outputs, never your own opinion of the work.
4. The critic writes `critic_round<N>.md` with a verdict, scores and findings. Log it: `gates.py ... critic 3 v002 --verdict fail --scores anatomy=6,style=8 --report <path> --round 1`. Log each critic finding that caused a FAIL with `gates.py ... reject 3 v002 --by critic --reason "<category>: <text>"`.
5. **FAIL:** fix every blocker and major (only those, nothing else moves), make a new version, re-run the checks, start a **new** critic for round 2. At most **3 critic rounds**. If round 3 still fails, send it to aadi anyway with the open findings at the top, and say so.
6. **PASS:** `gates.py ... submit 3 v003`, then send aadi the work, the phone preview where there is video, the critic's report (verdict, scores, its findings and how each was fixed), and the lessons checked (project rule).
7. **aadi decides:**
   - Approves: `gates.py ... approve 3 v003 --by aadi`, then go straight on to the next gate.
   - Rejects with reasons: `gates.py ... reject 3 v003 --by aadi --reason "<category>: <his words>"`. Every one of his reasons that the critic passed is also a critic miss: `gates.py ... miss 3 v003 --reason "<category>: <what the critic should have caught>"`. Then do the learning step (section 3) **before** fixing, and fix in one batched round.

Categories for reasons (keep to these so the counts mean something): `anatomy`, `style`, `colour`, `surface`, `motion`, `contact` (sliding, sinking, clipping), `flicker`, `framing`, `camera`, `story` (action not shown, order), `fx` (water, rain, gas), `labels`, `sound`, `timing`, `scope` (changed what wasn't asked), `delivery`, `other`.

## 2. Autopilot (when aadi is asleep or out)
aadi turns it on in words, for example "autopilot until 8am". Log it with the time zone: `gates.py ... autopilot on --until 2026-12-02T08:00+05:30`.

While it is on:
- A critic PASS counts as approval: `gates.py ... approve 4 v002 --by autopilot`. The thread then goes on to the next gate by itself. Use the thread's wake-up reminders to keep going between long renders.
- The critic is stricter: every score must be **9 or more**, not 8.
- Autopilot never: approves Gate 6 (the 60 fps final stays with aadi), uploads or publishes anything, deletes anything, touches another film's files or a render in progress, or changes `standards.md`.
- If a gate still fails after 3 critic rounds, stop there. Don't push a failing gate forward.
- It stops at the time aadi gave (`gates.py` refuses autopilot approvals after it), or as soon as he writes.

When aadi is back, send **one** summary: each gate decided on autopilot, the version, the critic's scores and the report link, and what was rendered. He can roll back any gate: `gates.py ... rollback 4 v001` makes an earlier approved version current again and marks every later gate stale (their versions are kept, nothing is deleted).

## 3. Learning from mistakes
This is how the system learns. The models don't retrain; the rules, checklists and check scripts they read get stricter after every mistake.

After every rejection (aadi's or a critic's) and every critic miss, in the same turn:
1. **Lesson:** add a rule to the film's `production/lessons-<film>.md` under the right area, in plain words, with the fix.
2. **Checklist:** add a checkbox to that gate in `production/approval-checklists.md`, so every future maker ticks it.
3. **Critic:** if it was a critic miss, add a line to that gate's brief under "What to look at", naming exactly what to look for. The critic also reads `ledger.jsonl`, so the miss is checked by name from the next round on.
4. **Script:** if `gates.py stats` shows the same category rejected in two films (it marks those "repeats across films"), write or extend a check script for it so it is caught by numbers next time.
5. `standards.md` changes only when aadi approves a lesson (the existing rule).

Check `gates.py stats` at the start of each new film and tell aadi the top repeat categories, so he can see which mistakes keep costing rounds.

## 4. Machine checks per gate
All scripts are in `tools/`, need only Python with numpy and ffmpeg (Blender for the .blend checks), and write a `.txt` summary plus a `.json`. On the render computer, copy `tools/` into `<root>/critic/tools/` (on aadi's laptop, `D:\renders\critic\tools\`). A script passing never means the work is fine: the critic still looks at every frame.

| Gate | Run |
|---|---|
| 3 | `scenecheck.py` on each .blend; `colourcheck.py` on the environment stills against `production/style-reference/frames` with `--contrast hero=...:soil=...`; `check_all.py` on the motion test blend; `sheets.py --strip` at footfalls in each motion clip |
| 4 | `vidcheck.py animatic.mp4` (cuts, holds); `check_all.py` framing on the storyboard blend; `sheets.py --at <beat times> --guides`; `sheets.py --loop` |
| 5 | `check_all.py film.blend --jobs 4` (continuity, collision, boundary, facing, framing, sky, assets, foot slide); `scenecheck.py film.blend` at a few frames; `vidcheck.py`; `avcheck.py film.mp4 --events cues.json --stem sfx.wav --vo vo.wav`; `sheets.py --every 0.25 --guides`, strips at every contact, `--at` label times, `--loop` |
| 6 | everything in Gate 5 on the 60 fps film, `check_all.py` over the **whole** film from the last build |

What each script catches:
- `scenecheck.py` (inside Blender): surfaces from two objects lying on top of each other (the flicker cause), visible helper objects, banned old assets, sky below the horizon. Tested 2026-12-01: on the prairie dog Gate 5 file it flagged `soil_shallow` against `dome_mound` at the front cut face (the mound flicker aadi rejected), and that pair is gone in the final file.
- `vidcheck.py`: hard cuts, camera holds (percent of the film still), black frames, frozen frames. It does not detect flicker from pixels: tested on the prairie dog films, grass shimmer looked the same as z-fighting. Flicker is caught by `scenecheck.py` plus the critic looking at strips.
- `avcheck.py`: loudness and true peak, VO noise floor (hiss), each SFX against its contact time, audio and video length.
- `colourcheck.py`: saturation and value against the style reference, colour contrast between two areas (hero vs soil).
- `sheets.py`: contact sheets, motion strips, frames at given times with the caption band and Shorts UI drawn on, and the loop seam. These are what the critic actually looks at.
- `gates.py`: versions, critic verdicts, approvals, autopilot, rollback, rejection counts.

## 5. Cost
A critic round reads the briefs, lessons and up to about 30 to 60 sheets. Gates 3 and 4 cost little. A full-film critic round is the expensive one; keep the sheets at 270 px tiles and strips only where something can go wrong. The 3-round cap keeps the worst case bounded.
