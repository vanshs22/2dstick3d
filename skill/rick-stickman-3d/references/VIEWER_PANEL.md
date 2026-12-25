# Viewer panel: would anyone stay?

Idea from the scroll-test skill (Scouty, tryscouty.com): a simulated focus group that finds the moments a real audience would scroll away
from. It is a rehearsal, not a forecast. It predicts no views and has no score. We use it as a review step after the gates, because the
gates check that the picture is correct and the panel checks that it is worth watching.

## Run it (after `review.sh`, before `render.sh`)

1. `K/tools/review.sh` already runs `python3 K/tools/panel_prep.py . <videoId>`; by hand: `python3 skill/rick-stickman-3d/tools/panel_prep.py experimental/mromi_style/kit <videoId>` (`SK/tools` and `K/tools` hold the same script). It writes `review/PANEL_TIMELINE.md` (second, words, shot, subject, card) and prints the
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

## The viewer record: `src/videos/<v>/review/viewers.json`

`K/tools/ship.sh` reads this file and needs at least 3 entries. One JSON array, one object per viewer:

```json
[{"viewer": "Mia, 24, scrolls for food facts", "kind": "human",
  "saw": "what happened, in their words",
  "funny": "what was funny (or 'nothing')",
  "looked_away": "where attention dropped: second, words or picture (or 'stayed')",
  "verdict": "pass", "fixes": []}]
```

- `kind`: `human` or `agent`. REALISM_PLAN 7.4 counts only humans who have not seen the plan. In this test environment the user approved
  agent viewers (for example a critic and a scout), so `agent` is accepted, and `ship.sh` prints `VIEWERS: agent panel (no human viewers)`
  when no entry is `human`. An agent panel is a rehearsal, not the viewer test: say so when reporting the result.
- `saw`, `funny`, `looked_away`: non-empty text, written before the viewer is told anything about the plan.
- `verdict`: `pass` or `fix`. `ship.sh` fails while any entry says `fix`: apply `fixes`, then record the panel again.
- `fixes`: array of strings (empty when `pass`).

## Story lint

`skill/rick-stickman-3d/tools/story_lint.mjs <planDir> [--words words.json]` checks REALISM_PLAN section 6 (rules `hook`, `turn`, `joke`,
`slideshow`, `change`; the header of the file lists each). It needs `story.json` `hook {picture, line}`, `turn {beat}`,
`joke {setup, payoff}` (shot names) and `scenes.json` `want`, `obstacle`, `change`. Test: `bash skill/rick-stickman-3d/tools/story_lint_test.sh`. `plan_lint.mjs` runs it. (`kit_story_lint.mjs` is the old `[beat]` format: do not use it.)

## Blind viewer (studio films, gate 5)

A fresh reader with no repository, logs or check results. Input: the script, one still per shot, 8-frame strips, `audio_qa.json`. Scores out of 10, one sentence of evidence and one fix each: scroll-stop hook, conflict and comedy, character appeal, camera and depth, loop and ending. It cannot hear: say so, do not score the sound.

## The five critics (studio films, phase 5)

Each a fresh agent. None sees another's answer, the logic or gate results, or this repository beyond the files named. Each writes `board/jury/<name>.json`: `{"score": 0-10, "findings": [{"shot": "shot_007", "x": 0.4, "y": 0.6, "problem": "...", "fix": "..."}]}` with x, y as shares of the picture.

| name | reads | judges |
|---|---|---|
| story | storyboard.md, FACTS.md, storyboard.png | truth, hook, cause between beats, pace, the loop |
| camera | storyboard.png, storyboard.md | scale, variety of size, two-shots, a reason for every move, where the eye goes across cuts |
| lookdev | storyboard.png, panels | ink, exposure, colour arc, materials, depth, people standing off the walls |
| acting | storyboard.png, panels | silhouettes, lines of action, heads, props in hands, who is stiff |
| viewer | storyboard.png only | would a stranger keep watching: hook, clarity on a phone, laughs, captions |
