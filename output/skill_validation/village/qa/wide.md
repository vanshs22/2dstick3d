# QA village_wide: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | empty_region | fail | 30% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: WS lens 22 f/8.0 purpose: geography of the street: both rows, lamps, depth
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/flat: luminance std 0.199
- image/palette: sat 0.44 warm 1.00