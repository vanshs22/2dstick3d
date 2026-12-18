# QA vehicle_passenger: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | empty_region | fail | 57% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: MCU lens 20 f/3.5 purpose: dash-cam close-up: the passenger answers, the driver is beside
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.1% pixels crushed to black
- image/flat: luminance std 0.282
- image/palette: sat 0.17 warm 0.55