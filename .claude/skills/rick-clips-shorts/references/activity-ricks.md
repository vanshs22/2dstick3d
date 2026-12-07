# How much HAPPENS: shot density, acting, effects (the Ricks Clips activity study)

## 0. Read first: Ricks Clips changes the SHOT rarely; the life is INSIDE the shot
A first attempt that cut to a new picture for every phrase felt "too many cuts, too many scenes". Measured properly
with `scripts/cuts.py` on 20 Ricks Clips Shorts, the shot changes only about every 4 s. The tool splits **hard cuts**
(a one-frame jump), **transitions** (fast moves or flights, a run of fast-motion frames) and **place changes** (the
world in the picture changes), and measures how long each framing is **held**:

| Per Short | Ricks Clips (median of 20) | Range | A too-busy first draft | **Target** |
|---|---|---|---|---|
| Hard cuts / s | **0.00** | 0-0.21 | 0.13 | **~0 (<= 1 per Short)** |
| Big transitions (moves/cuts) / s | **0.25** (one every 4 s) | 0.14-0.46 | 0.58 | **0.2-0.3** |
| Place changes / s | **0.20** (one every 5 s) | 0.07-0.36 | 0.56 | **<= 0.2** |
| Transitions in the first 6 s | **2** | 0-6 | 5 | **<= 2-3** |
| Median hold of one framing | **2.2 s** | 1.2-5.6 | 0.96 | **>= 2 s** |
| Mean hold | **3.5 s** | 2.0-6.4 | 1.5 | **~3-4 s** |
| Fast-motion frames | **11%** | 5-15% | 15% | **~10-12%** |

**What Ricks actually does (frame-by-frame eye study of several openings):**
1. **Long, smooth glides, not snaps.** A worker sawing is held for ~2.4 s, a short move gives one side framing, then ONE
   continuous glide of ~8 s passes a canyon wall, dives down a gorge, turns up into the sky and flies over a desert into
   a city. Many places pass, as one slow, steady camera move, never as jumps.
2. **Long holds that stay alive.** After a quick burst of 3 close-ups on one object (0-2.6 s), the camera holds ~6 s on
   a character at a table. It stays alive through acting (talking, face changes, sipping), a sparkle in the set and a
   slow drift. The "busy" feeling comes from INSIDE the frame.
3. **Fast moves are short and rare.** A fast move takes 0.1-0.4 s, about one every 4 s. Between them the camera only
   drifts or glides slowly.
4. **Openings:** either one hero framing held 2-3 s with the action plus one move, or a quick burst of 2-4 close-ups of
   one object, then a long hold. Never a new place every second.
