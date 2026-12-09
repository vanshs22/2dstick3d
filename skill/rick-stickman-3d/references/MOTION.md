# Motion, takes, timing and sound (the film layer)

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Sources: our own measurements (`refs/RICK_MEASURED.md`, 141 shots), the kits' measured camera study ("Premium Light
Kit" 03_CAMERA_GRAMMAR: three refs checked by eye) and the "3D Animation Master Prompts" method. Numbers, not adjectives.

## 1. The grammar (what the reference actually does)
| measure | value | rule for us |
|---|---|---|
| true hard cuts | ~1 per video | cut only at a mood switch or a reaction punch |
| edits | 3-6 frame cross-dissolves at **place or time changes** | one dissolve per location change, never inside a place |
| take length (between edits) | 3.4-5 s (ours measured p50 2.6, p90 6.7) | one camera per place, 3-6 s |
| camera moving | 77 % of the time > 10 %/s; drifting 97 % | never still: holds creep in |
| move mix | push-in 53 %, pull-back 22 %, crane/tilt 13 %, arc/track 12 % | default move = push-in |
| move length | 0.6-1.3 s, one every ~2 s | short purposeful moves |
| ease | speed peaks at ~40 % of the move; soft start, longer settle | `E.ref` in `web/motion.js` |
| subject changes | the SAME camera travels to the next subject (pull-back + arc, push-in) | not a cut |
| timing | each move LANDS ON the word that names its subject | keys at `beat(words, 'soup')` |
| roll | p50 3.6°, drama up to 5° (p90 28° on whips) | roll only for drama / impact |
| depth of field | strong (DOF index p50 0.19) | focus follows the subject each frame |

## 2. How to build a film (stickworld)
1. **Script + voice**: `films/<name>/script.txt`. Voice: the user's recording, or Piper TTS offline
   (`python3 -m piper -m en_US-ryan-high.onnx -f voice.wav < script.txt`, voice from huggingface rhasspy/piper-voices).
   Word times: `python3 tools/transcribe.py voice.wav voice` -> `voice.words.json`.
2. **One scene module per place = one TAKE** (`scenes/<film>_<place>.js`):
   - `build(ctx)`: build the place, stage the cast, then derive camera keys from clean `autoCamera()` poses (it returns
     `{pos, look, fov}`), timed with `beat(words, '<word>')`. Store as `ctx.take`. Call `ctx.mustSee([])` once the keys are made.
   - `frame(ctx, f)`: `t = f / ctx.fps`; `ctx.applyCam(ctx.camera, ctx.camAt(ctx.take, t))`; focus = camera-to-look
     distance; `ctx.life(card, t, seed)` on EVERY visible character (breathing bob + blinks); actions switch on words
     (`emotion = t >= beat(words,'laughed') ? 'laugh' : 'happy'`, `act()` for overshoot pops); continuous work animates
     (the stirring spoon circles inside the pot through `reachWorld`).
   - Frame 0 is the hook image: no fade-in.
3. **Stills first**: render the start, every key, the MIDDLE of every move and the last frame
   (`node render.mjs <scene> 0,60,92,110,121,150 out/<film>`). Mid-move frames catch a camera that looks at the floor
   or passes through a character. Fix, then render all frames.
4. **Render**: `node render.mjs <scene> <from>-<to> out/<film>` per take (ranges `a-b[:step]`; `RESUME=1` skips
   finished frames). Neighbouring takes OVERLAP by 4-7 frames: that overlap becomes the dissolve.
5. **Finish**: `python3 tools/film.py films/<name>` (reads `film.json`):
   - picture: per-take clips, xfade over the overlaps, 1080x1920 H.264;
   - sound: synthesized music bed (pluck arpeggio + pad), stops dead before the twist word;
     SFX (whoosh landing on each big camera move, low hit on the payoff word, ambience per place);
   - levels: music -12 dB gated RMS under the voice, SFX peaks <= 0.7x voice peak, master -14 LUFS, limiter -1 dBFS;
   - QA: duration, loudness, true peak, music level, frozen spans (>= 0.4 s). `out/<film>/qa.txt`.
6. **Analyse the result like a reference**: `python3 tools/analyze_ref.py films/<name>/<name>.mp4` and compare shots,
   moving %, push/pull, DOF, colour with `refs/RICK_MEASURED.md`. Fix the biggest gap first.

