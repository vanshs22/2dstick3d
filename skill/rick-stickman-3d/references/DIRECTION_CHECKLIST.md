# DIRECTION CHECKLIST: every frame decided before it is drawn

A picture is good when each thing in it was chosen for the word under it and for the pictures on both sides of it. This sheet lists every decision, who checks it
(a **lint rule**, an engine **gate**, or **eyes** = only a person looking at the still can), and the file where it is written. Run the checks in this order.

## 0. Order of work (nothing is drawn before the one above it exists)
1. `script.txt` and the voice (`new_video.sh`) -> `audio/words.txt`, `audio/sentences.json`.
2. **`plan/beats.json`**: one beat per sentence, written BEFORE the other plan files (`node $SK/tools/plan_beats.mjs --init $K/src/videos/$V` writes the skeleton).
3. `story.json` nouns -> `catalog_coverage.mjs` -> missing props built with Sculta -> `world.json` -> `scenes.json` -> `acting.json` -> `shots.json`.
4. `plan_lint.mjs` (rule `beats` fails when the plan does not do what the beats say), `plan_build.mjs --check` (gates).
5. `node $SK/tools/plan_beats.mjs $K/src/videos/$V` writes `review/BEATS.md`: the film sentence by sentence as the plan will draw it. READ IT before any render.
6. Stills of the risky frames (`NOGATE=1 bash $K/tools/stills.sh`), look, fix, only then render.

## 1. beats.json (what to show, and how one picture hands over to the next)
Per sentence: `show` (the picture in words), `subjects` (ids that must be on screen), `action` (acts that run, or `none`), `face` (expressions worn, or `none`), `camera` (the move, or `static`),
`link {kind, why}`. Link kinds: `match` (same shape, colour or place carries over the cut), `action` (a movement continues through it), `eyeline` (the look points at the next picture),
`graphic`, `contrast`, `reveal`, `time`, `place`, `none` (last). **Lint `beats`** checks every subject is framed during the sentence, the action pose runs, the face is worn, the camera moves as written,
an `action` link has a person mid-action at the cut.

## 2. Word to picture (the voice names it, the screen shows it)
| What | Check | Where |
|---|---|---|
| a noun the voice says is in frame, in the right place, big enough | lint `noun`, `keywords`, gate NOUNVIS | `story.json` nouns |
| a verb the voice says is SEEN (dug = a person in pose dig by a pit; melted = a furnace with fire; plugged = plug and socket; died = sparks) | lint `lexicon` | `references/lexicon.json` (add a row for every new verb) |
| a thing the catalog can build exists in the world (snail, potato, shovel...) | lint `lexicon` part 2, `catalog_coverage.mjs` | `assets/catalog.json`, Sculta `assets/src/*.sculta` |
| a feeling word (died, won, thousand, afraid) is on the face of everyone framed | lint `emotion` | `references/emotion.json` |
| a place word (shop, kitchen, garden) is the place on screen | lint `setting` | `scenes.json` |
| the object is near the subject when the word lands | lint `lexicon` (2.6 m), `cut` (insert has an establishing neighbour within 4.5 m) | `world.json` |

## 3. Characters: movement, expression, gaze
- Face key at least every 1.0 s, body key at least every 3.0 s while on screen (lint `face_gap`, `direction`); a gaze and a pose for everyone.
- The face fits the word (lint `emotion`); the pose fits the verb (lint `lexicon`, `beats` action).
- Gaze points at something in the place on screen (lint `place_ref`); a person does not look at nothing.
- Where people stand: 0.5 m or more apart; a two-shot has them within 4.0 m; nobody inside a solid prop (lint `placement`, `footprint` in `lib/planctx.mjs`: anything 0.45 m tall or more).
- Walk speed is believable (plan_build stops at a pace outside 0.8-2.2). Seats: a sit reads side-on (gate SEAT). Carried things ride on the hands (gate CARRY).
- Head size 0.15-0.25 of the frame width in singles and two-shots (gate HEADFILL). Hands on held things (eyes).

