# Four references, frame by frame: Roller Coasters, Instinct That Makes You Crash, Why Perfect Railroads Don't Work, Grave Bell

Method: every video decoded at 4 fps in 6-second windows (8x3 strips, ~12 windows read) plus a script over all frames
(histogram + pixel-diff cut detection, phase-correlation pan, ECC zoom). Detector over-splits fast moves and dissolves, so
counts are upper bounds. Videos are 720x1280; Rick's Clips style: flat 2D stickman cards in a stylised-photoreal 3D world.

## 1. Measured shot structure

| video | length | setups >= 0.5 s | median / max hold | cuts per 10 s | time moving | push / pull / pan-tilt (share of time) |
|---|---|---|---|---|---|---|
| Roller Coasters | 63 s | 17 | 3.2 s / 8.3 s | 2.7 | 98 % | 73 / 25 / 18 % |
| Crash | 59 s | 28 | 1.6 s / 4.7 s | 4.7 | 89 % | 50 / 39 / 30 % |
| Railroads | 65 s | 25 | 2.4 s / 6.2 s | 3.8 | 97 % | 73 / 18 / 50 % |
| Grave Bell | 60 s | 11 | 3.5 s / 18.4 s | 1.8 | 99 % | 67 / 32 / 43 % |

Rules drawn from the numbers:
- A setup lasts 2-4 s; one slow reveal may run 8-18 s only if the camera keeps travelling (Grave Bell: porch to window to room to face in one move).
- The camera is almost never still, BUT every move has a job: push-in on a face = emphasis, pull-out = reveal of place, tilt/crane = geography, travel along the track = follow. About 10 % of time is a pure hold, used for a reaction or a joke.
- Average zoom per setup 26-46 %; pans stay small (4-7 % of width per second). The move is mostly dolly in or out, not sideways whip.
- Cuts land on a word; a dissolve (ghosted blend, 4-8 frames) is used at every location or time jump, a hard cut inside a place.
- Subtitles: 1-2 words, bottom centre, bold white with black outline, change on every word (4 frames = 0.13 s granularity).

## 2. Story to picture (what is on screen for each narrator phrase)

Every phrase shows the thing it names, in the order it is named, at the moment the word is spoken:
- Grave Bell: "porch" = house exterior; "she's sitting in the dark" = window then interior; "shovel by the door" = pan to the shovel; "that ring" = face close-up; "He owed money" = coffin overflowing with IOU papers; "half the town" = crowd in a queue on a path; "he faked his death" = the certificate of death in the character's hands (readable text: S. HOLT Oct. 21 1894, A. Hale M.D. Coroner) with a banknote slipped in; "second bell rang" = cross-section of the coffin under the vegetable bed.
- Railroads: "without a sound" = man with teacup, still; "clickety clack" = passenger window, hat, sweat drop, tea cup rattling; "newspapers calling it the clickety clack line" = man holds a readable newspaper (The Red Mesa Herald, THE CLICKETY CLACK LINE!) and walks away; "your gaps know wrong" = two men over a rail gap with a yellow glowing gauge; "perfect railroad" = the track vanishing to the horizon with a parasol and chair far away, then rails glowing pink-purple-orange as the steel expands ("groaning in the afternoon sun").
- Crash: "the road runs dead straight for miles" = locked-off road to the vanishing point with ONE tree beside it; the number on the sign DAYS SINCE LAST CRASH 7 is readable.
- Coasters: "a car can creep around a hairpin turn at five" = car at distance, then it grows into the lens; "take it at 60 and flips" = a different car, behind view, dust, fly through the air, debris.

## 3. Backgrounds: how they get the 3D realism

