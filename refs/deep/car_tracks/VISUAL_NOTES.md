# car_tracks: visual notes

Source: 720x1280, 84.0 s, 30 fps, about 29 boundaries in gauge/transitions.csv (24 of them hard cuts, 4 dissolves). Watermark "@Celyxi" sits top-left (~0.10 W, y~0.15 H) and moves to top-right in a few shots. Read from 6 contact sheets and from stills shot02, 07, 10, 15, 18, 22.

Measured (shots/car_tracks.json): 26 shots, median 2.13 s, longest 10.33 s, 3.1 cuts per 10 s. Camera is moving in 98% of the time. 55% of shots push in, 35% pull out. Common moves are "push+panR+tiltD" (10 shots) and "push+panR" (5). Mean luma 130, saturation 79.

Caveat on the measured `roll_deg` values (41.8, -24, -21...): they are estimator noise on parallax and dolly shots, not real rolls. I saw no dutch angles on the sheets.

Caveat on transitions: the tool logs few cuts in 0 to 19 s (it sees only 0.4 s, 0.7 s, 11.9 s, 18.1 s). The sheets show the others in that stretch are whip pans hidden by heavy motion blur (0:05.5, 0:07.5, 0:09.5, 0:13.0). They read as cuts to the eye but cannot be detected as cuts by the tool.

## 1. Story beats

