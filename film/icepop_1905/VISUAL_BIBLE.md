# VISUAL BIBLE: The Drink He Forgot

Year 1905 (edwardian_1900s), San Francisco Bay, California.

**Style:** cinematic_semi_realistic. historical reconstruction: believable period construction, painterly grade, cartoon characters kept as the one stylised layer.

**Palette:** #7a5a44, #4a4a48, #9a8a6a, #3a3a38

## 1. Core identity
- people are the studio cast cards: round head, thick ink line, cloth that takes light; the world around them is real 3D
- one key light per place, a visible source for it, soft bounce everywhere else, a contact shadow under everything that stands
- every surface has a picture, roughness and relief; glass is see-through and mirrors; leaves are single leaves; closed shapes have rounded edges
- three depths in every wide: something near, the subject, something far in haze
- vertical 9:16; face and hands clear of the caption band
- one idea per shot; the picture shows the word as it is said

Checked by: film3d/gate.py and a look at every frame

## 2. Character
- frank: cap and braces (flat cap, red hair)
- pop: suit (red hair, hat)
- son: shorts (dark hair)
- girl: dress (fair hair)
- hat or hair plus one colour tells each person apart at thumbnail size

Checked by: cast sheet, tools/contacts.py

## 3. World
- yard: a farmyard near the bay, afternoon
- night: the same yard at night
- morning: the same yard, cold early morning
- home: a parlour in 1923

Checked by: tools/qa_gates.py, film3d/gate.py

## 4. Object
- hero objects are modelled from a reference in twelve steps and seen from four sides before use
- moving parts are separate and pivot where the real ones do

Checked by: tools/asset_review.py

## 5. Materials
- period materials: brick, cast iron, cobblestone, wood, wool, brass
- wear where hands, feet and weather reach

Checked by: film3d/gate.py: plain, soft, tiled, glass

## 6. Lighting
- light per place: dawn, night, warm_afternoon, warm_interior
- sources that exist here: sun, gas lamp, early electric bulb (rare, urban), oil lamp
- places of another year (1923) use their own sources

Checked by: lighting.json

## 7. Cinematography
- wide for where, close for what matters, low for power or danger, over the shoulder for who faces whom
- neighbouring shots differ by size or by at least 30 degrees

Checked by: studio/style_rules.py, studio/craft.py lint

## 8. Animation
- every action has four parts: prepare, act, react, settle
- feet stay on the ground they stand on; a hand touches what it holds
- nobody freezes: breath, blink and weight shift while listening
- the camera moves for a reason named in the shot, and eases in and out

Checked by: tools/contacts.py, studio/craft.py MOTION

## 9. Genre and period
- cinematic_semi_realistic, edwardian_1900s
- grade: warm sepia-leaning, lifted blacks, low saturation (0.8), soft haze
- never: modern vehicles
- never: modern signage
- never: plastic objects
- never: LED lighting

Checked by: studio/period_db.py

## 10. Story
- the film is about: A boy forgets his drink on a freezing night and finds a treat in the morning.
- feeling at the end: earned

Checked by: studio/direction.py lint

