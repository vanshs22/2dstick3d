# STYLE: the look of every short

Read this before writing or changing a shot. Where another file in the skill disagrees, this one wins.

## 1. Style guide

- **Format:** 1080x1920, 30 fps, 30-60 s. One narrator, light sound design, about -14 LUFS.
- **Picture:** drawn people with real volume standing in deep, lit 3D rooms. Cartoon people, believable world.
- **Energy:** the camera is never parked. Something moves in every second: the camera, a hand, a face, smoke, a falling thing.
- **Story:** hook (the odd thing first) -> setup -> mechanism shown as something you can see -> reveal -> payoff that returns to the first picture. Every claim is checked before it is drawn.

## 2. Characters

One family. Built by the kit (`experimental/mromi_style/kit`), placed by `tools/kit_cast.py`.

- Round near-white head, thick dark outline (about 3.6 % of head width), heavier on the lower back edge.
- Face: two expressive eyes, brows, a small nose, a mouth. The expression changes on the word, never drifts.
- Stick limbs with ball hands; clothes are solid shapes with lapels, buttons, ties.
- **Volume:** every part, head and hat included, is shaded from a relief map (`film3d/relief.py`, `film.js` `FORM`): a lit side, a cool shadow side, a soft rim, its own shadow on the part behind it, and a contact shadow on the floor.
- A person is told apart by **three** things: hair shape, hair colour, outfit. Same seed and spec = same person in every shot.
- Never two characters with the same silhouette in one scene.

Example descriptions (the `CAST` dict in `film_spec/dirty_dish/shoot.py`):

| id | description | spec |
|---|---|---|
| doctor | Fleming: slick grey-brown hair, round glasses, red bow tie, white coat | `hair='slick', hairCol='#6e5f50', glasses=True, bowtie='#7a2a2a'` |
| pryce | the colleague: dark side parting, clerk's waistcoat | `hair='part', hairCol='#2a1a12'`, outfit `clerk` |
| heatley | curly ginger hair, glasses, green bow tie, lab coat | `hair='curly', hairCol='#8a5a2a', bowtie='#2a4a3a'` |
| brewer | broad worker in a flat cap | outfit `worker`, `torso=1.2` |

## 3. Camera and motion

The story picks the move (`studio/cine.py` `GRAMMAR`):

| story beat | `shot()` name | camera |
|---|---|---|
| the odd thing, or it dawns on somebody | `discover` | one long push in |
| a new place or time | `establish` | wide, coming in |
| somebody walks | `follow` | travel with them |
| a look or a point leads somewhere | `look` | swing to it |
| jump to the next subject on its word | `whip` | hold, then a 0.28 s swing that smears |
| the punch | `snap` | short push, fast one on the word |
| alone, too late, gone | `loss` | draw away |
| into the small world | `dive` | rush in |
| let a face or a thing be read | `hold` | slow creep |

Rules:
- Every shot moves. No locked frame.
- A move lands **on** its word (`on=(line, word)`), and starts early enough to get there.
- Cut hard inside one place; blend for about a quarter second from one place to another.
- Aim for a `whip` or `snap` about every 15 s (a target, not yet checked by code). Never two whips in a row.
- Never two shots in a row from the same side at the same size.
- Motion blur is real: each sample of a frame is its own instant (half-open shutter, `film.js`); a fast camera gets three times the samples.
- A new picture at least every 2-3 s. A take over 5 s must reframe inside itself.
- Heads 12-25 % of frame height, up to a reaction close-up. Faces stay above the captions. No hand or limb cut by a side edge. Something near the lens for depth on wide shots.

## 4. Captions

`studio/final_check.py` `words()` and `STYLE`.

- Poppins ExtraBold, 112 pt at 1080 wide, white, 12 px black outline.
- One to three words, breaking on punctuation, popping in two frames before the voice.
- Key words in colour (`art_bible.json` `emphasis`: gold, red, teal). One key word per caption at most.
- Lower middle of the frame, inside the safe box; never over a face.
- Hidden after the last word.

## 5. Environments and light

Photo-real rooms (stills): `references/PHOTO_ROOMS.md` has the layers, light table and texture rules.