| time | line | picture | shot size | camera move | into |
|---|---|---|---|---|---|
| 0:00.0 | A car stalled on a railway crossing, just as an express came around the bend. | 0:00 high, wide aerial over a single-track level crossing. Blue hatchback stopped on the tracks with three tiny figures. Golden wheat field upper right, green meadow. By 0:00.5 the camera dives in with radial blur onto the car (yellow-shirt girl, orange-vest dad pushing, green-plaid stranger). 0:01.0 settles into medium-close on the girl (left), dad leaning on the car roof, wooden crossing planks in the foreground, steam wisp behind the car. 0:02.5-0:03.5 train appears as a small grey-red dot far down the line. | wide aerial to medium | fast push+tilt-down dive (zoom_per_s 1.9 on the first 0.63 s), then slow push | start; dissolve ~0.2 s at 0:00.4 |
| 4.1 | The driver grabbed his little girl and ran straight at the train. | 0:04.5 dad scoops girl: her face is a white oval, eyes wide, mouth open; blue car behind. 0:05.5 motion-blurred run across the frame. 0:06.0-0:07.0 the pair run down the track along a poppy and grass verge toward the distant red train. | medium close, then medium-wide from behind | push+panR; whip blur at 5.5 | whip pan |
| 7.5 | The crowd screamed, wrong way! | 0:07.5 smeared blur, then 0:08.0 static wide front shot of five bystanders behind a red-white crossing barrier: red polka-dot girl, blonde girl in blue, man in grey cap with arm out, old woman in purple. Mountains and a house behind, camera at eye level, locked. | medium-wide, 5 people | locked, slight push | whip blur in |
| 9.5 | A stranger who'd been pushing the car ran the other way, down the tracks. | 0:10.0 stranger in green plaid pointing at the camera-left, blue car edge at right; train visible far left. 0:11.0-0:12.5 he walks/runs down the track toward camera, car rolling past. 0:13.0 blur pan right. | medium, low | push, pan R | whip then hard cut 0:11.9 |
| 13.3 | The train blew the car apart, and every piece flew forward after the stranger. | 0:13.5 low angle, car static, huge cloud behind. 0:14.0 the red train fills the frame (head-on, low), car crumpled blue, orange sparks at the wheels. 0:14.5-0:15.0 debris and a blue sheet fly through the air; signal box in the back. 0:15.5-0:17.0 stranger runs in front of the train with debris behind him. | wide then close on train nose | low angle, push-in; pan with debris | cut |
| 17.8 | A train throws everything the way it's going, so you run toward it and off to the side. | 0:17.5-0:19.0 stranger face-down in the poppies, ground-level tracking shot. 0:18.5-0:19.5 top-down tilt on the wreck sliding down the tracks, smoke. 0:20.0-0:22.0 hard cut (0:19.9): dad and girl in a meadow with white daisies, train passing behind at a flat side angle, dad pointing, girl holding his hand. | top-down, then medium | pull+tilt-up then locked | dissolve 0.58 s at 0:18.1; cut 0:19.9 |
| 22.0 | The papers called the driver lucky. | 0:22.5 fridge door, newspaper "THE VALLEY POST / LUCKY" pinned with red and blue magnets, photo of a wrecked car. Warm cream, flat light. | close, straight-on flat plane | slow push | hard cut |
| 24.0 | His daughter called his rules embarrassing. | 0:24.0-0:26.0 kitchen with checkered teal/white floor, wooden chair at left bottom. Dad (orange vest) stands behind the girl (yellow), she rolls eyes, hand to her face, half-lidded. Yellow door frame at right. | medium-close, two-shot | pull | cut |
| 26.4 | Four summers later, a rip current dragged them both out to sea. | 0:26.5-0:27.5 beach: red-roof lifeguard tower, coloured umbrellas, crowd of tiny stickmen, banner "FOUR SUMMERS LATER" in red-brown type along the bottom. Blue sky, huge cumulus. 0:28.0 cut to ocean; the two heads, dad and girl, in teal water, a blonde spiky-haired swimmer in the distance. | wide, then medium-low at water level | push+pan | cut |
| 29.4 | He grabbed her arm and towed her sideways. | 0:30.0-0:31.5 dad (eye-patch-like highlight, grim) pulls girl by the arm, low angle at the waterline, horizon in the top third. | medium, water-level | slow pan R, push | same shot, 9.2 s long |
| 32.0 | Dad, the beach is that way! | 0:32.0-0:33.0 girl shouts, mouth open; dad scowls. | medium | held | same shot |
| 33.6 | A young man swam straight for the sand, went nowhere, and went under. | 0:34.0-0:36.5 blond spiky swimmer alone, struggling. 0:36.5 only a hand, then 0:37.0 empty water (beat of stillness). | medium to wide | push, then locked | pan |
| 37.2 | The rip was a narrow river running out to sea. | 0:37.5-0:39.5 top-down aerial of the rip channel: a dark-teal channel between white foam. Two tiny heads at the bottom. Diagram device: the water itself shows the current. | top-down wide | push+tilt | cut 0:37.25 |
| 39.7 | Sideways, you step out of it. | 0:40.0-0:41.0 two heads step sideways across foam, out of the channel. | wide top-down | push | same shot |
| 41.3 | Three winters later, the ice on a lake split under the father. | 0:41.5 frozen lake at dusk, pink-purple sky, fir forest, ice huts with warm lit windows, sled, "THREE WINTERS LATER" signboard on posts in the foreground. 0:42.5-0:44.0 dad in orange parka stands with an ice auger; ice cracks; snow puff; he drops through with a white splash. | wide, then medium low | pull, push | cut 0:41.2 |
| 44.5 | His daughter ran for the hole, and he roared, get down flat! | 0:44.5-0:45.5 daughter (blue bobble hat, yellow coat) running toward camera across the ice. 0:46.0-0:47.5 dad's head in the hole at left, daughter runs in at right, falls flat. | wide, pink sky | push | cut 0:44.5 |
| 47.6 | A neighbor ran past her, and the ice swallowed him too. | 0:48.0 neighbour in green coat and brown cap runs in. 0:49.5 splash, face in hole at 0:50.5. | wide to medium | static, then push | same shot (6 s) |
| 50.6 | The father kicked until he lay flat on the water, then slid out like a seal. | 0:51.0-0:54.0 high-angle close on dad: eyes squeezed shut ">_<", teeth gritted, boots kicking, black water hole with snow flecks at right. Long blue shadow. | close high angle | slow push | cut |
| 54.8 | Flat, your weight spreads, and the ice holds. | 0:54.5-0:57.0 two figures lie flat in a diagonal, crack lines on the ice, a branch in the lower left. | close, high angle | slow push | same |
| 56.8 | This time, his daughter lay flat and reached the neighbor with a branch. | 0:57.5-1:00.0 over-the-shoulder from behind the neighbour (brown cap, grey face) in the hole, daughter and dad reach. | close, high | static | cut 0:57.1 |
| 60.4 | Two years later, his car skidded off a bridge into a river, and he hit his head. | 1:00.5 rain, steel truss bridge, banner "TWO YEARS LATER", blue car from behind. 1:02.0 low under-the-bridge shot, car in the air. 1:03.5 white splash. 1:04.0 close on dad's head, grey face, red cut, in the car. | wide, low; then close | tilt, push | cut 0:60.4 and 0:61.3 |
| 64.5 | On the bank, people screamed at his daughter to wait until it filled, so the doors would open. | 1:04.5-1:06.0 row of bystanders on the bank under a big tree in rain, car lights behind. 1:06.5-1:08.5 cut inside the car to the girl, sweat drop, gritted teeth, cabin interior with dark grey seats. | wide, then medium-close | static; push | cut 1:04.4 |
| 68.8 | She didn't wait. She lowered her window and let the river pour in. | 1:09.0-1:10.0 girl turns, scowling brows. 1:10.5-1:12.0 the window opens, yellow-brown water bursts in at camera, "in." | medium-close | push, handheld | cut |
| 72.4 | Water outside pins a door shut, but a window still slides down. | 1:12.5-1:15.5 exterior wide of the blue car half submerged, dark water, green trees, rain lines. | wide, low | still, slow push (still_frac 0.08) | cut 1:12.3 |
| 76.0 | She unbuckled him and dragged him out through the window. | 1:16.0-1:17.5 extreme close details: seat, buckle, girl's orange-yellow sleeve. 1:17.5-1:18.0 underwater teal shot of girl hauling dad out the window. | extreme close to medium | push | cut 1:16.0, 1:17.1 |
| 78.5 | The papers called her lucky. / It was never luck. / It was his rules, and she learned everyone. | 1:18.5-1:20.0 fridge, newspaper "LUCKY GIRL" pinned. 1:20.5 "DAD'S RULES" sheet slides in, four rules with green ticks: stickman vs train (run toward, sideways), rip (swim sideways), ice (lie flat), car in water (window). Final shot 1:23.0-1:23.9 nearly still, dark silhouette of a hand at right. | close, flat | pull then locked (last 0.87 s is 64% still) | dissolve 0.25 s at 1:19.25, cut 1:19.7 |

