# Backtest: blind Gate 5 critic on prairie dogs round 2 (2026-12-01)

The critic watched `prairie_dogs_full30_round2.mp4` (whole film as 0.25 s sheets, plus strips at contacts, predator, water and label moments). It could not see aadi's notes, the prairie dog lessons, the ledger or the checklists, only the beaver-era rules. Verdict: **FAIL**, 9 blockers, 12 majors, 9 minors. Full report: `critic_round1.md`. Cost: about 200k tokens, 15 minutes.

## aadi's 11 round-2 notes vs the critic
| # | aadi's note | Critic | Finding |
|---|---|---|---|
| 1 | Prairie dog floating above the mound | Caught, but rated minor | #22 (6.25–8.25 s) |
| 2 | Door glitching with green in the ground | Caught | #4 blocker (soil/mound flicker) |
| 3 | Creeping coyote leaves the frame | Partly | #27 notes subjects partly out of frame, not the creep itself |
| 4 | "Sees it coming far away": she should stand at her door | **Missed** | staging vs the meaning of a line |
| 5 | Storm SFX not natural; sky and clouds not rich | **Missed** | can't hear; didn't judge storm sky colour |
| 6 | Rain pours straight through; should run over ground into the door | Caught | #5 blocker (rain drawn underground) |
| 7 | Water looks like a fixed pipe, gaps, doesn't reach pups | Caught | #11 major ("reads as a pipe") |
| 8 | Too little water running around the mound | Partly | #11 ("runs around" drawn as diagram arcs) |
| 9 | Stale air: green gas should leave through the door | Caught | #20 major |
| 10 | Danger cloud; coyote's head cut off in the oval | Caught | #27 (bubble cropped) |
| 11 | Coyote head shove said but not shown | Caught | #1 blocker |

**Score: 7 caught, 2 partly, 2 missed** (one of them is sound, which a critic can't hear).

## Things the critic found that aadi raised only in later rounds
- The coyote dig doesn't show its head or a dig (#2): aadi's round 6 note.
- The mound flicker going on through the film (#4): came back in rounds 5 and 6.
- The loop not matching (#21): aadi's round 3 note 7.
- The coyote's red eyes showing outside their beat (#24): now a lesson.

Round 3 would have arrived with these already fixed.

## New problems it found that aadi never mentioned (checked by eye)
- 45.77–45.83 s: the camera passes through the mound and a flat green slab shows (strip_0045.60s.jpg).
- 52.9 s: the second mound pops in.
- 98.5 s: the 3 m ruler runs into the captions.

## What changed after this test (learning step)
- Floating or hovering above a surface is now at least a **major**, never minor.
- The brief now asks: for each line, is the character **where the line implies** (at the door for "sees it coming", up on watch while the predator creeps)?
- Weather beats: the storm sky must be rich (grey-blue clouds, darker sky), not just rain added on top.
- Moving subjects (a creeping predator) must stay in frame for the **whole** move, checked with a strip across the move.
- The amount of water must match the words ("runs around it" means visibly a lot of water).
- Sound naturalness can't be judged by a critic, so every report must ask aadi to listen to the storm, gag and weather sounds.
All six were logged in `ledger.jsonl` as critic misses.
