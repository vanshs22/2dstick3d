# Story approval: The Wrong Way

**Status: waiting for your approval.** Nothing past the storyboard has been made. No animation render and no GPU time have been used.

| Item | Where |
|---|---|
| Full story | `story/complete_story.md` |
| Narration (24 lines, 64 s) | `story/narration.md` |
| Beats, each with its visual event | `story/narrative_beats.json` |
| Shot list (24 shots; all fields) | `metadata/shot_list.json`, source of truth `film/stalled_crossing/shots.json` |
| One full-frame still per shot, plus start/action/end keyframes for action shots | `frames/`, `keyframes/` |
| Contact sheets | `contact_sheets/full_film.jpg` and `contact_sheets/scene_*.jpg` |
| QA of every frame | `reports/storyboard_qa.md` |

## Checklist against the master prompt (Part 3)

- [x] The topic has a factual core with sources (Operation Lifesaver). Unverified claims are listed and kept out.
- [x] Narration was written before the shots (`build_spec.py` holds the lines; shot timing comes from them at 2.8 words/s).
- [x] Every beat has a visual event: no line is narrated over a static shot with nothing new in it.
- [x] Opening hook (flash-forward), escalation, turn, conflict, mechanism ("You see,"), rule, payoff that closes the opening image.
- [x] Every story beat uses the actual 3D assets: car, locomotive, crossing, cast.

## What I want you to decide

1. **Story:** approve, or change the beats or narration.
2. **Look:** is the storyboard look (convertible story car, autumn crossing, canon cast) the direction to animate?
3. **Next step:** after approval, rig and animation production (Part 15) starts, beginning with a short A/B test. No full-film render runs before that.
