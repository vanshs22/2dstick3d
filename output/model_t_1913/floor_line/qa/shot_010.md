# QA floor_line_shot_010: FAIL (3 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | partly_out | fail | worker: screen x -0.13..-0.13 y 0.48..0.65 |  |
| image | flat | fail | luminance std 0.074 | add light/shadow contrast, depth haze, and material variation; the frame is a flat tone |
| image | empty_region | fail | 77% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: ECU lens 97.5 f/1.8 purpose: detail: One account describes a rope and winch dragging frames past waiting wo
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/palette: sat 0.61 warm 1.00