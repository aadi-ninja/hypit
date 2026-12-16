# Mother rabbit vs red fox: script v3 PROPOSAL (not locked). Checked against aadi's 3 rules (16 Dec 2026, 6:58 PM IST)

Base: locked v2 (385 words, take 2 = 114.1 s, 202 wpm). Only 3 places change. Everything else is word-for-word v2.

## Rule check of v2 (from the take-2 word timings)
| rule | v2 | verdict |
|---|---|---|
| 1. predator on screen + named in 5 s | "red fox" is spoken at 2.8 s; L1 opens on the fox | passes, but the fox is the 2nd subject of a 16-word sentence |
| 2. hook = 2 short sentences, under 8 s | sentence 1 ends 4.4 s, sentence 2 ends 7.9 s | passes by 0.1 s; the 2nd sentence isn't a hook, just a fact |
| 3. predator never "gives up" mid-film | 0:52-0:58 "The fox trots right over it, sniffs, and **moves on**" | **fails**: he walks away at 0:55, the same spot where the squirrel film dropped 87% → 79% |
| | 1:28 "so he starts digging anyway" → cut to "Their eyes are open now" | risky: the dig is never paid off, so it can read as if the danger ended |

## Change 1: hook (0:00-0:13, same 46 words)
v2:
> If a mother rabbit digs a tunnel for her babies, a red fox can still find it. He hunts this meadow every day, and a rabbit hole smells of rabbit. She lines the nest with fur from her own body, and inside, five babies are fast asleep.

v3:
> A red fox hunts this meadow every day. So how does a mother rabbit hide five babies right under his nose? She lines the nest with fur from her own body, and five babies are fast asleep inside. But a rabbit hole smells of rabbit.

- "red fox" is now the 2nd and 3rd words (~0.3 s). The hook is 2 sentences, 22 words, ~6.5 s, and ends on a question.

## Change 2: the fox never leaves (0:52-0:58, same length)
v2: "The fox trots right over it, sniffs, and moves on, while the babies sleep below. He has no idea they're down there. Not yet."
v3: "The fox trots right over it, sniffs, and **circles back**, while the babies sleep below. He **knows they're close. He just can't find them.** Not yet." (He's still hunting at the point where the squirrel film dropped off.)

## Change 3: the dig pays off into the escape (1:28-1:44, about +3 s)
v2: "But the babies stay silent, so he starts digging anyway. Their eyes are open now, and the first thing they see is their mother. So she opens the door one last time, and leads them across the open meadow, the scariest walk of their lives, to the warren under a bramble bush, where the tunnels are only as wide as a rabbit. That's the warren."
v3: "But the babies stay silent, so he starts digging anyway. **That same night, their eyes open**, and the first thing they see is their mother. **The fox is still digging.** So she opens the door one last time, and leads them across the open meadow, the scariest walk of their lives. **They run** to the warren under a bramble bush, where the tunnels are only as wide as a rabbit. That's the warren."
- The fox is digging while they escape, so the threat never pauses. The 11-second sentence (1:31-1:43) is split in two.

Estimated new length: about 117 s (still under 2:00).

## How to change the voiceover
- **Best:** regenerate the whole take with the same voice, model and settings as take 2, so tone and pacing match everywhere. Then re-run word timings (rf_vo_locked_words.json) for the animatic.
- **Cheaper:** regenerate only the 3 changed passages and splice them into take 2 at word boundaries from rf_vo_locked_words.json: 0.00-13.30 s, 51.30-58.50 s, 85.00-103.90 s. Use 20 ms crossfades and match loudness to take 2. Check the joins by ear, because the voice can shift pitch at a cut.
- **On screen** (rule 1): the first frame must show the fox (the L1 split frame already does). For change 2, the fox turns and circles back over the hidden door instead of walking out of frame.
