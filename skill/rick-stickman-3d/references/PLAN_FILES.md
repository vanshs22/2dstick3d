# Plan files

Every video is planned in five JSON files in `<videoDir>/plan/` before any scene code is written. Code generated from a plan is cheap to throw away; a plan is cheap to fix. A plan also lets `tools/plan_lint.mjs` catch a missing layer, a dead face or an unframed noun before a single frame renders.

Schemas (JSON Schema draft 2020-12) live in `templates/plan/*.schema.json`. They check shape only: required fields, types and enums. Cross-file rules belong to the lint (see the end). `templates/plan/selftest.py` checks the schemas and the five examples below.

Write the files in this order. Each one names things the next one uses.

1. `story.json`: what is said.
2. `world.json`: where it happens and what stands there.
3. `scenes.json`: which place, light and layers each scene uses.
4. `acting.json`: what each character does on which word.
5. `shots.json`: how the camera shows it.

## Word references

A word reference (`wordRef`) is either a word of the script or a time in seconds. Word matching is case-insensitive. `word#n` means the n-th occurrence (`the#2`). A bare string is always a word, even if it looks like a number (`"12"` is the word 12). Seconds must be JSON numbers (`12`, `0.5`). Punctuation is ignored when matching words.

## story.json

The `kit_story_lint.mjs` format plus `nouns` and an optional `kind`.

- `kind`: `story` (default) or `lookbook`. A lookbook has no narration, so the story lint is skipped. `true` and `invented` are then optional, and `length` may be any positive integer.
- `length`: integer seconds. For a story it must be 30, 45 or 60.
- `true`: string. The true fact the story stands on. Required for a story.
- `invented`: string. What is invented around the fact. Required for a story.
- `types`: object, beat id to one of HOOK, SETUP, DOUBT, ESCALATE, TURN, REVEAL or BUTTON.
- `nouns`: array of `{word: wordRef, object: world object id}`. Every noun the narration names that the viewer must see. Can be empty.

```json story
{"length": 30, "true": "Harbour lights were lit by hand until 1950.", "invented": "One keeper forgot.",
 "types": {"1": "HOOK", "2": "SETUP", "3": "TURN", "4": "BUTTON"},
 "nouns": [{"word": "lamp", "object": "lamp1"}]}
```

## world.json

`{places: {<id>: place}}`. A place has these fields:

- `origin`: `[x, z]` world position of the place.
- `kind`: string, such as harbour, street or desert.
- `objects`: array of objects, at least one.
- `landmark`: object id. The thing that tells the viewer where they are.

An object has `id`, `kind` and `p: [x, y, z]`. These fields are optional: `ry` (radians), `h` (height in m), `tint`, `text` and `seat`. The `kind` decides the rest:

- `model`: requires `model`, a Poly Haven name that must exist in `PH_H`. If `h` is omitted, the real size from `PH_H` is used.
- `model` must not carry `kit` or `props`, and `kit` must not carry `model`.
- `kit`: requires `kit` (Building, SeaReal, Bx, Pl or Scatter) and `props`. `props` holds that component's own props, for example `{s, c, pbr}` for a Bx.
- `ground`: requires `pbr` and `s: [w, d]`, exactly two numbers. `pbr` is one of road, walk, brick, plaster, wood, sand, cab, forest, karoo, beach, planks, curb or meadow.

`seat` is the seat-top height in m; the target is 0.40 to 0.50 (lint rule 6). It is required on any object a `seat` contact uses. `h` is the full height, not the seat height.

```json world
{"places": {"harbour": {"origin": [0, 0], "kind": "harbour", "landmark": "lamp1", "objects": [
  {"id": "quay", "kind": "ground", "pbr": "planks", "p": [0, 0, 0], "s": [12, 8]},
  {"id": "lamp1", "kind": "model", "model": "street_lamp_01", "p": [2, 0, 1]},
  {"id": "bench", "kind": "model", "model": "modular_street_seating", "p": [1, 0, 2], "ry": 1.57, "seat": 0.45}]}}}
```

## scenes.json

An array of scenes. Every field is required.

