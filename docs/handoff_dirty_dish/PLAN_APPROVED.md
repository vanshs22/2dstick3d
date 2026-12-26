# Final plan: real 3D rooms, hands that hold, one flowing camera

## Context

You rejected the Dirty Dish storyboard. The rooms look like plain boxes, the hands do not hold things, the story sags, and five critics gave 5.5 to 6. You also saw that the older Ice Pop film, made with the same skill, looks better.

**Why I used plain boxes.** It was a wrong choice, not a limit of the tools. The skill already has a furnished 1900s laboratory, a street, a station, a factory hall and 51 Poly Haven models (`tools/env_builders.py`, `assets/cc0_manifest.json`). I skipped them and typed new rooms from boxes and cylinders in `tools/sets_1928.py`. The lab got one downloaded model.

**What else I found in the code**

| Finding | Effect |
|---|---|
| Bounced light is calculated, but stored only at mesh corners up to 38 cm apart (`film3d/bake.py`) | No crisp dark corners or contact shadows, so things look pasted on |
| Every shot is its own hard cut (`studio/cine.py`). The flowing camera we already have (`studio/camera_path.py`) is not used | 31 small disconnected moves |
| The skill's own rule says at least 12 different props in every frame. Nothing checks it | Empty rooms passed |
| A held thing gets a whole ball hand drawn over it (`tools/props_held.py`) | The hand is a black dot on the dish |
| Legs are 0.8 of a head long. In your train film they are about 1.4 | Stubby people |
| All sound effects are computer-made (Earshot holds 0 recorded files) | Thin sound |

**Your answers:** flowing camera, world like the train film, show the first room before building the rest, and after 4 critic rounds show you the board with its real scores.

## 1. Who makes what

| Part | Source |
|---|---|
| Furniture, lamps, clutter, pipes | **Poly Haven first** (522 free models, reachable from here), about 40 more fetched |
| Things Poly Haven lacks | **Sculpted in Blender**: bevelled and curved, with real thickness, never a bare box or cylinder |
| Every surface | Poly Haven textures: colour, roughness and relief |
| Bounced light and soft corners | **Blender Cycles**, baked once per room into a picture |
| Final pictures, camera, people | **three.js** (`film3d`), as today |

The world gets no ink lines. Only people are outlined, as in the train film.

## 2. The rooms

Each room is built as one furnished shell: skirting, panelling or real bevelled tiles, deep window reveals, panelled doors, beams, pipes and wall lamps.

| Place | From Poly Haven | Sculpted in Blender |
|---|---|---|
| Fleming's lab | vintage microscope, chemistry set, bunsen burner, stool, cabinet, wall clock, hanging lamp, jugs, books, notebook | glass dishes with soft jelly and mould, test-tube rack, mixed bottles and flasks with labels, tile wall, window over a real London street (from `street_1900s`) |
| Mould lab, floor below | display shelves, table, caged lamp, jars, ladder | cut floor with joists, boards and plaster edge, drainpipe, mould cultures. Built **under** the lab as one world |
| Inside the dish | none | velvet blue-green mould with a soft fringe, wet jelly, bacteria with a wall that cracks, splinters and splashes |
| Desk and forgotten shelf | wooden table, desk lamp, books, writing things, old drawers | fountain pen, manuscript, dusty bottle, hanging curved cobweb |
| Oxford lab, wartime | steel shelves, tool cart, stools, radio, searchlight | true wedge-shaped bedpans with amber liquid, blackout curtains, taped glass, Oxford spires with moving light beams |
| Hospital ward | old iron bed, side table, pillows, medical box, lamp | blanket over a clear body shape (chest, knees, feet), drip stand, tray, glass syringe |
| Factory | industrial pipes, overhead crane, cage lamps, carts, ladder | tall riveted tanks with domes, gauges and red valve wheels, catwalk, roof trusses, steam, rows of filled vials |

**New checks that stop the build** (added to `film3d/gate.py`):
- At least 12 different props in view at every camera stop.
- Bare floor, wall and ceiling fill at most 35 % of the frame.
- Every room has its baked light picture.
- No plain cube or cylinder larger than 5 % of the frame.

