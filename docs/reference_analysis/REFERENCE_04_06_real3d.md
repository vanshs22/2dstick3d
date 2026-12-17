# Reference 04-06: real-3D train, car-on-tracks, scientist

Source clips (720x1280, 30 fps): train 54.2 s / 32 cuts / median shot 1.6 s; car 84.0 s / 22 cuts (shot 1 lasts 19.9 s); scientist 40.1 s, only 4 hard cuts found because it is dissolve-heavy.

Method: ffmpeg scene-cut contact sheets (REFERENCE_CONTACT_SHEETS/REF04..06) plus my own frame reading. rea-video (Apache-2.0) installed and run; its decompose runs started but the shot verdict files were not readable in this session, so no rea-video verdicts are claimed here. Only an early partial note: scientist shot 3 scored ai_video 47 percent and shot 4 cg_3d 45 percent.

## What the worlds contain (read from frames)
- Train: brass/green steam loco, red/cream carriage with number plate and interior, guard cab, station with brick wall and clock, ballast and sleepers, autumn trees on rolling hills, stone viaduct over a river, smoke plumes, shallow depth of field, motion blur.
- Car: blue hatchback, level crossing with red/blue train, beach with lifeguard hut, foam water, snow lake with ice cracks, rainy truss bridge, car interior POV, kitchen with newspaper.
- Scientist: free-fall tower with orange lattice and net, desk and bookshelf room, rainbow rug, sunset with lit sky.

## Shared rules for the skill
1. Build the set first (terrain, track, road, props), then colour, then depth and shadow, then sky, sun, haze, wind, air.
2. Hero vehicles are real-scale modelled assets with metal/brass/paint materials, not flat shapes.
3. Layered hills with aerial perspective, clouds, soft directional light, smoke, motes.
4. Characters stay the same round-head stickman design.

## Limits
Scene-cut detection misses dissolves. No full shot tables for the scientist clip.
