---
name: story-writing
description: Turn a topic into a short narrated script with a hook, cited facts and word timings. Use at the start of every film.
---

# Story writing

A film module holds BRIEF, SCRIPT and BEATS. The engine rejects a script with filler, generic openers or uncited numbers.

Code: `studio/story_intel.py`, `studio/studio.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Collect facts first (skill `historical-research`). Give each an id, a status and a source.
2. Write one sentence per line. Tag it `{f:id}` for a fact or `{r}` for a reconstruction.
3. Open with the strange act already under way. No greeting, no question to the viewer.
4. Aim for 3.5 to 3.9 words per second over the film; set `voice=dict(wpm=...)`. Timings stay estimates until a voice is recorded.
5. Plant one object early and pay it off at the end.

## Example

Input:

```
SCRIPT = ['In 1854, a man stood high above a New York crowd and ordered his own rope cut.{f:demo}{f:cut}', ...]
```

Output: `film/otis_1854/story.json` with word timings and the chosen hook.

## Known failures and the fix

- `line N: fact X is disputed`: hedge the line or change what it claims.
- A long middle: a line that no picture can show should go.

## Quality standard

- Every number cites a fact.
- Nothing in the text that the picture could say alone.

## Test

```
python3 studio/studio.py build film_spec/otis_1854/make_story.py
```
