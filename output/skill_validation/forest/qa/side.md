# QA forest_side: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | empty_region | fail | 33% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: MWS lens 35.0 f/5.6 purpose: walking beat, side on
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.1% pixels crushed to black
- image/flat: luminance std 0.169
- image/palette: sat 0.24 warm 0.78