- `id`: string. Shots refer to it.
- `place`: a place id from world.json.
- `time`: day, golden, workshop or indoor (the kit's Tod).
- `weather`: string.
- `why`: non-empty string. What the scene does for the story.
- `layers`: `{fg, action, landmark}`. Each is an object id, and all three are required.
- `key_dir`: `[x, y, z]` sun offset, as the kit's `sunOff`.
- `warm`, `cool`: `#rrggbb` key and fill colours.
- `life`: array of strings. The small motions that keep the frame alive.
- `hero_prop`: an object id.

```json scenes
[{"id": "dusk", "place": "harbour", "time": "golden", "weather": "clear", "why": "the lamp is still dark",
  "layers": {"fg": "bench", "action": "quay", "landmark": "lamp1"}, "key_dir": [-4, 3, -2],
  "warm": "#ffb070", "cool": "#5070a0", "life": ["gulls", "water"], "hero_prop": "lamp1"}]
```

## acting.json

An array with one entry per character per beat. Every field is required. A cue list may be empty.

- `beat`: a beat id from story.json `types`.
- `who`: goldman, woman, grandma, youngman, youngwoman, shopper, shopper2, kid, magee, preacher, rancher or cop.
- `emotion`: string.
- `energy`: number from 0 to 1.
- `faces`: `[[wordRef, expr]]`. `expr` is one of neutral, happy, fake, sad, smirk, worried, surprised, closed, wink, angry, smug, tired, proud, rage, grin or shock.
- `gaze`: `[[wordRef, target]]`. The target is a character, an object id or `cam`.
- `pose`: `[[wordRef, act]]`. These acts exist: idle, walk, talk, push, point, cross, flex, shrug, slump, bounce, cheer, tired, tiredWalk, wink, lookSide, think, present, proud, eureka, pull and wave. These acts are being added to the engine: run, kneel, crouch, carry, lean, sit_chair, sit_ground and step_up. The schema and the lint accept them.
- `blocking`: `[[wordRef, target]]`. The target is an object id, a character id or `[x, z]`. Where the character stands, from that word on.
- `contacts`: `[{hand, object, from, to}]`. `hand` is left, right, both or seat. `seat` means the body sits on the object.

```json acting
[{"beat": "1", "who": "grandma", "emotion": "doubt", "energy": 0.3,
  "faces": [[0, "neutral"], ["lamp", "worried"]], "gaze": [[0, "lamp1"]], "pose": [[0, "sit_chair"]],
  "blocking": [[0, "bench"]], "contacts": [{"hand": "seat", "object": "bench", "from": 0, "to": "forgot"}]}]
```

## shots.json

An array of shots. This is the Task 2 `Shot` type plus `scene`, `transition` and `cut_word`.

Required fields: `name`, `scene`, `intent`, `sub`, `from`, `start`, `land`, `why`.

- `name`: string.
- `scene`: a scene id. Object ids in `sub` and `fg` resolve against that scene's place.
- `intent`: establish, tension, reveal, relation, follow, awe, shock, detail, calm or transition.
- `sub`: `who`, `arms:who`, `prop:name` or `pos:x,y,z,r`. Object ids may be joined with `+`.
- `from`: a size, one of ECU, CU, MCU, MS, FS, WS or EWS.
- `start`, `land`: wordRefs.
- `why`: a non-empty string. Why this shot, here.

Optional fields:

- `angle`: low, eye, high, ots or top. Omitted: the intent's default angle (see `CAMERA_DIRECTION.md`).
- `move`: push, pull, swing, track, crane_up, crane_down, tilt_up, zoom, macro_slide, drift or whip. Omitted: the intent's default move (see `CAMERA_DIRECTION.md`).
- `transition`: cut, dissolve4 or whip. How this shot enters. Omitted: `cut`.
- `cut_word`: a wordRef, where the cut happens. Omitted: the shot's start.
- `to`: a size.
- `side`: a number.
- `lens`: wide, normal, long or macro. Omitted: the intent's default lens (see `CAMERA_DIRECTION.md`).
- `hold`: seconds.
- `curve`: io, out, in, snap or lin.
- `amount`: a number from 0 to 1.
- `fg`: an object id.

Unknown fields are rejected.

```json shots
[{"name": "s1", "scene": "dusk", "intent": "establish", "sub": "prop:lamp1", "from": "WS", "to": "MS",
  "angle": "low", "move": "push", "start": 0, "land": "lamp", "why": "show the dark lamp first",
  "transition": "cut", "cut_word": "harbour", "fg": "bench"}]
```

## Lint rules (`tools/plan_lint.mjs <videoDir>`)

The lint fails, and names the rule, on any of these:

1. A required field is missing in any of the five files.
2. Unknown model: not in `PH_H`.
3. Unknown intent, act or expression.
4. A scene without all three layers (`fg`, `action`, `landmark`), or a layer id not found in its place.
5. A face gap over 1.0 s while the character is on screen. The gap counts from the character's first visible frame to its last, including the stretch from the last `faces` entry to the end of visibility. A visible character with no `faces` entry is a violation.
6. A seat contact on an object with no `seat`, or with a `seat` outside 0.40 to 0.50 m.
7. Noun rule: a noun from story.json `nouns` with no shot framing it within 3 frames of the word's start. A shot frames an object when the object id is in its `sub` or is its `fg`. Split `sub` on `+`, and strip a leading `who:`, `arms:`, `prop:` or `hand:` from each part before matching (`pos:` never matches). A shot is on screen from its cut (its start in the timeline, which is the previous shot's end) to the next cut. The frame rate is 30 fps, so 3 frames is 0.1 s.
8. A shot without `why`.

Dangling references also fail: a scene `place` missing from world, a shot `scene` missing from scenes, an acting `beat` missing from story `types`, or a word reference that is not in the script. A `kind: "lookbook"` story skips `kit_story_lint.mjs`.