- Build a room in layers: something near the lens, the action, furniture, a textured wall, a window with a real sky.
- Every surface has a picture texture (`tools/materials_lib.py` `TEX`, CC0 from `tools/cc0.py`). No flat single-colour walls or floors.
- Props come from the CC0 models or the sculpted builders (`tools/lab_1928.py`, `rooms_1928.py`). No plain box standing in for an object.
- One main light with a direction, one soft fill, baked bounce light, contact shadows, a little depth blur behind close framings.
- Each place has its own mood: warm lab, cool night ward, hard factory daylight. Night stays night.
- At least 12 different surfaces in view in a furnished room (`film3d/gate.py` checks).
- The finished video gets one tone curve for the whole film (`studio/join.py`).

## 6. Example shot prompts (history of science)

Each as plain words (for a person, a storyboard artist or a video model), then as code.

**Hook.** "Vertical 3D cartoon. A leaning tower of filthy glass petri dishes on a 1920s lab bench, green and yellow mould spilling out, small angry germs at its foot. Tiled wall and a tall window behind, warm low sun. Slow push in."
```python
shot('discover', 'lab_1928', [TOWER, closer(TOWER, .88)], LAB(), subject='tower', closeup=True, fx=TOWER_FX)
```

**Whip.** "A round-headed scientist with glasses points at the open window, worried. On the word 'window' the camera whips across to it with heavy motion blur and lands on pale spores drifting in."
```python
shot('whip', 'lab_1928', [view((.05, 4.5, 1.35), 2.4, .66, 35, -22, .05), view((-.48, 5.45, 2.0), 1.25, .66, 40, 4, -.1)], LAB(mould()), on=(7, 'window'), ...)
```

**Into the evidence.** "Close on a mouldy dish held up in the scientist's hand, a clear ring round the mould. Push into the ring."
```python
shot('discover', 'lab_1928', [MOULD, closer(MOULD, .68)], LAB(), push_into='mould', fstop=1.8, closeup=True, ...)
```

**Payoff of the mechanism.** "Inside the dish: a germ's brick wall with round cells behind it. It bursts on the word 'burst' and the camera snaps back."
```python
shot('snap', 'petri_world', [WALL, view(...)], [thing('cell', 'germ_wall', ..., physics=...)], on=(6, 'burst'), tilt=26, ...)
```

**Loss.** "Night ward, blue moonlight. A patient in an iron bed, a doctor with a last flask. A sheet rises over the bed as the camera draws away."
```python
shot('loss', 'ward_1928', [END_BED, view(...)], [SHEET(...)], on=..., abed=['police'], covered=True, ...)
```

## 7. Never (the negative list)

For a text-to-video model, paste as the negative prompt. In this skill, each is a fault to fix before showing.

`flat 2D illustration, unshaded white heads, no shadows, thin outlines, different character design between shots, two look-alike characters, photoreal humans, anime, extra fingers, melted faces, static locked camera, slow slideshow, jumpy handheld shake, flat one-colour walls, plain boxes as props, empty room, blurry or thin captions, captions over faces, long sentences on screen, watermarks, text baked into the set`

## 8. Workflow

1. Facts checked, script written (hook line 15 words or fewer), voice made at its natural speed.
2. `shoot.py` for the film: cast, places, shots by story beat.
3. Cheap preview (low light map), then `film3d/logic.py`, `shake.py`, `gate.py`. Fix the builder, not the picture.
4. Full-light stills: **open every one at full size.** Checks do not see cut-off heads, odd legs or a flat face.
5. Compare three stills side by side with reference frames (`references/film_analysis/*/reference_contact_sheets`): head shading, outline weight, depth, caption size, energy.
6. Storyboard (`studio/storyboard.py`), owner says yes.
7. Render (`film3d/gpu.py`, costs money, only with a yes), join (`studio/join.py`), watch it through.

**Reuse:** cast cards are built once per film from one spec (`studio.py cast`); rooms are builders, so a new film gets the same lab by name; downloaded textures and models are listed in `assets/cc0_manifest.json` and fetched again on a new machine.

**Consistency:** one `CAST` dict per series, one outline and shading table (`charparts.ts`, `film.js` `FORM`), one caption style, one tone curve. Change them there, never per shot.
