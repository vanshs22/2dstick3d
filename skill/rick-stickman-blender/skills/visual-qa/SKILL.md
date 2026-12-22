---
name: visual-qa
description: Look at every shot, compare it with the reference rules, and trace each fault to the shared system that caused it. Use before anything is called done.
---

# Visual qa

Numbers find some faults. Only looking finds the rest, so `LOOK` is never counted as a pass.

Code: `../rick-stickman-3d/film3d/gate.py`, `studio/final_check.py`, `studio/sheets.py`, `studio/style_rules.py`, `tools/contacts.py`, `tools/qa_gates.py`, `studio/qa_visual.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Run `gate.py` on the export before any picture is drawn: it looks through each lens for glass that is not glass, flat leaves, plain or soft surfaces, black areas, floating and hidden things.
2. Render every shot and make the contact sheet. Run `style_rules.py` with the render folder, then `CONTACT_FAIL` and the period check.
3. Look at each frame: who, what, where, is it readable at phone size?
4. Write faults with their root system. Fix the system, then render again.
5. Run `final_check.py`: voice, sound, animatic, the Rick's Clips numbers, and the timeline for the viewer panel (`../rick-stickman-3d/references/VIEWER_PANEL.md`).
6. Record Implemented, Tested, Looked at, Not done in `docs/STUDIO_STATUS.md`.

## Example

Input:

```
python3 studio/style_rules.py ../../film/otis_1854 render_root
```

Output: PASS, FAIL or LOOK per rule in `style_check.json`.

## Known failures and the fix

- A check that passes with no data: it must say LOOK.
- A pretty frame that does not show the line: it fails.

## Quality standard

- Every shot was opened, not only the sheet.
- No claim without a picture or a test.

## Test

```
python3 tests/test_studio.py
```
