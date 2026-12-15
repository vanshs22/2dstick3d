# Plan files

Paths: `SK` = `skill/rick-stickman-3d` (plan tools: `SK/tools/plan_lint.mjs`, `plan_build.mjs`, `new_video.sh`), `K` = `experimental/mromi_style/kit` (engine, gates: `K/tools/gate.sh`). Two different `tools/` folders; run from the repo root. The whole sequence is the KIT-VIDEO QUICKSTART in `SKILL.md`.

Every video is planned in five JSON files in `<videoDir>/plan/` (`K/src/videos/<id>/plan/`; plus an optional `cards.json`) before any scene code is written. Code generated from a plan is cheap to throw away; a plan is cheap to fix. A plan also lets `SK/tools/plan_lint.mjs` catch a missing layer, a dead face or an unframed noun before a single frame renders.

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

What is said and why it works: `length`, `true`, `invented`, `types`, `nouns`, the `hook`/`turn`/`joke` that `story_lint.mjs` checks, `waivers`, and an optional `kind`.

- `kind`: `story` (default) or `lookbook`. A lookbook has no narration and no performance, so the story lint and the `face_gap` rule are skipped. `true` and `invented` are then optional, and `length` may be any positive integer.
- `length`: integer seconds. 30 by default; 45 to 65 is allowed (the ten references run 39-67 s, median 61 s). Words per second must land 3.3-3.9 (gate PACE; references 3.4-3.8), so a 30 s story needs about 105 words and a 60 s story about 215.
- `joins`: `dissolve4` (default) or `cut`. The default join between shots: a 6-frame dissolve at every cut (113 of 154 reference joins are dissolves). A shot's own `transition` (`cut` for a shock or a hard reveal, `whip`) overrides it.
- `true`: string. The true fact the story stands on. Required for a story.
- `invented`: string. What is invented around the fact. Required for a story.
- `types`: object, beat id to one of HOOK, SETUP, DOUBT, ESCALATE, TURN, REVEAL or BUTTON.
- `nouns`: array of `{word: wordRef, object: world object id}`. Every noun the narration names that the viewer must see. Can be empty.
- `hook {picture, line}`, `turn {beat}`, `joke {setup, payoff}`: required by `story_lint.mjs` (run by plan_lint). `picture` is what is visibly odd in the first 1.5 s; `line` is the first spoken line (12 words or fewer, no year and no capitalised name in its first 3 words); `turn.beat` is the id of the beat typed TURN; `joke.setup` and `joke.payoff` are SHOT NAMES whose cuts are at least 4 s apart (renaming or splitting a shot breaks them). Each scene in `scenes.json` also needs `want`, `obstacle`, `change`.
- `waivers`: array of `{key, kind, rule?, why}` copied into the generated `solids.ts` `GATE_WAIVERS`; `kind: "LINT"` waives a lint rule, any other kind a gate (`why` required). Re-run `plan_build` after editing it (`gate.sh` does when the plan is newer than `set.tsx`). Waivers record real exceptions; they are not a way to pass.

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

An object has `id`, `kind` and `p: [x, y, z]` (kit units: the rig is about 1 m tall). Models can set `hero` (head heights, longest side: **hero scale**, the references draw a hand/table prop about 1 head tall; overrides `h`; gate PROPSCALE checks every prop an insert shows) and `vis` (`[[t0, t1], ...]` seconds when it is drawn). Effects are kit objects (`engine/set/effects.tsx`): `Glint` (twinkling HDR star: `size`, `period`, `phase`, `on`, `gain`) and `Burst` (`kind` spark / puff / drop, `at` seconds, `every`, `n`, `scale`); give them `on: "air"`. These fields are optional: `ry` (radians), `h` (real height in m; the kit scales it by RS), `why` (the reason for an `h` that is not the real size), `tint`, `text`, `seat`, `shade` (0-1, shadow-side darkness of a model) and `wind` (sway amount of a model). The `kind` decides the rest:

