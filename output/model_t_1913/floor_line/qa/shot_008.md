# QA floor_line_shot_008: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | flat | fail | luminance std 0.032 | add light/shadow contrast, depth haze, and material variation; the frame is a flat tone |
| image | empty_region | fail | 92% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: WS lens 28.0 f/8.0 purpose: geography: Engines followed, then transmissions, and finally whole chassis in 191
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/palette: sat 0.56 warm 1.00