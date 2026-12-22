# VISUAL BIBLE: The Girl Who Read the Sea

Year 2004 (modern), Thailand.

**Style:** stylised_3d. default.

**Palette:** #5a6068, #8a8e92, #c4262a

## 1. Core identity
- people are the studio cast cards: round head, thick ink line, cloth that takes light; the world around them is real 3D
- one key light per place, a visible source for it, soft bounce everywhere else, a contact shadow under everything that stands
- every surface has a picture, roughness and relief; glass is see-through and mirrors; leaves are single leaves; closed shapes have rounded edges
- three depths in every wide: something near, the subject, something far in haze
- vertical 9:16; face and hands clear of the caption band
- one idea per shot; the picture shows the word as it is said

Checked by: film3d/gate.py and a look at every frame

## 2. Character
- girl: t-shirt (small, bright shirt)
- dad: hoodie (tall)
- mum: dress (sundress)
- guard: t-shirt (dark hair)
- guest: blazer (light hair)
- hat or hair plus one colour tells each person apart at thumbnail size

Checked by: cast sheet, tools/contacts.py

## 3. World
- beach: a holiday beach
- home: a school room

Checked by: tools/qa_gates.py, film3d/gate.py

## 4. Object
- hero objects are modelled from a reference in twelve steps and seen from four sides before use
- moving parts are separate and pivot where the real ones do

Checked by: tools/asset_review.py

## 5. Materials
- period materials: glass, steel, concrete, plastic, asphalt
- wear where hands, feet and weather reach

Checked by: film3d/gate.py: plain, soft, tiled, glass

## 6. Lighting
- light per place: bright_day, cool_interior
- sources that exist here: led, sodium, neon, daylight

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
- stylised_3d, modern
- grade: neutral, clean contrast

Checked by: studio/period_db.py

## 10. Story
- the film is about: A geography lesson clears a beach in time.
- feeling at the end: earned

Checked by: studio/direction.py lint

