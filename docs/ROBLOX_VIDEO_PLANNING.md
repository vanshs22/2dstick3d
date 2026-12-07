# Planning a Roblox-style story video: story, world, scenes, acting, camera

A plan-first system, taken from the cinematic-short skill we built for the 2D-stick-3D style and rewritten for Roblox-style
characters (blocky R6/R15 bodies, decal faces, studs). Copy it into the Roblox skill as its planning reference. The numbers
are the ones that worked in our engine; change them only after looking at rendered frames.

The rule behind everything: **nothing is rendered until the plan passes its checks and a person has read the shot list.**
A bad plan costs minutes to fix. A bad render costs hours.

---

## 0. The pipeline

1. **Idea → story** (`story.json` + script). One true fact, the invented frame around it, and the beats.
2. **Voice → word times.** Record or generate the voice at natural speed, never sped up. Get a time for every word (whisper).
   The picture is cut to these word times.
3. **World bible** (`world.json`). Every place and every object in it, at real scale, built once.
4. **Scenes** (`scenes.json`). Which place, what time of day, what light, which layers.
5. **Acting** (`acting.json`). For each character in each beat: where they stand, what they do, what face, where they look,
   what they touch.
6. **Shots** (`shots.json`). One row per shot: why it exists (intent), subject, size, angle, move, when it starts and lands.
7. **Cards** (`cards.json`, optional). Calendar pages, counters, maps, documents.
8. **Lint the plan** (all checks in section 8). Fix the plan, not the render.
9. **STOP: show the shot list** to the person. Render nothing before they agree.
10. **Animatic**: low resolution, whole video, to check timing and camera.
11. **Stills review**: render a frame every ~0.5 s, look at every one (contact sheet).
12. **Final render**, sound mixed to -14 LUFS, contact sheet and measurements compared with the reference videos.

---

## 1. Story

`story.json`:
```json
{"kind": "story", "length": 30,
 "true": "Roblox removed the old trading system in 2019.",
 "invented": "Two friends race to make one last trade before the update.",
 "types": {"b1": "HOOK", "b2": "SETUP", "b3": "ESCALATE", "b4": "TURN", "b5": "REVEAL", "b6": "BUTTON"},
 "nouns": ["trade_window", "clock"],
 "waivers": []}
```

Rules:
- Length 30, 45 or 60 s. About 2.7 spoken words per second (30 s ≈ 80 words).
- Beat types: HOOK, SETUP, DOUBT, ESCALATE, TURN, REVEAL, BUTTON. Start with a HOOK in the first 1.5 s. End on a BUTTON
  (a last laugh or twist, not a summary).
- **One idea per beat.** If a beat says two things, split it.
- `nouns`: every object the voice names. Each one must be on screen (framed by a shot) within 3 frames of its word.
- Verbs must be acted: if the line says "grabbed", someone grabs. If it says "ran", someone runs.
- Every waiver of a check needs a written `why`.

---

## 2. World bible (`world.json`)

Every place is built once and filmed from many angles. The set never reads the camera or the shot, so continuity is automatic:
a chair is in the same spot in every shot.

```json
{"places": {
  "lobby": {"origin": [0, 0], "kind": "game lobby", "landmark": "spawn_pad", "objects": [
    {"id": "floor", "kind": "ground", "pbr": "studs_grey", "s": [40, 40], "p": [0, 0, 0]},
    {"id": "spawn_pad", "kind": "model", "model": "spawn_pad", "p": [0, 0, 6], "h": 0.4, "why": "the place's landmark"},
    {"id": "bench_1", "kind": "model", "model": "bench", "p": [-2, 0, 8], "seat": 0.45, "why": "where Bob waits"},
    {"id": "trade_window", "kind": "model", "model": "trade_ui_stand", "p": [1.5, 0, 7], "h": 1.6}
  ]}}}
```

Rules:
- **Real scale.** Decide once how big a character is (a Roblox R15 character is about 5 studs; treat 1 stud = 0.28 m, so a
  character ≈ 1.4 m) and size every object from that. A door is about 7.5 studs, a chair seat 1.6 studs high, a table 2.7.
  An object more than 10 % off its real size needs a `why` (for example a giant cartoon prop on purpose).
