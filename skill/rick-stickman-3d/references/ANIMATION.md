# Animation of the cut-out characters: mouth, wind-up and settle, follow-through

Covers REALISM_PLAN section 5 items 3 (visemes), 4 (anticipation, overshoot, settle) and 6 (hair, tie, coat tails).
Code: `kit/src/engine/chars/{visemes,spring,secondary}.ts`, the `rig.tsx` entry curve, `SK/tools/visemes.py`. Test: `kit/tools/visemetest.sh`.
Everything below is a pure function of the frame (no state), so chunked and parallel renders match a sequential one.

## 1. Visemes (talking mouth)

**Pipeline.** `new_video.sh` runs `visemes.py words.json words.gen.ts voice.wav` after the word times. It appends
`export const GEN_VIS: [number, number][] = [[frame, shape], ...]` to `words.gen.ts` (a run of one shape starts at `frame`, shape = index in `RMAEOFLI`).
`plan_build.mjs` sees `GEN_VIS` in `words.gen.ts` and makes the generated `timeline.ts` call `setVisemes(GEN_VIS)`.
A story without `GEN_VIS` keeps the old random flapping (and its look, bit for bit).
To add it to an existing story: `python3 SK/tools/visemes.py <v>/audio/words.json <v>/words.gen.ts <v>/audio/voice.wav` then `plan_build.mjs`.

**Who talks.** The voice is one narrator track, so every character whose act is `talk` shows the track. Other acts keep their expression mouth.
(Stories 19 to 21 use `talk`; 22 has no `talk` act, so its mouths never move.)

**Phonemes.** Per word: CMUdict (first pronunciation, stress removed), also trying `x's`, `x'`, hyphen parts, and two CMUdict words glued together
(watchmaker = watch + maker). Only if all fail, a letter-to-sound guess (digraph rules, silent final e) gives approximate phonemes. The mouth only needs the shape class.

| shape | code | phonemes | card |
|---|---|---|---|
| rest | R | silence | the expression's own mouth (smile, line, ...) |
| closed lips | M | P B M | pressed line |
| open | A | AA AH AW AY HH ER | open D, tongue, teeth |
| wide | E | EH AE EY S Z T D N K G NG | open D, half height |
| round | O | OW UW UH W AO OY SH CH JH ZH R | round hole |
| teeth on lip | F | F V | white teeth over the lower lip |
| tongue | L | L TH DH | open D, tongue tip between the teeth |
| ee | I | IY IH Y | wide, thin, teeth |

**Timing.** One shape per 30 fps frame. The shape of frame `f` is the phoneme heard at `f + 1` (lips lead the sound by one frame). M and F win a frame
when they cover a third of it (closures must not be lost). Every run lasts at least 2 frames (a closure takes the frame it needs from its neighbour, other short runs are absorbed).
Blending (`mouthAt`): the first frame of a new shape draws it at the half-way card size between the old and new shape, the second frame at full size.
The open amount never jumps by more than half a step per frame.

**Audio refinement.** Whisper word times run 2 to 4 frames early and spill into pauses; spreading phonemes evenly over them gives a mouth that only loosely follows the voice.
With `voice.wav` the generator (1) shifts each phrase by the lag (-6..+12 frames) that best matches word activity to the loudness envelope, (2) fits each word's phonemes to the
envelope by monotone dynamic programming (vowels loud 1.0, nasals and liquids 0.55, fricatives 0.3, stops 0.2), (3) turns silent runs of 2+ frames into rest.

**Numbers** (`tools/visemetest.sh`, story 22_noon_cannon voice.wav, 48 kHz, 914 frames): Pearson r of mouth-open amount vs per-frame RMS = **0.563** with the refinement,
0.248 without it (phonemes spread over the whisper word times). Scrambling the same mouth values in time gives r = -0.006. Stories 19 to 22 together: 342 words, 1 left CMUdict
(watchmaker, compound split), 0 used the letter-to-sound guess (its code path is tested with a made-up name).

**Licence.** CMUdict (Carnegie Mellon University, 1993 to 2015) is under a BSD-style licence: redistribution with the copyright notice and disclaimer is allowed, no endorsement.
We do not redistribute the dictionary: `pip install cmudict` is needed only when a voice is made, and only mouth-shape numbers go into the repo. The `cmudict` Python wrapper is GPL-3.0;
we import it as a build-time tool and do not copy its code. The dictionary text has its own `LICENSE` file in the package (`cmudict/data/LICENSE`).

