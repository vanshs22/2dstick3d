# Story engine: from narration to a directed sequence

The engine thinks visually before it thinks about the camera. Input: narration lines + facts. Output: `sequences.json` (physical events, progression, performances) which then drives `shots.json`.

## Step 1: for every important statement answer seven questions
1. What must the audience **understand**? 2. What **physical event** demonstrates it? 3. What happens **on screen**? 4. Who **participates**? 5. What is the **emotional response**?
6. What does the **camera reveal**? 7. What makes it **memorable** (one image someone could describe tomorrow)?
A statement without a physical event is not allowed to become a shot; it either gets one or is cut.

## Step 2: build each beat as a PROGRESSION (not an illustration)
`INTRODUCE an object/place -> INTERACT (someone does something with it) -> TURN (something unexpected happens) -> REACT (others respond with distinct performances) -> SIGNIFY (the audience sees what it means)`
Every sequence in `sequences.json` has these five stages; the linter requires each stage to name a visible action and who performs it. Stages can take 1 shot or several; stages may overlap with the next sentence.
Sequences also state: `hook` (for the opener), `anticipation` (what builds suspense before a reveal), `hold` (seconds the payoff stays on screen).

## Step 3: attention and eyelines
Each stage names its **point of attention** (an object or character). The engine then (a) turns the participants toward it, (b) aims every gaze at it (`spec.lookAt`), (c) frames it on a third,
(d) lets the camera travel to it. Characters look at the lens only when `address:true`.

## Step 4: performance direction (per character, per sequence)
`performances`: for each character a list of timed actions: `{t, action, target, expression, intensity}`. Groups use the crowd director: `reaction: 'laugh'|'gasp'|'cheer'|'doubt'` with `delay`
spread (0.1-0.4 s), different orientations, different intensities, one "instigator" who starts it and one "late" reactor.

## Step 5: choreograph the camera across the sequence (not per shot)
Camera is planned as a path of subject-to-subject moves: `establish -> push to the action -> track the mover -> insert on the object -> reaction close -> reveal wide`. Presets (see `web/choreo.js`):
`craneDive, pushTo, pullReveal, lateralTrack, orbitReveal, topDown, overShoulder, pov, whipPan, throughForeground`. Each preset is specified by a SUBJECT and a FRAMING (head fraction, screen thirds), not by coordinates, and a chain
starts each move where the previous one ended.

## Step 6: pacing
Shot length follows the action: a physical action gets its full duration plus a beat to register; a reveal gets an anticipation shot (suspense) and a hold; fast cuts only for impact; payoff >= 3 s of screen time.
Bursts are used where the story explodes (hook, the laugh, the reveal), drifts for explanation.

## Tudor as the test (not hard-coded into the engine)
| statement | physical event | stages |
|---|---|---|
| He shipped ice from Boston to India | a chunk of ice the size of a car is hoisted on a derrick over a sunlit harbour, trembling on its rope while the ship waits | introduce: block dangles; interact: crew guides it; turn: it swings and a man leaps clear; react: crowd; signify: this is huge |
| the merchants laughed | merchants on the pier crack up: one slaps Tudor's shoulder, one wipes a tear, one bends double; Tudor waits | introduce: merchants arrive; interact: they inspect the ice; turn: one licks it / mimes melting; react: laughter ripples; signify: nobody believes |
| it would melt, flood the hold and sink the ship | a shot of the ship under blazing sun, the ice sweating, drips becoming a stream, bilge rising, the ship listing; (imagined) | introduce: sun; interact: ice drips; turn: puddle spreads; react: sailors panic (imagined); signify: the fear |
| packed in sawdust | workers shovel sawdust, fill gaps, bury the blocks; Tudor tamps the last layer | clear physical routine, close inserts of hands and shovels |
| 180 tons | the camera rises through the hold: aisle after aisle of white blocks disappearing into the dark | scale by repetition |
| reached Calcutta; the crowd stared | the hatch groans open, light falls on the ice; a boy touches the cold; crowd leans in | anticipation |
| about 100 tons survived | the block is lifted out into the sun, gleaming, a drop falls, steam curls; crowd gasps | payoff held >= 3 s |
| why | sunlight on a model of the cargo: heat creeping in is stopped by a thick sawdust layer; drops fall slowly; the ice core stays | animated demonstration in the world, not arrows |
| the merchants stopped laughing | the merchants read the ledger: a hand slides the paper; faces fall one by one | stagger |
| best market | the last image: Tudor on the dock at dusk, a line of people holding out coins as blocks are carried off | memorable end |