## 2. Hook (0:00 to 2:00)

0:00.0 is a high aerial of a level crossing with a blue car stopped on the rails, a field of gold wheat at upper right. At 0:00.5 the camera dives in with radial motion blur (zoom_per_s 1.9, the fastest move in the video) and lands at 0:01.0 on the close two-shot. The open has an edge speed median of 160 (tool value), so there is motion from frame 1. The first spoken noun "car" (0:00 to 0:00.5) lands on the aerial, and "stalled" lands during the blur. By 0:01.0 we see a worried girl (big round eyes, small frown), dad shoving the car, a stranger pushing, steam from the hood, a blue rail line under the wheels. So the hook answers what (car), where (tracks), who (girl in danger) and a ticking clock (train dot at 0:02.5). Warm sun, saturated palette (sat 103 in shot 1).

## 3. Camera

- Every shot moves. Only the last shot is still. The dominant move is a push-in with a slight pan right and tilt down (about 15 of 26 shots), so the eye is led toward lower right into the action. The pull-outs (9 shots) are used for reveals (train, wreck, kitchen, newspaper).
- Shot sizes: wide-establishing at each new place (crossing 0:00, beach 0:26.5, lake 0:41.5, bridge 1:00.5), then medium two-shot (1 to 2 characters) for action, and close-ups for emotion (the girl in the car, 1:06 to 1:12) and for props (newspaper, rules sheet, seat buckle).
- Angles: high aerial (0:00), low ground level (1:13 car, 0:13.5 train), top-down (0:37.5 rip, 0:18.5 wreck), high oblique on the ice (0:51 to 0:58), water-level (0:28 to 0:37, horizon at about 0.30 H) and interior (car cabin). The "diagram" shots (top-down rip, flat ice with crack lines) double as teaching shots for the rule.
- Place changes: the chapter breaks use a title banner as a physical 3D sign inside the scene ("FOUR SUMMERS LATER" on the beach fence, "THREE WINTERS LATER" on a signpost, "TWO YEARS LATER" over the bridge) plus a hard cut. The fridge with newspaper is the recurring "return to kitchen" location (0:22.5, 0:24, 1:18.5, 1:20 to 1:24) and bookends the story. Within a scene, whip pans with heavy motion blur (0:05.5, 0:07.5, 0:09.5, 0:13.0) carry the cut, often landing on the next spoken noun.
- Spoken nouns: "car" (0:00 aerial of the car), "crowd" (0:07.5, the crowd is the first thing after the whip), "train" (0:14, head-on train at 0:14.0), "papers" (0:22, newspaper), "beach"/"rip" (0:32 to 0:37.5, aerial rip channel appears exactly at "The rip"), "ice" (0:43), "window" (1:12.5 to 1:15.5 the exposed window). Picture leads the word by 0 to 0.3 s.
- Long shots: the 9.2 s water shot (0:28 to 0:37) and 10.3 s opening train section rely on character action and a slow push, not cuts.

