# QA smoke_industrial_wide: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | flat | fail | luminance std 0.081 | add light/shadow contrast, depth haze, and material variation; the frame is a flat tone |
| image | empty_region | fail | 50% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: WS lens 28.0 f/8.0 purpose: the whole yard
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/palette: sat 0.03 warm 0.08