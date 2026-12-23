# Film studio: status

One command turns a filled-in form into checked pictures: `skill/rick-stickman-3d/film3d/film.sh`. The one page to read: `skill/rick-stickman-blender/references/START_HERE.md`. For films written by hand: `references/WRITE_A_FILM.md`.

## Director upgrade (Ice Pop, Dirty Dish)

- Films are told in pictures: mould and ice grow in front of the viewer, before-and-after shots, a sickbed, a lick.
- Hands stay within arm's reach of what they touch, hold a stick by the stick, keep one arm and one elbow bend for the whole shot, also when the body leans. Who walks stays in sight. Nobody bounces while pushing at a table.
- Both films: previews with voice and sound, 0 final-check faults, 0 shake faults, 21 of 24 reference measures. Sound not heard by a person yet. Final GPU render waits for the owner's yes.
- Still open: `test_auto_direct.test_story` fails on `mould_1928` shot 3 (score -0.62, wants > .3): the hand now reaches the dish, so the person is seen side-on. The old picture passed with a hand that stopped short. Ice Pop: the boy's head is cut at the top in two close shots; shot 3's camera path warns once.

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

- Story form (`studio/tale.py`): six parts in order, one joke, one spoken line, energy 1 to 5 per row. A script with a missing part is refused with an example of what to write.
- Named sequences (`studio/sequences.py`): the writer picks a name, the skill places cameras, people, effects and sounds.
- Travelling cameras through several framings, things that pass close to the lens, a dark scene, light beams and dust, darker shadows under feet.
- Things change in front of the camera: what falls lands on the word it is tied to, doors close slowly. A big crash fills the frame alone, the face comes next.
- Mouths move only on the quoted words. Hands and heads no longer tremble.
- Critic (`studio/critic.py`): marks for story, pace, frames and depth, and the three weakest shots with a fix.
- Score and effects from Earshot; the mix is .8 dB louder or quieter per step of energy. One tone curve per film, set from its own shadows and highlights.

## Tested

- `test_tale` 8, `test_studio` 10, `test_auto_direct` 10, `test_film3d` 12, `test_craft_env` 5, `test_cards`: pass.
- `test_render_bpy` 7: pass on bpy 4.2 (an earlier version also on 5.0 and 5.3).
- Four stories ran through the whole of `film.sh` at preview quality: `icepop_1905`, `otis_auto`, `mould_1928`, `beach_2004`.

- `setup.sh` from nothing, and the skill unpacked from its zip.
- `otis_1854` (30.3 s, 21 shots) drawn whole on an RTX 3060: 5 minutes, about 0.09 USD.

## The three proof stories

Each was written as a form (`film_spec/<id>/form.py`) and built by the skill. They were written by the maker of the skill, not by a cheap model, and the skill was repaired between runs. All three have moving previews at 270 x 480, 2 passes, with voice, words and sound. No rented card was used.

| Film | Rick's Clips checks | Critic: story, pace, frames, depth | Gate and shake faults |
|---|---|---|---|
| `otis` 35.7 s | 23 of 24 | 8.8, 8.5, 9.7, 9.0 | 0, 0 |
| `ice_pop` 36.9 s | 22 of 24 | 9.5, 8.6, 7.6, 8.9 | 0, 0 |
| `dirty_dish` 38.4 s | 21 of 24 | 9.8, 7.9, 9.4, 8.1 | 0, 0 |

Of the 30 measured patterns 23, 24 and 19 hold. All three went through `film.sh` in one run up to the critic; one shot of `ice_pop` was built again after a change to the faces of background people. Every shot was looked at as a strip of frames. Still seen: the picture is softer than the reference (the previews are small; whether final quality closes this gap is not measured), `otis` spends 6 seconds on the spring without a person, the night shot of `ice_pop` has no person for 4 seconds, two shots of `dirty_dish` have little depth. Two real faults in smoothness were found late and repaired: the skill put moving grain on every frame, which the reference films do not have (pattern P119), and every dissolve showed one picture twice. `final_check.py` now fails a film in which a picture stands twice. The reference meter for "new pictures per second" sets its limit by the calmest parts of the film; with a camera that always moves that limit is high, so a low number there need not be a frozen frame. The camera now closes in by at least 7 % a second in every shot (`studio/camera_path.py`), and shots with one framing use the same path as the others. The critic warns about pictures with little depth but does not refuse them. Background people talk, walk or stand; they do no work of their own.

## Visually inspected earlier

Unedited sheets: `output/skill_proof/`. The mould and beach sheets were made before the last camera changes; only their direction was run again.
Faults still seen:

- `otis_auto`: the rope crosses the edge of a face; the axe blade is outside the frame in two shots; the man with the axe is cut by the frame in shot 2; the lift lobby shot is weak.
- `icepop_1905`: the night shot is dark; the held ice pop hides part of the boy's face in the last shot.

## Not tested

- Whether a cheap model can fill in the form from `START_HERE.md` alone.
- The sound by ear: it is measured, not heard.
- The three proof stories at final quality.
- Drawing at 1080 x 1920: the film was drawn at 540 x 960 and enlarged.
- What real viewers think of a film.

## Open on `otis_1854`

- Recut to 14 shots over 34.6 s, timed to the spoken voice. `film3d/shake.py`: 53 faults on the old tracks, 0 on the new ones. Every shot was looked at in a low-resolution moving preview (270x480, 30 pictures a second).
- `output/final_30_second_test/film.mp4` is still the old cut. The new one is drawn on a rented card after the preview is approved.
- Rick's Clips check on the preview, before shots 1 and 8 were reframed: 16 of 24 (14 of 23 before). Still outside: new pictures per second (11.0 against 18.7 to 25.5), light change inside a shot, slightly too many shots a minute, a softer picture (the preview is enlarged four times).
- `icepop_1905` and `mould_1928` pass the model gate and the shake check. Their moving previews have not been looked at yet. The script of `mould_1928` was rewritten because the build refused it: nothing turned.

## Limits

- 15 kinds of place. Another place needs a new builder in `tools/env_builders.py`.
- People are drawn cards in a 3D world; they are not 3D bodies.
- The gate finds missing, hidden, floating and flat things. It cannot see ugly: every picture must be opened.
- Walkers go straight along their facing; a path round things is not planned.
- One machine moves per shot.