## 4. Characters

- Head: a perfect white circle (slightly lavender-grey in shade), roughly 0.30 to 0.40 W in close shots, 0.05 W in wide shots. Body is a tube about 0.3 head widths. Outline is a dark brown-black, about 0.04 to 0.06 of head width (clearly thick, about 4 to 6 px at 540 px-wide stills for a 0.35 W head), uniform line weight, no taper.
- Hair is a solid dark brown cap with a parting (dad: side-swept fringe with a grey rectangular highlight over one eye, which looks like a patch; girl: two pigtail buns; blonde swimmer: yellow spiky crown; neighbour: flat brown cap; stranger: black flat cap).
- Face: two round eyes with a black pupil dot and a visible ring when alarmed, small brows as straight dashes, mouth a small shape (open oval for shouting, grille of teeth for strain, flat line for dry). Expressions: shocked (big ring eyes, 0:01.0), angry (slanted brows, 0:04.5), strain (">_<" eyes plus grit teeth, 0:51), dry annoyance (half-lid eyes, 0:24.5), sweat drop (1:06.5 to 1:11). Changes are fast swaps between hard poses, not tweened.
- Shading: the body and head get a soft cel shadow (lavender-grey crescent on the side away from the sun, usually the right or lower side). Cast shadows on the ground are long and blue (ice, 0:51 to 0:58). The outline stays the same colour in shade. The characters receive the 3D scene's colour (warm tint at sunset, blue in rain).
- Bodies: about 2.0 to 3.0 heads tall (legs are thin sticks, about 0.5 head of body tube), arms are sticks with small mitt hands (tiny rounded mitten, not five fingers) holding items by touching. Dad in rust-orange padded vest, girl in yellow raincoat with red shoes (and blue bobble hat on the ice), neighbour in green coat, stranger in green plaid. Clothes are flat colour shapes with one darker fold line.
- Props are 3D and real-scale (ice auger, branch, car). The hand simply overlaps the prop. Characters are 1 to 3 per shot; crowd shots have 5 (0:08), beach has dozens at 0.02 W.
- Telling apart: colour of clothing (orange dad, yellow girl, green stranger/neighbour), hair silhouette, hat. Dad is always orange, girl yellow.
- Size in frame: 0.35 to 0.5 of frame height in two-shots, 0.7 H in close, 0.08 H in wide.

## 5. World / backgrounds

