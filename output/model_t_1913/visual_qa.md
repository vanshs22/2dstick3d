# Model T 1913: numeric visual QA

Numeric gates only. A frame passes the machine check with zero FAIL flags; it is NOT approved until `human_review` below is signed off after looking at the image.

| frame | kind | size | result | flags |
|---|---|---|---|---|
| shot_shot_005.png | interior | MWS | PASS | - |
| shot_shot_006.png | closeup | ECU | FAIL | FAIL subject_too_small: ECU: subject is 11% of frame height, expected >= 70% |
| shot_shot_007.png | interior | MWS | PASS | - |
| shot_shot_002.png | interior | WS | PASS | - |
| shot_shot_008.png | interior | WS | PASS | - |
| shot_shot_009.png | interior | MWS | PASS | - |
| shot_shot_010.png | closeup | ECU | FAIL | FAIL subject_too_small: ECU: subject is 17% of frame height, expected >= 70% |
| shot_shot_011.png | interior | MWS | PASS | WARN poor_depth: no front-to-back depth cue (-0.12) |
| shot_shot_012.png | interior | MS | FAIL | FAIL subject_too_small: MS: subject is 6% of frame height, expected >= 45% |
| shot_shot_013.png | interior | MS | PASS | - |
| shot_shot_014.png | closeup | ECU | FAIL | FAIL subject_too_small: ECU: subject is 53% of frame height, expected >= 70% |
| shot_shot_016.png | interior | HIGH | FAIL | FAIL subject_behind_camera: subject box is behind the camera |
| shot_shot_001.png | interior | EWS | PASS | - |
| shot_shot_004.png | interior | MWS | FAIL | FAIL subject_too_small: MWS: subject is 17% of frame height, expected >= 35% |
| shot_shot_003.png | exterior | WS | PASS | WARN flat_surfaces: edge/texture density 0.0095 very low (flat, untextured); WARN poor_depth: no front-to-back depth cue (-0.20) |
| shot_shot_015.png | closeup | ECU | FAIL | FAIL subject_too_small: ECU: subject is 41% of frame height, expected >= 70% |

9/16 frames pass the numeric gates.

human_review: pending