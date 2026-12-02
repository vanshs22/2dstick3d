# Camera grammar decoded from the references (moves, not shots)

Method: `tools/decode_moves.py` splits each video into camera MOVES (global motion from tracked features; speed > 10 % of
frame width per second for >= 0.2 s; edits excluded) and aligns them to the spoken words. Run on Ref-1, Ref-2, Ref-4
(the three the kit authors counted by eye: 32 / 25 / 29 moves; we get 35 / 34 / 23, so the detector is in range).
Raw data: `refs/moves/Ref-*.json`. 92 moves in 190 s.

## What the data says (measured)
| | value |
|---|---|
| moves | one every ~2.0 s (one per 1.9 / 1.9 / 2.6 s) |
| time spent moving | ~79 % (holds between moves: median 0.23 s, p75 0.5 s) |
| kind | push 45 %, pull 24 %, pan 25 %, tilt 6 % |
| speed profile | peak at 36-45 % of the move (median 0.40) |
| roll | median 1.9 deg, p90 19 deg (rare whips) |

**Two classes of move, not one** (this is the "how much to zoom" answer):
| class | how many | length | push | pull | peak speed |
|---|---|---|---|---|---|
| **BURST** (peak >= 400 %/s, <= 1.2 s) | 17 = one per **11 s**, 7 of 17 inside the first 16 % of the runtime (the hook) | push 0.3 s, pull 0.5 s | **x2.5** (x1.2-3.7) | **x0.5** (x0.24-0.86) | 660-930 %/s |
| **DRIFT** (everything else) | 75 = one per **2.5 s** | push 1.4 s, pull 1.6 s, pan 2.2 s | **x1.43** | **x0.70** | 135-190 %/s |
Rules that follow: the camera mostly drifts (x1.2-1.45 push over ~1.4 s, x0.7 pull over ~1.6 s); a big x2-3.7 push in 0.3 s is a
rare event, used about once per 11 s and most in the hook. A move that is x1.75 over 1.3 s (our first soup take) is neither class.

## A claim that did NOT survive the data
The kit's "moves land ON the narration word" is not provable at this resolution. Words come every ~0.3 s, so any time is within
0.12 s of a word centre (move ends: 71 % vs random times: 74 %), and moves do not end on content words more than random (67 % vs 73 %);
starts align a little better with phrase boundaries (26 % within 0.15 s vs 18 % random). So sync is to the PHRASE / MEANING,
not to a word's centre. Our rule: a move should be FINISHED by the first stressed word of the line that explains it and start
about one move-length earlier; do not promise frame-accurate word landings. (Perceived sync comes from the move being on the right subject at that sentence.)

## What each big move was for (labelled by reading Ref-1's words next to the moves; the other refs are not labelled yet)
| time | move | words | purpose |
|---|---|---|---|
| 0.63 | burst push x3.67 | "bronze ball **in** dragon's mouth" | the odd act: dive into the object |
| 1.43 | tilt, 2.37 pull x0.70 | "a mouth," / "and told the emperor" | reveal who hears it (listener) |
| 5.43 | burst push x2.72, then pull x0.56 | "whole court burst out laughing" | the laugh: crash into the crowd, pull out to see them all |
| 7.6 | drift push x1.68 over 5.8 s | "there were eight dragons coiled around a giant bronze jar..." | explanation: slow creep on the mechanism while the narrator explains |
| 20.1 | burst push x2.31 | "nothing happened. Not even a ripple" | the anticlimax beat: punch in on the thing that did not move |
| 21.2 | burst pull x0.34 | "in wine." | reveal the whole scene |
| 46.17 | drift push x3.54 over 3.4 s | "morning, ..." | slow approach to the payoff object |
Pattern: **burst = the odd act, the laugh, the anticlimax, the reveal**; **drift = explanation and ordinary action**; the first
8 s hold the most bursts.

## Engine rules (implemented in web/motion.js: camMoves + lintMoves)
1. Camera HOLDS with a creep, then a move of its own duration ends at its landing time `at` (never drifts across the whole gap).
2. Only two kinds: drift (0.6-2.4 s, scale x0.55-1.6) and burst (0.3-0.5 s, x0.25-3.8, motion blur). lintMoves reports anything else.
3. At most one burst per ~8 s; no hold longer than 4.5 s; roll only with drama:true.
4. Burst moves go to: the odd act (hook), the laugh, the anticlimax, the reveal, the payoff. Drift for everything else.
