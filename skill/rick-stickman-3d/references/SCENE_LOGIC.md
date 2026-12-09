# Scene logic: make every frame physically and narratively correct

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Read this before staging any shot. Every rule here comes from a defect found while matching the reference frames.
The engine enforces some rules (`stickworld/web/char.js` validator, `card()` warnings). The rest you must apply when
planning.

## 0. The blocking sheet (mandatory, every character, every shot)
Write `films/<film>.json` (schema at the top of `stickworld/web/blocking.js`). For each character in each shot, give:
`at`, `stance`, `action`, `hands {L, R}`, `gaze`, `emotion`, and `says`. For each prop, give its `holder` and `hand`.
Run `node stickworld/web/blocking.js films/<film>.json` until it prints `blocking OK`. It checks:
- held props exist and are in the declared hand, and two-handed props use both hands;
- tools match actions, ground work looks at the work, and seats exist;
- gaze targets exist and speakers face their listener;
- continuity with the PREVIOUS shot (no teleporting without a walk or dissolve, no prop changing hands without a hand-off, no time jump without a dissolve);
- look-ahead to the NEXT shot (an item needed next must be in hand or picked up now).
The renderer (`placeCast`) then turns each character toward its gaze target on screen.

## 1. An action is a body, a tool, a contact, and an effect
Never stage a verb as a standing character with a prop pasted on. For each verb in the script, answer four questions:
1. **Body**: where is the work? The hands go there. Work at the ground means the body bends (hips first, then knees).
   Work at chest height means a standing body. Work overhead means arms up and head tilted back.
2. **Tool**: what is in the hands? It must touch the hand (grip type), and its working end must touch the object.
3. **Contact**: feet on the ground (or seat, ladder, cart). Hands on the tool or object. The gaze looks at the work
   (head turned and tilted toward it).
4. **Effect**: what does the world show because of it? Dust or soil clods for digging, splash for pouring, sparks for
   hammering, a hole and a mound for planting, a ripple, a crack, steam.

| verb in script | action | hands | tool / prop | effect | world change |
|---|---|---|---|---|---|
| plant a tree | `plant` | at the soil just in front of the front foot | `sapling` held at its root ball | `dust` | a hole + soil mound + clods around it |
| dig | `dig` | one high on the shaft, one low | `shovel` blade in the soil | `dust` | pile of soil beside the hole |
| pick up X | `pickup` | at X on the ground | X | — | X leaves the ground in the next shot |
| carry a box | `carry` | under the box, both arms | `box` | — | body leans back slightly |
| push a cart / door | `push` | on the handle at chest height | the object | — | body leans 15-20° into it, back leg extended |
| pull | `pull` | on the rope or handle | rope / handle | — | body leans back, front leg braced |
| hammer / build | `hammer` | one on the nail, one swinging | `hammer` | `impact` sparks | nail goes in |
| read / study a paper | `read` | both at chest | `book` / `paper` with readable text | — | head tilted down to it |
| drink / toast | `drink` | cup at the mouth | `cup` | — | — |
| show / present | `holdUp` | raised forward | the hero prop | — | camera pushes onto the prop |
| point | `point` | arm straight toward the target | — | — | gaze follows the arm; camera reveals the target |
| argue / mock | `argue` | open hand thrust forward | — | `steam` if angry | face tint (red, or purple for rage) |
| sit | `sit` | on the lap or table | a chair/bench in the SET at seat height = knee height (~0.45 m) | — | — |
| sleep / fall / lie | `sleep` / `lie` / `fall` | — | bed / ground | `zzz` / `impact` | — |
| walk / run | `walk` / `run` with phase t | arms swing opposite to legs | — | dust puffs behind running feet | — |
| hold a lantern at night | `holdLow` + `hold:{k:'lantern'}` | hanging at the side | lantern | a real point light at the lantern | warm pool on the floor |

