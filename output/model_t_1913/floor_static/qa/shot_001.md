# QA floor_static_shot_001: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | partly_out | fail | static_floor: screen x -0.18..0.70 y 0.24..0.58 |  |
| camera | occluded | fail | static_floor: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: EWS lens 14.0 f/11.0 purpose: geography: A Model T chassis once took twelve and a half hours to build.
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.4% pixels crushed to black
- image/flat: luminance std 0.145
- image/empty_region: 41% of the frame is flat / empty
- image/palette: sat 0.09 warm 0.89