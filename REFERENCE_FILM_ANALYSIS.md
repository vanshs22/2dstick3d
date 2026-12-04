# Reference film analysis (the permanent creative benchmark)

## How this was studied (read this first)
- **Distinct videos: 13, not 16.** Frame-signature matching found three duplicate pairs: Ref-3 = yt_InstinctCrash, Ref-5 = yt_StormOil,
  Ref-6 = yt_GraveBell. The 13 distinct references are Ref-1 (jar/dragons), Ref-2 (railway gaps), Ref-3 (crash tree), Ref-4 (Japan
  "career development room"), Ref-5 (storm oil), Ref-6 (grave bell), CartArmy, GamblingWindow, PinkPrison, PirateCannon,
  RollerCoaster, SecondDraw, TrainSand.
- **How each was inspected:** I viewed each distinct video as dense contact sheets (1 frame/s for Ref-1, Ref-2, Ref-5/StormOil, and the
  0.5 frame/s sheets of the other ten) plus 10 fps strips of individual camera moves, and measured all of them with code
  (`tools/decode_moves.py` camera moves, `tools/ref_study.py` independent motion and detail, `tools/analyze_ref.py` shots, colour, depth
  of field). **I see sampled frames, not real-time playback and not sound.** What happens between sampled frames, and anything in the
  audio, comes from the measurements and the transcripts, not from watching. Sheets are in `refs/study/`.
- Where a claim below comes from a number it says so; where it comes from looking at frames it says "seen".

## 1. Shared visual characteristics (seen in all 13)
1. **A 2D character in a 3D world.** Characters are flat white bean-head cards (head about half the figure's height, thin stick
   limbs, a clothed torso, huge expressive eyes and brows). Everything around them is a fully lit 3D world with real depth, soft
   shadows, volumetric light shafts, bloom, depth of field and motion blur. The contrast is the style. Nobody tries to hide it.
2. **Painterly-realistic worlds, not flat toys.** Stone with mortar and wear, wood grain, grass blades, water with depth, brass with
   specular highlights, cloth. Each set has one dominant colour and one accent (blue night + amber windows; pink prison + steel blue;
   orange canyon + blue sky; red cabin + green lawn).
