# QA floor_static_shot_001: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | flat | fail | luminance std 0.064 | add light/shadow contrast, depth haze, and material variation; the frame is a flat tone |
| image | empty_region | fail | 91% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: EWS lens 21.0 f/11.0 purpose: geography: A Model T chassis once took twelve and a half hours to build.
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/palette: sat 0.61 warm 1.00