## 3. Staging for motion
- A place where people watch something (sea, fire, crowd) is shot from BEHIND them on the land side; push past them
  to the thing they watch, ending over the shoulder (head in the lower third, the subject above). Back views are right here.
- Keep a straight path clear: a travel between subjects must not pass through a character or furniture. Check mid-move stills.
- A character must not leave the frame mid-sentence unless the move is a deliberate reveal past them.

## 4. First film measured (films/soup, 10 s) vs the reference
| measure | ours | reference (median) | verdict |
|---|---|---|---|
| camera moving | 87 % | 96 % (any drift 97 %) | OK |
| push / pull | 76 % / 11 % | 62 % / 29 % | add more pull-back reveals |
| take length | 3.0-3.5 s | 2.6 s p50, 3.4-5 s per take | OK |
| roll per take | 9-17° (whip travel) | 3.6° p50 | lower: keep `up` level on travels, roll only on drama |
| brightness | 129 | 111 | too bright: lower interior exposure ~10 % |
| saturation | 72 (kitchen 42) | 123 | biggest gap: richer wall/floor/cabinet colours, grade sat up on interiors |
| loudness / peak | -14.9 LUFS / -1.1 dBTP | -14 LUFS | OK |
Fix order: saturation, then brightness, then roll.

## 5. Gates added in round 6 (all automatic, printed in the render log)
- **Resolution:** render native 1080x1920 (`render.mjs` default; the page gets `w`/`h`). Never upscale. Ink widths scale with height.
- **Gate L (look):** export `LOOK = { frame, lum: 111, sat: 123 }` from each take. The engine measures that frame like
  `analyze_ref.py` and steers exposure + grade until within ±6-10 %. `LOOK ISSUE` = the place's colours are too pale:
  change the palette (walls, floor, props), not the grade. The kitchen passed only after warm yellow walls + terracotta floor.
