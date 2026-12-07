# Think, plan, build a scene (any place)

Use this before writing any set. Do the steps in order. Do not skip the frame check at the end.

## Why we do not get Blender-like results (read once)
- Forma makes low-poly procedural geometry only. A Forma car is about 236 faces: a box with wheels. It has no paint, decals, glass, reflections or wear.
- Blender-level images come from authored materials, dense dressing and a path tracer with global illumination. Our renderer is three.js raster on CPU: direct lights, one sky environment, ambient occlusion, bloom, ink pass. There is no bounced light.
- So quality must come from what we author: painted textures, signage, clutter, colour palette, light kind, and the ink pass. Geometry count is not the lever.
- The target is the kit's grocery shopfront still (textured wall, painted details, ink, depth), not a Blender render.
- Never use the stickworld storyK "Lemon Cart" demo as a reference, template or proof. It was rejected by the user.

## Real-world look: use photos, not painted canvas
Canvas-painted textures and flat tints read as drawn or pasted. Use real CC0 data instead (Poly Haven, fetched by `experimental/mromi_style/fetch_pbr.py`):
- Surfaces (road, pavement, brick, plaster, wood floor, sand, cabinets): colour + normal + roughness maps on `MeshStandardMaterial`, via `Pl` / `Bx` / `FG` `pbr={[name, tileMetres]}` in `08_scenes/set.tsx`. Forma meshes have no UVs, so `FG` builds box-projected UVs. Glass panes (thin, large) stay plain. Tile size for Forma meshes is in model units, not metres.
- Sky and light: a real HDRI per scene kind (`hdri`, `bg` in `scene.ts`). It lights and reflects on every surface, and shows as the sky when `bg` is true. Do not draw sky planes or clouds.
- Water: `meshPhysicalMaterial` with low roughness so it reflects the HDRI.
- Scale: the rig is 0.6 of real size, so tile sizes are real size x 0.6 (pavers about 0.25 m, planks about 0.9 m tile). Real-size tiles look giant and read as pasted. Use the AO map too.
- Materials: car paint is `MeshPhysicalMaterial` with clearcoat, glass is dark, glossy and metallic. Matte plastic reads as a toy.
- Sky: use the 2k HDRI raw as `scene.background`, not the blurred prefiltered copy.
- Do not use ink hulls on set pieces that carry a photo texture. Keep the ink look on characters.
- Gotcha: the Remotion three canvas does not redraw on state changes. Load assets at module level with a module-level `delayRender`, and call `advance()` from `useThree` after any state change that adds geometry.

## 1. Think: read the story beat
Write down: place, time of day, weather, mood, what the character does, what the viewer must see behind them (the one thing that says the place: a road with cars, a kitchen counter, the sea).

## 2. Pick the scene kind
Choose one from `engine/look/scene.ts` and list it in the video's `scenes.json` as `[[seconds, kind], ...]`.
- street, bright day: `harsh_noon`. Cloudy street: `overcast`. Evening street: `golden_hour`. Night street: `night_city`.
- kitchen or room, lamp on: `warm_interior`. Room at dusk with window: `dusk_window`. Office: `office_day`. Tension: `tense_dark`.
- If nothing fits, add a kind (see `engine_patches/README.md`). Audio reads the same file, so the room tone follows.

## 3. Plan the place on paper
Fix the layout along depth, from the camera: foreground (character), midground (the thing that names the place), background (buildings, wall, sea), sky or ceiling.
Rule: the camera looks toward -z from +z (az 0). Everything meant to be seen behind the character needs a smaller z than the character. Check this before placing cars, props or buildings. A prop at a larger z than the character is behind the camera.
Rig scale: characters are about 1.0 m. Forma assets assume 1.75 m, so scale Forma props by 0.6 (a car is about 0.95 m tall).

## 4. Build
- Generate geometry with Forma (`node forma/cli.mjs gen <type> k=v ... style=dayClean`). Valid types: barrel, boat, bucket, building, busstop, car, crate, door, furniture, lamp, pier, post, rope, ship, street, tree, window, cloud. Car colours: red or yellow only. Use buildings with litChance=0 for daytime.
- Convert the GLBs with the conv script into the video's `formaData.ts` and draw them with `FG`.
- Add authored dressing, minimum per scene:
  - street: asphalt with lane dashes, kerb, sidewalk, 3 or more shop signs with text, a lamp, a bus stop or hydrant, trees, 2 or more cars on the road behind the character.
  - kitchen: floor, two walls, ceiling, window with a light patch, counter, upper cabinets, table with chairs, shelf, a pendant lamp, small props (plates, pots).
  - beach: sand, sea band with a horizon, sky gradient, pier or boat, clouds, palm or tree, a shore line.
- Textures: use fine, low-contrast speckle. Large tiles at low resolution read as pixels. Keep tile size about 1 to 3 m.
- Colour: walls and facades muted (not full saturation). The colour pass already adds vibrance. A flat saturated block reads as a toy.

## 5. Light by the kind, not by hand
Do not add ad-hoc lights to fix a bad frame. Change the kind or its numbers. Practical lamps and `Glow` are small. If a frame is blown out, lower `accentI`, `bloom` and `Glow` first.

## 6. QA gates (render stills first, never judge from code)
Render frames with `stills.sh <video> <outdir> frames...` at scale 1. For each scene look at the frame and answer:
1. Can you name the place without the caption?
2. Is the thing that names the place visible behind the character (cars on a road, counter, sea)?
3. Any area blown out to white or crushed to black?
4. Any surface with visible pixel blocks?
5. Is there a clear difference in light colour and contrast between this scene and the others?
6. Is the character at least about 40% of frame height in a medium or wider shot?
If any answer is bad, fix and re-render. Only then render the full video.
