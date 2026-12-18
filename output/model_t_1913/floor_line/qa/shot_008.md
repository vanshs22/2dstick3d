# QA floor_line_shot_008: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | partly_out | fail | line: screen x -0.36..0.67 y 0.42..0.52 |  |
| camera | occluded | fail | line: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: WS lens 14.0 f/8.0 purpose: geography: Engines followed, then transmissions, and finally whole chassis in 191
- image/clip_hi: 0.1% pixels clipped to white
- image/clip_lo: 0.7% pixels crushed to black
- image/flat: luminance std 0.143
- image/empty_region: 41% of the frame is flat / empty
- image/palette: sat 0.10 warm 0.89