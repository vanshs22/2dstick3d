# Camera direction: the story picks the move

> `K` = `experimental/mromi_style/kit`, `SK` = `skill/rick-stickman-3d`; `K/tools` and `SK/tools` are different folders.

The camera never runs fixed numbers. For every shot, the plan answers one question: what should the viewer feel or notice
here? That answer is the shot's **intent**. The intent picks the move, the angle and the lens. The voice picks when the move
starts and the word it lands on. Code: `src/engine/camera/direct.ts` in the kit (repo copy: `experimental/mromi_style/kit/`) (`direct()`, `INTENTS`).

## Intent table

| Intent | Default move | Angle | Lens (fov) | Timing |
|---|---|---|---|---|
| establish (a new place) | crane_down | high (el 20, starts 4-10 deg higher) | wide 56 | 2-3 s in a story; lands as the place is named |
| tension (realisation, a key fact) | push (one size tighter) | eye (el 4) | normal 40 | starts on the setup word, lands on the key word |
| reveal (isolation, consequence) | pull (one size wider, rising 2-6 deg) | eye | normal 40 | slow start, lands wide on the reveal word |
| relation (two people, a person and an object) | swing (15-35 deg arc) | eye | normal 40 | never more than 40 deg in one shot (cut instead) |
| follow (walk, run, carry) | track (6-12 deg alongside) | low (el -5) | wide 56 | matches the action; ends as the action ends |
| awe (scale, power) | crane_up (8-18 deg) | low | wide 56 | slow, then a hold |
| shock (a sudden fact, comedy) | zoom (one size tighter, fov x0.7) | eye | normal 40 | 4-8 frames, curve snap, lands exactly on the word |
| detail (the hero object) | macro_slide (6-14 deg slide) | eye | macro 21 | text or mechanism readable at the end |
| calm (waiting, dread) | drift (2-5 deg) | eye | normal 40 | constant speed (curve lin) |
| transition (change of place) | whip: a whip-pan blur over the cut (`whipsOf()` -> WHIPS) | eye | normal 40 | 6-10 frames, centred on the land word |

Any move can be used with any intent when the story needs it (`move` overrides the default). `amount` (0-1, default 0.5)
scales the move: a bigger emotion gets a bigger move.

Angles: low el -5, eye 4, high 20, ots 6, top 70. Lenses: wide 56, normal 40, long 26, macro 21 (vertical fov, degrees).

## A shot in shots.json

```json
{"name": "s4", "scene": "camp", "intent": "tension", "sub": "woman", "from": "MS", "to": "CU", "side": 15,
 "start": "lantern", "land": "key", "curve": "io", "amount": 0.6, "fg": "crate",
 "why": "she understands the lantern is the key", "transition": "cut", "cut_word": "she"}
```

- `start` / `land`: a spoken word (case-insensitive; `the#2` = second "the") or seconds. The move starts at `start` and
  reaches its end framing exactly at `land`. After landing, the camera keeps a slow creep until the next cut (no dead frame;
  none after a snap).
- `from` / `to`: shot sizes (ECU CU MCU MS FS WS EWS). `to` defaults by move (push and zoom one size tighter, pull one wider).
- `sub`: who or what is framed. Use character names joined with `+` (`woman+goldman`) for people. A `prop:` box is framed as
  a whole box at every size, so a "medium" on a box comes out wide.
- `side`: camera azimuth from the subject in degrees (0 = camera on +z). A negative `side` swings the other way.
- `why`: the story reason. A shot without it is refused.

## What direct() does

