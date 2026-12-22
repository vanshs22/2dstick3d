# Film studio: status

One command turns a story file without coordinates into checked pictures: `skill/rick-stickman-3d/film3d/film.sh`. Guide: `skill/rick-stickman-blender/references/WRITE_A_FILM.md`.

## Implemented

- Staging and camera choice against the real geometry (`studio/auto_direct.py`), several standing places tried per person.
- `--list`: every place, thing, light, action, face and outfit a story may name.
- Clothes for 1700 to today, with a child and (from 1900) a laboratory coat in every era.
- Light meter per shot in the renderer. Night stays dark.
- Gate stops a run on: hidden subject, frame that is one flat surface, plain or opaque glass, leafless trees.
- `setup.sh` installs what a new machine lacks. Earshot needs access to its GitHub repository or a local folder in `EARSHOT`.

- Roles `man`, `woman`, `boy`, `girl`: clothes of the year, own hair and skin when the story sets none.
- Camera solver sees thin things in front of a face, posts in front of a group and heads that hide each other.
- Night has its own light meter.

- Motion (`studio/motion.py`): people, held tools and machines move on every frame with motion blur; one action runs on across a cut; the camera is never quite still.
- Drawing on a rented card (`film3d/gpu.py`): sends the scenes, draws, brings the video back, destroys the machine.
- Voice, sound and words on the drawn film (`final_check.py --film`). The voice keeps the best of up to six takes. A sound can be pinned to the moment of a hit.

## Tested

- `test_auto_direct` 8, `test_cards` 6, `test_craft_env` 5, `test_studio` 6: pass.
- `test_render_bpy` 6: pass on bpy 4.2, 5.0 and 5.3.
- Four stories ran through the whole of `film.sh` at preview quality: `icepop_1905`, `otis_auto`, `mould_1928`, `beach_2004`.

- `setup.sh` from nothing, and the skill unpacked from its zip.
- `otis_1854` (30.3 s, 21 shots) drawn whole on an RTX 3060: 5 minutes, about 0.09 USD.

## Visually inspected

Unedited sheets: `output/skill_proof/`. The mould and beach sheets were made before the last camera changes; only their direction was run again.
Faults still seen:

- `otis_auto`: the rope crosses the edge of a face; the axe blade is outside the frame in two shots; the man with the axe is cut by the frame in shot 2; the lift lobby shot is weak.
- `icepop_1905`: the night shot is dark; the held ice pop hides part of the boy's face in the last shot.

## Not tested

- Motion in stories other than `otis_1854`.
- Drawing at 1080 x 1920: the film was drawn at 540 x 960 and enlarged.
- What real viewers think of a film.

## Open on `otis_1854`

- `output/final_30_second_test/film.mp4` was drawn before years were timed as spoken. Its second line is spoken about 1.3 times too fast. The story files are already retimed (30.8 s); the film needs one more drawing to match.
- Rick's Clips check: 14 of 23. Cuts are twice as frequent as theirs, no dissolves, slower camera, softer picture.

## Limits

- 15 kinds of place. Another place needs a new builder in `tools/env_builders.py`.
- People are drawn cards in a 3D world; they are not 3D bodies.
- The gate finds missing, hidden, floating and flat things. It cannot see ugly: every picture must be opened.
- Walkers go straight along their facing; a path round things is not planned.
- One machine moves per shot.
