# Checker numbers for the three new videos, and the Blender repo assessment

Run with `ricks-clips-check` (measure.py + compare.py, no transcript). Full reports in `checker/`.

| Video | Checks inside the 10-reference range | Shots | Biggest differences |
|---|---|---|---|
| 1 Time Test, 40 s | 18 of 24 | 19 | 28.5 shots/min (ref 10.7-21.6), zoom 20 %/s (ref 5-16), brighter (145 Y') |
| 2 Car on Tracks, 84 s | 19 of 24 | 29 | loudness range 4.9 LU (ref 1.6-3.5), brighter, lifted shadows |
| 3 Trains, 54 s | 17 of 24 | 33 | dissolves 0.79 s (ref 0.21-0.38), 36.6 shots/min, steady in-shot brightness |

Reading: the three new videos themselves fall outside the old 10-video range on pace, dissolve length and brightness.
So the old range is narrow. Widen the reference set with these three before judging our output against it.
Our Final A scored 22 of 24 (Kiro's number); the checker cannot see drawing, sets or effects, so that is not "reference quality".
The numbers say nothing about character scale, lettered signs or effects. Those are judged by eye.

## Blender repositories (README read only, nothing installed or run)
| Repo | Finding | Use |
|---|---|---|
| ahujasid/blender-mcp (the user's link says mcp-for-blender; the repo is blender-mcp) | Addon opens a socket in a live Blender, no authentication, can run any Python (safe mode optional). Poly Haven and Sketchfab import. | Interactive look-dev only. Not on the headless GPU box. |
| EL4CTEO/blender-skills (MIT) | 28 skills, 45 headless tools, written for Blender 5.2 LTS and 5.3. | Version clash with our bpy 4.2. Test on 5.x first; copy ideas for camera framing and asset QA only. |
| arjun988/blender-skills (MIT) | 95 skills as `.claude/skills` folders, with a director skill that routes to sub-skills. | Borrow cartoon, camera and set-dressing skills only. |
Not verified: skill contents beyond the READMEs, tool counts, any claim of quality.
