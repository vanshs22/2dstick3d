# Think, plan, build a scene (any place)

Use this before writing any place. Do the steps in order. Do not skip the frame check at the end. `SK` = `skill/rick-stickman-3d`, `K` = `experimental/mromi_style/kit`.

**What is current here.** Sections 1 to 3 and 5 and 6 apply to kit videos. The two opening sections ("Why we do not get Blender-like results", "Real-world look") and section 4 were written for the old
`stickworld/` engine and its Forma generator; they are marked STALE below. **Forma is not part of the kit: a story noun or a place object may only be a model from `K/assets/catalog.json` or a built kit prop
(`Teacup`, `Plate`, `Tin`, `Pot`, `Cam`, `Sign`...). Do not run `forma/cli.mjs`. Lint `licence` fails a model outside the catalog; `primitive_noun` fails a hand-built prop where the catalog has a model for that noun.** Places start from a recipe (`PLACE_RECIPES.md`).

## STALE: why we do not get Blender-like results (old engine; kept for the lighting facts)
- The old Forma generator made low-poly procedural geometry only (a car was about 236 faces: a box with wheels). The kit uses real CC0 Poly Haven models from its catalog instead.
- Blender-level images come from authored materials, dense dressing and a path tracer. The kit renders three.js raster: direct lights, one HDRI, ambient occlusion, bloom, ink pass on the cards. There is no bounced light, so quality comes from real models, real textures, clutter, colour palette and the light kind.
- Never use the stickworld storyK "Lemon Cart" demo as a reference, template or proof. It was rejected by the user.

## Real-world look: use photos (current for textures and light; the file names are old)
Real CC0 data, not painted canvas (Poly Haven, fetched by `K/tools/fetch_assets.py`; the `pbr` names of a `ground`/`Bx`/`Pl` object are listed in `PLAN_FILES.md`):
- Surfaces (road, pavement, brick, plaster, wood floor, sand, cabinets): colour + normal + roughness maps on `MeshStandardMaterial`.
- Sky and light: a real HDRI per scene kind. It lights and reflects on every surface and shows as the sky. Do not draw sky planes or clouds.
- Scale: the rig is 0.6 of real size (`RS`), so tile sizes are real size x 0.6 (pavers about 0.25 m, planks about 0.9 m tile). Real-size tiles look giant and read as pasted.
- Materials: car paint is `MeshPhysicalMaterial` with clearcoat, glass is dark, glossy and metallic. Matte plastic reads as a toy.
- Do not use ink hulls on set pieces that carry a photo texture. Keep the ink look on characters.
- Gotcha: the Remotion three canvas does not redraw on state changes. Load assets at module level with a module-level `delayRender`, and call `advance()` from `useThree` after any state change that adds geometry.

## 1. Think: read the story beat
Write down: place, time of day, weather, mood, what the character does, what the viewer must see behind them (the one thing that says the place: a road with cars, a kitchen counter, the sea).

## 2. Pick the light
`scenes.json` `time` is one of `day`, `golden`, `indoor`, `workshop`, `night`. `plan_build.mjs` maps it to the scene light kind in the generated `look.ts`:
`day` -> `sunny_day`, `golden` -> `golden_hour`, `indoor` -> `warm_interior`, `workshop` -> `office_day`, `night` -> `night_city`; the light switches at the cut into a scene of another time.
`weather` is a free string and changes nothing (22_noon_cannon found a "cloudy" beat cannot be shown). Kinds in `K/src/engine/look/scene.ts` that the plan cannot select (`overcast`, `dusk_window`, `tense_dark`...) need an engine change, not a plan field.

## 3. Plan the place on paper
Fix the layout along depth, from the camera: foreground (character), midground (the thing that names the place), background (buildings, wall, sea), sky or ceiling.
Rule: the camera looks toward -z from +z (az 0). Everything meant to be seen behind the character needs a smaller z than the character. Check this before placing cars, props or buildings. A prop at a larger z than the character is behind the camera.
Rig scale: characters are about 1 kit unit; models are drawn at their real height x 0.6 (`RS`); `Bx` and `p` are in kit units (`PLAN_FILES.md`).

## 4. Build (kit)
- Start the place from its recipe: `node SK/tools/place_scaffold.mjs <recipe> --id <place> --origin x,z --kit K --merge <world.json> --check`. The recipe already holds the shell and the minimum dressing for its kind (`PLACE_RECIPES.md`).
- Add and rename what the story names. Every noun needs a catalog model or a built kit prop (check with `node SK/tools/catalog_coverage.mjs <videoDir> --kit K`); a noun with no asset means rewriting the line or a waiver with a `why`.
- Dressing minimums are what lint `realness` and gate DRESS enforce (a street needs road, buildings and street furniture; a kitchen needs worktop, cooker, storage and a light; an interior needs floor, walls, ceiling and a light). Look at photos of the real place and add what they show.
- Textures: fine, low-contrast. Colour: walls and facades muted; a flat saturated block reads as a toy.
- STALE (old engine, do not follow): "Generate geometry with Forma", "convert the GLBs with the conv script into `formaData.ts` and draw them with `FG`", "2 or more cars on the road", the per-place dressing lists that named Forma assets.

## 5. Light by the kind, not by hand
Do not add ad-hoc lights to fix a bad frame. Change the kind or its numbers. Practical lamps and `Glow` are small. If a frame is blown out, lower `accentI`, `bloom` and `Glow` first.

## 6. QA: look at the frames (kit)
Never judge from code or from gate numbers. `bash K/tools/review.sh <video>` renders one still per shot and per story noun and a sheet (`NOGATE=1` renders while gates still fail). For each scene look at the frame and answer:
1. Can you name the place without the caption?
2. Is the thing that names the place visible behind the character (cars on a road, counter, sea)?
3. Any area blown out to white or crushed to black?
4. Any surface with visible pixel blocks?
5. Is there a clear difference in light colour and contrast between this scene and the others?
6. Is the character at least about 40% of frame height in a medium or wider shot?
If any answer is bad, fix and render again. Only then render the full video.
