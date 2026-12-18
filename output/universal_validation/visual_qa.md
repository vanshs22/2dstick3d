# Universal validation: numeric QA

Numeric gates only. A frame passes the machine check with zero FAIL flags; it is NOT approved until `human_review` below is signed off after looking at the image.

| frame | kind | size | result | flags |
|---|---|---|---|---|
| shot_wide.png | interior | WS | PASS | WARN subject_too_large: WS: subject is 91% of frame height, expected <= 75% |
| shot_medium.png | interior | MWS | PASS | - |
| shot_close.png | interior | MS | FAIL | WARN poor_depth: no front-to-back depth cue (-0.13); FAIL subject_too_small: MS: subject is 27% of frame height, expected >= 45% |
| shot_wide.png | interior | MWS | FAIL | WARN repeated_patches: 80% of textured patches near-duplicate (copy-pasted geometry / foliage); FAIL subject_too_small: MWS: subject is 31% of frame height, expected >= 35% |
| shot_medium.png | interior | MS | PASS | WARN repeated_patches: 69% of textured patches near-duplicate (copy-pasted geometry / foliage) |
| shot_close.png | closeup | CU | FAIL | WARN repeated_patches: 90% of textured patches near-duplicate (copy-pasted geometry / foliage); FAIL subject_too_small: CU: subject is 26% of frame height, expected >= 70% |
| shot_wide.png | exterior | WS | FAIL | WARN flat_surfaces: edge/texture density 0.0064 very low (flat, untextured); WARN repeated_patches: 88% of textured patches near-duplicate (copy-pasted geometry / foliage); FAIL subject_lost: wide shot where the subject is a speck in empty space |
| shot_medium.png | exterior | MWS | FAIL | WARN flat_surfaces: edge/texture density 0.0108 very low (flat, untextured); WARN repeated_patches: 59% of textured patches near-duplicate (copy-pasted geometry / foliage); FAIL subject_too_small: MWS: subject is 22% of frame height, expected >= 35% |
| shot_close.png | exterior | MCU | FAIL | FAIL subject_too_small: MCU: subject is 33% of frame height, expected >= 60% |
| shot_wide.png | exterior | WS | FAIL | WARN flat_surfaces: edge/texture density 0.0068 very low (flat, untextured); WARN repeated_patches: 83% of textured patches near-duplicate (copy-pasted geometry / foliage); FAIL subject_lost: wide shot where the subject is a speck in empty space |
| shot_medium.png | exterior | MWS | FAIL | FAIL subject_too_small: MWS: subject is 11% of frame height, expected >= 35% |
| shot_close.png | exterior | MCU | PASS | WARN flat_surfaces: edge/texture density 0.0068 very low (flat, untextured); WARN repeated_patches: 56% of textured patches near-duplicate (copy-pasted geometry / foliage) |
| shot_wide.png | exterior | WS | PASS | WARN poor_depth: no front-to-back depth cue (-0.19) |
| shot_medium.png | exterior | MWS | FAIL | FAIL subject_too_small: MWS: subject is 21% of frame height, expected >= 35% |
| shot_close.png | exterior | MCU | PASS | - |
| shot_wide.png | exterior | WS | PASS | - |
| shot_medium.png | exterior | MWS | PASS | - |
| shot_close.png | exterior | MCU | PASS | - |

9/18 frames pass the numeric gates.

human_review: pending