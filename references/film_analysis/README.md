# Reference film analysis

Three films, studied at 10 fps. `setups.psv` is written by a person after viewing every sheet; everything numeric is measured by `skill/rick-stickman-blender/studio/film_analysis.py` and `film_audio.py`.

| Film | Length | Edits | Framings | Median framing | Words/s |
|---|---|---|---|---|---|
| train | 54 s | 33 | 33 | 1.60 s | 3.89 |
| car | 84 s | 23 | 48 | 1.56 s | 3.65 |
| scientist | 40 s | 9 | 24 | 1.55 s | 3.62 |

`STYLE_RULES.json` holds the rules that the studio uses; each points to crops in `reference_crops/`.

This replaces `docs/reference_analysis/reference_db.json` for the car and scientist films: that file merged framings and mislabelled scientist shots 3, 4, 6 and 7. Lens is given as a class because focal length cannot be recovered from a finished frame. Sound was measured, not heard.

Redo for a new film: `film_analysis.py sheets`, view every sheet, write `setups.psv` and `crops.psv`, then `film_analysis.py build` and `film_audio.py`.
