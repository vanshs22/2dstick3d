# Story, storyboard and animation

## Storyboard (per shot) — `film_spec/SCHEMA.md`, checked by `tools/storyboard_schema.py`
Fields: purpose, subject, action, environment, camera, emotion, composition, timing, transition, sfx, narration_relation, **visual_event**.
Rule: every narration line has a visual event, a thing the viewer sees (who does what, 4+ words) at the moment the line is heard. `narration_relation` says how: `illustrates` (shows it), `contrasts` (shows the opposite), `precedes` / `follows` (the event is just before / after). A legacy shot without `visual_event` is reported with a derived value and a warning; a short or missing explicit one is an error.
Run: `python3 tools/storyboard_schema.py film/<id> --fix-report out.md` (table of narration vs on-screen words) and `python3 tools/film_spec_check.py film/<id>`.

## Animation (deterministic, frame based) — `tools/animation_lib.py`
Same maths in `kit/src/engine/core/tracks.ts` (`trackAt`): a frame number in, a value out. No clock, no random number without a seed, so both renderers give the same pose at the same frame.
- `Track(keys, ease)` with `at(frame)`; `to_json()` goes into `animation.json`.
- Principles as functions: `anticipate` (pull back before the move), `follow_through` (overshoot, settle), `secondary` (lagged copy for hair, hat, cloth), `walk(path, speed, fps, stride)` (root per frame plus foot-plant frames), `reach(hand0, target, f0, f1)` (hand arrives AT the object, settles).
- `contact_report(feet, hands, seat)` returns findings: `foot_floating`, `foot_sinking` (planted foot z vs ground), `hand_misses_object` (> 6 cm), `seat_wrong` (hips vs seat top). Use it on the frames of a shot; failures go into `qa_gates` as `animation` findings.
- Weight: heavier things get longer ease and settle; light things snap. Seating: hips land on the seat top plus the card's lowering (kit cast: seat 0.48, card lowered 0.45 for a seated Maya).