- **Placement:** things on one surface never overlap (`PLACE ISSUE COLLISION`); a pan handle may overhang (`overhang: 0.22`).
- **Reach slide** (hand into a counter) only for a hand in frame and at most 0.3 m, or the character visibly moves in depth.
- **Storyboard before render:** one still per beat (start, each key, mid-move) labelled with beat + word, sent to the user.
  Camera rules from round 6: dolly along the front of the room, never a whip across it; a reaction shot is clean (no
  half-cut person at the edge); nothing in the foreground covers the speaker (remove the jug, don't frame around it).

## 6. Human motion: every frame is the in-between of its neighbours (round 8)
Never switch a pose, an action or a face between two frames. Write a character's PERFORMANCE as key poses on the
timeline and let `perform(track, t)` (web/motion.js) make the frames between them; `drawStick` blends the posture
(`spec.blend = { action, pose, k }`: lean, hip drop, feet, head tilt and every free hand target).
Rules it encodes (and you must follow when writing tracks):
| principle | rule in numbers |
|---|---|
| timing | arm/torso changes 0.5-0.7 s (`dur`), small face/hand changes 0.25-0.35 s; a snap only with `spec.fast` |
| slow in / slow out | speed peaks at 40 % of the move, never linear, never a hard stop |
| anticipation | a 4 % dip the other way in the first 12 % of the move |
| overshoot + settle | 5 % past the target, then settles (`ease: 'smooth'` turns it off for calm moves) |
| arcs | hands travel on curves (blending landmark targets on the moving body gives arcs; check the onion skin) |
| head leads | the new gaze arrives 0.1 s before the body moves |
| face changes | behind a blink across the middle of the change; no idle blink 0.35 s before / during a change |
| reaction lag | a listener reacts 0.1-0.25 s AFTER the word they react to; a speaker's gesture lands ON the stressed word |
| holds | alive: `life()` breathing + blinks, laughs shake and ease off, nobody freezes for 1.5 s |
| contact | hands holding / working (roles, objects) keep their job during a blend; planted feet do not slide |
**Gate (automatic in every render): `MOTION ISSUE POP` (a joint moves > 55 px of the 1000 px card in one frame),
`SLIDE` (planted foot moves), `FROZEN` (no movement for 1.5 s).** Check new performances on the onion-skin sheet first:
`VW=1080 VH=1000 node render.mjs motionsheet 0` shows each change from 4 frames before it starts to 4 frames after it
settles, with the per-frame joint steps (a smooth move rises, peaks around 40-47 px and settles; spikes = pops).

## 7. From iart-ai/motion-skills (motion-design, javascript-animation, beat-sync, short-form packs; round 9)
Applied in the engine:
- **Overlapping action / follow-through:** parts never start and stop together. `perform()` gives the head a lead
  (~2 frames), the body the main curve, and the far hand a 3-frame trail that settles last (`blend.kHead`, `blend.kHand`).
- **Camera motion blur:** fast pushes and whips are blurred along their screen motion with a 180° shutter (`blurPass`,
  automatic from frame-to-frame camera motion; off below 0.4 % of the frame per frame). Without it, fast moves strobe.
- **Transitions with a reason** (`film.json` per take `"transition"`): `fade` at a place change, `zoomin` when the camera
  pushes INTO something that becomes the next place, `fadewhite` for a time jump, `smoothleft/right` to keep screen
  direction. Every transition gets a soft whoosh automatically (sound carries the cut).
Rules for the director (write them into the storyboard):
- Every beat is CAUSED by the previous one ("doing A causes B", not "A, then B").
- Carry something across every cut: the same object, a push into a detail that becomes the next scene, or the same
  screen direction. A punchline gets its own shot: the reveal, then the reaction face.
- Cut on action: place a cut about one-third into a movement and continue the same movement in the next shot.
- J/L cuts: the next shot's sound may start 4-12 frames before its picture; ambience may trail 12-24 frames after.
- Pace by form: comedy 1-3 s per shot, story 2-5 s, explainer 3-6 s; a long shot is fine, a dead one is not.
- QC (director pass): contact sheet at 2 fps; every shot readable from its thumbnail; framing varies (wide/medium/
  close); at least one push-in or pull-out; something alive in every shot; a still at each action beat matches its
  storyboard row (actor where the blocking says, doing what the row says, the cause visible).

## 8. Camera moves: read `refs/GRAMMAR_DECODED.md` (round 10)
Moves, not shots: one move every ~2 s, two classes (BURST x2.5 in 0.3 s about once per 11 s mostly in the hook; DRIFT x1.43 push /
x0.70 pull over ~1.4 s everything else), holds creep ~0.25 s. Use `camMoves(start, moves, t)` and `lintMoves()`; `CAMERA ISSUE`
means the move list breaks the measured limits. Correction: moves do NOT land on a word's centre (not provable); they finish by the
first stressed word of the line that explains them. Animatic mode: `FAST=1 node render.mjs <scene> <range>` (360x640, no AO/DOF/bloom/blur).

## 9. First story film measured against the reference (films/tudor, round 10) - what matched, what did not
Animatic (FAST, 24.5 s, voice 3.3 words/s) vs the three decoded references:
| measure | ours | reference | verdict |
|---|---|---|---|
| camera moves | 13 = one per 1.9 s | one per 1.9-2.6 s | match |
| median move length | 1.20 s | 0.8-1.7 s | match |
| velocity peak position | 0.33 | 0.36-0.45 | slightly early |
| bursts | 3 (peak >= 400 %/s) | ~1 per 11 s (2.2 per 24 s) | match |
| push / pull / pan share | 46 / 23 / 23 + tilt | 45 / 24 / 25 / 6 | match |
| hold between moves (< 10 %/s) | median 0.77 s | 0.23 s | ours stays still longer: add a creep drift |
| shot length | median 3.6 s, max 9.1 s | 2.6-4.2 s | one shot too long (Calcutta 9 s): cut or dissolve inside it |
| brightness / saturation (full-quality stills) | Calcutta 107-116 / 119-134, hold 111-112 / 119-127, wharf 123-135 / 110-115 | 111 / 123 | interiors + Calcutta match; the sunset wharf is +10-20 % bright, -8 % saturated |
Lessons: a winter scene is the hardest palette (white snow, grey light): use the SUNSET preset, a darker blue ground and a
saturated sky; remove beach foam on a quay (`noShore`); stage people in DEPTH so a portrait frame holds two groups; compute
size ratios with `lintMoves` before shooting (it printed every illogical zoom of this film before a frame was rendered).