1. Real 3D assets at real scale, never a flat card behind the actor: canyon strata, gravel with ties, locomotive with brass, glass station hall with steel arches, truss bridge, wooden coaster, hills, road with a yellow line and gravel shoulder, farmland stripes receding to the horizon, volumetric grass blades, a tree with 1000 leaf cards.
2. A layered depth stack in every shot: a foreground (grass blades, window frame, rope, counter edge, tree branch) out of focus, a mid ground (actor and props) sharp, a far ground (hills, stripes, train hall) hazy and blue. Measured background-blur ratio 0.17-0.52.
3. Light is directional with shadow: low sun long shadows (Railroads rails cast black bars), cool shadow side and warm lit side, god rays through the window (Grave Bell), a night scene uses a cold blue base with warm practical lights (lamp, stove, window glow). Warm/cool shares 0.4-0.6, vignette 0.04-0.50.
4. Colour: one dominant complementary pair per scene (orange canyon vs blue sky, green field vs purple house, red hall vs blue floor), saturation 0.33-0.55, brightness 0.38-0.49, contrast p5-p95 0.64-0.69.
5. Life in the background: a second character, a crowd with individual faces, smoke, birds/debris particles, tiny details (portraits, tea set, rug, pot stove, wallpaper pattern).
6. Readable text lives in the world (calendar, newspaper, sign, banner, certificate, IOU slips). The narrator never has to explain a number: the viewer reads it.
7. Real-world logic of space: a road leads somewhere, rails converge to one vanishing point, the sun is on one side, the car drives along the road not across the field.

## 4. Characters

- Flat cut-out 2D card (round head, thick black ink, noodle limbs), one hat or hair accessory as identity, one costume colour block. Expression is the whole acting: big eyes with pupils that shift, eyebrow angle (flat = bored, angled = rage, one raised = scheming), mouth shapes per phoneme, sweat drops, blush, red glowing rage eyes, steam puffs.
- The character is scaled by the camera, not by animation: a push-in turns the same card from full body to face fill. The card is lit by the scene (cool shade side, warm rim).
- Contact with the world is physical but simple: hands hold a newspaper, axe, shovel, teacup; the prop is always drawn at the hand. Gaze meets the object it talks about.
- Movement vocabulary: lean/pop-in, head turn lead, shrug, point, slump, jump, wobble of the card. Walking = a bounce with arm swing. Nothing stands dead still: breathing bob + blink.

## 5. Camera and angle vocabulary seen (and why)

| move | used for | seen in |
|---|---|---|
| slow push to face | emphasis, thought, realisation | all, every 3-6 s |
| fast whip push + radial blur | impact, shock | Crash |
| pull-out to wide | reveal of consequence/place | all |
| rail-level low POV travelling forward | speed, scale, awe; also "this is the problem" | Railroads |
| macro on the mechanism (rail gap with gauge, coin, paper) | the explanation | Railroads |
| tilt/crane up a structure | height, geography, hook | Coasters |
| top-down plan view | map-like layout of a site | Coasters |
| POV (windshield, steering wheel, window frame) | place the viewer inside | Crash, Railroads |
| locked-off wide with vanishing point | calm before the event | Crash |
| cross-section cutaway (ground cut open) | secret/mechanism | Grave Bell |
| over/through a foreground frame (window, doorway) | voyeur, the tale starts | Grave Bell |
| dissolve with ghost of the next shot | jump in place or time | all |
| slow constant push on a still scene | dread | Grave Bell |

Angle rules: eye level for calm talk, low angle for power or danger (tree, car front), high or top-down for geography, ground-level for ruin and debris; dutch only for impact. Never a move without an object to travel to.

## 6. What this changes in our system (integrated)

