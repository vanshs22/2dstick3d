# Story intelligence skill
Module: `studio/story_intel.py`, `studio/direction.py`.
1. Split narration into sentences; classify each (claim, time claim, human beat, mechanism).
2. Extract factual claims; each carries a status (verified / disputed / uncertain) and a source id.
3. `direction.build(canon, beats)` writes `direction.json`: per sentence narrative purpose, main subject, visual event, characters, objects, environment, character action, object action, camera framing, camera movement, duration, sound event, transition.
4. `direction.lint`: a sentence that claims a time reduction needs a comparison (overlay `time_compare`, or before/after shots). Open warning in the Model T film: sentence 5 ("five minutes").
Rule: never visualise an uncertain claim as fact; show it as a quoted figure with its caveat.
