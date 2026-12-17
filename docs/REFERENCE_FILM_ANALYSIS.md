# Reference film analysis

The target, measured from the three reference shorts (slip coach train 54 s, Dad's rules car 84 s, time-slows scientist 40 s; 720x1280, 30 fps). Everything here is derived from the clips themselves:
- shot cuts, first/last frames and measured framing/camera motion: rea-video `breakdown.json` per clip
- narration: local faster-whisper transcript with word timestamps (`reference_analysis/transcripts/`)
- per-shot viewing notes: `reference_analysis/SHOT_BY_SHOT_REFS.md` (every shot's first and last frame viewed)
- per-shot look numbers and main colours: `scenes/ref_db.py` over the first frames
Generated data: `reference_analysis/reference_db.json` (65 shots, the reference-matching database, Part D) and `reference_analysis/camera_grammar_table.md` (the camera table, Part B). Regenerate with
`python3 skill/rick-stickman-blender/scenes/ref_db.py <refs_root> docs/reference_analysis/reference_db.json docs/reference_analysis/camera_grammar_table.md`.
Earlier, longer write-ups that this file consolidates: `REFERENCE_FILM_BIBLE.md`, `reference_analysis/VISUAL_STYLE_GUIDE.md`, `reference_analysis/STORYTELLING_GRAMMAR.md`.

## Measured summary per film

| film | shots | median shot s | mean sat | mean value | warm share | detail | sky share |
|---|---|---|---|---|---|---|---|
| train | 33 | 1.6 | 0.47 | 0.46 | 0.50 | 0.59 | 0.047 |
| car | 25 | 1.9 | 0.29 | 0.58 | 0.11 | 0.54 | 0.058 |
| sci | 7 | 5.9 | 0.39 | 0.63 | 0.38 | 0.67 | 0.108 |

The train film is the closest match to our crossing story (autumn exterior, rail hardware): its numbers are our default target. The car film is cooler (winter, storm and kitchen chapters lower its warm share to 0.11), so warmth targets come from its crossing and interior shots only.

## A. Visual identity

### 1. Character art direction
- Big round white head, about 40 % of body height, thick dark outline (2-3 % of head width), flat fill with a soft cheek blush; it stays white in every light (never shaded darker than the background behind it).
- Eyes: dots or rings with heavy single-stroke brows; mouth a single stroke or a small open shape; expression is the main acting channel (close-ups give the face a third of the 9:16 frame or more: train 001, 012, 016, 018, 027).
- Body: small coloured costume block (uniform, dress, jacket) on thin dark noodle limbs; hands are small mitts holding one prop.
- Silhouette identifies each person (caps, hats, ponytail, moustache) and never changes between shots.
- Characters are flat-shaded cards/sprites in a fully lit 3D world: they get scene shadows on the ground but almost no shading on themselves.

### 2. Environment art direction
- Complete designed sets in depth layers: foreground prop or frame edge, subject, set, warm hazy hills, sky with painted cumulus (train 005, 013, 031).
- Vegetation: dense rounded deciduous crowns in mixed autumn orange/red/gold/green with darker conifers; crowns read as layered clumps, never single spheres; lots of mid-size bushes and wild flowers (car 002 daisies and poppies).
- Ground: short lush grass with visible tonal variation, dirt and gravel paths, ballast on track beds, wheat fields as warm colour blocks.
- Density: the frame is full; empty flat green areas do not occur.

### 3. Hero-object art direction
- Mechanically honest, simplified models: the loco has rods, spoked wheels, nameplate, lamp; the coach has panelling, a number plate, door handles, brake wheel; the car has a full interior (seats, dash, roof light) and is filmed from inside (car 015, 017).
- Several materials per object: paint, brass, black metal, glass, rubber; slight bevels catch the light.

### 4. Lighting and material direction
- Warm late-afternoon key from one side, crisp but slightly soft shadows, cool sky fill, rim light on characters.
- Interiors: warm practical light (train 006-007, car kitchen).
- Materials are mostly rough painted surfaces with low specular; metal and glass are the only shiny things.

### 5. Cinematography (Part B below in detail)
- Push-ins dominate (40 of 65 shots), then pull-outs and tracking; almost nothing is static.
- Eye level for people, low/ground for trains, high/aerial for geography.

### 6. Post-processing and colour grading
- Rich, warm, saturated but not neon: train film mean saturation 0.47, value 0.46, warm share 0.50.
- Distance gets lighter and bluer (aerial perspective) while the sky keeps its blue; no beige fog.
- Mild bloom on lamps and the sun side, shallow DOF on close-ups, motion blur on speed shots, a light vignette at most.

## B. Camera grammar

Full table (every reference shot: start/end, duration, size, height, angle, lens feel, move, subject, measured composition, action, transition, which of our shots uses it): `reference_analysis/camera_grammar_table.md`.

Shot-size mix per film:

- train: WS 9, MCU 7, MS 7, CU 5, EWS 2, ECU 1, medium shot 1, medium close-up 1
- car: CU 8, MS 7, WS 6, EWS 2, MCU 2
- sci: WS 3, MS 3, ECU 1

Median duration by size (all films): CU 1.3 s, medium shot 1.4 s, MCU 1.6 s, medium close-up 1.7 s, WS 1.8 s, ECU 1.9 s, MS 2.2 s, EWS 3.3 s

Camera moves per film:

- train: push-in 19, tracking 5, static 3, pull-out 2, pan 1, handheld 1, whip pan 1, pan / track 1
- car: push-in 15, pull-out 5, pan / track 3, static 2
- sci: push-in 6, pull-out 1

How the references use each shot type:
- **Establishing / geography:** EWS or aerial, slow drift or pan, 1.4-3 s (train 005, 031; car 001, 007).
- **Wide environmental:** WS low for trains (weight and speed), WS eye level for people in a place.
- **Character two-shots:** MS eye level, slight push-in, both faces readable (train 009-011).
- **Medium dialogue:** MS/MCU push-in, the speaker framed off-centre toward the listener.
- **Close-up reactions:** CU push-in, 1-2 s, face a third of the frame (train 012, 016, 018).
- **ECU inserts:** the mechanism or the evidence object, 0.7-1 s, static or a small push (train 002 coupling, 025 brake wheel).
- **Low-angle hero:** the loco from the rail, lens near the ground (train 003, 013).
- **Overhead explanation:** straight down or high aerial when the geography explains the event (car ice 009-012).
- **Moving vehicle / train:** tracking alongside at the coach's speed (train 004, 015).
- **POV:** from a window or the cab toward the event (train 017, 024).
- **Insert / reveal:** a pull-out or pan that reveals what the narration names (train 008: wife CU to platform WS).
Rule we keep: never the same size twice in a row unless the second adds information (closer, other side, later time).

## C. Storytelling grammar

For each narration statement the references show one physical event that makes the sentence understandable with the sound off. The car film, line by line:

| ref shot | narration | what the audience must understand | physical event shown | who performs it | camera | what changes by the end |
|---|---|---|---|---|---|---|
| car/001 | A car stalled on a railway crossing, just as an express came | hook + rule 1 | car stalled, train coming, they run toward it | dad, daughter | EWS aerial pull-out | cut into next shot |
| car/002 | so you run toward it and off to the side. | explanation | look at camera, explain 'run toward it' | dad + daughter | MS eye level push-in | cut into next shot |
| car/003 | The papers called the driver lucky. | framing device | papers called him lucky | — | CU eye level push-in | cut into next shot |
| car/004 | His daughter called his rules embarrassing. | character beat | daughter rolls eyes 'embarrassing' | daughter, dad | MS eye level push-in | cut into next shot |
| car/005 | Four summers later, a rip current | new chapter, rule 2 | time card | crowd | WS elevated push-in | zoom into next shot |
| car/006 | dragged them both out to sea. He grabbed her arm and towed h | danger | rip drags them out | dad, daughter in water | MS eye level pull-out | cut into next shot |
| car/007 | The rip was a narrow river running out to sea. Sideways, you | mechanism | rip shown as river to sea | swimmers | EWS aerial push-in | cut into next shot |
| car/008 | Three winters later, | chapter 3 | time card | — | WS eye level push-in | cut into next shot |
| car/009 | the ice on a lake split under the father. | danger | ice splits | dad falls through | MS elevated push-in | cut into next shot |
| car/010 | His daughter ran for the hole, and he roared, get down flat! | wrong way shown | 'get down flat' | daughter runs; neighbour falls | WS elevated push-in | cut into next shot |
| car/011 | The father kicked until he lay flat on the water, then slid  | mechanism | lies flat, slides out | dad | MS eye level pan / track | cut into next shot |
| car/012 | time, his daughter lay flat and reached the neighbor with a  | payoff of rule | she reaches him flat | daughter, neighbour, branch | MS elevated push-in | cut into next shot |
| car/013 | Two years later, | chapter 4 | time card, rain | — | WS low/ground push-in | cut into next shot |
| car/014 | his car skidded off a bridge into a river, and | danger | crashes off bridge into river, splash | car | CU eye level push-in | cut into next shot |
| car/015 | and he hit his head. | stakes | hits head, dazed | dad | MCU low/ground push-in | cut into next shot |
| car/016 | On the bank, people screamed at his daughter | wrong advice | scream 'wait until it fills' | crowd | WS eye level push-in | cut into next shot |
| car/017 | to wait until it filled, so the doors would open. She didn't | decision | refuses, lowers window | daughter | MCU eye level pull-out | cut into next shot |
| car/018 | Water outside pins a door shut, but a window still slides do | mechanism | water pours in | car | WS eye level pan / track | cut into next shot |
| car/019 | She unbuckled him and | action | unbuckles | daughter's hand | CU eye level static | cut into next shot |
| car/020 | dragged him out through the window. | payoff | rescue | daughter drags dad out window | MS eye level push-in | cut into next shot |
| car/021 | The papers called her lucky. | echo of opening | papers called her lucky | — | CU eye level pan / track | jump into next shot |
| car/022 | It was never luck. It was his | theme | the list | 'Dad's rules' list with pictog | CU eye level push-in | cut into next shot |
| car/023 | rules, and she | thesis | 'never luck' | hand ticks | CU eye level pull-out | wipe into next shot |
| car/024 | she learned everyone. | thesis | 'his rules' | hand ticks rule | CU eye level pull-out | cut into next shot |
| car/025 |  | ending | 'she learned every one' | hand adds final tick | CU eye level static | end into next shot |

Patterns (all three films):
- Hook in the first sentence: a shocking act stated as fact, shown as that act (never a title card).
- One idea per shot; a repeated idea is shown closer, from the other side or later.
- Evidence objects (number, rule, name) appear as props in the same second they are named.
- Characters act: grab, run, point at the thing named, react; nobody stands still while the narration explains.
- The film closes on the recurring prop or the opening image.

## D. Reference matching database

`reference_analysis/reference_db.json`, one record per reference shot:
`id, clip, start, end, duration, size, height, angle, lens, move, subject, location, action, narration, purpose, subject_area, subject_centre, transition, frame, look{sat,val,warm,detail,sky}, colours[4 x {hex, share}], horizon, used_by[our shots]`.
`scenes/ref_side.py` reads the same pairs (its PAIRS table, plus `ref` in our shot spec) to build the REF | OURS sheets and its numeric check; `scenes/ref_db.py` fills `used_by` from both, so one database drives matching.

Known limits: height, angle and lens are parsed from the viewing notes (keywords), not measured; the horizon row is a brightness-edge estimate and is null where no clear edge exists; rea-video kept car shot 001 (19.9 s) as one shot although it holds internal cuts.