- Stylised semi-realistic 3D: soft painterly low-poly look with PBR-like lighting, grass as blades billboards, poppy and daisy sprites, fluffy sculpted clouds (big cumulus at 0:01 to 0:22 and beach). Not photoreal: forms are simplified and textures smoothed, a "Unity/Unreal stylised city-builder" feel.
- Palettes: crossing = saturated greens and gold, blue sky, red train; kitchen = cream walls, teal/white checker floor, yellow door; beach = turquoise water, blue sky, white clouds, red/pink umbrellas; ice = pale blue ice, lilac-pink sky, cream snow, dark green fir, warm yellow windows of red huts; bridge = blue-grey storm, dark green, steel brown; underwater = green-teal.
- Lighting: low warm sun from camera-left or behind (crossing, long shadows, rim on grass), sunset backlight on ice with long blue cast shadows, overcast flat rain scenes (lum 55 to 75 in 1:00 to 1:16, the darkest part of the film), cream soft light in the kitchen. Time of day and weather change with every chapter, which is the colour-coded chapter marker.
- Depth: shallow DOF with blurred foreground grass and blurred backgrounds (dof metric 0.04 to 0.93), motion blur on moves, foreground occluders (plank edges, barrier, bridge trusses, seat headrests).
- Props are dense: signal box, telegraph poles, fence, trees. FX: steam plume from the car, sparks and debris at the impact, snow flecks at the ice hole, water spray and foam, volumetric rain lines, brown-yellow water burst inside the car.
- Cutaway devices: newspaper on fridge, in-world title banners, and the DAD'S RULES sheet with 4 drawn diagrams and green ticks, which is also the payoff.

## 6. Captions

- Position: centre-lower, about 0.67 to 0.73 H (summary: caption band 66.7 to 73.4 %, peak fraction 0.148). Some chapters sit lower (y~0.75 on sheets with the kitchen).
- Style: bold rounded sans (Montserrat-like ExtraBold) in white with a thick black outline/drop shadow. About 0.04 of H cap height; width about 0.2 to 0.4 W.
- Chunks: 1 to 3 words (most 2), each changing about every 0.5 s ("A car" / "stalled" / "on a" / "crossing," / "an express"), exactly matching speech. No highlight colour, no emoji, no background box. Word chunks are sentence-aware and keep the punctuation.
- The banner signs ("THREE WINTERS LATER") are in-world, not captions.

## 7. Pacing

- 0:00 to 0:20 is the fast section, 12 shot changes in the first 20 s (train gag), with whip blur and the impact at 0:14.0 as the peak. Action intensity falls at 0:22 (fridge, flat light, still shot), then climbs again with each chapter: rip (0:26 to 0:41), ice (0:41 to 0:60), flood (1:00 to 1:18). Each chapter repeats the pattern establishing, panic, action, rule (a calm diagram at the end of each).
- Something new appears every 1 to 3 s (new shot, new prop, new expression), with a longer 6 to 10 s stretch whenever the same action holds (0:28 to 0:37, 0:44 to 0:50).
- Stillness: the fridge with newspaper (0:22 to 0:24), the empty water after the swimmer goes under (0:37, about 1 s), the last 0.9 s (64% still). Loudness is constant (-14 LUFS, true peak -2.2 dBTP, LRA 4.9) so the energy is from picture, not from audio level.
- The end is a cut to the rules sheet (payoff), then the last frame holds.

## 8. Top 10 techniques (ranked)

1. Thick, uniform-outline white-circle heads with hard-swap expression poses (big ring eyes, teeth grit, ">_<", sweat drop) that sit on top of a richly lit 3D scene. Without this the "ink on 3D" identity is lost.
2. Character lighting matched to the scene: cel shadow crescent on the side away from the key, ground contact shadow, colour tint per weather (warm, blue, teal).
3. Every shot has camera motion (push + slight pan + tilt-down) with motion blur, and the edit happens at the speed peak (whip pans) so cuts feel invisible.
4. One 3D establishing shot per location that differs in silhouette and palette (crossing green/gold, beach turquoise, dusk ice lilac, storm blue-grey).
5. Changing weather/time of day per chapter for colour coding, plus in-world 3D banners for time jumps.
6. Picture leads the spoken noun by 0 to 0.3 s. Build the edit from the transcript word times.
7. Dense environment detail with shallow DOF and foreground occluders (grass, planks, trusses, seat backs).
8. Practical FX: steam, sparks, debris, snow puffs, foam, rain, water burst. Each used for about 1 s at the turning point.
9. Diagram shots that teach (top-down rip channel, flat-on-ice with crack lines, DAD'S RULES sheet with ticks), and a recurring fridge set to open and close the story.
10. Captions: 1 to 3 words, white with black outline, centre-lower, synced to speech. Constant -14 LUFS audio.
