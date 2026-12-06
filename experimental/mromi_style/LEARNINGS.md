# What the two repos teach, and what this experiment used

## claude-animated-shorts (2D cards in a painted 3D world, three.js in Remotion)
It is the same style family as the animated-shorts-kit we already use, but it ships its measuring work: seven reports (characters, motion, depth, lighting, outlines, grade, textures) built from 20 reference shorts, plus the full source of one finished short, its audio synthesis code, and QA scripts.

Numbers worth keeping (all measured on the reference shorts, at 720x1280 unless stated):
- Camera: 65 % of frames move, and even calm frames keep pushing in by about 0.14 % per frame. Moves are smooth ease-in-out glides of about 23 frames, not snaps. There is no hand-held float. Impacts are 6 to 7 frame kicks that flip sign every frame. Camera height is about 0.79 of the character's height (eye level in 82 % of shots). Head top sits at 0.28 of frame height in a close-up, 0.35 in a medium, 0.38 in a full shot and 0.50 in a wide.
- Depth: background blur is on in about one third of shots (strongest in close-ups, none in wides). About 20 % of frames have a blurred object in the foreground. Far objects sit about 40 % closer to the horizon colour than near ones (aerial perspective), and the darkest far pixels are lifted.
- Characters: head width to height ratio 0.93, slightly pointed crown, fuller jaw narrowing to the chin, about 10 % left-right asymmetry, outline about three times thicker at the bottom, no blush, no eye highlights. Adults are about 3.5 head-heights tall with thin single-stroke legs and ink-dot hands. Walk bob is 3 to 7 % of height, lean swings 1 to 7 degrees, a step takes 9 to 12 frames, and the planted foot does not slide. Blinks come every 0.5 to 2.3 s and last 4 frames.
- Outlines: about 3 px at 1080 wide, near-black, nearly the same width at any distance; on silhouettes, depth jumps, convex creases and contacts. The outline pass must run before the depth-of-field pass.
- Light and grade: day shade is about half the lit value and slightly more saturated, not black. Sunset shadows are violet-blue, never brown. Faces stay bright (value about 0.97). Blacks are lifted and warm; day luma median about 0.57.
- Textures: a few flat colour fields per surface, painted joint lines 3 to 5 px, no dark muddy materials (nothing below L* 19).
- Workflow: one owner per file in separate sandboxes, merge, then re-verify with a fresh reviewer scoring each area against reference frames. Sound is synthesized (numpy and scipy only) and mixed with ducking to a loudness target.
- Script formula: a paradox hook in the first sentence, escalation, a pivot, an ironic last line. About 3.7 words per second.

## claude-blender-skills (realistic Blender films)
Three workflows: an FPV drone shot through a night city, an ultra-realistic forest with a car, and a snowy-night car short film. They are physically based Cycles work (real model assets, particle snow, hand-held camera rigs, render benchmarks) and need a GPU and Blender 4.4 or newer. They do not teach the cartoon look. The useful parts for us are the render planning (clay preview first, benchmark settings, resume-safe overnight rendering) and the sound-from-motion idea. Nothing from it was used in this experiment, because the reference videos are stylised, not photoreal.

## Used in this experiment (the 30 s short "The Career Development Room")
- Voice from piper, one sentence at a time, fitted into the time window of its shot; captions and camera moves are timed from it.
- Music bed (music box arpeggio and pad in A minor), footsteps, whooshes on camera moves, a key clink, a chair creak and a timpani hit, mixed with the music ducked under speech, normalised to -14 LUFS (the same recipe and modules as the bridge short).
- Camera: every shot is one continuous take whose second key lands on a spoken word; slow push-ins during holds; low-angle and high-angle choices per beat.
- Aerial perspective on the night skyline (far towers are lighter and closer to the horizon colour).

## Not used yet (known gaps)
- Foreground blurred props in a third of the shots, the 0.14 % per frame creep on every hold, the 6 to 7 frame impact kicks, the head-shape changes (egg taper, asymmetry, thicker bottom outline), warm lifted blacks and the vignette. These need engine work in the kit's character and post code, so they should be tried in a copy of the kit.
- Voice word times come from character share inside each sentence, not from speech recognition, so single words can be off by a fraction of a second.

## Remote GPU
The Remotion render here is CPU only (software WebGL): about 25 minutes for 30 s at 810x1440. A GPU machine would speed it up only if its Chromium gets real WebGL (`--gl=angle` or `egl`), so test one still on the GPU box before moving the whole job. Blender Cycles renders (the blender-skills repo) benefit much more.
