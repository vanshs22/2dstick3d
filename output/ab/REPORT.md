# Blender vs Remotion + three.js: three shots

Scene for the kit: `experimental/mromi_style/kit/src/videos/27_wrongway` (set.tsx, stage.ts, takes.ts, timeline.ts). Stills: `VIDEO=27_wrongway npx remotion still src/index.ts Preview <png> --frame=30|90|150`. Blender: `scenes/storyboard.py --res 540x960 --samples 16 --only shot_001,shot_006,shot_012`. Both 540x960 (9:16). Sheet: `blender_vs_remotion.jpg`.

## What is identical
- GLBs: storycar, loco, carriage2, crossing, exported fresh from Blender (`tools/export_hero.py`), placed at the film coordinates (kit = (x, z, -y), yaw the same).
- Cast: the kit's own characters (man = dad, youngwoman = Maya), same outfits and bodies as `tools/kit_cast.py`. Blender places cards dumped from that kit rig, so the faces are the same art.
- Track, road, crossing, car, people positions for shots 001 and 012; lamp target for 006.

## What is not identical (so this is not a pixel test)
- Camera: the kit solves framing from subject + size + angle (`K(...)`), it does not take a camera position. I read az / el / fov off the Blender cameras, but the solver chose its own distance. Wide (001) differs most: kit is a high three-quarter view with the car visible, Blender is a low view down the track. Interaction (012) and hero (006) are close in intent.
- World: Blender uses `world_v2` (terrain, instanced trees, grass, mountains, sky, haze, grade). The kit scene uses a flat meadow, 10 tree GLBs and a gradient sky. So backgrounds are not comparable.
- Light: Blender has sun + sky + cabin lights + signal-lamp point lights; the kit uses its Lite look. The GLB does not carry lights.
- Timing: one still per shot; no motion, no steam, no loco wheel animation in the kit (GLBs are static).

## Technical
| | Blender 4.2 (Cycles, 16 samples) | Remotion + three.js (Lite look) |
|---|---|---|
| time per 540x960 frame | about 40-60 s on 4 CPU cores | about 60 s per still including Chromium start, models and 300k grass blades; a video amortises that |
| animation | wheels, rods, steam, barrier, lamps all keyed | static GLBs only |
| volumetrics / haze / DOF | compositor haze, DOF, grade | simple fog and blur |
| shadows | soft sun shadows, contact shadows | sun shadow map |

## Visual quality (by eye, from the sheet)
- Wide: Blender reads as a finished scene (hills, depth, haze, mountains, glow on lamps). The kit frame is clean and the car is a readable blue form, but the world is thin and hazy.
- Interaction: both read at once: same two characters, same road, car at right. Blender has the richer background and longer shadows; the kit has stronger, cleaner card edges (it is the source of the cards) and a brighter car.
- Hero: both show the same hooded signal lamps. Blender's lens glows and has a point light; the kit's lens is a flat red shape without bloom.

## Verdict
No renderer wins overall. Blender gives the richer environment, light and animation for the same assets; the kit gives faster iteration and the native character rig. The evidence supports one claim only: with the same GLBs and cast, Blender shows more of the asset detail. A fair speed or quality ranking needs the kit scene to get a matching world and explicit cameras, which was not done.