- **Seats at chair height only** (0.40-0.50 m). Never sit a character on a low rock or a step: the legs fold wrong.
- Every object has a reason (`why`): landmark, story prop, foreground, life. No filler for its own sake.
- Each place has a **landmark** (the thing that tells you where you are) and a **hero prop** (the story object).
- Places full of life: 10 or more things alive or moving in every scene (people in the background, flags, water, particles,
  screens, NPCs walking). An empty stage reads as a slideshow.

---

## 3. Scenes (`scenes.json`)

```json
[{"id": "lobby_day", "place": "lobby", "time": "day", "weather": "clear", "why": "where the race starts",
  "layers": {"fg": "bench_1", "action": "floor", "landmark": "spawn_pad"},
  "key_dir": [-4, 6, 3], "warm": "#ffd9a8", "cool": "#6f8fb8", "life": ["npc_walkers", "flags"], "hero_prop": "trade_window"}]
```

Rules:
- `time`: day, golden, indoor, workshop, night. Each maps to one light setup (sun colour, sky, fog, contrast). Change it only at
  a cut into another scene.
- **Three layers in every wide shot**: foreground (something close to the lens, out of focus), action, landmark behind. Depth
  comes from layers, not from a bigger set.
- Key light from the side and above (`key_dir`), warm key and cool fill. Never flat front light: Roblox plastic needs the
  shading to read as 3D.
- **Palette: 5 hues or fewer per video, each with a meaning** (for example red = danger or the rival, gold = the prize).

---

## 4. Acting (`acting.json`)

One row per character per beat. Times are **word refs** (`"trade"`, `"trade#2"` = its second time in the voice) or seconds.

```json
{"beat": "b3", "who": "bob", "emotion": "panic", "energy": 0.8,
 "faces": [["update", "shock"], ["trade", "determined"]],
 "gaze": [["update", "cam"], ["trade", "trade_window"]],
 "pose": [["update", "idle"], ["ran", "run"], ["window", "idle"]],
 "blocking": [["update", [-2, 8.5]], ["window", "trade_window"]],
 "contacts": [{"hand": "right", "object": "trade_window", "from": "click", "to": "done"}]}
```

Rules:
- **Blocking** keys say where the character is at a time: a point, or an object (stand in front of it; on a seat, sit on its
  front edge). Between two keys the character moves for the whole gap.
- **Pace from distance and time.** Measure your rig's ground speed per gait (how far the planted foot travels per second at
  pace 1). The pace is distance ÷ (time × gait speed). If it falls outside about 0.8-2.2, the plan is wrong: move the keys,
  don't let the feet slide.
- **Feet never slide.** A foot on the floor stays put. When knees bend, the hips move, not the feet. A foot that has to move
  lifts first. Check it: a planted foot moves less than 2 cm per frame.
- **Every action has anticipation and settle**: a small wind-up the other way (~4 frames), then the move with ~6 % overshoot
  that settles. No pose jumps on its first frame.
- **Change something every 0.5-1.5 s** on a standing character: a gesture, an expression, a glance. Frozen characters are
  the most common reason a video feels dead.
- **Faces (Roblox decals):** swap the face decal at each key: neutral, happy, grin, smirk, worried, shock, angry, sad, tired,
  determined, wink. Add a 2-frame blink every 2-4 s. A swap lands on the word that causes it, or 2-3 frames after (reaction).
- **Gaze:** at the other character, at the object, or at the camera (only for HOOK and BUTTON lines spoken to the viewer).
- **Contacts:** a hand reaches the object over ~0.2 s at `from`, holds it, lets go over ~0.2 s at `to`. A held prop follows the
  hand exactly.
