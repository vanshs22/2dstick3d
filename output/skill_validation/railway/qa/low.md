# QA railway_low: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | empty_region | fail | 31% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: LOW lens 27.0 f/5.6 purpose: threat: the car on the rails
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.8% pixels crushed to black
- image/flat: luminance std 0.182
- image/palette: sat 0.28 warm 0.84