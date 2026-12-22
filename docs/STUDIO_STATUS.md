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

## Tested

- `test_auto_direct` 8, `test_cards` 6, `test_craft_env` 5, `test_studio` 6: pass.
- `test_render_bpy` 6: pass on bpy 4.2, 5.0 and 5.3.
- Four stories ran through the whole of `film.sh` at preview quality: `icepop_1905`, `otis_auto`, `mould_1928`, `beach_2004`.

## Visually inspected

Unedited sheets: `output/skill_proof/`. The mould and beach sheets were made before the last camera changes; only their direction was run again.
Faults still seen:

- `otis_auto`: the rope crosses the edge of a face; the axe blade is outside the frame in two shots; the man with the axe is cut by the frame in shot 2; the lift lobby shot is weak.
- `icepop_1905`: the night shot is dark; the held ice pop hides part of the boy's face in the last shot.

## Not tested

- `setup.sh` on a machine that has nothing installed.
- A complete film as moving pictures at full size.

## Limits

- 15 kinds of place. Another place needs a new builder in `tools/env_builders.py`.
- People are drawn cards in a 3D world; they are not 3D bodies.
- The gate finds missing, hidden, floating and flat things. It cannot see ugly: every picture must be opened.
- `walk` and `run` toward a goal are poses in a shot; a path through a place is not planned automatically.
