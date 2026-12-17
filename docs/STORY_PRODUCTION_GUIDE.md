# Story production guide

1. **Topic and facts.** Pick a topic with one surprising, true mechanism. Write each fact with a source URL in `story.json/facts`. Put anything you could not verify in `not_claimed`. It must not appear in the narration.
2. **Shape** (from the references, `REFERENCE_FILM_BIBLE.md`): shocking image, then a reaction that looks wrong, the turn, "You see," and the mechanism, the rule, and a payoff that closes the opening image.
3. **Narration first.** Write the lines at 2.6–3.2 words per second. Shot timing comes from the word count (`build_spec.py`), never the other way round.
4. **One visual event per line.** If a line has nothing new to show, cut the line or add the event.
5. **Shot list.** Fill every field (scene, start, duration, narration, location, characters with pose, expression and face target, props state, size, angle, movement, composition, lighting, visual objective, transition, `must_see`). Then run `film_spec_check.py`.
6. **Storyboard.** Follow `STORYBOARD_PIPELINE.md`: dry-run gates, a low-resolution look pass, final stills, contact sheets, then QA.
7. **Approval.** Fill in `STORY_APPROVAL.md` and stop. Animation and long renders wait for the user.

Worked example: `film/stalled_crossing/` and `storyboard/wrong_way/`.
