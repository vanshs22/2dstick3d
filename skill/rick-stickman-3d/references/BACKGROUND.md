# Backgrounds: making the 3D world read like the references

> Written for the old `stickworld/` engine. For a kit place use `PLACE_RECIPES.md` and `PLAN_FILES.md`; the ideas here are background only (`LEGACY_STICKWORLD.md`).

## What makes the reference sets look 3D (and what implements it)
| trait in the refs | how we do it | where |
|---|---|---|
| soft darkening where things meet (corners, under props, around feet) | GTAO contact-shadow pass, fed by OUR depth/normal prepass so characters darken the world around their real silhouette, never a rectangle | main.js `gtao.setGBuffer(nd…)` |
| surfaces shaped by ambient light, a sheen on edges | soft studio environment (RoomEnvironment PMREM) on every material, intensity 0.15-0.35 | main.js |
| bevelled set pieces that catch light | `box()` builds RoundedBoxGeometry (radius ≈ 8 % of the thinnest side, max 4 cm) | scenes/lib.js |
| painted texture detail | `tex()` kinds: `planks` (per-board tone, grain, knots, nails, butt joints, worn edge), `clap` (lap shadow), `brick`, `shingle`, `stone`, `grass` (blade strokes + mowing stripes); option `dirt` darkens the bottom | scenes/lib.js |
| black ink lines on set geometry (toon sets) | ink pass on depth jumps + creases; strength 1.0, width 2.0 for toon sets, 0.5 for near-photoreal ones | main.js inkPass |
| practical lights that glow | emissive props + real point lights; a lamp's glow must stay small (emissive ≈ 1.3) or it blooms into a blob | props3d.js |
| depth: blurred background, sharp subject | DOF pass focused on the subject, maxR 4-6 px for mediums | main.js dofPass |
| busy, believable places | real 3D props from props3d.js (buildings, cars, signs, trees, benches, lamps, fences, brooms, barrels, crates, mailboxes) and 3-6 dressing props per frame | sets/*.js |

## Rules learned while matching (each one was a real mistake)
1. **Buildings face the camera side of the street.** `building()` fronts point to -z. Rotate them so the fronts face where
   the cameras are, or the shot shows backs and roofs.
2. **The set is built around the framing.** The ref porch shows a wall band on one side, a ceiling in the top quarter and a
   street through the opening. Place walls and ceilings so the camera sees them, then fill the opening with lit facades.
3. **Indirect light colours surfaces.** At night a cool point light near the floor ("snow bounce") turns a porch ceiling
   blue-grey as in the ref. Without it the ceiling goes dark purple.
4. **Props never block the subject.** Dressing props (broom, post, barrel) live along walls and edges. After staging
   characters, re-check that no prop stands between the lens and a face. `SHOT ISSUE` catches characters inside props but
   not props in front of them, so look for that yourself.
5. **Texture scale and kind must match the surface.** Stone repeated on a lawn reads as tiles; use `grass`. Keep planks
   about 0.1-0.2 m wide and bricks about 0.2 m.
6. **Exposure last.** Tune lights for colour first, then set EXP so the mean luma lands within ±10 of the reference
   (`compare.py`).
7. **Every place is a set module** (`sets/<place>.js`) shared by all its shots, so continuity holds. Dress it for the
   whole film, including props later shots need.

## Match loop for a new place
1. Pick 1-3 reference frames of a similar place. Measure them with `compare.py` (luma, saturation, warmth, edges,
   DOF index, hue/sat histogram).
2. Build the set: structure (rounded boxes + painted textures), then facades/props from props3d, then practical lights,
   then indirect fills, then fog/sky.
3. Stage the camera to the reference framing (`stage()` for characters, horizon height for the camera).
4. Render, compare, fix the largest gap: layout, then colour, then brightness, then detail.
   Targets: hue/sat correlation ≥ 0.8, luma within ±10, edge density within 0.03.
