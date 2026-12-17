# Storyboard QA: The Wrong Way

**Inputs:**
- 24 shots and 33 frames (24 main stills; action shots also have start/action/end keyframes)
- Cycles CPU, 720x1280, 24 spp, OIDN
- Every frame was viewed at full size and on `contact_sheets/full_film.jpg` / `scene_*.jpg`

**Automated gates** (`metadata/render_log.json`): el4cteo `camera_frame` framing, head occlusion ray, facing lint, and `film_spec_check` (0 errors, 2 warnings). The final gate run has 32 of 33 frames OK. The one fail is `shot_007_start`, where the barrier arm is still swinging in from the top of the frame. That is intended.

**Severity:** S1 blocks the story, S2 is a visible flaw, S3 is polish.
**Verdict scale** (arjun988 qa-review): SHIP / SHIP WITH NOTES / NO-SHIP.

## Fixed during QA (frames re-rendered)

| Round | Defect | Fix |
|---|---|---|
| look pass 1 | Seated cast heads went through the car roof (009–011). The cartoon cast cannot fit any real roof. | Story car changed to the open-top `car2(cabin='open')` |
| look pass 1 | Runners faced away from the train because a hand-typed yaw sign was wrong | Actors are placed by a `face` point; yaw is derived |
| look pass 1 | 004 frame was black: the camera was under the road surface | Camera raised |
| look pass 1 | Bonnet smoke hid both faces in 005 | Smoke only in the 004 insert |
| look pass 1 | 001, 003, 013, 015, 017, 019, 022 missed their subjects in the narrow 9:16 frame | Re-aimed by angle maths; the gate now passes |
| look pass 1 | The closed loco cab hid the driver (014) | Open-backed cab with side cut-outs and a raised footplate |
| final | 014 showed the driver from behind | Camera moved ahead of the cab, looking back through the cut-out |
| final | 022 had a dark hat in the foreground. Hidden actors kept their parented hat visible. | Renderer hides every part of an absent actor |
| final | 002 showed Dad's back | Over-the-barrier angle with both faces turned to camera |

## Per-shot verdicts

| Shot | What it shows | Verdict | Notes |
|---|---|---|---|
| 001 | High wide: convertible dead on the rails, barriers down, lamps lit, train coming, two figures | SHIP WITH NOTES | S3: upper third is empty sky; S3: grass in patches |
| 002 | Dad reaches for Maya behind the stalled car; barrier in the foreground; 3 keys | SHIP WITH NOTES | S3: hands don't quite meet in the action key |
| 003 | From behind: the two run down the verge toward the train, ENS sign at left | SHIP WITH NOTES | S2: figures small and the run pose reads weakly at this size |
| 004 | Insert: front wheel on the crossing, bonnet smoke | SHIP WITH NOTES | S2: the rail under the wheel barely reads; smoke out of frame |
| 005 | Head-on: car across the rails, both seated | SHIP | |
| 006 | Twin red lamps lit, crossbuck | SHIP | |
| 007 | Barrier arm lowering behind the car; 3 keys | SHIP | |
| 008 | Telephoto: steam train coming, plume | SHIP | |
| 009 | Through the windscreen: worried Dad, Maya beside him | SHIP WITH NOTES | S3: windscreen reflects a faint face at the bottom |
| 010 | CU Dad deciding | SHIP | |
| 011 | Two-shot, "Get out. Now." | SHIP WITH NOTES | S3: same windscreen reflection |
| 012 | Tug of war: Maya pulls down the line, Dad holds on | SHIP WITH NOTES | S2: faces small; the hand link is hard to see |
| 013 | High wide escape geometry: train, crossing, car, runners; 3 keys | SHIP WITH NOTES | S2: runners tiny (the shot is about the geography) |
| 014 | Driver in the cab cut-out, recoiling | SHIP | |
| 015 | Train at the crossing: start / contact / debris keys | SHIP WITH NOTES | S2: the debris spray is small at this distance. Needs motion blur and more shards in animation. |
| 016 | Dad and Maya safe in the grass, looking down the line | SHIP WITH NOTES | S2: the wreck itself is not in frame; the train stands in for it |
| 017 | Bird's-eye: red danger zone ahead of the train, green safe zone toward it and away | SHIP | |
| 018 | Braking loco crossing the frame | SHIP | |
| 019 | Along the rails: rolled car and debris, train stopped down the line | SHIP WITH NOTES | S3: few shards |
| 020 | Dad points toward the train side, Maya thinks | SHIP | |
| 021 | Dad phones beside the blue sign; walk + phone keys | SHIP WITH NOTES | S3: Maya hidden behind Dad in the phone key |
| 022 | Sign insert: number and crossing ID readable | SHIP | |
| 023 | Maya's smug eye-roll, Dad behind | SHIP WITH NOTES | S3: Dad's face is cut by Maya's head |
| 024 | Walking home, crossing behind | SHIP | |

## Overall verdict: SHIP WITH NOTES for review

- **S1:** none open.
- **S2:**
  - small figures in 003, 012 and 013
  - weak debris in 015
  - wreck not in frame in 016
  - rail barely reads in 004
- **Across the film:** grass is patchy, trees are sparse near the line, and the big loco drivers read as solid discs. These are environment and asset polish for the animation stage.