**Light baking** (`tools/bake_sets.py`, new):
- Cycles bakes the bounced light plus all lamps except the main one. The main light stays live, so moving people cast real shadows.
- One 2048 picture per room, on a second texture layout. `film.js` reads it in place of the corner light.
- Small loose things and grass keep the current method.
- Blender 4.2 with Cycles is already installed here.

## 3. People and hands

The face, clothes and outline style stay. These parts change (`charparts.ts`, `castparts.ts`, `rig.tsx`, `studio/motion.py`):

- **Body:** about 3.5 heads tall. Legs go from 0.8 to 1.4 heads, torso 1.1.
- **Head:** four drawn views: front, three-quarter, side, back.
- **Grip:** palm behind, prop in the middle, thumb and fingers in front. The prop turns with the wrist. New hand shapes: grip, pinch (pen), cup, flat.
- **Actions:** writing at a desk, lifting a dish to the eye, carrying a pan with two hands, giving medicine at a bed.
- **Faces:** no face twice in a row for one person. The smirk is allowed twice in the film.
- **Feet:** a standing foot stays locked to the floor while walking.
- **Motion:** poses on twos. Fast turns and throws on ones, with a one-frame smear.

## 4. Camera: one flowing eye

About 11 takes for 60 s, at most 3 hard cuts. Numbers come from our own measurements of your references (`references/SHOT_GRAMMAR.md`, `activity-ricks.md`).

- The camera glides to the thing being said and is there before its main word. It never stands fully still.
- It holds each framing about 2 s or more. A fast push comes about once every 8 to 11 s, for the hook, the joke and the burst.
- Neighbouring stops differ in size or angle, never three alike in a row.
- **Places change through things:** into the dish, down through the floor, through bottle glass, with a searchlight sweep.
- No turn over 40° inside a glide, because people are flat drawings.

How: `camera_path.py` already moves one camera through many framings. I add a `takes` form to `shoot.py`, and a "pass through" join in `film.js` and `render.mjs` that blends the last 8 frames of one place into the first 8 of the next.

## 5. Script (222 words, about 60 s, no spoken years)

> A doctor left filthy dishes rotting on his bench for a month. Not one was washed. He had simply gone on holiday.
> But these were lab dishes, crawling with bacteria that could turn a scratch deadly.
> Nearly a century ago, Alexander Fleming came back, picked one up, and stopped. A fuzzy mould had moved in. And all around it, nothing would grow.
> An old colleague leaned in to look. Fleming, they say, just muttered, "That's funny."
> You see, these bacteria wear a tiny wall. The mould's juice stops them building it. So they burst.
> But where did it come from? Some blame the open window. Others blame the floor below, where a man kept a lab full of mould.
> Fleming named the juice penicillin, and wrote it all down. But nobody could make enough of it. So for ten years, it mostly gathered dust.
> Then war broke out, and a team in Oxford grew it in anything that would hold it. Even bedpans.
> They gave it to a policeman dying from an infection. Within days, he was getting better. But they ran out. And he died.
> So factories went from bedpans to giant tanks, and it went on to save millions.
> But Fleming left one warning. Use too little, and the bacteria learn to fight back. And tonight, somewhere, one of them is learning.

| Take | Picture | How it leaves |
|---|---|---|
| 1 | Filthy tower close, glide out to Fleming leaving with his case, back to the top dish | dives into the dish |
| 2 | Over the jelly, one nasty bacterium turns to us | rises out of the dish, now in his hand |
| 3 | From the dish up to his face, then over it: mould and clear ring | pulls back |
| 4 | Colleague leans in, holds his nose at the mess. Quick push on "That's funny" | dives into the dish |
| 5 | The wall builds, cracks, bursts | rises to the window |
| 6 | Open window, then down through the floor into the mould lab | into a glowing jar |
| 7 | Fleming writing at his desk, on to a bottle on a shelf. Light passes, dust and web grow | searchlight sweep |
| 8 | Oxford at night, racks of bedpans, carried with two hands | into the amber liquid |
| 9 | Ward: medicine given, he sits up, bottle empty, sheet drawn over him | hard cut |
| 10 | Tank gauge close, crane up to the whole hall and the vials | into one vial |
| 11 | Fleming's warning, then the tower at night, one bacterium on top | matches take 1 |