## 2. Anticipation, overshoot, settle

House numbers in `chars/spring.ts`: wind-up 4 frames (`ANTICIP`), overshoot 0.12 (`OVERSHOOT`), settled 6 frames after the move starts (`SETTLE`).
`springFor(overshoot, settle)` gives damping and frequency (zeta = -ln os / sqrt(pi^2 + ln^2 os), omega = 4 / (zeta settle)); `springStep(t)` is the closed-form
step response (under, critically and over damped). For 0.12 / 6: zeta 0.56, peak 3.2 frames after the wind-up, within 2 % after 4.9 frames. Checked against RK4 integration of the ODE (error 1e-10).

What existed: `AN = 4` and `entry()` (wind-up `pre`, eased progress `e` with a hand-made 6 % bump) for run, crouch, kneel, carry and the sits. The gestures
(`point wave flex cheer wink eureka present`) used `backOut(lf / N)`: a 12 % overshoot already, but no wind-up and they moved on their first frame.
What changed: `entry().e` is now the spring (12 %, default settle 6, poses that pass their own `dur` keep it). The seven gestures use `entry(lf).e` and get a generic wind-up in
`computePose` (hips dip 1.4 cm, torso squashes 2 %, tilts back 0.03, both shoulders swing back 0.3 rad over the 4 frames before the gesture starts).
`cross`, `think`, `shrug` and the idles keep their own easing.
Group reactions: in `planPeople`, a person whose pose key lands on the same beat (+-1 frame) as the key of a person earlier in `acting.json` is delayed by `staggerFrames(rank)`
= 2, 4, 3, 2, ... frames (rank 0 reacts on the beat). The delay never passes the person's next key.

## 3. Secondary motion (hair, tie, coat tails)

`chars/secondary.ts`. The root is the card's world position `stage(g)`; `core/staging.ts` registers it (`setRootTrack`, cached per frame). For frame `f`:

    u(g)   = (pos(g+1) - pos(g-1)) / 2 / WALK_V          central difference, screen-x axis of the card, 1.0 = a walking pace
    x(f)   = u(f-24) S(24) + sum_{g=f-23..f} (u(g) - u(g-1)) S(f-g)          S = the spring's closed-form step response
    angle  = -gain * x * dir                                 (a jump of more than 0.1 unit per frame is a cut: velocity 0)

So frame `f` reads positions of frames f-25 .. f+1 and never any state. Spring (damping, period in frames, gain in rad per walking pace): hair 0.32 / 10 / 0.26, tie 0.34 / 12 / 0.32,
tail 0.40 / 15 / 0.30; angles are clamped to 0.7 rad. Standing people do not move; the parts trail a walker, overshoot when the walk starts, swing forward when it stops.

Layers (new, drawn by `rig.tsx` from `secondary.ts` textures; nothing in the painted body or head changes):
- **coat tails** (suit outfits): a flap in the jacket colour behind the body at each hem corner (one at the back in side view), rotating about its top.
- **tie** (suit, front and side): the knot stays painted into the body; the blade is a separate card rotating under it, and a patch card repaints the shirt V and the jacket under the old blade so the painted one is hidden.
  The patch copies the coordinates of `bodyTex` (suit branch): if the tie or the V is redrawn there, update `tiePos`, `tiePatchTex` in `secondary.ts`.
- **hair**: bob, wave and bun get a side lock hanging from each ear (one at the back in side view); other styles get a cowlick on the crown. Hatted short-haired characters get none (the hat covers the crown).

Not covered: vertical bounce, torso lean and head turns do not drive the parts (only root translation); the parts do not collide with the arms; hair ink uses plain strokes (the painted layers use the ribbon ink of `charparts`).

## 4. Test

`kit/tools/visemetest.sh`: phoneme fallback counts for stories 19 to 22, letter-to-sound path, 2-frame hold, blend steps, `mouthAt` frame purity, waveform correlation (> 0.4),
spring vs RK4, overshoot and settle numbers, stagger range, `secAngles` frame f alone equals frame f in a sequence (shuffled order), trailing and swing-forward behaviour.