5. **Places change THROUGH an object ("portals"):** the camera pushes through a house window into the living room,
   through a spyglass lens into the town; a door peephole gives a round POV of the street. A new place is almost never
   a cut or a whip: it is a fly-through of something in the old place. Inside a place he holds 3-6 s per framing while
   a second character walks or leans into frame, faces change, an animal turns its head, and the camera slowly pushes
   from wide to close. The doer acts in frame 0 and does the crazy verb within ~1.2 s.
   - Build connected places as ONE world (a street outside a cellar window sits at the window's sill), so the camera can
     fly out of the real window and back. For a world with no physical link, push into a glowing object and let a
     full-frame glow flash cover the switch (±0.2 s).

**How to plan a Short (this overrides sections 1-3 wherever they disagree):**
- Plan SHOTS of 2-5 s (10-14 per 47 s), not a shot per phrase. Within a shot, the words are shown by **acting, props and
  effects** changing on the word (a face turns purple, a sign drops, a puff, a label pops), and by a slow push or drift.
  The example Short in `examples/school-bus/` does exactly this: the bus colors flip on "painted / any / color / all".
- At most ~10-12 big transitions per 47 s. Prefer one long glide that passes several places over several snaps.
- **Max 2-3 transitions in the first 6 s.** The hook shot holds on the doer for at least 2 s.
- Keep the in-frame activity targets (busy >= 7.5, action >= 10.5): that is where the energy comes from.
- QA: `python scripts/cuts.py out.json draft.mp4`. Targets: transitions/s 0.2-0.3, place changes/s <= 0.2, median
  hold >= 2 s, first 6 s <= 3 transitions, hard cuts ~0.

**More patterns from the eye study:**
- **Time passing without a cut:** a field shot holds ~9 s while the LIGHT changes day -> night -> day ("a whole week went
  by"). Do the same: blend two moods inside the held shot (`blendLook` in `src/rc/lookdev/presets.ts`, or two
  `cleanMood` presets) and switch practicals on, instead of a dissolve or a new place.
- **A counter changing in-shot** (a sign going "099 -> 100") carries a number with zero transitions.
- **The place change is a camera rise, not a cut:** from a terrace the camera cranes up over a bridge to a top-down of
  two crowds (~3 s, one move). Openings of 5-6 s on one hero framing with only acting + drift are normal.
- **A circle/iris POV** (a spyglass) is used as a place change: the next scene appears inside a circle that grows.
- Inserts are held, not flashed: a top-down macro of paint being mixed holds ~2 s; a face-in-lens with a prop ~1.5 s.
- **`cuts.py` counts in-frame effect bursts too** (big puffs/stars, shakes), so "0.2-0.3 transitions/s" is a budget for
  camera moves AND big bursts together. Plan ~10 camera transitions per 45 s and keep bursts small.
- **A list of drop-ins is one held shot:** "houses, a hospital, a golf course, even dances" can play as one high held
  framing while each item falls from the sky on its word (puff + small star + squash). Four pictures, zero transitions.
- **A grid-to-grid match dissolve** (top-down desks -> top-down field rows) carries a metaphor in one transition.

---
## (older study, kept for its in-frame findings; its shot-rate numbers are superseded by section 0)

Measured on the **20 latest Ricks Clips Shorts** vs a first clean-look test Short with `scripts/activity.py`, plus a
2 fps side-by-side eye study. The test Short looked right but felt **boring: too little happens**.

## 1. The numbers

| Metric | Ricks Clips (median, range) | First test Short | Target |
|---|---|---|---|
| New looks / min (picture changes a lot, 4 fps histogram) | 55-74 | 33 | (superseded: ignore) |
| Median hold of one look | 0.5-1.0 s | 1.75 s | (superseded: ignore) |
| Setup / location changes per min (activity.py) | 22 (15-27) | 15 | (superseded: see section 0) |
| **On-screen detail** ("busy": edge density) | **8.9 (7-14)** | **5.0** | **>= 7.5** |
| **In-frame action** (flow minus camera motion) | **11.0 (8-15.5)** | **8.8** | **>= 10.5** |

"New looks" counts every big picture change, including faces changing and effects popping: that is the life INSIDE the
shot, not a cut rate. They show about **2x as much detail**, and things move about **25% more** inside the frame.

## 2. What makes the difference (eye study)
1. **Every phrase gets a literal picture, inside the held shot:** what the words say is visible while they are said
   (an aerial when the voice says "racing", the camera dives on "so deep you can't see the bottom", the boss walks in
   and a macro of the gap on "his boss sees a gap"). A row of objects standing still for 6 s is the opposite.
2. **Bold, varied camera:** worm's-eye (lens at ankle height), top-down, through objects, POV, characters leaning into
   the lens (a face filling half the frame), dives, fly-throughs between places, wide lenses. Gentle eye-level pushes
   alone feel slow.
3. **Characters always act:** walking, sawing, pointing, leaning into camera, reacting.
   - **Emotion shows on the body:** an angry face turns purple or red with steam puffs; shock gives wide eyes and a jump.
   - **Extras:** 3-6 characters in many shots (workers, crowds, onlookers). A lone character is rare.
4. **An effects layer over the 3D:** steam and anger puffs, sparks, smoke, speed lines and streaks, glints, sweat drops,
   impact stars, dust.
5. **Living sets:** vehicles moving (a train with smoke and a moving headlight), banners, birds, flags, crowds, >= 12
   props per framing, structure and detail everywhere ("busy" >= 7.5).
6. **In-world text as gags:** banners, signs and labels that say the story's point.

## 3. How to fill a held shot
- **Literal-first:** for each phrase ask "what would a 6-year-old draw for these words?" and show that inside the shot:
  the object, the action, the crowd, the number on a sign.
- **Angle rotation across shots:** never two similar framings in a row. Cycle wide -> macro prop -> low hero -> close
  face in lens -> top-down -> over-the-shoulder -> POV.
- **Acting per shot:** every character in shot does a verb (walk, point, carry, pour, laugh, flinch). Use FlatChar
  `walk`, arm poses, `bob`/`squash`/`lean`, face changes, and color the head (`look.head`) for strong emotion (angry
  purple, embarrassed red) with steam puffs.
- **Effects to build and reuse:** cartoon puff clouds, anger steam, sparks, speed streaks, impact star, sweat drop,
  glint, smoke trail, dust burst. Fire them on the words (`wordTime()` in `src/rc/core/plan.ts`).
- **Extras:** fill shots with 2-5 background FlatChars (onlookers, workers, crowds) doing small loops.
- **Life in every set:** something always moves (smoke, flags, birds, vehicles, water, lamps flicker <= 2 Hz).

## 4. QA
`python scripts/activity.py out.json draft.mp4`: busy >= 7.5, action >= 10.5 (ignore its "new looks/min"). Then
`scripts/cuts.py` for the shot rate (section 0). Also check a 2 fps contact sheet: no run of 3+ frames (1.5 s) that look
the same.
