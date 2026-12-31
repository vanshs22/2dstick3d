# Photo-real rooms: layers, settings and how to do another room

Rooms and objects are drawn by Blender's path tracer. People and story effects (germs, smell lines, burst marks) stay the three.js renderer's own pixels and are laid over the room. Stills only: a photo-real video path is not built.

```bash
bash skill/rick-stickman-blender/scenes/photo.sh <film dir with export x/> <out dir> shot_005 shot_013
# each shot: <out>/<shot>/final.png, and one line: PASS or FAIL with the numbers
```
About 5 minutes a shot on 4 cores (540x960).

## Layers (`scenes/photoreal.py`, `LAYER=0..5`)

Look at them in order. Fix a layer before judging the next.

| layer | adds | what to look for |
|---|---|---|
| 0 clay | shapes only | missing, floating or cut objects |
| 1 flat colour | palette colours, no light | each thing its intended colour |
| 2 surface pictures | textures, roughness, bumps | colour unchanged from layer 1, grain calm |
| 3 light | lamps, window fill, exposure | walls keep their colour, nothing crushed or blown |
| 4 glass and liquid | thin glass, coloured liquids | no black walls, no white outlines |
| 5 camera | depth blur | subject sharp, far wall soft |
| 6, 7 | people, story effects, captions | `photo_finish.py` lays them over |

## Settings

**Colour under light.** Surface colour and the light on it are rendered apart. `keep` of the light's tint is removed from surfaces before they are put together, so a sage wall stays sage under a warm lamp. Glints, glows and shadows are untouched.

**Tone:** Khronos PBR Neutral. Never AgX for this palette: it greys it. **Exposure:** matched to the three.js still (`TARGET`), so night stays night.

**Light per place** (`LIGHT` in `photoreal.py`): the room's own lamps (warm) plus one soft fill from behind and left of the camera (cool window), its power scaled with camera distance.

| place | fill colour | watts at 3 m | unseen room (for glass to mirror) | keep |
|---|---|---|---|---|
| lab | cool daylight | 170 | dim blue grey | .85 |
| ward (night) | blue | 55 | very dark blue | .55 |
| works | near neutral | 190 | grey | .80 |
| petri world | neutral | 90 | warm grey | .80 |
| study | cool | 110 | dim | .75 |
| others | cool daylight | 150 | dim blue grey | .80 |

**Textures** (`tools/materials_lib.py`, only when `PHOTO` is set): average colour is exactly the palette colour. Contrast kept: wood .45, others .8. Wood grain drawn 1.6 times larger.

**Wood trim** (door frames, casings): the room's furniture wood one step darker, bevel .018. Never pale cream.

**Glass:** thin-walled (see straight through, soft glint, a faint pale edge). True refraction turns nested glass black. Each wall tints very little, so twenty stacked dishes stay clear. A liquid is a glossy opaque colour.

**Depth blur:** f/2.8 everywhere, focused on the shot's subject; closer framing blurs more by itself.

## Another room

1. Add the room to `env_builders.ROOMS` with `wall` and `floor` colours (the checks read them).
2. Give every surface a `materials_lib` material, so layer 1 and the palette check work.
3. Add a `LIGHT` entry only if the default is wrong (night, factory, microscope).
4. A thing that moves or is held needs nothing: the export's own movement poses it.
5. Run `photo.sh`, open every picture at full size, then read the check lines.

## Checks (`scenes/photo_finish.py`)

Wall and floor within 14 degrees of their palette hue (on an exact material mask), crushed black under 5 %, blown white under 2 %, room colour strength no lower than the three.js still. They catch drift, not ugliness: eyes first.
