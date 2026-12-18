# QA floor_line_shot_014: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | behind_camera | fail | foreman: a point is behind the camera | move the camera or aim at the subject |
| image | empty_region | fail | 64% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: ECU lens 97.5 f/1.8 purpose: detail: Historians still argue whether ninety-three minutes is labour time or 
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 2.7% pixels crushed to black
- image/flat: luminance std 0.162
- image/palette: sat 0.07 warm 0.93