3. **Many different places per film.** Seen: Ref-1 about 15 distinct sets in 64 s (workshop with jar, throne room, balcony above an
   army, banquet hall, city gate, sunset hillside, farm field, prison bars at night, castle wall at night, ruined palace, macro
   inside the jar's mechanism, earthquake desert). Ref-2: canyon rails, board room, station hall, train interior, rail-gap macro,
   bridge, explosion. Ref-5: deck, storm sea, galley, porthole, oil macro. Every location change is a new set with its own
   architecture, light and palette, not the old set seen from elsewhere.
4. **Every line has a literal visual event**, usually an insert: the dragon's mouth with the rod going in (Ref-1 0.9 s), the wine cup
   with the ripple and the frog (21 s), the top-down pendulum in the jar (49-55 s), a glowing rail gap in macro (Ref-2 39-44 s), oil
   spreading in a bowl (Ref-5 50-52 s), the powder sack (PirateCannon 30 s), the stopwatch (PinkPrison 20 s).
5. **Burned-in word captions** (bold white, dark outline, lower third) in every video, plus diegetic text in the world (shop signs,
   newspaper, banners) and occasional info graphics (TrainSand: an elevation profile, a "1 TON" tag).
6. **Atmosphere in every shot:** dust, steam, smoke, sparks, rain, snow, light rays, lens flare, embers, sea spray.

## 2. Cinematography principles
Measured on 92 camera moves in Ref-1, Ref-2, Ref-4 (`refs/GRAMMAR_DECODED.md`): one move every 1.9-2.6 s; the camera moves 72-90 % of
the time; two classes of move (BURST x2.5 in 0.3 s about once per 11 s, DRIFT x1.43 push / x0.70 pull over about 1.4 s); roll median 1.9 deg.
Seen on top of the numbers:
- **The camera is physically in the world.** Moves are real dollies, swoops and orbits with strong parallax: Ref-2 at 23-24 s swoops
  around the station platform, the rails sliding past in the foreground while the officer in the background turns (10 fps strip,
  `refs/study/motion_compare.jpg`). Ref-1 at 0.9 s dives past the rod into the dragon's mouth. Ref-5 follows the oil down the hull.
- **Camera height changes constantly.** Seen: rail-level lows, a drone-high wide over an army (Ref-1 15 s, CartArmy 44-48 s), top-down
  into the jar (Ref-1 49-53 s), a top-down over farmland (PinkPrison 40 s), a dashboard POV (Ref-3 44-58 s), looking down a cannon
  barrel (PirateCannon 26 s), through prison bars (Ref-1 38-40 s), through a porthole (Ref-5 43 s).
- **Shot scale ladder:** wide establish -> medium on the speaker -> extreme close-up insert of the key object -> reaction close-up
  of a face -> wide payoff. Close-ups of faces fill the frame (heads of 60-80 % of the height) for reactions.
- **Foreground objects pass between camera and subject** (rails, rope, banner, barrels, a cannon barrel) so depth is felt, not told.
- **Motion blur is heavy on fast moves** and used as a transition (whip-swoops hide the cut).
- **Subject-to-subject travel is one camera move**, not a cut: pull-back-and-arc from the boss to the worker (Ref-2 15-17 s).
- Zoom is not the move. In the 10 fps strips the background changes parallax (near things sweep, far things barely move): a camera
  travelling in space, not a lens change.

## 3. Animation principles
Seen in the strips:
- **Characters act with the whole body:** the officer in Ref-2 bends over the rails then straightens to face the camera; the chef pours
  oil, jerks the pot, grabs the pirate's collar; characters fall, flee, leap, run toward the camera, get lifted, thrown.
- **Many characters at once and they all react:** the laughing court (Ref-1 6-8 s), the army of hundreds with individually moving
  faces, the crowd on the dock. Reactions are staggered, not simultaneous.
- **Face is the main acting tool:** brow angles, mouth shapes (grin with teeth, "o", flat), sweat drops, steam, purple rage, tears.
  Expression changes on the line, with a head move.
- **Objects move with the action:** oil pours and spreads, balls drop, doors slam, wheels spin with sparks, trains pass, the wave curls.
- **Scale by quantity:** thousands of instanced soldiers / cars / rods give the sense of a world.

## 4. Environment and asset quality standards
- Each set is dressed with 30+ distinct props appropriate to the place and 3 depth layers (foreground framing object, midground
  action, background landmarks); lighting is motivated (windows, lamps, sun, fire) with visible rays.
- Measured: edge density 0.086-0.157 (median 0.11) per frame, i.e. detailed, not simple, surfaces. **Our Tudor measured 0.092,
  inside the range, so detail density is not our gap. Variety, depth layering and activity are.**
- Heroes are built larger than life (the jar with eight dragons; the locomotive; the army cart with the rod array) and shown in macro.

## 5. Editing and pacing principles
- Shot length median 2.6 s (p10 0.5 s, p90 6.7 s); about 1 hard cut per video; dissolves of 3-6 frames at location changes; whip-blur
  swoops as masked transitions.
- A new visual idea every 2-3 sentences, but a camera move every 2 s inside the idea, so picture changes at about the rate of the speech.
- Time of day and palette change with the story beat (sunset -> night -> dawn in Ref-1).
- The end is a visible payoff (explosion, collapse, the trap closing), then a short button.

## 6. Visual storytelling techniques
- A claim is a picture: "ball in a dragon's mouth" is the dragon's mouth in macro. A large number is a crowd shot. A mechanism is a
  cutaway or top-down view of the mechanism working (the pendulum, the rail gap closing, the rod array igniting).
- Reaction shots follow reveals; the laugh is shown with a crowd, the doubt with a face close-up, the proof with the object.
- A physical demonstration replaces explanation wherever possible (oil calming the wave, sand under the wheels with sparks).
- The narration can be muted and the story is still readable (seen: the film is a sequence of causal pictures).

## 7. What our current system is missing (summary; the evidence is in SYSTEM_AUDIT.md)
Real locations per beat; insert/macro shots; cutaway diagrams; camera height variety; true dolly/orbit/crane with foreground parallax;
characters that walk, run, fall and handle objects; many characters acting in staggered reactions; background activity (water, boats, flags,
smoke, crowds); captions; diegetic text/graphics; per-beat palette; sound design tied to on-screen events.