Nothing on this list? Compose the action from the parts: `pose.hands` targets at the place of the work, `pose.lean`,
`pose.feet`, `gaze`, `hold`, `emotion`. The reach solver bends the body for any target below the shoulders that the
arms cannot reach standing. If it reports `hand target out of reach`, the target is impossible: move the character
closer to the work, never stretch the arm.

## 1b. Activity kits: what the WORLD must contain when someone does something (not only what is in the hand)
A character doing a task in an empty set is the most common "fake" look. For each activity, the set must hold its kit, placed
with the place rules (`on`, `beside`, `against`). The character must touch it (`reachWorld`, `seat`) and look at it.

| activity | the set must have | the character | effects |
|---|---|---|---|
| cooking | stove set into a counter run, pot/pan ON the stove, food being prepared on a board, utensils, kettle | stands at the stove front corner, turned toward the pot; `reachWorld: { R: { world: potTop, item: 'spoon' } }` (spoon tip IN the pot); gaze on the pot; free hand on the hip/counter | `steam()` from the pot |
| eating / breakfast | table, chairs `beside` it, plates/bowls/cups/food ON the table | sits with `seat(card, chair)`; holds a cup or fork; looks at the food or the other person | — |
| washing up | sink in the counter under the window, dishes beside it | stands at the sink, hands at the basin (`reachWorld`) | water/bubbles |
| reading | book/newspaper (ITEMS) or a desk with a lamp | object-first hold or `seat` at the desk; gaze on the page | — |
| writing / office work | desk, chair, paper/notepad, pen, lamp | `seat` at the desk, `write:<item>` | — |
| repairing | the broken object, tools (scans: wrench, hammer, screwdriver) on a bench | hands on the part being fixed (`reachWorld`) | sparks/dust |
| gardening / planting | soil patch, hole + mound, the plant | `plant` with a sapling, gaze `work` | dust, clods |
| shopping / selling | counter, shelves stocked with goods, till | seller behind the counter, buyer in front; the item passes hand to hand | — |
Rule: no verb without its kit. If the library lacks a piece, build it procedurally (`props3d.js`, e.g. `kitchenRun`, `fridge`) before staging.

