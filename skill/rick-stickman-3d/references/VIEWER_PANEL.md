# Viewer panel: would anyone stay?

Idea from the scroll-test skill (Scouty, tryscouty.com): a simulated focus group that finds the moments a real audience would scroll away
from. It is a rehearsal, not a forecast. It predicts no views and has no score. We use it as a review step after the gates, because the
gates check that the picture is correct and the panel checks that it is worth watching.

## Run it (after `review.sh`, before `render.sh`)

1. `python3 tools/panel_prep.py <kitDir> <videoId>` writes `review/PANEL_TIMELINE.md` (second, words, shot, subject, card) and prints the
   hook warnings that need no panel: voice starts after 0.6 s, no tension word in the first sentence, a calm first shot.
2. Cast ten viewers, each one line (age, why they are on the feed, what they like): 3 ideal viewers for the topic, 3 nearby, 2 casual
   scrollers, 1 skeptic, 1 fan of the topic. Never ten ideal viewers.
3. Each viewer reads the timeline and the animatic stills only (not the plan), alone, and writes: the second they scroll (or "stayed"),
   the words or picture at that moment, one honest line why, and what would have kept them five more seconds. Where subagents are allowed
   run one per viewer; otherwise write them in order and never revise an earlier one.
4. Count: gone by second 3, gone by second 10, stayed to the end, median scroll second. One viewer's reason is a note; three or more is a
   finding. Write `review/PANEL.md`: headline ("6 of 10 gone by second 3"), the table, the top 3 fixes with a rewritten line each, a
   rewritten first 5 seconds, and the caveat (simulated, blind, what could not be read).
5. Fix the findings in the plan (script, first shot, order), rebuild, rerun the gates. Keep blind: do not show the panel real numbers.
6. After posting, compare real retention drop-offs with the panel's. Keep the profiles that matched, replace those that did not.

`review.py ok` needs `review.json` field `panel` to start with `read:` (what the panel found and what was changed).

## What the panel keeps finding (check these before running it)

- The first 3 seconds say what is odd or at stake, in a picture and a line. A date or a place name first loses the cold viewers.
- The first shot shows a face or a thing in motion, not a quiet wide.
- A card, a title or a long wide shot over a spoken setup reads as nothing happening: keep each setup shot under 2.5 s and change the picture.
- Every fix on the picture is a keyword shown as it is said (see DIRECTING.md section 5).
- The last line is the payoff: it lands on the last shot, not a trailing line after it.
