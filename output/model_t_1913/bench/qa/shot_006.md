# QA bench_shot_006: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | partly_out | fail | worker: screen x 2.13..2.20 y -0.37..1.16 |  |

## measured

- camera/shot: ECU lens 91.6 f/1.8 purpose: detail: The first experiment was small: a flywheel magneto, moved down a line.
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 5.8% pixels crushed to black
- image/flat: luminance std 0.220
- image/empty_region: 53% of the frame is flat / empty
- image/palette: sat 0.28 warm 0.72