- `model`: requires `model`, a Poly Haven name that must exist in `PH_H`. If `h` is omitted, the real size from `PH_H` is used. `PH_H` is measured from each model's own mesh (`tools/ph_dims.py` in the kit).
- `model` must not carry `kit` or `props`, and `kit` must not carry `model`.
- `kit`: requires `kit` and `props`. `props` holds that component's own props, for example `{s, c, pbr}` for a Bx. The kits:
  - Set pieces: Building (`{kit, floors, ground, upper, lit}`; `lit` 0-1 = share of windows glowing at night), SeaReal, Bx (`p` = centre), Pl, Scatter, Cyl (`p` = bottom).
  - Built story props (`set/props.tsx`, `p` = bottom centre unless noted): Pouch (`{h}`: a tied cloth tea bag with a tag), Teacup (`{r, h, bagAt}`: porcelain cup of tea on a saucer; from `bagAt` seconds a pouch sits in the tea), Sign (`{s: [w, h], text, glow}`, `p` = centre, hung on a wall), Shelves (`{s: [w, h, d], n}`: a shelf unit full of tins), ShopFront (`{s: [w, h], name, lit}`: display window, door, awning and name board, facing +z).
  - More built props (kit units come from real metres): Car (`{style: old|modern, c}`, nose +z at ry 0; the old style is an open 1890s cockpit, the bench centre is the origin, give it `seat`), Stove, Pot (`pan`, `oil`), Plate (`r, n, fries, vis`), Tin (`r, pie, vis`: a pie tin or a coin), CoffeePot (`r, fill`), Monitor (`s, fill`: draws the Trojan Room pot picture), Cam (`w`: a small video camera, lens +z), Spuds (`n, spread, k`), Shaker, Ticket (`w, h, text[3], vis`: a slip held by a `both` contact). `vis` = the seconds the object exists.
  - `path` on any object: `[[t, x, z], ...]` (seconds, place-local, at least 2 keys; linear, ry follows the direction; the object's `ry` is overridden by its heading). A person with a `seat` contact on a moving object rides it and the SEAT gate follows it. The camera's `prop:<id>` box (`engine/plan/plan.ts` propsOf) uses the object's static `p`, and the logs of 20_millends and 22_noon_cannon report NOUNVIS, SETBLOCK and DRESS doing the same: set `p` to where the object rests when it is on screen, not where it is parked. To park a thrown or flying object out of sight, add a key far off the lawn; give it `"on": "air"` (no SUPPORT check). A `path` object cannot be carried (the path wins), so a thing that appears and is then carried needs two objects. Only `Tin`, `Plate` and `Ticket` have `vis`; models do not.
  - A noun that is a bare `Bx` fails `bare_prop`: use a kit prop (Cam for a camera, Ticket for a slip, Tin for a coin or disc).
  - A story noun's object must be a model or a built prop, never a bare Bx, Cyl or Pl (lint rule bare_prop): a white cube does not read as a silk bag.
- `kit`: the object's `p` is passed as the component's `p` (SeaReal gets the frame `f` instead).
- `ground`: requires `pbr` and `s: [w, d]`, exactly two numbers. `rep` sets the texture repeat and `tint` the colour. `pbr` is one of road, walk, brick, plaster, wood, sand, cab, forest, karoo, beach, planks, curb or meadow.

`on` names the object this one rests on (a cup `on` the table, a bag `on` the crate; `"wall"` for a sign or window hung on a wall). Every object whose bottom is above the floor needs it: the SUPPORT gate checks that the bottom sits on that object's top (+-2 cm) and that its centre is inside that object's footprint.

An interior place (its `kind` contains interior, inside or room) is filmed from inside: every shot's camera must stand over one of the place's `ground` objects (gate CAMROOM), and no set object may hide a face on screen (gate SETBLOCK, a ray from the camera to each head against every object's box). Build back and side walls and leave the side toward the camera open. Size the floor for the widest shot: start from the room size of the recipe in `PLACE_RECIPES.md` and widen it with `--room` only when CAMROOM names the shot (`bash K/tools/cams.sh <video>` prints every camera and the floor extents).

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
- `setPieces`: 3 different object ids of the scene's place that define it (not ground, not Scatter). `sign`: the id of its one piece of legible lettering (a `Sign` kit, or an object with `text`). Optional until any scene sets one; then every scene needs both (lint `setpieces`; before that a LINT WARN).

```json scenes
[{"id": "dusk", "place": "harbour", "time": "golden", "weather": "clear", "why": "the lamp is still dark",
  "layers": {"fg": "bench", "action": "quay", "landmark": "lamp1"}, "key_dir": [-4, 3, -2],
  "warm": "#ffb070", "cool": "#5070a0", "life": ["gulls", "water"], "hero_prop": "lamp1"}]
```

## acting.json

An array with one entry per character per beat. Every field is required. A cue list may be empty.

- `beat`: a beat id from story.json `types`.
- `who`: goldman, woman, grandma, youngman, youngwoman, shopper, shopper2, kid, magee, preacher, rancher or cop.
- `era`, `outfit`, `body` (optional): who the person is: wardrobe era, outfit name, and `{height, torso, head, nose, ears, hair, skin}`. `CHARACTERS.md` has the ranges and the outfits. The same values on every row of a character.
- `emotion`: string.
- `energy`: number from 0 to 1.
- `faces`: `[[wordRef, expr]]`. `expr` is one of neutral, happy, fake, sad, smirk, worried, surprised, closed, wink, angry, smug, tired, proud, rage, grin or shock.
- `gaze`: `[[wordRef, target]]`. The target is a character, an object id or `cam`.
- `pose`: `[[wordRef, act]]`. These acts exist: idle, walk, talk, push, point, cross, flex, shrug, slump, bounce, cheer, tired, tiredWalk, wink, lookSide, think, present, proud, eureka, pull and wave. These acts are being added to the engine: run, kneel, crouch, carry, lean, sit_chair, sit_desk, sit_lean_back, sit_side, sit_ground and step_up. The schema and the lint accept them.
- `blocking`: `[[wordRef, target]]`. The target is an object id, a character id or `[x, z]`. Where the character stands, from that word on.
  A key belongs to the place on screen at its word. A character is drawn only while the place on screen is the place of their latest key, so someone waiting in the shop is not drawn in the street outside: give them their first shop key at the first shop shot. A seat key puts the hips on the seat's front edge, turned with the chair (`ry`): turn a chair toward the camera when the SEAT gate says the seat hides the legs.
  A carry (`both` contact) puts the object on the carrier's hands as drawn; the CARRY gate checks it from the shot camera.
- `contacts`: `[{hand, object, from, to}]`. `hand` is left, right, both or seat. `seat` means the body sits on the object.

```json acting
[{"beat": "1", "who": "grandma", "emotion": "doubt", "energy": 0.3,
  "faces": [[0, "neutral"], ["lamp", "worried"]], "gaze": [[0, "lamp1"]], "pose": [[0, "sit_chair"]],
  "blocking": [[0, "bench"]], "contacts": [{"hand": "seat", "object": "bench", "from": 0, "to": "forgot"}]}]
```

## shots.json

An array of shots. This is the Task 2 `Shot` type plus `scene`, `transition` and `cut_word`.

Required fields: `name`, `scene`, `intent`, `sub`, `from`, `start`, `land`, `why`. A shot lasts 1.2 to 3.0 s from its cut to the next cut (gate LENGTH; the last shot runs to the end of the voice).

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
- `transition`: cut, dissolve4 or whip. How this shot enters. Omitted: the story's `joins` (dissolve4 unless set to `cut`).
- `cut_word`: a wordRef, where the cut happens. Omitted: the shot's start.
- `to`: a size.
- `side`: the camera's azimuth round the subject in degrees (default 20); for `swing` and `type: "ots"` only its sign is used (which side).
- `lens`: wide, normal, long or macro. Omitted: the intent's default lens (see `CAMERA_DIRECTION.md`).
- `hold`: seconds. Accepted by the schema and not read by the engine; it changes nothing.
- `symmetry`: true exempts the shot from THIRDS only (LEADROOM and HEADROOM still apply).
- `focal`, `fstop`, `focus`, `pull`, `rig`, `type`: physical lens, focus pull, shot type; see `LENS.md`. `rig: "handheld"` is removed (lint `handheld` rejects it: the references are never shaken).
- `curve`: io, out, in, snap or lin.
- `amount`: a number from 0 to 1.
- `fg`: an object id.

Unknown fields are rejected.

```json shots
[{"name": "s1", "scene": "dusk", "intent": "establish", "sub": "prop:lamp1", "from": "WS", "to": "MS",
  "angle": "low", "move": "push", "start": 0, "land": "lamp", "why": "show the dark lamp first",
  "transition": "cut", "cut_word": "harbour", "fg": "bench"}]
```

## Lint rules (`SK/tools/plan_lint.mjs <videoDir or planDir>`)

The lint fails, and names the rule, on any of these:

1. A required field is missing in any of the five files.
2. Unknown model: not in `PH_H`.
3. Unknown intent, act or expression.
4. A scene without all three layers (`fg`, `action`, `landmark`), or a layer id not found in its place.
5. A face gap over 1.0 s while the character is on screen. The gap counts from the character's first visible frame to its last, including the stretch from the last `faces` entry to the end of visibility. A visible character with no `faces` entry is a violation.
6. A seat contact on an object with no `seat`, or with a `seat` outside 0.40 to 0.50 m.
7. Noun rule: a noun from story.json `nouns` with no shot framing it within 3 frames of the word's start. A shot frames an object when the object id is in its `sub` or is its `fg`. Split `sub` on `+`, and strip a leading `who:`, `arms:`, `prop:` or `hand:` from each part before matching (`pos:` never matches). A shot is on screen from its cut (its start in the timeline, which is the previous shot's end) to the next cut. The frame rate is 30 fps, so 3 frames is 0.1 s.
8. A shot without `why`.
9. setting: the voice says a place word (shop, kitchen, ship, street, office, ...) while the place on screen has no id, kind or object that names it. "ran into his shop" over a bare street failed the first tea-bag animatic. Build the place (or the shop front), or move the shot. Waive one word with story `waivers` `{kind: "LINT", rule: "setting", key: "<word>", why}` only for a word that is not a place shown.
10. bare_prop: a story noun points at a bare Bx, Cyl or Pl. Waive with `{kind: "LINT", rule: "bare_prop", key: "<object id>", why}`.
11. direction: a person on screen with no `gaze` or no `pose` entry, or more than 3.0 s on screen with no new body key (a `pose`, `gaze` or `blocking` time, or a contact's `from` or `to`). The face alone changing while the body stands frozen is not directed.
12. realness: a place whose `kind` names a real kind of place (cafe, restaurant, tea shop, shop, kitchen, office, classroom, bedroom, street, harbour, beach) but lacks a fitting a real one has. The groups are listed below. An interior also needs a floor, walls, a ceiling and a light. A vehicle (car, bus, van, boat, ship, cart, ...) built as a bare Bx, Cyl or Pl fails too. Waive one place or object with `{kind: "LINT", rule: "realness", key: "<place or object id>", why}`.
13. keywords: the voice says a word that names an object built in the world and that word is not in `story.nouns` (so nothing checks it is on screen). A noun counts as framed when its object is in the shot's `sub`, is its `fg`, is carried (a `both` contact) by someone in `sub`, or is the scene's `landmark`. The engine gate NOUNVIS then checks the real camera: in frame, 4.5 % of the frame height, in the right place, not behind a kit box. A contact `from` may be negative: already holding it at the first frame.

14. handheld: a shot with `rig: "handheld"`.
15. setpieces: a scene's `setPieces` (3 different ids, in its place, not ground / Scatter) or `sign` (an id with lettering) is missing or wrong, once any scene opts in (LINT WARN before). Waive with `{kind: "LINT", rule: "setpieces", key: "<scene id>", why}`.
16. hero: `hero` on something that is not a model, `hero` above 1.5 with no `why`, or both `hero` and `h`.

Dangling references also fail: a scene `place` missing from world, a shot `scene` missing from scenes, an acting `beat` missing from story `types`, or a word reference that is not in the script. A `kind: "lookbook"` story skips `kit_story_lint.mjs`.

## Lint

```sh
node skill/rick-stickman-3d/tools/plan_lint.mjs experimental/mromi_style/kit/src/videos/<id> [--kit <kitDir>] [--words <words.json>]
bash skill/rick-stickman-3d/tools/plan_lint_test.sh   # fixtures in tools/plan_lint_fixtures; prints PLAN LINT TEST PASS
```

- `<planDir>` holds the five plan files. A `<videoDir>` also works: its `plan/` is used.
- `--kit` is the kit root. `PH_H` is read from `<kit>/src/engine/set/ph_dims.ts`. Default: the repo's kit, `experimental/mromi_style/kit`, found relative to the script (`../../../experimental/mromi_style/kit`); pass `--kit` only for another kit.
- `--words` is a JSON array of `[word, start, end]`. Default: `<planDir>/words.json`, else `<videoDir>/audio/words.json`. Without a words file, every string word reference fails.
- The lint prints one line per issue, `LINT FAIL <rule> <file>: <message>`. It then prints `PLAN LINT: PASS` or `PLAN LINT: FAIL (n)`, and exits with 1 on a fail.

Timeline: a shot's cut is its `cut_word`, or its `start` if `cut_word` is missing. A shot is on screen from its cut to the next shot's cut. The last shot runs to story.json `length`.

Rules:

- `schema`: the file is missing, is not valid JSON, or fails its `templates/plan/*.schema.json`. This covers required fields, types and the other enums. The message gives the path of the field. Checked with Python `jsonschema`.
- `model`: a world object of kind `model` whose `model` is not a key of `PH_H`. The match is case-sensitive.
- `intent`: a shot `intent` not in the shots schema enum.
- `act`: a `pose` act not in the acting schema enum.
- `expr`: a `faces` expression not in the acting schema enum.
- `layers`: a scene that lacks `fg`, `action` or `landmark`, or a layer id that is not an object of the scene's place. Also a place whose `landmark` is not one of its objects.
- `face_gap`: any character of the `who` enum, with or without an acting entry. A character is on screen when its id is in the `sub` of the shot on screen, after prefix stripping. The on-screen stretches of shots next to each other are merged. Within each stretch, the gaps between the start, every `faces` time inside the stretch, and the end must each be 1.0 s or less. The faces entries of all beats for that character count. An on-screen character with no `faces` entry fails.
- `seat`: a `hand: "seat"` contact on an object with no `seat` value, or a `seat` outside 0.40 to 0.50 m. The object is looked up by id across all places.
- `noun`: a story `nouns` entry with no framing shot on screen at any time within 0.1 s of the word's start. A framing shot has the object in its `sub` (after prefix stripping) or as its `fg`. The object must be in the place of the shot's scene.
- `scale`: a model object whose `h` is more than 10 % off `PH_H` with no `why`. With the kit, also a used model whose `PH_H` is more than 10 % off the height of its own mesh (`tools/glb_dims.py`), or whose files in `public/models` are missing or incomplete.
- `continuity`: the video's `set.tsx` (next to `plan/`) reads the shot or the camera: it imports from `camera/`, `takes` or `timeline`, or names `shotAt`, `camAt`, `SHOT_REAL`, `SHOT_START` or `TAKES`. The set comes from world.json only, so a place cannot change between shots.
- `why`: a shot whose `why` is missing or blank.
- `direction`: see rule 11. The 3.0 s window uses the same merged on-screen stretches as `face_gap`.
- `realness`: the place `kind` picks the first matching list; each group must match some object id, model or kit name (underscores read as spaces):
  - cafe, restaurant, tea shop, diner, bar, bakery: seating (chair, stool, bench), table (table, counter), sign (sign, menu, board), light (lamp, light, Practical, lantern), wares (cup, plate, shelves, jar...), opening (window, door, shop front).
  - shop, store, market: counter, wares, sign, light.
  - kitchen: worktop, cooker (stove, oven, kettle, pot), storage (cupboard, shelves, fridge), light.
  - office: desk, chair, work (computer, paper, book, phone), light. Classroom: desks, chairs, board. Bedroom: bed, light.
  - street, road, city, town: road, buildings, street furniture (lamp, bench, bin, hydrant, sign, car).
  - harbour, pier, dock, quay: ground, water (sea, river), moorings (boat, ship, bollard, crate, barrel, lantern).
  - beach: sand, water.
  Look at photos of the real place before you build it, and add what those photos show beyond the list: the list is the floor, not the goal.
- `keywords`: see rule 13. A world object's id or model name is split into words (structure words such as wall, floor, road, sea, window are skipped); a spoken word that equals one, singular or plural, must be in `story.nouns`.
- `cut`: how a shot follows the previous one. A jump cut (the same subject and place, under 2 size steps from the previous shot's `to`/`from`, under 30 degrees of `side`, the same angle); three shots in a row that start at one size; three inserts in a row; the camera `side` flips sign between two shots that both frame two or more people (crosses the line); an insert whose neighbouring shots frame nothing within 4.5 m of it. Waive `{kind:"LINT", rule:"cut", key:"<shot name>"}` (insert: `cut_insert`).
- `emotion`: a word in `references/emotion.json` (died, won, thousand, afraid...) while a shot frames a person: one of that group's expressions must be on their `faces` from 0.6 s before to 0.5 s after the word. Waive with `key: "<word>"`.
- `placement`: two people closer than 0.5 m, or framed together and farther than 4.0 m; a person's spot inside the footprint of a solid prop (0.45 m tall or more, not `hero`, not `on` something) that they do not stand at, look at or touch. Waive with the person pair `a/b` or the object id.
- `depth`: a place used on screen needs `layer` on its objects: 3 `bg`, 4 `mid`, 2 `fg` at least; an outdoor place also needs a horizon (kit `Land`, hill, tree line, building, sea). Waive with the place id.
- `beats`: `plan/beats.json` (see `DIRECTION_CHECKLIST.md` section 1) exists (a missing file is a LINT WARN, so stories 15-24 keep building) and has one beat per sentence; every `subject` is framed by a shot of its sentence, each `action` pose runs, each `face` is worn, `camera` is a move used in the sentence, `link` has a valid `kind` and a `why`, an `action` link has a person mid-action at the cut.
- `ref`: a dangling reference. This is a scene `place` missing from world.json, a shot `scene` missing from scenes.json, or an acting `beat` missing from story `types`. It is also a word reference that is not in the script (the message lists when the word is spoken), checked in shots `start`, `land`, `cut_word` and `pull.at_word`, acting cues and contacts, and story `nouns`; a `#n` below 1 fails too. Finally, it is a seat-contact or noun object that is not in world.json.
- `cut_order`: a shot cuts at or before the previous shot's cut. A bare word is its FIRST use ("bag" in "tea bag" is not a later "bag"): use `bag#2`. `audio/words.txt` (written by `new_video.sh`) lists the ref of every word.
- `start_cut`: a shot's `start` is earlier than its cut (`cut_word`, else `start`; the first shot cuts at 0). `engine/camera/direct.ts` throws "start .. is before its cut". For `shock` (4-8 frames) and `transition` (6-10 frames) the engine first moves `start` into that range; the lint does the same and fails `land` when the cut-to-land gap is shorter than the minimum.
- `place_ref`: a `gaze`, `blocking` or contact target that is not an object of the place on screen. A blocking object key is looked up in the place on screen at its own time; a gaze or hand contact is looked up at every frame where the person is drawn (the place of their latest blocking key is on screen), as `engine/plan/plan.ts` does. A person is another cast member, `cam`, or an object id.
- `era`: a character declares an `era` and the story has no `year` in story.json, or the era's years (wardrobe file `from`..`to`) cover none of the story's years; also an outfit not in the era, an outfit with no era, or rows of one character that disagree. `year` is a number or a list of numbers.
- `script`: a word of the voice track contains a digit (`1945`). A numeral is not what the voice says ("nineteen forty five"), so it cannot be aligned and its time is wrong. Spell the number out in `script.txt` and run `new_video.sh` again (it refuses digits too).

The lint runs `story_lint.mjs` (rules `hook`, `turn`, `joke`, `slideshow`, `change`; see `VIEWER_PANEL.md` and `SKILL.md`). `kit_story_lint.mjs` is the old `[beat]`-block format and is not used for plan-file videos. A `kind: "lookbook"` story skips the story lint.

## From plan to video code: plan_build

`node skill/rick-stickman-3d/tools/plan_build.mjs experimental/mromi_style/kit <videoId> --check` (arguments: the kit folder, then the video id; run from the repo root) writes the video's code files from `plan/`: `timeline.ts`, `stage.ts`,
`takes.ts`, `solids.ts`, `look.ts` and `set.tsx` (plus `ENGINE`, `VERSION`, `tsconfig.json`). The files are thin: each reads the plan at
run time through the kit's `engine/plan/plan.ts`, `engine/camera/direct.ts` and `engine/set/world.tsx`. Never edit a generated file
(its first line says so): change the plan and build again. A hand-written file that would be overwritten is kept as `<name>.hand`.
`--check` first runs `plan_lint.mjs` (stops on a failure: `--no-lint` skips it), then the type check (only errors in the video's own files count: the shared engine has known JSX typing noise) and the gates, and prints `PLAN BUILD: PASS` or `FAIL`. An engine exception that gets past the lint (`direct: shot s7: ...`, `plan: youngman gaze ...`) is printed as `PLAN BUILD ERROR` with the message and the plan file to look in, not a stack trace (`PLAN_BUILD_STACK=1` shows it).

Inputs: the five plan files, an optional `plan/cards.json` (graphic cards, `t0`/`t1` may be word refs), and `words.gen.ts`
(`GEN_WORDS`, `SENT_LEN`, written by `new_video.sh`). Gate waivers go in story.json `waivers` (each with a why).

How the plan becomes staging (`planPeople`, self-test, from the kit folder: `npx tsx --tsconfig src/videos/<any>/tsconfig.json tools/plan_test.ts`):
- Blocking keys say where a person is at a time. A vec2 is in the place's own coordinates (the place origin is added); a string is a
  world object of the place on screen at that time: the person stands 0.45 kit units in front of it (+z), or, for an object with a
  `seat`, on its front edge (0.18 forward, seat radius 0.2) so the SEAT gate sees the legs.
- Between two keys at different spots the person moves for the whole gap, with the gait the pose track has there (run, carry,
  else walk). The pace comes from the distance and the time, using each gait's measured ground speed (walk 0.229, run 0.484,
  carry 0.149 kit units per second at pace 1), so the feet do not slide. A pace outside 0.8-2.2 stops the build: move the keys.
  The cast has short legs, so plan short walks: a walk covers at most about 0.5 kit units per second (pace 2.2), a run about
  1.06, carry 0.33. Crossing 2 kit units takes 4 s or more on foot; for longer distances cut, or run.
  Moving mostly along x films in side view, mostly along z in front view.
- The pose track gives the act (its frame count starts at its own key, so gestures pop in once); faces change only the expression.
- `sit_chair`, `sit_desk`, `sit_lean_back` and `sit_side` with a blocking key on a seat object sit on that seat (seat height from world.json `seat`, else the catalog probe `seat_y`; the rig's entry curve). Face the seat toward the desk with `ry`.
- Gaze: another person (follows them), `cam`, or an object of the place.
- Hand contacts reach for the object's top over 0.2 s at `from` and let go over 0.2 s at `to`. `both` on a model whose catalog entry has `probe.grip` is a two-hand
  lift (`reach2`: each hand on one grip, the object follows the hands, the CONTACT gate checks both); on any other object it is a plain carry. See `BODY_IK.md`.
- Light: each scene's `time` picks the time of day and the scene light kind (day: sunny_day, golden: golden_hour, indoor:
  warm_interior, workshop: office_day, night: night_city), switching at the cut into a scene of another time.
- The set shows only the place of the scene on screen; camera PROPS for `prop:<id>` subjects come from each model's height.
