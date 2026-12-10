# Light rig v6 (final tier)

REALISM_PLAN section 1 items 3, 4, 11, 12. Code: `engine/render/Video.tsx` (`Lights`), `engine/look/scene.ts`, `engine/look/look.ts` (`NEWRIG`, `LOOK_RIG`), `engine/look/probe.ts`, `engine/set/props.tsx` (`Practical`), `engine/set/world.tsx`.

## When it applies
`NEWRIG` = `LOOK_TIER=final` and a story with scene kinds (`SCENES`) and not `exp=oldrig`. Preview (gates, review stills, drafts) and stories without `SCENES` keep the previous rig exactly (`SceneKind.env0` is the previous `environmentIntensity`). A/B flags: `oldrig` (everything old), `noprobe`, `nopshadow`, `probe=<x>` (probe intensity, 0 = baked but off), `envx=<x>` (scales `env`), `win=<x>` (scales window luminance).

## What the rig is
| Part | Exterior kinds | Interior kinds (`interior: true`: office_day, warm_interior, dusk_window) |
|---|---|---|
| Key | directional sun, direction = brightest pixel of the HDRI (`hdriSun`, cached per HDRI, lifted to >= 10 deg), shadow map 4096 (2048 preview) | one `RectAreaLight` per world object `Bx` whose id contains `window` (placed on the pane, facing the room, size of the pane, luminance `win`). No sun: the ceiling would block it. three has no shadows for RectAreaLight |
| Fill | environment only (`env`). No ambient, no hemisphere light | environment (`env`) + baked LightProbe (diffuse GI) |
| Rim | directional, opposite azimuth of the key, 27 deg up, kind colour `rim`/`rimI` | none (an unshadowed directional would shine through the ceiling) |
| Practicals | the world's `Practical` objects are point lights; each casts a 1024 shadow map (none in preview). A `*window*` Practical is dropped in interiors (the rect replaces it) and has no shadow elsewhere (it sits behind the wall) | same |
| Accent | `accentI` point light for exteriors (night lamps) | dropped (world Practicals replace it) |

`hdriSun` caveat: the brightest pixel of a flat sky (`dusksky`) or a sun below the horizon (`sunset`, 3 deg) has no real direction; the elevation clamp keeps shadows usable.

## LightProbe (interiors)
`probe.ts`: a 64 px half-float cube rendered from the place's centre (mean x/z of its objects, y 1.5), projected to SH by `LightProbeGenerator.fromCubeRenderTarget`, added to the scene with intensity 0.6. One probe per (place, scene kind), baked on first use; the frame is held (`delayRender`) until it exists, and until then the unblended kind is lit, so the bake does not depend on where a render chunk starts or on a kind blend. Characters and FX are hidden while baking (group `dyn` in `Inner`). Carried objects (`HELD`) and animated extras are not hidden: keep them out of the set centre if the probe matters.

## Exposure (re-do after changing a kind)
`bash tools/lighttest.sh <outdir> [kind...]` renders one still per kind with the old and the new rig and prints the mean luma ratio (target 0.85 to 1.15). Interiors use the kitchen of 19_dishwasher, exteriors the street of 20_millends, both with the `day` time of day. Set `RES=720`. A kind used with another time of day (golden beat of 22_noon_cannon) can differ by a few more percent because the old rig's fill came from `LOOK_LIGHT[tod]`; the new rig does not read it.

Measured ratios (new / old mean luma, HEAD post chain): office_day 1.04, warm_interior 1.02, dusk_window 0.98, sunny_day 1.05, golden_hour 1.0 (lighttest), overcast 1.07, harsh_noon 1.09, night_city 1.00, dusk_outdoor 1.09, forest_dusk 1.04, forest_lantern 1.01, tense_dark 1.02.

## Known limits
- A new kind needs `env`, `env0`, and for interiors `interior: true` + `win`.
- Window lights need a `Bx` with `window` in its id and a thin axis (x or z). A place without one is lit by practicals, env and probe only.
- Point-light shadows cost 6 passes each: a place with many Practicals gets slow (and runs into the 16-sampler limit around 8 shadowed lights).
- The set can still be missing from a still captured right after the holds clear (`SetBefore` advances 300 ms after the models load); the probe hold hides this in interiors, exteriors rely on the old timing.
