---
name: historical-research
description: Find, grade and record what is known about a period, event or object, and stop anachronisms. Use for any film set in the past.
---

# Historical research

The period gate only knows what is in the tables, so new object kinds need an era window.

Code: `studio/period_db.py`, `studio/research.py`, `studio/qa_visual.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Open at least two independent sources per key claim. Write down where they disagree.
2. Give each fact `verified`, `disputed`, `uncertain` or `reconstruction` plus an uncertainty note.
3. List what the film invents in `reconstructions`.
4. Add an era window in `period_db.ERA_KINDS` for every new asset kind.
5. Run the check. `ANACHRONISM` blocks the film, `UNCLASSIFIED` means a missing window.

## Example

Input:

```
dict(id='blade', status='disputed', uncertainty='axe, sabre or knife depending on the source', ...)
```

Output: `film/<id>/research.json`, `period.json` and `period_review.md`.

## Known failures and the fix

- A scene from another year inside the film: set `year` on the location and on the role.
- A famous legend repeated everywhere can still have one origin: follow the citations.

## Quality standard

- Disputed claims are softened in the narration.
- Each reference is a URL that was opened.

## Test

```
python3 studio/studio.py check ../../film/otis_1854
```
