# Cinematography: every shot has a purpose, a camera that serves it, and a check

Tool: `tools/camera_grammar.py` (pure python, no bpy). `SHOTS` gives, per shot type, the share of frame height the subject fills, the lens range, a height rule, a DOF default and what it is for.

| type | subject fills | lens mm | use it to |
|---|---|---|---|
| EWS / WS | 12 % / 30 % | 18–24 / 24–32 | show geography and scale; a tiny figure in a big place |
| MWS / MS | 50 % / 70 % | 30–40 / 35–50 | action, people at work, interaction |
| MCU / CU / ECU | 80 / 85 / 90 % | 45–110 | emotion, a reaction, a detail that carries the story (ECU: one object) |
| OTS, TWO | 60 %, 55 % | 40–55, 30–40 | dialogue and relationship |
| LOW, HIGH | 60 %, 40 % | 24–30, 24–32 | threat, power; map-like overview |
| POV | 60 % | 28–35 | what a character sees |

## Workflow
1. Write the shot's **purpose** first (one sentence: what the viewer learns or feels). A shot with no purpose is cut.
2. `camera_grammar.place(shot, subject_points, az, el, aspect=9/16, purpose=…, screen=(0.5, 0.5))` solves distance from lens, aspect and the subject box (corner-based fit, so oblique views do not crop). Output: loc, target, lens, fstop, focus point.
3. `camera_grammar.check(cam, subjects, faces, props, occluders)` returns findings: `partly_out`, `crop`, `face_too_big`, `behind_camera`, `occluded` (ray cast, glass ignored), `prop_unreadable`. A finding is fixed by changing the camera or the set, never by ignoring it.
4. `camera_grammar.variety(shots)` warns on two neighbouring shots with the same size and angle (jump-cut risk).
5. `camera_grammar.move(a, b, 'push'|'pull'|'arc'|'pan')` for movement between two solved cameras; `to_blender(cam)` builds the Blender camera (`sensor_fit` VERTICAL, 24.9 mm).

## Parameters that matter
- Portrait 9:16: horizontal field is only 56 % of the vertical one. Two people side by side need distance; inside a car that is impossible, so use a close-up per person or shoot through the windscreen from outside.
- Lens decides perspective, distance decides size. Wide lens + near = distortion and depth; long lens + far = compressed, flat. Faces: 45 mm or longer.
- DOF: CU/MCU at f/2.8–4 separates the subject; WS at f/8+ keeps geography readable. `qa_gates.camera` warns on a close-up at f/8+.
- Composition: subject on a third (`screen=(0.33, 0.55)`), eye line with space in front, horizon off centre, a foreground element only when it frames or adds depth (`occluded` flags a foreground that covers the subject).

## Same numbers in both renderers
`tools/spec_to_kit.py` turns `film/<id>/shots.json` into kit takes with explicit eye/aim, so three.js uses the camera Blender used.
