# Lighting and colour direction

Tool: `tools/lighting_rigs.py`. `RIGS` = 12 setups, each with key / fill / rim / ambient / exposure / haze / grade: `bright_day`, `warm_afternoon`, `golden_hour`, `autumn`, `overcast`, `rain`, `night`, `sunset`, `dawn`, `warm_interior`, `cool_interior`, `dramatic_interior`.
- `apply(sc, name, subject, cam, room, key_scale, sun_on)`: key placed relative to the camera (`key_dir(cam, subject, az_rel, el)`), so the subject is lit from the camera side. Exterior = Nishita sky + sun + area fill/rim; interior = area key at the window wall + fill + rim + practical, mist pass on.
- `grade(sc, name, haze_scale, sat_mul, warm_shift)`: compositor grade per rig. `grade_toward(name, ref)` nudges sat/warm toward a reference by at most ±25 %.
- `face_readable(sc, cam_obj, face_pts)` and `qa_gates.light`: a face with no ray to the key is a fail.

| use | rig | why |
|---|---|---|
| neutral story daylight | `bright_day` | readable, low drama |
| warm nostalgic exterior | `warm_afternoon`, `golden_hour` | low sun, long shadows, warm key vs cool fill |
| threat, grey | `overcast`, `rain` | no hard shadow, low contrast, desaturated |
| night | `night` | cool ambient, warm practicals only |
| interior day / evening / tension | `cool_interior` / `warm_interior` / `dramatic_interior` | window key, practical, hard rim |

## Diagnosing a saturation / warmth mismatch (never one global cut)
`tools/grade_diagnosis.py` renders the same camera with one stage neutralised at a time (grade off, sun white, sky neutral, all materials ×0.6 saturation, vegetation only ×0.6) and prints the change in saturation and warm share. The stage that moves the number toward the reference is the one to fix: material hues, vegetation palette (`lighting_rigs` / `tree(leaf=…)`), sun colour in the rig, or the grade. Results for wrong_way are in `docs/SKILL_VALIDATION_REPORT.md`.

## Visual pipeline test
`python3 scenes/validate_scenes.py` renders six scenes through rig + grade; `qa_gates.image` reports clipping, flatness and palette numbers; read the sheet, not only the numbers.
