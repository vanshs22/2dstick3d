# Directing every second (kit videos)

`SK` = `skill/rick-stickman-3d`, `K` = `experimental/mromi_style/kit`. `K/tools/` (gate.sh, review.sh, direction.sh, cams.sh) and `SK/tools/` (plan_lint.mjs, plan_build.mjs) are different folders. Quickstart: `SKILL.md`.

Every second of the film is decided before a render: what the camera does, for how long and why, and what every person on screen
does with their face, eyes, body and hands, and what they do next. Nothing is left to defaults. This page says how the plan decides
it, how the tools read it back, and which gate or lint rule fails when something is left undecided.

## 1. The plan decides, the direction sheet reads it back

- `shots.json` decides the camera: one `intent` per shot (the story reason), an optional `move`, the size `from` and `to`, and the two
  words `start` and `land` the move runs between. `why` says what the shot is for.
- `acting.json` decides the people: `faces`, `gaze`, `pose`, `blocking` and `contacts`, each keyed to a word or a time.
- `K/tools/direction.sh <video>` (run by `K/tools/review.sh`) writes `src/videos/<v>/review/DIRECTION.md`. It is read back from the real
  camera and stage, frame by frame, not from the plan. Per shot it prints:
  - the words said and the place;
  - the camera's segments, measured from its own motion: PUSH IN, PULL OUT, ZOOM IN or OUT, CRANE UP or DOWN, TRACK/ARC, HOLD, each
    with its start and end second, subject distance, lens and height;
  - every person's state at the cut, then every change at the second it happens: act (and which way a profile faces), face,
    what they look at (a person, an object id, CAMERA), seated or standing, and what the hands do (carrying X, reaching, free).
- Read it with the stills. `review.py ok` refuses a review whose `direction` field does not start with `read:`. Check:
  - each shot has one camera move in one direction, and it lands on its word;
  - nobody stands frozen: a change in face, eyes or body at least every second or so;
  - the eyes go where the words point (the speaker, the object named, the camera on a direct address);
  - the hands touch what the words say (the cup when she drops the bag, the crate while he carries it).

## 2. Camera: one decided move per shot

Rules, with the gate that enforces each (`src/engine/check/check_direction.ts`, group DIRECT):

| Rule | Gate |
|---|---|
| One move per shot, in one direction. A push that turns into a pull, or the reverse, is an undecided camera. Moves under 3 % of the subject distance are breathing, not a move. A lens change counts by the frame width at the subject, so a snap zoom that backs the camera off still counts as going in. | MOTIVATED (every move starts or stops on a cause; ONEMOVE was removed) |
| A move lasts at least 0.45 s from `start` to `land` (a snap is exempt). A 21 degree swing in 7 frames read as a jolt. When a shot has only two words, `land` may be a time in seconds. | MOVETIME |
| The move lands on its word: speed falls below 20 % of its peak within 3 frames of `land`. | LANDING |
| The land word is at least 3 frames before the next cut, so the landing is seen. | lint `land` |

How to choose:
- **push** for tension, a decision, a strain (MS to MCU on "heavy").
- **pull** for a reveal, or when the framing must widen anyway (two people while one sits down: a swing or drift there went out
  as she sat and crept back in, which the old one-move gate failed; a pull keeps going out).
- **zoom** only as a shock snap (4 to 8 frames), never as a slow move.
- **macro_slide** for a detail insert; **drift** for a calm hold that must not be dead; **swing** (arc) to show a relation from a new
  side, at most 40 degrees, and only when the framing size stays the same.
- After landing, the camera creeps on in the same direction, slower (a pull keeps easing out). It never reverses.

Timing rules taken from the 3d-animator skill's motion notes (ideas only, no code was copied):
- one move is one eased curve, not a chain of moves;
- one lens per film except a shock snap;
- give a move about 0.3 to 0.5 s of hold at its start or end when the shot allows it;
- land a frame or two before the word, never after it;
- people anticipate (a small counter-move before a big one), overshoot a little and settle;
- when several people react, stagger them by 2 to 4 frames, never in the same frame.

## 3. People: face, eyes, body, hands

- Face: a face change at least every 1.0 s on screen (lint `face_gap`).
- Body: a `gaze` and a `pose` entry for everyone on screen, and a new body key (pose, gaze, blocking, a contact starting or ending)
  at least every 3.0 s on screen (lint `direction`). A long carry gets a gaze beat (he looks at the load on "heavy").
- Eyes: name the target (a person, an object id, `cam`). `CAMERA` in the sheet means a direct address: use it on a punch line.
- Hands: a held thing is a contact (`hand: both` on the crate), a reach is a contact on the object (the cup), a sit is a seat contact.
- Sitting reads only side-on (gate SEAT). Use the `Chair` and `CafeTable` kits.

## 4. Places look like the real place

- The place `kind` names what it is ("tea shop interior at night"). Lint `realness` checks the fittings a real one has (seating,
  tables, sign, light, wares and a window for a cafe; floor, walls, ceiling and a light for any interior). Look at photos of the real
  kind of place and build what they show beyond the list.
- A vehicle is a model, never a box. A car that does not read as a car is worse than no car.
- Light it like the real place: practical lamps that glow and light the room (`Practical`), a ceiling, a little dust in the lamp
  light (`Dust`). See `LIGHT_3D.md`.

