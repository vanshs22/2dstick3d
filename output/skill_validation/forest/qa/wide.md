# QA forest_wide: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | empty_region | fail | 37% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: WS lens 28.0 f/8.0 purpose: tiny figure in dense forest: scale and isolation
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.1% pixels crushed to black
- image/flat: luminance std 0.178
- image/palette: sat 0.23 warm 0.74