## 1c. Touching real objects and sitting on real seats (engine calls, never eyeballed)
- `reachWorld: { R|L: { world: [x, y, z], item?: 'spoon'|'pen'|… } }` in a card spec: each frame the 3D point is projected
  onto the card through the camera ray. The hand (or the tool's tip) lands exactly on the object, and the body bends to reach
  it. Use it for stirring, turning a handle, pressing a button, touching a wall, pointing at a specific thing.
- `seat(card, chairObject)`: reads the seat height by kind (chair 0.48 x height, stool 1.0, bench 0.98, sofa/armchair 0.5),
  faces where the chair faces, puts the hips ON the seat at the seat's front edge (so the seat never covers the thighs), and
  lets a child's feet dangle. Then shoot a seated person from their front half: a camera behind the chair shows a body
  sliced by the chair back (autoCamera penalises this).
- A tool held for stirring is tilted about 45° (ITEMS.spoon.angle). A vertical tool lifts the hand to head height.

## 2. Hands: the left/right convention and hand roles (the cause of most wrong-looking frames)
- Hands in the film file are the character's OWN left/right (decision: keep anatomy). The checker prints the picture side
  next to every hand (`L [own left = picture-right]`), so read that before judging a frame.
- Cards face the camera. The character's **RIGHT hand is on screen-LEFT** and the LEFT hand is on screen-right, whichever
  way the head turns. Write every blocking sheet in the character's own L/R. Never write "the hand on the right of the screen".
- Every hand has a ROLE in every shot, and the posture comes from the roles:
  - `free`/`rest`: hangs at the side, fist, elbow slightly out.
  - `gesture`: talking, an open palm in front of the chest, elbow down. The talking hand is the one nearest the listener.
  - `wave`: arm raised beside the head, open hand.
  - `point`: straight arm toward the gaze target, index finger.
  - `hold:<item>`: the grip comes from the item. Hanging items (lantern, bag) hang at the side. Shafts (shovel, broom)
    are gripped at the waist with the tool upright. Two-handed items (box, book) are held at chest height in front.
    Small items (cup, coin, paper) are held at chest height.
  - `work`: the action's own target (ground work, hammering, pushing).
- An active hand (gesture, wave, point, hold, raised) is drawn in FRONT of the body, and a resting hand behind it. A
  raised or gesturing arm hidden behind the torso is a bug.
- A talking character: mouth open on its own words, a slight lean and head tilt toward the listener, a gesture hand,
  and gaze on the listener. A listener: mouth closed, gaze on the speaker, a reaction emotion.
- Elbows hang low. For low hands they bend slightly outward. They never point up unless the action asks (hands on hips
  = elbows out).

## 2b. Views: cards are NOT always front-on (refs: over-the-shoulder, behind-the-rider, POV, top-down)
- Every character has a world facing (`facing` in degrees in the film, else it turns toward its gaze target). The
  renderer picks the drawn view from the angle between that facing and the camera:
  - under 60°: **front**;
  - 60-120°: **side** (profile: one eye at the front edge, narrower body);
  - over 120°: **back** (no face, back of the head or hat, front details hidden; the own-left hand is on the picture-LEFT).
- Conversation cheat (as in the refs): two characters facing each other turn 55 % toward the camera, so both faces read.
  Use an explicit `facing` for a true profile or for over-the-shoulder shots.
- Over-the-shoulder / POV / riding-behind shots: put the camera behind the character on purpose. The back view then
  frames what they look at. The refs use this for reveals (bed to window, cart to loop, barrel to target).
- High camera (above about 35°): the card tilts toward the lens, so it never goes edge-on. Top-down on a lying
  character uses the `lie` action.
- Test after any change: `node render.mjs views 0,1,2,3` (front, side, behind, high).

## 3. Bodies (validator rules, enforced in code)
- Feet are on the ground unless the action is a jump or a step (`footLift`). The hips lower automatically to keep feet planted.
- Knees bend toward the facing side. Elbows never bend backwards.
- Raised or far targets get a straight arm toward them. The body does not lean toward the sky.
- A seat must exist in the world at knee height before a character sits. Never have a character sit on air.
- The head looks at the work: `gaze` points to the hands for manual work, and to the speaker or listener in talk.
- Long garments (dress, robe) cover the legs. Bending and kneeling still show the knees under the hem.
- Fix any `CARD ISSUES` printed by `card()` before rendering.

## 3b. Characters (house style: matched to the reference close-ups)
- Head: wide ellipse (w/h ≈ 1.1), warm cream skin #f7e4d2 with a peach shadow crescent on the side away from the
  light, a soft highlight on the lit side, and a brushy dark outline (#21171b) about 9 % of the head radius, thicker at
  the bottom.
- Face: dot eyes with a catch-light, or lidded or closed eyes. Brows are the main acting tool. Mouths are small. Use
  emotion presets (`EMOTIONS`) rather than ad-hoc faces.
- Body: bean torso about 2.3 head radii tall that tilts with the pose. Painted clothes with a pattern (pinstripe,
  stripes, plaid, dots, ribbed), a shadow side away from the light, a ground-facing bottom shadow, a rim light on the lit
  edge, folds, a head shadow below the neck, and details (buttons, pocket, collar, apron, tie, belt, sash, badge).
- Limbs: smooth noodles about 0.13 head radius thick. Round hands about 1.3x limb width. Dark shoe feet. Coloured
  trousers only via `outfit.pants`.
- Identity = hair or headwear shape + outfit colour. Keep it constant for a character across the whole film.
- Light side: set `light` (-1 left, +1 right) to the side the scene key light comes from, in screen terms.

## 4. World reality
- Real scale: door 2.1 m, adult 1.75 m (card 2.1 m incl. margins), table 0.75 m, chair seat 0.45 m, car 4.3 x 1.8 x 1.5 m,
  house storey 3 m, tree 6-12 m, street lamp 4-5 m, fence 1.2 m. The full table is in `tools/lib/world_scale.json`.
- Every place needs **set dressing** (3-6 props per frame), so there are no empty floors or walls. It also needs
  **texture detail**: painted seams, grain, wear and edge darkening. Edge density target is about 0.12 (`compare.py`).
- Light sources are physical: a lantern or lamp prop also gets a point light, and windows at night glow and spill light.
  The sun direction matches the shadows.
- Weather and time are continuous across the shots of a scene (snow keeps falling, the sun doesn't jump).
- Cause and effect stay visible: a hole stays dug, and a counter shows the new number in the next shot.

## 5. 3D-ness (what makes the cards sit IN the world)
- A contact shadow under every card (automatic) and real cast shadows from the key light.
- Depth layering: foreground frame (blurred near prop or edge), midground action (in focus), background set
  (blurred, fogged). At least 3 depth layers in every non-insert shot.
- Cards take the scene light: they tint blue at night and warm by a lantern. A lit side matches the key.
- Occlusion is allowed and good: a railing in front of legs, a character half behind a doorframe. Never cover a face or
  the hero prop.
- The camera is never inside geometry, never within 0.5 m of a head, and never at exactly eye level for every shot
  (vary low, high and POV).

## 6. Staging toward a target frame (shot matching)
1. Measure the reference: horizon height, the hero's head size (fraction of width) and screen position, and the light
   side. Use `qa_head_ratio.py` or eyeball the side-by-side.
2. Set the camera height and tilt to put the horizon at the same height.
3. Move the character along the camera ray until the head size matches. Then shift sideways for screen position.
4. Re-render, run `compare.py`, and fix the largest number gap first (luma → saturation → warmth → DOF → edges).

## 7. Object-first staging (how any manipulation is built)
Hands never hold "nothing". For any task with an object, place the OBJECT first, then send the hands to its grips:
- The item is defined in `ITEMS` (char.js) with `grips` (L, R, main), `points` (page, x…) and, for tools, a `tip`.
  A new object is added there with its grips before it is used.
- Placement: `chest` (book, box, tray), `face` (newspaper, map: raised to reading height, below the chin), `lap`,
  `table` (with `height` in m), `ground`, or `[dx, dy]` px. A one-hand item sits on its holding hand's side.
- Tools: `write:<item>` puts a pen in that hand with its TIP on the item's `page`. The item must be held by the other
  hand or rest on a table or lap. The same pattern covers pointing at a map (`points.x`), stirring a pot, and so on.
- Gaze goes automatically to the task object (the pen tip when writing), and the head dips when the object is low.
- Auto-repair: an object too close to the shoulders slides down and forward until the arms have room. If it still fails,
  the validator reports it. Never accept a zig-zag arm.

## 8. Visual checklist (look at every frame; any "no" is a fix)
1. Does each hand do what the sheet says, and is it touching its object at a sensible place (edges of a book, middle
   of a shovel shaft, the handle of a lantern)?
2. Does any object float, sit inside the body, or pass through a limb?
3. Are the arms smooth curves with natural elbows (no zig-zag, no backward elbow, no arm hidden behind the torso while
   gesturing)?
4. Is the body posed for the task (bent for ground work, upright for reading, leaning into a push), with both feet on
   the ground, the seat or the step?
5. Is the head looking at the work, the speaker or the listener, and does the face fit the beat?
6. Is the right hand on screen-left (the character's own right)? Do the same props stay in the same hands as in the last
   shot?
7. Is the character in contact with the world: contact shadow, the same light tint as the set, and correct occlusion?
8. Does the world agree with the story so far and the story next (hole dug, sign changed, time of day, weather)?