## 5. Every keyword is on screen

The voice names a thing, the picture shows that thing, big enough to read, as the word is said. Rules and checks:

- `story.json` `nouns` lists every concrete thing the voice names: `{word, object}`, `word#2` for the second use. Lint `keywords` fails
  when the voice says a word that matches an object built in the world (an id or model token: bag, crate, cup, ship, lamp) and the
  word is not a noun. Lint `noun` fails when no shot frames the object (in `sub`, as `fg`, carried by someone in `sub`, or the
  scene's `landmark`). Waive one word with `{kind: "LINT", rule: "keywords", key: "<word>", why}`.
- Gate NOUNVIS (engine, real camera): within 0.5 s of the word the object's box is in front of the camera, inside the frame, at
  least 4.5 % of the frame height tall, in the place on screen, and not behind a built kit box. It caught "tea bag" (not in the hook
  shot), "samples", "bags" and "wrapper" in the first teabag film, and the ship that was off the right edge of the carry shot.
- A prop too small to read at the shot size is fixed in one of three ways, in this order:
  1. cut or size the shot to it (an insert, MS instead of FS) when the story allows;
  2. add the object to the shot's `sub` so the framing includes it;
  3. make it a hero prop, a stylised size up (a 6 cm sample bag drawn at 3 times the real size) with a `why` on the object.
  Never waive a noun just because the object is small.
- An object held in the hands from the first frame uses a `both` contact with a negative `from` (for example -1): it is already
  in the hands at frame 0, so the poster frame has no pick-up in it.
- A far landmark (a ship) must be placed where the shot's camera looks, not where it looks plausible on a map.

## 6. Render traps that made the picture wrong (fixed in the kit; keep them fixed)

- Chunked renders: `render.sh` renders 100-frame chunks in separate pages. Anything a frame reads from state left by the previous
  frame renders differently on the first frame of a chunk (the HDRI sky flashed on frames 100, 200, 300). Test: render frames 301-304
  as one chunk and compare their sky with a single `remotion still` of frame 302; they must match.
- Anything set on the three.js scene in a React render (`scn.background`) is overwritten by a prop that is re-attached in the commit.
  Set it in a layout effect that runs on every commit.
- Screen-space AO radius is in world units. A fixed radius blacks out the lower half of a small prop filmed from close (a 3 cm bag
  at 0.5 u). The radius follows the subject distance (`0.2 x focus`, capped).

## 7. What the stories taught (chip, ticket, frisbee, coffee pot, then four round-1 test stories)

The first four fail the current gates and the round-1 tests (19_dishwasher to 22_noon_cannon) met them with waivers; this is what they found, not a recipe that passes.

- Walkers: the pace limit is 0.8 to 2.2 of the gait. A walk of 2 kit units needs 4 s, a run of 2 units needs 1.9 s. Place people near where they must go and start the key early. A person who leaves the shot while the camera frames them makes the camera push and pull (MOTIVATED): start the run on the cut.
- A subject that moves fast (a runner, a car) used to fail LANDING because the camera follows it. The gate now measures the camera relative to its subject.
- Interiors: a wide shot needs a floor deep and wide enough for its camera (CAMROOM) and nothing between the camera and a face, the ceiling box included (SETBLOCK). Room sizes are in `PLACE_RECIPES.md` (the recipe's `room`); widen with `--room` only when a gate names the shot, and print the cameras with `bash K/tools/cams.sh <video>`. Put the lights up at the ceiling.
- Everything in the way: a street lamp or sign next to the action hides faces (SETBLOCK). Move scenery out of the actors' lines, not the actors.
- Closing shot: a calm last hold covers the tail of the voice. A shot outside 1.2 to 3.0 s fails LENGTH (a 1.2 s shot can fail as 1.1999 s: use 1.25), so split a long hold and merge a very short one.
- VARIETY and the composition gates measure the picture (subject size, frame centre, camera azimuth), not the plan fields. Changing `angle` or `amount` alone does not pass: two shots under 15 degrees apart, in the same size grade, with the subject centre moved under 0.08, are the same shot. Change the staging (where people stand, which side the camera is on) or the coverage (a wide, an OTS or two-shot, a single, an insert per scene). tools/gate.sh prints GAMING when a rerun after a gate fail changed only `angle` or `amount`.
- THIRDS (eyes on a third), HEADROOM (5 to 12 %) and LEADROOM (1.5x in front) are hard, and only look at a shot whose `sub` is exactly one person (`check_framing.ts` `single`; a second part such as a prop or `pos:` makes it not single and exempts it). A deliberately centred single sets `symmetry: true` in shots.json, which exempts THIRDS only: LEADROOM and HEADROOM still apply. There is no offset field: stage the person off the centre or choose the side with `side`. MOTIVATED: a camera move starts or stops within 3 frames of an act or gaze change, a person entering or a word onset (it replaces ONEMOVE).
- Word refs: `word#n` counts every occurrence, in any case; `audio/words.txt` lists the ref of every word. A bare word is its first use (lint `cut_order` and `start_cut` say when a ref hit an earlier one); give the time in seconds if no ref fits. A land word must be 0.45 s after the start and 0.1 s before the next cut.
- Props the line names must read at a glance: scale small things up (coin 0.2 m, pie tin 0.6 m) and say why in `why`.