Each shot becomes a take with two keys. Key 1 is the framing at the cut, held until `start`. Key 2 is the landed framing,
reached by a travel of exactly `land - start` seconds (`lead 0`, `dur`). Both keys set `arc 0` and key 2 sets its own
small creep, so no default drift leaks in (key 1 keeps the engine's short opening settle). A snap move turns operator
smoothing off, so it is not smeared past its word. `tilt_up` is a rising view (pedestal) for now, not a pure tilt. The travel uses the shot's `curve` (from gsap: `snap` = expo.out; `in` and `out` = power1, the
kit's old curves; `io` = smoothstep). With no curve it uses the reference curve (speed peak at about 42 % of the move).

It refuses, with a message that names the shot:
- a shot with no `why`;
- an unknown intent;
- a word that is not in the voice;
- `land` not after `start`;
- `start` before the shot's cut;
- `land` less than 3 frames before the next cut (the landing must be on screen);
- a shock or transition with fewer than 4 frames between its cut and its land word;
- `amount` outside 0-1;
- a swing over 40 degrees (a safety net: the largest swing an amount can ask for is 35).

Use in the video's `takes.ts`:
`export const TAKES = direct(SHOTS, WORDS_REAL, SHOT_REAL); export const WHIPS = whipsOf(SHOTS, WORDS_REAL);`
Self-check: `npx tsx src/engine/camera/direct.test.ts` prints PASS.

## The direction gates (hard gate DIRECT)

`gates.ts` checks the direction itself, not fixed numbers (code: `src/engine/check/check_direction.ts`):

- **MOTIVE**: every take was built by `direct()` (it carries an intent) and has a `why`.
- **VARIETY**: no move type three times in a row, and no two shots with the same move, sizes, angle and amount.
- **LANDING**: the move lands on its word. Within 3 frames of `land`, the camera speed is below 20 % of its peak
  (a `snap` move must be 95 % done by then). Frames that cross a cut are ignored: a cut is a jump, not a move.
- **STILL**: no near-still camera for more than 1 s, unless the intent is `calm` or `shock`.
- **LENGTH**: shots last 1.2-3.0 s (aim 1.5-2.5 s, the reference range), and the first shot is EWS, WS or FS.

Warnings (they never block):
- SHOTLEN: a shot outside 1.5-2.5 s.
- MOVING: the camera moves in under 85 % of the frames (references: 89-99 %).
- MEDIAN: the median shot is outside 1.4-2.5 s.
- SCREENDIR: a walker's screen direction flips across a cut.
- RHYTHM: the shots don't get shorter toward the end.

A waiver in the video's `solids.ts` can name one rule: `{key: '*', kind: 'DIRECT', rule: 'LENGTH', why: '...'}`.
Use one only for a test video (the lookbook's 1 s look-test shots), never to pass a story.

Proof that each gate catches its mistake: `K/tools/dirtest.sh` runs the `_dirtest` fixture, which breaks each rule once, and
prints DIRTEST PASS only when all five fail by name. Videos made before these gates fail MOTIVE (their shots have no intent).

## Camera grammar additions (Master animated shorts skill, section 8; references/MASTER_SKILL_COMPARE.md)
- **Hold the proof.** A story noun stays on screen until its word has ended plus 0.3 s. Soft gate HOLD (`check_set.ts`): the same on-screen test as NOUNVIS, run at word end + 0.3 s. Cut on the next word, or move the cut later.
- **Dutch tilt.** Shot field `roll` (degrees, at most 12, only for intent tension, shock or awe): the whole shot is rolled. Comedy or unease, not a default.
- **Tie moves to words, not seconds**, show the lit side of the subject, hold a macro on the proof, never park the lens behind a dark foreground object: already enforced (LANDING, MOTIVATED, SETBLOCK, NOUNVIS).
- **Joins.** The references use the 6-frame dissolve as the default (14-100 % of joins) and cut for a shock; a cut-only film fails checker P037. Use a dissolve where the picture changes by place or time, a cut where a hard reveal lands.
- **Shots per minute:** 10.7-21.6 (P023). A 30 s film wants 5-11 shots; 12 was too many. Merge two inserts that share a frame (the parts heap and the materials tray) into one macro slide.
- **Calm idle.** Standing people breathe, blink and glance, and nothing else. The earlier restless sway and the random line jitter on every frame were removed: viewers saw people shaking. `film3d/shake.py` stops a film in which a body part trembles. Do not put jitter back to raise the checker's count of new pictures per second; a moving camera does that. The advice in `vendor/master-animated-shorts` to keep hips, rock and head restless does not apply here.
- **Not built yet:** foreground wipe (a head or pole crossing the lens), shape-match dissolve, screen dive. The engine has cut, dissolve4 and whip only.
