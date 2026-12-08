# Directing every second (kit videos)

Every second of the film is decided before a render: what the camera does, for how long and why, and what every person on screen
does with their face, eyes, body and hands, and what they do next. Nothing is left to defaults. This page says how the plan decides
it, how the tools read it back, and which gate or lint rule fails when something is left undecided.

## 1. The plan decides, the direction sheet reads it back

- `shots.json` decides the camera: one `intent` per shot (the story reason), an optional `move`, the size `from` and `to`, and the two
  words `start` and `land` the move runs between. `why` says what the shot is for.
- `acting.json` decides the people: `faces`, `gaze`, `pose`, `blocking` and `contacts`, each keyed to a word or a time.
- `tools/direction.sh <video>` (run by `tools/review.sh`) writes `src/videos/<v>/review/DIRECTION.md`. It is read back from the real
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
| One move per shot, in one direction. A push that turns into a pull, or the reverse, is an undecided camera. Moves under 3 % of the subject distance are breathing, not a move. A lens change counts by the frame width at the subject, so a snap zoom that backs the camera off still counts as going in. | ONEMOVE |
| A move lasts at least 0.45 s from `start` to `land` (a snap is exempt). A 21 degree swing in 7 frames read as a jolt. When a shot has only two words, `land` may be a time in seconds. | MOVETIME |
| The move lands on its word: speed falls below 20 % of its peak within 3 frames of `land`. | LANDING |
| The land word is at least 3 frames before the next cut, so the landing is seen. | lint `land` |

How to choose:
- **push** for tension, a decision, a strain (MS to MCU on "heavy").
- **pull** for a reveal, or when the framing must widen anyway (two people while one sits down: a swing or drift there went out
  as she sat and crept back in, which ONEMOVE failed; a pull keeps going out).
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
