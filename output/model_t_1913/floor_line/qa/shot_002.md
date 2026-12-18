# QA floor_line_shot_002: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | partly_out | fail | line: screen x 0.42..2.17 y -0.19..0.49 |  |
| camera | occluded | fail | line: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: WS lens 14.0 f/8.0 purpose: geography: By 1914, the quoted time was ninety-three minutes.
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.9% pixels crushed to black
- image/flat: luminance std 0.142
- image/empty_region: 32% of the frame is flat / empty
- image/palette: sat 0.11 warm 0.90