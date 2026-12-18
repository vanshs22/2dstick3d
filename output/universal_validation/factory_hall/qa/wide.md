# QA factory_hall_wide: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | partly_out | fail | hall: screen x -0.95..0.62 y 0.02..0.54 |  |

## measured

- camera/shot: WS lens 14.0 f/8.0 purpose: the working hall: shafting, machines, boiler at the end
- image/clip_hi: 0.1% pixels clipped to white
- image/clip_lo: 2.8% pixels crushed to black
- image/flat: luminance std 0.213
- image/empty_region: 37% of the frame is flat / empty
- image/palette: sat 0.17 warm 0.78