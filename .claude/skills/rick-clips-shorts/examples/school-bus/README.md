# Example: "Why Every School Bus Turned Yellow" (18 s)

The inputs of the starter's example Short (`Story` / `StorySub` in the studio):
- `script.txt`: the narration (44 words). The true trick: a 1939 national conference on school-bus standards, led by
  a professor, picked one shade of yellow for all buses because yellow is seen fastest, even from the side of the eye.
  It is a demo of the pipeline, so it is shorter than a real Short (no mocker, no escalation).
- `story.json`: the story plan: 6 shots anchored on words, 7 camera beats, the accent word, one painted tag.
- `timings.json`: word timings of a test read of the script (made with `scripts/align_words.py`). No audio is shipped:
  record the script yourself (or use the install's test voice) to hear it.

Run from the studio: `python plan/plan_src.py shorts/school-bus/story.json shorts/school-bus/timings.json src/plan.gen.ts`