## 4. Characters blend into the world (eyes, then the engine does the rest)
The engine lights every card with the scene sun, sky tint and local lights (`chars/cardLight.ts`), gives each person a soft contact shadow and a shadow proxy, and applies the scene fog.
Check on the still: the shadow lies under the feet, the face is not brighter than the world around it by more than a stop, the person stands on a surface (not on a seam or in the air), the
colour of the cards sits in the same family as the set. If one person looks pasted on: set the scene `time`, move them out of a contrast edge, add a prop at their feet.

## 5. Background: 3D-ness and planning
- Every place used on screen has `layer` on its objects: at least 3 `bg`, 4 `mid`, 2 `fg` (lint `depth`); an outdoor place has a horizon object (kit `Land`, hill, tree line, building, sea).
- Each scene names its 3 set pieces and one readable sign (lint `setpieces`); dressing per shot (gate DRESS); nothing between the camera and a face (SETBLOCK).
- A room is deep enough for every camera (CAMROOM). The ground reaches the horizon (eyes: no void, no bare plane edge, no flat colour sky behind a "day" scene).
- Props of the story sit at a believable size (`scale`, `hero` 0.8-1.2 head heights for hand props).

## 6. Camera
- Lens and aperture per shot (`focal`, `fstop`, `focus`, `pull`); every move lands on its word and is 0.45 s or more (MOTIVATED, MOVETIME, LANDING).
- One travelling take of 5 s or more in a story of 25 s or more (LONGTAKE); shots 1.2-8.0 s (LENGTH); 8-14 shots in 30 s.
- Framing: thirds, headroom, lead room (THIRDS, HEADROOM, LEADROOM); never shake.
- **Cuts (lint `cut`)**: no jump cut (same subject, same place, under 2 size steps, same angle, under 30 degrees); no three shots in a row starting at one size; no three inserts in a row;
  the camera side does not flip between two shots of the same two people (the 180-degree line); an insert is established by a neighbouring shot.
- A dissolve keeps the outgoing camera moving (`tools/dissolve.py` extrapolates the last two frames; `DISSOLVE_HOLD=1` turns it off).

## 7. Previous and next pictures (continuity)
- The set never changes between shots (lint `continuity`: the set is drawn from world.json only). The place switches on the cut frame.
- Time of day and light are per scene (`scenes.json` `time`); a story that changes time changes scene at a cut.
- A person who acts across a cut keeps the act (pose keys are global in time); a person drawn in one place is not drawn in another (blocking keys).
- `review/BEATS.md` lists, per cut, the size change, the scene change and the transition; read the `CUT` lines and the `Quiet stretches` (nothing changes on screen for more than 1.2 s).

## 8. Things that are easy to miss (eyes)
1. **Captions**: they sit in the lower-middle of the frame; keep the face and the noun above them (the caption band is about 62-72 % of the frame height).
2. **First frame**: the hook is in the picture in the first 1.5 s, a moving subject and a thing that does not fit.
3. **Last frame**: the story's last picture answers its first; the final take holds the payoff, not a fade.
4. **Colour script**: warm light on the person, cool shade in the set (or the reverse), two colour families per scene; the scene sky colour equals the fog colour.
5. **Sound**: the voice is never edited; a quiet music bed and action sfx on the verbs (`kit_sound.py`); no silence over 0.5 s that is not a beat.
6. **Scale lies**: a prop larger than a head reads as a toy; a snail the size of a boot reads as a mistake. Real sizes (`PH_H`), then `hero`.
7. **Particles and fire** are in the picture only while the word is: `vis` windows and Burst `at` times (lint `lexicon` checks they are active).
8. **Texture seams**: two ground patches meeting in a hard line; blend with a patch of a third colour or a path.
9. **Repeated assets**: the same tree or crate three times in one frame reads as a stamp; vary rotation and scale.
10. **Aspect**: everything that matters is inside the 9:16 safe area (8 % margin).

## 9. Tests for the checks themselves
`bash $SK/tools/direction_test.sh $K/src/videos/<a passing video>` breaks a copy of the plan once per rule (jump cut, three same sizes, line crossed, orphan insert, smile at "died", standing inside a prop,
two people overlapping, flat set, no horizon, four beats errors) and fails when a rule does not fire. Run it after changing `lib/direction.mjs`.
