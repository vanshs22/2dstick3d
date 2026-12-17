# Environment bible

## loc_crossing_4417: rural railway crossing, late autumn afternoon

**Layout** (metres, z up; source of truth `film/stalled_crossing/locations.json`):
- **Track:** single line along +X at y = 0. Ballast bed 3.8 m wide, sleepers every 0.6 m, standard gauge 1.435 m, rail heads at z = 0.40. The train travels +X.
- **Road:** two-lane country road along Y, 7 m wide. The asphalt surface is at z = 0.395, flush with the rail heads (a real crossing panel). It has dashed centre lines and stop lines with painted X markings.
- **Crossing equipment** (`rail_assets.crossing`):
  - two barrier pedestals with motor housing at (4.4, −4.2) and (−4.4, 4.2); the arms swing on their shaft, with three lamps each and a counterweight
  - two signal posts (crossbuck, twin red lamps with hoods on a black backboard, bell)
  - a blue Emergency Notification System sign on the train-side verge at (−5.1, −5.6) reading "EMERGENCY OR STALLED CAR? / CALL 1-800-555-0199 / CROSSING ID 744 417K" (a fictional 555 number)
- **Land:** flat corridor ±14 m around the line, rolling hills beyond, far ridges, 90 autumn trees and 9k grass blades (`world_real.build('autumn')`).
- **Sky and light:** one sun (azimuth −130°, elevation 32°), warm key, cool sky fill, haze, Filmic High Contrast, exposure −0.75. The same sun is used in every shot for continuity.

## Art direction

- **Palette:**
  - car blue `#2f62b0`
  - loco green `#1f5a3a` with red wheels and brass
  - crossing red/white
  - ENS blue `#1f4fa8`
  - grass a muted yellow-green (not saturated lawn green)
  - asphalt `#3d3d41`
- **Avoid:** oversaturated grass, washed-out haze over the subject, flat grey.
- **Depth:** foreground (grass, posts), midground (cast, car), background (trees, hills, ridges), with haze increasing with distance.

## Known gaps (also in storyboard_qa.md)

- Grass is scattered in patches with bare lanes between them. It reads as rows of spikes in wide shots.
- Trees are sparse near the crossing because the corridor keeps them away from the line.
- High wide shots show a lot of empty sky.
