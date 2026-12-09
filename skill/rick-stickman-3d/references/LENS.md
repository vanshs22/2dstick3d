# Lens, handheld and shot types (kit `camera/direct.ts`, `camera/handheld.ts`)

All optional fields of a shot in `shots.json`. Old plans work unchanged: `lens` maps to a focal length.

| field | meaning |
|---|---|
| `focal` | 18, 24, 35, 50, 85 or 100 mm. Wins over `lens`. |
| `lens` (old) | wide = 24, normal = 35, long = 85, macro = 100 mm |
| `fstop` | 1-22, default 2.8 |
| `focus` | metres (real), or a subject id. Default: the framed subject. |
| `pull` | `{to, at_word or at_s, dur}`: the focus moves to `to` (metres or subject id) over `dur` s |
| `rig` | `"handheld"` |
| `type` | `ots`, `insert` (own solver), `two`, `single`, `pov`, `wide` (aliases) |

## Field of view
The frame is 9:16 portrait: a Super35 body (24.9 x 18.7 mm) turned on its side. The 24.9 mm long side is the vertical axis (three.js `fov` is vertical) and the width is cropped to 9:16.
`vfov = 2 atan(24.9 / (2 f))`: 18 mm 69.3, 24 mm 54.8, 35 mm 39.2, 50 mm 28.0, 85 mm 16.7, 100 mm 14.2 degrees.
(Old table: wide 56, normal 40, long 26, macro 21. `long` and `macro` are now narrower, so those shots sit further from the subject.)

## Depth of field
Thin lens, focus distance `s`, aperture `N`. Blur disc on the sensor for an object at distance `d`: `c = f^2 / (N (s - f)) * |d - s| / d`.
At infinity: `c_inf = f^2 / (N (s - f))`. Pixels: the 1080x1920 frame is 24.9 mm tall, so 1 mm = 1920 / 24.9 = 77.1 px. The shader (`LensBlur`) wants the disc RADIUS at infinity, so
`cInf_px = 0.5 * c_inf * 77.1`, and it applies `(1 - focus / d)` per pixel itself. Distances: kit units / 0.6 = real metres (`RS`). The focal length is read back from the live fov each frame, so zooms change the blur too.
`Video.tsx` Post multiplies cInf by `LOOK_DOF.cInfScale` (0.47) and the scene `depth`. Numbers below are before that scale.

Worked numbers:
1. 50 mm, f/2.8, subject 2 m: `c_inf = 2500 / (2.8 * 1950) = 0.458 mm = 35.3 px` disc, **17.7 px radius** (8.3 after the 0.47 scale; about the old MS value). A wall 6 m away: 17.7 * (1 - 2/6) = 11.8 px.
2. 24 mm, f/8, subject 3 m: `576 / (8 * 2976) = 0.0242 mm = 1.9 px`, **0.93 px radius** (0.44 after scale): everything sharp.
3. 85 mm, f/2.8, subject 3 m: `7225 / (2.8 * 2915) = 0.885 mm`, **34 px radius** (16 after scale; the shader clamps at 18). Long lens at f/2.8 is very soft behind the subject.

The camera solver keeps the subject's size, so a longer lens moves the camera back. `s.dof` (hand-written takes) still overrides the physical value.

## Handheld (`rig:"handheld"`)
`handheld(frame, seed, ease)` is a pure function of the frame, so chunked renders match. Each axis is three sines (0.7, 1.9, 4.3 Hz, weights 0.6 / 0.3 / 0.1, phases from the shot name). Peak rotation 1.2 deg (yaw 0.8, pitch 0.8, roll 0.4 amplitudes), peak translation 3 cm (2, 2, 1). Amplitude ramps 0 to 1 over the shot's first 6 frames. It is added to `camAt`'s position and look target, so renders and gates see the same camera.
`camAt(...).steady` holds the camera without shake (only on handheld shots). Motion gates that measure speed (LANDING, STILL) should read `steady`, because shake keeps the camera "moving" after the land word.

## Shot types
- `ots`: needs `fg` (id of the near person) and `sub` (the person looked at). Camera behind `fg` on the line fg to subject, default 85 mm, el 6. The subject sits on the far side of the frame (rect shifted 0.3 NDC); the camera backs off to at least 0.45 units behind `fg` (a longer lens keeps the subject size), then swings sideways until `fg`'s card shows only its inner edge, in the near 25 % of the width. `fg` is out of focus by the thin lens. `side` < 0 puts the shoulder on the right. Set `view:"back"` on `fg` in the staging, or the card shows its face. Falls back to a normal framing in beats where `fg` is not on stage.
- `insert`: 100 mm f/2.8, `sub` must be `prop:name`. Use `from: "CU"` or `"ECU"`; the solver frames the prop's box.
- `wide`, `pov`: 24 mm default. `two`, `single`: no change (the number of people in `sub` decides). Size and angle come from `from`, `to` and `angle`.