1. Shot list per story = 10-12 setups for 45 s, 2-4 s each, one accent hold, one slow reveal. Lint FAIL when a single setup is > 6 s without a move, or when more than 15 % of the film is hold.
2. New motive/move vocabulary: `macro` (insert on a mechanism), `pov-low` (rail/ground level, wide lens), `plan` (top-down), `crosssection`, `window-frame` (foreground frame), `dissolve` transition at place/time jumps.
3. Readable in-world text per shot (sign, newspaper, ticket, meter dial): one per story at least; the number in the script must appear on a prop.
4. Depth stack per shot: fg out of focus + mid sharp + far haze; at least a foreground element in a third of the shots (already a lint).
5. Colour/light per beat: dominant complementary pair, warm key + cool shade, tod change = dissolve.
6. Characters: eyes/brows/mouth carry the acting; add FX (sweat drop, steam, flush) as optional props on beats with strong emotion; hat = identity.
7. Review rule: contact moments (coin, pen, tear, kick, crank) are reviewed at every frame at 30 fps, the rest at 10 fps.

Honest limits (kit): our characters are flat cards with 2-bone arms and fist/open/point hands, no run cycle; the references' backgrounds use photoreal-stylised 3D assets (grass blades, tree with leaf cards, volumetric dust) that our scenery pack approximates with low-poly shapes. Close this gap by better scenery assets, not by camera tricks.

## 7. Per-frame pass over every frame (7,418 frames, 30 fps; `tools/ref_perframe.py`)
Every frame of the four videos: luminance, saturation, warm share, centre vs edge sharpness, frame difference, phase-correlation pan, optical-flow zoom.
| | median zoom rate | push / pull / still frames | pan p50 | luminance | edge/centre sharpness |
|---|---|---|---|---|---|
| Coasters | 13 %/s | 60 / 23 / 13 % | 2.8 %w/s | 104 | 0.56 |
| Crash | 7 | 53 / 28 / 12 | 2.3 | 111 | 0.71 |
| Railroads | 15 | 64 / 23 / 9 | 4.1 | 117 | 0.67 |
| Grave Bell | 10 | 52 / 32 / 11 | 3.4 | 107 | 0.55 |
Learned: a push is SLOW and steady (7-15 % image scale per second, about 20-45 % over a 3 s setup), starts slightly fast and decelerates (start 1.3x, middle 0.8x, end about 1.1x of mean speed), and 9-13 % of frames are fully still. Edges are always softer than the centre (0.55-0.71 of the centre sharpness) = depth of field in every shot. Our old push (3 %/s) was too weak to read as a camera move; motive keys now push at 8 %/s (cap 1.35).
Limit: this is numeric over every frame; the frames were viewed at 4 fps (every 8th frame) in strips and at 30 fps nowhere, because 7,400 full-size images do not fit a review.

## 8. Review of our first-meters render vs the references (round 2, every 5th-10th frame viewed, all 1489 frames machine-checked for blank frames)
Round 1 defects found by eye: (a) "gets a ticket" = 2.8 s on a car fender, no cop, no ticket (camera key targeted `prop:pad`, a prop that moves); (b) kick invisible in an MCU. Fixes: lint FAIL for a camera key on a prop that a motion moves; lint FAIL for `kick` without an MS-or-wider key. Round 2: cop visible writing and carrying the ticket, kick visible. Still open: the ticket tuck on the car window is hidden behind the cop's body; the reveal line ("paying by the hour...") shows an empty street (references cut to a macro/diagram of the mechanism); camera pushes are still gentle next to the references (they never hold still for more than 1 s).

## 9. Round 4 (establishing wide on every beat + shot-size budget) vs round 3
Head ratio: no-head 18 % -> 28 % (refs 45-56 %), head > 0.3 W 18 % -> 13 % (refs 2-4 %). Viewed: every beat now opens on the street/shop front with a small figure (place first), the hero close-ups are rarer. Still wrong: a street-side wide at "then a driver" is filled by a foreground tree (needs an FGBLOCK check on non-character foreground, or a different az); hero medium shots still fill about a third of the frame width (kit MS is tighter than the references' medium); one flat purple frame at the hook-to-setup transition; the ticket tuck and the reveal macro are still missing. Next round: lower no-head share by turning more keys into prop/place/POV inserts, widen MS with fov 70+, check foreground tree blocks, add the time-lapse reveal.
