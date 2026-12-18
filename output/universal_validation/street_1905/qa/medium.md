# QA street_1905_medium: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | empty_region | fail | 30% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: MWS lens 35.0 f/5.6 purpose: carriage and the couple on the pavement
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/flat: luminance std 0.129
- image/palette: sat 0.41 warm 1.00