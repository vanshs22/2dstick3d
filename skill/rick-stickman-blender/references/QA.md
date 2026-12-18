# QA gates: staged previews, automatic checks, a report that says why and how to fix

`tools/qa_gates.py`, class `Gate`. Every finding has stage, gate, severity (fail / warn / info), **why** (the measured number) and **fix** (the action, from the `FIX` table). A stage passes when it has no fail. Reports: `Gate.report(out_dir, stem)` writes `<stem>.json` and `<stem>.md`.

| stage | method | gates (fail unless noted) |
|---|---|---|
| environment | `environment(ground_z, roots)` | `floating` (6 cm above support), `buried` (warn, 12 cm), `z_fight` (coplanar overlapping faces between objects, true face overlap), `scale` |
| asset | `asset(root, expect)` via `assets_lib.check` | size vs nominal, origin on ground, zero-area faces, material regions |
| character | `character(name, pos, height, ground, seat_z)` | `floating`, `scale` (0.9–2.1 m) |
| camera | `camera(cam, cam_obj, subjects, faces, props)` via `camera_grammar.check` | `partly_out`, `crop`, `face_too_big`, `behind_camera`, `occluded` (ray cast, glass and own card ignored), `prop_unreadable`, `dof_deep` (warn) |
| light | `light(cam_obj, face_pts)` | `face_dark` (ray to the key light from each face point) |
| image | `image(path, expect)` | `clip_hi`, `clip_lo`, `flat`, `empty_region` (blocks with no gradient and no colour variation, sky exempt in the top 40 % of outdoor frames), palette numbers (sat, warm) |
| glb | `glb(path, expect_size)` | triangle budget, scale, origin, materials survive the export |

## Staged previews (cheap to expensive)
1. Build the scene, run `environment` (no render). 2. Render 270×480 at 6–12 samples, run camera + image gates. 3. Fix, repeat. 4. Only then render at the final size. `scenes/validate_scenes.py --res 360x640 --samples 12` does steps 1–2 for every spec.

## Automatic fixes
`fix_zfight(roots)` offsets the smaller object of each coplanar pair by 3 mm (verified on the story car: 78 pairs → 0). Camera findings are fixed by changing the camera (`camera_grammar.place`), not by hand-tuning numbers.

## Visual pass
Numbers do not pass a shot alone. After the gates, open the frames and the labelled contact sheet (`scenes/sheet.py out.jpg --cols N --cell W path:label …`) and write one line per shot: what reads, what does not. `docs/SKILL_VALIDATION_REPORT.md` keeps those lines next to the gate results.

## Thresholds (`T`)
floating 0.06 m, buried 0.12 m, empty block 0.012 gradient, empty fraction 0.30, clip_hi 4 %, clip_lo 30 %, flat std 0.085, face luminance 0.18–0.88, face height 0.04–0.55 of the frame. They are measured at 360×640: denoising flattens grass, so the empty gate is a floor, not a proof of richness; look at the frame.
