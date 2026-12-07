# The Lantern: shot list

A 30 s, 9:16 short in the shot-director format (AustinZ21/cinematic-skills).

- **Voice:** `audio/voice.wav`, made with piper at its natural tempo by `experimental/mromi_style/audio/make_voice.py`.
- **Word times:** from faster-whisper (`align_words.py`). The picture is cut to these times. The voice is never stretched.

## The story

> Mira walked all day to reach her grandfather's old camp. Her legs were done, so she sat down on the stump by the cold fire.
> The wind picked up. The trees began to whisper. On the crate beside her sat his old lantern. Nobody had lit it in forty
> years. She picked it up, and turned the little key. Light poured over the whole camp. Then, footsteps. Her brother stepped
> out of the dark. "Thought you might want some company." And for the first time in years, the old camp felt like home.

## Geography

Everything below comes from `place.ts`. The set, the collision gates and the seats all read that one table.

- **Seat:** Mira sits on stump A, at x -0.95 and z 8.75. The seat top is 0.284 m, found by a raycast.
- **Crate and lantern:** the crate is on her left, at x -1.6. The lantern rests on its near edge.
- **Fire:** the cold fire pit is in front, at x 0.55.
- **Second seat:** her brother sits on stump B, at x -2.55 and z 9.45.
- **Screen direction:**
  - Mira enters from screen right and walks right to left.
  - Her brother enters from screen left and walks left to right, toward her.
  - Once he arrives, her gaze goes to screen left.

## Shots

| # | In (s) | Beat / purpose | Size · angle · lens | Subject action | Move | Start → end frame | Holds | Sound / cut cue | Dur |
|---|---|---|---|---|---|---|---|---|---|
| s1 | 0.00 | Geography: the camp, cold fire, stump, crate | FS · az 0, el 8 · 50° | Mira walks in from the right (side view) | Slow push in | Empty camp, Mira entering → Mira near the stump | – | "Mira walked…"; cut on "Her" | 3.85 |
| s2 | 3.85 | She arrives and sits | FS · az 14, el 5 · 42° | Stops, turns front, sits (hips lower over 0.55 s, from 4.95 s) | Near-static creep | Standing at the stump → seated, feet on the ground | Seated after the sit | Sit lands on "sat" (5.22) | 3.90 |
| s3 | 7.75 | The wind | WS · el 2 · 50° | Tree sways (vertex wind) | Pedestal / tilt up, trunk → canopy | Trunk → swaying canopy | – | "The wind picked up" | 3.00 |
| s4 | 10.75 | Her eyes find the lantern | MS · az -18 · 40° | Seated, gaze on the lantern | Push in | Two-shot of her and the lantern → tighter | – | Push lands on "lantern" (12.52) | 2.70 |
| s5 | 13.45 | **Held beat**: forty years unlit | CU · az 8, el 10 · 36° | The lantern, still | Creep (2.1 s, under 10 % travel) | Lantern → lantern | Whole shot | "Nobody had lit it…" | 2.20 |
| s6 | 15.65 | The grab | MS · az -12 · 40° | Left hand reaches the handle (15.75–16.2 s), lifts it to her lap (to 16.8 s), turns the key (17.05–17.6 s) | Tiny creep | Hand away → lantern in her lap | After the lift | "picked" (15.88), "key" (17.48) | 2.80 |
| s7 | 18.45 | **Reveal**: the light | FS → WS · el 6 → 9 | Lantern lights (18.5 s); scene light goes from dusk to golden | Pull back | Mira with the lit lantern → the whole camp in gold | – | "Light" (18.52) | 2.35 |
| s8 | 20.80 | Footsteps | FS · az 16 · 46° | Brother walks in from the left; Mira turns to him | Slow push | Mira alone → brother arrives | – | "footsteps" (21.28) | 3.10 |
| s9 | 23.90 | His line | MS · az 24 · 38° | He talks, eyes on her | Slow push | MS → slightly tighter | – | "Thought you might…" | 2.00 |
| s10 | 25.90 | Home | FS → WS · el 6 → 16 | He sits on stump B (25.7–26.25 s); the two sit by the light | Crane up and back | Pair → camp from above | Final 2 s | "felt like home", end | 4.10 |

## Review against the shot-director list

These checks run automatically: `check_direction.ts` is the DIRECT gate, and the SCREENDIR and RHYTHM checks print warnings.

- **One main move per shot, every move sealed:** each take has a start key and an end key, and at most one key with a move.
- **Not every shot moves:** s5 is the held beat, the quiet moment before the reveal. s2 and s6 only creep, so the action carries them.
- **Geography first:** s1 shows the fire, the stump and the crate before anything happens.
- **Screen direction:** Mira moves right to left. Her brother comes from the left toward her. Gazes follow the source.
- **Scale reference:** a person beside the stumps and trees in s1, s7 and s10.
- **Blending:** the cast stands in a grass carpet with tufts at their feet, casts real shadows (proxy bodies), and takes the lantern's light once it is lit. A three-row forest wall closes the horizon.
- **Every shot changes something:** each shot moves the story on (walk, sit, wind, notice, beat, grab, reveal, arrival, line, ending).
- **Rhythm:**
  - The shots run 3.9, 3.0, 2.7, 2.2, 2.8 and 2.35 s, getting shorter into the reveal.
  - The final shot is held long, to close.

## Body logic

These are checked by the SEAT, CONTACT and LOGIC gates.

- **Seats:**
  - The seat heights are measured, not guessed: stump 0.284 m, where the old engine used a fixed 0.5 m.
  - During a sit and while seated, the hips sit on the seat ±3 cm and the feet stay on the floor ±3 cm.
- **The grab:**
  - The hand is within 4 cm of the handle on the grab frame (f486).
  - After that, the lantern is placed at the hand every frame, using the same `charPts` call, so it cannot drift.
- **Collisions:**
  - Nobody walks through the fire, the crate, a stump or a tree.
  - The collision boxes come from the same placement table the set renders from.
