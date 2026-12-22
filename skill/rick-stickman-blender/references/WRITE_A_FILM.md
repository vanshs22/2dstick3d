# Write a film: one file, no coordinates

A film is `film_spec/<id>/story.py`. You write the story, who does what to which thing, and how big the shot is. The skill finds the floor, the poses, the camera and the light. Copy `film_spec/mould_1928/story.py` (one room), `film_spec/beach_2004/story.py` (child, outdoors) or `film_spec/otis_auto/story.py` (crowd, falling platform, two centuries) and change it.

1. See what exists: `bash ../rick-stickman-3d/film3d/film.sh --list` (places, things, actions, faces, outfits by year).
2. Look up the facts. Every `{f:id}` in the script needs a fact with a source you have opened.
3. Write the script: 65 to 105 words for 30 seconds. First line: a contradiction or a danger, understood in two seconds. Last line answers the first. `{r}` marks a line that states no fact.
4. Name the one thing the story turns on (the dish, the spring). If `--list` does not have it, build it first in `tools/env_assets.py` with its real parts and register it. A stand-in thing makes a stand-in film.
5. Write `BEATS`, one per line, one to three shots each. `event` is what the viewer sees. `understand` is what he learns.
6. Quick run: `N=6 RAYS=16 SIZE="--w 450 --h 800" bash ../rick-stickman-3d/film3d/film.sh film_spec/<id>/story.py <work dir>`. Read the `directed` lines: a score under 0.3 is a weak picture. Give another size, spot or angle.
7. Open every still. Fault in the story: fix the module. Fault in a thing, place, light or camera choice: fix the builder or `studio/auto_direct.py`, so that the next film has it too.
8. Full run without `N`, `RAYS` and `SIZE`, then `studio/sheets.py` for the contact sheet. No video before the contact sheet is approved.

## The parts of a shot

| Key | Meaning |
|---|---|
| `size` | `EWS WS HIGH LOW` wide, `MWS MS TWO OTS` middle, `MCU CU ECU` close. Change size from shot to shot. |
| `who` | `{'anna': dict(do='grab', at='clock', look='clock', expr='happy', hold='flask', spot='left', on='hoist.deck')}`. Actions marked `*` touch the thing in `at`. A person stays where he was until told otherwise. |
| `crowd` | `dict(ids=[...], look='hoist', do='gasp', expr=['shock', 'worried'], spot='right')` |
| `focus` | person, thing, part of a thing (`'hoist.spring'`), `'crowd'` or `'place'` |
| `state` | `{'hoist': dict(rope='cut')}`: builder options of a thing from this shot on. Who lifts something out of a thing leaves it empty: `{'drink': dict(empty=True)}`, or the picture shows it twice |
| `name`, `same` | give a camera a name and use it again: the strongest way to show a change |
| `angle` | `front side behind low high`, only when the story needs it |
| `move` | `push pull track crane tilt none` |
| `at` | the word of the line on which the shot starts (not for the first shot) |

`do='sit', at='sofa'` seats a person on any chair, bench or sofa. In a `TWO` shot people stand close together.
Every shot needs `event`, with a verb: "he lifts the lid".

## Rules that make it a story

- A wide shot among the first three. A close shot of the thing before the line that explains it.
- The face carries the line. Say `expr` for everybody the camera sees.
- What `event` says must be drawn: a person who "points" needs `do='point'`. The run stops when it is not.
- The same place at another hour is a second entry in `PLACES` with the same `kind` and `things` and its own `light` (`night`, `dawn`, `rain`, ...).
- One place per beat. A flashback gets its own place.
- `ROLES`: `who` is `man`, `woman`, `boy` or `girl`. Leave `outfit`, hair and skin out and each person still gets clothes of the year and looks of his own; `body` sets them.
- Modern coda: give the place and the person a `year`.

## What moves

Everything moves by itself; `studio/motion.py` plans it. People breathe, blink and shift weight. A named action (`chop`, `gasp`, `cheer` ...) plays into the staged phase, holds it alive and leaves it, and carries on over a cut instead of starting again. Walkers step along their facing. A camera without a move comes 5 % closer, unless the shot is `locked_off`.

Say more only where the story needs it, in a shot of a `make_story.py` film:

- `still=.85`: the moment of the shot (0 to 1) that the storyboard picture shows. Put it on the hit when a blow lands late.
- On an asset, `moves=[[0, {'p': 4.9}], [.15, {'p': 4.8}, .85, 'in']]`: the asset's own options at a time, how long it takes, and the ease (`both`, `in` for falling, `out` for settling, `line`). `{}` means as staged. Parts slide between states; parts that exist in one state only switch at that time (a whole rope and a cut one). One machine per shot.
- On a person, the same rows with `pos`, `dz` or `roll`: a rider who falls with the platform.
- `sfx=['axe thud@.06', 'rope snap@.11']`: seconds into the shot. Without `@` sounds follow each other every 0.35 s.
