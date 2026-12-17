# Character bible

All characters use one rig, `sbl.Stick` (`skill/rick-stickman-blender/tools/sbl.py`). The look is the canonical goldman spec (`shared/character-specs/goldman.json`), which is the same design the Remotion kit uses:
- a big round head
- ring eyes
- an ink outline
- a dark stick body with a cream apron belly
- stick arms and legs with two-bone IK

Each cast member is the canon scaled by `k`, plus a costume (`tools/character_rig.py: CAST`).

| ID | Name | k | Height (standing, measured) | Look | Silhouette hook |
|---|---|---|---|---|---|
| dad | Dad | 1.20 | 1.77 m with hat | brown hat, round glasses, navy body, cream apron, red tie | hat + glasses |
| maya | Maya | 0.84 | 1.17 m | dark brown hair cap and ponytail, yellow body, light apron, no tie | ponytail, small size |
| driver | Engine driver | 1.15 | 1.70 m | navy cap and overalls | cap |

**Scale rule.** The cast is cartoon-proportioned. A seated adult needs about 1.3 m of torso and head above the hips, so no closed car roof fits. The story car is therefore the open-top variant of `car2`. Never shrink the head to fit a vehicle.

## Turnaround, expressions, clothing

- Turnaround (front, side, 3/4): `assets/previews/character_dad_review.jpg` and `character_maya_review.jpg` (Cycles, studio key/fill/rim). **Still owed:** back view, face close-up and a full expression sheet for this cast. `scenes/character_sheet.py` makes them but has not been re-run for Maya and the driver.
- Expressions available (`sbl.EXPR`): neutral, happy, sad, angry, confused, surprised, worried, excited, fearful, thinking, tired, disgusted, proud, smug. Aliases are in `sbl.ALIAS`.
- The storyboard uses fearful, surprised, worried, angry, neutral, thinking, smug and happy, each chosen per shot in `shots.json`.
- Clothing is part of the model (hat, glasses, apron, tie, hair, ponytail), not texture, so it reads in silhouette.

## Animation readiness

- **IK:** two-bone arms and legs. Hand and foot targets are world points (`pose(hand_l=…, foot_r=…)`).
- **Action library:** `Actor.pose_frame(act=…)`:
  - stand
  - wave
  - point
  - run and walk (phase `t`)
  - sit_drive
  - reach
  - hold_hand (target)
  - phone
  - recoil
  - crouch
- **Face:** expression switch per frame and blink.
- **Not yet:** a rigged mouth for lip sync (the mouth is an expression shape), and a look_back head turn (stub only).
