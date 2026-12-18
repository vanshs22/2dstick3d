# QA railway_1905_close: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | cab: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: MCU lens 55.0 f/2.8 purpose: the cab: boiler end, brass, handrails
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.4% pixels crushed to black
- image/flat: luminance std 0.231
- image/empty_region: 20% of the frame is flat / empty
- image/palette: sat 0.44 warm 0.98