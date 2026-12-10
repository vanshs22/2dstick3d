# Performance: the pose library

> `K` = `experimental/mromi_style/kit`, `SK` = `skill/rick-stickman-3d`; `K/tools` and `SK/tools` are different folders.

Acts are set per person in `stage.ts` (`act`, with `lf` = frames since the act started) and planned in acting.json `pose`.
Kit code: `src/engine/chars/rig.tsx`.

## Acts added for stories (T7)

| Act | What it does | Best view |
|---|---|---|
| `run` | fast stride (pace x1.7), forward lean 0.2, elbows bent and pumping, a flight phase; a dip before the first stride | side |
| `crouch` | hips drop to 0.13 body units, knees forward, hands at the knees, back leaning in | side, front |
| `kneel` | the front foot stays planted (solved each frame), the back knee goes down; the back foot lifts first, then travels | side |
| `sit_ground` | sits on the floor, legs out, leaning back on the hands | side, front |
| `sit_chair` | sits on a seat: needs `sit: {y, k, id}` on a measured seat (SEATS), otherwise a 0.45 m chair is assumed; hands on the thighs | side, 3/4 |
| `sit_desk` | like `sit_chair`, torso leans toward the desk, both forearms on its top; the seat height comes from the catalog probe (BODY_IK.md) | side |
| `sit_lean_back` | back against the chair, head tipped back, one hand on the belly, one arm hanging back | side |
| `sit_side` | sits sideways to the chair: one arm over the backrest, the other hand on the knee, head turned back | side |
| `carry` | walks with both hands under a held object at chest height; the weight pulls the shoulders back | side, front |
| `lean` | against a wall or rail on the `dir` side, ankles crossed, the free hand in front | front, side |
| `step_up` | one foot onto a 0.10 m step, then the body rises over it, with a small settle bob | side |

Every one of them starts with a wind-up the other way (4 frames) and eases in to its pose with about 6 % overshoot that
settles (the `entry()` curve: no jump on the first frame). Feet that are on the floor stay where they stood: when the knees
bend, the hips move back (`pinFeet`), and a foot that has to move lifts first.

## Seats

Chair-height seats only: a seat top of 0.40-0.50 m real (plan_lint `seat`). Never sit a character on a low stone or a step.
A flat character card must sit on the front edge of the seat (0.15 m or more toward the camera from its centre), or the
seat hides the legs (SEAT gate). The cast has short legs (0.8 head heights, like the reference Shorts), so on a real 0.45 m
seat the thighs slope down a little and the feet still reach the floor; that is the intended look.

## Checks

- `npx tsx tools/foot_slide.ts` (run in the kit folder `K`): a planted foot moves less than 2 cm real per frame, in side and front view, for every
  act (run and carry step by design and are reported, not gated). It also measures jitter: the mean jerk (third
  difference) of the hips and feet, after mixamo-llm-mocap's `eval_fidelity.py`. A new act fails above 2x the worst older act
  (walk), times the cube of its step rate against walk (run: 1.7). Prints `FOOT SLIDE: PASS`.
- SEAT and CONTACT gates in `gates.ts` (hips on the seat, feet on the floor).
- The pose sheet video `13_poses`: one act per second, three copies (front, side, 3/4), the act's name as the caption.
  View its stills (every 5th frame) after any rig change.