- **Pose library**, filmed per view (side, front, 3/4): idle, walk, run, talk, point, wave, shrug, cross arms, think, cheer,
  slump, kneel, crouch, carry, lean, sit (chair), sit (floor), step up, plus anything Roblox-specific (jump, emote dances,
  tool equip). Make a pose sheet video (one act per second, three views, the act's name as caption) and look at it after any
  rig change.
- Roblox limbs are rigid blocks: there are no elbows or knees on R6. Show bends with whole-limb rotation and body lean, and
  push the silhouette (bigger lean, bigger arm swing) so poses read at Shorts size.

---

## 5. Camera (`shots.json`)

Each shot is written as a **story intent**, not as camera numbers. The intent picks the default move, angle and lens.

```json
{"name": "s4", "scene": "lobby_day", "intent": "tension", "sub": "bob", "from": "MS", "to": "MCU",
 "start": "update", "land": "gone", "why": "Bob realises the clock is running out",
 "angle": "eye", "move": "push", "transition": "cut", "cut_word": "update"}
```

### Intent table (defaults)

| Intent | Use it for | Move | Angle | Lens | Timing |
|---|---|---|---|---|---|
| establish | where we are | crane down onto the subject | high | wide (56°) | 2-3 s |
| tension | pressure building | slow push in | eye | normal (40°) | |
| reveal | show a thing or a truth | pull back | eye | normal | |
| relation | two characters, how they stand | swing (arc) | eye | normal | |
| follow | someone moving | track beside them | low | wide | |
| awe | something big | crane up | low | wide | |
| shock | a surprise | snap zoom | eye | normal | 4-8 frames, snap |
| detail | the key object | macro slide | eye | macro (21°) | |
| calm | a breath, after a peak | slow drift | eye | normal | linear |
| transition | jump in place or time | whip pan | eye | normal | 6-10 frames, snap |

Angles (camera height in degrees): low -5, eye 4, high 20, over-the-shoulder 6, top 70.
Lenses (vertical field of view): wide 56, normal 40, long 26, macro 21.
Sizes, wide to close: EWS, WS, FS, MS, MCU, CU, ECU.

### Shot fields

- `sub`: a character, `arms:<who>` (hands), `prop:<id>`, `pos:x,y,z,r`, or several joined with `+`.
- `from` / `to`: start and end size. `move`: push, pull, swing, track, crane_up, crane_down, tilt_up, zoom, macro_slide, drift,
  whip. `curve`: io (ease in-out), out, in, snap, lin. `amount`: how far, 0-1. `side`: which side of the subject.
- `start` / `land`: word refs. The move **lands on the word** that matters. `cut_word`: the cut lands on a word.
- `transition`: cut (default), dissolve4 (4-frame blend, only at a change of place or time), whip.
- `fg`: an object to keep in the foreground.
- `why`: required. A shot with no reason is cut.

### Camera rules

- **The camera never sleeps.** Every shot moves, even if only a slow drift.
- **Cut on words.** Cuts and landings sit on word starts, never in the middle of a word.
- **Shot length**: most 1.5-3.5 s. A beat longer than ~3.4 s needs a second key (a push, a new angle) about every 3 s.
- **No three shots of the same size in a row.** Climb the ladder (WS → MS → CU → macro) or change the angle.
- **Shot-size budget**: close-ups of a character's face at most ~12 % of the video. Wide shots, places and props at least
  ~40 %. Story videos live in wide and medium shots.
- **Motives for angles**: high angle = geography, establish, follow, reveal. Low angle = power, threat, awe (reveal,
  emphasis, hook, reaction). A push needs a motive (emphasis, reveal, hook, tension). An orbit needs one (follow, reveal,
  establish).
- **A reveal frames an object**, not a person. **A reaction is MS or closer.**
- **Axis (180°) rule**: in a two-character scene, keep the camera on one side of the line between them unless a shot's why
  says otherwise.
- **Screen direction**: someone walking screen-right keeps walking screen-right across the cut.
- **Rhythm**: shots do not get longer toward the climax. Speed up into the TURN, breathe after the REVEAL.
- **At least 2 kinds of transition per video, one with depth** (a whip, or a card flying in from depth). Plain fades only
  for place or time changes.
- **Name the object, show the object**: within 3 frames of its word.
- **A kick, jump or fall needs MS or wider** so the whole body and the target are in frame.
- **Faces toward the lens**: in each shot, the speaking character's face is turned at least 3/4 to the camera.

---

## 6. Captions, cards, motion graphics

- **Captions**: 1-3 words at a time. Small words (the, a, to, of…) ride with the next word. Two content words pair only if
  they are short (12 letters together or less). Break on punctuation or a pause longer than 0.25 s. One caption style,
  at most **2 text levels** on screen (big word + small label).
- **Cards** (full-frame graphics: calendar, counter, map, document, Roblox UI mock): 1.0-3.0 s, title of 5 words or fewer,
  3 lines of text or fewer, never across a cut, never overlapping another card. Enter from depth (turning), exit by flying
  past the lens with blur. The background behind a card breathes (slow 1 → 1.06 scale).
- **Counters**: tabular digits (fixed width), value computed from the frame (deterministic), ease out.
- **Determinism**: every frame is a pure function of its frame number. No random without a fixed seed, no timers, and every
  animation end lands on a whole frame.

---

## 7. Sound

- Voice at natural speed, never sped up or pitch-edited.
- A room-tone or ambience bed per scene; a whoosh on whips and card entries; a hit on shocks and reveals.
- Final mix at -14 LUFS integrated.

---

## 8. Checks (run before any render)

Plan checks (on the JSON files):

| Check | Fails when |
|---|---|
| schema | a field is missing, misspelled or out of range |
| words | a word ref is not in the voice |
| nouns | a named object is not framed within 3 frames of its word |
| verbs | the line says an action nobody performs |
| scale | an object is more than 10 % off its real size with no why |
| seat | a seat is not 0.40-0.50 m |
| model | a model file is missing |
| continuity | the set code reads the camera or the shot |
| shot sizes | three same sizes in a row; close-up or wide budget broken |
| motives | an angle, push or orbit without the matching why |
| pace | a move is too fast or too slow for its gait |

Render-side checks (on the computed frames, before rendering pixels):

| Check | Fails when |
|---|---|
| FLOOR | feet go through the floor or float |
| SEAT | a seated character's hips are not on the seat, or the seat hides the legs |
| CONTACT | a hand does not reach what it holds |
| foot slide | a planted foot moves more than 2 cm per frame |
| jitter | a pose's jerk is far above the walk's |
| OCCL | the subject is hidden behind an object |
| CAMFACE | the speaker's face is turned away from the lens |
| SCREENDIR | a walker flips screen direction across a cut |
| SHOTLEN / RHYTHM | shots too long, or getting longer toward the climax |
| MOVING | a shot with a still camera |
| CARD | a card breaks the card rules |

After rendering: look at every still of the contact sheet. Checks catch geometry; only looking catches ugliness.

---

## 9. What to show the person at the STOP

A shot list table, one row per shot: time, beat, scene, intent, subject, size, angle, move, the words it covers, why. Plus the
cast list, the places, and any waivers. Render after they agree.

---

## 10. How to improve the Roblox skill with this (do in order)

1. Add the six plan files and their schemas (sections 1-5) to the skill. Make the skill write the plan before any scene code.
2. Add the plan checks (section 8, first table) as one lint script that prints PASS or FAIL per rule, with a test fixture that
   must fail for each rule.
3. Replace hand-written camera numbers with the intent table (section 5): code reads a shot row and produces the camera move.
4. Build the world bible once per place, with real scale (section 2), and draw sets only from it.
5. Build the pose library for your Roblox rigs (section 4), make the pose sheet video, add the foot-slide and jitter checks.
6. Add face-decal swaps and blinks driven by the `faces` track.
7. Add captions, cards and transitions (section 6).
8. Add the render-side checks (section 8, second table).
9. Make the STOP step mandatory: the skill prints the shot list and waits.
10. Make one 30 s proof story that uses walk, run, sit, carry, two places, a night scene, a card and an object close-up. Fix the
    skill wherever that story needs a hand edit.