## 6. Captions and sound

- **Captions:** Montserrat ExtraBold at a true 72 px on 1080x1920, inside your safe zone. A check fails the build if a caption covers a face, covers the main prop or runs into the next shot.
- **Sound:** recorded free (CC0) effects from Kenney and OpenGameArt, each logged in `LICENCES.md`. `sound_mix.py` uses a recording first. If none exists, the made sound stays and I name it in the report.

## 7. Where I differ from your prompt

- **The colleague's teasing line.** No source has it, so he teases without words.
- **Searchlights over London.** That lab was in Oxford, so the window shows Oxford.
- **Draco compression.** Skipped. It only makes downloads smaller, and our files stay on this machine.
- **Caption size.** They were already about 67 px at full size. The board pages were shrunk. You now also get full-size crops.
- **File names.** `ink_pass.js`, `camera_engine.js`, `captions.js`, `acting.js` and `kit_sound.py` are not in our active pipeline. The work goes into `film.js`, `camera_path.py`, `final_check.py`, `motion.py` and `sound_mix.py`.

## 8. Order of work

1. **First room (I stop and show you).** Light baking, Fleming's lab, new body, heads and hands, him lifting the dish.
   You get full-size stills beside Ice Pop and the train film, plus a 6 s small moving test that goes into the dish.
   That test is the only video before your approval.
2. **After your yes:** the other six places. I check each one beside the train film at full size before the next.
3. Script, facts and voice. Recorded sounds. Captions.
4. Stage the 11 takes, build the full board, run every check.
5. **Critics:** five fresh ones, always on the final pictures. The look and camera critics also get your reference frames to compare with. Fix and score again, up to 4 rounds.
6. **Stop.** You get the board, full-size crops, the room list, script, scorecards and check results. No film render and no GPU until you approve.
7. Update the skill guides so new films start from furnished rooms and flowing takes. New skill zip.

Each finished step is committed and pushed to `claude/director-films`. No pull request.

Rough time, based on the last round: about 3 hours to the first room, then 8 to 10 hours to the finished board.

## Main files

- **Rooms:** `tools/env_builders.py`, `tools/sets_1928.py` (rewritten), `tools/dishes.py`, `tools/bake_sets.py` (new), `assets/cc0_manifest.json`
- **Picture:** `film3d/film.js`, `film3d/bake.py`, `film3d/render.mjs`, `film3d/gate.py`, `film3d/logic.py`
- **People:** `charparts.ts`, `castparts.ts`, `rig.tsx`, `tools/kit_cast.py`, `tools/props_held.py`, `studio/motion.py`
- **Film:** `film_spec/dirty_dish/*`, `studio/camera_path.py`, `studio/storyboard.py`, `studio/final_check.py`, `studio/sound_mix.py`, `scenes/export_shots.py`

## Verification

- **Light:** the same still with and without the baked picture. Corners, under-bench and shelf shadows must differ.
- **Rooms:** the four new checks pass on every camera stop, and each fails on the old lab.
- **Hands:** a sheet of every prop held in every pose. Fingers in front, palm behind, gap under 1 cm.
- **Feet:** a planted foot moves less than 1 cm (`logic.py`).
- **Camera:** at most 3 hard cuts, median hold at least 2 s, one-way moves, no turn over 40° in a glide, never through a wall.
- **Older films:** Ice Pop stills before and after, so the new body and light do not break them.
- **All checks:** `tests/run_all.sh`, `logic.py`, `gate.py`, `shake.py`, `audio_qa.py` and `story_gate.py` at 0 faults. A check that crashes counts as a fail.
- I look at every panel at full size before any critic does.

## Risks

- Cycles runs on 4 processor cores here. I will measure the bake time on the first room and tell you.
- Poly Haven models are realistic and our people are drawn. The first room shows whether they fit together.
- I cannot hear. Voice, music and effects need your ear.
