# Film studio: status

One command turns a story file without coordinates into checked pictures: `skill/rick-stickman-3d/film3d/film.sh`. Guide: `skill/rick-stickman-blender/references/WRITE_A_FILM.md`.

## Implemented

- Staging and camera choice against the real geometry (`studio/auto_direct.py`), several standing places tried per person.
- `--list`: every place, thing, light, action, face and outfit a story may name.
- Clothes for 1700 to today, with a child and (from 1900) a laboratory coat in every era.
- Light meter per shot in the renderer. Night stays dark.
- Gate stops a run on: hidden subject, frame that is one flat surface, plain or opaque glass, leafless trees.
- `setup.sh` installs what a new machine lacks. Earshot needs access to its GitHub repository or a local folder in `EARSHOT`.

## Limits

- 15 kinds of place. Another place needs a new builder in `tools/env_builders.py`.
- People are drawn cards in a 3D world; they are not 3D bodies.
- The gate finds missing, hidden, floating and flat things. It cannot see ugly: every picture must be opened.
- `walk` and `run` toward a goal are poses in a shot; a path through a place is not planned automatically.
